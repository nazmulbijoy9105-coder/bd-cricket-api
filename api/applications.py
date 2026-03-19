from fastapi import APIRouter
from pydantic import BaseModel
from .database import execute_db, query_one

router = APIRouter(prefix="/apply", tags=["Access Application"])

class ApplicationRequest(BaseModel):
    name:           str
    email:          str
    company:        str = ""
    use_case:       str
    requested_plan: str = "starter"

@router.post("")
def apply_for_access(req: ApplicationRequest):
    if query_one("SELECT 1 FROM api_applications WHERE email=? AND status='pending'", (req.email,)):
        return {"message": "Application already pending. We will review within 48 hours."}
    execute_db(
        "INSERT INTO api_applications(name,email,company,use_case,requested_plan) VALUES(?,?,?,?,?)",
        (req.name, req.email, req.company, req.use_case, req.requested_plan)
    )
    return {
        "message": "Application submitted. You will hear from us within 48 hours.",
        "contact": "admin@bdcricapi.com",
        "plans": {"trial":"free 14 days","starter":"৳2,000/mo","pro":"৳8,000/mo","enterprise":"contact us"}
    }
