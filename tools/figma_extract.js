// Figma -> tools/figma/<frame-id>.json layer-tree extractor (run through the Figma MCP use_figma tool).
// Set FRAME_ID and MODE before running:  MODE 'hash' returns a hash of the canonical JSON (to spot changed frames),
// MODE 'kids' returns one hash per top-level layer, MODE 'path' returns the subtrees at PATHS[id] (lists of child indexes);
// MODE 'full' returns the JSON text in CHUNK-sized pieces (pass PART = 0, 1, 2 ... until done).
const r1 = v => Math.round(v * 10) / 10, r3 = v => Math.round(v * 1000) / 1000, r4 = v => Math.round(v * 10000) / 10000;
const fonts = new Set(); let masks = 0;
const mat = t => [[r3(t[0][0]), r3(t[0][1]), r1(t[0][2])], [r3(t[1][0]), r3(t[1][1]), r1(t[1][2])]];
function paint(p) {
  if (p.visible === false) return null;
  if (p.type === 'SOLID') return { t: 'SOLID', o: r3(p.opacity ?? 1), c: [r3(p.color.r), r3(p.color.g), r3(p.color.b)] };
  if (p.type === 'IMAGE') return { t: 'IMAGE', o: r3(p.opacity ?? 1), h: p.imageHash, sm: p.scaleMode,
    it: p.imageTransform ? p.imageTransform.map(r => r.map(r4)) : [[1, 0, 0], [0, 1, 0]], sf: r3(p.scalingFactor ?? 0.5) };
  if (p.type.startsWith('GRADIENT')) return { t: p.type, o: r3(p.opacity ?? 1), gt: p.gradientTransform.map(r => r.map(r3)),
    st: p.gradientStops.map(s => [r3(s.position), r3(s.color.r), r3(s.color.g), r3(s.color.b), r3(s.color.a)]) };
  return null;
}
const paints = a => Array.isArray(a) ? a.map(paint).filter(Boolean) : [];
function strokes(n, o) {
  const s = paints(n.strokes);
  if (!s.length) return;
  o.s = s; o.sw = typeof n.strokeWeight === 'number' ? n.strokeWeight : n.strokeTopWeight;
  if ('strokeTopWeight' in n) {   // per-side borders -> [top, right, bottom, left]
    const a = [n.strokeTopWeight, n.strokeRightWeight, n.strokeBottomWeight, n.strokeLeftWeight];
    if (a.some(v => v !== a[0])) o.sw = a;
  }
  o.sa = n.strokeAlign;
}
function vectorOnly(n) {
  if (n.type === 'TEXT') return false;
  if (Array.isArray(n.fills) && n.fills.some(p => p.type === 'IMAGE' && p.visible !== false)) return false;
  if (['VECTOR', 'BOOLEAN_OPERATION', 'STAR', 'LINE', 'POLYGON', 'TEXT_PATH'].includes(n.type)) return true;
  if (!('children' in n) || !n.children.length) return false;
  return n.children.filter(c => c.visible !== false).every(vectorOnly);
}
async function node(n, base, top) {
  if (n.visible === false) return null;
  if (n.isMask) masks++;
  if (top && n.type === 'INSTANCE' && (n.name === 'Header' || n.name === 'Footer'))
    return { n: n.name, w: r1(n.width), h: r1(n.height), m: mat(n.relativeTransform), k: n.name === 'Header' ? 'HDR' : 'FTR' };
  if (n.type === 'GROUP') {
    const kids = []; for (const c of n.children) { const k = await node(c, base, false); if (k) kids.push(k); }
    return { k: 'grp', n: n.name, kids };
  }
  if (vectorOnly(n) && !(n.type === 'FRAME' && n.clipsContent && n.children.length === 1) && n.type !== 'RECTANGLE' && n.type !== 'ELLIPSE') {
    const b = n.absoluteRenderBounds || n.absoluteBoundingBox;
    const svg = (await n.exportAsync({ format: 'SVG_STRING' })).replace(/\n/g, '');
    return { k: 'svg', n: n.name, x: r1(b.x - base[0]), y: r1(b.y - base[1]), w: r1(b.width), h: r1(b.height), svg, op: n.opacity };
  }
  if (n.type === 'TEXT') {
    const o = { n: n.name, w: r1(n.width), h: r1(n.height), m: mat(n.relativeTransform), k: 'text', ty: 'TEXT' };
    strokes(n, o);
    o.ah = n.textAlignHorizontal; o.av = n.textAlignVertical; o.ar = n.textAutoResize;
    o.seg = n.getStyledTextSegments(['fontName', 'fontWeight', 'fontSize', 'fills', 'lineHeight', 'letterSpacing', 'textDecoration']).map(s => {
      fonts.add(`${s.fontName.family}|${s.fontName.style}|${s.fontWeight}`);
      const lh = s.lineHeight.unit === 'PIXELS' ? r1(s.lineHeight.value) : s.lineHeight.unit === 'PERCENT' ? r1(s.fontSize * s.lineHeight.value / 100) : null;
      const ls = s.letterSpacing.unit === 'PIXELS' ? r1(s.letterSpacing.value) : r1(s.fontSize * s.letterSpacing.value / 100);
      const g = { c: s.characters, fam: s.fontName.family, sty: s.fontName.style, wt: s.fontWeight, fs: s.fontSize, f: paints(s.fills), lh, ls };
      if (s.textDecoration && s.textDecoration !== 'NONE') g.td = s.textDecoration;
      return g;
    });
    return o;
  }
  const o = { n: n.name, w: r1(n.width), h: r1(n.height), m: mat(n.relativeTransform), k: 'box', ty: n.type, f: paints(n.fills) };
  strokes(n, o);
  if (o.s && Array.isArray(n.dashPattern) && n.dashPattern.length) o.dash = n.dashPattern;
  if ('cornerRadius' in n && n.type !== 'ELLIPSE') {
    if (typeof n.cornerRadius === 'number') { if (n.cornerRadius) o.cr = r1(n.cornerRadius); }
    else o.cr = [n.topLeftRadius, n.topRightRadius, n.bottomRightRadius, n.bottomLeftRadius].map(r1);
  }
  const ef = (n.effects || []).filter(e => e.visible !== false && (e.type === 'DROP_SHADOW' || e.type === 'INNER_SHADOW')).map(e => {
    const x = { t: e.type, r: e.radius, c: [r3(e.color.r), r3(e.color.g), r3(e.color.b), r3(e.color.a)], off: [e.offset.x, e.offset.y] };
    if (e.spread) x.sp = e.spread; return x; });
  if (ef.length) o.ef = ef;
  if (n.clipsContent) o.clip = 1;
  if (n.type === 'ELLIPSE') o.ell = 1;
  if (n.opacity < 1) o.op = r3(n.opacity);
  if ('children' in n) {
    const at = n.absoluteTransform, nb = [at[0][2], at[1][2]];
    const kids = []; for (const c of n.children) { const k = await node(c, nb, false); if (k) kids.push(k); }
    o.kids = kids;
  }
  return o;
}
function canon(v) {
  if (Array.isArray(v)) return '[' + v.map(canon).join(',') + ']';
  if (v && typeof v === 'object') return '{' + Object.keys(v).sort().map(k => JSON.stringify(k) + ':' + canon(v[k])).join(',') + '}';
  return JSON.stringify(v);
}
const hash = s => { let h = 5381; for (let i = 0; i < s.length; i++) h = ((h * 33) ^ s.charCodeAt(i)) >>> 0; return h; };
const page = await figma.getNodeByIdAsync('0:1');
await figma.setCurrentPageAsync(page);
const out = {};
for (const id of FRAME_IDS) {
  const fr = await figma.getNodeByIdAsync(id);
  fonts.clear(); masks = 0;
  const at = fr.absoluteTransform;
  const root = { n: fr.name, w: r1(fr.width), h: r1(fr.height), m: [[1, 0, 0], [0, 1, 0]], k: 'box', ty: fr.type, f: paints(fr.fills) };
  if (fr.clipsContent) root.clip = 1;
  root.kids = [];   // top-level Header/Footer instances collapse to HDR/FTR
  for (const c of fr.children) { const k = await node(c, [at[0][2], at[1][2]], true); if (k) root.kids.push(k); }
  if (MODE === 'kids') { out[id] = root.kids.map(k => hash(canon(k))); continue; }
  if (MODE === 'path') { out[id] = (PATHS[id] || []).map(p => { let t = root; for (const i of p) t = t.kids[i]; return JSON.stringify(t); }); continue; }
  const doc = { root, fonts: MODE === 'hash' ? [...fonts].sort() : [...fonts], stats: { masks } };
  if (MODE === 'hash') out[id] = hash(canon(doc));
  else { const s = JSON.stringify(doc); out[id] = { len: s.length, part: s.slice(PART * CHUNK, (PART + 1) * CHUNK) }; }
}
return out;
