# Organization Management Service

A Multi-Tenant Backend Service built with **FastAPI** and **MongoDB**, featuring dynamic collection creation and JWT Authentication.

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Client                                   │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    FastAPI Service                               │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐             │
│  │  /org/*     │  │  /admin/*   │  │  JWT Auth   │             │
│  │  Endpoints  │  │  Endpoints  │  │  Middleware │             │
│  └─────────────┘  └─────────────┘  └─────────────┘             │
│                              │                                   │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │                    OrgService (Class-based)                │  │
│  │  - create_org()  - get_org()  - update_org()  - delete_org()│ │
│  └───────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                       MongoDB                                    │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │              Master Database (master_db)                  │   │
│  │  ┌────────────────────────────────────────────────────┐  │   │
│  │  │ organizations collection                            │  │   │
│  │  │  - organization_name, admin_email, admin_password  │  │   │
│  │  │  - collection_name (reference to tenant collection) │  │   │
│  │  └────────────────────────────────────────────────────┘  │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                  │
│  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐    │
│  │ org_google     │  │ org_tesla      │  │ org_acme       │    │
│  │ (tenant data)  │  │ (tenant data)  │  │ (tenant data)  │    │
│  └────────────────┘  └────────────────┘  └────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
```

## Design Choices

- **Hybrid Multi-Tenancy:** Uses a Master Database for metadata and specific Collections (`org_<name>`) for tenant data. This ensures high data isolation while maintaining a simple infrastructure.
- **Service-Repository Pattern:** Business logic is encapsulated in the `services/` layer, keeping routes clean and testable.
- **Class-Based Architecture:** OrgService class handles all organization operations, meeting the modular design requirement.
- **JWT Authentication:** Secure token-based authentication with bcrypt password hashing.
- **Async MongoDB:** Uses Motor driver for non-blocking database operations.
- **Dockerized:** Fully containerized for instant deployment.

## API Endpoints

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/org/create` | Create new organization | No |
| GET | `/org/get` | Get organization details | No |
| PUT | `/org/update` | Update organization | Yes (JWT) |
| DELETE | `/org/delete` | Delete organization | Yes (JWT) |
| POST | `/admin/login` | Admin login (returns JWT) | No |

## How to Run

### Option 1: Docker (Recommended)
1. Clone repository
2. Run: `docker-compose up --build`
3. Open `http://localhost:8000/docs`

### Option 2: Local Development
1. Install dependencies: `pip install -r requirements.txt`
2. Set environment variables or create `.env` file:
   ```
   MONGO_URL=mongodb://localhost:27017
   MASTER_DB_NAME=master_db
   SECRET_KEY=your-secret-key
   ```
3. Run: `uvicorn app.main:app --reload --host 0.0.0.0 --port 8000`

## Project Structure

```
├── app/
│   ├── __init__.py
│   ├── main.py           # FastAPI application entry point
│   ├── config.py         # Environment configuration
│   ├── database.py       # MongoDB connection management
│   ├── models.py         # Pydantic request/response models
│   ├── utils.py          # Password hashing & JWT utilities
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── organization.py   # Organization endpoints
│   │   └── admin.py          # Admin authentication endpoints
│   └── services/
│       ├── __init__.py
│       └── org_service.py    # Organization business logic
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Trade-offs & Scalability Considerations

### Current Design Trade-offs:
1. **Collection-per-tenant:** Simple isolation but may hit MongoDB collection limits at extreme scale
2. **Single database:** All tenant collections in one database - simpler but less isolated

### Alternative Designs for Better Scalability:
1. **Database-per-tenant:** Complete isolation, easier horizontal scaling, but higher operational overhead
2. **Sharding:** For extremely large datasets, implement MongoDB sharding on tenant ID
3. **Connection pooling:** Add connection pool management for high concurrency
4. **Caching layer:** Add Redis for frequently accessed organization metadata
