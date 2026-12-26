/* Works out what the person in front of the camera is doing. Runs on its own, so the game stays smooth.
   Pictures come in, a few numbers go out. Nothing is kept, and nothing can be sent: only the game's own files may be read. */
'use strict';
(() => { // keeps these names apart from the ones in vision_bundle.js
const mine = u => new URL(u && u.url || u, location.href).origin === location.origin, no = () => { throw Error('blocked'); };
const get = self.fetch.bind(self), load = self.importScripts.bind(self);
self.fetch = (u, o) => mine(u) && !(o && o.method && o.method !== 'GET') ? get(u, o) : Promise.reject(Error('blocked'));
self.importScripts = (...u) => u.every(mine) ? load(...u) : no();
{ const X = self.XMLHttpRequest, open = X.prototype.open; X.prototype.open = function (m, u, ...a) { return mine(u) && m === 'GET' ? open.call(this, m, u, ...a) : no(); }; }
self.WebSocket = self.EventSource = self.WebTransport = no; if (self.navigator.sendBeacon) self.navigator.sendBeacon = () => false;

// The tool asks for the same graphics extensions at every picture, and each question waits for the graphics chip. The answers never change, so remember them.
for (const C of [self.WebGL2RenderingContext, self.WebGLRenderingContext]) if (C) {
  const ask = C.prototype.getExtension, known = new WeakMap();
  C.prototype.getExtension = function (n) { let m = known.get(this); if (!m) known.set(this, m = {}); return n in m ? m[n] : m[n] = ask.call(this, n); };
}

// The game starts two of these, so the body and the face are worked out at the same time: job is 'body' or 'face'
let job = '', tool = null;
async function start() {
  self.exports = {}; self.module = { exports: self.exports }; importScripts('camera/vision_bundle.js');
  const V = self.module.exports.PoseLandmarker ? self.module.exports : self.exports, dir = new URL('camera/', location.href).href;
  const files = { wasmLoaderPath: dir + 'vision_wasm_internal.js', wasmBinaryPath: dir + 'vision_wasm_internal.wasm' };
  const o = f => ({ baseOptions: { modelAssetPath: dir + f, delegate: 'CPU' }, runningMode: 'VIDEO' });
  tool = job === 'body' ? await V.PoseLandmarker.createFromOptions(files, { ...o('pose.task'), numPoses: 1 }) : await V.FaceLandmarker.createFromOptions(files, { ...o('face.task'), numFaces: 1 });
}
// Everything is turned round like a mirror: R is the side on the right of the screen, which is the person's right
function lookBody(img, ts) {
  const a = img.width / img.height, r = {}, p = tool.detectForVideo(img, ts).landmarks[0];
  if (p) {
    const L = p[11], R = p[12], w = Math.hypot((L.x - R.x) * a, L.y - R.y);
    if (L.visibility > .5 && R.visibility > .5 && w > .03) {
      r.body = 1; r.w = w; r.x = 1 - (L.x + R.x) / 2; r.y = (L.y + R.y) / 2; r.lean = Math.atan2(L.y - R.y, (L.x - R.x) * a);
      // 0 is hanging down, 1.57 straight out, 3.14 straight up. null if the hand can't be seen
      const arm = (s, e, h, k) => { const q = h.visibility > .5 && h.y < 1.05 ? h : e.visibility > .6 && e.y < 1 ? e : null; return q && Math.atan2((q.x - s.x) * a * k, q.y - s.y); };
      r.armR = arm(R, p[14], p[16], -1); r.armL = arm(L, p[13], p[15], 1);
      // where the head is, so the face can be looked at close up. Sizes are parts of the picture's height
      r.head = { x: (p[7].x + p[8].x) / 2, y: (p[7].y + p[8].y) / 2, s: Math.min(1, Math.max(w * 1.7, .12)) };
    }
  }
  return r;
}
// Gets a square picture, of just the head once the body has been found
function lookFace(img, ts) {
  const q = tool.detectForVideo(img, ts).faceLandmarks[0]; if (!q) return { face: null };
  // mouth and eyes come from distances between points on the face
  const far = (i, j) => Math.hypot(q[i].x - q[j].x, q[i].y - q[j].y), eye = (far(159, 145) / far(33, 133) + far(386, 374) / far(263, 362)) / 2;
  const e = q[263], d = q[33], l = q[454], m = q[234], t = q[10], c = q[152];
  return { face: { roll: Math.atan2(e.y - d.y, e.x - d.x), yaw: -((q[1].x - m.x) / (l.x - m.x || 1) - .5) * 2, pitch: ((q[1].y - t.y) / (c.y - t.y || 1) - .54) * 3, open: far(13, 14) / far(10, 152) * 3, shut: (.25 - eye) * 5, smile: (far(61, 291) / far(33, 263) - .55) * 5.5, eye } };
}
onmessage = async e => {
  const d = e.data;
  if (d.start) { job = d.start; try { await start(); postMessage({ ready: 1 }); } catch (x) { postMessage({ fail: String(x && x.message || x) }); } return; }
  let r = {}; try { r = (job === 'body' ? lookBody : lookFace)(d.img, d.ts); } catch (x) { r.error = String(x && x.message || x); } d.img.close(); postMessage(r);
};
})();
