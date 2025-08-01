from nbs_gui.models.motors import PVPositionerModel, MultiMotorModel
from nbs_gui.models.base import EnumModel, PVModelRO
from nbs_gui.views.motor_tuple import MotorTupleMonitor
from ..views.gasflow import CustomGasFlowsWidget

class GasFlowModel(PVPositionerModel):
    """
    Model for a single gas flow control, inheriting from PVPositionerModel.

    This provides all the motor-like functionality (position, setpoint, moving status)
    while adapting it to work with gas flow Ophyd devices that use PVPositionerPC.
    """

    def __init__(self, name, obj, group, long_name, **kwargs):
        # Initialize the parent PVPositionerModel
        super().__init__(name=name, obj=obj, group=group, long_name=long_name)
        self.gas_name = obj.gas_name if hasattr(obj, "gas_name") else name

    def _check_moving(self):
        """
        Override to check if gas flow is "moving".
        For PVPositionerPC, motion completion is determined by put completion,
        so we rely on the underlying Ophyd device's moving status.
        """
        try:
            # For PVPositionerPC, the moving status is handled by put completion
            # We can still check if setpoint and readback differ as a fallback
            setpoint = self._obj_setpoint.get(timeout=0.2)
            readback = self._obj_readback.get(timeout=0.2)

            if setpoint is None or readback is None:
                return False

            # For gas flows, consider moving if difference is more than 1% of setpoint or 0.1 sccm
            threshold = max(abs(setpoint) * 0.01, 0.1)
            return abs(setpoint - readback) > threshold

        except Exception as e:
            print(f"[{self.gas_name}] Error checking moving status: {e}")
            return False

    def set(self, value):
        """
        Override to set gas flow setpoint.
        For gas flows, we need to trigger Flow_Apply after setting the setpoint.
        Also check if the line is enabled before setting.
        """
        # Check if the line is enabled
        if hasattr(self.obj, "enabled"):
            try:
                enabled = self.obj.enabled.get(timeout=0.2)
                if not enabled:
                    raise ValueError(f"Cannot set gas flow setpoint: line is not enabled")
            except Exception as e:
                print(f"Warning: Could not check enabled status for {self.gas_name}: {e}")

        print(f"[{self.gas_name}] Setting gas flow to {value} sccm")
        self._target = value
        self._setpoint = value
        self.setpointChanged.emit(self._setpoint)

        # Set the setpoint
        self._obj_setpoint.put(value)

        # Note: Flow_Apply should be triggered separately to actually apply the flow
        # This is handled by the FasstcatModel.apply_flows() method
        print(f"[{self.gas_name}] Done setting gas flow setpoint")
        return value

    @property
    def line_enabled(self):
        """Check if this gas flow line is enabled."""
        if hasattr(self.obj, "enabled"):
            try:
                return self.obj.enabled.get(timeout=0.2)
            except Exception:
                return False
        return True  # Default to enabled if no enabled PV


class InputLineModel:
    """
    Model for a single input line with gas selection and gas flows.

    This represents the physical input with its gas selection and A/B gas flows.
    The enabled status indicates whether each line has an MFC configured.
    """

    def __init__(self, name, obj, group, long_name, **kwargs):
        self.name = name
        self.obj = obj
        self.group = group
        self.label = long_name

        # Create models for gas selection and gas name
        self.gas_selection = EnumModel(
            name=f"{name}_gas_selection", obj=obj.gas_selection, group=group, long_name=f"{name} Gas Selection"
        )

        self.gas_name = PVModelRO(
            name=f"{name}_gas_name", obj=obj.gas_name, group=group, long_name=f"{name} Gas Name"
        )

        # Create models for A and B gas flows (they include their own enabled status)
        self.a_flow = GasFlowModel(name=f"{name}_a_flow", obj=obj.a, group=group, long_name=f"{name} A Line Flow")

        self.b_flow = GasFlowModel(name=f"{name}_b_flow", obj=obj.b, group=group, long_name=f"{name} B Line Flow")

    @property
    def a_enabled(self):
        """Check if A line is enabled."""
        return self.a_flow.line_enabled

    @property
    def b_enabled(self):
        """Check if B line is enabled."""
        return self.b_flow.line_enabled


class GasFlowsTupleModel(MultiMotorModel):
    """
    Model for a tuple of gas flow controls.

    This model groups all gas flow models together in a compact, tabular layout
    similar to motor tuples, while providing access to individual gas models.
    """

    default_controller = CustomGasFlowsWidget
    default_monitor = MotorTupleMonitor

    def __init__(self, name, obj, group, long_name, **kwargs):
        # Initialize parent MultiMotorModel
        super().__init__(
            name=name, obj=obj, group=group, long_name=long_name, show_real_motors_by_default=True, **kwargs
        )

        # Create input line models
        self.input_lines = []
        self.real_motors = []

        for i in range(1, 8):
            input_name = f"input_{i}"
            input_obj = getattr(obj, input_name, None)

            if input_obj is not None:
                print(f"Creating input line model for {input_name}")
                input_model = InputLineModel(input_name, input_obj, group, f"Input {i}")
                self.input_lines.append(input_model)

                # Add A and B flows to real_motors for motor tuple display
                self.real_motors.append(input_model.a_flow)
                self.real_motors.append(input_model.b_flow)

        # For compatibility with switchable views, we use real_motors as pseudo_motors
        # since they are what we want to show by default
        self.pseudo_motors = self.real_motors

        # Create a mapping from gas names to gas models for easy access
        self.gas_models = {}
        for input_model in self.input_lines:
            # Map by gas name from the PV
            a_gas_name = input_model.gas_name.value or f"{input_model.name}_A"
            b_gas_name = input_model.gas_name.value or f"{input_model.name}_B"

            self.gas_models[a_gas_name] = input_model.a_flow
            self.gas_models[b_gas_name] = input_model.b_flow

    def get_gas_model(self, gas_name):
        """Get gas flow model by name."""
        return self.gas_models.get(gas_name)

    def get_all_gas_models(self):
        """Get all gas flow models."""
        return list(self.gas_models.values())

    def get_line_a_models(self):
        """Get gas flow models for line A."""
        return [input_model.a_flow for input_model in self.input_lines]

    def get_line_b_models(self):
        """Get gas flow models for line B."""
        return [input_model.b_flow for input_model in self.input_lines]

    def get_input_line_models(self):
        """Get all input line models."""
        return self.input_lines
