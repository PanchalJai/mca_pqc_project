# Results summary (auto-generated)

## Environment

```
{
  "timestamp_local": "2026-12-17T22:46:05",
  "os": "Windows 11 (10.0.26300)",
  "machine": "AMD64",
  "cpu": "11th Gen Intel(R) Core(TM) i5-11300H @ 3.10GHz",
  "cpu_logical_cores": 8,
  "cpu_physical_cores": 4,
  "ram_gb": 7.8,
  "power_plan": "Power Scheme GUID: 381b4222-f694-41f0-9685-ff5bb260df2e  (Balanced)",
  "on_battery": true,
  "python": "3.13.3 (tags/v3.13.3:6280bb5, Apr  8 2025, 14:47:33) [MSC v.1943 64 bit (AMD64)]",
  "python_implementation": "CPython",
  "openssl_in_cryptography": "OpenSSL 4.1.1 1 Dec 2026",
  "packages": {
    "cryptography": "51.0.1",
    "kyber-py": "1.2.0",
    "numpy": "2.5.5",
    "pandas": "3.1.2",
    "matplotlib": "3.11.2",
    "psutil": "7.2.2"
  }
}
```

Settings: `{"quick": false, "include_rsa3072": true, "n_fast": 1000, "n_rsa2048_keygen": 100, "n_rsa3072_keygen": 30, "n_pipeline": 1000, "n_pure_python": 50, "warmup": 50, "warmup_keygen": 3, "n_shor_trials": 200, "seed": 12345}`

## Correctness checks

32 of 32 checks passed.

| experiment | test | passed |
|---|---|---|
| exp1 | RSA-2048 OAEP round trip (1000 random 32-byte messages) | True |
| exp1 | RSA-2048 maximum OAEP plaintext = 190 bytes accepted, 191 rejected | True |
| exp1 | RSA-2048 decryption with the wrong private key is rejected | True |
| exp1 | RSA-3072 OAEP round trip (1000 random 32-byte messages) | True |
| exp1 | RSA-3072 maximum OAEP plaintext = 318 bytes accepted, 319 rejected | True |
| exp1 | RSA-3072 decryption with the wrong private key is rejected | True |
| exp2 | AES-256-GCM round trip, 1024 bytes | True |
| exp2 | AES-256-GCM round trip, 10240 bytes | True |
| exp2 | AES-256-GCM round trip, 102400 bytes | True |
| exp2 | AES-256-GCM round trip, 1048576 bytes | True |
| exp2 | modified ciphertext is rejected (InvalidTag) | True |
| exp2 | modified associated data is rejected | True |
| exp2 | wrong nonce is rejected | True |
| exp2 | wrong key is rejected | True |
| exp4 | ML-KEM-768: shared secrets identical on both sides (1000 exchanges) | True |
| exp4 | ML-KEM-768: tampered ciphertext gives a different secret (implicit rejection, no exception) | True |
| exp4 | ML-KEM-768: public key survives export and re-import | True |
| exp4 | ML-KEM-768: key derived from the same seed by kyber-py has the same public key | True |
| exp4 | ML-KEM-768: kyber-py decapsulates an OpenSSL ciphertext to the same secret | True |
| exp4 | ML-KEM-768: OpenSSL decapsulates a kyber-py ciphertext to the same secret | True |
| exp4 | ML-KEM-768: sizes match FIPS 203 (ek 1184, dk 2400, ct 1088) | True |
| exp4 | ML-KEM-1024: shared secrets identical on both sides (1000 exchanges) | True |
| exp4 | ML-KEM-1024: tampered ciphertext gives a different secret (implicit rejection, no exception) | True |
| exp4 | ML-KEM-1024: public key survives export and re-import | True |
| exp4 | ML-KEM-1024: key derived from the same seed by kyber-py has the same public key | True |
| exp4 | ML-KEM-1024: kyber-py decapsulates an OpenSSL ciphertext to the same secret | True |
| exp4 | ML-KEM-1024: OpenSSL decapsulates a kyber-py ciphertext to the same secret | True |
| exp4 | ML-KEM-1024: sizes match FIPS 203 (ek 1568, dk 3168, ct 1568) | True |
| exp4 | ML-KEM-512 (kyber-py): round trip and FIPS 203 sizes | True |
| exp4 | ML-KEM-768 (kyber-py): round trip and FIPS 203 sizes | True |
| exp4 | ML-KEM-1024 (kyber-py): round trip and FIPS 203 sizes | True |
| exp5 | all sessions: decrypted message identical and both session keys equal (16000 sessions) | True |

## Primitive timings (microseconds)

| algorithm | parameter | operation | message_bytes | n | mean | sd | median | min | max | iqr | cv_pct |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AES-GCM | AES-256 | decryption | 1024 | 1000 | 1.87 | 1.39 | 1.80 | 1.00 | 30.40 | 0.40 | 74.40 |
| AES-GCM | AES-256 | decryption | 10240 | 1000 | 4.40 | 3.47 | 4.00 | 2.50 | 41.60 | 1.20 | 78.80 |
| AES-GCM | AES-256 | decryption | 102400 | 1000 | 32.72 | 7.31 | 31.60 | 25.30 | 170.40 | 0.80 | 22.30 |
| AES-GCM | AES-256 | decryption | 1048576 | 1000 | 546.50 | 136.65 | 513.95 | 390.50 | 1201.70 | 163.00 | 25.00 |
| AES-GCM | AES-256 | encryption | 1024 | 1000 | 2.37 | 6.04 | 2.00 | 1.00 | 187.90 | 1.50 | 255.30 |
| AES-GCM | AES-256 | encryption | 10240 | 1000 | 3.96 | 2.23 | 3.50 | 2.20 | 59.90 | 1.20 | 56.20 |
| AES-GCM | AES-256 | encryption | 102400 | 1000 | 30.67 | 6.66 | 30.40 | 26.20 | 216.90 | 0.50 | 21.70 |
| AES-GCM | AES-256 | encryption | 1048576 | 1000 | 620.78 | 170.42 | 593.30 | 397.00 | 2796.70 | 224.08 | 27.50 |
| AES-GCM | AES-256 | key_generation | 32 | 1000 | 1.43 | 0.31 | 1.40 | 1.10 | 7.90 | 0.20 | 21.60 |
| ML-KEM | ML-KEM-1024 | decapsulation | 0 | 1000 | 145.78 | 53.84 | 114.40 | 100.20 | 510.70 | 86.02 | 36.90 |
| ML-KEM | ML-KEM-1024 | encapsulation | 0 | 1000 | 70.97 | 7.94 | 68.40 | 67.80 | 137.00 | 0.73 | 11.20 |
| ML-KEM | ML-KEM-1024 | key_generation | 0 | 1000 | 336.51 | 62.89 | 313.00 | 305.20 | 938.70 | 14.80 | 18.70 |
| ML-KEM | ML-KEM-768 | decapsulation | 0 | 1000 | 82.55 | 25.10 | 76.30 | 75.50 | 775.50 | 3.30 | 30.40 |
| ML-KEM | ML-KEM-768 | encapsulation | 0 | 1000 | 75.67 | 23.97 | 72.25 | 50.20 | 225.10 | 45.00 | 31.70 |
| ML-KEM | ML-KEM-768 | key_generation | 0 | 1000 | 244.21 | 45.99 | 223.20 | 216.40 | 954.00 | 20.83 | 18.80 |
| ML-KEM (pure Python, kyber-py) | ML-KEM-1024 | decapsulation | 0 | 50 | 9468.92 | 1354.86 | 9027.60 | 8460.40 | 15126.20 | 815.50 | 14.30 |
| ML-KEM (pure Python, kyber-py) | ML-KEM-1024 | encapsulation | 0 | 50 | 7565.89 | 2217.96 | 6677.20 | 6499.60 | 18499.20 | 801.20 | 29.30 |
| ML-KEM (pure Python, kyber-py) | ML-KEM-1024 | key_generation | 0 | 50 | 6568.55 | 1662.59 | 6555.90 | 5075.60 | 14678.80 | 1454.90 | 25.30 |
| ML-KEM (pure Python, kyber-py) | ML-KEM-512 | decapsulation | 0 | 50 | 4471.33 | 798.54 | 4147.45 | 4045.10 | 7544.40 | 197.02 | 17.90 |
| ML-KEM (pure Python, kyber-py) | ML-KEM-512 | encapsulation | 0 | 50 | 3075.19 | 400.58 | 2931.85 | 2869.50 | 4991.90 | 89.97 | 13.00 |
| ML-KEM (pure Python, kyber-py) | ML-KEM-512 | key_generation | 0 | 50 | 2372.71 | 516.46 | 2176.15 | 1923.80 | 4288.40 | 686.70 | 21.80 |
| ML-KEM (pure Python, kyber-py) | ML-KEM-768 | decapsulation | 0 | 50 | 7956.58 | 2472.76 | 6861.70 | 6137.80 | 18442.00 | 2385.68 | 31.10 |
| ML-KEM (pure Python, kyber-py) | ML-KEM-768 | encapsulation | 0 | 50 | 5689.93 | 1172.11 | 5761.80 | 4521.90 | 9262.80 | 1492.00 | 20.60 |
| ML-KEM (pure Python, kyber-py) | ML-KEM-768 | key_generation | 0 | 50 | 4210.40 | 1163.80 | 3648.55 | 3307.70 | 8059.20 | 1503.38 | 27.60 |
| RSA-OAEP | RSA-2048 | decryption | 32 | 1000 | 353.78 | 101.21 | 312.00 | 310.40 | 1170.50 | 9.35 | 28.60 |
| RSA-OAEP | RSA-2048 | encryption | 32 | 1000 | 44.16 | 16.61 | 41.40 | 29.00 | 130.00 | 17.90 | 37.60 |
| RSA-OAEP | RSA-2048 | key_generation | 0 | 100 | 59824.34 | 33765.80 | 51912.80 | 14563.20 | 146195.30 | 48553.67 | 56.40 |
| RSA-OAEP | RSA-3072 | decryption | 32 | 1000 | 943.99 | 224.71 | 855.10 | 844.80 | 2747.10 | 38.27 | 23.80 |
| RSA-OAEP | RSA-3072 | encryption | 32 | 1000 | 58.80 | 11.05 | 53.20 | 50.90 | 180.10 | 12.82 | 18.80 |
| RSA-OAEP | RSA-3072 | key_generation | 0 | 30 | 213733.82 | 137610.52 | 172747.70 | 40449.80 | 581826.10 | 203909.15 | 64.40 |

## Sizes (bytes)

| parameter | ciphertext | private_key | private_key_as_stored_by_library | private_key_expanded_FIPS203 | public_key | shared_secret |
|---|---|---|---|---|---|---|
| ML-KEM-1024 | 1568 |  | 64 | 3168 | 1568 | 32 |
| ML-KEM-768 | 1088 |  | 64 | 2400 | 1184 | 32 |
| RSA-2048 | 256 | 1216 |  |  | 294 |  |
| RSA-3072 | 384 | 1793 |  |  | 422 |  |

## Pipeline total time per session (microseconds)

| scenario | message_bytes | pipeline | n | mean | sd | median | min | max | iqr | cv_pct |
|---|---|---|---|---|---|---|---|---|---|---|
| ephemeral | 1024 | ML-KEM-768 + AES-256-GCM | 1000 | 916.75 | 622.87 | 534.05 | 370.40 | 2862.10 | 983.53 | 67.90 |
| ephemeral | 1024 | RSA-2048 + AES-256-GCM | 1000 | 109853.92 | 102732.20 | 70239.10 | 9843.30 | 844515.70 | 101095.92 | 93.50 |
| ephemeral | 10240 | ML-KEM-768 + AES-256-GCM | 1000 | 441.24 | 91.39 | 416.60 | 370.80 | 900.10 | 45.82 | 20.70 |
| ephemeral | 10240 | RSA-2048 + AES-256-GCM | 1000 | 57314.85 | 33121.38 | 48646.00 | 10699.30 | 193855.90 | 42265.98 | 57.80 |
| ephemeral | 102400 | ML-KEM-768 + AES-256-GCM | 1000 | 493.23 | 201.98 | 436.10 | 392.80 | 2978.10 | 56.45 | 40.90 |
| ephemeral | 102400 | RSA-2048 + AES-256-GCM | 1000 | 57986.03 | 38607.08 | 47925.35 | 9603.10 | 388677.50 | 42168.90 | 66.60 |
| ephemeral | 1048576 | ML-KEM-768 + AES-256-GCM | 1000 | 2420.14 | 1413.52 | 1741.85 | 845.10 | 17701.00 | 2496.88 | 58.40 |
| ephemeral | 1048576 | RSA-2048 + AES-256-GCM | 1000 | 108760.64 | 87398.14 | 82523.70 | 10442.10 | 602367.80 | 96868.10 | 80.40 |
| static | 1024 | ML-KEM-768 + AES-256-GCM | 1000 | 161.37 | 31.33 | 150.50 | 143.30 | 500.80 | 3.80 | 19.40 |
| static | 1024 | RSA-2048 + AES-256-GCM | 1000 | 409.21 | 109.87 | 368.10 | 354.70 | 1336.60 | 8.82 | 26.80 |
| static | 10240 | ML-KEM-768 + AES-256-GCM | 1000 | 161.80 | 27.84 | 153.00 | 146.70 | 488.70 | 3.40 | 17.20 |
| static | 10240 | RSA-2048 + AES-256-GCM | 1000 | 408.00 | 105.93 | 372.30 | 358.30 | 1281.50 | 8.00 | 26.00 |
| static | 102400 | ML-KEM-768 + AES-256-GCM | 1000 | 210.05 | 59.24 | 178.15 | 168.00 | 443.70 | 56.12 | 28.20 |
| static | 102400 | RSA-2048 + AES-256-GCM | 1000 | 493.62 | 174.80 | 402.20 | 379.40 | 2478.20 | 163.88 | 35.40 |
| static | 1048576 | ML-KEM-768 + AES-256-GCM | 1000 | 929.64 | 146.64 | 887.10 | 768.40 | 1792.50 | 94.40 | 15.80 |
| static | 1048576 | RSA-2048 + AES-256-GCM | 1000 | 1205.25 | 206.60 | 1130.30 | 995.00 | 2553.00 | 130.33 | 17.10 |

## RSA / ML-KEM time ratios with 95% bootstrap intervals

| scenario | message_bytes | statistic | ratio_RSA_over_MLKEM | ci95_low | ci95_high |
|---|---|---|---|---|---|
| ephemeral | 1024 | mean | 119.830 | 111.490 | 128.794 |
| ephemeral | 1024 | median | 131.522 | 114.105 | 152.820 |
| ephemeral | 10240 | mean | 129.894 | 124.982 | 134.737 |
| ephemeral | 10240 | median | 116.769 | 112.408 | 123.148 |
| ephemeral | 102400 | mean | 117.565 | 112.097 | 123.200 |
| ephemeral | 102400 | median | 109.895 | 105.067 | 116.695 |
| ephemeral | 1048576 | mean | 44.940 | 42.242 | 47.906 |
| ephemeral | 1048576 | median | 47.377 | 40.851 | 53.838 |
| static | 1024 | mean | 2.536 | 2.487 | 2.589 |
| static | 1024 | median | 2.446 | 2.444 | 2.450 |
| static | 10240 | mean | 2.522 | 2.475 | 2.572 |
| static | 10240 | median | 2.433 | 2.431 | 2.437 |
| static | 102400 | mean | 2.350 | 2.287 | 2.419 |
| static | 102400 | median | 2.258 | 2.232 | 2.287 |
| static | 1048576 | mean | 1.296 | 1.278 | 1.315 |
| static | 1048576 | median | 1.274 | 1.268 | 1.282 |

## Shor simulation

| N | a | true_order | counting_qubits | work_qubits | trials | order_found_rate | factor_success_rate | example_factors |
|---|---|---|---|---|---|---|---|---|
| 15 | 7 | 4 | 8 | 4 | 200 | 0.7350 | 0.7350 | (3, 5) |
| 21 | 2 | 6 | 10 | 5 | 200 | 0.8200 | 0.8200 | (7, 3) |
| 35 | 3 | 12 | 12 | 6 | 200 | 0.8450 | 0.8450 | (7, 5) |
| 77 | 2 | 30 | 14 | 7 | 200 | 0.7400 | 0.7400 | (7, 11) |
| 91 | 2 | 12 | 14 | 7 | 200 | 0.8450 | 0.8450 | (7, 13) |
| 143 | 2 | 60 | 16 | 8 | 200 | 0.6000 | 0.6000 | (11, 13) |
| 221 | 2 | 24 | 16 | 8 | 200 | 0.7400 | 0.7400 | (13, 17) |

## Grover simulation

| qubits | N | grover_iterations | success_probability | classical_expected_queries |
|---|---|---|---|---|
| 2.0000 | 4.0000 | 1.0000 | 1.0000 | 2.5000 |
| 3.0000 | 8.0000 | 2.0000 | 0.9453 | 4.5000 |
| 4.0000 | 16.0000 | 3.0000 | 0.9613 | 8.5000 |
| 5.0000 | 32.0000 | 4.0000 | 0.9992 | 16.5000 |
| 6.0000 | 64.0000 | 6.0000 | 0.9966 | 32.5000 |
| 7.0000 | 128.0000 | 8.0000 | 0.9956 | 64.5000 |
| 8.0000 | 256.0000 | 12.0000 | 0.9999 | 128.5000 |
| 9.0000 | 512.0000 | 17.0000 | 0.9994 | 256.5000 |
| 10.0000 | 1024.0000 | 25.0000 | 0.9995 | 512.5000 |
| 11.0000 | 2048.0000 | 35.0000 | 1.0000 | 1024.5000 |
| 12.0000 | 4096.0000 | 50.0000 | 0.9999 | 2048.5000 |
| 13.0000 | 8192.0000 | 71.0000 | 0.9999 | 4096.5000 |
| 14.0000 | 16384.0000 | 100.0000 | 1.0000 | 8192.5000 |
| 15.0000 | 32768.0000 | 142.0000 | 1.0000 | 16384.5000 |
| 16.0000 | 65536.0000 | 201.0000 | 1.0000 | 32768.5000 |

## Theoretical search cost

| key_bits | classical_log2_trials | grover_log2_iterations | note |
|---|---|---|---|
| 128 | 128 | 63.6500 | theoretical: iterations only, excludes the cost of the AES circuit per iteration |
| 192 | 192 | 95.6500 | theoretical: iterations only, excludes the cost of the AES circuit per iteration |
| 256 | 256 | 127.6500 | theoretical: iterations only, excludes the cost of the AES circuit per iteration |
