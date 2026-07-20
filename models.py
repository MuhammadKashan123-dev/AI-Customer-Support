from database import Base
from sqlalchemy import Boolean, Column, Integer, String, ForeignKey , DateTime
from sqlalchemy.orm import relationship
from datetime import datetime

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, index=True, nullable=False)
    password = Column(String)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=True)

    is_admin = Column(Boolean, default=False)  
    company = relationship("Company", back_populates="users")

class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    industry = Column(String, unique=True, index=True)
    address = Column(String)

    users = relationship("User", back_populates="company")
    customers = relationship("Customer", back_populates="company")

class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True)
    phone = Column(String)
    address = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    company_id = Column(Integer, ForeignKey("companies.id"), nullable=False)

    company = relationship("Company", back_populates="customers")
    conversations = relationship("Conversation", back_populates="customers")

class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(Integer, primary_key=True, index=True)
    status = Column(String, default="OPEN")
    created_at = Column(DateTime, default=datetime.utcnow)

    customer_id = Column(
        Integer,
        ForeignKey("customers.id"),
        nullable=False
    )

    customers = relationship(
        "Customer",
        back_populates="conversations"
    )
    messages = relationship(
    "Message",
    back_populates="conversation",
    cascade="all, delete-orphan"
)

class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)

    content = Column(String, nullable=False)

    sender_type = Column(String)

    created_at = Column(DateTime, default=datetime.utcnow)

    conversation_id = Column(
        Integer,
        ForeignKey("conversations.id"),
        nullable=False
    )

    conversation = relationship(
        "Conversation",
        back_populates="messages"
    )