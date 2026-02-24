from typing import List
from scheduler import Process

class Analytics:
    @staticmethod
    def calculate_metrics(processes: List[Process]):
        if not processes:
            return {}

        total_waiting_time = sum(p.waiting_time for p in processes)
        total_turnaround_time = sum(p.turnaround_time for p in processes)
        total_response_time = sum(p.response_time for p in processes)
        missed_deadlines = sum(1 for p in processes if p.is_missed)
        
        num_processes = len(processes)
        finish_time = max(p.completion_time for p in processes) if processes else 0
        
        # CPU Utilization calculation (simplified as active time / total time)
        # Note: This is an approximation based on the simulation window
        cpu_busy_time = sum(p.burst_time for p in processes)
        cpu_utilization = (cpu_busy_time / finish_time * 100) if finish_time > 0 else 0
        
        throughput = num_processes / finish_time if finish_time > 0 else 0

        return {
            "avg_waiting_time": total_waiting_time / num_processes,
            "avg_turnaround_time": total_turnaround_time / num_processes,
            "avg_response_time": total_response_time / num_processes,
            "missed_deadlines": missed_deadlines,
            "cpu_utilization": cpu_utilization,
            "throughput": throughput,
            "finish_time": finish_time
        }
