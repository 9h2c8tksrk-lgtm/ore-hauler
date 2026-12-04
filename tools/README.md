# Camp layout editor (not part of the live game)

Only `index.html` is deployed to GitHub Pages, so nothing in `tools/` goes live.

## Edit the layout
Open `tools/camp-editor.html` in a browser (double-click it; no server needed).
Drag buildings to move them, the ↻ knob to turn them, and the white squares to stretch them
(⟲/⟳ 90° and Normal size are in the footer). Yellow marks are doors. Your draft is kept in that browser until you export it.
Dashed outlines show where a building sits in the live game; red means two buildings overlap.

## Push a layout live
1. In the editor, click **Export layout** and copy the JSON.
2. Save it as `layout.json` and run `node tools/set-camp-layout.js layout.json`
   (this rewrites the `CAMP_LAYOUT` line in `index.html`).
3. Run `node tools/build-camp-editor.js` so the editor's "live" layout matches.
4. Commit, and merge to `main`. The Pages workflow deploys it.

If the camp itself changes in `index.html` (new buildings, moved originals), rerun
`node tools/build-camp-editor.js` to refresh the editor (needs Playwright).
