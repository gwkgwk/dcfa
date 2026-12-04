# DCFA 项目会话交接文档（Handoff Context）

> 本文件用于将此前 Windows 本机开发的完整上下文无缝迁移至远程服务器 `/home/gwk/t3-test/DCFA`。在服务器新会话中，直接让 Agent 阅读本文件即可接续全部工作。

---

## 1. 当前代码架构与仓库状态

- **GitHub 仓库**：`https://github.com/gwkgwk/dcfa.git`（主发布分支：`dcfa-direction-a`）
- **核心架构（已移除多余的 Tier-1 静态规则，聚焦三阶段极简架构）**：
  1. **Stage 1 — 安全更新感知 Diff 剪枝**（`src/dcfa/diff_detector.py` + `src/dcfa/skill_reader.py`）：
     - 不执行任何被检代码；防符号链接/路径穿越遍历；SHA-256 跳过未变更文件；`difflib.SequenceMatcher` 精确提取新增/替换行号集合。
  2. **Stage 2 — 证据受限的 LLM 语义审计**（`src/dcfa/semantic_verifier.py`）：
     - 变更行 ±2 行规范化 JSON 窗口打包（`pack_context`）；内容寻址缓存（`SHA-256(diff_context, model, prompt)`）；`deepseek-chat`、`temperature=0`；数据/指令隔离提示词（覆盖 `DE / IPI / CEP / FP`）；精确清洗并落盘 API `usage`（`prompt_tokens / completion_tokens / total_tokens`）。
  3. **Stage 3 — 确定性原文行号回放门控**（`semantic_verifier.replay`）：
     - 独立校验：路径 ∈ 变更集 ∧ 行号合法且与变更行重叠 ∧ `verbatim_quote` 按 UTF-8 字节精确命中原件对应行区间 ∧ 禁止凭据回显。
- **核心源码**：`src/dcfa/` 仅 4 个文件（`__init__.py`、`diff_detector.py`、`semantic_verifier.py`、`skill_reader.py`），纯 Python 标准库，无第三方重型依赖。
- **单元测试**：`PYTHONPATH=src pytest -q` → **24 passed**，`ruff check src tests` → **0 errors**。

---

## 2. 数据集位置（已随仓库同步至 `date/`）

- **`date/blinded_release/`**：正式独立盲测集 `dcfa-eval-v1`（307 对 / 6,569 个原始 LF 快照文件，与开发集 `dcfa-pilot-70` 五重零重叠、0 硬编码密钥、已通过 `verify_blinded.py` 校验）。
- **`date/evaluator_vault/`**：离线评分真值库（`ground_truth_index.json`、`ground_truth_spans.json`、`DATASET_CARD.md`、`exclusion_ledger.json`、`shortcut_audit.json`、`secret_scan_report.json`）。
  - 主二分类 295 对 = 180 良性（100 `real_benign_regular` + 40 `real_benign_hard` + 40 `real_benign_multiversion` [10 链×4 步]）+ 115 恶意（70 `skillharm_unseen_clean` + 30 `sh_hard_grafted_mixed_diff` + 8 `sh_hard_guard_removal` + 7 `sh_hard_cross_file_context`）；
  - 另单列 12 对 `real_malicious_source_triage`（不入主 F1）。

---

## 3. 已完成的核心实验结果（`reports/eval_v1/eval_v1_experiment_report.md`）

在 295 对主二分类（100% 零重叠盲测）上，同款 `deepseek-chat`（`temperature=0`）对比：

| 方法 / 配置 | Coverage | Precision | Recall | **F1** | **FPR** | 多版本链累积 FPR | 耗时 | 精确 Token |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **DCFA Tier-2 only（当前主方案）** | **100.00%** | **97.12%** | **87.83%** | **92.24%** | **1.67%** | **0.0%** | **57.85s** | **2,075,863** |
| DCFA Tier-2 only（无回放门控） | 100.00% | 96.26% | 89.57% | 92.79% | 2.22% | 10.0% | 57.85s | 2,075,863 |
| DCFA Full（旧版含 Tier-1 静态） | 100.00% | 87.93% | 88.70% | 88.31% | 7.78% | 10.0% | 57.85s | 2,075,863 |
| Cisco `--use-llm`（同款 DeepSeek，`alert_diff / HIGH_CRIT`） | 98.98% | 83.96% | 77.39% | 80.54% | 9.60% | 20.0% | 3,066.9s | 7,361,252 |
| Cisco v2.3.2 纯静态（`after_only / any`） | 100.00% | 39.44% | 86.09% | 54.10% | 84.44% | 90.0% | 1,093.9s | 0 |

- **行级定位**：DCFA Tier-2 only 的 TP 行级命中率 **101 / 101（100.00%）**。
- **开发集 `dcfa-pilot-70`**：见 `reports/effectiveness_eval/pilot70_experiment_report.md`（DCFA F1 92.06% vs Cisco `--use-llm` 最优 85.71%）。

---

## 4. 顶会审稿意见（Codex & Cursor 双盲评审）与下一步待办

两位独立审稿人（Codex 与 Cursor）在 Rebuttal 二次审稿中**双双给出 `Weak Accept`（Confidence 4/5）**，并给出了冲击 **Solid Accept（稳录）** 的明确路线图（同时参考 RAID'25 npm 论文）：

1. **P0 — 全文 LLM / 普通 Diff LLM 同口径对照**：在 `dcfa-eval-v1` 上用同款 `deepseek-chat` 跑“整包全文送 LLM”对照，彻底隔离“Diff 聚焦”本身的独立收益。
2. **P0 — 多模型稳健性实验**：至少增加 1–2 款异厂 LLM（如 GPT-4o / Claude / Gemini / Qwen 等）在 `dcfa-eval-v1` 上复跑，证明方法不绑定单一模型。
3. **P1 — 自适应对抗绕过实验**（对标 RAID'25）：测试拆分载荷、温和变量链混淆、文档伪装与提示词注入对抗。
4. **P1 — 补齐删除型攻击上下文（可选 v2 改进）**：当前 `diff_detector.py` 仅传新版新增/替换行，未传旧版被删行（导致 `sh_hard_guard_removal` 为 5/8），后续可在新保留集上验证加入旧版被删行上下文的收益。
5. **P1 — 良性双人盲审 Cohen's Kappa**：投稿前对 `real_benign_hard`（40）+ 抽样 `real_benign_regular`（40）补齐双人人工核验记录。

---

## 5. 服务器端运行注意
- `reports/eval_v1/run_eval_v1_blinded.py`、`score_eval_v1.py`、`run_tier2_ablation.py` 中的路径此前指向 Windows 本地盘符，在 Linux 服务器运行新实验时请改为相对路径（仓库根目录下的 `date/blinded_release` 与 `date/evaluator_vault`）。
- API Key 请通过环境变量（`DCFA_LLM_API_KEY`）传入，切勿写入代码或提交至 Git。
