"""Build PROJECT_MAP.md: what lives where and how the files connect.

Offline, standard library only, read-only (it never edits your code).

Run from the project's main folder:
    python make_map.py
Then open PROJECT_MAP.md in VS Code.
"""

import ast
import os
from collections import defaultdict
from pathlib import Path

ROOT = Path(".").resolve()
OUTPUT = ROOT / "PROJECT_MAP.md"

# Folders to leave out. Edit this list to suit your project.
SKIP_DIRS = {
    ".venv", "venv", "env", "__pycache__", ".git", ".pytest_cache",
    ".agents", ".bob", ".kilo2", "analysis_output", "logs", "custom_logs",
    "save_data", "scratch", "assets", "build", "dist", "node_modules",
}


def find_python_files():
    files = []
    for folder, dirs, names in os.walk(ROOT):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(names):
            if name.endswith(".py"):
                files.append(Path(folder) / name)
    return files


def module_name(path):
    parts = list(path.relative_to(ROOT).with_suffix("").parts)
    if parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)


def analyse(path):
    """Return what a file defines and which imports it contains."""
    try:
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source, filename=str(path))
    except (SyntaxError, UnicodeDecodeError, OSError) as exc:
        return {"error": str(exc)}

    info = {
        "doc": (ast.get_docstring(tree) or "").strip().split("\n")[0],
        "classes": {},
        "functions": [],
        "imports": [],
        "is_entry": 'if __name__ == "__main__"' in source
        or "if __name__ == '__main__'" in source,
        "lines": source.count("\n") + 1,
    }
    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            info["classes"][node.name] = [
                n.name for n in node.body
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
            ]
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            info["functions"].append(node.name)
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                info["imports"].append((0, alias.name, []))
        elif isinstance(node, ast.ImportFrom):
            info["imports"].append(
                (node.level, node.module or "", [a.name for a in node.names])
            )
    return info


def longest_known_prefix(name, known):
    parts = name.split(".")
    for i in range(len(parts), 0, -1):
        candidate = ".".join(parts[:i])
        if candidate in known:
            return candidate
    return None


def resolve_import(known, current, is_package, level, module, names):
    """Return the project modules that one import statement points at."""
    if level:
        base = current.split(".") if current else []
        if not is_package:
            base = base[:-1]
        if level > 1:
            base = base[: len(base) - (level - 1)]
        target = ".".join(base + (module.split(".") if module else []))
    else:
        target = module

    hits = set()
    if not names:
        found = longest_known_prefix(target, known)
        if found:
            hits.add(found)
        return hits

    for name in names:
        submodule = f"{target}.{name}" if target else name
        if submodule in known:
            hits.add(submodule)
        else:
            found = longest_known_prefix(target, known) if target else None
            if found:
                hits.add(found)
    return hits


def main():
    files = find_python_files()
    by_module = {module_name(f): f for f in files}
    known = set(by_module)
    info = {m: analyse(p) for m, p in by_module.items()}

    def is_empty_package(name):
        data = info[name]
        return (
            by_module[name].name == "__init__.py"
            and "error" not in data
            and not data["classes"]
            and not data["functions"]
            and not data["imports"]
        )

    uses = defaultdict(set)
    used_by = defaultdict(set)
    for mod, data in info.items():
        if "error" in data:
            continue
        is_package = by_module[mod].name == "__init__.py"
        for level, module, names in data["imports"]:
            for hit in resolve_import(known, mod, is_package, level, module, names):
                if hit != mod and not is_empty_package(hit):
                    uses[mod].add(hit)
                    used_by[hit].add(mod)

    out = ["# Project Map", "",
           "Made by `make_map.py`. Re-run it after big changes.", ""]

    entries = [m for m, d in info.items() if d.get("is_entry")]
    out += ["## Start here (files you can run)", ""]
    out += [f"- `{by_module[m].relative_to(ROOT).as_posix()}`" for m in entries] or ["- none found"]

    hubs = sorted(used_by, key=lambda m: len(used_by[m]), reverse=True)[:10]
    out += ["", "## Most-connected files (a change here affects the most code)", ""]
    for m in hubs:
        out.append(f"- `{by_module[m].relative_to(ROOT).as_posix()}`: used by {len(used_by[m])} file(s)")

    out += ["", "## What lives where", ""]
    folders = defaultdict(list)
    for m, p in by_module.items():
        folders[p.parent.relative_to(ROOT).as_posix()].append(m)
    for folder in sorted(folders):
        out.append(f"### `{folder if folder != '.' else '(main folder)'}`")
        for m in sorted(folders[folder]):
            doc = info[m].get("doc", "")
            name = by_module[m].name
            out.append(f"- `{name}`" + (f": {doc}" if doc else ""))
        out.append("")

    out += ["## File details", ""]
    for m in sorted(info, key=lambda x: by_module[x].as_posix()):
        data = info[m]
        rel = by_module[m].relative_to(ROOT).as_posix()
        out.append(f"### `{rel}`")
        if "error" in data:
            out += [f"- could not read: {data['error']}", ""]
            continue
        out.append(f"- Size: {data['lines']} lines")
        if data["doc"]:
            out.append(f"- About: {data['doc']}")
        for cls, methods in data["classes"].items():
            shown = ", ".join(methods[:12]) + (" ..." if len(methods) > 12 else "")
            out.append(f"- Class `{cls}`" + (f": {shown}" if methods else ""))
        if data["functions"]:
            out.append("- Functions: " + ", ".join(data["functions"][:20]))
        if uses[m]:
            out.append("- Uses: " + ", ".join(f"`{by_module[u].relative_to(ROOT).as_posix()}`" for u in sorted(uses[m])))
        if used_by[m]:
            out.append("- Used by: " + ", ".join(f"`{by_module[u].relative_to(ROOT).as_posix()}`" for u in sorted(used_by[m])))
        out.append("")

    OUTPUT.write_text("\n".join(out), encoding="utf-8")
    print(f"Wrote {OUTPUT.name}: {len(files)} Python files mapped.")


if __name__ == "__main__":
    main()
