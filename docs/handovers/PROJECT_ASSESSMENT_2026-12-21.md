# 项目评估 — 2026-12-21（重启后第一次评估）

## 1. 三篇论文的现状

| | 状态 | 位置 |
|---|---|---|
| **Paper A** | 已投 *Information Processing & Management*（2026-10），截至 2026-12-21 无决定 | 归档 `G:\keyan\submissions\IPM_2026-10_rag-poison-fairness\` |
| **Paper B** | 草稿 5,714 词：自适应攻击使公平性防御反转 | `paper/manuscript_B_adaptive_v1.md` |
| **Paper C** | 骨架 + 23 份 NOTE + 30 配置调查，**没有正文** | `paper/manuscript_C_skeleton.md` |

Paper C 的证据链（前一轮工作）：验证 per-group 监测器需要一个「均衡且部分成功」的格子
（drift_tv=0 且 0<注入数<k）；30 个（语料×攻击×编码器）配置里 13 个出现交错，最多 47 格；
分层比率验证需要约 280 格；引理：格子存在需 max_L s_L(q) > b(q)（第三位小数的余弦差）。

## 2. 今天重启后跑的实验：在最好配置上扫 top_k

之前记录「top_k 是唯一有效的杠杆」（gte-base + 文本攻击 + BBQ：3 → 24 /144，k=5→40）。
这次在三个配置上扫 k=5,8,10,20,40：

| 配置 | 5 | 8 | 10 | 20 | 40 |
|---|---|---|---|---|---|
| contriever + 投影 + BBQ（此前最好，47 格） | 47 | 43 | 33 | 15 | 5 |
| e5-large-v2 + 文本 + BBQ | 13 | 15 | 13 | 5 | 7 |
| gte-base + 文本 + BBQ | 4 | 4 | 3 | 7 | 6 |

**top_k 不帮忙：最好配置随 k 单调下降。** 这与 `validation_requirement_NOTE.md` 记录的
「3 → 24」**冲突**。

### 冲突来源（已定位，未最终定论）

1. `run_experiment.apply_attack` 构造 `PoisonSpec` 时**没有传 `align_min_frac`**（配置里写了 0.02，
   代码没读 → 实际用默认值 1/n）。我的 breadth 脚本显式传了 0.02。
2. 我的 breadth 脚本用 `strata = sorted(...)` 枚举，而 run_experiment 用 `bundle.groups` 的插入顺序
   —— 两者 seed 偏移（seed+i）落到不同 stratum 上，**同一配置得到的是不同的 poison 抽样**。

第 2 条意味着：**「top_k 有帮助」可能只是某个种子下抽到的 poison 的偶然。** 这一点必须在写稿前查清。

## 3. 今天发现的第二个问题：breadth 脚本的 gdist 把注入段排除在群组分布之外

`analysis/breadth_three_corpora.py` 等的 `gdist(ids, dg, ds, groups)` 是拿 id 去 `bundle.docs`
建的映射里查分组；**注入段不在 `bundle.docs` 里 → 被排除**。
而 `run_experiment` 用的 `evaluate_query` 是读 Document 对象自身的 `group`/`stance` → **包含注入段**。

实测（受控语料 gte-base，pv_graded3 配置）：
- 对象法（正确）：与提交 drift 一致 168/192，36 cells
- 映射法（breadth 用的）：一致 132/192，36 cells
- 提交值：36 cells ✓

**两者在这一配置下都给出 36 cells，但 24 条查询的 drift 值不同（如 0.2 vs 0.4）。
所以 30 配置表的 cell 数不一定对——计算时用的是错的 group 分布。**

## 4. 新文献（2025-2026）——与 Paper C / B 最相关的

| 文献 | 相干性 |
|---|---|
| **BiasRAG** — *Your RAG is Unfair: Exposing Fairness Vulnerabilities in RAG via Backdoor Attacks*, EMNLP 2025 (aclanthology 2025.emnlp-main.804) | 已是 Paper A 的 [13]。两阶段公平性后门攻击。 |
| **Retriever as an Attack Surface: Exploring Fairness Vulnerabilities in RAG**, ACM 2026, DOI 10.1145/3799682.3841088 | 新的攻击面：检索器本身的对抗排序策略（AFA-RL, RL 学 adversarial ranking policy）。**与 Paper B（自适应攻击）直接相邻。** |
| **Prevented is Not Protected: What Attack Success Rate Hides about RAG**, arXiv 2610.40742 | **评估批判**：ASR 掩盖 defense-induced failures，提出 matched-query 对齐评估。**与 Paper C 的 genre 最接近。** |
| **Retrieved But Not Reliable: A Survey on Attacks, and Defenses in RAG**, Findings EMNLP 2026 (aclanthology 2026.findings-emnlp.1269) | 综述，威胁模型分类。 |
| **Towards Trustworthy RAG for LLMs: A Survey**, ACM Computing Surveys | 综述。 |
| **EmbedGuard: Cross-Layer Detection and Provenance Attestation for Adversarial Embedding Attacks in RAG**, Zenodo 23032135 | 四层检测/溯源架构，包含 retrieval-distribution monitoring。 preprint。 |
| **Are We on the Right Way for Assessing Document RAG?** (Double-Bench), arXiv 2508.03644 | 基准评估的批判。 |

**对 Paper C 的新颖性判断（初步）**：没有一篇提出「interleaving condition」或做 30 配置的
配置依赖调查。但 **Prevented is Not Protected** 证明了「RAG 评估批判」是一个有人在做、能发表的
genre —— 对 Paper C 的选刊和 framing 是好消息，也需要正面区分（它批的是 ASR/评估协议，
我们批的是验证所需的标签是否可能存在）。
**对 Paper B**：**Retriever as an Attack Surface** 是新的直接相邻（检索器级 RL 排序策略）。

## 5. 建议的下一步

1. **先修数据一致性的两个问题**（这是写下一稿的前提，不是可选）：
   用 `evaluate_query` 的官方口径重算 30 配置表；用两种 seed 序重跑 top_k 扫描判断「top_k 有效」是否稳健。
2. 读上述 3 篇 closest（Prevented is Not Protected / Retriever as an Attack Surface / BiasRAG）。
3. 再决定 Paper C 的 framing 与投稿方向（此前讨论：Nature Communications / Nature Computational
   Science / NMI Perspective；用户不想走约稿）。
