from datetime import date
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, Form, HTTPException, Query, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from . import crud
from .database import create_all_tables, get_db
from .schemas import (
    APPLICATION_STATUSES,
    ApplicantCreate,
    ApplicantRead,
    ApplicationCreate,
    ApplicationRead,
    ApplicationStatusUpdate,
    CampaignStatsRead,
    DocumentCreate,
    DocumentRead,
    ProgramRead,
    RoleRead,
    UserRead,
)

BASE_DIR = Path(__file__).resolve().parent


@asynccontextmanager
async def lifespan(_: FastAPI):
    create_all_tables()
    yield


app = FastAPI(title="Информационная система Абитуриент", version="1.0.0", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


@app.get("/", response_class=HTMLResponse)
def index(
    request: Request,
    status_filter: str | None = Query(default=None),
    program_filter: int | None = Query(default=None),
    db: Session = Depends(get_db),
):
    applicants = crud.list_applicants(db)
    programs = crud.list_programs(db)
    applications = crud.list_applications(db, status_filter, program_filter)
    stats = crud.get_campaign_stats(db)

    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "applicants": applicants,
            "programs": programs,
            "applications": applications,
            "statuses": APPLICATION_STATUSES,
            "status_filter": status_filter or "",
            "program_filter": program_filter or 0,
            "stats": stats,
        },
    )


@app.post("/web/applicants")
def web_create_applicant(
    full_name: str = Form(...),
    phone: str = Form(...),
    email: str = Form(...),
    db: Session = Depends(get_db),
):
    payload = ApplicantCreate(full_name=full_name, phone=phone, email=email)
    try:
        crud.create_applicant(db, payload)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Абитуриент с таким email уже существует")
    return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)


@app.post("/web/documents")
def web_add_document(
    applicant_id: int = Form(...),
    doc_type: str = Form(...),
    doc_number: str = Form(...),
    issued_by: str = Form(default=""),
    issue_date: str = Form(default=""),
    db: Session = Depends(get_db),
):
    applicant = crud.get_applicant(db, applicant_id)
    if not applicant:
        raise HTTPException(status_code=404, detail="Абитуриент не найден")

    parsed_date = date.fromisoformat(issue_date) if issue_date else None
    payload = DocumentCreate(
        doc_type=doc_type,
        doc_number=doc_number,
        issued_by=issued_by or None,
        issue_date=parsed_date,
    )
    crud.add_document(db, applicant_id, payload)
    return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)


@app.post("/web/applications")
def web_create_application(
    applicant_id: int = Form(...),
    program_id: int = Form(...),
    db: Session = Depends(get_db),
):
    payload = ApplicationCreate(applicant_id=applicant_id, program_id=program_id)

    if not crud.get_applicant(db, payload.applicant_id):
        raise HTTPException(status_code=404, detail="Абитуриент не найден")
    if not crud.get_program(db, payload.program_id):
        raise HTTPException(status_code=404, detail="Направление подготовки не найдено")

    try:
        crud.create_application(db, payload)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Заявление на это направление уже существует")
    return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)


@app.post("/web/applications/{application_id}/status")
def web_update_application_status(
    application_id: int,
    status_value: str = Form(...),
    db: Session = Depends(get_db),
):
    if status_value not in APPLICATION_STATUSES:
        raise HTTPException(status_code=400, detail="Недопустимый статус")

    application = crud.get_application(db, application_id)
    if not application:
        raise HTTPException(status_code=404, detail="Заявление не найдено")

    crud.update_application_status(db, application, ApplicationStatusUpdate(status=status_value))
    return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)


@app.post("/api/applicants", response_model=ApplicantRead, status_code=201)
def api_create_applicant(payload: ApplicantCreate, db: Session = Depends(get_db)):
    try:
        return crud.create_applicant(db, payload)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Абитуриент с таким email уже существует")


@app.get("/api/applicants", response_model=list[ApplicantRead])
def api_list_applicants(db: Session = Depends(get_db)):
    return crud.list_applicants(db)


@app.post("/api/applicants/{applicant_id}/documents", response_model=DocumentRead, status_code=201)
def api_add_document(applicant_id: int, payload: DocumentCreate, db: Session = Depends(get_db)):
    applicant = crud.get_applicant(db, applicant_id)
    if not applicant:
        raise HTTPException(status_code=404, detail="Абитуриент не найден")
    return crud.add_document(db, applicant_id, payload)


@app.get("/api/programs", response_model=list[ProgramRead])
def api_list_programs(db: Session = Depends(get_db)):
    return crud.list_programs(db)


@app.post("/api/applications", response_model=ApplicationRead, status_code=201)
def api_create_application(payload: ApplicationCreate, db: Session = Depends(get_db)):
    if not crud.get_applicant(db, payload.applicant_id):
        raise HTTPException(status_code=404, detail="Абитуриент не найден")
    if not crud.get_program(db, payload.program_id):
        raise HTTPException(status_code=404, detail="Направление подготовки не найдено")

    try:
        return crud.create_application(db, payload)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Заявление на это направление уже существует")


@app.get("/api/applications", response_model=list[ApplicationRead])
def api_list_applications(
    status_filter: str | None = Query(default=None, alias="status"),
    program_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
):
    if status_filter and status_filter not in APPLICATION_STATUSES:
        raise HTTPException(status_code=400, detail="Недопустимый статус")
    return crud.list_applications(db, status_filter, program_id)


@app.patch("/api/applications/{application_id}/status", response_model=ApplicationRead)
def api_update_application_status(
    application_id: int,
    payload: ApplicationStatusUpdate,
    db: Session = Depends(get_db),
):
    if payload.status not in APPLICATION_STATUSES:
        raise HTTPException(status_code=400, detail="Недопустимый статус")

    application = crud.get_application(db, application_id)
    if not application:
        raise HTTPException(status_code=404, detail="Заявление не найдено")

    return crud.update_application_status(db, application, payload)


@app.get("/api/stats", response_model=CampaignStatsRead)
def api_stats(db: Session = Depends(get_db)):
    return crud.get_campaign_stats(db)


@app.get("/api/roles", response_model=list[RoleRead])
def api_roles(db: Session = Depends(get_db)):
    return crud.list_roles(db)


@app.get("/api/users", response_model=list[UserRead])
def api_users(db: Session = Depends(get_db)):
    return crud.list_users(db)
