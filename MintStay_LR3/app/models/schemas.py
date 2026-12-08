"""Input validation models for the five domain contexts."""
from datetime import date
from pydantic import BaseModel, EmailStr, Field

class Register(BaseModel):
    name: str = Field(min_length=1)
    email: EmailStr
    password: str = Field(min_length=8)

class Login(BaseModel):
    email: EmailStr
    password: str

class HotelIn(BaseModel):
    name: str = Field(min_length=1)
    city: str = Field(min_length=1)
    address: str = Field(min_length=1)
    description: str = ''
    rating: float = Field(default=0, ge=0, le=5)

class RoomIn(BaseModel):
    hotel_id: str
    name: str
    capacity: int = Field(ge=1)
    price_per_night: int = Field(ge=1)

class BookingIn(BaseModel):
    room_id: str
    check_in: date
    check_out: date
    guests: int = Field(ge=1)
    guest_name: str = Field(min_length=1)
    phone: str = Field(pattern=r'^\+?\d{11,15}$')
    email: EmailStr
    consent: bool

class StartTest(BaseModel):
    tester_code: str = Field(min_length=1)
    scenario_id: str

class RecordEvent(BaseModel):
    action: str = Field(min_length=1)
    outcome: str = Field(min_length=1)

from typing import Literal
class UserChange(BaseModel):
    role: Literal['client','staff','admin']
    status: Literal['active','blocked']
    hotel_id: str | None = None
class RoomChange(BaseModel):
    name: str = Field(min_length=1)
    capacity: int = Field(ge=1)
    price_per_night: int = Field(ge=1)
    status: Literal['active','inactive']
class BookingChange(BaseModel):
    status: Literal['completed','cancelled']
