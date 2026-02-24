import tkinter as tk
from tkinter import ttk, messagebox
import random
from scheduler import Process, Scheduler
from physics import Projectile
from analytics import Analytics

class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Real-Time CPU Scheduling Visualizer")
        self.root.geometry("1400x900")
        self.root.configure(bg="#1e1e1e")

        # Data
        self.processes = []
        self.schedule = []
        self.colors = ["#ff5f56", "#ffbd2e", "#27c93f", "#4da6ff", "#a385ff", "#ff85c0", "#85fff3", "#ffd385"]
        self.is_running = False
        self.current_time = 0
        self.animation_speed = 50 # ms

        self._setup_styles()
        self._build_layout()

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#1e1e1e")
        style.configure("TLabel", background="#1e1e1e", foreground="#ffffff", font=("Segoe UI", 10))
        style.configure("Header.TLabel", font=("Segoe UI", 14, "bold"))
        style.configure("TButton", font=("Segoe UI", 10))
        style.configure("Accent.TButton", foreground="#ffffff", background="#3d5afe")

    def _build_layout(self):
        # Main container
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Left Panel - Inputs
        left_panel = ttk.Frame(main_frame, width=300)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        self._build_input_panel(left_panel)

        # Center Panel - Visualization
        center_panel = ttk.Frame(main_frame)
        center_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self._build_viz_panel(center_panel)

        # Right Panel - Analytics
        right_panel = ttk.Frame(main_frame, width=300)
        right_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(10, 0))
        self._build_analytics_panel(right_panel)

    def _build_input_panel(self, parent):
        ttk.Label(parent, text="Process Configuration", style="Header.TLabel").pack(pady=(0, 10))

        # Input fields
        fields = [
            ("PID", "entry_pid"),
            ("Arrival Time", "entry_arrival"),
            ("Burst Time", "entry_burst"),
            ("Deadline", "entry_deadline"),
            ("Priority", "entry_priority")
        ]
        
        self.entries = {}
        for label, attr in fields:
            frame = ttk.Frame(parent)
            frame.pack(fill=tk.X, pady=2)
            ttk.Label(frame, text=label).pack(side=tk.LEFT)
            entry = ttk.Entry(frame)
            entry.pack(side=tk.RIGHT, expand=True, fill=tk.X)
            self.entries[attr] = entry

        # Defaults for easy testing
        self.entries["entry_pid"].insert(0, "1")
        self.entries["entry_arrival"].insert(0, "0")
        self.entries["entry_burst"].insert(0, "5")
        self.entries["entry_deadline"].insert(0, "10")
        self.entries["entry_priority"].insert(0, "1")

        ttk.Button(parent, text="Add Process", command=self.add_process).pack(fill=tk.X, pady=10)
        
        ttk.Label(parent, text="Algorithm Selection", style="Header.TLabel").pack(pady=(20, 10))
        self.combo_algo = ttk.Combobox(parent, values=["FCFS", "SJF", "Round Robin", "EDF"])
        self.combo_algo.set("FCFS")
        self.combo_algo.pack(fill=tk.X, pady=5)

        tk.Frame(parent, height=2, bg="#333333").pack(fill=tk.X, pady=20)

        ttk.Button(parent, text="Run Simulation", style="Accent.TButton", command=self.run_simulation).pack(fill=tk.X, pady=5)
        ttk.Button(parent, text="Reset", command=self.reset_simulation).pack(fill=tk.X, pady=5)

    def _build_viz_panel(self, parent):
        ttk.Label(parent, text="Simulation Engine", style="Header.TLabel").pack(pady=(0, 10))
        
        # Canvas for projectile animation
        self.canvas = tk.Canvas(parent, bg="#121212", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Gantt Chart (simplified)
        self.gantt_canvas = tk.Canvas(parent, bg="#121212", height=100, highlightthickness=0)
        self.gantt_canvas.pack(fill=tk.X, pady=(10, 0))

    def _build_analytics_panel(self, parent):
        ttk.Label(parent, text="Analytics Dashboard", style="Header.TLabel").pack(pady=(0, 10))
        
        self.stats_vars = {
            "avg_wt": tk.StringVar(value="Avg Waiting: -"),
            "avg_tat": tk.StringVar(value="Avg T-Around: -"),
            "missed": tk.StringVar(value="Missed Deadlines: -"),
            "util": tk.StringVar(value="CPU Util: -")
        }

        for var in self.stats_vars.values():
            ttk.Label(parent, textvariable=var).pack(anchor=tk.W, pady=5)

    def add_process(self):
        try:
            p = Process(
                pid=int(self.entries["entry_pid"].get()),
                arrival_time=float(self.entries["entry_arrival"].get()),
                burst_time=float(self.entries["entry_burst"].get()),
                deadline=float(self.entries["entry_deadline"].get()),
                priority=int(self.entries["entry_priority"].get())
            )
            self.processes.append(p)
            messagebox.showinfo("Success", f"Process {p.pid} added!")
            # Increment PID for convenience
            self.entries["entry_pid"].delete(0, tk.END)
            self.entries["entry_pid"].insert(0, str(len(self.processes) + 1))
        except ValueError:
            messagebox.showerror("Error", "Invalid input values")

    def run_simulation(self):
        if not self.processes:
            messagebox.showwarning("Warning", "Add processes first!")
            return
            
        algo = self.combo_algo.get()
        # Reset processes for simulation
        simulation_procs = []
        for p in self.processes:
            new_p = Process(p.pid, p.arrival_time, p.burst_time, p.deadline, p.priority)
            simulation_procs.append(new_p)
        
        if algo == "FCFS":
            self.schedule = Scheduler.fcfs(simulation_procs)
        elif algo == "SJF":
            self.schedule = Scheduler.sjf(simulation_procs)
        elif algo == "Round Robin":
            self.schedule = Scheduler.round_robin(simulation_procs, 2.0)
        elif algo == "EDF":
            self.schedule = Scheduler.edf(simulation_procs)
            
        self.current_time = 0
        self.is_running = True
        self.canvas.delete("all")
        self.gantt_canvas.delete("all")
        self._draw_axes()
        self._animate()
        self._update_analytics_data(simulation_procs)

    def _draw_axes(self):
        # Y-axis (Priority/Strength)
        self.canvas.create_line(50, 50, 50, 450, fill="#555", width=2, arrow=tk.FIRST)
        self.canvas.create_text(30, 50, text="Priority", fill="#aaa", angle=90)
        # X-axis (Time)
        self.canvas.create_line(50, 450, 750, 450, fill="#555", width=2, arrow=tk.LAST)
        self.canvas.create_text(750, 470, text="Time", fill="#aaa")

    def _animate(self):
        if not self.is_running:
            return

        self.current_time += 0.1
        
        # Find what's running at this time
        running_item = None
        for item in self.schedule:
            if item['start'] <= self.current_time < (item['start'] + item['duration']):
                running_item = item
                break
        
        if running_item:
            pid = running_item['pid']
            color = self.colors[pid % len(self.colors)]
            
            # Map running process to a projectile path
            # x = time, y = trajectory
            # We use a trick: each point in time is a "segment" of the projectile
            # For visualization, we'll draw the projectile's head at the current time
            
            # Find the process to get its parameters for the projectile
            target_p = next(p for p in self.processes if p.pid == pid)
            v0 = 15 + target_p.priority * 2
            theta = 45
            g = 9.8
            
            proj = Projectile(v0, theta, g)
            # Relative time within the burst
            rel_t = self.current_time - running_item['start']
            # Scale time for visualization
            viz_t = rel_t * 2 
            
            px, py = proj.get_position(viz_t)
            
            # Canvas Coordinates: X offset by start time, Y inverted (ground at 450)
            cx = 50 + self.current_time * 20
            cy = 450 - py * 10
            
            # Draw trail
            self.canvas.create_oval(cx-2, cy-2, cx+2, cy+2, fill=color, outline=color, tags="trail")
            # Update projectile head
            self.canvas.delete("head")
            self.canvas.create_oval(cx-6, cy-6, cx+6, cy+6, fill="white", outline=color, width=2, tags="head")
            
            # Update Gantt chart
            gx = 50 + item['start'] * 20
            gw = item['duration'] * 20
            self.gantt_canvas.create_rectangle(gx, 20, gx + (self.current_time - item['start']) * 20, 60, fill=color, outline="#333")
            self.gantt_canvas.create_text(gx + gw/2, 75, text=f"P{pid}", fill="white", font=("Segoe UI", 8))

        # Check if simulation is finished
        total_duration = max((item['start'] + item['duration']) for item in self.schedule) if self.schedule else 0
        if self.current_time < total_duration:
            self.root.after(self.animation_speed, self._animate)
        else:
            self.is_running = False
            self.canvas.delete("head")
            messagebox.showinfo("Simulation Complete", "The scheduling simulation has finished.")

    def _update_analytics_data(self, procs):
        stats = Analytics.calculate_metrics(procs)
        self.stats_vars["avg_wt"].set(f"Avg Waiting: {stats['avg_waiting_time']:.2f}")
        self.stats_vars["avg_tat"].set(f"Avg T-Around: {stats['avg_turnaround_time']:.2f}")
        self.stats_vars["missed"].set(f"Missed Deadlines: {stats['missed_deadlines']}")
        self.stats_vars["util"].set(f"CPU Util: {stats['cpu_utilization']:.1f}%")

    def reset_simulation(self):
        self.processes = []
        self.schedule = []
        self.canvas.delete("all")
        self.gantt_canvas.delete("all")
        for var in self.stats_vars.values():
            var.set(var.get().split(":")[0] + ": -")

if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()
