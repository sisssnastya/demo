import sys
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *


# Простой тест без БД
class TestWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Тест редактирования")
        self.resize(500, 400)

        # Создаём тестовый список
        self.listWidget = QListWidget()
        self.listWidget.addItem("Товар 1 (id=1)")
        self.listWidget.addItem("Товар 2 (id=2)")
        self.listWidget.addItem("Товар 3 (id=3)")

        # Сохраняем ID в каждом элементе
        for i, item in enumerate([self.listWidget.item(0), self.listWidget.item(1), self.listWidget.item(2)]):
            item.setData(Qt.ItemDataRole.UserRole, i + 1)

        btn_edit = QPushButton("Редактировать")
        btn_edit.clicked.connect(self.test_edit)

        layout = QVBoxLayout()
        layout.addWidget(self.listWidget)
        layout.addWidget(btn_edit)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

    def test_edit(self):
        item = self.listWidget.currentItem()
        if not item:
            print("❌ Ничего не выбрано!")
            return

        product_id = item.data(Qt.ItemDataRole.UserRole)
        print(f"✅ Выбран товар с ID: {product_id}")
        print(f"✅ Текст: {item.text()}")

        # Имитация открытия диалога редактирования
        dialog = QDialog(self)
        dialog.setWindowTitle(f"Редактирование товара ID={product_id}")
        dialog.resize(300, 150)

        layout = QVBoxLayout(dialog)
        label = QLabel(f"Редактируем товар с ID = {product_id}")
        btn_close = QPushButton("Закрыть")
        btn_close.clicked.connect(dialog.accept)
        layout.addWidget(label)
        layout.addWidget(btn_close)

        print("✅ Открываем диалог...")
        dialog.exec()
        print("✅ Диалог закрыт")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = TestWindow()
    win.show()
    sys.exit(app.exec())