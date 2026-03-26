import math
import re
from typing import Dict

from PySide6.QtGui import Qt
from PySide6.QtWidgets import QGridLayout, QPushButton, QLabel, QGroupBox, QTableWidget, QTableWidgetItem, QHeaderView

from App.CustomQObjects import QFloatEdit, QResultTableWidgetItem
from Helpers.Tools import ChartView, ChartBarSeries
from ProblemsSystem.AbstractStructures import IProblemBackend, IProblemFrontend, Problem
from ProblemsSystem.AbstractStructures import ProblemArgs, ProblemResult
from ProblemsSystem.LibFunctions import create_table


class NaturalFrequencySpectrumProblemBackend(IProblemBackend):

    def solve(self, args: ProblemArgs) -> ProblemResult:
        res = ProblemResult()
        l0 = args[0]
        b = args[1]
        h = args[2]
        axis_freq, axes = self._axis_calc(l0, b, h)
        tangents, t1, t2, t3 = self._tangents_calc(axis_freq)
        oblique, obl_freq = self._oblique_calc(axis_freq)
        data = self._merge_dicts(axes, tangents, oblique)
        t = self._merge_dicts(t1, t2, t3)
        res['axes'] = axes
        res['axes_freq'] = axis_freq
        res['tangents'] = tangents
        res['t_freq'] = t
        res['oblique'] = oblique
        res['obl_freq'] = obl_freq
        res['data'] = dict(sorted(data.items()))
        return res

    def _axis_calc(self, l0, b, h):
        axes = {}
        freq = {}
        self._axis_inner_calc(freq, 'm', axes, l0)  # m calcs
        self._axis_inner_calc(freq, 'n', axes, b)  # n calcs
        self._axis_inner_calc(freq, 'p', axes, h)  # p calcs
        return freq, axes

    def _axis_inner_calc(self, freq, prefix, axes, arg):
        k = 1
        res = 0
        while res < 100:
            res = (340 / 2) * (k / arg)
            res = round(res, 2)
            key = self._get_key(prefix, k)
            if 100 > res > 0:
                self._set_dict_value(axes, res)
                freq[key] = res
            k += 1

    def _tangents_calc(self, axis_freq):
        tangents = {}
        t1_freq = self._tangents_inner_calc(axis_freq, tangents, 'm', 'n')
        t2_freq = self._tangents_inner_calc(axis_freq, tangents, 'm', 'p')
        t3_freq = self._tangents_inner_calc(axis_freq, tangents, 'n', 'p')
        return tangents, t1_freq, t2_freq, t3_freq

    def _tangents_inner_calc(self, axis_freq, tangents, prefix1, prefix2):
        i = 1
        t_freq = {}
        while True:
            key1 = self._get_key(prefix1, i)
            try:
                v1 = axis_freq[key1]
            except KeyError:
                break
            j = 1
            res = 0
            while res < 100:
                key2 = self._get_key(prefix2, j)
                try:
                    v2 = axis_freq[key2]
                except KeyError:
                    break
                res = math.sqrt(math.pow(v1, 2) + math.pow(v2, 2))
                res = round(res, 2)
                if 100 > res > 0:
                    key = key1
                    key += key2
                    self._set_dict_value(tangents, res)
                    t_freq[key] = res
                j += 1
            i += 1
        return t_freq

    def _oblique_calc(self, axis_freq):
        oblique = {}
        obl_freq = self._oblique_inner_calc(axis_freq, oblique, 'm', 'n', 'p')
        return oblique, obl_freq

    def _oblique_inner_calc(self, axis_freq, oblique, prefix1, prefix2, prefix3):
        i = 1
        obl_freq = {}
        while True:
            key1 = self._get_key(prefix1, i)
            try:
                v1 = axis_freq[key1]
            except KeyError:
                break
            j = 1
            while True:
                key2 = self._get_key(prefix2, j)
                try:
                    v2 = axis_freq[key2]
                except KeyError:
                    break
                k = 1
                while True:
                    key3 = self._get_key(prefix3, k)
                    try:
                        v3 = axis_freq[key3]
                    except KeyError:
                        break
                    res = math.sqrt(math.pow(v1, 2) + math.pow(v2, 2) + math.pow(v3, 2))
                    res = round(res, 2)
                    if 100 > res > 0:
                        key = key1 + key2 + key3
                        self._set_dict_value(obl_freq, key, res)
                        self._set_dict_value(oblique, res)
                    k += 1
                j += 1
            i += 1
        return obl_freq

    def _merge_dicts(self, *dicts: Dict):
        res = {}
        for _dict in dicts:
            for key in _dict.keys():
                self._set_dict_value(res, key, _dict[key])
        return res

    def _set_dict_value(self, dictionary: Dict, key, value=1):
        _key = key
        if _key in dictionary.keys():
            dictionary[_key] += value
        else:
            dictionary[_key] = value

    def _get_key(self, prefix, counter):
        return prefix + str(counter)


class NaturalFrequencySpectrumProblemFrontend(IProblemFrontend):

    def __init__(self):
        self.result_button = None
        self.view = None

    def init_problem(self):
        self._init_problem_interface()
        self._init_result_interface()

    def _init_problem_interface(self):
        self.view = QGridLayout()

        group = QGroupBox()
        group_layout = QGridLayout()
        group.setLayout(group_layout)

        self.l_label = QLabel("l:")
        self.l_value = QFloatEdit("10")

        self.b_label = QLabel("b:")
        self.b_value = QFloatEdit("5")

        self.h_label = QLabel("h:")
        self.h_value = QFloatEdit("3.5")

        group_layout.addWidget(self.l_label)
        group_layout.addWidget(self.l_value)
        group_layout.addWidget(self.b_label)
        group_layout.addWidget(self.b_value)
        group_layout.addWidget(self.h_label)
        group_layout.addWidget(self.h_value)

        self.result_button = QPushButton("Рассчитать")

        self.view.addWidget(group)
        self.view.addWidget(self.result_button)

    def _init_result_interface(self):
        self.result_view = QGridLayout()

    def draw_problem_interface(self, parent):
        parent.addLayout(self.view, 0, 0)

    def draw_result_interface(self, parent):
        parent.addLayout(self.result_view)

    def get_problem_args(self) -> ProblemArgs:
        args = ProblemArgs()
        args[0] = float(self.l_value.text())
        args[1] = float(self.b_value.text())
        args[2] = float(self.h_value.text())
        return args

    def _draw_res_table(self, freq: dict):
        column_count = len(freq) + 1

        label = QLabel("Таблица частот")
        label.setAlignment(Qt.AlignCenter)

        self.f_table = create_table(freq.keys(), column_count, "/", 2, "Количество частот", QResultTableWidgetItem)
        i = 0
        for val in freq.values():
            f_item = QResultTableWidgetItem()
            f = round(val, 3)
            self.f_table.setItem(1, i + 1, f_item)
            f_item.setText(str(f))
            i += 1

        self.result_view.addWidget(label)
        self.result_view.addWidget(self.f_table)

    def _draw_axes_freq_table(self, freq: dict):
        cols = ['m', 'n', 'p']
        col_count = len(cols) + 1
        self.af_table = create_table(cols, col_count, "Пределы частот", len(freq))
        label = QLabel("Частоты осевых мод")
        label.setAlignment(Qt.AlignCenter)
        c = 0
        r = 0
        cur_prefix = ""
        for key in freq.keys():
            val = freq[key]
            prefix, counter = self._parse_key(key)
            if prefix != cur_prefix:
                cur_prefix = prefix
                c += 1
                r = 0
            af = QResultTableWidgetItem()
            first_col = QTableWidgetItem(str(r + 1))
            self.af_table.setItem(r, 0, first_col)
            self.af_table.setItem(r, c, af)
            af.setText(str(val))
            r += 1

        self.result_view.addWidget(label)
        self.result_view.addWidget(self.af_table)

    def _draw_tangents_freq_table(self, freq: dict):
        cols = ['mn', 'mp', 'np']
        col_count = len(cols) + 1
        self.tf_table = create_table(cols, col_count, "Пределы частот", len(freq))
        label = QLabel("Частоты касательных мод")
        label.setAlignment(Qt.AlignCenter)
        c = 0
        r = 0
        cur_prefix1 = ""
        cur_prefix2 = ""
        for key in freq.keys():
            val = freq[key]
            key1, key2 = self._parse_t_key(key)
            prefix1, counter1 = self._parse_key(key1)
            prefix2, counter2 = self._parse_key(key2)
            if prefix1 != cur_prefix1 or prefix2 != cur_prefix2:
                cur_prefix1 = prefix1
                cur_prefix2 = prefix2
                c += 1
                r = 0
            af = QResultTableWidgetItem()
            first_col_text = str(str(counter1) + str(counter2))
            first_col = QTableWidgetItem(first_col_text)
            self.tf_table.setItem(r, 0, first_col)
            self.tf_table.setItem(r, c, af)
            af.setText(str(val))
            r += 1

        self.result_view.addWidget(label)
        self.result_view.addWidget(self.tf_table)

    def _draw_oblique_freq_table(self, freq):
        cols = ['mnp']
        col_count = len(cols) + 1
        self.tf_table = create_table(cols, col_count, "Пределы частот", len(freq))
        label = QLabel("Частоты косых мод")
        label.setAlignment(Qt.AlignCenter)
        c = 0
        r = 0
        cur_prefix1 = ""
        cur_prefix2 = ""
        cur_prefix3 = ""
        for key in freq.keys():
            val = freq[key]
            key1, key2, key3 = self._parse_o_key(key)
            prefix1, counter1 = self._parse_key(key1)
            prefix2, counter2 = self._parse_key(key2)
            prefix3, counter3 = self._parse_key(key3)
            if prefix1 != cur_prefix1 or prefix2 != cur_prefix2 or prefix3 != cur_prefix3:
                cur_prefix1 = prefix1
                cur_prefix2 = prefix2
                cur_prefix3 = prefix3
                c += 1
                r = 0
            af = QResultTableWidgetItem()
            first_col = QTableWidgetItem(str(str(counter1) + str(counter2) + str(counter3)))
            self.tf_table.setItem(r, 0, first_col)
            self.tf_table.setItem(r, c, af)
            af.setText(str(val))
            r += 1

        self.result_view.addWidget(label)
        self.result_view.addWidget(self.tf_table)

    def _parse_key(self, key: str):
        re_expr = r"^([a-zA-z]+)([0-9]+)$"
        temp = re.match(re_expr, key)
        prefix = temp.group(1)
        counter = temp.group(2)
        return prefix, counter

    def _parse_t_key(self, key: str):
        re_expr = r"([a-zA-z]+[0-9]+)"
        temp = re.findall(re_expr, key)
        match1 = temp[0]
        match2 = temp[1]
        return match1, match2

    def _parse_o_key(self, key: str):
        re_expr = r"([a-zA-z]+[0-9]+)"
        temp = re.findall(re_expr, key)
        match1 = temp[0]
        match2 = temp[1]
        match3 = temp[2]
        return match1, match2, match3

    def fill_result(self, result: ProblemResult):
        res = result['data']
        axes_freq = result['axes_freq']
        t_freq = result['t_freq']
        obl_freq = result['obl_freq']
        h = list(res.values())
        x = list(res.keys())
        self._draw_res_table(res)
        self._draw_axes_freq_table(axes_freq)
        self._draw_tangents_freq_table(t_freq)
        self._draw_oblique_freq_table(obl_freq)
        y_max = max(h) + 3
        series = ChartBarSeries("Спектр собственных частот", x, h)
        plot = ChartView.create_chart(series=series, y_max=y_max)
        self.result_view.addWidget(plot)

    def get_result_button(self):
        return self.result_button

    def get_result_view(self):
        return self.result_view


class NaturalFrequencySpectrumProblem(Problem):

    def __init__(self):
        desc = "<p>Модуль строит спектр собственных частот помещения, имеющего форму прямоугольного " \
               "параллелепипеда длины " \
               "(ℓ), ширины (b) и высоты (h) в пределах от <b>0</b> до <b>100</b> Гц</p>"
        super().__init__("Спектр собственных частот помещения", desc)
        self.frontend = NaturalFrequencySpectrumProblemFrontend()
        self.backend = NaturalFrequencySpectrumProblemBackend()
