# Grafik 2: Rugi head total (hL) vs debit masuk (Qin)
# Jalankan dari folder utama repo:  gnuplot src/gnuplot/grafik2_hl_vs_qin.gp
set datafile separator ","
set terminal pngcairo size 1000,650 font "Arial,11"
set output "figures/gnuplot_fig2_hl_vs_qin.png"
set title "Pengaruh Debit Masuk (Q_{in}) terhadap Rugi Head Total (h_L)"
set xlabel "Debit Masuk, Q_{in} (L/s)"
set ylabel "Rugi Head Total, h_L (m)"
set grid
set key top left box
set xrange [1.8:6.2]
set yrange [0:*]
plot "data/eksperimen1_variasi_debit.csv" skip 1 using 1:7 with linespoints pt 7 ps 1.3 lw 2 lc rgb "#0059B3" title "K_L = 1.5", \
     "" skip 1 using 1:8 with linespoints pt 5 ps 1.3 lw 2 lc rgb "#008540" title "K_L = 4.0", \
     "" skip 1 using 1:9 with linespoints pt 9 ps 1.3 lw 2 lc rgb "#CC1A1F" title "K_L = 10.0"
