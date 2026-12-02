"""Recompute inter-rater reliability (Cohen's kappa) for the build-phase coding
and regenerate the confusion-matrix figure, from the two source files:
  data/taxonomy/attacks.json                     (Coder 1 = taxonomy)
  data/taxonomy/irr/labeling_sheet_coder2.xlsx   (Coder 2 = independent)
Run from the repo root:  .venv/bin/python scripts/compute_irr.py
"""
import json, re, difflib
import openpyxl, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from collections import Counter

P = ["dependency_fetch", "configure", "compile", "test", "package_release"]
SHORT = ["dep_fetch", "configure", "compile", "test", "pkg_release"]

def norm(s):
    s = re.sub(r"\(.*?\)", "", s.lower())
    return " ".join(re.sub(r"[^a-z0-9]+", " ", s).split())

rows = json.load(open("data/taxonomy/attacks.json"))
rows = rows if isinstance(rows, list) else rows.get("attacks", rows)
c1 = {norm(r["name"]): r["build_phase"] for r in rows}

ws = openpyxl.load_workbook("data/taxonomy/irr/labeling_sheet_coder2.xlsx",
                            data_only=True)["Label"]
pairs = []
for i, row in enumerate(ws.iter_rows(values_only=True)):
    if i == 0 or not any(row):
        continue
    inc, p2 = str(row[1]), row[5]
    k = norm(inc)
    h = c1.get(k)
    if h is None:
        cand = difflib.get_close_matches(k, list(c1), n=1, cutoff=0.6)
        h = c1.get(cand[0]) if cand else None
    assert h is not None, f"could not match incident: {inc}"
    pairs.append((h, p2))

N = len(pairs)
agree = sum(a == b for a, b in pairs)
po = agree / N
m1, m2 = Counter(a for a, b in pairs), Counter(b for a, b in pairs)
pe = sum((m1[k] / N) * (m2[k] / N) for k in P)
kappa = (po - pe) / (1 - pe)
M = np.zeros((5, 5), int)
for a, b in pairs:
    M[P.index(a)][P.index(b)] += 1
print(f"N={N}  kappa={kappa:.3f}  raw={po:.3f} ({agree}/{N})")

fig, ax = plt.subplots(figsize=(5.4, 4.6))
im = ax.imshow(M, cmap="Blues", vmin=0, vmax=10)
ax.set_xticks(range(5)); ax.set_yticks(range(5))
ax.set_xticklabels(SHORT, rotation=35, ha="right", fontsize=9)
ax.set_yticklabels(SHORT, fontsize=9)
ax.set_xlabel("Coder 2 (independent)"); ax.set_ylabel("Coder 1 (taxonomy)")
ax.set_title(f"Build-phase coding agreement\nCohen's κ = {kappa:.3f}"
             f"  ({po*100:.0f}% raw, {agree}/{N})", fontsize=11, pad=10)
for i in range(5):
    for j in range(5):
        if M[i, j]:
            ax.text(j, i, M[i, j], ha="center", va="center", fontsize=11,
                    color="white" if M[i, j] >= 6 else "#1a1a1a",
                    fontweight="bold" if i == j else "normal")
ax.set_xticks(np.arange(-.5, 5, 1), minor=True)
ax.set_yticks(np.arange(-.5, 5, 1), minor=True)
ax.grid(which="minor", color="white", linewidth=1.2)
ax.tick_params(which="minor", length=0)
for s in ax.spines.values():
    s.set_visible(False)
cb = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
cb.set_label("incidents"); cb.outline.set_visible(False)
fig.tight_layout()
fig.savefig("data/taxonomy/irr/irr_confusion.pdf", bbox_inches="tight")
fig.savefig("data/taxonomy/irr/irr_confusion.png", dpi=200, bbox_inches="tight")
print("wrote data/taxonomy/irr/irr_confusion.{pdf,png}")
