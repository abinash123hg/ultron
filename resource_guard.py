"""Conservative resource preflight for ULTRON's local ComfyUI backend.

This is a start gate, not an OS-enforced hard memory quota. ComfyUI/model
workloads can still exceed estimates; users should keep other applications closed.
"""
from __future__ import annotations

import ctypes
import shutil
import subprocess
from dataclasses import dataclass


def available_system_ram_gb() -> float:
    """Return currently available physical RAM in GiB using Windows or psutil-free Linux."""
    if hasattr(ctypes, "windll"):
        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong),
                ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]
        status = MEMORYSTATUSEX()
        status.dwLength = ctypes.sizeof(status)
        if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
            raise RuntimeError("Windows could not report available physical RAM.")
        return status.ullAvailPhys / (1024 ** 3)

    try:
        with open("/proc/meminfo", encoding="ascii") as handle:
            for line in handle:
                if line.startswith("MemAvailable:"):
                    return int(line.split()[1]) / (1024 ** 2)
    except OSError:
        pass
    raise RuntimeError("Cannot measure available system RAM on this operating system.")


def available_nvidia_vram_gb() -> float:
    """Read free NVIDIA VRAM in GiB. Requires nvidia-smi on PATH."""
    executable = shutil.which("nvidia-smi")
    if not executable:
        raise RuntimeError("nvidia-smi was not found; cannot verify free NVIDIA VRAM.")
    result = subprocess.run(
        [executable, "--query-gpu=memory.free", "--format=csv,noheader,nounits"],
        capture_output=True, text=True, timeout=10, check=False,
    )
    if result.returncode:
        raise RuntimeError("nvidia-smi could not read GPU memory: " + result.stderr.strip()[-500:])
    values = [line.strip() for line in result.stdout.splitlines() if line.strip()]
    if not values:
        raise RuntimeError("nvidia-smi returned no NVIDIA GPU memory values.")
    return max(float(value) for value in values) / 1024.0


def check_resource_budget(*, min_free_ram_gb: float = 3.0,
                          min_free_vram_gb: float = 1.25) -> dict:
    """Fail before queueing if available RAM/VRAM is below conservative free-space floors."""
    ram = available_system_ram_gb()
    vram = available_nvidia_vram_gb()
    status = {
        "available_ram_gb": round(ram, 2),
        "available_vram_gb": round(vram, 2),
        "minimum_free_ram_gb": min_free_ram_gb,
        "minimum_free_vram_gb": min_free_vram_gb,
    }
    problems = []
    if ram < min_free_ram_gb:
        problems.append(f"only {ram:.1f} GB system RAM is free; ULTRON requires at least {min_free_ram_gb:.1f} GB free before starting")
    if vram < min_free_vram_gb:
        problems.append(f"only {vram:.1f} GB NVIDIA VRAM is free; ULTRON requires at least {min_free_vram_gb:.1f} GB free before starting")
    if problems:
        raise RuntimeError("Low-memory safety check stopped video generation: " + "; ".join(problems) + ". Close other applications and retry.")
    return status
