from __future__ import annotations

import uuid
from decimal import Decimal, InvalidOperation
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QCloseEvent, QFont, QIcon, QImage, QPainter
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMessageBox,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from app.models.product import Product
from app.services.product_admin_service import generate_next_article
from app.services.product_admin_service import generate_next_product_id
from app.services.product_admin_service import get_reference_data
from app.ui.style import APP_STYLE


class ProductFormWindow(QWidget):
    def __init__(
        self,
        parent: QWidget | None = None,
        product: Product | None = None,
    ) -> None:
        super().__init__(None)
        self.parent_window = parent
        self.product = product
        self.reference_data: dict[str, list] = {}
        self.resources_dir = Path("app/resources")
        self.placeholder_path = str(self.resources_dir / "picture.png")

        self.init_ui()
        self.load_reference_data()
        self.fill_form()

    def showEvent(self, event) -> None:
        super().showEvent(event)
        self.raise_()
        self.activateWindow()
        self.center_relative_to_parent()

    def center_relative_to_parent(self) -> None:
        if self.parent_window is not None:
            parent_geometry = self.parent_window.frameGeometry()
            self_geometry = self.frameGeometry()
            center_point = parent_geometry.center()
            self_geometry.moveCenter(center_point)
            self.move(self_geometry.topLeft())

    def init_ui(self) -> None:
        title = "Добавление товара"
        if self.product is not None:
            title = "Редактирование товара"

        self.setWindowTitle(title)
        self.setMinimumSize(760, 620)
        self.setWindowIcon(QIcon("app/resources/Icon.ico"))
        self.setWindowFlag(Qt.WindowType.Window, True)
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, True)
        self.setWindowModality(Qt.WindowModality.ApplicationModal)
        self.setStyleSheet(APP_STYLE)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(12)

        card = QWidget()
        card.setObjectName("Card")

        card_layout = QVBoxLayout()
        card_layout.setContentsMargins(18, 18, 18, 18)
        card_layout.setSpacing(12)

        form_layout = QFormLayout()
        form_layout.setSpacing(12)
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignLeft)

        font = QFont("Times New Roman", 11)

        self.id_label = QLabel("ID товара:")
        self.id_label.setFont(font)
        self.id_input = QLineEdit()
        self.id_input.setFont(font)
        self.id_input.setReadOnly(True)

        self.article_input = QLineEdit()
        self.article_input.setFont(font)

        self.name_input = QLineEdit()
        self.name_input.setFont(font)

        self.description_input = QTextEdit()
        self.description_input.setFont(font)
        self.description_input.setFixedHeight(100)

        self.image_input = QLineEdit()
        self.image_input.setFont(font)
        self.image_input.setReadOnly(True)
        self.image_input.setPlaceholderText("Файл изображения")

        self.image_button = QPushButton("Выбрать изображение")
        self.image_button.setFont(font)
        self.image_button.setObjectName("SecondaryButton")
        self.image_button.clicked.connect(self.choose_image)

        image_layout = QHBoxLayout()
        image_layout.addWidget(self.image_input)
        image_layout.addWidget(self.image_button)

        self.category_combo = QComboBox()
        self.category_combo.setFont(font)

        self.manufacturer_combo = QComboBox()
        self.manufacturer_combo.setFont(font)

        self.supplier_combo = QComboBox()
        self.supplier_combo.setFont(font)

        self.unit_combo = QComboBox()
        self.unit_combo.setFont(font)

        self.price_input = QLineEdit()
        self.price_input.setFont(font)

        self.stock_input = QLineEdit()
        self.stock_input.setFont(font)

        self.discount_input = QLineEdit()
        self.discount_input.setFont(font)

        form_layout.addRow(self.id_label, self.id_input)
        form_layout.addRow("Артикул:", self.article_input)
        form_layout.addRow("Название:", self.name_input)
        form_layout.addRow("Описание:", self.description_input)
        form_layout.addRow("Изображение:", image_layout)
        form_layout.addRow("Категория:", self.category_combo)
        form_layout.addRow("Производитель:", self.manufacturer_combo)
        form_layout.addRow("Поставщик:", self.supplier_combo)
        form_layout.addRow("Единица измерения:", self.unit_combo)
        form_layout.addRow("Цена:", self.price_input)
        form_layout.addRow("Количество на складе:", self.stock_input)
        form_layout.addRow("Скидка (%):", self.discount_input)

        hint_label = QLabel(
            "Изображение сохраняется в папку приложения и приводится к размеру 300×200 px."
        )
        hint_label.setFont(QFont("Times New Roman", 10))
        hint_label.setWordWrap(True)

        self.save_button = QPushButton("Сохранить")
        self.save_button.setFont(font)
        self.save_button.clicked.connect(self.handle_save)

        self.cancel_button = QPushButton("Отмена")
        self.cancel_button.setFont(font)
        self.cancel_button.setObjectName("NeutralButton")
        self.cancel_button.clicked.connect(self.close)

        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(10)
        buttons_layout.addStretch()
        buttons_layout.addWidget(self.save_button)
        buttons_layout.addWidget(self.cancel_button)

        card_layout.addLayout(form_layout)
        card_layout.addWidget(hint_label)
        card_layout.addLayout(buttons_layout)

        card.setLayout(card_layout)

        main_layout.addWidget(card)
        self.setLayout(main_layout)

    def load_reference_data(self) -> None:
        self.reference_data = get_reference_data()
        self.fill_combo(self.category_combo, self.reference_data["categories"])
        self.fill_combo(
            self.manufacturer_combo,
            self.reference_data["manufacturers"],
        )
        self.fill_combo(self.supplier_combo, self.reference_data["suppliers"])
        self.fill_combo(self.unit_combo, self.reference_data["units"])

    def fill_combo(self, combo: QComboBox, items: list) -> None:
        combo.clear()
        for item in items:
            combo.addItem(item.name, item.id)

    def fill_form(self) -> None:
        if self.product is None:
            self.id_label.hide()
            self.id_input.hide()
            self.id_input.setText(str(generate_next_product_id()))
            self.article_input.setText(generate_next_article())
            self.image_input.setText(self.placeholder_path)
            self.discount_input.setText("0")
            self.stock_input.setText("0")
            return

        self.id_input.setText(str(self.product.id))
        self.article_input.setText(self.product.article)
        self.name_input.setText(self.product.name)
        self.description_input.setPlainText(self.product.description or "")
        self.image_input.setText(self.product.image_path or self.placeholder_path)
        self.price_input.setText(str(self.product.price))
        self.stock_input.setText(str(self.product.stock_quantity))
        self.discount_input.setText(str(self.product.discount_percent))

        self.set_combo_value(self.category_combo, self.product.category_id)
        self.set_combo_value(self.manufacturer_combo, self.product.manufacturer_id)
        self.set_combo_value(self.supplier_combo, self.product.supplier_id)
        self.set_combo_value(self.unit_combo, self.product.unit_id)

    def set_combo_value(self, combo: QComboBox, target_id: int) -> None:
        for index in range(combo.count()):
            if combo.itemData(index) == target_id:
                combo.setCurrentIndex(index)
                return

    def choose_image(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Выберите изображение",
            "",
            "Images (*.png *.jpg *.jpeg *.bmp)",
        )
        if file_path:
            self.image_input.setText(file_path)

    def validate_form(self) -> None:
        if not self.article_input.text().strip():
            raise ValueError("Артикул обязателен.")
        if not self.name_input.text().strip():
            raise ValueError("Название товара обязательно.")
        if self.category_combo.currentData() is None:
            raise ValueError("Выберите категорию.")
        if self.manufacturer_combo.currentData() is None:
            raise ValueError("Выберите производителя.")
        if self.supplier_combo.currentData() is None:
            raise ValueError("Выберите поставщика.")
        if self.unit_combo.currentData() is None:
            raise ValueError("Выберите единицу измерения.")

        price = self.parse_decimal(self.price_input.text().strip(), "Цена")
        discount = self.parse_decimal(
            self.discount_input.text().strip() or "0",
            "Скидка",
        )
        stock = self.parse_int(self.stock_input.text().strip(), "Количество")

        if price < Decimal("0"):
            raise ValueError("Цена не может быть отрицательной.")
        if stock < 0:
            raise ValueError("Количество не может быть меньше 0.")
        if discount < Decimal("0") or discount > Decimal("100"):
            raise ValueError("Скидка должна быть в диапазоне от 0 до 100.")

    def parse_decimal(self, value: str, field_name: str) -> Decimal:
        normalized = value.replace(",", ".")
        try:
            result = Decimal(normalized)
        except InvalidOperation as error:
            raise ValueError(
                f"Поле '{field_name}' должно быть числом."
            ) from error

        return result

    def parse_int(self, value: str, field_name: str) -> int:
        try:
            result = int(value)
        except ValueError as error:
            raise ValueError(
                f"Поле '{field_name}' должно быть целым числом."
            ) from error

        return result

    def build_data(self) -> dict:
        image_path, copied = self.prepare_image_path()

        return {
            "article": self.article_input.text().strip(),
            "name": self.name_input.text().strip(),
            "description": self.description_input.toPlainText().strip() or None,
            "image_path": image_path,
            "category_id": int(self.category_combo.currentData()),
            "manufacturer_id": int(self.manufacturer_combo.currentData()),
            "supplier_id": int(self.supplier_combo.currentData()),
            "unit_id": int(self.unit_combo.currentData()),
            "price": self.parse_decimal(self.price_input.text().strip(), "Цена"),
            "stock_quantity": self.parse_int(
                self.stock_input.text().strip(),
                "Количество",
            ),
            "discount_percent": self.parse_decimal(
                self.discount_input.text().strip() or "0",
                "Скидка",
            ),
            "_copied_image": copied,
        }

    def prepare_image_path(self) -> tuple[str, bool]:
        source_text = self.image_input.text().strip()

        if not source_text:
            return self.placeholder_path, False

        source_path = Path(source_text)
        if not source_path.exists():
            return self.placeholder_path, False

        try:
            source_path.resolve().relative_to(self.resources_dir.resolve())
            if source_path.name.lower() == "picture.png":
                return str(source_path), False
            return str(source_path), False
        except ValueError:
            pass

        self.resources_dir.mkdir(parents=True, exist_ok=True)
        new_name = f"{uuid.uuid4().hex}.png"
        destination = self.resources_dir / new_name
        self.resize_and_save_image(source_path, destination)
        return str(destination), True

    def resize_and_save_image(self, source_path: Path, destination: Path) -> None:
        image = QImage(str(source_path))
        if image.isNull():
            raise ValueError("Не удалось загрузить выбранное изображение.")

        scaled_image = image.scaled(
            300,
            200,
            Qt.AspectRatioMode.KeepAspectRatio,
            Qt.TransformationMode.SmoothTransformation,
        )

        canvas = QImage(300, 200, QImage.Format.Format_RGB32)
        canvas.fill(Qt.GlobalColor.white)

        painter = QPainter(canvas)
        x_position = (300 - scaled_image.width()) // 2
        y_position = (200 - scaled_image.height()) // 2
        painter.drawImage(x_position, y_position, scaled_image)
        painter.end()

        if not canvas.save(str(destination), "PNG"):
            raise ValueError("Не удалось сохранить изображение товара.")

    def remove_replaced_image(self, new_image_path: str) -> None:
        if self.product is None or not self.product.image_path:
            return

        old_path = Path(self.product.image_path)
        if str(old_path) == new_image_path:
            return
        if old_path.name.lower() == "picture.png":
            return
        if old_path.exists():
            old_path.unlink(missing_ok=True)

    def handle_save(self) -> None:
        try:
            self.validate_form()
            data = self.build_data()
            copied_image = data.pop("_copied_image")
        except ValueError as error:
            QMessageBox.warning(self, "Предупреждение", str(error))
            return

        parent = self.parent()

        try:
            if parent is None or not hasattr(parent, "save_product_from_form"):
                raise RuntimeError(
                    "Родительское окно не поддерживает сохранение товара."
                )

            parent.save_product_from_form(self.product, data)
            self.remove_replaced_image(data["image_path"])
            self.close()
        except Exception as error:
            if copied_image:
                Path(data["image_path"]).unlink(missing_ok=True)
            QMessageBox.critical(self, "Ошибка", str(error))

    def closeEvent(self, event: QCloseEvent) -> None:
        if self.parent_window is not None and hasattr(self.parent_window, "product_form_window"):
            self.parent_window.product_form_window = None
        super().closeEvent(event)
