from fastapi import FastAPI , Depends
from database import SessionLocal
from schemas import Login, Signup , UserResponse
from sqlalchemy.orm import Session
from models import User
from passlib.context import CryptContext
from auth import create_access_token

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
app = FastAPI()
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/login")
def login(credentials: Login, db:Session = Depends(get_db)):
    login_user = { 
        "username": credentials.username,
        "password": credentials.password}
    
    existing_user = db.query(User).filter(User.username == login_user["username"]).first()

    if existing_user:
        if pwd_context.verify(login_user["password"], existing_user.password):
            access_token = create_access_token(data={"sub": existing_user.username})
            return {"message": "Login successful", "access_token": access_token , "token_type": "bearer"}
        else:
            return {"message": "Invalid password"}
    else:
        return {"message": "User not found"}
    
@app.post("/signup" , response_model=UserResponse)
def signup(credentials: Signup, db: Session = Depends(get_db)):

    existing_user = db.query(User).filter(User.email == credentials.email).first()

    if existing_user:
        return {"message": "User already exists"}

    hashed_password = pwd_context.hash(credentials.password)

    new_user = User(
        username=credentials.username,
        email=credentials.email,
        password=hashed_password
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user

