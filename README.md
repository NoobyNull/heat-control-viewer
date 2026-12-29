# Heat Control 3D viewer

3D model, interactive panel and demonstration for a two-zone heater pad controller (Rev A), shown at https://heat-control.myminiapp.dev. Same pattern as seamer2-viewer.

| File | What it is |
|---|---|
| `index.html` | The page: three.js viewer, interactive mode (`#interactive`, `#interactive-4`), demonstration (`#demo`, `#demo-4`) |
| `sim.js` | Front panel, control and heater pad simulation |
| `four.js`, `control.wasm` | One to four chained boxes on heater strips. The wasm is the controller's own control and link code, compiled with a strip simulation |
| `model.dat`, `scene.json` | The model: gzipped mesh stream, and part names, groups, colors and positions |
| `board.jpg` | Copper and silkscreen artwork for the circuit board |
| `bake/` | Scripts that made the model from the enclosure (CadQuery) and KiCad board. They need the board project beside them and still hold local paths |

**Changing the model:** run `bake/bake.py <output folder>` and merge the new `model.dat` and `scene.json` to `main`. The live page picks up the newest commit.

**Changing the page:** publish `index.html`, `sim.js` and `four.js` to the site `heat-control` again, with `cdn.jsdelivr.net` and `api.github.com` as its allowed hosts.

**Local preview:** `base64 -w0 model.dat > model.txt`, then `python3 -m http.server` and open http://localhost:8000.
