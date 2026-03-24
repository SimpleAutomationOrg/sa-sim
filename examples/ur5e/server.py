"""UR5e simulation server using the kos-sim gRPC backend.

Launches a kos-sim server with the UR5e robotic arm model, bypassing
the K-Scale API since we use a local MuJoCo Menagerie MJCF model.

Usage:
    python -m examples.ur5e.server [--no-render] [--port PORT]
"""

import argparse
import asyncio
import logging
from pathlib import Path

import colorlogging
from kscale.web.gen.api import RobotURDFMetadataOutput

from kos_sim.server import (
    PhysicsConfig,
    RenderingConfig,
    SimulationRandomizationConfig,
    SimulationServer,
    SimulationServerConfig,
)

# Path to the UR5e model files (relative to repo root).
UR5E_DIR = Path(__file__).resolve().parent.parent.parent / "robots" / "ur5e"
UR5E_MODEL = UR5E_DIR / "ur5e_kos.xml"
UR5E_METADATA = UR5E_DIR / "metadata.json"


async def serve(
    host: str = "localhost",
    port: int = 50051,
    render: bool = True,
    dt: float = 0.001,
    render_max_fps: float = 60.0,
    frame_width: int = 640,
    frame_height: int = 480,
    enable_shadows: bool = False,
) -> None:
    """Start the UR5e simulation server."""
    # Load metadata from local JSON (same schema as K-Scale API).
    metadata = RobotURDFMetadataOutput.model_validate_json(UR5E_METADATA.read_text())

    config = SimulationServerConfig(
        model_path=UR5E_MODEL,
        model_metadata=metadata,
        physics=PhysicsConfig(
            dt=dt,
            gravity=True,
            suspended=True,  # Fixed-base robot: no freejoint needed
            start_height=0.0,
        ),
        rendering=RenderingConfig(
            render=render,
            render_frequency=1,
            render_max_fps=render_max_fps,
            frame_width=frame_width,
            frame_height=frame_height,
            enable_shadows=enable_shadows,
        ),
        randomization=SimulationRandomizationConfig(),
        mujoco_scene="smooth",
        host=host,
        port=port,
    )

    server = SimulationServer(config)
    await server.start()


def main() -> None:
    parser = argparse.ArgumentParser(description="UR5e kos-sim server")
    parser.add_argument("--host", type=str, default="localhost")
    parser.add_argument("--port", type=int, default=50051)
    parser.add_argument("--no-render", action="store_true", help="Disable rendering window")
    parser.add_argument("--dt", type=float, default=0.001, help="Simulation timestep")
    parser.add_argument(
        "--render-max-fps",
        type=float,
        default=60.0,
        help="Cap viewer FPS to reduce GPU load (default 60). 0 = no cap.",
    )
    parser.add_argument("--frame-width", type=int, default=640, help="Viewer window width (default 640)")
    parser.add_argument("--frame-height", type=int, default=480, help="Viewer window height (default 480)")
    parser.add_argument("--enable-shadows", action="store_true", help="Enable OpenGL shadows (costly)")
    parser.add_argument("--debug", action="store_true")
    args = parser.parse_args()

    colorlogging.configure(level=logging.DEBUG if args.debug else logging.INFO)

    asyncio.run(serve(
        host=args.host,
        port=args.port,
        render=not args.no_render,
        dt=args.dt,
        render_max_fps=args.render_max_fps,
        frame_width=args.frame_width,
        frame_height=args.frame_height,
        enable_shadows=args.enable_shadows,
    ))


if __name__ == "__main__":
    main()
