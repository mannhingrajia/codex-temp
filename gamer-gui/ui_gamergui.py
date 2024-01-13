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
    QSlider,
    QSpacerItem,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)


class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName("MainWindow")
        MainWindow.resize(1418, 1037)
        MainWindow.setStyleSheet("background-color: #070C11;\n" "")
        self.grid_layout = QWidget(MainWindow)
        self.grid_layout.setObjectName("grid_layout")
        self.gridLayout = QGridLayout(self.grid_layout)
        self.gridLayout.setObjectName("gridLayout")
        self.gridLayout.setContentsMargins(-1, 0, 9, 9)
        self.gallery_frame = QFrame(self.grid_layout)
        self.gallery_frame.setObjectName("gallery_frame")
        sizePolicy = QSizePolicy(QSizePolicy.Minimum, QSizePolicy.Minimum)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(
            self.gallery_frame.sizePolicy().hasHeightForWidth()
        )
        self.gallery_frame.setSizePolicy(sizePolicy)
        self.gallery_frame.setStyleSheet(
            "background-color: #0D1B28;\n" "border-radius: 5px;"
        )
        self.gallery_frame.setFrameShape(QFrame.StyledPanel)
        self.gallery_frame.setFrameShadow(QFrame.Raised)
        self.gridLayout_2 = QGridLayout(self.gallery_frame)
        self.gridLayout_2.setObjectName("gridLayout_2")
        self.gridLayout_2.setContentsMargins(-1, -1, 9, -1)
        self.gallery = QListWidget(self.gallery_frame)
        self.gallery.setObjectName("gallery")
        self.gallery.setStyleSheet(
            "/* QSlider styles for pill-shaped handle and slider area */\n"
            "QSlider::groove:horizontal {\n"
            "    background: #0B1927; /* Green background */\n"
            "    height: 18px; /* Adjust the height to your preference */\n"
            "    border-radius: 9px; /* Make it pill-shaped */\n"
            "}\n"
            "\n"
            "QSlider::handle:horizontal {\n"
            "    background: #11283D; /* Yellow handle */\n"
            "    border: 1px solid #FFFF00;\n"
            "    width: 30px; /* Width of the handle */\n"
            "    margin: -8px 0; /* Position the handle */\n"
            "    height: 18px; /* Adjust the height to your preference */\n"
            "    border-radius: 9px; /* Make it pill-shaped */\n"
            "}\n"
            ""
        )
        self.gallery.setFlow(QListView.LeftToRight)
        self.gallery.setProperty("isWrapping", True)

        self.gridLayout_2.addWidget(self.gallery, 0, 0, 1, 1)

        self.gridLayout.addWidget(self.gallery_frame, 2, 1, 1, 2)

        self.logging_scroll_container = QScrollArea(self.grid_layout)
        self.logging_scroll_container.setObjectName("logging_scroll_container")
        font = QFont()
        font.setFamilies(["Lato"])
        self.logging_scroll_container.setFont(font)
        self.logging_scroll_container.setAutoFillBackground(False)
        self.logging_scroll_container.setStyleSheet(
            "background-color: #0D1B28;\n"
            "background: #0D1B28;\n"
            "border-radius: 5px;\n"
            ""
        )
        self.logging_scroll_container.setSizeAdjustPolicy(
            QAbstractScrollArea.AdjustToContents
        )
        self.logging_scroll_container.setWidgetResizable(True)
        self.logging_area_placeholder = QWidget()
        self.logging_area_placeholder.setObjectName("logging_area_placeholder")
        self.logging_area_placeholder.setGeometry(QRect(0, 0, 400, 265))
        sizePolicy1 = QSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        sizePolicy1.setHorizontalStretch(0)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(
            self.logging_area_placeholder.sizePolicy().hasHeightForWidth()
        )
        self.logging_area_placeholder.setSizePolicy(sizePolicy1)
        self.logging_area_placeholder.setStyleSheet(
            "background-color: #0D1B28;\n"
            "background: #0D1B28;\n"
            "border-radius: 5px;\n"
            ""
        )
        self.logging_scroll_container.setWidget(self.logging_area_placeholder)

        self.gridLayout.addWidget(self.logging_scroll_container, 2, 0, 1, 1)

        self.image_area = QLabel(self.grid_layout)
        self.image_area.setObjectName("image_area")
        sizePolicy2 = QSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        sizePolicy2.setHorizontalStretch(0)
        sizePolicy2.setVerticalStretch(0)
        sizePolicy2.setHeightForWidth(self.image_area.sizePolicy().hasHeightForWidth())
        self.image_area.setSizePolicy(sizePolicy2)
        self.image_area.setFont(font)
        self.image_area.setStyleSheet(
            "color: white;\n" "background-color: #0D1B28;\n" "border-radius: 5px;"
        )
        self.image_area.setAlignment(Qt.AlignCenter)

        self.gridLayout.addWidget(self.image_area, 1, 1, 1, 1)

        self.button_area = QVBoxLayout()
        self.button_area.setObjectName("button_area")
        self.button_area.setContentsMargins(0, -1, 0, -1)
        self.state_set_h_layout = QHBoxLayout()
        self.state_set_h_layout.setObjectName("state_set_h_layout")
        self.state_set_h_layout.setContentsMargins(-1, 0, -1, 0)
        self.state_select_dropdown = QComboBox(self.grid_layout)
        self.state_select_dropdown.addItem("")
        self.state_select_dropdown.setObjectName("state_select_dropdown")
        sizePolicy3 = QSizePolicy(QSizePolicy.Minimum, QSizePolicy.Fixed)
        sizePolicy3.setHorizontalStretch(5)
        sizePolicy3.setVerticalStretch(0)
        sizePolicy3.setHeightForWidth(
            self.state_select_dropdown.sizePolicy().hasHeightForWidth()
        )
        self.state_select_dropdown.setSizePolicy(sizePolicy3)
        self.state_select_dropdown.setMinimumSize(QSize(0, 36))
        self.state_select_dropdown.setMaximumSize(QSize(16777215, 16777215))
        font1 = QFont()
        font1.setFamilies(["Lato"])
        font1.setPointSize(12)
        self.state_select_dropdown.setFont(font1)
        self.state_select_dropdown.setStyleSheet(
            "QComboBox {\n"
            "    background-color: #0A1623;\n"
            "    border-radius: 5px;\n"
            "    padding: 5px 10px;\n"
            "    color: white;\n"
            "}\n"
            "\n"
            "QComboBox:hover {\n"
            "    border: 2px solid #C9D6EA;\n"
            "}\n"
            "\n"
            "QComboBox QAbstractItemView {\n"
            "    selection-color: white;\n"
            "	color: white !important;\n"
            "    background-color: #0B1723;\n"
            "    padding: 10px;\n"
            "    selection-background-color: #003565;\n"
            "}"
        )
        self.state_select_dropdown.setIconSize(QSize(16, 14))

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
        self.set_state_button.setFont(font1)
        self.set_state_button.setStyleSheet(
            "QPushButton {\n"
            "	border-radius: 5px;\n"
            "	background: #11283D;\n"
            "	color: white;\n"
            "	padding: 5px 20px;\n"
            "}\n"
            "\n"
            "QPushButton:hover {\n"
            "    border: 2px solid #C9D6EA;\n"
            "}"
        )

        self.state_set_h_layout.addWidget(self.set_state_button)

        self.button_area.addLayout(self.state_set_h_layout)

        self.button_separator_1 = QFrame(self.grid_layout)
        self.button_separator_1.setObjectName("button_separator_1")
        self.button_separator_1.setStyleSheet("border: 2px solid #22303D;")
        self.button_separator_1.setFrameShape(QFrame.HLine)
        self.button_separator_1.setFrameShadow(QFrame.Sunken)

        self.button_area.addWidget(self.button_separator_1)

        self.load_from_redis_label = QLabel(self.grid_layout)
        self.load_from_redis_label.setObjectName("load_from_redis_label")
        sizePolicy5 = QSizePolicy(QSizePolicy.Minimum, QSizePolicy.Preferred)
        sizePolicy5.setHorizontalStretch(0)
        sizePolicy5.setVerticalStretch(0)
        sizePolicy5.setHeightForWidth(
            self.load_from_redis_label.sizePolicy().hasHeightForWidth()
        )
        self.load_from_redis_label.setSizePolicy(sizePolicy5)
        font2 = QFont()
        font2.setFamilies(["Titillium Web SemiBold"])
        font2.setPointSize(13)
        font2.setBold(True)
        self.load_from_redis_label.setFont(font2)
        self.load_from_redis_label.setStyleSheet("color: white;")
        self.load_from_redis_label.setTextFormat(Qt.MarkdownText)
        self.load_from_redis_label.setAlignment(
            Qt.AlignLeading | Qt.AlignLeft | Qt.AlignVCenter
        )

        self.button_area.addWidget(self.load_from_redis_label)

        self.load_prediction_h_layout = QHBoxLayout()
        self.load_prediction_h_layout.setSpacing(6)
        self.load_prediction_h_layout.setObjectName("load_prediction_h_layout")
        self.load_prediction_h_layout.setSizeConstraint(QLayout.SetDefaultConstraint)
        self.load_prediction_h_layout.setContentsMargins(-1, 0, -1, 0)
        self.prediction_entry_text = QLineEdit(self.grid_layout)
        self.prediction_entry_text.setObjectName("prediction_entry_text")
        sizePolicy6 = QSizePolicy(QSizePolicy.Minimum, QSizePolicy.Fixed)
        sizePolicy6.setHorizontalStretch(0)
        sizePolicy6.setVerticalStretch(0)
        sizePolicy6.setHeightForWidth(
            self.prediction_entry_text.sizePolicy().hasHeightForWidth()
        )
        self.prediction_entry_text.setSizePolicy(sizePolicy6)
        self.prediction_entry_text.setMaximumSize(QSize(70, 16777215))
        self.prediction_entry_text.setFont(font1)
        self.prediction_entry_text.setStyleSheet(
            "QLineEdit {border-radius: 5px;\n"
            "background: #0A1623;\n"
            "color: white;\n"
            "padding: 5px 0px 5px 10px ;\n"
            "}\n"
            "\n"
            "QLineEdit:focus {\n"
            "    border: 2px solid #C9D6EA;\n"
            "}"
        )

        self.load_prediction_h_layout.addWidget(self.prediction_entry_text)

        self.load_prediction_button = QPushButton(self.grid_layout)
        self.load_prediction_button.setObjectName("load_prediction_button")
        sizePolicy6.setHeightForWidth(
            self.load_prediction_button.sizePolicy().hasHeightForWidth()
        )
        self.load_prediction_button.setSizePolicy(sizePolicy6)
        self.load_prediction_button.setMinimumSize(QSize(0, 36))
        self.load_prediction_button.setFont(font1)
        self.load_prediction_button.setStyleSheet(
            "QPushButton {\n"
            "	background-color: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1, stop:0 rgba(0, 53, 101, 255), 	stop:1 rgba(8, 100, 184, 255));\n"
            "	border-radius: 5px;\n"
            "	border-image: none;\n"
            "	border: none;\n"
            "	color: white;\n"
            "	padding: 5px 20px;\n"
            "}\n"
            "\n"
            "QPushButton:hover {\n"
            "    border: 2px solid #C9D6EA;\n"
            "}"
        )

        self.load_prediction_h_layout.addWidget(self.load_prediction_button)

        self.button_area.addLayout(self.load_prediction_h_layout)

        self.line = QFrame(self.grid_layout)
        self.line.setObjectName("line")
        self.line.setStyleSheet("border: 2px solid #22303D;")
        self.line.setFrameShape(QFrame.HLine)
        self.line.setFrameShadow(QFrame.Sunken)

        self.button_area.addWidget(self.line)

        self.manual_lat_long_label = QLabel(self.grid_layout)
        self.manual_lat_long_label.setObjectName("manual_lat_long_label")
        sizePolicy5.setHeightForWidth(
            self.manual_lat_long_label.sizePolicy().hasHeightForWidth()
        )
        self.manual_lat_long_label.setSizePolicy(sizePolicy5)
        font3 = QFont()
        font3.setFamilies(["Titillium Web"])
        font3.setPointSize(12)
        font3.setBold(True)
        self.manual_lat_long_label.setFont(font3)
        self.manual_lat_long_label.setStyleSheet("color: white;")
        self.manual_lat_long_label.setTextFormat(Qt.MarkdownText)
        self.manual_lat_long_label.setAlignment(
            Qt.AlignLeading | Qt.AlignLeft | Qt.AlignVCenter
        )

        self.button_area.addWidget(self.manual_lat_long_label)

        self.manual_layout = QHBoxLayout()
        self.manual_layout.setObjectName("manual_layout")
        self.manual_layout.setContentsMargins(-1, 0, -1, -1)
        self.verticalLayout_2 = QVBoxLayout()
        self.verticalLayout_2.setObjectName("verticalLayout_2")
        self.verticalLayout_2.setContentsMargins(-1, -1, 0, -1)
        self.lat_label = QLabel(self.grid_layout)
        self.lat_label.setObjectName("lat_label")
        sizePolicy7 = QSizePolicy(QSizePolicy.Preferred, QSizePolicy.Preferred)
        sizePolicy7.setHorizontalStretch(0)
        sizePolicy7.setVerticalStretch(0)
        sizePolicy7.setHeightForWidth(self.lat_label.sizePolicy().hasHeightForWidth())
        self.lat_label.setSizePolicy(sizePolicy7)
        self.lat_label.setMaximumSize(QSize(40, 16777215))
        self.lat_label.setFont(font1)
        self.lat_label.setStyleSheet("color: white;")

        self.verticalLayout_2.addWidget(self.lat_label)

        self.long_label = QLabel(self.grid_layout)
        self.long_label.setObjectName("long_label")
        sizePolicy7.setHeightForWidth(self.long_label.sizePolicy().hasHeightForWidth())
        self.long_label.setSizePolicy(sizePolicy7)
        self.long_label.setMaximumSize(QSize(40, 16777215))
        self.long_label.setFont(font1)
        self.long_label.setStyleSheet("color: white;")
        self.long_label.setIndent(0)

        self.verticalLayout_2.addWidget(self.long_label)

        self.manual_layout.addLayout(self.verticalLayout_2)

        self.type_manual_vlayout = QVBoxLayout()
        self.type_manual_vlayout.setObjectName("type_manual_vlayout")
        self.type_manual_vlayout.setContentsMargins(-1, -1, 0, -1)
        self.lat_line_edit = QLineEdit(self.grid_layout)
        self.lat_line_edit.setObjectName("lat_line_edit")
        sizePolicy8 = QSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        sizePolicy8.setHorizontalStretch(0)
        sizePolicy8.setVerticalStretch(0)
        sizePolicy8.setHeightForWidth(
            self.lat_line_edit.sizePolicy().hasHeightForWidth()
        )
        self.lat_line_edit.setSizePolicy(sizePolicy8)
        self.lat_line_edit.setMinimumSize(QSize(0, 36))
        self.lat_line_edit.setMaximumSize(QSize(16777215, 16777215))
        self.lat_line_edit.setFont(font1)
        self.lat_line_edit.setCursor(QCursor(Qt.IBeamCursor))
        self.lat_line_edit.setStyleSheet(
            "QLineEdit {border-radius: 5px;\n"
            "background: #0A1623;\n"
            "color: white;\n"
            "padding: 5px 10px;\n"
            "}\n"
            "\n"
            "QLineEdit:focus {\n"
            "    border: 2px solid #C9D6EA;\n"
            "}"
        )

        self.type_manual_vlayout.addWidget(self.lat_line_edit)

        self.long_line_edit = QLineEdit(self.grid_layout)
        self.long_line_edit.setObjectName("long_line_edit")
        sizePolicy8.setHeightForWidth(
            self.long_line_edit.sizePolicy().hasHeightForWidth()
        )
        self.long_line_edit.setSizePolicy(sizePolicy8)
        self.long_line_edit.setMinimumSize(QSize(0, 36))
        self.long_line_edit.setMaximumSize(QSize(16777215, 16777215))
        self.long_line_edit.setFont(font1)
        self.long_line_edit.setStyleSheet(
            "QLineEdit {border-radius: 5px;\n"
            "background: #0A1623;\n"
            "color: white;\n"
            "padding: 5px 10px;\n"
            "}\n"
            "\n"
            "QLineEdit:focus {\n"
            "    border: 2px solid #C9D6EA;\n"
            "}"
        )

        self.type_manual_vlayout.addWidget(self.long_line_edit)

        self.manual_layout.addLayout(self.type_manual_vlayout)

        self.button_area.addLayout(self.manual_layout)

        self.manual_load_button = QPushButton(self.grid_layout)
        self.manual_load_button.setObjectName("manual_load_button")
        self.manual_load_button.setMinimumSize(QSize(0, 36))
        self.manual_load_button.setFont(font1)
        self.manual_load_button.setStyleSheet(
            "QPushButton {\n"
            "	border-radius: 5px;\n"
            "	background: #11283D;\n"
            "	color: white;\n"
            "	padding: 5px 20px;\n"
            "}\n"
            "\n"
            "QPushButton:hover {\n"
            "    border: 2px solid #C9D6EA;\n"
            "}"
        )

        self.button_area.addWidget(self.manual_load_button)

        self.load_static_button = QPushButton(self.grid_layout)
        self.load_static_button.setObjectName("load_static_button")
        self.load_static_button.setMinimumSize(QSize(0, 36))
        self.load_static_button.setFont(font1)
        self.load_static_button.setStyleSheet(
            "QPushButton {\n"
            "	border-radius: 5px;\n"
            "	background: #11283D;\n"
            "	color: white;\n"
            "	padding: 5px 20px;\n"
            "}\n"
            "\n"
            "QPushButton:hover {\n"
            "    border: 2px solid #C9D6EA;\n"
            "}"
        )

        self.button_area.addWidget(self.load_static_button)

        self.line_2 = QFrame(self.grid_layout)
        self.line_2.setObjectName("line_2")
        self.line_2.setStyleSheet("border: 2px solid #22303D;")
        self.line_2.setFrameShape(QFrame.HLine)
        self.line_2.setFrameShadow(QFrame.Sunken)

        self.button_area.addWidget(self.line_2)

        self.send_target_drop_button = QPushButton(self.grid_layout)
        self.send_target_drop_button.setObjectName("send_target_drop_button")
        sizePolicy9 = QSizePolicy(QSizePolicy.Minimum, QSizePolicy.Expanding)
        sizePolicy9.setHorizontalStretch(0)
        sizePolicy9.setVerticalStretch(0)
        sizePolicy9.setHeightForWidth(
            self.send_target_drop_button.sizePolicy().hasHeightForWidth()
        )
        self.send_target_drop_button.setSizePolicy(sizePolicy9)
        self.send_target_drop_button.setFont(font1)
        self.send_target_drop_button.setStyleSheet(
            "QPushButton {\n"
            "	background-color: qlineargradient(spread:pad, x1:0, y1:0, x2:0, y2:1, stop:0 rgba(0, 53, 101, 255), 	stop:1 rgba(8, 100, 184, 255));\n"
            "	border-radius: 5px;\n"
            "	border-image: none;\n"
            "	border: none;\n"
            "	color: white;\n"
            "	padding: 5px 20px;\n"
            "}\n"
            "\n"
            "QPushButton:hover {\n"
            "    border: 2px solid #C9D6EA;\n"
            "}"
        )

        self.button_area.addWidget(self.send_target_drop_button)

        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setSpacing(0)
        self.horizontalLayout.setObjectName("horizontalLayout")
        self.horizontalLayout.setContentsMargins(-1, 0, -1, -1)
        self.label_3 = QLabel(self.grid_layout)
        self.label_3.setObjectName("label_3")
        sizePolicy10 = QSizePolicy(QSizePolicy.Fixed, QSizePolicy.Preferred)
        sizePolicy10.setHorizontalStretch(0)
        sizePolicy10.setVerticalStretch(0)
        sizePolicy10.setHeightForWidth(self.label_3.sizePolicy().hasHeightForWidth())
        self.label_3.setSizePolicy(sizePolicy10)
        self.label_3.setMaximumSize(QSize(80, 16777215))
        self.label_3.setFont(font)
        self.label_3.setStyleSheet("color: white;")

        self.horizontalLayout.addWidget(self.label_3)

        self.force_drop_slider = QSlider(self.grid_layout)
        self.force_drop_slider.setObjectName("force_drop_slider")
        sizePolicy6.setHeightForWidth(
            self.force_drop_slider.sizePolicy().hasHeightForWidth()
        )
        self.force_drop_slider.setSizePolicy(sizePolicy6)
        self.force_drop_slider.setStyleSheet(
            "/* QSlider styles for pill-shaped handle and slider area */\n"
            "QSlider::groove:horizontal {\n"
            "    background: #0B1927; /* Green background */\n"
            "    height: 22px; /* Adjust the height to your preference */\n"
            "    border-radius: 11px; /* Make it pill-shaped */\n"
            "}\n"
            "\n"
            "QSlider::handle:horizontal {\n"
            "	color: white;\n"
            "    background: #11283D; /* Yellow handle */\n"
            "    width: 50px; /* Width of the handle */\n"
            "    height: 22px; /* Adjust the height to your preference */\n"
            "    border-radius: 11px; /* Make it pill-shaped */\n"
            "}\n"
            "\n"
            "QSlider::handle:horizontal:pressed {\n"
            "    background: red; /* Handle color when pressed */\n"
            "}\n"
            ""
        )
        self.force_drop_slider.setOrientation(Qt.Horizontal)

        self.horizontalLayout.addWidget(self.force_drop_slider)

        self.button_area.addLayout(self.horizontalLayout)

        self.gridLayout.addLayout(self.button_area, 1, 2, 1, 1)

        self.bin_area = QFrame(self.grid_layout)
        self.bin_area.setObjectName("bin_area")
        sizePolicy10.setHeightForWidth(self.bin_area.sizePolicy().hasHeightForWidth())
        self.bin_area.setSizePolicy(sizePolicy10)
        self.bin_area.setMinimumSize(QSize(400, 0))
        self.bin_area.setMaximumSize(QSize(600, 16777215))
        self.bin_area.setFont(font)
        self.bin_area.setStyleSheet(
            "background-color: #0D1B28;\n" "border-radius: 5px;\n" ""
        )
        self.storage_area = QVBoxLayout(self.bin_area)
        self.storage_area.setObjectName("storage_area")
        self.controls = QLabel(self.bin_area)
        self.controls.setObjectName("controls")
        sizePolicy11 = QSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        sizePolicy11.setHorizontalStretch(0)
        sizePolicy11.setVerticalStretch(0)
        sizePolicy11.setHeightForWidth(self.controls.sizePolicy().hasHeightForWidth())
        self.controls.setSizePolicy(sizePolicy11)
        self.controls.setFont(font)
        self.controls.setStyleSheet("color: white;")
        self.controls.setAlignment(Qt.AlignCenter)

        self.storage_area.addWidget(self.controls)

        self.controls2 = QLabel(self.bin_area)
        self.controls2.setObjectName("controls2")
        sizePolicy11.setHeightForWidth(self.controls2.sizePolicy().hasHeightForWidth())
        self.controls2.setSizePolicy(sizePolicy11)
        self.controls2.setFont(font)
        self.controls2.setStyleSheet("color: white;")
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

        self.gridLayout.addWidget(self.bin_area, 1, 0, 1, 1)

        self.titlebar_area = QHBoxLayout()
        self.titlebar_area.setObjectName("titlebar_area")
        self.titlebar_area.setContentsMargins(0, 9, -1, 3)
        self.textlogo = QLabel(self.grid_layout)
        self.textlogo.setObjectName("textlogo")
        self.textlogo.setPixmap(QPixmap("../../../Downloads/textlogo.png"))

        self.titlebar_area.addWidget(self.textlogo)

        self.horizontalSpacer = QSpacerItem(
            40, 20, QSizePolicy.Expanding, QSizePolicy.Minimum
        )

        self.titlebar_area.addItem(self.horizontalSpacer)

        self.title_button_area = QHBoxLayout()
        self.title_button_area.setSpacing(5)
        self.title_button_area.setObjectName("title_button_area")
        self.minimize_button = QPushButton(self.grid_layout)
        self.minimize_button.setObjectName("minimize_button")
        sizePolicy10.setHeightForWidth(
            self.minimize_button.sizePolicy().hasHeightForWidth()
        )
        self.minimize_button.setSizePolicy(sizePolicy10)
        self.minimize_button.setMinimumSize(QSize(30, 30))
        self.minimize_button.setMaximumSize(QSize(30, 30))
        self.minimize_button.setStyleSheet(
            "QPushButton {\n"
            "    border: none; \n"
            "}\n"
            "\n"
            "QPushButton:hover {\n"
            "    background-color: #0D1F30; \n"
            "}\n"
            "\n"
            "QPushButton:pressed {\n"
            "    background-color: #003565; \n"
            "}"
        )
        icon = QIcon()
        icon.addFile(
            "../../../Downloads/minimize.png", QSize(), QIcon.Normal, QIcon.Off
        )
        self.minimize_button.setIcon(icon)

        self.title_button_area.addWidget(self.minimize_button)

        self.close_button = QPushButton(self.grid_layout)
        self.close_button.setObjectName("close_button")
        sizePolicy5.setHeightForWidth(
            self.close_button.sizePolicy().hasHeightForWidth()
        )
        self.close_button.setSizePolicy(sizePolicy5)
        self.close_button.setMinimumSize(QSize(30, 30))
        self.close_button.setMaximumSize(QSize(30, 30))
        self.close_button.setStyleSheet(
            "QPushButton {\n"
            "    border: none; \n"
            "}\n"
            "\n"
            "QPushButton:hover {\n"
            "    background-color: #0D1F30; \n"
            "}\n"
            "\n"
            "QPushButton:pressed {\n"
            "    background-color: #003565; \n"
            "}"
        )
        icon1 = QIcon()
        icon1.addFile("../../../Downloads/close.png", QSize(), QIcon.Normal, QIcon.Off)
        self.close_button.setIcon(icon1)

        self.title_button_area.addWidget(self.close_button)

        self.titlebar_area.addLayout(self.title_button_area)

        self.gridLayout.addLayout(self.titlebar_area, 0, 0, 1, 3)

        self.gridLayout.setRowStretch(0, 1)
        self.gridLayout.setRowStretch(1, 20)
        self.gridLayout.setRowStretch(2, 8)
        self.gridLayout.setColumnStretch(0, 2)
        self.gridLayout.setColumnStretch(1, 8)
        self.gridLayout.setColumnStretch(2, 1)
        MainWindow.setCentralWidget(self.grid_layout)
        self.menubar = QMenuBar(MainWindow)
        self.menubar.setObjectName("menubar")
        self.menubar.setGeometry(QRect(0, 0, 1418, 22))
        MainWindow.setMenuBar(self.menubar)
        self.statusbar = QStatusBar(MainWindow)
        self.statusbar.setObjectName("statusbar")
        MainWindow.setStatusBar(self.statusbar)

        self.retranslateUi(MainWindow)

        QMetaObject.connectSlotsByName(MainWindow)

    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(
            QCoreApplication.translate("MainWindow", "UBC AeroDesign Gamer GUI", None)
        )
        self.image_area.setText(
            QCoreApplication.translate(
                "MainWindow", "Pick an image below to start.", None
            )
        )
        self.state_select_dropdown.setItemText(
            0, QCoreApplication.translate("MainWindow", "Select State...", None)
        )

        self.state_select_dropdown.setCurrentText(
            QCoreApplication.translate("MainWindow", "Select State...", None)
        )
        self.set_state_button.setText(
            QCoreApplication.translate("MainWindow", "Set State", None)
        )
        self.load_from_redis_label.setText(
            QCoreApplication.translate(
                "MainWindow", "LOAD FROM REDIS PREDICTIONS", None
            )
        )
        self.prediction_entry_text.setText(
            QCoreApplication.translate("MainWindow", "0", None)
        )
        self.prediction_entry_text.setPlaceholderText(
            QCoreApplication.translate("MainWindow", "Select State...", None)
        )
        self.load_prediction_button.setText(
            QCoreApplication.translate("MainWindow", "Load Prediction", None)
        )
        self.manual_lat_long_label.setText(
            QCoreApplication.translate("MainWindow", "LOAD LATITUDE & LONGITUDE", None)
        )
        self.lat_label.setText(QCoreApplication.translate("MainWindow", "Lat:", None))
        self.long_label.setText(QCoreApplication.translate("MainWindow", "Long:", None))
        self.lat_line_edit.setText(QCoreApplication.translate("MainWindow", "0", None))
        self.long_line_edit.setText(QCoreApplication.translate("MainWindow", "0", None))
        self.manual_load_button.setText(
            QCoreApplication.translate("MainWindow", "Load Manual", None)
        )
        self.load_static_button.setText(
            QCoreApplication.translate("MainWindow", "Load Static Disk", None)
        )
        self.send_target_drop_button.setText(
            QCoreApplication.translate("MainWindow", "Send Target/Drop PADA", None)
        )
        self.label_3.setText(
            QCoreApplication.translate("MainWindow", "FORCE DROP", None)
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
        self.textlogo.setText("")
        self.minimize_button.setText("")
        self.close_button.setText("")

    # retranslateUi
