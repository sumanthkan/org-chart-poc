from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..services import org_service

router = APIRouter()

@router.get("/chart")
def get_full_chart(session_id: str = None, db: Session = Depends(get_db)):
    """Returns the full org chart from the CEO down, formatted for React Flow."""
    return org_service.get_full_chart(db, session_id=session_id)

@router.get("/chart/{employee_id}")
def get_employee_chart(employee_id: int, session_id: str = None, db: Session = Depends(get_db)):
    """Returns the subtree for a specific employee, including themselves and all descendants."""
    data = org_service.get_employee_chart(db, employee_id, session_id=session_id)
    if data is None:
        raise HTTPException(status_code=404, detail="Employee not found")
    return data
