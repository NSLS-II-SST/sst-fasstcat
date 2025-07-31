
from qtpy.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QGroupBox,
    QPushButton,
)
from qtpy.QtCore import Slot

from nbs_gui.views.views import AutoControl, AutoMonitor


class EurothermMonitor(QGroupBox):
    """
    Widget for monitoring Eurotherm temperature control.
    """

    def __init__(self, model, parent_model=None, parent=None, **kwargs):
        super().__init__("Temperature Monitor", parent)
        self.model = model
        self.parent_model = parent_model

        layout = QVBoxLayout()

        # Add monitors for each component
        layout.addWidget(AutoMonitor(model.setpoint, parent_model=parent_model))
        layout.addWidget(AutoMonitor(model.rate, parent_model=parent_model))
        layout.addWidget(AutoMonitor(model.readback, parent_model=parent_model))

        self.setLayout(layout)


class EurothermControl(QGroupBox):
    """
    Widget for controlling Eurotherm temperature.
    """

    def __init__(self, model, parent_model=None, parent=None, **kwargs):
        super().__init__("Temperature Control", parent)
        self.model = model
        self.parent_model = parent_model

        layout = QVBoxLayout()

        # Add controls for each component
        layout.addWidget(AutoControl(model.setpoint, parent_model=parent_model))
        layout.addWidget(AutoMonitor(model.readback, parent_model=parent_model))
        layout.addWidget(AutoControl(model.rate, parent_model=parent_model))

        # Add start ramp button
        self.start_ramp_button = QPushButton("Start Temperature Ramp")
        self.start_ramp_button.clicked.connect(self.start_ramp)
        layout.addWidget(self.start_ramp_button)

        self.setLayout(layout)

    @Slot()
    def start_ramp(self):
        """Start temperature ramp."""
        self.parent_model.start_temperature_ramp()