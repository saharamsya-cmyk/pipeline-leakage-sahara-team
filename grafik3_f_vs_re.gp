# Grafik 3: Faktor gesekan Darcy (f) vs bilangan Reynolds (Re)
# Jalankan dari folder utama repo:  gnuplot src/gnuplot/grafik3_f_vs_re.gp
set datafile separator ","
set terminal pngcairo size 1000,650 font "Arial,11"
set output "figures/gnuplot_fig3_f_vs_re.png"
set title "Faktor Gesekan Darcy (f) terhadap Bilangan Reynolds (Re)"
set xlabel "Bilangan Reynolds, Re (-)"
set ylabel "Faktor Gesekan Darcy, f (-)"
set format y "%.4f"
set grid
set key top right box
plot "data/faktor_gesekan_vs_re.csv" skip 1 using 1:2 with linespoints pt 7 ps 1.3 lw 2.4 lc rgb "#222288" title "Colebrook-White (ε/D = 5.75e-4)"
