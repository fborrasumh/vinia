/* ══ Cifrado de las entregas (WebCrypto, sin librerías).
   · El docente crea una clase con contraseña: se genera un par de claves ECDH P-256. La privada se guarda cifrada (AES-GCM) con una clave
     derivada de la contraseña (PBKDF2-SHA-256, 600 000 iteraciones). La contraseña no se guarda en ningún sitio: si se pierde, no hay recuperación.
   · El estudiante recibe solo la clave pública. Su entrega se cifra con una clave nueva cada vez (ECDH efímero → HKDF → AES-GCM):
     ni él ni sus compañeros pueden abrir el fichero después. ══ */
const ITER = 600000, _te = new TextEncoder(), _td = new TextDecoder();
const b64 = b => { let s = ''; new Uint8Array(b).forEach(x => s += String.fromCharCode(x)); return btoa(s).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, ''); };
const deb64 = s => Uint8Array.from(atob(String(s).replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0));
const alea = n => crypto.getRandomValues(new Uint8Array(n));
const hayCripto = () => !!(window.crypto && crypto.subtle);
const EC = {name: 'ECDH', namedCurve: 'P-256'};
async function sella(k, obj, ad = '') { const iv = alea(12); return {iv: b64(iv), d: b64(await crypto.subtle.encrypt({name: 'AES-GCM', iv, additionalData: _te.encode(ad)}, k, _te.encode(JSON.stringify(obj))))}; }
async function abre(k, s, ad = '') { return JSON.parse(_td.decode(await crypto.subtle.decrypt({name: 'AES-GCM', iv: deb64(s.iv), additionalData: _te.encode(ad)}, k, deb64(s.d)))); }
async function claveDe(pass, sal, it = ITER) { const b = await crypto.subtle.importKey('raw', _te.encode(String(pass).normalize('NFKC')), 'PBKDF2', false, ['deriveKey']); return crypto.subtle.deriveKey({name: 'PBKDF2', hash: 'SHA-256', salt: sal, iterations: it}, b, {name: 'AES-GCM', length: 256}, false, ['encrypt', 'decrypt']); }
const idClase = async pub => b64(await crypto.subtle.digest('SHA-256', deb64(pub))).slice(0, 10);
async function creaClase(nombre, pass) {
  const par = await crypto.subtle.generateKey(EC, true, ['deriveBits']), pub = b64(await crypto.subtle.exportKey('raw', par.publicKey)), sec = {priv: await crypto.subtle.exportKey('jwk', par.privateKey), dk: b64(alea(32))}, id = await idClase(pub);
  return {formato: 'vinia-clase/1', id, nombre, pub, ...(await conPass(id, sec, pass))};
}
async function conPass(id, sec, pass) { const sal = alea(16); return {sal: b64(sal), it: ITER, sec: await sella(await claveDe(pass, sal), sec, id)}; }
/* devuelve las claves de sesión, solo en memoria; lanza un error si la contraseña no es correcta */
async function abreClase(c, pass) {
  const sec = await abre(await claveDe(pass, deb64(c.sal), c.it), c.sec, c.id);
  return {sec, priv: await crypto.subtle.importKey('jwk', sec.priv, EC, false, ['deriveBits']), dk: await crypto.subtle.importKey('raw', deb64(sec.dk), 'AES-GCM', false, ['encrypt', 'decrypt'])};
}
async function _comun(priv, pub, id, usos) { const z = await crypto.subtle.deriveBits({name: 'ECDH', public: pub}, priv, 256), h = await crypto.subtle.importKey('raw', z, 'HKDF', false, ['deriveKey']); return crypto.subtle.deriveKey({name: 'HKDF', hash: 'SHA-256', salt: new Uint8Array(0), info: _te.encode('vinia|' + id)}, h, {name: 'AES-GCM', length: 256}, false, usos); }
const _pub = p => crypto.subtle.importKey('raw', deb64(p), EC, false, []);
async function cifraEntrega(clase, obj) { const e = await crypto.subtle.generateKey(EC, false, ['deriveBits']), epk = b64(await crypto.subtle.exportKey('raw', e.publicKey)); return {formato: 'vinia-entrega/1', clase: clase.id, epk, ...(await sella(await _comun(e.privateKey, await _pub(clase.pub), clase.id, ['encrypt']), obj, clase.id + epk))}; }
async function descifraEntrega(ses, id, s) { return abre(await _comun(ses.priv, await _pub(s.epk), id, ['decrypt']), s, id + s.epk); }
/* ficha pública de la clase: va en un enlace o en un fichero. No contiene nada secreto */
const fichaDe = c => ({formato: 'vinia-ficha/1', id: c.id, nombre: c.nombre, pub: c.pub});
const URL_APP = () => /^https?:$/.test(location.protocol) ? location.origin + location.pathname : `https://fborrasumh.github.io/${APP}/`;
const enlaceDe = c => `${URL_APP()}#clase=${b64(_te.encode(JSON.stringify({n: c.nombre, p: c.pub})))}`;
async function leeFicha(o) {   // valida que la clave pública sea un punto de la curva y que el id le corresponda
  const pub = String(o.pub || o.p || ''), id = await idClase(pub); await _pub(pub); if (o.id && o.id !== id) throw new Error('id');
  return {id, nombre: String(o.nombre || o.n || '').slice(0, 80), pub};
}
