from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *


class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        MainWindow.setObjectName("MainWindow")
        MainWindow.resize(500, 400)
        MainWindow.setStyleSheet("""
            QMainWindow {
                background-color: #f5f5f5;
            }
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 10px;
                border-radius: 5px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QLineEdit {
                padding: 8px;
                border: 1px solid #ddd;
                border-radius: 4px;
                font-size: 14px;
            }
            QLabel {
                font-size: 14px;
            }
        """)

        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName("centralwidget")

        # Логотип
        self.label_logo = QLabel(self.centralwidget)
        self.label_logo.setGeometry(QRect(200, 30, 100, 100))
        self.label_logo.setText("")
        self.label_logo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Заголовок
        self.label_title = QLabel("ООО «Швейка»", self.centralwidget)
        self.label_title.setGeometry(QRect(150, 140, 200, 30))
        self.label_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label_title.setStyleSheet("font-size: 20px; font-weight: bold;")

        # Поля ввода
        self.lineEdit_login = QLineEdit(self.centralwidget)
        self.lineEdit_login.setGeometry(QRect(150, 190, 200, 35))
        self.lineEdit_login.setPlaceholderText("Логин")

        self.lineEdit_password = QLineEdit(self.centralwidget)
        self.lineEdit_password.setGeometry(QRect(150, 240, 200, 35))
        self.lineEdit_password.setPlaceholderText("Пароль")
        self.lineEdit_password.setEchoMode(QLineEdit.EchoMode.Password)

        # Кнопки
        self.pushButton_enter = QPushButton("Войти", self.centralwidget)
        self.pushButton_enter.setGeometry(QRect(150, 300, 95, 35))

        self.pushButton_guest = QPushButton("Гость", self.centralwidget)
        self.pushButton_guest.setGeometry(QRect(255, 300, 95, 35))

        MainWindow.setCentralWidget(self.centralwidget)