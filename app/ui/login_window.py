from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QIcon, QPixmap
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget
)

from app.services.auth_service import authenticate_user
from app.services.auth_service import get_guest_role
from app.ui.main_window import MainWindow
from app.ui.style import APP_STYLE


class LoginWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.current_user = None
        self.main_window = None
        self.init_ui()

    def init_ui(self) -> None:
        self.setWindowTitle("Вход в систему")
        self.setMinimumSize(560, 430)
        self.setStyleSheet(APP_STYLE)
        self.setWindowIcon(QIcon("app/resources/Icon.ico"))

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout()
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.setSpacing(12)
        main_layout.setContentsMargins(26, 26, 26, 26)

        logo_label = QLabel()
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        logo_pixmap = QPixmap("app/resources/Icon.png")
        if not logo_pixmap.isNull():
            logo_label.setPixmap(
                logo_pixmap.scaled(
                    128,
                    128,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
            )

        title_label = QLabel("Магазин обуви")
        title_font = QFont("Times New Roman", 20, QFont.Weight.Bold)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        subtitle_label = QLabel("Авторизация пользователя")
        subtitle_font = QFont("Times New Roman", 12)
        subtitle_label.setFont(subtitle_font)
        subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        form_panel = QFrame()
        form_panel.setObjectName("SoftPanel")

        form_panel_layout = QVBoxLayout()
        form_panel_layout.setContentsMargins(16, 16, 16, 16)
        form_panel_layout.setSpacing(10)

        login_label = QLabel("Логин")
        login_label.setFont(QFont("Times New Roman", 11, QFont.Weight.Bold))

        self.login_input = QLineEdit()
        self.login_input.setFont(QFont("Times New Roman", 11))
        self.login_input.setPlaceholderText("Введите логин")
        self.login_input.returnPressed.connect(self.handle_login)

        password_label = QLabel("Пароль")
        password_label.setFont(QFont("Times New Roman", 11, QFont.Weight.Bold))

        self.password_input = QLineEdit()
        self.password_input.setFont(QFont("Times New Roman", 11))
        self.password_input.setPlaceholderText("Введите пароль")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.returnPressed.connect(self.handle_login)

        self.login_button = QPushButton("Войти")
        self.login_button.setFont(QFont("Times New Roman", 11))
        self.login_button.clicked.connect(self.handle_login)

        self.guest_button = QPushButton("Войти как гость")
        self.guest_button.setFont(QFont("Times New Roman", 11))
        self.guest_button.setObjectName("SecondaryButton")
        self.guest_button.clicked.connect(self.handle_guest_login)

        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        button_layout.addWidget(self.login_button)
        button_layout.addWidget(self.guest_button)

        info_label = QLabel("Гость может только просматривать каталог товаров.")
        info_label.setFont(QFont("Times New Roman", 10))
        info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        info_label.setStyleSheet("color: #4f4f4f;")
        info_label.setWordWrap(True)

        form_panel_layout.addWidget(login_label)
        form_panel_layout.addWidget(self.login_input)
        form_panel_layout.addWidget(password_label)
        form_panel_layout.addWidget(self.password_input)
        form_panel_layout.addSpacing(6)
        form_panel_layout.addLayout(button_layout)

        form_panel.setLayout(form_panel_layout)

        main_layout.addWidget(logo_label)
        main_layout.addWidget(title_label)
        main_layout.addWidget(subtitle_label)
        main_layout.addSpacing(4)
        main_layout.addWidget(form_panel)
        main_layout.addWidget(info_label)

        container = QFrame()
        container.setLayout(main_layout)
        container.setMaximumWidth(390)
        container.setObjectName("Card")
        container.setStyleSheet("""
        QFrame#Card {
            background-color: #ffffff;
            border: 1px solid #d7d7d7;
            border-radius: 18px;
        }
        """)

        wrapper_layout = QVBoxLayout()
        wrapper_layout.setContentsMargins(24, 24, 24, 24)
        wrapper_layout.addStretch()
        wrapper_layout.addWidget(container, alignment=Qt.AlignmentFlag.AlignCenter)
        wrapper_layout.addStretch()

        central_widget.setLayout(wrapper_layout)

    def open_main_window(self, current_user=None, is_guest: bool = False) -> None:
        self.main_window = MainWindow(current_user=current_user, is_guest=is_guest)
        self.main_window.show()
        self.close()

    def handle_login(self) -> None:
        login = self.login_input.text().strip()
        password = self.password_input.text().strip()

        if not login or not password:
            QMessageBox.warning(
                self,
                "Предупреждение",
                "Введите логин и пароль."
            )
        else:
            user = authenticate_user(login, password)
            if user is None:
                QMessageBox.critical(
                    self,
                    "Ошибка",
                    "Неверный логин или пароль."
                )
            else:
                self.current_user = user
                self.open_main_window(current_user=user, is_guest=False)

    def handle_guest_login(self) -> None:
        guest_role = get_guest_role()

        if guest_role is None:
            QMessageBox.critical(
                self,
                "Ошибка",
                "Роль 'Гость' не найдена в базе данных."
            )
        else:
            self.open_main_window(current_user=None, is_guest=True)
