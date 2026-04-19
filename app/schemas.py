from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, EmailStr

APPLICATION_STATUSES = [
    "черновик",
    "подано",
    "на проверке",
    "принято",
    "отклонено",
    "зачислен",
]


class RoleRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None = None


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    full_name: str
    is_active: bool
    role: RoleRead


class ApplicantCreate(BaseModel):
    full_name: str
    phone: str
    email: EmailStr


class ApplicantRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    phone: str
    email: EmailStr
    created_at: datetime


class DocumentCreate(BaseModel):
    doc_type: str
    doc_number: str
    issued_by: str | None = None
    issue_date: date | None = None


class DocumentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    applicant_id: int
    doc_type: str
    doc_number: str
    issued_by: str | None = None
    issue_date: date | None = None


class ProgramRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    title: str
    education_form: str
    capacity: int


class ApplicationCreate(BaseModel):
    applicant_id: int
    program_id: int


class ApplicationStatusUpdate(BaseModel):
    status: str
    operator_user_id: int | None = None


class ApplicationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    status: str
    created_at: datetime
    updated_at: datetime
    applicant: ApplicantRead
    program: ProgramRead


class CampaignStatsRead(BaseModel):
    applicants_total: int
    documents_total: int
    programs_total: int
    applications_total: int
    applications_by_status: dict[str, int]
    applications_by_program: dict[str, int]
