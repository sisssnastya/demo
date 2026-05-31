import pymysql
import sys
import os
from PyQt6 import QtWidgets, QtGui, QtCore
from PyQt6.QtCore import *
from PyQt6.QtGui import *
from PyQt6.QtWidgets import *
import random
from add_eddit_win_ui import *
from main_ui import *
from auth_ui import *
from main_ui_orders import *
from ек import *
class Database:
    def __init__(self):
        self.conn = pymysql.connect(host="localhost",
                                    user="root",
                                    password="",
                                    database="dronova_demo",
                                    charset="utf8mb4",
                                    cursorclass=pymysql.cursors.DictCursor)
    def select(self, sql, params = None):
        with self.conn.cursor() as cur:
            cur.execute(sql, params or())
            return cur.fetchall()

    def select_one(self, sql, params = None):
        with self.conn.cursor() as cur:
            cur.execute(sql, params or())
            return cur.fetchone()
    def execute(self, sql, params = None):
        with self.conn.cursor() as cur:
            cur.execute(sql, params or())
            self.conn.commit()

class AuthWindow(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.db = Database()
        pix = QPixmap("images/Icon.png")
        if not pix.isNull():
            self.label_logo.setPixmap(pix.scaled(60,60))
        self.pushButton.clicked.connect(self.login)
        self.pushButton_2.clicked.connect(self.guest)
    def login(self):
        login = self.lineEdit_2.text()
        password = self.lineEdit.text()
        user = self.db.select_one("select * from user where login = %s and password = %s ", (login, password))
        if not login or not password:
            QMessageBox.warning(self, "ошибка", "введите логин и пароль")
        if user:
            self.win1 = MainWindow(user)
            self.win1.show()
            self.close()
        else:
            QMessageBox.warning(self, "ошибка", "неверные данные")
    def guest(self):
        guest = {
        'id_user' : 0,
        'last_name': 'Гость',
        'first_name' :'',
        'middle_name':'',
        'login':'',
        'password':'',
        'id_user_role':0 ,
        }

        if guest:
            self.win1 = MainWindow(guest)
            self.win1.show()
            self.close()

class MainWindow(QMainWindow,  Ui_MainWindow1):
    def __init__(self, user):
        super().__init__()
        self.setupUi(self)
        self.db = Database()
        self.user = user
        self.role = user.get("id_user_role",0)
        pix = QPixmap("images/Icon.png")
        if not pix.isNull():
            self.label_logo.setPixmap(pix.scaled(60, 60))
        name_role = self.db.select_one('select user_role.name_role from user where ')
        if self.role == 0:
            self.label_name_user.setText("<b>Вы вошли как гость</b>")
        else:
            self.label_name_user.setText(f"<b>Вы вошли как </b>{user.get("last_name")} {user.get("first_name")}")
        self.comboBox.addItem("все поставщики", None)
        for sip in self.db.select("select * from sippler"):
            self.comboBox.addItem(sip["name_sip"], sip["id_sip"])
        self.comboBox_2.addItems(["навзвания а-я", "навзвания я-а","цена по увеличению","цена по уменьшению"])
        self.pushButton_exit.clicked.connect(self.exit)
        self.lineEdit.textChanged.connect(self.load_product)
        self.comboBox.currentIndexChanged.connect(self.load_product)
        self.comboBox_2.currentIndexChanged.connect(self.load_product)
        self.pushButton_reset.clicked.connect(self.reset_filter)
        self.pushButton_add.clicked.connect(self.add_pr)
        self.pushButton_eddit.clicked.connect(self.edit_pr)
        self.pushButton_del.clicked.connect(self.delete_pr)
        self.pushButton_orders.clicked.connect(self.open_orders)

        self.load_product()

    def exit(self):
        self.win1 = AuthWindow()
        self.win1.show()
        self.close()
    def load_product(self):
        self.listWidget_pr.clear()
        sql = """ select  product.id_pr , product.name_pr , 
         product.art_pr ,
         category.name_category , 
         sippler.name_sip, 
        manufac.name_manufac ,  
      product.description_pr,
      product.price_pr ,
      product.count_pr ,
      product.discont ,
      product.photo_name from product 
       join category on product.id_cat_pr =  category.id_cat
     join manufac on product.id_man_pr =  manufac.id_manu
     join sippler on product.id_sip_pr =  sippler.id_sip
     where 1 = 1
        """
        params = []
        s = self.lineEdit.text()
        if s:
            sql += " and product.name_pr like %s"
            params.append(f"%{s}%")
        cid = self.comboBox.currentData()
        if cid:
            sql += " and sippler.id_sip = %s"
            params.append(cid)
        sort = self.comboBox_2.currentIndex()
        if sort == 0:
            sql += " order by product.name_pr asc"
        elif sort == 1:
            sql += " order by product.name_pr desc"
        elif sort == 2:
            sql += " order by product.price_pr asc"
        elif sort == 3:
            sql += " order by product.price_pr desc"


        products = self.db.select(sql, params)
        for p in products:
            item = QListWidgetItem()
            item.setSizeHint(QSize(200,190))
            item.setData(Qt.ItemDataRole.UserRole, p["id_pr"])
            widget = QWidget()
            layout = QHBoxLayout(widget)
            photo = QLabel()
            pix = QPixmap(f"images/{p.get('photo_name', 'picture.png')}")
            if pix.isNull():
                pix = QPixmap("picture.png")
            photo.setPixmap(pix.scaled(80,80))
            layout.addWidget(photo,0)
            text = f"""
            <b>название товара:</b>{p['name_pr']}<br>
            <b>категория товара :</b>{p['name_category']}<br>
            <b>производитель товара :</b>{p['name_sip']}<br>
            <b>поставщик товара :</b>{p['name_manufac']}<br>
            <b>цена товара :</b>{p['price_pr']}<br>
            <b>описание товара :</b>{p['description_pr']}<br>
            <b>количество товара :</b>{p['count_pr']}<br>
            
            """
            info = QLabel(text)
            info.setWordWrap(True)
            layout.addWidget(info,1)

            disk = p.get('discont', 0)
            if disk > 0:
                dl = QLabel(f"<b>{disk} % </b>")
                layout.addWidget(dl,0)

            self.listWidget_pr.addItem(item)
            self.listWidget_pr.setItemWidget(item, widget)
    def reset_filter(self):
        self.lineEdit.clear()
        self.comboBox.setCurrentIndex(0)  # ← setCurrentIndex!
        self.comboBox_2.setCurrentIndex(0)
        self.load_product()
    def add_pr(self):
        dialog = QDialog()
        ui = Ui_Form()
        ui.setupUi(dialog)
        for sip in self.db.select("select * from sippler"):
            ui.comboBox_3.addItem(sip["name_sip"], sip["id_sip"])
        for cat in self.db.select("select * from category"):
            ui.comboBox.addItem(cat["name_category"], cat["id_cat"])
        for man in self.db.select("select * from manufac"):
            ui.comboBox_2.addItem(man["name_manufac"], man["id_manu"])
        def save():
            self.db.execute("""insert into  product(name_pr, art_pr ,id_cat_pr, id_sip_pr, id_man_pr,
                    description_pr,
                    price_pr,
                    count_pr,
                    discont,
                    photo_name) values 
             (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                            (ui.lineEdit_name.text(), ui.lineEdit_art.text(), ui.comboBox.currentData(),
                             ui.comboBox_2.currentData(),
                             ui.comboBox_3.currentData(),
                             ui.lineEdit.text(),
                             float(ui.lineEdit_2.text()),
                             int(ui.lineEdit_3.text()),
                             int(ui.lineEdit_4.text()),
                             "picture.png"))
            dialog.accept()
            self.load_product()  # ← ДОБАВЬ ЭТУ СТРОЧКУ!

        ui.pushButton.clicked.connect(save)
        self.load_product()
        dialog.exec()

    def edit_pr(self):
        item = self.listWidget_pr.currentItem()
        if not item:
            QMessageBox.warning(self, "Ошибка", "Выберите товар!")
            return

        product_id = item.data(Qt.ItemDataRole.UserRole)
        product = self.db.select_one("select * from product where id_pr = %s", (product_id,))

        dialog = QDialog()
        ui = Ui_Form()
        ui.setupUi(dialog)
        dialog.setWindowTitle("Редактирование товара")

        for sip in self.db.select("select * from sippler"):
            ui.comboBox_3.addItem(sip["name_sip"], sip["id_sip"])
        for cat in self.db.select("select * from category"):
            ui.comboBox.addItem(cat["name_category"], cat["id_cat"])
        for man in self.db.select("select * from manufac"):
            ui.comboBox_2.addItem(man["name_manufac"], man["id_manu"])

        # Загружаем данные товара
        ui.lineEdit_name.setText(product["name_pr"])
        ui.lineEdit_art.setText(product["art_pr"])
        ui.lineEdit.setText(product["description_pr"])
        ui.lineEdit_2.setText(str(product["price_pr"]))
        ui.lineEdit_3.setText(str(product["count_pr"]))
        ui.lineEdit_4.setText(str(product["discont"]))

        ui.comboBox.setCurrentIndex(ui.comboBox.findData(product["id_cat_pr"]))
        ui.comboBox_2.setCurrentIndex(ui.comboBox_2.findData(product["id_man_pr"]))
        ui.comboBox_3.setCurrentIndex(ui.comboBox_3.findData(product["id_sip_pr"]))

        def save():
            self.db.execute("""update product set 
                name_pr=%s, art_pr=%s, id_cat_pr=%s, id_sip_pr=%s, id_man_pr=%s,
                description_pr=%s, price_pr=%s, count_pr=%s, discont=%s, photo_name=%s 
                where id_pr=%s""",
                            (ui.lineEdit_name.text(), ui.lineEdit_art.text(),
                             ui.comboBox.currentData(), ui.comboBox_3.currentData(), ui.comboBox_2.currentData(),
                             ui.lineEdit.text(), float(ui.lineEdit_2.text()), int(ui.lineEdit_3.text()),
                             int(ui.lineEdit_4.text()), "picture.png", product_id))
            dialog.accept()
            self.load_product()

        ui.pushButton.clicked.connect(save)
        dialog.exec()

    def delete_pr(self):
        item = self.listWidget_pr.currentItem()
        if not item:
            QMessageBox.warning(self, "Ошибка", "Выберите товар!")
            return

        reply = QMessageBox.question(self, "Удаление", "Удалить товар?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            product_id = item.data(Qt.ItemDataRole.UserRole)

            # ПРОВЕРЯЕМ, ЕСТЬ ЛИ ТОВАР В ЗАКАЗАХ
            check = self.db.select("select 1 from order_items where id_product = %s", (product_id,))
            if check:
                QMessageBox.critical(self, "Ошибка", "Нельзя удалить товар, который есть в заказах!")
                return

            self.db.execute("delete from product where id_pr = %s", (product_id,))
            self.load_product()
    def open_orders(self):
        self.orders_win = OrderWindow(self, self.user)
        self.orders_win.show()
        self.hide()


class OrderWindow(QMainWindow, Ui_MainWindow2):
    def __init__(self, parent, user):
        super().__init__()
        self.setupUi(self)
        self.db = parent.db
        self.parent = parent
        self.user = user
        self.role = user.get('id_user_role', 0)

        pix = QPixmap("images/Icon.png")
        if not pix.isNull():
            self.label_logo.setPixmap(pix.scaled(60, 60))

        if self.role == 0:
            self.label_name_user.setText("<b>Вы вошли как гость</b>")
        else:
            self.label_name_user.setText(f"<b>Вы вошли как </b>{user.get('last_name')} {user.get('first_name')}")

        # Кнопки
        self.pushButton_exit.clicked.connect(self.exit)
        self.pushButton_add.clicked.connect(self.add_order)
        self.pushButton_eddit.clicked.connect(self.edit_order)
        self.pushButton_del.clicked.connect(self.delete_order)

        self.load_orders()

    def exit(self):
        self.parent.show()
        self.close()

    def load_orders(self):
        self.listWidget_pr.clear()
        sql = """
            select o.id_order, o.art_order, o.date_one, o.date_two,
                   ds.name_status, dp.name_point, dp.name_index,
                   u.last_name, u.first_name
            from orders o
            join delivery_status ds on o.id_status = ds.id_stat
            join delivery_point dp on o.id_delivery = dp.id_point
            left join user u on o.id_user = u.id_user
            order by o.date_one desc
        """
        orders = self.db.select(sql)

        for o in orders:
            item = QListWidgetItem()
            item.setSizeHint(QSize(200, 150))
            item.setData(Qt.ItemDataRole.UserRole, o["id_order"])

            widget = QWidget()
            layout = QHBoxLayout(widget)

            text = f"""
            <b>Артикул заказа:</b> {o['art_order']}<br>
            <b>Дата заказа:</b> {o['date_one']}<br>
            <b>Дата доставки:</b> {o['date_two']}<br>
            <b>Статус:</b> {o['name_status']}<br>
            <b>Адрес:</b> {o['name_point']}, {o.get('name_index', '')}<br>
            <b>Клиент:</b> {o.get('last_name', 'Гость')} {o.get('first_name', '')}<br>
            """
            info = QLabel(text)
            info.setWordWrap(True)
            layout.addWidget(info, 1)

            self.listWidget_pr.addItem(item)
            self.listWidget_pr.setItemWidget(item, widget)

    def add_order(self):
        dialog = QDialog()
        ui = Ui_OrderForm()
        ui.setupUi(dialog)

        # Заполняем адреса
        for dp in self.db.select("select * from delivery_point"):
            ui.comboBox_address.addItem(dp["name_point"], dp["id_point"])
        # Заполняем статусы
        for ds in self.db.select("select * from delivery_status"):
            ui.comboBox_status.addItem(ds["name_status"], ds["id_stat"])
        # Заполняем клиентов
        for u in self.db.select("select * from user where id_user_role = 3"):
            ui.comboBox_client.addItem(f"{u['last_name']} {u['first_name']}", u["id_user"])
        # Заполняем товары
        for p in self.db.select("select * from product"):
            ui.comboBox_product.addItem(f"{p['name_pr']} - {p['price_pr']} руб.",
                                        {'id': p['id_pr'], 'price': float(p['price_pr'])})

        ui.lineEdit_art.setText(f"ORD{random.randint(1000, 9999)}")
        ui.label_code_value.setText(str(random.randint(100, 999)))
        ui.label_date_value.setText(QDate.currentDate().toString('yyyy-MM-dd'))
        ui.dateEdit.setDate(QDate.currentDate().addDays(3))

        def save():
            # Сохраняем заказ
            self.db.execute("""insert into orders 
                (art_order, date_one, date_two, id_delivery, id_user, id_status) 
                values (%s,%s,%s,%s,%s,%s)""",
                            (ui.lineEdit_art.text(), ui.label_date_value.text(),
                             ui.dateEdit.date().toString('yyyy-MM-dd'),
                             ui.comboBox_address.currentData(), ui.comboBox_client.currentData(),
                             ui.comboBox_status.currentData()))

            # Получаем ID нового заказа
            result = self.db.select_one("select max(id_order) as id from orders")
            order_id = result['id']

            # Сохраняем товар в заказе
            product_data = ui.comboBox_product.currentData()
            if product_data and ui.spinBox_count.value() > 0:
                count = ui.spinBox_count.value()
                price = product_data['price']
                total = count * price

                self.db.execute("""insert into order_items 
                    (id_order, id_product, final_price, total_count) 
                    values (%s,%s,%s,%s)""",
                                (order_id, product_data['id'], total, count))

            dialog.accept()
            self.load_orders()

        ui.pushButton_save.clicked.connect(save)
        ui.pushButton_cancel.clicked.connect(dialog.reject)
        dialog.exec()

    def edit_order(self):
        item = self.listWidget_pr.currentItem()
        if not item:
            QMessageBox.warning(self, "Ошибка", "Выберите заказ!")
            return

        order_id = item.data(Qt.ItemDataRole.UserRole)
        order = self.db.select_one("select * from orders where id_order = %s", (order_id,))
        order_item = self.db.select_one("select * from order_items where id_order = %s", (order_id,))

        dialog = QDialog()
        ui = Ui_OrderForm()
        ui.setupUi(dialog)
        dialog.setWindowTitle("Редактирование заказа")

        for dp in self.db.select("select * from delivery_point"):
            ui.comboBox_address.addItem(dp["name_point"], dp["id_point"])
        for ds in self.db.select("select * from delivery_status"):
            ui.comboBox_status.addItem(ds["name_status"], ds["id_stat"])
        for u in self.db.select("select * from user where id_user_role = 3"):
            ui.comboBox_client.addItem(f"{u['last_name']} {u['first_name']}", u["id_user"])
        for p in self.db.select("select * from product"):
            ui.comboBox_product.addItem(f"{p['name_pr']} - {p['price_pr']} руб.",
                                        {'id': p['id_pr'], 'price': float(p['price_pr'])})

        ui.lineEdit_art.setText(order["art_order"])
        ui.label_date_value.setText(str(order["date_one"]))
        ui.dateEdit.setDate(QDate.fromString(str(order["date_two"]), 'yyyy-MM-dd'))
        ui.comboBox_address.setCurrentIndex(ui.comboBox_address.findData(order["id_delivery"]))
        ui.comboBox_status.setCurrentIndex(ui.comboBox_status.findData(order["id_status"]))
        ui.comboBox_client.setCurrentIndex(ui.comboBox_client.findData(order["id_user"]))

        if order_item:
            ui.comboBox_product.setCurrentIndex(ui.comboBox_product.findData(order_item["id_product"]))
            ui.spinBox_count.setValue(order_item["total_count"])

        def save():
            self.db.execute("""update orders set 
                art_order=%s, date_two=%s, id_delivery=%s, id_user=%s, id_status=%s 
                where id_order=%s""",
                            (ui.lineEdit_art.text(), ui.dateEdit.date().toString('yyyy-MM-dd'),
                             ui.comboBox_address.currentData(), ui.comboBox_client.currentData(),
                             ui.comboBox_status.currentData(), order_id))

            # Обновляем товар в заказе
            self.db.execute("delete from order_items where id_order = %s", (order_id,))

            product_data = ui.comboBox_product.currentData()
            if product_data and ui.spinBox_count.value() > 0:
                count = ui.spinBox_count.value()
                price = product_data['price']
                total = count * price

                self.db.execute("""insert into order_items 
                    (id_order, id_product, final_price, total_count) 
                    values (%s,%s,%s,%s)""",
                                (order_id, product_data['id'], total, count))

            dialog.accept()
            self.load_orders()

        ui.pushButton_save.clicked.connect(save)
        ui.pushButton_cancel.clicked.connect(dialog.reject)
        dialog.exec()

    def delete_order(self):
        item = self.listWidget_pr.currentItem()
        if not item:
            QMessageBox.warning(self, "Ошибка", "Выберите заказ!")
            return

        reply = QMessageBox.question(self, "Удаление", "Удалить заказ?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            order_id = item.data(Qt.ItemDataRole.UserRole)
            # сначала удаляем связанные товары
            self.db.execute("delete from order_items where id_order = %s", (order_id,))
            # потом удаляем заказ
            self.db.execute("delete from orders where id_order = %s", (order_id,))
            self.load_orders()





if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = AuthWindow()
    win.show()
    sys.exit(app.exec())