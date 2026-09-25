import sys
from PySide6.QtWidgets import QApplication, QDialog
from Main_ui import Ui_Dialog


class TestWindow(QDialog, Ui_Dialog):
    def __init__(self):
        super().__init__()
        self.setupUi(self)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TestWindow()
    window.show()
    sys.exit(app.exec())