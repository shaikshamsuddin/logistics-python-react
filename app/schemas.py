from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class ShipmentBase(BaseModel):
    origin: str
    destination: str
    status: Optional[str] = "pending"

class ShipmentCreate(ShipmentBase):
    pass

class ShipmentUpdate(BaseModel):
    origin: Optional[str]
    destination: Optional[str]
    status: Optional[str]

class ShipmentOut(ShipmentBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True 



class UserBase(BaseModel):
    name: str
    email: str

class UserCreate(UserBase):
    password: str
    role: Optional[str] = "user"

class UserUpdate(BaseModel):
    name: Optional[str]
    email: Optional[str]
    password: Optional[str]
    role: Optional[str]
    is_active: Optional[bool]

class UserOut(UserBase):
    id: int
    role: str
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

class UserLogin(BaseModel):
    email: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserOut

class TokenData(BaseModel):
    email: Optional[str] = None
