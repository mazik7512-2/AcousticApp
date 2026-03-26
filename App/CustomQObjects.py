import re
import string
import sys
import time
from typing import Optional
import random
import PySide6
from PySide6.QtCore import QTimer, Qt, QSize, QLocale
from PySide6.QtGui import QPalette, QBrush, QColor, QDoubleValidator, QIntValidator, QFont, QValidator
from PySide6.QtWidgets import QLabel, QTableWidgetItem, QWidget, QStyle, QToolButton, QHBoxLayout, QDockWidget, \
    QTextBrowser, QLineEdit, QFrame, QPushButton

locale = QLocale(QLocale.English, QLocale.UnitedStates)  # locale for double (point)


class QResultLabel(QLabel):

    def __init__(self, parent: Optional[PySide6.QtWidgets.QWidget] = None):
        super().__init__(parent)
        self._seed = 0
        self._text_count = 20
        self._text_duration = 70
        self._default_css = "QResultLabel{padding: 5px; border-radius: 5px; background-color: #DCDCDC; opacity: 0.5;}"
        self._css = "QResultLabel{ background-color: #08ffc1; color: black; padding: 5px; border-radius: 5px; opacity: 1.0}"
        self.setStyleSheet(self._default_css)

    def setText(self, arg__1: str) -> None:
        self.setStyleSheet(self._default_css)
        for i in range(self._text_count):
            QTimer.singleShot(self._text_duration * i, lambda: self._set_rand_value())
        QTimer.singleShot(self._text_duration * self._text_count + self._text_duration, lambda: self.setStyleSheet(self._css))
        QTimer.singleShot(self._text_duration * self._text_count + self._text_duration, lambda: super(QResultLabel, self).setText(arg__1))

    def _set_rand_value(self):
        random.seed = self._seed
        rand = random.random() * 200 - 100
        self._seed += 1
        super().setText(str(rand))


class QTitleLabel(QLabel):

    def __init__(self, parent: Optional[PySide6.QtWidgets.QWidget] = None):
        super().__init__(parent)
        self._default_css = "QTitleLabel{padding: 5px; border-radius: 5px; background-color: #0b5ed7; " \
                            "opacity: 1.0; color: white; }"
        self.setFont(QFont('Times New Roman', 20))
        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setMaximumHeight(100)
        self.setWordWrap(True)

    def setText(self, arg__1: str) -> None:
        title = "Модуль: " + arg__1
        super().setText(title)
        self.setStyleSheet(self._default_css)


class QResultTableWidgetItem(QTableWidgetItem):

    def __init__(self):
        super().__init__()
        self._seed = 0
        self._text_count = 20
        self._text_duration = 70
        self.setBackground(QBrush(QColor(220, 220, 220)))

    def setText(self, arg__1: str) -> None:
        self.setBackground(QBrush(QColor(220, 220, 220)))
        for i in range(self._text_count):
            QTimer.singleShot(self._text_duration * i, lambda: self._set_rand_value())
        QTimer.singleShot(self._text_duration * self._text_count + self._text_duration,
                          lambda: super(QResultTableWidgetItem, self).setText(arg__1))
        QTimer.singleShot(self._text_duration * self._text_count + self._text_duration,
                          lambda: self.setBackground(QBrush(QColor(8, 255, 193))))

    def _set_rand_value(self):
        random.seed = self._seed
        rand = random.random() * 100
        self._seed += 1
        super().setText(str(rand))


class QInfoBrowser(QTextBrowser):

    def __init__(self, parent):
        super().__init__(parent)
        self.setFont(QFont('Roboto', 12))
        self._seed = 0
        self._step_count = 20
        self._step_duration = 50
        self.percent = 0
        self.percent_step = 5

    def setText(self, arg__1: str) -> None:
        self.clear()
        self.percent = 0
        template = "Загрузка:   "
        for i in range(self._step_count):
            QTimer.singleShot(self._step_duration * i, lambda: self._fill_text(template))
        QTimer.singleShot(self._step_duration * self._step_count + self._step_duration,
                          lambda: super(QInfoBrowser, self).setText(arg__1))

    def _fill_text(self, template):
        super().setText("<i>" + template + "</i><b>" + str(self.percent) + str("%</b>"))
        self.percent += self.percent_step

    def _set_rand_value(self):
        random.seed = self._seed
        letters = [chr(i) for i in range(1040, 1104)]
        rand = random.choices(letters, k=random.randint(20, 50))
        temp = ""
        for char in rand:
            temp += str(char)
        self._seed += 1
        super().setText(str(temp))


class UniversalDoubleValidator(QValidator):
    """
    Валидатор для чисел с плавающей точкой, поддерживающий
    как точку, так и запятую в качестве разделителя.
    """

    def __init__(self, top=float('inf'), bottom=float('-inf'), decimals=-1, parent=None):
        super().__init__(parent)
        self._decimal_digits = decimals  # -1 означает неограниченное количество знаков
        self._bottom = bottom
        self._top = top

    def setDecimals(self, decimals: int):
        """Установить количество знаков после запятой"""
        self._decimal_digits = decimals

    def decimals(self) -> int:
        """Получить количество знаков после запятой"""
        return self._decimal_digits

    def setBottom(self, bottom: float):
        """Установить нижнюю границу"""
        self._bottom = bottom

    def setTop(self, top: float):
        """Установить верхнюю границу"""
        self._top = top

    def setRange(self, bottom: float, top: float, decimals: int = -1):
        """Установить диапазон и количество знаков"""
        self._bottom = bottom
        self._top = top
        self._decimal_digits = decimals

    def validate(self, input_str: str, pos: int) -> tuple:
        """
        Проверяет введенную строку.
        Возвращает (Acceptable, Intermediate, Invalid) и позицию.
        """
        if not input_str:
            return QValidator.Intermediate, input_str, pos

        # Разрешаем минус только в начале
        if input_str.count('-') > 1:
            return QValidator.Invalid, input_str, pos
        if '-' in input_str and input_str[0] != '-':
            return QValidator.Invalid, input_str, pos

        # Проверяем количество разделителей
        separators = [input_str.count(','), input_str.count('.')]
        if sum(separators) > 1:
            return QValidator.Invalid, input_str, pos

        # Заменяем запятую на точку для проверки
        temp_str = input_str.replace(',', '.')

        # Проверяем, является ли строка числом
        try:
            # Проверяем промежуточные состояния (например, "-", ".", ",")
            if temp_str in ['-', '.', '-.', '-,']:
                return QValidator.Intermediate, input_str, pos

            # Проверяем, можно ли преобразовать в число
            value = float(temp_str)

            # Проверяем количество знаков после запятой
            if self._decimal_digits >= 0:
                parts = input_str.replace(',', '.').split('.')
                if len(parts) == 2 and len(parts[1]) > self._decimal_digits:
                    return QValidator.Invalid, input_str, pos

            # Проверяем диапазон
            if value < self._bottom or value > self._top:
                return QValidator.Intermediate, input_str, pos

            return QValidator.Acceptable, input_str, pos

        except ValueError:
            # Если есть другие недопустимые символы
            allowed_chars = set('0123456789-,.')
            if input_str[0] == '-':
                allowed_chars.add('-')

            for char in input_str:
                if char not in allowed_chars:
                    return QValidator.Invalid, input_str, pos

            return QValidator.Intermediate, input_str, pos

    def fixup(self, input_str: str) -> str:
        """
        Исправляет строку при необходимости.
        Заменяет запятые на точки для корректного преобразования.
        """
        if not input_str:
            return input_str

        # Заменяем запятую на точку
        fixed = input_str.replace(',', '.')

        try:
            value = float(fixed)

            # Ограничиваем значение диапазоном
            if value < self._bottom:
                value = self._bottom
            elif value > self._top:
                value = self._top

            # Форматируем с учетом количества знаков
            if self._decimal_digits >= 0:
                return f"{value:.{self._decimal_digits}f}"
            else:
                return str(value)

        except ValueError:
            return input_str


class QFloatEdit(QLineEdit):

    def __init__(self, arg1, parent=None, min_val=sys.float_info.min,  max_val=sys.float_info.max):
        super().__init__(arg1, parent)
        validator = UniversalDoubleValidator(min_val, max_val, 50) #QDoubleValidator(min_val, max_val, 50)
        validator.setLocale(locale)
        #validator.setNotation(QDoubleValidator.StandardNotation)
        self.setValidator(validator)

    def text(self) -> str:
        return super().text().replace(',', '.')


class QIntEdit(QLineEdit):

    def __init__(self, arg1, parent=None, min_val=-100, max_val=100):
        super().__init__(arg1, parent)
        validator = QIntValidator(min_val, max_val)
        self.setValidator(validator)


class QDynamicWidgetFrame(QFrame):

    def __init__(self, label: str, value: str, deleter, parent=None):
        super().__init__(parent)
        self.label = QLabel(label)
        self.value = QIntEdit(str(value), max_val=9999999)
        self.hbox = QHBoxLayout(self)
        self.buttonErase = QPushButton('X')
        self.buttonErase.setMinimumSize(30, 30)
        self.buttonErase.clicked.connect(lambda: deleter(self))
        self.hbox.addWidget(self.label)
        self.hbox.addWidget(self.value)
        self.hbox.addWidget(self.buttonErase)

    def text(self):
        return self.value.text()
