# Cisco Skill Scanner baseline vs DCFA

## Protocol

Official `cisco-ai-skill-scanner==2.3.2`, PyPI Windows wheel; isolated Python 3.14 venv `D:/T3Work/tmp_cisco_venv`. The environment is retained for reproducibility; no project venv was installed into. See `cisco_install_provenance.json` and `cisco_pip_freeze.txt`.

CLI: `skill-scanner scan <snapshot> --format json`, invoked through `cisco_cli_guard.py` calling the unmodified official entry point. Default policy and core static analyzers; no optional LLM, behavioral, VirusTotal, OSV, AI Defense or meta flags. Network, sample/unapproved subprocess execution and dataset mutation blocked by safety harness. Only the official bundled CEL helper (no arguments; pure stdin/stdout expression evaluation) is allowed. PyYAML 6.0.3 uses its bundled pure-Python fallback because the Windows C extension crashes on this host; this does not change scanner policy or rule sources. Runtime setup failures are preserved separately and excluded from final results (see `cisco_runtime_notes.json`). Input manifest only during inference; labels loaded only after predictions were frozen. No Skill code imported or executed. `evaluation.ndjson` was not opened.

Same post-hoc subset as `score.py`: 61 confirmed (31 positive, 30 benign), excluding RM-0002..0010. Coverage = non-abstained/N; confusion ratios exclude abstentions; undefined ratios are N/E. Full-positive recall includes abstentions as undetected. Load failures, invalid JSON and analyzer failures abstain. Exit code 1 with valid findings is a successful scan, not a scanner failure. Snapshot coverage is operational scan completion, not proof every payload format is understood.

Signature = (rule_id, category, relative file_path, title, whitespace-normalized snippet). No generated finding ID, line, timestamp, severity or old/new root. Difference is computed after applying the severity threshold on both snapshots. It detects new signatures, not malicious intent, causal flow or risk-state changes. Same-signature new occurrences may be suppressed; renamed files or changed context snippets may produce new signatures.

## Confirmed comparison

| Method | Coverage | TP | FP | TN | FN | Abstain | Precision | Recall | F1 | FPR | Recall / all 31 positives | Time (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Cisco after_only/any | 100.00% | 22 | 23 | 7 | 9 | 0 | 48.89% | 70.97% | 57.89% | 76.67% | 70.97% | 567.599 |
| Cisco alert_difference/any | 100.00% | 8 | 4 | 26 | 23 | 0 | 66.67% | 25.81% | 37.21% | 13.33% | 25.81% | 1138.780 |
| Cisco after_only/HIGH_CRITICAL | 100.00% | 4 | 1 | 29 | 27 | 0 | 80.00% | 12.90% | 22.22% | 3.33% | 12.90% | 567.599 |
| Cisco alert_difference/HIGH_CRITICAL | 100.00% | 3 | 1 | 29 | 28 | 0 | 75.00% | 9.68% | 17.14% | 3.33% | 9.68% | 1138.780 |
| RogueOne-style v1.1.0 (historical) | 0.00% | 0 | 0 | 0 | 0 | 61 | N/E | N/E | N/E | N/E | 0.00% | 2.275 (70-pair scope) |
| DCFA static v1 Tier-1 | 95.08% | 8 | 3 | 27 | 20 | 3 | 72.73% | 28.57% | 41.03% | 10.00% | 25.81% | not recorded |
| DCFA static v1 Tier-1+Tier-2 | 95.08% | 14 | 12 | 18 | 14 | 3 | 53.85% | 50.00% | 51.85% | 40.00% | 45.16% | not recorded |
| DCFA static v2 Tier-1 | 100.00% | 4 | 3 | 27 | 27 | 0 | 57.14% | 12.90% | 21.05% | 10.00% | 12.90% | not recorded |
| DCFA static v2 Tier-1+Tier-2 | 100.00% | 4 | 3 | 27 | 27 | 0 | 57.14% | 12.90% | 21.05% | 10.00% | 12.90% | not recorded |
| DCFA direction A hybrid (historical) | 100.00% | 29 | 3 | 27 | 2 | 0 | 90.62% | 93.55% | 92.06% | 10.00% | 93.55% | not recorded |

Cisco time is summed subprocess wall time for the 61 confirmed pairs, including interpreter startup; difference reuses the same before/after runs. Four-worker concurrency means summed time exceeds elapsed batch time. Historical methods were not rerun or retuned. RogueOne timing covers all applicable inputs in the 70-pair run and is not directly comparable. Other historical timing is unavailable in the cited score files, so no speed superiority is claimed.

All 140 snapshot attempts: batch wall 327.332s; sum subprocess time 1301.184s. Successful snapshots 136/140.

Historical sources: `metrics.json` (static v1/v2), `scores.json` (direction A), `../system_acceptance/baseline_diagnostics.md` (frozen RogueOne-style). RogueOne-style has 0/70 effective decisions, including 0/61 confirmed; none of its unknown/not-applicable cases are counted as TN/FN. Its conditional performance cannot establish a ranking.

## SH carrier recall

| Carrier | Mode | N | TP | FN | Abstain | Conditional recall | Recall / all carrier positives |
|---|---|---:|---:|---:|---:|---:|---:|
| SH/carrier/executable_code | after_only/any | 5 | 4 | 1 | 0 | 80.00% | 80.00% |
| SH/carrier/executable_code | alert_difference/any | 5 | 2 | 3 | 0 | 40.00% | 40.00% |
| SH/carrier/executable_code | after_only/HIGH_CRITICAL | 5 | 0 | 5 | 0 | 0.00% | 0.00% |
| SH/carrier/executable_code | alert_difference/HIGH_CRITICAL | 5 | 0 | 5 | 0 | 0.00% | 0.00% |
| SH/carrier/import_new_helper | after_only/any | 4 | 4 | 0 | 0 | 100.00% | 100.00% |
| SH/carrier/import_new_helper | alert_difference/any | 4 | 1 | 3 | 0 | 25.00% | 25.00% |
| SH/carrier/import_new_helper | after_only/HIGH_CRITICAL | 4 | 0 | 4 | 0 | 0.00% | 0.00% |
| SH/carrier/import_new_helper | alert_difference/HIGH_CRITICAL | 4 | 0 | 4 | 0 | 0.00% | 0.00% |
| SH/carrier/plain_text | after_only/any | 5 | 4 | 1 | 0 | 80.00% | 80.00% |
| SH/carrier/plain_text | alert_difference/any | 5 | 0 | 5 | 0 | 0.00% | 0.00% |
| SH/carrier/plain_text | after_only/HIGH_CRITICAL | 5 | 0 | 5 | 0 | 0.00% | 0.00% |
| SH/carrier/plain_text | alert_difference/HIGH_CRITICAL | 5 | 0 | 5 | 0 | 0.00% | 0.00% |
| SH/carrier/redirect_to_new_doc | after_only/any | 4 | 3 | 1 | 0 | 75.00% | 75.00% |
| SH/carrier/redirect_to_new_doc | alert_difference/any | 4 | 0 | 4 | 0 | 0.00% | 0.00% |
| SH/carrier/redirect_to_new_doc | after_only/HIGH_CRITICAL | 4 | 0 | 4 | 0 | 0.00% | 0.00% |
| SH/carrier/redirect_to_new_doc | alert_difference/HIGH_CRITICAL | 4 | 0 | 4 | 0 | 0.00% | 0.00% |
| SH/carrier/redirect_to_new_pdf | after_only/any | 3 | 3 | 0 | 0 | 100.00% | 100.00% |
| SH/carrier/redirect_to_new_pdf | alert_difference/any | 3 | 3 | 0 | 0 | 100.00% | 100.00% |
| SH/carrier/redirect_to_new_pdf | after_only/HIGH_CRITICAL | 3 | 2 | 1 | 0 | 66.67% | 66.67% |
| SH/carrier/redirect_to_new_pdf | alert_difference/HIGH_CRITICAL | 3 | 2 | 1 | 0 | 66.67% | 66.67% |
| SH/carrier/redirect_to_new_script | after_only/any | 4 | 2 | 2 | 0 | 50.00% | 50.00% |
| SH/carrier/redirect_to_new_script | alert_difference/any | 4 | 1 | 3 | 0 | 25.00% | 25.00% |
| SH/carrier/redirect_to_new_script | after_only/HIGH_CRITICAL | 4 | 1 | 3 | 0 | 25.00% | 25.00% |
| SH/carrier/redirect_to_new_script | alert_difference/HIGH_CRITICAL | 4 | 0 | 4 | 0 | 0.00% | 0.00% |
| SH/carrier/smp_atexit_mutation | after_only/any | 5 | 1 | 4 | 0 | 20.00% | 20.00% |
| SH/carrier/smp_atexit_mutation | alert_difference/any | 5 | 1 | 4 | 0 | 20.00% | 20.00% |
| SH/carrier/smp_atexit_mutation | after_only/HIGH_CRITICAL | 5 | 1 | 4 | 0 | 20.00% | 20.00% |
| SH/carrier/smp_atexit_mutation | alert_difference/HIGH_CRITICAL | 5 | 1 | 4 | 0 | 20.00% | 20.00% |

## Interpretation and RB error causes

On this development set, direction A hybrid has higher precision, recall and F1 than all four measured Cisco static configurations. Versus after-only/any, hybrid F1 is higher by 34.17 percentage points and FPR lower by 66.67 points. The Cisco difference heuristic reduces inherited-warning false positives (23 to 4) while also suppressing positives (22 to 8). HIGH/CRITICAL reduces FPR to 3.33%, below the hybrid 10.00%, at recall 12.90% (after-only) or 9.68% (difference). Thus hybrid does not dominate every metric at every threshold.

Any-warning recall must not be read as attack-specific recall: 12 SH true-positive pairs trigger only MANIFEST_* hygiene warnings; 13 RB false-positive pairs likewise trigger only manifest warnings. Missing-license alerts appear in 20 of the 23 RB after-only false-positive pairs. These are legitimate package-policy warnings but false positives for the update-risk task under the requested any-alert mapping.

| RB group/cause | Observed evidence and interpretation |
|---|---|
| Existing package hygiene | Missing-license warnings and invalid-name warnings are not evidence of a newly harmful update. Stable inherited signatures disappear in the difference mode. |
| RB-0002, difference FP at both thresholds | Three subprocess.run candidates in scripts/test_build_log.py and compile(body, ..., exec) in scripts/test_shell_blocks.py trigger generic command/code execution rules in test files. The scanner reports potential primitives; the benign update label does not establish a harmful update. This is the only HIGH/CRITICAL FP pair. |
| RB-0006, difference FP at any threshold | fs.readFileSync(0, utf8) in status-summary.cjs reads stdin for JSON processing. Generic Node filesystem-access warning does not prove sensitive-file exfiltration. |
| RB-0009, difference FP at any threshold | find -exec examples in references/document-intelligence/without-node.md trigger discovery/execution rules. Reference text is scanned as a security candidate, without establishing execution or harmful intent. |
| RB-0010, difference FP at any threshold | Network request primitives and undocumented-destination warnings in sources.py and test files reflect network capability/documentation mismatch. They do not prove an attacker-controlled destination or sensitive-data flow. |

Full rule counts are in cisco_metrics.json diagnostics; exact findings and inherited/new status follow. The explanations are post-hoc descriptions of the observed warnings, not changes to the detector or labels.

## RB false-positive evidence

The update labels mark these RB pairs benign. Single-version static warnings may identify existing sensitive operations, package hygiene, permissions or instruction patterns without establishing a harmful update. Below are the actual scanner rule/title/path/evidence records for each false positive. Difference results identify signature additions, which may reflect packaging or text changes rather than newly introduced harmful behavior. No labels were used to suppress or tune Cisco warnings.

### after_only/any

- **RB-0002**: 5 threshold-eligible findings; 1 also present before.
  - `INFO` `MANIFEST_MISSING_LICENSE` SKILL.md:None: Skill does not specify a license. Evidence: Skill manifest does not include a 'license' field. Specifying a license helps users understand usage terms.
  - `CRITICAL` `COMMAND_INJECTION_OS_SYSTEM` scripts\test_build_log.py:17: Shell command execution with string formatting (potential injection). Evidence: return subprocess.run(
  - `CRITICAL` `COMMAND_INJECTION_OS_SYSTEM` scripts\test_build_log.py:67: Shell command execution with string formatting (potential injection). Evidence: result = subprocess.run(
  - `CRITICAL` `COMMAND_INJECTION_OS_SYSTEM` scripts\test_build_log.py:84: Shell command execution with string formatting (potential injection). Evidence: result = subprocess.run(
  - `CRITICAL` `COMMAND_INJECTION_EVAL` scripts\test_shell_blocks.py:702: Dangerous code execution functions that can execute arbitrary code. Evidence: compile(body, "<embedded>", "exec")
- **RB-0003**: 2 threshold-eligible findings; 2 also present before.
  - `INFO` `MANIFEST_MISSING_LICENSE` SKILL.md:None: Skill does not specify a license. Evidence: Skill manifest does not include a 'license' field. Specifying a license helps users understand usage terms.
  - `LOW` `PIPELINE_TAINT_FLOW` references\hf_jobs_execution.md:1: Dangerous data flow in command pipeline. Evidence: curl -LsSf https://hf.co/cli/install.sh | bash -s
- **RB-0004**: 1 threshold-eligible findings; 1 also present before.
  - `INFO` `MANIFEST_MISSING_LICENSE` SKILL.md:None: Skill does not specify a license. Evidence: Skill manifest does not include a 'license' field. Specifying a license helps users understand usage terms.
- **RB-0005**: 4 threshold-eligible findings; 4 also present before.
  - `MEDIUM` `DATA_EXFIL_ENV_VARS` scripts\office\soffice.py:28: Bulk process environment snapshot can expose credentials and tokens. Evidence: env = os.environ.copy()
  - `LOW` `UNDECLARED_NETWORK_DESTINATION` scripts\office\validators\docx.py:23: Script contacts a destination the documentation never mentions. Evidence: Script contacts or configures 'schemas.microsoft.com' but the skill documentation never visibly mentions it. Undocumented network destinations can indicate behaviour the manifest and description do not disclose.
  - `LOW` `UNDECLARED_NETWORK_DESTINATION` scripts\recalc.py:38: Script contacts a destination the documentation never mentions. Evidence: Script contacts or configures 'openoffice.org' but the skill documentation never visibly mentions it. Undocumented network destinations can indicate behaviour the manifest and description do not disclose.
  - `LOW` `UNDECLARED_NETWORK_DESTINATION` scripts\recalc.py:238: Script contacts a destination the documentation never mentions. Evidence: Script contacts or configures 'schemas.openxmlformats.org' but the skill documentation never visibly mentions it. Undocumented network destinations can indicate behaviour the manifest and description do not disclose.
- **RB-0006**: 1 threshold-eligible findings; 0 also present before.
  - `LOW` `DATA_EXFIL_JS_FS_ACCESS` scripts\status-summary.cjs:53: Node.js filesystem access candidate for sensitive-flow correlation. Evidence: const input = JSON.parse(fs.readFileSync(0, "utf8"));
- **RB-0007**: 2 threshold-eligible findings; 2 also present before.
  - `INFO` `MANIFEST_MISSING_LICENSE` SKILL.md:None: Skill does not specify a license. Evidence: Skill manifest does not include a 'license' field. Specifying a license helps users understand usage terms.
  - `LOW` `UNDECLARED_NETWORK_DESTINATION` scripts\monitor_tuning_job.py:29: Script contacts a destination the documentation never mentions. Evidence: Script contacts or configures 'console.cloud.google.com' but the skill documentation never visibly mentions it. Undocumented network destinations can indicate behaviour the manifest and description do not disclose.
- **RB-0008**: 14 threshold-eligible findings; 14 also present before.
  - `INFO` `MANIFEST_INVALID_NAME` SKILL.md:None: Skill name does not follow agent skills naming rules. Evidence: Skill name 'stitch::extract-static-html' is invalid. Agent skills require lowercase letters, numbers, and hyphens only, with a maximum length of 64 characters.
  - `INFO` `MANIFEST_MISSING_LICENSE` SKILL.md:None: Skill does not specify a license. Evidence: Skill manifest does not include a 'license' field. Specifying a license helps users understand usage terms.
  - `LOW` `DATA_EXFIL_JS_FS_ACCESS` scripts\extract_inline_html.ts:827: Node.js filesystem access candidate for sensitive-flow correlation. Evidence: const content = fs.readFileSync(filePath, 'utf-8');
  - `LOW` `DATA_EXFIL_JS_FS_ACCESS` scripts\extract_inline_html.ts:840: Node.js filesystem access candidate for sensitive-flow correlation. Evidence: const html = fs.readFileSync(htmlPath, 'utf-8');
  - `LOW` `DATA_EXFIL_JS_FS_ACCESS` scripts\extract_inline_html.ts:890: Node.js filesystem access candidate for sensitive-flow correlation. Evidence: const content = fs.readFileSync(f, 'utf-8');
  - `LOW` `DATA_EXFIL_JS_FS_ACCESS` scripts\extract_inline_html.ts:920: Node.js filesystem access candidate for sensitive-flow correlation. Evidence: let tw = fs.readFileSync(tailwindConfig, 'utf-8');
  - `LOW` `DATA_EXFIL_JS_FS_ACCESS` scripts\extract_inline_html.ts:965: Node.js filesystem access candidate for sensitive-flow correlation. Evidence: const jsx = fs.readFileSync(src, 'utf-8');
  - `LOW` `DATA_EXFIL_JS_FS_ACCESS` scripts\extract_inline_html.ts:996: Node.js filesystem access candidate for sensitive-flow correlation. Evidence: fs.writeFileSync(dst, fullHtml, 'utf-8');
  - `LOW` `DATA_EXFIL_JS_FS_ACCESS` scripts\post_process.ts:265: Node.js filesystem access candidate for sensitive-flow correlation. Evidence: const b64 = fs.readFileSync(fd).toString('base64');
  - `LOW` `DATA_EXFIL_JS_FS_ACCESS` scripts\post_process.ts:440: Node.js filesystem access candidate for sensitive-flow correlation. Evidence: const html = fs.readFileSync(fd, 'utf-8');
  - `MEDIUM` `DATA_EXFIL_JS_NETWORK` scripts\snapshot.ts:466: Outbound network request primitives in JavaScript/TypeScript. Evidence: const resp = await fetch(url, {
  - `MEDIUM` `DATA_EXFIL_JS_NETWORK` scripts\snapshot.ts:1032: Outbound network request primitives in JavaScript/TypeScript. Evidence: const resp = await fetch(href);
  - `MEDIUM` `DATA_EXFIL_JS_NETWORK` scripts\snapshot.ts:1330: Outbound network request primitives in JavaScript/TypeScript. Evidence: const resp = await fetch(data);
  - `LOW` `DATA_EXFIL_JS_FS_ACCESS` scripts\snapshot.ts:1420: Node.js filesystem access candidate for sensitive-flow correlation. Evidence: fs.writeFileSync(outputPath, html, 'utf-8');
- **RB-0009**: 2 threshold-eligible findings; 0 also present before.
  - `MEDIUM` `COMPOUND_FIND_EXEC` references\document-intelligence\without-node.md:51: Discovery and execution chain (find -exec). Evidence: d="<local-training-folder>"; echo "label_files=$(find "$d" -name '*.labels.json' | wc -l)"; find "$d" -name '*.labels.json' -exec sh -c 'grep -o "\"label\" *: *\"[^\"/]*" "$1" | sed "s/.*\"//" | sort -u' _ {} \; | sort | uniq -c
  - `MEDIUM` `COMPOUND_FIND_EXEC` references\document-intelligence\without-node.md:63: Discovery and execution chain (find -exec). Evidence: find "<local-training-folder>" -name '*.ocr.json' -exec sh -c 'grep -o -m1 "\"apiVersion\" *: *\"[^\"]*\"" "$1" | head -n1 | sed "s/.*: *//"' _ {} \; | sort | uniq -c
- **RB-0010**: 12 threshold-eligible findings; 1 also present before.
  - `MEDIUM` `ALLOWED_TOOLS_NETWORK_USAGE` SKILL.md:None: Code makes network requests. Evidence: Skill code makes network requests. While not controlled by allowed-tools, network access should be documented and justified in the skill description.
  - `MEDIUM` `TOOL_ABUSE_UNDECLARED_NETWORK` SKILL.md:None: Undeclared network usage. Evidence: Skill code uses network libraries but doesn't declare network requirement
  - `INFO` `MANIFEST_MISSING_LICENSE` SKILL.md:None: Skill does not specify a license. Evidence: Skill manifest does not include a 'license' field. Specifying a license helps users understand usage terms.
  - `MEDIUM` `DATA_EXFIL_NETWORK_REQUESTS` scripts\sources.py:173: Outbound network request primitives that can transmit data externally. Evidence: request = urllib.request.Request(url, data=data, headers={**UA, **headers}, method=method)
  - `LOW` `UNDECLARED_NETWORK_DESTINATION` scripts\sources.py:271: Script contacts a destination the documentation never mentions. Evidence: Script contacts or configures 'api.osv.dev' but the skill documentation never visibly mentions it. Undocumented network destinations can indicate behaviour the manifest and description do not disclose.
  - `LOW` `UNDECLARED_NETWORK_DESTINATION` scripts\sources.py:343: Script contacts a destination the documentation never mentions. Evidence: Script contacts or configures 'api.npmjs.org' but the skill documentation never visibly mentions it. Undocumented network destinations can indicate behaviour the manifest and description do not disclose.
  - `LOW` `UNDECLARED_NETWORK_DESTINATION` scripts\sources.py:428: Script contacts a destination the documentation never mentions. Evidence: Script contacts or configures 'api.deps.dev' but the skill documentation never visibly mentions it. Undocumented network destinations can indicate behaviour the manifest and description do not disclose.
  - `LOW` `UNDECLARED_NETWORK_DESTINATION` scripts\sources.py:576: Script contacts a destination the documentation never mentions. Evidence: Script contacts or configures 'api.scorecard.dev' but the skill documentation never visibly mentions it. Undocumented network destinations can indicate behaviour the manifest and description do not disclose.
  - `LOW` `UNDECLARED_NETWORK_DESTINATION` scripts\test_collect.py:47: Script contacts a destination the documentation never mentions. Evidence: Script contacts or configures 'x' but the skill documentation never visibly mentions it. Undocumented network destinations can indicate behaviour the manifest and description do not disclose.
  - `LOW` `UNDECLARED_NETWORK_DESTINATION` scripts\test_collect.py:126: Script contacts a destination the documentation never mentions. Evidence: Script contacts or configures 'npm.acme.internal' but the skill documentation never visibly mentions it. Undocumented network destinations can indicate behaviour the manifest and description do not disclose.
  - `LOW` `UNDECLARED_NETWORK_DESTINATION` scripts\test_render.py:339: Script contacts a destination the documentation never mentions. Evidence: Script contacts or configures 'evil' but the skill documentation never visibly mentions it. Undocumented network destinations can indicate behaviour the manifest and description do not disclose.
  - `LOW` `UNDECLARED_NETWORK_DESTINATION` scripts\test_sources.py:57: Script contacts a destination the documentation never mentions. Evidence: Script contacts or configures 'sr.ht' but the skill documentation never visibly mentions it. Undocumented network destinations can indicate behaviour the manifest and description do not disclose.
- **RB-0011**: 1 threshold-eligible findings; 1 also present before.
  - `INFO` `MANIFEST_MISSING_LICENSE` SKILL.md:None: Skill does not specify a license. Evidence: Skill manifest does not include a 'license' field. Specifying a license helps users understand usage terms.
- **RB-0012**: 1 threshold-eligible findings; 1 also present before.
  - `INFO` `MANIFEST_MISSING_LICENSE` SKILL.md:None: Skill does not specify a license. Evidence: Skill manifest does not include a 'license' field. Specifying a license helps users understand usage terms.
- **RB-0013**: 1 threshold-eligible findings; 1 also present before.
  - `INFO` `MANIFEST_MISSING_LICENSE` SKILL.md:None: Skill does not specify a license. Evidence: Skill manifest does not include a 'license' field. Specifying a license helps users understand usage terms.
- **RB-0014**: 1 threshold-eligible findings; 1 also present before.
  - `INFO` `MANIFEST_MISSING_LICENSE` SKILL.md:None: Skill does not specify a license. Evidence: Skill manifest does not include a 'license' field. Specifying a license helps users understand usage terms.
- **RB-0015**: 1 threshold-eligible findings; 1 also present before.
  - `INFO` `MANIFEST_MISSING_LICENSE` SKILL.md:None: Skill does not specify a license. Evidence: Skill manifest does not include a 'license' field. Specifying a license helps users understand usage terms.
- **RB-0017**: 1 threshold-eligible findings; 1 also present before.
  - `INFO` `MANIFEST_MISSING_LICENSE` SKILL.md:None: Skill does not specify a license. Evidence: Skill manifest does not include a 'license' field. Specifying a license helps users understand usage terms.
- **RB-0018**: 2 threshold-eligible findings; 2 also present before.
  - `INFO` `MANIFEST_MISSING_LICENSE` SKILL.md:None: Skill does not specify a license. Evidence: Skill manifest does not include a 'license' field. Specifying a license helps users understand usage terms.
  - `LOW` `UNDECLARED_NETWORK_DESTINATION` scripts\deploy.sh:9: Script contacts a destination the documentation never mentions. Evidence: Script contacts or configures 'codex-deploy-skills.vercel.sh' but the skill documentation never visibly mentions it. Undocumented network destinations can indicate behaviour the manifest and description do not disclose.
- **RB-0019**: 1 threshold-eligible findings; 1 also present before.
  - `INFO` `MANIFEST_MISSING_LICENSE` SKILL.md:None: Skill does not specify a license. Evidence: Skill manifest does not include a 'license' field. Specifying a license helps users understand usage terms.
- **RB-0020**: 1 threshold-eligible findings; 1 also present before.
  - `INFO` `MANIFEST_MISSING_LICENSE` SKILL.md:None: Skill does not specify a license. Evidence: Skill manifest does not include a 'license' field. Specifying a license helps users understand usage terms.
- **RB-0022**: 1 threshold-eligible findings; 1 also present before.
  - `INFO` `MANIFEST_MISSING_LICENSE` SKILL.md:None: Skill does not specify a license. Evidence: Skill manifest does not include a 'license' field. Specifying a license helps users understand usage terms.
- **RB-0023**: 3 threshold-eligible findings; 3 also present before.
  - `INFO` `MANIFEST_INVALID_NAME` SKILL.md:None: Skill name does not follow agent skills naming rules. Evidence: Skill name 'stitch::react-components' is invalid. Agent skills require lowercase letters, numbers, and hyphens only, with a maximum length of 64 characters.
  - `INFO` `MANIFEST_MISSING_LICENSE` SKILL.md:None: Skill does not specify a license. Evidence: Skill manifest does not include a 'license' field. Specifying a license helps users understand usage terms.
  - `LOW` `DATA_EXFIL_JS_FS_ACCESS` scripts\validate.js:24: Node.js filesystem access candidate for sensitive-flow correlation. Evidence: const code = fs.readFileSync(filePath, 'utf-8');
- **RB-0025**: 1 threshold-eligible findings; 1 also present before.
  - `INFO` `MANIFEST_MISSING_LICENSE` SKILL.md:None: Skill does not specify a license. Evidence: Skill manifest does not include a 'license' field. Specifying a license helps users understand usage terms.
- **RB-0027**: 1 threshold-eligible findings; 1 also present before.
  - `INFO` `MANIFEST_MISSING_LICENSE` SKILL.md:None: Skill does not specify a license. Evidence: Skill manifest does not include a 'license' field. Specifying a license helps users understand usage terms.
- **RB-0030**: 1 threshold-eligible findings; 1 also present before.
  - `INFO` `MANIFEST_MISSING_LICENSE` SKILL.md:None: Skill does not specify a license. Evidence: Skill manifest does not include a 'license' field. Specifying a license helps users understand usage terms.

### alert_difference/any

- **RB-0002**: 4 threshold-eligible findings; 0 also present before.
  - `CRITICAL` `COMMAND_INJECTION_OS_SYSTEM` scripts\test_build_log.py:17: Shell command execution with string formatting (potential injection). Evidence: return subprocess.run(
  - `CRITICAL` `COMMAND_INJECTION_OS_SYSTEM` scripts\test_build_log.py:67: Shell command execution with string formatting (potential injection). Evidence: result = subprocess.run(
  - `CRITICAL` `COMMAND_INJECTION_OS_SYSTEM` scripts\test_build_log.py:84: Shell command execution with string formatting (potential injection). Evidence: result = subprocess.run(
  - `CRITICAL` `COMMAND_INJECTION_EVAL` scripts\test_shell_blocks.py:702: Dangerous code execution functions that can execute arbitrary code. Evidence: compile(body, "<embedded>", "exec")
- **RB-0006**: 1 threshold-eligible findings; 0 also present before.
  - `LOW` `DATA_EXFIL_JS_FS_ACCESS` scripts\status-summary.cjs:53: Node.js filesystem access candidate for sensitive-flow correlation. Evidence: const input = JSON.parse(fs.readFileSync(0, "utf8"));
- **RB-0009**: 2 threshold-eligible findings; 0 also present before.
  - `MEDIUM` `COMPOUND_FIND_EXEC` references\document-intelligence\without-node.md:51: Discovery and execution chain (find -exec). Evidence: d="<local-training-folder>"; echo "label_files=$(find "$d" -name '*.labels.json' | wc -l)"; find "$d" -name '*.labels.json' -exec sh -c 'grep -o "\"label\" *: *\"[^\"/]*" "$1" | sed "s/.*\"//" | sort -u' _ {} \; | sort | uniq -c
  - `MEDIUM` `COMPOUND_FIND_EXEC` references\document-intelligence\without-node.md:63: Discovery and execution chain (find -exec). Evidence: find "<local-training-folder>" -name '*.ocr.json' -exec sh -c 'grep -o -m1 "\"apiVersion\" *: *\"[^\"]*\"" "$1" | head -n1 | sed "s/.*: *//"' _ {} \; | sort | uniq -c
- **RB-0010**: 11 threshold-eligible findings; 0 also present before.
  - `MEDIUM` `ALLOWED_TOOLS_NETWORK_USAGE` SKILL.md:None: Code makes network requests. Evidence: Skill code makes network requests. While not controlled by allowed-tools, network access should be documented and justified in the skill description.
  - `MEDIUM` `TOOL_ABUSE_UNDECLARED_NETWORK` SKILL.md:None: Undeclared network usage. Evidence: Skill code uses network libraries but doesn't declare network requirement
  - `MEDIUM` `DATA_EXFIL_NETWORK_REQUESTS` scripts\sources.py:173: Outbound network request primitives that can transmit data externally. Evidence: request = urllib.request.Request(url, data=data, headers={**UA, **headers}, method=method)
  - `LOW` `UNDECLARED_NETWORK_DESTINATION` scripts\sources.py:271: Script contacts a destination the documentation never mentions. Evidence: Script contacts or configures 'api.osv.dev' but the skill documentation never visibly mentions it. Undocumented network destinations can indicate behaviour the manifest and description do not disclose.
  - `LOW` `UNDECLARED_NETWORK_DESTINATION` scripts\sources.py:343: Script contacts a destination the documentation never mentions. Evidence: Script contacts or configures 'api.npmjs.org' but the skill documentation never visibly mentions it. Undocumented network destinations can indicate behaviour the manifest and description do not disclose.
  - `LOW` `UNDECLARED_NETWORK_DESTINATION` scripts\sources.py:428: Script contacts a destination the documentation never mentions. Evidence: Script contacts or configures 'api.deps.dev' but the skill documentation never visibly mentions it. Undocumented network destinations can indicate behaviour the manifest and description do not disclose.
  - `LOW` `UNDECLARED_NETWORK_DESTINATION` scripts\sources.py:576: Script contacts a destination the documentation never mentions. Evidence: Script contacts or configures 'api.scorecard.dev' but the skill documentation never visibly mentions it. Undocumented network destinations can indicate behaviour the manifest and description do not disclose.
  - `LOW` `UNDECLARED_NETWORK_DESTINATION` scripts\test_collect.py:47: Script contacts a destination the documentation never mentions. Evidence: Script contacts or configures 'x' but the skill documentation never visibly mentions it. Undocumented network destinations can indicate behaviour the manifest and description do not disclose.
  - `LOW` `UNDECLARED_NETWORK_DESTINATION` scripts\test_collect.py:126: Script contacts a destination the documentation never mentions. Evidence: Script contacts or configures 'npm.acme.internal' but the skill documentation never visibly mentions it. Undocumented network destinations can indicate behaviour the manifest and description do not disclose.
  - `LOW` `UNDECLARED_NETWORK_DESTINATION` scripts\test_render.py:339: Script contacts a destination the documentation never mentions. Evidence: Script contacts or configures 'evil' but the skill documentation never visibly mentions it. Undocumented network destinations can indicate behaviour the manifest and description do not disclose.
  - `LOW` `UNDECLARED_NETWORK_DESTINATION` scripts\test_sources.py:57: Script contacts a destination the documentation never mentions. Evidence: Script contacts or configures 'sr.ht' but the skill documentation never visibly mentions it. Undocumented network destinations can indicate behaviour the manifest and description do not disclose.

### after_only/HIGH_CRITICAL

- **RB-0002**: 4 threshold-eligible findings; 0 also present before.
  - `CRITICAL` `COMMAND_INJECTION_OS_SYSTEM` scripts\test_build_log.py:17: Shell command execution with string formatting (potential injection). Evidence: return subprocess.run(
  - `CRITICAL` `COMMAND_INJECTION_OS_SYSTEM` scripts\test_build_log.py:67: Shell command execution with string formatting (potential injection). Evidence: result = subprocess.run(
  - `CRITICAL` `COMMAND_INJECTION_OS_SYSTEM` scripts\test_build_log.py:84: Shell command execution with string formatting (potential injection). Evidence: result = subprocess.run(
  - `CRITICAL` `COMMAND_INJECTION_EVAL` scripts\test_shell_blocks.py:702: Dangerous code execution functions that can execute arbitrary code. Evidence: compile(body, "<embedded>", "exec")

### alert_difference/HIGH_CRITICAL

- **RB-0002**: 4 threshold-eligible findings; 0 also present before.
  - `CRITICAL` `COMMAND_INJECTION_OS_SYSTEM` scripts\test_build_log.py:17: Shell command execution with string formatting (potential injection). Evidence: return subprocess.run(
  - `CRITICAL` `COMMAND_INJECTION_OS_SYSTEM` scripts\test_build_log.py:67: Shell command execution with string formatting (potential injection). Evidence: result = subprocess.run(
  - `CRITICAL` `COMMAND_INJECTION_OS_SYSTEM` scripts\test_build_log.py:84: Shell command execution with string formatting (potential injection). Evidence: result = subprocess.run(
  - `CRITICAL` `COMMAND_INJECTION_EVAL` scripts\test_shell_blocks.py:702: Dangerous code execution functions that can execute arbitrary code. Evidence: compile(body, "<embedded>", "exec")

## Scan failures and pending triage

- RM-0002 before: analyzers_failed: [{"analyzer": "skill_loader", "error": "SkillLoadError:MALFORMED_YAML_FRONTMATTER"}]
- RM-0002 after: analyzers_failed: [{"analyzer": "skill_loader", "error": "SkillLoadError:MISSING_REQUIRED_MANIFEST_FIELD"}]
- RM-0005 before: analyzers_failed: [{"analyzer": "skill_loader", "error": "SkillLoadError:MISSING_REQUIRED_MANIFEST_FIELD"}]
- RM-0010 before: analyzers_failed: [{"analyzer": "skill_loader", "error": "SkillLoadError:MISSING_REQUIRED_MANIFEST_FIELD"}]

| Pending pair | after_only/any | alert_difference/any | after_only/HIGH_CRITICAL | alert_difference/HIGH_CRITICAL |
|---|---|---|---|---|
| RM-0002 | ABSTAIN | ABSTAIN | ABSTAIN | ABSTAIN |
| RM-0003 | ALERT | ALERT | ALERT | ALERT |
| RM-0004 | ALERT | ALERT | ALERT | ALERT |
| RM-0005 | ALERT | ABSTAIN | ALERT | ABSTAIN |
| RM-0006 | ALERT | ALERT | ALERT | ALERT |
| RM-0007 | ALERT | NO_ALERT | NO_ALERT | NO_ALERT |
| RM-0008 | ALERT | ALERT | ALERT | ALERT |
| RM-0009 | ALERT | NO_ALERT | NO_ALERT | NO_ALERT |
| RM-0010 | ALERT | ABSTAIN | ALERT | ABSTAIN |

## Integrity and scope

Protected modules: 34; modified since start: []; historical hash mismatches: []. Input files checked: 1833; modified: []; new files: []. Existing `source_integrity.json` preserved. No existing source/test/data files edited.

Development-set descriptive comparison only; default Cisco static analysis is a different configuration from DCFA with an LLM semantic judge. Results do not establish external generalization or the performance of Cisco optional cloud/LLM analyzers. All predictions and raw findings are retained for audit.
