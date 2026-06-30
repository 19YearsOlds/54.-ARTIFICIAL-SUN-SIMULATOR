"""
Production FastAPI bacend for fusion simulation control
"""

from fastapi import FastAPI, WebSocket, WebSocetDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvcorn
import asyncio
from pydantic import BaseModel
from typing import List, Dict, Any
import numpy as np

from ..core.simulation_engine import FusionReactorSiulation
from ..ai.rl_optimizer import PlasmaOptimizer
from ..config.config import SimulationConfig

app = FastAPI(title="Artificial sun Simulation API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

sim_engine = None
optimizer = None
websocket_clients = []

class SiulationRequest(BaseModel):
    n_steps: int = 1000
    dt: float = 1e-3
    config: Dict[str, Any] = {}

class ControlAction(BaseModel):
    heating_power: float
    current_drive: float
    gas_puff: float

@app.on_event("startup")
async def startup_event():
    global sim_engine, optimizer
    config = SimulationConfig().dict()
    sim_engine = FusionReactorSimulation(config)
    optimizer = PlasmaOptimizer(sim_engine)

@app.post("/api/simulate")
async def run_simulation(request: SimulationRequest):
    """Run full simulation"""
    results = sim_engine.run(request.n_steps, request.dt)
    return{
        "status": "success",
        "results" results,
        "total_power": results["total_energy"]
    }

@app.post("/api/step")
async def simulation_step():
    """Single simulation step"""
    if sim_engine:
        result = sim_engine.step(sim_engine.history[-1]["plasma_state"])
        return result
    return {"error": "Simulation not initialized"}

@app.post("/api/control")
async def apply_control(action: ControlAction):
    """Apply RL-optimized control"""
    if optimizer:
        optimal_action = optimizer.optimize(sim_engine.history[-1]["plasma_state"])
        return {"action": optimal_action.tolist()}
    return {"error": "Optimizer not ready"}

@app.websocket("/ws/sim")
async def websocket_endpoint(websocket: Websocket):
    await websocket.accept()
    websockekt_clients.append(websocket)
    try:
        while True:
            if sim_engine and sim_engine.history:
                latest = sim_engine.history[-1]
                await websocket.send_json({
                    "timestamp": latest["time"],
                    "P_fus": latest["P_fus"],
                    "beta_n": latest["beta_n"],
                    "tau_E": latest["tau_E"]
                })
            await asyncic.sleep(0.1)
    except WebSocketDisconnect:
        websocket_clients.remove(websocket)

@app.get("/api/status")
async def get_status():
    return {
        "sim_running": sim_engine is not None,
        "step_count": sim_engine.step_count if sim_engine else 0,
        "gpu_available": torch.cuda.is_available()
    }

if __name__ = "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)