import random
from abc import ABC, abstractmethod
from array import array
from typing import Iterable
import pyqtgraph as pg
from pyqtgraph import PlotWidget


class AbstractChartView(ABC):

    @staticmethod
    @abstractmethod
    def create_chart(**chart_options):
        pass

    @staticmethod
    @abstractmethod
    def get_chart_types():
        pass

    @staticmethod
    @abstractmethod
    def get_chart_types_labels():
        pass


class AbstractChartSeries(ABC):

    @abstractmethod
    def draw_to_chart(self, plot):
        pass


class ChartSeries(AbstractChartSeries):

    def __init__(self, name="", x=None, y=None, color=None):
        self.x = x
        self.y = y
        self.name = name
        if color:
            self.color = color
        else:
            self._rand_color()

    def draw_to_chart(self, plot):
        pen = pg.mkPen(color=self.color, width=3)
        marker = 'o'
        plot.plot(self.x, self.y, name=self.name, pen=pen, symbol=marker)

    def _rand_color(self):
        self.color = (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))


class ChartBarSeries(AbstractChartSeries):

    def __init__(self, name="", x=None, h=None, color=None):
        self.x = x
        self.h = h
        self.name = name
        if color:
            self.color = color
        else:
            self._rand_color()

    def draw_to_chart(self, plot: PlotWidget):
        brush = pg.mkBrush(color=self.color)
        bar = pg.BarGraphItem(x=self.x, height=self.h, width=0.1, brush=brush)
        plot.addItem(bar)

    def _rand_color(self):
        self.color = (random.randint(0, 255), random.randint(0, 255), random.randint(0, 255))


class ChartView(AbstractChartView):

    @staticmethod
    def create_chart(**chart_options):
        plot = pg.PlotWidget()
        series = ChartView._get_by_key(chart_options, 'series')
        y_max = ChartView._get_by_key(chart_options, "y_max")
        title = ChartView._get_by_key(chart_options, 'title')
        plot.setYRange(0, y_max)
        plot.setBackground('w')
        plot.setTitle(title)
        plot.addLegend()
        plot.showGrid(x=True, y=True)
        ChartView._draw_object(plot, series)
        return plot

    @staticmethod
    def _get_by_key(options, key):
        try:
            return options[key]
        except KeyError:
            return ""

    @staticmethod
    def _draw_object(plot, obj):
        if isinstance(obj, Iterable):
            for inner_obj in obj:
                ChartView._draw_object(plot, inner_obj)
        else:
            obj.draw_to_chart(plot)

    @staticmethod
    def get_chart_types():
        return ChartsTypes.get_types()

    @staticmethod
    def get_chart_types_labels():
        return ChartsTypes.get_types_labels()


class ChartTypes:
    _chart_types = []
    _chart_types_labels = ['Карта планеты']

    @staticmethod
    def get_view_type_label(chart_type):
        return ChartTypes._chart_types_labels[chart_type]

    @staticmethod
    def get_view_types_labels():
        return ChartTypes._chart_types_labels

    @staticmethod
    def get_view_type_by_label(label):
        chart_type = ChartTypes._chart_types_labels.index(label)
        return ChartTypes._chart_types[chart_type]

    @staticmethod
    def get_view_type_by_index(type_index):
        return ChartTypes._chart_types[type_index]

    @staticmethod
    def get_view_types():
        return ChartTypes._chart_types


class ChartsTypes:
    _charts_types = ["OpenStreetMap", "CartoDB Positron", "OpenTopoMap"]
    _charts_types_labels = ["Детализация улиц", "Позитрон", "Топографическая"]

    @staticmethod
    def get_type_label(map_type):
        return ChartsTypes._charts_types_labels[map_type]

    @staticmethod
    def get_types_labels():
        return ChartsTypes._charts_types_labels

    @staticmethod
    def get_type_by_label(label):
        map_type = ChartsTypes._charts_types_labels.index(label)
        return ChartsTypes._charts_types[map_type]

    @staticmethod
    def get_type_by_index(type_index):
        return ChartsTypes._charts_types[type_index]

    @staticmethod
    def get_types():
        return ChartsTypes._charts_types


class ChartOptions:

    def __init__(self, chart_type):
        self.chart_type = chart_type


class ChartData:

    def __init__(self, chart_data):
        self.chart_data = chart_data


class ProblemOptions:

    def __init__(self, groups_module_view, module_view, title_view, charts_view, module_desc_view, notification_func):
        self.groups_module_view = groups_module_view
        self.module_view = module_view
        self.title_view = title_view
        self.charts_view = charts_view
        self.module_desc_view = module_desc_view
        self.notification = notification_func


class TaskOptions:

    def __init__(self, problem_options: ProblemOptions, chart_options: ChartOptions):
        self.problem_options = problem_options
        self.chart_options = chart_options

    def get_groups_module_view(self):
        return self.problem_options.groups_module_view

    def get_module_view(self):
        return self.problem_options.module_view

    def get_charts_view(self):
        return self.problem_options.charts_view

    def get_module_desc_view(self):
        return self.problem_options.module_desc_view

    def clear_module_view(self):
        module_view = self.problem_options.module_view
        layout = module_view.takeAt(0)
        if layout:
            for i in reversed(range(layout.count())):
                item = layout.itemAt(i)
                if item:
                    item.widget().deleteLater()
            layout.deleteLater()

    def clear_module_chart(self):
        chart_view = self.get_charts_view()
        layout = chart_view.takeAt(0)
        if layout:
            for i in reversed(range(layout.count())):
                item = layout.itemAt(i)
                if item:
                    item.widget().deleteLater()
            layout.deleteLater()

    def clear_all_module_data(self):
        self.clear_module_view()
        self.clear_module_chart()

    def notify(self, text=""):
        self.problem_options.notification(text)

    def get_module_title_view(self):
        return self.problem_options.title_view




