import os
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.cluster.hierarchy import dendrogram
import seaborn as sns
import flora_core


def get_script_dir():
    if getattr(sys, "frozen", False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def ex_matrix(file_path):
    rows = flora_core.ex_matrix(file_path)
    return pd.DataFrame(rows)


def flora_dendro_from_df(mat_df):
    territories = mat_df.index.tolist()
    matrix = mat_df.values.tolist()

    dist = flora_core.jaccard_distances(matrix)
    link = np.array(flora_core.compute_linkage(dist, "average"))

    fig, ax = plt.subplots()
    dendrogram(link, labels=territories, leaf_rotation=90, leaf_font_size=8)
    plt.title("Дендрограмма сходства территорий (коэффициент Жаккара)")
    plt.xlabel("Территория")
    plt.ylabel("Расстояние")
    plt.tight_layout()
    return fig


def flora_jaccar_from_df(mat_df):
    territories = mat_df.index.tolist()
    matrix = mat_df.values.tolist()

    dist = flora_core.jaccard_distances(matrix)
    link = np.array(flora_core.compute_linkage(dist, "average"))

    dist_df = pd.DataFrame(dist, index=territories, columns=territories)
    jaccard_similarity = 1 - dist_df

    g = sns.clustermap(
        jaccard_similarity,
        row_linkage=link,
        col_linkage=link,
        figsize=(14, 14),
        cmap="viridis",
        annot=False,
        linewidths=0.5,
        cbar_kws={"label": "Коэффициент Жаккара (сходство)"},
    )
    return g.fig


def build_matrix_figure(mat_df):
    n = len(mat_df)
    w = min(max(6, n * 0.5), 30)
    h = min(max(4, n * 0.4), 25)
    fig, ax = plt.subplots(figsize=(w, h))
    ax.axis("off")
    table = ax.table(
        cellText=mat_df.values,
        rowLabels=mat_df.index,
        colLabels=mat_df.columns,
        cellLoc="center",
        loc="center",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(8)
    table.scale(1.0, 1.0)
    return fig


def flora_matrix(df, flag=True):
    territories = df["Territories"].astype(str).tolist()
    species_lists = [
        [s.strip() for s in row.split(",") if s.strip()] for row in df["Species"]
    ]
    terr_out, matrix = flora_core.flora_matrix(territories, species_lists)
    mat_df = pd.DataFrame(matrix, index=terr_out, columns=terr_out)

    if not flag:
        return mat_df

    return build_matrix_figure(mat_df)


def flora_dendro(file_path):
    df = ex_matrix(file_path)
    mat_df = flora_matrix(df, flag=False)
    territories = mat_df.index.tolist()
    matrix = mat_df.values.tolist()

    dist = flora_core.jaccard_distances(matrix)
    link = np.array(flora_core.compute_linkage(dist, "ward"))

    fig, ax = plt.subplots()
    dendrogram(link, labels=territories, leaf_rotation=90, leaf_font_size=8)
    plt.title("Дендрограмма сходства территорий (коэффициент Жаккара)")
    plt.xlabel("Территория")
    plt.ylabel("Расстояние")
    plt.tight_layout()
    return fig


def flora_jaccar(file_path):
    df = ex_matrix(file_path)
    mat_df = flora_matrix(df, flag=False)
    territories = mat_df.index.tolist()
    matrix = mat_df.values.tolist()

    dist = flora_core.jaccard_distances(matrix)
    link = np.array(flora_core.compute_linkage(dist, "average"))

    dist_df = pd.DataFrame(dist, index=territories, columns=territories)
    jaccard_similarity = 1 - dist_df

    g = sns.clustermap(
        jaccard_similarity,
        row_linkage=link,
        col_linkage=link,
        figsize=(14, 14),
        cmap="viridis",
        annot=False,
        linewidths=0.5,
        cbar_kws={"label": "Коэффициент Жаккара (сходство)"},
    )
    return g.fig
