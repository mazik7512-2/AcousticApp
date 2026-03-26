from PySide6.QtWidgets import QGroupBox, QVBoxLayout

from ProblemsSystem.Problems.NaturalFrequencySpectrumProblem import NaturalFrequencySpectrumProblem
from ProblemsSystem.Problems.SoundLevelProblem import SoundLevelProblem
from ProblemsSystem.Problems.SoundPressureProblem import SoundPressureProblem
from ProblemsSystem.AbstractStructures import ProblemGroup


class SoundGroup(ProblemGroup):

    def __init__(self):
        super().__init__("Звуки")
        self._group_view = QGroupBox()
        self._group_view.setTitle(self._group_name)
        self._layout = QVBoxLayout(self._group_view)

        self.add_problem(SoundPressureProblem())
        self.add_problem(NaturalFrequencySpectrumProblem())
        self.add_problem(SoundLevelProblem())

    def get_problem_group_view(self):
        return self._group_view

    def get_group_view(self):
        return self._layout
