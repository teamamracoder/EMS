from fastapi import FastAPI
from modules.user_activity.routes import user_activity_api, user_activity_web

def register_routes(app: FastAPI):
    print("✅ [DEBUG] Registering User Activity routes...")
    app.include_router(user_activity_api.router, tags=["User Activity API"])
    app.include_router(user_activity_web.router)
