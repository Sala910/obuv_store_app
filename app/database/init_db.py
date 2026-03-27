from app.database.connection import engine
from app.models.base import Base

import app.models  # noqa: F401


def init_db() -> None:
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    init_db()
    print("База данных успешно создана")
