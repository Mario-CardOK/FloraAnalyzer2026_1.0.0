# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'Main.ui'
##
## Created by: Qt User Interface Compiler version 6.11.2
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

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
        self.label_2 = QLabel(Dialog)
        self.label_2.setObjectName(u"label_2")
        self.label_2.setGeometry(QRect(290, 100, 49, 16))
        self.label_name_buffer = QLabel(Dialog)
        self.label_name_buffer.setObjectName(u"label_name_buffer")
        self.label_name_buffer.setGeometry(QRect(350, 100, 231, 16))

        self.retranslateUi(Dialog)

        QMetaObject.connectSlotsByName(Dialog)
    # setupUi

    def retranslateUi(self, Dialog):
        Dialog.setWindowTitle(QCoreApplication.translate("Dialog", u"Dialog", None))
        self.pushButton_load.setText(QCoreApplication.translate("Dialog", u"\u0417\u0430\u0433\u0440\u0443\u0437\u0438\u0442\u044c \u0444\u0430\u0439\u043b", None))
        self.checkBox_flora_matrix.setText(QCoreApplication.translate("Dialog", u"\u0424\u043b\u043e\u0440\u0438\u0441\u0442\u0438\u0447\u0435\u0441\u043a\u0430\u044f \u043c\u0430\u0442\u0440\u0438\u0446\u0430", None))
        self.checkDend.setText(QCoreApplication.translate("Dialog", u"\u0414\u0435\u043d\u0434\u0440\u043e\u0433\u0440\u0430\u043c\u043c\u0430", None))
        self.checkGrad.setText(QCoreApplication.translate("Dialog", u"\u0422\u0435\u043f\u043b\u043e\u0432\u0430\u044f \u043a\u0430\u0440\u0442\u0430 \u0441\u0445\u043e\u0434\u0441\u0442\u0432\u0430", None))
        self.pushButton_create.setText(QCoreApplication.translate("Dialog", u"\u0412\u044b\u043f\u043e\u043b\u043d\u0438\u0442\u044c", None))
        self.label.setText(QCoreApplication.translate("Dialog", u"\u041f\u0443\u0442\u044c:", None))
        self.label_2.setText(QCoreApplication.translate("Dialog", u"\u0411\u0443\u0444\u0435\u0440:", None))
        self.label_name_buffer.setText(QCoreApplication.translate("Dialog", u"space.xlsx", None))
    # retranslateUi

