from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class User(BaseModel):
    id: str
    name: str


class Group(BaseModel):
    id: str
    name: str
    created_at: datetime


class Membership(BaseModel):
    user_id: str
    group_id: str
    joined_at: datetime
    role: str = "member"
    invited_by: Optional[str] = None  # user_id of inviter


class Kudo(BaseModel):
    created_at: datetime
    user_id: str
    target_user_id: str
    message: str
    group_id: str
