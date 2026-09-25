# -*- coding: utf-8 -*-

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QCheckBox, QDialog, QLabel,
    QLineEdit, QPushButton, QSizePolicy, QVBoxLayout,
    QWidget)


class Ui_Dialog(object):
    def setupUi(self, Dialog):
        if not Dialog.objectName():
            Dialog.setObjectName(u"Dialog")
        Dialog.resize(584, 230)
        self.pushButton_load = QPushButton(Dialog)
        self.pushButton_load.setObjectName(u"pushButton_load")
        self.pushButton_load.setGeometry(QRect(470, 50, 111, 26))
        self.lineEdit = QLineEdit(Dialog)
        self.lineEdit.setObjectName(u"lineEdit")
        self.lineEdit.setGeometry(QRect(82, 50, 381, 26))
        self.verticalLayoutWidget = QWidget(Dialog)
        self.verticalLayoutWidget.setObjectName(u"verticalLayoutWidget")
        self.verticalLayoutWidget.setGeometry(QRect(20, 100, 175, 86))
        self.verticalLayout = QVBoxLayout(self.verticalLayoutWidget)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.verticalLayout.setContentsMargins(0, 0, 0, 0)

        self.checkBox_flora_matrix = QCheckBox(self.verticalLayoutWidget)
        self.checkBox_flora_matrix.setObjectName(u"checkBox_flora_matrix")
        self.verticalLayout.addWidget(self.checkBox_flora_matrix)

        self.checkDend = QCheckBox(self.verticalLayoutWidget)
        self.checkDend.setObjectName(u"checkDend")
        self.verticalLayout.addWidget(self.checkDend)

        self.checkGrad = QCheckBox(self.verticalLayoutWidget)
        self.checkGrad.setObjectName(u"checkGrad")
        self.verticalLayout.addWidget(self.checkGrad)

        self.pushButton_create = QPushButton(Dialog)
        self.pushButton_create.setObjectName(u"pushButton_create")
        self.pushButton_create.setGeometry(QRect(60, 200, 81, 26))

        self.label = QLabel(Dialog)
        self.label.setObjectName(u"label")
        self.label.setGeometry(QRect(30, 50, 49, 16))

        self.retranslateUi(Dialog)

        QMetaObject.connectSlotsByName(Dialog)

    def retranslateUi(self, Dialog):
        Dialog.setWindowTitle(QCoreApplication.translate("Dialog", u"Dialog", None))
        self.pushButton_load.setText(QCoreApplication.translate(
            "Dialog", u"Загрузить файл", None))
        self.checkBox_flora_matrix.setText(QCoreApplication.translate(
            "Dialog", u"Флористическая матрица", None))
        self.checkDend.setText(QCoreApplication.translate(
            "Dialog", u"Дендрограмма", None))
        self.checkGrad.setText(QCoreApplication.translate(
            "Dialog", u"Тепловая карта сходства", None))
        self.pushButton_create.setText(QCoreApplication.translate(
            "Dialog", u"Выполнить", None))
        self.label.setText(QCoreApplication.translate(
            "Dialog", u"Путь:", None))