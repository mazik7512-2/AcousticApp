from abc import ABC, abstractmethod
from typing import Iterable


class _ProblemTool(ABC):

    @abstractmethod
    def __getitem__(self, item):
        pass

    @abstractmethod
    def __setitem__(self, key, value):
        pass


class ProblemResult(_ProblemTool):

    def __init__(self):
        self._result = {}

    def __getitem__(self, item):
        if len(self._result[item]) == 1:
            return self._result[item][0]
        return self._result[item]

    def __setitem__(self, key, value):
        if key in self._result.keys():
            self._result[key].append(value)
        else:
            if not isinstance(value, list):
                self._result[key] = []
                self._result[key].append(value)
            else:
                self._result[key] = value

    def __str__(self):
        return str(self._result)


class ProblemArgs(_ProblemTool):

    def __init__(self):
        self._args = []

    def __getitem__(self, item):
        return self._args[item]

    def __setitem__(self, key, value):
        self._args.insert(key, value)

    def __iter__(self):
        for arg in self._args:
            yield arg

    def append(self, arg):
        self._args.append(arg)

    def __str__(self):
        return str(self._args)


class IProblemBackend(ABC):

    @abstractmethod
    def solve(self, args: ProblemArgs) -> ProblemResult:
        pass


class IProblemFrontend(ABC):

    @abstractmethod
    def init_problem(self):
        pass

    @abstractmethod
    def draw_problem_interface(self, parent):
        pass

    @abstractmethod
    def draw_result_interface(self, parent):
        pass

    @abstractmethod
    def get_problem_args(self) -> ProblemArgs:
        pass

    @abstractmethod
    def fill_result(self, result: ProblemResult):
        pass

    @abstractmethod
    def get_result_button(self):
        pass

    @abstractmethod
    def get_result_view(self):
        pass


class Entity(ABC):

    def __init__(self, entity_name: str, entity_desc: str):
        self._entity_name = entity_name
        self._entity_desc = entity_desc

    @property
    def entity_name(self):
        return self._entity_name

    @property
    def entity_desc(self):
        return self._entity_desc


class Problem(Entity):

    def __init__(self, problem_name: str, problem_desc: str = ""):
        super().__init__(problem_name, problem_desc)
        self.__backend = None
        self.__frontend = None

    @property
    def frontend(self) -> IProblemFrontend:
        return self.__frontend

    @frontend.setter
    def frontend(self, value):
        self.__frontend = value

    @property
    def backend(self) -> IProblemBackend:
        return self.__backend

    @backend.setter
    def backend(self, value):
        self.__backend = value

    def clear_result(self):
        res_view = self.__frontend.get_result_view()
        if not res_view:
            return
        while child := res_view.takeAt(0):
            wgd = child.widget()
            if wgd:
                wgd.deleteLater()

    def solve_problem(self):
        args = self.__frontend.get_problem_args()
        res = self.__backend.solve(args)
        self.__frontend.fill_result(res)

    def result_action(self):
        self.clear_result()
        self.solve_problem()

    def set_result_action(self):
        self.__frontend.get_result_button().clicked.connect(self.result_action)


class ProblemGroup(Entity):

    def __init__(self, group_name: str, group_desc: str = ""):
        super().__init__(group_name, group_desc)
        self._group_name = group_name
        self._group_description = group_desc
        self._problems = []

    @property
    def problems(self):
        return self._problems

    def add_problem(self, problem: Problem):
        self._problems.append(problem)

    @abstractmethod
    def get_problem_group_view(self):
        pass

    @abstractmethod
    def get_group_view(self):
        pass


