"""Analysis: summary statistics, bootstrap comparison of the pipelines, figures and a Markdown summary."""
from __future__ import annotations

import glob
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyBboxPatch

from .common import FIGURES, RESULTS

plt.rcParams.update({"font.family": "serif", "font.size": 10, "axes.grid": True, "grid.alpha": 0.3,
                     "figure.dpi": 110, "savefig.dpi": 300, "savefig.bbox": "tight"})
COL = {"RSA": "#c0504d", "ML-KEM": "#4f81bd", "AES": "#9bbb59"}


# ------------------------------------------------------------------ helpers
def _cat(pattern):
    files = sorted(glob.glob(str(RESULTS / pattern)))
    return pd.concat([pd.read_csv(f) for f in files], ignore_index=True) if files else pd.DataFrame()


def desc(x: pd.Series) -> pd.Series:
    x = x.astype(float)
    q1, q3 = x.quantile(0.25), x.quantile(0.75)
    return pd.Series({"n": len(x), "mean": x.mean(), "sd": x.std(ddof=1) if len(x) > 1 else np.nan,
                      "median": x.median(), "min": x.min(), "max": x.max(), "iqr": q3 - q1,
                      "cv_pct": 100 * x.std(ddof=1) / x.mean() if len(x) > 1 and x.mean() else np.nan})


def fmt_time(us: float) -> str:
    if us >= 1000:
        return f"{us / 1000:.2f} ms"
    return f"{us:.2f} us"


def to_md(df: pd.DataFrame, floatfmt="{:.2f}") -> str:
    cols = list(df.columns)
    out = ["| " + " | ".join(map(str, cols)) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    for _, r in df.iterrows():
        cells = []
        for v in r:
            cells.append(floatfmt.format(v) if isinstance(v, (float, np.floating)) else str(v))
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)


def bootstrap_ratio(a, b, stat=np.mean, B=5000, seed=42):
    """Ratio stat(a)/stat(b) with a 95% bootstrap percentile interval (independent resampling)."""
    rng = np.random.default_rng(seed)
    a, b = np.asarray(a, float), np.asarray(b, float)
    r = np.empty(B)
    for i in range(0, B, 500):
        k = min(500, B - i)
        ia = rng.integers(0, len(a), (k, len(a)))
        ib = rng.integers(0, len(b), (k, len(b)))
        r[i:i + k] = stat(a[ia], axis=1) / stat(b[ib], axis=1)
    return stat(a) / stat(b), np.percentile(r, 2.5), np.percentile(r, 97.5)


def label(df):
    return df["parameter"].where(df["parameter"] != "", df["algorithm"])


# ------------------------------------------------------------------ summaries
def primitive_summary():
    t = _cat("exp[124]_*_timings.csv")
    if t.empty:
        return None, None
    t["time_us"] = t["time_ns"] / 1000
    g = (t.groupby(["algorithm", "parameter", "operation", "message_bytes"])["time_us"]
         .apply(desc).unstack().reset_index())
    g.to_csv(RESULTS / "summary_primitives_us.csv", index=False)
    return t, g


def pipeline_summary():
    p = _cat("exp5_pipelines.csv")
    if p.empty:
        return None, None, None
    for c in [c for c in p.columns if c.endswith("_ns")]:
        p[c.replace("_ns", "_us")] = p[c] / 1000
    g = (p.groupby(["scenario", "message_bytes", "pipeline"])["t_total_us"].apply(desc).unstack().reset_index())
    g.to_csv(RESULTS / "summary_pipelines_total_us.csv", index=False)
    stages = [c for c in p.columns if c.endswith("_us") and c != "t_total_us"]
    sm = p.groupby(["scenario", "message_bytes", "pipeline"])[stages].mean().reset_index()
    sm.to_csv(RESULTS / "summary_pipelines_stage_means_us.csv", index=False)
    rows = []
    for (sc, size), d in p.groupby(["scenario", "message_bytes"]):
        rsa = d[d.pipeline.str.startswith("RSA")]["t_total_us"].values
        mk = d[d.pipeline.str.startswith("ML-KEM")]["t_total_us"].values
        for nm, fn in (("mean", np.mean), ("median", np.median)):
            r, lo, hi = bootstrap_ratio(rsa, mk, fn)
            rows.append(dict(scenario=sc, message_bytes=size, statistic=nm, ratio_RSA_over_MLKEM=r,
                             ci95_low=lo, ci95_high=hi))
    ratios = pd.DataFrame(rows)
    ratios.to_csv(RESULTS / "summary_pipeline_ratios.csv", index=False)
    return p, g, ratios


# ------------------------------------------------------------------ figures
def save(fig, name):
    fig.savefig(FIGURES / name)
    plt.close(fig)
    print("   figure:", name)


def fig_workflow():
    fig, ax = plt.subplots(figsize=(13, 3.2))
    ax.axis("off")
    boxes = [("Input data\n(random messages:\n1 KB - 1 MB,\n32-byte secrets)", "#f2f2f2"),
             ("Classical\nimplementation\n(RSA-OAEP +\nAES-GCM)", "#f4cccc"),
             ("Post-quantum\nimplementation\n(ML-KEM +\nAES-GCM)", "#cfe2f3"),
             ("Benchmarking\n(warm-up, timed\nruns, correctness\nchecks)", "#fff2cc"),
             ("Data collection\n(CSV files,\nenvironment\nmanifest)", "#d9ead3"),
             ("Comparative\nanalysis\n(statistics, charts)", "#ead1dc")]
    w, h, gap = 2.0, 1.5, 0.4
    for i, (txt, c) in enumerate(boxes):
        x = i * (w + gap)
        ax.add_patch(FancyBboxPatch((x, 0.5), w, h, boxstyle="round,pad=0.04", fc=c, ec="black", lw=1))
        ax.text(x + w / 2, 0.5 + h / 2, txt, ha="center", va="center", fontsize=8)
        if i < len(boxes) - 1:
            ax.annotate("", xy=(x + w + gap - 0.02, 1.25), xytext=(x + w + 0.02, 1.25),
                        arrowprops=dict(arrowstyle="->", lw=1.4))
    ax.set_xlim(-0.2, len(boxes) * (w + gap))
    ax.set_ylim(0, 2.4)
    ax.set_title("Workflow of the comparative cryptographic evaluation system", fontsize=11)
    save(fig, "fig_4_1_workflow.png")


def fig_keygen(t):
    d = t[(t.operation == "key_generation") & (t.algorithm.isin(["RSA-OAEP", "ML-KEM"]))]
    g = d.groupby(["algorithm", "parameter"])["time_us"].agg(["mean", "std"]).reset_index()
    fig, ax = plt.subplots(figsize=(6, 3.8))
    ax.bar(g.parameter, g["mean"] / 1000, yerr=g["std"].fillna(0) / 1000, capsize=4,
           color=[COL["RSA"] if a == "RSA-OAEP" else COL["ML-KEM"] for a in g.algorithm])
    ax.set_yscale("log")
    ax.set_ylabel("Key generation time (ms, log scale)")
    ax.set_title("Key generation: mean with standard deviation")
    save(fig, "fig_4_2_keygen_time.png")


def fig_ops(t):
    ops = [("encryption", "encapsulation"), ("decryption", "decapsulation")]
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8))
    for ax, (o_rsa, o_mk), ttl in zip(axs, ops, ["Encryption / encapsulation", "Decryption / decapsulation"]):
        d1 = t[(t.algorithm == "RSA-OAEP") & (t.operation == o_rsa)]
        d2 = t[(t.algorithm == "ML-KEM") & (t.operation == o_mk)]
        d = pd.concat([d1, d2]).groupby(["algorithm", "parameter"])["time_us"].agg(["mean", "std"]).reset_index()
        ax.bar(d.parameter, d["mean"], yerr=d["std"].fillna(0), capsize=4,
               color=[COL["RSA"] if a == "RSA-OAEP" else COL["ML-KEM"] for a in d.algorithm])
        ax.set_yscale("log")
        ax.set_ylabel("Time (us, log scale)")
        ax.set_title(ttl)
        ax.tick_params(axis="x", rotation=20)
    save(fig, "fig_4_3_operation_times.png")


def fig_aes(t):
    d = t[(t.algorithm == "AES-GCM") & t.operation.isin(["encryption", "decryption"])]
    if d.empty:
        return
    g = d.groupby(["operation", "message_bytes"])["time_us"].agg(["mean", "std"]).reset_index()
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8))
    for op, mk in (("encryption", "o-"), ("decryption", "s--")):
        x = g[g.operation == op]
        axs[0].errorbar(x.message_bytes / 1024, x["mean"], yerr=x["std"], fmt=mk, capsize=3, label=op, color=COL["AES"])
        axs[1].plot(x.message_bytes / 1024, (x.message_bytes / 1e6) / (x["mean"] / 1e6), mk, label=op, color=COL["AES"])
    axs[0].set_xscale("log"); axs[0].set_yscale("log")
    axs[0].set_xlabel("Message size (KB)"); axs[0].set_ylabel("Time (us)"); axs[0].set_title("AES-256-GCM time")
    axs[1].set_xscale("log")
    axs[1].set_xlabel("Message size (KB)"); axs[1].set_ylabel("Throughput (MB/s)"); axs[1].set_title("AES-256-GCM throughput")
    axs[0].legend(); axs[1].legend()
    save(fig, "fig_4_4_aes_gcm.png")


def sizes_table():
    s = _cat("exp[14]_*_sizes.csv")
    if s.empty:
        return None
    s = s[s.algorithm.isin(["RSA-OAEP", "ML-KEM"])]
    piv = s.pivot_table(index="parameter", columns="object", values="bytes", aggfunc="first")
    piv.to_csv(RESULTS / "summary_sizes_bytes.csv")
    return piv


def fig_sizes(piv):
    if piv is None:
        return
    prv = piv.get("private_key_expanded_FIPS203", pd.Series(dtype=float)).combine_first(piv.get("private_key", pd.Series(dtype=float)))
    d = pd.DataFrame({"Public key": piv["public_key"], "Private key": prv, "Ciphertext": piv["ciphertext"]}).dropna(how="all")
    d = d.loc[[i for i in ["RSA-2048", "RSA-3072", "ML-KEM-768", "ML-KEM-1024"] if i in d.index]]
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    d.plot(kind="bar", ax=ax, color=["#8064a2", "#4bacc6", "#f79646"], rot=0)
    ax.set_ylabel("Size (bytes)")
    ax.set_title("Key and ciphertext sizes")
    save(fig, "fig_4_5_sizes.png")


def fig_pipeline(p, g):
    sizes = sorted(p.message_bytes.unique())
    fig, axs = plt.subplots(1, 2, figsize=(11, 3.9), sharey=True)
    for ax, sc in zip(axs, ["static", "ephemeral"]):
        d = g[g.scenario == sc]
        x = np.arange(len(sizes)); w = 0.38
        for k, (pre, c) in enumerate([("RSA", COL["RSA"]), ("ML-KEM", COL["ML-KEM"])]):
            e = d[d.pipeline.str.startswith(pre)].set_index("message_bytes").loc[sizes]
            ax.bar(x + (k - 0.5) * w, e["mean"] / 1000, w, yerr=e["sd"].fillna(0) / 1000, capsize=3, label=pre + " pipeline", color=c)
        ax.set_xticks(x); ax.set_xticklabels([f"{s // 1024} KB" if s < 1048576 else "1 MB" for s in sizes])
        ax.set_yscale("log"); ax.set_title(f"{sc.capitalize()}-key scenario"); ax.set_xlabel("Message size")
    axs[0].set_ylabel("Total session time (ms, log scale)"); axs[0].legend()
    save(fig, "fig_4_6_pipeline_total.png")

    stages = ["t_keygen_us", "t_kem_send_us", "t_kem_recv_us", "t_hkdf_send_us", "t_hkdf_recv_us", "t_aes_enc_us", "t_aes_dec_us"]
    names = ["Key generation", "Encrypt / encapsulate key", "Decrypt / decapsulate key", "HKDF (sender)", "HKDF (receiver)", "AES-GCM encrypt", "AES-GCM decrypt"]
    d = p[p.message_bytes == 1024].groupby(["scenario", "pipeline"])[stages].mean()
    fig, axs = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
    for ax, sc in zip(axs, ["static", "ephemeral"]):
        y = np.arange(len(stages)); h = 0.38
        for k, (pre, c) in enumerate([("RSA", COL["RSA"]), ("ML-KEM", COL["ML-KEM"])]):
            row = d.loc[(sc, [i for i in d.loc[sc].index if i.startswith(pre)][0])]
            vals = np.where(row.values > 0, row.values, np.nan)
            ax.barh(y + (k - 0.5) * h, vals, h, label=pre + " pipeline", color=c)
        ax.set_xscale("log"); ax.set_yticks(y); ax.set_yticklabels(names)
        ax.set_xlabel("Mean time per stage (us, log scale), 1 KB message")
        ax.set_title(f"{sc.capitalize()}-key scenario")
    axs[0].invert_yaxis()
    axs[0].legend()
    save(fig, "fig_4_7_pipeline_stages.png")

    fig, axs = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
    for ax, sc in zip(axs, ["static", "ephemeral"]):
        d = p[(p.scenario == sc) & (p.message_bytes == 1024)]
        data = [d[d.pipeline.str.startswith(pre)]["t_total_us"] / 1000 for pre in ("RSA", "ML-KEM")]
        ax.boxplot(data, tick_labels=["RSA", "ML-KEM"], showfliers=True)
        ax.set_yscale("log"); ax.set_title(f"{sc.capitalize()} keys, 1 KB message")
    axs[0].set_ylabel("Total session time (ms, log scale)")
    save(fig, "fig_4_8_pipeline_boxplot.png")


def fig_quantum():
    try:
        sh = pd.read_csv(RESULTS / "exp3_shor.csv")
        gr = pd.read_csv(RESULTS / "exp3_grover.csv")
        gc = pd.read_csv(RESULTS / "exp3_grover_curve.csv")
    except FileNotFoundError:
        return
    fig, ax = plt.subplots(figsize=(6, 3.6))
    ax.bar(sh.N.astype(str), sh.factor_success_rate, color="#4f81bd")
    ax.set_xlabel("N (number factored)"); ax.set_ylabel("Fraction of trials that factored N")
    ax.set_title("Simulated Shor order finding (toy sizes)"); ax.set_ylim(0, 1.05)
    save(fig, "fig_4_9_shor_simulation.png")
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.6))
    axs[0].plot(gc.iterations, gc.success_probability, "o-", color="#c0504d")
    axs[0].set_xlabel("Grover iterations"); axs[0].set_ylabel("Probability of measuring the marked item")
    axs[0].set_title("Grover search, 8 qubits (N = 256)")
    axs[1].plot(gr.N, gr.classical_expected_queries, "s-", label="classical (expected N/2)", color="#7f7f7f")
    axs[1].plot(gr.N, gr.grover_iterations, "o-", label="Grover (about 0.785 sqrt(N))", color="#c0504d")
    axs[1].set_xscale("log"); axs[1].set_yscale("log"); axs[1].set_xlabel("Search space size N")
    axs[1].set_ylabel("Queries"); axs[1].legend(); axs[1].set_title("Quadratic speed-up")
    save(fig, "fig_4_10_grover_simulation.png")


# ------------------------------------------------------------------ report summary
def write_summary(g_prim, sizes, g_pipe, ratios):
    env = {}
    try:
        env = json.loads((RESULTS / "environment.json").read_text(encoding="utf-8"))
    except Exception:
        pass
    L = ["# Results summary (auto-generated)", ""]
    if env:
        L += ["## Environment", "", "```", json.dumps({k: env[k] for k in env if k != "settings"}, indent=2), "```",
              "", "Settings: `" + json.dumps(env.get("settings", {})) + "`", ""]
    chk = _cat("exp*_checks.csv")
    if not chk.empty:
        L += ["## Correctness checks", "", f"{int(chk.passed.sum())} of {len(chk)} checks passed.", "",
              to_md(chk[["experiment", "test", "passed"]]), ""]
    if g_prim is not None:
        d = g_prim.copy()
        for c in ["mean", "sd", "median", "min", "max", "iqr"]:
            d[c] = d[c].round(2)
        d["cv_pct"] = d["cv_pct"].round(1)
        d["n"] = d["n"].astype(int)
        L += ["## Primitive timings (microseconds)", "", to_md(d[["algorithm", "parameter", "operation", "message_bytes", "n", "mean", "sd", "median", "min", "max", "iqr", "cv_pct"]]), ""]
    if sizes is not None:
        L += ["## Sizes (bytes)", "", to_md(sizes.reset_index().fillna(""), "{:.0f}"), ""]
    if g_pipe is not None:
        d = g_pipe.copy()
        for c in ["mean", "sd", "median", "min", "max", "iqr"]:
            d[c] = d[c].round(2)
        d["cv_pct"] = d["cv_pct"].round(1); d["n"] = d["n"].astype(int)
        L += ["## Pipeline total time per session (microseconds)", "",
              to_md(d[["scenario", "message_bytes", "pipeline", "n", "mean", "sd", "median", "min", "max", "iqr", "cv_pct"]]), ""]
        L += ["## RSA / ML-KEM time ratios with 95% bootstrap intervals", "", to_md(ratios.round(3), "{:.3f}"), ""]
    for f, title in (("exp3_shor.csv", "Shor simulation"), ("exp3_grover.csv", "Grover simulation"), ("exp3_theory.csv", "Theoretical search cost")):
        try:
            L += [f"## {title}", "", to_md(pd.read_csv(RESULTS / f), "{:.4f}"), ""]
        except FileNotFoundError:
            pass
    (RESULTS / "RESULTS_SUMMARY.md").write_text("\n".join(L), encoding="utf-8")
    print("   wrote results/RESULTS_SUMMARY.md")


def main():
    print("\n=== Analysis ===")
    t, g_prim = primitive_summary()
    p, g_pipe, ratios = pipeline_summary()
    piv = sizes_table()
    fig_workflow()
    if t is not None:
        fig_keygen(t); fig_ops(t); fig_aes(t)
    fig_sizes(piv)
    if p is not None:
        fig_pipeline(p, g_pipe)
    fig_quantum()
    write_summary(g_prim, piv, g_pipe, ratios)
    print("Analysis complete. Figures are in the 'figures' folder and tables in 'results'.")


if __name__ == "__main__":
    main()
