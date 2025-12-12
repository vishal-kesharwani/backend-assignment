# Organization Management Service

## Overview

A multi-tenant backend service built with FastAPI and MongoDB that enables dynamic organization management with JWT-based authentication. The system uses a hybrid multi-tenancy model where a master database stores organizational metadata while each organization gets its own isolated collection for tenant-specific data.

**Core Capabilities:**
- Organization CRUD operations (create, read, update, delete)
- Dynamic collection creation per tenant (`org_<organization_name>`)
- JWT authentication with bcrypt password hashing
- Admin login and protected endpoints

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Multi-Tenancy Model
The application implements a **Hybrid Multi-Tenancy** pattern:
- **Master Database** (`master_db`): Stores all organizational metadata in an `organizations` collection, including org name, admin credentials, and collection references
- **Tenant Collections**: Each organization gets a dedicated collection named `org_<organization_name>` for complete data isolation

### Application Structure
```
app/
├── main.py          # FastAPI app with lifespan management
├── config.py        # Pydantic settings for environment config
├── database.py      # MongoDB connection via Motor (async driver)
├── models.py        # Pydantic request/response schemas
├── utils.py         # Auth utilities (JWT, password hashing)
├── routers/
│   ├── organization.py  # /org/* endpoints (CRUD)
│   └── admin.py         # /admin/* endpoints (login)
└── services/
    └── org_service.py   # Business logic class (OrgService)
```

### Design Patterns
- **Service-Repository Pattern**: Business logic lives in `OrgService` class, keeping routes thin and testable
- **Class-Based Services**: `OrgService` encapsulates all organization operations for modularity and reusability
- **Async/Await**: Motor (async MongoDB driver) enables non-blocking I/O for high concurrency

### Authentication Flow
1. Admin logs in via `/admin/login` with email/password
2. Server validates credentials against bcrypt hash in master DB
3. JWT token issued with 60-minute expiry containing email and org context
4. Protected endpoints use `get_current_user` dependency to validate Bearer tokens

### Running the Application
```bash
uvicorn app.main:app --reload
```

The app runs on port 5000 by default in Replit. Health check available at `/`.

## External Dependencies

### Database
- **MongoDB**: Primary data store accessed via Motor async driver
- Connection string configured via `MONGO_URL` environment variable
- Falls back to `mongodb://localhost:27017` if not set

### Environment Variables
| Variable | Purpose | Default |
|----------|---------|---------|
| `MONGO_URL` | MongoDB connection string | `mongodb://localhost:27017` |
| `SECRET_KEY` | JWT signing secret | `supersecret-change-in-production` |

### Python Packages
- `fastapi`: Web framework
- `uvicorn`: ASGI server
- `motor`: Async MongoDB driver
- `pydantic-settings`: Configuration management
- `python-jose[cryptography]`: JWT handling
- `passlib[bcrypt]`: Password hashing
- `python-multipart`: Form data parsing
- `pymongo`: MongoDB driver (sync, used by Motor internally)
- `email-validator`: Email validation for Pydantic