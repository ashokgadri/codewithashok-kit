# A* on your city

Dijkstra vs A* on the real roads of any city. Both find the same shortest route. A* checks far fewer junctions, because at every step it also asks: how far is home from here, in a straight line?

From the video: **"Same route home. Six times fewer junctions."** (YouTube and Instagram @ashokgadridev)

## Run it

You need Node 18 or newer. No packages to install.

```bash
node astar.mjs
```

That runs the Jaipur trip from the video (Vaishali Nagar to Mansarovar):

```
Dijkstra checked  12,780 junctions   route 6.47 km
A*       checked   1,985 junctions   route 6.47 km

Same route. A* checked 6.4x fewer junctions.
```

## Your own city

Pass a start and a home as `lat,lon` (right-click a place in Google Maps or OpenStreetMap to copy them):

```bash
node astar.mjs "19.0760,72.8777" "19.1136,72.8697"
```

Keep the two points within about 20 km of each other. The roads are downloaded live, so the counts can change a little when OpenStreetMap is edited.

## How it works

One search loop, two guesses:

| | Picks the next junction by |
| --- | --- |
| Dijkstra | distance travelled so far |
| A* | distance so far **+ straight-line distance to home** |

A straight line is never longer than the real road, so A* never skips the true shortest route. It just stops wasting time on roads that lead away from home.

## Credits

Road data (c) OpenStreetMap contributors, ODbL, via the Overpass API. Please don't run it in a loop: Overpass is a free, shared service.
