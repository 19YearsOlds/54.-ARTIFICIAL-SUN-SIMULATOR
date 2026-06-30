"""
Extensible plugin system for new physics models
"""

from abc import ABC, abstractmethod
from typing import Dict, Any

class PhysicsPlugin(ABC):
    """Base class for all physics plugins"""

    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def compute(self, plasma_state: Dict[str, Any]) -> Dict[str, Any]:
        """Compute physics quantities"""
        pass

    @abstractmethod
    def register(self, sim_engine):
        """Register with main simulator"""
        pass

class MHDInstabilityPlugin(PhysicsPlugin):
    def compute(self, plasma_state: Dict[str, Any]) -> Dict[str, Any]:
        beta_n = plasma_state['beta_n']
        n_index = plasma_state['n_i'] * plasma_state['T_i']

        beta_limit = 0.33 * plasma_state['q_a'] / (1 + 0.6 * plasma_state['kappa'])
        neo_excess = (beta_n - beta_limit) / beta_limit

        return {
            'neo_delta': neo_excess,
            'mhd_stable': neo_excess < 0.1
        }