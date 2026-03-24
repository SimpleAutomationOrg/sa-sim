"""Sinusoidal motion demo for the UR5e arm via the kos-sim gRPC API.

Sends smooth sinusoidal position commands to all six joints,
demonstrating basic position control through the KOS interface.

Usage (in a second terminal while the server is running):
    python -m examples.ur5e.sinusoid
"""

import asyncio
import math
import time

from pykos import KOS

# UR5e joint IDs (must match metadata.json)
SHOULDER_PAN = 1
SHOULDER_LIFT = 2
ELBOW = 3
WRIST_1 = 4
WRIST_2 = 5
WRIST_3 = 6


async def main() -> None:
    """Run sinusoidal motion on all UR5e joints."""
    async with KOS() as kos:
        print("Connected to kos-sim. Sending sinusoidal commands to UR5e...")
        print("Joint IDs: shoulder_pan=1, shoulder_lift=2, elbow=3, wrist_1=4, wrist_2=5, wrist_3=6")

        step = 0
        while True:
            t = time.time()

            # Each joint gets a sinusoid with a different frequency and phase
            # to create a visually interesting waving motion.
            # Amplitudes are in degrees (kos-sim converts to radians internally).
            commands = [
                {
                    "actuator_id": SHOULDER_PAN,
                    "position": 30.0 * math.sin(t * 0.5),
                    "velocity": 30.0 * 0.5 * math.cos(t * 0.5),
                },
                {
                    "actuator_id": SHOULDER_LIFT,
                    "position": -90.0 + 20.0 * math.sin(t * 0.7 + 0.5),
                    "velocity": 20.0 * 0.7 * math.cos(t * 0.7 + 0.5),
                },
                {
                    "actuator_id": ELBOW,
                    "position": 45.0 + 30.0 * math.sin(t * 0.8 + 1.0),
                    "velocity": 30.0 * 0.8 * math.cos(t * 0.8 + 1.0),
                },
                {
                    "actuator_id": WRIST_1,
                    "position": 15.0 * math.sin(t * 1.2 + 1.5),
                    "velocity": 15.0 * 1.2 * math.cos(t * 1.2 + 1.5),
                },
                {
                    "actuator_id": WRIST_2,
                    "position": 15.0 * math.sin(t * 1.0 + 2.0),
                    "velocity": 15.0 * 1.0 * math.cos(t * 1.0 + 2.0),
                },
                {
                    "actuator_id": WRIST_3,
                    "position": 20.0 * math.sin(t * 1.5 + 2.5),
                    "velocity": 20.0 * 1.5 * math.cos(t * 1.5 + 2.5),
                },
            ]

            await kos.actuator.command_actuators(commands)

            # Print joint states periodically
            step += 1
            if step % 50 == 0:
                states = await kos.actuator.get_actuators_state([1, 2, 3, 4, 5, 6])
                positions = {s.actuator_id: f"{s.position:7.2f}" for s in states.states}
                print(f"  Joint positions (deg): {positions}")

            await asyncio.sleep(0.01)  # 100 Hz control loop


if __name__ == "__main__":
    asyncio.run(main())
