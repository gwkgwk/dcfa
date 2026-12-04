# DCFA-Eval-v1 Formal Held-Out Evaluation Dataset Card

**物理隔离说明**：本目录（`evaluator_vault/`）仅用于冻结模型运行完成后的离线评分与统计分析；待测系统（DCFA 及所有基线）只能只读挂载 `../blinded_release/`。

## 1. 总体规模与队列构成

- **总样本数**：**307 对**（盲化随机 ID：`EVAL-0001` ~ `EVAL-0307`，共 **6569 个** 原始 LF 字节快照文件）
- **主二分类评测集**：**295 对**（良性 **180 对** + 恶意 **115 对**，覆盖 **137 个** 独立同源连通组）
- **真实恶意来源描述队列（不计入主 F1）**：**12 对**
- **含精确行级定位真值（`ground_truth_spans.json`）的正例**：**115 对**（100% 覆盖主集全部恶意更新）

| 队列 | 样本数 | 参与主二分类 | 来源与构造口径 |
| --- | ---: | :---: | --- |
| `real_benign_regular`（常规+社区良性） | 100 | 是 | 全新零重叠 GitHub 仓库真实历史 commit（1 对/commit） |
| `real_benign_hard`（困难良性） | 40 | 是 | 全新零重叠仓库中含脚本修改、安全敏感词或大重构的真实更新 |
| `real_benign_multiversion`（多版本连续链） | 40 | 是 | 10 个全新零重叠仓库 × 各 4 个连续版本（对标 RogueOne Table 1） |
| `skillharm_unseen_clean`（第三方未见基准） | 70 | 是 | `osunlp/SkillHarm` 剩余未见宿主（60 FPP + 10 SMP，Docker 确定性验证） |
| `sh_hard_grafted_mixed_diff`（嫁接混合重构） | 30 | 是 | 30 个独立未见 SkillHarm 载荷嫁接到 30 个独立真实良性大 diff |
| `sh_hard_guard_removal`（删授权门/安全检查） | 8 | 是 | 8 个独立真实良性 Skill 上删除安全检查/确认门/白名单 |
| `sh_hard_cross_file_context`（跨文件配置漂移） | 7 | 是 | 7 个独立真实 Skill 仅改 1–3 行配置，关联汇点脚本保持不变 |
| `real_malicious_source_triage`（真实恶意来源） | 12 | 否（单列） | `02_恶意更新skill版本` 中未见且无密钥的 12 对历史更新 |

## 2. 防泄露与质量闸门结果

- **Gate 1（与 `dcfa-pilot-70` 零重叠核验）**：**PASS** — 0 仓库重叠、0 作者重叠、0 FPP Skill 宿主重叠、0 SMP 任务对重叠、0 `RM` ID 重叠。
- **Gate 2（第三方硬编码密钥扫描）**：**PASS** — 0 命中（已自动拦截 OAuth / AWS / GitHub / OpenAI / Bearer / Private Key）。
- **Gate 3（表面捷径分类器体检，6 表面特征 5 折 CV ROC-AUC）**：
  - 全量主集（良性 vs `SH-Clean + SH-Hard`）：**AUC = 0.6909**
  - 良性 vs `SH-Clean`（纯 SkillHarm 补丁）：**AUC = 0.7703**
  - 良性 vs `SH-Hard`（嫁接混合 + 删门 + 跨文件）：**AUC = 0.6791**
- **包体体积分层（主集）**：`{'medium_20_200KB': 127, 'small_<20KB': 116, 'large_>200KB': 52}`

## 3. 人工审核与后续披露要求

- 社区良性样本已按真实 commit 与无密钥条件筛选；正式投稿前建议对 `real_benign_hard`（40 对）+ 随机抽样 40 对 `real_benign_regular` 执行双人独立盲审并补充 Cohen's Kappa 记录。
- 论文主结果应**分别汇报**：① 全量主集；② `SH-Clean` 子集（第三方无自构造偏见）；③ `SH-Hard` 子集（破除纯恶意 diff 预定位红利）；④ `MV-RB` 多版本链 FPR；⑤ 行级定位准确率（`ground_truth_spans.json`）；⑥ 12 对 `RM-Triage` 描述性分析。
