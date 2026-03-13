from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routes import org, chat
from .mcp_server import mcp
from .database import engine, Base

# Ensure all tables are created on startup
Base.metadata.create_all(bind=engine)

# Auto-seed if empty
from .database import SessionLocal
from .models import Employee
from .services import org_service
db = SessionLocal()
if db.query(Employee).count() == 0:
    print("Database is empty. Seeding initial data...")
    org_service.generate_employees(db)
db.close()

app = FastAPI(title="Org Chart API")

# Configure CORS for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5174", "http://localhost:5173", "http://127.0.0.1:5174"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(org.router, prefix="/api", tags=["organization"])
app.include_router(chat.router, prefix="/api", tags=["chat"])

@app.get("/api/health")
def read_health():
    """Health check endpoint."""
    return {"status": "ok"}

# Mount FastMCP Streamable HTTP native endpoints directly under /mcp
# This abstracts away the underlying SSE multiplexing elegantly.
mcp_app = getattr(mcp, 'get_starlette_app', getattr(mcp, 'sse_app', getattr(mcp, 'streamable_http_app', None)))()
if mcp_app:
    app.mount("/mcp", mcp_app)
else:
    print("Warning: mcp instance does not appear to expose get_starlette_app or sse_app")
