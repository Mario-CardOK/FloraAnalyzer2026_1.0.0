# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'Matrix_body.ui'
##
## Created by: Qt User Interface Compiler version 6.11.1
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
from PySide6.QtWidgets import (QApplication, QDialog, QLabel, QScrollBar,
    QSizePolicy, QWidget)

class Ui_Matrix_Dialog(object):
    def setupUi(self, Dialog):
        if not Dialog.objectName():
            Dialog.setObjectName(u"Dialog")
        Dialog.resize(400, 300)
        self.MatrixImg = QLabel(Dialog)
        self.MatrixImg.setObjectName(u"MatrixImg")
        self.MatrixImg.setGeometry(QRect(70, 50, 291, 221))
        self.verticalScrollBar = QScrollBar(Dialog)
        self.verticalScrollBar.setObjectName(u"verticalScrollBar")
        self.verticalScrollBar.setGeometry(QRect(370, 10, 20, 291))
        self.verticalScrollBar.setOrientation(Qt.Orientation.Vertical)
        self.horizontalScrollBar = QScrollBar(Dialog)
        self.horizontalScrollBar.setObjectName(u"horizontalScrollBar")
        self.horizontalScrollBar.setGeometry(QRect(0, 270, 351, 16))
        self.horizontalScrollBar.setOrientation(Qt.Orientation.Horizontal)

        self.retranslateUi(Dialog)

        QMetaObject.connectSlotsByName(Dialog)
    # setupUi

    def retranslateUi(self, Dialog):
        Dialog.setWindowTitle(QCoreApplication.translate("Dialog", u"\u0424\u043b\u043e\u0440\u0438\u0441\u0442\u0438\u0447\u0435\u0441\u043a\u0430\u044f \u043c\u0430\u0442\u0440\u0438\u0446\u0430", None))
        self.MatrixImg.setText(QCoreApplication.translate("Dialog", u"MatrixImg", None))
    # retranslateUi

