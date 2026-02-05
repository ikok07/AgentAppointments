import enum

from pydantic import BaseModel, ConfigDict
from sqlalchemy import Column, Integer, String, Enum
from sqlalchemy.orm import relationship

from db import Base


class UserRole(enum.Enum):
    CUSTOMER = "customer",
    EMPLOYEE = "employee"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)
    email = Column(String, nullable=False)
    password = Column(String, nullable=False)
    role = Column(Enum(UserRole))

    appointments = relationship("Appointment", back_populates="user")
    schedule_days = relationship("ScheduleDay", back_populates="user")

class SafeUser(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    role: UserRole