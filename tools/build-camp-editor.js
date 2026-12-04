// Rebuilds tools/camp-editor.html from the game: loads ../index.html in headless Chromium, reads the camp's
// footprints (room pods, hub buildings, car park...) and the current CAMP_LAYOUT, and bakes them into the editor page.
// Run after changing the camp in index.html:   node tools/build-camp-editor.js
const fs = require('fs'), path = require('path'), { chromium } = require('playwright');
(async () => {
  const root = path.join(__dirname, '..'), b = await chromium.launch(), pg = await b.newPage();
  await pg.goto('file://' + path.join(root, 'index.html')); await pg.waitForTimeout(300);
  const data = await pg.evaluate(() => {
    const r = (x, y, w, h, c) => [Math.round(x * 10) / 10, Math.round(y * 10) / 10, Math.round(w * 10) / 10, Math.round(h * 10) / 10, c];
    const fixed = [];   // ground that never moves: walkways, roads, bus stop, garden beds, crew bus
    for (const x of [30, 225, 420, 617]) fixed.push(r(x - 6, 270, 12, x === 617 ? 480 : 1190, '#d4a58c'));
    for (const y of POD_ROWS.slice(1)) fixed.push(r(-150, y - 30, 780, 10, '#d4a58c'));
    fixed.push(r(-150, 1450, 780, 10, '#d4a58c'), r(540, 1450, 10, 280, '#d4a58c'), r(BIG_PARK.x1, 950, CAMP_W - BIG_PARK.x1, 60, '#8f7a5e'));
    for (const [x0, y0, x1, y1] of CAMP_DIRT) fixed.push(r(x0, y0, x1 - x0, y1 - y0, '#b9845a'));
    fixed.push(r(BUS_STOP.x0, BUS_STOP.y0, BUS_STOP.x1 - BUS_STOP.x0, BUS_STOP.y1 - BUS_STOP.y0, '#c9b59a'));
    for (const [x0, y0, w, h] of [[624, 760, 12, 225], [883, 830, 10, 300]]) fixed.push(r(x0, y0, w, h, '#3b2c22'));
    fixed.push(r(540, 1774, 120, 26, '#f2f2f2'));
    const groups = CAMP_GROUPS.map(g => {
      const sh = [];
      if (g.kind === 'pod') {
        const p = CAMP_PODS[+g.id.slice(3)];
        sh.push(r(p.x + POD_SIDE, p.y, POD_W - 2 * POD_SIDE, POD_H - POD_BOT, '#b4552f'), r(p.x + POD_SIDE + 20, p.y + 6, POD_W - 2 * POD_SIDE - 40, POD_H - POD_BOT - 12, '#5f9a3e'));
        for (const w of CAMP_WINGS) if (w.x >= g.x && w.x < g.x + g.w && w.y >= g.y && w.y < g.y + g.h) sh.push(r(w.x, w.y, w.w, w.h, w.special ? '#c9bd98' : '#e4d9bb'));
      } else if (g.kind === 'park') {
        sh.push(r(g.x, g.y, g.w, g.h, g.col)); for (const u of BP_UTES) sh.push(r(u.x - 20, u.y - 9, 40, 18, '#eef0f0'));
        if (AMB) sh.push(r(AMB.x - 30, AMB.y - 12, 60, 24, '#f2d400')); sh.push(r(MY_BAY.x - 20, MY_BAY.y - 9, 40, 18, '#ffb347'));
      } else if (g.kind === 'court') {
        sh.push(r(g.x, g.y, g.w, g.h, '#8f7a5e'), r(778, 1318, 94, 174, '#7a4a3a'), r(778, 1404, 94, 2, '#fff'));
      } else if (g.kind === 'lawn') {
        sh.push(r(g.x, g.y, g.w, g.h, '#b4552f'), r(640, 998, 140, 90, g.col)); for (const [fx, fy] of HUB_FLAGS) sh.push(r(fx - 2, fy - 2, 4, 4, '#fff'));
        sh.push(r(HUB_ROCK.x - 6, HUB_ROCK.y - 5, 12, 10, '#8d9196'), r(662, 1032, 16, 16, '#4f7a3a'));
      } else if (g.kind === 'mess') {
        sh.push(r(g.x, g.y, g.w, g.h, '#bdb6a6'), r(g.x, g.y, g.w, 4, g.col)); for (const [tx, ty] of MESS_SMALL) sh.push(r(tx - 10, ty - 10, 20, 20, '#a06a3e'));
        sh.push(r(MESS_BIG.x - 8, MESS_BIG.y - MESS_BIG.len / 2, 16, MESS_BIG.len, '#a06a3e'));
      } else sh.push(r(g.x, g.y, g.w, g.h, '#d2cfc6'), r(g.x, g.y, g.w, Math.min(g.h, 6), g.col));
      // doors in yellow on the inside of their wall, so you can see which way a building opens
      const door = (d, len = 24) => { const t = 5; sh.push(d.ny ? r(d.x - len / 2, d.ny > 0 ? d.y - t : d.y, len, t, '#ffd23a') : r(d.nx > 0 ? d.x - t : d.x, d.y - len / 2, t, len, '#ffd23a')); };
      if (g.id === 'office') door(OFFICE_DOOR); if (g.id === 'shop') door(SHOP_DOOR); if (g.id === 'gym') door(GYM_DOOR);
      if (g.id === 'kitchen') door({ x: KITCHEN_DOOR.x, y: KITCHEN_DOOR.y, nx: -1, ny: 0 }, 30);
      if (g.kind === 'pod') for (const d of CAMP_DOORS) if (d.x >= g.x && d.x <= g.x + g.w && d.y >= g.y && d.y <= g.y + g.h) door(d, 6);
      const label = g.kind === 'pod' ? g.name.replace(/^Rooms (\D+)\d+.*$/, '$1 block') : g.name;
      return { id: g.id, name: g.name, label, x: g.x, y: g.y, w: g.w, h: g.h, shapes: sh };
    });
    return { x0: CAMP_X0, x1: CAMP_W, h: CAMP_H, fixed, groups, layout: CAMP_LAYOUT };
  });
  await b.close();
  const tpl = fs.readFileSync(path.join(__dirname, 'camp-editor.template.html'), 'utf8');
  fs.writeFileSync(path.join(__dirname, 'camp-editor.html'), tpl.replace('/*__CAMP_DATA__*/null', JSON.stringify(data)));
  console.log(`camp-editor.html: ${data.groups.length} movable groups, ${Object.keys(data.layout).length} moved in the current layout`);
})();
