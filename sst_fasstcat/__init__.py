"""
FASSTCAT - Gas dosing and temperature control system.

This package provides FASSTCAT (Fast Acquisition System for Spectroscopy and Tomography)
functionality for gas dosing and temperature control in beamline experiments.
"""

from .plans import fasstcat_segment, wait_for_fasstcat_segment, is_fasstcat_running
from .fasstcat import Fasstcat

__all__ = [
    "fasstcat_segment",
    "wait_for_fasstcat_segment",
    "is_fasstcat_running",
    "Fasstcat",
]
