# Prompt Slot Kit

Turn a messy pile of prompts into a library you can check, search and fill.

Created and maintained by [vanimartech](https://github.com/vanimartech). [繁體中文](README.zh-TW.md)

## The problem

The prompt collection started with five entries. Now there are eighty. Blanks are marked four different ways, two prompts are nearly the same, and somebody sent one with "[CITY]" still in it.

## What it does

- Keeps the whole library in one Markdown file you can read and edit
- Finds blanks written as 【name】, [NAME], <first-name> or ______
- Rewrites named ones as `{{name}}` and leaves section headings alone
- Supports defaults: `{{season|early spring}}`
- Finds repeated titles, near copies, broken slots and words that lost their spaces
- Fills one prompt, or one per row of a CSV, and refuses to print when a value is missing

## Quick start

```bash
python scripts/slots.py check examples/messy.md
python scripts/slots.py fill examples/library.md "window seat" --csv examples/cities.csv
```

Python 3.9 or later. Nothing to install. Prompts never leave your machine.

## Use it as an agent skill

Copy this folder into the skills directory of any agent that reads `SKILL.md` files, then ask: "Clean up my prompt library and tell me which entries are duplicates."

## Tests

```bash
python -m unittest discover tests
```

## Limits

It checks structure, not quality. It cannot tell whether a prompt gives good results. Near copies are found by spelling, so two prompts with the same idea in other words are missed.

## Originality

The code, text and sample prompts were written for this project. No third-party code or prompt collection is bundled.

## License

MIT. See [LICENSE](LICENSE).
