from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from .database import Base

class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    title = Column(String)
    department = Column(String)
    manager_id = Column(Integer, ForeignKey("employees.id"), nullable=True)

    manager = relationship("Employee", remote_side=[id], backref="direct_reports")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "title": self.title,
            "department": self.department,
            "manager_id": self.manager_id
        }
