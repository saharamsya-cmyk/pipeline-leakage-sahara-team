# Analisis Penurunan Tekanan pada Sistem Pipa Berkatup

Simulasi numerik penurunan tekanan (ΔP) dan rugi head total (h<sub>L</sub>) pada pipa air horizontal berkatup, dengan variasi debit masuk (Q<sub>in</sub>) dan koefisien kerugian lokal katup (K<sub>L</sub>). Dikerjakan dengan Python dan MATLAB, lalu grafiknya dibuat dengan Gnuplot.

**Penulis:** Muhammad Daffa Arif Rahmallah dan Raisya Alifya Widyaningrum
Departemen Teknik Instrumentasi, Fakultas Vokasi, Institut Teknologi Sepuluh Nopember (ITS), Surabaya.

## Model singkat

| Persamaan | Bentuk |
|---|---|
| Kontinuitas | v = 4Q / (πD²) |
| Bilangan Reynolds | Re = ρvD / μ |
| Faktor gesekan (Colebrook–White, iteratif) | 1/√f = −2 log₁₀( (ε/D)/3,7 + 2,51 / (Re√f) ) |
| Rugi head total | h<sub>L</sub> = ( f·L/D + K<sub>L</sub> ) · v² / 2g |
| Penurunan tekanan | ΔP = ρ · g · h<sub>L</sub> |
| Pembagian debit cabang | Q<sub>cab</sub>/Q<sub>run</sub> = √( (f·L/D + K<sub>L,run</sub>) / (f·L/D + K<sub>L,cab</sub>) ) |

Asumsi: aliran tunak, fluida Newtonian inkompresibel, suhu konstan 25 °C, pipa horizontal, rezim turbulen (Re > 4000), tanpa kavitasi dan tanpa transien.

**Parameter:** ρ = 997 kg/m³, μ = 8,90×10⁻⁴ Pa·s, D = 0,080 m, L = 12,0 m, ε/D = 5,75×10⁻⁴, g = 9,81 m/s².

## Struktur repo

```
.
├── src/
│   ├── python/pipa_berkatup.py       # perhitungan utama, menghasilkan file CSV di data/
│   ├── matlab/                       # skrip MATLAB untuk Gambar 1-4
│   └── gnuplot/                      # skrip Gnuplot (membaca data/*.csv)
├── data/                             # hasil simulasi (CSV)
├── figures/                          # gambar hasil (fig1-4 dari MATLAB)
└── paper/                            # naskah makalah (main.tex dan PDF)
```

## Cara menjalankan

**Python 3** (tanpa pustaka tambahan), dari folder utama repo:

```bash
python3 src/python/pipa_berkatup.py
```

Hasilnya masuk ke `data/` dan ringkasannya tampil di layar.

**MATLAB:** buka dan jalankan skrip di `src/matlab/` satu per satu. Setiap skrip berdiri sendiri (parameter dan iterasi Colebrook–White ada di dalamnya).

**Gnuplot** (setelah menjalankan skrip Python, dari folder utama repo):

```bash
gnuplot src/gnuplot/grafik1_dp_vs_qin.gp
gnuplot src/gnuplot/grafik2_hl_vs_qin.gp
gnuplot src/gnuplot/grafik3_f_vs_re.gp
gnuplot src/gnuplot/grafik4_pembagian_debit.gp
```

## Hasil (keluaran `pipa_berkatup.py`)

| Qin (L/s) | Re | f | ΔP (kPa), KL = 1,5 | ΔP (kPa), KL = 4,0 | ΔP (kPa), KL = 10,0 |
|:--:|--:|:--:|:--:|:--:|:--:|
| 2,0 | 35.658 | 0,02417 | 0,4045 | 0,6018 | 1,0753 |
| 3,0 | 53.487 | 0,02255 | 0,8669 | 1,3108 | 2,3763 |
| 4,0 | 71.316 | 0,02158 | 1,4955 | 2,2847 | 4,1788 |
| 5,0 | 89.145 | 0,02093 | 2,2886 | 3,5217 | 6,4812 |
| 6,0 | 106.974 | 0,02046 | 3,2452 | 5,0209 | 9,2826 |

Gambar hasil ada di folder `figures/`.

## Keterbatasan

Verifikasi yang dilakukan hanya membandingkan hasil program dengan perhitungan manual dari persamaan yang sama (konsistensi internal). Model ini belum divalidasi dengan data eksperimen di laboratorium.

## Referensi

1. Y. A. Çengel dan J. M. Cimbala, *Fluid Mechanics: Fundamentals and Applications*, 4th ed., McGraw-Hill, 2018.
2. F. M. White, *Fluid Mechanics*, 8th ed., McGraw-Hill, 2016.
3. B. R. Munson et al., *Fundamentals of Fluid Mechanics*, 7th ed., Wiley, 2013.
4. D. Brkić, "Review of explicit approximations to the Colebrook relation for flow friction," *J. Pet. Sci. Eng.*, vol. 77, no. 1, pp. 34–48, 2011.
