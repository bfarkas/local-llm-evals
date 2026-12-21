#!/usr/bin/env python3
"""monitor.py mac|pc LOG: append one JSON sample every ~2 s until killed.

mac: whole-system power from the power adapter telemetry (W), server process-tree footprint (MB), swap used (MB).
pc:  GPU power (W) and VRAM used (MB) from nvidia-smi, working set of the Strata/llama.cpp processes (MB) and
     total RAM in use (MB), streamed from a PowerShell loop over SSH. CPU power is not available on the PC.
Timestamps are the Mac's clock when the sample arrives.
"""
import base64, json, os, re, subprocess, sys, time

PID_FILE = os.environ.get("LLM_PID_FILE", os.path.expanduser("~/models/logs/llm.pid"))  # pid of the running Mac model server
kind, log = sys.argv[1], sys.argv[2]


def write(rec):
    with open(log, "a") as f:
        f.write(json.dumps(rec) + "\n")


def mac_power_w():
    out = subprocess.run(["ioreg", "-rw0", "-c", "AppleSmartBattery"], capture_output=True, text=True).stdout
    m = re.search(r'"SystemPowerIn"=(\d+)', out)
    return int(m.group(1)) / 1000 if m else None


def mac_footprint_mb():
    try:
        pids = [open(PID_FILE).read().strip()]
    except OSError:
        return None
    for p in pids:
        pids += subprocess.run(["pgrep", "-P", p], capture_output=True, text=True).stdout.split()
    total = 0.0
    for p in pids:
        out = subprocess.run(["footprint", "-p", p], capture_output=True, text=True).stdout
        m = re.search(r"Footprint:\s*([\d.]+)\s*([KMG])B", out)
        if m:
            total += float(m.group(1)) * {"K": 1 / 1024, "M": 1, "G": 1024}[m.group(2)]
    return round(total)


def swap_mb():
    out = subprocess.run(["sysctl", "-n", "vm.swapusage"], capture_output=True, text=True).stdout
    return float(re.search(r"used = ([\d.]+)M", out).group(1))


PS = r'''
while ($true) {
  $g = (nvidia-smi --query-gpu=power.draw,memory.used --format=csv,noheader,nounits) -replace ' ', ''
  $ws = (Get-Process | Where-Object { $_.Path -like "$env:LOCALAPPDATA\Strata\*" -or $_.Path -like 'C:\llama.cpp\*' } | Measure-Object WorkingSet64 -Sum).Sum
  $os = Get-CimInstance Win32_OperatingSystem
  [Console]::Out.WriteLine("S,$g,$([int]($ws/1MB)),$([int](($os.TotalVisibleMemorySize - $os.FreePhysicalMemory)/1KB))")
  [Console]::Out.Flush()
  Start-Sleep -Milliseconds 1500
}
'''

if kind == "mac":
    i, fp = 0, None
    while True:
        if i % 3 == 0:
            fp = mac_footprint_mb()
        write({"t": round(time.time(), 2), "power_w": mac_power_w(), "server_mb": fp, "swap_mb": swap_mb()})
        i += 1
        time.sleep(2)
else:
    enc = base64.b64encode(PS.encode("utf-16-le")).decode()
    while True:
        p = subprocess.Popen(["ssh", "-o", "BatchMode=yes", "-o", "ServerAliveInterval=15", os.environ.get("PC_SSH", "user@gamingpc.local"),
                              f"powershell -NoProfile -NonInteractive -EncodedCommand {enc}"],
                             stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, bufsize=1)
        for line in p.stdout:
            m = re.match(r"S,([\d.]+),(\d+),(\d+),(\d+)", line.strip())
            if m:
                write({"t": round(time.time(), 2), "gpu_w": float(m.group(1)), "vram_mb": int(m.group(2)),
                       "server_mb": int(m.group(3)), "ram_used_mb": int(m.group(4))})
        p.wait()
        time.sleep(5)
