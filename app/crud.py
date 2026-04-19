from collections import Counter

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from .models import Applicant, Application, Document, Program, Role, User
from .schemas import APPLICATION_STATUSES, ApplicantCreate, ApplicationCreate, ApplicationStatusUpdate, DocumentCreate


def create_applicant(db: Session, payload: ApplicantCreate) -> Applicant:
    applicant = Applicant(full_name=payload.full_name, phone=payload.phone, email=str(payload.email))
    db.add(applicant)
    db.commit()
    db.refresh(applicant)
    return applicant


def list_applicants(db: Session) -> list[Applicant]:
    stmt = select(Applicant).order_by(Applicant.id)
    return list(db.scalars(stmt).all())


def get_applicant(db: Session, applicant_id: int) -> Applicant | None:
    return db.get(Applicant, applicant_id)


def add_document(db: Session, applicant_id: int, payload: DocumentCreate) -> Document:
    document = Document(
        applicant_id=applicant_id,
        doc_type=payload.doc_type,
        doc_number=payload.doc_number,
        issued_by=payload.issued_by,
        issue_date=payload.issue_date,
    )
    db.add(document)
    db.commit()
    db.refresh(document)
    return document


def list_programs(db: Session) -> list[Program]:
    stmt = select(Program).order_by(Program.code)
    return list(db.scalars(stmt).all())


def get_program(db: Session, program_id: int) -> Program | None:
    return db.get(Program, program_id)


def list_roles(db: Session) -> list[Role]:
    stmt = select(Role).order_by(Role.id)
    return list(db.scalars(stmt).all())


def list_users(db: Session) -> list[User]:
    stmt = select(User).options(selectinload(User.role)).order_by(User.id)
    return list(db.scalars(stmt).all())


def create_application(db: Session, payload: ApplicationCreate) -> Application:
    application = Application(applicant_id=payload.applicant_id, program_id=payload.program_id, status="подано")
    db.add(application)
    db.commit()

    stmt = (
        select(Application)
        .options(selectinload(Application.applicant), selectinload(Application.program))
        .where(Application.id == application.id)
    )
    return db.scalars(stmt).one()


def get_application(db: Session, application_id: int) -> Application | None:
    stmt = (
        select(Application)
        .options(selectinload(Application.applicant), selectinload(Application.program))
        .where(Application.id == application_id)
    )
    return db.scalars(stmt).first()


def list_applications(db: Session, status: str | None = None, program_id: int | None = None) -> list[Application]:
    stmt = select(Application).options(selectinload(Application.applicant), selectinload(Application.program))

    if status:
        stmt = stmt.where(Application.status == status)
    if program_id:
        stmt = stmt.where(Application.program_id == program_id)

    stmt = stmt.order_by(Application.id)
    return list(db.scalars(stmt).all())


def update_application_status(db: Session, application: Application, payload: ApplicationStatusUpdate) -> Application:
    application.status = payload.status
    application.operator_user_id = payload.operator_user_id
    db.add(application)
    db.commit()

    stmt = (
        select(Application)
        .options(selectinload(Application.applicant), selectinload(Application.program))
        .where(Application.id == application.id)
    )
    return db.scalars(stmt).one()


def get_campaign_stats(db: Session) -> dict:
    applicants_total = db.scalar(select(func.count(Applicant.id))) or 0
    documents_total = db.scalar(select(func.count(Document.id))) or 0
    programs_total = db.scalar(select(func.count(Program.id))) or 0

    applications = list_applications(db)
    applications_total = len(applications)

    status_counter = Counter(app.status for app in applications)
    for status in APPLICATION_STATUSES:
        status_counter.setdefault(status, 0)

    program_counter = Counter(f"{app.program.code} {app.program.title}" for app in applications)

    return {
        "applicants_total": applicants_total,
        "documents_total": documents_total,
        "programs_total": programs_total,
        "applications_total": applications_total,
        "applications_by_status": dict(status_counter),
        "applications_by_program": dict(program_counter),
    }
