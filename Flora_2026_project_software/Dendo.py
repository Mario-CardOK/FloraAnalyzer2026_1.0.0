# -*- coding: utf-8 -*-

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QSizePolicy, QWidget)


class Ui_DendoWindow(object):
    def setupUi(self, DendoWindow):
        if not DendoWindow.objectName():
            DendoWindow.setObjectName(u"DendoWindow")
        DendoWindow.resize(668, 496)

        self.retranslateUi(DendoWindow)

        QMetaObject.connectSlotsByName(DendoWindow)

    def retranslateUi(self, DendoWindow):
        DendoWindow.setWindowTitle(QCoreApplication.translate(
            "DendoWindow", u"Дендрограмма", None))