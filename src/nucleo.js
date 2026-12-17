/* ══ VinIA · núcleo. Lógica pura y determinista por semilla: sin interfaz y sin red. Se prueba en Node.
   La misma función que corrige al estudiante vuelve a corregir en el panel del profesorado. ══ */
const _il = () => ({es: 0, en: 1, pt: 2}[LANG] ?? 0);
const T = (...a) => a[_il()] ?? a[0];        // T('español', 'English', 'português')
const L = a => a[_il()] ?? a[0];
const num = (x, d = 2) => (Math.abs(x) < 5e-10 ? 0 : x).toLocaleString(locale(), {maximumFractionDigits: d, useGrouping: Math.abs(x) >= 10000}).replace('-', '−');
function hashSem(s) { let h = 2166136261; for (const c of String(s)) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619); } h ^= h >>> 15; h = Math.imul(h, 2246822507); return (h ^ (h >>> 13)) >>> 0; }
function azar(semilla) {   // mulberry32
  let a = hashSem(semilla);
  const u = () => { a = (a + 0x6D2B79F5) | 0; let x = Math.imul(a ^ (a >>> 15), 1 | a); x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x; return ((x ^ (x >>> 14)) >>> 0) / 4294967296; };
  return {u, ent: (a, b) => a + Math.floor(u() * (b - a + 1)), de: l => l[Math.floor(u() * l.length)]};
}
const baraja = (n, sem) => { const r = azar(sem), a = Array.from({length: n}, (_, i) => i); for (let i = n - 1; i > 0; i--) { const j = r.ent(0, i); [a[i], a[j]] = [a[j], a[i]]; } return a; };
/* número escrito por una persona: coma o punto decimal, signo menos tipográfico y separadores de millar */
const _limpia = s => String(s ?? '').trim().replace(/[\s\u00a0]/g, '').replace(/[−–]/g, '-');
function numero(s) { s = _limpia(s); const m = s.match(/^([-+]?[1-9]\d{0,2})(([.,])\d{3}(?:\3\d{3})+|([.,])\d{3}(?=(?!\4)[.,]))([.,]\d+)?$/); if (m) return parseFloat(m[1] + m[2].replace(/[.,]/g, '') + (m[5] || '').replace(',', '.')); s = s.replace(',', '.'); return /^[-+]?\d*\.?\d+$/.test(s) ? parseFloat(s) : NaN; }

/* ══ ATLAS: acceso a los datos y preguntas que el código genera a partir de ellos ══ */
const zona = id => ZONAS.find(z => z.id === id), vino = id => VINOS.find(v => v.id === id);
const aromaN = k => AROMAS[k][1 + _il()] ?? AROMAS[k][1];
const colorN = k => COLOR[k][1 + _il()] ?? COLOR[k][1];
const nomZ = z => L(z.n), uvasZ = z => z.uv.map(u => UVAS[u].n);
const llTxt = ll => `${num(Math.abs(ll[0]), 1)}° ${ll[0] >= 0 ? 'N' : 'S'}, ${num(Math.abs(ll[1]), 1)}° ${ll[1] >= 0 ? T('E', 'E', 'E') : T('O', 'W', 'O')}`;
const NORM = s => String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
/* ids: «g.uva.bor» (uva característica) y «g.sub.bor» (a qué zona pertenece una subzona). Los distractores nunca figuran en la ficha de la zona */
const _tres = f => [0, 1, 2].map(f);
function itemAtlas(id) {
  const [, t, zid] = id.split('.'), z = zona(zid), r = azar(id); if (!z) return null;
  if (t === 'uva') {
    const p = z.uv[0], o = Object.keys(UVAS).filter(u => UVAS[u].c === UVAS[p].c && !z.uv.includes(u) && !z.tb.includes(u)), b = baraja(o.length, id).slice(0, 3).map(i => o[i]);
    return {id, u: z.u, q: [`¿Cuál de estas uvas es característica de ${z.n[0]}?`, `Which of these grapes is characteristic of ${z.n[1]}?`, `Qual destas castas é característica de ${z.n[2]}?`], o: [p, ...b].map(u => _tres(() => UVAS[u].n)), x: _tres(i => ['En la ficha de la zona figuran: ', 'The zone’s entry lists: ', 'Na ficha da zona figuram: '][i] + uvasZ(z).join(', ') + '.')};
  }
  if (t === 'sub') {
    const s = r.de(z.sub), l = ZONAS.filter(y => y.m === z.m && y.id !== z.id), b = baraja(l.length, id).slice(0, 3).map(i => l[i]);
    return {id, u: z.u, q: [`¿A qué zona pertenece ${s}?`, `Which zone does ${s} belong to?`, `A que zona pertence ${s}?`], o: [z, ...b].map(y => y.n), x: _tres(i => `${s} ${['está en', 'is in', 'fica em'][i]} ${z.n[i]} (${PAISES[z.p].n[i]}). ${z.k[i]}`)};
  }
  return null;
}
/* sin preguntas triviales: se omiten las subzonas cuyo nombre contiene el de la zona */
const ATLAS = ZONAS.flatMap(z => ['g.uva.' + z.id, 'g.sub.' + z.id]).filter(id => { const i = itemAtlas(id); return !i.o.some(o => NORM(i.q[0]).split(NORM(o[0])).length > (id.includes('.uva.') ? 99 : 1)); });
const itemDe = id => String(id).startsWith('g.') ? (ATLAS.includes(id) ? itemAtlas(id) : null) : BANCO.find(x => x.id === id);
const POOL = [...BANCO.map(x => ({id: x.id, u: x.u})), ...ATLAS.map(id => ({id, u: zona(id.split('.')[2]).u}))];

/* ══ CATA A CIEGAS. La variante sale de la semilla: mismas opciones y mismo grado alcohólico al corregir de nuevo ══ */
const PUNTOS = {u: 4, z: 3, c: 2, p: 1}, APTO = 7;
function cata(id, sem) {
  const v = vino(id), r = azar('cata|' + id + '|' + sem), al = v.al[0] + Math.round(r.u() * (v.al[1] - v.al[0]) * 2) / 2, tinto = UVAS[v.uv].c === 't', conTa = tinto || v.ta > 0;
  const us = [v.uv, ...v.ou], zs = [v.z, ...v.oz], ba = (l, s) => baraja(l.length, 'cata|' + id + '|' + sem + '|' + s).map(i => l[i]);
  /* pistas por fase: cada una es una clave que también sirve como «prueba» de la deducción */
  const fases = [['col'], [...v.ar], conTa ? ['ac', 'ta'] : ['ac'], ['al', 'du']];
  return {v, al, conTa, uvas: ba(us, 'u'), zonas: ba(zs, 'z'), fases, cl: zona(v.z).cl};
}
function notaCata(id, sem, r) {
  const c = cata(id, sem), o = r || {}, vis = c.fases.slice(0, Math.max(1, Math.min(4, +o.n || 1))).flat(), ok = {u: o.u === c.v.uv, z: o.z === c.v.z, c: o.c === c.cl, p: vis.includes(o.p) && c.v.ev.includes(o.p)};
  return {ok, total: Object.keys(PUNTOS).reduce((s, k) => s + (ok[k] ? PUNTOS[k] : 0), 0)};
}
/* por qué no encaja otra uva: compara su perfil habitual con lo que hay en la copa */
function descarta(id, sem, otra) {
  const c = cata(id, sem), v = c.v, u = UVAS[otra], d = [];
  const EJ = {ac: ['acidez', 'acidity', 'acidez'], ta: ['tanino', 'tannin', 'tanino'], cu: ['cuerpo', 'body', 'corpo']};
  for (const k of c.conTa ? ['ac', 'ta', 'cu'] : ['ac', 'cu']) { const x = u[k] - v[k]; if (Math.abs(x) >= 2) d.push(x > 0 ? T(`más ${EJ[k][0]}`, `more ${EJ[k][1]}`, `mais ${EJ[k][2]}`) : T(`menos ${EJ[k][0]}`, `less ${EJ[k][1]}`, `menos ${EJ[k][2]}`)); }
  return {dif: d, faltan: v.ar.filter(a => !u.ar.includes(a) && UVAS[v.uv].ar.includes(a)), propios: u.ar.filter(a => !v.ar.includes(a)).slice(0, 2)};
}

/* ══ SIMULACRO: 30 preguntas de la guía (9 del banco y 6 del atlas por unidad). Cada 4 fallos restan 1 acierto ══ */
function examen(sem) {
  const l = UNIDADES.flatMap(u => [[BANCO.filter(x => x.u === u.u).map(x => x.id), 9], [ATLAS.filter(i => itemDe(i).u === u.u), 6]].flatMap(([p, n], k) => baraja(p.length, sem + '|' + u.u + k).slice(0, n).map(i => p[i])));
  return baraja(l.length, sem + '|o').map(i => l[i]);
}
const blanco = r => r === undefined || r === null || r === '';
function notaExamen(sem, r) {
  const n = {ok: 0, mal: 0, bl: 0}; examen(sem).forEach((_, i) => n[blanco(r[i]) ? 'bl' : r[i] === 0 ? 'ok' : 'mal']++);
  return {...n, total: Math.max(0, (n.ok - n.mal / GUIA.examen.resta) / GUIA.examen.n * 10)};
}

/* ══ NOTA SEGÚN LA GUÍA: media ponderada solo si cada apartado llega a 5 ══ */
const notaFicha = f => (f[0] * GUIA.ficha.cata + f[1] * GUIA.ficha.bodega + f[2] * GUIA.ficha.zona) / 100;
function notaGuia(n) {
  const ks = Object.keys(GUIA.pesos), falla = ks.filter(k => n[k] < GUIA.minimo);
  return {media: ks.reduce((s, k) => s + n[k] * GUIA.pesos[k], 0) / 100, falla, pasa: !falla.length};
}

/* ══ FICHA DE CATA Y TRABAJOS: el código revisa que esté todo y avisa de lo que no cuadra. No puntúa ══ */
const CF = ['vino', 'ano', 'uva', 'col', 'int', 'ar', 'du', 'ac', 'cu', 'alc', 'per', 'con'];   // apartados de la cata propiamente dicha
const palabras = s => (String(s || '').trim().match(/\S+/g) || []).length;
const fuentes = s => String(s || '').split('\n').map(x => x.trim()).filter(x => x.length > 5);
const fuenteFloja = x => !/(https?:\/\/|doi|10\.\d{4,}|\b(1[89]|20)\d{2}\b)/i.test(x);
const MINP = 40;
function revisaFicha(f) {
  const tinto = f.col && COLOR[f.col] ? COLOR[f.col][0] === 't' : null, falta = CF.filter(k => k === 'ar' ? !(f.ar || []).length : !String(f[k] ?? '').trim()); if (tinto && !f.ta) falta.push('ta');
  const tot = CF.length + (tinto ? 1 : 0), fu = fuentes(f.fu), z = zona(f.z), av = [];
  if (z) {
    const p = UVAS[Object.keys(UVAS).find(u => NORM(f.uva).split(' ').some(w => w.length > 3 && NORM(UVAS[u].n).split(' ').includes(w)))];
    if (p && !z.uv.some(u => UVAS[u] === p)) av.push(['uvaz', p.n]);
    if (p) for (const k of ['ac', 'ta', 'cu']) if (f[k] && (k !== 'ta' || p.c === 't') && Math.abs(+f[k] - p[k]) >= 2) av.push(['perfil', {k, n: p.n, d: +f[k] - p[k]}]);
    if (p && tinto === true && p.c === 'b') av.push(['color', p.n]);
  }
  if (tinto === false && +f.ta >= 3) av.push(['tab']);
  const a = parseFloat(String(f.alc || '').replace(',', '.')); if (f.alc && !(a >= 4 && a <= 23)) av.push(['alc']);
  if ((f.ar || []).some(x => AROMAS[x] && AROMAS[x][0] === 'de')) av.push(['def']);
  return {p: {cata: (tot - falta.length) / tot, bodega: Math.min(1, palabras(f.bt) / MINP), zona: Math.min(1, palabras(f.zt) / MINP)}, falta, fu, av};
}
const SEC = ['geo', 'his', 'act', 'uva', 'vin', 'bod', 'cal', 'fut'];   // los ocho apartados que pide la guía (p. 7)
/* la guía no admite zonas genéricas: «Deben ser zonas dentro de zonas» */
function tipoSub(s) {
  const n = NORM(s); if (!n) return {t: ''};
  if (Object.values(PAISES).some(p => p.n.some(x => NORM(x) === n))) return {t: 'pais'};
  const g = ZONAS.find(z => z.n.some(x => NORM(x) === n || NORM(x.replace(/\(.*\)/, '')) === n)); if (g) return {t: 'gen', z: g};
  const d = ZONAS.find(z => z.sub.some(x => NORM(x) === n)); return d ? {t: 'ok', z: d} : {t: 'no'};
}
function revisaTrabajo(w) { const fu = fuentes(w.fu); return {tipo: tipoSub(w.sz), falta: SEC.filter(k => palabras(w[k]) < 25), con: palabras(w.con) >= 25, fu, flojas: fu.filter(fuenteFloja)}; }
const MAXP = 50;   // palabras que se dicen con calma en 20 segundos (unas 150 por minuto)

/* ══ dominio, repaso espaciado y elección de la siguiente actividad: mismos eventos → misma ruta ══ */
const DIA = 864e5;
function dominio(ev, ahora) {
  const o = {}; for (const e of ev) { if (!e.u) continue; const u = o[e.u] || (o[e.u] = {p: .3, n: 0, t: 0}); u.p += (u.n > 2 ? .2 : .3) * ((e.ok ? 1 : 0) - u.p); u.n++; u.t = e.t; }
  for (const k in o) { const u = o[k]; u.act = .3 + (u.p - .3) * Math.exp(-Math.max(0, ahora - u.t) / DIA / (4 + 3 * u.n)); } return o;
}
const INTERV = [0, 1, 3, 7, 16, 35];
function repasa(st, ok, ahora) { const b = ok ? Math.min(5, ((st && st.b) || 0) + 1) : 0; return {b, prox: ahora + (ok ? INTERV[b] * DIA : 6e5), n: ((st && st.n) || 0) + 1}; }
function elige(pool, est, ev, ahora) {
  const dom = dominio(ev, ahora), ult = ev.filter(e => pool.some(x => x.id === e.id)).slice(-1)[0], rec = new Set(ev.slice(-5).map(e => e.id));
  const venc = pool.filter(x => est[x.id] && est[x.id].prox <= ahora && !rec.has(x.id)).sort((a, b) => est[a.id].prox - est[b.id].prox);
  if (venc.length) return {x: venc.find(v => !ult || v.u !== ult.u) || venc[0], por: 'repaso'};
  let us = [...new Set(pool.map(x => x.u))].map(u => ({u, d: dom[u] ? dom[u].act : 0, n: dom[u] ? dom[u].n : 0})).sort((a, b) => a.d - b.d || a.n - b.n || a.u - b.u);
  if (ult && us.length > 1 && us[0].u === ult.u) us = [us[1], us[0], ...us.slice(2)];
  for (const c of us) { const l = pool.filter(x => x.u === c.u && !rec.has(x.id)).sort((a, b) => ((est[a.id] || {n: 0}).n - (est[b.id] || {n: 0}).n) || hashSem(a.id + ev.length) - hashSem(b.id + ev.length)); if (l.length) return {x: l[0], por: !c.n ? 'nueva' : 'flojo'}; }
  return {x: pool[0], por: 'flojo'};
}

/* ══ registro de actividad encadenado: permite ver si alguien editó una copia. Es una señal, no una prueba ══ */
const huella = (prev, e) => sha256js(new TextEncoder().encode(prev + canon({...e, h: undefined}))).slice(0, 16);
function anade(ev, e) { const x = {...e}; x.h = huella(ev.length ? ev[ev.length - 1].h : APP, x); ev.push(x); return x; }
const cadenaOk = ev => { let p = APP; for (const e of ev) { if (huella(p, e) !== e.h) return false; p = e.h; } return true; };

/* ══ EVALUACIÓN DE UNA ENTREGA ══ */
/* vuelve a corregir una respuesta desde cero; null si no se reconoce */
function recorrige(e) {
  try {
    if (e.k === 't') return itemDe(e.id) ? e.r === 0 : null;
    if (e.k === 'm') return zona(e.id) ? e.r === e.id : null;
    if (e.k === 'c') return vino(e.id) ? notaCata(e.id, e.sem, e.r).total >= APTO : null;
    if (e.k === 'x') return notaExamen(e.sem, e.r || {}).total;
  } catch {} return null;
}
const PARTES = ['t', 'm', 'c', 'x', 'f', 's'];
const CRIT0 = {w: {t: 25, m: 15, c: 35, x: 25, f: 0, s: 0}, objT: 15, objM: 12, objC: 6};
/* Nota propuesta, transparente y reproducible (0-10 en cada parte), con objetivos por unidad:
   test, mapa y cata: elementos cuya última respuesta es correcta / objetivo · simulacro: el mejor · fichas y trabajos: solo si el docente los puntúa, con los criterios de la guía */
function evalua(ent, crit = CRIT0, rub = null) {
  const ev = ent.eventos || [], vistas = new Set(), val = []; let dif = 0, rep = 0, desc = 0, ia = 0;
  for (const e of ev) {
    if (e.k === 'i') { ia++; continue; }
    const ok = recorrige(e); if (ok === null) { desc++; continue; }
    if (e.k === 'x' ? Math.abs((e.ok ?? 0) - ok) > 1e-6 : !!e.ok !== ok) dif++;
    if (e.k === 'c' || e.k === 'x') { const c = e.k + e.id + e.sem; if (vistas.has(c)) { rep++; continue; } vistas.add(c); }
    val.push({...e, ok, u: e.k === 'x' ? undefined : e.k === 't' ? itemDe(e.id).u : e.k === 'm' ? zona(e.id).u : vino(e.id).u});
  }
  const ult = {t: {}, m: {}, c: {}}; val.forEach(e => { if (ult[e.k]) ult[e.k][e.id] = e; });
  const hechos = (k, u) => Object.values(ult[k]).filter(e => e.ok && e.u === u).length, med = a => a.reduce((s, x) => s + x, 0) / a.length;
  const obj = {t: crit.objT, m: crit.objM, c: crit.objC}, pU = Object.fromEntries(['t', 'm', 'c'].map(k => [k, UNIDADES.map(u => ({n: hechos(k, u.u), p: Math.min(1, hechos(k, u.u) / obj[k])}))]));
  const xs = val.filter(e => e.k === 'x'), lleno = r => r && r.every(x => x !== null && x !== undefined), R = rub || {};
  const p = {t: med(pU.t.map(x => x.p)) * 10, m: med(pU.m.map(x => x.p)) * 10, c: med(pU.c.map(x => x.p)) * 10, x: xs.length ? Math.max(...xs.map(e => e.ok)) : 0, f: lleno(R.f) ? notaFicha(R.f) : null, s: lleno(R.s) ? R.s.reduce((s, x) => s + x, 0) : null};
  const ks = PARTES.filter(k => crit.w[k] > 0), W = ks.reduce((s, k) => s + crit.w[k], 0), falta = ks.some(k => p[k] === null), nota = W && !falta ? Math.round(ks.reduce((s, k) => s + crit.w[k] * p[k], 0) / W * 10) / 10 : null;
  const dias = new Set(val.map(e => new Date(e.t).toDateString())).size, mst = val.filter(e => e.k === 't' && e.ms).map(e => e.ms).sort((a, b) => a - b), med_ms = mst.length >= 10 ? mst[Math.floor(mst.length / 2)] : null;
  const av = []; if (dif) av.push(['dif', dif]); if (!cadenaOk(ev)) av.push(['cad']); if (rep) av.push(['rep', rep]); if (desc) av.push(['desc', desc]); if (med_ms !== null && med_ms < 4000) av.push(['rap', Math.round(med_ms / 100) / 10]); if (val.length >= 30 && dias === 1) av.push(['dia']); if (val.some((e, i) => i && e.t < val[i - 1].t - 6e4)) av.push(['rel']); if (ent.banco && ent.banco !== VBANCO()) av.push(['ver']);
  return {p, nota, falta, pU, xs, val, dias, av, ult, ia};
}
/* versión del contenido: si cambian preguntas, zonas o vinos, el panel avisa de que la entrega se hizo con otros */
let _vb; const VBANCO = () => _vb || (_vb = hashSem(canon([BANCO, ZONAS, VINOS, UVAS])).toString(36));
