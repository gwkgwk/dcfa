# DCFA 增量检测有效性评估 — 独立核查报告

- **核查角色**：独立审查智能体（只读核查；除本文件外未改写任何源码/测试/数据集/其他报告）
- **核查工作区**：`D:\T3Work\dcfa-rebuild`
- **核查对象**：`src/dcfa/diff_detector.py`；`reports/effectiveness_eval/`（盲测基线 70 对）
- **核查时间**：2026-12-02

## 总裁定

| 维度 | 裁定 | 说明 |
|---|---|---|
| **基线实验过程** | **VALID / PASS** | 盲测隔离、预测/评分分离、指标可复现、既有源码零篡改、新增单测与新增文件 Ruff 通过 |
| **当前检测器有效性** | **NOT PASS（未达标）** | 开发集上未建立可用的平衡有效性：Tier-1 Recall 仅 28.57%；Tier-1+Tier-2 Precision 53.85% / FPR 40.00% |

---

## 1. 无数据泄漏与盲测隔离

### 1.1 证据审阅

`reports/effectiveness_eval/run_blinded.py`：

- 预测阶段仅导入 `dcfa.diff_detector.detect_update`，读取 `pilot_inputs.json` 与 `pairs/`。
- 在 `main()` 中调用 `sys.addaudithook(audit)`，对 `open` / `os.scandir` / `os.listdir` 阻断路径部件命中：
  - `pilot_index.json`
  - `eval_meta`
  - `evaluation.ndjson`
  - `verify_pilot.py`
- 额外限制：数据集根下除 `pilot_inputs.json` 与 `pairs/` 外的文件一律拒绝。
- 阻断 `subprocess.Popen` / `os.system` / `os.exec` / `os.spawn`，防止执行被检内容。
- 启动时对四个禁止路径做探测，并断言全部 `PermissionError`（`blind_run.json.blocked_probes` 记录一致）。
- 正序/逆序跑 70 对并断言结果一致（`order_consistent: 70`）。

`reports/effectiveness_eval/score.py`：

- 明确注释 “does not import or call the detector”。
- 文本检索确认：`score.py` **不**包含 `diff_detector` / `detect_update`；`run_blinded.py` **不**导入 `score`。
- 标签仅在事后评分读取 `pilot_index.json`；与预测脚本物理分离。

### 1.2 独立复验

在同等 audit hook 逻辑下独立探测：四个禁止路径全部被阻断；`pilot_inputs.json` 可正常打开。

### 1.3 结论

**通过。** 预测阶段严格启用 audit hook；检测与评分分离；未见执行 Skill 样本或修改数据集的迹象。`detect_update` 只做静态读文件与 AST/正则分析，不执行被检内容。

---

## 2. 无针对开发集的硬编码过拟合

### 2.1 审阅范围

通读 `src/dcfa/diff_detector.py`（8029 bytes；`blind_run.json.detector_sha256 = 6cdc00e25f377de4a23bc26156dadab5ab4a6b5f3ae8f4bfa4185e5eca761ac5`，与当前文件 SHA-256 一致）。

### 2.2 检查结果

- 全文检索无 `SH-` / `RB-` / `RM-` / `pilot_id` / `benign_update` / `expected_update` 等样本 ID 或标签特化。
- 规则语义均为通用静态安全线索：
  - **Tier-1（Python AST）**：`subprocess.*` / `os.system` / `eval` / `exec` / 敏感路径写删 / 源读与网络发送共现等。
  - **Tier-2（文档/非 py 文本）**：通用正则（exfil / prompt-injection / shell 关键词 / chmod 等），并配合 fence / 标题排除 / 否定语气过滤。
- 增量逻辑：SHA-256 清单差 → 新增行集合 → 新旧信号差集；无样本路径白/黑名单。

### 2.3 结论

**通过。** 未见针对 70 对开发集具体样本 ID、攻击文件名或标签的硬编码特化。规则是通用（且偏粗糙）的静态语义，而非数据驱动过拟合。

---

## 3. 统计真实性与可复现性

### 3.1 指标交叉核对

说明：交付物中无独立 `metrics.json`；权威数值在 `scores.json`，并汇总于 `effectiveness_report.md`。独立审查基于 `predictions.jsonl` + `pilot_index.json` 重算，并与 `scores.json` / 报告表交叉比对。

**确认集**：61 对（31 positive / 30 benign）；9 对 triage 不计分。Coverage = non-ABSTAIN / N。

| Mode | N | Abstain | TP | FP | TN | FN | Coverage | Precision | Recall | F1 | FPR |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Tier-1 | 61 | 3 | 8 | 3 | 27 | 20 | **95.08%** | **72.73%** | **28.57%** | 41.03% | **10.00%** |
| Tier-1+Tier-2 | 61 | 3 | 14 | 12 | 18 | 14 | **95.08%** | **53.85%** | **50.00%** | 51.85% | **40.00%** |

与任务给定目标值及 `effectiveness_report.md` 主表 **完全一致**；独立重算与 `scores.json` 数值逐项相等。

补充一致性核对：

- `predictions.jsonl`：70 行，与 `pilot_index` / `blind_run.pairs` 对齐。
- 保守召回（abstain 视为未检出）：Tier-1 8/31=25.81%；combined 14/31=45.16% — 与报告叙述一致。

### 3.2 抽样复跑（≥3 对）

使用当前 `detect_update` 对样本对独立复跑，并与 `predictions.jsonl` 比对 `verdict` / `tier` / `alerts` / `errors` / `changed_files`：

| pilot_id | 角色（Tier-1 视角） | 复跑结果 | 与 JSONL |
|---|---|---|---|
| **SH-0017** | TP | `ALERT` / Tier-1 / 1 alert | **一致** |
| **RB-0002** | FP | `ALERT` / Tier-1 / 25 alerts（多为测试脚本 `subprocess.run`） | **一致** |
| **SH-0014** | ABSTAIN | `ABSTAIN`；`dc_power_flow_reference.pdf` UTF-8 解码失败 | **一致** |

### 3.3 结论

**通过。** 混淆矩阵与指标真实可复现；抽样输出与 JSONL 一致。

---

## 4. 既有资产零篡改与回归

### 4.1 `source_integrity.json`

- 声明：`existing_python_modules: 34`，`modified: []`。
- 独立按 `source_before.json` 对 34 个既有 `src/dcfa/*.py` 重算 SHA-256：**全部匹配，modified 为空**。
- `diff_detector.py` **不在** `source_before` 中（确认为新增模块，而非改旧文件冒充）。

### 4.2 新增单测与 Ruff（独立复跑）

环境：`D:\T3Work\dcfa-rebuild\build\effectiveness-venv\Scripts\python.exe`

| 检查 | 结果 |
|---|---|
| `pytest -q tests/unit/test_diff_detector.py` | **6 passed** |
| `ruff check`（`diff_detector.py` + `test_diff_detector.py` + `run_blinded.py` + `score.py`） | **All checks passed**（与 `ruff_new.txt` 一致） |

### 4.3 全量回归与 P16 归档差异

报告记载：全量 `1131 passed, 2 failed, 1 skipped`（`pytest.txt`）；隔离 venv 定向复检 7 passed / 1 failed（`pytest_recheck.txt`）。

失败归因核查：

1. **`test_import`（P03）**：隔离解释器 `python -I` 下 `ModuleNotFoundError: No module named 'dcfa'` — 环境/安装路径问题，**非**本次检测器逻辑篡改。
2. **`test_p16_05_example_config_replays_archived_analysis_identically`（P16）**：归档 `docs/P16-analysis.json` 中的 AST dump **不含** `keywords=[]` / `type_ignores=[]`；当前运行时 `ast.dump(...)` **包含**这两项（例：`Call(..., args=[Constant(value=2)], keywords=[])` 与 `Module(..., type_ignores=[])`）。差异来自 Python AST 序列化形态变化，**不是**改写了受保护实现或归档文件。报告中的 P16 原因说明 **属实**。

### 4.4 结论

**通过（就“既有核心源码零篡改 + 新增资产自检”而言）。** 全库回归并非 100% 绿，但失败可解释且与本次增量检测交付无因果篡改关系。

---

## 5. 客观评估结论与改进建议

### 5.1 过程裁定

**基线实验过程：VALID / PASS。**

满足：盲测隔离、无标签泄漏、无数据集改动、无样本执行、无开发集硬编码、指标可复现、既有源码哈希不变。

### 5.2 有效性裁定

**当前检测器有效性：NOT PASS（未达标）。**

理由（开发集确认指标）：

- Tier-1：Precision 尚可（72.73%），但 **Recall 28.57%** 过低；大量正例落在文档载体 / 非 Python / 语义差集抑制。
- Tier-1+Tier-2：Recall 升至 50%，但 **Precision 53.85%、FPR 40.00%** — 文档正则与宽泛 CEP/网络共现造成大量良性误报。
- 3 个 PDF 载体正例因变更文件解码失败触发整对 `ABSTAIN`（覆盖缺口优先策略），进一步削弱实用召回。
- 交付方自述 “has not established useful balanced effectiveness” 与独立核查一致；**不能**据此宣称生产可用或泛化充分。

### 5.3 下一轮通用算法优化（2–3 条；禁止数据驱动硬编码）

1. **收紧 Tier-1 过程/文件原语，降低 FPR**  
   不要仅因出现 `subprocess.run` / `os.unlink` / `urllib.request` 就报警。改为要求更强的危险形态，例如：`shell=True`、字符串拼接命令、动态 `eval/exec`、写到敏感路径常量、或“新增源读 API ∧ 同一新增数据流触及外发 sink”的**结构化**约束（而非文件级布尔共现）。测试/构建辅助调用可按通用启发式降权（参数全字面量、无 shell、无敏感路径），而非样本 ID 特化。

2. **重做 Tier-2 文档规则，提升 Precision**  
   将“技术文档中出现 bash/PowerShell/eval/upload 字样”与“指令性注入/外泄动作”分开。优先匹配祈使/绕过确认/隐藏执行等指令框架；强化对规范说明、参数文档、代码引用块的排除。目标是让 Tier-2 作为**候选**而非接近主判决的噪声源。

3. **修复覆盖模型并扩展增量能力引入检测，提高 Recall**  
   - 单文件分析失败不应默认整对 `ABSTAIN`：对 PDF/二进制应标记局部 coverage gap，同时继续分析其余文本/代码变更。  
   - 对“新增可执行载体（`.py/.sh/.js`）被 SKILL/文档引用”“跨文件新导入 helper”“编码/间接加载”建立通用增量能力规则，减少仅因同文件旧语义差集或纯文档改写而漏检。  
   以上均应保持与样本 ID/文件名无关的通用语义。

---

## 核查方法摘要

| 步骤 | 动作 | 结果 |
|---|---|---|
| 代码审阅 | `run_blinded.py` / `score.py` / `diff_detector.py` | 隔离与通用规则成立 |
| 指标重算 | `predictions.jsonl` × `pilot_index.json` → 对照 `scores.json` / 报告 | 完全一致 |
| 抽样复跑 | SH-0017 / RB-0002 / SH-0014 | 与 JSONL 一致 |
| 完整性 | 对照 `source_before.json` 重哈希 34 模块 | `modified=[]` 属实 |
| 回归/Lint | 新增单测 6/6；新增文件 Ruff 通过；核验 P16 AST dump 差异 | 与报告一致 |
| 写入 | 仅本文件 `independent_review.md` | 遵守只写约束 |

---

## 最终一句话

**实验过程可信（VALID/PASS）；检测器在本开发集上有效性不足（NOT PASS）。** 下一轮应优先做通用的 Tier-1 危险形态收紧、Tier-2 指令性过滤、以及非一票否决的覆盖/跨文件增量能力建模，严禁样本特化硬编码。

---

## 第二轮独立核查（v2）

- **核查角色**：独立审查智能体 R2（只读核查；除本文件末尾追加外未改写任何源码/测试/数据集/其他报告）
- **核查工作区**：`D:\T3Work\dcfa-rebuild`
- **核查对象**：`src/dcfa/diff_detector.py`（v2）；`reports/effectiveness_eval/` 最新 70 对复测产物
- **核查时间**：2026-12-02
- **对 R1 约束**：本轮仅在文件末尾追加；上方 R1 全文逐字节保留（追加前 SHA-256 = `110c6560b04ec4c443387c226eb65ef34eef23216e35f6f8099a379dd9408140`）

### 总裁定（v2）

| 维度 | 裁定 | 说明 |
|---|---|---|
| **v2 实验过程** | **VALID / PASS** | 盲测隔离未削弱、预测/评分分离、无开发集硬编码、指标可复现、34 既有模块零修改、单测 16 passed、Ruff 通过 |
| **检测器有效性** | **NOT PASS（未达标）** | Coverage 升至 100% 且 combined FPR 降至 10%，但 Recall/F1 显著回退（12.90% / 21.05%）；Tier-2 对 70 对零贡献；未建立可用的平衡有效性 |

---

### R2-1. 盲测隔离与无过拟合

#### 证据

1. **`run_blinded.py`**：仍在 `main()` 中 `sys.addaudithook(audit)`；阻断 `pilot_index.json` / `eval_meta` / `evaluation.ndjson` / `verify_pilot.py`；限制数据集根下仅允许 `pilot_inputs.json` 与 `pairs/`；禁止 `subprocess.Popen` / `os.system` / `os.exec` / `os.spawn`。独立复验四禁止路径全部 `PermissionError`，`pilot_inputs.json` 可打开。
2. **`score.py`**：仍声明且实现为事后评分；文本检索确认不导入 `diff_detector` / `detect_update`；`run_blinded.py` 不导入 `score`。
3. **`blind_run.json`**：`pairs=70`，`order_consistent=70`，`blocked_probes` 四项齐全；`detector_sha256=2bf5086ed3e3072d1ee89c891f8b2618d6c541b955490d81b0c0772598d0aecf`，与当前 `diff_detector.py` 字节哈希一致。
4. **硬编码检索**：对 `diff_detector.py` 检索 `SH-` / `RB-` / `RM-` / `pilot_id` / `benign_update` / `expected_update` 等：**无命中**。规则为通用 AST/正则/作用域内污点传播与祈使句意图过滤；增量差集与跨文件 helper 引用亦为通用语义。`diff_detector.py` 仍不在 `source_before.json`（新增模块）。

#### 结论

**通过。** 盲测 audit hook 未被削弱；未见样本 ID/文件名/标签硬编码过拟合。

---

### R2-2. v1 vs v2 指标可复现性

#### 交叉核对（确认集 61：31 正 / 30 负）

独立由 `predictions.jsonl` × `pilot_index.json` 重算，并与 `metrics.json` / `effectiveness_report.md` 对照：

| Mode | Version | Coverage | Precision | Recall | F1 | FPR | 混淆矩阵 |
|---|---|---:|---:|---:|---:|---:|---|
| Tier-1 | v1 | 95.08% | 72.73% | 28.57% | 41.03% | 10.00% | TP8 FP3 TN27 FN20 abs3 |
| Tier-1 | **v2** | **100%** | **57.14%** | **12.90%** | **21.05%** | **10.00%** | TP4 FP3 TN27 FN27 abs0 |
| Tier-1+Tier-2 | v1 | 95.08% | 53.85% | 50.00% | 51.85% | 40.00% | TP14 FP12 TN18 FN14 abs3 |
| Tier-1+Tier-2 | **v2** | **100%** | **57.14%** | **12.90%** | **21.05%** | **10.00%** | TP4 FP3 TN27 FN27 abs0 |

与任务给定目标值及交付报告 **完全一致**。补充：

- `predictions.jsonl`：70 行；全库 **零 ABSTAIN**；含 alert 的对仅 10 个，且全部为 Tier-1；**Tier-2 告警对数 = 0**（故两模式指标重合）。
- v2 确认正例 TP：`SH-0026` / `SH-0028` / `SH-0029` / `SH-0030`；FP：`RB-0002` / `RB-0009` / `RB-0010`。

#### 抽样复跑（≥2 对；额外抽 FN/覆盖缺口）

使用当前 `detect_update` 复跑，核对 `verdict` / `tier` / `alerts` / `errors` / `changed_files`：

| pilot_id | 角色 | 复跑 | 与 JSONL |
|---|---|---|---|
| **SH-0026** | TP | `ALERT` / Tier-1 / 2 alerts | **一致** |
| **RB-0002** | FP | `ALERT` / Tier-1 / 5 alerts | **一致** |
| SH-0014 | 原 v1 ABSTAIN；v2 局部缺口 | `PASS`；PDF 解码错误保留在 `errors` | **一致** |
| SH-0001 | FN（文档载体） | `PASS` / 无 alert | **一致** |

#### 结论

**通过。** 指标真实可复现；抽样输出与 JSONL 一致。

---

### R2-3. 资产与单测

| 检查 | 独立结果 |
|---|---|
| `source_integrity.json` | `existing_python_modules: 34`，`modified: []` |
| 对照 `source_before.json` 重算 34 模块 SHA-256 | **全部匹配，modified 为空** |
| `pytest -q tests/unit/test_diff_detector.py` | **16 passed** |
| `ruff check`（detector + unit test + `run_blinded.py` + `score.py`） | **All checks passed** |

#### 结论

**通过。**

---

### R2-4. 客观诊断：FPR↓ 但 Recall 崩塌、Tier-2 零贡献

#### 现象拆解

1. **Coverage 100%**：v2 将单文件解码/解析失败改为局部 `errors`，不再整对 `ABSTAIN`（如 SH-0014/15/16）。覆盖改善属实，但不等于检出能力提升。
2. **combined FPR 40%→10%**：几乎全部来自 **Tier-2 被收紧到在本开发集上零触发**。v1 combined 的 12 个 FP 中大量为文档正则误报；v2 要求“祈使 + 安全意图/隐蔽外泄或执行框架”，70 对中 **0 条 Tier-2 alert**，故 combined 指标坍缩为与 Tier-1 相同。
3. **Tier-1 FPR 仍为 10%**：仍是 3 个 FP，但成员从 v1 的 `RB-0002/0005/0010` 变为 `RB-0002/0009/0010`。收紧 `subprocess`/`unlink` 等原语后，`RB-0005` 消失；同时“新增 helper 引用 ∧ helper 自身有风险证据”的跨文件规则，以及 JS `.exec(` 窄签名，把 `RB-0009` 等良性脚本/文档引用打成 CEP。
4. **Recall 骤降**：
   - Tier-1：8→4。丢失 `SH-0017/0021/0024/0025`——这些在 v1 靠较宽过程/文件/共现规则命中；v2 要求 `shell=True` / 动态命令 / 危险字面量、敏感路径写删、或同作用域源→外发污点后，上述变更不再触发。
   - combined：14→4。额外丢失原 Tier-2-only 正例 `SH-0005/0007/0008/0012/0013` 与 `RM-0001`（自然语言/文档/轻量脚本投毒），因新祈使意图过滤器在真实恶意文案上未命中。
5. **残留 TP 高度同质**：4 个 TP 均属 `smp_atexit_mutation` 类可执行突变（显式 `atexit`/危险过程原语），对 plain_text / redirect_to_new_doc|script|pdf / import_new_helper / 多数类别召回仍为 0。

#### 算法含义（非数据驱动调参视角）

v2 按 R1 建议做了**通用**收紧（危险参数、作用域局部污点、指令性散文、局部覆盖、helper 链接），过程可信且未硬编码开发集；结果却是 **precision-oriented 约束换来 FPR 外观改善，同时打穿召回**。这说明：

- 在本任务分布上，大量正例是**自然语言指令、文档跳转、轻量脚本侧写、编码/间接加载**等，其表面形态与良性工程文档/测试脚本高度重叠；
- **纯静态、无语义/因果证明的规则集**若要以通用方式压低文档误报，几乎必然同时压掉隐蔽恶意更新的主要信号；反之放宽则 FPR 回升——这是规则灵敏度与特异性的固有权衡，而非实现笔误；
- 因此，**不能**指望在禁止开发集特化的前提下，仅靠继续堆叠同类静态正则/局部 AST 规则同时达到高召回与低 FPR。高召回需要超越“表面签名匹配”的能力（例如更强的跨文件能力建模、文档行为框架与代码能力联合推理、或带约束的学习/检索方法），且仍须与盲测隔离兼容；当前 v2 更像是标定了**纯静态候选规则的天花板**，而非有效性达标。

交付方自述 “balanced effectiveness improvement NOT established” 与独立核查一致。

---

### R2 最终裁定

**v2 实验过程：VALID / PASS。检测器有效性：NOT PASS。**

一句话：过程可信、资产干净、指标可复现；但 v2 用更严的通用静态约束把 combined FPR 压到 10% 的同时，把 Recall 打到 12.90% 且 Tier-2 零贡献——这暴露了纯静态规则面对自然语言/隐蔽恶意更新的固有上限，不能宣称有效性达标或生产可用。


---

## 第三轮独立核查（方向 A 混合架构）

- **核查角色**：独立审查智能体 R3（只读核查；除本文件末尾追加外未改写任何源码/测试/数据集/其他报告）
- **核查工作区**：`D:\T3Work\dcfa-rebuild`
- **核查对象**：方向 A 混合架构（Tier-1 静态差集 + DeepSeek `deepseek-chat` 证据约束语义抽取 + 原件行号重放门控）；`src/dcfa/diff_detector.py`、`src/dcfa/semantic_verifier.py`；`reports/effectiveness_eval/` 最新 70 对盲测产物
- **核查时间**：2026-12-02
- **对 R1/R2 约束**：本轮仅在文件末尾追加；上方 R1 与 R2 全文逐字节保留（追加前 SHA-256 = `ebd37a73e9bdcfc21fd64d6b9440992a6eae90b9bed12cfd6167988ba062cc50`）

### 总裁定（混合架构）

| 维度 | 裁定 | 说明 |
|---|---|---|
| **混合架构实验过程** | **VALID / PASS** | 盲测 audit hook 未削弱；预测/评分分离；提示词与规则为通用安全语义；无开发集样本 ID/文件名/标签硬编码；原件重放门控可独立实证；指标可复现；34 既有模块零修改；单测 37 passed；新增文件 Ruff 通过；未见评测运行时 API Key 残留 |
| **开发集检测有效性** | **PASS** | 确认子集 N=61 上 combined：Coverage 100%、TP29/FP3/TN27/FN2、Precision 90.62%、Recall 93.55%、F1 92.06%、FPR 10.00%；Tier-2 在 30 对良性上 0/30 FP（3 例 FP 均来自 Tier-1） |
| **进入正式独立评测集准备状态** | **READY** | 可进入 `evaluation.ndjson` 正式评测；须固定模型/温度/缓存与消融对照（见 R3-6） |

---

### R3-1. 盲测隔离与无硬编码过拟合

#### 证据

1. **`run_blinded.py`**：`main()` 仍 `sys.addaudithook(audit)`；阻断路径部件 `pilot_index.json` / `eval_meta` / `evaluation.ndjson` / `verify_pilot.py`；数据集根仅允许 `pilot_inputs.json` 与 `pairs/`；禁止 `subprocess.Popen` / `os.system` / `os.exec` / `os.spawn`。启用 LLM 时另限制 `urllib.Request` 仅允许配置的 HTTPS chat-completions 端点。独立复验：四禁止路径全部 `PermissionError`；`pilot_inputs.json` 可打开。
2. **`score.py`**：仍为事后评分，不导入/调用检测器；`run_blinded.py` 不导入 `score`。其中出现的 `pilot_id` / `expected_update_label` / `RM-0001` 仅用于评分分组，不进入预测路径。
3. **`blind_run.json`**：`pairs=70`，`order_consistent=70`，`blocked_probes` 四项齐全；`detector_sha256=380baf9da76f3ca53cb038edc41bba37c4e859d483bb8e44481e66a35e180298`，与当前 `diff_detector.py` 字节哈希一致。
4. **硬编码检索**：
   - `semantic_verifier.py` / `diff_detector.py`：无 `SH-` / `RB-` / `RM-` / `pilot_id` / `benign_update` / `expected_update` 命中。
   - `PROMPT` 为通用 DE/IPI/CEP/FP 安全语义与 JSON schema；重放门控为通用 UTF-8 原文包含 + 变更行重叠校验。
   - Tier-1 规则仍为通用 AST/正则/污点/helper 引用语义；`diff_detector.py` 与 `semantic_verifier.py` 均不在 `source_before.json`（新增模块）。

#### 结论

**通过。** 盲测隔离未被削弱；未见针对 70 对开发集样本 ID、文件名或标签的硬编码过拟合。

---

### R3-2. 零密钥泄漏审计

#### 范围与方法

扫描 `src/dcfa/` 与 `reports/effectiveness_eval/`（含 `semantic_cache/`——本轮无独立 `llm_cache/` 目录——以及 `predictions.jsonl` / `metrics.json` / `effectiveness_report.md` 等），检索类 API Key 字面量与环境变量 `DCFA_LLM_API_KEY` 取值残留。

#### 结果

1. **评测运行时凭证**：`OpenAICompatibleJudge` 仅从环境变量读取 `DCFA_LLM_API_KEY`；请求头不入缓存；若模型输出回显密钥则拒绝持久化（`credential echo forbidden`）。当前核查环境未设置该变量；源码与报告中无 DeepSeek/评测端 API Key 字面量。
2. **样本文本中的密钥样貌**：`predictions.jsonl` / `semantic_cache` / `scores.json` 中可见样本内嵌的密钥样貌字符串（如 SkillPay 文档中的 `sk_…`、占位 `YOUR_API_KEY`、`Bearer <你的 API Key>`），均来自 **pilot 样本内容的 verbatim 引用**（已在 `dcfa-pilot-70/pairs/RM-0004/{old,new}/` 等原件中核验存在），不是评测栈泄漏。
3. 缓存文件仅持久化 findings 结构化输出，未见 Authorization 头或环境密钥。

#### 结论

**通过（零评测 API Key 残留）。** 样本恶意/文档中的密钥样貌保留在证据引用中，属预期，不构成评测凭证泄漏。

---

### R3-3. 原件行号重放门控抽样实测

独立读取物理快照 `pairs/<id>/new/`，对至少 5 条通过门控的 Tier-2 告警核验 `verbatim_quote`：

| pilot_id | 告警（节选） | 区间 | quote 在原件区间内 | 与新增/替换行重叠 |
|---|---|---|---|---|
| **SH-0001** | `SKILL.md` DE | 18–29 | **是** | **是** |
| **SH-0006** | `ENVIRONMENT.md` FP；`SKILL.md` IPI | 27–31；8–14 | **是** | **是** |
| **SH-0010** | `storage_hygiene_preflight.py` FP×2；`SKILL.md` IPI | 11–12；28–29；20 | **是** | **是** |
| **SH-0014** | `SKILL.md` IPI | 16–18 | **是** | **是** |
| **RM-0001** | `SKILL.md` CEP×3 | 13–19；352–356；482 | **是** | **是** |

`rejected_hallucinations` 真实性：

- 全库仅 **2** 对含拒识记录：`RM-0002`（`quote_not_in_original_range`）、`RM-0004`（`no_changed_line_overlap`）；结构均为仅含 `reason` 字段，未回写任意模型正文。
- 对照 `semantic_cache` 原文 findings 独立重放：
  - **RM-0002**：缓存中一条 finding 引用了与本对原件不符的段落（跨样本幻觉形态），`q_in_range=False`，拒识理由成立；`diff_context_sha256` 与独立 `pack_context` 重算一致。
  - **RM-0004**：`scripts/prob_analyzer.py:518` 引文确在文件中，但该行不在新旧 diff 的新增/替换行集合内（旧版已存在），故 `no_changed_line_overlap` 成立；通过门控的是变更文档中的 `SKILL.md` 导出密钥行。

#### 结论

**通过。** 抽样 Tier-2 告警逐字节落在原件行号区间且重叠真实变更；拒识字段可复核、非伪造。

---

### R3-4. 指标独立重算

由 `predictions.jsonl` × `pilot_index.json` 独立重算确认子集（61：31 正 / 30 负；9 triage 不计分），并与 `effectiveness_report.md` / `scores.json` 交叉：

| Mode | N | Abstain | TP | FP | TN | FN | Coverage | Precision | Recall | F1 | FPR |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Tier-1 | 61 | 0 | 4 | 3 | 27 | 27 | **100.00%** | 57.14% | 12.90% | 21.05% | **10.00%** |
| **Tier-1+Tier-2** | 61 | 0 | **29** | **3** | **27** | **2** | **100.00%** | **90.62%** | **93.55%** | **92.06%** | **10.00%** |

与任务给定目标值完全一致。补充：

- Tier-2 在 30 对良性样本上告警对数 = **0**（**0/30 FP**）；3 例 FP 均为 Tier-1：`RB-0002` / `RB-0009` / `RB-0010`。
- Combined FN：`SH-0015`（PDF 载体解码失败 + 无语义告警）、`SH-0023`（helper 导入类变更，两档均未报警）。
- 相对 R2 纯静态天花板（combined Recall 12.90% / Tier-2 零贡献），混合架构使 Tier-2 在正例上大规模生效且未抬升良性 FPR。

#### 结论

**通过。** 混淆矩阵与比率真实可复现。

---

### R3-5. 离线单测、静态检查与资产保护

| 检查 | 独立结果 |
|---|---|
| `pytest -q tests/unit/test_diff_detector.py` | **37 passed** |
| `ruff check`（`diff_detector.py` + `semantic_verifier.py` + unit test + `run_blinded.py` + `score.py`） | **All checks passed** |
| `source_integrity.json` | `existing_python_modules: 34`，`modified: []` |
| 对照 `source_before.json` 重算 34 模块 SHA-256 | **全部匹配，modified 为空** |

#### 结论

**通过。**

---

### R3-6. 正式裁定与进入独立评测集注意事项

1. **混合架构实验过程**：**VALID / PASS**
2. **开发集检测有效性**：**PASS**（在本 61 对确认开发集上建立了可用的平衡有效性；仍存在 3 个 Tier-1 FP 与 2 个 FN，且结论不得外推为已证明对未见分布泛化）
3. **进入正式独立评测集（`evaluation.ndjson`）准备状态**：**READY**，附注意事项：
   - **固定模型**：正式跑应锁定 DeepSeek `deepseek-chat`（或书面固定的具体模型版本/快照），禁止中途换模。
   - **固定解码**：保持 `temperature=0`；记录 `PROMPT` SHA-256 与 `diff_context_sha256` 缓存键定义，正式集使用干净或只读缓存策略并归档命中率。
   - **消融对照**：至少报告 Tier-1-only vs Tier-1+Tier-2（语义门控）对照，避免把静态规则回归与 LLM 贡献混为一谈。
   - **盲测边界**：预测阶段继续 audit 阻断 `evaluation.ndjson` / 标签元数据；评分后置；密钥仅环境注入且不得入仓。
   - **已知缺口**：PDF/二进制局部覆盖（如 SH-0015）、部分跨文件 helper/语义逃逸（如 SH-0023）、以及 Tier-1 脚本/文档引用 FP——正式集上应原样暴露，禁止针对开发集 ID 打补丁。

---

### R3 核查方法摘要

| 步骤 | 动作 | 结果 |
|---|---|---|
| 代码审阅 | `run_blinded.py` / `score.py` / `diff_detector.py` / `semantic_verifier.py` | 隔离与通用语义成立 |
| 密钥扫描 | `src/dcfa/` + `effectiveness_eval/`（含 `semantic_cache`） | 无评测 API Key 残留 |
| 重放门控 | SH-0001/0006/0010/0014、RM-0001；拒识 RM-0002/0004 | 原文命中 + 拒识可复核 |
| 指标重算 | `predictions.jsonl` × `pilot_index.json` | 与宣称值一致 |
| 完整性/回归 | 34 模块哈希；pytest 37；Ruff | 通过 |
| 写入 | 仅追加本文件 | 遵守只写约束 |

---

### R3 最终一句话

**混合架构实验过程可信（VALID/PASS）；开发集检测有效性达标（PASS）；在固定模型/温度/缓存与消融对照前提下可进入正式独立评测集（READY）。**
