"""Shared helpers: settings, timing, recording of results, environment manifest."""
from __future__ import annotations

import datetime
import importlib.metadata as md
import json
import os
import platform
import subprocess
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
FIGURES = ROOT / "figures"
for _d in (RESULTS, FIGURES):
    _d.mkdir(exist_ok=True)

MSG_SIZES = [1024, 10 * 1024, 100 * 1024, 1024 * 1024]  # 1 KB, 10 KB, 100 KB, 1 MB


@dataclass
class Settings:
    quick: bool = False
    include_rsa3072: bool = True
    n_fast: int = 1000            # timed runs for fast operations
    n_rsa2048_keygen: int = 100   # timed RSA-2048 key generations
    n_rsa3072_keygen: int = 30    # timed RSA-3072 key generations
    n_pipeline: int = 1000        # timed runs per pipeline, scenario and message size
    n_pure_python: int = 50       # timed runs for the pure-Python reference implementation
    warmup: int = 50              # discarded warm-up runs
    warmup_keygen: int = 3
    n_shor_trials: int = 200
    seed: int = 12345             # seed for the educational quantum SIMULATIONS only (never for keys)

    @classmethod
    def make(cls, quick: bool = False, include_rsa3072: bool = True) -> "Settings":
        if quick:
            return cls(quick=True, include_rsa3072=include_rsa3072, n_fast=20, n_rsa2048_keygen=3,
                       n_rsa3072_keygen=2, n_pipeline=10, n_pure_python=3, warmup=3, warmup_keygen=1,
                       n_shor_trials=20)
        return cls(include_rsa3072=include_rsa3072)


_pc = time.perf_counter_ns


def bench(fn, inputs, warmup: int = 0):
    """Time fn(x) for every x in inputs; return a list of elapsed nanoseconds.

    The first `warmup` calls are made but discarded (cold caches, first-call set-up).
    """
    n = len(inputs)
    for i in range(warmup):
        fn(inputs[i % n])
    out = [0] * n
    for i, x in enumerate(inputs):
        t0 = _pc()
        fn(x)
        out[i] = _pc() - t0
    return out


class Recorder:
    """Collects timings, sizes and correctness checks and writes them to CSV."""

    def __init__(self):
        self.timings, self.sizes, self.checks = [], [], []

    def add_timings(self, experiment, algorithm, parameter, operation, message_bytes, values_ns):
        for i, v in enumerate(values_ns, 1):
            self.timings.append((experiment, algorithm, parameter, operation, message_bytes, i, v))

    def add_size(self, experiment, algorithm, parameter, obj, nbytes, note=""):
        self.sizes.append((experiment, algorithm, parameter, obj, nbytes, note))

    def add_check(self, experiment, test, passed, detail=""):
        self.checks.append((experiment, test, bool(passed), detail))
        print(f"   [{'PASS' if passed else 'FAIL'}] {test} {detail}")

    def save(self, prefix: str):
        if self.timings:
            pd.DataFrame(self.timings, columns=["experiment", "algorithm", "parameter", "operation",
                                                "message_bytes", "run", "time_ns"]
                         ).to_csv(RESULTS / f"{prefix}_timings.csv", index=False)
        if self.sizes:
            pd.DataFrame(self.sizes, columns=["experiment", "algorithm", "parameter", "object",
                                              "bytes", "note"]).to_csv(RESULTS / f"{prefix}_sizes.csv", index=False)
        if self.checks:
            pd.DataFrame(self.checks, columns=["experiment", "test", "passed", "detail"]
                         ).to_csv(RESULTS / f"{prefix}_checks.csv", index=False)


def cpu_name() -> str:
    try:
        if platform.system() == "Windows":
            import winreg
            k = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,
                               r"HARDWARE\DESCRIPTION\System\CentralProcessor\0")
            return winreg.QueryValueEx(k, "ProcessorNameString")[0].strip()
        if platform.system() == "Linux":
            for line in open("/proc/cpuinfo", encoding="utf-8"):
                if line.startswith("model name"):
                    return line.split(":", 1)[1].strip()
    except Exception:
        pass
    return platform.processor() or "unknown"


def power_plan() -> str:
    if platform.system() != "Windows":
        return "n/a (not Windows)"
    try:
        return subprocess.run(["powercfg", "/getactivescheme"], capture_output=True, text=True,
                              timeout=10).stdout.strip()
    except Exception as exc:  # pragma: no cover
        return f"unknown ({exc})"


def pkg_version(name: str) -> str:
    try:
        return md.version(name)
    except md.PackageNotFoundError:
        return "not installed"


def openssl_version() -> str:
    try:
        from cryptography.hazmat.backends.openssl.backend import backend
        return backend.openssl_version_text()
    except Exception:
        try:
            from cryptography.hazmat.bindings._rust import openssl as ro
            return ro.openssl_version_text()
        except Exception:
            return "unknown"


def set_high_priority():
    """Ask the OS for higher process priority to reduce interference (best effort)."""
    try:
        import psutil
        p = psutil.Process()
        if platform.system() == "Windows":
            p.nice(psutil.HIGH_PRIORITY_CLASS)
        else:
            p.nice(-5)
        return True
    except Exception:
        return False


def write_manifest(settings: Settings):
    import psutil
    m = {
        "timestamp_local": datetime.datetime.now().isoformat(timespec="seconds"),
        "os": f"{platform.system()} {platform.release()} ({platform.version()})",
        "machine": platform.machine(),
        "cpu": cpu_name(),
        "cpu_logical_cores": os.cpu_count(),
        "cpu_physical_cores": psutil.cpu_count(logical=False),
        "ram_gb": round(psutil.virtual_memory().total / 2**30, 1),
        "power_plan": power_plan(),
        "on_battery": (lambda b: None if b is None else (not b.power_plugged))(
            getattr(psutil, "sensors_battery", lambda: None)()),
        "python": sys.version.replace("\n", " "),
        "python_implementation": platform.python_implementation(),
        "openssl_in_cryptography": openssl_version(),
        "packages": {p: pkg_version(p) for p in
                     ["cryptography", "kyber-py", "numpy", "pandas", "matplotlib", "psutil"]},
        "settings": asdict(settings),
    }
    (RESULTS / "environment.json").write_text(json.dumps(m, indent=2), encoding="utf-8")
    return m
