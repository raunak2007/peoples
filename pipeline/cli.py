"""`dots` command-line entry point (brief section 7, "Tools").

    dots validate                 # stage 1: taxonomy + every crosswalk
    dots palette [--write]        # colour report
    dots build --country CAN      # stages 2-7 for one country (not yet implemented)
"""
from __future__ import annotations

import argparse
import sys

from . import palette, taxonomy

STAGES = ["adapter", "harmonise", "rescale", "model", "sample", "write"]


def cmd_validate(_args) -> int:
    errors = taxonomy.validate_all()
    raw, tax = taxonomy.load_groups()
    by_level = {lvl: sum(1 for n in tax.nodes.values() if n.level == lvl) for lvl in (1, 2, 3, 4)}
    print("taxonomy: " + ", ".join(f"L{k}={v}" for k, v in by_level.items()))
    for e in errors:
        print("ERROR", e)
    print("OK" if not errors else f"{len(errors)} errors")
    return 1 if errors else 0


def cmd_palette(args) -> int:
    cfg = palette.load()
    if args.write:
        palette.write_hex(cfg)
    lines, fails = palette.report(cfg)
    print("\n".join(lines))
    for f in fails:
        print("FAIL", f)
    return 1 if fails else 0


def cmd_build(args) -> int:
    print(f"build {args.country}: stages {STAGES} are not implemented yet (milestone 1).", file=sys.stderr)
    return 2


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="dots")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate").set_defaults(func=cmd_validate)
    p = sub.add_parser("palette")
    p.add_argument("--write", action="store_true")
    p.set_defaults(func=cmd_palette)
    b = sub.add_parser("build")
    b.add_argument("--country", required=True, help="ISO 3166-1 alpha-3 code")
    b.add_argument("--from-stage", choices=STAGES)
    b.set_defaults(func=cmd_build)
    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
