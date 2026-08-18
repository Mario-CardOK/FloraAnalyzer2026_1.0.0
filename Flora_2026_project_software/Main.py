import sys
import io
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from scipy.spatial.distance import pdist, squareform
from scipy.cluster.hierarchy import linkage, dendrogram
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (QApplication, QDialog, QScrollArea,
                               QLabel, QVBoxLayout, QSizePolicy)

from Dendo import Ui_DendoWindow
from Main_Body import Ui_Dialog          # ваше главное окно (UI)
from Matrix import Ui_Matrix_Dialog      # окно с матрицей (UI)

def figure_to_pixmap(fig, dpi=150):
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=dpi, bbox_inches='tight')
    buf.seek(0)
    pixmap = QPixmap()
    pixmap.loadFromData(buf.read(), 'PNG')
    return pixmap

def ex_matrix(file_path):
    df = pd.read_excel(file_path)

    num_cols = df.select_dtypes(include=np.number).columns
    df[num_cols] = df[num_cols].mask(df[num_cols] > 0, 1)
    df.replace('+', 1, inplace=True)

    species_col = 'Species'

    if species_col not in df.columns:
        for col in df.columns:
            if df[col].dtype == 'object':
                species_col = col
                break
        else:
            species_col = df.columns[0]
            df[species_col] = df[species_col].astype(str)

    territory_cols = [col for col in df.columns if col != species_col]

    result = {}
    for terr in territory_cols:
        species_list = df.loc[df[terr] != 0, species_col].tolist()
        species_list = [str(x) for x in species_list]
        result[terr] = species_list

    df_result = pd.DataFrame({
        'Territories': list(result.keys()),
        'Species': list(result.values())
    })
    df_result['Species'] = df_result['Species'].apply(lambda x: ', '.join(x))

    flora_terr = df[territory_cols].sum(axis=0).reset_index()
    flora_terr.columns = ['Territories', 'Count']

    matrix = pd.merge(df_result, flora_terr, on='Territories')
    return matrix

def flora_matrix(df, flag = True):
    species_by_territory = {}
    for _, row in df.iterrows():
        territory = row['Territories']
        species_str = row['Species']
        species_list = [s.strip() for s in species_str.split(',') if s.strip()]
        species_by_territory[territory] = set(species_list)

    territories = sorted(species_by_territory.keys())
    matrix = pd.DataFrame(index=territories, columns=territories, dtype=int)
    for t1 in territories:
        for t2 in territories:
            common = len(species_by_territory[t1] & species_by_territory[t2])
            matrix.loc[t1, t2] = common

    matrix.to_excel('floristic_matrix.xlsx')
    if(flag):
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
    else:
        return matrix

def flora_dendro(file_path):
    df_species = ex_matrix(
        file_path)  # получаем DataFrame со списками видов
    matrix = flora_matrix(df_species, False)
    total_species = pd.Series(np.diag(matrix), index=matrix.index)

    distance_matrix = pd.DataFrame(index=matrix.index, columns=matrix.columns, dtype=float)

    for i in matrix.index:
        for j in matrix.columns:
            common = matrix.loc[i, j]
            union = total_species[i] + total_species[j] - common
            if union == 0:
                distance = 0
            else:
                jaccard = common / union
                distance = 1 - jaccard
            distance_matrix.loc[i, j] = distance
            distance_matrix.loc[j, i] = distance  # симметричное заполнение

    dist_vector = squareform(distance_matrix.values)
    linkage_matrix = linkage(dist_vector, method='ward')

    fig, ax = plt.subplots()
    dendrogram(linkage_matrix, labels=matrix.index, leaf_rotation=90, leaf_font_size=8)
    plt.title('Дендрограмма сходства территорий (коэффициент Жаккара)')
    plt.xlabel('Территория')
    plt.ylabel('Расстояние')
    plt.tight_layout()
    return fig
class MatrixWindow(QDialog, Ui_Matrix_Dialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.resize(800, 600)
        layout = self.layout()

        self.image_label = getattr(self, 'labelImage', None)
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)

        #layout.removeWidget(self.image_label)

        self.scroll_area = QScrollArea(self)
        self.scroll_area.setWidgetResizable(False)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.scroll_area.setMinimumSize(400, 300)
        self.scroll_area.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.scroll_area.setWidget(self.image_label)

        # Добавляем scroll area в layout
        layout.addWidget(self.scroll_area)
        layout.setStretchFactor(self.scroll_area, 1)        # разрешаем расширяться

    def set_image(self, pixmap):
        self.image_label.setPixmap(pixmap)
        self.image_label.setFixedSize(pixmap.size())
        self.scroll_area.updateGeometry()
        self.update()

from PySide6.QtWidgets import QDialog, QVBoxLayout, QScrollArea, QLabel
from PySide6.QtCore import Qt

class DendroWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Дендрограмма")
        self.resize(800, 600)

        # Создаём главный layout
        layout = QVBoxLayout(self)

        # Лейбл для изображения
        self.labelDend = QLabel(self)
        self.labelDend.setAlignment(Qt.AlignCenter)
        self.labelDend.setStyleSheet("background-color: white;")

        # Область прокрутки
        self.scroll_area = QScrollArea(self)
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.scroll_area.setWidget(self.labelDend)

        # Добавляем в layout
        layout.addWidget(self.scroll_area)
        self.setLayout(layout)   # обязательно!

    def set_image(self, pixmap):
        self.labelDend.setPixmap(pixmap)
        self.labelDend.setFixedSize(pixmap.size())
        self.scroll_area.updateGeometry()
class Main(QDialog, Ui_Dialog):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.file_path = ""

        self.pushButton_load.clicked.connect(self.on_button_clicked_load)
        self.pushButton_create.clicked.connect(self.on_create_clicked)

    def on_button_clicked_load(self):
        self.file_path = self.lineEdit.text()
        print(f"Выбран файл: {self.file_path}")

    def on_create_clicked(self):
        if not self.file_path:
            return

        if self.checkBox_flora_matrix.isChecked():
            temp = ex_matrix(self.file_path)
            fig = flora_matrix(temp)
            pixmap = figure_to_pixmap(fig)
            self.second_win = MatrixWindow(self)
            self.second_win.set_image(pixmap)
            self.second_win.show()
        if self.checkDend.isChecked():
            fig = flora_dendro(self.file_path)
            pixmap = figure_to_pixmap(fig)
            self.dendro_win = DendroWindow(self)
            self.dendro_win.set_image(pixmap)
            self.dendro_win.show()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Main()
    window.show()
    sys.exit(app.exec())