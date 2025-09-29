# # app/models/sqlite_repo.py
# from datetime import datetime
# from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Boolean
# from sqlalchemy.orm import relationship
# from .db import Base  # <-- this now works because Base is defined in db.py


# class User(Base):
#     __tablename__ = "users"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     name = Column(String(100), nullable=False)
#     phone = Column(String(20), unique=True, index=True, nullable=True)  # unique + index (only once)
#     password_hash = Column(String(255), nullable=False)
#     created_at = Column(DateTime, default=datetime.utcnow)

#     history = relationship("History", back_populates="user", cascade="all, delete-orphan")
#     reminders = relationship("Reminder", back_populates="user", cascade="all, delete-orphan")


# class History(Base):
#     __tablename__ = "history"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     user_id = Column(Integer, ForeignKey("users.id"))
#     disease = Column(String(100), nullable=False)
#     prescription = Column(Text)
#     remedies = Column(Text)
#     emergency_flag = Column(Boolean, default=False)
#     created_at = Column(DateTime, default=datetime.utcnow)

#     user = relationship("User", back_populates="history")


# class Reminder(Base):
#     __tablename__ = "reminders"

#     id = Column(Integer, primary_key=True, autoincrement=True)
#     user_id = Column(Integer, ForeignKey("users.id"))
#     title = Column(String(100), nullable=False)
#     time = Column(String(50), nullable=False)  # keep simple for demo
#     created_at = Column(DateTime, default=datetime.utcnow)

#     user = relationship("User", back_populates="reminders")
# app/models/sqlite_repo.py
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from .db import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    age = Column(Integer, nullable=True)             # NEW
    phone = Column(String(20), unique=True, index=True, nullable=False)
    emergency_contact = Column(String(20), nullable=True) 
    city = Column(String(100), nullable=True)               
    address = Column(Text, nullable=True)            # NEW
    email = Column(String(120), nullable=True)       # optional
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    history = relationship("History", back_populates="user", cascade="all, delete-orphan")
    reminders = relationship("Reminder", back_populates="user", cascade="all, delete-orphan")

class History(Base):
    __tablename__ = "history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    disease = Column(String(100), nullable=False)
    prescription = Column(Text)
    remedies = Column(Text)
    emergency_flag = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="history")

class Reminder(Base):
    __tablename__ = "reminders"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    title = Column(String(100), nullable=False)
    time = Column(String(50), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="reminders")
