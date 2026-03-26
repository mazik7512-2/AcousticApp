import math

from PySide6.QtWidgets import QGridLayout, QLabel, QGroupBox, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView

from App.CustomQObjects import QFloatEdit, QResultLabel, QResultTableWidgetItem, QIntEdit
from ProblemsSystem.AbstractStructures import IProblemBackend, IProblemFrontend, Problem
from ProblemsSystem.AbstractStructures import ProblemArgs, ProblemResult
from Helpers.Tools import ChartSeries, ChartView
from ProblemsSystem.LibFunctions import create_table, from_cm_to_m


class CurveSoundAbsorberProblemBackend(IProblemBackend):

    def __init__(self):
        self.freq_count = 10

    def _calc_freq(self, f_min, f_res, f_max):
        freq = []
        step = (f_max - f_min) / self.freq_count  # calc step to generate f - sequence
        _freq = f_min
        for i in range(self.freq_count + 1):
            freq.append(_freq)
            _freq += step
        return freq

    def _calc_w(self, freq):
        w = []
        for f in freq:
            temp = 2 * math.pi * f
            w.append(temp)
        return w

    def _calc_r1(self, w, t, d2, p0, m, n, c, d):
        r1 = []
        for _w in w:
            temp = (2 * (t + d2) * math.sqrt(2 * p0 * m * _w)) / (n * p0 * c * d)
            r1.append(temp)
        return r1

    def ctg(self, x):
        return 1 / math.tan(x)

    def _calc_y1(self, w, t, d2, n, c, _l):
        y1 = []
        for _w in w:
            temp = ((_w * (t + d2)) / (n * c)) - (self.ctg((_w * _l) / c))
            y1.append(temp)
        return y1

    def _calc_alpha(self, R1, Y1):
        alpha = []
        count = min(len(R1), len(Y1))
        for i in range(count):
            temp = (4 * R1[i]) / (((R1[i] + 1) * (R1[i] + 1)) + (Y1[i] * Y1[i]))
            alpha.append(temp)
        return alpha

    def solve(self, args: ProblemArgs) -> ProblemResult:
        res = ProblemResult()
        _l = args[0]
        _t = args[1]
        _d = args[2]
        _a = args[3]
        self.freq_count = args[4]

        c = 339.91  # скорость звука в воздухе
        p0 = 1.34  # плотность воздуха при нормальных условиях
        m = 2 * math.pow(10, -5)  # вязкость воздуха

        s0 = (math.pi * (_d * _d)) / 4
        s = _a * _a
        n = s0 / s  # коэффициент перфорации лицевой панели

        d2 = 0
        if _d / _a <= 0.4:
            d2 = 0.96 * math.sqrt(s0) * (1 - 1.25 * _d / _a)
        else:
            raise ValueError("d / a must be <= 0.4")

        f_res = (c / (2 * math.pi)) * math.sqrt(n / ((_t + d2) * _l))
        f_min_res = f_res / 2  # f_res - (f_res / 2)
        f_max_res = 3 * f_res / 2  # f_res + (f_res / 2)

        freq = self._calc_freq(f_min_res, f_res, f_max_res)
        w = self._calc_w(freq)
        R1 = self._calc_r1(w, _t, d2, p0, m, n, c, _d)
        Y1 = self._calc_y1(w, _t, d2, n, c, _l)
        alpha = self._calc_alpha(R1, Y1)

        res['alpha'] = alpha
        res['freq'] = freq
        res['f_min'] = f_min_res
        res['f_res'] = f_res
        res['f_max'] = f_max_res
        return res


class CurveSoundAbsorberProblemFrontend(IProblemFrontend):

    def __init__(self):
        self.result_button = None
        self.view = None

    def init_problem(self):
        self._init_problem_interface()
        self._init_result_interface()

    def _init_problem_interface(self):
        self.view = QGridLayout()

        group_settings = QGroupBox()
        group_settings_layout = QGridLayout()
        group_settings.setTitle("Настройки")
        group_settings.setLayout(group_settings_layout)

        self.count_label = QLabel("Количество шагов:")
        self.count_value = QIntEdit("10")

        group_settings_layout.addWidget(self.count_label)
        group_settings_layout.addWidget(self.count_value)

        self.view.addWidget(group_settings)

        group = QGroupBox()
        group_layout = QGridLayout()
        group.setLayout(group_layout)

        self.l_label = QLabel("Расстояние от стенки (l), см:")
        self.l_value = QFloatEdit("1")

        self.t_label = QLabel("Толщина панели (t), см:")
        self.t_value = QFloatEdit("0.2")

        self.d_label = QLabel("Диаметр отверстия (d), см:")
        self.d_value = QFloatEdit("0.2")

        self.a_label = QLabel("Шаг перфорации (a), см:")
        self.a_value = QFloatEdit("2")

        self.result_button = QPushButton("Рассчитать")

        group_layout.addWidget(self.l_label)
        group_layout.addWidget(self.l_value)
        group_layout.addWidget(self.t_label)
        group_layout.addWidget(self.t_value)
        group_layout.addWidget(self.d_label)
        group_layout.addWidget(self.d_value)
        group_layout.addWidget(self.a_label)
        group_layout.addWidget(self.a_value)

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
        args[0] = from_cm_to_m(float(self.l_value.text()))
        args[1] = from_cm_to_m(float(self.t_value.text()))
        args[2] = from_cm_to_m(float(self.d_value.text()))
        args[3] = from_cm_to_m(float(self.a_value.text()))
        args[4] = int(self.count_value.text())
        return args

    def _draw_res_interface(self):
        group = QGroupBox()
        group_layout = QGridLayout()
        group.setLayout(group_layout)
        group.setTitle("Частоты")

        self.f_min_label = QLabel("f min")
        self.f_min_res = QResultLabel()

        self.f_res_label = QLabel("f рез")
        self.f_res = QResultLabel()

        self.f_max_label = QLabel("f max")
        self.f_max_res = QResultLabel()

        group_layout.addWidget(self.f_min_label)
        group_layout.addWidget(self.f_min_res)

        group_layout.addWidget(self.f_res_label)
        group_layout.addWidget(self.f_res)

        group_layout.addWidget(self.f_max_label)
        group_layout.addWidget(self.f_max_res)

        self.result_view.addWidget(group)

    def _draw_result_table(self, freq):
        column_count = len(freq) + 1
        self.f_table = create_table(range(1, column_count), column_count, "/", 2, "Частоты")
        self.f_table.setHorizontalHeaderItem(1, QTableWidgetItem("f min"))
        self.f_table.setHorizontalHeaderItem(column_count - 1, QTableWidgetItem("f max"))
        self.f_table.setHorizontalHeaderItem(int(column_count / 2), QTableWidgetItem("f рез"))
        for i in range(len(freq)):
            f_item = QResultTableWidgetItem()
            f = round(freq[i], 3)
            self.f_table.setItem(1, i + 1, f_item)
            f_item.setText(str(f))
        self.result_view.addWidget(self.f_table)

    def fill_result(self, result: ProblemResult):
        alpha = result['alpha']
        freq = result['freq']
        f_min = result['f_min']
        f_res = result['f_res']
        f_max = result['f_max']

        self._draw_res_interface()
        self._draw_result_table(freq)

        self.f_min_res.setText(str(f_min))
        self.f_res.setText(str(f_res))
        self.f_max_res.setText(str(f_max))

        y_max = max(alpha) + 0.10
        series = ChartSeries("Кривая поглощения", freq, alpha)
        plot = ChartView.create_chart(series=series, y_max=y_max)
        self.result_view.addWidget(plot)

    def get_result_button(self):
        return self.result_button

    def get_result_view(self):
        return self.result_view


class CurveSoundProblem(Problem):

    def __init__(self):
        desc = "<p>Резонансный звукопоглотитель представляет собой жесткую, " \
               "перфорированную круглыми отверстиями панель," \
               "отстоящую от жесткой стенки на расстояние <b>ℓ</b>.</p> " \
               "<p>Толщина панели <b>t</b>, диаметр отверстия <b>d</b>, шаг перфорации <b>a</b>.</p>" \
               "<p>Модуль рассчитывает резонансную частоту поглотителя и " \
               "строит зависимость коэффициента звукопоглощения alpha " \
               "от частоты в пределах от  <b>fрез/2  до 3fрез/2</b></p>."
        super().__init__("Кривая звукопоглощения", desc)
        self.backend = CurveSoundAbsorberProblemBackend()
        self.frontend = CurveSoundAbsorberProblemFrontend()
