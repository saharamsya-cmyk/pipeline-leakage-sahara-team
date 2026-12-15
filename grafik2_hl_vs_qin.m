clear; clc; close all;

rho   = 997.0;
D     = 0.080;
L     = 12.0;
mu    = 8.90e-4;
eps_D = 5.75e-4;
g     = 9.81;
A     = pi * D^2 / 4;

Qin_Ls  = 2.0 : 0.5 : 6.0;
Qin_m3s = Qin_Ls * 1e-3;
v       = Qin_m3s / A;
Re      = rho * v * D / mu;

f = zeros(size(Re));
for i = 1:length(Re)
    inv_sqrt_f = -1.8 * log10((eps_D / 3.7)^1.11 + 6.9 / Re(i));
    f_curr = 1 / (inv_sqrt_f^2);
    for iter = 1:100
        rhs = -2.0 * log10(eps_D / 3.7 + 2.51 / (Re(i) * sqrt(f_curr)));
        f_next = 1 / (rhs^2);
        if abs(f_next - f_curr) < 1e-12, break; end
        f_curr = f_next;
    end
    f(i) = f_next;
end

KL_list = [1.5, 4.0, 10.0];
markers = {'-o', '-s', '-^'};
colors  = {[0.00, 0.35, 0.70], [0.00, 0.52, 0.25], [0.80, 0.10, 0.12]};
labels  = {'K_L = 1.5', 'K_L = 4.0', 'K_L = 10.0'};

figure('Color', 'w');
hold on; grid on; box on;
for k = 1:length(KL_list)
    hL_k = (f * (L / D) + KL_list(k)) .* (v.^2 / (2 * g));
    plot(Qin_Ls, hL_k, markers{k}, 'Color', colors{k}, ...
        'LineWidth', 1.8, 'MarkerSize', 6, 'MarkerFaceColor', colors{k}, ...
        'DisplayName', labels{k});
end

xlabel('Debit Masuk, Q_{in} (L/s)', 'FontSize', 11);
ylabel('Rugi Head Total, h_L (m)', 'FontSize', 11);
title('Pengaruh Debit Masuk (Q_{in}) terhadap Rugi Head Total (h_L)', 'FontSize', 12, 'FontWeight', 'bold');
xlim([1.9, 6.1]); ylim([0, 0.65]);
xticks(2.0:0.5:6.0); yticks(0:0.05:0.65);
legend('Location', 'northwest', 'FontSize', 10);
hold off;
