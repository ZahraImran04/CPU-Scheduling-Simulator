import os
from flask import Flask, render_template, request
import copy

# Force correct template path
template_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'templates')
app = Flask(__name__, template_folder=template_dir)

class Process:
    def __init__(self, pid, at, bt):
        self.pid = pid
        self.at = at
        self.bt = bt
        self.remaining = bt
        self.ct = 0
        self.tat = 0
        self.wt = 0
        self.rt = -1

# ================= FCFS =================
def fcfs(processes):
    processes.sort(key=lambda x: x.at)
    time = 0
    gantt = []

    for p in processes:
        if time < p.at:
            time = p.at
        p.rt = time - p.at
        start = time
        time += p.bt
        p.ct = time
        p.tat = p.ct - p.at
        p.wt = p.tat - p.bt
        gantt.append({'pid': p.pid, 'start': start, 'end': time})

    return processes, gantt

# ================= SJF (Non-Preemptive) =================
def sjf(processes):
    n = len(processes)
    time = 0
    done = 0
    gantt = []

    while done < n:
        ready = [p for p in processes if p.at <= time and p.remaining > 0]
        if not ready:
            time += 1
            continue
        p = min(ready, key=lambda x: x.bt)
        if p.rt == -1:
            p.rt = time - p.at
        start = time
        time += p.bt
        p.remaining = 0
        p.ct = time
        p.tat = p.ct - p.at
        p.wt = p.tat - p.bt
        gantt.append({'pid': p.pid, 'start': start, 'end': time})
        done += 1

    return processes, gantt

# ================= Round Robin =================
def round_robin(processes, q):
    time = 0
    gantt = []
    queue = []
    processes.sort(key=lambda x: x.at)
    idx = 0
    n = len(processes)

    while queue or idx < n:
        if not queue:
            time = processes[idx].at
            queue.append(idx)
            idx += 1

        i = queue.pop(0)
        p = processes[i]

        if p.rt == -1:
            p.rt = time - p.at

        start = time
        run = min(q, p.remaining)
        p.remaining -= run
        time += run
        gantt.append({'pid': p.pid, 'start': start, 'end': time})

        while idx < n and processes[idx].at <= time:
            queue.append(idx)
            idx += 1

        if p.remaining > 0:
            queue.append(i)
        else:
            p.ct = time
            p.tat = p.ct - p.at
            p.wt = p.tat - p.bt

    return processes, gantt

# ================= Flask Route =================
@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        algorithm = request.form.get('algorithm')
        quantum = int(request.form.get('quantum', 2))
        process_input = request.form.get('processes', '').strip()

        processes = []
        for line in process_input.split('\n'):
            line = line.strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) >= 3:
                pid = parts[0]
                at = int(parts[1])
                bt = int(parts[2])
                processes.append(Process(pid, at, bt))

        if not processes:
            return render_template('index.html', error="Please enter at least one process")

        procs = copy.deepcopy(processes)

        if algorithm == 'fcfs':
            result_procs, gantt = fcfs(procs)
            algo_name = "First Come First Serve (FCFS)"
        elif algorithm == 'sjf':
            result_procs, gantt = sjf(procs)
            algo_name = "SJF (Non-Preemptive)"
        elif algorithm == 'rr':
            result_procs, gantt = round_robin(procs, quantum)
            algo_name = f"Round Robin (Quantum = {quantum})"
        else:
            return render_template('index.html', error="Invalid algorithm selected")

        avg_wt = sum(p.wt for p in result_procs) / len(result_procs)
        avg_tat = sum(p.tat for p in result_procs) / len(result_procs)

        return render_template('index.html',
                               processes=result_procs,
                               gantt=gantt,
                               avg_wt=round(avg_wt, 2),
                               avg_tat=round(avg_tat, 2),
                               algorithm=algorithm,
                               algo_name=algo_name,
                               quantum=quantum,
                               process_input=process_input)

    return render_template('index.html')

# ================= Run Flask =================
if __name__ == '__main__':
    app.run(debug=True)
