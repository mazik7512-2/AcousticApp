import math

from PySide6.QtGui import QPixmap, Qt
from PySide6.QtWidgets import QGridLayout, QLabel, QPushButton, QGroupBox

from App.CustomQObjects import QFloatEdit, QResultLabel
from ProblemsSystem.AbstractStructures import IProblemBackend, IProblemFrontend, Problem
from ProblemsSystem.AbstractStructures import ProblemArgs, ProblemResult
#from ProblemsSystem.Problems.SoundLevelGraphics import Room3DWidget, InterferenceControlPanel


class SoundLevelProblemBackend(IProblemBackend):

    def solve(self, args: ProblemArgs) -> ProblemResult:
        res = ProblemResult()
        f = args[0]
        t = args[1]
        L = args[2]

        y = 1.4  # коэффициент Пуассона
        R = 8.31  # газовая постоянная
        M = 0.029  # молярная масса воздуха

        T = 273 + t  # температура воздуха

        c = math.sqrt((y * R * T) / M)  # скорость звука в воздухе

        p0 = 2 * math.pow(10, -5)  # порог слышимости

        p0c = 100000 * math.sqrt((y * M) / (R * T))  # волновое сопротивление воздуха
        _l = c / f  # длина звуковой волны
        p_max = y * p0 * math.pow(10, L / 20)  # амплитуда звукового давления
        v_max = p_max / p0c  # амплитуда скорости колебаний
        e_max = v_max / (2 * math.pi * f)  # амплитуда смещения частиц в волне
        dT_max = ((y - 1) * T * v_max) / c  # амплитуда колебаний температуры
        res['p0c'] = p0c
        res['lambda'] = _l
        res['p_max'] = p_max
        res['v_max'] = v_max
        res['e_max'] = e_max
        res['dT_max'] = dT_max
        res['c'] = c
        return res


class SoundLevelProblemFrontend(IProblemFrontend):

    def __init__(self):
        super().__init__()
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

        self.f_label = QLabel("Частота (f), Гц:")
        self.f_value = QFloatEdit("600")

        self.t_label = QLabel("Температура (t), C:")
        self.t_value = QFloatEdit("15", None, -100, 100)

        self.l_label = QLabel("Уровень звукового давления (L), дБ:")
        self.l_value = QFloatEdit("100")

        self.result_button = QPushButton("Рассчитать")

        group_layout.addWidget(self.f_label)
        group_layout.addWidget(self.f_value)
        group_layout.addWidget(self.t_label)
        group_layout.addWidget(self.t_value)
        group_layout.addWidget(self.l_label)
        group_layout.addWidget(self.l_value)

        self.view.addWidget(group)
        self.view.addWidget(self.result_button)

    def _init_result_interface(self):
        self.result_view = QGridLayout()

    def draw_problem_interface(self, parent):
        parent.addLayout(self.view, 0, 0)

    def draw_result_interface(self, parent):
        parent.addLayout(self.result_view)

    def _draw_res_interface(self):
        group_1 = QGroupBox()
        group_1_layout = QGridLayout()
        group_1.setLayout(group_1_layout)

        self.c_label = QLabel("Скорость звука в воздухе, м/с:")
        self.c_value = QResultLabel()

        self.p0c_label = QLabel("Волновое сопротивление воздуха:")
        self.p0c_value = QResultLabel()

        self.lambda_label = QLabel("Длина звуковой волны:")
        self.lambda_value = QResultLabel()

        group_1_layout.addWidget(self.c_label)
        group_1_layout.addWidget(self.c_value)
        group_1_layout.addWidget(self.p0c_label)
        group_1_layout.addWidget(self.p0c_value)
        group_1_layout.addWidget(self.lambda_label)
        group_1_layout.addWidget(self.lambda_value)

        group_2 = QGroupBox()
        group_2_layout = QGridLayout()
        group_2.setLayout(group_2_layout)

        self.p_max_label = QLabel("Амплитуда звукового давления:")
        self.p_max_value = QResultLabel()

        self.v_max_label = QLabel("Амплитуда колебательной скорости:")
        self.v_max_value = QResultLabel()

        group_2_layout.addWidget(self.p_max_label)
        group_2_layout.addWidget(self.p_max_value)
        group_2_layout.addWidget(self.v_max_label)
        group_2_layout.addWidget(self.v_max_value)

        group_3 = QGroupBox()
        group_3_layout = QGridLayout()
        group_3.setLayout(group_3_layout)

        self.e_max_label = QLabel("Смещение частиц воздуха в волне:")
        self.e_max_value = QResultLabel()

        self.dT_max_label = QLabel("Амплитуда колебаний температуры в волне:")
        self.dT_max_value = QResultLabel()

        group_3_layout.addWidget(self.e_max_label)
        group_3_layout.addWidget(self.e_max_value)
        group_3_layout.addWidget(self.dT_max_label)
        group_3_layout.addWidget(self.dT_max_value)

        group_4 = QGroupBox()
        group_4_layout = QGridLayout()
        group_4.setLayout(group_4_layout)

        self.sound_level_label = QLabel("Уровень громкости в фонах:")
        self.sound_level_value = QLabel()

        group_4_layout.addWidget(self.sound_level_label)
        group_4_layout.addWidget(self.sound_level_value)

        self.result_view.addWidget(group_1)
        self.result_view.addWidget(group_2)
        self.result_view.addWidget(group_3)
        self.result_view.addWidget(group_4)

    def get_problem_args(self) -> ProblemArgs:
        args = ProblemArgs()
        args[0] = float(self.f_value.text())
        args[1] = float(self.t_value.text())
        args[2] = float(self.l_value.text())
        return args

    def fill_result(self, result: ProblemResult):
        c = str(result['c'])
        p0c = str(result['p0c'])
        _l = str(result['lambda'])
        p_max = str(result['p_max'])
        v_max = str(result['v_max'])
        e_max = str(result['e_max'])
        dT_max = str(result['dT_max'])

        self._draw_res_interface()

        self.c_value.setText(c)
        self.p0c_value.setText(p0c)
        self.lambda_value.setText(_l)
        self.p_max_value.setText(p_max)
        self.v_max_value.setText(v_max)
        self.e_max_value.setText(e_max)
        self.dT_max_value.setText(dT_max)

        self.sound_level_value.setAlignment(Qt.AlignCenter)
        try:
            self.sound_level_value.setPixmap(QPixmap("SoundCurve.jpg"))
        except FileNotFoundError as e:
            print(e.strerror)

    def get_result_button(self):
        return self.result_button

    def get_result_view(self):
        return self.result_view


class SoundLevelProblem(Problem):

    def __init__(self):
        desc = "<p>Плоская звуковая волна в воздухе с частотой f при температуре t имеет уровень " \
               "звукового давления Lp(дБ).</p>" \
               "<p>Вычислияет:</p>" \
               "<p><b>p0c</b>- скорость звука с и волновое сопротивление среды</p>" \
               "<p><b>l</b>, - длину звуковой волны,</p>" \
               "<p><b>p_max</b> - амплитуду звукового давления (Па),</p>" \
               "<p><b>v_max, e_max</b> - амплитуду колебательной скорости и смещения частиц воздуха в волне,</p>" \
               "<p><b>dT_max</b> - амплитуду колебаний температуры в волне,</p>" \
               "<p>Уровень громкости в фонах <b>рассчитывается по графику</b>.</p>" \
               "<p>Порог слышимости <b>p0 = 2 * 10^-5</b> Па.</p>"
        super().__init__("Уровень звука", desc)
        self.backend = SoundLevelProblemBackend()
        self.frontend = SoundLevelProblemFrontend()
