import sys
import pymysql
from PyQt6.QtGui import *
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
import shutil
import random

from Auth_interf import Ui_MainWindow
from Cat_interf import catUi_MainWindow
from Form_pr_interf import Ui_Dialog
from Orders_interf import ordUi_MainWindow
from Form_Orders_interf import ordUi_Dialog


# ============================================
# ВСПОМОГАТЕЛЬНАЯ ФУНКЦИЯ ДЛЯ ЛОГОТИПА
# ============================================
def setup_logo(label):
    """Загружает и устанавливает логотип на указанную метку"""
    pixmap = QPixmap('images/Icon.JPG')
    if pixmap.isNull():
        return
    pixmap = pixmap.scaled(label.width(), label.height(),
                           Qt.AspectRatioMode.KeepAspectRatio)
    label.setPixmap(pixmap)


# ============================================
# КЛАСС ДЛЯ РАБОТЫ С БАЗОЙ ДАННЫХ
# ============================================
class Database():
    def __init__(self):
        """Подключение к базе данных MySQL"""
        self.connection = pymysql.connect(
            host='localhost',
            user='root',
            password='',
            database='demo_shoes_22052026',
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )

    def select(self, sql, params=None):
        """Получить несколько записей из базы"""
        with self.connection.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()

    def select_one(self, sql, params=None):
        """Получить одну запись из базы"""
        with self.connection.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchone()

    def execute(self, sql, params=None):
        """Выполнить запрос на изменение данных (INSERT, UPDATE, DELETE)"""
        with self.connection.cursor() as cur:
            cur.execute(sql, params)
            self.connection.commit()

    def close(self):
        """Закрыть соединение с базой"""
        self.connection.close()


# ============================================
# РОЛИ ПОЛЬЗОВАТЕЛЕЙ (id_user_role):
# 0 - Гость (только просмотр)
# 1 - Администратор (полный доступ)
# 2 - Менеджер (просмотр + заказы)
# 3 - Клиент (просмотр + поиск + фильтры)
# ============================================


# ============================================
# ОКНО АВТОРИЗАЦИИ
# ============================================
class AuthWindow(QMainWindow, Ui_MainWindow):
    """Окно входа в систему"""

    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.db = Database()
        setup_logo(self.label_logo)

        # Подключаем кнопки
        self.pushButton_guest.clicked.connect(self.open_guest)  # Вход как гость
        self.pushButton_enter.clicked.connect(self.login)  # Вход с паролем

    def login(self):
        """Вход зарегистрированного пользователя"""
        login = self.lineEdit_login.text().strip()
        password = self.lineEdit_password.text().strip()

        # Проверяем, что поля не пустые
        if not login or not password:
            QMessageBox.warning(self, "Предупреждение", "Введите логин и пароль!")
            return

        # Ищем пользователя в базе
        user = self.db.select("select * from users where user_login=%s and user_password=%s",
                              (login, password))

        if user:
            # Успешный вход - открываем каталог
            self.catalog = MainWindow(user[0])
            self.catalog.show()
            self.close()
            QMessageBox.information(self, "Информация", f"Добро пожаловать, {user[0].get('lastname_user', '')}!")
        else:
            QMessageBox.warning(self, "Ошибка", "Неверный логин или пароль!")

    def open_guest(self):
        """Вход без регистрации (гость)"""
        guest_user = {
            'id_user_role': 0,  # Роль "Гость"
            'id_user': 0,
            'lastname_user': 'Гость',
            'name_user': '',
            'middlename_user': '',
            'user_login': '',
            'user_password': ''
        }
        self.catalog = MainWindow(guest_user)
        self.catalog.show()
        self.close()


# ============================================
# ГЛАВНОЕ ОКНО - КАТАЛОГ ТОВАРОВ
# ============================================
class MainWindow(QMainWindow, catUi_MainWindow):
    """Главное окно с каталогом товаров"""

    def __init__(self, user):
        super().__init__()
        self.setupUi(self)

        # Сохраняем данные пользователя
        self.db = Database()
        self.user = user
        self.role = user.get('id_user_role', 0)  # 0-гость, 1-админ, 2-менеджер, 3-клиент

        setup_logo(self.label_logo)

        # Показываем имя пользователя
        if self.role == 0:
            self.label_name.setText('Гость')
        else:
            fio = f"{self.user.get('lastname_user', '')} {self.user.get('name_user', '')}"
            self.label_name.setText(fio)

        # Настраиваем какие кнопки показывать в зависимости от роли
        self.setup_permissions()

        # Загружаем данные
        self.load_sort()  # Загружаем варианты сортировки
        self.load_manuc()  # Загружаем список категорий
        self.load_products()  # Загружаем товары

        # Подключаем кнопки к действиям
        self.pushButton_exit.clicked.connect(self.exit)  # Выход
        self.lineEdit_search.textChanged.connect(self.load_products)  # Поиск
        self.comboBox_sort.currentIndexChanged.connect(self.load_products)  # Сортировка
        self.comboBox_manuc.currentIndexChanged.connect(self.load_products)  # Фильтр по категории
        self.pushButton.clicked.connect(self.reset_filters)  # Сброс фильтров
        self.pushButton_delete.clicked.connect(self.delete_product)  # Удаление товара
        self.pushButton_orders.clicked.connect(self.open_orders)  # Заказы
        self.pushButton_add.clicked.connect(self.open_add_dialog)  # Добавление товара
        self.pushButton_update.clicked.connect(self.open_edit_dialog)  # Редактирование товара

    def setup_permissions(self):
        """Настройка видимости кнопок в зависимости от роли пользователя"""

        # Гость (role=0) - только просмотр
        if self.role == 0:
            self.groupBox.show()
            self.groupBox.setTitle("Каталог товаров")
            self.pushButton_add.hide()
            self.pushButton_update.hide()
            self.pushButton_delete.hide()
            self.pushButton_orders.hide()
            self.pushButton.hide()
            self.lineEdit_search.hide()
            self.comboBox_sort.hide()
            self.comboBox_manuc.hide()

        # Клиент (role=3) - просмотр + поиск + фильтры
        elif self.role == 3:
            self.groupBox.show()
            self.groupBox.setTitle("Каталог товаров")
            self.pushButton_add.hide()
            self.pushButton_update.hide()
            self.pushButton_delete.hide()
            self.pushButton_orders.hide()
            self.pushButton.show()
            self.lineEdit_search.show()
            self.comboBox_sort.show()
            self.comboBox_manuc.show()

        # Менеджер (role=2) - просмотр + поиск + заказы
        elif self.role == 2:
            self.groupBox.show()
            self.groupBox.setTitle("Каталог товаров")
            self.pushButton_add.hide()
            self.pushButton_update.hide()
            self.pushButton_delete.hide()
            self.pushButton_orders.show()  # Только у менеджера есть кнопка заказов
            self.pushButton.show()
            self.lineEdit_search.show()
            self.comboBox_sort.show()
            self.comboBox_manuc.show()

        # Администратор (role=1) - полный доступ
        elif self.role == 1:
            self.groupBox.show()
            self.groupBox.setTitle("Управление товарами")
            self.pushButton_add.show()
            self.pushButton_update.show()
            self.pushButton_delete.show()
            self.pushButton_orders.show()
            self.pushButton.show()
            self.lineEdit_search.show()
            self.comboBox_sort.show()
            self.comboBox_manuc.show()

    def load_sort(self):
        """Загружает варианты сортировки в выпадающий список"""
        self.comboBox_sort.clear()
        self.comboBox_sort.addItem("Название А-Я")
        self.comboBox_sort.addItem("Название Я-А")
        self.comboBox_sort.addItem("Цена ↑")
        self.comboBox_sort.addItem("Цена ↓")

    def load_manuc(self):
        """Загружает список категорий товаров"""
        self.comboBox_manuc.clear()
        self.comboBox_manuc.addItem("Все категории")

        # Получаем категории из базы
        categories = self.db.select("select * from pr_category")
        for cat in categories:
            self.comboBox_manuc.addItem(
                cat.get('name_pr_category', ''),
                cat.get('id_pr_category')
            )

    def reset_filters(self):
        """Сбрасывает все фильтры (поиск, категорию, сортировку)"""
        self.lineEdit_search.clear()
        self.comboBox_manuc.setCurrentIndex(0)
        self.comboBox_sort.setCurrentIndex(0)
        self.load_products()

    def load_products(self):
        """Загружает и отображает товары с учетом фильтров"""
        self.listWidget_pr.clear()

        # Базовый SQL запрос
        sql = """
            select p.id_pr, p.photo_name, p.pr_name, 
                   pc.name_pr_category, p.pr_price, 
                   p.count_on_sklad, p.discount
            from products p
            join pr_category pc on p.id_pr_category = pc.id_pr_category
            where 1=1
        """

        params = []

        # Если НЕ гость - добавляем поиск, фильтры и сортировку
        if self.role != 0:
            # Поиск по названию
            search = self.lineEdit_search.text().strip()
            if search:
                sql += " and p.pr_name like %s"
                params.append(f"%{search}%")

            # Фильтр по категории
            cat_id = self.comboBox_manuc.currentData()
            if cat_id:
                sql += " and pc.id_pr_category = %s"
                params.append(cat_id)

            # Сортировка
            sort_type = self.comboBox_sort.currentIndex()
            if sort_type == 0:
                sql += " order by p.pr_name asc"
            elif sort_type == 1:
                sql += " order by p.pr_name desc"
            elif sort_type == 2:
                sql += " order by p.pr_price asc"
            elif sort_type == 3:
                sql += " order by p.pr_price desc"

        # Получаем товары из базы
        products = self.db.select(sql, params)

        # Для каждого товара создаем карточку и добавляем в список
        for product in products:
            item = QListWidgetItem()
            item.setSizeHint(QSize(250, 90))
            item.setData(Qt.ItemDataRole.UserRole, product.get('id_pr'))

            widget = self.create_product_card(product)

            self.listWidget_pr.addItem(item)
            self.listWidget_pr.setItemWidget(item, widget)

    def create_product_card(self, product):
        """Создает карточку товара для отображения в списке"""
        widget = QWidget()

        # Если скидка больше 15%, выделяем зеленым
        if product.get('discount', 0) > 15:
            widget.setStyleSheet("background-color: #2E8B57;")

        layout = QHBoxLayout(widget)

        # Фото товара
        photo_label = QLabel()
        pixmap = QPixmap(f"images/{product.get('photo_name')}")
        if pixmap.isNull():
            pixmap = QPixmap("images/picture.png")
        photo_label.setPixmap(pixmap.scaled(80, 80, Qt.AspectRatioMode.KeepAspectRatio))
        layout.addWidget(photo_label)

        # Информация о товаре
        info_layout = QVBoxLayout()

        price = float(product.get('pr_price', 0))
        discount = product.get('discount', 0)
        final_price = price * (100 - discount) / 100

        # Формируем текст с ценой (со скидкой или без)
        if discount > 0:
            text = f"""
                <b>{product.get('pr_name')}</b><br>
                <span style="text-decoration: line-through; color: red;">{price:.2f} ₽</span>
                <b style="color: green;"> {final_price:.2f} ₽</b> (-{discount}%)
            """
        else:
            text = f"<b>{product.get('pr_name')}</b><br>Цена: {final_price:.2f} ₽"

        info_label = QLabel(text)
        info_layout.addWidget(info_label)
        layout.addLayout(info_layout)

        return widget

    def delete_product(self):
        """Удаление товара (только для администратора)"""
        if self.role != 1:
            QMessageBox.warning(self, "Ошибка", "Только администратор может удалять товары!")
            return

        item = self.listWidget_pr.currentItem()
        if not item:
            QMessageBox.warning(self, "Предупреждение", "Выберите товар для удаления!")
            return

        # Спрашиваем подтверждение
        answer = QMessageBox.question(self, "Подтверждение",
                                      "Вы уверены, что хотите удалить этот товар?",
                                      QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)

        if answer == QMessageBox.StandardButton.Yes:
            product_id = item.data(Qt.ItemDataRole.UserRole)

            # Проверяем, есть ли товар в заказах
            check = self.db.select("select 1 from order_items where id_pr=%s", (product_id,))
            if check:
                QMessageBox.critical(self, "Ошибка", "Нельзя удалить товар, который есть в заказах!")
                return

            self.db.execute("delete from products where id_pr=%s", (product_id,))
            QMessageBox.information(self, "Успех", "Товар удален!")
            self.load_products()

    def open_orders(self):
        """Открывает окно заказов (для менеджера и администратора)"""
        if self.role == 2 or self.role == 1:
            self.order_win = OrdersWindow(self, self.user)
            self.order_win.show()
            self.hide()
        else:
            QMessageBox.warning(self, "Ошибка", "У вас нет прав на просмотр заказов!")

    def open_add_dialog(self):
        """Открывает диалог добавления товара (только для администратора)"""
        if self.role == 1:
            dialog = ProductDialog(self)
            if dialog.exec():
                self.load_products()
        else:
            QMessageBox.warning(self, "Ошибка", "Только администратор может добавлять товары!")

    def open_edit_dialog(self):
        """Открывает диалог редактирования товара (только для администратора)"""
        if self.role == 1:
            item = self.listWidget_pr.currentItem()
            if not item:
                QMessageBox.warning(self, "Предупреждение", "Выберите товар для редактирования!")
                return
            product_id = item.data(Qt.ItemDataRole.UserRole)
            product = self.db.select_one("select * from products where id_pr=%s", (product_id,))
            dialog = ProductDialog(self, product)
            if dialog.exec():
                self.load_products()
        else:
            QMessageBox.warning(self, "Ошибка", "Только администратор может редактировать товары!")

    def exit(self):
        """Выход в окно авторизации"""
        self.auth = AuthWindow()
        self.auth.show()
        self.close()


# ============================================
# ОКНО ЗАКАЗОВ
# ============================================
class OrdersWindow(QMainWindow, ordUi_MainWindow):
    """Окно просмотра и управления заказами"""

    def __init__(self, parent=None, user=None):
        super().__init__()
        self.setupUi(self)

        self.db = parent.db
        self.parent_window = parent
        self.user = user
        self.role = user.get('id_user_role', 0)

        setup_logo(self.label_logo)

        # Показываем имя пользователя
        fio = f"{self.user.get('lastname_user', '')} {self.user.get('name_user', '')}"
        self.label_name.setText(fio)

        # Подключаем кнопки
        self.pushButton_back.clicked.connect(self.back)
        self.pushButton_add_order.clicked.connect(self.open_add_ord_dialog)
        self.pushButton_update_order.clicked.connect(self.open_update_ord_dialog)

        # Настройка прав: менеджер только смотрит, админ может редактировать
        if self.role == 2:  # Менеджер
            self.pushButton_add_order.hide()
            self.pushButton_update_order.hide()
        elif self.role == 1:  # Администратор
            self.pushButton_add_order.show()
            self.pushButton_update_order.show()

        self.load_orders()

    def open_add_ord_dialog(self):
        """Открывает диалог добавления заказа (только для администратора)"""
        if self.role != 1:
            QMessageBox.warning(self, "Ошибка", "У вас нет прав на добавление заказов!")
            return
        order_dialog = OrderDialog(self)
        if order_dialog.exec():
            self.load_orders()

    def open_update_ord_dialog(self):
        """Открывает диалог редактирования заказа (только для администратора)"""
        if self.role != 1:
            QMessageBox.warning(self, "Ошибка", "У вас нет прав на редактирование заказов!")
            return
        item = self.listWidget_orders.currentItem()
        if not item:
            QMessageBox.warning(self, "Предупреждение", "Выберите заказ для редактирования!")
            return
        order_id = item.data(Qt.ItemDataRole.UserRole)
        order = self.db.select_one("select * from orders where id_order=%s", (order_id,))
        order_dialog = OrderDialog(self, order)
        if order_dialog.exec():
            self.load_orders()

    def create_order_card(self, order):
        """Создает карточку заказа для отображения в списке"""
        widget = QWidget()
        widget.setObjectName("main_wid")
        widget.setStyleSheet("""
            #main_wid {
                border: 1px solid #ccc; 
                border-radius: 5px;
                margin: 2px;
            }
        """)
        layout = QHBoxLayout(widget)

        # Информация о заказе
        info_widget = QWidget()
        info_widget.setObjectName("info_widget")
        info_widget.setStyleSheet("""
            #info_widget {
                border: 1px solid black;
                border-radius: 5px;
            }
        """)
        info_layout = QVBoxLayout(info_widget)

        art = QLabel(f"<b>{order.get('order_articl', '')}</b>")
        info_layout.addWidget(art)

        status = QLabel(f"Статус: {order.get('name_status_order', '')}")
        info_layout.addWidget(status)

        address = QLabel(f"Адрес: {order.get('delievery_add_name', '')}")
        info_layout.addWidget(address)

        order_date = QLabel(f"Дата заказа: <b>{order.get('oder_date', '')}</b>")
        info_layout.addWidget(order_date)
        layout.addWidget(info_widget)

        # Дата доставки
        date_widget = QWidget()
        date_widget.setObjectName("date_widget")
        date_widget.setStyleSheet("""
            #date_widget {
                border: 1px solid black;
                border-radius: 5px;
            }
        """)
        date_info = QVBoxLayout(date_widget)
        delivery_date = QLabel(f"Дата доставки: <b>{order.get('order_date_come', '')}</b>")
        date_info.addWidget(delivery_date)
        layout.addWidget(date_widget)

        return widget

    def load_orders(self):
        """Загружает и отображает список заказов"""
        self.listWidget_orders.clear()

        sql = """
            select
                o.id_order,
                o.order_articl,
                o.oder_date,
                o.order_date_come,
                o.id_user,
                o.code_to_give,
                o.id_delievery_add,
                o.id_status_order,
                so.name_status_order,
                da.delievery_add_name
            from orders o
            join status_order so on o.id_status_order = so.id_status_order
            join delievery_add da on o.id_delievery_add = da.id_delievery_add
        """

        orders = self.db.select(sql)
        for order in orders:
            item = QListWidgetItem()
            item.setSizeHint(QSize(250, 110))
            item.setData(Qt.ItemDataRole.UserRole, order.get('id_order'))
            widget = self.create_order_card(order)
            self.listWidget_orders.addItem(item)
            self.listWidget_orders.setItemWidget(item, widget)

    def back(self):
        """Возврат в каталог товаров"""
        self.parent_window.show()
        self.close()


# ============================================
# ДИАЛОГ ДЛЯ РАБОТЫ С ЗАКАЗАМИ
# ============================================
class OrderDialog(QDialog, ordUi_Dialog):
    """Диалог добавления/редактирования заказа"""

    def __init__(self, parent=None, order=None):
        super().__init__()
        self.setupUi(self)

        self.db = parent.db
        self.order = order  # Если None - новый заказ, иначе редактируем

        setup_logo(self.label)

        # Загружаем данные в выпадающие списки
        self.load_addresses()
        self.load_statuses()
        self.load_clients()
        self.load_products()

        # Подключаем кнопки
        self.pushButton_add_pr.clicked.connect(self.add_product_to_table)
        self.pushButton_delete_pr.clicked.connect(self.delete_product_from_table)
        self.buttonBox.accepted.connect(self.save_order)

        # Если новый заказ - генерируем артикул и код
        if not self.order:
            self.generate_order_details()
        else:
            self.load_order_data()

    def load_addresses(self):
        """Загружает список адресов доставки"""
        self.ComboBox_address.clear()
        addresses = self.db.select("select * from delievery_add")
        for addr in addresses:
            self.ComboBox_address.addItem(
                addr.get('delievery_add_name', ''),
                addr.get('id_delievery_add')
            )

    def load_statuses(self):
        """Загружает список статусов заказа"""
        self.ComboBox_status.clear()
        statuses = self.db.select("select * from status_order")
        for status in statuses:
            self.ComboBox_status.addItem(
                status.get('name_status_order', ''),
                status.get('id_status_order')
            )

    def load_clients(self):
        """Загружает список клиентов"""
        self.comboBox_client.clear()
        users = self.db.select("select * from users where id_user_role = 3")
        for user in users:
            fio = f"{user.get('lastname_user', '')} {user.get('name_user', '')}"
            self.comboBox_client.addItem(fio, user.get('id_user'))

    def load_products(self):
        """Загружает список товаров для добавления в заказ"""
        self.comboBox_pr.clear()
        products = self.db.select("select * from products")
        for product in products:
            self.comboBox_pr.addItem(
                product.get('pr_name', ''),
                {'id': product.get('id_pr'), 'price': float(product.get('pr_price', 0))}
            )

    def delete_product_from_table(self):
        """Удаляет выбранный товар из таблицы заказа"""
        row = self.tableWidget_pr_in_order.currentRow()
        if row >= 0:
            self.tableWidget_pr_in_order.removeRow(row)

    def add_product_to_table(self):
        """Добавляет товар в таблицу заказа"""
        row = self.tableWidget_pr_in_order.rowCount()
        self.tableWidget_pr_in_order.insertRow(row)

        product_data = self.comboBox_pr.currentData()
        product_name = self.comboBox_pr.currentText()
        count = self.spinBox_count_pr.value()
        price = product_data['price']
        total = count * price

        self.tableWidget_pr_in_order.setItem(row, 0, QTableWidgetItem(product_name))
        self.tableWidget_pr_in_order.setItem(row, 1, QTableWidgetItem(str(count)))
        self.tableWidget_pr_in_order.setItem(row, 2, QTableWidgetItem(f"{total:.2f}"))
        self.tableWidget_pr_in_order.item(row, 0).setData(Qt.ItemDataRole.UserRole, product_data['id'])

    def generate_order_details(self):
        """Генерирует артикул и код для нового заказа"""
        article = f"ORD{random.randint(1000, 9999)}"
        code = str(random.randint(100, 999))
        self.LineEdit_art.setText(article)
        self.label_code.setText(code)

        cur_date = QDate.currentDate()
        self.label_date_order.setText(cur_date.toString('yyyy-MM-dd'))
        self.dateEdit_date.setDate(cur_date.addDays(3))

    def load_order_data(self):
        """Загружает данные существующего заказа для редактирования"""
        self.LineEdit_art.setText(self.order.get('order_articl', ''))
        self.label_code.setText(self.order.get('code_to_give', ''))
        self.label_date_order.setText(str(self.order.get('oder_date', '')))

        # Дата доставки
        delivery_date = self.order.get('order_date_come')
        if delivery_date:
            qdate = QDate.fromString(str(delivery_date), 'yyyy-MM-dd')
            self.dateEdit_date.setDate(qdate)

        # Адрес
        index = self.ComboBox_address.findData(self.order.get('id_delievery_add'))
        self.ComboBox_address.setCurrentIndex(index)

        # Статус
        index = self.ComboBox_status.findData(self.order.get('id_status_order'))
        self.ComboBox_status.setCurrentIndex(index)

        # Клиент
        index = self.comboBox_client.findData(self.order.get('id_user'))
        self.comboBox_client.setCurrentIndex(index)

        # Товары в заказе
        items = self.db.select(
            "select oi.*, p.pr_name from order_items oi join products p on oi.id_pr = p.id_pr where oi.id_order=%s",
            (self.order.get('id_order'),)
        )

        for item in items:
            row = self.tableWidget_pr_in_order.rowCount()
            self.tableWidget_pr_in_order.insertRow(row)
            name_item = QTableWidgetItem(item.get('pr_name', ''))
            name_item.setData(Qt.ItemDataRole.UserRole, item.get('id_pr'))
            self.tableWidget_pr_in_order.setItem(row, 0, name_item)
            self.tableWidget_pr_in_order.setItem(row, 1, QTableWidgetItem(str(item.get('total_count', 0))))
            self.tableWidget_pr_in_order.setItem(row, 2, QTableWidgetItem(str(item.get('total_price', 0))))

    def save_order(self):
        """Сохраняет заказ в базу данных"""
        article = self.LineEdit_art.text().strip()
        if not article:
            QMessageBox.warning(self, "Ошибка", "Введите артикул заказа!")
            return

        date_order = self.label_date_order.text()
        delivery_date = self.dateEdit_date.date().toString('yyyy-MM-dd')
        address = self.ComboBox_address.currentData()
        status = self.ComboBox_status.currentData()
        code = self.label_code.text()
        client_id = self.comboBox_client.currentData()

        # Сохраняем или обновляем заказ
        if self.order:
            # Обновление существующего заказа
            sql = """
                update orders
                set order_articl=%s, order_date_come=%s, 
                    id_delievery_add=%s, id_status_order=%s
                where id_order=%s
            """
            params = (article, delivery_date, address, status, self.order.get('id_order'))
            self.db.execute(sql, params)
            order_id = self.order.get('id_order')

            # Удаляем старые товары
            self.db.execute("delete from order_items where id_order=%s", (order_id,))
        else:
            # Создание нового заказа
            sql = """
                insert into orders (order_articl, oder_date, order_date_come, 
                                   id_delievery_add, id_user, code_to_give, id_status_order)
                values (%s, %s, %s, %s, %s, %s, %s)
            """
            params = (article, date_order, delivery_date, address, client_id, code, status)
            self.db.execute(sql, params)

            # Получаем ID нового заказа
            result = self.db.select_one("select max(id_order) as id from orders")
            order_id = result.get('id')

        # Сохраняем товары в заказе
        for row in range(self.tableWidget_pr_in_order.rowCount()):
            item = self.tableWidget_pr_in_order.item(row, 0)
            product_id = item.data(Qt.ItemDataRole.UserRole)
            count = int(self.tableWidget_pr_in_order.item(row, 1).text())
            total = float(self.tableWidget_pr_in_order.item(row, 2).text())

            sql = """
                insert into order_items (id_order, id_pr, total_count, total_price)
                values (%s, %s, %s, %s)
            """
            params = (order_id, product_id, count, total)
            self.db.execute(sql, params)

        QMessageBox.information(self, "Успех", "Заказ успешно сохранен!")
        self.accept()


# ============================================
# ДИАЛОГ ДЛЯ РАБОТЫ С ТОВАРАМИ
# ============================================
class ProductDialog(QDialog, Ui_Dialog):
    """Диалог добавления/редактирования товара"""

    def __init__(self, parent=None, product=None):
        super().__init__()
        self.setupUi(self)

        self.db = parent.db
        self.product = product  # Если None - новый товар, иначе редактируем
        self.photo_name = ""  # Путь к выбранному фото

        setup_logo(self.label_logo)

        # Загружаем данные в выпадающие списки
        self.load_categories()
        self.load_manufacturers()
        self.load_suppliers()

        # Подключаем кнопки
        self.pushButton.clicked.connect(self.choose_photo)
        self.buttonBox.accepted.connect(self.save_product)

        # Если редактируем - загружаем данные товара
        if self.product:
            self.load_product_data()

    def load_categories(self):
        """Загружает список категорий"""
        self.ComboBox_cat.clear()
        categories = self.db.select("select * from pr_category")
        for cat in categories:
            self.ComboBox_cat.addItem(cat.get('name_pr_category', ''), cat.get('id_pr_category'))

    def load_manufacturers(self):
        """Загружает список производителей"""
        self.ComboBox_manuc.clear()
        manufacturers = self.db.select("select * from manufac")
        for m in manufacturers:
            self.ComboBox_manuc.addItem(m.get('manuc_name', ''), m.get('id_manuc'))

    def load_suppliers(self):
        """Загружает список поставщиков"""
        self.ComboBox_supp.clear()
        suppliers = self.db.select("select * from suppliers")
        for s in suppliers:
            self.ComboBox_supp.addItem(s.get('supplier_name', ''), s.get('id_supplier'))

    def choose_photo(self):
        """Открывает диалог выбора фото товара"""
        file_name = QFileDialog.getOpenFileName(self, "Выберите фото", '', "Images *.png *.jpg *.jpeg")[0]
        if file_name:
            self.photo_name = file_name
            pixmap = QPixmap(file_name)
            self.label_2.setPixmap(pixmap.scaled(100, 100, Qt.AspectRatioMode.KeepAspectRatio))

    def load_product_data(self):
        """Загружает данные товара для редактирования"""
        self.LineEdit_name.setText(self.product.get('pr_name', ''))
        self.textEdit_desc.setText(self.product.get('pr_desciption', ''))
        self.doubleSpinBox.setValue(float(self.product.get('pr_price', 0)))
        self.spinBox.setValue(self.product.get('discount', 0))
        self.spinBox_2.setValue(self.product.get('count_on_sklad', 0))

        # Выбираем нужные пункты в выпадающих списках
        index = self.ComboBox_cat.findData(self.product.get('id_pr_category'))
        self.ComboBox_cat.setCurrentIndex(index)

        index = self.ComboBox_manuc.findData(self.product.get('id_manuc'))
        self.ComboBox_manuc.setCurrentIndex(index)

        index = self.ComboBox_supp.findData(self.product.get('id_supplier'))
        self.ComboBox_supp.setCurrentIndex(index)

    def save_product(self):
        """Сохраняет товар в базу данных"""
        name = self.LineEdit_name.text().strip()
        if not name:
            QMessageBox.warning(self, "Предупреждение", "Введите название товара!")
            return

        description = self.textEdit_desc.toPlainText()
        category = self.ComboBox_cat.currentData()
        manufacturer = self.ComboBox_manuc.currentData()
        supplier = self.ComboBox_supp.currentData()
        price = self.doubleSpinBox.value()
        discount = self.spinBox.value()
        quantity = self.spinBox_2.value()

        # Обработка фото
        photo = self.product.get('photo_name', 'picture.png') if self.product else 'picture.png'
        if self.photo_name:
            import os
            photo = os.path.basename(self.photo_name)
            source_path = os.path.abspath(self.photo_name)
            dest_path = os.path.abspath(f"images/{photo}")
            if source_path != dest_path:
                shutil.copy(source_path, dest_path)

        # Сохраняем или обновляем
        if self.product:
            # Обновление
            sql = """
                update products
                set pr_name=%s, pr_price=%s, id_supplier=%s, id_manuc=%s, 
                    id_pr_category=%s, discount=%s, count_on_sklad=%s, 
                    pr_desciption=%s, photo_name=%s
                where id_pr=%s
            """
            params = (name, price, supplier, manufacturer, category,
                      discount, quantity, description, photo, self.product.get('id_pr'))
        else:
            # Новый товар
            article = f"ART{random.randint(1000, 9999)}"
            sql = """
                insert into products (articl_pr, pr_name, count_name, pr_price, 
                                     id_supplier, id_manuc, id_pr_category, discount, 
                                     count_on_sklad, pr_desciption, photo_name) 
                values (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            params = (article, name, 'шт.', price, supplier, manufacturer,
                      category, discount, quantity, description, photo)

        self.db.execute(sql, params)
        self.accept()


# ============================================
# ЗАПУСК ПРОГРАММЫ
# ============================================
if __name__ == '__main__':
    app = QApplication(sys.argv)
    import os

    os.environ['QT_STYLE_OVERRIDE'] = ''
    app.setStyle('windowsvista')
    win = AuthWindow()
    win.show()
    sys.exit(app.exec())