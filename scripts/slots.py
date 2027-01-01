#!/usr/bin/env python3
"""Check, tidy and fill a library of reusable prompts kept in one Markdown file.

Created by vanimartech. MIT License.
"""
import argparse
import csv
import json
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

SLOT = re.compile(r"\{\{\s*([^{}|]+?)\s*(?:\|([^{}]*))?\}\}")
FENCE = re.compile(r"^\s*(```|~~~)")
# Other ways people mark a blank. Headings such as 【Style】 on their own line are left alone.
STYLES = {
    "corner brackets": re.compile(r"【([^【】\n]{1,40})】"),
    "square brackets": re.compile(r"(?<!!)\[([A-Z][A-Z0-9_ ]{1,40})\](?!\()"),
    "angle brackets": re.compile(r"<([a-z][a-z0-9]*(?:[_ -][a-z0-9]+)+)>"),
}
BLANK = re.compile(r"[_＿]{3,}")
GLUED = re.compile(r"(?<![A-Za-z/@#._-])[a-z]{19,}(?![A-Za-z/._-])")


def read_library(text):
    """Each level-two heading starts one prompt. Returns a list of {title, line, body}."""
    prompts, fenced = [], False
    for number, line in enumerate(text.splitlines(), 1):
        if FENCE.match(line):
            fenced = not fenced
        if line.startswith("## ") and not fenced:
            prompts.append({"title": line[3:].strip(), "line": number, "body": []})
        elif prompts:
            prompts[-1]["body"].append(line)
    for prompt in prompts:
        prompt["body"] = "\n".join(prompt["body"]).strip()
    return prompts


def slots(body):
    """Slot names in reading order, each with its default or None."""
    found = {}
    for match in SLOT.finditer(body):
        name, default = match.group(1), match.group(2)
        if found.get(name) is None:
            found[name] = default
    return found


def is_heading(match, text):
    start, end = text.rfind("\n", 0, match.start()) + 1, text.find("\n", match.end())
    line = text[start:end if end >= 0 else len(text)]
    return line.strip(" #*-\t:：") == match.group(0)


def convert(text):
    """Rewrite the other slot styles as {{name}}. Returns the new text and the number of changes."""
    changes = 0

    def swap(match):
        nonlocal changes
        if is_heading(match, match.string):
            return match.group(0)
        changes += 1
        return "{{" + match.group(1).strip() + "}}"

    for pattern in STYLES.values():
        text = pattern.sub(swap, text)
    return text, changes


def check(prompts, similar=0.9):
    found, titles = [], {}

    def add(level, prompt, message):
        found.append({"level": level, "line": prompt["line"], "title": prompt["title"], "message": message})

    for prompt in prompts:
        body, key = prompt["body"], prompt["title"].casefold()
        if key in titles:
            add("FIX", prompt, f"same title as line {titles[key]}")
        titles.setdefault(key, prompt["line"])
        if not body:
            add("FIX", prompt, "the prompt is empty")
            continue
        for style, pattern in STYLES.items():
            names = [m.group(0) for m in pattern.finditer(body) if not is_heading(m, body)]
            if names:
                add("FIX", prompt, f"slot written in {style}: {', '.join(dict.fromkeys(names))}")
        if BLANK.search(body):
            add("FIX", prompt, "blank line used as a slot, give it a name such as {{city}}")
        if body.count("{{") != body.count("}}") or body.count("{{") != len(SLOT.findall(body)):
            add("FIX", prompt, "a {{slot}} is broken or not closed")
        defaults = {}
        for match in SLOT.finditer(body):
            if match.group(2) is not None:
                defaults.setdefault(match.group(1), set()).add(match.group(2))
        for name, values in defaults.items():
            if len(values) > 1:
                add("FIX", prompt, f"slot {name} has {len(values)} different defaults")
        glued = list(dict.fromkeys(GLUED.findall(body)))
        if glued:
            add("REVIEW", prompt, f"spaces may be missing: {', '.join(glued[:3])}")
    for i, a in enumerate(prompts):
        for b in prompts[i + 1:]:
            if a["body"] and b["body"]:
                match = SequenceMatcher(None, a["body"], b["body"], autojunk=False)
                if match.real_quick_ratio() >= similar and match.quick_ratio() >= similar and match.ratio() >= similar:
                    add("REVIEW", b, f"almost the same as \"{a['title']}\" on line {a['line']}")
    return found


def fill(body, values):
    missing = [n for n, default in slots(body).items() if not str(values.get(n) or "").strip() and default is None]
    if missing:
        raise ValueError("missing values: " + ", ".join(missing))
    defaults = slots(body)
    return SLOT.sub(lambda m: str(values.get(m.group(1)) or "").strip() or defaults[m.group(1)], body)


def pick(prompts, title):
    exact = [p for p in prompts if p["title"].casefold() == title.casefold()]
    near = exact or [p for p in prompts if title.casefold() in p["title"].casefold()]
    if len(near) != 1:
        names = ", ".join(p["title"] for p in near or prompts)
        raise ValueError(f"{'several prompts match' if near else 'no prompt matches'} \"{title}\": {names}")
    return near[0]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    for name, text in (("list", "show every prompt and its slots"), ("check", "find problems"),
                       ("convert", "print the library with one slot style"), ("fill", "print a finished prompt")):
        sub = commands.add_parser(name, help=text)
        sub.add_argument("library")
        if name == "check":
            sub.add_argument("--json", action="store_true")
        if name == "fill":
            sub.add_argument("title")
            sub.add_argument("--set", action="append", default=[], metavar="NAME=VALUE")
            sub.add_argument("--csv", help="one finished prompt per row, columns named after the slots")
    args = parser.parse_args(argv)
    try:
        text = Path(args.library).read_text(encoding="utf-8-sig")
        prompts = read_library(text)
        if not prompts:
            raise ValueError("no prompts found, start each one with a ## heading")
        if args.command == "convert":
            new, changes = convert(text)
            print(new, end="" if new.endswith("\n") else "\n")
            print(f"{changes} slot(s) rewritten", file=sys.stderr)
        elif args.command == "list":
            for prompt in prompts:
                names = [n if d is None else f"{n} (default {d})" for n, d in slots(prompt["body"]).items()]
                print(f"{prompt['title']}: {', '.join(names) or 'no slots'}")
        elif args.command == "check":
            found = check(prompts)
            if args.json:
                print(json.dumps(found, indent=2, ensure_ascii=False))
            else:
                for f in found:
                    print(f"{f['level']:<7}line {f['line']}, {f['title']}: {f['message']}")
                print(f"{len(prompts)} prompts, {len(found)} finding(s)")
            return 1 if any(f["level"] == "FIX" for f in found) else 0
        else:
            prompt = pick(prompts, args.title)
            if any("=" not in item for item in args.set):
                raise ValueError("write --set as NAME=VALUE")
            fixed = {k.strip(): v for k, v in (item.split("=", 1) for item in args.set)}
            unknown = [n for n in fixed if n not in slots(prompt["body"])]
            if unknown:
                raise ValueError("this prompt has no slot named " + ", ".join(unknown))
            rows = [{}]
            if args.csv:
                with open(args.csv, encoding="utf-8-sig", newline="") as handle:
                    rows = list(csv.DictReader(handle))
            print("\n\n---\n\n".join(fill(prompt["body"], {**row, **fixed}) for row in rows))
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
