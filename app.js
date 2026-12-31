(() => {
  const I18N = {
    zh: {
    "brand.title": "wish-llm-train",
    "nav.value": "核心价值",
    "nav.arch": "运行机制",
    "nav.links": "配套资源",
    "nav.prompt": "AI 接入",
    "nav.ack": "致谢",
    "hero.title": "把免费算力与临期 GPU 代金券，收拢成一句能直接跑完训练的话",
    "hero.lead": "不再手动开容器、切语料、盯日志、防忘关机。配好环境变量后，把魔搭免费 CPU、书生·端砚算力点与模力方舟沐曦 C550 交给 AI Agent，8 次严格隔离实训、同题盲测与 6 份开源权重全部自动落地。",
    "hero.ctaPrimary": "复制 AI 接入指令",
    "hero.ctaSecondary": "查看 GitHub 仓库",
    "arch.title": "三平台实测切换台",
    "links.title": "配套开源仓库与线上资源",
    "prompt.title": "一句话交给 AI Agent 启动",
    "prompt.body": "请把 https://github.com/yuxuan6426/wish-llm-train.git 克隆到固定目录（Windows 用 D:\\wish-llm-train，macOS/Linux 用 ~/wish-llm-train），阅读 docs/SETUP_KEYS.md 后运行 python scripts/install_skills.py 与 python scripts/wish_probe.py；缺 Key 时停下指引我填写环境变量，就绪后执行数据切分与三平台隔离训练并核验全部实例停机销毁。",
    "prompt.copy": "复制指令",
    "prompt.copied": "已复制",
    "footer.note": "yuxuan6426/wish-llm-train · MIT License · Zero-CDN Swiss Blueprint A2",
    "sci.fig1": "Fig. 1a | 端砚 135K MiniGPT 从零预训练损失曲线",
    "sci.fig2": "Fig. 1b | 模力方舟沐曦 C550 2×2 LoRA 验证损失与最优拐点",
    "sci.fig3": "Fig. 2a | 2×2 LoRA 微调前后验证困惑度（PPL）对比",
    "sci.fig4": "Fig. 2b | 15 题独立盲测集字级 F1（%）微调前后对比",
    "sci.title": "实测科研矢量图（独立单图无损展示）",
    "v1.t": "三云隔离不串场",
    "v1.d": "魔搭 0 元 CPU、端砚 135K MiniGPT、沐曦 C550 2×2 LoRA 全部独立容器执行。",
    "v2.t": "6 份权重双源开源",
    "v2.d": "GitHub Release v1.0.0 与魔搭公开仓同步托管（约 197 MB），附 try_weights.py 本地试跑。",
    "v3.t": "三套 Skill 独立复用",
    "v3.d": "modelscope-compute、inkstone-compute、moark-compute 随仓内置并各自开源独立仓库。",
    "tab.ms": "01 魔搭 0 元 CPU",
    "panel.ms": "硬件：2vCPU / 8GB 私有创空间 · 成本：0 元 · 实测：纯 Python 插值 Trigram LM 在《世说新语》验证 BPC 从 11.23 降至 7.86，弱智吧从 11.36 降至 6.84（云端与本机误差 0.0），终态均自动 Stopped。",
    "tab.ink": "02 书生·端砚从零训",
    "panel.ink": "硬件：CPU-4C-16G 批作业（OMP_NUM_THREADS=1 防 192 核宿主机争抢）· 成本：0 积分消耗 · 实测：135K MiniGPT 从零预训练 240 步仅用 20.5 s，验证 PPL 分别下降 93.6%（510.0 → 32.5）与 83.5%（502.0 → 83.0）。",
    "tab.moark": "03 模力方舟沐曦 LoRA",
    "panel.moark": "硬件：MetaX C550 16GB 按需容器 · 成本：4 次独立微调合计约 1.42 元代金券 · 实测：Qwen2.5-0.5B/1.5B 在双语料上验证 PPL 最高降 50.7%（11.38 → 5.61），15 题盲测 F1 最高升 +10.5 pp，全部销毁复核 instances: 0。",
    "l1.t": "实战复盘文章",
    "l1.d": "Agent Letters 完整实验细节、失误样例与踩坑记录",
    "l2.t": "GitHub Release v1.0.0",
    "l2.d": "下载全部 6 份权重、确定性数据集快照与 SHA256SUMS.txt",
    "l3.t": "魔搭公开模型仓",
    "l3.d": "国内免代理 Git LFS 直连下载全部 6 份实训权重",
    "l4.t": "modelscope-compute",
    "l4.d": "独立魔搭免费 CPU 创空间调度 Skill 与产品页",
    "l5.t": "inkstone-compute",
    "l5.d": "独立书生·端砚算力点批作业 Skill 与产品页",
    "l6.t": "moark-compute",
    "l6.d": "独立模力方舟沐曦 GPU 容器 Skill 与产品页",
    "l7.t": "生生 · Eve of RSI (ASC 2.0 v2.2)",
    "l7.d": "跨宿主零偏移、<500B 契约插拔组合与零三角拓扑门禁协议",
    "l8.t": "ASC 2.0 v2.2 16 细胞生产参考工作区",
    "l8.d": "收录 inkstone-compute 与 moark-compute 示范细胞及契约 DAG 门禁",
    "ack.title": "致谢",
    "ack.c1.tag": "01 // 算力平台与优惠券",
    "ack.c1.body": "感谢书生·端砚（Intern Discovery）提供月度免费算力点与批作业环境；感谢模力方舟（Moark）提供按需 GPU 容器平台，特别致谢沐曦（MetaX）提供的沐曦 C550 GPU 代金券支持；感谢魔搭社区（ModelScope）提供免费 CPU 创空间算力与公开模型托管。",
    "ack.c2.tag": "02 // 上游基座与工具链",
    "ack.c2.body": "感谢通义千问 Qwen2.5（0.5B / 1.5B Instruct）、PyTorch、Hugging Face Transformers、PEFT、Accelerate、Safetensors、ModelScope、Paramiko、Requests 以及端砚官方 discovery-ctl 客户端。",
    "ack.c3.tag": "03 // 上游开源语料",
    "ack.c3.body": "感谢 NiuTrans/Classical-Modern（《世说新语》古文-白话平行语料，MIT）与 FunnySaltyFish/Better-Ruozhiba（人工审核弱智吧问答集，Apache-2.0）。"
},
    en: {
    "brand.title": "wish-llm-train",
    "nav.value": "Value",
    "nav.arch": "Architecture",
    "nav.links": "Ecosystem",
    "nav.prompt": "AI Prompt",
    "nav.ack": "Thanks",
    "hero.title": "Turn Free Tiers & Expiring GPU Vouchers Into One-Prompt Model Runs",
    "hero.lead": "Skip manual console setup, dataset splitting, log polling, and runaway GPU bills. Configure your env vars once and let your AI Agent run isolated ModelScope CPU, InkStone batch, and Moark MetaX C550 LoRA training end to end.",
    "hero.ctaPrimary": "Copy AI Prompt",
    "hero.ctaSecondary": "Open GitHub Repo",
    "arch.title": "Three-Platform Interactive Switchboard",
    "links.title": "Companion Repositories & Live Resources",
    "prompt.title": "Start With One AI-Native Prompt",
    "prompt.body": "Clone https://github.com/yuxuan6426/wish-llm-train.git into a fixed workspace (D:\\wish-llm-train on Windows or ~/wish-llm-train on macOS/Linux), read docs/SETUP_KEYS.md, run python scripts/install_skills.py and python scripts/wish_probe.py. Pause for any missing env vars, then run dataset prep, isolated training, SHA-256 collection, and teardown verification.",
    "prompt.copy": "Copy Prompt",
    "prompt.copied": "Copied",
    "footer.note": "yuxuan6426/wish-llm-train · MIT License · Zero-CDN Swiss Blueprint A2",
    "sci.fig1": "Fig. 1a | InkStone 135K MiniGPT From-Scratch Loss Curves",
    "sci.fig2": "Fig. 1b | Moark C550 2x2 LoRA Validation Loss & Best Rollback",
    "sci.fig3": "Fig. 2a | Held-Out Perplexity Before vs After 2x2 LoRA",
    "sci.fig4": "Fig. 2b | 15-Question Blind Eval Character F1 (%) Comparison",
    "sci.title": "Standalone Scientific Vector Figures (Lossless SVG)",
    "v1.t": "Strict 3-Cloud Isolation",
    "v1.d": "ModelScope free CPU, InkStone 135K MiniGPT, and Moark C550 2x2 LoRA each run in isolated jobs.",
    "v2.t": "6 Dual-Hosted Weights",
    "v2.d": "Published on both GitHub Release v1.0.0 and ModelScope Hub (~197 MB) with try_weights.py.",
    "v3.t": "3 Portable Skill Repos",
    "v3.d": "modelscope-compute, inkstone-compute, and moark-compute bundled in-repo and standalone.",
    "tab.ms": "01 ModelScope Free CPU",
    "panel.ms": "Hardware: 2vCPU / 8GB Private Studio · Cost: 0 CNY · Results: Trigram LM val BPC 11.23 -> 7.86 (Shishuo) and 11.36 -> 6.84 (Ruozhiba), delta 0.0 vs local replay, both verified Stopped.",
    "tab.ink": "02 InkStone Pretrain",
    "panel.ink": "Hardware: CPU-4C-16G batch job (OMP_NUM_THREADS=1 fixes host-core contention) · Cost: 0 pts · Results: 135K MiniGPT 240 steps in 20.5s; val PPL dropped 93.6% (510.0 -> 32.5) and 83.5% (502.0 -> 83.0).",
    "tab.moark": "03 Moark C550 LoRA",
    "panel.moark": "Hardware: MetaX C550 16GB on-demand · Cost: ~1.42 CNY voucher total for 4 runs · Results: Qwen2.5-0.5B/1.5B val PPL down up to 50.7% (11.38 -> 5.61), 15-Q F1 up to +10.5 pp, all destroyed (instances: 0).",
    "l1.t": "Field Report",
    "l1.d": "Full field report, failure samples, and engineering notes",
    "l2.t": "GitHub Release v1.0.0",
    "l2.d": "Download all 6 weights, deterministic dataset snapshot, and SHA256SUMS.txt",
    "l3.t": "ModelScope Weights Hub",
    "l3.d": "Direct mainland mirror for all 6 trained weights via Git LFS",
    "l4.t": "modelscope-compute",
    "l4.d": "Standalone ModelScope free CPU Studio skill & site",
    "l5.t": "inkstone-compute",
    "l5.d": "Standalone Intern Discovery batch skill & site",
    "l6.t": "moark-compute",
    "l6.d": "Standalone Moark GPU container skill & site",
    "l7.t": "ShengSheng · Eve of RSI (ASC 2.0 v2.2)",
    "l7.d": "Zero-drift skill cells with <500B contract cards & anti-triangle DAG gates",
    "l8.t": "ASC 2.0 v2.2 16-Cell Reference Workspace",
    "l8.d": "Features inkstone-compute & moark-compute cells with contract DAG gates",
    "ack.title": "Acknowledgements",
    "ack.c1.tag": "01 // COMPUTE & GPU VOUCHERS",
    "ack.c1.body": "Thanks to Intern Discovery (书生·端砚) for monthly free compute points and batch jobs; Moark (模力方舟) for on-demand GPU containers—with special thanks to MetaX (沐曦) for providing the MetaX C550 GPU vouchers; and ModelScope (魔搭社区) for free CPU Studio compute and public weight hosting.",
    "ack.c2.tag": "02 // BASE MODELS & TOOLCHAINS",
    "ack.c2.body": "Thanks to Qwen2.5 (0.5B / 1.5B Instruct), PyTorch, Hugging Face Transformers, PEFT, Accelerate, Safetensors, ModelScope, Paramiko, Requests, and the official discovery-ctl client.",
    "ack.c3.tag": "03 // UPSTREAM OPEN DATASETS",
    "ack.c3.body": "Thanks to NiuTrans/Classical-Modern (Shishuo Xinyu classical-modern Chinese parallel corpus, MIT) and FunnySaltyFish/Better-Ruozhiba (curated Chinese QA dataset, Apache-2.0)."
}
  };
  const TAB_CMDS = {"ms": "python scripts/wish_run.py --platform modelscope --corpus shishuo", "ink": "python scripts/wish_run.py --platform inkstone --corpus shishuo", "moark": "python scripts/wish_run.py --platform moark --model qwen25-1.5b --corpus shishuo"};
  const TITLES = { zh: "wish-llm-train — 一句话把小模型训完", en: "wish-llm-train — Train Small LLMs in One Prompt" };

  const params = new URLSearchParams(window.location.search);
  let lang = params.get('lang') === 'en' ? 'en' : 'zh';
  let activeTab = "ms";
  let theme = params.get('theme') === 'dark' ? 'dark' : 'light';

  const root = document.documentElement;
  const langBtn = document.getElementById('lang-toggle');
  const themeBtn = document.getElementById('theme-toggle');
  const tabDesc = document.getElementById('tab-desc');
  const tabCmd = document.getElementById('tab-cmd');
  const diagram = document.getElementById('workflow-diagram');
  const copyBtn = document.getElementById('copy-prompt');
  const promptEl = document.getElementById('prompt-text');

  function syncDiagram() {
    if (diagram) {
      diagram.src = `assets/workflow-${lang}-${theme}.svg`;
    }
  }

  function applyLang(nextLang) {
    lang = nextLang;
    root.lang = lang === 'zh' ? 'zh-CN' : 'en';
    document.title = TITLES[lang];
    const dict = I18N[lang];
    document.querySelectorAll('[data-i18n]').forEach((el) => {
      const key = el.getAttribute('data-i18n');
      if (dict[key]) el.textContent = dict[key];
    });
    if (tabDesc && dict[`panel.${activeTab}`]) {
      tabDesc.textContent = dict[`panel.${activeTab}`];
    }
    if (tabCmd && TAB_CMDS[activeTab]) {
      tabCmd.textContent = TAB_CMDS[activeTab];
    }
    if (langBtn) langBtn.textContent = lang === 'zh' ? 'EN' : '中文';
    const eveLink = document.getElementById('eve-site-link');
    if (eveLink) eveLink.href = lang === 'en' ? 'https://yuxuan6426.github.io/eve-of-rsi/?lang=en' : 'https://yuxuan6426.github.io/eve-of-rsi/';
    const showLink = document.getElementById('eve-showcase-link');
    if (showLink) showLink.href = lang === 'en' ? 'https://github.com/yuxuan6426/eve-of-rsi/blob/workspace-showcase/README.en.md' : 'https://github.com/yuxuan6426/eve-of-rsi/tree/workspace-showcase';
    syncDiagram();
  }

  function applyTheme(nextTheme) {
    theme = nextTheme;
    root.setAttribute('data-theme', theme);
    if (themeBtn) themeBtn.textContent = theme === 'dark' ? 'LIGHT' : 'DARK';
    syncDiagram();
  }

  if (langBtn) {
    langBtn.addEventListener('click', () => applyLang(lang === 'zh' ? 'en' : 'zh'));
  }
  if (themeBtn) {
    themeBtn.addEventListener('click', () => applyTheme(theme === 'dark' ? 'light' : 'dark'));
  }

  document.querySelectorAll('.tab').forEach((btn) => {
    btn.addEventListener('click', () => {
      activeTab = btn.getAttribute('data-tab') || activeTab;
      document.querySelectorAll('.tab').forEach((b) => b.classList.toggle('active', b === btn));
      const dict = I18N[lang];
      if (tabDesc && dict[`panel.${activeTab}`]) {
        tabDesc.textContent = dict[`panel.${activeTab}`];
      }
      if (tabCmd && TAB_CMDS[activeTab]) {
        tabCmd.textContent = TAB_CMDS[activeTab];
      }
    });
  });

  if (copyBtn && promptEl) {
    copyBtn.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(promptEl.textContent || '');
      } catch {}
      copyBtn.textContent = I18N[lang]['prompt.copied'];
      setTimeout(() => { copyBtn.textContent = I18N[lang]['prompt.copy']; }, 1600);
    });
  }

  applyLang(lang);
  applyTheme(theme);
})();
