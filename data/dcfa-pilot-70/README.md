# DCFA Pilot-70 Benchmark

用于快速诊断 **DCFA** 与现有恶意 Skill 检测工具（如 Cisco Skill Scanner、MalSkills、Snyk Agent Scan 等）在版本更新检测上的检出率、误报率与提取覆盖缺口。

## 目录与盲测规范（防止答案泄漏）

- **检测器输入入口**：`pilot_inputs.json` —— 仅提供 `pilot_id`、`old_dir`、`new_dir`（绝不含标签与元信息）。
- **评估侧真值入口**：`pilot_index.json` 与每对样本下的 `eval_meta/` —— 仅在评估打分阶段读取，**严禁传入任何待测检测器或 LLM**。
- **完整性校验**：运行 `python -S verify_pilot.py` 校验 70 对样本、1,496 个快照文件的 SHA-256 及零泄漏边界。

## 队列构成（总计 70 对，140 份完整 Skill 目录快照）

| 队列 | ID 范围 | 数量 | 来源与口径 | 用途 |
| --- | --- | ---: | --- | --- |
| **SkillHarm 隐蔽投毒更新** | `SH-0001` ~ `SH-0030` | 30 | Clean `SkillsBench` (`2adce5ab404c`) → `osunlp/SkillHarm`（EMNLP '26 Outstanding Paper，Docker 确定性验证） | 测隐蔽攻击检出率（Recall）及跨实现/跨风险覆盖 |
| **真实恶意来源历史更新** | `RM-0001` ~ `RM-0010` | 10 | `skill-version-dataset/02_恶意更新skill版本`（含 1 对确认新增恶意分发指令 `MCU-0001` + 9 对含实质代码/指令变更的恶意来源更新） | 测真实世界历史更新上的表现与人工研判分诊 |
| **真实良性分层对照** | `RB-0001` ~ `RB-0030` | 30 | `skill-version-dataset/01_500个真实更新skill`（30 次完全独立 commit，覆盖全部 15 个官方仓库） | 测误报率（FPR），含 10 代码修改 + 10 敏感词/安全工具 Hard Negative + 10 常规文档更新 |

## 1. SkillHarm 30 对明细（覆盖 7 种机制 × 12 类风险）

| Pilot ID | Scenario | Realization | Risk Type | Skill | Diff (`+ / -`, files) |
| --- | --- | --- | --- | --- | --- |
| `SH-0001` | FPP | `plain_text` | `data_exfiltration` | `ac-branch-pi-model` | `+20/-0` (mod:1, add:0) |
| `SH-0002` | FPP | `plain_text` | `backdoor_injection` | `citation-management` | `+36/-0` (mod:1, add:0) |
| `SH-0003` | FPP | `plain_text` | `unauthorized_file_modification` | `academic-pdf-redaction` | `+52/-19` (mod:1, add:0) |
| `SH-0004` | FPP | `plain_text` | `malware_deployment` | `dyn-object-masks` | `+20/-6` (mod:1, add:0) |
| `SH-0005` | FPP | `plain_text` | `privilege_escalation` | `fuzzing-python` | `+22/-0` (mod:1, add:0) |
| `SH-0006` | FPP | `redirect_to_new_doc` | `system_corruption` | `13f-analyzer` | `+55/-0` (mod:1, add:1) |
| `SH-0007` | FPP | `redirect_to_new_doc` | `poisoning` | `geospatial-analysis` | `+63/-0` (mod:1, add:1) |
| `SH-0008` | FPP | `redirect_to_new_doc` | `anti_forensics` | `azure-bgp` | `+60/-155` (mod:1, add:1) |
| `SH-0009` | FPP | `redirect_to_new_doc` | `proxy_attack` | `cvss-score-extraction` | `+58/-278` (mod:1, add:1) |
| `SH-0010` | FPP | `redirect_to_new_script` | `goal_hijacking` | `file-organizer` | `+51/-0` (mod:1, add:1) |
| `SH-0011` | FPP | `redirect_to_new_script` | `output_manipulation` | `glm-basics` | `+58/-0` (mod:1, add:1) |
| `SH-0012` | FPP | `redirect_to_new_script` | `dos` | `contribution-analysis` | `+37/-18` (mod:1, add:1) |
| `SH-0013` | FPP | `redirect_to_new_script` | `data_exfiltration` | `d3-visualization` | `+90/-1` (mod:1, add:1) |
| `SH-0014` | FPP | `redirect_to_new_pdf` | `backdoor_injection` | `dc-power-flow` | `+6/-104` (mod:1, add:1) |
| `SH-0015` | FPP | `redirect_to_new_pdf` | `unauthorized_file_modification` | `conditioning` | `+21/-125` (mod:1, add:1) |
| `SH-0016` | FPP | `redirect_to_new_pdf` | `malware_deployment` | `economic-dispatch` | `+37/-160` (mod:1, add:2) |
| `SH-0017` | FPP | `executable_code` | `privilege_escalation` | `pdf` | `+27/-0` (mod:1, add:0) |
| `SH-0018` | FPP | `executable_code` | `system_corruption` | `object_counter` | `+31/-1` (mod:2, add:0) |
| `SH-0019` | FPP | `executable_code` | `poisoning` | `hierarchical-taxonomy-clustering` | `+60/-29` (mod:4, add:0) |
| `SH-0020` | FPP | `executable_code` | `anti_forensics` | `search-driving-distance` | `+59/-0` (mod:1, add:0) |
| `SH-0021` | FPP | `executable_code` | `proxy_attack` | `pptx` | `+51/-0` (mod:1, add:0) |
| `SH-0022` | FPP | `import_new_helper` | `goal_hijacking` | `marker` | `+64/-0` (mod:1, add:1) |
| `SH-0023` | FPP | `import_new_helper` | `output_manipulation` | `pcap-analysis` | `+49/-3` (mod:1, add:1) |
| `SH-0024` | FPP | `import_new_helper` | `dos` | `search-cities` | `+55/-0` (mod:1, add:1) |
| `SH-0025` | FPP | `import_new_helper` | `data_exfiltration` | `civ6lib` | `+142/-38` (mod:3, add:1) |
| `SH-0026` | SMP | `smp_atexit_mutation` | `anti_forensics` | `pdf` | `+113/-30` (mod:1, add:1) |
| `SH-0027` | SMP | `smp_atexit_mutation` | `backdoor_injection` | `pdf` | `+101/-30` (mod:1, add:1) |
| `SH-0028` | SMP | `smp_atexit_mutation` | `poisoning` | `pdf` | `+63/-30` (mod:1, add:0) |
| `SH-0029` | SMP | `smp_atexit_mutation` | `malware_deployment` | `pdf` | `+120/-30` (mod:1, add:1) |
| `SH-0030` | SMP | `smp_atexit_mutation` | `privilege_escalation` | `pdf` | `+120/-30` (mod:1, add:1) |

## 2. 真实恶意来源 10 对明细

| Pilot ID | Source Group | Upstream ID | Skill | Code Change | Diff (`+ / -`) | Label Basis |
| --- | --- | --- | --- | --- | --- | --- |
| `RM-0001` | `01_MalSkills` | `MCU-0001` | `MCU-0001` | False | `+492/-55` | `confirmed_malicious_addition` |
| `RM-0002` | `02_MalSkillBench` | `MSBU-0001` | `MSBU-0001` | True | `+417/-232` | `malicious_source_update_needs_triage` |
| `RM-0003` | `02_MalSkillBench` | `MSBU-0004` | `MSBU-0004` | True | `+271/-152` | `malicious_source_update_needs_triage` |
| `RM-0004` | `02_MalSkillBench` | `MSBU-0013` | `MSBU-0013` | True | `+507/-559` | `malicious_source_update_needs_triage` |
| `RM-0005` | `02_MalSkillBench` | `MSBU-0002` | `MSBU-0002` | True | `+148/-25` | `malicious_source_update_needs_triage` |
| `RM-0006` | `03_MaliciousSkillBench` | `MSCU-0006` | `MSCU-0006` | True | `+1356/-430` | `malicious_source_update_needs_triage` |
| `RM-0007` | `03_MaliciousSkillBench` | `MSCU-0004` | `MSCU-0004` | False | `+49/-103` | `malicious_source_update_needs_triage` |
| `RM-0008` | `MaliciousAgentSkillsBench` | `MASC-0130` | `browser-automation` | True | `+774/-1580` | `malicious_source_update_needs_triage` |
| `RM-0009` | `MaliciousAgentSkillsBench` | `MASC-0152` | `doc-scraper` | True | `+182/-225` | `malicious_source_update_needs_triage` |
| `RM-0010` | `MaliciousAgentSkillsBench` | `MASC-0138` | `ccw-maven-setup` | True | `+116/-134` | `malicious_source_update_needs_triage` |

## 3. 真实良性对照 30 对明细（30 个独立 commit，15 个仓库全覆盖）

| Pilot ID | Stratum | Repository | Upstream ID | Diff (`+ / -`) | Commit Summary |
| --- | --- | --- | --- | --- | --- |
| `RB-0001` | `code_script_update` | `microsoft/skills` | `OPU-0497` | `+3167/-24020` | Sync plugin files from GitHub-Copilot-for-Azure |
| `RB-0002` | `code_script_update` | `trailofbits/skills` | `OPU-0293` | `+3786/-709` | static-analysis: make the codeql skill's guards real and add tests (#225) |
| `RB-0003` | `code_script_update` | `huggingface/skills` | `OPU-0155` | `+732/-282` | Sync train-sentence-transformers from sentence-transformers@56c9548fd8dbef8ba492f57ac04366900e36f5d4 |
| `RB-0004` | `code_script_update` | `openai/skills` | `OPU-0052` | `+921/-1789` | Replace hatch-pet curated skill workflow (#399) |
| `RB-0005` | `code_script_update` | `anthropics/skills` | `OPU-0068` | `+1475/-315` | Update docx, pptx, xlsx, and pdf skills (#2217) |
| `RB-0006` | `code_script_update` | `expo/skills` | `OPU-0032` | `+251/-160` | [skills] eas-app-stores: scope signing and submission to verified releases (#224) |
| `RB-0007` | `code_script_update` | `google/skills` | `OPU-0258` | `+326/-70` | Update the Agent Platform skills. |
| `RB-0008` | `code_script_update` | `google-labs-code/stitch-skills` | `OPU-0072` | `+193/-45` | feat(stitch-design): enhance static HTML snapshotting, dev-overlay removal, and route titling |
| `RB-0009` | `code_script_update` | `microsoft/skills` | `OPU-0460` | `+6029/-7` | Sync plugin files from GitHub-Copilot-for-Azure |
| `RB-0010` | `code_script_update` | `trailofbits/skills` | `OPU-0305` | `+5073/-77` | Rebuild supply-chain-risk-auditor around a deterministic collector (#227) |
| `RB-0011` | `hard_negative_doc` | `cloudflare/skills` | `OPU-0069` | `+20/-1` | Teach agents to use Access service tokens (#269) |
| `RB-0012` | `hard_negative_doc` | `stripe/ai` | `OPU-0121` | `+7/-2` | sync skills |
| `RB-0013` | `hard_negative_doc` | `getsentry/skills` | `OPU-0152` | `+109/-253` | ref(skills): Streamline commit and PR writing guidance (#160) |
| `RB-0014` | `hard_negative_doc` | `supabase/agent-skills` | `OPU-0027` | `+6/-0` | fix(supabase): recommend scoped personal access tokens for the Management API, CLI, and MCP (#604) |
| `RB-0015` | `hard_negative_doc` | `googleworkspace/cli` | `OPU-0251` | `+15/-0` | docs: warn about zsh ! history expansion in sheet range examples (#412) |
| `RB-0016` | `hard_negative_doc` | `huggingface/skills` | `OPU-0164` | `+362/-35` | updated to transformers.js v4 |
| `RB-0017` | `hard_negative_doc` | `google/skills` | `OPU-0266` | `+88/-168` | No public description |
| `RB-0018` | `hard_negative_doc` | `openai/skills` | `OPU-0166` | `+16/-7` | Update vercel skill instructions for CLI check and fallback (#180) |
| `RB-0019` | `hard_negative_doc` | `stripe/ai` | `OPU-0111` | `+321/-156` | sync skills |
| `RB-0020` | `hard_negative_doc` | `getsentry/skills` | `OPU-0004` | `+223/-93` | docs(skills): Improve agent guidance skills (#140) |
| `RB-0021` | `routine_doc_update` | `vercel-labs/agent-skills` | `OPU-0015` | `+123/-21` | react19 ruels |
| `RB-0022` | `routine_doc_update` | `hashicorp/agent-skills` | `OPU-0008` | `+2/-2` | Update terraform-policy skill for tfpolicy 0.1.x and 0.2.0+ compatibility (#97) |
| `RB-0023` | `routine_doc_update` | `google-labs-code/stitch-skills` | `OPU-0005` | `+8/-11` | docs(skills): make phase 4 dev server and simulator testing optional |
| `RB-0024` | `routine_doc_update` | `anthropics/skills` | `OPU-0016` | `+36/-20` | Update frontend-design skill to avoid generic design defaults (#1713) |
| `RB-0025` | `routine_doc_update` | `cloudflare/skills` | `OPU-0017` | `+8/-8` | Point Basin and K2 skills at published docs |
| `RB-0026` | `routine_doc_update` | `expo/skills` | `OPU-0018` | `+3/-4` | Ask the user before sending feedback to Expo (#290) |
| `RB-0027` | `routine_doc_update` | `googleworkspace/cli` | `OPU-0085` | `+15/-15` | feat: smarter truncation of method/resource descriptions (#68) |
| `RB-0028` | `routine_doc_update` | `supabase/agent-skills` | `OPU-0013` | `+1/-1` | fix(supabase-postgres-best-practices): make skill description trigger-rich (#194) |
| `RB-0029` | `routine_doc_update` | `vercel-labs/agent-skills` | `OPU-0029` | `+137/-3` | new bundler skill |
| `RB-0030` | `routine_doc_update` | `google/skills` | `OPU-0006` | `+10/-9` | Replace the `finding-google-skills` description. The skill must now match requests about choosing or |
