/* The 3D skunk. index.html asks for a picture of him each frame and draws it on the 2D canvas.
   Units match the old flat drawing: 1 = one game unit at size 1, feet at y -61, top of the head at +61 (up is +).
   Everything is made in code: no model or picture files. If WebGL is missing, make() returns null and the flat drawing is used. */
window.Skunk3D = { make() {
'use strict';
const T3 = window.THREE; if (!T3) return null;
let R;
try { R = new T3.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' }); } catch (e) { return null; }
R.setPixelRatio(1); R.setClearColor(0, 0); R.autoClear = false; R.info.autoReset = true;
const cv = R.domElement; let lost = false, size = 0;
cv.addEventListener('webglcontextlost', e => { e.preventDefault(); lost = true; });
cv.addEventListener('webglcontextrestored', () => { lost = false; });
const V = (x, y, z) => new T3.Vector3(x, y, z), C = c => new T3.Color(c), { sin, cos, PI, abs, max, min, hypot } = Math;
const smooth = (a, b, x) => { x = min(1, max(0, (x - a) / (b - a))); return x * x * (3 - 2 * x); };

/* ---------- camera and light ---------- */
const BOX = { x: -92, y: -132, s: 204 };               // the square of game units one picture covers (y down)
const scene = new T3.Scene(), FOV = 18, D = BOX.s / 2 / Math.tan(FOV * PI / 360);
const cam = new T3.PerspectiveCamera(FOV, 1, D - 160, D + 160);
cam.position.set(BOX.x + BOX.s / 2, -(BOX.y + BOX.s / 2), D);
scene.add(new T3.HemisphereLight('#dfe9ff', '#b98a68', 1.5));
const key = new T3.DirectionalLight('#fff1dc', 2.6); key.position.set(-.5, .8, .75); scene.add(key);
const back = new T3.DirectionalLight('#bcd4ff', 1.6); back.position.set(.7, .5, -.8); scene.add(back);
{ // a tiny pretend room, so shiny things have something to reflect
  const s = new T3.Scene(), box = (c, k, x, y, z, w, h, d) => { const m = new T3.Mesh(new T3.BoxGeometry(w, h, d), new T3.MeshBasicMaterial({ color: C(c).multiplyScalar(k), side: 2 })); m.position.set(x, y, z); s.add(m); };
  box('#b9bfca', .6, 0, 0, 0, 20, 20, 20); box('#ffffff', 7, -6, 7, 5, 6, .5, 6); box('#cfe2ff', 4, 9, 3, 2, .5, 7, 5); box('#8a7566', .5, 0, -9, 0, 19, .5, 19);
  const p = new T3.PMREMGenerator(R); scene.environment = p.fromScene(s, .04).texture; p.dispose();
}

/* ---------- fur: many thin shells, each keeping only the dots where a hair passes through ---------- */
const FURV = `
attribute float shell; attribute vec3 comb; attribute vec2 tail; attribute float flen;
uniform float uLen,uOpen,uT; varying vec3 vP,vN,vC,vE; varying float vH; varying vec2 vT;
#if PART==6
attribute vec3 tint; varying vec3 vK;
#endif
void main(){ vec3 p=position;
#if PART==6
  vK=tint;
#endif
  vH=shell; vP=position; vT=tail;
#if PART==0
  float fr=smoothstep(4.,20.,p.z); p.y-=uOpen*7.5*fr*smoothstep(-17.,-25.,p.y); p.z-=uOpen*2.*fr*smoothstep(-20.,-28.,p.y);
#endif
  vec3 cb=comb; cb.x+=sin(uT*1.7+position.y*.12)*.06;
  p+=normalize(normal+cb*shell*.9)*flen*uLen*shell;
  vec4 e=modelViewMatrix*vec4(p,1.); vE=e.xyz; vN=normalMatrix*normal; vC=normalMatrix*(comb+normal*.35); gl_Position=projectionMatrix*e; }`;
const FURF = `
precision highp float;
uniform vec3 uC,uC2,uW; uniform float uGap,uStub,uRb,uOpen,uBlush,uMud,uDen,uYaw; varying vec3 vP,vN,vC,vE; varying float vH; varying vec2 vT;

#if PART==6
varying vec3 vK;
#endif
vec4 hash(vec3 p){ vec4 q=vec4(dot(p,vec3(127.1,311.7,74.7)),dot(p,vec3(269.5,183.3,246.1)),dot(p,vec3(113.5,271.9,124.6)),dot(p,vec3(57.3,98.1,331.7))); return fract(sin(q)*43758.5453); }
float n3(vec3 p){ vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); float a=0.; for(int k=0;k<8;k++){ vec3 o=vec3(float(k&1),float((k>>1)&1),float((k>>2)&1)); vec3 w=mix(1.-f,f,o); a+=hash(i+o).x*w.x*w.y*w.z; } return a; }
vec3 rainbow(float t){ t=clamp(t,0.,.999)*5.; vec3 a[6]; a[0]=vec3(1.,.09,.13);a[1]=vec3(1.,.38,.03);a[2]=vec3(1.,.74,.05);a[3]=vec3(.09,.62,.13);a[4]=vec3(.05,.35,1.);a[5]=vec3(.38,.13,1.); int i=int(t); return mix(a[i],a[i+1],smoothstep(.25,.75,fract(t))); }
void main(){
  vec3 q=mat3(.36,.48,-.8,-.8,.6,0.,.48,.64,.6)*vP*uDen; float aa=min(.3,length(fwidth(vP))*uDen*.55); vec3 c=floor(q),f=fract(q)-.5; vec4 r=hash(c); f+=(r.xyz-.5)*.45; float h=vH,al=1.;
  vec3 p=vP+(r.xyz-.5)*2.2; vec3 base=uC; float gloss=1.;
#if PART==0
  vec2 mc=vec2(0.,-19.8-uOpen*3.); vec2 ms=vec2(5.+uOpen*5.+uGap*4.,.2+uOpen*6.6); float me=uOpen>.03&&vP.z>8.?length((vP.xy-mc)/ms):9.;
  if(me<1.&&h>0.)discard;
  float line=9.; if(vP.z>8.){ float ax=abs(vP.x); line=abs(vP.y-(-20.5+.062*(ax-6.)*(ax-6.)-.4)); line=ax<14.?line:9.; if(ax<.9&&vP.y>-19.&&vP.y<-11.)line=min(line,ax*1.1); }
  if(line<.75&&h>0.)discard;
#endif
  if(h>0.){ float L=.5+.5*r.w; al=smoothstep(aa,-aa,length(f)-.68*(1.-pow(min(1.,h/L),1.6)))*step(h,L); if(al<.04)discard; }
#if PART==0
  float sw=mix(2.2,10.,smoothstep(0.,30.,p.y))*smoothstep(-12.,2.,p.y); float w=smoothstep(sw+.8,sw-.8,abs(p.x));
  vec2 m=(vec2(abs(p.x),p.y)-vec2(9.5,-15.))/vec2(17.,12.5); w=max(w,smoothstep(1.06,.94,length(m))*step(4.,p.z));
  if(uRb>.5)base=rainbow((30.-p.y)/95.); base=mix(base,uW,w);
  base=mix(base,vec3(.16,.085,.045),uStub*w*step(4.,p.z)*smoothstep(-13.,-17.,p.y+abs(p.x)*.1)*(.45+.5*step(.45,r.x)));
  float bl=exp(-pow(length((vec2(abs(vP.x),vP.y)-vec2(20.,-12.5))/vec2(6.5,4.5)),2.))*step(0.,vP.z); base=mix(base,vec3(1.,.36,.42),bl*uBlush*.6*w);
#elif PART==1
  if(uRb>.5)base=rainbow((8.-p.y)/95.+.36); vec2 b=(p.xy-vec2(0.,-5.))/vec2(17.,23.); base=mix(base,uC2,smoothstep(1.05,.9,length(b))*step(2.,p.z));
#elif PART==2
  if(uRb>.5)base=rainbow(1.-vT.x); float s=abs(vT.y+(r.x-.5)*.18); float ws=mix(.08,.25,smoothstep(.05,.5,vT.x)); base=mix(base,uW,max(smoothstep(ws+.05,ws-.05,s),smoothstep(.93,.98,vT.x+(r.y-.5)*.05)));
#elif PART==3
  if(uRb>.5)base=rainbow(.05); base=mix(base,vec3(.86,.3,.34),smoothstep(6.6,5.2,length(p.xy-vec2(0.,-.5)))*smoothstep(.1,.5,normalize(vN).z)*.9);
#elif PART==6
  base=vK;
#elif PART==4
  if(uRb>.5)base=rainbow(.55-p.y/60.);
#else
  if(uRb>.5)base=rainbow(.98);
#endif
  if(uMud>.01){ float mu=n3(vP*.085+7.3)+.25*n3(vP*.3); base=mix(base,vec3(.13,.055,.018),smoothstep(.76,.8,mu)*uMud); }
  base*=.82+.36*r.y;
  vec3 N=normalize(vN),E=normalize(-vE),K=normalize(vec3(-.5,.8,.75)),B=normalize(vec3(.75,.45,-.6)),Tn=normalize(vC);
  float ao=mix(.42,1.,pow(h,.65));
#if PART==1
  ao*=mix(.38,1.,smoothstep(27.,8.,vP.y))*mix(.65,1.,smoothstep(-33.,-20.,vP.y));
#elif PART==5
  ao*=mix(.55,1.,smoothstep(-14.,2.,vP.z));
#elif PART==2
  ao*=mix(.4,1.,smoothstep(.02,.22,vT.x));
#endif
  float d=dot(N,K)*.55+.45; d=max(d,0.); d*=d;
  vec3 lit=vec3(1.,.93,.84)*d*1.75+mix(vec3(.5,.4,.34),vec3(.56,.63,.76),N.y*.5+.5)*.72;
  float th=dot(Tn,normalize(K+E)); float sp=pow(sqrt(max(0.,1.-th*th)),34.)*max(0.,dot(N,K)+.25);
  float rim=pow(1.-max(0.,dot(N,E)),3.);
  vec3 col=base*lit*ao+(vec3(.95,.9,1.)*sp*.13+vec3(.55,.68,1.)*rim*(max(0.,dot(N,B))*.6+.1))*h*(.5+r.z*.8);
#if PART==0
  if(line<.75)col=mix(vec3(.03,.012,.02),col,smoothstep(.35,.75,line)*.5);
  if(me<1.){ vec2 u=(vP.xy-mc)/ms; col=mix(vec3(.05,.004,.012),vec3(.24,.02,.045),smoothstep(.2,-1.,u.y)); float tg=length((u-vec2(0.,-.85))/vec2(.72,.75)); col=mix(col,vec3(.86,.2,.26)*(.72+.35*smoothstep(1.,.2,tg)),smoothstep(1.,.9,tg));
    if(uOpen>.25)col=mix(col,vec3(.93,.92,.86),smoothstep(.56-uGap*.5,.62-uGap*.5,u.y)*step(abs(u.x),.62+uGap*.2)*(1.-uGap*step(.02,u.x)*step(u.x,.24))); col*=mix(.35,1.,smoothstep(1.,.8,me)); }
#endif
  gl_FragColor=vec4(col,al);
  #include <colorspace_fragment>
}`;
const U = { uC: { value: C('#000') }, uC2: { value: C('#000') }, uW: { value: C('#f6f1ea') }, uGap: { value: 0 }, uStub: { value: 0 }, uRb: { value: 0 }, uOpen: { value: 0 }, uBlush: { value: 0 }, uMud: { value: 0 }, uT: { value: 0 } };
const furs = [];
// len(p) scales hair length at a point, comb(p) is the way it lies
function fur(geo, part, len, shells, o = {}) {
  const g = new T3.InstancedBufferGeometry(); g.index = geo.index; for (const k of ['position', 'normal']) g.setAttribute(k, geo.attributes[k]);
  const n = geo.attributes.position.count, cb = new Float32Array(n * 3), fl = new Float32Array(n), p = V(0, 0, 0), q = V(0, 0, 0);
  for (let i = 0; i < n; i++) { p.fromBufferAttribute(geo.attributes.position, i); q.set(0, -.75, 0); if (o.comb) o.comb(p, q, i); cb.set([q.x, q.y, q.z], i * 3); fl[i] = o.len ? o.len(p, i) : 1; }
  g.setAttribute('comb', new T3.BufferAttribute(cb, 3)); g.setAttribute('flen', new T3.BufferAttribute(fl, 1));
  g.setAttribute('tail', geo.attributes.tail || new T3.BufferAttribute(new Float32Array(n * 2), 2));
  if (part === 6) { const k = new Float32Array(n * 3); for (let i = 0; i < n; i++) { p.fromBufferAttribute(geo.attributes.position, i); const c = o.tint(p, i); k.set([c.r, c.g, c.b], i * 3); } g.setAttribute('tint', new T3.BufferAttribute(k, 3)); }
  const m = new T3.Mesh(g, new T3.ShaderMaterial({ vertexShader: FURV, fragmentShader: FURF, defines: { PART: part }, uniforms: { ...U, ...(part === 6 ? { uMud: { value: 0 }, uRb: { value: 0 } } : {}), uLen: { value: len }, uDen: { value: o.den || 1.5 } }, alphaToCoverage: true, blending: T3.CustomBlending, blendSrc: T3.SrcAlphaFactor, blendDst: T3.OneMinusSrcAlphaFactor, blendSrcAlpha: T3.OneFactor, blendDstAlpha: T3.OneMinusSrcAlphaFactor }));
  m.renderOrder = [3, 1, 0, 2, 3, 2, 2][part];
  m.frustumCulled = false; furs.push({ g, shells }); return m;
}
// k is the detail level. Props (fixed) are photographed once, so they always get full detail.
function setShells(k) { for (const f of furs) { if (f.fixed && f.done) continue; f.done = 1; const n = max(5, Math.round(f.shells * (f.fixed ? 1 : k))), a = new Float32Array(n); for (let i = 0; i < n; i++) a[i] = i / n; f.g.setAttribute('shell', new T3.InstancedBufferAttribute(a, 1)); f.g.instanceCount = n; } }
// A ball pushed into shape. fn moves each point; the poles are at front and back so faces stay smooth.
function blob(fn, w = 56, h = 40) { const g = new T3.SphereGeometry(1, w, h); g.rotateX(PI / 2); const a = g.attributes.position, p = V(0, 0, 0); for (let i = 0; i < a.count; i++) { p.fromBufferAttribute(a, i); fn(p); a.setXYZ(i, p.x, p.y, p.z); } g.computeVertexNormals(); seam(g); return g; }
function seam(g) { // share normals between doubled points so no line shows
  const a = g.attributes.position, n = g.attributes.normal, m = new Map(), v = V(0, 0, 0); const k = i => ((Math.round(a.getX(i) * 50) + 20000) * 40000 + Math.round(a.getY(i) * 50) + 20000) * 40000 + Math.round(a.getZ(i) * 50) + 20000;
  for (let i = 0; i < a.count; i++) { const s = m.get(k(i)) || V(0, 0, 0); s.add(v.fromBufferAttribute(n, i)); m.set(k(i), s); } for (const s of m.values()) s.normalize(); for (let i = 0; i < a.count; i++) { const s = m.get(k(i)); n.setXYZ(i, s.x, s.y, s.z); } }
const mat = (c, r = .6, m = 0, o = {}) => new T3.MeshStandardMaterial({ color: C(c), roughness: r, metalness: m, envMapIntensity: .7, ...o });
const mesh = (g, m, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) => { const o = new T3.Mesh(g, m); o.position.set(x, y, z); o.rotation.set(rx, ry, rz); return o; };
const group = (...k) => { const o = new T3.Group(); k.length && o.add(...k); return o; };
const ball = (r, m, x, y, z) => mesh(new T3.SphereGeometry(r, 24, 16), m, x, y, z);

/* ---------- body ---------- */
const root = group(), torso = group(), head = group(); scene.add(root); root.add(torso, head);
const bodyFn = p => { const k = p.y > 0 ? 1 - p.y * .3 : 1 + .06 * sin(-p.y * PI); p.x *= 28 * k; p.z *= 24 * k; if (p.z > 0 && p.y < .3) p.z *= 1.06; p.y *= 34; };
torso.position.set(0, -24, 0); torso.add(fur(blob(bodyFn), 1, 3.4, 16));
const bump = (p, x, y, z, w, a) => { const d = hypot(p.x - x, p.y - y, p.z - z); return a * Math.exp(-d * d / (w * w)); };
const headFn = p => { const d = p.clone(); let k = 1; const f = max(0, d.z);
  k += bump(d, .6, -.42, .6, .42, .1) + bump(d, -.6, -.42, .6, .42, .1);        // cheeks
  k += bump(d, .2, -.44, .88, .3, .13) + bump(d, -.2, -.44, .88, .3, .13);      // muzzle
  k += bump(d, 0, -.3, .95, .26, .14); k -= bump(d, .42, .12, .9, .26, .05) + bump(d, -.42, .12, .9, .26, .05);
  p.set(d.x * 37 * k, d.y * 33 * (1 + (k - 1) * .4), d.z * 31 * k); if (f > .5) p.z += 0; };
const nearEye = p => p.z < 5 ? 1 : smooth(9.5, 15, hypot(abs(p.x) - 14, p.y - 4));
head.position.set(0, 28, 2);
head.add(fur(blob(headFn, 80, 60), 0, 3, 16, {
  len: p => { const m = p.z > 6 ? 1 - .72 * smooth(20, 6, hypot(p.x, p.y + 15)) : 1; return min(m, .12 + .88 * nearEye(p)) * (p.y < -12 && abs(p.x) > 16 ? 1.5 : 1) * (p.y > 24 && abs(p.x) < 9 ? 1.5 : 1); },
  comb: (p, q) => { q.set(p.x, p.y + 8, p.z - 40).normalize().multiplyScalar(.95); if (p.y < -5) q.y -= .35; } }));
const nose = mesh(blob(p => { const y = p.y; p.x *= 6.6 * (1 + y * .28); p.y *= 4.7; p.z *= 5; }, 32, 24), mat('#e8657f', .22, 0, { envMapIntensity: 1.1 }), 0, -8.5, 35.5); head.add(nose);
for (const s of [-1, 1]) { const n = ball(1.15, mat('#5e1526', .7), s * 2.6, -10, 39.3); n.scale.set(1.2, .8, .7); head.add(n); }

/* eyes */
const EYEM = new T3.ShaderMaterial({ uniforms: { uDil: { value: 1 }, uSea: { value: 0 } }, vertexShader: `varying vec3 vO,vN; void main(){vO=normalize(position);vN=normalize(normalMatrix*normal);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  fragmentShader: `precision highp float; uniform float uDil,uSea; varying vec3 vO,vN; void main(){ vec3 N=normalize(vN),o=normalize(vO); float a=acos(clamp(o.z,-1.,1.)),g=atan(o.y,o.x);
    vec3 c=vec3(.93,.92,.9); c=mix(c,vec3(.8,.62,.6),smoothstep(.75,1.25,a)*.6); float I=.63,P=.36*uDil;
    float st=.5+.5*sin(g*46.+sin(g*17.)*2.); vec3 ir=mix(vec3(.42,.19,.04),vec3(.13,.05,.012),smoothstep(P,I,a)); ir=mix(ir,vec3(.85,.45,.1),smoothstep(I,P,a)*(.25+.4*st)); ir=mix(ir,vec3(.16,.42,.42)*(.55+.75*st)*(1.-.6*smoothstep(P,I,a)),uSea); ir*=1.+.9*smoothstep(.2,-.7,o.y/max(.01,sin(a))*.8); ir*=smoothstep(I+.01,I-.09,a)*.85+.15;
    c=mix(ir,c,smoothstep(I-.015,I+.015,a)); c=mix(vec3(.006,.005,.01),c,smoothstep(P-.02,P+.02,a));
    float d=dot(N,normalize(vec3(-.4,.6,.8)))*.5+.5; c*=.35+.8*d; c*=1.-.5*smoothstep(.3,.85,N.y);
    float h=smoothstep(.2,.155,length((N.xy-vec2(-.24,.3))*vec2(1.,1.1))); h=max(h,.75*smoothstep(.095,.06,length(N.xy-vec2(.27,-.26)))); c=mix(c,vec3(1.),h); c+=pow(max(0.,1.-N.z),4.)*vec3(.2,.26,.36);
    gl_FragColor=vec4(c,1.);
    #include <colorspace_fragment>
  }` });
const lidM = mat('#222', .85), lidW = mat('#d9d0c8', .9), eyes = [], ER = 13;
for (const s of [-1, 1]) { const e = group(), b = mesh(new T3.SphereGeometry(ER, 48, 32), EYEM), up = mesh(new T3.SphereGeometry(ER + .7, 40, 20, 0, PI * 2, 0, PI / 2), lidM), lo = mesh(new T3.SphereGeometry(ER + .5, 40, 20, 0, PI * 2, 0, PI / 2), lidW);
  const lash = mesh(new T3.TorusGeometry(ER + .8, .8, 8, 48), mat('#0c0a10', .5), 0, 0, 0, PI / 2); up.add(lash);
  e.position.set(s * 14, 4, 20.5); e.rotation.y = s * .12; e.add(b, up, lo); head.add(e); eyes.push({ b, up, lo }); }

/* ears */
const ears = []; for (const s of [-1, 1]) { const e = fur(blob(p => { const f = p.z > 0; p.x *= 11.5; p.y *= 12; p.z *= f ? 2.2 : 6; if (f) p.z -= 3.2 * (1 - (p.x * p.x / 132 + p.y * p.y / 144)); }, 32, 24), 3, 2.4, 12, { comb: (p, q) => q.set(p.x * .05, .5, 0) }); e.position.set(s * 26, 26, -3); e.rotation.set(-.05, s * .3, -s * .42); head.add(e); ears.push(e); }

/* arms: a tapered tube with a paw, turning at the shoulder */
function limb(len, r0, r1) { const g = new T3.SphereGeometry(1, 28, 28), a = g.attributes.position, p = V(0, 0, 0); for (let i = 0; i < a.count; i++) { p.fromBufferAttribute(a, i); const t = (1 - p.y) / 2, r = (r0 + (r1 - r0) * t) * Math.pow(max(0, 1 - Math.pow(abs(p.y), 5)), .5), n = hypot(p.x, p.z) || 1; a.setXYZ(i, p.x / n * r, r0 * .6 - t * len, p.z / n * r); } g.computeVertexNormals(); seam(g); return g; }
const arms = [], paws = [];
for (const s of [-1, 1]) { const a = group(fur(limb(34, 8.4, 6.8), 4, 2.6, 13)), w = group(); w.position.y = -28;
  w.add(fur(blob(p => { p.x *= 7.2; p.y *= 7.6; p.z *= 6; }, 28, 20), 4, 1.6, 9));
  for (let i = 0; i < 3; i++) { const f = fur(blob(p => { p.x *= 2.9; p.y *= 4.6; p.z *= 3.1; }, 16, 12), 4, 1, 6); f.position.set((i - 1) * 4.1, -7 + abs(i - 1) * 1.1, 1); f.rotation.z = (i - 1) * .22; w.add(f); }
  const th = fur(blob(p => { p.x *= 2.7; p.y *= 4.2; p.z *= 2.9; }, 16, 12), 4, 1, 6); th.position.set(-s * 6.6, -1.5, 3); th.rotation.z = -s * .75; w.add(th);
  a.add(w); a.position.set(s * 20, 16, 3); torso.add(a); arms.push(a); paws.push(w); }

/* legs and feet */
const feet = []; for (const s of [-1, 1]) { const f = group(fur(blob(p => { p.x *= 11; p.z = p.z * 15 + 3; p.y *= p.y < 0 ? 5.5 : 8; if (p.z < 0) p.y *= 1.15; }, 32, 24), 5, 2, 11)); for (let i = 0; i < 3; i++) { const t = fur(blob(p => { p.x *= 4; p.y *= 3.9; p.z *= 4.6; }, 16, 12), 5, 1.1, 6); t.position.set((i - 1) * 6.3, -1, 16.5 - abs(i - 1) * 1.8); f.add(t); }
  f.position.set(s * 14.5, -53.5, 6); f.rotation.y = s * .24; root.add(f); feet.push(f); }

/* tail: a fat tube along a curve */
const tail = group(); {
  const c = new T3.CatmullRomCurve3([V(0, 0, 0), V(20, -5, -6), V(42, 6, -9), V(53, 34, -10), V(51, 66, -8), V(36, 86, -4), V(19, 82, 2)]), N = 56, M = 36, pos = [], tl = [], ix = [], tan = [], F = c.computeFrenetFrames(N);
  const rad = t => (5 + 15.5 * smooth(0, .5, t)) * Math.pow(max(0, 1 - Math.pow(max(0, (t - .5) / .5), 2.6)), .5) + .01;
  for (let i = 0; i <= N; i++) { const t = i / N, p = c.getPointAt(t), tg = c.getTangentAt(t), z = V(0, 0, 1).addScaledVector(tg, -tg.z).normalize(), x = tg.clone().cross(z); for (let j = 0; j <= M; j++) { const a = j / M * PI * 2 - PI, r = rad(t), v = p.clone().addScaledVector(z, cos(a) * r * .85).addScaledVector(x, sin(a) * r); pos.push(v.x, v.y, v.z); tl.push(t, a / PI * 1.0); tan.push(tg); } }
  for (let i = 0; i < N; i++) for (let j = 0; j < M; j++) { const a = i * (M + 1) + j, b = a + M + 1; ix.push(a, a + 1, b, b, a + 1, b + 1); }
  const g = new T3.BufferGeometry(); g.setAttribute('position', new T3.Float32BufferAttribute(pos, 3)); g.setAttribute('tail', new T3.Float32BufferAttribute(tl, 2)); g.setIndex(ix); g.computeVertexNormals(); seam(g);
  // make sure the outside faces out
  { const n = g.attributes.normal, i = 20 * (M + 1) + M / 2, p = c.getPointAt(20 / N), q = V(pos[i * 3], pos[i * 3 + 1], pos[i * 3 + 2]).sub(p); if (q.dot(V(n.getX(i), n.getY(i), n.getZ(i))) < 0) { for (let k = 0; k < ix.length; k += 3) [ix[k], ix[k + 1]] = [ix[k + 1], ix[k]]; g.setIndex(ix); g.computeVertexNormals(); seam(g); } }
  tail.add(fur(g, 2, 9, 22, { den: 1.2, len: (p, i) => .3 + .7 * smooth(0, .35, tl[i * 2]), comb: (p, q, i) => q.copy(tan[i]).multiplyScalar(1.25) })); tail.position.set(8, -40, -17); root.add(tail); }

/* ---------- clothes ---------- */
const canvasTex = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new T3.CanvasTexture(c); t.colorSpace = T3.SRGBColorSpace; t.anisotropy = 4; return t; };
const lathe = (pts, n = 48, a = PI * 2, s = 0) => new T3.LatheGeometry(pts.map(p => new T3.Vector2(p[0], p[1])), n, s, a);
const tube = (pts, r, n = 40, c = false) => new T3.TubeGeometry(new T3.CatmullRomCurve3(pts.map(p => V(...p)), c), n, r, 12, c);
const starShape = (r, k = .5) => { const s = new T3.Shape(); for (let i = 0; i < 10; i++) { const a = i * PI / 5 + PI / 2, q = i % 2 ? r * k : r; s[i ? 'lineTo' : 'moveTo'](cos(a) * q, sin(a) * q); } s.closePath(); return s; };
const ext = (s, d, b = .6) => new T3.ExtrudeGeometry(s, { depth: d, bevelEnabled: true, bevelSize: b, bevelThickness: b, bevelSegments: 3, curveSegments: 20 });
const gold = mat('#ffb81f', .24, 1, { envMapIntensity: 1.5 }), steel = mat('#aab7c0', .34, .9, { envMapIntensity: 1.25 }), two = { side: 2 };
const pom = (c, r, x, y, z) => { const m = fur(blob(p => p.multiplyScalar(r), 24, 18), 4, r * .45, 12, { comb: (p, q) => q.set(0, 0, 0) }); m.material.uniforms = { ...m.material.uniforms, uC: { value: C(c) }, uRb: { value: 0 }, uMud: { value: 0 } }; m.position.set(x, y, z); return m; };
const strip = (c1, a1, b1, L) => () => { const t = canvasTex(1024, 512, (g, w, h) => { g.fillStyle = c1; g.fillRect(0, 0, w, h); g.fillStyle = a1; g.fillRect(0, h * .69, w, h * .07); g.fillStyle = b1; g.fillRect(0, h * .765, w, h * .035); g.font = `${h * .33}px "Lilita One","Arial Black",sans-serif`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.lineWidth = 16; g.lineJoin = 'round'; g.strokeStyle = b1; g.fillStyle = a1; g.save(); g.translate(w * .5, h * .5); g.strokeText(L, 0, 0); g.fillText(L, 0, 0); g.restore(); });
  const g = new T3.SphereGeometry(1, 72, 48, -PI / 2, PI * 2, .55, 1.85), a = g.attributes.position, p = V(0, 0, 0); for (let i = 0; i < a.count; i++) { p.fromBufferAttribute(a, i); bodyFn(p); const low = smooth(5, -25, p.y); a.setXYZ(i, p.x * (1.13 + low * .06), p.y * 1.02, p.z * (1.15 + low * .07)); } { const q = g.attributes.position; } g.computeVertexNormals(); seam(g);
  const m = mat('#fff', .82, 0, { map: t, ...two }); return group(mesh(g, m)); };
const MAKE = {
  cap() { const t = canvasTex(512, 128, (g, w, h) => { g.fillStyle = '#1f7bf2'; g.fillRect(0, 0, w, h); g.strokeStyle = 'rgba(8,45,120,.55)'; g.lineWidth = 3; for (let i = 0; i < 6; i++) { g.beginPath(); g.moveTo(i * w / 6 + 40, 0); g.lineTo(i * w / 6 + 40, h); g.stroke(); } });
    const d = mesh(new T3.SphereGeometry(1, 48, 24, 0, PI * 2, 0, PI / 2), mat('#fff', .75, 0, { map: t, ...two })); d.scale.set(29, 27, 30);
    const s = new T3.Shape(); s.absellipse(0, 0, 25, 23, 0, PI, false); const v = mesh(ext(s, 1.2, .5), mat('#114fae', .7), 0, 0, 20, PI / 2 + .16); v.scale.set(1, 1, 1);
    const o = group(d, v, ball(2.4, mat('#fff', .6), 0, 27, 0), mesh(new T3.TorusGeometry(29.3, 1, 8, 48), mat('#114fae', .7), 0, .6, 0, PI / 2)); const b = mesh(ext(new T3.Shape().absarc(0, 0, 5.4, 0, PI * 2), .5, .4), mat('#fff', .6), 0, 11.5, 27.3, -.42); o.add(b); o.position.set(0, 17, -1); o.rotation.x = -.12; return o; },
  party() { const t = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#ff4f9d'; g.fillRect(0, 0, w, h); const c = ['#fff', '#ffe14d', '#58d0ff']; for (let i = 0; i < 40; i++) { g.fillStyle = c[i % 3]; g.beginPath(); g.arc((i * 83) % w, (i * 47) % h, 11, 0, 7); g.fill(); } });
    const o = group(mesh(new T3.ConeGeometry(18, 42, 48, 1, true), mat('#fff', .45, 0, { map: t, ...two }), 0, 21, 0), pom('#ffd21f', 5, 0, 43, 0)); for (let i = 0; i < 14; i++) o.add(pom('#ffffff', 2.4, cos(i / 14 * PI * 2) * 18, .6, sin(i / 14 * PI * 2) * 18)); o.position.set(0, 29, -1); o.rotation.set(-.05, 0, -.1); return o; },
  wizard() { const m = mat('#4a25b8', .8, 0, two), g = new T3.ConeGeometry(21, 56, 48, 24, true), a = g.attributes.position; for (let i = 0; i < a.count; i++) { const k = (a.getY(i) + 28) / 56; a.setX(i, a.getX(i) + k * k * 11); a.setZ(i, a.getZ(i) - k * k * 5 + sin(k * 14) * .8); } g.computeVertexNormals();
    const o = group(mesh(g, m, 0, 28, 0), mesh(lathe([[20, .5], [30, -1], [39, 1.5], [40, 2.3], [38, 2.6], [30, .6], [20, 2]]), m), mesh(new T3.CylinderGeometry(20.6, 21.4, 5, 48, 1, true), mat('#ffb81f', .4, .6), 0, 3, 0)); for (const [x, y, r, z] of [[-6, 17, 4.2, 14.6], [8, 27, 3.4, 9.6], [-1, 37, 2.8, 5.6]]) o.add(mesh(ext(starShape(r), .5, .3), gold, x + 1.5, y, z, -.38)); o.position.set(0, 25, -2); o.rotation.x = -.1; return o; },
  santa() { const m = mat('#d81e2e', .85, 0, two), pts = []; const g = new T3.CylinderGeometry(3, 25, 44, 48, 24, true), a = g.attributes.position; for (let i = 0; i < a.count; i++) { const k = (a.getY(i) + 22) / 44; a.setX(i, a.getX(i) + k * k * 34); a.setY(i, a.getY(i) - k * k * 24 + sin(k * PI) * 7); } g.computeVertexNormals();
    const o = group(mesh(g, m, 0, 22, 0), pom('#ffffff', 6.5, 37, 19, 0)); const r = new T3.TorusGeometry(25, 5, 16, 56); r.rotateX(PI / 2); seam(r); const f = fur(r, 4, 3, 13, { comb: (p, q) => q.set(0, 0, 0) }); f.material.uniforms = { ...f.material.uniforms, uC: { value: C('#fff') }, uRb: { value: 0 }, uMud: { value: 0 } }; o.add(f); o.position.set(0, 21, -2); o.rotation.x = -.12; return o; },
  banana() { const o = group(), out = mat('#ffd21f', .5, 0, two), inn = mat('#fff0bd', .8, 0, two); for (let i = 0; i < 5; i++) { const n = 16, p = [], ix = []; for (let j = 0; j <= n; j++) { const t = j / n, r = 3 + 27 * t, y = 9 + sin(t * 2.4) * 5 - t * t * 23 + (t > .8 ? (t - .8) * 24 : 0), w = 7.5 * sin(min(1, t * 1.15 + .22) * PI * .93) + .3; p.push(-w, y - 1.2, r, 0, y + .8, r, w, y - 1.2, r); if (j < n) for (const k of [0, 1]) { const a = j * 3 + k; ix.push(a, a + 3, a + 1, a + 1, a + 3, a + 4); } } const g = new T3.BufferGeometry(); g.setAttribute('position', new T3.Float32BufferAttribute(p, 3)); g.setIndex(ix); g.computeVertexNormals(); const a = i / 5 * PI * 2 + .63; o.add(mesh(g, out, 0, 0, 0, 0, a), mesh(g, inn, 0, -.7, 0, 0, a)); }
    o.add(mesh(lathe([[0, 24], [2.2, 24], [2, 18], [3.6, 12], [5, 7]]), out), mesh(new T3.CylinderGeometry(2.3, 2.2, 2.5, 16), mat('#5b3a12', .8), 0, 24.5, 0)); o.position.set(0, 27, -1); o.rotation.x = .08; return o; },
  lid() { const o = group(mesh(lathe([[0, 15], [8, 14.6], [18, 12], [27, 7], [31, 2.6], [36, 2], [37, .4], [36, -2.6], [34, -2.4], [33.5, 0], [0, 0]], 64), steel), mesh(new T3.TorusGeometry(24, .8, 8, 64), steel, 0, 9, 0, PI / 2), mesh(tube([[-8, 13, 0], [-7.5, 20, 0], [0, 22, 0], [7.5, 20, 0], [8, 13, 0]], 1.7), steel)); o.position.set(0, 34, -1); o.rotation.set(.06, 0, -.09); return o; },
  crown() { const g = new T3.CylinderGeometry(24, 21, 14, 80, 6, true), a = g.attributes.position; for (let i = 0; i < a.count; i++) { const k = (a.getY(i) + 7) / 14, t = Math.atan2(a.getX(i), a.getZ(i)) / (PI * 2) * 8, z = 1 - abs(((t % 1) + 1) % 1 - .5) * 2; a.setY(i, a.getY(i) + k * (1 - z) * 14); } g.computeVertexNormals(); const o = group(mesh(g, mat('#ffb81f', .22, 1, { envMapIntensity: 1.6, ...two }), 0, 8, 0), mesh(new T3.TorusGeometry(21.3, 1.7, 12, 64), gold, 0, 1.5, 0, PI / 2)); const c = ['#e01b35', '#1e7dff', '#12b35a'];
    for (let i = 0; i < 8; i++) { const t = i / 8 * PI * 2; o.add(ball(2.3, gold, sin(t) * 25.6, 30, cos(t) * 25.6)); const j = ball(2.7, mat(c[i % 3], .08, .1, { envMapIntensity: 2 }), sin(t) * 22.6, 7.5, cos(t) * 22.6); j.scale.set(1, 1.25, .8); j.rotation.y = t; o.add(j); } o.position.set(0, 25, -2); o.rotation.x = -.08; return o; },
  nose() { return ball(10, mat('#f01822', .16, 0, { envMapIntensity: 1.3 }), 0, -8, 39); },
  stache() { const m = mat('#4a2410', .75), o = group(); for (const s of [-1, 1]) { const g = tube([[0, 0, 0], [s * 7, -2.5, 0], [s * 15, -1.5, -3.5], [s * 21, 3.5, -8], [s * 22.5, 8, -9]], 3.8, 40), a = g.attributes.position, c = new T3.CatmullRomCurve3([[0, 0, 0], [s * 7, -2.5, 0], [s * 15, -1.5, -3.5], [s * 21, 3.5, -8], [s * 22.5, 8, -9]].map(p => V(...p))); for (let i = 0; i <= 40; i++) { const t = i / 40, q = c.getPointAt(t), k = .55 + .5 * sin(min(1, t * 1.3 + .12) * PI * .85) - t * t * .75; for (let j = 0; j <= 12; j++) { const n = i * 13 + j; a.setXYZ(n, q.x + (a.getX(n) - q.x) * k, q.y + (a.getY(n) - q.y) * k, q.z + (a.getZ(n) - q.z) * k); } } g.computeVertexNormals(); o.add(mesh(g, m)); } o.position.set(0, -14.8, 38.5); return o; },
  shades() { const m = mat('#04050a', .1, 0, { envMapIntensity: 1 }), o = group(); for (const s of [-1, 1]) { const h = new T3.Shape(); h.moveTo(-12.5, 8); h.quadraticCurveTo(0, 10, 12.5, 8); h.quadraticCurveTo(14, -3, 7, -9); h.quadraticCurveTo(0, -11.5, -7, -9); h.quadraticCurveTo(-14, -3, -12.5, 8); o.add(mesh(ext(h, 1.2, .9), m, s * 15, 0, 0, 0, s * .16), mesh(new T3.BoxGeometry(2, 3, 34), m, s * 28.5, 5, -18, 0, s * -.2)); } o.add(mesh(new T3.BoxGeometry(8, 3, 2), m, 0, 6, 1)); o.position.set(0, 4, 34.5); return o; },
  stars() { const m = mat('#ffb51a', .28, .5, { envMapIntensity: 1.3 }), l = mat('#ff3f8e', .08, .1, { envMapIntensity: 1.8 }), o = group(); for (const s of [-1, 1]) o.add(mesh(ext(starShape(17, .56), 1.2, 1), m, s * 16.5, 0, 0, 0, s * .16), mesh(ext(starShape(12.5, .56), .8, .4), l, s * 16.5, 0, 1.9, 0, s * .16), mesh(new T3.BoxGeometry(2, 2.5, 34), m, s * 29.5, 3, -18, 0, s * -.2)); o.add(mesh(new T3.BoxGeometry(6, 2.5, 2), m, 0, 2, 1)); o.position.set(0, 4, 34.5); return o; },
  tutu() { const o = group(); for (let k = 0; k < 4; k++) { const n = 288, p = [], ix = []; for (let i = 0; i <= n; i++) { const a = i / n * PI * 2, w = sin(a * 20 + k * 1.1); for (let j = 0; j <= 6; j++) { const t = j / 6, r = 26 + t * (21 - k * 2.4); p.push(cos(a) * r, -k * 2.6 + 3 - t * t * (3 + k * 2.4) + w * t * t * 2.2, sin(a) * r * .95); } } for (let i = 0; i < n; i++) for (let j = 0; j < 6; j++) { const a = i * 7 + j, b = a + 7; ix.push(a, b, a + 1, a + 1, b, b + 1); } const g = new T3.BufferGeometry(); g.setAttribute('position', new T3.Float32BufferAttribute(p, 3)); g.setIndex(ix); g.computeVertexNormals(); o.add(mesh(g, mat(k % 2 ? '#ff8fc8' : '#ffc3e2', .8, 0, two))); }
    const w = mesh(new T3.TorusGeometry(28, 2.6, 12, 64), mat('#ff5fae', .4), 0, 4, 0, PI / 2); w.scale.y = .92; o.add(w); o.position.y = -9; return o; },
  trash() { const pts = [], o = group(); for (let i = 0; i <= 60; i++) { const t = i / 60; pts.push([34 - t * 4.5 + (sin(t * PI * 14) > 0 ? .7 : 0), 13 - t * 42]); } o.add(mesh(lathe(pts, 72), mat('#93a2ab', .38, .85, { envMapIntensity: 1.2, ...two })), mesh(new T3.TorusGeometry(34.4, 1.7, 12, 72), steel, 0, 13, 0, PI / 2), mesh(new T3.TorusGeometry(30, 1.5, 12, 72), steel, 0, -29, 0, PI / 2)); for (const s of [-1, 1]) { o.add(mesh(tube([[s * 33, 0, 8], [s * 40, -3, 6], [s * 40, -3, -6], [s * 33, 0, -8]], 1.4), steel)); } return o; },
  jersey: strip('#c9152b', '#fff', '#16275c', 'B'), teamB: strip('#f06a12', '#fff', '#1b1b20', 'B'), teamD: strip('#eef1f4', '#2a66c8', '#152c5e', 'D'),
  // The family's own bits: hair, glasses, pyjamas, hoodie
  hairB() { return hair(5.5, 29, 13, 28, 24, (p, i) => { const k = sin(p.x * .75 + p.z * .3) + sin(p.x * .31 - 1.3), c = C('#4b3524'); if (p.z > -4 && k > .75) c.set('#8c1846'); else if (p.y < 27) c.set('#6d543c'); return c; }, (p, q) => q.set(p.x * .02 + .1, p.z > 8 ? -.75 : -.1, p.z > 8 ? .55 : .3)); },
  hairD() { return hair(6.5, 28, 13, 27, 25, p => C(p.y < 27 ? '#4d3b2c' : '#33241a'), (p, q) => q.set(.75, p.z > 8 ? .55 : .1, .25)); },
  specs() { const m = mat('#08080c', .3), o = group(); for (const s of [-1, 1]) { const bx = (w, h, r, h0) => { const q = h0 || new T3.Shape(); q.moveTo(-w + r, h); q.lineTo(w - r, h); q.quadraticCurveTo(w, h, w, h - r); q.lineTo(w * .92, -h + r); q.quadraticCurveTo(w * .9, -h, w * .9 - r, -h); q.lineTo(-w * .9 + r, -h); q.quadraticCurveTo(-w * .9, -h, -w * .92, -h + r); q.lineTo(-w, h - r); q.quadraticCurveTo(-w, h, -w + r, h); return q; }; const q = bx(14.5, 11.5, 4); q.holes.push(bx(12.2, 9.3, 3, new T3.Path())); o.add(mesh(ext(q, 1.6, .5), m, s * 16, 0, 0, 0, s * .16), mesh(new T3.BoxGeometry(2, 3.4, 34), m, s * 31, 6, -19, 0, s * -.12)); } o.add(mesh(new T3.BoxGeometry(5, 2.6, 2.4), m, 0, 5, 1.6)); o.position.set(0, 4, 35); return o; },
  pjs() { return shirt((g, w, h) => { g.fillStyle = '#f3efe4'; g.fillRect(0, 0, w, h); for (let i = 0; i < 16; i++) { const x = i * 64 + 14; g.fillStyle = '#b81d31'; g.fillRect(x, 0, 7, h); g.fillRect(x + 11, 0, 7, h); for (let j = 0; j < 6; j++) tree(g, x + 40, j * 90 + (i % 2) * 45, 15); } g.fillStyle = '#d9d2c2'; g.fillRect(w / 2 - 3, 0, 6, h); g.fillStyle = '#b81d31'; g.beginPath(); g.moveTo(w / 2 - 78, 0); g.lineTo(w / 2, h * .5); g.lineTo(w / 2 + 78, 0); g.fill(); g.globalCompositeOperation = 'destination-out'; g.beginPath(); g.moveTo(w / 2 - 66, 0); g.lineTo(w / 2, h * .44); g.lineTo(w / 2 + 66, 0); g.fill(); g.globalCompositeOperation = 'source-over'; }); },
  hoodie() { const b = mat('#1469b4', .85), k = mat('#15161c', .7), o = group(shirt((g, w, h) => { g.fillStyle = '#1469b4'; g.fillRect(0, 0, w, h); g.fillStyle = 'rgba(5,30,70,.35)'; g.fillRect(0, h * .9, w, h * .1); g.strokeStyle = 'rgba(5,30,70,.5)'; g.lineWidth = 5; g.beginPath(); g.moveTo(w / 2 - 70, h * .82); g.lineTo(w / 2 - 48, h * .55); g.lineTo(w / 2 + 48, h * .55); g.lineTo(w / 2 + 70, h * .82); g.closePath(); g.stroke(); }));
    const c = mesh(new T3.TorusGeometry(20, 6.5, 16, 56), b, 0, 19, -1, PI / 2 + .3), h = mesh(new T3.SphereGeometry(1, 32, 24), b, 0, 15, -21); h.scale.set(21, 15, 9); o.add(c, h); for (const s of [-1, 1]) o.add(mesh(tube([[s * 6, 14, 24], [s * 7, 5, 28], [s * 7.5, -7, 30.5]], 1.1, 16), k), ball(1.7, k, s * 7.5, -8, 30.6)); return o; },
  cape() { const n = 40, k = 24, p = [], ix = []; for (let i = 0; i <= n; i++) { const u = i / n * 2 - 1; for (let j = 0; j <= k; j++) { const t = j / k, a = u * (1.5 + t * .1), w = 25 + t * 28; p.push(sin(a) * w, 23 - t * 56, -cos(a) * (18 + t * 10) + sin(u * 13) * 2.4 * t + 2); } } for (let i = 0; i < n; i++) for (let j = 0; j < k; j++) { const a = i * (k + 1) + j, b = a + k + 1; ix.push(a, a + 1, b, b, a + 1, b + 1); } const g = new T3.BufferGeometry(); g.setAttribute('position', new T3.Float32BufferAttribute(p, 3)); g.setIndex(ix); g.computeVertexNormals();
    const c = mesh(new T3.TorusGeometry(20.5, 3, 14, 56), mat('#b50f22', .55), 0, 20, 2, PI / 2 + .16); return group(mesh(g, mat('#d8142a', .5, 0, two)), c, mesh(ext(starShape(6), 1.2, .6), gold, 0, 15, 24)); }
};
function tree(g, x, y, r) { g.fillStyle = '#1f8a3c'; for (const [k, d] of [[.6, 0], [.85, .55], [1.1, 1.1]]) { g.beginPath(); g.moveTo(x, y - r + d * r * .7); g.lineTo(x + r * k * .8, y + d * r * .8); g.lineTo(x - r * k * .8, y + d * r * .8); g.fill(); } g.fillStyle = '#e0a52a'; g.fillRect(x - 3, y - r - 4, 6, 6); }
function hair(len, w, h, d, y, tint, comb) { const m = fur(blob(p => { p.x *= w; p.y = p.y * h + y; p.z *= d; if (p.y < y - 3) p.y = y - 3; }, 48, 32), 6, len, 18, { tint, comb, den: 1.1 }); m.position.z = -1; return m; }
function shirt(paint) { const t = canvasTex(1024, 512, paint), g = new T3.SphereGeometry(1, 72, 48, -PI / 2, PI * 2, .5, 1.95), a = g.attributes.position, p = V(0, 0, 0); for (let i = 0; i < a.count; i++) { p.fromBufferAttribute(a, i); bodyFn(p); const low = smooth(5, -25, p.y); a.setXYZ(i, p.x * (1.13 + low * .06), p.y * 1.02, p.z * (1.15 + low * .07)); } g.computeVertexNormals(); seam(g); return mesh(g, mat('#fff', .85, 0, { map: t, ...two, alphaTest: .5 })); }
const worn = {}, slots = { hat: head, face: head, body: torso };
const SLEEVE = { jersey: ['#c9152b', '#fff', 19], teamB: ['#f06a12', '#1b1b20', 19], teamD: ['#eef1f4', '#2a66c8', 19], pjs: ['#f3efe4', '#b81d31', 27], hoodie: ['#1469b4', '#0f4f8c', 29] }, sleeves = {};
function sleeve(id) { const [c, e, n] = SLEEVE[id]; return arms.map(a => { let m = mat(c, .82); if (id === 'pjs') m = mat('#fff', .85, 0, { map: canvasTex(256, 256, (g, w, h) => { g.fillStyle = c; g.fillRect(0, 0, w, h); for (let i = 0; i < 4; i++) { g.fillStyle = e; g.fillRect(i * 64, 0, 7, h); g.fillRect(i * 64 + 11, 0, 7, h); for (let j = 0; j < 4; j++) tree(g, i * 64 + 40, j * 70 + (i % 2) * 35, 11); } }) }); const k = mesh(limb(n, 11.4, 11.2), m, 0, .5, 0), b = mesh(new T3.TorusGeometry(9.6, 1.5, 10, 32), mat(e, .8), 0, -n * .5 - .1 - (n > 19 ? n * .25 : 0), 0, PI / 2); k.scale.set(1.04, 1, 1.04); const s = group(k, b); a.add(s); return s; }); }
// What he really has on: his clothes, plus Brooks's or Dadda's own hair, glasses and top where nothing covers them
function wearing(w) { const d = w.who === 'dadda', p = d || w.who === 'brooks'; return { hat: w.hat || (p ? d ? 'hairD' : 'hairB' : ''), face: w.face, body: w.body, specs: d && w.face !== 'shades' && w.face !== 'stars' ? 'specs' : '', top: p && !/jersey|team|trash/.test(w.body) ? d ? 'hoodie' : 'pjs' : '' }; }
Object.assign(slots, { specs: head, top: torso });
function dress(w0) { const w = wearing(w0); for (const k in slots) { const id = w[k]; for (const n in worn) if (worn[n].k === k) worn[n].o.visible = n === id; if (id && MAKE[id] && !worn[id]) { const o = MAKE[id](); worn[id] = { k, o }; slots[k].add(o); setShells(quality); } } for (const id in SLEEVE) { const on = w.body === id || w.top === id; if (on && !sleeves[id]) sleeves[id] = sleeve(id); if (sleeves[id]) sleeves[id].forEach(s => s.visible = on); } nose.visible = w.face !== 'nose'; }

const FURC = { black: ['#1b1920', '#5d5668'], purple: ['#5a22b4', '#a77be8'], blue: ['#0f58bd', '#6db4ff'], pink: ['#e0337f', '#ff9dc8'], green: ['#1c7d2c', '#7fdc88'], rainbow: ['#ffffff', '#fff0b8'] };

/* ---------- pose and picture ---------- */
let alt = null; // another skunk to show instead: { root, pose } (see blocks3d.js)
const LC = C('#000'); let quality = 1; setShells(1);
function pose(o, w, t) {
  const f = FURC[w.fur] || FURC.black, lk = o.look || [sin(t * .6) * .35, 0], talk = o.eat ? .3 + abs(sin(t * 18)) * .6 : o.talk || 0, walk = o.walk ? sin(t * 14) : 0;
  U.uC.value.set(f[0]); U.uC2.value.set(f[1]); U.uRb.value = w.fur === 'rainbow' ? 1 : 0; const kid = w.who === 'brooks', dad = w.who === 'dadda'; U.uGap.value = kid ? 1 : 0; U.uStub.value = dad ? 1 : 0; EYEM.uniforms.uSea.value = kid || dad ? 1 : 0; U.uOpen.value = min(1, kid ? max(.34, talk) : talk); U.uBlush.value = o.blush ? 1 : o.happy ? .6 : 0; U.uMud.value = o.mud || 0; U.uT.value = t; dress(w);
  lidM.color.set(w.fur === 'rainbow' ? '#ff7a1c' : f[0]).lerp(LC.set(f[1]), .4);
  let lid = o.shut ? 1 : o.happy ? 0 : o.dizzy ? .35 : o.sleepy ? .62 : .04; if (!o.shut && !o.happy && (t * .4 % 1) < .05) lid = 1; const low = lid === 1 ? .7 : o.happy ? .5 : o.dizzy ? .25 : 0;
  eyes.forEach((e, i) => { e.up.rotation.x = -1.12 + lid * 1.42; e.lo.rotation.x = PI + .95 - low * 1.0; e.lo.rotation.y = 0; const a = t * 9 + i * 2; e.b.rotation.set(o.dizzy ? sin(a) * .4 : lk[1] * .3 - .02, o.dizzy ? cos(a) * .4 : lk[0] * .42 - (i ? 1 : -1) * .1, 0); });
  EYEM.uniforms.uDil.value = o.happy || o.blush ? 1.2 : 1 + sin(t * .9) * .05;
  const br = sin(t * 2.4); torso.scale.set(1 + br * .012, 1 + br * .006, 1 + br * .02);
  head.rotation.set((o.dizzy ? sin(t * 5) * .12 : lk[1] * .16) + (o.eat ? sin(t * 18) * .04 : 0) + (o.shut && talk > .8 ? -.2 : 0), lk[0] * .32, (o.dizzy ? cos(t * 5) * .14 : sin(t * 1.1) * .03) + (o.ear ? -.12 : 0) + walk * .04); head.position.y = 28 + br * .5 + abs(walk) * 1.5;
  ears.forEach((e, i) => { const s = i ? 1 : -1; e.rotation.z = -s * .42 + ((t * .23 + i * .37) % 1 < .04 ? sin(t * 40) * .12 : 0); });
  arms.forEach((a, i) => { const s = i ? 1 : -1; let z = .5, x = -.12 + br * .02; if (o.up) { z = 2.4 + sin(t * 9 + i) * .08; x = -.1; } if (o.ear && i) { z = 2.32 + sin(t * 9) * .1; x = -.5; } if (o.walk) x = walk * s * .7; a.rotation.set(x, 0, s * z); paws[i].rotation.set(0, 0, o.up ? s * .1 : -s * .3); });
  feet.forEach((e, i) => { const s = i ? 1 : -1, k = walk * s; e.position.y = -53.5 + max(0, k) * 6; e.position.z = 6 + k * 5; e.rotation.x = -max(0, k) * .4; });
  tail.rotation.set(0, sin(t * 1.3) * .1, sin(t * (o.walk ? 9 : 2.6)) * (o.happy ? .1 : .055)); root.rotation.set(.05, o.yaw || 0, 0);
  // Copying someone in front of the camera: arms, head and lean come from them
  if (o.cam) { const c = o.cam; arms.forEach((a, i) => a.rotation.set(-.08, 0, (i ? 1 : -1) * min(2.6, max(-.1, i ? c.R : c.L)))); head.rotation.set(c.pitch * .5, c.yaw * .7, c.roll - c.lean * .6); root.rotation.z = c.lean * .7; }
}
// Photographs any other model on its own. b is the square it fills in game units (y down); out is the canvas to draw on.
function sprite(o, b, px, out) {
  EYEM.uniforms.uSea.value = 0; const need = px + 4; if (need > size) { size = need; R.setSize(size, size, false); }
  const d = b.s / 2 / Math.tan(FOV * PI / 360), p = cam.position.clone(), n = cam.near, f = cam.far; root.visible = false; if (alt) alt.root.visible = false; scene.add(o);
  cam.position.set(b.x + b.s / 2, -(b.y + b.s / 2), d); cam.near = d * .5; cam.far = d * 1.6; cam.updateProjectionMatrix();
  R.setScissorTest(true); R.setViewport(0, size - px, px, px); R.setScissor(0, size - need, need, need); R.clear(); R.setScissor(0, size - px, px, px); R.render(scene, cam);
  scene.remove(o); root.visible = !alt; if (alt) alt.root.visible = true; cam.position.copy(p); cam.near = n; cam.far = f; cam.updateProjectionMatrix();
  out.width = out.height = px; out.getContext('2d').drawImage(cv, 0, 0, px, px, 0, 0, px, px);
}
return {
  cv, BOX, sprite, wearing, kit: { T3, V, C, fur: (...a) => { const m = fur(...a); furs[furs.length - 1].fixed = 1; return m; }, blob, limb, seam, mat, mesh, group, ball, lathe, tube, ext, starShape, canvasTex, gold, steel, smooth, EYEM, MAKE, setShells: () => { for (const f of furs) if (f.fixed && !f.done) { f.done = 1; const n = f.shells, a = new Float32Array(n); for (let i = 0; i < n; i++) a[i] = i / n; f.g.setAttribute('shell', new T3.InstancedBufferAttribute(a, 1)); f.g.instanceCount = n; } } }, get lost() { return lost; }, set alt(a) { alt = a; root.visible = false; scene.add(a.root); },
  // Sets the canvas size once, up front: changing it later pauses the game
  room(px) { size = max(size, Math.round(px) + 4); R.setSize(size, size, false); },
  // Draws him px wide in the corner of cv. Copy it out straight away.
  shot(o, w, t, px) { px = max(32, Math.round(px)); if (px + 4 > size) { size = px + 4; R.setSize(size, size, false); } (alt ? alt.pose : pose)(o, w, t); R.setScissorTest(true); R.setViewport(0, size - px, px, px); R.setScissor(0, size - px - 4, px + 4, px + 4); R.clear(); /* a little extra, so an older bigger picture never shows at the edge */ R.setScissor(0, size - px, px, px); R.render(scene, cam); return px; },
  get quality() { return quality; }, set quality(q) { quality = q; setShells(q); }
};
} };
