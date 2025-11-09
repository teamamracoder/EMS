from datetime import datetime
from bson import ObjectId
from typing import Optional, List, Tuple, Dict
from db.mongodb import get_collection
from modules.user_activity.models.user_activity_model import (
    UserActivityInDB, UserActivityCreate, UserActivityUpdate
)
from utils.logger import logger

activities_collection = get_collection("user_activities")


async def get_activities(
    page: int = 1,
    limit: int = 10,
    search: Optional[str] = None,
    filters: Optional[Dict] = None,
    sort_field: str = "created_at",
    sort_order: int = -1
) -> Tuple[List[UserActivityInDB], Dict]:

    query = {}
    skip = (page - 1) * limit

    if search:
        query["message"] = {"$regex": search, "$options": "i"}

    if filters:
        query.update(filters)

    total = await activities_collection.count_documents(query)
    activities = await activities_collection.find(query) \
    .sort(sort_field, sort_order) \
    .skip(skip) \
    .limit(limit) \
    .to_list(length=limit)


    for act in activities:
        act["_id"] = str(act["_id"])
        act["user_id"] = str(act["user_id"])

    total_pages = (total + limit - 1) // limit
    pagination = {
        "current_page": page,
        "total_items": total,
        "total_pages": total_pages,
        "next_page": page + 1 if page < total_pages else None,
        "prev_page": page - 1 if page > 1 else None,
    }


    return [UserActivityInDB(**a) for a in activities], pagination


async def get_activity_by_id(activity_id: str) -> Optional[UserActivityInDB]:
    try:
        activity = await activities_collection.find_one({"_id": ObjectId(activity_id)})
        if not activity:
            return None
        activity["_id"] = str(activity["_id"])
        activity["user_id"] = str(activity["user_id"])
        return UserActivityInDB(**activity)
    except Exception as e:
        logger.error(str(e))
        return None


# async def create_activity(data: UserActivityCreate) -> UserActivityInDB:
#     doc = data.dict()
#     doc["user_id"] = ObjectId(doc["user_id"])
#     doc["created_at"] = datetime.utcnow()
#     doc["updated_at"] = datetime.utcnow()

#     result = await activities_collection.insert_one(doc)
#     created = await activities_collection.find_one({"_id": result.inserted_id})
#     created["_id"] = str(created["_id"])
#     created["user_id"] = str(created["user_id"])
#     return UserActivityInDB(**created)

# async def create_activity(data: UserActivityCreate) -> UserActivityInDB:
#     doc = data.dict()

#     # 🔽 Validation block for user_id
#     try:
#         doc["user_id"] = ObjectId(doc["user_id"])
#     except Exception as e:
#         logger.error(f"Invalid user_id: {doc['user_id']} - {e}")
#         raise ValueError("Invalid user ID format")

#     doc["created_at"] = datetime.utcnow()
#     doc["updated_at"] = datetime.utcnow()

#     result = await activities_collection.insert_one(doc)
#     created = await activities_collection.find_one({"_id": result.inserted_id})
#     created["_id"] = str(created["_id"])
#     created["user_id"] = str(created["user_id"])
#     return UserActivityInDB(**created)


from bson import ObjectId

async def create_activity(data: UserActivityCreate) -> UserActivityInDB:
    doc = data.dict()

    # ✅ Try ObjectId first, else integer
    try:
        if ObjectId.is_valid(str(doc["user_id"])):
            doc["user_id"] = ObjectId(str(doc["user_id"]))
        else:
            doc["user_id"] = int(doc["user_id"])
    except Exception as e:
        logger.error(f"Invalid user_id: {doc['user_id']} - {e}")
        raise ValueError("Invalid user ID format")

    doc["created_at"] = datetime.utcnow()
    doc["updated_at"] = datetime.utcnow()

    result = await activities_collection.insert_one(doc)
    created = await activities_collection.find_one({"_id": result.inserted_id})
    created["_id"] = str(created["_id"])
    created["user_id"] = str(created["user_id"])
    return UserActivityInDB(**created)




async def update_activity(activity_id: str, data: UserActivityUpdate) -> Optional[UserActivityInDB]:
    update_data = data.dict(exclude_unset=True)
    update_data["updated_at"] = datetime.utcnow()

    await activities_collection.update_one(
        {"_id": ObjectId(activity_id)},
        {"$set": update_data}
    )

    updated = await activities_collection.find_one({"_id": ObjectId(activity_id)})
    if updated:
        updated["_id"] = str(updated["_id"])
        updated["user_id"] = str(updated["user_id"])
        return UserActivityInDB(**updated)
    return None


async def remove_activity(activity_id: str) -> bool:
    result = await activities_collection.delete_one({"_id": ObjectId(activity_id)})
    return result.deleted_count > 0
