from dataclasses import dataclass, field
from typing import List, Dict, Optional

@dataclass
class Process:
    pid: int
    arrival_time: float
    burst_time: float
    deadline: Optional[float] = None
    priority: int = 0
    remaining_time: float = field(init=False)
    completion_time: float = 0
    waiting_time: float = 0
    turnaround_time: float = 0
    response_time: float = -1
    is_missed: bool = False

    def __post_init__(self):
        self.remaining_time = self.burst_time

class Scheduler:
    @staticmethod
    def fcfs(processes: List[Process]) -> List[Dict]:
        processes.sort(key=lambda p: p.arrival_time)
        return Scheduler._simulate_non_preemptive(processes)

    @staticmethod
    def sjf(processes: List[Process]) -> List[Dict]:
        """Shortest Job First (Non-preemptive simplified version)"""
        processes.sort(key=lambda p: (p.arrival_time, p.burst_time))
        return Scheduler._simulate_non_preemptive(processes)

    @staticmethod
    def round_robin(processes: List[Process], quantum: float) -> List[Dict]:
        schedule = []
        current_time = 0
        queue = []
        processes.sort(key=lambda p: p.arrival_time)
        
        procs = [p for p in processes] # work on copies
        for p in procs: p.remaining_time = p.burst_time
        
        idx = 0
        while procs or queue:
            while idx < len(procs) and procs[idx].arrival_time <= current_time:
                queue.append(procs.pop(idx))
            
            if not queue:
                if procs:
                    current_time = procs[0].arrival_time
                    continue
                else: break
                
            p = queue.pop(0)
            if p.response_time == -1:
                p.response_time = current_time - p.arrival_time
                
            exec_time = min(p.remaining_time, quantum)
            schedule.append({
                'pid': p.pid,
                'start': current_time,
                'duration': exec_time
            })
            
            current_time += exec_time
            p.remaining_time -= exec_time
            
            # Check for newly arrived processes during execution
            while idx < len(procs) and procs[idx].arrival_time <= current_time:
                queue.append(procs.pop(idx))
                
            if p.remaining_time > 0:
                queue.append(p)
            else:
                p.completion_time = current_time
                p.turnaround_time = p.completion_time - p.arrival_time
                p.waiting_time = p.turnaround_time - p.burst_time
                if p.deadline and p.completion_time > p.deadline:
                    p.is_missed = True
                    
        return schedule

    @staticmethod
    def edf(processes: List[Process]) -> List[Dict]:
        """Earliest Deadline First (Preemptive)"""
        if any(p.deadline is None for p in processes):
            return Scheduler.fcfs(processes) # Fallback

        schedule = []
        current_time = 0
        active_processes = sorted([p for p in processes], key=lambda p: p.arrival_time)
        ready_queue = []
        
        while active_processes or ready_queue:
            while active_processes and active_processes[0].arrival_time <= current_time:
                ready_queue.append(active_processes.pop(0))
            
            if not ready_queue:
                if active_processes:
                    current_time = active_processes[0].arrival_time
                    continue
                else: break
            
            # Sort ready queue by deadline
            ready_queue.sort(key=lambda p: p.deadline)
            
            p = ready_queue.pop(0)
            if p.response_time == -1:
                p.response_time = current_time - p.arrival_time
            
            # Execute for 1 time unit (simulation grain) or until next arrival
            time_to_next_arrival = (active_processes[0].arrival_time - current_time) if active_processes else float('inf')
            exec_time = min(p.remaining_time, 1.0, time_to_next_arrival)
            if exec_time <= 0: exec_time = 0.1 # Minimum step
            
            schedule.append({
                'pid': p.pid,
                'start': current_time,
                'duration': exec_time
            })
            
            current_time += exec_time
            p.remaining_time -= exec_time
            
            if p.remaining_time > 0:
                ready_queue.append(p)
            else:
                p.completion_time = current_time
                p.turnaround_time = p.completion_time - p.arrival_time
                p.waiting_time = p.turnaround_time - p.burst_time
                if p.deadline and p.completion_time > p.deadline:
                    p.is_missed = True
                    
        return schedule

    @staticmethod
    def _simulate_non_preemptive(processes: List[Process]) -> List[Dict]:
        schedule = []
        current_time = 0
        for p in processes:
            if current_time < p.arrival_time:
                current_time = p.arrival_time
            
            p.response_time = current_time - p.arrival_time
            schedule.append({
                'pid': p.pid,
                'start': current_time,
                'duration': p.burst_time
            })
            current_time += p.burst_time
            p.completion_time = current_time
            p.turnaround_time = p.completion_time - p.arrival_time
            p.waiting_time = p.turnaround_time - p.burst_time
            if p.deadline and p.completion_time > p.deadline:
                p.is_missed = True
        return schedule
