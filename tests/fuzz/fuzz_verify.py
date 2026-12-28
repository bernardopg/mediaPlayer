#!/usr/bin/env python3
"""Fuzz scripts/verify.py, which reads the manifest, sources and catalogs of a PR.

Each input builds a small plugin around arbitrary text, and checks that:

- a correct plugin has no problems, whatever its texts, spacing and escapes are;
- one defect gives exactly one problem, with the right file, line and text;
- raw files give a verdict, never a crash, and hostile repetition does not make a
  pattern run away.

Run: tests/fuzz/run (see docs/development-gates.md)
"""
import json
import re
import tempfile
from pathlib import Path

import atheris

from common import ContractViolation, cpu_limit, fuzz, load, pick, repeated

verify = load("verify.py")
WORK = Path(tempfile.mkdtemp(prefix="media-player-fuzz-"))
(WORK / "translations").mkdir()

MANIFEST = {
    "id": "mediaPlayer", "name": "Media Player", "description": "Fixture", "version": "2.0.0",
    "author": "fixture", "type": "desktop", "capabilities": ["desktop-widget"],
    "component": "./Widget.qml", "settings": "./Settings.qml", "requires_dms": ">=2.0.0",
}
SETTINGS = 'PluginSettings {\n    ToggleSetting { settingKey: "shown" }\n}\n'
CHANGELOG = "# Changelog\n\n## [2.0.0] - 2026-01-01\n\n- Fixture.\n"
BAD_LINES = [
    ("DankIcon {{ {0} }}", "deprecated Dank* component"),
    ("Process {{ {0} }}", "spawning processes"),
    ("Canvas {{ {0} }}", "Canvas loses its paint"),
    ('property string t: "curl {0}"', "network download"),
    ('property string t: I18n.tr("{0}")', "I18n.tr() never reads"),
    ('property string t: "/tmp/{0}"', "writing to /tmp"),
    ('property string t: "plugins/mediaPlayer/{0}"', "hardcoded install path"),
    ('property string t: I18n.trFor("mediaPlayer", label + "{0}")', "one double-quoted literal"),
    ("Timer {{ running: true; onTriggered: {{ {0} }} repeat: true }}", "repeating Timer"),
]
WRONG_ID = "text: I18n.trFor(pluginId, {0})", "must use the literal plugin id"
GOOD_LINES = ["{0}", "// {0}", "Timer {{ running: root.playing; onTriggered: {{ {0} }} repeat: true }}",
              "Timer {{ running: true; onTriggered: {{ {0} }} }} // repeat: true"]
# Words the rules look for: arbitrary text must not contain them by chance.
RESERVED = re.compile("|".join([*verify.FORBIDDEN, "I18n", "Timer", "Dank", "Process", "pluginData", "settingKey",
                                "running", "repeat"]))
# No "Timer {": block() reads to the end for each one, which is slow but never explodes.
PIECES = ["I18n.trFor(", 'I18n.trFor("mediaPlayer",', 'I18n.trFor(x, "', '"', "\\", ",", "{", " ", "\n", "Timer",
          "running: ", "Process", "DankIcon", "pluginData.", 'settingKey: "', "[", "## [", "0"]


def problems(files):
    for name, text in files.items():
        (WORK / name).write_text(text, encoding="utf-8")
    verify.errors.clear()
    manifest = verify.check_manifest(WORK)
    verify.check_changelog(WORK, manifest)
    verify.check_settings(WORK, manifest)
    verify.check_translations(WORK, verify.check_sources(WORK))
    return list(verify.errors)


def plain(data):
    text = re.sub(r'[{}"\\]', "", " ".join(data.ConsumeUnicodeNoSurrogates(10).split()))
    return "" if RESERVED.search(text) else text


def term(data, number):
    text = data.ConsumeUnicodeNoSurrogates(12)
    return f"{number}: " + ("" if RESERVED.search(text) else text) + pick(data, ["", " %1", "%2 %1", '"', "\\", "\n"])


def check_plugin(data):
    # Drawn first, so that short inputs reach every defect too.
    defect, (code, reason) = data.ConsumeIntInRange(0, 5), pick(data, [*BAD_LINES, WRONG_ID])
    terms = [term(data, number) for number in range(data.ConsumeIntInRange(1, 4))]
    space = lambda: pick(data, ["", " ", "\n        ", "\t"])  # noqa: E731
    lines = ["Item {", "    visible: pluginData.shown"]
    for text in terms:
        literal = json.dumps(text, ensure_ascii=data.ConsumeBool())
        lines += f'text: I18n.trFor({space()}"mediaPlayer"{space()},{space()}{literal}{space()})'.split("\n")
    for _ in range(data.ConsumeIntInRange(0, 3)):
        lines.append(pick(data, GOOD_LINES).format(plain(data)))
    catalog = {text: {text: "Tradução " + " ".join(verify.placeholders(text))} for text in terms}

    victim, expected = pick(data, terms), None
    if defect == 1:
        lines.append(code.format(json.dumps(victim) if code == WRONG_ID[0] else plain(data)))
        expected = f"Widget.qml:{len(lines)}: ", reason
    elif defect == 2:
        del catalog[victim]
        expected = "pt.json: missing ", repr(victim)
    elif defect == 3:
        stale = term(data, "old")
        catalog[stale] = {stale: "Velho" + " ".join(verify.placeholders(stale))}
        expected = "pt.json: stale key ", repr(stale)
    elif defect == 4:
        catalog[victim] = pick(data, [{victim: ""}, {}, {"other": "x"}])
        expected = "pt.json: empty translation for ", repr(victim)
    elif defect == 5:
        catalog[victim] = {victim: catalog[victim][victim] + " %9"}
        expected = "pt.json: placeholders differ for ", repr(victim)
    widget = "\n".join([*lines, "}", ""])
    found = problems({
        "plugin.json": json.dumps(MANIFEST), "Widget.qml": widget, "Settings.qml": SETTINGS,
        "CHANGELOG.md": CHANGELOG, "translations/pt.json": json.dumps(catalog),
    })
    if expected is None:
        if found:
            raise ContractViolation(f"a correct plugin was refused: {found}\n{widget}")
    elif len(found) != 1 or not found[0].startswith(expected[0]) or expected[1] not in found[0]:
        raise ContractViolation(f"expected one problem {expected}, found {found}\n{widget}")


def json_value(data, depth=0):
    kind = data.ConsumeIntInRange(0, 7 if depth < 3 else 5)
    if kind <= 4:
        return [None, True, data.ConsumeInt(4), "", data.ConsumeUnicodeNoSurrogates(8)][kind]
    if kind == 5:
        return pick(data, [*MANIFEST.values(), "%1", "root"])
    items = [json_value(data, depth + 1) for _ in range(data.ConsumeIntInRange(0, 3))]
    return items if kind == 6 else {str(json_value(data, 3)): item for item in items}


def check_raw(data):
    manifest = json_value(data) if data.ConsumeIntInRange(0, 3) == 0 else dict(MANIFEST)
    if isinstance(manifest, dict) and data.ConsumeBool():
        manifest[pick(data, [*MANIFEST, "permissions"])] = json_value(data)
    # Enough for a cubic pattern to need minutes.
    texts = [repeated(data, PIECES, 4096) if data.ConsumeBool() else "" for _ in range(4)]
    catalog = json.dumps(json_value(data)) if data.ConsumeBool() else texts[3]
    with cpu_limit("verify.py"):
        found = problems({
            "plugin.json": json.dumps(manifest) if data.ConsumeBool() else texts[3], "Widget.qml": texts[0],
            "Settings.qml": texts[1], "CHANGELOG.md": texts[2] or CHANGELOG, "translations/pt.json": catalog,
        })
    if found:
        return
    manifest = json.loads((WORK / "plugin.json").read_text(encoding="utf-8"))
    if manifest["id"] != "mediaPlayer" or not all((WORK / manifest.get(key, "")).is_file() for key in ("component", "settings")):
        raise ContractViolation(f"accepted {manifest!r}")


def test_one_input(raw):
    data = atheris.FuzzedDataProvider(raw)
    pick(data, [check_plugin, check_raw])(data)


if __name__ == "__main__":
    fuzz(test_one_input)
