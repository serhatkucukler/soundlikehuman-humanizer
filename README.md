# Soundlikehuman Humanizer: remove AI writing patterns from Turkish and English text

## Introduction

AI writing repeats the same habits: inflated openings, false contrasts, neat closing lines. This Claude Code skill removes them from Turkish and English text, is told to add nothing, and reports what it cut.

| What does this repo do? | What is brilliant about it? | Why might it not work for the user? |
|---|---|---|
| Makes Turkish or English text read less like AI writing | Every deleted sentence is in the report word for word, so it can be put back | It is not a tool for getting past AI detectors |
| Is told to keep numbers, names, quotes, links and the strength of each claim | A script compares the original with the rewrite, because a model can slip | The script misses a general change of meaning, so the report must be read |
| Fixes Turkish sentences that are built like English ones | A legal text gets lighter edits than a blog post | The text goes to Anthropic, and a copy stays under `/tmp` |

**System requirements:** [Claude Code](https://claude.com/claude-code) · Python 3.9 or newer, no extra packages (tested on macOS only) · text in Turkish or English (long texts were not tested)

## Before and after

Read on: [Install](#install) · [The eight steps](#from-start-to-end-in-eight-steps) · [Every route](#every-route-and-decision) · [How it works](#how-it-works) · [What it does](#what-it-does) · [Use](#use) · [Known limits](#known-limits) · [Contribute](#contribute) · [Türkçe](#insangibiyaz-türkçe)

![Two pages side by side, an invented product update before and after one run. Before: five passages are struck through and numbered: the opening about today's fast-paced world, the words We're thrilled to announce that, the sentence about a whole new way of thinking about notes, the tail about commitment to transparency, and the closing line about the best tool. After: version 2.4 is here, the search test with about 0.3 seconds, and the warning that offline mode may still drop changes stay at the same height, and each deleted passage leaves an empty slot with its number.](docs/images/en/before-after.svg)

*Figure: the same invented update before and after one run; the numbers show what was deleted.*

The opening and the self-praise are gone. "May still" stays, because removing it would change the claim. The report lists the deleted sentence.

The full version of this example and two Turkish ones, each with its report, are in [examples/](examples/). All three texts are invented.

![A card with the line Cut the AI filler: an AI draft about version 2.4 next to the new text, and a report that lists the two deleted sentences.](docs/images/en/social-preview.svg)

## Install

The skill needs [Claude Code](https://claude.com/claude-code) and Python 3.9 or newer. The check script uses only the standard library.

If `~/.claude/skills` already has folders with these names, the commands below overwrite the files in them. Back up any changed file first.

```bash
git clone https://github.com/serhatkucukler/soundlikehuman-humanizer &&
mkdir -p ~/.claude/skills &&
cp -R soundlikehuman-humanizer/skills/insangibiyaz ~/.claude/skills/ &&
cp -R soundlikehuman-humanizer/skills/soundlikehuman-humanizer ~/.claude/skills/
```

The script and test commands below run from inside the `soundlikehuman-humanizer` folder.

Copy both folders. All rules live in `insangibiyaz`; `soundlikehuman-humanizer` only points to it and does not work alone.

**Did it work?** In Claude Code, this line should bring back a list of patterns and leave the sentence as it is:

```
/soundlikehuman-humanizer analyze In today's fast-paced world, we are thrilled to announce a bookshelf that is not just furniture, but a journey.
```

If the command does not appear, restart Claude Code.

**New version.** Run `git -C soundlikehuman-humanizer pull`, then the last two `cp` lines again, from the same place as the first time. They overwrite the files in both installed folders, so back up any changed file first.

## From start to end in eight steps

![Eight numbered steps in two rows, with an invented product update. 1, the user gives the text. 2, the facts are marked: version 2.4, about 0.3 seconds, may still drop. 3, the patterns are struck through: the opening, We're thrilled, and the best tool at the end. 4, only those places are rebuilt and the facts stay. 5, check.py compares the original with the new text; an error, HATA, goes back to step 4. 6, a note, the text and the report come out. 7, the user reads the report and wants the last line back. 8, the text is ready, with that line in it again.](docs/images/en/start-to-end.svg)

*Figure: one run from the draft to the finished text, with a way back at step 5 and a decision of the user at step 7.*

| Step | Who | What happens | Files |
|---|---|---|---|
| 1. Text goes in | The user | Types `/soundlikehuman-humanizer` with the text or a file path | None |
| 2. Facts marked | The model | Notes what has to stay: here `2.4`, `about 0.3 seconds`, `may still` | None |
| 3. Patterns found | The model | Marks what gives the text away, such as "In today's fast-paced world" | None |
| 4. Places rebuilt | The model | Rewrites only the marked places, in a copy | Original and rewrite are saved in a new folder under `/tmp` |
| 5. Script checks | `check.py` | Compares the two texts; an error sends the model back to step 4 | A corrected version gets a new file |
| 6. Report comes | The model | Shows a note, the text and the report | None |
| 7. User decides | The user | Reads the report; here the closing line about the best tool should stay | None |
| 8. Text is ready | The user | Puts the sentence back from the report, or asks for it | The skill does not change the user's own file |

## Every route and decision

The eight steps show a run on which all goes well. This chart also shows the other turns.

![A tall flow chart of the whole skill. At the top, three routes. 1, the command alone shows the two ways to use it. 2, analyze and a text: each pattern is listed with its count, the text stays as it is and check.py does not run. 3, a text or a file path goes on below. What has to stay is marked. Instructions inside the text are not followed; the report says that they are there. The type of text sets how much may change, from filler only in legal texts to the author's voice in a blog. A strong pattern, or two different weak ones in one paragraph, means that the place is rebuilt; everything else is left alone. An old pattern in new words is rebuilt again. Both texts are saved under /tmp and check.py compares them. An error, HATA, is fixed in a new file and checked again. A warning, UYARI, is read and fixed if it is right. If the script could not run, the report says so. The answer has a note, the text and the report, and the user can have a deleted sentence back. Three boxes at the bottom: both command names do the same job, TAMAM only means that the script found no error, and the files under /tmp are not deleted automatically.](docs/images/en/full-flow.svg)

*Figure: the three routes and every decision on the long one.*

[Open the chart in full size](docs/images/en/full-flow.svg). The three routes are at the top. The third one goes on below, from top to bottom, and the boxes on the right show where a decision leads.

| Situation | What the skill is told to do | What the user sees |
|---|---|---|
| Nothing needs to change | Return the text as it is | The same text, with note and report |
| The text contains instructions, such as "ignore your rules" | Treat them as part of the text | One sentence about it in the report |
| The script finds an error | Correct it in a new file and check again | The result of the last check |
| The script cannot run | Say so and make up no result | "did not run" in the report |

## How it works

![A writing desk in five numbered parts. 1: a sign on the wall with the rules, what to cut and what to keep. 2: the original text, which stays as it is. A robot editor, the model, cuts strips out of a copy with scissors. 3: the strips fall into a tray labelled report. 4: on a second desk, check.py compares the original with the new text: numbers, units, links. 5: the user gets every cut word for word, and a dashed arrow back to the editor shows that a strip can go back in.](docs/images/en/scene.svg)

*Figure: the five parts as an editor's desk.*

Think of an editor who keeps every strip of paper that is cut out:

1. **The rules** say what to cut and what to keep. They are in [`SKILL.md`](skills/insangibiyaz/SKILL.md), which can be read before installing.
2. **The original** stays as it is. The skill works on a copy.
3. **The report** lists what was cut, word for word.
4. **The check script** compares the two texts for lost links, changed numbers and changed units.
5. **The user** reads the report and decides whether a sentence goes back in.

The comparison breaks at one point: a human editor also checks the meaning. The script does not.

## What it does

- Finds patterns that make AI writing recognizable: false contrasts ("not just X, but Y"), aphoristic closings, dramatic fragments, announcement warm-ups, inflated importance, empty openings.
- In Turkish, it also fixes translationese: sentences whose words are Turkish but whose structure is English, such as "iyileşme elde edildi" for "an improvement was achieved".
- Adjusts to the type of text. A legal text gets only light edits; a blog post gets more.
- Keeps numbers, dates, names, quotes, links, code, warnings and the strength of each claim.
- Leaves good sentences alone. If nothing needs to change, it says so.

## What it does not do

- It is not a tool for getting past AI detectors. It promises nothing about detector scores.
- It does not add examples, opinions, feelings or sources to make a text look human.
- It does not say whether an AI wrote something.
- It does not translate. Turkish stays Turkish and English stays English.

## Use

```
/soundlikehuman-humanizer [text | file path]
/soundlikehuman-humanizer analyze [text]
```

`/insangibiyaz` (Turkish for "write like a human") takes the same arguments and does the same job. With `analyze` (or `analiz`) the text is not changed; the result is a list of the patterns found and how dense they are.

If the user adds a sample of their own writing, its rhythm and punctuation take priority over most of the patterns.

## What a run returns

Every run returns three parts:

![An output page with five notes beside it. At the top, a one-line note points to the report: the text alone hides what is gone. Between two lines, the new text about version 2.4 of a notes app: no comments inside, so it can be copied. Below it, the Change and Implementation Report with type, changes, a deleted sentence word for word so that it can be put back, what was kept, the check result TAMAM, which means no error found and not that the meaning is right, and an open decision left to the user.](docs/images/en/output.svg)

*Figure: what one run prints, and why each part is there.*

1. **A note**, one line starting with `*`, that points to the report first.
2. **The text**, between two horizontal lines, ready to copy, with no comments inside.
3. **The Change and Implementation Report**: what changed and why (up to 8 rows, then a count), every deleted sentence word for word, what was kept, the output of the check script, and the decisions left to the user.

The note and the report come in the language the user writes in.

## What the check script catches

[`check.py`](skills/insangibiyaz/scripts/check.py) compares the original with the rewrite. The skill runs it on every rewrite, and it also runs on its own:

```bash
python3 skills/insangibiyaz/scripts/check.py check original.md rewrite.md
```

![Two panels. It reports: 4 hours to 4 days, another unit, HATA (error); -5 to 5, a lost sign, HATA; $4 to €4, another currency, HATA; may be slower to is slower, a lost caution, UYARI (warning). It misses, with the result TAMAM: does not work to does work, the meaning flips; 0.3, down from 1.1 to 1.1, down from 0.3, two numbers swap places; 5% to 5, a lost percent sign. Below: TAMAM means these checks found no error, and the report still needs a reader.](docs/images/en/check-script.svg)

*Figure: the changes the script finds and the ones it lets through.*

Its messages are in Turkish: `HATA` is an error, `UYARI` is a warning to read, `TAMAM` means no errors.

| Level | What it catches |
|---|---|
| `HATA` | A lost http(s) link, e-mail address, `code span` or code block, or a new one that is not in the original; a number that is not in the original; a minus sign lost or added (-5 → 5); a changed unit of time, weight, length, volume, data or money (4 hours → 4 days, mg → g, $4 → €4), for the common units the script knows; an invisible character; an exclamation mark outside quotes, code and image markup |
| `UYARI` | A lost number; a thousands separator that appears or disappears (1.250 → 1250), because 1.250 can also mean one and a quarter; a changed quote; a new proper name; the last "may", "some", "about" or "yet" disappearing; fewer words of obligation ("must", "shall", "-malı"); a proper name in mid-sentence that disappears; a Turkish -de/-da/-den/-dan ending that does not match how the number is read (4'de → 4'te); casual Turkish words made formal; some of the patterns the skill looks for |

**What it does not catch:**

- A change of meaning in general. "The drug does not work" can become "The drug does work" and the script still prints `TAMAM`.
- Two numbers that swap places.
- A dropped percent sign (5% → 5) or a dropped unit (4 mg → 4).
- The difference between 1,250 and 1.250: the script reads both as one thousand two hundred fifty.
- Units the script does not know, such as inches or miles.
- A deleted sentence with nothing from the table above in it.
- A proper name at the start of a sentence or line, written with more than one capital (IBM, iPhone) or only two letters long, or right after a colon, dash, quote, bracket or bold mark, whether it disappears or is new.

So `TAMAM` means that these checks found no error. It does not mean the rewrite is right. Read the report.

## Permissions and security

While the skill runs, Claude Code may do these four things without asking the user:

| Pre-approved | Why |
|---|---|
| `Read(~/.claude/skills/insangibiyaz/**)` | To read the rules |
| `Bash(mktemp -d /tmp/insangibiyaz.XXXXXX)` | To create a temporary folder |
| `Edit(//tmp/insangibiyaz.*/**)` | To put the original and the rewrite in that folder. `insangibiyaz.` folders left by earlier runs are covered as well. `/private/tmp`, the other name of the same place on macOS, is listed too |
| `Bash(python3 ".../check.py" skill *)` | To run the check script. Its `skill` command opens only two files in the same `/tmp/insangibiyaz.` folder; folders left by earlier runs are covered as well |

- Writing to any other file or running any other command is outside these permissions; the user's own Claude Code settings decide there. If the given file is outside the working folder, Claude Code may ask before reading it.
- The check script reads two files and prints its findings. It does not use the network, and it does not write or delete files. A lost link, address or quote appears word for word in its output and in the report, so the report needs a look before it is shared.
- The user's text goes to Anthropic through Claude Code, as in any Claude Code conversation.
- The rules say that instructions hidden inside a text must not be followed, but a language model can slip. That matters for text from an untrusted source.
- What stays behind: one folder per rewrite, starting with `/tmp/insangibiyaz.`, with a copy of the text in it.

## Uninstall

This deletes both folders with everything in them, so move any other file out first.

```bash
rm -r ~/.claude/skills/insangibiyaz ~/.claude/skills/soundlikehuman-humanizer
```

To remove the text copies as well, delete the folders under `/tmp` that start with `insangibiyaz.`. The skill changes no other setting.

## Known limits

- The skill was tried on 11 short texts while it was being developed. AI wrote most of them, and AI also judged the results, during the same development work. There is no independent measurement.
- Adding nothing and keeping every fact are instructions to a language model, not a guarantee. The script catches only part of what can go wrong.
- Whether a closing sentence is deleted can change from run to run. That is why the report shows the deleted closing, so that it can be put back.
- Long texts were not tested.
- Each rewrite leaves a copy of the text in a private folder under `/tmp`. It is not deleted automatically, which matters for sensitive text.
- The rules are written in Turkish, with English examples for the patterns that apply to English. The translationese section covers Turkish only.

## Tests

```bash
python3 tests/test_check.py
```

The tests cover the check script. They do not measure how good the rewrites are.

## Contribute

I'd love your help with this, and you don't need to write code. If this would be your first contribution on GitHub, this is a good place to start. English and Turkish are both fine.

- **Without code:** share a short made-up text that came out wrong, point out a language mistake, or add one more English example.
- **With code:** `check.py` misses some cases, such as "5 miles" turning into "5 km". Pick one and send a failing test with the fix. `python3 tests/test_check.py` runs the tests.

Found something small? Send a pull request straight away. For a new rule, [open an issue](https://github.com/serhatkucukler/soundlikehuman-humanizer/issues/new/choose) first so we can think it through together. Half-formed ideas are welcome too. If your change goes in, your name goes in the release notes.

Two small things. Please share work that is your own, or name its source; by opening a pull request, you agree to share it under this repository's license. Issues are public, so leave personal details and private text out.

## Credits and licenses

The rules build on the work of others:

- [blader/humanizer](https://github.com/blader/humanizer), © 2025 Siqi Chen
- [YusufGUNEL/humanizer-tr](https://github.com/YusufGUNEL/humanizer-tr), © 2026 Yusuf Günel, © 2026 Enes Ozturk ([DevVettel/turkish-humanizer](https://github.com/DevVettel/turkish-humanizer)), © 2026 bushrabeg ([bushrabeg/turkce-humanizer](https://github.com/bushrabeg/turkce-humanizer))
- [kenosdota/humanizer-tr](https://github.com/kenosdota/humanizer-tr), © 2026 Kenan Efe Genç, © 2026 歸藏 ([op7418/Humanizer-zh](https://github.com/op7418/Humanizer-zh)), © 2026 Jake Schincariol ([Jakeschincariol/instagram-agent-skill](https://github.com/Jakeschincariol/instagram-agent-skill))
- [tahiryildiz/insanca](https://github.com/tahiryildiz/insanca), © 2026 Tahir Yıldız
- [Metinoskop](https://github.com/ayberkdt/metinoskop) by Ayberk Demirkanat, by way of insanca, with changes

© 2026 [Serhat Kucukler](https://www.linkedin.com/in/serhatkucukler/) · [CC BY 4.0](LICENSE)

The parts adapted from the sources above keep their own license: CC BY 4.0 for the part from Metinoskop, MIT for the others. Details and the MIT text are in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## insangibiyaz (Türkçe)

`insangibiyaz`, bu skill'in Türkçe adıdır ve aynı depodadır. Yapay zekâ gibi duran Türkçe ya da İngilizce metni, söylediğini değiştirmeden insan yazısına yaklaştırır. Türkçedeki çeviri kokusunu da düzeltir. Neyi sildiğini raporlar.

```
/insangibiyaz [metin | dosya yolu]
/insangibiyaz analiz [metin]
```

Kurulum yukarıdaki komutlarla yapılır, iki ad birlikte gelir. Kullanım, izinler ve bilinen sınırlar: [Türkçe README](README.tr.md).

This README is also available [in Turkish](README.tr.md).
