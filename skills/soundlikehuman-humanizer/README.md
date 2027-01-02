# soundlikehuman-humanizer

A Claude Code skill that makes English or Turkish text that reads as AI-written sound closer to human writing, without changing what it says, and reports what it cut.

```
/soundlikehuman-humanizer [text | file path]     rewrites and reports
/soundlikehuman-humanizer analyze [text]         leaves the text, lists the traces
```

| File | What it is |
|---|---|
| `SKILL.md` | The rules, in English |
| `TR.md` | The same rules in Turkish, plus the Turkish-only patterns |
| `scripts/check.py` | Compares the original with the rewrite. Python 3 is enough, no extra packages |

```
python3 scripts/check.py check original.md rewrite.md
```

Install, limits and credits: [main README](https://github.com/serhatkucukler/soundlikehuman-humanizer/blob/main/README.md).
