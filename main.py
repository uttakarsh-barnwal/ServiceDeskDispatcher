import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, Request, Form, HTTPException, status
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from database import get_db, init_db, verify_password
from models import AdminUser, ServiceTicket, Technician
from auth import (
    create_access_token,
    get_current_user_html,
    get_current_user_api,
    NotAuthenticatedException
)
from pydantic import BaseModel
from typing import Optional, List
import datetime

# Environment Configuration
APP_ENV = os.getenv("APP_ENV", "development").lower()
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "true" if APP_ENV == "production" else "false").lower() in ("true", "1", "yes")
SHOW_DEMO_HELPER = APP_ENV != "production"

# Lifespan for startup DB creation and seeding
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize and seed database if empty
    init_db()
    yield

app = FastAPI(title="Service Desk Dispatcher", lifespan=lifespan)

# Exception handler for HTML route authentication failures
@app.exception_handler(NotAuthenticatedException)
async def auth_exception_handler(request: Request, exc: NotAuthenticatedException):
    return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)

# Set up templates and static files directories
if not os.path.exists("templates"):
    os.makedirs("templates")
if not os.path.exists("static"):
    os.makedirs("static")

templates = Jinja2Templates(directory="templates")
app.mount("/static", StaticFiles(directory="static"), name="static")

# Pydantic Schemas for API Serialization
class TechnicianOut(BaseModel):
    id: int
    name: str
    email: str
    phone: Optional[str]
    specialization: Optional[str]
    status: str

    class Config:
        from_attributes = True

class ServiceTicketOut(BaseModel):
    id: int
    title: str
    description: Optional[str]
    priority: str
    status: str
    assigned_tech_id: Optional[int]
    created_at: datetime.datetime
    technician: Optional[TechnicianOut]

    class Config:
        from_attributes = True

class StatusUpdate(BaseModel):
    status: str

class TicketCreate(BaseModel):
    title: str
    description: Optional[str] = None
    priority: str
    assigned_tech_id: Optional[int] = None

# HTML Routes
@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request, db: Session = Depends(get_db)):
    # Redirect to dashboard if already logged in
    token = request.cookies.get("access_token")
    if token:
        from auth import get_current_user_from_token
        user = get_current_user_from_token(token, db)
        if user:
            return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)
    return templates.TemplateResponse(
        request=request, 
        name="login.html", 
        context={"error": None, "show_demo_helper": SHOW_DEMO_HELPER}
    )

@app.post("/login", response_class=HTMLResponse)
async def login_submit(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    user = db.query(AdminUser).filter(AdminUser.username == username).first()
    if not user or not verify_password(password, user.hashed_password):
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={"error": "Invalid username or password", "show_demo_helper": SHOW_DEMO_HELPER}
        )
    
    # Successful login, generate token and set cookie
    access_token = create_access_token(data={"sub": user.username})
    response = RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        max_age=3600,
        samesite="lax",
        secure=COOKIE_SECURE
    )
    return response

@app.get("/logout")
async def logout():
    response = RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)
    response.delete_cookie("access_token")
    return response

@app.get("/", response_class=HTMLResponse)
async def dashboard_page(
    request: Request,
    user: AdminUser = Depends(get_current_user_html),
    db: Session = Depends(get_db)
):
    # Fetch all technicians to make them available to templates if needed
    technicians = db.query(Technician).all()
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={"user": user, "technicians": technicians}
    )

# API Endpoints
@app.get("/api/tickets", response_model=List[ServiceTicketOut])
async def get_tickets(
    user: AdminUser = Depends(get_current_user_api),
    db: Session = Depends(get_db)
):
    tickets = db.query(ServiceTicket).order_by(ServiceTicket.created_at.desc()).all()
    return tickets

@app.post("/api/tickets", response_model=ServiceTicketOut, status_code=status.HTTP_201_CREATED)
async def create_ticket(
    payload: TicketCreate,
    user: AdminUser = Depends(get_current_user_api),
    db: Session = Depends(get_db)
):
    valid_priorities = ["Low", "Medium", "High"]
    if payload.priority not in valid_priorities:
        raise HTTPException(status_code=400, detail=f"Invalid priority. Must be one of {valid_priorities}")
    
    if payload.assigned_tech_id is not None:
        tech = db.query(Technician).filter(Technician.id == payload.assigned_tech_id).first()
        if not tech:
            raise HTTPException(status_code=400, detail="Assigned technician not found")
            
    ticket = ServiceTicket(
        title=payload.title,
        description=payload.description,
        priority=payload.priority,
        status="Open",
        assigned_tech_id=payload.assigned_tech_id
    )
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket

@app.patch("/api/tickets/{ticket_id}", response_model=ServiceTicketOut)
async def update_ticket_status(
    ticket_id: int,
    payload: StatusUpdate,
    user: AdminUser = Depends(get_current_user_api),
    db: Session = Depends(get_db)
):
    ticket = db.query(ServiceTicket).filter(ServiceTicket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    valid_statuses = ["Open", "In Progress", "Resolved"]
    if payload.status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"Invalid status. Must be one of {valid_statuses}")
    
    ticket.status = payload.status
    db.commit()
    db.refresh(ticket)
    return ticket
