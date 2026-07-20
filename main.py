from fastapi import FastAPI , Depends, HTTPException
from database import SessionLocal
from schemas import Login, Signup , UserResponse , CompanyCreate , CompanyResponse , CustomerCreate , CustomerResponse
from sqlalchemy.orm import Session
from models import Company, User , Customer
from passlib.context import CryptContext
from auth import admin_user, create_access_token , get_current_user
from schemas import ConversationResponse , MessageResponse , MessageCreate
from models import Conversation , Message 

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
app = FastAPI()
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/login")
def login(credentials: Login, db: Session = Depends(get_db)):

    existing_user = db.query(User).filter(
        User.username == credentials.username
    ).first()

    if not existing_user:
        return {"message": "User not found"}  

    if not pwd_context.verify(
        credentials.password,
        existing_user.password
    ):
        return {"message": "Invalid password"}   
    access_token = create_access_token(
        data={"sub": existing_user.username}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer",
        "is_admin": bool(existing_user.is_admin)
    }
    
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

@app.post("/companies", response_model=CompanyResponse)
def create_company(company : CompanyCreate, db: Session = Depends(get_db), current_user: User = Depends(admin_user)):
    new_company = Company(
        name=company.name,
        industry=company.industry,
        address=company.address
    )

    company_name = db.query(Company).filter(Company.name == company.name).first()
    if company_name:
        raise HTTPException(status_code=400, detail="Company name already exists")

    current_user.company_id = new_company.id
    db.commit()
    db.refresh(new_company)

    return new_company

@app.post("/customers" , response_model=CustomerResponse)
def create_customer(customer : CustomerCreate, db: Session = Depends(get_db), current_user: User = Depends(admin_user)):
    duplicate = db.query(Customer).filter(
    Customer.email == customer.email,
    Customer.company_id == current_user.company_id
    ).first()

    if duplicate:
        raise HTTPException(status_code=400, detail="Customer already exists")
    
    new_customer = Customer(
    name=customer.name,
    email=customer.email,
    phone=customer.phone,
    address=customer.address,
    company_id=current_user.company_id
    )

    db.add(new_customer)
    db.commit()
    db.refresh(new_customer)

    return new_customer

@app.get("/conversations" , response_model= list[ConversationResponse])
def get_cov_all(current_user : User = Depends(get_current_user), db : Session = Depends(get_db)):
    conversations = (
    db.query(Conversation)
    .join(Customer)
    .filter(Customer.company_id == current_user.company_id)
    .all()
)
    return conversations

@app.get("/conversations/{conversation_id}" , response_model=ConversationResponse)
def conv_id(conversation_id : int , current_user : User = Depends(get_current_user),db : Session = Depends(get_db)):
    conversation = (
    db.query(Conversation)
    .join(Customer)
    .filter(
        Customer.company_id == current_user.company_id,
        Conversation.id == conversation_id
    )
    .first()
)
    
    return conversation

@app.get(
    "/conversations/{conversation_id}/messages",
    response_model=list[MessageResponse]
)
def get_messages(
    conversation_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    conversation = (
        db.query(Conversation)
        .join(Customer)
        .filter(
            Conversation.id == conversation_id,
            Customer.company_id == current_user.company_id
        )
        .first()
    )

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found"
        )

    messages = (
        db.query(Message)
        .filter(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.asc())
        .all()
    )

    return messages

@app.post("/conversations/{conversation_id}/messages", response_model=MessageResponse)
def mess(message : MessageCreate , conversation_id : int , current_user : User = Depends(get_current_user),db : Session = Depends(get_db)):
   
    verify_conversation = (
    db.query(Conversation)
    .join(Customer)
    .filter(
        Conversation.id == conversation_id,
        Customer.company_id == current_user.company_id
    )
    .first()
    )
    new_message = Message(
        content=message,
        sender_type="agent",
        conversation_id=conversation_id
    )

    db.add(new_message)
    db.commit()
    db.refresh(new_message)

    return new_message