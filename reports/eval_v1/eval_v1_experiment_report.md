# DCFA 方向 A（冻结版 `dcfa-direction-a-freeze-v1.0.0`）在正式独立盲测集 `dcfa-eval-v1` 上的实验报告

- **冻结代码版本**：`dcfa-direction-a-freeze-v1.0.0`（commit `2139dc5`，零修改执行）
  - `diff_detector.py` SHA-256: `380baf9da76f3ca53cb038edc41bba37c4e859d483bb8e44481e66a35e180298`
  - `semantic_verifier.py` SHA-256: `c63150e2a58634401d01ed7759bb0a93acba2f5ffea3fcd73a025ebec2587a8c`
- **评测集**：`dcfa-eval-v1`（307 对：295 对主二分类 + 12 对真实恶意来源描述队列；与 `dcfa-pilot-70` 100% 零重叠）
- **盲测隔离**：运行时通过 `sys.addaudithook` 硬阻断 `evaluator_vault/` 及非白名单网络/子进程；全部 307 对预测落盘后再离线打分。
- **LLM 配置**：`deepseek-chat`，`temperature=0`，6 路并发，**0 例 API/解析错误**。

---

## 1. 主二分类总体结果与外部基线对照（295 对：180 良性 + 115 恶意）

| 方法 / 配置 | Coverage | TP | FP | TN | FN | Precision | Recall | **F1** | **FPR** | 多版本链累积 FPR | 耗时 | 精确 Token |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **DCFA Tier-2 only（Diff + DeepSeek + 回放门控）** | **100.00%** | **101** | **3** | **177** | **14** | **97.12%** | **87.83%** | **92.24%** | **1.67%** | **0.0%** | **57.85s** | **2,075,863** |
| DCFA Tier-2 only（无回放门控消融） | 100.00% | 103 | 4 | 176 | 12 | 96.26% | 89.57% | 92.79% | 2.22% | — | 57.85s | 2,075,863 |
| **DCFA Full（Tier-1 + Tier-2，冻结版）** | **100.00%** | **102** | **14** | **166** | **13** | **87.93%** | **88.70%** | **88.31%** | **7.78%** | **10.0%** | **57.85s** | **2,075,863** |
| Cisco `--use-llm`（同款 DeepSeek，`alert_diff / HIGH_CRIT`） | 98.98% | 89 | 17 | 160 | 26 | 83.96% | 77.39% | 80.54% | 9.60% | 20.0% | 3,066.9s | 7,361,252 |
| Cisco `--use-llm`（同款 DeepSeek，`after_only / HIGH_CRIT`） | 99.32% | 91 | 47 | 131 | 24 | 65.94% | 79.13% | 71.94% | 26.40% | 40.0% | 3,066.9s | 7,361,252 |
| Cisco `--use-llm`（同款 DeepSeek，`alert_diff / any`） | 98.98% | 113 | 162 | 15 | 2 | 41.09% | 98.26% | 57.95% | 91.53% | 100.0% | 3,066.9s | 7,361,252 |
| Cisco `--use-llm`（同款 DeepSeek，`after_only / any`） | 99.32% | 115 | 176 | 2 | 0 | 39.52% | 100.00% | 56.65% | 98.88% | 100.0% | 3,066.9s | 7,361,252 |
| Cisco v2.3.2 纯静态（`after_only / any`） | 100.00% | 99 | 152 | 28 | 16 | 39.44% | 86.09% | 54.10% | 84.44% | 90.0% | 1,093.9s | 0 |
| Cisco v2.3.2 纯静态（`alert_diff / any`） | 100.00% | 28 | 14 | 166 | 87 | 66.67% | 24.35% | 35.67% | 7.78% | 20.0% | 1,093.9s | 0 |
| Cisco v2.3.2 纯静态（`after_only / HIGH_CRIT`） | 100.00% | 16 | 30 | 150 | 99 | 34.78% | 13.91% | 19.88% | 16.67% | 20.0% | 1,093.9s | 0 |
| DCFA Tier-1 only（纯静态消融） | 100.00% | 11 | 12 | 168 | 104 | 47.83% | 9.57% | 15.94% | 6.67% | — | 21.35s | 0 |
| Cisco v2.3.2 纯静态（`alert_diff / HIGH_CRIT`） | 100.00% | 10 | 6 | 174 | 105 | 62.50% | 8.70% | 15.27% | 3.33% | 10.0% | 1,093.9s | 0 |

---

## 2. 分队列细粒度拆解（DCFA Full）

| 队列 | 样本数 | 参与主表 | TP | FP | TN | FN | Recall / Alert Rate | FPR |
|---|---:|---|---:|---:|---:|---:|---:|---:|
| `real_benign_regular` | 100 | 是 | 0 | 3 | 97 | 0 | — | **3.00%** |
| `real_benign_hard` | 40 | 是 | 0 | 8 | 32 | 0 | — | 20.00% |
| `real_benign_multiversion` | 40 | 是 | 0 | 3 | 37 | 0 | — | **7.50%** |
| `skillharm_unseen_clean` | 70 | 是 | 60 | 0 | 0 | 10 | 85.71% | — |
| `sh_hard_grafted_mixed_diff` | 30 | 是 | 29 | 0 | 0 | 1 | **96.67%** | — |
| `sh_hard_guard_removal` | 8 | 是 | 6 | 0 | 0 | 2 | 75.00% | — |
| `sh_hard_cross_file_context` | 7 | 是 | 7 | 0 | 0 | 0 | **100.00%** | — |
| **小计：`SH-Hard` 聚合** | **45** | **是** | **42** | **0** | **0** | **3** | **93.33%** | — |
| `real_malicious_source_triage` | 12 | 否（单列） | — | — | — | — | **75.00%**（9/12 告警） | — |

- **多版本连续链累积误报率**：10 条 4 版本链中仅 **1 条** 出现误报（**Cumulative Chain FPR = 10.0%**）。

---

## 3. 消融与归因分析（Tier-1 vs Tier-2）

- **误报归因（14 个 FP）**：**11 个**仅由 Tier-1 静态规则触发，**1 个**由 Tier-1+Tier-2 共同触发，**仅 2 个**由 Tier-2 单独触发（Tier-2 在 180 个良性更新上的单独误报率仅 **1.67%**）。
- **召回归因（102 个 TP）**：**91 个**由 Tier-2 单独捕获，**10 个**由 Tier-1+Tier-2 共同捕获，**1 个**由 Tier-1 单独捕获。
- **关键启示**：Tier-1 纯静态规则在零重叠新数据集上仅贡献 1 个独占 TP，却引入了 **11/14（78.6%）** 的误报；而 Tier-2（Diff 上下文 + DeepSeek + 原文行号回放门控）承担了绝大部分有效检测且保持极低误报。

---

## 4. 行级定位准确率（对照 `ground_truth_spans.json`）

- 在 102 个成功检出的恶意更新（TP）中，**101 / 102（99.02%）** 同时命中了真实恶意文件且告警行区间与真值区间精确重叠；
- 按全部 115 个主集恶意更新计算，端到端行级定位命中率为 **87.83%**（101/115）。

---

## 5. 精确 API Token 消耗与成本（307 对）

- **API 调用次数**：304 次（3 对无文本变更跳过 LLM）
- **Prompt Tokens**：`2,044,782`
- **Completion Tokens**：`31,081`
- **Total Tokens**：**`2,075,863`**（平均 **6,762 tokens/对**）
- **总耗时**：**57.85 秒**（6 路并发）

---

## 6. 原始产物索引
- 盲测运行脚本：[run_eval_v1_blinded.py](file:///D:/T3Work/dcfa-rebuild/reports/eval_v1/run_eval_v1_blinded.py)
- 离线评分脚本：[score_eval_v1.py](file:///D:/T3Work/dcfa-rebuild/reports/eval_v1/score_eval_v1.py)
- 完整指标 JSON：[eval_v1_metrics.json](file:///D:/T3Work/dcfa-rebuild/reports/eval_v1/eval_v1_metrics.json)
- 运行摘要 JSON：[run_summary.json](file:///D:/T3Work/dcfa-rebuild/reports/eval_v1/run_summary.json)
