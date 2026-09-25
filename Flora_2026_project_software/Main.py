import matplotlib
matplotlib.use('Agg')
import sys
sys.stdout.reconfigure(line_buffering=True)
import sys
import io
import traceback
import os
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from PySide6.QtCore import Qt, QThread, Signal, QObject
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (QApplication, QDialog, QScrollArea,
                               QLabel, QVBoxLayout, QSizePolicy,
                               QMessageBox)
import seaborn as sns
from Dendo import Ui_DendoWindow
from Main_ui import Ui_Dialog
from Matrix import Ui_Matrix_Dialog

from flora_wrapper import (ex_matrix, flora_matrix,
                           flora_dendro, flora_jaccar,
                           build_matrix_figure)


def get_script_dir():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def get_save_dir():
    try:
        d = get_script_dir()
        test = os.path.join(d, '.write_test')
        with open(test, 'w') as f:
            f.write('')
        os.remove(test)
        return d
    except Exception:
        docs = os.path.join(os.path.expanduser('~'), 'Documents')
        if not os.path.isdir(docs):
            docs = os.path.expanduser('~')
        return docs


def show_error(parent, title, message, details=""):
    msg = QMessageBox(parent)
    msg.setIcon(QMessageBox.Critical)
    msg.setWindowTitle(title)
    msg.setText(message)
    if details:
        msg.setDetailedText(details)
    msg.exec()


def figure_to_png_bytes(fig, dpi=100):
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=dpi, bbox_inches='tight')
    buf.seek(0)
    return buf.getvalue()


class MatrixWindow(QDialog, Ui_Matrix_Dialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.setWindowTitle("Флористическая матрица")
        self.resize(800, 600)
        layout = self.layout()
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)
        self.scroll_area = QScrollArea(self)
        self.scroll_area.setWidgetResizable(False)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.scroll_area.setMinimumSize(400, 300)
        self.scroll_area.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.scroll_area.setWidget(self.image_label)
        layout.addWidget(self.scroll_area)
        layout.setStretchFactor(self.scroll_area, 1)

    def set_image(self, pixmap):
        if pixmap is None:
            return
        self.image_label.setPixmap(pixmap)
        self.image_label.setFixedSize(pixmap.size())
        self.scroll_area.updateGeometry()
        self.update()


class DendroWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Дендрограмма")
        self.resize(800, 600)
        layout = QVBoxLayout(self)
        self.labelDend = QLabel(self)
        self.labelDend.setAlignment(Qt.AlignCenter)
        self.labelDend.setStyleSheet("background-color: white;")
        self.scroll_area = QScrollArea(self)
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.scroll_area.setWidget(self.labelDend)
        layout.addWidget(self.scroll_area)
        self.setLayout(layout)

    def set_image(self, pixmap):
        if pixmap is None:
            return
        self.labelDend.setPixmap(pixmap)
        self.labelDend.setFixedSize(pixmap.size())
        self.scroll_area.updateGeometry()


class JaccardWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Тепловая карта (коэффициент Жаккара)")
        self.resize(800, 600)
        layout = QVBoxLayout(self)
        self.labelJacc = QLabel(self)
        self.labelJacc.setAlignment(Qt.AlignCenter)
        self.labelJacc.setStyleSheet("background-color: white;")
        self.scroll_area = QScrollArea(self)
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.scroll_area.setWidget(self.labelJacc)
        layout.addWidget(self.scroll_area)
        self.setLayout(layout)

    def set_image(self, pixmap):
        if pixmap is None:
            return
        self.labelJacc.setPixmap(pixmap)
        self.labelJacc.setFixedSize(pixmap.size())
        self.scroll_area.updateGeometry()


class ComputeWorker(QObject):
    finished = Signal(dict)
    error = Signal(str, str)

    def __init__(self, file_path, do_matrix, do_dendro, do_jaccard):
        super().__init__()
        self.file_path = file_path
        self.do_matrix = do_matrix
        self.do_dendro = do_dendro
        self.do_jaccard = do_jaccard

    def run(self):
        try:
            results = {}

            if self.do_matrix:
                temp = ex_matrix(self.file_path)
                mat_df = flora_matrix(temp, flag=False)
                fig = build_matrix_figure(mat_df)
                results['matrix_png'] = figure_to_png_bytes(fig, dpi=100)
                results['matrix_df'] = mat_df
                plt.close(fig)

            if self.do_dendro:
                fig = flora_dendro(self.file_path)
                results['dendro_png'] = figure_to_png_bytes(fig, dpi=100)
                plt.close(fig)

            if self.do_jaccard:
                fig = flora_jaccar(self.file_path)
                results['jaccard_png'] = figure_to_png_bytes(fig, dpi=100)
                plt.close(fig)

            self.finished.emit(results)

        except Exception as e:
            self.error.emit(str(e), traceback.format_exc())


class Main(QDialog, Ui_Dialog):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.setWindowTitle("FloraAnalyzer — сравнительный флористический анализ")
        self.file_path = ""
        self.thread = None
        self.worker = None
        self.pushButton_load.clicked.connect(self.on_button_clicked_load)
        self.pushButton_create.clicked.connect(self.on_create_clicked)

        fig = plt.figure()
        plt.close(fig)

    def on_button_clicked_load(self):
        self.file_path = self.lineEdit.text()
        self.label_name_buffer.setText(self.file_path)
        

    def on_create_clicked(self):
        if not self.file_path:
            QMessageBox.warning(self, "Предупреждение", "Сначала загрузите файл.")
            return

        self.pushButton_create.setEnabled(False)

        self.thread = QThread()
        self.worker = ComputeWorker(
            self.file_path,
            self.checkBox_flora_matrix.isChecked(),
            self.checkDend.isChecked(),
            self.checkGrad.isChecked(),
        )
        self.worker.moveToThread(self.thread)

        self.thread.started.connect(self.worker.run)
        self.worker.finished.connect(self.on_computation_finished)
        self.worker.error.connect(self.on_computation_error)
        self.worker.finished.connect(self.thread.quit)
        self.worker.error.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.worker.error.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)

        
        self.thread.start()

    def on_computation_finished(self, results):
        self.pushButton_create.setEnabled(True)
        save_dir = get_save_dir()

        if 'matrix_png' in results:
            png_bytes = results['matrix_png']
            save_png = os.path.join(save_dir, 'floristic_matrix.png')
            with open(save_png, 'wb') as f:
                f.write(png_bytes)

            try:
                save_xlsx = os.path.join(save_dir, 'floristic_matrix.xlsx')
                results['matrix_df'].to_excel(save_xlsx, index=True)
            except Exception:
                pass

            pixmap = QPixmap()
            pixmap.loadFromData(png_bytes, 'PNG')
            self.second_win = MatrixWindow(self)
            self.second_win.set_image(pixmap)
            self.second_win.show()

        if 'dendro_png' in results:
            png_bytes = results['dendro_png']
            save_path = os.path.join(save_dir, 'dendrogram.png')
            with open(save_path, 'wb') as f:
                f.write(png_bytes)

            pixmap = QPixmap()
            pixmap.loadFromData(png_bytes, 'PNG')
            self.dendro_win = DendroWindow(self)
            self.dendro_win.set_image(pixmap)
            self.dendro_win.show()

        if 'jaccard_png' in results:
            png_bytes = results['jaccard_png']
            save_path = os.path.join(save_dir, 'jaccard_heatmap.png')
            with open(save_path, 'wb') as f:
                f.write(png_bytes)

            pixmap = QPixmap()
            pixmap.loadFromData(png_bytes, 'PNG')
            self.Grad_win = JaccardWindow(self)
            self.Grad_win.set_image(pixmap)
            self.Grad_win.show()

    def on_computation_error(self, message, details):
        self.pushButton_create.setEnabled(True)
        show_error(self, "Ошибка вычислений", message, details)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Main()
    window.show()
    sys.exit(app.exec())