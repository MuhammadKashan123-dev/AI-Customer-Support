from pydantic import BaseModel, EmailStr
from datetime import datetime

class Login(BaseModel):
    username : str
    password : str

class Signup(BaseModel):
    username : str
    password : str
    email : EmailStr

class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr

    class Config:
        from_attributes = True

class CompanyCreate(BaseModel):
    name: str
    industry: str
    address: str

class CompanyResponse(BaseModel):
    id: int
    name: str
    industry: str
    address: str

    class Config:
        from_attributes = True

class CustomerCreate(BaseModel):
    name: str
    email: EmailStr
    phone: str
    address: str
    company_id: int

class CustomerResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    phone: str
    address: str

    class Config:
        from_attributes = True

class ConversationResponse(BaseModel):
    id: int
    status: str
    createad_at: datetime

    class Config:
        from_attributes = True

class MessageResponse(BaseModel):
    id: int
    content: str
    sender_type: str
    created_at: datetime

class MessageCreate(BaseModel):
    content: str