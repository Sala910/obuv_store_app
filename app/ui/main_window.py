from decimal import Decimal
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QIcon, QPixmap
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QVBoxLayout,
    QWidget
)

from app.models.product import Product
from app.models.user import User
from app.services.product_admin_service import create_product
from app.services.product_admin_service import delete_product
from app.services.product_admin_service import update_product
from app.services.product_service import get_all_products
from app.services.product_service import get_all_suppliers
from app.ui.orders_window import OrdersWindow
from app.ui.product_form_window import ProductFormWindow
from app.ui.style import APP_STYLE


class MainWindow(QMainWindow):
    def __init__(self, current_user: User | None = None, is_guest: bool = False) -> None:
        super().__init__()
        self.current_user = current_user
        self.is_guest = is_guest
        self.all_products: list[Product] = []
        self.product_form_window = None
        self.orders_window = None
        self.init_ui()

    def init_ui(self) -> None:
        self.setWindowTitle("Список товаров")
        self.setMinimumSize(1100, 700)
        self.setWindowIcon(QIcon("app/resources/Icon.ico"))
        self.setStyleSheet(APP_STYLE)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)

        header_layout = QHBoxLayout()

        logo_label = QLabel()
        logo_label.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )

        logo_pixmap = QPixmap("app/resources/Icon.png")
        if not logo_pixmap.isNull():
            logo_label.setPixmap(
                logo_pixmap.scaled(
                    70,
                    70,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation
                )
            )

        title_label = QLabel("Магазин обуви")
        title_label.setFont(QFont("Times New Roman", 20, QFont.Weight.Bold))

        user_info_label = QLabel(self.get_user_display_text())
        user_info_label.setFont(QFont("Times New Roman", 11))
        user_info_label.setAlignment(
            Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter
        )

        self.logout_button = QPushButton("Выйти")
        self.logout_button.setObjectName("NeutralButton")
        self.logout_button.setFont(QFont("Times New Roman", 11))
        self.logout_button.clicked.connect(self.handle_logout)

        header_layout.addWidget(logo_label)
        header_layout.addSpacing(10)
        header_layout.addWidget(title_label)
        header_layout.addStretch()
        header_layout.addWidget(user_info_label)
        header_layout.addWidget(self.logout_button)

        subtitle_label = QLabel("Список товаров")
        subtitle_label.setFont(QFont("Times New Roman", 14, QFont.Weight.Bold))

        filters_layout = QHBoxLayout()
        filters_panel = QFrame()
        filters_panel.setObjectName("SoftPanel")
        filters_panel_layout = QVBoxLayout()
        filters_panel_layout.setContentsMargins(16, 16, 16, 16)
        filters_panel_layout.setSpacing(10)
        filters_panel.setLayout(filters_panel_layout)
        filters_layout.setSpacing(10)

        search_label = QLabel("Поиск:")
        search_label.setFont(QFont("Times New Roman", 11))

        self.search_input = QLineEdit()
        self.search_input.setFont(QFont("Times New Roman", 11))
        self.search_input.setPlaceholderText("Введите текст для поиска")
        self.search_input.textChanged.connect(self.apply_filters)

        supplier_label = QLabel("Поставщик:")
        supplier_label.setFont(QFont("Times New Roman", 11))

        self.supplier_combo = QComboBox()
        self.supplier_combo.setFont(QFont("Times New Roman", 11))
        self.supplier_combo.currentIndexChanged.connect(self.apply_filters)

        sort_label = QLabel("Сортировка по остатку:")
        sort_label.setFont(QFont("Times New Roman", 11))

        self.sort_combo = QComboBox()
        self.sort_combo.setFont(QFont("Times New Roman", 11))
        self.sort_combo.addItem("Без сортировки")
        self.sort_combo.addItem("По возрастанию")
        self.sort_combo.addItem("По убыванию")
        self.sort_combo.currentIndexChanged.connect(self.apply_filters)

        filters_layout.addWidget(search_label)
        filters_layout.addWidget(self.search_input, 2)
        filters_layout.addWidget(supplier_label)
        filters_layout.addWidget(self.supplier_combo, 1)
        filters_layout.addWidget(sort_label)
        filters_layout.addWidget(self.sort_combo, 1)

        actions_layout = QHBoxLayout()
        actions_layout.setSpacing(10)

        self.orders_button = QPushButton("Заказы")
        self.orders_button.setFont(QFont("Times New Roman", 11))
        self.orders_button.setObjectName("SecondaryButton")
        self.orders_button.clicked.connect(self.open_orders_window)

        self.add_button = QPushButton("Добавить товар")
        self.add_button.setFont(QFont("Times New Roman", 11))
        self.add_button.setObjectName("SecondaryButton")
        self.add_button.clicked.connect(self.open_add_product_form)

        if self.can_view_orders():
            actions_layout.addWidget(self.orders_button)

        if self.is_admin():
            actions_layout.addWidget(self.add_button)

        if self.can_view_orders() or self.is_admin():
            actions_layout.addStretch()

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)

        self.products_container = QWidget()
        self.products_layout = QVBoxLayout()
        self.products_layout.setSpacing(12)
        self.products_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        self.products_container.setLayout(self.products_layout)
        scroll_area.setWidget(self.products_container)

        main_layout.addLayout(header_layout)
        main_layout.addWidget(subtitle_label)

        if self.can_use_product_filters():
            filters_panel_layout.addLayout(filters_layout)
            main_layout.addWidget(filters_panel)

        if self.can_view_orders() or self.is_admin():
            main_layout.addLayout(actions_layout)

        main_layout.addWidget(scroll_area)

        central_widget.setLayout(main_layout)

        self.load_suppliers()
        self.load_products()

    def is_admin(self) -> bool:
        result = False

        if self.current_user is not None and self.current_user.role is not None:
            result = self.current_user.role.name == "Администратор"

        return result

    def can_use_product_filters(self) -> bool:
        result = False

        if self.current_user is not None and self.current_user.role is not None:
            role_name = self.current_user.role.name
            result = role_name in ("Администратор", "Менеджер")

        return result

    def can_view_orders(self) -> bool:
        result = False

        if self.current_user is not None and self.current_user.role is not None:
            role_name = self.current_user.role.name
            result = role_name in ("Администратор", "Менеджер")

        return result

    def handle_logout(self) -> None:
        from app.ui.login_window import LoginWindow

        self.login_window = LoginWindow()
        self.login_window.show()
        self.close()

    def get_user_display_text(self) -> str:
        result = "Пользователь: Гость"

        if not self.is_guest and self.current_user is not None:
            fio_parts = [
                self.current_user.surname,
                self.current_user.name
            ]

            if self.current_user.patronymic:
                fio_parts.append(self.current_user.patronymic)

            role_name = "Неизвестно"
            if self.current_user.role is not None:
                role_name = self.current_user.role.name

            fio_text = " ".join(fio_parts)
            result = f"{fio_text} | Роль: {role_name}"

        return result

    def load_suppliers(self) -> None:
        if not self.can_use_product_filters():
            return

        self.supplier_combo.clear()
        self.supplier_combo.addItem("Все поставщики")

        suppliers = get_all_suppliers()
        for supplier in suppliers:
            self.supplier_combo.addItem(supplier.name)

    def load_products(self) -> None:
        self.all_products = get_all_products()
        self.apply_filters()

    def apply_filters(self) -> None:
        search_text = ""
        selected_supplier = "Все поставщики"
        selected_sort = "Без сортировки"

        if self.can_use_product_filters():
            search_text = self.search_input.text().strip().lower()
            selected_supplier = self.supplier_combo.currentText()
            selected_sort = self.sort_combo.currentText()

        filtered_products = []

        for product in self.all_products:
            if not self.matches_search(product, search_text):
                continue

            if not self.matches_supplier(product, selected_supplier):
                continue

            filtered_products.append(product)

        filtered_products = self.sort_products(filtered_products, selected_sort)
        self.render_products(filtered_products)

    def matches_search(self, product: Product, search_text: str) -> bool:
        result = True

        if search_text:
            search_fields = [
                product.article,
                product.name,
                product.description if product.description else "",
                product.category.name if product.category else "",
                product.manufacturer.name if product.manufacturer else "",
                product.supplier.name if product.supplier else "",
                product.unit.name if product.unit else "",
                str(product.price),
                str(product.stock_quantity),
                str(product.discount_percent)
            ]

            combined_text = " ".join(search_fields).lower()
            result = search_text in combined_text

        return result

    def matches_supplier(self, product: Product, selected_supplier: str) -> bool:
        result = True

        if selected_supplier != "Все поставщики":
            result = product.supplier is not None and product.supplier.name == selected_supplier

        return result

    def sort_products(self, products: list[Product], selected_sort: str) -> list[Product]:
        result = list(products)

        if selected_sort == "По возрастанию":
            result.sort(key=lambda item: item.stock_quantity)
        elif selected_sort == "По убыванию":
            result.sort(key=lambda item: item.stock_quantity, reverse=True)

        return result

    def render_products(self, products: list[Product]) -> None:
        while self.products_layout.count():
            item = self.products_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

        if not products:
            empty_label = QLabel("Товары не найдены")
            empty_label.setFont(QFont("Times New Roman", 12, QFont.Weight.Bold))
            empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.products_layout.addWidget(empty_label)
        else:
            for product in products:
                product_card = self.create_product_card(product)
                self.products_layout.addWidget(product_card)

    def create_product_card(self, product: Product) -> QFrame:
        card = QFrame()
        card.setObjectName("Card")
        card.setMinimumHeight(185)
        card.setStyleSheet(self.get_card_style(product))

        card_layout = QHBoxLayout()
        card_layout.setContentsMargins(16, 16, 16, 16)
        card_layout.setSpacing(14)

        image_label = QLabel()
        image_label.setFixedSize(150, 150)
        image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        image_label.setPixmap(self.get_product_pixmap(product.image_path))
        image_label.setStyleSheet(
            "background-color: #f8f8f8; border: 1px solid #d7d7d7; border-radius: 10px;"
        )

        info_layout = QVBoxLayout()
        info_layout.setSpacing(8)

        name_label = QLabel(f"{product.name}")
        name_label.setFont(QFont("Times New Roman", 15, QFont.Weight.Bold))
        name_label.setWordWrap(True)

        article_label = QLabel(f"Артикул: {product.article}")
        article_label.setFont(QFont("Times New Roman", 11))

        category_label = QLabel(f"Категория: {product.category.name}")
        category_label.setFont(QFont("Times New Roman", 11))

        manufacturer_label = QLabel(f"Производитель: {product.manufacturer.name}")
        manufacturer_label.setFont(QFont("Times New Roman", 11))

        supplier_label = QLabel(f"Поставщик: {product.supplier.name}")
        supplier_label.setFont(QFont("Times New Roman", 11))

        unit_label = QLabel(f"Единица измерения: {product.unit.name}")
        unit_label.setFont(QFont("Times New Roman", 11))

        stock_label = QLabel(f"Количество на складе: {product.stock_quantity}")
        stock_label.setFont(QFont("Times New Roman", 11))

        discount_label = QLabel(f"Скидка: {self.format_number(product.discount_percent)} %")
        discount_label.setFont(QFont("Times New Roman", 11))

        description_text = "Описание: "
        if product.description:
            description_text += product.description
        else:
            description_text += "Нет описания"

        description_label = QLabel(description_text)
        description_label.setFont(QFont("Times New Roman", 11))
        description_label.setWordWrap(True)

        price_layout = QHBoxLayout()
        price_layout.setSpacing(12)

        old_price, new_price = self.calculate_prices(
            product.price,
            product.discount_percent
        )

        if self.has_discount(product.discount_percent):
            old_price_label = QLabel(
                f"<span style='color:red; text-decoration: line-through;'>"
                f"{self.format_number(old_price)} руб."
                f"</span>"
            )
            old_price_label.setFont(QFont("Times New Roman", 11))

            new_price_label = QLabel(f"Цена: {self.format_number(new_price)} руб.")
            new_price_label.setFont(QFont("Times New Roman", 12, QFont.Weight.Bold))

            price_layout.addWidget(old_price_label)
            price_layout.addWidget(new_price_label)
        else:
            price_label = QLabel(f"Цена: {self.format_number(old_price)} руб.")
            price_label.setFont(QFont("Times New Roman", 12, QFont.Weight.Bold))
            price_layout.addWidget(price_label)

        price_layout.addStretch()

        info_layout.addWidget(name_label)
        info_layout.addWidget(article_label)
        info_layout.addWidget(category_label)
        info_layout.addWidget(manufacturer_label)
        info_layout.addWidget(supplier_label)
        info_layout.addWidget(unit_label)
        info_layout.addWidget(stock_label)
        info_layout.addWidget(discount_label)
        info_layout.addLayout(price_layout)
        info_layout.addWidget(description_label)

        card_layout.addWidget(image_label)
        card_layout.addLayout(info_layout)

        if self.is_admin():
            admin_buttons_layout = QVBoxLayout()
            admin_buttons_layout.setSpacing(8)

            edit_button = QPushButton("Редактировать")
            edit_button.setFont(QFont("Times New Roman", 10))
            edit_button.setObjectName("SecondaryButton")
            edit_button.clicked.connect(
                lambda checked=False, current_product=product: self.open_edit_product_form(
                    current_product
                )
            )

            delete_button = QPushButton("Удалить")
            delete_button.setFont(QFont("Times New Roman", 10))
            delete_button.setObjectName("DangerButton")
            delete_button.clicked.connect(
                lambda checked=False, current_product=product: self.handle_delete_product(
                    current_product
                )
            )

            admin_buttons_layout.addWidget(edit_button)
            admin_buttons_layout.addWidget(delete_button)
            admin_buttons_layout.addStretch()

            card_layout.addLayout(admin_buttons_layout)

        card.setLayout(card_layout)
        return card

    def open_add_product_form(self) -> None:
        if self.product_form_window is None:
            self.product_form_window = ProductFormWindow(parent=self, product=None)
            self.product_form_window.show()
        else:
            self.product_form_window.activateWindow()
            self.product_form_window.raise_()

    def open_edit_product_form(self, product: Product) -> None:
        if self.product_form_window is None:
            self.product_form_window = ProductFormWindow(parent=self, product=product)
            self.product_form_window.show()
        else:
            QMessageBox.information(
                self,
                "Информация",
                "Окно редактирования уже открыто."
            )
            self.product_form_window.activateWindow()
            self.product_form_window.raise_()

    def open_orders_window(self) -> None:
        if self.orders_window is None:
            self.orders_window = OrdersWindow(
                current_user=self.current_user,
                parent=self
            )
            self.orders_window.show()
            self.orders_window.raise_()
            self.orders_window.activateWindow()
        else:
            if self.orders_window.isMinimized():
                self.orders_window.showNormal()
            self.orders_window.show()
            self.orders_window.raise_()
            self.orders_window.activateWindow()

    def save_product_from_form(self, product: Product | None, data: dict) -> None:
        if product is None:
            create_product(data)
            QMessageBox.information(self, "Успех", "Товар успешно добавлен.")
        else:
            update_product(product.id, data)
            QMessageBox.information(self, "Успех", "Товар успешно обновлён.")

        self.load_suppliers()
        self.load_products()

    def handle_delete_product(self, product: Product) -> None:
        answer = QMessageBox.question(
            self,
            "Подтверждение",
            f"Удалить товар '{product.name}'?"
        )

        if answer == QMessageBox.StandardButton.Yes:
            try:
                delete_product(product.id)
                QMessageBox.information(self, "Успех", "Товар успешно удалён.")
                self.load_suppliers()
                self.load_products()
            except ValueError as error:
                QMessageBox.critical(self, "Ошибка", str(error))
            except Exception:
                QMessageBox.critical(
                    self,
                    "Ошибка",
                    "Не удалось удалить товар."
                )

    def get_product_pixmap(self, image_path: str | None) -> QPixmap:
        fallback_path = Path("app/resources/picture.png")
        final_path = fallback_path

        if image_path:
            candidate = Path(image_path)
            if candidate.exists():
                final_path = candidate

        pixmap = QPixmap(str(final_path))

        if pixmap.isNull():
            pixmap = QPixmap(140, 140)
            pixmap.fill(Qt.GlobalColor.lightGray)
        else:
            pixmap = pixmap.scaled(
                140,
                140,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation
            )

        return pixmap

    def get_card_style(self, product: Product) -> str:
        background_color = "#FFFFFF"
        text_color = "#1f1f1f"
        border_color = "#d7d7d7"

        if product.stock_quantity == 0:
            background_color = "#87CEFA"
            border_color = "#63b7e6"
        elif self.discount_more_than_15(product.discount_percent):
            background_color = "#2E8B57"
            text_color = "#FFFFFF"
            border_color = "#1f6d49"

        style = (
            "QFrame#Card {"
            f"background-color: {background_color};"
            f"color: {text_color};"
            f"border: 1px solid {border_color};"
            "border-radius: 14px;"
            "}"
            "QLabel {"
            f"color: {text_color};"
            "background-color: transparent;"
            "border: none;"
            "}"
        )

        return style

    def has_discount(self, discount_percent) -> bool:
        result = False

        if Decimal(str(discount_percent)) > Decimal("0"):
            result = True

        return result

    def discount_more_than_15(self, discount_percent) -> bool:
        result = False

        if Decimal(str(discount_percent)) > Decimal("15"):
            result = True

        return result

    def calculate_prices(self, price, discount_percent) -> tuple[Decimal, Decimal]:
        original_price = Decimal(str(price))
        discount = Decimal(str(discount_percent))
        discount_value = original_price * discount / Decimal("100")
        final_price = original_price - discount_value

        return original_price, final_price

    def format_number(self, value) -> str:
        decimal_value = Decimal(str(value))
        return f"{decimal_value:.2f}"
