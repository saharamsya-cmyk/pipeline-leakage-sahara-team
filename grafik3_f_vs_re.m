clear; clc; close all;

eps_D   = 5.75e-4;
Re_plot = [35657, 48000, 60000, 75000, 95000, 106969];

f_plot = zeros(size(Re_plot));
for i = 1:length(Re_plot)
    inv_sqrt_f = -1.8 * log10((eps_D / 3.7)^1.11 + 6.9 / Re_plot(i));
    f_curr = 1 / (inv_sqrt_f^2);
    for iter = 1:100
        rhs = -2.0 * log10(eps_D / 3.7 + 2.51 / (Re_plot(i) * sqrt(f_curr)));
        f_next = 1 / (rhs^2);
        if abs(f_next - f_curr) < 1e-12, break; end
        f_curr = f_next;
    end
    f_plot(i) = f_next;
end

figure('Color', 'w');
hold on; grid on; box on;
plot(Re_plot, f_plot, '-o', 'Color', [0.12, 0.22, 0.55], ...
    'LineWidth', 1.8, 'MarkerSize', 7, 'MarkerFaceColor', [0.25, 0.38, 0.72], ...
    'DisplayName', 'Colebrook-White (eps/D = 5.75e-4)');

xlabel('Bilangan Reynolds, Re (-)', 'FontSize', 11);
ylabel('Faktor Gesekan Darcy, f (-)', 'FontSize', 11);
title('Faktor Gesekan Darcy (f) terhadap Bilangan Reynolds (Re)', 'FontSize', 12, 'FontWeight', 'bold');
xlim([30000, 115000]); ylim([0.0190, 0.0250]);
xticks([30000, 45000, 60000, 75000, 95000, 106969, 115000]);
xticklabels({'30,000', '45,000', '60,000', '75,000', '95,000', '106969', '115,000'});
legend('Location', 'northeast', 'FontSize', 10);
hold off;
