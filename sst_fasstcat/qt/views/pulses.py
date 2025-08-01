from qtpy.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QGroupBox,
    QLabel,
    QPushButton,
    QLineEdit,
    QComboBox,
    QFrame,
    QSpacerItem,
    QSizePolicy,
)
from qtpy.QtCore import Qt, Property, Signal, Slot
from qtpy.QtGui import QFont, QPalette

from nbs_gui.views.views import AutoControl, AutoMonitor
from nbs_gui.views.motor_tuple import MotorTupleControl


class PulseMonitor(QGroupBox):
    """
    Widget for monitoring pulse control.
    """

    def __init__(self, model, parent_model=None, parent=None, **kwargs):
        super().__init__("Pulse Monitor", parent)
        self.model = model
        self.parent_model = parent_model

        layout = QVBoxLayout()

        # Add monitors for each component
        layout.addWidget(AutoMonitor(model.line_select, parent_model=parent_model))
        layout.addWidget(AutoMonitor(model.line_mode, parent_model=parent_model))
        layout.addWidget(AutoMonitor(model.count, parent_model=parent_model))
        layout.addWidget(AutoMonitor(model.time, parent_model=parent_model))
        layout.addWidget(AutoMonitor(model.status, parent_model=parent_model))

        self.setLayout(layout)


class PulseControl(QGroupBox):
    """
    Widget for controlling pulse operations.
    """

    def __init__(self, model, parent_model=None, parent=None, **kwargs):
        super().__init__("Pulse Control", parent)
        self.model = model
        self.parent_model = parent_model

        layout = QVBoxLayout()

        # Add controls for each component
        layout.addWidget(AutoControl(model.line_select, parent_model=parent_model))
        layout.addWidget(AutoControl(model.line_mode, parent_model=parent_model))
        layout.addWidget(AutoControl(model.count, parent_model=parent_model))
        layout.addWidget(AutoControl(model.time, parent_model=parent_model))

        # Add start pulses button
        self.start_pulses_button = QPushButton("Start Pulses")
        self.start_pulses_button.clicked.connect(self.start_pulses)
        layout.addWidget(self.start_pulses_button)

        self.setLayout(layout)

    @Slot()
    def start_pulses(self):
        """Start pulse sequence."""
        # Trigger the pulse sequence by setting trigger to 1
        self.model.obj.trigger.put(1)

