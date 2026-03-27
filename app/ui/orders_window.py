from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtGui import QCloseEvent, QFont, QIcon
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget,
)

from app.models.order import Order
from app.models.user import User
from app.services.order_service import create_order
from app.services.order_service import delete_order
from app.services.order_service import get_all_orders
from app.services.order_service import serialize_order_items
from app.services.order_service import update_order
from app.ui.order_form_window import OrderFormWindow
from app.ui.style import APP_STYLE


class OrdersWindow(QWidget):
    def __init__(
        self,
        current_user: User | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(None)
        self.parent_window = parent
        self.current_user = current_user
        self.order_form_window = None
        self.all_orders: list[Order] = []
        self.init_ui()
        self.load_orders()

    def init_ui(self) -> None:
        self.setWindowTitle("Список заказов")
        self.setMinimumSize(1000, 650)
        self.setWindowIcon(QIcon("app/resources/Icon.ico"))
        self.setStyleSheet(APP_STYLE)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(14)

        header_panel = QFrame()
        header_panel.setObjectName("SoftPanel")

        header_layout = QVBoxLayout()
        header_layout.setContentsMargins(16, 16, 16, 16)
        header_layout.setSpacing(10)

        title_label = QLabel("Список заказов")
        title_label.setFont(QFont("Times New Roman", 16, QFont.Weight.Bold))

        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(10)

        self.add_button = QPushButton("Добавить заказ")
        self.add_button.setFont(QFont("Times New Roman", 11))
        self.add_button.setObjectName("SecondaryButton")
        self.add_button.clicked.connect(self.open_add_order_form)

        if self.is_admin():
            actions_layout.addWidget(self.add_button)
            actions_layout.addStretch()

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)

        self.orders_container = QWidget()
        self.orders_layout = QVBoxLayout()
        self.orders_layout.setSpacing(12)
        self.orders_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        self.orders_container.setLayout(self.orders_layout)
        scroll_area.setWidget(self.orders_container)

        header_layout.addWidget(title_label)
        if self.is_admin():
            header_layout.addLayout(actions_layout)

        header_panel.setLayout(header_layout)

        main_layout.addWidget(header_panel)
        main_layout.addWidget(scroll_area)

        self.setLayout(main_layout)

    def is_admin(self) -> bool:
        result = False

        if self.current_user is not None and self.current_user.role is not None:
            result = self.current_user.role.name == "Администратор"

        return result

    def load_orders(self) -> None:
        self.all_orders = get_all_orders()
        self.render_orders(self.all_orders)

    def render_orders(self, orders: list[Order]) -> None:
        while self.orders_layout.count():
            item = self.orders_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

        if not orders:
            empty_label = QLabel("Заказы не найдены")
            empty_label.setFont(QFont("Times New Roman", 12, QFont.Weight.Bold))
            empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.orders_layout.addWidget(empty_label)
            return

        for order in orders:
            self.orders_layout.addWidget(self.create_order_card(order))

    def create_order_card(self, order: Order) -> QFrame:
        card = QFrame()
        card.setObjectName("Card")
        card.setStyleSheet(
            "QFrame#Card { background-color: white; border: 1px solid #d7d7d7;"
            "border-radius: 14px; }"
            "QLabel { color: black; background-color: transparent; border: none; }"
        )

        card_layout = QHBoxLayout()
        card_layout.setContentsMargins(16, 16, 16, 16)
        card_layout.setSpacing(14)

        info_layout = QVBoxLayout()
        info_layout.setSpacing(8)

        title_label = QLabel(f"Заказ №{order.id}")
        title_label.setFont(QFont("Times New Roman", 15, QFont.Weight.Bold))

        articles_label = QLabel(
            f"Артикул(ы): {serialize_order_items(order.items)}"
        )
        articles_label.setFont(QFont("Times New Roman", 11))
        articles_label.setWordWrap(True)

        status_text = "Не указан"
        if order.status is not None:
            status_text = order.status.name.strip()
        status_label = QLabel(f"Статус: {status_text}")
        status_label.setFont(QFont("Times New Roman", 11))

        pickup_text = "Не указан"
        if order.pickup_point is not None:
            pickup_text = order.pickup_point.address
        pickup_label = QLabel(f"Пункт выдачи: {pickup_text}")
        pickup_label.setFont(QFont("Times New Roman", 11))
        pickup_label.setWordWrap(True)

        order_date_label = QLabel(
            f"Дата заказа: {order.order_date.strftime('%d.%m.%Y')}"
        )
        order_date_label.setFont(QFont("Times New Roman", 11))

        delivery_date_label = QLabel(
            f"Дата выдачи: {order.delivery_date.strftime('%d.%m.%Y')}"
        )
        delivery_date_label.setFont(QFont("Times New Roman", 11))

        customer_text = "Не указан"
        if order.user is not None:
            fio_parts = [order.user.surname, order.user.name]
            if order.user.patronymic:
                fio_parts.append(order.user.patronymic)
            customer_text = " ".join(fio_parts)
        customer_label = QLabel(f"Клиент: {customer_text}")
        customer_label.setFont(QFont("Times New Roman", 11))

        code_label = QLabel(f"Код получения: {order.pickup_code}")
        code_label.setFont(QFont("Times New Roman", 11))

        info_layout.addWidget(title_label)
        info_layout.addWidget(articles_label)
        info_layout.addWidget(status_label)
        info_layout.addWidget(pickup_label)
        info_layout.addWidget(order_date_label)
        info_layout.addWidget(delivery_date_label)
        info_layout.addWidget(customer_label)
        info_layout.addWidget(code_label)

        card_layout.addLayout(info_layout)

        if self.is_admin():
            buttons_layout = QVBoxLayout()
            buttons_layout.setSpacing(8)

            edit_button = QPushButton("Редактировать")
            edit_button.setFont(QFont("Times New Roman", 10))
            edit_button.setObjectName("SecondaryButton")
            edit_button.clicked.connect(
                lambda checked=False, current_order=order: self.open_edit_order_form(
                    current_order
                )
            )

            delete_button = QPushButton("Удалить")
            delete_button.setFont(QFont("Times New Roman", 10))
            delete_button.setObjectName("DangerButton")
            delete_button.clicked.connect(
                lambda checked=False, current_order=order: self.handle_delete_order(
                    current_order
                )
            )

            buttons_layout.addWidget(edit_button)
            buttons_layout.addWidget(delete_button)
            buttons_layout.addStretch()
            card_layout.addLayout(buttons_layout)

        card.setLayout(card_layout)
        return card

    def open_add_order_form(self) -> None:
        if self.order_form_window is None:
            self.order_form_window = OrderFormWindow(parent=self, order=None)
            self.order_form_window.show()
            self.order_form_window.raise_()
            self.order_form_window.activateWindow()
        else:
            if self.order_form_window.isMinimized():
                self.order_form_window.showNormal()
            self.order_form_window.show()
            self.order_form_window.raise_()
            self.order_form_window.activateWindow()

    def open_edit_order_form(self, order: Order) -> None:
        if self.order_form_window is None:
            self.order_form_window = OrderFormWindow(parent=self, order=order)
            self.order_form_window.show()
            self.order_form_window.raise_()
            self.order_form_window.activateWindow()
        else:
            QMessageBox.information(
                self,
                "Информация",
                "Окно редактирования заказа уже открыто."
            )
            if self.order_form_window.isMinimized():
                self.order_form_window.showNormal()
            self.order_form_window.show()
            self.order_form_window.raise_()
            self.order_form_window.activateWindow()

    def save_order_from_form(self, order: Order | None, data: dict) -> None:
        if order is None:
            create_order(data)
            QMessageBox.information(self, "Успех", "Заказ успешно добавлен.")
        else:
            update_order(order.id, data)
            QMessageBox.information(self, "Успех", "Заказ успешно обновлён.")

        self.load_orders()

    def handle_delete_order(self, order: Order) -> None:
        answer = QMessageBox.question(
            self,
            "Подтверждение",
            f"Удалить заказ №{order.id}?"
        )

        if answer != QMessageBox.StandardButton.Yes:
            return

        try:
            delete_order(order.id)
            QMessageBox.information(self, "Успех", "Заказ успешно удалён.")
            self.load_orders()
        except ValueError as error:
            QMessageBox.critical(self, "Ошибка", str(error))
        except Exception:
            QMessageBox.critical(self, "Ошибка", "Не удалось удалить заказ.")

    def closeEvent(self, event: QCloseEvent) -> None:
        if self.parent_window is not None and hasattr(
            self.parent_window,
            "orders_window"
        ):
            self.parent_window.orders_window = None

        super().closeEvent(event)
