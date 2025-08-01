from ophyd import Device, Component, PVPositionerPC, EpicsSignal, EpicsSignalRO


class GasFlowPositioner(PVPositionerPC):
    """
    PVPositionerPC for gas flow control.

    Provides setpoint and readback for individual gas flows.
    Uses put completion to determine when motion is done.
    Prevents setting setpoints when the line is not enabled.
    """

    setpoint = Component(EpicsSignal, "SP", kind="config")
    readback = Component(EpicsSignalRO, "RB")
    enabled = Component(EpicsSignalRO, "ENABLED", kind="config")

    def set(self, value):
        """
        Set the setpoint value, but only if the line is enabled.

        Parameters
        ----------
        value : float
            The setpoint value to set

        Returns
        -------
        Status
            The status of the set operation
        """
        if not self.enabled.get():
            raise ValueError(f"Cannot set gas flow setpoint: line is not enabled")
        return super().set(value)


class InputLine(Device):
    """
    Represents a single input line with A and B gas flows.

    Each input has a gas selection and can have gas flows on both A and B lines.
    The gas selection determines which gas is available for flow control.
    The enabled status indicates whether each line has an MFC configured.
    """

    # Gas flow for line A (if present)
    a = Component(GasFlowPositioner, "A_", name="a")

    # Gas flow for line B (if present)
    b = Component(GasFlowPositioner, "B_", name="b")

    # Gas selection (determines which gas is available)
    gas_selection = Component(EpicsSignal, "Gas_Selection", string=True, kind="config")

    # Gas name (read from PV, reflects current selection)
    gas_name = Component(EpicsSignalRO, "Gas_Name", string=True, kind="config")
