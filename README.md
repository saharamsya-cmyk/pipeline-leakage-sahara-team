# Simulasi Pengaruh Diameter Kebocoran pada Sistem Perpipaan

Tugas besar Fisika Terapan, Teknik Instrumentasi, Fakultas Vokasi ITS.
Kode pendukung paper *Analisis Pengaruh Diameter Kebocoran terhadap Penurunan
Tekanan dan Perubahan Debit Aliran pada Sistem Perpipaan Menggunakan Persamaan
Bernoulli dan Simulasi Python*.

**Penulis:** Sahara (2042261005), Renalia Sahda Susanto (2042261020),
Pancer Kirana Condro Wilah (NRP: isi lengkap)

## Deskripsi singkat

Pipa air horizontal (D = 50 mm, L = 50 m) dengan satu lubang kebocoran di titik
tengah. Dua model dibandingkan:

| Model | Faktor gesekan | Penyelesaian |
|-------|----------------|--------------|
| Baseline | konstan, f = 0,02 | persamaan tertutup |
| Enhanced | Colebrook-White tiap segmen | iteratif + bisection |

Persamaan yang digunakan: kontinuitas (Qin = Qout + Qleak), Darcy-Weisbach,
dan debit orifice (Qleak = Cd * Aleak * sqrt(2(Pj - Patm)/rho)).

## Cara menjalankan

Butuh Python 3.8 atau lebih baru.

```bash
git clone <URL-REPO-ANDA>
cd <nama-repo>
pip install -r requirements.txt
python simulasi_kebocoran.py
```

Semua keluaran dibuat ulang otomatis di folder `output/`.

## Mengubah parameter

Buka `simulasi_kebocoran.py`, ubah bagian **KONFIGURASI** di bagian atas:

- `CONFIG`: rho, mu, D, L1, L2, Ps, Patm, f_base, Cd, eps, d
- `D_LEAK_MM`, `PS_KPA`, `D_PIPA_MM`, `EPS_UM`, `CD_LIST`: nilai variasi tiap eksperimen

Satuan: SI di dalam kode (m, Pa, kg/m3). Variasi diameter dan tekanan ditulis
dalam mm dan kPa, lalu dikonversi di dalam program.

## Struktur repositori

```
simulasi_kebocoran.py   program utama (fungsi baseline() dan enhanced())
requirements.txt        dependensi
output/                 hasil CSV dan grafik PNG
latex/                  naskah paper (main.tex, main.pdf) dan figures/
README.md
```

## Eksperimen dan keluaran

| Eksperimen | Variasi | Berkas keluaran |
|-----------|---------|-----------------|
| A | tekanan suplai 100-250 kPa | `eksperimen_A_tekanan_suplai.csv`, `grafik_A_Qleak.png` |
| B | diameter pipa 40-70 mm | `eksperimen_B_diameter_pipa.csv`, `grafik_B_Qout.png` |
| C | diameter kebocoran 0-5 mm | `eksperimen_C_diameter_kebocoran.csv`, `grafik_C_*.png` |
| D | kekasaran 0, 5, 50 um | `eksperimen_D_kekasaran.csv` |
| E | koefisien debit 0,60-0,85 | `eksperimen_E_koefisien_debit.csv`, `grafik_E_Qleak.png` |
| Verifikasi | manual vs program (d = 3 mm) | `verifikasi_manual_vs_program.csv` |

## Verifikasi

Program mencetak tiga pemeriksaan saat dijalankan:

1. Perbandingan hitungan manual (d = 3 mm, baseline) dengan hasil program beserta galat persen.
2. Residual kontinuitas: Qin - Qout - Qleak.
3. Residual neraca tekanan: Ps - dP1 - Pj.

Hasil acuan (d = 5 mm): baseline Qleak = 0,17048 L/s, Qout = 8,69536 L/s,
Pj = 98,05860 kPa; enhanced (eps = 50 um) Qleak = 0,17049 L/s,
Qout = 8,49876 L/s, Pj = 98,06911 kPa.

## Batasan

- Aliran tunak, tak termampatkan, pipa horizontal, satu lubang dengan luas tetap.
- Kehilangan minor, transien, pompa, dan katup tidak dimodelkan.
- Material pipa belum ditentukan, sehingga kekasaran hanya skenario sensitivitas.
- Zona transisi (Re 2300-4000) memakai interpolasi linier sebagai perkiraan
  (pada kasus yang diuji Re selalu di atas 4000).
- Hasil adalah prediksi model, **belum divalidasi** dengan data laboratorium atau lapangan.

## Lisensi

MIT (atau sesuaikan).
