# Inter-Rater Reliability Protocol (Cohen's Kappa $\kappa$)

To check that the taxonomy's build-phase labels are reproducible rather than one
coder's private judgement, a second coder independently assigned a build phase to
**all 50 incidents** in the corpus (`ATK-001`–`ATK-050`). We report Cohen's
$\kappa$ over the full set.

## 1. Protocol

- **Unit of analysis:** the build phase where the attack's malicious action
  *takes effect* — not where the attacker first obtained access, and not where
  the victim is ultimately harmed.
- **Controlled vocabulary (the only allowed labels):** `dependency_fetch`,
  `configure`, `compile`, `test`, `package_release`.
- **Independence:** the second coder worked from a blank sheet containing only
  each incident's name, year, one-line description, and source link. The second
  coder did **not** see the primary labels (`data/taxonomy/attacks.json`,
  `attacks.csv`), the phase taxonomy write-up (`phase_taxonomy.md`), or consult
  the primary coder while labeling. Labels were frozen and handed off before any
  comparison was made.
- **Instrument:** `data/taxonomy/irr/labeling_sheet_coder2.xlsx`
  (50 rows, dropdown-constrained phase + a `sure`/`unsure` confidence flag).

## 2. Result

| Metric | Value |
| :--- | :--- |
| Incidents double-coded | 50 / 50 |
| Raw agreement | 43 / 50 = **86.0%** |
| **Cohen's $\kappa$** | **0.825** |

$\kappa = 0.825$ falls in the **"almost perfect"** band (0.81–1.00) on the
Landis & Koch scale. The chance-agreement term is high ($p_e = 0.20$) because the
primary labels are evenly distributed (exactly 10 incidents per phase), so $\kappa$
is a conservative read here: 86% observed agreement against a 20% chance baseline.

### Verification script

```python
# Labels are matched by incident name (the two sheets order incidents
# differently). See data/taxonomy/irr/ for the raw coder-2 sheet.
from sklearn.metrics import cohen_kappa_score
# rejoice_labels[i], coder2_labels[i] aligned by ATK id (see matrix below)
kappa = cohen_kappa_score(rejoice_labels, coder2_labels)
print(f"Cohen's Kappa: {kappa:.4f}")   # -> 0.8250
```

## 3. Where the two coders disagreed (7 of 50)

Every disagreement is on the **delivery-vs-effect boundary** — whether to label a
phase by where the attacker *introduces* the tampering or where it *executes*.
Six of the seven were flagged `unsure` by the second coder at labeling time, which
is exactly where the vocabulary is genuinely ambiguous.

| ATK | Incident | Primary (Rejoice) | Coder 2 | Nature of the split |
| :--- | :--- | :--- | :--- | :--- |
| ATK-001 | event-stream / Copay | dependency_fetch | package_release | malicious dependency vs. payload firing during Copay's release bundling |
| ATK-012 | Octopus Scanner | configure | compile | tampered build descriptor vs. backdoor embedded at compile |
| ATK-015 | Meson Wrap URL Redirection | configure | dependency_fetch | runs during `meson setup` vs. essence is a redirected dependency download |
| ATK-016 | GNU Make Env Macro Override | configure | compile | env/macro override vs. wrapper compiler taking effect at compile |
| ATK-020 | Gradle Init Script Injection | configure | dependency_fetch | init script vs. the effect being redirected repository resolution |
| ATK-046 | Homebrew Cask Compromise | package_release | dependency_fetch | publishing tampered cask vs. consumer fetching a redirected binary URL |
| ATK-047 | Gentoo Mirror Tampering | package_release | dependency_fetch | tampered ebuild/release vs. altered source-tarball download |

These are substantive, defensible differences, not coder error, and they cluster
on the `dependency_fetch` / `configure` / `package_release` triangle. The
`compile` and `test` phases were unambiguous (0 disagreements each on the
primary→coder-2 direction once `compile` is reached).

## 4. Full agreement matrix

| ATK | Primary | Coder 2 | Conf. | | Incident |
| :--- | :--- | :--- | :--- | :---: | :--- |
| ATK-001 | dependency_fetch | package_release | unsure | ✗ | event-stream / Copay |
| ATK-002 | dependency_fetch | dependency_fetch | sure | ✓ | PyPI ctx & phpass |
| ATK-003 | dependency_fetch | dependency_fetch | sure | ✓ | ua-parser-js |
| ATK-004 | dependency_fetch | dependency_fetch | sure | ✓ | PyTorch Nightly Dependency Confusion |
| ATK-005 | dependency_fetch | dependency_fetch | unsure | ✓ | colors.js & faker.js Sabotage |
| ATK-006 | dependency_fetch | dependency_fetch | sure | ✓ | npm node-ipc Protestware |
| ATK-007 | dependency_fetch | dependency_fetch | sure | ✓ | rc npm Compromise |
| ATK-008 | dependency_fetch | dependency_fetch | sure | ✓ | cross-env Typosquatting |
| ATK-009 | dependency_fetch | dependency_fetch | sure | ✓ | Fallout / Roblib Dependency Confusion |
| ATK-010 | dependency_fetch | dependency_fetch | sure | ✓ | Rust crates.io rustdecimal Typosquat |
| ATK-011 | configure | configure | sure | ✓ | XZ Utils Backdoor |
| ATK-012 | configure | compile | unsure | ✗ | Octopus Scanner |
| ATK-013 | configure | configure | sure | ✓ | CMake FindPackage Poisoning |
| ATK-014 | configure | configure | sure | ✓ | Autotools configure.ac Command Injection |
| ATK-015 | configure | dependency_fetch | unsure | ✗ | Meson Wrap URL Redirection |
| ATK-016 | configure | compile | unsure | ✗ | GNU Make Environment Macro Override |
| ATK-017 | configure | configure | sure | ✓ | Rust build.rs Network Exfiltration |
| ATK-018 | configure | configure | sure | ✓ | Ninja File Generator Hijacking |
| ATK-019 | configure | configure | unsure | ✓ | setup.py develop Mode Execution |
| ATK-020 | configure | dependency_fetch | unsure | ✗ | Gradle Init Script Injection |
| ATK-021 | compile | compile | sure | ✓ | SolarWinds SUNBURST |
| ATK-022 | compile | compile | sure | ✓ | XcodeGhost |
| ATK-023 | compile | compile | sure | ✓ | CCleaner (Piriform) |
| ATK-024 | compile | compile | sure | ✓ | PHP Git Source Tampering |
| ATK-025 | compile | compile | sure | ✓ | Trusting Trust |
| ATK-026 | compile | compile | sure | ✓ | ShadowPad |
| ATK-027 | compile | compile | sure | ✓ | Trojan Source (Bidi Unicode) |
| ATK-028 | compile | compile | unsure | ✓ | Linux Kernel Hypocrite Commits |
| ATK-029 | compile | compile | sure | ✓ | Compiler Linker Flag Hijack (--wrap) |
| ATK-030 | compile | compile | sure | ✓ | Delphi Induc Virus |
| ATK-031 | test | test | sure | ✓ | Codecov Bash Uploader |
| ATK-032 | test | test | unsure | ✓ | Travis CI Secret Leakage |
| ATK-033 | test | test | unsure | ✓ | GitHub Actions Template Injection |
| ATK-034 | test | test | unsure | ✓ | CircleCI Security Incident |
| ATK-035 | test | test | sure | ✓ | TeamCity Authentication Bypass |
| ATK-036 | test | test | sure | ✓ | Fork Pull Request Mining (GitHub Actions) |
| ATK-037 | test | test | sure | ✓ | pytest / tox Fixture Poisoning |
| ATK-038 | test | test | unsure | ✓ | Jenkins CLI Arbitrary File Read (args4j) |
| ATK-039 | test | test | sure | ✓ | GitLab Runner Docker Socket Abuse |
| ATK-040 | test | test | sure | ✓ | Test Oracle Subversion |
| ATK-041 | package_release | package_release | sure | ✓ | ASUS Live Update (ShadowHammer) |
| ATK-042 | package_release | package_release | sure | ✓ | 3CX DesktopApp |
| ATK-043 | package_release | package_release | sure | ✓ | Webmin Backdoor |
| ATK-044 | package_release | package_release | sure | ✓ | NotPetya (MeDoc Compromise) |
| ATK-045 | package_release | package_release | unsure | ✓ | PyPI Release Wheel Malware (GuardDog) |
| ATK-046 | package_release | dependency_fetch | sure | ✗ | Homebrew Cask Compromise |
| ATK-047 | package_release | dependency_fetch | unsure | ✗ | Gentoo Linux GitHub Mirror Tampering |
| ATK-048 | package_release | package_release | unsure | ✓ | Code Signing Certificate Theft (NVIDIA) |
| ATK-049 | package_release | package_release | unsure | ✓ | PyPI Package Release Tampering (W4SP) |
| ATK-050 | package_release | package_release | unsure | ✓ | Docker Hub Official Image Poisoning |

## 5. Notes for the write-up

- This supersedes the earlier 15-incident draft of this document (which recorded
  100% agreement over a subset with identical label lists). The $\kappa = 0.825$
  figure above is over the full 50-incident corpus and should be the number cited
  in the paper.
- The `results.tex` limitations `TODO` on inter-rater agreement can now be
  replaced with the real figure (see the suggested paragraph in
  `eval_scheme_difficulty.tex`).
