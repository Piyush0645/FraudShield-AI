
import logging

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pymongo.errors import PyMongoError

from app.routes.prediction import router as prediction_router
from app.routes.auth import router as auth_router
from app.routes.ai import router as ai_router
from app.routes.chat import router as chat_router
from app.routes.dashboard import router as dashboard_router

from app.database import check_database_connection
from app.services.ml_service import model, preprocessor


# --------------------------------------------------
# LOGGING CONFIGURATION
# --------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s"
)

logger = logging.getLogger(__name__)


# --------------------------------------------------
# FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="FraudShield AI",
    description="AI-Powered Fraud Detection System",
    version="1.0.0"
)


# --------------------------------------------------
# CORS CONFIGURATION
# --------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:8501",
        "http://127.0.0.1:8501"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


# --------------------------------------------------
# REGISTER API ROUTERS
# --------------------------------------------------

app.include_router(prediction_router)
app.include_router(auth_router)
app.include_router(ai_router)
app.include_router(chat_router)
app.include_router(dashboard_router)


# --------------------------------------------------
# GLOBAL EXCEPTION HANDLER
# --------------------------------------------------

@app.exception_handler(Exception)
async def global_exception_handler(
    request: Request,
    exc: Exception
):

    logger.exception(
        "Unexpected error occurred on %s",
        request.url.path
    )

    return JSONResponse(
        status_code=500,
        content={
            "detail": "An unexpected server error occurred. Please try again later."
        }
    )


# --------------------------------------------------
# HOME ROUTE
# --------------------------------------------------

@app.get("/")
def home():

    return {
        "message": "Welcome to FraudShield AI",
        "application": "FraudShield AI",
        "version": "1.0.0",
        "status": "Running"
    }


# --------------------------------------------------
# HEALTH CHECK ROUTE
# --------------------------------------------------

@app.get("/health")
def health():

    database_status = "Connected"
    ml_model_status = "Loaded"

    try:
        check_database_connection()

    except PyMongoError:

        logger.exception("Database health check failed")

        raise HTTPException(
            status_code=503,
            detail={
                "status": "unhealthy",
                "database": "Disconnected",
                "ml_model": ml_model_status
            }
        )

    try:

        if model is None or preprocessor is None:
            raise RuntimeError("ML model or preprocessor is not loaded")

    except Exception:

        logger.exception("ML model health check failed")

        raise HTTPException(
            status_code=503,
            detail={
                "status": "unhealthy",
                "database": database_status,
                "ml_model": "Unavailable"
            }
        )

    return {
        "status": "healthy",
        "database": database_status,
        "ml_model": ml_model_status
    }
