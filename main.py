import sys

from PySide6.QtWidgets import QApplication

from app.database.init_db import init_db
from app.ui.login_window import LoginWindow


def main() -> None:
    init_db()

    app = QApplication(sys.argv)
    window = LoginWindow()
    window.show()
    app.exec()


if __name__ == "__main__":
    main()
