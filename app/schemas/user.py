from pydantic import BaseModel, Field
from typing import Optional, Literal
from datetime import datetime

class UserBase(BaseModel):
    user_name: str
    avatar_url: str = '/static/default_avatar.png'
    notification_mute: bool = False
    notification_mode: Literal['auto', 'manual', 'custom'] = 'auto'
    notification_delay_minutes: int = Field(default=10, ge=0)

class UserCreate(UserBase):
    pass

class UserUpdate(BaseModel):
    user_name: Optional[str] = None
    avatar_url: Optional[str] = None
    notification_mute: Optional[bool] = None
    notification_mode: Optional[Literal['auto', 'manual', 'custom']] = None
    notification_delay_minutes: Optional[int] = Field(default=None, ge=0)

class UserInDBBase(UserBase):
    id: int
    created_time: datetime
    updated_time: datetime
    
    class Config:
        from_attributes = True

class User(UserInDBBase):
    pass

class UserInDB(UserInDBBase):
    pass 