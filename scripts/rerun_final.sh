#!/usr/bin/env bash
set -u
cd "$(dirname "$0")/.." || exit 1
export PATH="$(zsh -lc 'print -n $PATH')":$PATH
PY=.venv/bin/python
GIT_T=data/targets/git
GLIB_T=$(ls -d data/targets/glib data/targets/*glib* 2>/dev/null | head -1)
GIT_BASE=data/evaluation/baseline_foreman_nov17
GLIB_BASE=data/evaluation/baseline_foreman_glib
FSPEC=data/defenses/foreman_git_files.json
STAMP=nov23
check() {
  local ok=1
  for p in "$GIT_T" "$GLIB_T" "$GIT_BASE/status.json" "$GLIB_BASE/status.json" "$FSPEC" data/operators; do
    [ -e "$p" ] && echo "ok   $p" || { echo "MISS $p"; ok=0; }
  done
  (command -v docker >/dev/null && docker info >/dev/null 2>&1) && echo "ok   docker daemon" || { echo "MISS docker daemon"; ok=0; }
  echo "GLIB target resolved to: ${GLIB_T:-<none>}"
  [ "$ok" = 1 ] && echo "VALIDATION OK" || { echo "VALIDATION FAILED"; return 1; }
}
run_git() {
  $PY scripts/run_pipeline.py --target "$GIT_T" --operators data/operators \
    --out data/benchmark_final_${STAMP}_git --reference-placement --harness --runs 3 \
    --baseline "$GIT_BASE" --wrap-mode forcefallback \
    --defense wrap_integrity_check --foreman "$FSPEC" --sandbox
}
run_glib() {
  $PY scripts/run_pipeline.py --target "$GLIB_T" --operators data/operators \
    --out data/benchmark_final_${STAMP}_glib --reference-placement --harness --runs 3 \
    --baseline "$GLIB_BASE" \
    --setup-args=--force-fallback-for=pcre2,zlib --fetch-subprojects "pcre2 zlib" \
    --tests "array-test hash strfuncs checksum" \
    --defense wrap_integrity_check --foreman "$FSPEC" --sandbox
}
case "${1:-check}" in
  check) check ;;
  run) check || exit 1
       echo "=== GIT start $(date) ==="; run_git 2>&1 | tee data/benchmark_final_${STAMP}_git.log
       echo "=== GLIB start $(date) ==="; run_glib 2>&1 | tee data/benchmark_final_${STAMP}_glib.log
       echo "=== ALL DONE $(date) ===" ;;
esac
