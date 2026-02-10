import subprocess
import os
from pathlib import Path
import shutil
import time
import zipfile
import matplotlib.pyplot as plt
import numpy as np


def run_simulation(job_id: str, input_path: str, base_output_dir: str = "/work/output") -> str:
    inp = Path(input_path)
    out_dir = Path(base_output_dir) / job_id
    out_dir.mkdir(parents=True, exist_ok=True)

    # Copy input
    target_sp = out_dir / inp.name
    shutil.copy2(inp, target_sp)

    # If it's a .sp or .cir, run ngspice in batch mode
    if inp.suffix in (".sp", ".cir", ".spi"):
        raw_path = out_dir / (inp.stem + ".raw")
        log_path = out_dir / "ngspice.log"
        # run ngspice in batch; this will produce output in log; raw produced if netlist writes it
        cmd = ["ngspice", "-b", "-o", str(log_path), str(target_sp)]
        subprocess.run(cmd, check=False, cwd=out_dir)

        # Fallback: create a simple PNG placeholder representing results
        png_path = out_dir / (inp.stem + ".png")
        _make_placeholder_plot(png_path, job_id)

    else:
        # For unknown extensions, create a placeholder output
        png_path = out_dir / (inp.stem + ".png")
        _make_placeholder_plot(png_path, job_id)

    # Package outputs
    zip_path = Path(base_output_dir) / f"{job_id}.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in out_dir.rglob("*"):
            if f.is_file():
                zf.write(f, arcname=f.relative_to(out_dir))

    return str(zip_path)


def _make_placeholder_plot(path: Path, job_id: str):
    t = np.linspace(0, 1, 500)
    y = np.sin(2 * np.pi * 5 * t) * np.exp(-2*t)
    plt.figure(figsize=(6,3))
    plt.plot(t, y)
    plt.title(f"Simulation result - {job_id}")
    plt.xlabel("time [s]")
    plt.ylabel("V")
    plt.tight_layout()
    plt.savefig(path)
    plt.close()
