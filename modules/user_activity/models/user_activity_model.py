from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from defaults.enums import UserStatus

class UserActivityBase(BaseModel):
    status: UserStatus = UserStatus.OFFLINE
    message: Optional[str] = Field(None, description="User activity note")

class UserActivityCreate(UserActivityBase):
    user_id: str = Field(..., description="User ID (ObjectId string)")

class UserActivityUpdate(BaseModel):
    status: Optional[UserStatus] = None
    message: Optional[str] = None

class UserActivityInDB(UserActivityBase):
    id: str = Field(..., alias="_id")
    user_id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True
        allow_population_by_field_name = True
