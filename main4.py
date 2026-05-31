# ============================================================
# БЛОК 1: ИМПОРТЫ (подключаем нужные библиотеки)
# ============================================================

import sys  # Для работы с системными функциями (закрытие приложения)
import os  # Для работы с файлами и папками (создание папки images)
import pymysql  # Для подключения к базе данных MySQL
import shutil  # Для копирования файлов (фото товаров)
import random  # Для генерации случайных чисел (артикулы, коды)
from PyQt6.QtWidgets import *  # Все виджеты PyQt6 (кнопки, окна, метки)
from PyQt6.QtGui import *  # Графические компоненты (картинки, шрифты)
from PyQt6.QtCore import *  # Основные функции PyQt6 (даты, время)

# ============================================================
# БЛОК 2: ИМПОРТ UI-ФАЙЛОВ (окна из Qt Designer)
# ============================================================

from Auth_interf import Ui_MainWindow  # Окно авторизации
from Cat_interf import catUi_MainWindow  # Окно каталога товаров
from Form_pr_interf import Ui_Dialog  # Диалог добавления/редактирования ТОВАРА
from Orders_interf import ordUi_MainWindow  # Окно списка ЗАКАЗОВ
from Form_Orders_interf import ordUi_Dialog  # Диалог добавления/редактирования ЗАКАЗА


# ============================================================
# БЛОК 3: КЛАСС БАЗЫ ДАННЫХ
# ============================================================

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



# ============================================================
# БЛОК 4: ОКНО АВТОРИЗАЦИИ (ВХОД В СИСТЕМУ)
# ============================================================

class AuthWindow(QMainWindow, Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.db = Database()

        # Загружаем логотип
        pix = QPixmap('images/Icon.JPG')
        if not pix.isNull():
            self.label_logo.setPixmap(pix.scaled(
                self.label_logo.width(), self.label_logo.height(),
                Qt.AspectRatioMode.KeepAspectRatio))

        # Подключаем кнопки
        self.pushButton_enter.clicked.connect(self.login)
        self.pushButton_guest.clicked.connect(self.guest)

    def login(self):
        login = self.lineEdit_login.text().strip()
        pwd = self.lineEdit_password.text().strip()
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
        else:
            QMessageBox.warning(self, "Ошибка", "Неверный логин или пароль!")

    def guest(self):
        guest = {
            'id_user_role': 0,  # Роль гостя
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


# ============================================================
# БЛОК 5: ГЛАВНОЕ ОКНО - КАТАЛОГ ТОВАРОВ
# ============================================================













class MainWindow(QMainWindow, catUi_MainWindow):
    def __init__(self, user):
        super().__init__()
        self.setupUi(self)
        self.db = Database()
        self.user = user
        self.role = user.get('id_user_role', 0)

        # Логотип
        pix = QPixmap('images/Icon.JPG')
        if not pix.isNull():
            self.label_logo.setPixmap(pix.scaled(50, 50, Qt.AspectRatioMode.KeepAspectRatio))

        # Имя пользователя
        if self.role == 0:
            self.label_name.setText('Гость')
        else:
            self.label_name.setText(f"{user.get('lastname_user', '')} {user.get('name_user', '')}")

        # ===== НАСТРОЙКА ПРАВ ДОСТУПА =====
        for btn in [self.pushButton_add, self.pushButton_update, self.pushButton_delete,
                    self.pushButton_orders, self.pushButton, self.lineEdit_search,
                    self.comboBox_sort, self.comboBox_manuc]:
            btn.hide()

        # if self.role == 3:  # Клиент
        #     for btn in [self.pushButton, self.lineEdit_search, self.comboBox_sort, self.comboBox_manuc]:
        #         btn.show()
        if self.role == 2:  # Менеджер
            for btn in [self.pushButton, self.lineEdit_search, self.comboBox_sort, self.comboBox_manuc,
                        self.pushButton_orders]:
                btn.show()
        elif self.role == 1:  # Администратор
            for btn in [self.pushButton_add, self.pushButton_update, self.pushButton_delete, self.pushButton_orders,
                        self.pushButton, self.lineEdit_search, self.comboBox_sort, self.comboBox_manuc]:
                btn.show()

        # ===== ЗАГРУЗКА ДАННЫХ ДЛЯ ВЫПАДАЮЩИХ СПИСКОВ =====
        self.comboBox_sort.addItems([
            "Название А-Я", "Название Я-А",
            "Цена ↑", "Цена ↓",
            "Количество ↑", "Количество ↓"
        ])

        self.comboBox_manuc.addItem("Все категории", None)
        for cat in self.db.select("select * from pr_category"):
            self.comboBox_manuc.addItem(cat['name_pr_category'], cat['id_pr_category'])

        # ===== ПОДКЛЮЧЕНИЕ КНОПОК =====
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

    # ===== РАБОТА С ТОВАРАМИ =====

    def add_product(self):
        if self.role != 1:
            QMessageBox.warning(self, "Ошибка", "Только администратор!")
            return
        dialog = ProductDialog(self)
        if dialog.exec():
            self.load_products()

    def edit_product(self):
        if self.role != 1:
            QMessageBox.warning(self, "Ошибка", "Только администратор!")
            return
        item = self.listWidget_pr.currentItem()
        if not item:
            QMessageBox.warning(self, "Ошибка", "Выберите товар!")
            return
        product = self.db.select_one("select * from products where id_pr=%s",
                                     (item.data(Qt.ItemDataRole.UserRole),))
        dialog = ProductDialog(self, product)
        if dialog.exec():
            self.load_products()

    def delete_product(self):
        if self.role != 1:
            QMessageBox.warning(self, "Ошибка", "Только администратор!")
            return
        item = self.listWidget_pr.currentItem()
        if not item:
            QMessageBox.warning(self, "Ошибка", "Выберите товар!")
            return
        if QMessageBox.question(self, "Подтверждение", "Удалить товар?",
                                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No) == QMessageBox.StandardButton.Yes:
            pid = item.data(Qt.ItemDataRole.UserRole)
            if self.db.select("select 1 from order_items where id_pr=%s", (pid,)):
                QMessageBox.critical(self, "Ошибка", "Товар в заказах!")
                return
            self.db.execute("delete from products where id_pr=%s", (pid,))
            self.load_products()

    def load_products(self):
        self.listWidget_pr.clear()

        sql = """
            select p.id_pr, p.photo_name, p.pr_name, p.pr_price, p.count_on_sklad, p.discount, p.pr_desciption,
                   pc.name_pr_category, m.manuc_name as name_maker, s.supplier_name
            from products p
            join pr_category pc on p.id_pr_category = pc.id_pr_category
            left join manufac m on p.id_manuc = m.id_manuc
            left join suppliers s on p.id_supplier = s.id_supplier
            where 1=1
        """
        params = []

        if self.role != 0:
            # Поиск
            s = self.lineEdit_search.text().strip()
            if s:
                sql += " and p.pr_name like %s"
                params.append(f"%{s}%")

            # Фильтр по категории
            cid = self.comboBox_manuc.currentData()
            if cid:
                sql += " and p.id_pr_category = %s"
                params.append(cid)

            # Сортировка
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
            item.setData(Qt.ItemDataRole.UserRole, p['id_pr'])

            # Карточка товара
            widget = QWidget()
            if p['count_on_sklad'] == 0:
                widget.setStyleSheet("background-color: #ADD8E6;")
            elif p['discount'] > 15:
                widget.setStyleSheet("background-color: #2E8B57;")

            layout = QHBoxLayout(widget)

            # Фото
            photo = QLabel()
            pix = QPixmap(f"images/{p.get('photo_name', 'picture.png')}")
            if pix.isNull():
                pix = QPixmap("images/picture.png")
            photo.setPixmap(pix.scaled(80, 80, Qt.AspectRatioMode.KeepAspectRatio))
            layout.addWidget(photo)

            # Информация
            info = QVBoxLayout()
            info.addWidget(QLabel(f"<b>Категория:</b> {p['name_pr_category']}"))
            info.addWidget(QLabel(f"<b>Наименование:</b> {p['pr_name']}"))
            info.addWidget(QLabel(f"<b>Описание:</b> {p.get('pr_desciption', '')[:50]}..."))
            info.addWidget(QLabel(f"<b>Производитель:</b> {p.get('name_maker', '')}"))
            info.addWidget(QLabel(f"<b>Поставщик:</b> {p.get('supplier_name', '')}"))

            # Цена со скидкой
            price, disc = float(p['pr_price']), p['discount']
            if disc > 0:
                final_price = price * (100 - disc) / 100
                info.addWidget(QLabel(
                    f'<b>Цена:</b> <span style="text-decoration: line-through; color: red;">{price:.2f} ₽</span> '
                    f'<b style="color: green;">{final_price:.2f} ₽</b>'
                ))
            else:
                info.addWidget(QLabel(f"<b>Цена:</b> {price:.2f} ₽"))

            info.addWidget(QLabel(f"<b>Единица измерения:</b> шт."))
            info.addWidget(QLabel(f"<b>Количество на складе:</b> {p['count_on_sklad']} шт."))
            layout.addLayout(info)

            # Скидка справа
            dl = QLabel(f"<b>Скидка</b><br>{disc}%")
            dl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            dl.setStyleSheet(
                "border: 2px solid #ff6600; border-radius: 10px; padding: 5px; "
                "background-color: #fff0e0; font-size: 14px;"
            )
            dl.setFixedWidth(70)
            layout.addWidget(dl)

            self.listWidget_pr.addItem(item)
            self.listWidget_pr.setItemWidget(item, widget)

    def reset_filters(self):
        self.lineEdit_search.clear()
        self.comboBox_manuc.setCurrentIndex(0)
        self.comboBox_sort.setCurrentIndex(0)
        self.load_products()

    # ===== РАБОТА С ЗАКАЗАМИ (только вызов окна) =====

    def open_orders(self):
        if self.role not in [1, 2]:
            QMessageBox.warning(self, "Ошибка", "Нет прав!")
            return
        self.orders_win = OrdersWindow(self, self.user)
        self.orders_win.show()
        self.hide()


# ============================================================
# БЛОК 6: ДИАЛОГ ДОБАВЛЕНИЯ/РЕДАКТИРОВАНИЯ ТОВАРА
# ============================================================

class ProductDialog(QDialog, Ui_Dialog):
    def __init__(self, parent, product=None):
        super().__init__(parent)
        self.setupUi(self)
        self.db = parent.db
        self.product = product
        self.photo_path = ""

        # Заполняем выпадающие списки
        for cat in self.db.select("select * from pr_category"):
            self.ComboBox_cat.addItem(cat['name_pr_category'], cat['id_pr_category'])
        for m in self.db.select("select * from manufac"):
            self.ComboBox_manuc.addItem(m['manuc_name'], m['id_manuc'])
        for s in self.db.select("select * from suppliers"):
            self.ComboBox_supp.addItem(s['supplier_name'], s['id_supplier'])

        self.pushButton.clicked.connect(self.choose_photo)
        self.buttonBox.accepted.connect(self.save)

        if product:
            self.LineEdit_name.setText(product['pr_name'])
            self.textEdit_desc.setText(product['pr_desciption'])
            self.doubleSpinBox.setValue(float(product['pr_price']))
            self.spinBox.setValue(product['discount'])
            self.spinBox_2.setValue(product['count_on_sklad'])
            self.ComboBox_cat.setCurrentIndex(self.ComboBox_cat.findData(product['id_pr_category']))
            self.ComboBox_manuc.setCurrentIndex(self.ComboBox_manuc.findData(product['id_manuc']))
            self.ComboBox_supp.setCurrentIndex(self.ComboBox_supp.findData(product['id_supplier']))

    def choose_photo(self):
        fname = QFileDialog.getOpenFileName(self, "Выберите фото", '', "*.png *.jpg *.jpeg")[0]
        if fname:
            self.photo_path = fname
            self.label_2.setPixmap(QPixmap(fname).scaled(100, 100, Qt.AspectRatioMode.KeepAspectRatio))

    def save(self):
        name = self.LineEdit_name.text().strip()
        if not name:
            QMessageBox.warning(self, "Ошибка", "Введите название!")
            return

        photo = self.product['photo_name'] if self.product else 'picture.png'
        if self.photo_path:
            photo = os.path.basename(self.photo_path)
            shutil.copy(self.photo_path, f"images/{photo}")

        if self.product:
            self.db.execute("""update products set pr_name=%s, pr_price=%s, id_supplier=%s, id_manuc=%s, 
                id_pr_category=%s, discount=%s, count_on_sklad=%s, pr_desciption=%s, photo_name=%s where id_pr=%s""",
                            (name, self.doubleSpinBox.value(), self.ComboBox_supp.currentData(),
                             self.ComboBox_manuc.currentData(), self.ComboBox_cat.currentData(),
                             self.spinBox.value(), self.spinBox_2.value(), self.textEdit_desc.toPlainText(),
                             photo, self.product['id_pr']))
        else:
            self.db.execute("""insert into products (articl_pr, pr_name, count_name, pr_price, id_supplier, 
                id_manuc, id_pr_category, discount, count_on_sklad, pr_desciption, photo_name) 
                values (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                            (f"ART{random.randint(1000, 9999)}", name, 'шт.', self.doubleSpinBox.value(),
                             self.ComboBox_supp.currentData(), self.ComboBox_manuc.currentData(),
                             self.ComboBox_cat.currentData(), self.spinBox.value(), self.spinBox_2.value(),
                             self.textEdit_desc.toPlainText(), photo))
        self.accept()


# ============================================================
# БЛОК 7: ОКНО ЗАКАЗОВ
# ============================================================

class OrdersWindow(QMainWindow, ordUi_MainWindow):
    def __init__(self, parent, user):
        super().__init__()
        self.setupUi(self)
        self.db = parent.db
        self.parent = parent
        self.user = user
        self.role = user.get('id_user_role', 0)

        pix = QPixmap('images/Icon.JPG')
        if not pix.isNull():
            self.label_logo.setPixmap(pix.scaled(40, 40, Qt.AspectRatioMode.KeepAspectRatio))

        self.label_name.setText(f"{user.get('lastname_user', '')} {user.get('name_user', '')}")

        # Права для менеджера
        if self.role == 2:
            self.pushButton_add_order.hide()
            self.pushButton_update_order.hide()

        # Подключаем кнопки
        self.pushButton_back.clicked.connect(self.back)
        self.pushButton_add_order.clicked.connect(self.add_order)
        self.pushButton_update_order.clicked.connect(self.edit_order)
        self.load_orders()

    def back(self):
        self.parent.show()
        self.close()

    def load_orders(self):
        self.listWidget_orders.clear()
        orders = self.db.select("""
            select o.*, so.name_status_order, da.delievery_add_name
            from orders o
            join status_order so on o.id_status_order = so.id_status_order
            join delievery_add da on o.id_delievery_add = da.id_delievery_add
        """)

        for o in orders:
            item = QListWidgetItem()
            item.setSizeHint(QSize(250, 110))
            item.setData(Qt.ItemDataRole.UserRole, o['id_order'])

            widget = QWidget()
            layout = QHBoxLayout(widget)

            info = QVBoxLayout()
            info.addWidget(QLabel(f"<b>{o['order_articl']}</b>"))
            info.addWidget(QLabel(f"Статус: {o['name_status_order']}"))
            info.addWidget(QLabel(f"Адрес: {o['delievery_add_name']}"))
            info.addWidget(QLabel(f"Дата заказа: {o['oder_date']}"))
            layout.addLayout(info)

            date_info = QVBoxLayout()
            date_info.addWidget(QLabel("<b>Дата доставки:</b>"))
            date_info.addWidget(QLabel(f"<b>{o['order_date_come']}</b>"))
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
        order = self.db.select_one("select * from orders where id_order=%s",
                                   (item.data(Qt.ItemDataRole.UserRole),))
        dialog = OrderDialog(self, order)
        if dialog.exec():
            self.load_orders()


# ============================================================
# БЛОК 8: ДИАЛОГ ДОБАВЛЕНИЯ/РЕДАКТИРОВАНИЯ ЗАКАЗА
# ============================================================

class OrderDialog(QDialog, ordUi_Dialog):
    def __init__(self, parent, order=None):
        super().__init__(parent)
        self.setupUi(self)
        self.db = parent.db
        self.order = order

        # Заполняем выпадающие списки
        for addr in self.db.select("select * from delievery_add"):
            self.ComboBox_address.addItem(addr['delievery_add_name'], addr['id_delievery_add'])
        for status in self.db.select("select * from status_order"):
            self.ComboBox_status.addItem(status['name_status_order'], status['id_status_order'])
        for user in self.db.select("select * from users where id_user_role = 3"):
            self.comboBox_client.addItem(f"{user['lastname_user']} {user['name_user']}", user['id_user'])
        for p in self.db.select("select * from products"):
            self.comboBox_pr.addItem(p['pr_name'], {'id': p['id_pr'], 'price': float(p['pr_price'])})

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

    def del_product(self):
        row = self.tableWidget_pr_in_order.currentRow()
        if row >= 0:
            self.tableWidget_pr_in_order.removeRow(row)

    def load_order(self):
        o = self.order
        self.LineEdit_art.setText(o['order_articl'])
        self.label_code.setText(o['code_to_give'])
        self.label_date_order.setText(str(o['oder_date']))
        if o.get('order_date_come'):
            self.dateEdit_date.setDate(QDate.fromString(str(o['order_date_come']), 'yyyy-MM-dd'))
        self.ComboBox_address.setCurrentIndex(self.ComboBox_address.findData(o['id_delievery_add']))
        self.ComboBox_status.setCurrentIndex(self.ComboBox_status.findData(o['id_status_order']))
        self.comboBox_client.setCurrentIndex(self.comboBox_client.findData(o['id_user']))

        items = self.db.select(
            "select oi.*, p.pr_name from order_items oi join products p on oi.id_pr=p.id_pr where oi.id_order=%s",
            (o['id_order'],))
        for item in items:
            row = self.tableWidget_pr_in_order.rowCount()
            self.tableWidget_pr_in_order.insertRow(row)
            name_item = QTableWidgetItem(item['pr_name'])
            name_item.setData(Qt.ItemDataRole.UserRole, item['id_pr'])
            self.tableWidget_pr_in_order.setItem(row, 0, name_item)
            self.tableWidget_pr_in_order.setItem(row, 1, QTableWidgetItem(str(item['total_count'])))
            self.tableWidget_pr_in_order.setItem(row, 2, QTableWidgetItem(str(item['total_price'])))

    def add_product(self):
        row = self.tableWidget_pr_in_order.rowCount()
        self.tableWidget_pr_in_order.insertRow(row)
        data = self.comboBox_pr.currentData()
        if data:
            self.tableWidget_pr_in_order.setItem(row, 0, QTableWidgetItem(self.comboBox_pr.currentText()))
            self.tableWidget_pr_in_order.setItem(row, 1, QTableWidgetItem(str(self.spinBox_count_pr.value())))
            self.tableWidget_pr_in_order.setItem(row, 2, QTableWidgetItem(
                f"{self.spinBox_count_pr.value() * data['price']:.2f}"))
            self.tableWidget_pr_in_order.item(row, 0).setData(Qt.ItemDataRole.UserRole, data['id'])

    def save(self):
        if not self.LineEdit_art.text().strip():
            QMessageBox.warning(self, "Ошибка", "Введите артикул!")
            return

        if self.order:
            self.db.execute(
                "update orders set order_articl=%s, order_date_come=%s, id_delievery_add=%s, id_status_order=%s where id_order=%s",
                (self.LineEdit_art.text(), self.dateEdit_date.date().toString('yyyy-MM-dd'),
                 self.ComboBox_address.currentData(), self.ComboBox_status.currentData(), self.order['id_order']))
            oid = self.order['id_order']
            self.db.execute("delete from order_items where id_order=%s", (oid,))
        else:
            self.db.execute(
                "insert into orders (order_articl, oder_date, order_date_come, id_delievery_add, id_user, code_to_give, id_status_order) values (%s,%s,%s,%s,%s,%s,%s)",
                (self.LineEdit_art.text(), self.label_date_order.text(),
                 self.dateEdit_date.date().toString('yyyy-MM-dd'),
                 self.ComboBox_address.currentData(), self.comboBox_client.currentData(), self.label_code.text(),
                 self.ComboBox_status.currentData()))
            oid = self.db.select_one("select max(id_order) as id from orders")['id']

        for r in range(self.tableWidget_pr_in_order.rowCount()):
            item = self.tableWidget_pr_in_order.item(r, 0)
            if item:
                self.db.execute(
                    "insert into order_items (id_order, id_pr, total_count, total_price) values (%s,%s,%s,%s)",
                    (oid, item.data(Qt.ItemDataRole.UserRole), int(self.tableWidget_pr_in_order.item(r, 1).text()),
                     float(self.tableWidget_pr_in_order.item(r, 2).text())))

        QMessageBox.information(self, "Успех", "Заказ сохранён!")
        self.accept()


# ============================================================
# БЛОК 9: ЗАПУСК ПРИЛОЖЕНИЯ
# ============================================================

if __name__ == '__main__':
    app = QApplication(sys.argv)
    os.makedirs('images', exist_ok=True)
    window = AuthWindow()
    window.show()
    sys.exit(app.exec())