"""
Simulasi kebocoran pipa horizontal (satu lubang di titik tengah).

Model baseline : faktor gesekan Darcy f dan koefisien debit Cd konstan
                 (solusi tertutup).
Model enhanced : faktor gesekan tiap segmen dari Colebrook-White
                 (iteratif) + akar persamaan dengan metode bisection.

Jalankan:  python simulasi_kebocoran.py
Keluaran : folder output/ berisi CSV dan grafik PNG.
Semua parameter diubah pada bagian KONFIGURASI di bawah.
"""
import math
import os
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# ============================ KONFIGURASI ============================
CONFIG = {
    "rho": 1000.0,       # massa jenis air [kg/m3]
    "mu": 0.001,         # viskositas dinamis [Pa.s]
    "D": 0.05,           # diameter dalam pipa [m]
    "L1": 25.0,          # panjang segmen 1 [m]
    "L2": 25.0,          # panjang segmen 2 [m]
    "Ps": 200_000.0,     # tekanan suplai gauge [Pa]
    "Patm": 0.0,         # tekanan luar gauge [Pa]
    "f_base": 0.02,      # faktor gesekan baseline
    "Cd": 0.62,          # koefisien debit
    "eps": 50e-6,        # kekasaran absolut skenario enhanced [m]
    "d": 0.003,          # diameter kebocoran default [m]
}
D_LEAK_MM = [0, 1, 2, 3, 4, 5]          # Eksperimen C
PS_KPA = [100, 150, 200, 250]           # Eksperimen A
D_PIPA_MM = [40, 50, 60, 70]            # Eksperimen B
EPS_UM = [0, 5, 50]                     # Eksperimen D
CD_LIST = [0.60, 0.62, 0.67, 0.75, 0.85]  # Eksperimen E
OUT_DIR = "output"
# =====================================================================


def luas(diam):
    return math.pi * diam ** 2 / 4.0


# ------------------------------ BASELINE ------------------------------
def baseline(c, d=None):
    d = c["d"] if d is None else d
    Ap, Al = luas(c["D"]), luas(d)
    K1 = c["f_base"] * c["L1"] * c["rho"] / (2 * c["D"] * Ap ** 2)
    K2 = c["f_base"] * c["L2"] * c["rho"] / (2 * c["D"] * Ap ** 2)
    alpha = c["Cd"] * Al * math.sqrt(2 * K2 / c["rho"])
    Qout = math.sqrt((c["Ps"] - c["Patm"]) / (K1 * (1 + alpha) ** 2 + K2))
    Qleak = alpha * Qout
    Qin = Qout + Qleak
    Pj = c["Patm"] + K2 * Qout ** 2
    Re = c["rho"] * (Qout / Ap) * c["D"] / c["mu"]
    return {"Qin": Qin, "Qout": Qout, "Qleak": Qleak, "Pj": Pj, "Re": Re}


# ------------------------------ ENHANCED ------------------------------
def colebrook(Re, eps, D, tol=1e-12, itmax=200):
    """Faktor gesekan turbulen (Colebrook-White), iterasi titik tetap."""
    f = 0.02
    for _ in range(itmax):
        rhs = -2 * math.log10(eps / (3.7 * D) + 2.51 / (Re * math.sqrt(f)))
        f_new = 1.0 / rhs ** 2
        if abs(f_new - f) < tol:
            return f_new
        f = f_new
    return f


def faktor_gesekan(Re, eps, D):
    """Laminar f=64/Re (Re<2300), turbulen Colebrook (Re>4000),
    transisi 2300-4000: interpolasi linier (perkiraan, bukan hasil eksak)."""
    if Re <= 0:
        return 0.0
    if Re < 2300:
        return 64.0 / Re
    if Re > 4000:
        return colebrook(Re, eps, D)
    f_lam = 64.0 / 2300
    f_tur = colebrook(4000, eps, D)
    return f_lam + (f_tur - f_lam) * (Re - 2300) / (4000 - 2300)


def enhanced(c, d=None, eps=None, tol=1e-15):
    d = c["d"] if d is None else d
    eps = c["eps"] if eps is None else eps
    D, rho, mu = c["D"], c["rho"], c["mu"]
    Ap, Al = luas(D), luas(d)

    def hitung(Qout):
        v2 = Qout / Ap
        Re2 = rho * v2 * D / mu
        f2 = faktor_gesekan(Re2, eps, D)
        dP2 = f2 * c["L2"] / D * rho * v2 ** 2 / 2
        Pj = c["Patm"] + dP2
        Qleak = c["Cd"] * Al * math.sqrt(2 * max(Pj - c["Patm"], 0) / rho)
        Qin = Qout + Qleak
        v1 = Qin / Ap
        Re1 = rho * v1 * D / mu
        f1 = faktor_gesekan(Re1, eps, D)
        dP1 = f1 * c["L1"] / D * rho * v1 ** 2 / 2
        return Pj, Qleak, Qin, dP1, Re1, Re2, f1, f2

    def F(Qout):
        Pj, _, _, dP1, *_ = hitung(Qout)
        return c["Ps"] - Pj - dP1

    lo, hi = 0.0, 1.0
    for _ in range(300):
        mid = 0.5 * (lo + hi)
        if F(mid) > 0:
            lo = mid
        else:
            hi = mid
        if hi - lo < tol:
            break
    Qout = 0.5 * (lo + hi)
    Pj, Qleak, Qin, dP1, Re1, Re2, f1, f2 = hitung(Qout)
    return {"Qin": Qin, "Qout": Qout, "Qleak": Qleak, "Pj": Pj,
            "Re1": Re1, "Re2": Re2, "f1": f1, "f2": f2,
            "res_kontinuitas": Qin - Qout - Qleak,
            "res_tekanan": c["Ps"] - dP1 - Pj}


# ------------------------------ UTILITAS ------------------------------
def simpan_csv(nama, baris):
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, nama)
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(baris[0].keys()))
        w.writeheader()
        w.writerows(baris)
    return path


def simpan_grafik(nama, x, ys, xlabel, ylabel, judul):
    os.makedirs(OUT_DIR, exist_ok=True)
    plt.figure(figsize=(6, 4))
    for label, y in ys:
        plt.plot(x, y, marker="o", label=label)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.title(judul)
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, nama), dpi=200)
    plt.close()


def ubah(c, **kw):
    n = dict(c)
    n.update(kw)
    return n


# ------------------------------ EKSPERIMEN ------------------------------
def main():
    c = CONFIG
    res_k, res_p = [], []

    # C: diameter kebocoran (baseline vs enhanced)
    rows = []
    for dmm in D_LEAK_MM:
        b = baseline(c, dmm / 1000)
        e = enhanced(c, dmm / 1000)
        res_k.append(abs(e["res_kontinuitas"]))
        res_p.append(abs(e["res_tekanan"]))
        rows.append({
            "d_mm": dmm,
            "Qleak_base_Ls": b["Qleak"] * 1e3, "Qleak_enh_Ls": e["Qleak"] * 1e3,
            "Qout_base_Ls": b["Qout"] * 1e3, "Qout_enh_Ls": e["Qout"] * 1e3,
            "Qin_base_Ls": b["Qin"] * 1e3, "Qin_enh_Ls": e["Qin"] * 1e3,
            "Pj_base_kPa": b["Pj"] / 1e3, "Pj_enh_kPa": e["Pj"] / 1e3,
            "Re_base": b["Re"], "f1_enh": e["f1"], "f2_enh": e["f2"]})
    simpan_csv("eksperimen_C_diameter_kebocoran.csv", rows)
    x = D_LEAK_MM
    simpan_grafik("grafik_C_Qleak.png", x,
                  [("Baseline", [r["Qleak_base_Ls"] for r in rows]),
                   ("Enhanced", [r["Qleak_enh_Ls"] for r in rows])],
                  "Diameter kebocoran (mm)", "Debit kebocoran (L/s)",
                  "Debit kebocoran vs diameter lubang")
    simpan_grafik("grafik_C_Pj.png", x,
                  [("Baseline", [r["Pj_base_kPa"] for r in rows]),
                   ("Enhanced", [r["Pj_enh_kPa"] for r in rows])],
                  "Diameter kebocoran (mm)", "Tekanan lokal (kPa gauge)",
                  "Tekanan di titik kebocoran")
    simpan_grafik("grafik_C_Qout.png", x,
                  [("Baseline", [r["Qout_base_Ls"] for r in rows]),
                   ("Enhanced", [r["Qout_enh_Ls"] for r in rows])],
                  "Diameter kebocoran (mm)", "Debit outlet (L/s)",
                  "Debit outlet vs diameter lubang")

    # A: tekanan suplai
    rows = []
    for ps in PS_KPA:
        e = enhanced(ubah(c, Ps=ps * 1e3))
        res_k.append(abs(e["res_kontinuitas"])); res_p.append(abs(e["res_tekanan"]))
        rows.append({"Ps_kPa": ps, "Qleak_Ls": e["Qleak"] * 1e3,
                     "Qout_Ls": e["Qout"] * 1e3, "Pj_kPa": e["Pj"] / 1e3})
    simpan_csv("eksperimen_A_tekanan_suplai.csv", rows)
    simpan_grafik("grafik_A_Qleak.png", PS_KPA,
                  [("Qleak", [r["Qleak_Ls"] for r in rows])],
                  "Tekanan suplai (kPa)", "Debit kebocoran (L/s)",
                  "Pengaruh tekanan suplai (d = 3 mm)")

    # B: diameter pipa
    rows = []
    for dp in D_PIPA_MM:
        e = enhanced(ubah(c, D=dp / 1000))
        res_k.append(abs(e["res_kontinuitas"])); res_p.append(abs(e["res_tekanan"]))
        rows.append({"D_pipa_mm": dp, "Qleak_Ls": e["Qleak"] * 1e3,
                     "Qout_Ls": e["Qout"] * 1e3, "Pj_kPa": e["Pj"] / 1e3})
    simpan_csv("eksperimen_B_diameter_pipa.csv", rows)
    simpan_grafik("grafik_B_Qout.png", D_PIPA_MM,
                  [("Qout", [r["Qout_Ls"] for r in rows])],
                  "Diameter pipa (mm)", "Debit outlet (L/s)",
                  "Pengaruh diameter pipa (d = 3 mm)")

    # D: kekasaran
    rows = []
    for eu in EPS_UM:
        e = enhanced(c, eps=eu * 1e-6)
        res_k.append(abs(e["res_kontinuitas"])); res_p.append(abs(e["res_tekanan"]))
        rows.append({"eps_um": eu, "f1": e["f1"], "f2": e["f2"],
                     "Qout_Ls": e["Qout"] * 1e3, "Qleak_Ls": e["Qleak"] * 1e3,
                     "Pj_kPa": e["Pj"] / 1e3})
    simpan_csv("eksperimen_D_kekasaran.csv", rows)

    # E: koefisien debit (d = 5 mm)
    rows = []
    for cd in CD_LIST:
        e = enhanced(ubah(c, Cd=cd), d=0.005)
        res_k.append(abs(e["res_kontinuitas"])); res_p.append(abs(e["res_tekanan"]))
        rows.append({"Cd": cd, "Qleak_Ls": e["Qleak"] * 1e3,
                     "Qout_Ls": e["Qout"] * 1e3, "Pj_kPa": e["Pj"] / 1e3})
    simpan_csv("eksperimen_E_koefisien_debit.csv", rows)
    simpan_grafik("grafik_E_Qleak.png", CD_LIST,
                  [("Qleak", [r["Qleak_Ls"] for r in rows])],
                  "Koefisien debit Cd", "Debit kebocoran (L/s)",
                  "Pengaruh Cd (d = 5 mm)")

    # Verifikasi: perbandingan angka manual (paper) vs program, d = 3 mm
    manual = {"Qout_Ls": 8.75008, "Qleak_Ls": 0.06176, "Qin_Ls": 8.81184,
              "Pj_kPa": 99.29667}
    b = baseline(c, 0.003)
    prog = {"Qout_Ls": b["Qout"] * 1e3, "Qleak_Ls": b["Qleak"] * 1e3,
            "Qin_Ls": b["Qin"] * 1e3, "Pj_kPa": b["Pj"] / 1e3}
    rows = []
    for k in manual:
        rows.append({"besaran": k, "manual": manual[k], "program": prog[k],
                     "galat_persen": abs(prog[k] - manual[k]) / manual[k] * 100})
    simpan_csv("verifikasi_manual_vs_program.csv", rows)

    # Ringkasan layar
    print("=== Verifikasi manual vs program (baseline, d = 3 mm) ===")
    for r in rows:
        print(f"{r['besaran']:10s} manual={r['manual']:.5f} "
              f"program={r['program']:.5f} galat={r['galat_persen']:.4f}%")
    print(f"\nResidual maks kontinuitas : {max(res_k):.3e} m3/s")
    print(f"Residual maks neraca tekanan: {max(res_p):.3e} Pa")
    b5, e5 = baseline(c, 0.005), enhanced(c, 0.005)
    print("\n=== d = 5 mm ===")
    print(f"Baseline : Qleak={b5['Qleak']*1e3:.5f} Qout={b5['Qout']*1e3:.5f} "
          f"Pj={b5['Pj']/1e3:.5f}")
    print(f"Enhanced : Qleak={e5['Qleak']*1e3:.5f} Qout={e5['Qout']*1e3:.5f} "
          f"Pj={e5['Pj']/1e3:.5f}")
    print(f"\nKeluaran disimpan di folder '{OUT_DIR}/'.")


if __name__ == "__main__":
    main()
