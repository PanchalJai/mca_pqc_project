# MCA project code: RSA, AES-GCM and ML-KEM benchmarks

Project: *Quantum computing and cybersecurity: Challenges to classical encryption and the development of
quantum-resistant data security systems* (Chaman Kumar, Amity University Online).

## What the code does

| File | Experiment |
|---|---|
| `src/exp1_rsa.py` | Experiment 1: RSA-2048 (and optional RSA-3072) with OAEP: key generation, encryption, decryption, sizes, correctness checks |
| `src/exp2_aes.py` | Experiment 2: AES-256-GCM for 1 KB, 10 KB, 100 KB and 1 MB messages, with tamper-detection checks |
| `src/exp3_quantum.py` | Experiment 3: classical SIMULATION of Shor's order finding (toy numbers 15 to 221) and Grover's search (2 to 16 qubits). It does not attack real keys |
| `src/exp4_mlkem.py` | Experiment 4: ML-KEM-768 and ML-KEM-1024 through the `cryptography` library (OpenSSL), cross-checked against the independent pure-Python `kyber-py`, plus a pure-Python reference timing for ML-KEM-512/768/1024 |
| `src/exp5_pipelines.py` | Experiment 5: RSA-OAEP + HKDF + AES-GCM versus ML-KEM-768 + HKDF + AES-GCM, in a "static key" and an "ephemeral key" scenario |
| `src/analyze.py` | Statistics (mean, SD, median, IQR, CV), bootstrap ratios, figures, `results/RESULTS_SUMMARY.md` |
| `run_all.py` | Runs everything |
| `check_setup.py` | Checks that your installation works |

## Folder structure

```
mca_pqc_project/
  README.md
  requirements.txt
  check_setup.py
  run_all.py
  analysis.ipynb        (optional notebook)
  src/                  (all code)
  results/              (CSV files, environment.json, RESULTS_SUMMARY.md are written here)
  figures/              (PNG charts are written here)
```

## Installation on Windows (PowerShell)

1. Install Python 3.12 (64-bit) from https://www.python.org/downloads/ and tick **Add python.exe to PATH**.
2. Unzip the project, open PowerShell in the project folder (Shift + right-click, "Open in Terminal").
3. Create and activate a virtual environment:

```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```
   If PowerShell blocks the script, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` first.

4. Install the dependencies and check the set-up:

```
python -m pip install --upgrade pip
pip install -r requirements.txt
python check_setup.py
```
   You should see `SETUP OK`. If `ML-KEM in cryptography NOT available` appears, run
   `pip install --upgrade cryptography` and check again.

## Running

```
python run_all.py --quick     # about 1 minute; tests that everything works. Do NOT use these numbers in the report.
python run_all.py             # full run for the report
```

Useful options: `--skip-rsa3072`, `--only 1,2,4` (run selected experiments), `--no-analysis`.
After a full run you can re-create only the tables and figures with `python -m src.analyze`.

## Before the full run (to get clean measurements)

* Plug in the laptop and set the Windows power mode to **Best performance**.
* Close browsers and other heavy applications, pause antivirus scans and Windows updates if possible.
* Do not use the computer during the run (the full run takes roughly 10 to 25 minutes, mostly RSA key generation).
* Run it **once for the report**. If you re-run, tell me, so the report states which run is used.

## What to send back

Send me the contents of `results/RESULTS_SUMMARY.md` (or the file itself) and the output printed in the terminal.
Also send the figures if you want them checked. The CSV files go in the Appendix.

## Notes on interpretation

* `cryptography` stores an ML-KEM private key as a 64-byte seed. The FIPS 203 decapsulation key is the expanded form (2,400 bytes for ML-KEM-768). Both numbers are recorded and labelled.
* The pure-Python `kyber-py` timings are an educational reference. They are not comparable in speed with OpenSSL, which is compiled code.
* Timings depend on your hardware, operating system and library versions. They are measurements of this setup only.
* Simulations in Experiment 3 use toy numbers and illustrate the mathematics. They prove nothing about real RSA or AES security.
