// Dijkstra vs A* on the real roads of any city. No packages needed: Node 18 or newer.
//
//   node astar.mjs                                    # the Jaipur run from the video
//   node astar.mjs "<start lat,lon>" "<home lat,lon>" # your own city
//
// Roads come from OpenStreetMap (Overpass API). Both searches find the shortest route by distance,
// and the script counts how many junctions each one had to check before it reached home.

const START = parse(process.argv[2] ?? '26.9095703,75.7391732'); // Vaishali Nagar, Jaipur
const HOME = parse(process.argv[3] ?? '26.866803,75.761719');    // Mansarovar, Jaipur

function parse(s) {
  const [lat, lon] = s.split(',').map(Number);
  if (!Number.isFinite(lat) || !Number.isFinite(lon)) throw new Error(`Not a "lat,lon" pair: ${s}`);
  return { lat, lon };
}

// ---- 1. Download the drivable roads in a box around both points (plus 3 km of margin) ----
const PAD = 0.03; // about 3 km
const box = [
  Math.min(START.lat, HOME.lat) - PAD, Math.min(START.lon, HOME.lon) - PAD,
  Math.max(START.lat, HOME.lat) + PAD, Math.max(START.lon, HOME.lon) + PAD,
].join(',');
const ROADS = 'motorway|trunk|primary|secondary|tertiary|unclassified|residential|living_street|motorway_link|trunk_link|primary_link|secondary_link|tertiary_link';
const query = `[out:json][timeout:120];way["highway"~"^(${ROADS})$"](${box});out geom;`;

console.log('Downloading roads from OpenStreetMap...');
const res = await fetch('https://overpass-api.de/api/interpreter', {
  method: 'POST',
  headers: { 'Content-Type': 'application/x-www-form-urlencoded', 'User-Agent': 'astar-on-your-city (codewithashok-kit)' },
  body: 'data=' + encodeURIComponent(query),
});
const text = await res.text();
if (!res.ok || !text.startsWith('{')) throw new Error(`Overpass is busy (HTTP ${res.status}). Wait a minute and try again.`);
const ways = JSON.parse(text).elements.filter((e) => e.type === 'way' && e.geometry);

// ---- 2. Build the graph: every road point is a node, every stretch between two points is an edge ----
// Positions are in metres around HOME (flat-earth approximation, fine for one city).
const KX = 111320 * Math.cos((HOME.lat * Math.PI) / 180), KY = 110540;
const pos = new Map();   // node id -> [x, y]
const uses = new Map();  // node id -> how many roads touch it (3 or more = a junction)
const adj = new Map();   // node id -> [{ to, m }]

for (const w of ways) {
  w.nodes.forEach((id, i) => {
    const g = w.geometry[i];
    if (!pos.has(id)) pos.set(id, [(g.lon - HOME.lon) * KX, (g.lat - HOME.lat) * KY]);
    uses.set(id, (uses.get(id) || 0) + (i === 0 || i === w.nodes.length - 1 ? 1 : 2));
  });
  const oneway = ['yes', 'true', '1'].includes(w.tags.oneway) || w.tags.junction === 'roundabout';
  for (let i = 1; i < w.nodes.length; i++) {
    let a = w.nodes[i - 1], b = w.nodes[i];
    if (w.tags.oneway === '-1') [a, b] = [b, a];
    const m = dist(a, b);
    link(a, b, m);
    if (!oneway && w.tags.oneway !== '-1') link(b, a, m);
  }
}
function dist(a, b) { const [x1, y1] = pos.get(a), [x2, y2] = pos.get(b); return Math.hypot(x2 - x1, y2 - y1); }
function link(a, b, m) { if (!adj.has(a)) adj.set(a, []); adj.get(a).push({ to: b, m }); }
const isJunction = (id) => (uses.get(id) || 0) >= 3;

// Snap the two points to the nearest road node.
function nearest({ lat, lon }) {
  const px = (lon - HOME.lon) * KX, py = (lat - HOME.lat) * KY;
  let best = null, bd = Infinity;
  for (const [id, [x, y]] of pos) {
    if (!adj.has(id)) continue;
    const d = Math.hypot(x - px, y - py);
    if (d < bd) { bd = d; best = id; }
  }
  return best;
}
const start = nearest(START), home = nearest(HOME);

// ---- 3. One search loop. The only difference between the two is the guess ----
// Dijkstra: priority = distance so far.
// A*:       priority = distance so far + straight-line distance to home (the heuristic).
// A straight line is never longer than the real road, so A* still finds the true shortest route.
function search(guess) {
  const g = new Map([[start, 0]]);
  const done = new Set();
  const heap = new MinHeap();
  heap.push(guess(start), start);
  while (heap.size) {
    const u = heap.pop();
    if (done.has(u)) continue;
    done.add(u);
    if (u === home) break;
    for (const { to, m } of adj.get(u) || []) {
      const nd = g.get(u) + m;
      if (nd < (g.get(to) ?? Infinity)) { g.set(to, nd); heap.push(nd + guess(to), to); }
    }
  }
  return { km: g.get(home) / 1000, junctions: [...done].filter(isJunction).length };
}

class MinHeap {
  a = [];
  get size() { return this.a.length; }
  push(k, v) {
    const a = this.a; a.push([k, v]);
    let i = a.length - 1;
    while (i > 0) { const p = (i - 1) >> 1; if (a[p][0] <= a[i][0]) break; [a[p], a[i]] = [a[i], a[p]]; i = p; }
  }
  pop() {
    const a = this.a, top = a[0], last = a.pop();
    if (a.length) {
      a[0] = last;
      for (let i = 0; ;) {
        const l = 2 * i + 1, r = l + 1; let m = i;
        if (l < a.length && a[l][0] < a[m][0]) m = l;
        if (r < a.length && a[r][0] < a[m][0]) m = r;
        if (m === i) break;
        [a[m], a[i]] = [a[i], a[m]]; i = m;
      }
    }
    return top[1];
  }
}

const straightLine = (id) => dist(id, home);
const dijkstra = search(() => 0);
const astar = search(straightLine);

// ---- 4. Results ----
const total = [...pos.keys()].filter(isJunction).length;
console.log(`\nRoads loaded: ${ways.length.toLocaleString()} roads, ${total.toLocaleString()} junctions\n`);
console.log(`Dijkstra checked ${dijkstra.junctions.toLocaleString().padStart(7)} junctions   route ${dijkstra.km.toFixed(2)} km`);
console.log(`A*       checked ${astar.junctions.toLocaleString().padStart(7)} junctions   route ${astar.km.toFixed(2)} km`);
console.log(`\nSame route. A* checked ${(dijkstra.junctions / astar.junctions).toFixed(1)}x fewer junctions.`);
