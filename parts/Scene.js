.pragma library

// Picks the arrangement of the player: "strip" is one row over a seekbar, "wide" has
// the album art beside the controls and "tall" has it above them.
function layoutFor(width, height) {
    if (height < 130)
        return "strip";
    if (width < 300 || (height >= 260 && width / height < 1.5))
        return "tall";
    return "wide";
}

// Returns how much of area the windows cover, from 0 to 1, by sampling a grid of
// points. All rectangles are {x, y, width, height} in the same coordinates.
function coveredShare(area, windows) {
    const steps = 12;
    let hits = 0;
    for (let i = 0; i < steps * steps; i++) {
        const x = area.x + ((i % steps) + 0.5) / steps * area.width;
        const y = area.y + (Math.floor(i / steps) + 0.5) / steps * area.height;
        if (windows.some(win => x >= win.x && x < win.x + win.width && y >= win.y && y < win.y + win.height))
            hits++;
    }
    return hits / (steps * steps);
}

// Reads the loudness (0 to 1) at a position (0 to 1) of a spectrum that has a few
// bands from 0 to 100, with a smooth step between neighbors.
function bandLevel(bands, position) {
    const level = index => Math.sqrt(Math.max(0, Math.min(100, Number(bands[index]) || 0)) / 100);
    if (!bands.length)
        return 0;
    const place = Math.max(0, Math.min(1, position)) * (bands.length - 1);
    const left = Math.floor(place);
    const right = Math.min(left + 1, bands.length - 1);
    const mix = (1 - Math.cos((place - left) * Math.PI)) / 2;
    return level(left) * (1 - mix) + level(right) * mix;
}

// Returns a number from 0 to 1 that looks random but is always the same for an index
// and a salt, so a particle keeps its place when the effect is rebuilt.
function scatter(index, salt) {
    const value = Math.sin(index * 12.9898 + salt * 78.233) * 43758.5453;
    return value - Math.floor(value);
}
