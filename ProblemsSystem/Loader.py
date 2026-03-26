from ProblemsSystem.Groups.OtherGroup import OtherGroup
from ProblemsSystem.Groups.SoundGroup import SoundGroup
from ProblemsSystem.Groups.WaveReflectionGroup import WaveReflectionGroup
from Helpers.DefaultActions import DefaultModuleLoader
from Helpers.Tools import TaskOptions


class ModuleLoader:

    def __init__(self):
        self._modules = []

    def init_module_group_lists(self):
        self._modules.append(WaveReflectionGroup())
        self._modules.append(SoundGroup())
        self._modules.append(OtherGroup())

    def load_all_modules_groups(self, task_options: TaskOptions):
        for module_group in self._modules:
            self.load_module_group(module_group, task_options)
            DefaultModuleLoader.load_group(task_options.get_groups_module_view(), module_group.get_problem_group_view())

    def load_module_group(self, group, task_options):
        for problem in group.problems:
            DefaultModuleLoader.load_module(problem, group.get_group_view(), task_options)
