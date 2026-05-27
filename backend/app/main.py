import yaml
import logging
from fastapi import FastAPI, Response, Request
from fastapi.middleware.cors import CORSMiddleware

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from .api.router import api_router

app = FastAPI(
    title="Course Companion Backend",
    description="Phase 1 deterministic API for course content, navigation, and skill‑based explanations.",
    version="0.1.0",
)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info(f"Incoming request: {request.method} {request.url.path}")
    response = await call_next(request)
    logger.info(f"Response status: {response.status_code}")
    return response

# ... (rest of the file)

# Allow frontend (http://localhost:5173) to access API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production restrict to specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include unified API router
app.include_router(api_router, prefix="/api/v1")

@app.get("/openapi.yaml", include_in_schema=False)
async def get_openapi_yaml():
    openapi_json = app.openapi()
    yaml_s = yaml.dump(openapi_json, sort_keys=False)
    return Response(content=yaml_s, media_type="text/yaml")

@app.get("/health")
async def health_check():
    return {"status": "ok"}
