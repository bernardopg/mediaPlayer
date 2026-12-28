"""Every rule of scripts/verify.py must refuse a tree that breaks it."""

import json
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

VERIFY = Path(__file__).resolve().parents[1] / "scripts" / "verify.py"

MANIFEST = {
    "id": "mediaPlayer",
    "name": "Media Player",
    "description": "Fixture",
    "version": "2.0.0",
    "author": "fixture",
    "type": "desktop",
    "capabilities": ["desktop-widget"],
    "component": "./Widget.qml",
    "settings": "./Settings.qml",
    "requires_dms": ">=2.0.0",
    "permissions": ["settings_read"],
}
WIDGET = """Item {
    visible: pluginData.shown
    property string label: I18n.trFor("mediaPlayer", "Track %1")
    Timer {
        running: root.playing
        repeat: true
        onTriggered: { step(); }
    }
}
"""
SETTINGS = 'PluginSettings {\n    ToggleSetting { settingKey: "shown" }\n}\n'
CHANGELOG = "# Changelog\n\n## [Unreleased]\n\n## [2.0.0] - 2026-01-01\n\n- Fixture.\n"
CATALOG = {"Track %1": {"Track %1": "Faixa %1"}}


class VerifyTest(unittest.TestCase):
    def verify(self, manifest=None, widget=WIDGET, settings=SETTINGS, changelog=CHANGELOG, catalogs=None):
        """Run verify.py on a fixture tree; return its exit code and the problems."""
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            (root / "translations").mkdir()
            files = {
                "plugin.json": manifest if isinstance(manifest, str) else json.dumps(MANIFEST | (manifest or {})),
                "Widget.qml": widget,
                "Settings.qml": settings,
                "CHANGELOG.md": changelog,
            }
            for locale, catalog in ({"pt": CATALOG} if catalogs is None else catalogs).items():
                files[f"translations/{locale}.json"] = catalog if isinstance(catalog, str) else json.dumps(catalog)
            for path, text in files.items():
                (root / path).write_text(text)
            result = subprocess.run(
                [sys.executable, str(VERIFY), "--root", name], capture_output=True, text=True, check=False
            )
        self.assertEqual(result.stderr, "")
        return result.returncode, result.stdout.splitlines()[:-1]

    def assert_refused(self, expected, **tree):
        """The fixture must break one rule only, so the expected one is what refused it."""
        code, problems = self.verify(**tree)
        self.assertEqual(code, 1)
        self.assertEqual(len(problems), 1, problems)
        self.assertIn(expected, problems[0])

    def test_accepts_the_valid_fixture(self):
        self.assertEqual(self.verify(), (0, []))

    def test_manifest_rules(self):
        for change, expected in (
            ({"name": ""}, "missing name"),
            ({"id": "otherPlayer"}, "id must stay"),
            ({"type": "gadget"}, "unknown type 'gadget'"),
            ({"permissions": ["root"]}, "permissions not in the DMS schema: ['root']"),
            ({"requires_dms": ">=1.5.0"}, "requires_dms must be"),
            ({"requires_dms": "2.0.0"}, "requires_dms must be"),
            ({"component": "./Gone.qml"}, "component ./Gone.qml does not exist"),
            ({"settings": "./Gone.qml"}, "settings ./Gone.qml does not exist"),
        ):
            with self.subTest(change=change):
                self.assert_refused(expected, manifest=change)

    def test_manifest_version_and_id_format(self):
        # These also break the changelog and fixed-id rules.
        for change, expected in (({"version": "2.0"}, "version must be X.Y.Z"), ({"id": "media-player"}, "must be camelCase")):
            with self.subTest(change=change):
                code, problems = self.verify(manifest=change)
                self.assertEqual(code, 1)
                self.assertTrue(any(expected in problem for problem in problems), problems)

    def test_manifest_must_be_json(self):
        code, problems = self.verify(manifest="{")
        self.assertEqual(code, 1)
        self.assertTrue(problems[0].startswith("plugin.json: Expecting property name"), problems)

    def test_deeply_nested_json_is_a_problem_not_a_crash(self):
        nested = "[" * 200_000
        self.assertIn("while decoding a JSON array", self.verify(manifest=nested)[1][0])
        self.assertIn("pt.json: invalid JSON: ", self.verify(catalogs={"pt": nested})[1][0])

    def test_changelog_matches_the_manifest(self):
        self.assert_refused("does not match plugin.json version 2.0.0", changelog=CHANGELOG.replace("2.0.0", "1.9.0"))
        self.assert_refused("does not match plugin.json version 2.0.0", changelog="# Changelog\n")

    def test_forbidden_sources(self):
        for code, expected in (
            ("DankIcon { }", "deprecated Dank* component"),
            ("Process { }", "spawning processes"),
            ("Canvas { }", "Canvas loses its paint"),
            ('property string tool: "curl"', "network download"),
            ('property string t: I18n.tr("Track")', "I18n.tr() never reads"),
            ('property string cache: "/tmp/art"', "writing to /tmp"),
            ('property string dir: "plugins/mediaPlayer/x"', "hardcoded install path"),
            ('property string t: I18n.trFor(pluginId, "Track %1")', "must use the literal plugin id"),
            ('property string t: I18n.trFor("mediaPlayer", label)', "one double-quoted literal"),
            ('property string t: I18n.trFor("mediaPlayer", "Track %1" + label)', "one double-quoted literal"),
            ("Timer { running: true; repeat: true }", "repeating Timer"),
            ("Timer {\n running: true\n onTriggered: { step(); }\n repeat: true\n}", "repeating Timer"),
        ):
            with self.subTest(code=code):
                self.assert_refused(expected, widget=WIDGET.replace("Item {\n", f"Item {{\n{code}\n", 1))

    def test_unclosed_timer(self):
        self.assert_refused("Widget.qml:10: repeating Timer", widget=WIDGET + "Timer { running: true; repeat: true\n")

    def test_escaped_text_matches_its_catalog_key(self):
        text = 'Track "%1"\n'
        widget = WIDGET.replace('"Track %1"', json.dumps(text))
        self.assertEqual(self.verify(widget=widget, catalogs={"pt": {text: {text: 'Faixa "%1"'}}}), (0, []))
        self.assert_refused("an escape that JSON does not have", widget=WIDGET.replace("Item {\n", 'Item {\nt: I18n.trFor("mediaPlayer", "\\x41")\n'))

    def test_unexpected_json_types(self):
        for change in ({"version": 2}, {"id": None}, {"permissions": 5}, {"permissions": [[]]}, {"component": []}):
            with self.subTest(change=change):
                code, problems = self.verify(manifest=change)
                self.assertEqual(code, 1)
                self.assertIn("unexpected value", problems[0])
        self.assertEqual(self.verify(manifest="[]")[1][0], "plugin.json: must be an object")
        self.assert_refused("pt.json: must be an object", catalogs={"pt": "[]"})
        self.assert_refused("empty translation for 'Track %1'", catalogs={"pt": {"Track %1": {"Track %1": 5}}})

    def test_hostile_spacing_is_refused_quickly(self):
        # It took minutes when the pattern had three ways to match a space.
        start = time.process_time()
        self.verify(widget=WIDGET + "I18n.trFor(" + " " * 5000)
        self.assertLess(time.process_time() - start, 5)

    def test_reports_the_line(self):
        self.assert_refused("Widget.qml:10: ", widget=WIDGET + "Process { }\n")

    def test_settings_match_the_widget(self):
        self.assert_refused("saves 'shown', which the widget never reads", widget=WIDGET.replace("pluginData.shown", "true"))
        self.assert_refused("reads 'shown', which the settings never save", settings="PluginSettings { }\n")

    def test_translation_rules(self):
        for catalogs, expected in (
            ({}, "no catalogs"),
            ({"pt": "{"}, "pt.json: invalid JSON"),
            ({"pt": CATALOG, "es": {}}, "es.json: missing 'Track %1'"),
            ({"pt": CATALOG | {"Old": {"Old": "Velho"}}}, "stale key 'Old'"),
            ({"pt": {"Track %1": {"Track %1": ""}}}, "empty translation for 'Track %1'"),
            ({"pt": {"Track %1": "Faixa %1"}}, "empty translation for 'Track %1'"),
            ({"pt": {"Track %1": {"Track %1": "Faixa"}}}, "placeholders differ for 'Track %1'"),
        ):
            with self.subTest(expected=expected):
                self.assert_refused(expected, catalogs=catalogs)


if __name__ == "__main__":
    unittest.main()
