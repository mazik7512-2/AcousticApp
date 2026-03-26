from PySide6.QtWidgets import QGroupBox, QVBoxLayout

from ProblemsSystem.Problems.CurveSoundAbsorberProblem import CurveSoundProblem
from ProblemsSystem.Problems.ReverberationTimeProblem import ReverberationTimeProblem
from ProblemsSystem.Problems.WavePassingProblem import WavePassingProblem
from ProblemsSystem.Problems.WaveReflectionProblem import WaveReflectionProblem
from ProblemsSystem.AbstractStructures import ProblemGroup


class WaveReflectionGroup(ProblemGroup):

    def __init__(self):
        super().__init__("Отражения волн")
        self._group_view = QGroupBox()
        self._group_view.setTitle(self._group_name)
        self._layout = QVBoxLayout(self._group_view)

        self.add_problem(WaveReflectionProblem())
        self.add_problem(WavePassingProblem())
        self.add_problem(CurveSoundProblem())

    def get_problem_group_view(self):
        return self._group_view

    def get_group_view(self):
        return self._layout
