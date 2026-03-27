APP_STYLE = """
QMainWindow, QWidget {
    background-color: #FFFFFF;
    color: #1f1f1f;
    font-family: "Times New Roman";
}

QLabel {
    color: #1f1f1f;
    background-color: transparent;
    font-family: "Times New Roman";
}

QFrame#Card {
    background-color: #FFFFFF;
    border: 1px solid #d7d7d7;
    border-radius: 14px;
}

QFrame#SoftPanel {
    background-color: #F6FFF6;
    border: 1px solid #d7ead7;
    border-radius: 14px;
}

QLineEdit, QTextEdit, QComboBox, QDateEdit {
    background-color: #FFFFFF;
    color: #1f1f1f;
    border: 1px solid #b8cbb8;
    border-radius: 8px;
    padding: 8px 10px;
    min-height: 18px;
    selection-background-color: #00FA9A;
}

QLineEdit:focus, QTextEdit:focus, QComboBox:focus, QDateEdit:focus {
    border: 2px solid #00FA9A;
}

QPushButton {
    background-color: #00FA9A;
    color: #0f2b1f;
    border: 1px solid #36b37e;
    border-radius: 10px;
    padding: 8px 14px;
    font-family: "Times New Roman";
    font-size: 11pt;
    font-weight: bold;
}

QPushButton:hover {
    background-color: #42ffc0;
}

QPushButton:pressed {
    background-color: #00d884;
}

QPushButton#SecondaryButton {
    background-color: #7FFF00;
    border: 1px solid #67cc00;
    color: #163300;
}

QPushButton#DangerButton {
    background-color: #ffd9d9;
    border: 1px solid #d66a6a;
    color: #7a1f1f;
}

QPushButton#NeutralButton {
    background-color: #f3f3f3;
    border: 1px solid #c8c8c8;
    color: #333333;
}

QScrollArea {
    border: none;
    background-color: #FFFFFF;
}

QComboBox::drop-down {
    border: none;
    width: 24px;
}

QMessageBox {
    background-color: white;
}

QStatusBar {
    background-color: #F6FFF6;
    color: #1f1f1f;
}
"""
