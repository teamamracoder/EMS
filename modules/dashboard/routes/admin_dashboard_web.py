from fastapi import APIRouter, Request, Form, Query
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi import status
from typing import Optional

# from decorators.authenticator import login_required
from modules.user.services import user_service
from modules.user.models.user_model import UserCreate, UserUpdate, UserRole
from decorators.catch_error import catch_error
from utils.logger import logger
from jinja2 import ChoiceLoader, FileSystemLoader

router = APIRouter(prefix="/admin")
# Setup templates loader for this module with access to common layouts
templates = Jinja2Templates(directory="modules/user/templates")
templates.env.loader = ChoiceLoader([
    FileSystemLoader("modules/common/templates/layouts"),  # common layouts
    FileSystemLoader("modules/dashboard/templates"),             # module templates
])


@router.get("/", name="admin_dashboard")
@catch_error
# @login_required("admin")
async def dashboard(request: Request):
    logger.info(f"Welcome to admin dashboard")
    return templates.TemplateResponse("admin_dashboard.html",{"request":request})

