# Grafik 1: Penurunan tekanan (dP) vs debit masuk (Qin)
# Jalankan dari folder utama repo:  gnuplot src/gnuplot/grafik1_dp_vs_qin.gp
set datafile separator ","
set terminal pngcairo size 1000,650 font "Arial,11"
set output "figures/gnuplot_fig1_dp_vs_qin.png"
set title "Penurunan Tekanan (ΔP) vs Debit Masuk (Q_{in})"
set xlabel "Debit Masuk, Q_{in} (L/s)"
set ylabel "Penurunan Tekanan Total, ΔP (kPa)"
set grid
set key top left box
set xrange [1.8:6.2]
set yrange [0:*]
plot "data/eksperimen1_variasi_debit.csv" skip 1 using 1:4 with linespoints pt 7 ps 1.3 lw 2 lc rgb "#0059B3" title "K_L = 1.5", \
     "" skip 1 using 1:5 with linespoints pt 5 ps 1.3 lw 2 lc rgb "#008540" title "K_L = 4.0", \
     "" skip 1 using 1:6 with linespoints pt 9 ps 1.3 lw 2 lc rgb "#CC1A1F" title "K_L = 10.0"
