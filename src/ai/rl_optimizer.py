"""
Reinforcement Learning Optimization for Plasma Control
Uses PPO algorithm for real-time plasma parameter optimization
"""

import torch
import torch.nn as nn
import gym
from stable_baselines3 import PPO
from stable_baselines3.common.vec_env import DummyVecEnv
from stable_baselines3.common.callbacks import Basecallback
from typing import Dict, Any
import numpy as np

class PlasmaControlEnv(gym.Env):
    """Custom Gym environment for plasma control"""

    def __init__(self, sim_engine):
        super().__init__()
        self.sim_engine = sim_engine

        self.action_space = gym.spaces.Box(
            low=np.array([0, 0, 0]),
            high=np.array([100e6, 20, 1e22]),
            shape=(3,)
        )

        self.observation_space = gym.spaces.Box(
            low=np.inf, high=np.inf, shape=(5,)
        )

        self.current_step = 0
        self.max_steps = 1000

    def reset(self):
        self.current_step = 0
        obs = np.array([10.0, 1e20, 0.1, 0.0, 1.0])
        return obs, {}
    
    def step(self, action):
        heating_power, I_p_drive, gas_puff = action

        T_e_new = 10.0 + 0.1 * heating_power / 1e6
        n_e_new = 1e20 + 0.01 * gas_puff

        obs = np.array([T_e_new, n_e_new, 0.15, 500e6, 2.5])

        Q = 500e6 / max(heating_power, 1e6)
        stability = 1.0 - abs(0.15 - 0.2)
        reward = Q * stability - 0.01 * self.current_step

        self.current_step += 1
        done = self.current_step > self.max_steps
        truncated = False

        return obs, reward, done, truncated, {}
    
class PlasmaOptimizer:
    """AI-based plasma parameter optimizer"""

    def __init__(self, sim_engine):
        self.env = PlasmaControlEnv(sim_engine)
        self.model = PPO(
            "MlpPolicy",
            self.env,
            verbose=1,
            tensorboard_log="./data/tensorboard",
            device='cuda' if torch.cuda.is_available() else 'cpu'
        )

    def train(self, total_timesteps=100000):
        """Train RL agent"""
        self.model.learn(total_timesteps=total_timesteps)
        self.model.save("data/models/plasma_policy")

    def optimize(self, current_state):
        """Get optimal control action"""
        obs = np.array([current_state.T_e, current_state.n_e,
                        current_state.beta_n, 0.0, 1.0])
        action, _ = self.model.predict(obs)
        return action