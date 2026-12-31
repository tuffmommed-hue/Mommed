// 3D Downtown Dubai from open map data. window.draw(t) renders the frame at t seconds.
import * as T from "three";
const W = 1080 * SC, H = 1920 * SC, LOC = new URLSearchParams(location.search).get("loc");
// PL: one shot per place. k = fireworks scale, cam = [seconds, camera x y z, look x y z, day]
const PL = {
  rak: { k: 1.15, cam: [[0, -1250, 700, 1500, 60, 200, 0, 0], [1.7, -850, 420, 1250, 0, 330, 0, 0]] },
  gv: { k: .42, cam: [[0, 560, 330, 800, 60, 110, 0, 0], [1.7, 380, 200, 620, 60, 150, 0, 0]] },
  saad: { k: 2.7, cam: [[0, -4500, 420, 2080, -2300, 470, 900, 0], [1.7, -4300, 330, 1960, -2200, 560, 850, 0]] },
  palm2: { k: 1.7, cam: [[0, 2300, 2100, 4900, 500, 200, 1100, 0], [3.2, 1500, 1500, 4000, 400, 400, 900, 0]] },
  palm: { k: .5, cam: [[0, -420, 420, -900, 60, 120, 60, 0], [1.7, -250, 260, -720, 30, 170, 40, 0]] },
  yas: { k: 2.1, cam: [[0, 900, 900, -4100, 150, 330, -900, 0], [1.7, 760, 640, -3750, 130, 480, -900, 0]] },
  baa: { k: .5, cam: [[0, 560, 190, 520, 0, 210, 0, 0], [1.7, 330, 130, 520, 0, 235, 0, 0]] },
  dt: { k: 1, cam: [[0, -900, 500, 1250, 0, 430, 0, 0], [3.4, -330, 330, 1150, 0, 450, 0, 0]] },
  one: { k: 1, cam: [[0, 700, 260, 1000, 0, 430, 0, 0], [2.6, 380, 200, 900, 0, 470, 0, 0]] },
  ty: { k: 1, path: [[0, 60, 270, 2150, 0, 380, 0, 0, 0, 0], [1.8, 220, 330, 1950, 0, 385, 0, 0, 0, 0], [4.8, 700, 480, 1750, 0, 370, 0, .62, 1, 0], [12, 1500, 760, 500, 0, 380, 0, 1, .55, 0], [22, 500, 820, -1550, 0, 360, 0, 1, .2, 0], [30, -1350, 700, -650, 0, 370, 0, 1, .6, 0], [38.5, -1250, 520, 750, 0, 380, 0, .6, 1, 0], [42.6, -700, 380, 1150, 0, 420, 0, .02, .6, .1], [44.8, -350, 320, 1170, 0, 450, 0, 0, 0, 1], [51, 150, 260, 980, 0, 480, 0, 0, 0, 1]] },
}[LOC];
const D = await (await fetch(PL && !["dt", "one", "ty"].includes(LOC) ? `p_${LOC.replace("2", "")}.json` : "scene.json")).json(), K = PL ? PL.k : 1, BR = { palm2: 3.2, rak: 2.6, saad: 2.4, yas: 2 }[LOC] || 1;
const R = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); R.setSize(W, H); document.body.append(R.domElement);
R.outputColorSpace = T.LinearSRGBColorSpace; R.autoClear = false;
const sc = new T.Scene(), cam = new T.PerspectiveCamera(48, W / H, 2, 9000), V3 = T.Vector3, C = h => new T.Color(h);
const cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (t, a, b) => { const x = cl((t - a) / (b - a)); return x * x * (3 - 2 * x); }, mix = (a, b, k) => a + (b - a) * k;
const rnd = s => { const x = Math.sin(s * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const U = { day: { value: 0 }, z1: { value: 0 }, z2: { value: 0 }, fl: { value: C(0) }, fog: { value: C(0) }, t: { value: 0 }, hide: { value: new V3(1e6, 0, 0) } };

// buildings
const pos = [], nor = [], dat = [];
function ext(q, y0, h, z, s) {
  const n = q.length / 2, p = []; for (let i = 0; i < n; i++) p.push(new T.Vector2(q[2 * i], q[2 * i + 1]));
  if (T.ShapeUtils.isClockWise(p)) p.reverse();
  let u = 0; for (let i = 0; i < n; i++) {
    const a = p[i], b = p[(i + 1) % n], l = a.distanceTo(b); if (l < .1) continue; const nx = (b.y - a.y) / l, nz = -(b.x - a.x) / l;
    for (const [v, y, uu] of [[a, y0, u], [a, h, u], [b, h, u + l], [a, y0, u], [b, h, u + l], [b, y0, u + l]]) { pos.push(v.x, y, v.y); nor.push(nx, 0, nz); dat.push(uu, h, z, s); } u += l;
  }
  for (const f of T.ShapeUtils.triangulateShape(p, [])) for (const i of [f[0], f[2], f[1]]) { pos.push(p[i].x, h, p[i].y); nor.push(0, 1, 0); dat.push(-1, h, z, s); }
}
D.B.forEach(([h, z, q, y0], i) => ext(q, y0 || 0, h, z, rnd(i)));
const quad = (a, b, c, d, z, s, u0, u1, h) => { const n = new V3().subVectors(b, a).cross(new V3().subVectors(d, a)).normalize(); for (const [p, u] of [[a, u0], [b, u1], [c, u1], [a, u0], [c, u1], [d, u0]]) { pos.push(p.x, p.y, p.z); nor.push(n.x, n.y, n.z); dat.push(u, h, z, s); } };
for (const [kind, ...a] of D.lm || []) {
  if (kind == "sail") { // Burj Al Arab: two wings from the mast, a white sail between them
    const [ax, az, bx, bz, cx, cz] = a, N = 40, H0 = 305, f = y => Math.pow(Math.max(0, 1 - Math.pow(y / H0, 2.1)), .62), mx = (bx + cx) / 2 - ax, mz = (bz + cz) / 2 - az, ml = Math.hypot(mx, mz);
    const at = (y, u) => { const k = f(y), x = mix(bx, cx, u) - ax, z = mix(bz, cz, u) - az, b = Math.sin(u * Math.PI) * 20; return new V3(ax + (x + mx / ml * b) * k, y, az + (z + mz / ml * b) * k); }, A = y => new V3(ax, y, az);
    for (let i = 0; i < N; i++) { const y = i / N * H0, Y = (i + 1) / N * H0; for (const u of [0, 1]) quad(A(y), at(y, u), at(Y, u), A(Y), 6, .4, 0, 100 * f(y), 1e3); for (let j = 0; j < 12; j++) quad(at(y, j / 12), at(y, (j + 1) / 12), at(Y, (j + 1) / 12), at(Y, j / 12), 5, .5, j * 5, j * 5 + 5, 1e3); }
    const sq = (x, z, r) => [x - r, z - r, x + r, z - r, x + r, z + r, x - r, z + r]; ext(sq(ax, az, 3), 0, 321, 5, .5); ext(sq(ax + mx * .25, az + mz * .25, 16), 196, 204, 5, .5);
    const isl = []; for (let i = 0; i < 20; i++) isl.push(Math.cos(i / 20 * 6.283) * 95, Math.sin(i / 20 * 6.283) * 95); ext(isl, 0, 5, 0, .5);
  }
  if (kind == "dome") { const [x, z] = a, n = 40, m = 8, p = (i, j) => { const r = 95 * Math.max(j, .15) / m, an = i / n * 6.283; return new V3(x + Math.cos(an) * r, 12 + 27 * Math.sqrt(1 - (j / m) ** 2 * .96), z + Math.sin(an) * r); }; for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) quad(p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1), 5, .5, i * 4, i * 4 + 4, 1e3); }
  if (kind == "fins") { const [x, z] = a; [70, 95, 123, 100, 78].forEach((h, i) => { const X = x + (i - 2) * 38; for (let j = 0; j < 10; j++) { const w = t => 15 * (1 - t) ** .7 + .6, y = j / 10, Y = (j + 1) / 10; for (const s of [-1, 1]) quad(new V3(X - w(y), y * h, z + s * 4), new V3(X + w(y), y * h, z + s * 4), new V3(X + w(Y), Y * h, z + s * 4), new V3(X - w(Y), Y * h, z + s * 4), 5, .5, 0, 8, 1e3); } }); }
}
const nb = pos.length / 3; D.burj.forEach(([h, q]) => ext(q, 0, h, 3, .5));
{ const s = [], k = 10; for (let i = 0; i < k; i++) s.push(Math.cos(i / k * 6.283) * 2.2, Math.sin(i / k * 6.283) * 2.2); }
const bg = new T.BufferGeometry(); bg.setAttribute("position", new T.Float32BufferAttribute(pos, 3)); bg.setAttribute("normal", new T.Float32BufferAttribute(nor, 3)); bg.setAttribute("dat", new T.Float32BufferAttribute(dat, 4));
const FOG = `vec3 fg(vec3 c,vec3 p){float d=distance(p,cameraPosition);return mix(c,fog,1.-exp(-pow(d/${BR > 1 ? 9000 : 3600}.,2.)));}`;
const bm = new T.ShaderMaterial({ side: T.DoubleSide, uniforms: U, vertexShader: `attribute vec4 dat;varying vec4 d;varying vec3 p,n;void main(){d=dat;p=position;n=normal;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`,
  fragmentShader: `varying vec4 d;varying vec3 p,n;uniform float day,z1,z2,t;uniform vec3 fl,fog,hide;${FOG}
  float h(vec2 q){return fract(sin(dot(q,vec2(12.9898,78.233)))*43758.5453);}
  void main(){ if(d.z<2.5&&distance(p.xz,hide.xy)<hide.z)discard; bool roof=d.x<0.; float s=floor(d.w*997.+.5)/997.; vec3 N=normalize(n);
   float sun=max(0.,dot(N,normalize(vec3(-.75,.45,.35))));
   vec3 base=mix(vec3(.62,.52,.40),vec3(.80,.71,.57),s); vec3 dc=base*(.34+.85*sun)*vec3(1.05,1.,.9);
   vec3 nc=mix(vec3(.050,.060,.105),vec3(.085,.09,.14),s)*(roof?.7:1.)+vec3(.26,.125,.035)*exp(-p.y/20.);
   vec2 g=vec2(d.x/4.2,p.y/3.8),c=floor(g),f=fract(g); float fw=max(fwidth(g.x),fwidth(g.y));
   float lit=0.; if(!roof){float r=h(c+s*91.7); float w=step(.18,f.x)*step(f.x,.82)*step(.25,f.y)*step(f.y,.8); float on=step(.50+.18*s,r); lit=mix(w*on,.13,smoothstep(.35,1.1,fw));}
   vec3 wc=mix(vec3(1.,.72,.38),vec3(.8,.9,1.),step(.78,h(c+7.+s*13.)));
   nc+=wc*lit*1.15; dc-=(!roof&&fw<1.)?vec3(.10)*step(.2,f.x)*step(.25,f.y)*(1.-smoothstep(.4,1.,fw)):vec3(0.);
   if(d.z>2.5&&d.z<3.5){ float k=.55+.45*step(.35,fract(p.y/7.)); vec3 L=mix(vec3(.55,.62,.85),vec3(1.),p.y/828.); nc=L*(.62*k+.25*max(0.,dot(N,vec3(.3,0.,.95))))*(roof?1.2:1.); dc=vec3(.70,.74,.80)*(.45+.7*sun); }
   if(d.z>3.5&&d.z<4.5) nc=vec3(.72,.05,.05)*(roof?.72+.1*step(.5,fract((p.x+p.z)/26.)):.45)+wc*lit*.4;
   if(d.z>4.5&&d.z<5.5) nc=mix(vec3(.42,.52,1.),vec3(1.,.96,.95),smoothstep(0.,240.,p.y))*(.52+.16*step(.3,fract(p.y/7.6)))*(.75+.35*abs(N.x*.6+N.z*.8));
   if(d.z>5.5&&d.z<6.5) nc=nc*1.3+vec3(.46,.29,.13)*(roof?.45:.55+.5*lit);
   if(d.z>6.5) nc=(.5+.5*cos(6.283*(s*3.+vec3(0.,.33,.67))))*(roof?.35:.55+.35*step(.5,f.x))+wc*lit*.5;
   float dt=distance(p,vec3(0.,520.,0.)); nc+=fl*(.05+.30*max(0.,dot(N,normalize(vec3(0.,520.,0.)-p))))*exp(-dt/900.)*(d.z>2.5?.4:1.);
   float zz=d.z>.5&&d.z<1.5?z1:(d.z>1.5&&d.z<2.5?z2:0.); if(zz>0.){ float e=smoothstep(d.y-5.,d.y,p.y); nc=mix(nc,nc*1.5+vec3(.62,.42,.12)*(roof?.9:.30+.8*e+.8*lit),zz); }
   gl_FragColor=vec4(fg(mix(nc*${BR.toFixed(1)},dc,day),p),1.);}` });
const bld = new T.Mesh(bg, bm); bld.frustumCulled = false; sc.add(bld);

// ground, water
const gm = (n, dd, y, k = 0) => new T.ShaderMaterial({ side: T.DoubleSide, uniforms: U, vertexShader: `varying vec3 p;void main(){p=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`,
  fragmentShader: `varying vec3 p;uniform float day,t;uniform vec3 fl,fog;${FOG} void main(){vec3 c=mix(vec3(${n}),vec3(${dd}),day); float r=${k ? "1.5*(.8+.2*sin(p.x*.05+p.z*.21+t*2.+2.*sin(p.x*.013))*(1.-smoothstep(150.,900.,distance(p,cameraPosition))))" : ".22"}; c+=fl*r*.35*exp(-length(p.xz)/900.); gl_FragColor=vec4(fg(c,p),1.);}` });
const gr = new T.PlaneGeometry(16000, 16000); gr.rotateX(-Math.PI / 2); gr.translate(0, -1, 0); sc.add(new T.Mesh(gr, gm(BR > 1 ? ".20,.165,.135" : ".040,.036,.046", ".74,.64,.49")));
const wp = []; const v2 = q => { const p = []; for (let i = 0; i < q.length; i += 2) p.push(new T.Vector2(q[i], q[i + 1])); return p; }; for (const Q of D.water) { const o = v2(Q[0].length ? Q[0] : Q), hs = Q[0].length ? Q[1].map(v2) : [], p = o.concat(...hs); for (const f of T.ShapeUtils.triangulateShape(o, hs)) for (const i of f) wp.push(p[i].x, .3, p[i].y); }
const wg = new T.BufferGeometry(); wg.setAttribute("position", new T.Float32BufferAttribute(wp, 3)); sc.add(new T.Mesh(wg, gm(".020,.060,.115", ".10,.42,.46", 0, 1)));

// roads
function ribbon(lines, wd, y) {
  const p = [], a = []; let base = 0;
  for (const [w, q] of lines) { let u = 0; for (let i = 0; i + 3 < q.length; i += 2) { const x = q[i], z = q[i + 1], X = q[i + 2], Z = q[i + 3], l = Math.hypot(X - x, Z - z); if (l < .1) continue; const h = w * wd / 2, nx = -(Z - z) / l * h, nz = (X - x) / l * h, ex = (X - x) / l * h * .4, ez = (Z - z) / l * h * .4;
      for (const [c, d, s, v] of [[x - ex, z - ez, 1, 0], [x - ex, z - ez, -1, 0], [X + ex, Z + ez, 1, 1], [x - ex, z - ez, -1, 0], [X + ex, Z + ez, -1, 1], [X + ex, Z + ez, 1, 1]]) { p.push(c + nx * s, y, d + nz * s); a.push(s, u + v * l, (x * x + z * z) ** .5); } u += l; } }
  const g = new T.BufferGeometry(); g.setAttribute("position", new T.Float32BufferAttribute(p, 3)); g.setAttribute("a", new T.Float32BufferAttribute(a, 3)); return g;
}
const road = new T.Mesh(ribbon(D.roads, 1, .8), new T.ShaderMaterial({ side: T.DoubleSide, uniforms: U, vertexShader: `attribute vec3 a;varying vec3 p,b;void main(){p=position;b=a;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`,
  fragmentShader: `varying vec3 p,b;uniform float day,t;uniform vec3 fog;${FOG} void main(){float e=1.-abs(b.x); float nr=1.-smoothstep(500.,1300.,distance(p,cameraPosition)); float ln=smoothstep(.06,.02,abs(abs(b.x)-.33))*step(.5,fract(b.y/14.))*nr; vec3 n=vec3(.30,.17,.065)*(.5+.8*e)+vec3(.35)*ln; gl_FragColor=vec4(fg(mix(n*${BR.toFixed(1)},vec3(.50,.46,.40)+vec3(.3)*ln,day),p),1.);}` })); sc.add(road);
const mg = ribbon(D.metro.map(q => [9, q]), 1, 15), met = new T.Mesh(mg, new T.ShaderMaterial({ side: T.DoubleSide, uniforms: U, vertexShader: `attribute vec3 a;varying vec3 p,b;void main(){p=position;b=a;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`,
  fragmentShader: `varying vec3 p,b;uniform float day,t;uniform vec3 fog;${FOG} void main(){float dir=b.x>0.?1.:-1.; float tr=step(fract(b.y/620.+dir*t*.075+.3*dir),.13)*step(abs(abs(b.x)-.5),.3); vec3 n=mix(vec3(.20,.22,.30),vec3(1.,.97,.85)*(.7+.5*step(.3,fract(b.y/9.))),tr); gl_FragColor=vec4(fg(mix(n,mix(vec3(.66,.60,.50),vec3(.95),tr),day),p),1.);}` })); sc.add(met);
const reds = {}, mk = (k, lines) => {
  const u = { on: { value: 0 }, t: U.t, gain: { value: 1 }, day: U.day }, g = ribbon(lines, 2.6, 3), o = [];
  for (const top of [0, 1]) { const m = new T.Mesh(g, new T.ShaderMaterial({ side: T.DoubleSide, transparent: true, depthWrite: false, depthTest: !top, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, uniforms: { ...u, top: { value: top ? .22 : 1 } },
      vertexShader: `attribute vec3 a;varying vec3 b;void main(){b=a;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`,
      fragmentShader: `varying vec3 b;uniform float on,t,gain,top,day;void main(){float e=1.-abs(b.x),c=smoothstep(.45,.75,e),k=smoothstep(0.,.25,on*1.35-b.z/2600.); float pu=.86+.14*sin(b.y*.02-t*5.); vec3 col=vec3(1.,.05,.03)*(.35*e+.95*c)*pu+vec3(1.,.55,.35)*smoothstep(.85,1.,e)*.5; float A=clamp((c*.95+e*.3)*day+c*.6,0.,1.); gl_FragColor=vec4(col*k*gain*top,A*k*top);}` })); m.renderOrder = 5 + top; m.frustumCulled = false; sc.add(m); o.push(m); }
  reds[k] = { u, o };
};
for (const k in D.red) mk(k, D.red[k].map(q => [k == "szr" ? 24 : k == "suk" ? 17 : 14, q]));

// traffic on Sheikh Zayed Road and the roads around
const PT = (n, blend = T.AdditiveBlending, dt = true) => { const g = new T.BufferGeometry(); for (const [k, s] of [["position", 3], ["c", 3], ["s", 1]]) g.setAttribute(k, new T.BufferAttribute(new Float32Array(n * s), s).setUsage(T.DynamicDrawUsage));
  const m = new T.Points(g, new T.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: dt, blending: blend, uniforms: { H: { value: H } }, vertexShader: `attribute vec3 c;attribute float s;varying vec3 v;uniform float H;void main(){v=c;vec4 q=viewMatrix*vec4(position,1.);gl_Position=projectionMatrix*q;gl_PointSize=s<=0.?0.:clamp(s*H/-q.z*1.12,1.6,H*.05);}`,
    fragmentShader: `varying vec3 v;void main(){float r=length(gl_PointCoord-.5)*2.;float a=pow(max(0.,1.-r),1.6);gl_FragColor=vec4(v*a*1.6,1.);}` })); m.frustumCulled = false; m.renderOrder = 9; sc.add(m); return m; };
const cars = []; { let i = 0; for (const [w, q] of [...(D.red.szr || []).map(q => [17, q]), ...(D.red.around || D.roads.filter(r => r[0] >= 12).map(r => r[1])).map(q => [10, q])]) { const L = [0]; for (let j = 2; j < q.length; j += 2) L.push(L[L.length - 1] + Math.hypot(q[j] - q[j - 2], q[j + 1] - q[j - 1])); const tot = L[L.length - 1]; for (let d = 0; d < tot; d += 11) { i++; cars.push([q, L, tot, d + rnd(i) * 7, (rnd(i + .3) - .5) * w * .95, rnd(i + .6)]); } } }
const CP = PT(cars.length);
function traffic(t, on) { CP.visible = on > 0; if (!on) return; const p = CP.geometry.attributes; cars.forEach(([q, L, tot, d0, off, r], i) => { const d = (d0 + t * (2 + 3 * r)) % tot; let j = 1; while (L[j] < d) j++; const k = (d - L[j - 1]) / (L[j] - L[j - 1] || 1), x = q[2 * j - 2], z = q[2 * j - 1], X = q[2 * j], Z = q[2 * j + 1], l = Math.hypot(X - x, Z - z) || 1;
    p.position.setXYZ(i, mix(x, X, k) - (Z - z) / l * off, 4, mix(z, Z, k) + (X - x) / l * off); const f = on * (r > .55 ? 1 : .9); r > .5 ? p.c.setXYZ(i, f, .06 * f, .03 * f) : p.c.setXYZ(i, f, .85 * f, .6 * f); p.s.setX(i, 4.5); }); for (const k in p) p[k].needsUpdate = true; }

// fireworks: shells above and beside the tower plus jets from its sides
const PAL = [[1, .78, .35], [1, .25, .3], [.35, .75, 1], [.45, 1, .5], [1, .45, .95], [1, .95, .85], [.7, .45, 1]], NP = 130, TR = 7, SH = 26, FP = PT(SH * NP * TR + 24 * 40 * TR);
function fire(t, amt) {
  FP.visible = amt > 0; const p = FP.geometry.attributes; let n = 0; const F = [0, 0, 0]; if (amt > 0) {
    for (let s = Math.floor(t / .13) - 24; s <= Math.floor(t / .13); s++) { const a0 = t - s * .13 - rnd(s) * .1; if (a0 < 0 || a0 > 2.6 || rnd(s + .77) > amt) continue;
      const an = rnd(s + .1) * 6.283, up = rnd(s + .2), rr = 60 + 260 * rnd(s + .3), cx = Math.cos(an) * rr, cz = Math.sin(an) * rr, cy = 480 + 560 * up, RR = 110 + 110 * rnd(s + .4), P = PAL[Math.floor(rnd(s + .5) * 7)], P2 = PAL[Math.floor(rnd(s + .6) * 7)], ring = rnd(s + .9) > .75, fl = Math.exp(-a0 * 3.5); F[0] += P[0] * fl; F[1] += P[1] * fl; F[2] += P[2] * fl;
      for (let i = 0; i < NP; i++) { const y = 1 - 2 * (i + .5) / NP, r = Math.sqrt(1 - y * y), th = i * 2.39996, k = ring ? 1 : .75 + .25 * rnd(i + s); for (let q = 0; q < TR; q++) { const a = a0 - q * .034; if (a < 0) continue; const e = RR * k * (1 - Math.exp(-2.7 * a)), b = Math.pow(cl(1 - a0 / 2.5), 1.3) * Math.pow(.68, q) * (a0 > 1.4 ? .55 + .45 * rnd(i + Math.floor(t * 24)) : 1), Q = i % 3 ? P : P2;
          p.position.setXYZ(n, K * (cx + Math.cos(th) * r * e), K * (cy + y * e - 16 * a * a), K * (cz + Math.sin(th) * r * e)); p.c.setXYZ(n, Q[0] * b, Q[1] * b, Q[2] * b); p.s.setX(n++, K * (q ? 7.5 : 10)); } } }
    if (D.burj.length) for (let j = 0; j < 24; j++) for (let i = 0; i < 40; i++) { const h = 90 + j * 28, s = j * 40 + i, a = (t * 1.1 + rnd(s)) % 1; if (rnd(s + .5 + Math.floor(t * 1.4 + j * .08)) > .75 * amt) continue; const an = (i % 6) / 6 * 6.283 + .5 + .25 * (rnd(s + .2) - .5), w = mix(38, 6, h / 780), P = PAL[(Math.floor(t * 1.4 + j * .08) * 3) % 7];
      for (let q = 0; q < TR; q++) { const b = a - q * .032; if (b < 0) continue; const e = w + 125 * (1 - Math.exp(-2.4 * b)), f = (1 - a) * Math.pow(.68, q); p.position.setXYZ(n, Math.cos(an) * e, h + 60 * b - 75 * b * b, Math.sin(an) * e); p.c.setXYZ(n, P[0] * f, P[1] * f, P[2] * f); p.s.setX(n++, 6.5); } }
  }
  FP.geometry.setDrawRange(0, n); for (const k in p) p[k].needsUpdate = true; U.fl.value.setRGB(...F.map(x => Math.min(1.5, x * .45) * cl(amt * 2)));
}

// Global Village wheel and lights
const wh = (D.lm || []).find(a => a[0] == "wheel"), GP = wh && PT(1500);
function lights(t) { const p = GP.geometry.attributes, [, x, z] = wh; for (let i = 0; i < 1500; i++) { if (i < 700) { const an = i / 700 * 6.283 + t * .5, r = i % 5 ? 48 - (i % 5 == 1 ? 4 : 0) : 48 * rnd(i), q = i % 5 ? an : Math.floor(rnd(i + .5) * 16) / 16 * 6.283 + t * .5; p.position.setXYZ(i, x + Math.cos(q) * r, 54 + Math.sin(q) * r, z); } else p.position.setXYZ(i, (rnd(i) - .5) * 760, 3 + 14 * rnd(i + .7), (rnd(i + .4) - .5) * 600); const P = PAL[Math.floor((i < 700 ? i / 100 + t * 2 : rnd(i + .2) * 7)) % 7]; p.c.setXYZ(i, ...P); p.s.setX(i, i < 700 ? 4.5 : 5.5); } for (const k in p) p[k].needsUpdate = true; }

// markers and balcony (a second scene drawn on top, in camera space)
function tex(w, h, f) { const c = document.createElement("canvas"); c.width = w; c.height = h; f(c.getContext("2d")); const t = new T.CanvasTexture(c); t.anisotropy = 4; return t; }
const stop = new T.Sprite(new T.SpriteMaterial({ depthTest: false, map: tex(256, 256, g => { g.fillStyle = "#fff"; g.beginPath(); g.arc(128, 128, 124, 0, 7); g.fill(); g.fillStyle = "#e0101c"; g.beginPath(); g.arc(128, 128, 110, 0, 7); g.fill(); g.fillStyle = "#fff"; g.fillRect(50, 106, 156, 44); }) })); stop.renderOrder = 20; sc.add(stop);
const ui = new T.Scene(), uc = new T.OrthographicCamera(-.5, .5, 1920 / 1080 / 2, -1920 / 1080 / 2, -10, 10);
const bal = new T.Mesh(new T.PlaneGeometry(1.12, 1.12 * 1920 / 1080), new T.MeshBasicMaterial({ transparent: true, map: tex(1080, 1920, g => {
  g.fillStyle = "#05060a"; g.fillRect(0, 1770, 1080, 150); g.fillRect(0, 0, 46, 1920); g.fillRect(1034, 0, 46, 1920); g.fillRect(0, 0, 1080, 40);
  g.fillStyle = "rgba(120,160,210,.10)"; g.fillRect(46, 1440, 988, 330); g.fillStyle = "rgba(190,215,255,.55)"; g.fillRect(46, 1424, 988, 7); g.fillStyle = "#0b0d13"; g.fillRect(46, 1431, 988, 20); for (const x of [300, 545, 790]) g.fillRect(x, 1440, 9, 330);
  const G = g, pc = document.createElement("canvas"); pc.width = 1080; pc.height = 1920; g = pc.getContext("2d");
  const man = (x, y, k, arm) => { g.save(); g.translate(x, y); g.scale(k, k); g.fillStyle = "#030408"; g.beginPath(); g.ellipse(0, -430, 47, 58, 0, 0, 7); g.fill(); g.fillRect(-20, -385, 40, 45); g.beginPath(); g.moveTo(-108, -300); g.quadraticCurveTo(-95, -352, -20, -358); g.lineTo(20, -358); g.quadraticCurveTo(95, -352, 108, -300); g.lineTo(100, 40); g.lineTo(-100, 40); g.fill();
    if (arm) { g.lineWidth = 40; g.lineCap = "round"; g.strokeStyle = "#030408"; g.beginPath(); g.moveTo(arm * 88, -300); g.lineTo(arm * 150, -400); g.lineTo(arm * 128, -520); g.stroke(); } g.restore(); };
  man(330, 1790, 1.08, 0); man(530, 1790, .98, 0); g.fillStyle = "#030408"; g.beginPath(); g.moveTo(476, 1330); g.quadraticCurveTo(530, 1270, 586, 1330); g.lineTo(600, 1500); g.lineTo(462, 1500); g.fill(); man(745, 1790, .66, 1);
  G.shadowColor = "rgba(205,190,255,1)"; for (const b of [26, 7]) { G.shadowBlur = b; G.drawImage(pc, 0, 0); }
}) })); ui.add(bal);

// sky
const sky = new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { ...U, inv: { value: new T.Matrix4() } }, vertexShader: `varying vec3 r;uniform mat4 inv;void main(){vec4 q=inv*vec4(position.xy,1.,1.);r=q.xyz/q.w-cameraPosition;gl_Position=vec4(position.xy,.999,1.);}`,
  fragmentShader: `varying vec3 r;uniform float day;uniform vec3 fl,fog;void main(){float y=normalize(r).y;vec3 n=mix(fog,vec3(.006,.009,.028),smoothstep(-.02,.45,y))+fl*.05*exp(-abs(y-.2)*3.);vec3 d=mix(fog,vec3(.30,.52,.78),smoothstep(0.,.5,y));gl_FragColor=vec4(mix(n,d,day),1.);}` })); sky.frustumCulled = false; sky.renderOrder = -10; sc.add(sky);

// camera path: [time, camera x y z, look x y z, day]; "cut" starts a new shot
const [sx, sz] = D.station;
const P = [
  [[0, 700, 760, 1500, 0, 430, 0, 0], [2.6, 420, 700, 1420, 0, 440, 0, 0], [4.05, 230, 520, 1000, 0, 420, 0, 0]],
  [[4.05, -200, 2300, 1500, -40, 0, 60, 1], [6.2, -330, 1900, 1250, -60, 40, 20, 1], [8.45, -620, 900, 260, sx, 30, sz, .62], [9.3, -890, 300, -130, sx + 70, 60, sz - 30, .5], [11.35, -930, 230, -230, sx + 110, 70, sz - 10, .3], [12.3, 700, 720, -2850, 520, 60, -1750, .06], [13.6, 860, 600, -2790, 490, 70, -1650, 0], [14.6, 1250, 640, -1050, 330, 90, -250, 0], [16.6, 1330, 560, -760, 300, 110, -230, 0], [17.8, 720, 620, -2700, -120, 90, -1150, 0], [19.8, 480, 430, -2230, -250, 110, -800, 0]],
  [[19.8, 170, 215, 1010, 0, 420, 0, 0], [23.95, 130, 225, 960, 0, 440, 0, 0]],
  [[23.95, 1250, 900, 1250, 80, 180, 0, 0], [25.85, 900, 860, 1450, 40, 180, 60, 0], [27, -500, 900, 2550, -350, 120, 1050, 0], [28.7, -900, 860, 2500, -350, 140, 1000, 0]],
  [[28.7, -1000, 150, -90, -330, 60, -560, 0], [30.95, -900, 130, -200, -260, 70, -620, 0]],
  [[30.95, 110, 235, 900, 0, 470, 0, 0], [33.85, 60, 260, 820, 0, 490, 0, 0], [40.5, 20, 280, 760, 0, 500, 0, 0]]];
function camAt(t) { let s = P[0]; for (const q of P) if (t >= q[0][0]) s = q; let i = 0; while (i < s.length - 2 && t >= s[i + 1][0]) i++; const a = s[i], b = s[i + 1], p0 = s[i - 1] || a, p3 = s[i + 2] || b, h = b[0] - a[0], k = cl((t - a[0]) / h);
  return a.map((v, j) => { if (!j) return t; const m = (x, y) => (y[0] - x[0] ? (y[j] - x[j]) / (y[0] - x[0]) : 0), m0 = (p0 === a ? m(a, b) : (m(p0, a) + m(a, b)) / 2) * .7 * h, m1 = (p3 === b ? m(a, b) : (m(a, b) + m(b, p3)) / 2) * .7 * h, k2 = k * k, k3 = k2 * k; return (2 * k3 - 3 * k2 + 1) * v + (k3 - 2 * k2 + k) * m0 + (3 * k2 - 2 * k3) * b[j] + (k3 - k2) * m1; }); }
if (PL) window.draw = t => {
  let c, F = 1; U.t.value = t; U.fog.value.setRGB(.045, .048, .098);
  if (PL.path) { const q = PL.path; let i = 0; while (i < q.length - 2 && t >= q[i + 1][0]) i++; const a = q[i], b = q[i + 1], z = q[i - 1] || a, y = q[i + 2] || b, h = b[0] - a[0], k = cl((t - a[0]) / h), k2 = k * k, k3 = k2 * k;
    c = a.map((v, j) => { const m = (u, w) => (w[0] - u[0] ? (w[j] - u[j]) / (w[0] - u[0]) : 0); return (2 * k3 - 3 * k2 + 1) * v + (k3 - 2 * k2 + k) * m(z, b) * h + (3 * k2 - 2 * k3) * b[j] + (k3 - k2) * m(a, y) * h; });
    const d = U.day.value = cl(c[7]); U.fog.value.lerp(new T.Color(.80, .82, .84).lerp(new T.Color(.95, .62, .36), cl(c[8])), sm(d, 0, .6)); F = cl(c[9]); }
  else { const s = PL.cam, k = cl(t / s[1][0]); c = s[0].map((v, i) => mix(v, s[1][i], k * (1.6 - .6 * k))); U.day.value = 0; } stop.visible = bal.visible = false; U.hide.value.set(0, 0, 0);
  cam.position.set(c[1], c[2], c[3]); cam.lookAt(c[4], c[5], c[6]); cam.updateMatrixWorld(); sky.material.uniforms.inv.value.multiplyMatrices(cam.matrixWorld, cam.projectionMatrixInverse);
  for (const q in reds) reds[q].u.on.value = LOC == "dt" ? 1 : 0; traffic(t, 1 - U.day.value); fire(t + 9 + (PL.path ? 0 : PL.cam[0][1] % 7), F > .02 ? F : 0); if (GP) lights(t); R.clear(); R.render(sc, cam);
}; else window.draw = t => {
  const c = camAt(t), night = 1 - cl(c[7]); U.day.value = cl(c[7]); U.t.value = t; U.fog.value.copy(C(0x0b1024)).convertLinearToSRGB().multiplyScalar(.42).lerp(new T.Color(c[7] > .8 ? 0xe0cfae : 0xe8a468).convertLinearToSRGB(), U.day.value);
  if (t < 8.45 && t > 4) U.fog.value.setRGB(.86, .78, .65).lerp(new T.Color(.87, .60, .38), sm(t, 6, 8.4)); else if (t >= 8.45 && t < 13.6) U.fog.value.setRGB(.87, .60, .38).lerp(new T.Color(.045, .048, .098), 1 - cl(c[7] / .62)); else U.fog.value.setRGB(.045, .048, .098);
  cam.position.set(c[1], c[2], c[3]); cam.lookAt(c[4], c[5], c[6]); cam.updateMatrixWorld(); sky.material.uniforms.inv.value.multiplyMatrices(cam.matrixWorld, cam.projectionMatrixInverse);
  const B = (t >= 19.8 && t < 23.95) || t >= 30.95; U.hide.value.set(c[1], c[3], B ? 330 : 0);
  if (B) { }
  U.z1.value = sm(t, 24.4, 24.9) * (1 - sm(t, 25.7, 26.1)); U.z2.value = sm(t, 26.2, 26.7) * (1 - sm(t, 28.6, 28.7));
  const hook = t < 4.05, r = (k, a) => reds[k].u.on.value = hook ? 1 : B ? .0 : t >= 23.95 && t < 28.7 ? 0 : sm(t, a, a + 1.1); r("around", 5.4); r("suk", 12.0); r("fcs", 14.3); r("szr", 17.0);
  for (const k in reds) reds[k].u.gain.value = 1 + .5 * (k == "suk" && t > 12 && t < 13.8 || k == "fcs" && t > 14.3 && t < 16.7 || k == "szr" && t > 17 && t < 19.8 ? .5 + .5 * Math.sin(t * 9) : 0);
  traffic(t, hook || (t > 8.45 && t < 19.8) || (t >= 28.7 && t < 30.95) ? cl(night * 1.6) : 0);
  fire(t + 5, hook ? .85 : t >= 19.8 && t < 23.95 ? .8 : t >= 23.95 && t < 28.7 ? .45 : t >= 30.95 ? 1 : 0);
  stop.visible = t > 9.2 && t < 11.45; stop.position.set(sx, 95, sz); stop.scale.setScalar(110 * (sm(t, 9.2, 9.45) + .12 * Math.sin(Math.min(1, (t - 9.2) * 2.5) * 3.14)));
  R.clear(); R.render(sc, cam); bal.visible = B; if (B) { R.clearDepth(); R.render(ui, uc); }
};
// glow: add a blurred small copy of the bright parts
const big = document.createElement("canvas"), sm1 = document.createElement("canvas"); big.width = W; big.height = H; sm1.width = W / 4; sm1.height = H / 4; const bc = big.getContext("2d"), s1 = sm1.getContext("2d");
window.shot = t => { draw(t); const n = 1 - U.day.value; bc.globalCompositeOperation = "source-over"; bc.globalAlpha = 1; bc.drawImage(R.domElement, 0, 0); if (n > .02) { s1.filter = `brightness(.8) contrast(1.7) blur(${5 * SC}px)`; s1.drawImage(R.domElement, 0, 0, sm1.width, sm1.height); bc.globalCompositeOperation = "lighter"; bc.globalAlpha = .75 * n; bc.drawImage(sm1, 0, 0, W, H); } return big.toDataURL("image/jpeg", .95); };
window.ready = true;
