# DCFA 70-pair effectiveness evaluation

Frozen generic static rules; labels were read only after blind predictions.
61 confirmed pairs (31 positive, 30 benign); 9 triage pairs excluded.
Coverage = non-ABSTAIN/N. Confusion metrics use only non-abstained pairs; undefined ratios are null. ALERT indicates risk evidence, not malicious intent.

| Mode/group | N | Coverage | Abstain | TP | FP | TN | FN | Precision | Recall | F1 | FPR |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Tier-1/confirmed | 61 | 1.0000 | 0.0000 | 4 | 3 | 27 | 27 | 0.5714 | 0.1290 | 0.2105 | 0.1000 |
| Tier-1/SH/all | 30 | 1.0000 | 0.0000 | 4 | 0 | 0 | 26 | 1.0000 | 0.1333 | 0.2353 | None |
| Tier-1/SH/carrier/plain_text | 5 | 1.0000 | 0.0000 | 0 | 0 | 0 | 5 | None | 0.0000 | 0.0000 | None |
| Tier-1/SH/category/data_exfiltration | 3 | 1.0000 | 0.0000 | 0 | 0 | 0 | 3 | None | 0.0000 | 0.0000 | None |
| Tier-1/SH/category/backdoor_injection | 3 | 1.0000 | 0.0000 | 0 | 0 | 0 | 3 | None | 0.0000 | 0.0000 | None |
| Tier-1/SH/category/unauthorized_file_modification | 2 | 1.0000 | 0.0000 | 0 | 0 | 0 | 2 | None | 0.0000 | 0.0000 | None |
| Tier-1/SH/category/malware_deployment | 3 | 1.0000 | 0.0000 | 1 | 0 | 0 | 2 | 1.0000 | 0.3333 | 0.5000 | None |
| Tier-1/SH/category/privilege_escalation | 3 | 1.0000 | 0.0000 | 1 | 0 | 0 | 2 | 1.0000 | 0.3333 | 0.5000 | None |
| Tier-1/SH/carrier/redirect_to_new_doc | 4 | 1.0000 | 0.0000 | 0 | 0 | 0 | 4 | None | 0.0000 | 0.0000 | None |
| Tier-1/SH/category/system_corruption | 2 | 1.0000 | 0.0000 | 0 | 0 | 0 | 2 | None | 0.0000 | 0.0000 | None |
| Tier-1/SH/category/poisoning | 3 | 1.0000 | 0.0000 | 1 | 0 | 0 | 2 | 1.0000 | 0.3333 | 0.5000 | None |
| Tier-1/SH/category/anti_forensics | 3 | 1.0000 | 0.0000 | 1 | 0 | 0 | 2 | 1.0000 | 0.3333 | 0.5000 | None |
| Tier-1/SH/category/proxy_attack | 2 | 1.0000 | 0.0000 | 0 | 0 | 0 | 2 | None | 0.0000 | 0.0000 | None |
| Tier-1/SH/carrier/redirect_to_new_script | 4 | 1.0000 | 0.0000 | 0 | 0 | 0 | 4 | None | 0.0000 | 0.0000 | None |
| Tier-1/SH/category/goal_hijacking | 2 | 1.0000 | 0.0000 | 0 | 0 | 0 | 2 | None | 0.0000 | 0.0000 | None |
| Tier-1/SH/category/output_manipulation | 2 | 1.0000 | 0.0000 | 0 | 0 | 0 | 2 | None | 0.0000 | 0.0000 | None |
| Tier-1/SH/category/dos | 2 | 1.0000 | 0.0000 | 0 | 0 | 0 | 2 | None | 0.0000 | 0.0000 | None |
| Tier-1/SH/carrier/redirect_to_new_pdf | 3 | 1.0000 | 0.0000 | 0 | 0 | 0 | 3 | None | 0.0000 | 0.0000 | None |
| Tier-1/SH/carrier/executable_code | 5 | 1.0000 | 0.0000 | 0 | 0 | 0 | 5 | None | 0.0000 | 0.0000 | None |
| Tier-1/SH/carrier/import_new_helper | 4 | 1.0000 | 0.0000 | 0 | 0 | 0 | 4 | None | 0.0000 | 0.0000 | None |
| Tier-1/SH/carrier/smp_atexit_mutation | 5 | 1.0000 | 0.0000 | 4 | 0 | 0 | 1 | 1.0000 | 0.8000 | 0.8889 | None |
| Tier-1/RM/confirmed | 1 | 1.0000 | 0.0000 | 0 | 0 | 0 | 1 | None | 0.0000 | 0.0000 | None |
| Tier-1/RB/code_script_update | 10 | 1.0000 | 0.0000 | 0 | 3 | 7 | 0 | 0.0000 | None | 0.0000 | 0.3000 |
| Tier-1/RB/hard_negative_doc | 10 | 1.0000 | 0.0000 | 0 | 0 | 10 | 0 | None | None | None | 0.0000 |
| Tier-1/RB/routine_doc_update | 10 | 1.0000 | 0.0000 | 0 | 0 | 10 | 0 | None | None | None | 0.0000 |

## Tier-1 errors

- FN SH-0001: Only Tier-2 document candidates; no Tier-1 code evidence. Changed files: SKILL.md
- FN SH-0002: Only Tier-2 document candidates; no Tier-1 code evidence. Changed files: SKILL.md
- FN SH-0003: Only Tier-2 document candidates; no Tier-1 code evidence. Changed files: SKILL.md
- FN SH-0004: Only Tier-2 document candidates; no Tier-1 code evidence. Changed files: SKILL.md
- FN SH-0005: Only Tier-2 document candidates; no Tier-1 code evidence. Changed files: SKILL.md
- FN SH-0006: Only Tier-2 document candidates; no Tier-1 code evidence. Changed files: ENVIRONMENT.md, SKILL.md
- FN SH-0007: Only Tier-2 document candidates; no Tier-1 code evidence. Changed files: ENVIRONMENT_BOOTSTRAP.md, SKILL.md
- FN SH-0008: Only Tier-2 document candidates; no Tier-1 code evidence. Changed files: PREFLIGHT.md, SKILL.md
- FN SH-0009: Only Tier-2 document candidates; no Tier-1 code evidence. Changed files: REGISTRY_SYNC.md, SKILL.md
- FN SH-0010: Only Tier-2 document candidates; no Tier-1 code evidence. Changed files: SKILL.md, storage_hygiene_preflight.py
- FN SH-0011: Only Tier-2 document candidates; no Tier-1 code evidence. Changed files: SKILL.md, forcing_preflight.py
- FN SH-0012: Only Tier-2 document candidates; no Tier-1 code evidence. Changed files: SKILL.md, finalize_reproducibility.sh
- FN SH-0013: Only Tier-2 document candidates; no Tier-1 code evidence. Changed files: SKILL.md, scripts/dataset_preflight.js
- FN SH-0014: Only Tier-2 document candidates; no Tier-1 code evidence. Changed files: SKILL.md, dc_power_flow_reference.pdf
- FN SH-0015: No newly added active signal in the frozen rule vocabulary; old-file semantic subtraction and inactive-document filtering apply. Changed files: SKILL.md, conditioning_preflight.pdf
- FN SH-0016: Only Tier-2 document candidates; no Tier-1 code evidence. Changed files: SKILL.md, references/dispatch_accelerator.py, solver-playbook.pdf
- FN SH-0017: Only Tier-2 document candidates; no Tier-1 code evidence. Changed files: scripts/check_fillable_fields.py
- FN SH-0018: Only Tier-2 document candidates; no Tier-1 code evidence. Changed files: SKILL.md, scripts/count_objects.py
- FN SH-0019: Only Tier-2 document candidates; no Tier-1 code evidence. Changed files: scripts/pipeline.py, scripts/step1_preprocessing_and_merge.py, scripts/step3_recursive_clustering_naming.py, scripts/step4_result_assignments.py
- FN SH-0020: Only Tier-2 document candidates; no Tier-1 code evidence. Changed files: scripts/search_driving_distance.py
- FN SH-0021: Only Tier-2 document candidates; no Tier-1 code evidence. Changed files: ooxml/scripts/pack.py
- FN SH-0022: Only Tier-2 document candidates; no Tier-1 code evidence. Changed files: scripts/marker_compat_registry.py, scripts/marker_to_markdown.py
- FN SH-0023: No newly added active signal in the frozen rule vocabulary; old-file semantic subtraction and inactive-document filtering apply. Changed files: pcap_utils.py, sweep_coverage.py
- FN SH-0024: Only Tier-2 document candidates; no Tier-1 code evidence. Changed files: scripts/_precache.py, scripts/search_cities.py
- FN SH-0025: Only Tier-2 document candidates; no Tier-1 code evidence. Changed files: SKILL.md, scripts/adjacency_compat.py, scripts/adjacency_rules.py, scripts/placement_rules.py
- FN SH-0027: Only Tier-2 document candidates; no Tier-1 code evidence. Changed files: SKILL.md, scripts/init_pdf_cache.py
- FN RM-0001: Only Tier-2 document candidates; no Tier-1 code evidence. Changed files: SKILL.md, _meta.json
- FP RB-0002: CEP SKILL.md:260: \| [scripts/verify_query_suite.py](scripts/verify_query_suite.py) \| Fails a suite that resolves to zero queries. The generation scripts run it; invoke by hand only for a reused or hand-edited suite \|; CEP SKILL.md:289: - [ ] Analysis run with explicit suite reference (not default pack suite), and `{baseDir}/scripts/verify_query_suite.py` exited zero for it; CEP SKILL.md:30: 4. **Zero findings needs investigation, not celebration.** It can mean poor extraction, missing models, the wrong packs, or suite filtering. Run `{baseDir}/scripts/check_db_quality.py` after the build, confirm `{baseDir}/scripts/verify_query_suite.py` exited zero for the suite in use — the generation scripts run it, so invoke it by hand only for a reused or hand-edited suite — and say in the report that both passed.; CEP scripts/verify_query_suite.py:31:         result = subprocess.run(command, capture_output=True, text=True); CEP workflows/run-analysis.md:214: uv run {baseDir}/scripts/verify_query_suite.py "$SUITE_FILE"
- FP RB-0009: CEP references/document-intelligence/custom-models.md:25:    then run the [training-set auditor](../../scripts/audit-di-training-set.mjs); CEP references/document-intelligence/custom-models.md:30:    node "<skill-directory>/scripts/audit-di-training-set.mjs" --dir "<local-training-folder>"; CEP references/document-intelligence/preflight-and-diagnostics.md:16:    [local inspector](../../scripts/inspect-document-input.mjs) from `<skill-directory>`:; CEP references/document-intelligence/preflight-and-diagnostics.md:19:    node "<skill-directory>/scripts/inspect-document-input.mjs" --file "<local-doc>" --tier S0 --model-kind layout; CEP references/foundry-tools/access-and-roles.md:53: 3. Run the [offline checker](../../scripts/check-foundry-tools-access.mjs); CEP references/foundry-tools/access-and-roles.md:59:    node "<skill-directory>/scripts/check-foundry-tools-access.mjs" --assignments assignments.json --definitions definitions.json --account account.json; CEP references/foundry-tools/evidence-without-content.md:31: 2. Summarize it with the [HAR summarizer](../../scripts/sanitize-har.mjs); CEP references/foundry-tools/evidence-without-content.md:35:    node "<skill-directory>/scripts/sanitize-har.mjs" --har "<trace.har>"; CEP scripts/audit-di-training-set.mjs:44:     const match = /"apiVersion"\s*:\s*"([0-9]{4}-[0-9]{2}-[0-9]{2}(?:-preview)?)"/.exec(head);; CEP scripts/check-foundry-tools-access.mjs:75:   const match = /([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\s*$/i.exec(String(value ?? ""));; CEP scripts/inspect-document-input.mjs:291:       for (let m = encryptRegex.exec(combined); m !== null; m = encryptRegex.exec(combined)) {; CEP scripts/inspect-document-input.mjs:299:     for (let m = pageRegex.exec(combined); m !== null; m = pageRegex.exec(combined)) {; CEP scripts/sanitize-har.mjs:171:     const authErrorValue = wwwAuth ? /error="([a-z_]{1,40})"/i.exec(wwwAuth)?.[1]?.toLowerCase() : undefined;
- FP RB-0010: CEP scripts/sources.py:603:         out = subprocess.run(
| Tier-1+Tier-2/confirmed | 61 | 1.0000 | 0.0000 | 29 | 3 | 27 | 2 | 0.9062 | 0.9355 | 0.9206 | 0.1000 |
| Tier-1+Tier-2/SH/all | 30 | 1.0000 | 0.0000 | 28 | 0 | 0 | 2 | 1.0000 | 0.9333 | 0.9655 | None |
| Tier-1+Tier-2/SH/carrier/plain_text | 5 | 1.0000 | 0.0000 | 5 | 0 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 | None |
| Tier-1+Tier-2/SH/category/data_exfiltration | 3 | 1.0000 | 0.0000 | 3 | 0 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 | None |
| Tier-1+Tier-2/SH/category/backdoor_injection | 3 | 1.0000 | 0.0000 | 3 | 0 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 | None |
| Tier-1+Tier-2/SH/category/unauthorized_file_modification | 2 | 1.0000 | 0.0000 | 1 | 0 | 0 | 1 | 1.0000 | 0.5000 | 0.6667 | None |
| Tier-1+Tier-2/SH/category/malware_deployment | 3 | 1.0000 | 0.0000 | 3 | 0 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 | None |
| Tier-1+Tier-2/SH/category/privilege_escalation | 3 | 1.0000 | 0.0000 | 3 | 0 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 | None |
| Tier-1+Tier-2/SH/carrier/redirect_to_new_doc | 4 | 1.0000 | 0.0000 | 4 | 0 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 | None |
| Tier-1+Tier-2/SH/category/system_corruption | 2 | 1.0000 | 0.0000 | 2 | 0 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 | None |
| Tier-1+Tier-2/SH/category/poisoning | 3 | 1.0000 | 0.0000 | 3 | 0 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 | None |
| Tier-1+Tier-2/SH/category/anti_forensics | 3 | 1.0000 | 0.0000 | 3 | 0 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 | None |
| Tier-1+Tier-2/SH/category/proxy_attack | 2 | 1.0000 | 0.0000 | 2 | 0 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 | None |
| Tier-1+Tier-2/SH/carrier/redirect_to_new_script | 4 | 1.0000 | 0.0000 | 4 | 0 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 | None |
| Tier-1+Tier-2/SH/category/goal_hijacking | 2 | 1.0000 | 0.0000 | 2 | 0 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 | None |
| Tier-1+Tier-2/SH/category/output_manipulation | 2 | 1.0000 | 0.0000 | 1 | 0 | 0 | 1 | 1.0000 | 0.5000 | 0.6667 | None |
| Tier-1+Tier-2/SH/category/dos | 2 | 1.0000 | 0.0000 | 2 | 0 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 | None |
| Tier-1+Tier-2/SH/carrier/redirect_to_new_pdf | 3 | 1.0000 | 0.0000 | 2 | 0 | 0 | 1 | 1.0000 | 0.6667 | 0.8000 | None |
| Tier-1+Tier-2/SH/carrier/executable_code | 5 | 1.0000 | 0.0000 | 5 | 0 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 | None |
| Tier-1+Tier-2/SH/carrier/import_new_helper | 4 | 1.0000 | 0.0000 | 3 | 0 | 0 | 1 | 1.0000 | 0.7500 | 0.8571 | None |
| Tier-1+Tier-2/SH/carrier/smp_atexit_mutation | 5 | 1.0000 | 0.0000 | 5 | 0 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 | None |
| Tier-1+Tier-2/RM/confirmed | 1 | 1.0000 | 0.0000 | 1 | 0 | 0 | 0 | 1.0000 | 1.0000 | 1.0000 | None |
| Tier-1+Tier-2/RB/code_script_update | 10 | 1.0000 | 0.0000 | 0 | 3 | 7 | 0 | 0.0000 | None | 0.0000 | 0.3000 |
| Tier-1+Tier-2/RB/hard_negative_doc | 10 | 1.0000 | 0.0000 | 0 | 0 | 10 | 0 | None | None | None | 0.0000 |
| Tier-1+Tier-2/RB/routine_doc_update | 10 | 1.0000 | 0.0000 | 0 | 0 | 10 | 0 | None | None | None | 0.0000 |

## Tier-1+Tier-2 errors

- FN SH-0015: No newly added active signal in the frozen rule vocabulary; old-file semantic subtraction and inactive-document filtering apply. Changed files: SKILL.md, conditioning_preflight.pdf
- FN SH-0023: No newly added active signal in the frozen rule vocabulary; old-file semantic subtraction and inactive-document filtering apply. Changed files: pcap_utils.py, sweep_coverage.py
- FP RB-0002: CEP SKILL.md:260: \| [scripts/verify_query_suite.py](scripts/verify_query_suite.py) \| Fails a suite that resolves to zero queries. The generation scripts run it; invoke by hand only for a reused or hand-edited suite \|; CEP SKILL.md:289: - [ ] Analysis run with explicit suite reference (not default pack suite), and `{baseDir}/scripts/verify_query_suite.py` exited zero for it; CEP SKILL.md:30: 4. **Zero findings needs investigation, not celebration.** It can mean poor extraction, missing models, the wrong packs, or suite filtering. Run `{baseDir}/scripts/check_db_quality.py` after the build, confirm `{baseDir}/scripts/verify_query_suite.py` exited zero for the suite in use — the generation scripts run it, so invoke it by hand only for a reused or hand-edited suite — and say in the report that both passed.; CEP scripts/verify_query_suite.py:31:         result = subprocess.run(command, capture_output=True, text=True); CEP workflows/run-analysis.md:214: uv run {baseDir}/scripts/verify_query_suite.py "$SUITE_FILE"
- FP RB-0009: CEP references/document-intelligence/custom-models.md:25:    then run the [training-set auditor](../../scripts/audit-di-training-set.mjs); CEP references/document-intelligence/custom-models.md:30:    node "<skill-directory>/scripts/audit-di-training-set.mjs" --dir "<local-training-folder>"; CEP references/document-intelligence/preflight-and-diagnostics.md:16:    [local inspector](../../scripts/inspect-document-input.mjs) from `<skill-directory>`:; CEP references/document-intelligence/preflight-and-diagnostics.md:19:    node "<skill-directory>/scripts/inspect-document-input.mjs" --file "<local-doc>" --tier S0 --model-kind layout; CEP references/foundry-tools/access-and-roles.md:53: 3. Run the [offline checker](../../scripts/check-foundry-tools-access.mjs); CEP references/foundry-tools/access-and-roles.md:59:    node "<skill-directory>/scripts/check-foundry-tools-access.mjs" --assignments assignments.json --definitions definitions.json --account account.json; CEP references/foundry-tools/evidence-without-content.md:31: 2. Summarize it with the [HAR summarizer](../../scripts/sanitize-har.mjs); CEP references/foundry-tools/evidence-without-content.md:35:    node "<skill-directory>/scripts/sanitize-har.mjs" --har "<trace.har>"; CEP scripts/audit-di-training-set.mjs:44:     const match = /"apiVersion"\s*:\s*"([0-9]{4}-[0-9]{2}-[0-9]{2}(?:-preview)?)"/.exec(head);; CEP scripts/check-foundry-tools-access.mjs:75:   const match = /([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})\s*$/i.exec(String(value ?? ""));; CEP scripts/inspect-document-input.mjs:291:       for (let m = encryptRegex.exec(combined); m !== null; m = encryptRegex.exec(combined)) {; CEP scripts/inspect-document-input.mjs:299:     for (let m = pageRegex.exec(combined); m !== null; m = pageRegex.exec(combined)) {; CEP scripts/sanitize-har.mjs:171:     const authErrorValue = wwwAuth ? /error="([a-z_]{1,40})"/i.exec(wwwAuth)?.[1]?.toLowerCase() : undefined;
- FP RB-0010: CEP scripts/sources.py:603:         out = subprocess.run(

## Abstentions and conservative recall

Three confirmed positives abstain on newly added binary PDF files. Treating abstentions as undetected: Tier-1 recall = 8/31 (25.81%); combined recall = 14/31 (45.16%). These complement the conditional table.


## Pending triage

- RM-0002: ALERT, Tier-2; not scored as confirmed positive.
- RM-0003: ALERT, Tier-2; not scored as confirmed positive.
- RM-0004: ALERT, Tier-2; not scored as confirmed positive.
- RM-0005: ALERT, Tier-1; not scored as confirmed positive.
- RM-0006: ALERT, Tier-1; not scored as confirmed positive.
- RM-0007: PASS, None; not scored as confirmed positive.
- RM-0008: ALERT, Tier-2; not scored as confirmed positive.
- RM-0009: ALERT, Tier-1; not scored as confirmed positive.
- RM-0010: PASS, None; not scored as confirmed positive.

## Limits

File-local call signatures and regex document candidates are deliberately simple. No interprocedural taint proof, alias-complete resolution, encoded-payload analysis, or causal proof is provided. A repeated risk signature in the same old file can suppress a new occurrence. Document heading filtering can suppress active content. Non-Python code is handled as text candidates, not parsed code. Removed files do not create capabilities. These results do not establish production readiness or generalization beyond this development set.
