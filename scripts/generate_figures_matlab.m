function generate_figures_matlab()
% GENERATE_FIGURES_MATLAB  Generate 4 independent PRL-grade single-panel figures
% using matlab-prl-figure-kit (SimSun for CJK, Times New Roman for Western/digits).
% Post-processes Batik SVGs to inject responsive viewBox attributes.

addpath('D:/ASC/suites/matlab-prl-figure-kit/domain/matlab');
kit = prl_fig_kit();
C = kit.C;
SYM = kit.SYM;

rootDir = fileparts(fileparts(mfilename('fullpath')));
outDir = fullfile(rootDir, 'results', 'figures_matlab');
if ~isfolder(outDir), mkdir(outDir); end

% Load exact empirical JSON records
inkShCurve = jsondecode(fileread(fullfile(rootDir, 'runs', '03-ink-shishuo', 'cloud_files', 'wish-shishu-1227132347', 'loss_curve.json')));
inkRzCurve = jsondecode(fileread(fullfile(rootDir, 'runs', '04-ink-ruozhiba', 'cloud_files', 'wish-ruozhi-1227132351', 'loss_curve.json')));
m05Sh = jsondecode(fileread(fullfile(rootDir, 'runs', '05-moark-qwen05b-shishuo', 'metrics.json')));
m06Rz = jsondecode(fileread(fullfile(rootDir, 'runs', '06-moark-qwen05b-ruozhiba', 'metrics.json')));
m07Sh = jsondecode(fileread(fullfile(rootDir, 'runs', '07-moark-qwen15b-shishuo', 'metrics.json')));
m08Rz = jsondecode(fileread(fullfile(rootDir, 'runs', '08-moark-qwen15b-ruozhiba', 'metrics.json')));

% =========================================================================
% Figure 1: InkStone 135K MiniGPT From-Scratch Pretraining Loss
% =========================================================================
fig1 = kit.initFigure(760, 520);
ax1 = axes(fig1, 'Position', [0.13 0.16 0.82 0.72]);
kit.styleAxes(ax1);
grid(ax1, 'on');

xsSh = [inkShCurve.step];
trSh = [inkShCurve.train_loss];
vaSh = [inkShCurve.val_loss];
xsRz = [inkRzCurve.step];
trRz = [inkRzCurve.train_loss];
vaRz = [inkRzCurve.val_loss];

p1 = plot(ax1, xsSh, vaSh, '-o', 'Color', C.red,  'LineWidth', 2.0, 'MarkerSize', 5.0, 'MarkerFaceColor', C.bg);
p2 = plot(ax1, xsSh, trSh, '--', 'Color', C.red,  'LineWidth', 1.2);
p3 = plot(ax1, xsRz, vaRz, '-s', 'Color', C.blue, 'LineWidth', 2.0, 'MarkerSize', 5.0, 'MarkerFaceColor', C.bg);
p4 = plot(ax1, xsRz, trRz, '--', 'Color', C.blue, 'LineWidth', 1.2);

xlim(ax1, [-6 256]);
ylim(ax1, [3.00 6.70]);
xticks(ax1, 0:48:240);
yticks(ax1, 3.5:0.5:6.5);
ytickformat(ax1, '%.1f');

xlabel(ax1, kit.fmtText('训练步数 (Step)', 'Training Step', 'zh-en'), 'FontSize', 13.0, 'Color', C.black);
ylabel(ax1, kit.fmtText('交叉熵损失 (Cross-Entropy Loss)', 'Cross-Entropy Loss', 'zh-en'), 'FontSize', 13.0, 'Color', C.black);
title(ax1, kit.fmtText('书生·端砚 CPU-4C-16G：135K 中文 MiniGPT 从零预训练曲线', 'InkStone MiniGPT', 'zh-en'), ...
    'FontSize', 13.5, 'FontWeight', 'normal', 'Color', C.black);

% Callouts placed strictly in clear white corridors (zero curve crossing)
kit.drawLeaderCallout(ax1, 240, vaSh(end) - 0.04, 136, 3.24, ...
    kit.fmtText('世说新语终态 3.48 (PPL 32.5)', '3.48', 'zh-en'), 'left', 10.2);
kit.drawLeaderCallout(ax1, 240, vaRz(end) - 0.05, 134, 4.10, ...
    kit.fmtText('弱智吧终态 4.42 (PPL 83.0)', '4.42', 'zh-en'), 'left', 10.2);

lg1 = legend(ax1, [p1 p2 p3 p4], { ...
    kit.fmtText('《世说新语》验证集 (Val)', 'Shishuo Val', 'zh-en'), ...
    kit.fmtText('《世说新语》训练集 (Train)', 'Shishuo Train', 'zh-en'), ...
    kit.fmtText('Better-Ruozhiba 验证集 (Val)', 'Ruozhiba Val', 'zh-en'), ...
    kit.fmtText('Better-Ruozhiba 训练集 (Train)', 'Ruozhiba Train', 'zh-en')}, ...
    'Location', 'northeast', 'Box', 'on', 'Color', C.bg, 'EdgeColor', C.black, 'LineWidth', 0.75, 'FontSize', 10.2);
lg1.ItemTokenSize = [18, 12];
drawnow;
lg1.Position = lg1.Position + [-0.018, -0.016, 0, 0];

exportResponsive(kit, fig1, fullfile(outDir, 'fig1-inkstone-pretrain-loss'));
close(fig1);

% =========================================================================
% Figure 2: Moark Metax C550 2x2 Isolated LoRA Validation Loss
% =========================================================================
fig2 = kit.initFigure(760, 520);
ax2 = axes(fig2, 'Position', [0.13 0.16 0.82 0.72]);
kit.styleAxes(ax2);
grid(ax2, 'on');

[e05s, v05s] = extractValCurve(m05Sh.loss_curve);
[e06r, v06r] = extractValCurve(m06Rz.loss_curve);
[e07s, v07s] = extractValCurve(m07Sh.loss_curve);
[e08r, v08r] = extractValCurve(m08Rz.loss_curve);

q1 = plot(ax2, e05s, v05s, '--^', 'Color', C.orange, 'LineWidth', 1.8, 'MarkerSize', 5.5, 'MarkerFaceColor', C.bg);
q2 = plot(ax2, e07s, v07s, '-o',  'Color', C.red,    'LineWidth', 2.2, 'MarkerSize', 5.5, 'MarkerFaceColor', C.bg);
q3 = plot(ax2, e06r, v06r, '--d', 'Color', C.navy,   'LineWidth', 1.8, 'MarkerSize', 5.5, 'MarkerFaceColor', C.bg);
q4 = plot(ax2, e08r, v08r, '-s',  'Color', C.blue,   'LineWidth', 2.2, 'MarkerSize', 5.5, 'MarkerFaceColor', C.bg);

[~, iBest07] = min(v07s);
[~, iBest08] = min(v08r);
plot(ax2, e07s(iBest07), v07s(iBest07), 'o', 'Color', C.red,  'MarkerSize', 9.5, 'LineWidth', 1.5);
plot(ax2, e08r(iBest08), v08r(iBest08), 's', 'Color', C.blue, 'MarkerSize', 9.5, 'LineWidth', 1.5);

xlim(ax2, [-0.12 3.15]);
ylim(ax2, [1.22 3.05]);
xticks(ax2, 0:0.5:3.0);
yticks(ax2, 1.4:0.2:3.0);
xtickformat(ax2, '%.1f');
ytickformat(ax2, '%.1f');

xlabel(ax2, kit.fmtText('训练轮次 (Epoch)', 'Epoch', 'zh-en'), 'FontSize', 13.0, 'Color', C.black);
ylabel(ax2, kit.fmtText('回复段验证损失 (Assistant-Only Val Loss)', 'Assistant-Only Val Loss', 'zh-en'), 'FontSize', 13.0, 'Color', C.black);
title(ax2, kit.fmtText('模力方舟沐曦 C550：4 台独立容器 LoRA 验证损失曲线', 'Moark LoRA Val Loss', 'zh-en'), ...
    'FontSize', 13.5, 'FontWeight', 'normal', 'Color', C.black);

% Callouts strictly outside all curves and bottom ticks
kit.drawLeaderCallout(ax2, e07s(iBest07) + 0.04, v07s(iBest07) - 0.02, 1.24, 1.65, ...
    kit.fmtText('1.5B 世说新语最优点 1.724', '1.724', 'zh-en'), 'left', 9.0);
kit.drawLeaderCallout(ax2, e08r(iBest08) + 0.04, v08r(iBest08) - 0.03, 1.88, 1.35, ...
    kit.fmtText('1.5B 弱智吧最优点 1.486', '1.486', 'zh-en'), 'left', 9.5);

lg2 = legend(ax2, [q1 q2 q3 q4], { ...
    kit.fmtText(['Qwen2.5-0.5B ' SYM.times ' 《世说新语》'], '0.5B Shishuo', 'zh-en'), ...
    kit.fmtText(['Qwen2.5-1.5B ' SYM.times ' 《世说新语》'], '1.5B Shishuo', 'zh-en'), ...
    kit.fmtText(['Qwen2.5-0.5B ' SYM.times ' Better-Ruozhiba'], '0.5B Ruozhiba', 'zh-en'), ...
    kit.fmtText(['Qwen2.5-1.5B ' SYM.times ' Better-Ruozhiba'], '1.5B Ruozhiba', 'zh-en')}, ...
    'Location', 'northeast', 'Box', 'on', 'Color', C.bg, 'EdgeColor', C.black, 'LineWidth', 0.75, 'FontSize', 10.0);
lg2.ItemTokenSize = [18, 12];
drawnow;
lg2.Position = lg2.Position + [-0.018, -0.016, 0, 0];

exportResponsive(kit, fig2, fullfile(outDir, 'fig2-moark-lora-val-loss'));
close(fig2);

% =========================================================================
% Figure 3: Moark 2x2 Held-out Perplexity Before vs After
% =========================================================================
fig3 = kit.initFigure(760, 520);
ax3 = axes(fig3, 'Position', [0.13 0.17 0.82 0.71]);
kit.styleAxes(ax3);
ax3.XGrid = 'off';
ax3.YGrid = 'on';

bPpl = [m05Sh.before_val_ppl, m06Rz.before_val_ppl, m07Sh.before_val_ppl, m08Rz.before_val_ppl];
aPpl = [m05Sh.after_val_ppl,  m06Rz.after_val_ppl,  m07Sh.after_val_ppl,  m08Rz.after_val_ppl];
dropPct = [m05Sh.val_ppl_reduction_pct, m06Rz.val_ppl_reduction_pct, m07Sh.val_ppl_reduction_pct, m08Rz.val_ppl_reduction_pct];

xPos = 1:4;
w = 0.34;
hb1 = bar(ax3, xPos - w/2, bPpl, w, 'FaceColor', kit.tint(C.navy, 0.35), 'EdgeColor', C.black, 'LineWidth', 0.9);
hb2 = bar(ax3, xPos + w/2, aPpl, w, 'FaceColor', C.red, 'EdgeColor', C.black, 'LineWidth', 0.9);

for k = 1:4
    text(ax3, xPos(k) - w/2, bPpl(k) + 0.35, sprintf('%.2f', bPpl(k)), ...
        'HorizontalAlignment', 'center', 'VerticalAlignment', 'bottom', 'FontSize', 10.5, 'Color', C.black);
    text(ax3, xPos(k) + w/2, aPpl(k) + 0.35, sprintf('%.2f', aPpl(k)), ...
        'HorizontalAlignment', 'center', 'VerticalAlignment', 'bottom', 'FontSize', 10.5, 'Color', C.red);
    text(ax3, xPos(k), max(bPpl(k), aPpl(k)) + 1.55, sprintf('(%s%.1f%%)', SYM.minus, dropPct(k)), ...
        'HorizontalAlignment', 'center', 'VerticalAlignment', 'bottom', 'FontSize', 10.0, 'Color', C.navy);
end

xlim(ax3, [0.45 4.55]);
ylim(ax3, [0 20.8]);
xticks(ax3, 1:4);
xticklabels(ax3, { ...
    kit.fmtText('0.5B 世说新语', '0.5B Shishuo', 'zh-en'), ...
    kit.fmtText('0.5B 弱智吧',   '0.5B Ruozhiba', 'zh-en'), ...
    kit.fmtText('1.5B 世说新语', '1.5B Shishuo', 'zh-en'), ...
    kit.fmtText('1.5B 弱智吧',   '1.5B Ruozhiba', 'zh-en')});
yticks(ax3, 0:4:20);

ylabel(ax3, kit.fmtText('验证集困惑度 PPL（越低越好）', 'Held-out Perplexity', 'zh-en'), 'FontSize', 13.0, 'Color', C.black);
title(ax3, kit.fmtText('2×2 独立 LoRA 微调前后验证集困惑度 (PPL) 对比', 'PPL Comparison', 'zh-en'), ...
    'FontSize', 13.5, 'FontWeight', 'normal', 'Color', C.black);

lg3 = legend(ax3, [hb1 hb2], { ...
    kit.fmtText('微调前原底座 (Base)', 'Base', 'zh-en'), ...
    kit.fmtText('微调后适配器 (LoRA)', 'LoRA', 'zh-en')}, ...
    'Location', 'northeast', 'Box', 'on', 'Color', C.bg, 'EdgeColor', C.black, 'LineWidth', 0.75, 'FontSize', 10.5);
lg3.ItemTokenSize = [16, 12];
drawnow;
lg3.Position = lg3.Position + [-0.016, -0.016, 0, 0];

exportResponsive(kit, fig3, fullfile(outDir, 'fig3-moark-ppl-compare'));
close(fig3);

% =========================================================================
% Figure 4: Moark 2x2 15-Prompt Blind Test Char-F1 Before vs After
% =========================================================================
fig4 = kit.initFigure(760, 520);
ax4 = axes(fig4, 'Position', [0.13 0.17 0.82 0.71]);
kit.styleAxes(ax4);
ax4.XGrid = 'off';
ax4.YGrid = 'on';

bF1 = [m05Sh.before_test_char_f1, m06Rz.before_test_char_f1, m07Sh.before_test_char_f1, m08Rz.before_test_char_f1] * 100;
aF1 = [m05Sh.after_test_char_f1,  m06Rz.after_test_char_f1,  m07Sh.after_test_char_f1,  m08Rz.after_test_char_f1] * 100;

hf1 = bar(ax4, xPos - w/2, bF1, w, 'FaceColor', kit.tint(C.navy, 0.35), 'EdgeColor', C.black, 'LineWidth', 0.9);
hf2 = bar(ax4, xPos + w/2, aF1, w, 'FaceColor', C.blue, 'EdgeColor', C.black, 'LineWidth', 0.9);

for k = 1:4
    text(ax4, xPos(k) - w/2, bF1(k) + 1.1, sprintf('%.1f%%', bF1(k)), ...
        'HorizontalAlignment', 'center', 'VerticalAlignment', 'bottom', 'FontSize', 10.5, 'Color', C.black);
    text(ax4, xPos(k) + w/2, aF1(k) + 1.1, sprintf('%.1f%%', aF1(k)), ...
        'HorizontalAlignment', 'center', 'VerticalAlignment', 'bottom', 'FontSize', 10.5, 'Color', C.blue);
    text(ax4, xPos(k), max(bF1(k), aF1(k)) + 5.2, sprintf('(+%.1f pp)', aF1(k) - bF1(k)), ...
        'HorizontalAlignment', 'center', 'VerticalAlignment', 'bottom', 'FontSize', 10.0, 'Color', C.navy);
end

xlim(ax4, [0.45 4.55]);
ylim(ax4, [0 82]);
xticks(ax4, 1:4);
xticklabels(ax4, { ...
    kit.fmtText('0.5B 世说新语', '0.5B Shishuo', 'zh-en'), ...
    kit.fmtText('0.5B 弱智吧',   '0.5B Ruozhiba', 'zh-en'), ...
    kit.fmtText('1.5B 世说新语', '1.5B Shishuo', 'zh-en'), ...
    kit.fmtText('1.5B 弱智吧',   '1.5B Ruozhiba', 'zh-en')});
yticks(ax4, 0:15:75);

ylabel(ax4, kit.fmtText('15 题盲测字级 F1（%，越高越贴近参考）', 'Blind Test Char-F1 (%)', 'zh-en'), 'FontSize', 13.0, 'Color', C.black);
title(ax4, kit.fmtText('2×2 独立 LoRA 微调前后 15 题盲测字级 F1 对比', 'Char-F1 Comparison', 'zh-en'), ...
    'FontSize', 13.5, 'FontWeight', 'normal', 'Color', C.black);

lg4 = legend(ax4, [hf1 hf2], { ...
    kit.fmtText('微调前原底座 (Base)', 'Base', 'zh-en'), ...
    kit.fmtText('微调后适配器 (LoRA)', 'LoRA', 'zh-en')}, ...
    'Location', 'northeast', 'Box', 'on', 'Color', C.bg, 'EdgeColor', C.black, 'LineWidth', 0.75, 'FontSize', 10.5);
lg4.ItemTokenSize = [16, 12];
drawnow;
lg4.Position = lg4.Position + [-0.016, -0.016, 0, 0];

exportResponsive(kit, fig4, fullfile(outDir, 'fig4-moark-f1-compare'));
close(fig4);

fprintf('MATLAB_FIGURES_POLISHED_DONE: %s\n', outDir);
end

function exportResponsive(kit, fig, basePath)
kit.exportStatic(fig, basePath);
svgPath = [basePath '.svg'];
txt = fileread(svgPath);
if ~contains(txt, 'viewBox=')
    tok = regexp(txt, '<svg\b[^>]*width="(\d+)"[^>]*height="(\d+)"', 'tokens', 'once');
    if ~isempty(tok)
        vb = sprintf('viewBox="0 0 %s %s" ', tok{1}, tok{2});
        txt = regexprep(txt, '<svg\b', ['<svg ' vb], 'once');
        fid = fopen(svgPath, 'w', 'n', 'UTF-8');
        fwrite(fid, txt, 'char');
        fclose(fid);
    end
end
end

function [ep, vl] = extractValCurve(curve)
ep = [];
vl = [];
for i = 1:numel(curve)
    item = curve{i};
    if isstruct(item) && isfield(item, 'val_loss')
        ep(end+1) = item.epoch; %#ok<AGROW>
        vl(end+1) = item.val_loss; %#ok<AGROW>
    end
end
end
