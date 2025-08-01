"""
Qt model for FASSTCAT gas control and temperature management.
"""

# Import motor models from nbs-gui
from nbs_gui.models.base import PVModel, EnumModel, PVModelRO, BaseModel

from .gasflow import GasFlowsTupleModel

# Import view widgets
from ..views.fasstcat import FasstcatController, FasstcatMonitor
from ..views.eurotherm import EurothermControl, EurothermMonitor
from ..views.pulses import PulseControl, PulseMonitor


class EurothermModel(BaseModel):
    """
    Model for Eurotherm temperature control.
    """

    default_controller = EurothermControl
    default_monitor = EurothermMonitor

    def __init__(self, name, obj, group, long_name, **kwargs):
        super().__init__(name, obj, group, long_name, **kwargs)
        self.obj = obj
        # Create sub-models for each temperature component
        self.setpoint = PVModel(
            name=f"{name}_setpoint",
            obj=obj.setpoint,
            group=group,
            long_name=f"{name} Temperature Setpoint",
        )

        self.rate = PVModel(
            name=f"{name}_rate",
            obj=obj.rate,
            group=group,
            long_name=f"{name} Temperature Rate",
        )

        self.readback = PVModelRO(
            name=f"{name}_readback",
            obj=obj.readback,
            group=group,
            long_name=f"{name} Temperature Readback",
        )


class PulseModel(BaseModel):
    """
    Model for pulse control.
    """

    default_controller = PulseControl
    default_monitor = PulseMonitor

    def __init__(self, name, obj, group, long_name, **kwargs):
        super().__init__(name, obj, group, long_name, **kwargs)
        self.obj = obj
        # Create sub-models for each pulse component
        self.line_select = EnumModel(
            name=f"{name}_line_select",
            obj=obj.line_select,
            group=group,
            long_name=f"{name} Line Select",
        )
        self.line_mode = EnumModel(
            name=f"{name}_line_mode",
            obj=obj.line_mode,
            group=group,
            long_name=f"{name} Line Mode",
        )

        self.count = PVModel(
            name=f"{name}_count",
            obj=obj.count,
            group=group,
            long_name=f"{name} Pulse Count",
        )

        self.time = PVModel(
            name=f"{name}_time",
            obj=obj.time,
            group=group,
            long_name=f"{name} Pulse Time",
        )

        self.status = EnumModel(
            name=f"{name}_status",
            obj=obj.status,
            group=group,
            long_name=f"{name} Pulse Status",
        )


class FasstcatModel:
    """
    Qt model for FASSTCAT gas control and temperature management.

    This model follows the modular pattern used in SST1EnergyModel,
    with separate models for each major component.
    """

    default_controller = FasstcatController
    default_monitor = FasstcatMonitor

    def __init__(self, name, obj, group, long_name, **kwargs):
        print("Initializing FasstcatModel")
        self.name = name
        self.obj = obj
        self.group = group
        self.label = long_name

        # Create component models
        self.eurotherm = EurothermModel(
            name=f"{name}_eurotherm",
            obj=obj.eurotherm,
            group=group,
            long_name=f"{name} Eurotherm",
        )

        self.pulse = PulseModel(
            name=f"{name}_pulse", obj=obj.pulse, group=group, long_name=f"{name} Pulse"
        )

        # Create gas flows tuple model
        self.gas_flows = GasFlowsTupleModel(
            name=f"{name}_gas_flows",
            obj=obj,
            group=group,
            long_name=f"{name} Gas Flows",
        )

        # Store gas names for reference
        self.gas_names = obj.get_enabled_gas_names()

        # Set additional attributes
        for key, value in kwargs.items():
            setattr(self, key, value)

        print("Done Initializing FasstcatModel")

    def start_temperature_ramp(self):
        """Start temperature ramp with current setpoint and rate."""
        setpoint = self.eurotherm.setpoint.value
        rate = self.eurotherm.rate.value
        self.obj.set_temperature_ramp(setpoint, rate)

    def apply_flows(self):
        """Apply all gas flow setpoints."""
        self.obj.apply_flows()

    def get_gas_model(self, gas_name):
        """Get gas flow model by name."""
        return self.gas_flows.get_gas_model(gas_name)

    def get_all_gas_models(self):
        """Get all gas flow models."""
        return self.gas_flows.get_all_gas_models()

    def get_line_a_models(self):
        """Get gas flow models for line A."""
        return self.gas_flows.get_line_a_models()

    def get_line_b_models(self):
        """Get gas flow models for line B."""
        return self.gas_flows.get_line_b_models()

    def stop_line_a_flows(self):
        """Stop all gas flows on line A."""
        self.obj.stop_line_a_flows()

    def stop_line_b_flows(self):
        """Stop all gas flows on line B."""
        self.obj.stop_line_b_flows()

    def stop_all_flows(self):
        """Stop all gas flows on all lines."""
        self.obj.stop_all_flows()

    def get_input_line_models(self):
        """Get all input line models."""
        return self.gas_flows.get_input_line_models()

    def get_line_a_gases(self):
        """Get list of gas names on line A."""
        return self.obj.get_line_a_gases()

    def get_line_b_gases(self):
        """Get list of gas names on line B."""
        return self.obj.get_line_b_gases()
