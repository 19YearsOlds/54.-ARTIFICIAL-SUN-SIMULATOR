"""
Production simulation configuration
"""

from pydantic import BaseModel, Field
from typing import Dict, Any

class SimulationConfig(BaseModel):
    """Fusion reactor simulation parameters"""

    R_major: float = Field(6.2, description="Major radius [m]")
    a_minor: float = Field(2.0, description="Minor radius [m]")
    B_tortoidal: float = float = Field(5.3, description="Toroidal field [T]")

    n_e0: float = Field(1e20, description="Line-average density [m^-3]")
    T_e0: float = Field(10.0, description="Electron temperature [keV]")
    T_i0: float = Field(10.0, description="Ion temperature [keV]")

    P_heat: float = Field(50e6, description="Heating power [W]")
    I_plasma: float = Field(15.0, description="Plasma current [MA]")

    dt: float = Field(1e-3, description="Time step [s]")
    n_r: int = Field(128, description="Radial grid points")

    def dict(self) -> Dict[str, Any]:
        return super().dict()