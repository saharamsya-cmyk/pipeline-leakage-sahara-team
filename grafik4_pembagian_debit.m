clear; clc; close all;

rho   = 997.0;
mu    = 8.90e-4;
D     = 0.080;
L     = 12.0;
eps_D = 5.75e-4;
A     = pi * D^2 / 4;

Qin_tetap = 4.0;
v_tetap   = (Qin_tetap * 1e-3) / A;
Re_tetap  = rho * v_tetap * D / mu;

inv_sqrt_f = -1.8 * log10((eps_D / 3.7)^1.11 + 6.9 / Re_tetap);
f_curr = 1 / (inv_sqrt_f^2);
for iter = 1:100
    rhs = -2.0 * log10(eps_D / 3.7 + 2.51 / (Re_tetap * sqrt(f_curr)));
    f_next = 1 / (rhs^2);
    if abs(f_next - f_curr) < 1e-12, break; end
    f_curr = f_next;
end
f_tetap = f_next;

KL_run = 0.5;
KL_cab = [1, 2, 3, 4, 5, 6, 8, 10, 12];

rasio_cab_per_run = sqrt((f_tetap * (L / D) + KL_run) ./ (f_tetap * (L / D) + KL_cab));
Q_run = Qin_tetap ./ (1 + rasio_cab_per_run);
Q_cab = Qin_tetap - Q_run;

figure('Color', 'w');
hold on; grid on; box on;
plot(KL_cab, Q_run, '-o', 'Color', [0.00, 0.35, 0.70], ...
    'LineWidth', 1.8, 'MarkerSize', 6, 'MarkerFaceColor', [0.00, 0.35, 0.70], ...
    'DisplayName', 'Q_{run} (K_{L,run} = 0.5)');
plot(KL_cab, Q_cab, '-s', 'Color', [0.80, 0.10, 0.12], ...
    'LineWidth', 1.8, 'MarkerSize', 6, 'MarkerFaceColor', [0.80, 0.10, 0.12], ...
    'DisplayName', 'Q_{cab} (Cabang Berkatup)');

xlabel('Koefisien Katup Cabang, K_{L,cab} (-)', 'FontSize', 11);
ylabel('Laju Aliran Volumetrik, Q (L/s)', 'FontSize', 11);
title('Eksperimen II: Pembagian Debit Cabang pada Q_{in} = 4.0 L/s Tetap', 'FontSize', 12, 'FontWeight', 'bold');
xlim([0.5, 12.5]); ylim([0, 4.2]);
xticks([2, 4, 6, 8, 10, 12]); yticks(0:0.5:4.0);
legend('Location', 'east', 'FontSize', 10);
hold off;
