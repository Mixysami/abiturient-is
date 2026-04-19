from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Applicant, Application, Document, Program, Role, User

ROLE_DEFINITIONS = [
    ("абитуриент", "Пользователь, подающий заявление"),
    ("сотрудник приемной комиссии", "Оператор приемной комиссии"),
    ("ответственный секретарь", "Ответственный за приемную кампанию"),
    ("администратор", "Администрирование системы"),
]

PROGRAM_DEFINITIONS = [
    ("09.03.01", "Информатика и вычислительная техника", "очная", 50),
    ("09.03.03", "Прикладная информатика", "очная", 40),
    ("10.03.01", "Информационная безопасность", "очная", 35),
]



def seed_roles(db: Session) -> None:
    existing_names = set(db.scalars(select(Role.name)).all())
    for role_name, description in ROLE_DEFINITIONS:
        if role_name not in existing_names:
            db.add(Role(name=role_name, description=description))
    db.commit()



def seed_users(db: Session) -> None:
    if db.scalar(select(User.id).limit(1)):
        return

    role_map = {role.name: role.id for role in db.scalars(select(Role)).all()}

    users = [
        User(username="applicant_demo", full_name="Абитуриент Тестовый", role_id=role_map["абитуриент"]),
        User(username="operator_01", full_name="Оператор Приемной", role_id=role_map["сотрудник приемной комиссии"]),
        User(username="secretary_01", full_name="Ответственный Секретарь", role_id=role_map["ответственный секретарь"]),
        User(username="admin_01", full_name="Системный Администратор", role_id=role_map["администратор"]),
    ]
    db.add_all(users)
    db.commit()



def seed_programs(db: Session) -> None:
    existing_codes = set(db.scalars(select(Program.code)).all())
    for code, title, education_form, capacity in PROGRAM_DEFINITIONS:
        if code not in existing_codes:
            db.add(Program(code=code, title=title, education_form=education_form, capacity=capacity))
    db.commit()



def seed_applicants_and_documents(db: Session) -> None:
    if db.scalar(select(Applicant.id).limit(1)):
        return

    applicants = [
        Applicant(full_name="Иванов Алексей Сергеевич", phone="+7-900-000-00-01", email="ivanov.as@example.com"),
        Applicant(full_name="Петрова Мария Олеговна", phone="+7-900-000-00-02", email="petrova.mo@example.com"),
        Applicant(full_name="Сидоров Дмитрий Антонович", phone="+7-900-000-00-03", email="sidorov.da@example.com"),
    ]
    db.add_all(applicants)
    db.commit()

    created_applicants = db.scalars(select(Applicant).order_by(Applicant.id)).all()

    documents = [
        Document(
            applicant_id=created_applicants[0].id,
            doc_type="Паспорт",
            doc_number="4510 123456",
            issued_by="ОВД г. Москвы",
            issue_date=date(2019, 5, 20),
        ),
        Document(
            applicant_id=created_applicants[1].id,
            doc_type="Паспорт",
            doc_number="4509 654321",
            issued_by="ОВД г. Твери",
            issue_date=date(2018, 7, 14),
        ),
        Document(
            applicant_id=created_applicants[2].id,
            doc_type="Паспорт",
            doc_number="4511 111222",
            issued_by="ОВД г. Рязани",
            issue_date=date(2020, 1, 30),
        ),
    ]
    db.add_all(documents)
    db.commit()



def seed_applications(db: Session) -> None:
    if db.scalar(select(Application.id).limit(1)):
        return

    applicants = db.scalars(select(Applicant).order_by(Applicant.id)).all()
    programs = db.scalars(select(Program).order_by(Program.id)).all()

    if len(applicants) < 3 or len(programs) < 3:
        return

    applications = [
        Application(applicant_id=applicants[0].id, program_id=programs[0].id, status="подано"),
        Application(applicant_id=applicants[1].id, program_id=programs[1].id, status="на проверке"),
        Application(applicant_id=applicants[2].id, program_id=programs[2].id, status="принято"),
    ]
    db.add_all(applications)
    db.commit()



def seed_all(db: Session) -> None:
    seed_roles(db)
    seed_users(db)
    seed_programs(db)
    seed_applicants_and_documents(db)
    seed_applications(db)
