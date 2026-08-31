import sys
import io
import traceback
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from scipy.spatial.distance import pdist, squareform
from scipy.cluster.hierarchy import linkage, dendrogram
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (QApplication, QDialog, QScrollArea,
                               QLabel, QVBoxLayout, QSizePolicy, QMessageBox)
import seaborn as sns
from Dendo import Ui_DendoWindow
from Main_Body import Ui_Dialog
from Matrix import Ui_Matrix_Dialog

def show_error(parent, title, message, details=""):
    msg = QMessageBox(parent)
    msg.setIcon(QMessageBox.Critical)
    msg.setWindowTitle(title)
    msg.setText(message)
    if details:
        msg.setDetailedText(details)
    msg.exec()

def figure_to_pixmap(fig, dpi=150):
    try:
        buf = io.BytesIO()
        fig.savefig(buf, format='png', dpi=dpi, bbox_inches='tight')
        buf.seek(0)
        pixmap = QPixmap()
        pixmap.loadFromData(buf.read(), 'PNG')
        return pixmap
    except Exception as e:
        print("Ошибка в figure_to_pixmap:", str(e))
        traceback.print_exc()
        return None

def ex_matrix(file_path):
    try:
        df = pd.read_excel(file_path)
    except FileNotFoundError:
        raise FileNotFoundError(f"Файл не найден: {file_path}")
    except Exception as e:
        raise ValueError(f"Ошибка чтения Excel: {str(e)}")

    if df.empty:
        raise ValueError("Файл Excel пуст или не содержит данных.")

    try:
        num_cols = df.select_dtypes(include=np.number).columns
        df[num_cols] = df[num_cols].mask(df[num_cols] > 0, 1)
        df.replace('+', 1, inplace=True)
    except Exception as e:
        raise ValueError(f"Ошибка при обработке числовых данных: {str(e)}")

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
    if not territory_cols:
        raise ValueError("Не найдено столбцов с территориями (кроме колонки видов).")

    result = {}
    for terr in territory_cols:
        try:
            species_list = df.loc[df[terr] != 0, species_col].tolist()
            species_list = [str(x) for x in species_list]
            result[terr] = species_list
        except Exception as e:
            print(f"Ошибка при обработке территории {terr}: {str(e)}")
            result[terr] = []

    if not result:
        raise ValueError("Не удалось извлечь данные о видах для территорий.")

    df_result = pd.DataFrame({
        'Territories': list(result.keys()),
        'Species': list(result.values())
    })
    df_result['Species'] = df_result['Species'].apply(lambda x: ', '.join(x))

    try:
        flora_terr = df[territory_cols].sum(axis=0).reset_index()
        flora_terr.columns = ['Territories', 'Count']
        matrix = pd.merge(df_result, flora_terr, on='Territories')
    except Exception as e:
        raise ValueError(f"Ошибка при подсчёте количества видов: {str(e)}")

    return matrix

def flora_matrix(df, flag=True):
    try:
        if df.empty:
            raise ValueError("DataFrame пуст.")
        if 'Territories' not in df.columns or 'Species' not in df.columns:
            raise KeyError("В данных отсутствуют необходимые столбцы: 'Territories' или 'Species'.")
        df['Territories'] = df['Territories'].astype(str)
    except Exception as e:
        raise ValueError(f"Некорректные входные данные: {str(e)}")

    species_by_territory = {}
    for _, row in df.iterrows():
        try:
            territory = row['Territories']
            species_str = row['Species']
            species_list = [s.strip() for s in species_str.split(',') if s.strip()]
            species_by_territory[territory] = set(species_list)
        except Exception as e:
            print(f"Ошибка при обработке строки: {str(e)}")
            continue

    if not species_by_territory:
        raise ValueError("Не удалось извлечь виды для территорий.")

    territories = sorted(species_by_territory.keys())
    if len(territories) < 2:
        raise ValueError("Территорий должно быть хотя бы две для построения матрицы.")

    matrix = pd.DataFrame(index=territories, columns=territories, dtype=int)
    for t1 in territories:
        for t2 in territories:
            try:
                common = len(species_by_territory[t1] & species_by_territory[t2])
                matrix.loc[t1, t2] = common
            except Exception as e:
                print(f"Ошибка вычисления общих видов для {t1}, {t2}: {str(e)}")
                matrix.loc[t1, t2] = 0

    try:
        matrix.to_excel('floristic_matrix.xlsx', index=True)
    except Exception as e:
        print(f"Предупреждение: не удалось сохранить матрицу: {str(e)}")

    if flag:
        try:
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
        except Exception as e:
            raise ValueError(f"Ошибка при построении таблицы: {str(e)}")
    else:
        return matrix

def flora_dendro(file_path):
    try:
        df_species = ex_matrix(file_path)
    except Exception as e:
        raise ValueError(f"Ошибка при создании матрицы видов: {str(e)}")

    try:
        matrix = flora_matrix(df_species, False)
    except Exception as e:
        raise ValueError(f"Ошибка при построении матрицы пересечений: {str(e)}")

    if matrix.empty:
        raise ValueError("Матрица пересечений пуста.")

    try:
        total_species = pd.Series(np.diag(matrix), index=matrix.index)
    except Exception as e:
        raise ValueError(f"Ошибка при вычислении диагонали: {str(e)}")

    distance_matrix = pd.DataFrame(index=matrix.index, columns=matrix.columns, dtype=float)
    for i in matrix.index:
        for j in matrix.columns:
            try:
                common = matrix.loc[i, j]
                union = total_species[i] + total_species[j] - common
                if union == 0:
                    distance = 0
                else:
                    jaccard = common / union
                    distance = 1 - jaccard
                distance_matrix.loc[i, j] = distance
                distance_matrix.loc[j, i] = distance
            except Exception as e:
                print(f"Ошибка для пары {i}, {j}: {str(e)}")
                distance_matrix.loc[i, j] = np.nan
                distance_matrix.loc[j, i] = np.nan

    # Удаляем строки/столбцы с NaN
    distance_matrix = distance_matrix.dropna(axis=0, how='all').dropna(axis=1, how='all')
    if distance_matrix.empty:
        raise ValueError("Не удалось вычислить расстояния (матрица пуста).")

    try:
        dist_vector = squareform(distance_matrix.values)
    except Exception as e:
        raise ValueError(f"Ошибка преобразования матрицы расстояний: {str(e)}")

    try:
        linkage_matrix = linkage(dist_vector, method='ward')
    except Exception as e:
        raise ValueError(f"Ошибка кластеризации: {str(e)}. Попробуйте другой метод.")

    try:
        fig, ax = plt.subplots()
        dendrogram(linkage_matrix, labels=distance_matrix.index, leaf_rotation=90, leaf_font_size=8)
        plt.title('Дендрограмма сходства территорий (коэффициент Жаккара)')
        plt.xlabel('Территория')
        plt.ylabel('Расстояние')
        plt.tight_layout()
        return fig
    except Exception as e:
        raise ValueError(f"Ошибка построения дендрограммы: {str(e)}")

def flora_jaccar(file_path):
    try:
        df_species = ex_matrix(file_path)
    except Exception as e:
        raise ValueError(f"Ошибка при создании матрицы видов: {str(e)}")

    try:
        matrix = flora_matrix(df_species, False)
    except Exception as e:
        raise ValueError(f"Ошибка при построении матрицы пересечений: {str(e)}")

    if matrix.empty:
        raise ValueError("Матрица пересечений пуста.")

    try:
        total_species = pd.Series(np.diag(matrix), index=matrix.index)
    except Exception as e:
        raise ValueError(f"Ошибка при вычислении диагонали: {str(e)}")

    common = matrix.index.tolist()
    distance_matrix = pd.DataFrame(index=common, columns=common, dtype=float)
    for i in common:
        for j in common:
            try:
                common_sp = matrix.loc[i, j]
                union = total_species[i] + total_species[j] - common_sp
                distance = 0 if union == 0 else 1 - common_sp / union
                distance_matrix.loc[i, j] = distance
                distance_matrix.loc[j, i] = distance
            except Exception as e:
                print(f"Ошибка для пары {i}, {j}: {str(e)}")
                distance_matrix.loc[i, j] = np.nan
                distance_matrix.loc[j, i] = np.nan

    distance_matrix = distance_matrix.dropna(axis=0, how='all').dropna(axis=1, how='all')
    if distance_matrix.empty:
        raise ValueError("Не удалось вычислить расстояния (матрица пуста).")

    try:
        arr = distance_matrix.to_numpy(copy=True)
        np.fill_diagonal(arr, 0)
        distance_matrix[:] = arr
    except Exception as e:
        raise ValueError(f"Ошибка при обнулении диагонали: {str(e)}")

    try:
        dist_vector = squareform(distance_matrix.values)
    except Exception as e:
        raise ValueError(f"Ошибка преобразования матрицы расстояний: {str(e)}")

    try:
        linkage_matrix = linkage(dist_vector, method='average')
    except Exception as e:
        raise ValueError(f"Ошибка кластеризации: {str(e)}. Попробуйте другой метод.")

    try:
        jaccard_similarity = 1 - distance_matrix
        g = sns.clustermap(jaccard_similarity,
                           row_linkage=linkage_matrix,
                           col_linkage=linkage_matrix,
                           figsize=(14, 14),
                           cmap='viridis',
                           annot=False,
                           linewidths=0.5,
                           cbar_kws={'label': 'Коэффициент Жаккара (сходство)'})
        return g.fig
    except Exception as e:
        raise ValueError(f"Ошибка построения тепловой карты: {str(e)}")

class MatrixWindow(QDialog, Ui_Matrix_Dialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUi(self)
        self.resize(800, 600)
        layout = self.layout()
        self.image_label = getattr(self, 'labelImage', None)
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

class Main(QDialog, Ui_Dialog):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.file_path = ""
        self.pushButton_load.clicked.connect(self.on_button_clicked_load)
        self.pushButton_create.clicked.connect(self.on_create_clicked)

    def on_button_clicked_load(self):
        self.file_path = self.lineEdit.text()
        #print(f"Выбран файл: {self.file_path}")

    def on_create_clicked(self):
        if not self.file_path:
            QMessageBox.warning(self, "Предупреждение", "Сначала загрузите файл.")
            return

        try:
            if self.checkBox_flora_matrix.isChecked():
                try:
                    temp = ex_matrix(self.file_path)
                    fig = flora_matrix(temp)
                    pixmap = figure_to_pixmap(fig)
                    if pixmap is None:
                        raise RuntimeError("Не удалось создать изображение.")
                    self.second_win = MatrixWindow(self)
                    self.second_win.set_image(pixmap)
                    self.second_win.show()
                except Exception as e:
                    show_error(self, "Ошибка флористической матрицы",
                               str(e), traceback.format_exc())
                    return

            if self.checkDend.isChecked():
                try:
                    fig = flora_dendro(self.file_path)
                    pixmap = figure_to_pixmap(fig)
                    if pixmap is None:
                        raise RuntimeError("Не удалось создать изображение.")
                    self.dendro_win = DendroWindow(self)
                    self.dendro_win.set_image(pixmap)
                    self.dendro_win.show()
                except Exception as e:
                    show_error(self, "Ошибка дендрограммы",
                               str(e), traceback.format_exc())
                    return

            if self.checkGrad.isChecked():
                try:
                    fig = flora_jaccar(self.file_path)
                    pixmap = figure_to_pixmap(fig)
                    if pixmap is None:
                        raise RuntimeError("Не удалось создать изображение.")
                    self.Grad_win = JaccardWindow(self)
                    self.Grad_win.set_image(pixmap)
                    self.Grad_win.show()
                except Exception as e:
                    show_error(self, "Ошибка тепловой карты",
                               str(e), traceback.format_exc())
                    return

        except Exception as e:
            show_error(self, "Неожиданная ошибка",
                       str(e), traceback.format_exc())

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = Main()
    window.show()
    sys.exit(app.exec())