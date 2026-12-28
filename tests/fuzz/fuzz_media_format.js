// Fuzz MediaFormat.js and parts/Scene.js, the helpers the widget calls on every frame and setting.
//
// Track lengths and positions come from media players over MPRIS, and opacities from
// the saved settings, so both can be odd. Each input picks one helper and checks:
//
// - formatTime: the text has the m:ss or h:mm:ss shape, and reading it back gives the
//   same whole number of seconds, so a later position never shows an earlier time;
// - percent: the result is always within 0..1, a number and its text form give the same
//   exact opacity, and anything that is not a number gives the fallback;
// - waveY: the wave is finite, stays within baseline ± amplitude, reaches its crest and
//   repeats after one cycle, or the animated strip would jump;
// - bandLevel: the loudness stays within 0..1 whatever the audio service sends;
// - coveredShare: the share stays within 0..1, one more window never lowers it, and a
//   window over the whole area covers it.
//
// Run: tests/fuzz/run (see docs/development-gates.md)
"use strict";

const fs = require("node:fs");
const path = require("node:path");
const { FuzzedDataProvider } = require("@jazzer.js/core");

// The files are QML JavaScript libraries: turn the pragma into a comment and export the
// functions. Loading it through require() is what lets Jazzer.js instrument it.
const files = ["../../MediaFormat.js", "../../parts/Scene.js"].map(name => path.resolve(__dirname, name));
const load = require.extensions[".js"];
require.extensions[".js"] = (module, name) => {
    if (!files.includes(name))
        return load(module, name);
    const text = fs.readFileSync(name, "utf8").replace(/^\.p(?=ragma library)/, "//");
    const names = [...text.matchAll(/^function (\w+)/gm)].map(match => match[1]);
    return module._compile(`${text}\nmodule.exports = { ${names.join(", ")} };\n`, name);
};
const { formatTime, percent, waveY } = require(files[0]);
const { bandLevel, coveredShare } = require(files[1]);

// MPRIS sends the length as a signed 64-bit number of microseconds.
const LONGEST = 2 ** 63 / 1e6;
const TIME = /^(?:(?:([1-9]\d*):([0-5]\d))|(\d|[1-5]\d)):([0-5]\d)$/;

function check(condition, message) {
    if (!condition)
        throw new Error(message);
}

// Any value a player or a settings file can hand to QML.
function anyValue(data) {
    switch (data.consumeIntegralInRange(0, 7)) {
    case 0:
        return data.consumeDouble();
    case 1:
        return data.consumeDoubleInRange(-LONGEST, LONGEST);
    case 2:
        return data.consumeDoubleInRange(-200, 90000);
    case 3:
        return data.consumeIntegral(6, true);
    case 4:
        return data.consumeString(24);
    case 5:
        return data.pickValue([undefined, null, "", true, false, NaN, Infinity, -Infinity, -0]);
    case 6:
        // Around the full minutes and hours, where the shape changes.
        return data.consumeIntegralInRange(0, 30) * data.pickValue([60, 3600]) + data.pickValue([-1, -0.5, 0, 0.5, 1]);
    default:
        return String(data.consumeDoubleInRange(-200, 90000));
    }
}

function checkTime(data) {
    const value = anyValue(data);
    const seconds = Number(value);
    if (Math.abs(seconds) > LONGEST && seconds !== Infinity && seconds !== -Infinity)
        return;
    const text = formatTime(value);
    const match = TIME.exec(text);
    check(match, `formatTime(${value}) = ${text}: wrong shape`);
    const shown = Number(match[1] ?? 0) * 3600 + Number(match[2] ?? match[3]) * 60 + Number(match[4]);
    const expected = isFinite(seconds) ? Math.max(0, Math.floor(seconds)) : 0;
    check(shown === expected, `formatTime(${value}) = ${text}: expected ${expected} seconds`);
}

function checkPercent(data) {
    const value = anyValue(data);
    const fallback = data.consumeIntegralInRange(0, 100);
    const result = percent(value, fallback);
    check(result >= 0 && result <= 1, `percent(${value}, ${fallback}) = ${result}: outside 0..1`);
    if (typeof value === "number" && isFinite(value)) {
        const expected = value <= 0 ? 0 : value >= 100 ? 1 : value / 100;
        check(result === expected, `percent(${value}, ${fallback}) = ${result}: expected ${expected}`);
        check(percent(String(value), fallback) === result, `percent("${value}") differs from percent(${value})`);
    } else if (value === undefined || value === null || value === "" || !isFinite(Number(value))) {
        check(result === fallback / 100, `percent(${value}, ${fallback}) = ${result}: expected the fallback`);
    }
}

function checkWave(data) {
    const cycles = data.consumeIntegralInRange(1, 12);
    const width = data.consumeIntegralInRange(0, 15) === 0 ? 0 : data.consumeDoubleInRange(-10, 10000);
    const baseline = data.consumeDoubleInRange(0, 2000);
    const amplitude = data.consumeDoubleInRange(0, 2000);
    const phase = data.consumeDoubleInRange(0, 2 * Math.PI);
    // The strip is drawn one period past the card.
    const x = data.consumeDoubleInRange(0, 2) * Math.max(0, width);
    const y = waveY(x, width, baseline, amplitude, cycles, phase);
    const call = `waveY(${x}, ${width}, ${baseline}, ${amplitude}, ${cycles}, ${phase}) = ${y}`;
    check(Number.isFinite(y), `${call}: not finite`);
    if (width <= 0)
        return check(y === baseline, `${call}: expected the baseline`);
    check(Math.abs(y - baseline) <= amplitude + 1e-9, `${call}: outside baseline ± amplitude`);
    // Far from zero width, where x / width loses no precision.
    if (width < 1)
        return;
    const next = waveY(x + width / cycles, width, baseline, amplitude, cycles, phase);
    check(Math.abs(y - next) <= 1e-6, `${call}: ${next} one cycle later`);
    const crest = waveY(((Math.PI / 2 - phase) / (2 * Math.PI) / cycles) * width, width, baseline, amplitude, cycles, phase);
    check(Math.abs(crest - baseline - amplitude) <= 1e-6, `${call}: the crest is ${crest}`);
}

function checkBands(data) {
    const bands = Array.from({ length: data.consumeIntegralInRange(0, 8) }, () => anyValue(data));
    const position = data.consumeDoubleInRange(-1, 2);
    const level = bandLevel(bands, position);
    check(level >= 0 && level <= 1, `bandLevel([${bands}], ${position}) = ${level}: outside 0..1`);
}

function checkCover(data) {
    const rect = () => ({
        x: data.consumeDoubleInRange(-4000, 4000),
        y: data.consumeDoubleInRange(-4000, 4000),
        width: data.consumeDoubleInRange(1, 4000),
        height: data.consumeDoubleInRange(1, 4000)
    });
    const area = rect();
    const windows = Array.from({ length: data.consumeIntegralInRange(0, 5) }, rect);
    const share = coveredShare(area, windows);
    const text = JSON.stringify({ area, windows });
    check(share >= 0 && share <= 1, `coveredShare(${text}) = ${share}: outside 0..1`);
    check(coveredShare(area, [...windows, rect()]) >= share, `coveredShare(${text}): a window lowered it`);
    check(coveredShare(area, [...windows, area]) === 1, `coveredShare(${text}): not 1 under a window of the same size`);
}

const TARGETS = [checkTime, checkPercent, checkWave, checkBands, checkCover];

module.exports.fuzz = bytes => {
    const data = new FuzzedDataProvider(bytes);
    data.pickValue(TARGETS)(data);
};
