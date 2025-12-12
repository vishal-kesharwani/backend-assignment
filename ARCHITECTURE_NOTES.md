# Architecture & Design Notes

## System Architecture

This organization management service uses a **Hybrid Multi-Tenancy** model:

### Master Database Pattern
- Single MongoDB database (`master_db`) stores organizational metadata
- Metadata includes: organization name, admin credentials, collection references
- Ensures centralized control and easy organization lookup

### Tenant Collections Pattern  
- Each organization gets its own collection: `org_<organization_name>`
- Complete data isolation per tenant
- Supports unlimited organizations without infrastructure scaling

## Design Decisions

### 1. Why Class-Based Services?
- **Modularity**: `OrgService` encapsulates all organization logic
- **Testability**: Business logic separated from HTTP routing
- **Maintainability**: Easier to locate and modify business rules
- **Scalability**: Can be reused by multiple routers or scheduled tasks

### 2. Why Async MongoDB (Motor)?
- Non-blocking I/O maximizes concurrency
- Better resource utilization under high load
- Native async/await integration with FastAPI
- Scales to thousands of concurrent requests

### 3. Why JWT over Session Tokens?
- Stateless authentication (no server-side session storage)
- Enables horizontal scaling without session replication
- Self-contained token includes organization context
- Standard industry practice for modern APIs

### 4. Security Choices
- **Bcrypt hashing**: Industry standard, resistant to brute force
- **60-minute token expiry**: Balances security with user convenience
- **Environment-based secrets**: Never hardcoded credentials
- **HTTP Bearer tokens**: Standard RFC 6750 implementation

## Trade-offs & Scalability Path

### Current Limitations
- All collections in single database (MongoDB 100k collection limit per database)
- No built-in sharding (suitable for < 100GB per organization)
- Single MongoDB instance (no replica set)

### Path to Enterprise Scale

**Phase 1 (500-5000 orgs)**: Current design sufficient
**Phase 2 (5000-50k orgs)**: 
- Implement database-per-tenant sharding
- Add connection pooling (HikariCP equivalent)
- Cache metadata in Redis

**Phase 3 (50k+ orgs)**:
- Distributed MongoDB clusters per region
- Multi-region deployment
- CDN for static content
- Load balancing across API instances

## API Design

### Endpoints
```
POST   /org/create       - Public: Create organization
GET    /org/get          - Public: Fetch organization metadata
PUT    /org/update       - Protected: Update organization (JWT required)
DELETE /org/delete       - Protected: Delete organization (JWT required)
POST   /admin/login      - Public: Authenticate and get JWT token
```

### Authentication Flow
1. Admin calls `/admin/login` with email/password
2. Server validates credentials against master database
3. JWT token issued containing `sub` (email) and `org` (org name)
4. Protected endpoints validate JWT and extract tenant context
5. All operations scoped to authenticated organization

## Data Models

### Master Database - organizations collection
```json
{
  "_id": ObjectId,
  "organization_name": "string (unique)",
  "admin_email": "string (unique)",
  "admin_password": "bcrypt_hash",
  "collection_name": "org_<organization_name>"
}
```

### Tenant Collections - org_* pattern
```json
{
  "_id": ObjectId,
  "info": "Tenant Initialized",
  "created_at": "ISO 8601 timestamp"
}
```

Extensible: Tenants can add any fields to their collection.

## Testing Checklist

1. ✅ Create organization (POST /org/create)
   - Returns unique collection name
   - Prevents duplicate org names
   
2. ✅ Get organization (GET /org/get)
   - Retrieves metadata
   - Returns 404 for non-existent org

3. ✅ Admin login (POST /admin/login)
   - Returns valid JWT for correct credentials
   - Returns 401 for invalid credentials

4. Update organization (PUT /org/update) - Protected
   - Requires valid JWT
   - Migrates data to new collection if renaming
   - Only organization admin can update

5. Delete organization (DELETE /org/delete) - Protected
   - Requires valid JWT  
   - Cascades deletion of tenant collection
   - Only organization admin can delete

## Deployment

### Docker Compose (Development)
- MongoDB: Latest official image with persistent volume
- FastAPI: Containerized with all dependencies
- Automatic service startup and dependency management

### Production Deployment
Recommended: Kubernetes with:
- Managed MongoDB Atlas cluster
- Horizontal pod autoscaling
- Secrets management (Sealed Secrets / Hashicorp Vault)
- Ingress controller with TLS
- Prometheus monitoring

## Future Enhancements

1. **Audit Logging**: Track all organization mutations
2. **Rate Limiting**: Prevent abuse of public endpoints
3. **API Key Management**: Allow organizations to create sub-credentials
4. **Webhooks**: Notify tenants of system events
5. **Data Backup**: Automated snapshots per tenant
6. **Organization Roles**: Multi-admin support with permissions
