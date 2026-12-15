# Grafik 4: Pembagian debit jalur utama (run) dan cabang pada Qin = 4,0 L/s
# Jalankan dari folder utama repo:  gnuplot src/gnuplot/grafik4_pembagian_debit.gp
set datafile separator ","
set terminal pngcairo size 1000,650 font "Arial,11"
set output "figures/gnuplot_fig4_pembagian_debit.png"
set title "Eksperimen II: Pembagian Debit Cabang pada Q_{in} = 4.0 L/s Tetap"
set xlabel "Koefisien Katup Cabang, K_{L,cab} (-)"
set ylabel "Laju Aliran Volumetrik, Q (L/s)"
set grid
set key center right box
set xrange [0.5:12.5]
set yrange [0:4.2]
plot "data/eksperimen2_pembagian_debit.csv" skip 1 using 1:2 with linespoints pt 7 ps 1.3 lw 2 lc rgb "#0059B3" title "Q_{run} (K_{L,run} = 0.5)", \
     "" skip 1 using 1:3 with linespoints pt 5 ps 1.3 lw 2 lc rgb "#CC1A1F" title "Q_{cab} (Cabang Berkatup)"
