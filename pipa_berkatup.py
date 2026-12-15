#!/usr/bin/env python3
"""
Simulasi penurunan tekanan pada pipa horizontal berkatup.

Model: kontinuitas + Darcy-Weisbach + rugi minor katup, dengan faktor gesekan
dari persamaan Colebrook-White yang diselesaikan secara iteratif.
Hanya memakai pustaka standar Python 3 (tanpa instalasi tambahan).

Jalankan dari folder utama repo:
    python3 src/python/pipa_berkatup.py
Hasil: data/*.csv dan ringkasan di layar.
"""
import csv
import math
import os

# ---- Parameter (Tabel I) ----------------------------------------------------
RHO = 997.0        # densitas air 25 C (kg/m3)
MU = 8.90e-4       # viskositas dinamik (Pa.s)
D = 0.080          # diameter dalam pipa (m)
L = 12.0           # panjang segmen uji (m)
EPS_D = 5.75e-4    # kekasaran relatif eps/D (-)
G = 9.81           # percepatan gravitasi (m/s2)
A = math.pi * D ** 2 / 4.0

KL_LIST = (1.5, 4.0, 10.0)
KL_RUN = 0.5       # hambatan tetap jalur utama (Eksperimen II)


def reynolds(q_m3s):
    v = q_m3s / A
    return RHO * v * D / MU


def colebrook_white(re, eps_d=EPS_D, tol=1e-12, max_iter=100):
    """Faktor gesekan Darcy f. Tebakan awal: Haaland; lalu iterasi Colebrook-White."""
    inv = -1.8 * math.log10((eps_d / 3.7) ** 1.11 + 6.9 / re)
    f = 1.0 / inv ** 2
    n = 0
    for n in range(1, max_iter + 1):
        rhs = -2.0 * math.log10(eps_d / 3.7 + 2.51 / (re * math.sqrt(f)))
        f_next = 1.0 / rhs ** 2
        if abs(f_next - f) < tol:
            return f_next, n
        f = f_next
    return f, n


def rugi(q_ls, kl):
    """Kembalikan (Re, f, hL [m], dP [kPa]) untuk debit q_ls (L/s) dan koefisien kl."""
    q = q_ls * 1e-3
    v = q / A
    re = reynolds(q)
    f, _ = colebrook_white(re)
    h_l = (f * L / D + kl) * v ** 2 / (2.0 * G)
    d_p = RHO * G * h_l / 1000.0
    return re, f, h_l, d_p


def pembagian_debit(q_in_ls, kl_cab):
    """Pembagian debit jalur utama (run) dan cabang (Persamaan 7)."""
    re = reynolds(q_in_ls * 1e-3)
    f, _ = colebrook_white(re)
    rasio = math.sqrt((f * L / D + KL_RUN) / (f * L / D + kl_cab))  # Qcab/Qrun
    q_run = q_in_ls / (1.0 + rasio)
    return q_run, q_in_ls - q_run


def tulis_csv(path, header, rows):
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main():
    root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
    data_dir = os.path.normpath(os.path.join(root, "data"))
    os.makedirs(data_dir, exist_ok=True)

    # Eksperimen I: variasi debit (langkah 0,5 L/s, sama dengan skrip MATLAB)
    header = ["Q_Ls", "Re", "f"]
    header += ["dP_kPa_KL%.1f" % k for k in KL_LIST]
    header += ["hL_m_KL%.1f" % k for k in KL_LIST]
    rows = []
    q = 2.0
    while q <= 6.0 + 1e-9:
        re, f, _, _ = rugi(q, KL_LIST[0])
        dps = [rugi(q, k)[3] for k in KL_LIST]
        hls = [rugi(q, k)[2] for k in KL_LIST]
        rows.append([q, round(re, 1), "%.6f" % f] + ["%.6f" % x for x in dps]
                    + ["%.6f" % x for x in hls])
        q += 0.5
    tulis_csv(os.path.join(data_dir, "eksperimen1_variasi_debit.csv"), header, rows)

    # f vs Re (enam titik Re yang sama dengan skrip MATLAB)
    re_list = [35657, 48000, 60000, 75000, 95000, 106969]
    tulis_csv(os.path.join(data_dir, "faktor_gesekan_vs_re.csv"), ["Re", "f"],
              [[r, "%.6f" % colebrook_white(r)[0]] for r in re_list])

    # Eksperimen II: pembagian debit pada Qin = 4,0 L/s
    kl_cab = [1, 2, 3, 4, 5, 6, 8, 10, 12]
    rows2 = []
    for kc in kl_cab:
        qr, qc = pembagian_debit(4.0, kc)
        rows2.append([kc, "%.6f" % qr, "%.6f" % qc])
    tulis_csv(os.path.join(data_dir, "eksperimen2_pembagian_debit.csv"),
              ["KL_cab", "Q_run_Ls", "Q_cab_Ls"], rows2)

    # Ringkasan di layar (format Tabel II)
    print("Qin(L/s)   Re        f        dP[kPa] KL=1.5  KL=4.0  KL=10.0")
    for qq in (2.0, 3.0, 4.0, 5.0, 6.0):
        re, f, _, _ = rugi(qq, 1.5)
        dps = [rugi(qq, k)[3] for k in KL_LIST]
        print("%-9.1f %-9.0f %.5f  %s" % (qq, re, f, "  ".join("%.4f" % x for x in dps)))

    # Titik verifikasi manual: Qin = 4,0 L/s, KL = 4,0
    re, f, h_l, d_p = rugi(4.0, 4.0)
    _, iters = colebrook_white(re)
    print("\nTitik verifikasi (Qin = 4,0 L/s, KL = 4,0):")
    print("  v = %.5f m/s, Re = %.1f, f = %.5f (%d iterasi)" % (4e-3 / A / 1.0, re, f, iters))
    print("  hL = %.5f m, dP = %.4f kPa" % (h_l, d_p))
    print("\nCSV ditulis ke:", data_dir)


if __name__ == "__main__":
    main()
