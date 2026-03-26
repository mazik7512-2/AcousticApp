# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'AccApp.ui'
##
## Created by: Qt User Interface Compiler version 6.6.1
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
from PySide6.QtWidgets import (QApplication, QComboBox, QDockWidget, QGridLayout,
    QHBoxLayout, QLabel, QLayout, QMainWindow,
    QMenuBar, QPushButton, QScrollArea, QSizePolicy,
    QStatusBar, QTextBrowser, QVBoxLayout, QWidget)
import App.rc_images
from App.CustomQObjects import QInfoBrowser, QTitleLabel


class Ui_MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        self.setupUi()

    def setupUi(self):

        if not self.objectName():
            self.setObjectName(u"MainWindow")
        self.resize(1000, 800)
        icon = QIcon()
        icon.addFile(u":/icons/geology_icon.png", QSize(), QIcon.Normal, QIcon.Off)
        self.setWindowIcon(icon)
        self.setStyleSheet(u"QPushButton {\n"
"  background-color: #0d6efd;\n"
"  color: black;\n"
"  font-weight: 600;\n"
"  border-radius: 8px;\n"
"  border: 1px solid #0d6efd;\n"
"  padding: 5px 15px;\n"
"  margin-top: 10px;\n"
"  outline: 0px;\n"
"}\n"
"\n"
"QPushButton:hover,\n"
"QPushButton:focus {\n"
"  background-color: #0b5ed7;\n"
"  border: 3px solid #9ac3fe;\n"
"	color: white;\n"
"}\n"
"\n"
"QWidget{\n"
"	background-color: #ffffff;\n"
"}\n"
"\n"
"QLabel {\n"
"  color: #464d55;\n"
"  font-weight: 600;\n"
"}\n"
"\n"
"QLabel#heading {\n"
"  color: #0f1925;\n"
"  font-size: 18px;\n"
"  margin-bottom: 10px;\n"
"}\n"
"\n"
"QLineEdit {\n"
"  border-radius: 8px;\n"
"  border: 1px solid #e0e4e7;\n"
"  padding: 5px 15px;\n"
"}\n"
"\n"
"QLineEdit:focus {\n"
"  border: 1px solid #d0e3ff;\n"
"}\n"
"\n"
"QLineEdit::placeholder {\n"
"  color: #767e89;\n"
"}\n"
"QGroupBox{\n"
"    border: 1px solid rgb(80,80,80);\n"
"    border-radius:6px;\n"
"    margin-top: 12px; \n"
"}\n"
"QGroupBox:title {\n"
"    color:rgb(28,151,234);\n"
"    left: 10px;"
                           ""
                        "\n"
"}\n"
"QVBoxLayout, QHBoxLayout{\n"
"	border-radius: 5px;\n"
"}\n"
"")
        self.centralwidget = QWidget(self)
        self.centralwidget.setObjectName(u"centralwidget")
        sizePolicy = QSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.centralwidget.sizePolicy().hasHeightForWidth())
        self.centralwidget.setSizePolicy(sizePolicy)
        self.centralwidget.setLayoutDirection(Qt.LeftToRight)
        self.horizontalLayout_3 = QHBoxLayout(self.centralwidget)
        self.horizontalLayout_3.setObjectName(u"horizontalLayout_3")
        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.horizontalLayout.setSizeConstraint(QLayout.SetMaximumSize)
        self.horizontalLayout_2 = QHBoxLayout()
        self.horizontalLayout_2.setSpacing(1)
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.horizontalLayout_2.setSizeConstraint(QLayout.SetDefaultConstraint)
        self.ButtonsScrollArea = QScrollArea(self.centralwidget)
        self.ButtonsScrollArea.setObjectName(u"ButtonsScrollArea")
        sizePolicy1 = QSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)
        sizePolicy1.setHorizontalStretch(0)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.ButtonsScrollArea.sizePolicy().hasHeightForWidth())
        self.ButtonsScrollArea.setSizePolicy(sizePolicy1)
        self.ButtonsScrollArea.setWidgetResizable(True)
        #self.scrollAreaWidgetContents_3 = QWidget(self.ButtonsScrollArea)
        #self.scrollAreaWidgetContents_3.setObjectName(u"scrollAreaWidgetContents_3")
        #self.scrollAreaWidgetContents_3.setGeometry(QRect(0, 0, 342, 733))
        self.verticalLayoutWidget_2 = QWidget(self.ButtonsScrollArea)
        self.verticalLayoutWidget_2.setObjectName(u"verticalLayoutWidget_2")
        self.verticalLayoutWidget_2.setGeometry(QRect(-1, -1, 411, 751))
        self.ButtonsLayout = QVBoxLayout(self.verticalLayoutWidget_2)
        self.ButtonsLayout.setObjectName(u"ButtonsLayout")
        self.ButtonsLayout.setContentsMargins(0, 0, 0, 0)
        self.ButtonsScrollArea.setWidget(self.verticalLayoutWidget_2)

        self.horizontalLayout_2.addWidget(self.ButtonsScrollArea)

        self.horizontalLayout.addLayout(self.horizontalLayout_2)

        self.scrollArea = QScrollArea(self.centralwidget)

        self.scrollArea.setObjectName(u"scrollArea")
        self.scrollArea.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOn)
        self.scrollArea.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.scrollArea.setWidgetResizable(True)
        self.scrollAreaWidgetContents = QWidget()
        self.scrollAreaWidgetContents.setObjectName(u"scrollAreaWidgetContents")
        self.scrollAreaWidgetContents.setGeometry(QRect(0, 0, 342, 733))
        self.layoutWidget = QWidget(self.scrollAreaWidgetContents)
        self.layoutWidget.setObjectName(u"layoutWidget")
        self.layoutWidget.setGeometry(QRect(0, 400, 341, 331))

        self.moduleViewLayout = QVBoxLayout()
        self.moduleViewLayout.setSpacing(1)
        self.moduleViewLayout.setObjectName(u"moduleViewLayout")
        self.moduleViewLayout.setStretch(0, 1)
        self.moduleViewLayout.setStretch(1, 10)

        self.moduleTitle = QTitleLabel()
        self.moduleViewLayout.addWidget(self.moduleTitle)

        self.moduleDataLayout = QGridLayout()
        self.moduleDataLayout.setObjectName(u"moduleDataLayout")

        self.moduleViewLayout.addLayout(self.moduleDataLayout)

        self.chartLayout = QVBoxLayout()
        self.chartLayout.setObjectName(u"mapLayout")
        self.verticalLayout_3 = QVBoxLayout()
        self.verticalLayout_3.setObjectName(u"verticalLayout_3")
        self.verticalLayout_3.setContentsMargins(10, -1, 10, -1)

        self.scrollArea.setWidget(self.scrollAreaWidgetContents)

        #self.moduleViewLayout.addWidget(self.scrollArea)

        self.chartLayout.addLayout(self.verticalLayout_3)

        self.chartViewLayout = QVBoxLayout()
        self.chartViewLayout.setObjectName(u"chartViewLayout")

        self.chartLayout.addLayout(self.chartViewLayout)

        self.chartLayout.setStretch(0, 1)
        self.chartLayout.setStretch(1, 5)

        self.moduleViewLayout.addLayout(self.chartLayout)

        self.moduleViewLayout.setStretch(0, 1)
        self.moduleViewLayout.setStretch(1, 1)

        #self.horizontalLayout.addLayout(self.moduleViewLayout)
        #self.layoutWidget.setLayout(self.moduleViewLayout)
        self.scrollAreaWidgetContents.setLayout(self.moduleViewLayout)
        self.horizontalLayout.addWidget(self.scrollArea)

        self.horizontalLayout.setStretch(0, 1)
        self.horizontalLayout.setStretch(1, 1)

        self.horizontalLayout_3.addLayout(self.horizontalLayout)

        self.setCentralWidget(self.centralwidget)
        self.menubar = QMenuBar(self)
        self.menubar.setObjectName(u"menubar")
        self.menubar.setGeometry(QRect(0, 0, 1000, 22))
        self.setMenuBar(self.menubar)
        self.statusbar = QStatusBar(self)
        self.statusbar.setObjectName(u"statusbar")
        self.setStatusBar(self.statusbar)
        self.sideBar = QDockWidget(self)
        self.sideBar.setObjectName(u"sideBar")
        sizePolicy.setHeightForWidth(self.sideBar.sizePolicy().hasHeightForWidth())
        self.sideBar.setSizePolicy(sizePolicy)
        self.sideBar.setFeatures(QDockWidget.DockWidgetMovable)
        self.sideBar.setAllowedAreas(Qt.LeftDockWidgetArea|Qt.RightDockWidgetArea)
        self.dockWidgetContents = QWidget()
        self.dockWidgetContents.setObjectName(u"dockWidgetContents")
        sizePolicy.setHeightForWidth(self.dockWidgetContents.sizePolicy().hasHeightForWidth())
        self.dockWidgetContents.setSizePolicy(sizePolicy)
        self.verticalLayout_2 = QVBoxLayout(self.dockWidgetContents)
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.verticalLayout = QVBoxLayout()
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.showSideBarButton = QPushButton(self.dockWidgetContents)
        self.showSideBarButton.setObjectName(u"showSideBarButton")
        self.showSideBarButton.setStyleSheet(u"QPushButton {\n"
"    border: 2px solid #8f8f91;\n"
"    border-radius: 6px;\n"
"    	"
"    min-width: 80px;\n"
                                             "font: 9pt \"Roboto\";\n"
"}\n"
"\n"
"QPushButton:hover{\n"
"\n"
"	background-color: background-color: "
                                             "background-color: background-color: qlineargradient(spread:pad, "
                                             "x1:0.244318, y1:0.744, x2:1, y2:0, stop:0.210227 rgba(77, 144, 150, "
                                             "128), stop:1 rgba(255, 255, 255, 255)); "
                                             ""
"}\n"
"\n"
"QPushButton:pressed {\n"
"    background-color: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1,\n"
"                                      stop: 0 #dadbde, stop: 1 #f6f7fa);\n"
"}\n"
"\n"
"QPushButton:flat {\n"
"    border: none; /* no border for a flat push button */\n"
"}\n"
"\n"
"QPushButton:default {\n"
"    border-color: navy; /* make the default button prominent */\n"
"}")
        icon1 = QIcon()
        icon1.addFile(u":/icons/show_hide.png", QSize(), QIcon.Normal, QIcon.Off)
        self.showSideBarButton.setIcon(icon1)

        self.verticalLayout.addWidget(self.showSideBarButton)

        self.verticalLayout_5 = QVBoxLayout()
        self.verticalLayout_5.setObjectName(u"verticalLayout_5")
        self.moduleInfo = QInfoBrowser(self.dockWidgetContents)
        self.moduleInfo.setObjectName(u"geoCalcInfo")
        self.moduleInfo.setEnabled(False)

        self.verticalLayout_5.addWidget(self.moduleInfo)


        self.verticalLayout.addLayout(self.verticalLayout_5)


        self.verticalLayout_2.addLayout(self.verticalLayout)

        self.sideBar.setWidget(self.dockWidgetContents)
        self.addDockWidget(Qt.RightDockWidgetArea, self.sideBar)
        self.sideBar.raise_()

        self.retranslateUi()


        QMetaObject.connectSlotsByName(self)
    # setupUi

    def retranslateUi(self):
        self.setWindowTitle(QCoreApplication.translate("MainWindow", u"Акустический калькулятор", None))

        self.sideBar.setWindowTitle(QCoreApplication.translate("MainWindow", u"\u0411\u043e\u043a\u043e\u0432\u0430\u044f \u043f\u0430\u043d\u0435\u043b\u044c", None))
        self.showSideBarButton.setText(QCoreApplication.translate("MainWindow", u"\u041f\u043e\u043a\u0430\u0437\u0430\u0442\u044c", None))
    # retranslateUi

