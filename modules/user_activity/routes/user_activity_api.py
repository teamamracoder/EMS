from bson import ObjectId
from fastapi import APIRouter, Request, Query, HTTPException, status
from typing import Optional
from decorators.catch_error import catch_error
from modules.user_activity.services import user_activity_service
from modules.user_activity.models.user_activity_model import (
    UserActivityCreate, UserActivityUpdate, UserActivityInDB
)
from modules.common.models.response_model import (
    SuccessData, SuccessResponse, PaginationData, SuccessDataPaginated, ErrorResponse
)

router = APIRouter(prefix="/activities", tags=["User Activity API"])


@router.get("/", response_model=SuccessDataPaginated[UserActivityInDB])
@catch_error
async def list_activities(
    request: Request,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    search: Optional[str] = Query(None),
    user_id: Optional[str] = Query(None),
    sort_field: Optional[str] = Query("created_at"),
    sort_order: Optional[int] = Query(-1)
):
    filters = {}
    if user_id:
        filters["user_id"] = ObjectId(user_id)

    activities, pagination = await user_activity_service.get_activities(
        page=page, limit=limit, search=search, filters=filters
    )
    return SuccessDataPaginated(
        message="User activities retrieved successfully",
        data=activities,
        pagination=PaginationData(**pagination)
    )


@router.get("/{activity_id}", response_model=SuccessData[UserActivityInDB])
@catch_error
async def get_activity(request: Request, activity_id: str):
    activity = await user_activity_service.get_activity_by_id(activity_id)
    if not activity:
        raise HTTPException(status_code=404, detail="Activity not found")
    return SuccessData(message="Activity retrieved successfully", data=activity)


@router.post("/", response_model=SuccessData[UserActivityInDB], status_code=status.HTTP_201_CREATED)
@catch_error
async def create_activity(request: Request, data: UserActivityCreate):
    activity = await user_activity_service.create_activity(data)
    return SuccessData(message="Activity created successfully", data=activity)


@router.put("/{activity_id}", response_model=SuccessData[UserActivityInDB])
@catch_error
async def update_activity(request: Request, activity_id: str, data: UserActivityUpdate):
    updated = await user_activity_service.update_activity(activity_id, data)
    if not updated:
        raise HTTPException(status_code=404, detail="Activity not found")
    return SuccessData(message="Activity updated successfully", data=updated)


@router.patch("/{activity_id}", response_model=SuccessData[UserActivityInDB])
@catch_error
async def patch_activity(
    request: Request,
    activity_id: str,
    data: UserActivityUpdate
):
    """
    Partially update a user activity. Only fields provided in `data` will be updated.
    """
    updated = await user_activity_service.update_activity(activity_id, data)
    if not updated:
        raise HTTPException(status_code=404, detail="Activity not found")
    
    return SuccessData(
        message="Activity updated successfully",
        data=updated
    )


@router.delete("/{activity_id}", response_model=SuccessResponse)
@catch_error
async def delete_activity(request: Request, activity_id: str):
    deleted = await user_activity_service.remove_activity(activity_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Activity not found")
    return SuccessResponse(message="Activity deleted successfully")
