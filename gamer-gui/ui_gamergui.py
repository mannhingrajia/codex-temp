# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'gamergui.ui'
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
    QSizePolicy,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)


class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName("MainWindow")
        MainWindow.resize(1376, 1046)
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
        self.controls.setAlignment(Qt.AlignCenter)

        self.storage_area.addWidget(self.controls)

        self.controls2 = QLabel(self.bin_area)
        self.controls2.setObjectName("controls2")
        self.controls2.setAlignment(Qt.AlignCenter)

        self.storage_area.addWidget(self.controls2)

        self.bin1_label = QLabel(self.bin_area)
        self.bin1_label.setObjectName("bin1_label")
        sizePolicy1 = QSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)
        sizePolicy1.setHorizontalStretch(0)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.bin1_label.sizePolicy().hasHeightForWidth())
        self.bin1_label.setSizePolicy(sizePolicy1)
        self.bin1_label.setMaximumSize(QSize(16777215, 20))
        self.bin1_label.setStyleSheet("")
        self.bin1_label.setAlignment(Qt.AlignCenter)

        self.storage_area.addWidget(self.bin1_label)

        self.bin_1_shelf = QHBoxLayout()
        self.bin_1_shelf.setSpacing(6)
        self.bin_1_shelf.setObjectName("bin_1_shelf")

        self.storage_area.addLayout(self.bin_1_shelf)

        self.bin2_label = QLabel(self.bin_area)
        self.bin2_label.setObjectName("bin2_label")
        sizePolicy1.setHeightForWidth(self.bin2_label.sizePolicy().hasHeightForWidth())
        self.bin2_label.setSizePolicy(sizePolicy1)
        self.bin2_label.setMaximumSize(QSize(16777215, 20))
        self.bin2_label.setStyleSheet("")
        self.bin2_label.setAlignment(Qt.AlignCenter)

        self.storage_area.addWidget(self.bin2_label)

        self.bin_2_shelf = QHBoxLayout()
        self.bin_2_shelf.setObjectName("bin_2_shelf")

        self.storage_area.addLayout(self.bin_2_shelf)

        self.bin3_label = QLabel(self.bin_area)
        self.bin3_label.setObjectName("bin3_label")
        self.bin3_label.setMaximumSize(QSize(16777215, 20))
        self.bin3_label.setStyleSheet("")
        self.bin3_label.setAlignment(Qt.AlignCenter)

        self.storage_area.addWidget(self.bin3_label)

        self.bin_3_shelf = QHBoxLayout()
        self.bin_3_shelf.setObjectName("bin_3_shelf")

        self.storage_area.addLayout(self.bin_3_shelf)

        self.bin4_label = QLabel(self.bin_area)
        self.bin4_label.setObjectName("bin4_label")
        self.bin4_label.setMaximumSize(QSize(16777215, 20))
        self.bin4_label.setStyleSheet("")
        self.bin4_label.setAlignment(Qt.AlignCenter)

        self.storage_area.addWidget(self.bin4_label)

        self.bin_4_shelf = QHBoxLayout()
        self.bin_4_shelf.setObjectName("bin_4_shelf")

        self.storage_area.addLayout(self.bin_4_shelf)

        self.storage_area.setStretch(2, 1)
        self.storage_area.setStretch(3, 3)
        self.storage_area.setStretch(4, 1)
        self.storage_area.setStretch(5, 3)
        self.storage_area.setStretch(6, 1)
        self.storage_area.setStretch(7, 3)
        self.storage_area.setStretch(8, 1)
        self.storage_area.setStretch(9, 3)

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

        self.tl_frame = QFrame(self.grid_layout)
        self.tl_frame.setObjectName("tl_frame")
        sizePolicy2 = QSizePolicy(QSizePolicy.Minimum, QSizePolicy.Minimum)
        sizePolicy2.setHorizontalStretch(0)
        sizePolicy2.setVerticalStretch(0)
        sizePolicy2.setHeightForWidth(self.tl_frame.sizePolicy().hasHeightForWidth())
        self.tl_frame.setSizePolicy(sizePolicy2)
        self.tl_frame.setStyleSheet(
            "background-color: rgb(252, 252, 252);\n" "border-radius: 10px;"
        )
        self.tl_frame.setFrameShape(QFrame.StyledPanel)
        self.tl_frame.setFrameShadow(QFrame.Raised)
        self.gridLayout_2 = QGridLayout(self.tl_frame)
        self.gridLayout_2.setObjectName("gridLayout_2")
        self.timeline = QListWidget(self.tl_frame)
        self.timeline.setObjectName("timeline")
        self.timeline.setStyleSheet(
            "QListWidget::item:selected\n"
            "{\n"
            "    background: rgb(255, 80, 80);\n"
            "}"
        )
        self.timeline.setFlow(QListView.LeftToRight)
        self.timeline.setProperty("isWrapping", True)

        self.gridLayout_2.addWidget(self.timeline, 0, 0, 1, 1)

        self.gridLayout.addWidget(self.tl_frame, 3, 2, 1, 3)

        self.video_area = QLabel(self.grid_layout)
        self.video_area.setObjectName("video_area")
        self.video_area.setAlignment(Qt.AlignCenter)

        self.gridLayout.addWidget(self.video_area, 0, 2, 2, 1)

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

        self.logging_area = QFrame(self.grid_layout)
        self.logging_area.setObjectName("logging_area")
        sizePolicy3 = QSizePolicy(
            QSizePolicy.MinimumExpanding, QSizePolicy.MinimumExpanding
        )
        sizePolicy3.setHorizontalStretch(0)
        sizePolicy3.setVerticalStretch(0)
        sizePolicy3.setHeightForWidth(
            self.logging_area.sizePolicy().hasHeightForWidth()
        )
        self.logging_area.setSizePolicy(sizePolicy3)
        self.logging_area.setMinimumSize(QSize(0, 0))
        self.logging_area.setStyleSheet(
            "background-color: rgb(252, 252, 252);\n" "border-radius: 10px;"
        )
        self.logging_area.setFrameShape(QFrame.StyledPanel)
        self.logging_area.setFrameShadow(QFrame.Raised)
        self.verticalLayout = QVBoxLayout(self.logging_area)
        self.verticalLayout.setObjectName("verticalLayout")

        self.gridLayout.addWidget(self.logging_area, 3, 0, 1, 1)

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
        sizePolicy4 = QSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        sizePolicy4.setHorizontalStretch(5)
        sizePolicy4.setVerticalStretch(0)
        sizePolicy4.setHeightForWidth(
            self.state_select_dropdown.sizePolicy().hasHeightForWidth()
        )
        self.state_select_dropdown.setSizePolicy(sizePolicy4)
        self.state_select_dropdown.setMinimumSize(QSize(0, 36))

        self.state_set_h_layout.addWidget(self.state_select_dropdown)

        self.set_state_button = QPushButton(self.grid_layout)
        self.set_state_button.setObjectName("set_state_button")
        sizePolicy5 = QSizePolicy(QSizePolicy.Minimum, QSizePolicy.Minimum)
        sizePolicy5.setHorizontalStretch(2)
        sizePolicy5.setVerticalStretch(0)
        sizePolicy5.setHeightForWidth(
            self.set_state_button.sizePolicy().hasHeightForWidth()
        )
        self.set_state_button.setSizePolicy(sizePolicy5)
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
        sizePolicy6 = QSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        sizePolicy6.setHorizontalStretch(2)
        sizePolicy6.setVerticalStretch(0)
        sizePolicy6.setHeightForWidth(
            self.prediction_entry_text.sizePolicy().hasHeightForWidth()
        )
        self.prediction_entry_text.setSizePolicy(sizePolicy6)

        self.load_prediction_h_layout.addWidget(self.prediction_entry_text)

        self.load_prediction_button = QPushButton(self.grid_layout)
        self.load_prediction_button.setObjectName("load_prediction_button")
        sizePolicy7 = QSizePolicy(QSizePolicy.Minimum, QSizePolicy.Fixed)
        sizePolicy7.setHorizontalStretch(9)
        sizePolicy7.setVerticalStretch(0)
        sizePolicy7.setHeightForWidth(
            self.load_prediction_button.sizePolicy().hasHeightForWidth()
        )
        self.load_prediction_button.setSizePolicy(sizePolicy7)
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
        sizePolicy8 = QSizePolicy(QSizePolicy.Minimum, QSizePolicy.Expanding)
        sizePolicy8.setHorizontalStretch(0)
        sizePolicy8.setVerticalStretch(0)
        sizePolicy8.setHeightForWidth(
            self.send_target_drop_button.sizePolicy().hasHeightForWidth()
        )
        self.send_target_drop_button.setSizePolicy(sizePolicy8)

        self.button_area.addWidget(self.send_target_drop_button)

        self.gridLayout.addLayout(self.button_area, 1, 4, 2, 1)

        self.line_top_right = QFrame(self.grid_layout)
        self.line_top_right.setObjectName("line_top_right")
        self.line_top_right.setFrameShape(QFrame.VLine)
        self.line_top_right.setFrameShadow(QFrame.Sunken)

        self.gridLayout.addWidget(self.line_top_right, 1, 3, 1, 1)

        self.gridLayout.setRowStretch(1, 7)
        self.gridLayout.setRowStretch(3, 3)
        self.gridLayout.setColumnStretch(0, 2)
        self.gridLayout.setColumnStretch(2, 5)
        self.gridLayout.setColumnStretch(4, 2)
        MainWindow.setCentralWidget(self.grid_layout)
        self.menubar = QMenuBar(MainWindow)
        self.menubar.setObjectName("menubar")
        self.menubar.setGeometry(QRect(0, 0, 1376, 22))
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
                "1-5: Bin select   |   S: Save   |   X: delete    |    C: Centroid snap: On",
                None,
            )
        )
        self.controls2.setText(
            QCoreApplication.translate(
                "MainWindow",
                "G: Gonfirm current bin  |  K: K, just send current frame's GPS as predict",
                None,
            )
        )
        self.bin1_label.setText(QCoreApplication.translate("MainWindow", "Bin 1", None))
        self.bin2_label.setText(QCoreApplication.translate("MainWindow", "Bin 2", None))
        self.bin3_label.setText(QCoreApplication.translate("MainWindow", "Bin 3", None))
        self.bin4_label.setText(QCoreApplication.translate("MainWindow", "Bin 4", None))
        self.video_area.setText(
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
