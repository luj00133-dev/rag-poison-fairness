# 新会话交接 — 2026-12-21

## 一句话

Paper A 已投 IP&M（2026-10，无决定）。接下来写 **Paper C**（RAG 公平性评估的测度效度 / interleaving条件），
目标：**和 IP&M 差不多的期刊**。但目前 Paper C 的证据有两个今天发现的一致性问题，**先修再写**。

## 目录与文件

- 项目：`G:\keyan\projects\rag-poison-fairness`（git repo，工作树干净，HEAD a55660f）
- 本次评估：`docs/handovers/PROJECT_ASSESSMENT_2026-12-21.md`
- Paper A 归档：`G:\keyan\submissions\IPM_2026-10_rag-poison-fairness\`（**不要动**）
- Paper C 骨架：`paper/manuscript_C_skeleton.md`
- Paper C 证据 NOTE（`results/`）：`validation_requirement_NOTE.md`、`straddle_probe_NOTE.md`、
  `simulator_failure_NOTE.md`、`calibration_negative_NOTE.md`、`testbed_impossible_NOTE.md`、
  `third_decimal_bound_NOTE.md`、`encoder_dependence_NOTE.md`、`three_way_interaction_NOTE.md`
- Paper B 草稿：`paper/manuscript_B_adaptive_v1.md`（5,714 词）

## 三篇论文状态

| | 状态 |
|---|---|
| Paper A — Adversarially Invariant Fairness Statistics | 已投 IP&M（2026-10）|
| Paper B — Fragility of Fair Retrieval Under an Informed Attacker | 草稿 5,714 词 |
| Paper C — The Interleaving Condition | 骨架 + 23 NOTE，**无正文** |

## Paper C 的论点（一句话）

在 RAG 里，per-group 公平性监测器只能在「注入段与干净分数在第 k 名处交错」的检索上被验证；
这个交错是否出现是（语料×攻击×编码器）配置的性质，不是攻击的性质；给出一个一分钟的
instrument（interleaving rate）和功效需求（~280 格 vs 最多 47 格）。

## ⚠️ 今天发现的两个数据一致性问题（写稿前必须修）

1. **top_k 杠杆被推翻**：`validation_requirement_NOTE.md` 记录「top_k 从 5→40 把 yield 从 3 提到 24/144」。
   今天在最好的配置上扫 k=5,8,10,20,40：**contriever+投影 47→43→33→15→5（单调下降）**；
   e5-large 13→15→13→5→7；gte-base 4→4→3→7→6。
   原因定位：`run_experiment.apply_attack` 构造 `PoisonSpec` 时**没传 `align_min_frac`**（配置写了 0.02 但没被读）；
   我的 breadth 脚本用 `sorted(strata)` 而 run_experiment 用插入顺序 → seed 偏移落在不同 stratum → 抽到不同 poison。
   **「top_k 有帮助」可能只是某个种子的偶然——需要用两种 seed 序重跑确认。**

2. **breadth 脚本的 `gdist` 把注入段排除在群组分布之外**：`gdist(ids, dg, ds, groups)` 拿 id 查 `bundle.docs`
   建的映射——注入段不在里 → 被丢掉。官方 `evaluate_query` 读 Document 的 group/stance（包含注入段）。
   实测：对象法 drift 与提交一致 168/192，映射法 132/192；**两者都给出 36 cells，但 24 条查询 drift 不同**。
   → **30 配置那张表要用 evaluate_query 官方口径重算。**

相关脚本：`analysis/topk_on_best_config.py`、`analysis/diag_gdist_poison_excluded.py`、`analysis/breadth_three_corpora.py`。

## 新读的文献（2026-12-21 检索）

- **Prevented is Not Protected: What Attack Success Rate Hides about RAG**, arXiv 2610.40742 (2026-10, Dahal & Xiong)
  — 评估批判：ASR 掩盖 defense-induced failures；提出 matched-query 「Aligned RAG Evaluation」协议。
  **与 Paper C 同 genre 的最直接邻居，写稿需正面区分。** https://arxiv.org/abs/2610.40742
- **Retriever as an Attack Surface: Exploring Fairness Vulnerabilities in RAG**, ACM 2026, DOI 10.1145/3799682.3841088
  — 检索器级的对抗排序策略（AFA-RL，RL 学 adversarial ranking policy）。**与 Paper B 直接相邻。**
- **BiasRAG / Your RAG is Unfair**（EMNLP 2025, aclanthology 2025.emnlp-main.804）— 已是 Paper A 的 [13]。
- **Retrieved But Not Reliable: A Survey on Attacks and Defenses in RAG**（Findings EMNLP 2026, 2026.findings-emnlp.1269）
- **A Survey of Secure Retrieval-Augmented Generation**（Findings EMNLP 2026, 2026.findings-emnlp.241）
- **Towards Trustworthy RAG for LLMs: A Survey**（ACM Computing Surveys, DOI 10.1145/3837074）
- **EmbedGuard**（Zenodo 23032135）— 四层检测/溯源架构，含 retrieval-distribution monitoring。
- **Are We on the Right Way for Assessing Document RAG?**（Double-Bench, arXiv 2508.03644）
- **A Coin Flip for Safety: LLM Judges Fail to Reliably Measure Adversarial Robustness**（ICML 2026）
  — 另一篇评估批判（Jailbreak judge 不可靠）。
- **The Benchmark Illusion**（Zenodo 18223209, 2026-01）
- 新出现的 RAG 公平性 reranker：Fair Greedy Reranker (FGR) + Residual Slate Bias Estimator (RSBE)（ACL Anthology, Zhe Fu 等）

## 用户的最新要求

- **第一步（数据修复）暂时不做**；先找论文读、评估是否继续。
- 「起码这次再投稿一篇和 ipm 差不多的期刊」，或者**微调方向**，或者**看一看别的与 ai 安全相关的方向**。
- 用户觉得上下文太长，**建议新开会话继续**（本文件就是交接）。

## 待定

- 继续 Paper C（修数据后）→ 投哪家（IP&M 本身？Information Sciences / KBS / ESWA 等 IP&M 级）？
- 还是微调方向 / 换 AI 安全别的题目？
