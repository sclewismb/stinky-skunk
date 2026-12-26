// A pretend person in front of a pretend camera, for tests/camera.py. pose = {L, R, lean, roll, yaw, open, x, y}, L and R being the person's own arms.
window.pose = { L: .3, R: .3, lean: 0, roll: 0, yaw: 0, open: 0, x: 0, y: 0, show: 1 }; window.asked = [];
window.makeDummy = () => {
  const T = THREE, cv = document.createElement('canvas'), R = new T.WebGLRenderer({ canvas: cv, antialias: true, preserveDrawingBuffer: true }); R.setSize(640, 480, false);
  const sc = new T.Scene(), cam = new T.PerspectiveCamera(38, 4 / 3, .1, 50); sc.background = new T.Color('#b9c4c9'); cam.position.set(0, 1.25, 3.6); cam.lookAt(0, 1.15, 0);
  sc.add(new T.HemisphereLight('#fff', '#998', 2.2)); const l = new T.DirectionalLight('#fff', 1.8); l.position.set(1, 3, 4); sc.add(l);
  const M = c => new T.MeshStandardMaterial({ color: c, roughness: .8 }), skin = M('#e0a686'), shirt = M('#2f6fa8'), jean = M('#33415c'), hair = M('#3b2618'), dark = M('#2a1713'), white = M('#fff'), lip = M('#b5564f');
  const add = (p, g, m, x, y, z, s) => { const o = new T.Mesh(g, m); o.position.set(x, y, z); s && o.scale.set(...s); p.add(o); return o; }, S = r => new T.SphereGeometry(r, 32, 24), C = (r, h) => new T.CapsuleGeometry(r, h, 8, 20);
  const me = new T.Group(), up = new T.Group(), head = new T.Group(); sc.add(me); me.add(up); up.position.y = .85;
  for (const s of [-1, 1]) add(me, C(.085, .62), jean, s * .11, .45, 0);
  add(up, C(.155, .36), shirt, 0, .28, 0, [1.2, 1, .75]); add(up, C(.055, .1), skin, 0, .6, 0); up.add(head); head.position.y = .64;
  add(head, S(.12), skin, 0, .13, 0, [.86, 1.14, .95]); add(head, S(.125), hair, 0, .175, -.025, [.92, 1.05, .98]);
  for (const s of [-1, 1]) { add(head, S(.019), white, s * .04, .145, .102, [1.2, .75, .5]); add(head, S(.0095), dark, s * .04, .145, .111); add(head, C(.0055, .028), hair, s * .04, .175, .109).rotation.z = Math.PI / 2; add(head, S(.025), skin, s * .104, .13, 0, [.5, 1, .8]); }
  add(head, S(.017), skin, 0, .11, .12, [.9, 1.3, 1]); const mouth = add(head, S(.03), lip, 0, .062, .1, [1, .3, .4]), hole = add(head, S(.024), dark, 0, .062, .106, [1, .1, .4]);
  // the person's left arm is on the right of the picture
  const arms = [1, -1].map(s => { const a = new T.Group(); a.position.set(s * .2, .5, 0); up.add(a); add(a, C(.052, .2), shirt, 0, -.13, 0); add(a, C(.04, .22), skin, 0, -.38, 0); add(a, S(.052), skin, 0, -.56, 0, [.9, 1.3, .5]); return a; });
  (function f() { const p = window.pose; me.visible = !!p.show; me.position.set(p.x, p.y, 0); arms[0].rotation.z = p.L; arms[1].rotation.z = -p.R; up.rotation.z = p.lean; head.rotation.set(0, p.yaw, p.roll); mouth.scale.y = .3 + p.open * .9; hole.scale.y = .1 + p.open * 1.1; R.render(sc, cam); requestAnimationFrame(f); })();
  window.dummy = cv; return cv.captureStream(30);
};
navigator.mediaDevices.getUserMedia = async q => { asked.push(q); const s = makeDummy(); window.stream = s; return s; };
