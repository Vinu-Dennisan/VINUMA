"""Modular core for the next generation of Maxima."""
from .assistant import Assistant
from .config import Settings
from .memory import LocalMemory
__all__ = ["Assistant", "Settings", "LocalMemory"]
