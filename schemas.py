from pydantic import BaseModel, EmailStr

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
        orm_mode = True