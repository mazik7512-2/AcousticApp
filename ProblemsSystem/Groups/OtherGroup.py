from PySide6.QtWidgets import QGroupBox, QVBoxLayout

from ProblemsSystem.Problems.ReverberationTimeProblem import ReverberationTimeProblem
from ProblemsSystem.AbstractStructures import ProblemGroup


class OtherGroup(ProblemGroup):

    def __init__(self):
        super().__init__("Остальное")
        self._group_view = QGroupBox()
        self._group_view.setTitle(self._group_name)
        self._layout = QVBoxLayout(self._group_view)

        self.add_problem(ReverberationTimeProblem())

    def get_problem_group_view(self):
        return self._group_view

    def get_group_view(self):
        return self._layout
