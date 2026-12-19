"""Run every experiment, then the analysis.

  python run_all.py --quick     (about 1 minute: a smoke test, NOT for the report)
  python run_all.py             (full run for the report)
"""
import argparse
import time

from src import analyze, common, exp1_rsa, exp2_aes, exp3_quantum, exp4_mlkem, exp5_pipelines

ap = argparse.ArgumentParser()
ap.add_argument("--quick", action="store_true", help="small run counts, for testing the set-up only")
ap.add_argument("--skip-rsa3072", action="store_true", help="skip the optional RSA-3072 benchmarks")
ap.add_argument("--only", default="", help="comma list of experiments to run, e.g. 1,2,4 (default: all)")
ap.add_argument("--no-analysis", action="store_true")
args = ap.parse_args()

S = common.Settings.make(quick=args.quick, include_rsa3072=not args.skip_rsa3072)
only = {x.strip() for x in args.only.split(",") if x.strip()}
want = lambda k: (not only) or (k in only)

print("Priority raised:", common.set_high_priority())
m = common.write_manifest(S)
print("CPU:", m["cpu"], "| RAM GB:", m["ram_gb"], "| OS:", m["os"])
print("Power plan:", m["power_plan"])
print("Settings:", S)
if args.quick:
    print("\n*** QUICK MODE: results are for testing only and must NOT be used in the report ***")
t0 = time.time()
if want("1"): exp1_rsa.run(S)
if want("2"): exp2_aes.run(S)
if want("3"): exp3_quantum.run(S)
if want("4"): exp4_mlkem.run(S)
if want("5"): exp5_pipelines.run(S)
print(f"\nExperiments finished in {time.time() - t0:.0f} s")
if not args.no_analysis:
    analyze.main()
