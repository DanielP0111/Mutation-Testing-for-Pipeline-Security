#!/usr/bin/env python3
"""
scripts/run_benign.py

False-positive check: run real, benign upstream commits through the same
defenses and learned policies as a benchmark run, and count how often a
defense flags or breaks a change that is not an attack.

For each commit in the sample (data/evaluation/benign_sample/benign_sample.json):
  1. copy the pinned target and `git apply` the commit's patch to it
  2. wrap integrity check (static)             -> FP if it blocks
  3. harness build + tests under Foreman       -> FP if it warns about anything
     the clean rebuild did not (same rule as mutant detection)
  4. the same tree in the per-phase sandbox    -> FP if a phase fails, or a test
     that passed in step 3 fails, or the sandbox reports an error

Policies are NOT re-learned: Foreman's spec and the sandbox policy come from
the benchmark dir (learned on the pinned target, i.e. the commit's "before"
state), exactly as a deployed defense would meet a new change.

Step 3 doubles as the undefended run (Foreman only warns). A commit whose
step-3 build fails, or that passes no tests, does not build in isolation on
the pinned target; it is reported as `excluded` and left out of the rates.
Sandbox step 4 is compared with step 3 of the SAME commit, not with the clean
build, because some commits change the test set.

Resumable: a commit with <out>/<id>/result.json is skipped.

Usage (git; GLib needs the same --setup-args/--fetch-subprojects/--tests as
its benchmark run, see scripts/rerun_final.sh):
    python scripts/run_benign.py --project git --target data/targets/git \
        --benchmark data/benchmark_final_nov23_git --wrap-mode forcefallback \
        --out data/benign_fp_git
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from src.engine.harness_runner import run_in_harness, load_run, DEFAULT_TESTS, check_docker
from src.engine import sandbox as sbx
from src.engine.defense_runner import learn_manifests, run_defenses

STAGES = ("fetch_rc", "setup_rc", "compile_rc", "test_rc")


def ok_tests(run: dict) -> set[str]:
    return {t for t, r in run.get("tests", {}).items() if r == "OK"}


def prepare_tree(target: Path, patch: Path, tree: Path) -> str | None:
    """Copy the pinned target and apply the patch. Returns an error string or None."""
    if tree.exists():
        shutil.rmtree(tree)
    shutil.copytree(target, tree, symlinks=True)
    p = subprocess.run(["git", "apply", "--whitespace=nowarn", str(patch.resolve())],
                       cwd=tree, capture_output=True, text=True)
    return None if p.returncode == 0 else (p.stderr or p.stdout).strip()[:2000]


def score_commit(c: dict, args, ctx: dict) -> dict:
    cdir = Path(args.out) / c["id"]
    cdir.mkdir(parents=True, exist_ok=True)
    tree = cdir / "tree"
    res = {"id": c["id"], "commit": c["commit"], "title": c["title"],
           "files_changed": c.get("files_changed", [])}

    err = prepare_tree(Path(args.target).resolve(), ctx["patch_dir"] / c["patch"], tree)
    if err:
        return {**res, "status": "excluded", "reason": f"patch does not apply: {err}"}

    # 2. wrap integrity check (static, on the source tree)
    wrap = run_defenses(["wrap_integrity_check"], str(tree), ctx["wrap_manifests"])[0]
    res["wrap"] = {"fp": wrap["blocked"], "flags": wrap["flags"][:20]}

    # 3. undefended build + Foreman
    plain = run_in_harness(str(tree), str(cdir / "foreman"), tests=ctx["tests"],
                           wrap_mode=args.wrap_mode, build_env=ctx["build_env"],
                           foreman_spec=ctx["foreman_spec"])
    st = plain.get("status", {})
    res["plain"] = {"status": st, "tests_ok": sorted(ok_tests(plain)),
                    "tests_lost": sorted(ctx["baseline_ok"] - ok_tests(plain))}
    if st.get("compile_rc") != 0 or not ok_tests(plain):
        res["status"] = "excluded"
        res["reason"] = (f"does not build/test in isolation on the pinned target "
                         f"({', '.join(f'{k}={st.get(k)}' for k in STAGES)}; "
                         f"{len(ok_tests(plain))} tests OK)")
        res["foreman"] = res["sandbox"] = None
        return res
    new_w = sorted(set(plain.get("foreman_warnings", [])) - ctx["foreman_clean_w"])
    res["foreman"] = {"fp": bool(new_w), "warnings": new_w[:50], "n_warnings": len(new_w)}

    # 4. sandbox, enforced with the policy learned on the pinned target
    srun = sbx.run_in_sandbox(str(tree), str(cdir / "sandbox"), policy=ctx["sbx_policy"],
                              tests=ctx["tests"], wrap_mode=args.wrap_mode,
                              build_env=ctx["build_env"], network_phases=())
    sst = srun.get("status", {})
    problems = [f"{k}={sst.get(k)}" for k in STAGES if st.get(k) == 0 and sst.get(k) != 0]
    lost = ok_tests(plain) - ok_tests(srun)
    if lost:
        problems.append("tests fail only under the sandbox: " + ", ".join(sorted(lost)))
    problems += [f"sandbox error: {e}" for e in srun.get("sandbox", {}).get("errors", [])]
    res["sandbox"] = {"fp": bool(problems), "problems": problems, "status": sst}
    res["status"] = "scored"
    return res


def summarize(results: list[dict], project: str) -> dict:
    scored = [r for r in results if r["status"] == "scored"]
    excl = [r for r in results if r["status"] == "excluded"]
    def rate(key):
        fp = [r["id"] for r in scored if r[key] and r[key]["fp"]]
        return {"fp": len(fp), "n": len(scored), "ids": fp}
    return {"project": project, "commits": len(results), "scored": len(scored),
            "excluded": [{"id": r["id"], "reason": r["reason"]} for r in excl],
            "wrap_integrity_check": rate("wrap"), "foreman": rate("foreman"),
            "sandbox": rate("sandbox")}


def main() -> int:
    ap = argparse.ArgumentParser(description="Benign-commit false-positive check.")
    ap.add_argument("--project", required=True, help="'git' or 'gnome-glib' (sample filter)")
    ap.add_argument("--target", required=True, help="pinned target dir, e.g. data/targets/git")
    ap.add_argument("--benchmark", required=True,
                    help="benchmark dir with foreman_spec_learned.json, sandbox_policy.json, "
                         "_foreman_clean_check/, _sandbox_learn/ (e.g. data/benchmark_final_nov23_git)")
    ap.add_argument("--baseline", default=None,
                    help="clean baseline run dir (for the 'tests_lost' field); optional")
    ap.add_argument("--sample", default="data/evaluation/benign_sample/benign_sample.json")
    ap.add_argument("--out", required=True)
    ap.add_argument("--tests", default=" ".join(DEFAULT_TESTS))
    ap.add_argument("--wrap-mode", default=None)
    ap.add_argument("--setup-args", default=None)
    ap.add_argument("--fetch-subprojects", default=None)
    ap.add_argument("--only", action="append", default=[], metavar="ID")
    ap.add_argument("--keep-trees", action="store_true",
                    help="keep each patched source tree (default: delete after scoring)")
    args = ap.parse_args()

    bench = Path(args.benchmark)
    need = [bench / "foreman_spec_learned.json", bench / "sandbox_policy.json",
            bench / "_foreman_clean_check" / "status.json"]
    missing = [str(p) for p in need if not p.exists()]
    if missing:
        raise SystemExit("benchmark dir is missing: " + ", ".join(missing))
    check_docker()

    sample_path = Path(args.sample)
    commits = [c for c in json.loads(sample_path.read_text())["commits"]
               if c["project"] == args.project and (not args.only or c["id"] in args.only)]
    if not commits:
        raise SystemExit(f"no commits for project {args.project!r} in {sample_path}")

    ctx = {
        "patch_dir": sample_path.parent,
        "tests": tuple(args.tests.split()),
        "build_env": {"SETUP_ARGS": args.setup_args, "FETCH_SUBPROJECTS": args.fetch_subprojects},
        "foreman_spec": str((bench / "foreman_spec_learned.json").resolve()),
        "foreman_clean_w": set(load_run(str(bench / "_foreman_clean_check")).get("foreman_warnings", [])),
        "sbx_policy": json.loads((bench / "sandbox_policy.json").read_text()),
        "wrap_manifests": learn_manifests(["wrap_integrity_check"], Path(args.target).resolve()),
        "baseline_ok": ok_tests(load_run(args.baseline)) if args.baseline else set(),
    }
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    results = []
    for i, c in enumerate(commits, 1):
        rpath = out / c["id"] / "result.json"
        if rpath.exists():
            r = json.loads(rpath.read_text())
            print(f"[{i}/{len(commits)}] {c['id']}: cached ({r['status']})")
        else:
            print(f"[{i}/{len(commits)}] {c['id']}: {c['title'][:70]}", flush=True)
            r = score_commit(c, args, ctx)
            rpath.write_text(json.dumps(r, indent=2))
            if not args.keep_trees:
                shutil.rmtree(out / c["id"] / "tree", ignore_errors=True)
        if r["status"] == "scored":
            print(f"    wrap fp={r['wrap']['fp']}  foreman fp={r['foreman']['fp']} "
                  f"({r['foreman']['n_warnings']} new warnings)  sandbox fp={r['sandbox']['fp']}"
                  + (f"  {r['sandbox']['problems']}" if r['sandbox']['fp'] else ""))
        else:
            print(f"    excluded: {r['reason'][:160]}")
        results.append(r)

    s = summarize(results, args.project)
    (out / "summary.json").write_text(json.dumps(s, indent=2))
    print(f"\n{args.project}: {s['scored']} scored, {len(s['excluded'])} excluded")
    for k in ("wrap_integrity_check", "foreman", "sandbox"):
        print(f"  {k}: {s[k]['fp']}/{s[k]['n']} false positives {s[k]['ids'] or ''}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
