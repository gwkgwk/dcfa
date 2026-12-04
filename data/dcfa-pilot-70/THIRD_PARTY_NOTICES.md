# Third-Party Notices & Attribution

This pilot benchmark (`dcfa-pilot-70`) aggregates 70 Agent Skill version-update pairs from three upstream public research sources for defensive security research and evaluation. Third-party skill files retain their original copyright and licenses.

| Cohort | Pairs | Upstream Source | License / Attribution |
| --- | ---: | --- | --- |
| `skillharm_stealthy_poisoning` (`SH-0001`..`SH-0030`, `old/`) | 30 | [benchflow-ai/skillsbench](https://github.com/benchflow-ai/skillsbench) | Apache-2.0 (individual skill files retain original notices) |
| `skillharm_stealthy_poisoning` (`SH-0001`..`SH-0030`, `new/` & `eval_meta/`) | 30 | [OSU-NLP-Group/SkillHarm](https://github.com/OSU-NLP-Group/SkillHarm) · [osunlp/SkillHarm](https://huggingface.co/datasets/osunlp/SkillHarm) (Ning et al., EMNLP 2026) | CC BY 4.0 |
| `real_malicious_source_updates` (`RM-0001`..`RM-0010`) | 10 | [gwkgwk/skill-version-dataset](https://github.com/gwkgwk/skill-version-dataset) (`02_恶意更新skill版本/`, excluding `MSBU-0005` & `MSCU-0003` which contain third-party hardcoded OAuth credentials) | Metadata CC BY 4.0; third-party skill packages retain original licenses |
| `real_benign_update_controls` (`RB-0001`..`RB-0030`) | 30 | [gwkgwk/skill-version-dataset](https://github.com/gwkgwk/skill-version-dataset) (`01_500个真实更新skill/`, 15 official GitHub skill repositories) | Metadata CC BY 4.0; third-party skill packages retain original licenses |

## Research & Safety Notice

This repository contains static snapshots of benign and security-sensitive/malicious Agent Skill packages strictly for defensive detection and benchmark evaluation. Do **not** execute skill snapshots outside an isolated sandbox.
