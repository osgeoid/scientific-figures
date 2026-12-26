"""Check saved figures against their journal's specification and their reasons files.

  python figures/check_figure.py <figure-id> [<figure-id> ...]
  python figures/check_figure.py --all           every figure that has a reasons file

A figure is saved with figkit.save_figure(fig, "<figure-id>"), which writes figures/out/<id>.pdf, .png and
.audit.json; its reasons are in figures/rationale/<id>.yml. Exits with status 1 if any test fails.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import figkit as fk  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ids", nargs="*")
    ap.add_argument("--all", action="store_true")
    args = ap.parse_args()
    ids = args.ids or []
    if args.all:
        ids = sorted(p.stem for p in fk.reasons.RATIONALE.glob("*.yml"))
    if not ids:
        ap.error("give a figure id or --all")
    failed = 0
    for fig_id in ids:
        results = fk.check.run(fig_id)
        print(f"== {fig_id}")
        print(fk.check.report(results))
        failed += any(not r.passed for r in results)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
