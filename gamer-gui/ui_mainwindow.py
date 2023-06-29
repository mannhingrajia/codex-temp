# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'mainwindow.ui'
##
## Created by: Qt User Interface Compiler version 6.3.2
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (
    QCoreApplication,
    QDate,
    QDateTime,
    QLocale,
    QMetaObject,
    QObject,
    QPoint,
    QRect,
    QSize,
    QTime,
    QUrl,
    Qt,
)
from PySide6.QtGui import (
    QBrush,
    QColor,
    QConicalGradient,
    QCursor,
    QFont,
    QFontDatabase,
    QGradient,
    QIcon,
    QImage,
    QKeySequence,
    QLinearGradient,
    QPainter,
    QPalette,
    QPixmap,
    QRadialGradient,
    QTransform,
)
from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)

from pyqtgraph import PlotWidget


class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName("MainWindow")
        MainWindow.resize(1109, 761)
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName("centralwidget")
        self.horizontalLayout = QHBoxLayout(self.centralwidget)
        self.horizontalLayout.setObjectName("horizontalLayout")
        self.scrollArea = QScrollArea(self.centralwidget)
        self.scrollArea.setObjectName("scrollArea")
        self.scrollArea.setWidgetResizable(True)
        self.scrollAreaWidgetContents = QWidget()
        self.scrollAreaWidgetContents.setObjectName("scrollAreaWidgetContents")
        self.scrollAreaWidgetContents.setGeometry(QRect(0, -505, 1072, 1382))
        self.verticalLayout_2 = QVBoxLayout(self.scrollAreaWidgetContents)
        self.verticalLayout_2.setObjectName("verticalLayout_2")
        self.mainframe = QFrame(self.scrollAreaWidgetContents)
        self.mainframe.setObjectName("mainframe")
        self.mainframe.setFrameShape(QFrame.StyledPanel)
        self.mainframe.setFrameShadow(QFrame.Raised)
        self.verticalLayout = QVBoxLayout(self.mainframe)
        self.verticalLayout.setObjectName("verticalLayout")
        self.upperText = QFrame(self.mainframe)
        self.upperText.setObjectName("upperText")
        self.upperText.setFrameShape(QFrame.StyledPanel)
        self.upperText.setFrameShadow(QFrame.Raised)
        self.horizontalLayout_5 = QHBoxLayout(self.upperText)
        self.horizontalLayout_5.setObjectName("horizontalLayout_5")
        self.valueNameFrame = QFrame(self.upperText)
        self.valueNameFrame.setObjectName("valueNameFrame")
        sizePolicy = QSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(
            self.valueNameFrame.sizePolicy().hasHeightForWidth()
        )
        self.valueNameFrame.setSizePolicy(sizePolicy)
        self.valueNameFrame.setStyleSheet(
            "QFrame{\n"
            "    background-color: rgb(60,45,255);\n"
            "    border: none;\n"
            "    padding: 5px;\n"
            "    color: rgb(47, 252, 255);\n"
            "    border-radius: 5px;\n"
            '    font: 75 58pt "Calibri";\n'
            "}"
        )
        self.valueNameFrame.setFrameShape(QFrame.StyledPanel)
        self.valueNameFrame.setFrameShadow(QFrame.Raised)
        self.horizontalLayout_6 = QHBoxLayout(self.valueNameFrame)
        self.horizontalLayout_6.setObjectName("horizontalLayout_6")
        self.valueName = QLabel(self.valueNameFrame)
        self.valueName.setObjectName("valueName")
        sizePolicy.setHeightForWidth(self.valueName.sizePolicy().hasHeightForWidth())
        self.valueName.setSizePolicy(sizePolicy)
        self.valueName.setAlignment(Qt.AlignCenter)

        self.horizontalLayout_6.addWidget(self.valueName)

        self.horizontalLayout_5.addWidget(self.valueNameFrame)

        self.valueNumFrame = QFrame(self.upperText)
        self.valueNumFrame.setObjectName("valueNumFrame")
        self.valueNumFrame.setStyleSheet(
            "QFrame{\n"
            "    background-color: rgb(60,45,255);\n"
            "    border: none;\n"
            "    padding: 5px;\n"
            "    color: rgb(47, 252, 255);\n"
            "    border-radius: 5px;\n"
            '    font: 75 58pt "Calibri";\n'
            "}"
        )
        self.valueNumFrame.setFrameShape(QFrame.StyledPanel)
        self.valueNumFrame.setFrameShadow(QFrame.Raised)
        self.horizontalLayout_7 = QHBoxLayout(self.valueNumFrame)
        self.horizontalLayout_7.setObjectName("horizontalLayout_7")
        self.valueNum = QLabel(self.valueNumFrame)
        self.valueNum.setObjectName("valueNum")
        self.valueNum.setAlignment(Qt.AlignCenter)

        self.horizontalLayout_7.addWidget(self.valueNum)

        self.horizontalLayout_5.addWidget(self.valueNumFrame)

        self.verticalLayout.addWidget(self.upperText)

        self.comboBoxFrame = QFrame(self.mainframe)
        self.comboBoxFrame.setObjectName("comboBoxFrame")
        self.comboBoxFrame.setMinimumSize(QSize(930, 54))
        self.comboBoxFrame.setFrameShape(QFrame.StyledPanel)
        self.comboBoxFrame.setFrameShadow(QFrame.Raised)
        self.horizontalLayout_8 = QHBoxLayout(self.comboBoxFrame)
        self.horizontalLayout_8.setObjectName("horizontalLayout_8")
        self.comboBox = QComboBox(self.comboBoxFrame)
        self.comboBox.addItem("")
        self.comboBox.addItem("")
        self.comboBox.addItem("")
        self.comboBox.addItem("")
        self.comboBox.addItem("")
        self.comboBox.addItem("")
        self.comboBox.addItem("")
        self.comboBox.addItem("")
        self.comboBox.addItem("")
        self.comboBox.addItem("")
        self.comboBox.addItem("")
        self.comboBox.addItem("")
        self.comboBox.addItem("")
        self.comboBox.addItem("")
        self.comboBox.addItem("")
        self.comboBox.addItem("")
        self.comboBox.setObjectName("comboBox")
        self.comboBox.setEnabled(True)
        self.comboBox.setMinimumSize(QSize(504, 40))
        font = QFont()
        font.setPointSize(24)
        self.comboBox.setFont(font)
        self.comboBox.setFocusPolicy(Qt.WheelFocus)
        self.comboBox.setAutoFillBackground(False)
        self.comboBox.setStyleSheet(
            "QComboBox {\n"
            "                border: 1px solid black;\n"
            "                border-radius: 3px;\n"
            "}"
        )
        self.comboBox.setEditable(False)

        self.horizontalLayout_8.addWidget(self.comboBox)

        self.verticalLayout.addWidget(self.comboBoxFrame)

        self.graphFrame = QFrame(self.mainframe)
        self.graphFrame.setObjectName("graphFrame")
        sizePolicy1 = QSizePolicy(QSizePolicy.Minimum, QSizePolicy.Minimum)
        sizePolicy1.setHorizontalStretch(0)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.graphFrame.sizePolicy().hasHeightForWidth())
        self.graphFrame.setSizePolicy(sizePolicy1)
        self.graphFrame.setMinimumSize(QSize(930, 520))
        self.horizontalLayout_9 = QHBoxLayout(self.graphFrame)
        self.horizontalLayout_9.setObjectName("horizontalLayout_9")
        self.graphWidget = PlotWidget(self.graphFrame)
        self.graphWidget.setObjectName("graphWidget")

        self.horizontalLayout_9.addWidget(self.graphWidget)

        self.verticalLayout.addWidget(self.graphFrame)

        self.image = QLabel(self.mainframe)
        self.image.setObjectName("image")
        self.image.setMinimumSize(QSize(930, 520))

        self.verticalLayout.addWidget(self.image)

        self.pushbuttonFrame = QFrame(self.mainframe)
        self.pushbuttonFrame.setObjectName("pushbuttonFrame")
        self.pushbuttonFrame.setFrameShape(QFrame.StyledPanel)
        self.pushbuttonFrame.setFrameShadow(QFrame.Raised)
        self.horizontalLayout_2 = QHBoxLayout(self.pushbuttonFrame)
        self.horizontalLayout_2.setObjectName("horizontalLayout_2")
        self.dropFrame = QFrame(self.pushbuttonFrame)
        self.dropFrame.setObjectName("dropFrame")
        self.dropFrame.setFrameShape(QFrame.StyledPanel)
        self.dropFrame.setFrameShadow(QFrame.Raised)
        self.horizontalLayout_3 = QHBoxLayout(self.dropFrame)
        self.horizontalLayout_3.setObjectName("horizontalLayout_3")
        self.dropButton = QPushButton(self.dropFrame)
        self.dropButton.setObjectName("dropButton")
        self.dropButton.setStyleSheet(
            "QPushButton{\n"
            "    background-color: rgb(60,45,255);\n"
            "    border: none;\n"
            "    padding: 5px;\n"
            "    color: rgb(47, 252, 255);\n"
            "    border-radius: 5px;\n"
            '    font: 75 14pt "Calibri";\n'
            "}\n"
            "\n"
            "QPushButton:hover{\n"
            "    background-color: rgb(89, 153, 255);\n"
            "}\n"
            "\n"
            "QPushButton:pressed{\n"
            "    background-color: rgb(60,45,255);\n"
            "}"
        )

        self.horizontalLayout_3.addWidget(self.dropButton)

        self.horizontalLayout_2.addWidget(self.dropFrame)

        self.resetFrame = QFrame(self.pushbuttonFrame)
        self.resetFrame.setObjectName("resetFrame")
        self.resetFrame.setFrameShape(QFrame.StyledPanel)
        self.resetFrame.setFrameShadow(QFrame.Raised)
        self.horizontalLayout_4 = QHBoxLayout(self.resetFrame)
        self.horizontalLayout_4.setObjectName("horizontalLayout_4")
        self.resetButton = QPushButton(self.resetFrame)
        self.resetButton.setObjectName("resetButton")
        self.resetButton.setStyleSheet(
            "QPushButton{\n"
            "    background-color: rgb(60,45,255);\n"
            "    border: none;\n"
            "    padding: 5px;\n"
            "    color: rgb(47, 252, 255);\n"
            "    border-radius: 5px;\n"
            '    font: 75 14pt "Calibri";\n'
            "}\n"
            "\n"
            "QPushButton:hover{\n"
            "    background-color: rgb(89, 153, 255);\n"
            "}\n"
            "\n"
            "QPushButton:pressed{\n"
            "    background-color: rgb(60,45,255);\n"
            "}"
        )

        self.horizontalLayout_4.addWidget(self.resetButton)

        self.horizontalLayout_2.addWidget(self.resetFrame)

        self.verticalLayout.addWidget(self.pushbuttonFrame)

        self.verticalLayout_2.addWidget(self.mainframe)

        self.scrollArea.setWidget(self.scrollAreaWidgetContents)

        self.horizontalLayout.addWidget(self.scrollArea)

        MainWindow.setCentralWidget(self.centralwidget)
        self.statusbar = QStatusBar(MainWindow)
        self.statusbar.setObjectName("statusbar")
        MainWindow.setStatusBar(self.statusbar)

        self.retranslateUi(MainWindow)

        QMetaObject.connectSlotsByName(MainWindow)

    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(
            QCoreApplication.translate("MainWindow", "MainWindow", None)
        )
        self.valueName.setText(
            QCoreApplication.translate("MainWindow", "Altitude:", None)
        )
        self.valueNum.setText(
            QCoreApplication.translate("MainWindow", "Altitude Value", None)
        )
        self.comboBox.setItemText(
            0, QCoreApplication.translate("MainWindow", "altitude", None)
        )
        self.comboBox.setItemText(
            1, QCoreApplication.translate("MainWindow", "pressure", None)
        )
        self.comboBox.setItemText(
            2, QCoreApplication.translate("MainWindow", "latitude", None)
        )
        self.comboBox.setItemText(
            3, QCoreApplication.translate("MainWindow", "longitude", None)
        )
        self.comboBox.setItemText(
            4, QCoreApplication.translate("MainWindow", "pitch", None)
        )
        self.comboBox.setItemText(
            5, QCoreApplication.translate("MainWindow", "roll", None)
        )
        self.comboBox.setItemText(
            6, QCoreApplication.translate("MainWindow", "yaw", None)
        )
        self.comboBox.setItemText(
            7, QCoreApplication.translate("MainWindow", "ax", None)
        )
        self.comboBox.setItemText(
            8, QCoreApplication.translate("MainWindow", "ay", None)
        )
        self.comboBox.setItemText(
            9, QCoreApplication.translate("MainWindow", "az", None)
        )
        self.comboBox.setItemText(
            10, QCoreApplication.translate("MainWindow", "gx", None)
        )
        self.comboBox.setItemText(
            11, QCoreApplication.translate("MainWindow", "gy", None)
        )
        self.comboBox.setItemText(
            12, QCoreApplication.translate("MainWindow", "gz", None)
        )
        self.comboBox.setItemText(
            13, QCoreApplication.translate("MainWindow", "mx", None)
        )
        self.comboBox.setItemText(
            14, QCoreApplication.translate("MainWindow", "my", None)
        )
        self.comboBox.setItemText(
            15, QCoreApplication.translate("MainWindow", "mz", None)
        )

        self.image.setText("")
        self.dropButton.setText(QCoreApplication.translate("MainWindow", "Drop", None))
        self.resetButton.setText(
            QCoreApplication.translate("MainWindow", "Reset", None)
        )

    # retranslateUi
