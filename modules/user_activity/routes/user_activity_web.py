from fastapi import APIRouter, Request, Form, Query, status
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from jinja2 import ChoiceLoader, FileSystemLoader
from typing import Optional
from modules.user_activity.services import user_activity_service
from modules.user_activity.models.user_activity_model import UserActivityCreate, UserActivityUpdate
from defaults.enums import UserStatus
from decorators.catch_error import catch_error
from fastapi import HTTPException


router = APIRouter(prefix="/admin/activities")

templates = Jinja2Templates(directory="modules/user_activity/templates")
templates.env.loader = ChoiceLoader([
    FileSystemLoader("modules/common/templates/layouts"),
    FileSystemLoader("modules/user_activity/templates"),
])


@router.get("/", name="activity:list")
@catch_error
async def list_activities(
    request: Request,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    search: Optional[str] = Query(None),
    sort_field: Optional[str] = Query("created_at"),
    sort_order: Optional[int] = Query(-1)
):
    valid_sort_fields = ["user_id", "status", "created_at"]
    if sort_field not in valid_sort_fields:
        sort_field = "created_at"

    activities, pagination = await user_activity_service.get_activities(
        page=page, limit=limit, search=search, sort_field=sort_field, sort_order=sort_order
    )

    return templates.TemplateResponse("list.html", {
        "request": request,
        "activities": activities,
        "pagination": pagination,
        "search": search,
        "sort_field": sort_field,
        "sort_order": sort_order
    })


@router.get("/create", name="activity:create_form")
@catch_error
async def create_activity_form(request: Request):
    return templates.TemplateResponse("form.html", {
        "request": request,
        "statuses": list(UserStatus),
        "activity": None
    })


@router.post("/create", name="activity:create")
@catch_error
async def create_activity(request: Request,
    user_id: str = Form(...),
    status: UserStatus = Form(...),
    message: Optional[str] = Form(None),
    page: int = Query(1, ge=1),  # pagination params if needed
    limit: int = Query(10, ge=1, le=100)
):
    await user_activity_service.create_activity(UserActivityCreate(
        user_id=user_id,
        status=status,
        message=message
    ))

    # After creation, fetch updated activities list and render list.html directly
    activities, pagination = await user_activity_service.get_activities(page=page, limit=limit)

    return templates.TemplateResponse("list.html", {
        "request": request,
        "activities": activities,
        "pagination": pagination,
        "search": None
    })


@router.get("/{activity_id}/edit", name="activity:edit_form")
@catch_error
async def edit_activity_form(request: Request, activity_id: str):
    activity = await user_activity_service.get_activity_by_id(activity_id)
    if not activity:
        return templates.TemplateResponse("404.html", {"request": request}, status_code=404)
    
    return templates.TemplateResponse("form.html", {
        "request": request,
        "statuses": list(UserStatus),
        "activity": activity
    })


@router.post("/{activity_id}/edit", name="activity:update")
@catch_error
async def update_activity(
    request: Request,
    activity_id: str,
    user_id: str = Form(...),
    status: UserStatus = Form(...),
    message: Optional[str] = Form(None),
    page: int = Query(1, ge=1),  # optional for pagination
    limit: int = Query(10, ge=1, le=100)
):
    try:
        updated = await user_activity_service.update_activity(activity_id, UserActivityUpdate(
            user_id=user_id,
            status=status,
            message=message
        ))
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid user ID format")

    if not updated:
        raise HTTPException(status_code=404, detail="Activity not found")

    # Instead of redirect, fetch updated list and render directly
    activities, pagination = await user_activity_service.get_activities(page=page, limit=limit)

    return templates.TemplateResponse("list.html", {
        "request": request,
        "activities": activities,
        "pagination": pagination,
        "search": None
    })


@router.post("/{activity_id}/delete", name="activity:delete")
@catch_error
async def delete_activity(
    request: Request,
    activity_id: str,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100)
):
    deleted = await user_activity_service.remove_activity(activity_id)
    if not deleted:
        # Optionally, show 404 page if not found
        return templates.TemplateResponse("404.html", {"request": request}, status_code=404)

    # Fetch updated list after deletion
    activities, pagination = await user_activity_service.get_activities(page=page, limit=limit)

    return templates.TemplateResponse("list.html", {
        "request": request,
        "activities": activities,
        "pagination": pagination,
        "search": None,
        "message": "Activity deleted successfully"
    })


@router.post("/{activity_id}/toggle", name="activity:toggle")
@catch_error
async def toggle_activity(request: Request, activity_id: str):
    activity = await user_activity_service.get_activity_by_id(activity_id)
    if not activity:
        return templates.TemplateResponse("404.html", {"request": request}, status_code=404)
    new_status = UserStatus.OFFLINE if activity.status == UserStatus.ONLINE else UserStatus.ONLINE
    await user_activity_service.update_activity(activity_id, UserActivityUpdate(status=new_status))
    activities, pagination = await user_activity_service.get_activities()
    return templates.TemplateResponse("list.html", {
        "request": request,
        "activities": activities,
        "pagination": pagination
    })
