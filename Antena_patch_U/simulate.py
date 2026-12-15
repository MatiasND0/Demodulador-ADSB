# SPDX-License-Identifier: GPL-3.0-or-later
# Tutorial original: Copyright (C) 2015-2026 Thorsten Liebig.
"""Patch FR4 de 96 mm: referencia rectangular y ranura U; unidades CAD en mm.

Basado en el tutorial Simple_Patch_Antenna de openEMS (GPL-3.0-or-later).
https://docs.openems.de/en/latest/python/openEMS/Tutorials/Simple_Patch_Antenna.html
"""

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import numpy as np
from scipy.signal import find_peaks


ROOT = Path(__file__).resolve().parent


def copper_rectangles(case, length, width=84, slot_width=40, slot_height=20,
                      slot_bottom=-5, slot_gap=1.5):
    """Rectángulos sin solapamiento alrededor de una ranura U."""
    if case == "plain":
        return [(-width/2, width/2, -length/2, length/2)]
    a, b = slot_width/2, slot_gap/2
    lo, hi = slot_bottom-b, slot_bottom+slot_height+b
    return [(-width/2, width/2, -length/2, lo),
            (-width/2, width/2, hi, length/2),
            (-width/2, -a-b, lo, hi),
            (a+b, width/2, lo, hi),
            (-a+b, a-b, slot_bottom+b, hi)]


def check_geometry():
    for case in ("plain", "u"):
        rects = copper_rectangles(case, 65.4)
        assert all(-48 < x0 < x1 < 48 and -48 < y0 < y1 < 48
                   for x0, x1, y0, y1 in rects)
        assert any(x0 <= 0 <= x1 and y0 <= -20 <= y1
                   for x0, x1, y0, y1 in rects), "El puerto debe tocar cobre"
        if case == "u":
            for x, y in [(-20, 0), (20, 0), (0, -5)]:
                assert not any(x0 < x < x1 and y0 < y < y1
                               for x0, x1, y0, y1 in rects)
    area = sum((x1-x0)*(y1-y0) for x0, x1, y0, y1 in copper_rectangles("u", 65.4))
    assert np.isclose(84*65.4-area, 122.25)
    small = copper_rectangles("u", 63.2, 74, 8, 4, 24, 1.5)
    assert np.isclose(sum((x1-x0)*(y1-y0) for x0,x1,y0,y1 in small), 74*63.2-26.25)
    assert not any(x0 < 0 < x1 and y0 < 24 < y1 for x0,x1,y0,y1 in small)


def interior_lines(anchors, spacing):
    candidates = np.linspace(-48, 48, int(np.ceil(96/spacing))+1)
    # Evita celdas diminutas al cruzar el refinamiento de borde con la grilla regular.
    return candidates[np.min(abs(candidates[:, None]-np.asarray(anchors)), axis=1) >= spacing/3]


def simulate(args):
    from CSXCAD import ContinuousStructure
    from openEMS import openEMS
    from openEMS.physical_constants import EPS0

    folder = ROOT / "results" / args.name
    folder.mkdir(parents=True, exist_ok=True)
    sim_path = str(folder / "simulation")
    rects = copper_rectangles(args.case, args.length, args.width, args.slot_width,
                             args.slot_height, args.slot_bottom, args.slot_gap)
    if not all(-48 < x0 < x1 < 48 and -48 < y0 < y1 < 48 for x0,x1,y0,y1 in rects):
        raise ValueError("El patch y la ranura deben quedar dentro de la placa")
    if not any(x0 < args.feed_x < x1 and y0 < args.feed < y1 for x0,x1,y0,y1 in rects):
        raise ValueError("La alimentación debe estar dentro del cobre y fuera de la ranura")
    parameters = dict(case=args.case, board_mm=[96, 96], patch_mm=[args.width, args.length],
                      substrate_mm=1.6, epsilon_r=4.4, loss_tangent_at_1GHz=0.02,
                      feed_mm=[args.feed_x, args.feed], reference_ohm=50,
                      metal="PEC sheet", feed="ideal lumped vertical port",
                      mesh_mm=args.mesh, max_timesteps=args.steps,
                      end_criteria=args.end_criteria, boundary="PML_8", solver_threads=args.threads)
    if args.case == "u":
        parameters["slot_mm"] = dict(width=args.slot_width, height=args.slot_height,
                                     bottom=args.slot_bottom, gap=args.slot_gap)
    if args.engine != "fastest":
        parameters["solver_engine"] = args.engine
    parameter_file = folder / "parameters.json"
    if args.post:
        saved = json.loads(parameter_file.read_text())
        if "slot_mm" not in saved and args.case == "u":
            saved["slot_mm"] = dict(width=40, height=20, bottom=-5, gap=1.5)
        if saved != parameters:
            raise ValueError("El posprocesado requiere los mismos parámetros que la simulación")
        if args.farfield and not all((folder/"simulation"/f"nf2ff_{kind}_{face}.h5").exists()
                                    for kind in ("E", "H") for face in range(6)):
            raise ValueError("Esta corrida no registró far-field; repetí el solver con --farfield y otro nombre")
    elif (folder / "simulation").exists():
        raise FileExistsError("La simulación ya existe; usá --post o un --name nuevo")
    if not args.post:
        (folder / "source.py").write_text(Path(__file__).read_text())
    parameter_file.write_text(json.dumps(parameters, indent=2)+"\n")
    fig, ax = plt.subplots(figsize=(6, 6), layout="constrained")
    ax.add_patch(Rectangle((-48, -48), 96, 96, facecolor="#dae5cd"))
    for x0, x1, y0, y1 in rects:
        ax.add_patch(Rectangle((x0, y0), x1-x0, y1-y0, facecolor="#c88538"))
    ax.plot(args.feed_x, args.feed, "ro", label="Puerto de 50 ohm")
    ax.set(xlim=(-52, 52), ylim=(-52, 52), xlabel="X (mm)", ylabel="Y (mm)",
           title=f"Patch {args.case}: FR4 96 × 96 × 1,6 mm", aspect="equal")
    ax.legend()
    ax.grid(alpha=0.3)
    fig.savefig(folder / "geometry.png", dpi=160)
    plt.close(fig)

    fdtd = openEMS(NrTS=args.steps, EndCriteria=args.end_criteria)
    fdtd.SetGaussExcite(1.025e9, 0.425e9)
    fdtd.SetBoundaryCond(["PML_8"] * 6)
    csx = ContinuousStructure()
    fdtd.SetCSX(csx)
    grid = csx.GetGrid()
    grid.SetDeltaUnit(1e-3)
    grid.AddLine("x", [-200, 200])
    grid.AddLine("y", [-200, 200])
    grid.AddLine("z", [-160, 200])
    patch = csx.AddMetal("patch")
    for x0, x1, y0, y1 in rects:
        patch.AddBox(start=[x0, y0, 1.6], stop=[x1, y1, 1.6], priority=10)
    substrate = csx.AddMaterial("FR4", epsilon=4.4,
                               kappa=2*np.pi*1e9*EPS0*4.4*0.02)
    substrate.AddBox(start=[-48, -48, 0], stop=[48, 48, 1.6], priority=0)
    ground = csx.AddMetal("ground")
    ground.AddBox(start=[-48, -48, 0], stop=[48, 48, 0], priority=10)
    fdtd.AddEdges2Grid(dirs="xy", properties=patch, metal_edge_res=args.mesh/2)
    fdtd.AddEdges2Grid(dirs="xy", properties=ground)
    for axis in ("x", "y"):
        grid.AddLine(axis, interior_lines(grid.GetLines(axis), args.mesh))
    grid.AddLine("z", np.linspace(0, 1.6, 5))
    port = fdtd.AddLumpedPort(1, 50, [args.feed_x, args.feed, 0], [args.feed_x, args.feed, 1.6],
                              "z", 1.0, priority=5, edges2grid="xy")
    # shortcut: puerto ideal y láminas PEC, modelar SMA y cobre finito antes de fabricar.
    grid.SmoothMeshLines("all", 8, 1.4)
    nf2ff = fdtd.CreateNF2FFBox(frequency=[930e6, 1090e6]) if args.farfield else None
    if not args.post:
        csx.Write2XML(str(folder / "model.xml"))
        fdtd.Write2XML(str(folder / "openems.xml"))
        fdtd.Run(sim_path, cleanup=False, numThreads=args.threads, engine=args.engine)

    f = np.arange(600, 1451, dtype=float)*1e6
    port.CalcPort(sim_path, f)
    s11 = port.uf_ref/port.uf_inc
    zin = port.uf_tot/port.if_tot
    db = 20*np.log10(np.maximum(np.abs(s11), 1e-15))
    assert np.all(np.isfinite(zin)) and np.all(np.isfinite(db))
    if np.max(np.abs(s11)) > 1.02:
        raise RuntimeError("S11 no pasivo: revisar puerto, malla y convergencia")
    np.savetxt(folder / "s11.csv", np.column_stack([f/1e6, db, zin.real, zin.imag]),
               delimiter=",", header="frequency_MHz,S11_dB,Z_real_ohm,Z_imag_ohm", comments="")
    peaks, _ = find_peaks(-db, prominence=0.25)
    summary = {"local_minima": [{"MHz": float(f[i]/1e6), "S11_dB": float(db[i])}
                                for i in peaks], "targets": {}}
    for target in (930, 1090):
        i = int(np.argmin(abs(f-target*1e6)))
        summary["targets"][str(target)] = dict(S11_dB=float(db[i]),
            Z_real_ohm=float(zin[i].real), Z_imag_ohm=float(zin[i].imag),
            accepted_power_fraction=float(1-abs(s11[i])**2))
    fig, axes = plt.subplots(2, 1, figsize=(8, 7), layout="constrained")
    axes[0].plot(f/1e6, db)
    axes[0].axhline(-10, color="gray", ls="--")
    axes[0].set(ylabel="S11 (dB)", title=f"Patch {args.case} — referencia 50 ohm")
    axes[1].plot(f/1e6, zin.real, label="Re(Z)")
    axes[1].plot(f/1e6, zin.imag, label="Im(Z)")
    axes[1].set(xlabel="Frecuencia (MHz)", ylabel="Impedancia (ohm)")
    axes[1].legend()
    for ax in axes:
        ax.grid(alpha=0.3)
        for target in (930, 1090):
            ax.axvline(target, color="#c04c4c", ls=":")
    fig.savefig(folder / "s11.png", dpi=160)
    plt.close(fig)
    (folder / "summary.json").write_text(json.dumps(summary, indent=2)+"\n")
    print(json.dumps(summary, indent=2), flush=True)

    if args.farfield:
        theta = np.arange(0, 181, 3)
        phi = np.arange(0, 360, 5)
        for target in (930, 1090):
            ff = nf2ff.CalcNF2FF(sim_path, target*1e6, theta, phi, center=[0, 0, 0],
                                outfile=f"nf2ff_{target}.h5")
            pacc = np.interp(target*1e6, f, port.P_acc)
            efficiency = float(np.asarray(ff.Prad).item()/pacc)
            directivity = float(np.asarray(ff.Dmax).item())
            if not 0 < efficiency <= 1.05 or not directivity > 0:
                raise RuntimeError("Far-field no físico: revisar malla y convergencia antes de aceptar")
            entry = summary["targets"][str(target)]
            entry.update(radiation_efficiency=efficiency,
                directivity_dBi=float(10*np.log10(directivity)),
                realized_gain_dBi=float(10*np.log10(directivity*efficiency*entry["accepted_power_fraction"])))
            field = np.squeeze(np.asarray(ff.E_norm[0]))
            normalized = 20*np.log10(np.maximum(field/field.max(), 1e-6))
            np.savetxt(folder / f"pattern_{target}.csv", np.column_stack([theta, normalized[:, [0, 18, 36, 54]]]),
                       delimiter=",", header="theta_deg,phi0_dB,phi90_dB,phi180_dB,phi270_dB", comments="")
            fig, ax = plt.subplots(subplot_kw={"projection": "polar"})
            for col, label in [(0, "Plano XZ"), (18, "Plano YZ")]:
                angles = np.r_[-theta[::-1], theta[1:]]
                values = np.r_[normalized[::-1, col+36], normalized[1:, col]]
                ax.plot(np.deg2rad(angles), values, label=label)
            ax.set(ylim=(-40, 0), title=f"Patrón normalizado — {target} MHz")
            ax.set_theta_zero_location("N")
            ax.set_theta_direction(-1)
            ax.set_rlabel_position(225)
            ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.08), ncol=2)
            fig.savefig(folder / f"pattern_{target}.png", dpi=160, bbox_inches="tight")
            plt.close(fig)
        (folder / "summary.json").write_text(json.dumps(summary, indent=2)+"\n")
        print(json.dumps(summary, indent=2), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=["plain", "u"], default="u")
    parser.add_argument("--name", default="u")
    parser.add_argument("--mesh", type=float, default=3.0)
    parser.add_argument("--length", type=float, default=65.4)
    parser.add_argument("--width", type=float, default=84)
    parser.add_argument("--feed", type=float, default=-20.0)
    parser.add_argument("--feed-x", type=float, default=0)
    parser.add_argument("--slot-width", type=float, default=40)
    parser.add_argument("--slot-height", type=float, default=20)
    parser.add_argument("--slot-bottom", type=float, default=-5)
    parser.add_argument("--slot-gap", type=float, default=1.5)
    parser.add_argument("--threads", type=int, default=4)
    parser.add_argument("--engine", choices=["fastest", "cpu"], default="fastest")
    parser.add_argument("--end-criteria", type=float, default=1e-4)
    parser.add_argument("--steps", type=int, default=80000)
    parser.add_argument("--post", action="store_true")
    parser.add_argument("--farfield", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    check_geometry()
    if args.check:
        lines = interior_lines([-48, -20.083333333, 0, 48], 2)
        assert np.min(abs(lines[:, None]-np.array([-48, -20.083333333, 0, 48]))) >= 2/3
        print("Geometría y ranura: OK")
    else:
        if not 0 < args.mesh <= 5 or not 40 < args.length < 96 or not 20 < args.width < 96:
            parser.error("Malla, largo o alimentación fuera de los límites del modelo")
        if not 0 < args.slot_gap < args.slot_width or args.slot_height <= 0 or not 1 <= args.threads <= 12 or not 0 < args.end_criteria <= .01:
            parser.error("Ranura, hilos o criterio de parada no válido")
        if args.steps < 1000 or Path(args.name).name != args.name or args.name in (".", ".."):
            parser.error("Cantidad de pasos o nombre de ejecución no válido")
        simulate(args)
