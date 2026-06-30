"""
Main Simulation Engine - Orchestrates full fusion reactor simulation
Parallelized with GPU acceleration via JAX/Numba
"""

import jax
import jax.numpy as jnp
from jax import jit, vmap, pmap
import numpy as np
from datetime import datetime
from typing import Dict, Any, Optional
import h5py

from .plasma_physics import PlasmaPhysics, PlasmaState
from .magnetic_confinement import TokamakGeometry
from .energy_transport import FusionPowerCalculator

class FusionReactorSimulation:
    """Production-grade fusion reactor simulation engine"""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.geometry = TokamakGeometry()
        self.plasma = PlasmaPhysics()
        self.fusion_power = FusionPowerCalculator()

        self.device = jax.devices('gpu')[0] if jax.devices('gpu') else jax.devices('cpu')[0]

        self._compile_kernels()

        self.history = []
        self.step_count = 0

    def _compile_kernels(self):
        """Pro-compile performance-critical kernels"""

        @jit
        def fusion_rate_kernel(n: jnp.ndarray, T: jnp.ndarray, Z: jnp.ndarray) -> jnp.ndarray:
            """DT fusion reactivity <ov> [m³/s]"""

            T_keV = T * 1e-3
            theta = T_keV / 11.605
            f_theta = 1.0 / (0.123 + 0.3 * theta + theta**2)

            sv = 3.68e-12 * f_theta * jnp.exp(-19.94 / theta) * \
                 jnp.sqrt(T_keV / 11.605) * (1 / Z**2)
            return sv * n**2
        
        self.fusion_rate_kernel = fusion_rate_kernel

    def step(self, plasma_state: PlasmaState, dt: float = 1e-3) -> Dict[str, Any]:
        """Single time step of full MHD + transport simulation"""

        n_e = jnp.array(plasma_state.n_e)
        T_e = jnp.array(plasma_state.T_e)
        T_i = jnp.array(plasma_state.T_i)

        transport_sol = self.plasma.solve_heat_transport(
            np.array([T_e, T_i]), (0, dt), chi_eff=1000.0
        )

        P_fus = self.fusion_power.DT_power(
            plasma_state,n_e,
            (plasma_state.T_e + plasma_state.T_i) / 2
        )

        tau_E = self.geometry.confinement_time(plasma_state)

        new_state = PlasmaState(
            n_e=plasma_state.n_e * 1.001,
            T_e=transport_sol['T_e'][-1, 0],
            T_i=transport_sol['T_e'][-1, 1],
            V_loop=plasma_state.V_loop
        )

        self.history.append({
            'step': self.step_count,
            'time': self.step_count * dt,
            'plasma_state': new_state.__dict__,
            'P_fus': float(P_fus),
            'tau_E': tau_E,
            'beta_n': new_state.beta_n
        })

        self.step_count += 1
        return self.history[-1]
    
    def run(self, n_steps: int = 1000, dt: float = 1e-3) -> Dict[str, Any]:
        """Run full simulation"""
        initial_state = PlasmaState(
            n_e=1e20, T_e=10.0, T_i=10.0, V_loop=1.0
        )

        results = []
        for i in range(n_steps):
            step_result = self.step(initial_state, dt)
            results.append(step_result)
            initial_state = PlasmaState(**step_result['plasma_state'])

        self.save_results(results)
        return{
            'history': results,
            'final_state': results[-1],
            'total_energy': sum(r['P_fus'] for r in results)
        }
    
    def save_results(self, results: list):
        """Save simulation data to HDF5"""
        with h5py.File(f"data/experiments/run_{datetime.now().isoformat()}.h5", 'w') as f:
            time = np.array([r['time'] for r in results])
            P_fus = np.array([r['P_fus'] for r in results])

            f.create_dataset('time', data=time)
            f.create_dataset('fusion_power', data=P_fus)
            f.create_dataset('beta_n', data=[r['beta_n'] for in results])