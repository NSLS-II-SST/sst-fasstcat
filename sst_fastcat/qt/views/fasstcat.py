"""
Qt view for FASSTCAT gas control and temperature management.
"""

from qtpy.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
)

from nbs_gui.views.views import AutoControl, AutoMonitor


class FasstcatMonitor(QWidget):
    """
    Widget for monitoring FASSTCAT components.
    """

    def __init__(self, model, parent_model=None, parent=None, **kwargs):
        super().__init__(parent)
        self.model = model
        self.parent_model = parent_model
        self.setup_ui()

    def setup_ui(self):
        """Set up the user interface."""
        layout = QHBoxLayout()

        # Left column - Temperature and Pulse monitors
        left_column = QVBoxLayout()

        # Temperature monitor
        left_column.addWidget(AutoMonitor(self.model.eurotherm, parent_model=self.model))

        # Pulse monitor
        left_column.addWidget(AutoMonitor(self.model.pulse, parent_model=self.model))

        layout.addLayout(left_column)

        # Right column - Gas flow monitor
        right_column = QVBoxLayout()
        right_column.addWidget(AutoMonitor(self.model.gas_flows, parent_model=self.model))

        layout.addLayout(right_column)

        self.setLayout(layout)


class FasstcatController(QWidget):
    """
    Widget for controlling FASSTCAT components.
    """

    def __init__(self, model, parent_model=None, parent=None, **kwargs):
        super().__init__(parent)
        self.model = model
        self.parent_model = parent_model
        self.setup_ui()

    def setup_ui(self):
        """Set up the user interface."""
        layout = QHBoxLayout()

        # Left column - Temperature and Pulse controls
        left_column = QVBoxLayout()

        # Temperature control
        left_column.addWidget(AutoControl(self.model.eurotherm, parent_model=self.model))

        # Pulse control
        left_column.addWidget(AutoControl(self.model.pulse, parent_model=self.model))

        layout.addLayout(left_column)

        # Right column - Custom gas flow control
        right_column = QVBoxLayout()
        right_column.addWidget(AutoControl(self.model.gas_flows, parent_model=self.model))

        layout.addLayout(right_column)

        self.setLayout(layout)
