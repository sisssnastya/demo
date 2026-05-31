from ф import *

if __name__ == "__main__":
    import sys
    app = QApplication(sys.argv)
    win = AuthWindow()
    win.show()
    sys.exit(app.exec())