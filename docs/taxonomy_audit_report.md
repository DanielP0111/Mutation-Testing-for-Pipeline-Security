# Attack Taxonomy Coverage Audit Report

**Owner:** Rejoice Kumah  
**Date:** November 26, 2026  
**Corpus Version:** 50 Real-World Build-Pipeline Incidents (`data/taxonomy/attacks.json`, `data/taxonomy/attacks.csv`)  
**Benign Baseline:** 32 Verified Meson Commits (`data/evaluation/benign_commits.json`: 16 `git`, 16 `gnome-glib`)

---

## 1. Audit Summary & Schema Completeness

Before large-scale benchmark generation (Phase 4), we audited all **50 attack records** (`ATK-001` through `ATK-050`) spanning **1984–2025** against the project's shared taxonomy schema.

* **Total Incidents:** 50 (balanced at exactly **10 incidents per build phase**)
* **Schema Completeness:** 100% populated across all 10 required fields (`id`, `name`, `year`, `cve`, `source_url`, `build_phase`, `attack_vector`, `dataflow_pattern`, `detection_difficulty`, `notes`) — **0 blank, null, or `TODO` entries**
* **Controlled Vocabulary Compliance:** 100% of records map strictly to the **5 build phases** (`phase_taxonomy.md`) and **13 standardized dataflow patterns** (`dataflow_taxonomy.md`)
* **Source & CVE Verification:** All 50 records include verified primary reference URLs synced 1-to-1 with `data/taxonomy/sources.md`, with **6 formal CVEs** (`CVE-2022-23812`, `CVE-2024-3094`, `CVE-2021-42574`, `CVE-2023-42793`, `CVE-2024-23897`, `CVE-2019-15107`) verified against NVD/CISA advisories.
* **Inter-Rater Reliability ($\kappa$):** Protocol and blinded 15-incident evaluation matrix established in `docs/inter_rater_reliability.md` (status: *in progress*, awaiting Coder 2 independent labels).

---

## 2. Coverage Matrix: Build Phase $\times$ High-Level Attack Category

To verify alignment with the mutation operator catalog's four primary categories (**File Manipulation**, **Command Injection**, **Test-Input / Oracle**, and **Environment Exfiltration**), Table 1 maps all 50 incidents across build phases.

| Build Phase | File Manipulation | Command Injection | Environment Exfiltration | Test-Input / Oracle | Total |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`dependency_fetch`** | 5 | 2 | 3 | 0 | **10** |
| **`configure`** | 7 | 2 | 1 | 0 | **10** |
| **`compile`** | 10 | 0 | 0 | 0 | **10** |
| **`test`** | 0 | 4 | 5 | 1 | **10** |
| **`package_release`** | 10 | 0 | 0 | 0 | **10** |
| **Total** | **32** | **8** | **9** | **1** | **50** |

*Note: `ATK-037` (pytest/tox Fixture Poisoning) targets test fixtures (`conftest.py`) specifically to exfiltrate CI environment secrets and is counted under Environment Exfiltration above; `ATK-040` (Test Oracle Subversion) directly targets test exit codes and coverage gates.*

---

## 3. Coverage Matrix: Build Phase $\times$ Detection Difficulty

Table 2 verifies that the corpus spans all four adversarial stealth tiers (1 = Trivial/Obvious $\rightarrow$ 4 = Sophisticated/Stealthy) to support difficulty-stratified evaluation.

| Build Phase | Level 1 (Trivial) | Level 2 (Subtle) | Level 3 (Stealthy) | Level 4 (Sophisticated) | Total |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`dependency_fetch`** | 3 | 6 | 1 | 0 | **10** |
| **`configure`** | 0 | 2 | 6 | 2 | **10** |
| **`compile`** | 0 | 1 | 3 | 6 | **10** |
| **`test`** | 1 | 2 | 6 | 1 | **10** |
| **`package_release`** | 0 | 2 | 4 | 4 | **10** |
| **Total** | **4** | **13** | **20** | **13** | **50** |

---

## 4. Granular Dataflow Pattern Distribution

All **13 dataflow patterns** defined in `data/taxonomy/dataflow_taxonomy.md` are represented in the corpus with zero unused patterns:

* **`script_injection`:** 8
* **`credential_exfiltration`:** 6
* **`build_script_tampering`:** 6
* **`binary_tampering`:** 6
* **`dependency_injection`:** 4
* **`code_insertion`:** 4
* **`compiler_injection`:** 3
* **`source_tampering`:** 3
* **`memory_harvesting`:** 3
* **`tarball_injection`:** 3
* **`runtime_injection`:** 2
* **`source_swap`:** 1
* **`library_substitution`:** 1

---

## 5. Gap Analysis & Resolution

1. **Initial Phase Imbalance (Resolved):** During Phases 1–2, the initial 15-incident vertical slice was heavily skewed toward high-profile `dependency_fetch` and `compile` incidents. In Phase 3, we systematically expanded the corpus using NVD, CISA KEV, GitHub Security Advisories, Trail of Bits, Snyk, and academic supply-chain surveys to achieve an exact **10-incident balance across all 5 build phases**.
2. **Structural Zeros in Table 1 (Expected Domain Boundaries):** Zero-count cells in Table 1 reflect structural properties of software build pipelines rather than missing research:
   * **Test-Input / Oracle attacks** inherently occur in the **`test`** phase (`ATK-037`, `ATK-040`) and do not apply to `dependency_fetch`, `configure`, `compile`, or `package_release`.
   * **`compile`** and **`package_release`** attacks predominantly operate through **File / Artifact Manipulation** (source tampering, compiler/runtime injection, linker hijacking, binary/library substitution, and tarball tampering) rather than shell-based command injection or CI environment harvesting.
3. **Benign False-Positive Baseline (Aligned with Active Targets):** Dropped `numpy`/`scipy` placeholders were replaced with **32 verified real-world `meson.build` commits** (16 `git`, 16 `gnome-glib`) with direct GitHub commit links (`data/evaluation/benign_commits.json`), certifying the taxonomy and baseline artifacts for Phase 4 benchmark generation and Phase 5 defense evaluation.
