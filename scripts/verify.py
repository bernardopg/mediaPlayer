#!/usr/bin/env python3
"""Static checks for the manifest, the QML sources and the translations.

Runs anywhere with Python 3.10+ and no third-party packages. --root checks
another tree, such as an unpacked release or a test fixture.
"""

import argparse
import json
import re
import sys
from pathlib import Path

PLUGIN_ID = "mediaPlayer"
PERMISSIONS = {"settings_read", "settings_write", "process", "network"}
TYPES = {"widget", "daemon", "launcher", "desktop", "dash", "dashCard", "composite"}
REQUIRED = ("id", "name", "description", "version", "author", "type", "capabilities", "component", "settings")

# Patterns the registry review flagged in the 1.x code, kept out for good.
FORBIDDEN = {
    r"\bDank[A-Z]\w*\s*\{": "deprecated Dank* component (use the D* widgets)",
    r"\bProcess\s*\{": "spawning processes (the widget needs none)",
    r"\bcurl\b": "network download (TrackArtService resolves album art)",
    r"\bI18n\.tr\(": "I18n.tr() never reads the plugin's translations/ (use I18n.trFor)",
    r"/tmp/": "writing to /tmp",
    r"\bCanvas\s*\{": "Canvas loses its paint when a window covers the desktop (use Shape)",
    r"plugins/mediaPlayer\b": "hardcoded install path (use Qt.resolvedUrl)",
}

errors = []


def error(message):
    errors.append(message)


def check_manifest(root):
    path = root / "plugin.json"
    try:
        manifest = json.loads(path.read_text())
    except (OSError, ValueError, RecursionError) as exc:  # deep nesting exhausts the decoder
        error(f"plugin.json: {exc}")
        return {}
    if not isinstance(manifest, dict):
        error("plugin.json: must be an object")
        return {}
    permissions = manifest.get("permissions", [])
    texts = {key: manifest.get(key, "") for key in ("id", "version", "type", "requires_dms", "component", "settings")}
    texts |= enumerate(permissions if isinstance(permissions, list) else [permissions])
    for key, value in texts.items():
        if not isinstance(value, str) or "\0" in value:
            error(f"plugin.json: {key if isinstance(key, str) else 'permissions'}: unexpected value {value!r}")
            return {}
    for key in REQUIRED:
        if not manifest.get(key):
            error(f"plugin.json: missing {key}")
    if manifest.get("id") != PLUGIN_ID:
        error(f"plugin.json: id must stay {PLUGIN_ID!r} so existing installs keep their settings")
    if not re.fullmatch(r"[a-z][a-zA-Z0-9]*", manifest.get("id", "")):
        error("plugin.json: id must be camelCase")
    if manifest.get("type") not in TYPES:
        error(f"plugin.json: unknown type {manifest.get('type')!r}")
    if not re.fullmatch(r"\d+\.\d+\.\d+", manifest.get("version", "")):
        error("plugin.json: version must be X.Y.Z")
    unknown = set(permissions) - PERMISSIONS
    if unknown:
        error(f"plugin.json: permissions not in the DMS schema: {sorted(unknown)}")
    requires = manifest.get("requires_dms", "")
    match = re.fullmatch(r">=(\d+)\.\d+\.\d+", requires)
    if not match or int(match.group(1)) < 2:
        error("plugin.json: requires_dms must be >=2.0.0 or newer (the D* widgets and I18n.trFor)")
    for key in ("component", "settings"):
        target = manifest.get(key)
        if target and not (root / target).is_file():
            error(f"plugin.json: {key} {target} does not exist")
    return manifest


def check_changelog(root, manifest):
    changelog = (root / "CHANGELOG.md").read_text()
    released = re.findall(r"^## \[(\d+\.\d+\.\d+)\]", changelog, re.M)
    if not released or released[0] != manifest.get("version"):
        error(f"CHANGELOG.md: latest release {released[:1]} does not match plugin.json version {manifest.get('version')}")


def qml_files(root):
    return sorted([*root.glob("*.qml"), *root.glob("parts/*.qml")])


def block(text, start):
    """Return the text from start, just after a "{", up to its closing brace."""
    depth = 1
    for index in range(start, len(text)):
        depth += {"{": 1, "}": -1}.get(text[index], 0)
        if depth == 0:
            return text[start:index]
    return text[start:]


def check_sources(root):
    strings = set()
    for path in qml_files(root):
        text = path.read_text()
        for pattern, reason in FORBIDDEN.items():
            for match in re.finditer(pattern, text):
                line = text.count("\n", 0, match.start()) + 1
                error(f"{path.name}:{line}: {reason}")
        for match in re.finditer(r"I18n\.trFor\(([^,]*),\s*\"((?:[^\"\\]|\\.)*)\"", text):
            line = text.count("\n", 0, match.start()) + 1
            if match.group(1).strip() != f'"{PLUGIN_ID}"':
                error(f"{path.name}:{line}: trFor must use the literal plugin id \"{PLUGIN_ID}\"")
            # The catalogs hold the text itself, so \" and \n must be decoded first.
            try:
                strings.add(json.loads(f'"{match.group(2)}"', strict=False))
            except ValueError:
                error(f"{path.name}:{line}: trFor text uses an escape that JSON does not have")
        # A term that is not a plain literal would skip the catalog check below.
        for match in re.finditer(r"I18n\.trFor\([^,]*,(?!\s*\"(?:[^\"\\]|\\.)*\"\s*[,)])", text):
            line = text.count("\n", 0, match.start()) + 1
            error(f"{path.name}:{line}: trFor needs the text as one double-quoted literal")
        # A repeating timer that never stops wakes the shell forever.
        for match in re.finditer(r"\bTimer\s*\{", text):
            body = block(text, match.end())
            if re.search(r"running:\s*true\b", body) and re.search(r"repeat:\s*true\b", body):
                line = text.count("\n", 0, match.start()) + 1
                error(f"{path.name}:{line}: repeating Timer with running: true")
    return strings


def placeholders(text):
    return sorted(re.findall(r"%\d", text))


def check_settings(root, manifest):
    """Every key the settings page saves must be read by the widget, and back."""
    try:
        saved = set(re.findall(r'\bsettingKey:\s*"(\w+)"', (root / manifest["settings"]).read_text()))
        read = set(re.findall(r"\bpluginData\??\.(\w+)", (root / manifest["component"]).read_text()))
    except (KeyError, OSError):
        return  # check_manifest reports a missing file.
    for key in sorted(saved - read):
        error(f"{manifest['settings']}: saves {key!r}, which the widget never reads")
    for key in sorted(read - saved):
        error(f"{manifest['component']}: reads {key!r}, which the settings never save")


def check_translations(root, strings):
    files = sorted((root / "translations").glob("*.json"))
    if not files:
        error("translations/: no catalogs")
    for path in files:
        try:
            catalog = json.loads(path.read_text())
        except (ValueError, RecursionError) as exc:
            error(f"{path.name}: invalid JSON: {exc}")
            continue
        if not isinstance(catalog, dict):
            error(f"{path.name}: must be an object")
            continue
        keys = set(catalog)
        for missing in sorted(strings - keys):
            error(f"{path.name}: missing {missing!r}")
        for stale in sorted(keys - strings):
            error(f"{path.name}: stale key {stale!r}")
        for term, bucket in catalog.items():
            value = bucket.get(term) if isinstance(bucket, dict) else None
            if not value or not isinstance(value, str):
                error(f"{path.name}: empty translation for {term!r}")
            elif placeholders(value) != placeholders(term):
                error(f"{path.name}: placeholders differ for {term!r}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    root = parser.parse_args().root.resolve()
    manifest = check_manifest(root)
    check_changelog(root, manifest)
    check_settings(root, manifest)
    check_translations(root, check_sources(root))
    if errors:
        print("\n".join(errors))
        print(f"verify: {len(errors)} problem(s)")
        return 1
    print(f"verify: plugin.json, {len(qml_files(root))} QML files and translations OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
