#!/usr/bin/env python3
"""Fuzz scripts/check-changelog, the gate that reads CHANGELOG.md from pull requests.

Each input builds a changelog from visible notes, comments, code fences and
headings, or from raw text, and checks that:

- a pull request passes exactly when it adds a visible note under Unreleased,
  never for one hidden in a comment or a code fence, not even an unclosed one;
- a release passes exactly when its version is new, higher and has a visible note;
- release notes contain the current version's notes and no other version's, and
  every relative link points at the tag while the other links stay as written;
- raw text gives a result or a refusal, never a crash, and hostile repetition
  does not make a pattern run away.

Run: tests/fuzz/run (see docs/development-gates.md)
"""
import contextlib
import io
import re
import sys
import tempfile
from pathlib import Path

import atheris

from common import ContractViolation, cpu_limit, fuzz, load, pick, repeated

gate = load("check-changelog")
WORK = Path(tempfile.mkdtemp(prefix="media-player-fuzz-"))
REFUSALS = (gate.InvalidChangelog, OSError, ValueError)
PIECES = ["<!--", "-->", "```", "```\n", "\n", " ", "- ", "* ", "#", "## ", "## [Unreleased]\n", "## 1.0.0\n",
          "[", "](", ")", "./", "note", "\t", "x"]
NUMBER = re.compile(r"note (\d+)n")


def run(files, base=None, *arguments):
    """Run main() on files; base replaces what git would show for the PR base."""
    for name, text in files.items():
        (WORK / name).write_text(text, encoding="utf-8")
    gate.git = lambda root, *args: base[args[-1].partition(":")[2]]
    argv, sys.argv = sys.argv, ["check-changelog", "--root", str(WORK), *(["--base", "HEAD"] if base else []), *arguments]
    output = io.StringIO()
    try:
        with contextlib.redirect_stdout(output):
            gate.main()
    finally:
        sys.argv = argv
    return output.getvalue()


def words(data):
    """One line of text without Markdown that would hide it or end it."""
    text = " ".join(data.ConsumeUnicodeNoSurrogates(12).split())
    return re.sub(r"[<`\]()>\d]", "", text)


class Changelog:
    def __init__(self, data):
        self.data, self.count = data, 0

    def bullet(self):
        self.count += 1
        mark = pick(self.data, ["-", "*", "  -"])
        return self.count, f"{mark} note {self.count}n {words(self.data)}\n"

    def body(self):
        """Random blocks, and the numbers of the notes a reader sees."""
        text, visible = "", set()
        for _ in range(self.data.ConsumeIntInRange(0, 5)):
            kind = self.data.ConsumeIntInRange(0, 6)
            number, line = self.bullet()
            if kind <= 1:
                visible.add(number)
                text += line
            elif kind == 2:
                text += f"<!--\n{line}-->\n"
            elif kind == 3:
                # A comment marker inside a fence, or in a note, is only text.
                text += f"```{pick(self.data, ['', 'sh', 'md'])}\n{pick(self.data, ['', '<!--' + chr(10), '-->' + chr(10)])}{line}```\n"
            elif kind == 4:
                text += f"### {words(self.data)}\n"
            elif kind == 5:
                visible.add(number)
                text += line.rstrip("\n") + pick(self.data, [" <!-- aside -->", " `<!--`", " `-->`"]) + "\n"
            else:
                text += pick(self.data, ["- TBD\n", "- \n", "\n", "- `...`\n", "Prose.\n"])
        return text, visible

    def unclosed(self):
        """A last block that hides its note although nothing closes it."""
        opening = pick(self.data, ["", "<!--\n", "```\n"])
        return opening and opening + self.bullet()[1]


def heading(data, version):
    return pick(data, [f"## {version}\n", f"## [{version}]\n", f"## [{version}] - 2026-01-01\n"])


def check_pull_request(data):
    changelog = Changelog(data)
    (old, _), (added, new_notes) = changelog.body(), changelog.body()
    release = "## 1.0.0\n- First release.\n"
    base = f"# Changelog\n{heading(data, 'Unreleased')}{old}{release}"
    added += changelog.unclosed()
    head = f"# Changelog\n{heading(data, 'Unreleased')}{old}{added}{release}"
    manifest = '{"version": "1.0.0"}'
    try:
        run({"plugin.json": manifest, "CHANGELOG.md": head}, {"plugin.json": manifest, "CHANGELOG.md": base})
        accepted = True
    except gate.InvalidChangelog:
        accepted = False
    if accepted != bool(new_notes):
        raise ContractViolation(f"accepted={accepted} with new notes {sorted(new_notes)}:\n{head}\nbase:\n{base}")
    counted = {int(NUMBER.match(entry)[1]) for entry in gate.entries(added) if NUMBER.match(entry)}
    if counted != new_notes:
        raise ContractViolation(f"counted notes {sorted(counted)}, visible are {sorted(new_notes)}:\n{added}")


def check_release(data):
    old, new = (tuple(data.ConsumeIntInRange(0, 12) for _ in range(3)) for _ in range(2))
    if old == new:
        return
    before, after = (".".join(map(str, version)) for version in (old, new))
    body, visible = Changelog(data).body()
    base = f"## {before}\n- Previous release.\n"
    known = data.ConsumeIntInRange(0, 3) == 0
    if known:
        base += f"{heading(data, after)}- Released before.\n"
    text = f"# Changelog\n## Unreleased\n{heading(data, after)}{body}## {before}\n- Previous release.\n"
    try:
        run({"plugin.json": f'{{"version": "{after}"}}', "CHANGELOG.md": text},
            {"plugin.json": f'{{"version": "{before}"}}', "CHANGELOG.md": base})
        accepted = True
    except gate.InvalidChangelog:
        accepted = False
    if accepted != (new > old and bool(visible) and not known):
        raise ContractViolation(f"accepted={accepted} for {before} -> {after}, known={known}:\n{text}")


def check_release_notes(data):
    changelog = Changelog(data)
    sections = {version: changelog.body() for version in ("Unreleased", "1.1.0", "1.0.0")}
    links = []
    for _ in range(data.ConsumeIntInRange(0, 4)):
        target = "docs/" + re.sub(r"[^\w./-]", "", data.ConsumeUnicodeNoSurrogates(8))
        link = pick(data, [target, "./" + target, "#" + target, "/" + target, "https://example.invalid/" + target])
        links.append((pick(data, ["", "!"]), link))
    listed = "".join(f"- See {image}[note]({link}).\n" for image, link in links)
    text = "# Changelog\n" + "".join(
        heading(data, version) + (listed + "- Current.\n" if version == "1.1.0" else "") + body
        for version, (body, _) in sections.items())
    notes = run({"plugin.json": '{"version": "1.1.0"}', "CHANGELOG.md": text}, None,
                "--notes", "--repository", "owner/repo")
    body = sections["1.1.0"][0]
    if [int(n) for n in NUMBER.findall(notes)] != [int(n) for n in NUMBER.findall(body)]:
        raise ContractViolation(f"notes of another version, or missing notes:\n{notes}\nfrom:\n{text}")
    prefix = {"": "https://github.com/owner/repo/blob/v1.1.0/", "!": "https://github.com/owner/repo/raw/v1.1.0/"}
    expected = [(image, link if link.startswith(("#", "/", "https:")) else prefix[image] + link.removeprefix("./"))
                for image, link in links]
    found = re.findall(r"(!?)\[note\]\((.*?)\)", notes)
    if found != expected:
        raise ContractViolation(f"links {found}, expected {expected}")


def check_raw(data):
    manifest = data.ConsumeUnicodeNoSurrogates(40) if data.ConsumeBool() else '{"version": "1.0.0"}'
    text = repeated(data, PIECES)
    base = {"plugin.json": '{"version": "1.0.0"}', "CHANGELOG.md": "## Unreleased\n## 1.0.0\n- First release.\n"}
    with cpu_limit("check-changelog"), contextlib.suppress(*REFUSALS):
        run({"plugin.json": manifest, "CHANGELOG.md": text}, base)
    with cpu_limit("entries"):
        for entry in gate.entries(text):
            if "\n" in entry or sum(map(str.isalnum, entry)) < 3:
                raise ContractViolation(f"not a note: {entry!r}")


def test_one_input(raw):
    data = atheris.FuzzedDataProvider(raw)
    pick(data, [check_pull_request, check_release, check_release_notes, check_raw])(data)


if __name__ == "__main__":
    fuzz(test_one_input)
