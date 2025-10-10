from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from middlewares.exception_handler import ExceptionHandlerMiddleware
from utils.register_routes import register_all_routes
from modules import app_modules

app = FastAPI(
    title="Fast API Modular",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc-ui",
    openapi_url="/openapi.json",
    swagger_ui_parameters={
        "defaultModelsExpandDepth": -1,
        "docExpansion": "none",
        "filter": True,
        "showRequestDuration": True,
        "syntaxHighlight.theme": "obsidian",
        "tryItOutEnabled": True,
    },
)


# Global Exception Handler Middleware
app.add_middleware(ExceptionHandlerMiddleware)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static files globally
app.mount("/static", StaticFiles(directory="static"), name="static")

# Register all routes
register_all_routes(app,app_modules)
