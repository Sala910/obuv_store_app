from __future__ import annotations

from PySide6.QtCore import QDate, Qt
from PySide6.QtGui import QCloseEvent, QFont, QIcon
from PySide6.QtWidgets import (
    QComboBox,
    QDateEdit,
    QFormLayout,
    QHBoxLayout,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from app.models.order import Order
from app.services.order_service import get_order_reference_data
from app.services.order_service import serialize_order_items


class OrderFormWindow(QWidget):
    def __init__(
        self,
        parent: QWidget | None = None,
        order: Order | None = None,
    ) -> None:
        super().__init__(None)
        self.parent_window = parent
        self.order = order
        self.reference_data: dict[str, list] = {}

        self.init_ui()
        self.load_reference_data()
        self.fill_form()

    def init_ui(self) -> None:
        title = "Добавление заказа"
        if self.order is not None:
            title = "Редактирование заказа"

        self.setWindowTitle(title)
        self.setMinimumWidth(650)
        self.setWindowIcon(QIcon("app/resources/Icon.ico"))
        self.setWindowFlag(Qt.WindowType.Window, True)
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, True)
        self.setWindowModality(Qt.WindowModality.ApplicationModal)
        self.setStyleSheet(
            "QWidget { background-color: white; color: black; }"
            "QLineEdit, QComboBox, QDateEdit {"
            "background-color: white; color: black; border: 1px solid gray;"
            "padding: 6px; }"
            "QPushButton { padding: 6px 10px; }"
        )

        font = QFont("Times New Roman", 11)

        main_layout = QVBoxLayout()
        form_layout = QFormLayout()
        form_layout.setSpacing(10)

        self.articles_input = QLineEdit()
        self.articles_input.setFont(font)
        self.articles_input.setPlaceholderText("Например: А112Т4 x2, F635R4 x1")

        self.status_combo = QComboBox()
        self.status_combo.setFont(font)

        self.pickup_combo = QComboBox()
        self.pickup_combo.setFont(font)

        self.order_date_edit = QDateEdit()
        self.order_date_edit.setFont(font)
        self.order_date_edit.setCalendarPopup(True)
        self.order_date_edit.setDate(QDate.currentDate())
        self.order_date_edit.setDisplayFormat("dd.MM.yyyy")

        self.delivery_date_edit = QDateEdit()
        self.delivery_date_edit.setFont(font)
        self.delivery_date_edit.setCalendarPopup(True)
        self.delivery_date_edit.setDate(QDate.currentDate())
        self.delivery_date_edit.setDisplayFormat("dd.MM.yyyy")

        form_layout.addRow("Артикул(ы):", self.articles_input)
        form_layout.addRow("Статус заказа:", self.status_combo)
        form_layout.addRow("Адрес пункта выдачи:", self.pickup_combo)
        form_layout.addRow("Дата заказа:", self.order_date_edit)
        form_layout.addRow("Дата выдачи:", self.delivery_date_edit)

        self.save_button = QPushButton("Сохранить")
        self.save_button.setFont(font)
        self.save_button.clicked.connect(self.handle_save)

        self.cancel_button = QPushButton("Отмена")
        self.cancel_button.setFont(font)
        self.cancel_button.clicked.connect(self.close)

        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        buttons_layout.addWidget(self.save_button)
        buttons_layout.addWidget(self.cancel_button)

        main_layout.addLayout(form_layout)
        main_layout.addLayout(buttons_layout)
        self.setLayout(main_layout)

    def load_reference_data(self) -> None:
        self.reference_data = get_order_reference_data()
        self.fill_combo(self.status_combo, self.reference_data["statuses"], "name")
        self.fill_combo(self.pickup_combo, self.reference_data["pickup_points"], "address")

    def fill_combo(self, combo: QComboBox, items: list, text_attr: str) -> None:
        combo.clear()
        for item in items:
            combo.addItem(getattr(item, text_attr), item.id)

    def fill_form(self) -> None:
        if self.order is None:
            return

        self.articles_input.setText(serialize_order_items(self.order.items))
        self.set_combo_value(self.status_combo, self.order.status_id)
        self.set_combo_value(self.pickup_combo, self.order.pickup_point_id)
        self.order_date_edit.setDate(QDate(self.order.order_date))
        self.delivery_date_edit.setDate(QDate(self.order.delivery_date))

    def set_combo_value(self, combo: QComboBox, target_id: int) -> None:
        for index in range(combo.count()):
            if combo.itemData(index) == target_id:
                combo.setCurrentIndex(index)
                break

    def validate_form(self) -> None:
        if not self.articles_input.text().strip():
            raise ValueError("Укажите артикул товара.")
        if self.status_combo.currentData() is None:
            raise ValueError("Выберите статус заказа.")
        if self.pickup_combo.currentData() is None:
            raise ValueError("Выберите пункт выдачи.")

        order_date = self.order_date_edit.date().toPython()
        delivery_date = self.delivery_date_edit.date().toPython()
        if delivery_date < order_date:
            raise ValueError("Дата выдачи не может быть раньше даты заказа.")

    def build_data(self) -> dict:
        return {
            "articles_text": self.articles_input.text().strip(),
            "status_id": int(self.status_combo.currentData()),
            "pickup_point_id": int(self.pickup_combo.currentData()),
            "order_date": self.order_date_edit.date().toPython(),
            "delivery_date": self.delivery_date_edit.date().toPython(),
        }

    def handle_save(self) -> None:
        try:
            self.validate_form()
            data = self.build_data()
        except ValueError as error:
            QMessageBox.warning(self, "Предупреждение", str(error))
            return

        try:
            if self.parent_window is None or not hasattr(
                self.parent_window,
                "save_order_from_form"
            ):
                raise RuntimeError(
                    "Родительское окно не поддерживает сохранение заказа."
                )

            self.parent_window.save_order_from_form(self.order, data)
            self.close()
        except Exception as error:
            QMessageBox.critical(self, "Ошибка", str(error))

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self.raise_()
        self.activateWindow()
        self.center_relative_to_parent()

    def center_relative_to_parent(self) -> None:
        if self.parent_window is None:
            return

        parent_geometry = self.parent_window.frameGeometry()
        self_geometry = self.frameGeometry()
        center_point = parent_geometry.center()
        self_geometry.moveCenter(center_point)
        self.move(self_geometry.topLeft())

    def closeEvent(self, event: QCloseEvent) -> None:
        if self.parent_window is not None and hasattr(
            self.parent_window,
            "order_form_window"
        ):
            self.parent_window.order_form_window = None

        super().closeEvent(event)
