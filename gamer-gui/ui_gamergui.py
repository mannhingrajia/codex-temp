# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'gamergui.ui'
##
## Created by: Qt User Interface Compiler version 6.6.0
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
    QAbstractScrollArea,
    QApplication,
    QComboBox,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLayout,
    QLineEdit,
    QListView,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMenuBar,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)


class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName("MainWindow")
        MainWindow.resize(1372, 1037)
        MainWindow.setStyleSheet("background-color: rgb(218, 218, 218);")
        self.grid_layout = QWidget(MainWindow)
        self.grid_layout.setObjectName("grid_layout")
        self.gridLayout = QGridLayout(self.grid_layout)
        self.gridLayout.setObjectName("gridLayout")
        self.gridLayout.setContentsMargins(-1, 9, -1, 9)
        self.line_top = QFrame(self.grid_layout)
        self.line_top.setObjectName("line_top")
        self.line_top.setStyleSheet("")
        self.line_top.setFrameShape(QFrame.VLine)
        self.line_top.setFrameShadow(QFrame.Sunken)

        self.gridLayout.addWidget(self.line_top, 0, 1, 2, 1)

        self.bin_area = QFrame(self.grid_layout)
        self.bin_area.setObjectName("bin_area")
        sizePolicy = QSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.bin_area.sizePolicy().hasHeightForWidth())
        self.bin_area.setSizePolicy(sizePolicy)
        self.bin_area.setMinimumSize(QSize(400, 0))
        self.bin_area.setMaximumSize(QSize(600, 16777215))
        self.bin_area.setStyleSheet(
            "background-color: rgb(252, 252, 252);\n" "border-radius: 10px;"
        )
        self.storage_area = QVBoxLayout(self.bin_area)
        self.storage_area.setObjectName("storage_area")
        self.controls = QLabel(self.bin_area)
        self.controls.setObjectName("controls")
        sizePolicy1 = QSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        sizePolicy1.setHorizontalStretch(0)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.controls.sizePolicy().hasHeightForWidth())
        self.controls.setSizePolicy(sizePolicy1)
        self.controls.setAlignment(Qt.AlignCenter)

        self.storage_area.addWidget(self.controls)

        self.controls2 = QLabel(self.bin_area)
        self.controls2.setObjectName("controls2")
        sizePolicy1.setHeightForWidth(self.controls2.sizePolicy().hasHeightForWidth())
        self.controls2.setSizePolicy(sizePolicy1)
        self.controls2.setAlignment(Qt.AlignCenter)

        self.storage_area.addWidget(self.controls2)

        self.widget = QWidget(self.bin_area)
        self.widget.setObjectName("widget")
        self.widget.setStyleSheet("")
        self.verticalLayout_3 = QVBoxLayout(self.widget)
        self.verticalLayout_3.setObjectName("verticalLayout_3")
        self.staging_area = QVBoxLayout()
        self.staging_area.setSpacing(6)
        self.staging_area.setObjectName("staging_area")
        self.staging_area.setSizeConstraint(QLayout.SetFixedSize)

        self.verticalLayout_3.addLayout(self.staging_area)

        self.storage_area.addWidget(self.widget)

        self.gridLayout.addWidget(self.bin_area, 0, 0, 2, 1)

        self.line_right = QFrame(self.grid_layout)
        self.line_right.setObjectName("line_right")
        self.line_right.setStyleSheet("")
        self.line_right.setFrameShape(QFrame.HLine)
        self.line_right.setFrameShadow(QFrame.Sunken)

        self.gridLayout.addWidget(self.line_right, 2, 2, 1, 1)

        self.line_bottom_right = QFrame(self.grid_layout)
        self.line_bottom_right.setObjectName("line_bottom_right")
        self.line_bottom_right.setFrameShape(QFrame.HLine)
        self.line_bottom_right.setFrameShadow(QFrame.Sunken)

        self.gridLayout.addWidget(self.line_bottom_right, 2, 3, 1, 1)

        self.gallery_frame = QFrame(self.grid_layout)
        self.gallery_frame.setObjectName("gallery_frame")
        sizePolicy2 = QSizePolicy(QSizePolicy.Minimum, QSizePolicy.Minimum)
        sizePolicy2.setHorizontalStretch(0)
        sizePolicy2.setVerticalStretch(0)
        sizePolicy2.setHeightForWidth(
            self.gallery_frame.sizePolicy().hasHeightForWidth()
        )
        self.gallery_frame.setSizePolicy(sizePolicy2)
        self.gallery_frame.setStyleSheet(
            "background-color: rgb(252, 252, 252);\n" "border-radius: 10px;"
        )
        self.gallery_frame.setFrameShape(QFrame.StyledPanel)
        self.gallery_frame.setFrameShadow(QFrame.Raised)
        self.gridLayout_2 = QGridLayout(self.gallery_frame)
        self.gridLayout_2.setObjectName("gridLayout_2")
        self.gallery = QListWidget(self.gallery_frame)
        self.gallery.setObjectName("gallery")
        self.gallery.setStyleSheet(
            "QListWidget::item:selected\n"
            "{\n"
            "    background: rgb(255, 80, 80);\n"
            "}"
        )
        self.gallery.setFlow(QListView.LeftToRight)
        self.gallery.setProperty("isWrapping", True)

        self.gridLayout_2.addWidget(self.gallery, 0, 0, 1, 1)

        self.gridLayout.addWidget(self.gallery_frame, 3, 2, 1, 3)

        self.image_area = QLabel(self.grid_layout)
        self.image_area.setObjectName("image_area")
        self.image_area.setAlignment(Qt.AlignCenter)

        self.gridLayout.addWidget(self.image_area, 0, 2, 2, 1)

        self.line_bottom = QFrame(self.grid_layout)
        self.line_bottom.setObjectName("line_bottom")
        self.line_bottom.setStyleSheet("")
        self.line_bottom.setFrameShape(QFrame.VLine)
        self.line_bottom.setFrameShadow(QFrame.Sunken)

        self.gridLayout.addWidget(self.line_bottom, 3, 1, 1, 1)

        self.line_left = QFrame(self.grid_layout)
        self.line_left.setObjectName("line_left")
        self.line_left.setStyleSheet("")
        self.line_left.setLineWidth(2)
        self.line_left.setFrameShape(QFrame.HLine)
        self.line_left.setFrameShadow(QFrame.Sunken)

        self.gridLayout.addWidget(self.line_left, 2, 0, 1, 1)

        self.button_area = QVBoxLayout()
        self.button_area.setObjectName("button_area")
        self.capture_image_button = QPushButton(self.grid_layout)
        self.capture_image_button.setObjectName("capture_image_button")
        sizePolicy2.setHeightForWidth(
            self.capture_image_button.sizePolicy().hasHeightForWidth()
        )
        self.capture_image_button.setSizePolicy(sizePolicy2)
        self.capture_image_button.setMinimumSize(QSize(0, 80))

        self.button_area.addWidget(self.capture_image_button)

        self.force_drop_button = QPushButton(self.grid_layout)
        self.force_drop_button.setObjectName("force_drop_button")
        sizePolicy2.setHeightForWidth(
            self.force_drop_button.sizePolicy().hasHeightForWidth()
        )
        self.force_drop_button.setSizePolicy(sizePolicy2)
        self.force_drop_button.setMinimumSize(QSize(0, 80))

        self.button_area.addWidget(self.force_drop_button)

        self.state_set_h_layout = QHBoxLayout()
        self.state_set_h_layout.setObjectName("state_set_h_layout")
        self.state_set_h_layout.setContentsMargins(-1, 10, -1, 10)
        self.state_select_dropdown = QComboBox(self.grid_layout)
        self.state_select_dropdown.setObjectName("state_select_dropdown")
        sizePolicy3 = QSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        sizePolicy3.setHorizontalStretch(5)
        sizePolicy3.setVerticalStretch(0)
        sizePolicy3.setHeightForWidth(
            self.state_select_dropdown.sizePolicy().hasHeightForWidth()
        )
        self.state_select_dropdown.setSizePolicy(sizePolicy3)
        self.state_select_dropdown.setMinimumSize(QSize(0, 36))

        self.state_set_h_layout.addWidget(self.state_select_dropdown)

        self.set_state_button = QPushButton(self.grid_layout)
        self.set_state_button.setObjectName("set_state_button")
        sizePolicy4 = QSizePolicy(QSizePolicy.Minimum, QSizePolicy.Minimum)
        sizePolicy4.setHorizontalStretch(2)
        sizePolicy4.setVerticalStretch(0)
        sizePolicy4.setHeightForWidth(
            self.set_state_button.sizePolicy().hasHeightForWidth()
        )
        self.set_state_button.setSizePolicy(sizePolicy4)
        self.set_state_button.setMinimumSize(QSize(0, 36))

        self.state_set_h_layout.addWidget(self.set_state_button)

        self.button_area.addLayout(self.state_set_h_layout)

        self.button_separator_1 = QFrame(self.grid_layout)
        self.button_separator_1.setObjectName("button_separator_1")
        self.button_separator_1.setFrameShape(QFrame.HLine)
        self.button_separator_1.setFrameShadow(QFrame.Sunken)

        self.button_area.addWidget(self.button_separator_1)

        self.load_static_button = QPushButton(self.grid_layout)
        self.load_static_button.setObjectName("load_static_button")
        self.load_static_button.setMinimumSize(QSize(0, 36))

        self.button_area.addWidget(self.load_static_button)

        self.line_2 = QFrame(self.grid_layout)
        self.line_2.setObjectName("line_2")
        self.line_2.setFrameShape(QFrame.HLine)
        self.line_2.setFrameShadow(QFrame.Sunken)

        self.button_area.addWidget(self.line_2)

        self.load_from_redis_label = QLabel(self.grid_layout)
        self.load_from_redis_label.setObjectName("load_from_redis_label")
        self.load_from_redis_label.setTextFormat(Qt.MarkdownText)
        self.load_from_redis_label.setAlignment(Qt.AlignCenter)

        self.button_area.addWidget(self.load_from_redis_label)

        self.load_prediction_h_layout = QHBoxLayout()
        self.load_prediction_h_layout.setSpacing(6)
        self.load_prediction_h_layout.setObjectName("load_prediction_h_layout")
        self.load_prediction_h_layout.setSizeConstraint(QLayout.SetDefaultConstraint)
        self.load_prediction_h_layout.setContentsMargins(-1, 10, -1, 10)
        self.prediction_entry_text = QLineEdit(self.grid_layout)
        self.prediction_entry_text.setObjectName("prediction_entry_text")
        sizePolicy5 = QSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        sizePolicy5.setHorizontalStretch(2)
        sizePolicy5.setVerticalStretch(0)
        sizePolicy5.setHeightForWidth(
            self.prediction_entry_text.sizePolicy().hasHeightForWidth()
        )
        self.prediction_entry_text.setSizePolicy(sizePolicy5)

        self.load_prediction_h_layout.addWidget(self.prediction_entry_text)

        self.load_prediction_button = QPushButton(self.grid_layout)
        self.load_prediction_button.setObjectName("load_prediction_button")
        sizePolicy6 = QSizePolicy(QSizePolicy.Minimum, QSizePolicy.Fixed)
        sizePolicy6.setHorizontalStretch(9)
        sizePolicy6.setVerticalStretch(0)
        sizePolicy6.setHeightForWidth(
            self.load_prediction_button.sizePolicy().hasHeightForWidth()
        )
        self.load_prediction_button.setSizePolicy(sizePolicy6)
        self.load_prediction_button.setMinimumSize(QSize(0, 36))

        self.load_prediction_h_layout.addWidget(self.load_prediction_button)

        self.button_area.addLayout(self.load_prediction_h_layout)

        self.line = QFrame(self.grid_layout)
        self.line.setObjectName("line")
        self.line.setFrameShape(QFrame.HLine)
        self.line.setFrameShadow(QFrame.Sunken)

        self.button_area.addWidget(self.line)

        self.manual_lat_long_label = QLabel(self.grid_layout)
        self.manual_lat_long_label.setObjectName("manual_lat_long_label")
        self.manual_lat_long_label.setTextFormat(Qt.MarkdownText)
        self.manual_lat_long_label.setAlignment(Qt.AlignCenter)

        self.button_area.addWidget(self.manual_lat_long_label)

        self.manual_layout = QHBoxLayout()
        self.manual_layout.setObjectName("manual_layout")
        self.manual_layout.setContentsMargins(-1, 0, -1, -1)
        self.verticalLayout_2 = QVBoxLayout()
        self.verticalLayout_2.setObjectName("verticalLayout_2")
        self.verticalLayout_2.setContentsMargins(-1, -1, 0, -1)
        self.label_2 = QLabel(self.grid_layout)
        self.label_2.setObjectName("label_2")

        self.verticalLayout_2.addWidget(self.label_2)

        self.label = QLabel(self.grid_layout)
        self.label.setObjectName("label")

        self.verticalLayout_2.addWidget(self.label)

        self.manual_layout.addLayout(self.verticalLayout_2)

        self.type_manual_vlayout = QVBoxLayout()
        self.type_manual_vlayout.setObjectName("type_manual_vlayout")
        self.type_manual_vlayout.setContentsMargins(-1, -1, 0, -1)
        self.lat_line_edit = QLineEdit(self.grid_layout)
        self.lat_line_edit.setObjectName("lat_line_edit")

        self.type_manual_vlayout.addWidget(self.lat_line_edit)

        self.long_line_edit = QLineEdit(self.grid_layout)
        self.long_line_edit.setObjectName("long_line_edit")

        self.type_manual_vlayout.addWidget(self.long_line_edit)

        self.manual_layout.addLayout(self.type_manual_vlayout)

        self.manual_load_button = QPushButton(self.grid_layout)
        self.manual_load_button.setObjectName("manual_load_button")

        self.manual_layout.addWidget(self.manual_load_button)

        self.button_area.addLayout(self.manual_layout)

        self.current_prediction_label = QLabel(self.grid_layout)
        self.current_prediction_label.setObjectName("current_prediction_label")

        self.button_area.addWidget(self.current_prediction_label)

        self.send_target_drop_button = QPushButton(self.grid_layout)
        self.send_target_drop_button.setObjectName("send_target_drop_button")
        sizePolicy7 = QSizePolicy(QSizePolicy.Minimum, QSizePolicy.Expanding)
        sizePolicy7.setHorizontalStretch(0)
        sizePolicy7.setVerticalStretch(0)
        sizePolicy7.setHeightForWidth(
            self.send_target_drop_button.sizePolicy().hasHeightForWidth()
        )
        self.send_target_drop_button.setSizePolicy(sizePolicy7)

        self.button_area.addWidget(self.send_target_drop_button)

        self.gridLayout.addLayout(self.button_area, 1, 4, 2, 1)

        self.line_top_right = QFrame(self.grid_layout)
        self.line_top_right.setObjectName("line_top_right")
        self.line_top_right.setFrameShape(QFrame.VLine)
        self.line_top_right.setFrameShadow(QFrame.Sunken)

        self.gridLayout.addWidget(self.line_top_right, 1, 3, 1, 1)

        self.logging_scroll_container = QScrollArea(self.grid_layout)
        self.logging_scroll_container.setObjectName("logging_scroll_container")
        self.logging_scroll_container.setAutoFillBackground(False)
        self.logging_scroll_container.setStyleSheet("background: rgb(255, 255, 255);")
        self.logging_scroll_container.setSizeAdjustPolicy(
            QAbstractScrollArea.AdjustToContents
        )
        self.logging_scroll_container.setWidgetResizable(True)
        self.logging_area_placeholder = QWidget()
        self.logging_area_placeholder.setObjectName("logging_area_placeholder")
        self.logging_area_placeholder.setGeometry(QRect(0, 0, 398, 284))
        sizePolicy8 = QSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        sizePolicy8.setHorizontalStretch(0)
        sizePolicy8.setVerticalStretch(0)
        sizePolicy8.setHeightForWidth(
            self.logging_area_placeholder.sizePolicy().hasHeightForWidth()
        )
        self.logging_area_placeholder.setSizePolicy(sizePolicy8)
        self.logging_area_placeholder.setStyleSheet("background: rgb(255, 255, 255);")
        self.logging_scroll_container.setWidget(self.logging_area_placeholder)

        self.gridLayout.addWidget(self.logging_scroll_container, 3, 0, 1, 1)

        self.gridLayout.setRowStretch(1, 7)
        self.gridLayout.setRowStretch(3, 3)
        self.gridLayout.setColumnStretch(0, 2)
        self.gridLayout.setColumnStretch(2, 5)
        self.gridLayout.setColumnStretch(4, 2)
        MainWindow.setCentralWidget(self.grid_layout)
        self.menubar = QMenuBar(MainWindow)
        self.menubar.setObjectName("menubar")
        self.menubar.setGeometry(QRect(0, 0, 1372, 22))
        MainWindow.setMenuBar(self.menubar)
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
        self.controls.setText(
            QCoreApplication.translate(
                "MainWindow",
                " S: Stage  |   Z/X: Delete top/bottom image    |    C: Centroid snap: On",
                None,
            )
        )
        self.controls2.setText(
            QCoreApplication.translate(
                "MainWindow",
                "G: Gonfirm current bin  |  K: K, send current frame's GPS",
                None,
            )
        )
        self.image_area.setText(
            QCoreApplication.translate(
                "MainWindow", "Pick an image below to start.", None
            )
        )
        self.capture_image_button.setText(
            QCoreApplication.translate("MainWindow", "Capture Image", None)
        )
        self.force_drop_button.setText(
            QCoreApplication.translate("MainWindow", "Force Drop PADA", None)
        )
        self.set_state_button.setText(
            QCoreApplication.translate("MainWindow", "Set State", None)
        )
        self.load_static_button.setText(
            QCoreApplication.translate("MainWindow", "Load Static Disk", None)
        )
        self.load_from_redis_label.setText(
            QCoreApplication.translate(
                "MainWindow", "**Load From Predictions (Redis)**", None
            )
        )
        self.prediction_entry_text.setText(
            QCoreApplication.translate("MainWindow", "0", None)
        )
        self.load_prediction_button.setText(
            QCoreApplication.translate("MainWindow", "Load Prediction (Redis)", None)
        )
        self.manual_lat_long_label.setText(
            QCoreApplication.translate(
                "MainWindow", "**Load From Manual Lat Long**", None
            )
        )
        self.label_2.setText(QCoreApplication.translate("MainWindow", "Lat:", None))
        self.label.setText(QCoreApplication.translate("MainWindow", "Long:", None))
        self.lat_line_edit.setText(QCoreApplication.translate("MainWindow", "0", None))
        self.long_line_edit.setText(QCoreApplication.translate("MainWindow", "0", None))
        self.manual_load_button.setText(
            QCoreApplication.translate("MainWindow", "Load", None)
        )
        self.current_prediction_label.setText(
            QCoreApplication.translate("MainWindow", "Lat, Long: (None, None)", None)
        )
        self.send_target_drop_button.setText(
            QCoreApplication.translate("MainWindow", "Send Target/Drop PADA", None)
        )

    # retranslateUi
