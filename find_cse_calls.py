#!/usr/bin/env python3
"""Find code that calls Google's Custom Search JSON API (discontinued 1 January 2027).

Usage:  python3 find_cse_calls.py [path ...]
Exit code 1 if any call is found (useful in CI), 0 otherwise. Read-only; sends nothing anywhere.
The scanner never prints values: it reports only file, line number and what kind of match it was, plus the
variable NAME for config variables. Key and cx values are never echoed, even if they sit on the matched line.
"""
import os, re, sys

PATTERNS = [
    (re.compile(r"googleapis\.com/customsearch/v1(/siterestrict)?"), "REST endpoint"),
    (re.compile(r"build\(\s*['\"]customsearch['\"]"), "google-api-python-client build('customsearch')"),
    (re.compile(r"\.cse\(\)\.(siterestrict\(\)\.)?list\("), "python cse().list()"),
    (re.compile(r"customsearch\(\s*\{?\s*version"), "node googleapis customsearch()"),
    (re.compile(r"google\.customsearch\("), "node googleapis customsearch()"),
    (re.compile(r"\b(GOOGLE_CSE_ID|GOOGLE_CSE_KEY|CUSTOM_SEARCH_CX|GOOGLE_CX|CSE_CX|PROGRAMMABLE_SEARCH_\w+)\b"), "config variable"),
    (re.compile(r"searchType\W{0,3}image"), "image search (no drop-in replacement)"),
]
SKIP_DIRS = {".git", "node_modules", "dist", "build", ".venv", "venv", "__pycache__", ".next", "vendor"}
EXTS = {".py", ".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".php", ".rb", ".go", ".java", ".kt", ".cs", ".rs",
        ".env", ".yml", ".yaml", ".json", ".toml", ".ini", ".cfg", ".html", ".vue", ".svelte", ".sh", ".tf"}

def scan(root):
    hits = []
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
        for f in files:
            p = os.path.join(d, f)
            if os.path.splitext(f)[1].lower() not in EXTS and not f.startswith(".env"):
                continue
            try:
                with open(p, encoding="utf-8", errors="ignore") as fh:
                    for n, line in enumerate(fh, 1):
                        for rx, what in PATTERNS:
                            if rx.search(line):
                                m = rx.search(line)
                                # Only the variable NAME is reported for config-variable matches; never the line, never a value.
                                detail = m.group(1) if what == "config variable" else ""
                                hits.append((p, n, what, detail))
            except OSError:
                pass
    return hits

if __name__ == "__main__":
    roots = sys.argv[1:] or ["."]
    found = [h for r in roots for h in scan(r)]
    for p, n, what, detail in found:
        print(f"{p}:{n}: [{what}]" + (f" {detail}" if detail else ""))
    print(f"\n{len(found)} place(s) found." if found else "No Custom Search JSON API usage found.")
    sys.exit(1 if found else 0)
