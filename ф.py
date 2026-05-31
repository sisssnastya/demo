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

class AuthWindow(QMainWindow, Ui_MainWindow):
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
        passw = self.lineEdit_password.text()
        user = self.db.select_one("select*from users where user_login = %s and user_password = %s",(login,passw))
        if user:
            self.win1 = MainWindow(user)
            self.win1.show()
            self.close()
    def guest(self):
        guest ={
            'id_user' : 0,
            'id_user_role' : 0,
            'lastname_user' : 'гость',
            'name_user' : '',
            'middlename_user' : '',
            'user_login' : '',
            'user_password': '',

        }
        if guest:
            self.win1 = MainWindow(guest)
            self.win1.show()
            self.close()
class MainWindow(QMainWindow,Ui_MainWindow1):
    def __init__(self, user):
        super().__init__()
        self.setupUi(self)
        self.db = Datbase()
        self.user = user
        self.role = user.get('id_user_role', 0)

        pix = QPixmap("images/Icon.png")
        if not pix.isNull():
            self.label_logo.setPixmap(pix.scaled(70, 70))
        if self.role == 0:
            self.label.setText("<b>Вы вошли как Гость</b>")
        else:
            self.label.setText(f"Вы вошли как:{user.get('lastname_user' ) } {user.get('name_user' ) } ")
        self.pushButton_2.clicked.connect(self.exit)
        self.comboBox.addItem("все поcтавщики" ,0)
        for sip in self.db.select("select * from suppliers "):
            self.comboBox.addItem(sip["supplier_name"], sip["id_supplier"])
        self.comboBox_2.addItems(["цена по возрастанию", "цена по убыванию"])
        self.lineEdit.textChanged.connect(self.load_products)
        self.comboBox.currentIndexChanged.connect(self.load_products)
        self.comboBox_2.currentIndexChanged.connect(self.load_products)
        self.pushButton.clicked.connect(self.reset_filter)
        self.pushButton_add.clicked.connect(self.add_product)
        self.pushButton_eddit.clicked.connect(self.eddit_product)

        self.load_products()
        for btn in [self.pushButton_add, self.pushButton_orders, self.pushButton_del, self.pushButton_eddit,self.pushButton,
                    self.comboBox,self.comboBox_2, self.lineEdit]:
            btn.hide()
        if self.role == 1:
            for btn in [self.pushButton_add, self.pushButton_orders, self.pushButton_del, self.pushButton_eddit,
                        self.pushButton,
                        self.comboBox, self.comboBox_2, self.lineEdit]:
                btn.show()
        elif self.role == 2:
            for btn in [self.pushButton_orders,
                        self.pushButton,
                        self.comboBox, self.comboBox_2, self.lineEdit]:
                btn.show()
    def exit(self):
        self.win = AuthWindow()
        self.win.show()
        self.close()
    def reset_filter(self):
        self.lineEdit.clear()
        self.comboBox.setCurrentIndex(0)
        self.comboBox_2.setCurrentIndex(0)
        self.load_products()
    def load_products(self):
        self.listWidget_pr.clear()
        sql = """
        select products.id_pr, products.pr_name, products.pr_price, products.discount, products.pr_desciption, products.count_on_sklad,products.photo_name,
         manufac.manuc_name, pr_category.name_pr_category, suppliers.supplier_name from products
         join pr_category on products.id_pr_category = pr_category.id_pr_category
         join  manufac on products.id_manuc = manufac.id_manuc
        join suppliers on products.id_supplier = suppliers.id_supplier
         where 1 = 1
 
        """
        params = []
        search = self.lineEdit.text()
        if search:
            sql += "and products.pr_name like %s"
            params.append(f"%{search}%")

        filter_combo = self.comboBox.currentData()
        if filter_combo:
            sql += "and suppliers.id_supplier = %s"
            params.append(filter_combo)
        sort = self.comboBox_2.currentIndex()
        if sort == 0:
            sql += "order by products.pr_price asc"
        elif sort == 1:
            sql += "order by products.pr_price desc"

        products = self.db.select(sql, params)
        for p in products:
            item = QListWidgetItem()
            item.setSizeHint(QSize(250,190))
            item.setData(Qt.ItemDataRole.UserRole, p['id_pr'])
            widget = QWidget()
            if p['count_on_sklad'] == 0:
                widget.setStyleSheet("background-color: rgb(254, 255, 146);")
            if p['discount'] > 15:
                widget.setStyleSheet("background-color: rgb(242, 52, 255);")
            layout = QHBoxLayout(widget)
            photo = QLabel()
            pix = QPixmap(f"images/{p.get('photo_name', 'picture.png')}")
            if pix.isNull():
                pix = QPixmap("images/picture.png")
            photo.setPixmap(pix.scaled(100, 100))
            layout.addWidget(photo)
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
            layout.addWidget(info)
            disc = p.get('discount', '')
            if disc > 0:
                dl = QLabel(f"<b>Скидка</b><br>{disc}%")
                dl.setFixedWidth(70)
                layout.addWidget(dl)

            self.listWidget_pr.addItem(item)
            self.listWidget_pr.setItemWidget(item, widget)
    def add_product(self):
        dialog = QDialog(self)
        ui = Ui_Form()
        ui.setupUi(dialog)
        pix = QPixmap("images/Icon.png")
        if not pix.isNull():
            ui.label_logo.setPixmap(pix.scaled(50, 50))
        for sip in self.db.select("select * from suppliers "):
            ui.comboBox_sip.addItem(sip["supplier_name"], sip["id_supplier"])
        for cat in self.db.select("select * from pr_category "):
            ui.comboBox_cat.addItem(cat["name_pr_category"], cat["id_pr_category"])
        for man in self.db.select("select * from manufac "):
            ui.comboBox_manif.addItem(man["manuc_name"], man["id_manuc"])

        def save():
            self.db.execute("""insert into products 
                            (articl_pr, pr_name, count_name, pr_price, id_supplier, 
                             id_manuc, id_pr_category, discount, count_on_sklad, 
                             pr_desciption, photo_name) 
                            values (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                            (f"ART{random.randint(1000, 9999)}", ui.lineEdit_name.text(), 'шт.', float(ui.lineEdit_price.text()),
                             ui.comboBox_sip.currentData(), ui.comboBox_manif.currentData(),
                             ui.comboBox_cat.currentData(), float(ui.lineEdit_5.text()), int(ui.lineEdit_count.text()),
                             ui.lineEdit_desc.text(), "picture.png"))
            dialog.accept()
            self.load_products()
        def cancel():
            dialog.reject()

        ui.pushButton.clicked.connect(save)
        ui.pushButton_3.clicked.connect(cancel)
        dialog.exec()

    def eddit_product(self):
        item = self.listWidget_pr.currentItem()
        if not item:
            QMessageBox.warning(self, "Ошибка", "Выберите товар!")
            return

        product_id = item.data(Qt.ItemDataRole.UserRole)
        product = self.db.select_one("select * from products where id_pr=%s", (product_id,))

        dialog = QDialog(self)
        ui = Ui_Form()
        ui.setupUi(dialog)

        for sip in self.db.select("select * from suppliers "):
            ui.comboBox_sip.addItem(sip["supplier_name"], sip["id_supplier"])
        for cat in self.db.select("select * from pr_category "):
            ui.comboBox_cat.addItem(cat["name_pr_category"], cat["id_pr_category"])
        for man in self.db.select("select * from manufac "):
            ui.comboBox_manif.addItem(man["manuc_name"], man["id_manuc"])

        ui.lineEdit_name.setText(product['pr_name'])
        ui.lineEdit_desc.setText(product['pr_desciption'])
        ui.lineEdit_price.setText(str(product['pr_price']))
        ui.lineEdit_5.setText(str(product['discount']))
        ui.lineEdit_count.setText(str(product['count_on_sklad']))

        ui.comboBox_cat.setCurrentIndex(ui.comboBox_cat.findData(product['id_pr_category']))
        ui.comboBox_manif.setCurrentIndex(ui.comboBox_manif.findData(product['id_manuc']))
        ui.comboBox_sip.setCurrentIndex(ui.comboBox_sip.findData(product['id_supplier']))

        def save():
            self.db.execute("""update products set 
                pr_name=%s, count_name=%s, pr_price=%s, id_supplier=%s, id_manuc=%s, 
                id_pr_category=%s, discount=%s, count_on_sklad=%s, 
                pr_desciption=%s, photo_name=%s 
                where id_pr=%s""",
                            (ui.lineEdit_name.text(), 'шт.', float(ui.lineEdit_price.text()),
                             ui.comboBox_sip.currentData(), ui.comboBox_manif.currentData(),
                             ui.comboBox_cat.currentData(), int(ui.lineEdit_5.text()), int(ui.lineEdit_count.text()),
                             ui.lineEdit_desc.text(), "picture.png", product['id_pr']))
            dialog.accept()
            self.load_products()

        def cancel():
            dialog.reject()

        ui.pushButton.clicked.connect(save)
        ui.pushButton_3.clicked.connect(cancel)

        dialog.exec()  # ← ТОЛЬКО ОДИН exec() в конце!






class OrderWindow():
    pass



if __name__ == "__main__":
    import sys
    app = QApplication(sys.argv)
    win = AuthWindow()
    win.show()
    sys.exit(app.exec())


