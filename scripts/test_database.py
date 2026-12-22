# scripts/test_database.py

from sqlalchemy import inspect

from app.database.connection import engine, init_db


def main() -> None:
    init_db()

    inspector = inspect(engine)
    tables = inspector.get_table_names()

    print("Database tables:")

    for table in tables:
        print("-", table)

    if "documents" in tables:
        print("\nDocument table created successfully!")
    else:
        print("\nDocument table was not created.")


if __name__ == "__main__":
    main()
