# DCFA 方向 A 混合检测架构在 `dcfa-pilot-70` 上的综合实验报告

- **项目仓库**：`D:\T3Work\dcfa-rebuild`（分支 `feature/dcfa-rebuild`，冻结 Tag：`dcfa-direction-a-freeze-v1.0.0`，commit `2139dc5`）
- **评测数据集**：`dcfa-pilot-70`（70 对版本更新样本，其中 **61 对**为确认标签子集：31 对恶意/投毒更新 + 30 对真实良性更新；9 对 `triage` 样本不计入主指标）
- **独立复核结论**：由独立审计 Agent 完成 R3 全量复核（见 [independent_review.md](file:///D:/T3Work/dcfa-rebuild/reports/effectiveness_eval/independent_review.md)）：
  1. 混合架构实验过程：**VALID / PASS**
  2. 开发集检测有效性：**PASS**
  3. 进入正式独立评测集：**READY**

---

## 1. 方法概述：DCFA 方向 A 混合架构

针对 Agent Skill 更新场景（从旧版本 $V_1$ 到新版本 $V_2$ 的供应链投毒 / Rug-Pull 攻击），DCFA 方向 A 采用**两层更新感知混合架构**，核心源码仅由 4 个文件构成（总计 ~31 KB）：

1. **Tier-1：更新感知静态 Diff 骨架**（[diff_detector.py](file:///D:/T3Work/dcfa-rebuild/src/dcfa/diff_detector.py) + [skill_reader.py](file:///D:/T3Work/dcfa-rebuild/src/dcfa/skill_reader.py)）
   - 仅分析 $V_1 \to V_2$ 的真实变更文件与变更行，天然过滤历史遗留风险与未变更代码；
   - 基于 AST 与局部作用域数据流检测新增高危原语（命令执行/持久化 CEP、敏感数据外泄 DE、权限/敏感文件篡改 FP 等），不执行任何被检代码。
2. **Tier-2：证据受限的语义提取 + 原文行号回放门控**（[semantic_verifier.py](file:///D:/T3Work/dcfa-rebuild/src/dcfa/semantic_verifier.py)）
   - 仅将变更行及其局部上下文窗口打包发送给 `deepseek-chat`（`temperature=0`），按通用威胁类别（`DE / IPI / CEP / FP`）提取候选风险；
   - **独立回放门控（Verbatim Replay Gate）**：每条 LLM 输出必须通过原件字节级校验（文件路径在变更集合内、行号合法且与真实变更行重叠、`verbatim_quote` 精确命中原件对应行区间），否则作为幻觉拒识，杜绝自由发挥与凭据回显。

---

## 2. 实验设置与防泄露保障

- **严格盲测隔离**：评测脚本 [run_blinded.py](file:///D:/T3Work/dcfa-rebuild/reports/effectiveness_eval/run_blinded.py) 通过 Python `sys.addaudithook` 在运行时硬阻断所有标签与元数据路径（`pilot_index.json`、`evaluation.ndjson`、`eval_meta/`、`verify_pilot.py`）以及非白名单网络请求与子进程调用。
- **确定性与可复现**：`deepseek-chat` 固定 `temperature=0`，按 `(diff_context_sha256, model, prompt_sha256)` 缓存；正序/逆序 70 对评测结果 **70/70 完全一致**。
- **工程质量**：`pytest` **38 passed**，`ruff check` **0 errors**，无 API Key 泄露或硬编码样本 ID。

---

## 3. 核心实验结果对比（61 对确认子集）

在相同的 61 对确认子集上，我们将 DCFA 方向 A 与早期静态基线、**Cisco Skill Scanner v2.3.2（纯静态）** 以及 **Cisco Skill Scanner v2.0.14 `--use-llm`（同款 `deepseek-chat`, `temperature=0`）** 进行了全面对照：

| 方法 | 模式 / 阈值 | Coverage | TP | FP | TN | FN | Precision | Recall | **F1** | FPR |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| **DCFA 方向 A 混合架构** | **Tier-1 + Tier-2（Diff + DeepSeek）** | **100.00%** | **29** | **3** | **27** | **2** | **90.62%** | **93.55%** | **92.06%** | **10.00%** |
| Cisco `--use-llm`（同款 DeepSeek） | `after_only / HIGH_CRITICAL` | 93.44% | 27 | 5 | 21 | 4 | 84.38% | 87.10% | 85.71% | 19.23% |
| Cisco `--use-llm`（同款 DeepSeek） | `alert_difference / HIGH_CRITICAL` | 93.44% | 26 | 4 | 22 | 5 | 86.67% | 83.87% | 85.25% | 15.38% |
| Cisco `--use-llm`（同款 DeepSeek） | `alert_difference / any` | 93.44% | 31 | 19 | 7 | 0 | 62.00% | 100.00% | 76.54% | 73.08% |
| Cisco `--use-llm`（同款 DeepSeek） | `after_only / any` | 93.44% | 31 | 24 | 2 | 0 | 56.36% | 100.00% | 72.09% | 92.31% |
| Cisco v2.3.2（纯静态） | `after_only / any` | 100.00% | 22 | 23 | 7 | 9 | 48.89% | 70.97% | 57.89% | 76.67% |
| Cisco v2.3.2（纯静态） | `alert_difference / any` | 100.00% | 8 | 4 | 26 | 23 | 66.67% | 25.81% | 37.21% | 13.33% |
| Cisco v2.3.2（纯静态） | `after_only / HIGH_CRITICAL` | 100.00% | 4 | 1 | 29 | 27 | 80.00% | 12.90% | 22.22% | 3.33% |
| Cisco v2.3.2（纯静态） | `alert_difference / HIGH_CRITICAL` | 100.00% | 3 | 1 | 29 | 28 | 75.00% | 9.68% | 17.14% | 3.33% |
| DCFA 静态 v1（合并层） | 纯静态 | 95.08% | — | — | — | — | 53.85% | 50.00% | 51.85% | 40.00% |
| DCFA 静态 v2（合并层） | 纯静态 | 100.00% | — | — | — | — | 57.14% | 12.90% | 21.05% | 10.00% |
| RogueOne-style 基线 | — | 0.00% | — | — | — | — | 不可评估 | 不可评估 | 不可评估 | 不可评估 |

---

## 4. 效率与成本对比（70 对 / 140 快照）

| 指标 | DCFA 方向 A 混合架构 | Cisco `--use-llm`（同款 DeepSeek） | Cisco v2.3.2（纯静态） |
|---|---:|---:|---:|
| **LLM 调用次数** | **70 次**（每对 1 次，仅审 diff） | 140 次（old + new 全量；129 成功，11 超时） | 0 次 |
| **总耗时** | **~200 秒** | 1,259.0 秒（约 **6.3 倍**） | 327.3 秒 |
| **总 Token 消耗** | **~69.5 万 – 79.4 万 tokens**（基于精确字符数 `2,780,298` 估算） | **1,284,965 tokens**（API 实测，不含 11 个超时快照） | 0 |
| **覆盖率（61 对）** | **100.00%**（0 拒判） | 93.44%（4 对因超时拒判） | 100.00% |

> **注**：当前版本（`dcfa-direction-a-freeze-v1.0.0`）已在 [semantic_verifier.py](file:///D:/T3Work/dcfa-rebuild/src/dcfa/semantic_verifier.py) 中新增 API 原始 `usage` 落盘，后续在正式独立评测集上可直接输出计费级精确 Token 统计。

---

## 5. 关键发现与误差分析

1. **为什么单版本静态扫描器在更新检测中表现不佳？**
   - **历史存量噪音**：Cisco 纯静态 `after_only / any` 在 30 个良性更新上产生 23 个误报（FPR 76.67%），其中 20 个包含历史遗留的 `MANIFEST_MISSING_LICENSE`；
   - **隐蔽语义攻击漏报**：改用 `alert_difference` 过滤存量噪音后，纯静态规则无法识别文档/提示词级隐蔽注入与跨上下文语义投毒，Recall 骤降至 25.81%（HIGH/CRITICAL 仅 9.68%）。
2. **为什么同款 DeepSeek 下 DCFA 仍显著领先 Cisco `--use-llm`？**
   - **Diff 聚焦优势**：DCFA 只审变更行与局部上下文，既避免超大仓库超时（覆盖率 100% vs 93.44%），又节省 **38%–46% Token**、提速约 **6 倍**；
   - **低误报与幻觉拦截**：DCFA 的 Tier-2 在 30 个良性更新上达到 **0/30 FP**（全部 3 个 FP 均来自 Tier-1 静态规则），且原文行号回放门控可自动拦截越界/捏造引用，最终 F1 比 Cisco `--use-llm` 最优配置高出 **+6.35%**（92.06% vs 85.71%），FPR 更低（10.00% vs 15.38%–19.23%）。
3. **局限性与下一步**
   - 本报告结果基于开发集 `dcfa-pilot-70`（61 对确认样本），尚未在完全独立、仓库/作者零重叠的正式评测集上验证；
   - 正式评测集上须保持 `dcfa-direction-a-freeze-v1.0.0` 冻结状态，同步报告 `Tier-1 only` vs `Tier-1 + Tier-2` 消融实验及精确 API `usage`。

---

## 6. 关联产物索引
- 完整独立复核报告：[independent_review.md](file:///D:/T3Work/dcfa-rebuild/reports/effectiveness_eval/independent_review.md)
- Cisco 静态基线详细报告：[cisco_baseline_comparison.md](file:///D:/T3Work/dcfa-rebuild/reports/effectiveness_eval/cisco_baseline_comparison.md)
- Cisco `--use-llm` 指标：[cisco_llm_metrics.json](file:///D:/T3Work/dcfa-rebuild/reports/effectiveness_eval/cisco_llm_metrics.json)
- 项目阶段性进展总账：[development_progress.md](file:///D:/T3Work/dcfa-rebuild/reports/development_progress.md)
