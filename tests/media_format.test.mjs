// Unit tests for MediaFormat.js and parts/Scene.js. Run with: tests/test-media-format.sh
import assert from "node:assert/strict";
import { registerHooks } from "node:module";
import test from "node:test";

// The files are QML JavaScript libraries: load them as modules by turning the pragma
// into a comment of the same length and exporting its functions at the end. The
// offsets must match the file on disk, or the coverage report is wrong.
const files = ["../MediaFormat.js", "../parts/Scene.js"].map(path => new URL(path, import.meta.url).href);
registerHooks({
    load(url, context, nextLoad) {
        if (!files.includes(url))
            return nextLoad(url, context);
        const text = String(nextLoad(url, { ...context, format: "module" }).source);
        const names = [...text.matchAll(/^function (\w+)/gm)].map(match => match[1]);
        return {
            format: "module",
            shortCircuit: true,
            source: `${text.replace(/^\.p(?=ragma library)/, "//")}\nexport { ${names.join(", ")} };\n`
        };
    }
});
const [MediaFormat, Scene] = await Promise.all(files.map(file => import(file)));

test("formatTime pads seconds", () => {
    assert.equal(MediaFormat.formatTime(0), "0:00");
    assert.equal(MediaFormat.formatTime(5), "0:05");
    assert.equal(MediaFormat.formatTime(65), "1:05");
    assert.equal(MediaFormat.formatTime(264), "4:24");
    assert.equal(MediaFormat.formatTime(599.9), "9:59");
});

test("formatTime switches to hours", () => {
    assert.equal(MediaFormat.formatTime(3600), "1:00:00");
    assert.equal(MediaFormat.formatTime(3725), "1:02:05");
    assert.equal(MediaFormat.formatTime(36000 + 59 * 60 + 59), "10:59:59");
});

test("formatTime treats invalid input as zero", () => {
    for (const value of [-1, NaN, Infinity, undefined, null, "abc"])
        assert.equal(MediaFormat.formatTime(value), "0:00", String(value));
});

test("percent clamps and falls back", () => {
    assert.equal(MediaFormat.percent(80, 50), 0.8);
    assert.equal(MediaFormat.percent(0, 50), 0);
    assert.equal(MediaFormat.percent(150, 50), 1);
    assert.equal(MediaFormat.percent(-5, 50), 0);
    assert.equal(MediaFormat.percent("40", 50), 0.4);
    for (const value of [undefined, null, "", "x"])
        assert.equal(MediaFormat.percent(value, 80), 0.8, String(value));
});

test("waveY repeats every width so the strip loops seamlessly", () => {
    const width = 380;
    for (const cycles of [2, 3, 4]) {
        for (const x of [0, 17, 95.5, 200, 379]) {
            const a = MediaFormat.waveY(x, width, 10, 6, cycles, 1.4);
            const b = MediaFormat.waveY(x + width / cycles, width, 10, 6, cycles, 1.4);
            assert.ok(Math.abs(a - b) < 1e-9, `cycles=${cycles} x=${x}`);
        }
    }
});

test("waveY stays within baseline ± amplitude", () => {
    for (let x = 0; x <= 400; x += 7) {
        const y = MediaFormat.waveY(x, 400, 20, 5, 3, 0.3);
        assert.ok(y >= 15 - 1e-9 && y <= 25 + 1e-9);
    }
    assert.equal(MediaFormat.waveY(10, 0, 20, 5, 3, 0), 20);
});

test("layoutFor follows the size and the shape of the card", () => {
    for (const [width, height, layout] of [
        [380, 200, "wide"], [300, 150, "wide"], [1000, 300, "wide"], [300, 250, "wide"],
        [600, 129, "strip"], [200, 84, "strip"],
        [299, 150, "tall"], [574, 512, "tall"], [600, 440, "tall"], [200, 600, "tall"]
    ])
        assert.equal(Scene.layoutFor(width, height), layout, `${width}x${height}`);
});

test("coveredShare adds up the windows over an area", () => {
    const area = { x: 100, y: 50, width: 400, height: 200 };
    const win = (x, y, width, height) => ({ x, y, width, height });
    assert.equal(Scene.coveredShare(area, []), 0);
    assert.equal(Scene.coveredShare(area, [win(0, 0, 1920, 1080)]), 1);
    assert.equal(Scene.coveredShare(area, [win(100, 50, 400, 200)]), 1);
    assert.equal(Scene.coveredShare(area, [win(100, 50, 200, 200)]), 0.5);
    assert.equal(Scene.coveredShare(area, [win(500, 50, 400, 200), win(100, 250, 400, 200)]), 0);
    // Two tiled windows with a gap, and two that overlap each other.
    assert.ok(Scene.coveredShare(area, [win(0, 0, 295, 1080), win(305, 0, 900, 1080)]) >= 0.9);
    assert.equal(Scene.coveredShare(area, [win(100, 50, 200, 200), win(100, 50, 200, 200)]), 0.5);
});

test("bandLevel goes smoothly from band to band", () => {
    const bands = [0, 100, 25];
    assert.equal(Scene.bandLevel(bands, 0), 0);
    assert.equal(Scene.bandLevel(bands, 0.5), 1);
    assert.equal(Scene.bandLevel(bands, 1), 0.5);
    assert.ok(Math.abs(Scene.bandLevel(bands, 0.25) - 0.5) < 1e-9);
    assert.equal(Scene.bandLevel(bands, 7), 0.5);
    assert.equal(Scene.bandLevel(bands, -7), 0);
    assert.equal(Scene.bandLevel([], 0.5), 0);
    assert.equal(Scene.bandLevel([undefined, NaN, 900], 0), 0);
    assert.equal(Scene.bandLevel([undefined, NaN, 900], 1), 1);
});

test("scatter is steady and spread out", () => {
    const values = Array.from({ length: 40 }, (_, i) => Scene.scatter(i, 2));
    assert.deepEqual(values, Array.from({ length: 40 }, (_, i) => Scene.scatter(i, 2)));
    assert.ok(values.every(value => value >= 0 && value < 1));
    for (let part = 0; part < 4; part++)
        assert.ok(values.some(value => value >= part / 4 && value < (part + 1) / 4), `quarter ${part}`);
});
