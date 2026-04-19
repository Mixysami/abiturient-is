import argparse

from app.database import SessionLocal, create_all_tables, drop_all_tables
from app.seed import seed_all


def run(reset: bool = False) -> None:
    if reset:
        drop_all_tables()
    create_all_tables()

    with SessionLocal() as db:
        seed_all(db)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Инициализация БД проекта Абитуриент")
    parser.add_argument("--reset", action="store_true", help="Удалить существующие таблицы и создать заново")
    args = parser.parse_args()

    run(reset=args.reset)
    print("База данных инициализирована, тестовые данные добавлены.")
