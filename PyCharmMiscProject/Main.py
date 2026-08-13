import sys
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QApplication, QDialog
from Main_Body import Ui_Dialog   # если в .ui корневой виджет — MainWindow
import pandas as pd
from PySide6.QtCore import Qt
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
import io

from Matrix import Ui_Matrix_Dialog

checkFlora = False
checkDend = False
checkGrad = False
def flora_matrix(file_path):
    df = pd.read_excel(file_path)

    species_by_territory = {}
    for _, row in df.iterrows():
        territory = row['Territory']
        species_str = row['Species']
        species_list = [s.strip() for s in species_str.split(',') if s.strip()]
        species_by_territory[territory] = set(species_list)

    territories = sorted(species_by_territory.keys())
    matrix = pd.DataFrame(index=territories, columns=territories, dtype=int)
    for t1 in territories:
        for t2 in territories:
            common = len(species_by_territory[t1] & species_by_territory[t2])
            matrix.loc[t1, t2] = common

    matrix.to_excel('floristic_matrix_2014.xlsx')

    # ---- Рисуем таблицу через matplotlib ----
    fig, ax = plt.subplots(figsize=(max(6, len(territories) * 0.5),
                                    max(4, len(territories) * 0.4)))
    ax.axis('off')
    table = ax.table(cellText=matrix.values,
                     rowLabels=matrix.index,
                     colLabels=matrix.columns,
                     cellLoc='center',
                     loc='center')
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1.2, 1.2)
    plt.tight_layout()
    return fig
def figure_to_pixmap(fig, dpi=150):   # увеличили DPI
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=dpi, bbox_inches='tight')
    buf.seek(0)
    pixmap = QPixmap()
    pixmap.loadFromData(buf.read(), 'PNG')
    return pixmap
class MatrixWindow(QDialog, Ui_Matrix_Dialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)

    def open_second_window(self):
        self.second_win = MatrixWindow(self)  # сохраняем ссылку, чтобы окно не удалилось
        self.second_win.show()

class Main(QDialog, Ui_Dialog):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.file_path = ""
        self.pushButton_load.clicked.connect(self.on_button_clicked_load)
        self.pushButton_create.clicked.connect(self.on_create_clicked)

    def on_button_clicked_load(self):
        self.file_path = self.lineEdit.text()
        print(self.file_path)
    def on_create_clicked (self):
        if not self.file_path:
            print("Файл не выбран!")
            return

        if self.checkBox_flora_matrix.isChecked():
            fig = flora_matrix(self.file_path)  # получаем Figure
            pixmap = figure_to_pixmap(fig)  # конвертируем в QPixmap

            # Создаём второе окно
            self.second_win = MatrixWindow(self)
            label = self.second_win.MatrixImg  # или MatrixImg – смотрите ваше имя

            # Если размер label ещё не определён (бывает 0,0), задаём временный
            label.setPixmap(pixmap)
            label.adjustSize()
        self.second_win.exec()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Main()
    window.show()
    sys.exit(app.exec())