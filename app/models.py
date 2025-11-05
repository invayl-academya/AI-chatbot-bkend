
from sqlalchemy import Column, Integer, String, Boolean
from .database import  Base

class Users(Base):
    __tablename__ = "users"
    id = Column(Integer , primary_key=True , index=True)
    name =Column(String)
    email = Column(String , unique=True , index=True , nullable=False)
    username = Column(String , unique=True)
    hashed_password = Column(String  , nullable=False)
    is_active = Column(Boolean , default=True , nullable=False)
    role = Column(String , default= "user")