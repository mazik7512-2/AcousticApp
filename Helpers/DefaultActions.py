from functools import partial

from PySide6.QtWidgets import QPushButton


class DefaultModuleLoader:

    @staticmethod
    def load_module(module, group_view, task_options):
        show_module_button = QPushButton(module.entity_name)
        show_module_button.setObjectName(module.entity_name)
        # через лямбды не работает, потому что лямбда берет по ссылке,
        # а взять по значению с dummy-параметром у меня не получилось
        show_module_button.clicked.connect(partial(DefaultModuleLoader._default_load_action, module, task_options))
        group_view.addWidget(show_module_button)

    @staticmethod
    def _default_load_action(module, task_options):
        task_options.clear_all_module_data()
        module.frontend.init_problem()
        module.frontend.draw_problem_interface(task_options.get_module_view())
        module.frontend.draw_result_interface(task_options.get_charts_view())
        module.set_result_action()
        task_options.get_module_desc_view().setText(module.entity_desc)
        task_options.get_module_title_view().setText(module.entity_name)
        task_options.notify()

    @staticmethod
    def show_module(module, task_options):
        module_view = task_options.get_module_view()
        module_title = task_options.get_module_title_view()
        task_options.get_module_desc_view().setText(module.description)
        module_view.addLayout(module.get_module_view())
        module_title.setText(module.entity_name)
        task_options.notify()

    @staticmethod
    def load_group(group_view, module_group):
        group_view.addWidget(module_group)
