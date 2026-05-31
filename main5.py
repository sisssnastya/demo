import sys
import os
import pymysql
import shutil
import random
from PyQt6.QtWidgets import *
from PyQt6.QtGui import *
from PyQt6.QtCore import *

from Auth_interf import Ui_MainWindow
from Cat_interf import Ui_MainWindow1
from Form_pr_interf import Ui_Dialog
from Orders_interf import Ui_MainWindow2
from Form_Orders_interf import Ui_Dialog2

class Database:
    def __init__(self):
        self.conn = pymysql.connect(
            host='localhost', user='root', password='',
            database='demo_shoes_22052026', charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )

    def select(self, sql, params=None):
        with self.conn.cursor() as cur:
            cur.execute(sql, params or ())
            return cur.fetchall()

    def select_one(self, sql, params=None):
        with self.conn.cursor() as cur:
            cur.execute(sql, params or ())
            return cur.fetchone()

    def execute(self, sql, params=None):
        with self.conn.cursor() as cur:
            cur.execute(sql, params or ())
            self.conn.commit()


class AuthWindow(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.db = Database()

        pix = QPixmap('images/Icon.JPG')
        if not pix.isNull():
            self.label_logo.setPixmap(pix.scaled(50, 50))

        self.pushButton_enter.clicked.connect(self.login)
        self.pushButton_guest.clicked.connect(self.guest)

    def login(self):
        login = self.lineEdit_login.text()
        pwd = self.lineEdit_password.text()
        if not login or not pwd:
            QMessageBox.warning(self, "Ошибка", "Введите логин и пароль!")
            return
        user = self.db.select_one(
            "select * from users where user_login=%s and user_password=%s",
            (login, pwd))
        if user:
            self.catalog = MainWindow(user)
            self.catalog.show()
            self.close()

    def guest(self):
        guest = {
            'id_user_role': 0,
            'id_user': 0,
            'lastname_user': 'Гость',
            'name_user': '',
            'middlename_user': '',
            'user_login': '',
            'user_password': ''
        }
        self.catalog = MainWindow(guest)
        self.catalog.show()
        self.close()


class MainWindow(QMainWindow, Ui_MainWindow1):
    def __init__(self, user):
        super().__init__()
        self.setupUi(self)
        self.db = Database()
        self.user = user
        self.role = user.get('id_user_role', 0)


        pix = QPixmap('images/Icon.JPG')
        if not pix.isNull():
            self.label_logo.setPixmap(pix.scaled(50, 50))

        if self.role == 0:
            self.label_name.setText('<b>Гость</b>')
        else:
            self.label_name.setText(f"{user.get('lastname_user', '')} {user.get('name_user', '')}")

        for btn in [self.pushButton_add, self.pushButton_update, self.pushButton_delete,
                    self.pushButton_orders, self.pushButton, self.lineEdit_search,
                    self.comboBox_sort, self.comboBox_manuc]:
            btn.hide()

        if self.role == 2:
            for btn in [self.pushButton, self.lineEdit_search, self.comboBox_sort, self.comboBox_manuc,
                        self.pushButton_orders]:
                btn.show()
        elif self.role == 1:
            for btn in [self.pushButton_add, self.pushButton_update, self.pushButton_delete, self.pushButton_orders,
                        self.pushButton, self.lineEdit_search, self.comboBox_sort, self.comboBox_manuc]:
                btn.show()

        self.comboBox_sort.addItems([
            "Название А-Я", "Название Я-А",
            "Цена ↑", "Цена ↓",
            "Количество ↑", "Количество ↓"
        ])

        self.comboBox_manuc.addItem("Все категории", None)
        for cat in self.db.select("select * from pr_category"):
            self.comboBox_manuc.addItem(cat['name_pr_category'], cat['id_pr_category'])

        self.pushButton_exit.clicked.connect(self.exit_app)
        self.lineEdit_search.textChanged.connect(self.load_products)
        self.comboBox_sort.currentIndexChanged.connect(self.load_products)
        self.comboBox_manuc.currentIndexChanged.connect(self.load_products)
        self.pushButton.clicked.connect(self.reset_filters)
        self.pushButton_delete.clicked.connect(self.delete_product)
        self.pushButton_orders.clicked.connect(self.open_orders)
        self.pushButton_add.clicked.connect(self.add_product)
        self.pushButton_update.clicked.connect(self.edit_product)

        self.load_products()

    def exit_app(self):
        self.auth = AuthWindow()
        self.auth.show()
        self.close()

    def load_products(self):
        self.listWidget_pr.clear()

        sql = """
            select p.id_pr, p.photo_name, p.pr_name, p.pr_price, p.count_on_sklad, p.discount, p.pr_desciption,
                   pc.name_pr_category, m.manuc_name as name_maker, s.supplier_name
            from products p
            join pr_category pc on p.id_pr_category = pc.id_pr_category
            join manufac m on p.id_manuc = m.id_manuc
            join suppliers s on p.id_supplier = s.id_supplier
            where 1=1
        """
        params = []

        if self.role != 0:
            s = self.lineEdit_search.text().strip()
            if s:
                sql += " and (p.pr_name like %s or p.pr_desciption like %s or pc.name_pr_category like %s or m.manuc_name like %s)"
                params.append(f"%{s}%")
                params.append(f"%{s}%")
                params.append(f"%{s}%")
                params.append(f"%{s}%")

            cid = self.comboBox_manuc.currentData()
            if cid:
                sql += " and p.id_pr_category = %s"
                params.append(cid)

            sort = self.comboBox_sort.currentIndex()
            if sort == 0:
                sql += " order by p.pr_name asc"
            elif sort == 1:
                sql += " order by p.pr_name desc"
            elif sort == 2:
                sql += " order by p.pr_price asc"
            elif sort == 3:
                sql += " order by p.pr_price desc"
            elif sort == 4:
                sql += " order by p.count_on_sklad asc"
            elif sort == 5:
                sql += " order by p.count_on_sklad desc"

        products = self.db.select(sql, params)

        for p in products:
            item = QListWidgetItem()
            item.setSizeHint(QSize(250, 190))
            item.setData(Qt.ItemDataRole.UserRole, p['id_pr'])

            widget = QWidget()
            if p['count_on_sklad'] == 0:
                widget.setStyleSheet("background-color: #ADD8E6;")
            elif p['discount'] > 15:
                widget.setStyleSheet("background-color: #2E8B57;")

            layout = QHBoxLayout(widget)

            photo = QLabel()
            pix = QPixmap(f"images/{p.get('photo_name', 'picture.png')}")
            if pix.isNull():
                pix = QPixmap("images/picture.png")
            photo.setPixmap(pix.scaled(80, 80))
            layout.addWidget(photo)

            price, disc = float(p['pr_price']), p['discount']
            final_price = price * (100 - disc) / 100 if disc > 0 else price
            if disc > 0:
                price_text = f'<s style="color:red">{price:.0f}₽</s> <b style="color:green">{final_price:.0f}₽</b>'
            else:
                price_text = f'{price:.0f}₽'

            text = f"""
                <b>Категория:</b> {p['name_pr_category']}<br>
                <b>Наименование:</b> {p['pr_name']}<br>
                <b>Описание:</b> {p.get('pr_desciption', '')[:50]}...<br>
                <b>Производитель:</b> {p.get('name_maker', '')}<br>
                <b>Поставщик:</b> {p.get('supplier_name', '')}<br>
                <b>Цена:</b> {price_text}<br>
                <b>Единица измерения:</b> шт.<br>
                <b>Количество:</b> {p['count_on_sklad']} шт.<br>
            """

            info = QLabel(text)
            info.setWordWrap(True)
            layout.addWidget(info)

            if disc > 0:
                dl = QLabel(f"<b>Скидка</b><br>{disc}%")
                layout.addWidget(dl)

            self.listWidget_pr.addItem(item)
            self.listWidget_pr.setItemWidget(item, widget)

    def reset_filters(self):
        self.lineEdit_search.clear()
        self.comboBox_manuc.setCurrentIndex(0)
        self.comboBox_sort.setCurrentIndex(0)
        self.load_products()

    def choose_photo(self, ui):
        fname = QFileDialog.getOpenFileName(self, "Выберите фото", '', "*.png *.jpg *.jpeg")[0]
        if fname:
            ui.photo_path = fname
            ui.label_2.setPixmap(QPixmap(fname).scaled(100, 100))
            ui.label_2.setText("")

    def add_product(self):
        if self.role != 1:
            QMessageBox.warning(self, "Ошибка", "Только администратор!")
            return

        dialog = QDialog(self)
        ui = Ui_Dialog()
        ui.setupUi(dialog)
        dialog.setWindowTitle("Новый товар")
        ui.photo_path = ""
        ui.label_2.setText("Нет фото")

        for cat in self.db.select("select * from pr_category"):
            ui.ComboBox_cat.addItem(cat['name_pr_category'], cat['id_pr_category'])
        for m in self.db.select("select * from manufac"):
            ui.ComboBox_manuc.addItem(m['manuc_name'], m['id_manuc'])
        for s in self.db.select("select * from suppliers"):
            ui.ComboBox_supp.addItem(s['supplier_name'], s['id_supplier'])

        ui.pushButton.clicked.connect(lambda: self.choose_photo(ui))

        def save():
            name = ui.LineEdit_name.text().strip()
            if not name:
                QMessageBox.warning(dialog, "Ошибка", "Введите название!")
                return

            photo = 'picture.png'
            if ui.photo_path:
                photo = os.path.basename(ui.photo_path)
                try:
                    shutil.copy(ui.photo_path, f"images/{photo}")
                except:
                    pass

            self.db.execute("""insert into products 
                (articl_pr, pr_name, count_name, pr_price, id_supplier, 
                 id_manuc, id_pr_category, discount, count_on_sklad, 
                 pr_desciption, photo_name) 
                values (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                            (f"ART{random.randint(1000, 9999)}", name, 'шт.', ui.doubleSpinBox.value(),
                             ui.ComboBox_supp.currentData(), ui.ComboBox_manuc.currentData(),
                             ui.ComboBox_cat.currentData(), ui.spinBox.value(), ui.spinBox_2.value(),
                             ui.textEdit_desc.toPlainText(), photo))
            dialog.accept()
            self.load_products()

        def cancel():
            dialog.reject()

        ui.saveButton.clicked.connect(save)
        ui.cancelButton.clicked.connect(cancel)
        dialog.exec()

    def edit_product(self):
        if self.role != 1:
            QMessageBox.warning(self, "Ошибка", "Только администратор!")
            return

        item = self.listWidget_pr.currentItem()
        if not item:
            QMessageBox.warning(self, "Ошибка", "Выберите товар!")
            return

        product_id = item.data(Qt.ItemDataRole.UserRole)
        product = self.db.select_one("select * from products where id_pr=%s", (product_id,))

        dialog = QDialog(self)
        ui = Ui_Dialog()
        ui.setupUi(dialog)
        dialog.setWindowTitle("Редактирование товара")
        ui.photo_path = ""

        if product['photo_name'] and product['photo_name'] != 'picture.png':
            photo_path = f"images/{product['photo_name']}"
            if os.path.exists(photo_path):
                ui.label_2.setPixmap(QPixmap(photo_path).scaled(100, 100))
                ui.label_2.setText("")
            else:
                ui.label_2.setText("Нет фото")
        else:
            ui.label_2.setText("Нет фото")

        for cat in self.db.select("select * from pr_category"):
            ui.ComboBox_cat.addItem(cat['name_pr_category'], cat['id_pr_category'])
        for m in self.db.select("select * from manufac"):
            ui.ComboBox_manuc.addItem(m['manuc_name'], m['id_manuc'])
        for s in self.db.select("select * from suppliers"):
            ui.ComboBox_supp.addItem(s['supplier_name'], s['id_supplier'])

        ui.LineEdit_name.setText(product['pr_name'])
        ui.textEdit_desc.setText(product['pr_desciption'])
        ui.doubleSpinBox.setValue(float(product['pr_price']))
        ui.spinBox.setValue(product['discount'])
        ui.spinBox_2.setValue(product['count_on_sklad'])
        ui.ComboBox_cat.setCurrentIndex(ui.ComboBox_cat.findData(product['id_pr_category']))
        ui.ComboBox_manuc.setCurrentIndex(ui.ComboBox_manuc.findData(product['id_manuc']))
        ui.ComboBox_supp.setCurrentIndex(ui.ComboBox_supp.findData(product['id_supplier']))

        ui.pushButton.clicked.connect(lambda: self.choose_photo(ui))

        def save():
            name = ui.LineEdit_name.text().strip()
            if not name:
                QMessageBox.warning(dialog, "Ошибка", "Введите название!")
                return

            photo = product['photo_name']
            if ui.photo_path:
                photo = os.path.basename(ui.photo_path)
                try:
                    shutil.copy(ui.photo_path, f"images/{photo}")
                except:
                    pass

            self.db.execute("""update products set 
                pr_name=%s, pr_price=%s, id_supplier=%s, id_manuc=%s, 
                id_pr_category=%s, discount=%s, count_on_sklad=%s, 
                pr_desciption=%s, photo_name=%s where id_pr=%s""",
                            (name, ui.doubleSpinBox.value(), ui.ComboBox_supp.currentData(),
                             ui.ComboBox_manuc.currentData(), ui.ComboBox_cat.currentData(),
                             ui.spinBox.value(), ui.spinBox_2.value(), ui.textEdit_desc.toPlainText(),
                             photo, product['id_pr']))
            dialog.accept()
            self.load_products()

        def cancel():
            dialog.reject()

        ui.saveButton.clicked.connect(save)
        ui.cancelButton.clicked.connect(cancel)
        dialog.exec()

    def delete_product(self):
        if self.role != 1:
            return

        item = self.listWidget_pr.currentItem()
        if not item:
            return

        reply = QMessageBox.question(self, "Удаление", "Удалить товар?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            product_id = item.data(Qt.ItemDataRole.UserRole)
            if not self.db.select("select 1 from order_items where id_pr=%s", (product_id,)):
                self.db.execute("delete from products where id_pr=%s", (product_id,))
                self.load_products()
            else:
                QMessageBox.critical(self, "Ошибка", "Товар в заказах!")

    def open_orders(self):
        if self.role not in [1, 2]:
            return
        self.orders_win = OrdersWindow(self, self.user)
        self.orders_win.show()
        self.hide()


class OrdersWindow(QMainWindow, Ui_MainWindow2):
    def __init__(self, parent, user):
        super().__init__()
        self.setupUi(self)
        self.db = parent.db
        self.parent = parent
        self.user = user
        self.role = user.get('id_user_role', 0)

        pix = QPixmap('images/Icon.JPG')
        if not pix.isNull():
            self.label_logo.setPixmap(pix.scaled(40, 40))

        self.label_name.setText(f"{user.get('lastname_user', '')} {user.get('name_user', '')}")

        self.pushButton_add_order.hide()
        self.pushButton_update_order.hide()

        if self.role == 1:
            self.pushButton_add_order.show()
            self.pushButton_update_order.show()

        self.pushButton_back.clicked.connect(self.back)
        self.pushButton_add_order.clicked.connect(self.add_order)
        self.pushButton_update_order.clicked.connect(self.edit_order)

        self.load_orders()

    def back(self):
        self.parent.show()
        self.close()

    def load_orders(self):
        self.listWidget_orders.clear()

        sql = """
            select o.id_order, o.order_articl, o.oder_date, o.order_date_come,
                   o.code_to_give, so.name_status_order, da.delievery_add_name,
                   u.lastname_user, u.name_user
            from orders o
            join status_order so on o.id_status_order = so.id_status_order
            join delievery_add da on o.id_delievery_add = da.id_delievery_add
            left join users u on o.id_user = u.id_user
            order by o.oder_date desc
        """

        orders = self.db.select(sql)

        for o in orders:
            item = QListWidgetItem()
            item.setSizeHint(QSize(250, 120))
            item.setData(Qt.ItemDataRole.UserRole, o['id_order'])

            widget = QWidget()
            layout = QHBoxLayout(widget)

            info = QVBoxLayout()
            info.addWidget(QLabel(f"<b>Артикул:</b> {o['order_articl']}"))
            info.addWidget(QLabel(f"<b>Дата заказа:</b> {o['oder_date']}"))
            info.addWidget(QLabel(f"<b>Дата доставки:</b> {o['order_date_come']}"))
            info.addWidget(QLabel(f"<b>Адрес:</b> {o['delievery_add_name']}"))
            info.addWidget(QLabel(f"<b>Статус:</b> {o['name_status_order']}"))

            if o.get('lastname_user'):
                info.addWidget(QLabel(f"<b>Клиент:</b> {o['lastname_user']} {o.get('name_user', '')}"))
            else:
                info.addWidget(QLabel(f"<b>Клиент:</b> Гость"))

            layout.addLayout(info)

            code_box = QVBoxLayout()
            code_box.addWidget(QLabel("<b>Код выдачи:</b>"))
            code_label = QLabel(f"<b style='color:#4CAF50; font-size:16px;'>{o['code_to_give']}</b>")
            code_box.addWidget(code_label)
            layout.addLayout(code_box)

            self.listWidget_orders.addItem(item)
            self.listWidget_orders.setItemWidget(item, widget)

    def add_order(self):
        if self.role != 1:
            QMessageBox.warning(self, "Ошибка", "Только администратор!")
            return

        dialog = QDialog(self)
        ui = Ui_Dialog2()
        ui.setupUi(dialog)
        dialog.setWindowTitle("Новый заказ")

        for addr in self.db.select("select * from delievery_add"):
            ui.ComboBox_address.addItem(addr['delievery_add_name'], addr['id_delievery_add'])
        for status in self.db.select("select * from status_order"):
            ui.ComboBox_status.addItem(status['name_status_order'], status['id_status_order'])
        for user in self.db.select("select * from users where id_user_role = 3"):
            ui.comboBox_client.addItem(f"{user['lastname_user']} {user['name_user']}", user['id_user'])
        for p in self.db.select("select * from products"):
            ui.comboBox_pr.addItem(p['pr_name'], {'id': p['id_pr'], 'price': float(p['pr_price'])})

        ui.LineEdit_art.setText(f"ORD{random.randint(1000, 9999)}")
        ui.label_code_value.setText(str(random.randint(100, 999)))
        ui.label_date_order_text.setText(QDate.currentDate().toString('yyyy-MM-dd'))
        ui.dateEdit_date.setDate(QDate.currentDate().addDays(3))

        def save():
            article = ui.LineEdit_art.text().strip()
            if not article:
                QMessageBox.warning(dialog, "Ошибка", "Введите артикул!")
                return

            date_order = ui.label_date_order_text.text()
            delivery_date = ui.dateEdit_date.date().toString('yyyy-MM-dd')
            address_id = ui.ComboBox_address.currentData()
            status_id = ui.ComboBox_status.currentData()
            code = ui.label_code_value.text()
            client_id = ui.comboBox_client.currentData()

            product_data = ui.comboBox_pr.currentData()
            product_id = product_data['id'] if product_data else None
            count = ui.spinBox_count_pr.value()
            price = product_data['price'] if product_data else 0
            total = count * price

            self.db.execute(
                "insert into orders (order_articl, oder_date, order_date_come, id_delievery_add, id_user, code_to_give, id_status_order) values (%s,%s,%s,%s,%s,%s,%s)",
                (article, date_order, delivery_date, address_id, client_id, code, status_id))

            result = self.db.select_one("select max(id_order) as id from orders")
            order_id = result['id'] if result else None

            if order_id and product_id:
                self.db.execute(
                    "insert into order_items (id_order, id_pr, total_count, total_price) values (%s,%s,%s,%s)",
                    (order_id, product_id, count, total))

            QMessageBox.information(dialog, "Успех", "Заказ сохранён!")
            dialog.accept()
            self.load_orders()

        ui.pushButton.clicked.connect(save)
        ui.pushButton_2.clicked.connect(dialog.reject)
        dialog.exec()

    def edit_order(self):
        if self.role != 1:
            QMessageBox.warning(self, "Ошибка", "Только администратор!")
            return

        item = self.listWidget_orders.currentItem()
        if not item:
            QMessageBox.warning(self, "Ошибка", "Выберите заказ!")
            return

        order_id = item.data(Qt.ItemDataRole.UserRole)
        order = self.db.select_one("select * from orders where id_order=%s", (order_id,))

        order_item = self.db.select_one("select * from order_items where id_order=%s", (order['id_order'],))

        dialog = QDialog(self)
        ui = Ui_Dialog2()
        ui.setupUi(dialog)
        dialog.setWindowTitle("Редактирование заказа")

        for addr in self.db.select("select * from delievery_add"):
            ui.ComboBox_address.addItem(addr['delievery_add_name'], addr['id_delievery_add'])
        for status in self.db.select("select * from status_order"):
            ui.ComboBox_status.addItem(status['name_status_order'], status['id_status_order'])
        for user in self.db.select("select * from users where id_user_role = 3"):
            ui.comboBox_client.addItem(f"{user['lastname_user']} {user['name_user']}", user['id_user'])
        for p in self.db.select("select * from products"):
            ui.comboBox_pr.addItem(p['pr_name'], {'id': p['id_pr'], 'price': float(p['pr_price'])})

        ui.LineEdit_art.setText(order['order_articl'])
        ui.label_code_value.setText(order['code_to_give'])
        ui.label_date_order_text.setText(str(order['oder_date']))
        if order.get('order_date_come'):
            ui.dateEdit_date.setDate(QDate.fromString(str(order['order_date_come']), 'yyyy-MM-dd'))
        ui.ComboBox_address.setCurrentIndex(ui.ComboBox_address.findData(order['id_delievery_add']))
        ui.ComboBox_status.setCurrentIndex(ui.ComboBox_status.findData(order['id_status_order']))
        ui.comboBox_client.setCurrentIndex(ui.comboBox_client.findData(order['id_user']))

        if order_item:
            ui.comboBox_pr.setCurrentIndex(ui.comboBox_pr.findData(order_item['id_pr']))
            ui.spinBox_count_pr.setValue(order_item['total_count'])

        def save():
            article = ui.LineEdit_art.text().strip()
            if not article:
                QMessageBox.warning(dialog, "Ошибка", "Введите артикул!")
                return

            delivery_date = ui.dateEdit_date.date().toString('yyyy-MM-dd')
            address_id = ui.ComboBox_address.currentData()
            status_id = ui.ComboBox_status.currentData()

            self.db.execute(
                "update orders set order_articl=%s, order_date_come=%s, id_delievery_add=%s, id_status_order=%s where id_order=%s",
                (article, delivery_date, address_id, status_id, order['id_order']))

            product_data = ui.comboBox_pr.currentData()
            product_id = product_data['id'] if product_data else None
            count = ui.spinBox_count_pr.value()
            price = product_data['price'] if product_data else 0
            total = count * price

            self.db.execute("delete from order_items where id_order=%s", (order['id_order'],))
            if product_id:
                self.db.execute(
                    "insert into order_items (id_order, id_pr, total_count, total_price) values (%s,%s,%s,%s)",
                    (order['id_order'], product_id, count, total))

            QMessageBox.information(dialog, "Успех", "Заказ сохранён!")
            dialog.accept()
            self.load_orders()

        ui.pushButton.clicked.connect(save)
        ui.pushButton_2.clicked.connect(dialog.reject)
        dialog.exec()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    os.makedirs('images', exist_ok=True)
    window = AuthWindow()
    window.show()
    sys.exit(app.exec())