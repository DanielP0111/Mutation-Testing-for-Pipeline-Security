# Inter-rater reliability (build-phase coding)

Two coders independently assigned one of five build phases to each of the 50
corpus incidents. Coder 1 is the taxonomy (`data/taxonomy/attacks.json`,
balanced 10/phase by construction). Coder 2 (`irr/labeling_sheet_coder2.xlsx`)
labeled blind to the taxonomy, from the closed 5-category vocabulary only.

**Cohen's kappa = 0.825** (raw agreement 86%, 43/50) — "almost perfect"
(Landis & Koch > 0.80).

Confusion (row = Coder 1, col = Coder 2):

|                  | dep_fetch | configure | compile | test | pkg_release |
|------------------|----------:|----------:|--------:|-----:|------------:|
| dependency_fetch | 9 | 0 | 0 | 0 | 1 |
| configure        | 2 | 6 | 2 | 0 | 0 |
| compile          | 0 | 0 | 10 | 0 | 0 |
| test             | 0 | 0 | 0 | 10 | 0 |
| package_release  | 2 | 0 | 0 | 0 | 8 |

compile and test were reproduced perfectly; `configure` is the softest category
(6/10), with its build-script-injection incidents split toward `compile` and
`dependency_fetch`. 6 of the 7 disagreements were ones Coder 2 marked "unsure";
agreement was 97% (32/33) on "sure" items vs 65% (11/17) on "unsure" items, so
residual disagreement concentrates in a few self-flagged boundary cases.

Because Coder 1's corpus is phase-balanced by design, expected-chance agreement
is governed by Coder 2's marginals (pe = 0.20); kappa remains valid.

Disagreements (Coder 1 -> Coder 2): ATK-012 Octopus Scanner (configure->compile),
ATK-016 GNU Make macro override (configure->compile), ATK-015 Meson wrap redirect
(configure->dependency_fetch), ATK-020 Gradle init script (configure->dependency_fetch),
ATK-046 Homebrew cask (package_release->dependency_fetch), ATK-047 Gentoo mirror
(package_release->dependency_fetch), ATK-001 event-stream (dependency_fetch->package_release).
