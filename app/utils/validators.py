# app/utils/validators.py
from pydantic import BaseModel, Field
from typing import Optional

class RegisterIn(BaseModel):
    name: str
    phone: str
    password: str
    email: Optional[str] = None

class LoginIn(BaseModel):
    phone: str
    password: str

class SymptomIn(BaseModel):
    text: str
    language: str = Field(default="en")
    userId: Optional[int] = None

class ReminderIn(BaseModel):
    userId: str
    title: str
    time: str
    repeat: bool = False
