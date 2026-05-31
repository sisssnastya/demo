import sys
import os
import pymysql
import shutil
import random
from PyQt6.QtWidgets import *
from PyQt6.QtGui import *
from PyQt6.QtCore import *

from Auth_interf import Ui_MainWindow
from Cat_interf import catUi_MainWindow
from Form_pr_interf import Ui_Dialog
from Orders_interf import ordUi_MainWindow
from Form_Orders_interf import ordUi_Dialog


# ========== 1. БАЗА ДАННЫХ ==========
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


# ========== 2. ОКНО АВТОРИЗАЦИИ ==========
class AuthWindow(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.db = Database()

        # Логотип
        pixmap = QPixmap('images/Icon.JPG')
        if not pixmap.isNull():
            self.label_logo.setPixmap(pixmap.scaled(
                self.label_logo.width(), self.label_logo.height(),
                Qt.AspectRatioMode.KeepAspectRatio))

        self.pushButton_enter.clicked.connect(self.login)
        self.pushButton_guest.clicked.connect(self.guest)

    def login(self):
        login = self.lineEdit_login.text().strip()
        password = self.lineEdit_password.text().strip()
        if not login or not password:
            QMessageBox.warning(self, "Ошибка", "Введите логин и пароль!")
            return

        user = self.db.select_one(
            "select * from users where user_login=%s and user_password=%s",
            (login, password))

        if user:
            self.catalog = MainWindow(user)
            self.catalog.show()
            self.close()
        else:
            QMessageBox.warning(self, "Ошибка", "Неверный логин или пароль!")

    def guest(self):
        guest = {'id_user_role': 0, 'id_user': 0, 'lastname_user': 'Гость',
                 'name_user': '', 'middlename_user': '', 'user_login': '', 'user_password': ''}
        self.catalog = MainWindow(guest)
        self.catalog.show()
        self.close()


# ========== 3. ГЛАВНОЕ ОКНО (КАТАЛОГ) ==========
class MainWindow(QMainWindow, catUi_MainWindow):
    def __init__(self, user):
        super().__init__()
        self.setupUi(self)

        self.db = Database()
        self.user = user
        self.role = user.get('id_user_role', 0)

        # Логотип и имя пользователя
        pixmap = QPixmap('images/Icon.JPG')
        if not pixmap.isNull():
            self.label_logo.setPixmap(pixmap.scaled(50, 50, Qt.AspectRatioMode.KeepAspectRatio))
        self.label_name.setText(
            'Гость' if self.role == 0 else f"{user.get('lastname_user', '')} {user.get('name_user', '')}")

        # Настройка прав
        self.pushButton_add.hide()
        self.pushButton_update.hide()
        self.pushButton_delete.hide()
        self.pushButton_orders.hide()
        self.pushButton.hide()
        self.lineEdit_search.hide()
        self.comboBox_sort.hide()
        self.comboBox_manuc.hide()

        if self.role == 3:  # Клиент
            self.pushButton.show()
            self.lineEdit_search.show()
            self.comboBox_sort.show()
            self.comboBox_manuc.show()
        elif self.role == 2:  # Менеджер
            self.pushButton.show()
            self.lineEdit_search.show()
            self.comboBox_sort.show()
            self.comboBox_manuc.show()
            self.pushButton_orders.show()
        elif self.role == 1:  # Админ
            self.pushButton_add.show()
            self.pushButton_update.show()
            self.pushButton_delete.show()
            self.pushButton_orders.show()
            self.pushButton.show()
            self.lineEdit_search.show()
            self.comboBox_sort.show()
            self.comboBox_manuc.show()

        # Загрузка данных
        self.comboBox_sort.addItems(
            ["Название А-Я", "Название Я-А", "Цена ↑", "Цена ↓", "Количество ↑", "Количество ↓"])

        self.comboBox_manuc.addItem("Все категории", None)
        for cat in self.db.select("select * from pr_category"):
            self.comboBox_manuc.addItem(cat.get('name_pr_category', ''), cat.get('id_pr_category'))

        # Подключение кнопок
        self.pushButton_exit.clicked.connect(self.exit)
        self.lineEdit_search.textChanged.connect(self.load_products)
        self.comboBox_sort.currentIndexChanged.connect(self.load_products)
        self.comboBox_manuc.currentIndexChanged.connect(self.load_products)
        self.pushButton.clicked.connect(self.reset_filters)
        self.pushButton_delete.clicked.connect(self.delete_product)
        self.pushButton_orders.clicked.connect(self.open_orders)
        self.pushButton_add.clicked.connect(self.open_add_dialog)
        self.pushButton_update.clicked.connect(self.open_edit_dialog)

        self.load_products()

    def load_products(self):
        """Загружает и отображает товары"""
        self.listWidget_pr.clear()

        sql = """
            select p.id_pr, p.photo_name, p.pr_name, p.pr_price, p.count_on_sklad, p.discount,
                   pc.name_pr_category, m.manuc_name as name_maker, s.supplier_name
            from products p
            join pr_category pc on p.id_pr_category = pc.id_pr_category
            left join manufac m on p.id_manuc = m.id_manuc
            left join suppliers s on p.id_supplier = s.id_supplier
            where 1=1
        """
        params = []

        if self.role != 0:
            search = self.lineEdit_search.text().strip()
            if search:
                sql += " and p.pr_name like %s"
                params.append(f"%{search}%")

            cat_id = self.comboBox_manuc.currentData()
            if cat_id:
                sql += " and p.id_pr_category = %s"
                params.append(cat_id)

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

        if not products:
            item = QListWidgetItem("🔍 Ничего не найдено")
            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.listWidget_pr.addItem(item)
            return

        for p in products:
            item = QListWidgetItem()
            item.setSizeHint(QSize(250, 190))
            item.setData(Qt.ItemDataRole.UserRole, p.get('id_pr'))

            # Создаём карточку
            widget = QWidget()

            # Цвет фона
            if p.get('count_on_sklad', 0) == 0:
                widget.setStyleSheet("background-color: #ADD8E6;")
            elif p.get('discount', 0) > 15:
                widget.setStyleSheet("background-color: #2E8B57;")

            layout = QHBoxLayout(widget)

            # Фото
            photo = QLabel()
            pix = QPixmap(f"images/{p.get('photo_name', 'picture.png')}")
            if pix.isNull():
                pix = QPixmap("images/picture.png")
            photo.setPixmap(pix.scaled(80, 80, Qt.AspectRatioMode.KeepAspectRatio))
            layout.addWidget(photo)

            # Информация (левая часть)
            info = QVBoxLayout()
            info.addWidget(QLabel(f"<b>Категория:</b> {p.get('name_pr_category', '')}"))
            info.addWidget(QLabel(f"<b>Наименование:</b> {p.get('pr_name', '')}"))
            info.addWidget(QLabel(f"<b>Описание:</b> {p.get('pr_desciption', '')[:50]}..."))
            info.addWidget(QLabel(f"<b>Производитель:</b> {p.get('name_maker', '')}"))
            info.addWidget(QLabel(f"<b>Поставщик:</b> {p.get('supplier_name', '')}"))

            # Цена со скидкой
            price = float(p.get('pr_price', 0))
            discount = p.get('discount', 0)
            if discount > 0:
                final_price = price * (100 - discount) / 100
                info.addWidget(QLabel(
                    f'<b>Цена:</b> '
                    f'<span style="text-decoration: line-through; color: red;">{price:.2f} ₽</span> '
                    f'<b style="color: green;">{final_price:.2f} ₽</b>'
                ))
            else:
                info.addWidget(QLabel(f"<b>Цена:</b> {price:.2f} ₽"))

            info.addWidget(QLabel(f"<b>Единица измерения:</b> шт."))
            info.addWidget(QLabel(f"<b>Количество на складе:</b> {p.get('count_on_sklad', 0)} шт."))

            layout.addLayout(info)

            # ===== СКИДКА ОТДЕЛЬНЫМ ЛЕЙБЛОМ СПРАВА =====
            discount_label = QLabel(f"<b>Скидка</b><br>{discount}%")
            discount_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            discount_label.setStyleSheet("""
                QLabel {
                    border: 2px solid #ff6600;
                    border-radius: 10px;
                    padding: 5px;
                    background-color: #fff0e0;
                    font-size: 14px;
                }
            """)
            discount_label.setFixedWidth(70)
            layout.addWidget(discount_label)
            # ===========================================

            self.listWidget_pr.addItem(item)
            self.listWidget_pr.setItemWidget(item, widget)

    def reset_filters(self):
        self.lineEdit_search.clear()
        self.comboBox_manuc.setCurrentIndex(0)
        self.comboBox_sort.setCurrentIndex(0)
        self.load_products()

    def delete_product(self):
        if self.role != 1:
            QMessageBox.warning(self, "Ошибка", "Только администратор может удалять товары!")
            return
        item = self.listWidget_pr.currentItem()
        if not item:
            QMessageBox.warning(self, "Ошибка", "Выберите товар!")
            return
        if QMessageBox.question(self, "Подтверждение", "Удалить товар?",
                                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No) == QMessageBox.StandardButton.Yes:
            product_id = item.data(Qt.ItemDataRole.UserRole)
            if self.db.select("select 1 from order_items where id_pr=%s", (product_id,)):
                QMessageBox.critical(self, "Ошибка", "Товар в заказах, удалить нельзя!")
                return
            self.db.execute("delete from products where id_pr=%s", (product_id,))
            self.load_products()

    def open_add_dialog(self):
        if self.role != 1:
            QMessageBox.warning(self, "Ошибка", "Только администратор может добавлять товары!")
            return
        dialog = ProductDialog(self)
        if dialog.exec():
            self.load_products()

    def open_edit_dialog(self):
        if self.role != 1:
            QMessageBox.warning(self, "Ошибка", "Только администратор может редактировать товары!")
            return
        item = self.listWidget_pr.currentItem()
        if not item:
            QMessageBox.warning(self, "Ошибка", "Выберите товар!")
            return
        product = self.db.select_one("select * from products where id_pr=%s", (item.data(Qt.ItemDataRole.UserRole),))
        dialog = ProductDialog(self, product)
        if dialog.exec():
            self.load_products()

    def open_orders(self):
        if self.role not in [1, 2]:
            QMessageBox.warning(self, "Ошибка", "Нет прав!")
            return
        self.orders_win = OrdersWindow(self, self.user)
        self.orders_win.show()
        self.hide()

    def exit(self):
        self.auth = AuthWindow()
        self.auth.show()
        self.close()


# ========== 4. ОКНО ЗАКАЗОВ ==========
class OrdersWindow(QMainWindow, ordUi_MainWindow):
    def __init__(self, parent, user):
        super().__init__()
        self.setupUi(self)
        self.db = parent.db
        self.parent = parent
        self.user = user
        self.role = user.get('id_user_role', 0)

        pixmap = QPixmap('images/Icon.JPG')
        if not pixmap.isNull():
            self.label_logo.setPixmap(pixmap.scaled(40, 40, Qt.AspectRatioMode.KeepAspectRatio))
        self.label_name.setText(f"{user.get('lastname_user', '')} {user.get('name_user', '')}")

        if self.role == 2:
            self.pushButton_add_order.hide()
            self.pushButton_update_order.hide()

        self.pushButton_back.clicked.connect(self.back)
        self.pushButton_add_order.clicked.connect(self.add_order)
        self.pushButton_update_order.clicked.connect(self.edit_order)
        self.load_orders()

    def load_orders(self):
        self.listWidget_orders.clear()
        orders = self.db.select("""
            select o.*, so.name_status_order, da.delievery_add_name
            from orders o
            join status_order so on o.id_status_order = so.id_status_order
            join delievery_add da on o.id_delievery_add = da.id_delievery_add
        """)
        for order in orders:
            item = QListWidgetItem()
            item.setSizeHint(QSize(250, 110))
            item.setData(Qt.ItemDataRole.UserRole, order.get('id_order'))

            widget = QWidget()
            layout = QHBoxLayout(widget)
            info = QVBoxLayout()
            info.addWidget(QLabel(f"<b>{order.get('order_articl', '')}</b>"))
            info.addWidget(QLabel(f"Статус: {order.get('name_status_order', '')}"))
            info.addWidget(QLabel(f"Адрес: {order.get('delievery_add_name', '')}"))
            info.addWidget(QLabel(f"Дата заказа: {order.get('oder_date', '')}"))
            layout.addLayout(info)
            date_info = QVBoxLayout()
            date_info.addWidget(QLabel(f"<b>Дата доставки:</b>"))
            date_info.addWidget(QLabel(f"<b>{order.get('order_date_come', '')}</b>"))
            layout.addLayout(date_info)

            self.listWidget_orders.addItem(item)
            self.listWidget_orders.setItemWidget(item, widget)

    def add_order(self):
        dialog = OrderDialog(self)
        if dialog.exec():
            self.load_orders()

    def edit_order(self):
        item = self.listWidget_orders.currentItem()
        if not item:
            QMessageBox.warning(self, "Ошибка", "Выберите заказ!")
            return
        order = self.db.select_one("select * from orders where id_order=%s", (item.data(Qt.ItemDataRole.UserRole),))
        dialog = OrderDialog(self, order)
        if dialog.exec():
            self.load_orders()

    def back(self):
        self.parent.show()
        self.close()


# ========== 5. ДИАЛОГ ТОВАРА ==========
class ProductDialog(QDialog, Ui_Dialog):
    def __init__(self, parent, product=None):
        super().__init__(parent)
        self.setupUi(self)
        self.db = parent.db
        self.product = product
        self.photo_path = ""

        # Загрузка списков
        for cat in self.db.select("select * from pr_category"):
            self.ComboBox_cat.addItem(cat.get('name_pr_category', ''), cat.get('id_pr_category'))
        for m in self.db.select("select * from manufac"):
            self.ComboBox_manuc.addItem(m.get('manuc_name', ''), m.get('id_manuc'))
        for s in self.db.select("select * from suppliers"):
            self.ComboBox_supp.addItem(s.get('supplier_name', ''), s.get('id_supplier'))

        self.pushButton.clicked.connect(self.choose_photo)
        self.buttonBox.accepted.connect(self.save)

        if product:
            self.LineEdit_name.setText(product.get('pr_name', ''))
            self.textEdit_desc.setText(product.get('pr_desciption', ''))
            self.doubleSpinBox.setValue(float(product.get('pr_price', 0)))
            self.spinBox.setValue(product.get('discount', 0))
            self.spinBox_2.setValue(product.get('count_on_sklad', 0))
            self.ComboBox_cat.setCurrentIndex(self.ComboBox_cat.findData(product.get('id_pr_category')))
            self.ComboBox_manuc.setCurrentIndex(self.ComboBox_manuc.findData(product.get('id_manuc')))
            self.ComboBox_supp.setCurrentIndex(self.ComboBox_supp.findData(product.get('id_supplier')))

    def choose_photo(self):
        fname = QFileDialog.getOpenFileName(self, "Выберите фото", '', "Images *.png *.jpg *.jpeg")[0]
        if fname:
            self.photo_path = fname
            self.label_2.setPixmap(QPixmap(fname).scaled(100, 100, Qt.AspectRatioMode.KeepAspectRatio))

    def save(self):
        name = self.LineEdit_name.text().strip()
        if not name:
            QMessageBox.warning(self, "Ошибка", "Введите название!")
            return

        photo = self.product.get('photo_name', 'picture.png') if self.product else 'picture.png'
        if self.photo_path:
            photo = os.path.basename(self.photo_path)
            shutil.copy(self.photo_path, f"images/{photo}")

        if self.product:
            self.db.execute("""
                update products set pr_name=%s, pr_price=%s, id_supplier=%s, id_manuc=%s, 
                id_pr_category=%s, discount=%s, count_on_sklad=%s, pr_desciption=%s, photo_name=%s
                where id_pr=%s
            """, (name, self.doubleSpinBox.value(), self.ComboBox_supp.currentData(),
                  self.ComboBox_manuc.currentData(), self.ComboBox_cat.currentData(),
                  self.spinBox.value(), self.spinBox_2.value(), self.textEdit_desc.toPlainText(),
                  photo, self.product.get('id_pr')))
        else:
            self.db.execute("""
                insert into products (articl_pr, pr_name, count_name, pr_price, id_supplier, 
                id_manuc, id_pr_category, discount, count_on_sklad, pr_desciption, photo_name) 
                values (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (f"ART{random.randint(1000, 9999)}", name, 'шт.', self.doubleSpinBox.value(),
                  self.ComboBox_supp.currentData(), self.ComboBox_manuc.currentData(),
                  self.ComboBox_cat.currentData(), self.spinBox.value(), self.spinBox_2.value(),
                  self.textEdit_desc.toPlainText(), photo))
        self.accept()


# ========== 6. ДИАЛОГ ЗАКАЗА ==========
class OrderDialog(QDialog, ordUi_Dialog):
    def __init__(self, parent, order=None):
        super().__init__(parent)
        self.setupUi(self)
        self.db = parent.db
        self.order = order

        # Загрузка списков
        for addr in self.db.select("select * from delievery_add"):
            self.ComboBox_address.addItem(addr.get('delievery_add_name', ''), addr.get('id_delievery_add'))
        for status in self.db.select("select * from status_order"):
            self.ComboBox_status.addItem(status.get('name_status_order', ''), status.get('id_status_order'))
        for user in self.db.select("select * from users where id_user_role = 3"):
            self.comboBox_client.addItem(f"{user.get('lastname_user', '')} {user.get('name_user', '')}",
                                         user.get('id_user'))
        for p in self.db.select("select * from products"):
            self.comboBox_pr.addItem(p.get('pr_name', ''), {'id': p.get('id_pr'), 'price': float(p.get('pr_price', 0))})

        self.pushButton_add_pr.clicked.connect(self.add_product)
        self.pushButton_delete_pr.clicked.connect(self.del_product)
        self.buttonBox.accepted.connect(self.save)

        if order:
            self.load_order()
        else:
            self.LineEdit_art.setText(f"ORD{random.randint(1000, 9999)}")
            self.label_code.setText(str(random.randint(100, 999)))
            self.label_date_order.setText(QDate.currentDate().toString('yyyy-MM-dd'))
            self.dateEdit_date.setDate(QDate.currentDate().addDays(3))

    def load_order(self):
        self.LineEdit_art.setText(self.order.get('order_articl', ''))
        self.label_code.setText(self.order.get('code_to_give', ''))
        self.label_date_order.setText(str(self.order.get('oder_date', '')))
        if self.order.get('order_date_come'):
            self.dateEdit_date.setDate(QDate.fromString(str(self.order.get('order_date_come')), 'yyyy-MM-dd'))
        self.ComboBox_address.setCurrentIndex(self.ComboBox_address.findData(self.order.get('id_delievery_add')))
        self.ComboBox_status.setCurrentIndex(self.ComboBox_status.findData(self.order.get('id_status_order')))
        self.comboBox_client.setCurrentIndex(self.comboBox_client.findData(self.order.get('id_user')))

        items = self.db.select(
            "select oi.*, p.pr_name from order_items oi join products p on oi.id_pr=p.id_pr where oi.id_order=%s",
            (self.order.get('id_order'),))
        for item in items:
            row = self.tableWidget_pr_in_order.rowCount()
            self.tableWidget_pr_in_order.insertRow(row)
            name_item = QTableWidgetItem(item.get('pr_name', ''))
            name_item.setData(Qt.ItemDataRole.UserRole, item.get('id_pr'))
            self.tableWidget_pr_in_order.setItem(row, 0, name_item)
            self.tableWidget_pr_in_order.setItem(row, 1, QTableWidgetItem(str(item.get('total_count', 0))))
            self.tableWidget_pr_in_order.setItem(row, 2, QTableWidgetItem(str(item.get('total_price', 0))))

    def add_product(self):
        row = self.tableWidget_pr_in_order.rowCount()
        self.tableWidget_pr_in_order.insertRow(row)
        data = self.comboBox_pr.currentData()
        self.tableWidget_pr_in_order.setItem(row, 0, QTableWidgetItem(self.comboBox_pr.currentText()))
        self.tableWidget_pr_in_order.setItem(row, 1, QTableWidgetItem(str(self.spinBox_count_pr.value())))
        self.tableWidget_pr_in_order.setItem(row, 2,
                                             QTableWidgetItem(f"{self.spinBox_count_pr.value() * data['price']:.2f}"))
        self.tableWidget_pr_in_order.item(row, 0).setData(Qt.ItemDataRole.UserRole, data['id'])

    def del_product(self):
        row = self.tableWidget_pr_in_order.currentRow()
        if row >= 0:
            self.tableWidget_pr_in_order.removeRow(row)

    def save(self):
        if not self.LineEdit_art.text().strip():
            QMessageBox.warning(self, "Ошибка", "Введите артикул!")
            return

        if self.order:
            self.db.execute(
                "update orders set order_articl=%s, order_date_come=%s, id_delievery_add=%s, id_status_order=%s where id_order=%s",
                (self.LineEdit_art.text(), self.dateEdit_date.date().toString('yyyy-MM-dd'),
                 self.ComboBox_address.currentData(), self.ComboBox_status.currentData(), self.order.get('id_order')))
            order_id = self.order.get('id_order')
            self.db.execute("delete from order_items where id_order=%s", (order_id,))
        else:
            self.db.execute(
                "insert into orders (order_articl, oder_date, order_date_come, id_delievery_add, id_user, code_to_give, id_status_order) values (%s,%s,%s,%s,%s,%s,%s)",
                (self.LineEdit_art.text(), self.label_date_order.text(),
                 self.dateEdit_date.date().toString('yyyy-MM-dd'),
                 self.ComboBox_address.currentData(), self.comboBox_client.currentData(), self.label_code.text(),
                 self.ComboBox_status.currentData()))
            order_id = self.db.select_one("select max(id_order) as id from orders").get('id')

        for row in range(self.tableWidget_pr_in_order.rowCount()):
            self.db.execute("insert into order_items (id_order, id_pr, total_count, total_price) values (%s,%s,%s,%s)",
                            (order_id, self.tableWidget_pr_in_order.item(row, 0).data(Qt.ItemDataRole.UserRole),
                             int(self.tableWidget_pr_in_order.item(row, 1).text()),
                             float(self.tableWidget_pr_in_order.item(row, 2).text())))
        self.accept()


# ========== 7. ЗАПУСК ==========
if __name__ == '__main__':
    app = QApplication(sys.argv)
    if not os.path.exists('images'):
        os.makedirs('images')
    window = AuthWindow()
    window.show()
    sys.exit(app.exec())