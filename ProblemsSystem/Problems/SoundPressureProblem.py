import math

from PySide6.QtWidgets import QLabel, QGridLayout, QPushButton, QGroupBox, QVBoxLayout, QFrame, QHBoxLayout

from App.CustomQObjects import QResultLabel, QIntEdit, QDynamicWidgetFrame
from ProblemsSystem.AbstractStructures import IProblemBackend, IProblemFrontend, Problem
from ProblemsSystem.AbstractStructures import ProblemResult, ProblemArgs


class SoundPressureProblemBackend(IProblemBackend):

    def solve(self, args: ProblemArgs) -> ProblemResult:
        res = ProblemResult()
        _res = 0
        for arg in args:
            _res += math.pow(10, arg / 10)
        _res = 10 * math.log10(_res)
        res['L'] = _res
        return res


class SoundPressureProblemFrontend(IProblemFrontend):

    def __init__(self):
        self.view = None
        self.label = None
        self.l1 = None
        self.l2 = None
        self.l3 = None
        self.l4 = None
        self.l_array = []
        self.result_button = None
        self.result_label = None
        self.result = None

    def init_problem(self):
        self._init_problem_interface()
        self._init_result_interface()

    def _init_problem_interface(self):
        self.view = QGridLayout()

        group1 = QGroupBox()
        layout1 = QGridLayout()
        group1.setLayout(layout1)

        self.add_group_box = QGroupBox()
        self.add_layout = QVBoxLayout()
        self.add_group_box.setLayout(self.add_layout)

        self.n_label = QLabel("Количество источников шума:")
        self.n_value = QIntEdit("1")

        self.add_n_button = QPushButton("Добавить источники шума")
        self.add_n_button.clicked.connect(self._add_n_loop_action)

        layout1.addWidget(self.n_label, 0, 0)
        layout1.addWidget(self.n_value, 1, 0)
        layout1.addWidget(self.add_n_button, 2, 0)

        self.view.addWidget(group1)

        self.label = QLabel("Звуковое давление из n-источников шума: (дБ)")
        data = ["86", "95", "101", "106"]
        self._add_n_loop_action(data)
        self.result_button = QPushButton("Рассчитать")
        for _l in self.l_array:
            self.add_layout.addWidget(_l)

        self.view.addWidget(self.add_group_box)

        self.view.addWidget(self.result_button)

    def _add_n_action(self, value="0"):
        widget = QDynamicWidgetFrame("Источник шума L" + str(len(self.l_array) + 1), str(value), self._delete_frame)
        self.add_layout.addWidget(widget)
        self.l_array.append(widget)

    def _add_n_loop_action(self, data=None):
        if not data:
            for i in range(int(self.n_value.text())):
                self._add_n_action()
        else:
            for _data in data:
                self._add_n_action(_data)

    def _delete_frame(self, frame: QFrame):
        frame.deleteLater()
        self.l_array.pop(self.l_array.index(frame))

    def _init_result_interface(self):
        self.result_view = QGridLayout()
        self._draw_res_interface()

    def _draw_res_interface(self):
        group = QGroupBox()
        group_layout = QGridLayout()
        group.setLayout(group_layout)

        self.result = QResultLabel()
        self.result_label = QLabel("Результат:")
        group_layout.addWidget(self.result_label)
        group_layout.addWidget(self.result)

        self.result_view.addWidget(group)

    def draw_problem_interface(self, parent):
        parent.addLayout(self.view, 0, 0)

    def draw_result_interface(self, parent):
        parent.addLayout(self.result_view)

    def get_problem_args(self) -> ProblemArgs:
        args = ProblemArgs()
        for _l in self.l_array:
            args.append(int(_l.text()))
        return args

    def fill_result(self, result):
        self._draw_res_interface()
        self.result.setText(str(result['L']))

    def get_result_button(self):
        return self.result_button

    def get_result_view(self):
        return self.result_view


class SoundPressureProblem(Problem):

    def __init__(self):
        desc = "<p>Определяет суммарный уровень звукового давления для n источников шума: " \
               "<i><b>от L1 до Ln</b></i></p>"
        super().__init__("Уровень звукового давления", desc)
        self.frontend = SoundPressureProblemFrontend()
        self.backend = SoundPressureProblemBackend()
