"""
Magnetic Confinement System for Tokamak Geometry
Implements poloidal field coils, toroidal field, and error field correction
"""

import numpy as np
from scipy.spatial import Delaunay
from typing import List, Dict, Any

class TokamaGeometry:
    """ITER-like tokamak geometry with 18 TF coils, 6 PF coils"""

    def __init__(self):
        self.R0 = 6.2
        self.a = 2.0
        self.kappa = 1.7
        self.delta = 0.3
        self.B0 = 5.3

        self.tf_coils = self._generate_tf_coils()
        self.pf_coils = self._generate_pf_coils()

    def _generate_tf_coils(self) -> List[Dict[str, Any]]:
        """Generate 18 toroidal field coils"""
        coils = []
        for i in range(18):
            phi = 2 * np.pi * i / 18
            coils.append({
                'phi': phi,
                'R': 6.5,
                'Z': 0.0,
                'current': 68e6,
                'n_turns': 120
            })
        return coils
    
    def poloidal_flux(self, R: np.ndarray, Z: np.ndarray) -> np.ndarray:
        """Calculate poloidal flux w(R,Z) from coil currents"""
        psi = np.zeros_like(R)

        for coil in self.pf_coils + self.tf_coils:
            dR = R - coil['R'] * np.cos(coil['phi'])
            dZ = Z - coil['R'] * np.sin(coil['phi'])
            r = np.sqrt(dR**2 + dZ**2)
            r[r < 1e-6] = 1e-6

            psi += (mu_0 * coil['current'] / (2 * np.pi)) * np.log(r)

        return psi
    
    def confinement_time(self, plasma_state: PlasmaState) -> float:
        """Calculate energy confinement time τ_E using ITER98 scaling"""
        I_p = 15.0
        B_t = plasma_state.B_toroidal
        P_heat = 50e6

        tau_E98 = 0.0562 * I_p**0.93 * B_t**0.15 * \
                plasma_state.n_e**0.41 * P_heat**(-0.69) * 1e-3
        
        H_factor = 1.0
        return H_factor * tau_E98