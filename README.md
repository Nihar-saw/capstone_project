# Real-Time CPU Scheduling Visualizer

An interactive desktop application that visualizes OS CPU scheduling algorithms using a projectile motion analogy.

## Features

- **Real-Time Scheduling Algorithms**: FCFS, SJF, Round Robin, and Earliest Deadline First (EDF).
- **Physics-Based Animation**: Processes are represented as projectiles.
- **Dynamic Analytics**: Live calculation of Waiting Time, Turnaround Time, CPU Utilization, and Throughput.
- **Interactive GUI**: Add/remove processes, select algorithms, and visualize the schedule on a Gantt chart.

## Concepts Mapping

- **Process** = Projectile
- **Priority** = Initial Velocity (Higher priority = Faster/Higher trajectory)
- **Deadline** = Target distance
- **Execution** = Trajectory path

## Installation

1. Ensure you have Python 3.x installed.
2. Clone this repository or download the source files.
3. No external dependencies are required (uses `tkinter` and `math` built-ins).

## Usage

1. Run the application:
   ```bash
   python main.py
   ```
2. Enter process details (Arrival Time, Burst Time, Priority, etc.) and click **Add Process**.
3. Select an algorithm from the dropdown.
4. Click **Run Simulation** to see the projectile animation and Gantt chart.
5. Review the performance metrics in the Right Panel.

## File Structure

- `main.py`: Entry point for the application.
- `gui.py`: Tkinter-based user interface and animation loop.
- `scheduler.py`: Logic for CPU scheduling algorithms.
- `physics.py`: Projectile motion calculations.
- `analytics.py`: Performance metric calculations.
