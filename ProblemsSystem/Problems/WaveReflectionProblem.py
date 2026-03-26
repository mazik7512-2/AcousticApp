import math

from PySide6.QtWidgets import QLabel, QGridLayout, QPushButton, QTableWidget, QTableWidgetItem, QHeaderView

from App.CustomQObjects import QResultTableWidgetItem, QFloatEdit
from ProblemsSystem.AbstractStructures import Problem, IProblemBackend, IProblemFrontend
from Helpers.Tools import ChartView, ChartSeries
from ProblemsSystem.AbstractStructures import ProblemArgs, ProblemResult
from ProblemsSystem.LibFunctions import create_table


class WaveReflectionProblemBackend(IProblemBackend):

    _angles_count = 10
    _angles_step = 10
    _angles = []

    def __init__(self):
        self._init_angles()

    def _init_angles(self):
        for i in range(self._angles_count):
            self._angles.append(self._angles_step * i)

    def _calc_alpha(self, R, Y, angle):
        radians = math.radians(angle)
        res = (4 * R * math.cos(radians)) / (math.pow(R * math.cos(radians) + 1, 2)
                                             + math.pow(Y * math.cos(radians), 2))
        return res

    def _calc_reflection(self, alpha):
        return math.sqrt(1 - alpha)

    def solve(self, args: ProblemArgs) -> ProblemResult:
        res = ProblemResult()
        res['angles'] = self._angles
        for angle in self._angles:
            alpha = self._calc_alpha(args[0], args[1], angle)
            reflection = self._calc_reflection(alpha)

            res['alpha'] = alpha
            res['reflection'] = reflection
        return res


class WaveReflectionProblemFrontend(IProblemFrontend):

    def __init__(self):
        self.result_button = None
        self.r_label = None
        self.y_label = None
        self.r_value = None
        self.y_value = None
        self.angles_table = None
        self.view = None

    def init_problem(self):
        self._init_problem_interface()
        self._init_result_interface()

    def _init_problem_interface(self):
        self.view = QGridLayout()

        self.r_label = QLabel("R1:")
        self.y_label = QLabel("Y1:")

        self.r_value = QFloatEdit("1.04")
        self.y_value = QFloatEdit("0.4")

        self.angles_table = create_table(range(1, 11), 11, "/", 3, "Поглощение")
        self.angles_table.setItem(2, 0, QTableWidgetItem("Отражение"))
        self.result_button = QPushButton("Рассчитать")

        self.view.addWidget(self.r_label)
        self.view.addWidget(self.r_value)

        self.view.addWidget(self.y_label)
        self.view.addWidget(self.y_value)

        self.view.addWidget(self.angles_table)
        self.view.addWidget(self.result_button)

    def _init_result_interface(self):
        self.result_view = QGridLayout()

    def draw_problem_interface(self, parent):
        parent.addLayout(self.view, 0, 0)

    def draw_result_interface(self, parent):
        parent.addLayout(self.result_view)

    def get_problem_args(self) -> ProblemArgs:
        args = ProblemArgs()
        args[0] = float(self.r_value.text())
        args[1] = float(self.y_value.text())
        return args

    def fill_result(self, result):
        self._fill_text_res(result)
        self._fill_chart_res(result)

    def _fill_text_res(self, result):
        angles = result['angles']
        _angles = ["Градусы"]
        for angle in angles:
            _angles.append(angle)
        self.angles_table.setHorizontalHeaderLabels([str(i) for i in _angles])
        for i in range(len(angles)):
            a_item = QResultTableWidgetItem()
            r_item = QResultTableWidgetItem()
            alpha = round(result['alpha'][i], 3)
            ref = round(result['reflection'][i], 3)
            self.angles_table.setItem(1, i + 1, a_item)
            self.angles_table.setItem(2, i + 1, r_item)
            a_item.setText(str(alpha))
            r_item.setText(str(ref))

    def _fill_chart_res(self, result):
        angles = result['angles']
        alpha = result['alpha']
        ref = result['reflection']
        y_max_a = max(alpha) + 0.5
        series = [ChartSeries("Поглощение", angles, alpha), ChartSeries("Отражение", angles, ref)]
        plot = ChartView.create_chart(series=series, y_max=y_max_a)
        self.result_view.addWidget(plot)

    def get_result_button(self):
        return self.result_button

    def get_result_view(self):
        return self.result_view


class WaveReflectionProblem(Problem):

    def __init__(self):
        desc = "<p>Модуль строит графики зависимости коэффициента отражения <b>r(phi)</b> и " \
               "коэффициента поглощения <b>alpha(phi)</b> " \
               "в пределах от <b>0</b> до <b>90</b> градусов.</p>"
        super().__init__("Отражение волны с постоянным импендансом", desc)
        self.frontend = WaveReflectionProblemFrontend()
        self.backend = WaveReflectionProblemBackend()
