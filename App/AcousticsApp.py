import os
import sys
from PySide6.QtGui import QResizeEvent
import PySide6.QtWidgets
from PySide6.QtCore import QEasingCurve, QPropertyAnimation, QByteArray, QRect, Qt, QTimer
from App.AcousticsUI import Ui_MainWindow
from ProblemsSystem.Loader import ModuleLoader
from Helpers.Tools import ProblemOptions, TaskOptions, ChartOptions, ChartsTypes, ChartTypes, ChartData
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import QGraphicsOpacityEffect, QGraphicsBlurEffect


class AcousticsApp:

    def __init__(self):
        self._init_app()
        self._init_modules()
        self.__init_animations()
        self.__init_slots_signals()
        self._init_styles()

    def _init_app(self):
        self._app = PySide6.QtWidgets.QApplication(sys.argv)
        # self._app.setStyle('Fusion')
        self._form = Ui_MainWindow()
        # self._form.setWindowFlags(Qt.FramelessWindowHint)
        self._form.scrollArea.setMaximumWidth(0)
        width, height = self._app.primaryScreen().size().toTuple()
        self._max_width = width
        self._max_height = height

    def start_app(self):
        self._form.show()
        self._app.exec()

    def _init_modules(self):
        loader = ModuleLoader()
        loader.init_module_group_lists()
        loader.load_all_modules_groups(self._get_task_options())

    def _get_module_options(self):
        return ProblemOptions(self._form.ButtonsLayout, self._form.moduleDataLayout,
                              self._form.moduleTitle,
                              self._form.chartViewLayout, self._form.moduleInfo,
                              self.notification)

    def _get_task_options(self):
        return TaskOptions(self._get_module_options(), None)

    def __init_animations(self):
        self._slider = False
        self._start_panel_width = 150
        self._end_panel_width = 300
        self._form.sideBar.setMaximumWidth(self._start_panel_width)

        self._start_button_width = 140
        self._end_button_width = 295
        self._form.showSideBarButton.setMaximumWidth(self._start_button_width)

        self._left_stretch = 1
        self._right_stretch = 1
        self._default_buttons_width = self._max_width # self._form.ButtonsScrollArea.maximumWidth()

        self._slide_info_animation = QPropertyAnimation(self._form.sideBar, QByteArray(b"maximumWidth"))
        self._slide_info_animation.setDuration(250)
        self._slide_info_animation.setEasingCurve(QEasingCurve.InOutSine)

        self._slide_button_animation = QPropertyAnimation(self._form.showSideBarButton, QByteArray(b"maximumWidth"))
        self._slide_button_animation.setDuration(250)
        self._slide_button_animation.setEasingCurve(QEasingCurve.InOutSine)

        self._slide_data_animation = QPropertyAnimation(self._form.ButtonsScrollArea,
                                                        QByteArray(b"maximumWidth"))
        self._slide_data_animation.setDuration(250)
        self._slide_data_animation.setEasingCurve(QEasingCurve.InOutSine)

        self._buttons_animation = QPropertyAnimation(self._form.ButtonsScrollArea,
                                                     QByteArray(b"maximumHeight"))
        self._buttons_animation.setDuration(800)
        self._buttons_animation.setStartValue(0)
        self._buttons_animation.setEndValue(self._max_height)
        self._buttons_animation.setEasingCurve(QEasingCurve.OutQuad)  # OutInQuad
        self._buttons_animation.start()

        self._desc_animation = QPropertyAnimation(self._form.sideBar,
                                                  QByteArray(b"minimumWidth"))
        self._desc_animation.setDuration(800)
        self._desc_animation.setStartValue(0)
        self._desc_animation.setEndValue(self._start_panel_width)
        self._desc_animation.setEasingCurve(QEasingCurve.OutQuad)  # OutInQuad
        self._desc_animation.start()

        self._module_animation = QPropertyAnimation(self._form.scrollArea, QByteArray(b"maximumWidth"))
        self._module_animation.setDuration(700)
        self._module_animation.setStartValue(0)
        self._module_animation.setEndValue(self._max_width)

        self._module_animation.setEasingCurve(QEasingCurve.InOutSine)
        #self._module_animation.start()
        QTimer.singleShot(400, lambda: self._module_animation.start())

    def __slide_info_panel(self):
        if self._slider:
            self._form.showSideBarButton.setText("Показать")
            self._slider = False
        else:
            self._form.showSideBarButton.setText("Скрыть")
            self._slider = True
        self.__slide_data_panel_start()
        self.__slide_info_panel_start()
        self.__slide_info_button_start()

    def __slide_info_panel_start(self):
        self._slide_info_animation.setStartValue(self._start_panel_width)
        self._slide_info_animation.setEndValue(self._end_panel_width)
        self._form.sideBar.setMaximumWidth(self._end_panel_width)
        temp = self._start_panel_width
        self._start_panel_width = self._end_panel_width
        self._end_panel_width = temp
        self._slide_info_animation.start()

    def __slide_info_button_start(self):
        self._slide_button_animation.setStartValue(self._start_button_width)
        self._slide_button_animation.setEndValue(self._end_button_width)
        temp = self._start_button_width
        self._start_button_width = self._end_button_width
        self._end_button_width = temp
        self._slide_button_animation.start()

    def __slide_data_panel_start(self):
        if not self._slider:
            self._buttons_animation.start()
            start = 0
            end = self._default_buttons_width
        else:
            start = self._default_buttons_width
            end = 0
        self._slide_data_animation.setStartValue(start)
        self._slide_data_animation.setEndValue(end)
        self._slide_data_animation.start()

    def __init_slots_signals(self):
        self._form.showSideBarButton.clicked.connect(self.__slide_info_panel)

    def notification(self, text=""):
        if len(text) > 0:
            self._form.moduleInfo.setText(text)
        if not self._slider:
            self.__slide_info_panel()

    def _init_styles(self):
        try:
            with open("style.qss", "r") as style_file:
                form_style = style_file.read()
            self._form.setStyleSheet(form_style)
        except FileNotFoundError as e:
            print(e.strerror)
