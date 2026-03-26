from PySide6.QtWidgets import QTableWidgetItem, QTableWidget, QHeaderView

from App.CustomQObjects import QResultTableWidgetItem


def create_table(columns, column_count=11, header_label="/", row_count=2, first_row_data=None, header_type=QTableWidgetItem):
    table = QTableWidget()

    table.setRowCount(row_count)
    table.setColumnCount(column_count)
    table.setHorizontalHeaderLabels((header_label,))
    if first_row_data:
        table.setItem(1, 0, QTableWidgetItem(first_row_data))
    column = 1
    for col in columns:
        table.horizontalHeader().setSectionResizeMode(column, QHeaderView.Stretch)
        table.setColumnWidth(column, 200)
        w = header_type()
        table.setHorizontalHeaderItem(column, w)
        w.setText(str(col))
        column += 1
    return table


def from_cm_to_m(cm_value):
    return cm_value / 100
