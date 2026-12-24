/* The avatar: a small WebGL viewer. One hidden 3D canvas draws everything and copies the
   picture into ordinary canvases, so a page full of saved outfits needs only one.
   Models are in models/ (see docs/avatar.md for the file format). y points down. */
const Avatar = (() => {
  let gl, glc, prog, uni = {}, ready = null, broken = false;
  const meshes = {}, textures = {}, wanted = new Set();

  const VS = `
  attribute vec3 p; attribute vec3 n; attribute vec2 t; attribute vec4 c;
  uniform mat3 rot; uniform float aspect, eye, push, bias; uniform vec4 box; uniform bool planar;
  varying vec3 vn, vp, vr; varying vec2 vt; varying vec4 vc; varying float vz;
  void main() {
    vec3 P = p / 32., q = P + n * push, r = rot * vec3(q.x, 517. - q.y, q.z);
    vn = rot * vec3(n.x, -n.y, n.z); vp = r; vr = P; vc = c; vz = n.z;
    vt = planar ? (P.xy - box.xy) / box.zw : t;
    float w = eye - r.z, near = eye - 400., far = eye + 400.;
    float z = (far + near) / (far - near) - 2. * far * near / ((far - near) * (w - bias));
    gl_Position = vec4(r.x * eye / HALF / aspect, r.y * eye / HALF, z * w, w);
  }`;
  const FS = `
  precision highp float;
  varying vec3 vn, vp, vr; varying vec2 vt; varying vec4 vc; varying float vz;
  uniform sampler2D tex; uniform int mode, side; uniform float eye;
  float h(vec3 p) { return fract(sin(dot(p, vec3(127.1, 311.7, 74.7))) * 43758.5453); }
  float noise(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
    return mix(mix(mix(h(i), h(i + vec3(1,0,0)), f.x), mix(h(i + vec3(0,1,0)), h(i + vec3(1,1,0)), f.x), f.y),
               mix(mix(h(i + vec3(0,0,1)), h(i + vec3(1,0,1)), f.x), mix(h(i + vec3(0,1,1)), h(i + vec3(1,1,1)), f.x), f.y), f.z); }
  void main() {
    if ((side == 1 && vz < 0.) || (side == 2 && vz >= 0.)) discard;
    vec4 a = vc;                              // mode 0: colour stored in the model
    if (mode == 1 || mode == 3) a = vec4(texture2D(tex, vt).rgb, 1.);
    if (mode == 2) {                          // clothes: colour in the top half, cut-out in the bottom half
      if (vt.x < 0. || vt.x > 1. || vt.y < 0. || vt.y > 1.) discard;
      a.rgb = texture2D(tex, vec2(vt.x, vt.y * .496 + .001)).rgb;
      float m = texture2D(tex, vec2(vt.x, vt.y * .496 + .502)).g;
      a.a = clamp((m - .5) / max(fwidthish(m), .08) + .5, 0., 1.);
      if (a.a < .3) discard;
    }
    vec3 N = normalize(vn), V = normalize(vec3(0., 0., eye) - vp);
    if (dot(N, V) < 0.) N = -N;
    // brush marks: noise stretched along the body, nudging the light so its edges look painted
    bool face = mode == 3;
    float b = noise(vr * vec3(.16, .045, .16)) * .6 + noise(vr * vec3(.5, .12, .5)) * .4 - .5;
    vec3 L = normalize(vec3(.55, .55, .75));
    float d = dot(N, L) * .5 + .5 + b * (mode == 2 ? .10 : .20);
    float lit = smoothstep(.34, .50, d) * .55 + smoothstep(.62, .84, d) * .45;
    vec3 shade = mode == 2 ? vec3(.50, .47, .60) : vec3(.47, .36, .50);
    if (face) { lit = .45 + .55 * lit; }      // the face already has painted light
    vec3 col = a.rgb * mix(shade, vec3(1.08, 1.04, .98), lit);
    float f = 1. - max(dot(N, V), 0.);
    float rim = smoothstep(.45, .92, f + b * .25);
    col += vec3(.10, .62, .66) * rim * smoothstep(.0, .75, -N.x) * .55;
    col += vec3(.95, .38, .52) * rim * smoothstep(.1, .85, N.x) * .38;
    col *= 1. - .45 * smoothstep(.80, 1., f) * (1. - rim * .5);
    if (mode == 0) { vec3 H = normalize(L + V); col += a.rgb * pow(max(dot(N, H), 0.), 18.) * .9; }
    gl_FragColor = vec4(col, 1.);
  }`.replace('fwidthish(m)', '.16');

  const HALF = 520;                           // half the visible height, in model units
  function shader(type, src) {
    const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s);
    if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s));
    return s;
  }
  function start() {
    glc = document.createElement('canvas');
    gl = glc.getContext('webgl', { antialias: true, alpha: true, preserveDrawingBuffer: true, premultipliedAlpha: true });
    if (!gl) throw new Error('no webgl');
    prog = gl.createProgram();
    gl.attachShader(prog, shader(gl.VERTEX_SHADER, VS.replace(/HALF/g, HALF.toFixed(1))));
    gl.attachShader(prog, shader(gl.FRAGMENT_SHADER, FS));
    ['p', 'n', 't', 'c'].forEach((a, i) => gl.bindAttribLocation(prog, i, a));
    gl.linkProgram(prog); gl.useProgram(prog);
    ['rot', 'aspect', 'eye', 'push', 'bias', 'box', 'planar', 'tex', 'mode', 'side'].forEach(u => { uni[u] = gl.getUniformLocation(prog, u); });
    gl.enable(gl.DEPTH_TEST); gl.depthFunc(gl.LEQUAL);
    glc.addEventListener('webglcontextlost', e => { e.preventDefault(); broken = true; });
  }

  function upload(buf) {
    const v = new DataView(buf), nv = v.getUint32(4, true), nt = v.getUint32(8, true), fl = v.getUint32(12, true);
    let o = 16; const m = { count: nt * 3, parts: [] };
    const add = (loc, len, size, type, norm) => {
      const b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b);
      gl.bufferData(gl.ARRAY_BUFFER, new Uint8Array(buf, o, len), gl.STATIC_DRAW); m.parts.push([loc, b, size, type, norm]); o += len;
    };
    add(0, nv * 8, 4, gl.SHORT, false); add(1, nv * 4, 4, gl.BYTE, true);
    if (fl & 1) add(2, nv * 4, 2, gl.UNSIGNED_SHORT, true);
    if (fl & 2) add(3, nv * 4, 4, gl.UNSIGNED_BYTE, true);
    m.index = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, m.index);
    gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(buf.slice(o)), gl.STATIC_DRAW);
    return m;
  }
  async function retry(get) { for (let i = 0; ; i++) try { return await get(); } catch (e) { if (i > 1) throw e; await new Promise(r => setTimeout(r, 500 * (i + 1))); } }
  const mesh = name => meshes[name] ||= retry(async () => {
    const r = await fetch(`models/${name}.bin`); if (!r.ok) throw new Error(name); return upload(await r.arrayBuffer());
  });
  function toTexture(img) {
    const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img);
    [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]].forEach(([k, v]) => gl.texParameteri(gl.TEXTURE_2D, k, v));
    return t;
  }
  const picture = src => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error(src)); i.src = src; });
  const texture = src => textures[src] ||= retry(async () => toTexture(await picture(src)));

  /* Pieces added by hand have no 3D model of their own: their picture goes on a stock shape. */
  async function stock(piece) {
    const key = 'own:' + piece.id + ':' + piece.type + ':' + piece.colour + ':' + (piece.photo || '').length;
    textures[key] ||= (async () => {
      const W = 512, H = 512, c = document.createElement('canvas'), x = c.getContext('2d', { willReadFrequently: true });
      const svg = Art.garment(piece.type, piece.colour).replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" width="480" height="496" ');
      const img = await picture(piece.photo || 'data:image/svg+xml,' + encodeURIComponent(svg));
      c.width = W; c.height = H; x.drawImage(img, 0, 0, W, H);
      const d = x.getImageData(0, 0, W, H), p = d.data, on = new Uint8Array(W * H).fill(1), todo = [];
      const white = i => p[i * 4 + 3] < 40 || (p[i * 4] > 240 && p[i * 4 + 1] > 240 && p[i * 4 + 2] > 240);
      const visit = i => { if (on[i] && white(i)) { on[i] = 0; todo.push(i); } };
      for (let i = 0; i < W; i++) { visit(i); visit((H - 1) * W + i); }
      for (let i = 0; i < H; i++) { visit(i * W); visit(i * W + W - 1); }
      while (todo.length) { const i = todo.pop(), cx = i % W; if (cx) visit(i - 1); if (cx < W - 1) visit(i + 1); if (i >= W) visit(i - W); if (i < W * (H - 1)) visit(i + W); }
      let x0 = W, x1 = 0, y0 = H, y1 = 0, sum = [0, 0, 0], num = 0;
      for (let i = 0; i < W * H; i++) if (on[i]) { const a = i % W, b = i / W | 0; x0 = Math.min(x0, a); x1 = Math.max(x1, a); y0 = Math.min(y0, b); y1 = Math.max(y1, b); sum[0] += p[i * 4]; sum[1] += p[i * 4 + 1]; sum[2] += p[i * 4 + 2]; num++; }
      if (num < 400) { x0 = 0; y0 = 0; x1 = W; y1 = H; }
      const m = x.createImageData(W, H); for (let i = 0; i < W * H; i++) { m.data[i * 4] = m.data[i * 4 + 1] = m.data[i * 4 + 2] = on[i] ? 255 : 0; m.data[i * 4 + 3] = 255; if (!on[i]) { for (let k = 0; k < 3; k++) p[i * 4 + k] = sum[k] / Math.max(1, num); p[i * 4 + 3] = 255; } }
      const name = piece.type === 'bottom' && (y1 - y0) < 1.2 * (x1 - x0) ? 'shorts' : piece.type === 'shoes' ? 'img_0063' : piece.type;
      const [px, py, pw, ph] = MODELS.stock[name] || [0, 0, 1, 1];
      const layer = q => { const k = document.createElement('canvas'); k.width = W; k.height = H; k.getContext('2d').putImageData(q, 0, 0); return k; };
      const out = document.createElement('canvas'); out.width = W; out.height = H * 2; const y = out.getContext('2d');
      y.fillStyle = `rgb(${sum.map(v => Math.round(v / Math.max(1, num))).join()})`; y.fillRect(0, 0, W, H);
      y.fillStyle = piece.type === 'shoes' ? '#fff' : '#000'; y.fillRect(0, H, W, H);
      y.drawImage(layer(d), x0, y0, x1 - x0 + 1, y1 - y0 + 1, px * W, py * H, pw * W, ph * H);
      if (piece.type !== 'shoes') y.drawImage(layer(m), x0, y0, x1 - x0 + 1, y1 - y0 + 1, px * W, H + py * H, pw * W, ph * H);
      return { model: MODELS.stock[name] ? 'stock-' + name : name, tex: toTexture(out) };
    })();
    return textures[key];
  }
  const known = p => MODELS.worn[p.id] && CLOSET.some(c => c.id === p.id && c.type === p.type && c.photo === p.photo) ? MODELS.worn[p.id] : null;
  async function load(p) {
    const k = known(p);
    if (k) { const [m, t, b] = await Promise.all([mesh(k), texture(`models/${k}.webp`), MODELS.backs.includes(k) ? texture(`models/${k}-back.webp`) : null]); return { m, t, b, shoes: p.type === 'shoes' }; }
    const s = await stock(p); return { m: await mesh(s.model), t: s.tex, shoes: p.type === 'shoes' };
  }
  const prepare = () => ready ||= (async () => {
    start();
    const [body, head, hair, plinth, skin, face] = await Promise.all([mesh('body'), mesh('head'), mesh('hair'), mesh('plinth'), texture('models/skin.webp'), texture('models/face.webp')]);
    return { body, head, hair, plinth, skin, face };
  })();

  function drawMesh(m, o = {}) {
    for (let i = 0; i < 4; i++) gl.disableVertexAttribArray(i);
    for (const [loc, b, size, type, norm] of m.parts) { gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, loc < 2 ? 3 : size, type, norm, loc < 2 ? size * (type === gl.SHORT ? 2 : 1) : 0, 0); }
    gl.uniform1f(uni.push, o.push || 0); gl.uniform1f(uni.bias, o.bias || 0); gl.uniform1i(uni.side, o.side || 0); gl.uniform1i(uni.mode, o.mode || 0);
    gl.uniform1i(uni.planar, o.box ? 1 : 0); if (o.box) gl.uniform4f(uni.box, ...o.box);
    if (o.tex) gl.bindTexture(gl.TEXTURE_2D, o.tex);
    gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, m.index); gl.drawElements(gl.TRIANGLES, m.count, gl.UNSIGNED_SHORT, 0);
  }
  /* pieces: innermost first. Each layer sits a little further out and wins ties against the one below. */
  function paint(base, worn, angle, W, H) {
    if (glc.width !== W || glc.height !== H) { glc.width = W; glc.height = H; }
    gl.viewport(0, 0, W, H); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    const c = Math.cos(angle), s = Math.sin(angle);
    gl.uniformMatrix3fv(uni.rot, false, [c, 0, -s, 0, 1, 0, s, 0, c]);
    gl.uniform1f(uni.aspect, W / H); gl.uniform1f(uni.eye, 3000);
    drawMesh(base.plinth); drawMesh(base.body, { mode: 1, tex: base.skin, box: [-220, 0, 440, 1000] }); drawMesh(base.head, { mode: 3, tex: base.face });
    let n = 0;
    for (const w of worn) {
      const k = w.shoes ? 0 : ++n, o = { mode: 2, tex: w.t, push: k * 1.1, bias: 2 + k * 9 };
      if (w.b) { drawMesh(w.m, { ...o, side: 1 }); drawMesh(w.m, { ...o, tex: w.b, side: 2 }); } else drawMesh(w.m, o);
    }
    drawMesh(base.hair, { bias: 4 + n * 6 });
  }
  async function show(canvas, pieces, angle = 0) {
    if (broken) throw new Error('lost');
    const base = await prepare(), worn = await Promise.all(pieces.map(load));
    const r = Math.min(2, devicePixelRatio || 1), W = Math.max(1, Math.round(canvas.clientWidth * r)), H = Math.max(1, Math.round(canvas.clientHeight * r));
    const go = a => { paint(base, worn, a, W, H); if (canvas.width !== W || canvas.height !== H) { canvas.width = W; canvas.height = H; } const x = canvas.getContext('2d'); x.clearRect(0, 0, W, H); x.drawImage(glc, 0, 0); };
    go(typeof angle === 'function' ? angle() : angle); return go;
  }
  return { show };
})();
