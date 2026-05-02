import datetime
from database import Base
from sqlalchemy import Column, Integer, Boolean, String, DateTime
from sqlalchemy.orm import relationship


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String(50), nullable=False)
    first_name = Column(String(100), nullable=False)
    email = Column(String(255), nullable=False)
    password = Column(String(500), nullable=False)
    is_staff = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    posts = relationship("Post", back_populates="author")

    def __repr__(self):
        return self.username