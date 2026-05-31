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
