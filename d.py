import sys
import os
import pymysql
import shutil
import random
from PyQt6 import QtWidgets,QtGui,QtCore
from PyQt6.QtWidgets import *
from PyQt6.QtGui import *
from PyQt6.QtCore import *

from Auth_interf import *
from win_one import *
from win_two import *
from win_3 import *
from database import *

class AuthWindow(QMainWindow,Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.db = Datbase()
        pix = QPixmap("images/Icon.png")
        if not pix.isNull():
            self.label_logo.setPixmap(pix.scaled(50,50))
        self.pushButton_enter.clicked.connect(self.login)
        self.pushButton_guest.clicked.connect(self.guest)
    def login(self):
        login = self.lineEdit_login.text()
        password = self.lineEdit_password.text()
        if not login or not password:
            QMessageBox.warning(self, "ошибка" , "введите логин пароль")
        user = self.db.select_one("select * from users where user_login = %s and user_password = %s ", (login,password))
        if user:
            self.win1 = MainWindow(user)
            self.win1.show()
            self.close()
        else:
            QMessageBox.warning(self, "ошибка", "не правильный логин или пароль")
    def guest(self):
        guest = {
        'id_user' : 0,
        'id_user_role' : 0,
        'lastname_user' :"гость",
        'name_user': '',
        'middlename_user': '',
        'user_login': '',
       'user_password': '',

        }
        if guest:
            self.win1 = MainWindow(guest)
            self.win1.show()
            self.close()

class MainWindow(QMainWindow, Ui_MainWindow1):
    def __init__(self, user):
        super().__init__()
        self.setupUi(self)
        self.db = Datbase()
        self.user = user
        self.role = user.get('id_user_role', 0)
        pix = QPixmap("images/Icon.png")
        if not pix.isNull():
            self.label_logo.setPixmap(pix.scaled(50, 50))
        if self.role == 0:
            self.label.setText("<b>Вы вoшли как гость</b>")
        else:
            self.label.setText(f"<b>Вы вoшли как </b> {user.get('lastname_user')} {user.get('name_user')}")
        self.comboBox.addItem('все категории', None)
        for cat in self.db.select("select * from pr_category"):
            self.comboBox.addItem(cat['name_pr_category'],cat['id_pr_category'])
        self.comboBox_2.addItems(["названия а-я", "названия я-а", "цена по возрастанию","цена по убыванию"])
        self.pushButton_2.clicked.connect(self.exit)
        self.lineEdit.textChanged.connect(self.load_products)
        self.comboBox.currentIndexChanged.connect(self.load_products)
        self.comboBox_2.currentIndexChanged.connect(self.load_products)
        self.load_products()
    def exit(self):
        self.win1 = AuthWindow()
        self.win1.show()
        self.close()
    def load_products(self):
        self.listWidget_pr.clear()
        sql = """
        select products.id_pr, products.pr_name, products.pr_price, products.discount, products.pr_desciption, products.count_on_sklad,
        manufac.manuc_name, pr_category.name_pr_category, suppliers.supplier_name, products.photo_name from products
        join pr_category on products.id_pr_category = pr_category.id_pr_category
        join  manufac on products.id_manuc = manufac.id_manuc
        join suppliers on products.id_supplier = suppliers.id_supplier
        where 1 = 1
        """
        params = []
        search = self.lineEdit.text()
        if search:
            sql += " and products.pr_name like %s"
            params.append(f"%{search}%")

        filter_combo = self.comboBox.currentData()
        if filter_combo:
            sql += " and  pr_category.id_pr_category = %s"
            params.append(filter_combo)
        sort = self.comboBox_2.currentIndex()
        if sort == 0:
            sql += " order by products.pr_name asc"
        elif sort == 1:
            sql += " order by products.pr_name desc"
        elif sort == 2:
            sql += " order by products.pr_price asc"
        elif sort == 3:
            sql += " order by products.pr_price desc"

        products = self.db.select(sql, params)
        for p in products:
            item = QListWidgetItem()
            item.setSizeHint(QSize(200,190))
            item.setData(Qt.ItemDataRole.UserRole, p["id_pr"])
            widget = QWidget()
            if p['count_on_sklad'] == 0:
                widget.setStyleSheet("background-color: rgb(254, 255, 146);")
            if p['discount'] > 15:
                widget.setStyleSheet("background-color: rgb(242, 52, 255);")
            lauot = QHBoxLayout(widget)
            photo = QLabel()
            pix = QPixmap(f"images/{p.get("photo_name", "picture.png")}")
            if  pix.isNull():
                pix = QPixmap("images/picture.png")
            photo.setPixmap(pix.scaled(100, 100))
            lauot.addWidget(photo, 0)
            text = f"""
             <b>Категория:</b> {p['name_pr_category']}<br>
              <b>Наименование:</b> {p['pr_name']}<br>
              <b>Описание:</b> {p.get('pr_desciption', '')[:50]}...<br>
              <b>Производитель:</b> {p.get('name_maker', '')}<br>
              <b>Поставщик:</b> {p.get('supplier_name', '')}<br>
               <b>Цена:</b> {p.get('pr_price', '')}<br>
               <b>Единица измерения:</b> шт.<br>
               <b>Количество:</b> {p['count_on_sklad']} шт.<br>
                                    """

            info = QLabel(text)
            info.setWordWrap(True)

            lauot.addWidget(info, 1)
            disc = p.get('discount', '')
            if disc > 0:
                dl = QLabel(f"<b>Скидка</b><br>{disc}%")
                dl.setFixedWidth(70)
                lauot.addWidget(dl, 0)

            self.listWidget_pr.addItem(item)
            self.listWidget_pr.setItemWidget(item, widget)






if __name__ == "__main__":
    import sys
    app = QApplication(sys.argv)
    win = AuthWindow()
    win.show()
    sys.exit(app.exec())