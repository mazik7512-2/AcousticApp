import math

from PySide6.QtWidgets import QGridLayout, QLabel, QPushButton, QGroupBox

from App.CustomQObjects import QFloatEdit, QIntEdit
from ProblemsSystem.AbstractStructures import IProblemBackend, IProblemFrontend, Problem
from Helpers.Tools import ChartSeries, ChartView
from ProblemsSystem.AbstractStructures import ProblemArgs, ProblemResult


class WavePassingProblemBackend(IProblemBackend):

    def __init__(self):
        self._init_backend()

    def _init_backend(self):
        self.frequencies = []
        self.k2 = []
        self.t = []
        self.n = []
        self.layout_insulation = []

    def _calc_freq(self, start, end, step):
        self.frequencies.clear()
        for i in range(start, end + 1, step):
            self.frequencies.append(i)

    def solve(self, args: ProblemArgs) -> ProblemResult:
        self.frequencies.clear()
        self.k2.clear()
        self.t.clear()
        self.n.clear()
        self.layout_insulation.clear()

        res = ProblemResult()
        d = args[0]
        p2 = args[1]
        c2 = args[2]

        start = args[3]
        end = args[4]
        step = args[5]

        self._calc_freq(start, end, step)

        R1 = 420
        R2 = p2 * c2

        for f in self.frequencies:
            _k2 = (2 * math.pi * f) / c2
            self.k2.append(_k2)
            _t = 2 / math.sqrt(math.pow((R1 / R2 + R2 / R1), 2) * math.pow(math.sin(_k2 * d), 2) + 4 * math.pow(math.cos(_k2 * d), 2))
            self.t.append(_t)
            _n = 1 / (_t * _t)
            self.n.append(_n)
            _sound_ins = 10 * math.log10(_n)
            self.layout_insulation.append(_sound_ins)

        res['freq'] = self.frequencies
        res['k2'] = self.k2
        res['t'] = self.t
        res['n'] = self.n
        res['sound_ins'] = self.layout_insulation

        return res


class WavePassingProblemFrontend(IProblemFrontend):

    def __init__(self):
        self.view = None
        self.result_button = None

    def init_problem(self):
        self._init_problem_interface()
        self._init_result_interface()

    def _init_problem_interface(self):
        self.view = QGridLayout()

        group = QGroupBox()
        group_layout = QGridLayout()
        group.setLayout(group_layout)

        self.d_label = QLabel("Толщина слоя (d), м:")
        self.d_value = QFloatEdit("0.25")

        self.p2_label = QLabel("Плотность материала (p2), кг/м3:")
        self.p2_value = QFloatEdit("2500")

        self.c2_label = QLabel("Скорость звука в материале (c2), м/с:")
        self.c2_value = QFloatEdit("3700")

        settings_box = QGroupBox()
        settings_box.setTitle("Настройки")
        box_layout = QGridLayout(settings_box)

        self.start_label = QLabel("Начальное значение частоты (f min), Гц:")
        self.start_value = QIntEdit("100")

        self.end_label = QLabel("Конечное значение частоты (f max), Гц:")
        self.end_value = QIntEdit("1000")

        self.step_label = QLabel("Шаг частоты:")
        self.step_value = QIntEdit("100")

        box_layout.addWidget(self.start_label)
        box_layout.addWidget(self.start_value)

        box_layout.addWidget(self.end_label)
        box_layout.addWidget(self.end_value)

        box_layout.addWidget(self.step_label)
        box_layout.addWidget(self.step_value)

        self.result_button = QPushButton("Рассчитать")

        group_layout.addWidget(self.d_label)
        group_layout.addWidget(self.d_value)
        group_layout.addWidget(self.p2_label)
        group_layout.addWidget(self.p2_value)
        group_layout.addWidget(self.c2_label)
        group_layout.addWidget(self.c2_value)

        self.view.addWidget(group)
        self.view.addWidget(settings_box)

        self.view.addWidget(self.result_button)

    def _init_result_interface(self):
        self.result_view = QGridLayout()

    def draw_problem_interface(self, parent):
        parent.addLayout(self.view, 0, 0)

    def draw_result_interface(self, parent):
        parent.addLayout(self.result_view)

    def get_problem_args(self):
        args = ProblemArgs()
        args[0] = float(self.d_value.text())
        args[1] = float(self.p2_value.text())
        args[2] = float(self.c2_value.text())
        args[3] = int(self.start_value.text())
        args[4] = int(self.end_value.text())
        args[5] = int(self.step_value.text())
        return args

    def fill_result(self, result):
        freq = result['freq']
        t = result['t']
        sound_ins = result['sound_ins']
        y_max_1 = max(t) + 0.002
        y_max_2 = max(sound_ins) + 10
        series_1 = ChartSeries("Прохождение", freq, t)
        series_2 = ChartSeries("Звукоизоляция", freq, sound_ins)
        plot1 = ChartView.create_chart(series=series_1, y_max=y_max_1)
        plot2 = ChartView.create_chart(series=series_2, y_max=y_max_2)
        self.result_view.addWidget(plot1)
        self.result_view.addWidget(plot2)

    def get_result_button(self):
        return self.result_button

    def get_result_view(self):
        return self.result_view


class WavePassingProblem(Problem):

    def __init__(self):
        desc = "<p>Модуль строит графики зависимости коэффициента прохождения звуковой волны через слой материала и " \
               "звукоизоляции слоя (в дБ) от частоты звука в пределах от <b>100</b> Гц до <b>1000</b> Гц.</p>" \
               "<p>Толщина слоя <b>d</b>, плотность материала <b>p2</b>, скорость звука в материале <b>c2</b>.</p>"
        super().__init__("Прохождение звуковой волны", desc)
        self.backend = WavePassingProblemBackend()
        self.frontend = WavePassingProblemFrontend()
