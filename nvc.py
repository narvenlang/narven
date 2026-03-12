import argparse
import os
import sys
import traceback
from nv import nv

def print_narven_error(e, filepath=None):
    line_preview = getattr(e, "line_preview", "") or ""
    line_num = getattr(e, "line_num", "?")
    col_num = getattr(e, "col_num", "?")
    arrow = " " * (col_num - 1) + "^" if isinstance(col_num, int) else "^"
    file_path = filepath if filepath else "<unknown>"
    module_path = getattr(e, "module", "<main>")

    print(f"\033[91merror:({e.type})\033[0m")
    print(f"    \033[90m{line_preview}\033[0m")
    print(f"    {arrow}")
    print(f"     (Line {line_num}, Col {col_num})")
    print(f"      File: {file_path}")
    print(f"      Module: {module_path}")
    print(f"\033[93mreason: {getattr(e, 'reason', 'Unknown error')}\033[0m")

def main():
    parser = argparse.ArgumentParser(description="Narven Compiler")
    parser.add_argument("file", help="Narven file to compile (.nv)")
    parser.add_argument("--settings", default="", help="Special settings, e.g., allownoclasses")
    # Accept all remaining arguments and pass to the Narven script
    parser.add_argument("args", nargs=argparse.REMAINDER, help="Arguments for the Narven script")
    args = parser.parse_args()

    filepath = args.file
    allow_no_classes = "allownoclasses" in args.settings.lower()

    # Inject script arguments into sys.argv for Narven script
    sys.argv = [filepath] + args.args

    if not os.path.isfile(filepath):
        print(f"\033[91merror:\033[0m File '{filepath}' not found")
        sys.exit(1)

    try:
        with open(filepath, "r", encoding="utf-8") as f:
            code = f.read()
        nv.run(code, allow_no_classes=allow_no_classes, filename=filepath)
    except nv.NarvenError as e:
        print_narven_error(e, filepath)
        sys.exit(1)
    except Exception:
        tb = traceback.format_exc()
        print(f"\033[91merror:(Unexpected)\033[0m")
        print(f"\033[90m{tb}\033[0m")
        print(f"\033[93mreason: An unexpected error occurred\033[0m")
        sys.exit(1)

if __name__ == "__main__":
    main()