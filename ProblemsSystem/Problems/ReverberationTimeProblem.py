import math

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QGridLayout, QGroupBox, QPushButton, QVBoxLayout, QTableWidgetItem, QHBoxLayout

from App.CustomQObjects import QResultLabel, QFloatEdit, QIntEdit, QResultTableWidgetItem
from ProblemsSystem.AbstractStructures import IProblemBackend, IProblemFrontend, Problem
from ProblemsSystem.AbstractStructures import ProblemArgs, ProblemResult
from ProblemsSystem.LibFunctions import create_table


class ReverberationTimeProblemBackend(IProblemBackend):

    def __init__(self):
        self.freq = [125, 500, 2000]
        self.wall_h = 2
        self.windows_count = 3
        self.window_size_x = 1.5
        self.window_size_y = 2
        self.window_height_above_floor = 0.5
        self.alphas_125 = [0.02, 0.02, 0.01, 0.10, 0.35, 0.08]
        self.alphas_500 = [0.06, 0.06, 0.02, 0.10, 0.18, 0.04]
        self.alphas_2000 = [0.05, 0.05, 0.03, 0.06, 0.07, 0.04]
        self.A_filled_chairs = [0.20, 0.30, 0.35]
        self.A_free_chairs = [0.02, 0.03, 0.04]
        self.chairs_count = 33
        self.chairs_filled = 23
        self.free_chairs = self.chairs_count - self.chairs_filled
        self.specific_area = 1.5

    def _calc_squares_and_volumes(self, _l, _b, _h):
        V = _l * _b * _h
        # S потолка
        S1 = _l * _b
        # S Стены (с высоты 2 м) – сухая штукатурка
        S2 = 2 * (_h - self.wall_h) * (_l + _b) - \
            self.windows_count * (self.window_size_x * self.window_height_above_floor)
        # S Стены (до высоты 2 м) – оштукатуренные и покрашенные масляной краской
        S3 = 4 * (_l + _b) - self.windows_count * (self.window_size_x * self.window_size_x)
        # S Пол – паркет по деревянному основанию
        S4 = _l * _b
        # S Остекление (окна
        S5 = self.windows_count * (self.window_size_x * self.window_size_y)
        # S общая
        S = 2 * (_l * _b + _l * _h + _b * _h)
        # Добавочное звукопоголщение
        S6 = S
        return S1, S2, S3, S4, S5, S6, S, V

    def _calc_alpha_s(self, squares):
        alpha_s_125 = self._calc_alpha_s_inner(self.alphas_125, squares)
        alpha_s_500 = self._calc_alpha_s_inner(self.alphas_500, squares)
        alpha_s_2000 = self._calc_alpha_s_inner(self.alphas_2000, squares)
        return alpha_s_125, alpha_s_500, alpha_s_2000

    def _calc_alpha_s_inner(self, alpha, squares):
        res = []
        count = min(len(alpha), len(squares))
        for i in range(count):
            res.append(alpha[i] * squares[i])
        return res

    def _calc_A_no_chairs(self, alpha_s):
        A = 0
        for alpha in alpha_s:
            A += alpha
        return A

    def _calc_average_alpha_s(self, A, S):
        return A / S

    def _calc_reverberation_time(self, V, S, alpha_average):
        if alpha_average > 0.2:
            res = -1 * ((0.163 * V) / (S * math.log(1 - alpha_average)))
        else:
            res = (0.163 * V) / (alpha_average * S)
        return res

    def _calc_An_chairs(self):
        An_filled = [i * self.chairs_filled for i in self.A_filled_chairs]
        An_free = [i * self.free_chairs for i in self.A_free_chairs]
        return An_filled, An_free

    def _calc_A_chairs(self, A_no_chairs, An_filled, An_free):
        return A_no_chairs + An_filled + An_free

    def _calc_A_opt(self, V, T_opt):
        return (0.163 * V) / T_opt

    def _calc_delta_A(self, A_opt, A_chairs_125, A_chairs_500, A_chairs_2000):
        delta_A_125 = A_opt - A_chairs_125
        delta_A_500 = A_opt - A_chairs_500
        delta_A_2000 = A_opt - A_chairs_2000
        return delta_A_125, delta_A_500, delta_A_2000

    def solve(self, args: ProblemArgs) -> ProblemResult:
        res = ProblemResult()
        _l = args[0]
        _b = args[1]
        _h = args[2]
        self.windows_count = args[3]
        filled_chairs_percentage = args[4]
        T_opt = args[5]

        S1, S2, S3, S4, S5, S6, S, V = self._calc_squares_and_volumes(_l, _b, _h)

        self.chairs_count = S4 / self.specific_area
        self.chairs_filled = self.chairs_count * filled_chairs_percentage / 100
        self.free_chairs = self.chairs_count - self.chairs_filled

        squares = [S1, S2, S3, S4, S5, S6]
        alpha_s_125, alpha_s_500, alpha_s_2000 = self._calc_alpha_s(squares)

        A_125 = self._calc_A_no_chairs(alpha_s_125)
        A_500 = self._calc_A_no_chairs(alpha_s_500)
        A_2000 = self._calc_A_no_chairs(alpha_s_2000)

        alpha_average_125 = self._calc_average_alpha_s(A_125, S)
        alpha_average_500 = self._calc_average_alpha_s(A_500, S)
        alpha_average_2000 = self._calc_average_alpha_s(A_2000, S)

        T_125 = self._calc_reverberation_time(V, S, alpha_average_125)
        T_500 = self._calc_reverberation_time(V, S, alpha_average_500)
        T_2000 = self._calc_reverberation_time(V, S, alpha_average_2000)

        # chairs calcs

        An_filled, An_free = self._calc_An_chairs()
        A_chairs_125 = self._calc_A_chairs(A_125, An_filled[0], An_free[0])
        A_chairs_500 = self._calc_A_chairs(A_500, An_filled[1], An_free[1])
        A_chairs_2000 = self._calc_A_chairs(A_2000, An_filled[2], An_free[2])

        alpha_average_chairs_125 = self._calc_average_alpha_s(A_chairs_125, S)
        alpha_average_chairs_500 = self._calc_average_alpha_s(A_chairs_500, S)
        alpha_average_chairs_2000 = self._calc_average_alpha_s(A_chairs_2000, S)

        T_chairs_125 = self._calc_reverberation_time(V, S, alpha_average_chairs_125)
        T_chairs_500 = self._calc_reverberation_time(V, S, alpha_average_chairs_500)
        T_chairs_2000 = self._calc_reverberation_time(V, S, alpha_average_chairs_2000)

        A_opt = self._calc_A_opt(V, T_opt)

        delta_A_125, delta_A_500, delta_A_2000 = self._calc_delta_A(A_opt, A_chairs_125, A_chairs_500, A_chairs_2000)

        res['squares'] = squares
        res['freq'] = self.freq
        res['alpha_125'] = self.alphas_125
        res['alpha_500'] = self.alphas_500
        res['alpha_2000'] = self.alphas_2000

        res['alpha_s_125'] = alpha_s_125
        res['alpha_s_500'] = alpha_s_500
        res['alpha_s_2000'] = alpha_s_2000

        res['chairs_filled'] = self.chairs_filled
        res['chairs_free'] = self.chairs_count - self.chairs_filled

        res['A_125'] = A_125
        res['A_500'] = A_500
        res['A_2000'] = A_2000

        res['T_125'] = T_125
        res['T_500'] = T_500
        res['T_2000'] = T_2000

        res['A_chairs_125'] = A_chairs_125
        res['A_chairs_500'] = A_chairs_500
        res['A_chairs_2000'] = A_chairs_2000

        res['T_chairs_125'] = T_chairs_125
        res['T_chairs_500'] = T_chairs_500
        res['T_chairs_2000'] = T_chairs_2000

        res['An_filled'] = An_filled
        res['An_free'] = An_free
        res['A_filled'] = self.A_filled_chairs
        res['A_free'] = self.A_free_chairs

        res['A_opt'] = A_opt

        res['delta_A_125'] = delta_A_125
        res['delta_A_500'] = delta_A_500
        res['delta_A_2000'] = delta_A_2000

        return res


class ReverberationTimeProblemFrontend(IProblemFrontend):

    def __init__(self):
        self.view = None
        self.result_view = None
        self.result_button = None

    def init_problem(self):
        self._init_problem_interface()
        self._init_result_interface()

    def _init_problem_interface(self):
        self.view = QGridLayout()

        square_box = QGroupBox()

        self.l_label = QLabel("Длина (l), м:")
        self.l_value = QFloatEdit("10")

        self.b_label = QLabel("Ширина (b), м:")
        self.b_value = QFloatEdit("5")

        self.h_label = QLabel("Высота (h), м:")
        self.h_value = QFloatEdit("3.5")

        square_layout = QGridLayout()
        square_layout.addWidget(self.l_label)
        square_layout.addWidget(self.l_value)
        square_layout.addWidget(self.b_label)
        square_layout.addWidget(self.b_value)
        square_layout.addWidget(self.h_label)
        square_layout.addWidget(self.h_value)
        square_box.setLayout(square_layout)

        self.view.addWidget(square_box)

        self.windows_label = QLabel("Количество окон:")
        self.windows_value = QIntEdit("3")

        self.filled_chairs_label = QLabel("Процент заполнености аудитории (%):")
        self.filled_chairs_value = QIntEdit("70")

        self.T_opt_label = QLabel("Оптимальное значение времени ревербации (с):")
        self.T_opt_value = QFloatEdit("0.5")

        settings_box = QGroupBox()
        settings_layout = QGridLayout()
        settings_layout.addWidget(self.windows_label)
        settings_layout.addWidget(self.windows_value)
        settings_layout.addWidget(self.filled_chairs_label)
        settings_layout.addWidget(self.filled_chairs_value)
        settings_layout.addWidget(self.T_opt_label)
        settings_layout.addWidget(self.T_opt_value)
        settings_box.setLayout(settings_layout)

        self.view.addWidget(settings_box)

        self.result_button = QPushButton("Рассчитать")

        self.view.addWidget(self.result_button)

    def _init_result_interface(self):
        self.result_view = QGridLayout()

    def draw_problem_interface(self, parent):
        parent.addLayout(self.view, 0, 0)
        self._draw_res_interface()

    def draw_result_interface(self, parent):
        parent.addLayout(self.result_view)

    def get_problem_args(self) -> ProblemArgs:
        args = ProblemArgs()
        args[0] = float(self.l_value.text())
        args[1] = float(self.b_value.text())
        args[2] = float(self.h_value.text())
        args[3] = int(self.windows_value.text())
        args[4] = int(self.filled_chairs_value.text())
        args[5] = float(self.T_opt_value.text())
        return args

    def _draw_res_1_table_interface(self, freq, S, alpha_125, alpha_500, alpha_2000,
                                    alpha_s_125, alpha_s_500, alpha_s_2000):
        group = QGroupBox()
        group_layout = QVBoxLayout()
        group.setLayout(group_layout)
        label = QLabel("Определение эквивалентной площади звукопоглощения поверхностей помещения")
        col_count = 9
        row_count = 10
        headers = ["Поверхности, материалы", "Площадь, м2", "a и aS, м2 на частотах, Гц"]
        headers_1 = [str(i) for i in freq]
        headers_2 = ["a", "aS", "a", "aS", "a", "aS"]
        table = create_table([], col_count, "Поверхности, материалы", row_count)
        table.verticalHeader().setVisible(False)
        table.horizontalHeader().setVisible(False)
        for i in range(0, len(headers)):
            table.horizontalHeader().setMinimumSectionSize(200)
            last = QTableWidgetItem(headers[i])
            last.setTextAlignment(Qt.AlignHCenter)
            table.setItem(0, i, last)
        table.setSpan(0, 0, 3, 1)
        table.setSpan(0, 1, 3, 1)
        table.setSpan(0, len(headers) - 1, 1, len(headers_2))

        row = 2
        for i in range(2, len(headers_1) + 2):
            last = QTableWidgetItem(headers_1[i - 2])
            last.setTextAlignment(Qt.AlignHCenter)
            table.setSpan(1, row, 1, 2)
            table.setItem(1, row, last)
            row += 2

        for i in range(2, len(headers_2) + 2):
            table.setItem(2, i, QTableWidgetItem(headers_2[i - 2]))

        first_col = ["Потолок - сухая штукатурка", "Стены (выше 2м) - сухая штукатурка",
                     "Стены (ниже 2м) - оштукатуренные/масляная краска", "Пол - паркет",
                     "Остекление (окна)", "Добавочное звукопоглощение"]

        self._fill_col(table, first_col, 0)
        self._fill_col(table, S, 1)

        self._fill_col(table, alpha_125, 2)
        self._fill_col(table, alpha_s_125, 3)

        self._fill_col(table, alpha_500, 4)
        self._fill_col(table, alpha_s_500, 5)

        self._fill_col(table, alpha_2000, 6)
        self._fill_col(table, alpha_s_2000, 7)

        group_layout.addWidget(label)
        group_layout.addWidget(table)

        self.result_view.addWidget(group)

    def _fill_col(self, table, col_data, col_n):
        row_n = 3
        for col in col_data:
            item = QResultTableWidgetItem()
            table.setItem(row_n, col_n, item)
            item.setText(str(col))
            row_n += 1

    def _draw_res_2_table_interface(self, freq, chairs_filled, chairs_free, A_chairs_filled,
                                    A_chairs_free, An_chairs_filled, An_chairs_free):
        group = QGroupBox()
        group_layout = QVBoxLayout()
        group.setLayout(group_layout)
        label = QLabel("Время реверберации аудитории")
        col_count = 8
        row_count = 5
        headers = ["Слушатели, стулья", "Количество, n", "Значения А, м2 и Аn, м2"]
        headers_1 = [str(i) for i in freq]
        headers_2 = ["A", "An", "A", "An", "A", "An"]
        table = create_table([], col_count, "Поверхности, материалы", row_count)
        table.verticalHeader().setVisible(False)
        table.horizontalHeader().setVisible(False)
        for i in range(0, len(headers)):
            table.horizontalHeader().setMinimumSectionSize(200)
            last = QTableWidgetItem(headers[i])
            last.setTextAlignment(Qt.AlignHCenter)
            table.setItem(0, i, last)
        table.setSpan(0, 0, 3, 1)
        table.setSpan(0, 1, 3, 1)
        table.setSpan(0, len(headers) - 1, 1, len(headers_2))

        row = 2
        for i in range(2, len(headers_1) + 2):
            last = QTableWidgetItem(headers_1[i - 2])
            last.setTextAlignment(Qt.AlignHCenter)
            table.setSpan(1, row, 1, 2)
            table.setItem(1, row, last)
            row += 2

        for i in range(2, len(headers_2) + 2):
            table.setItem(2, i, QTableWidgetItem(headers_2[i - 2]))

        first_col = ["Сидящие слушатели (70%)", "Свободные стулья (деревянные)"]

        self._fill_col(table, first_col, 0)
        self._fill_col(table, [chairs_filled, chairs_free], 1)

        self._fill_col(table, [A_chairs_filled[0], A_chairs_free[0]], 2)
        self._fill_col(table, [An_chairs_filled[0], An_chairs_free[0]], 3)

        self._fill_col(table, [A_chairs_filled[1], A_chairs_free[1]], 4)
        self._fill_col(table, [An_chairs_filled[1], An_chairs_free[1]], 5)

        self._fill_col(table, [A_chairs_filled[2], A_chairs_free[2]], 6)
        self._fill_col(table, [An_chairs_filled[2], An_chairs_free[2]], 7)

        group_layout.addWidget(label)
        group_layout.addWidget(table)

        self.result_view.addWidget(group)

    def _draw_res_interface(self):
        empty_box = QGroupBox()
        empty_layout = QVBoxLayout()
        self.reverberation_empty_label = QLabel("Пустое помещение")
        empty_layout.addWidget(self.reverberation_empty_label)

        self.reverberation_square_empty_label = QLabel("Эквивалентные площади звукопоглощения для частот (125, 500, 2000):")
        self.reverberation_square_empty_125 = QResultLabel()
        self.reverberation_square_empty_500 = QResultLabel()
        self.reverberation_square_empty_2000 = QResultLabel()
        empty_layout.addWidget(self.reverberation_square_empty_label)
        empty_layout.addWidget(self.reverberation_square_empty_125)
        empty_layout.addWidget(self.reverberation_square_empty_500)
        empty_layout.addWidget(self.reverberation_square_empty_2000)

        self.reverberation_time_empty_label = QLabel("Время реверберации для частот (125, 500, 2000):")
        self.reverberation_time_empty_125 = QResultLabel()
        self.reverberation_time_empty_500 = QResultLabel()
        self.reverberation_time_empty_2000 = QResultLabel()
        empty_layout.addWidget(self.reverberation_time_empty_label)
        empty_layout.addWidget(self.reverberation_time_empty_125)
        empty_layout.addWidget(self.reverberation_time_empty_500)
        empty_layout.addWidget(self.reverberation_time_empty_2000)
        empty_box.setLayout(empty_layout)
        self.result_view.addWidget(empty_box)

        chairs_box = QGroupBox()
        chairs_layout = QVBoxLayout()
        self.reverberation_label = QLabel("Аудитория со слушателями")
        chairs_layout.addWidget(self.reverberation_label)

        self.reverberation_square_label = QLabel("Эквивалентные площади звукопоглощения для частот (125, 500, 2000):")
        self.reverberation_square_125 = QResultLabel()
        self.reverberation_square_500 = QResultLabel()
        self.reverberation_square_2000 = QResultLabel()
        chairs_layout.addWidget(self.reverberation_square_label)
        chairs_layout.addWidget(self.reverberation_square_125)
        chairs_layout.addWidget(self.reverberation_square_500)
        chairs_layout.addWidget(self.reverberation_square_2000)

        self.reverberation_time_label = QLabel("Время реверберации для частот (125, 500, 2000):")
        self.reverberation_time_125 = QResultLabel()
        self.reverberation_time_500 = QResultLabel()
        self.reverberation_time_2000 = QResultLabel()
        chairs_layout.addWidget(self.reverberation_time_label)
        chairs_layout.addWidget(self.reverberation_time_125)
        chairs_layout.addWidget(self.reverberation_time_500)
        chairs_layout.addWidget(self.reverberation_time_2000)
        chairs_box.setLayout(chairs_layout)

        fin_group = QGroupBox()
        fin_layout = QVBoxLayout()
        fin_group.setLayout(fin_layout)

        self.a_opt_label = QLabel("Оптимальная площадь (м2):")
        self.a_opt = QResultLabel()

        self.delta_a_label = QLabel("Для достижения нужного времени реверберации эквивалентную площадь "
                                    "звукопоглощения необходимо увеличить на delta A (125, 500, 2000)")
        self.delta_a_125 = QResultLabel()
        self.delta_a_500 = QResultLabel()
        self.delta_a_2000 = QResultLabel()

        self.result_view.addWidget(chairs_box)

        fin_layout.addWidget(self.a_opt_label)
        fin_layout.addWidget(self.a_opt)

        fin_layout.addWidget(self.delta_a_label)
        fin_layout.addWidget(self.delta_a_125)
        fin_layout.addWidget(self.delta_a_500)
        fin_layout.addWidget(self.delta_a_2000)

        self.result_view.addWidget(fin_group)

    def fill_result(self, result: ProblemResult):

        S = result['squares']
        freq = result['freq']
        alpha_125 = result['alpha_125']
        alpha_500 = result['alpha_500']
        alpha_2000 = result['alpha_2000']
        alpha_s_125 = result['alpha_s_125']
        alpha_s_500 = result['alpha_s_500']
        alpha_s_2000 = result['alpha_s_2000']
        chairs_filled = result['chairs_filled']
        chairs_free = result['chairs_free']
        A_chairs_filled = result['A_filled']
        A_chairs_free = result['A_free']
        An_chairs_filled = result['An_filled']
        An_chairs_free = result['An_free']
        delta_A_125 = result['delta_A_125']
        delta_A_500 = result['delta_A_500']
        delta_A_2000 = result['delta_A_2000']

        self._draw_res_1_table_interface(freq, S, alpha_125, alpha_500, alpha_2000,
                                         alpha_s_125, alpha_s_500, alpha_s_2000)
        self._draw_res_2_table_interface(freq, chairs_filled, chairs_free,
                                         A_chairs_filled, A_chairs_free,
                                         An_chairs_filled, An_chairs_free)
        self._draw_res_interface()

        a_opt = str(result['A_opt'])

        A_125 = str(result['A_125'])
        A_500 = str(result['A_500'])
        A_2000 = str(result['A_2000'])

        T_125 = str(result['T_125'])
        T_500 = str(result['T_500'])
        T_2000 = str(result['T_2000'])

        A_chairs_125 = str(result['A_chairs_125'])
        A_chairs_500 = str(result['A_chairs_500'])
        A_chairs_2000 = str(result['A_chairs_2000'])

        T_chairs_125 = str(result['T_chairs_125'])
        T_chairs_500 = str(result['T_chairs_500'])
        T_chairs_2000 = str(result['T_chairs_2000'])

        self.reverberation_square_empty_125.setText(A_125)
        self.reverberation_square_empty_500.setText(A_500)
        self.reverberation_square_empty_2000.setText(A_2000)

        self.reverberation_time_empty_125.setText(T_125)
        self.reverberation_time_empty_500.setText(T_500)
        self.reverberation_time_empty_2000.setText(T_2000)

        self.reverberation_square_125.setText(A_chairs_125)
        self.reverberation_square_500.setText(A_chairs_500)
        self.reverberation_square_2000.setText(A_chairs_2000)

        self.reverberation_time_125.setText(T_chairs_125)
        self.reverberation_time_500.setText(T_chairs_500)
        self.reverberation_time_2000.setText(T_chairs_2000)

        self.a_opt.setText(a_opt)

        self.delta_a_125.setText(str(delta_A_125))
        self.delta_a_500.setText(str(delta_A_500))
        self.delta_a_2000.setText(str(delta_A_2000))

    def get_result_button(self):
        return self.result_button

    def get_result_view(self):
        return self.result_view


class ReverberationTimeProblem(Problem):

    def __init__(self):
        desc = "<p>Определяет время реверберации для пустой аудитории размерами (ℓ, b, h) на частотах <b>125, 500 и 2000</b> Гц.</p>" \
               "<p>Пол аудитории – паркет по деревянному основанию.Потолок и верхняя часть стен (с высоты <b>2</b> м)" \
               "– сухая штукатурка.</p><p>Стены (до высоты <b>2</b> м) – оштукатурены и покрашены масляной краской.</p>" \
               "<p>Размеры окон <b>1,5</b> м x <b>2</b> м. Высота подоконника над полом <b>0,5</b> м.</p>" \
               "<p>Также вычисляет время реверберации, если аудитория заполнена слушателями на жестких стульях.</p>" \
               "" \
               "<p>Удельная площадь <b>1,5</b> м2/чел</p>"

        super().__init__("Время реверберации для помещения", desc)
        self.frontend = ReverberationTimeProblemFrontend()
        self.backend = ReverberationTimeProblemBackend()
