import sys
import os
import io
import traceback
from PySide6.QtCore import Qt, QThread, Signal, QObject, QTimer, QAbstractTableModel
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QScrollArea,
    QLabel,
    QVBoxLayout,
    QMessageBox,
    QTableView,
    QAbstractItemView,
    QHeaderView,
)
from Dendo import Ui_DendoWindow
from Main_ui import Ui_Dialog
from Matrix import Ui_Matrix_Dialog


def get_script_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def get_save_dir():
    try:
        d = get_script_dir()
        test = os.path.join(d, ".write_test")
        with open(test, "w") as f:
            f.write("")
        os.remove(test)
        return d
    except Exception:
        docs = os.path.join(os.path.expanduser("~"), "Documents")
        if not os.path.isdir(docs):
            docs = os.path.expanduser("~")
        return docs


def show_error(parent, title, message, details=""):
    msg = QMessageBox(parent)
    msg.setIcon(QMessageBox.Critical)
    msg.setWindowTitle(title)
    msg.setText(message)
    if details:
        msg.setDetailedText(details)
    msg.exec()


class MatrixModel(QAbstractTableModel):
    """Ленивая модель: QTableView запрашивает только видимые ячейки."""

    def __init__(self, df, parent=None):
        super().__init__(parent)
        self._df = df

    def rowCount(self, parent=None):
        return self._df.shape[0]

    def columnCount(self, parent=None):
        return self._df.shape[1]

    def data(self, index, role=Qt.DisplayRole):
        if role == Qt.DisplayRole:
            return str(self._df.iat[index.row(), index.column()])
        return None

    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if role == Qt.DisplayRole:
            if orientation == Qt.Horizontal:
                return str(self._df.columns[section])
            return str(self._df.index[section])
        return None


class MatrixWindow(QDialog, Ui_Matrix_Dialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.setWindowTitle("Флористическая матрица")
        self.resize(900, 700)
        layout = self.layout()

        self.table_view = QTableView(self)
        self.table_view.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table_view.setSelectionBehavior(QAbstractItemView.SelectItems)
        layout.addWidget(self.table_view)

    def set_data(self, mat_df):
        self._model = MatrixModel(mat_df, self)
        self.table_view.setModel(self._model)

        n, m = mat_df.shape
        if n <= 100 and m <= 100:
            self.table_view.resizeColumnsToContents()
            self.table_view.resizeRowsToContents()

    def grab_png(self):
        if self._model.rowCount() > 300 or self._model.columnCount() > 300:
            return None
        pixmap = self.table_view.grab()
        buf = io.BytesIO()
        pixmap.save(buf, "PNG")
        return buf.getvalue()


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
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from flora_wrapper import (
            ex_matrix,
            flora_matrix,
            flora_dendro_from_df,
            flora_jaccar_from_df,
        )

        try:
            results = {}
            df = None
            mat_df = None

            if self.do_matrix or self.do_dendro or self.do_jaccard:
                df = ex_matrix(self.file_path)
                mat_df = flora_matrix(df, flag=False)

            if self.do_matrix:
                results["matrix_df"] = mat_df

            if self.do_dendro:
                fig = flora_dendro_from_df(mat_df)
                buf = io.BytesIO()
                fig.savefig(buf, format="png", dpi=100)
                buf.seek(0)
                results["dendro_png"] = buf.getvalue()
                plt.close(fig)

            if self.do_jaccard:
                fig = flora_jaccar_from_df(mat_df)
                buf = io.BytesIO()
                fig.savefig(buf, format="png", dpi=100)
                buf.seek(0)
                results["jaccard_png"] = buf.getvalue()
                plt.close(fig)

            self.finished.emit(results)
        except Exception as e:
            self.error.emit(str(e), traceback.format_exc())


class SaveWorker(QObject):
    finished = Signal()
    error = Signal(str)

    def __init__(self, mat_df, path):
        super().__init__()
        self.mat_df = mat_df
        self.path = path

    def run(self):
        try:
            self.mat_df.to_excel(self.path, index=True)
            self.finished.emit()
        except Exception as e:
            self.error.emit(str(e))


class Main(QDialog, Ui_Dialog):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.setWindowTitle("FloraAnalyzer — сравнительный флористический анализ")
        self.file_path = ""
        self.thread = None
        self.worker = None
        self.save_thread = None
        self.save_worker = None
        self.matrix_win = None
        self.dendro_win = None
        self.Grad_win = None

        self.pushButton_load.clicked.connect(self.on_button_clicked_load)
        self.pushButton_create.clicked.connect(self.on_create_clicked)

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

        if "matrix_df" in results:
            self.matrix_win = MatrixWindow(self)
            self.matrix_win.set_data(results["matrix_df"])
            self.matrix_win.show()

            def capture_and_save():
                try:
                    png_bytes = self.matrix_win.grab_png()
                    if png_bytes:
                        save_png = os.path.join(save_dir, "floristic_matrix.png")
                        with open(save_png, "wb") as f:
                            f.write(png_bytes)
                except Exception:
                    pass

            QTimer.singleShot(100, capture_and_save)

            save_xlsx = os.path.join(save_dir, "floristic_matrix.xlsx")
            self.save_thread = QThread()
            self.save_worker = SaveWorker(results["matrix_df"], save_xlsx)
            self.save_worker.moveToThread(self.save_thread)
            self.save_thread.started.connect(self.save_worker.run)
            self.save_worker.finished.connect(self.save_thread.quit)
            self.save_worker.error.connect(self.save_thread.quit)
            self.save_worker.finished.connect(self.save_worker.deleteLater)
            self.save_worker.error.connect(self.save_worker.deleteLater)
            self.save_thread.finished.connect(self.save_thread.deleteLater)
            self.save_thread.start()

        if "dendro_png" in results:
            png_bytes = results["dendro_png"]
            save_path = os.path.join(save_dir, "dendrogram.png")
            with open(save_path, "wb") as f:
                f.write(png_bytes)

            pixmap = QPixmap()
            pixmap.loadFromData(png_bytes, "PNG")
            self.dendro_win = DendroWindow(self)
            self.dendro_win.set_image(pixmap)
            self.dendro_win.show()

        if "jaccard_png" in results:
            png_bytes = results["jaccard_png"]
            save_path = os.path.join(save_dir, "jaccard_heatmap.png")
            with open(save_path, "wb") as f:
                f.write(png_bytes)

            pixmap = QPixmap()
            pixmap.loadFromData(png_bytes, "PNG")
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
