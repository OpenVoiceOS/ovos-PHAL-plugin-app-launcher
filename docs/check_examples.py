#!/usr/bin/env python3
"""Compare the tables, lists and examples of the pages with the source.

Standard library only. The package is never imported.
"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "ovos_phal_plugin_app_launcher" / "__init__.py"
PREFIX = "ovos.phal.app_launcher."

tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
nodes = list(ast.walk(tree))
pages = {p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8")
         for p in [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]}
failures = []


def check(label, documented, actual):
    if documented != actual:
        failures.append(f"{label}: pages {documented!r} != source {actual!r}")
    else:
        print(f"ok: {label}")


def calls(name):
    return [n for n in nodes if isinstance(n, ast.Call) and ast.unparse(n.func) == name]


def function(name):
    return next(n for n in nodes if isinstance(n, ast.FunctionDef) and n.name == name)


def rows(page, header):
    """Cells of the table that starts with `header`."""
    out, inside = [], False
    for line in pages[page].splitlines():
        if line.startswith(header):
            inside = True
        elif inside and not line.startswith("|"):
            break
        elif inside and not line.startswith("|---"):
            out.append([c.strip() for c in line.strip("|").split("|")])
    return out


def blocks(lang):
    for page, text in pages.items():
        for body in re.findall(rf"^```{lang}\n(.*?)^```", text, re.S | re.M):
            yield page, body


# configuration keys and defaults
parents = {child: node for node in nodes for child in ast.iter_child_nodes(node)}
defaults = {}
for call in calls("self._cfg") + calls("self.config.get"):
    if not isinstance(call.args[0], ast.Constant):
        continue
    key = call.args[0].value
    parent = parents[call]
    if isinstance(parent, ast.BoolOp) and isinstance(parent.op, ast.Or):
        value = ast.literal_eval(parent.values[1])
    else:
        value = ast.literal_eval(call.args[1]) if len(call.args) > 1 else None
    if key in defaults and defaults[key] != value:
        failures.append(f"source gives two defaults for {key}")
    defaults[key] = value
table = {r[0].strip("`"): json.loads(r[2].strip("`")) for r in rows("README.md", "| Key |")}
check(f"README key table ({len(defaults)} keys)", table, defaults)

# entry point name and the JSON blocks
project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
(entry,) = project["entry-points"]["opm.phal"]
for page, body in blocks("json"):
    phal = json.loads(body)["PHAL"]
    check(f"{page} JSON plugin name", list(phal), [entry])
    used = phal.get(entry, {})
    check(f"{page} JSON key names", sorted(set(used) - set(defaults)), [])
    if page == "README.md":
        check("README JSON defaults", used, defaults)

# bus topics
topics = {c.args[0].value for c in calls("self.bus.on")}
table = {r[0].strip("`") for r in rows("docs/bus-messages.md", "| Request |")}
check(f"request table ({len(topics)} topics)", table, topics)
for page, text in pages.items():
    named = set(re.findall(re.escape(PREFIX) + r"[a-z_]+", text))
    check(f"{page} topic names", sorted(named - topics), [])

# Python examples parse
for page, body in blocks("python"):
    ast.parse(body)
    print(f"ok: {page} Python example parses")

# fixed error texts
placeholder = {"name": "<name>", "returncode": "<code>"}
errors = set()
for node in nodes:
    if not isinstance(node, ast.Dict):
        continue
    for key, value in zip(node.keys, node.values):
        if not (isinstance(key, ast.Constant) and key.value == "error"):
            continue
        if isinstance(value, ast.Constant):
            errors.add(value.value)
        elif isinstance(value, ast.JoinedStr):
            errors.add("".join(
                part.value if isinstance(part, ast.Constant) else placeholder[ast.unparse(part.value)]
                for part in value.values))
table = {r[0].strip("`") for r in rows("docs/bus-messages.md", "| `error` |")}
check(f"error table ({len(errors)} texts)", table, errors)

# scan folders
search = next(n.value for n in ast.walk(function("_iter_desktop_apps"))
              if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) == "search_dirs")
folders = [e.value if isinstance(e, ast.Constant) else e.args[0].value for e in search.elts]
documented = re.findall(r"^- `([^`]*/applications/)`$", pages["docs/applications.md"], re.M)
check(f"scan folders ({len(folders)})", documented, folders)

# numbers in the text
length = next(n for n in ast.walk(function("_build_applist"))
              if isinstance(n, ast.Compare) and "len(name)" in ast.unparse(n))
low, high = length.left.value, length.comparators[-1].value
score = next(n for n in ast.walk(function("_match_process"))
             if isinstance(n, ast.Compare) and "fuzzy_match" in ast.unparse(n))
delay = calls("sleep")[0].args[0].value
waits = {k.value.value for c in calls("subprocess.run") for k in c.keywords if k.arg == "timeout"}
for page, phrase in [
    ("docs/applications.md", f"{low} to {high} characters"),
    ("docs/applications.md", f"a score above {score.comparators[0].value} "),
    ("docs/applications.md", f"looks again {delay} seconds later"),
    *[("docs/bus-messages.md", f"`wmctrl` stops after {w} seconds") for w in waits],
]:
    check(f"{page} says '{phrase.strip()}'", phrase in pages[page], True)

for failure in failures:
    print(f"FAIL: {failure}")
print(f"pages read: {len(pages)}, failures: {len(failures)}")
sys.exit(1 if failures else 0)
