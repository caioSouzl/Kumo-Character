// KUMO · kinetic typography em 3D (Frutiger Aero), 10 s.
// O quadro depende só do tempo: window.renderAt(t) desenha o instante t (0 a 10 s).
// Coordenadas: tudo é medido na referência aprovada (2126 x 740 px, y para baixo).
// O mundo tem origem no ponto (1045, 376) da referência, com y para cima.
import * as THREE from 'three';
import { SVGLoader } from 'three/addons/loaders/SVGLoader.js';

const Q = new URLSearchParams(location.search);
const W = +Q.get('w') || innerWidth;
const H = +Q.get('h') || innerHeight;
const DUR = 10;

// ---------- utilidades ----------
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lin = (t, a, b) => clamp((t - a) / (b - a));
const smooth = (x) => x * x * (3 - 2 * x);
const sstep = (t, a, b) => smooth(lin(t, a, b));
const outCubic = (x) => 1 - (1 - x) ** 3;
const outQuart = (x) => 1 - (1 - x) ** 4;
const inOutCubic = (x) => (x < 0.5 ? 4 * x * x * x : 1 - (-2 * x + 2) ** 3 / 2);
const inOutQuad = (x) => (x < 0.5 ? 2 * x * x : 1 - (-2 * x + 2) ** 2 / 2);
const outBack = (x, s = 1.25) => 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2;
const mix = (a, b, k) => a + (b - a) * k;
function aleatorio(seed) {
  return () => {
    seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

const RX = 1045, RY = 376, REFW = 2126, REFH = 740;
const V = (x, y, z = 0) => new THREE.Vector3(x - RX, RY - y, z);
const FRENTE = 42; // face da frente das letras (z do mundo)
const cs = (hex) => new THREE.Color(hex); // cor em sRGB, convertida para linear

// ---------- dados ----------
const BASE = new URL('./dados/', import.meta.url);
const dados = await (await fetch(new URL('letras.json', BASE))).json();
const carregador = new THREE.TextureLoader();
const [corTex, sdfTex] = await Promise.all([
  carregador.loadAsync(new URL('cor-letras.png', BASE).href),
  carregador.loadAsync(new URL('sdf-letras.png', BASE).href),
]);
for (const tx of [corTex, sdfTex]) {
  tx.flipY = false;
  tx.wrapS = tx.wrapT = THREE.ClampToEdgeWrapping;
  tx.anisotropy = 4;
}
corTex.colorSpace = THREE.SRGBColorSpace;
sdfTex.colorSpace = THREE.NoColorSpace;

// ---------- renderizador ----------
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.NeutralToneMapping;
renderer.toneMappingExposure = 1.0;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
const cam = new THREE.PerspectiveCamera(22, W / H, 50, 20000);
const ESCALA_PONTO = H / (2 * Math.tan(THREE.MathUtils.degToRad(11)));

// ---------- ambiente de reflexo (estúdio claro com caixas de luz) ----------
function criarAmbiente() {
  const s = new THREE.Scene();
  const geo = new THREE.SphereGeometry(50, 64, 32);
  const p = geo.attributes.position;
  const cor = new Float32Array(p.count * 3);
  const stops = [
    [-1.0, cs('#2c5a28'), 0.35],
    [-0.35, cs('#5f8f52'), 0.45],
    [-0.05, cs('#d9d6c4'), 0.42],
    [0.25, cs('#c6e6e2'), 0.45],
    [1.0, cs('#fffdf6'), 0.6],
  ];
  const c = new THREE.Color();
  for (let i = 0; i < p.count; i++) {
    const y = p.getY(i) / 50;
    let k = 0;
    while (k < stops.length - 2 && y > stops[k + 1][0]) k++;
    const [y0, c0, i0] = stops[k], [y1, c1, i1] = stops[k + 1];
    const f = smooth(clamp((y - y0) / (y1 - y0)));
    c.copy(c0).lerp(c1, f).multiplyScalar(mix(i0, i1, f));
    cor.set([c.r, c.g, c.b], i * 3);
  }
  geo.setAttribute('color', new THREE.BufferAttribute(cor, 3));
  s.add(new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide })));
  const caixa = (w, h, pos, k, hex) => {
    const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h),
      new THREE.MeshBasicMaterial({ color: cs(hex).multiplyScalar(k), side: THREE.DoubleSide }));
    m.position.copy(pos);
    m.lookAt(0, 0, 0);
    s.add(m);
  };
  caixa(30, 18, new THREE.Vector3(-26, 28, 30), 7.0, '#ffffff'); // principal, alto à esquerda
  caixa(56, 9, new THREE.Vector3(0, 24, 40), 1.4, '#fffef6'); // faixa larga à frente-cima
  caixa(6, 44, new THREE.Vector3(40, 4, 16), 3.2, '#dcfff4'); // filete à direita (ciano)
  caixa(70, 4, new THREE.Vector3(0, 44, -6), 3.4, '#fffdf0'); // filete de topo
  caixa(8, 30, new THREE.Vector3(-44, -4, 12), 1.5, '#c9ff8c'); // verde-limão à esquerda (reflexo holográfico)
  caixa(22, 6, new THREE.Vector3(18, -30, 30), 1.2, '#bff6ff'); // ciano baixo à direita
  caixa(26, 9, new THREE.Vector3(-14, -28, 36), 0.6, '#fff3d2'); // rebatedor quente embaixo
  const pm = new THREE.PMREMGenerator(renderer);
  const tex = pm.fromScene(s, 0.03).texture;
  pm.dispose();
  return tex;
}
scene.environment = criarAmbiente();
scene.environmentIntensity = 1.0;

const luzChave = new THREE.DirectionalLight(cs('#fffaf0'), 1.5);
luzChave.position.set(-900, 1300, 1600);
const luzRecorte = new THREE.DirectionalLight(cs('#e6fff6'), 0.55);
luzRecorte.position.set(1400, 300, 700);
const luzCeu = new THREE.HemisphereLight(cs('#ffffff'), cs('#86b86a'), 0.3);
scene.add(luzChave, luzRecorte, luzCeu);

// ---------- uniformes compartilhados ----------
const U = {
  uTempo: { value: 0 },
  uVarre: { value: new THREE.Vector3(-1e4, 120, 0) }, // posição, largura, força da onda de luz
  uPulso: { value: new THREE.Vector3(-1e4, 110, 0) }, // pulso final (x da referência)
};

// ---------- fundo creme (espaço de tela) ----------
const bokeh = [];
{
  const r = aleatorio(11);
  for (let i = 0; i < 9; i++) {
    bokeh.push([r() * 1.2 - 0.1, r() * 1.2 - 0.1, 0.03 + r() * 0.07, (r() - 0.5) * 0.02, (r() - 0.5) * 0.015, 0.25 + r() * 0.5]);
  }
}
const fundoMat = new THREE.ShaderMaterial({
  uniforms: {
    uAsp: { value: W / H }, uAura: { value: 0 }, uBokeh: { value: 0 }, uTempo: U.uTempo,
    uB: { value: bokeh.map((b) => new THREE.Vector4(b[0], b[1], b[2], b[5])) },
    uBv: { value: bokeh.map((b) => new THREE.Vector2(b[3], b[4])) },
  },
  vertexShader: /* glsl */ `varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.9999, 1.0); }`,
  fragmentShader: /* glsl */ `
    varying vec2 vUv; uniform float uAsp, uAura, uBokeh, uTempo; uniform vec4 uB[9]; uniform vec2 uBv[9];
    float hash(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
    void main(){
      vec3 creme = vec3(252.0, 246.0, 232.0) / 255.0;
      vec2 q = (vUv - 0.5) * vec2(uAsp, 1.0);
      float r = length(q * vec2(0.62, 1.0));
      vec3 c = mix(vec3(255.0, 251.0, 241.0) / 255.0, creme, smoothstep(0.0, 0.55, r));
      c = mix(c, vec3(236.0, 246.0, 220.0) / 255.0, uAura * exp(-r * r * 9.0) * 0.55);
      for (int i = 0; i < 9; i++) {
        vec2 p = uB[i].xy + uBv[i] * uTempo;
        vec2 d = (vUv - p) * vec2(uAsp, 1.0);
        float rr = length(d) / uB[i].z;
        float disco = smoothstep(1.0, 0.86, rr) * (0.55 + 0.45 * smoothstep(0.55, 0.98, rr));
        c = mix(c, vec3(240.0, 252.0, 247.0) / 255.0, disco * uB[i].w * uBokeh * 0.22);
      }
      c += (hash(gl_FragCoord.xy) - 0.5) / 255.0;
      gl_FragColor = vec4(c, 1.0);
    }`,
  depthTest: false, depthWrite: false,
});
const fundo = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), fundoMat);
fundo.frustumCulled = false;
fundo.renderOrder = -1000;
scene.add(fundo);

// ---------- material físico com remendos de shader ----------
const RUIDO = /* glsl */ `
  float hash1(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }`;

function materialLetra(canal, ehU) {
  const m = new THREE.MeshPhysicalMaterial({
    color: 0xffffff, roughness: 0.12, metalness: 0,
    clearcoat: 1, clearcoatRoughness: 0.03,
    iridescence: 0.35, iridescenceIOR: 1.32, iridescenceThicknessMinimum: 180, iridescenceThicknessMaximum: 420,
    sheen: 0.15, sheenRoughness: 0.45, sheenColor: cs('#dcffa0'),
    specularIntensity: 0.75, envMapIntensity: 1.0, dithering: true,
  });
  const u = {
    uCor: { value: corTex }, uSdf: { value: sdfTex },
    uCanal: { value: canal }, uEhU: { value: ehU ? 1 : 0 },
    uPreench: { value: 200 }, uBrilhoFrente: { value: 0 }, uEnergia: { value: 0 }, uProprio: { value: 0.24 },
    uVarre: U.uVarre, uPulso: U.uPulso,
  };
  m.userData.u = u;
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vRef;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvRef = transformed;');
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', `#include <common>
        varying vec3 vRef;
        uniform sampler2D uCor, uSdf; uniform vec3 uCanal; uniform float uEhU, uPreench, uBrilhoFrente, uEnergia, uProprio;
        uniform vec3 uVarre, uPulso;
        vec3 gAlb; float gSdf;`)
      .replace('vec4 diffuseColor = vec4( diffuse, opacity );', /* glsl */ `
        vec2 uvR = vRef.xy / vec2(${REFW}.0, ${REFH}.0);
        vec3 s3 = texture2D(uSdf, uvR).rgb;
        float sdf = dot(s3, uCanal) * 128.0 - 32.0;
        if (sdf > uPreench) discard;
        vec3 alb = texture2D(uCor, uvR).rgb;
        vec2 dp = vec2(3.0 / ${REFW}.0, 0.0), dq = vec2(0.0, 3.0 / ${REFH}.0);
        vec2 grad = vec2(dot(texture2D(uSdf, uvR + dp).rgb - texture2D(uSdf, uvR - dp).rgb, uCanal),
                         dot(texture2D(uSdf, uvR + dq).rgb - texture2D(uSdf, uvR - dq).rgb, uCanal));
        grad = length(grad) > 1e-6 ? normalize(grad) : vec2(0.0);
        float borda = 1.0 - smoothstep(3.0, 24.0, sdf);
        float paraLuz = clamp(dot(-grad, normalize(vec2(-1.0, -1.3))), 0.0, 1.0);
        float filete = exp(-pow((sdf - 15.5) / 2.6, 2.0)) * (0.3 + 0.7 * paraLuz) + exp(-pow((sdf - 24.0) / 5.0, 2.0)) * paraLuz * 0.5;
        float creme = 0.0;
        if (uEhU > 0.5) {
          float si = s3.b * 128.0 - 32.0;
          creme = smoothstep(-0.9, 0.9, si);
          // ângulo em volta do centro da tigela: 0 = direita, 90 = baixo, 180 = esquerda
          vec2 qc = vRef.xy - vec2(865.5, 368.5);
          float ang = degrees(atan(qc.y, qc.x));
          float fim = qc.y > 0.0 ? smoothstep(140.0, 160.0, ang) : 0.0;  // embaixo à esquerda o creme vira verde
          float costura = exp(-pow((si + 2.5) / 2.2, 2.0)) * (1.0 - fim);
          // filete claro na borda de dentro do creme (a de fora fica perto do contorno e não leva)
          float filCreme = exp(-pow((si - 1.6) / 1.2, 2.0)) * smoothstep(9.0, 15.0, sdf) * (1.0 - fim);
          vec3 cr;
          if (qc.y < 0.0) {
            float baixo = clamp((vRef.y - 335.0) / 185.0, 0.0, 1.0) * (1.0 - 0.12 * smoothstep(960.0, 1020.0, vRef.x));
            cr = mix(vec3(0.88, 0.78, 0.48), vec3(0.19, 0.29, 0.065), baixo);
            float meio = 4.0 * baixo * (1.0 - baixo);
            cr *= vec3(1.0, 1.0 - 0.1 * meio, 1.0 - 0.18 * meio) * vec3(0.955, 0.90, 0.95);
          } else {
            // cores da referência a 0°, 30°, 60°, 90°, 120° e 150° (lineares), já descontada
            // a luz que a cena soma (o fundo da tigela recebe mais verde do ambiente)
            float a = clamp(ang, 0.0, 150.0) / 30.0;
            vec3 p0 = vec3(0.721, 0.585, 0.344), p1 = vec3(0.475, 0.448, 0.205), p2 = vec3(0.238, 0.306, 0.095);
            vec3 p3 = vec3(0.132, 0.189, 0.044), p4 = vec3(0.097, 0.167, 0.041), p5 = vec3(0.070, 0.152, 0.031);
            cr = a < 1.0 ? mix(p0, p1, a) : a < 2.0 ? mix(p1, p2, a - 1.0) : a < 3.0 ? mix(p2, p3, a - 2.0)
               : a < 4.0 ? mix(p3, p4, a - 3.0) : mix(p4, p5, a - 4.0);
          }
          // sulco fino dentro do creme: desce a haste em x = 985,5 e acompanha a tigela (r 120 a 125),
          // some antes do fundo; é mais marcado entre 30° e 65°, como na referência
          float dS = qc.y < 0.0 ? abs(vRef.x - 985.5) + max(0.0, 279.0 - vRef.y) * 3.0
                                : abs(length(qc) - mix(120.0, 125.0, smoothstep(0.0, 20.0, ang)));
          float kS = qc.y < 0.0 ? 0.38 : (0.38 + 0.37 * (smoothstep(20.0, 40.0, ang) - smoothstep(60.0, 75.0, ang))) * (1.0 - smoothstep(62.0, 80.0, ang));
          cr = mix(cr, vec3(0.40, 0.66, 0.20), exp(-pow(dS / 0.95, 2.0)) * kS);
          cr = mix(cr, cr * vec3(0.86, 0.86, 0.78), borda * 0.6);
          vec3 verdeU = mix(alb, alb * vec3(0.36, 0.55, 0.38), borda * 0.65);
          cr = mix(cr, verdeU, fim);
          alb = mix(verdeU * (1.0 - costura * 0.45), cr, creme);
          alb = mix(alb, vec3(0.80, 0.88, 0.50), filCreme * 0.55);
        } else {
          alb = mix(alb, alb * vec3(0.36, 0.55, 0.38), borda * 0.65);
        }
        alb += vec3(0.42, 0.55, 0.22) * filete * 0.85 * (1.0 - creme);
        alb += vec3(0.30, 0.28, 0.20) * filete * 0.5 * creme;
        gAlb = alb; gSdf = sdf;
        vec4 diffuseColor = vec4(alb, opacity);`)
      .replace('#include <emissivemap_fragment>', /* glsl */ `#include <emissivemap_fragment>
        float ndvL = clamp(dot(normal, normalize(vViewPosition)), 0.0, 1.0);
        diffuseColor.rgb = mix(diffuseColor.rgb * vec3(0.28, 0.46, 0.30), diffuseColor.rgb, smoothstep(0.06, 0.55, ndvL));`)
      .replace('vec3 totalEmissiveRadiance = emissive;', /* glsl */ `
        vec3 totalEmissiveRadiance = gAlb * uProprio;
        totalEmissiveRadiance += vec3(0.50, 0.95, 0.32) * exp(-pow((gSdf - uPreench) / 7.0, 2.0)) * uBrilhoFrente * 2.4;
        totalEmissiveRadiance += vec3(0.32, 0.80, 0.26) * uEnergia;
        float sx = dot(vRef.xy, vec2(0.913, 0.407));
        float b0 = exp(-pow((sx - uVarre.x) / (uVarre.y * 1.9), 2.0)) * 0.22;
        float b1 = exp(-pow((sx - uVarre.x) / (uVarre.y * 0.5), 2.0));
        float b2 = exp(-pow((sx - uVarre.x + 150.0) / (uVarre.y * 0.16), 2.0)) * 0.6;
        totalEmissiveRadiance += (vec3(1.0, 1.0, 0.86) * (b1 + b2) + vec3(0.45, 0.9, 0.3) * b0) * uVarre.z * (0.5 + 0.5 * smoothstep(8.0, 30.0, gSdf));
        float pl = exp(-pow((vRef.x - uPulso.x) / uPulso.y, 2.0)) * uPulso.z;
        totalEmissiveRadiance += vec3(0.50, 1.0, 0.42) * pl * smoothstep(6.0, 40.0, gSdf);`)
      .replace('#include <opaque_fragment>', /* glsl */ `
        float parede = 1.0 - smoothstep(0.04, 0.42, ndvL);
        outgoingLight = mix(outgoingLight, outgoingLight * vec3(0.5, 1.02, 0.52), parede * 0.85);
        #include <opaque_fragment>`);
  };
  return m;
}

// folhas e fita: cor pela posição na folha (aFolha.x ao longo, aFolha.y de -1 a 1 na largura)
function materialFolha() {
  const m = new THREE.MeshPhysicalMaterial({
    color: 0xffffff, roughness: 0.3, clearcoat: 1, clearcoatRoughness: 0.08,
    specularIntensity: 0.6, side: THREE.DoubleSide, dithering: true,
    iridescence: 0.15, iridescenceThicknessMinimum: 200, iridescenceThicknessMaximum: 400,
  });
  const u = {
    uClara: { value: cs('#7cc23a') }, uEscura: { value: cs('#2f8429') }, uNervura: { value: cs('#c3ea7c') },
    uProprio: { value: 0.2 }, uVarre: U.uVarre, uPulso: U.uPulso,
  };
  m.userData.u = u;
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nattribute vec2 aFolha; varying vec2 vFolha; varying vec3 vMundo;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvFolha = aFolha;')
      .replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvMundo = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', `#include <common>
        varying vec2 vFolha; varying vec3 vMundo; uniform vec3 uClara, uEscura, uNervura, uVarre, uPulso; uniform float uProprio;
        vec3 gAlb;`)
      .replace('vec4 diffuseColor = vec4( diffuse, opacity );', /* glsl */ `
        float fu = vFolha.x, fv = vFolha.y;
        vec3 alb = mix(uEscura, uClara, smoothstep(-0.2, 0.3, fv));
        alb = mix(alb, uClara * 1.12, smoothstep(0.55, 1.0, fu) * 0.3);
        float nerv = exp(-pow(fv / 0.06, 2.0)) * smoothstep(0.0, 0.08, fu) * (1.0 - smoothstep(0.82, 1.0, fu));
        float lat = 0.0;
        for (int i = 1; i < 6; i++) {
          float x0 = float(i) * 0.15;
          float linha = abs(fu - x0 - abs(fv) * 0.18);
          lat = max(lat, exp(-pow(linha / 0.012, 2.0)) * smoothstep(0.95, 0.15, abs(fv)) * step(0.06, abs(fv)));
        }
        alb = mix(alb, uNervura, nerv * 0.75 + lat * 0.18);
        alb = mix(alb, uEscura * 0.72, smoothstep(0.78, 1.0, abs(fv)) * 0.55);
        gAlb = alb;
        vec4 diffuseColor = vec4(alb, opacity);`)
      .replace('vec3 totalEmissiveRadiance = emissive;', /* glsl */ `
        vec3 totalEmissiveRadiance = gAlb * uProprio;
        vec2 rf = vec2(vMundo.x + ${RX}.0, ${RY}.0 - vMundo.y);
        float sx = dot(rf, vec2(0.913, 0.407));
        float b1 = exp(-pow((sx - uVarre.x) / (uVarre.y * 0.5), 2.0));
        totalEmissiveRadiance += vec3(1.0, 1.0, 0.86) * b1 * uVarre.z * 0.6;
        totalEmissiveRadiance += vec3(0.5, 1.0, 0.42) * exp(-pow((rf.x - uPulso.x) / uPulso.y, 2.0)) * uPulso.z * 0.5;`);
  };
  return m;
}

// tubos (vinhas e fios): crescem ao longo de aS; a ponta afina enquanto cresce
function materialTubo(hex, opts = {}) {
  const m = new THREE.MeshPhysicalMaterial({
    color: 0xffffff, roughness: opts.rugosidade ?? 0.22, clearcoat: 1, clearcoatRoughness: 0.06,
    specularIntensity: 0.6, dithering: true,
  });
  const u = {
    uBase: { value: cs(hex) }, uDesenho: { value: 0 }, uProprio: { value: opts.proprio ?? 0.25 },
    uLuz: { value: opts.luz ?? 0 }, uCorrente: { value: new THREE.Vector3(-1, 0.06, 0) },
    uVarre: U.uVarre, uPulso: U.uPulso,
  };
  m.userData.u = u;
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, u);
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nattribute float aS; attribute vec3 aCentro; uniform float uDesenho; varying float vS; varying vec3 vMundo;')
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        vS = aS;
        float afina = smoothstep(uDesenho + 0.001, uDesenho - 0.035, aS);
        transformed = aCentro + (transformed - aCentro) * max(afina, 0.02);`)
      .replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvMundo = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', `#include <common>
        varying float vS; varying vec3 vMundo; uniform vec3 uBase, uCorrente, uVarre, uPulso; uniform float uDesenho, uProprio, uLuz;`)
      .replace('vec4 diffuseColor = vec4( diffuse, opacity );', /* glsl */ `
        if (vS > uDesenho) discard;
        vec4 diffuseColor = vec4(uBase, opacity);`)
      .replace('vec3 totalEmissiveRadiance = emissive;', /* glsl */ `
        vec3 totalEmissiveRadiance = uBase * uProprio;
        float cab = exp(-pow((vS - uDesenho) / 0.025, 2.0)) * step(uDesenho, 0.995) * uLuz;
        float cor = exp(-pow((vS - uCorrente.x) / uCorrente.y, 2.0)) * uCorrente.z;
        totalEmissiveRadiance += vec3(0.75, 1.0, 0.6) * (cab + cor) * 1.6;
        vec2 rf = vec2(vMundo.x + ${RX}.0, ${RY}.0 - vMundo.y);
        float sx = dot(rf, vec2(0.913, 0.407));
        totalEmissiveRadiance += vec3(1.0, 1.0, 0.86) * exp(-pow((sx - uVarre.x) / (uVarre.y * 0.5), 2.0)) * uVarre.z * 0.6;
        totalEmissiveRadiance += vec3(0.5, 1.0, 0.42) * exp(-pow((rf.x - uPulso.x) / uPulso.y, 2.0)) * uPulso.z * 0.6;`);
  };
  return m;
}

// ---------- geometrias ----------
// fita plana (traços de circuito, contornos): aS = fração do comprimento, aLado = -1..1 na largura
function geoFita(pts, largura, fechada = false) {
  const P = pts.map((p) => p.clone());
  if (fechada) P.push(P[0].clone());
  const n = P.length;
  const comp = [0];
  for (let i = 1; i < n; i++) comp.push(comp[i - 1] + P[i].distanceTo(P[i - 1]));
  const total = comp[n - 1] || 1;
  const pos = [], s = [], lado = [], idx = [];
  const seg = (i) => {
    const a = P[i], b = P[i + 1];
    const dx = b.x - a.x, dy = b.y - a.y, l = Math.hypot(dx, dy) || 1;
    return [-dy / l, dx / l];
  };
  for (let i = 0; i < n; i++) {
    let nx, ny;
    if (i === 0 || i === n - 1) {
      if (fechada) {
        const a = seg(n - 2), b = seg(0);
        nx = a[0] + b[0]; ny = a[1] + b[1];
        const l = Math.hypot(nx, ny) || 1; nx /= l; ny /= l;
        const k = Math.max(0.5, nx * b[0] + ny * b[1]);
        nx /= k; ny /= k;
      } else {
        [nx, ny] = seg(i === 0 ? 0 : n - 2);
      }
    } else {
      const a = seg(i - 1), b = seg(i);
      nx = a[0] + b[0]; ny = a[1] + b[1];
      const l = Math.hypot(nx, ny) || 1; nx /= l; ny /= l;
      const k = Math.max(0.5, nx * b[0] + ny * b[1]);
      nx /= k; ny /= k;
    }
    const hw = (typeof largura === 'function' ? largura(comp[i] / total) : largura) / 2;
    const p = P[i];
    pos.push(p.x + nx * hw, p.y + ny * hw, p.z, p.x - nx * hw, p.y - ny * hw, p.z);
    s.push(comp[i] / total, comp[i] / total);
    lado.push(1, -1);
    if (i < n - 1) { const k = i * 2; idx.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('aS', new THREE.Float32BufferAttribute(s, 1));
  g.setAttribute('aLado', new THREE.Float32BufferAttribute(lado, 1));
  g.setIndex(idx);
  g.userData.comp = total;
  return g;
}

const fitaVert = /* glsl */ `attribute float aS; attribute float aLado; varying float vS; varying float vLado;
  void main(){ vS = aS; vLado = aLado; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
const fitaFrag = /* glsl */ `
  uniform vec3 uCor, uHalo; uniform float uProg, uDe, uOpac, uCabeca, uComp, uNucleo, uDuplo, uHaloK;
  uniform vec3 uCorrente;
  varying float vS; varying float vLado;
  void main(){
    float frente = uDuplo > 0.5 ? min(vS, 1.0 - vS) : vS;
    float prog = uDuplo > 0.5 ? uProg * 0.5 : uProg;
    if (frente > prog || vS < uDe) discard;
    float d = abs(vLado);
    float aa = fwidth(vLado) * 1.3 + 1e-4;
    float nuc = 1.0 - smoothstep(uNucleo - aa, uNucleo + aa, d);
    float halo = exp(-d * d * 5.0) * uHaloK;
    float cab = exp(-pow((prog - frente) * uComp / 16.0, 2.0)) * uCabeca * step(prog, 0.998);
    float cor = exp(-pow((vS - uCorrente.x) * uComp / uCorrente.y, 2.0)) * uCorrente.z;
    float quente = clamp(cab + cor, 0.0, 1.0);
    vec3 c = mix(uHalo, uCor, nuc);
    c = mix(c, vec3(1.0, 1.0, 0.93), quente * (0.4 + 0.6 * nuc));
    float a = clamp(nuc + halo * (1.0 + 2.5 * quente), 0.0, 1.0) * uOpac;
    if (a < 0.002) discard;
    gl_FragColor = vec4(c, a);
  }`;
function materialFita(cor, halo, o = {}) {
  return new THREE.ShaderMaterial({
    uniforms: {
      uCor: { value: cor }, uHalo: { value: halo },
      uProg: { value: 0 }, uDe: { value: 0 }, uOpac: { value: 1 }, uCabeca: { value: o.cabeca ?? 1 },
      uComp: { value: 1 }, uNucleo: { value: o.nucleo ?? 0.25 }, uDuplo: { value: o.duplo ? 1 : 0 },
      uHaloK: { value: o.halo ?? 0.45 }, uCorrente: { value: new THREE.Vector3(-1, 30, 0) },
    },
    vertexShader: fitaVert, fragmentShader: fitaFrag,
    transparent: true, depthWrite: false, side: THREE.DoubleSide,
  });
}
// cores dos ShaderMaterial vão direto para a tela (sRGB), sem conversão
function corTela(hex) {
  const n = parseInt(hex.slice(1), 16);
  return new THREE.Color().setRGB(((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255, THREE.LinearSRGBColorSpace);
}
function fita(pts, largura, corHex, haloHex, o = {}) {
  const g = geoFita(pts, largura, o.fechada);
  const m = materialFita(corTela(corHex), corTela(haloHex), o);
  m.uniforms.uComp.value = g.userData.comp;
  const me = new THREE.Mesh(g, m);
  me.frustumCulled = false;
  me.renderOrder = o.ordem ?? 5;
  return me;
}

// tubo com raio variável ao longo de uma curva quase plana
function geoTubo(pontos, raio, segs = 120, radial = 10) {
  const curva = new THREE.CatmullRomCurve3(pontos, false, 'centripetal');
  const pos = [], nor = [], s = [], cen = [], idx = [];
  const Z = new THREE.Vector3(0, 0, 1);
  for (let i = 0; i <= segs; i++) {
    const u = i / segs;
    const P = curva.getPointAt(u), T = curva.getTangentAt(u).normalize();
    let B = Z.clone().sub(T.clone().multiplyScalar(Z.dot(T)));
    if (B.lengthSq() < 1e-6) B.set(0, 1, 0);
    B.normalize();
    const N = new THREE.Vector3().crossVectors(B, T).normalize();
    const r = typeof raio === 'function' ? raio(u) : raio;
    for (let j = 0; j <= radial; j++) {
      const a = (j / radial) * Math.PI * 2;
      const n = N.clone().multiplyScalar(Math.cos(a)).add(B.clone().multiplyScalar(Math.sin(a)));
      pos.push(P.x + n.x * r, P.y + n.y * r, P.z + n.z * r);
      nor.push(n.x, n.y, n.z);
      s.push(u);
      cen.push(P.x, P.y, P.z);
    }
  }
  for (let i = 0; i < segs; i++) {
    for (let j = 0; j < radial; j++) {
      const a = i * (radial + 1) + j, b = a + radial + 1;
      idx.push(a, a + 1, b, b, a + 1, b + 1);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setAttribute('aS', new THREE.Float32BufferAttribute(s, 1));
  g.setAttribute('aCentro', new THREE.Float32BufferAttribute(cen, 3));
  g.setIndex(idx);
  g.userData.curva = curva;
  return g;
}

// folha paramétrica em espaço local: base na origem, eixo +x, largura em y, dobra em z
function geoFolha(comp, larg, o = {}) {
  const nu = 30, nv = 12;
  const dobra = o.dobra ?? 0.34, arco = o.arco ?? 0.1, curva = o.curva ?? 0.05, lado = o.lado ?? 1;
  const pos = [], uv = [], idx = [];
  for (let i = 0; i <= nu; i++) {
    const u = i / nu;
    const perfil = Math.pow(Math.sin(Math.PI * Math.pow(u, 0.72)), 0.82);
    for (let j = 0; j <= nv; j++) {
      const v = (j / nv) * 2 - 1;
      const hw = (larg / 2) * perfil;
      const x = u * comp;
      const y = v * hw + curva * comp * Math.sin(Math.PI * u);
      const z = Math.abs(v) * hw * dobra + arco * comp * u * u;
      pos.push(x, y, z);
      uv.push(u, v * lado);
    }
  }
  for (let i = 0; i < nu; i++) {
    for (let j = 0; j < nv; j++) {
      const a = i * (nv + 1) + j, b = a + nv + 1;
      idx.push(a, b, a + 1, b, b + 1, a + 1);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('aFolha', new THREE.Float32BufferAttribute(uv, 2));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}

// fita larga com cara de folha (o "swoosh" sob o m e o o)
function geoFitaFolha(pontos, largura, o = {}) {
  const curva = new THREE.CatmullRomCurve3(pontos, false, 'centripetal');
  const nu = 140, nv = 8, dobra = o.dobra ?? 0.25;
  const pos = [], uv = [], s = [], cen = [], idx = [];
  for (let i = 0; i <= nu; i++) {
    const u = i / nu;
    const P = curva.getPointAt(u), T = curva.getTangentAt(u);
    const N = new THREE.Vector3(-T.y, T.x, 0).normalize();
    const hw = largura(u) / 2;
    for (let j = 0; j <= nv; j++) {
      const v = (j / nv) * 2 - 1;
      pos.push(P.x + N.x * v * hw, P.y + N.y * v * hw, P.z + Math.abs(v) * hw * dobra);
      uv.push(u, -v);
      s.push(u);
      cen.push(P.x, P.y, P.z);
    }
  }
  for (let i = 0; i < nu; i++) {
    for (let j = 0; j < nv; j++) {
      const a = i * (nv + 1) + j, b = a + nv + 1;
      idx.push(a, b, a + 1, b, b + 1, a + 1);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('aFolha', new THREE.Float32BufferAttribute(uv, 2));
  g.setAttribute('aS', new THREE.Float32BufferAttribute(s, 1));
  g.setAttribute('aCentro', new THREE.Float32BufferAttribute(cen, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  return g;
}

// ---------- pontos com brilho (partículas, nós, luzes) ----------
const pontoVert = /* glsl */ `
  attribute vec3 aIni; attribute vec3 aCtrl; attribute vec4 aT; attribute vec4 aP; attribute float aNasce;
  uniform float uTempo, uEscala, uGeral;
  varying float vA; varying float vQuente; varying float vTipo; varying float vMix;
  void main(){
    // aNasce = quando aparece
    // aT = (parte, chega, some, semente)   aP = (tamanho, tipo, deriva, mistura de cor)
    float p = clamp((uTempo - aT.x) / max(aT.y - aT.x, 1e-3), 0.0, 1.0);
    float e = p < 0.5 ? 4.0 * p * p * p : 1.0 - pow(-2.0 * p + 2.0, 3.0) / 2.0;
    vec3 pos = mix(mix(aIni, aCtrl, e), mix(aCtrl, position, e), e);
    float voo = 1.0 - e;
    pos.x += sin(uTempo * 5.3 + aT.w * 37.0) * voo * 16.0;
    pos.y += cos(uTempo * 4.7 + aT.w * 23.0) * voo * 16.0;
    pos += vec3(sin(uTempo * 0.7 + aT.w * 11.0), cos(uTempo * 0.6 + aT.w * 7.0), sin(uTempo * 0.5 + aT.w * 5.0)) * aP.z;
    vec4 mv = modelViewMatrix * vec4(pos, 1.0);
    gl_Position = projectionMatrix * mv;
    float nasce = smoothstep(aNasce - 0.25, aNasce + 0.1, uTempo);
    float flash = exp(-pow((uTempo - aNasce - 0.05) / 0.16, 2.0)) * step(aT.y - aT.x, 0.001) * step(0.5, aP.y) * step(aP.y, 2.5);
    float some = 1.0 - smoothstep(aT.z, aT.z + 0.45, uTempo);
    float pisca = 0.75 + 0.25 * sin(uTempo * 7.0 + aT.w * 50.0);
    vA = nasce * some * uGeral * mix(1.0, pisca, step(0.999, p));
    vQuente = exp(-pow((p - 1.0) / 0.12, 2.0)) * step(0.001, aT.y - aT.x) + flash;
    vTipo = aP.y; vMix = aP.w;
    float mult = aP.y > 2.5 ? 8.0 : (aP.y > 1.5 ? 4.8 : (aP.y > 0.5 ? 6.4 : 10.0));
    gl_PointSize = aP.x * mult * uEscala / -mv.z * (1.0 + vQuente * 0.6);
  }`;
const pontoFrag = /* glsl */ `
  uniform vec3 uNucleo, uHalo, uNucleo2;
  varying float vA; varying float vQuente; varying float vTipo; varying float vMix;
  void main(){
    vec2 c = gl_PointCoord * 2.0 - 1.0; float r = length(c);
    float nuc, halo;
    if (vTipo > 2.5) {            // luz suave, sem núcleo duro
      nuc = exp(-r * r * 14.0) * 0.55;
      halo = exp(-r * r * 4.0) * 0.32;
    } else if (vTipo > 1.5) {     // anel
      nuc = exp(-pow((r - 0.42) / 0.07, 2.0)) + smoothstep(0.14, 0.05, r) * 0.0;
      halo = exp(-r * r * 4.0) * 0.35;
    } else if (vTipo > 0.5) {     // ponto firme
      nuc = smoothstep(0.36, 0.26, r);
      halo = exp(-r * r * 5.0) * 0.5;
    } else {                      // partícula
      nuc = smoothstep(0.2, 0.1, r);
      halo = exp(-r * r * 7.0) * 0.5;
    }
    vec3 cn = mix(uNucleo, uNucleo2, vMix);
    vec3 col = mix(uHalo, cn, clamp(nuc + vQuente * 0.5, 0.0, 1.0));
    float a = clamp(nuc + halo * (1.0 + vQuente), 0.0, 1.0) * vA;
    if (a < 0.003) discard;
    gl_FragColor = vec4(col, a);
  }`;
function nuvemPontos(lista) {
  // lista de { fim:V3, ini:V3, ctrl:V3, t:[parte,chega,some,semente], p:[tam,tipo,deriva,mistura] }
  const n = lista.length;
  const f = (k, d) => new Float32Array(n * d);
  const pos = f(0, 3), ini = f(0, 3), ctrl = f(0, 3), tt = f(0, 4), pp = f(0, 4), nas = f(0, 1);
  lista.forEach((o, i) => {
    pos.set([o.fim.x, o.fim.y, o.fim.z], i * 3);
    const a = o.ini ?? o.fim, c = o.ctrl ?? a;
    ini.set([a.x, a.y, a.z], i * 3);
    ctrl.set([c.x, c.y, c.z], i * 3);
    tt.set(o.t, i * 4);
    pp.set(o.p, i * 4);
    nas[i] = o.nasce ?? Math.min(o.t[0], o.t[1]);
  });
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  g.setAttribute('aIni', new THREE.BufferAttribute(ini, 3));
  g.setAttribute('aCtrl', new THREE.BufferAttribute(ctrl, 3));
  g.setAttribute('aT', new THREE.BufferAttribute(tt, 4));
  g.setAttribute('aP', new THREE.BufferAttribute(pp, 4));
  g.setAttribute('aNasce', new THREE.BufferAttribute(nas, 1));
  const m = new THREE.ShaderMaterial({
    uniforms: {
      uTempo: U.uTempo, uEscala: { value: ESCALA_PONTO }, uGeral: { value: 1 },
      uNucleo: { value: corTela('#c6f27a') }, uNucleo2: { value: corTela('#e9fff1') }, uHalo: { value: corTela('#4dbb39') },
    },
    vertexShader: pontoVert, fragmentShader: pontoFrag, transparent: true, depthWrite: false,
  });
  const pts = new THREE.Points(g, m);
  pts.frustumCulled = false;
  pts.renderOrder = 8;
  return pts;
}

// ---------- tampa das letras ----------
// A ExtrudeGeometry (r187) triangula a tampa sobre o contorno recuado pelo bisel (11 px para
// dentro). Onde a curva do contorno fecha mais que esse recuo, o contorno recuado dá uma laçada
// e o earcut erra a triangulação: no "m" os triângulos cobriam o vão entre as pernas. A tampa é
// refeita aqui com as laçadas desfeitas (cada laçada vira o ponto em que o contorno se cruza);
// as laterais e o bisel ficam como a ExtrudeGeometry fez.
function vetorBisel(p, a, b) { // getBevelVec da ExtrudeGeometry r187
  const vpx = p.x - a.x, vpy = p.y - a.y, vnx = b.x - p.x, vny = b.y - p.y;
  const lsq = vpx * vpx + vpy * vpy, c0 = vpx * vny - vpy * vnx;
  let tx, ty, s;
  if (Math.abs(c0) > Number.EPSILON) {
    const lp = Math.sqrt(lsq), ln = Math.sqrt(vnx * vnx + vny * vny);
    const psx = a.x - vpy / lp, psy = a.y + vpx / lp, nsx = b.x - vny / ln, nsy = b.y + vnx / ln;
    const sf = ((nsx - psx) * vny - (nsy - psy) * vnx) / c0;
    tx = psx + vpx * sf - p.x;
    ty = psy + vpy * sf - p.y;
    const l2 = tx * tx + ty * ty;
    if (l2 <= 2) return new THREE.Vector2(tx, ty);
    s = Math.sqrt(l2 / 2);
  } else {
    const mesmo = vpx > Number.EPSILON ? vnx > Number.EPSILON
      : vpx < -Number.EPSILON ? vnx < -Number.EPSILON : Math.sign(vpy) === Math.sign(vny);
    if (mesmo) { tx = -vpy; ty = vpx; s = Math.sqrt(lsq); } else { tx = vpx; ty = vpy; s = Math.sqrt(lsq / 2); }
  }
  return new THREE.Vector2(tx / s, ty / s);
}
function juntaSobrepostos(pts) { // mergeOverlappingPoints da ExtrudeGeometry r187
  let ant = pts[0];
  for (let i = 1; i <= pts.length; i++) {
    const k = i % pts.length, p = pts[k];
    const esc = Math.max(Math.abs(p.x), Math.abs(p.y), Math.abs(ant.x), Math.abs(ant.y));
    if ((p.x - ant.x) ** 2 + (p.y - ant.y) ** 2 <= 1e-20 * esc * esc) { pts.splice(k, 1); i--; continue; }
    ant = p;
  }
}
function desfazLacadas(r) {
  const n = r.length, janela = Math.min(80, Math.floor(n / 3));
  const corta = (p1, p2, q1, q2) => {
    const ax = p2.x - p1.x, ay = p2.y - p1.y, bx = q2.x - q1.x, by = q2.y - q1.y;
    const den = ax * by - ay * bx;
    if (Math.abs(den) < 1e-12) return null;
    const ox = q1.x - p1.x, oy = q1.y - p1.y;
    const t = (ox * by - oy * bx) / den, u = (ox * ay - oy * ax) / den;
    return t > 0 && t < 1 && u > 0 && u < 1 ? new THREE.Vector2(p1.x + t * ax, p1.y + t * ay) : null;
  };
  for (let i = 0; i < n; i++) {
    for (let k = 2; k <= janela; k++) {
      const j = (i + k) % n, x = corta(r[i], r[(i + 1) % n], r[j], r[(j + 1) % n]);
      if (x) for (let m = 1; m <= k; m++) r[(i + m) % n].copy(x);
    }
  }
  return r;
}
function refazTampas(geo, formas, op) {
  const P = geo.attributes.position.array, UV = geo.attributes.uv.array;
  const pos = [], uv = [], grupos = [];
  formas.forEach((forma, s) => {
    const pts = forma.extractPoints(op.curveSegments);
    let cont = pts.shape;
    const furos = pts.holes;
    if (!THREE.ShapeUtils.isClockWise(cont)) {
      cont = cont.reverse();
      for (let h = 0; h < furos.length; h++) if (THREE.ShapeUtils.isClockWise(furos[h])) furos[h] = furos[h].reverse();
    }
    juntaSobrepostos(cont);
    furos.forEach(juntaSobrepostos);
    const recua = (c) => desfazLacadas(c.map((p, i) =>
      p.clone().addScaledVector(vetorBisel(p, c[(i + c.length - 1) % c.length], c[(i + 1) % c.length]), op.bevelOffset)));
    const anel = recua(cont), aneis = furos.map(recua);
    const faces = THREE.ShapeUtils.triangulateShape(anel, aneis);
    const vs = anel.concat(...aneis);
    const ini = pos.length / 3;
    for (const [ordem, z] of [[[2, 1, 0], -op.bevelThickness], [[0, 1, 2], op.depth + op.bevelThickness]]) {
      for (const f of faces) for (const o of ordem) { const p = vs[f[o]]; pos.push(p.x, p.y, z); uv.push(p.x, p.y); }
    }
    grupos.push([ini, pos.length / 3 - ini, 0]);
    const lado = geo.groups[2 * s + 1];
    grupos.push([pos.length / 3, lado.count, 1]);
    for (let i = lado.start * 3; i < (lado.start + lado.count) * 3; i++) pos.push(P[i]);
    for (let i = lado.start * 2; i < (lado.start + lado.count) * 2; i++) uv.push(UV[i]);
  });
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.clearGroups();
  for (const g of grupos) geo.addGroup(...g);
  geo.computeVertexNormals();
}

// ---------- letras ----------
const svg = new SVGLoader();
const formas = {};
for (const [k, L] of Object.entries(dados.letras)) {
  const d = svg.parse(`<svg xmlns="http://www.w3.org/2000/svg"><path d="${L.path}"/></svg>`);
  formas[k] = SVGLoader.createShapes(d.paths[0]);
}
const ORDEM = ['K', 'u', 'm', 'o'];
const CANAL = { K: new THREE.Vector3(1, 0, 0), m: new THREE.Vector3(1, 0, 0), u: new THREE.Vector3(0, 1, 0), o: new THREE.Vector3(0, 1, 0) };
const PROF = 50, BISEL = 14, BISEL_L = 11;
const letras = {};
const grupoLetras = new THREE.Group();
scene.add(grupoLetras);
for (const k of ORDEM) {
  const op = {
    depth: PROF, bevelEnabled: true, bevelThickness: BISEL, bevelSize: BISEL_L, bevelOffset: -BISEL_L,
    bevelSegments: 8, curveSegments: 12,
  };
  const g = new THREE.ExtrudeGeometry(formas[k], op);
  refazTampas(g, formas[k], op);
  g.translate(0, 0, -(PROF + BISEL)); // a face da frente fica em z = 0 do objeto
  const mat = materialLetra(CANAL[k], k === 'u');
  const me = new THREE.Mesh(g, mat);
  me.scale.y = -1;
  me.position.set(-RX, RY, FRENTE);
  grupoLetras.add(me);
  letras[k] = me;
}

// contornos das letras (pontos igualmente espaçados), em coordenadas da referência
function contornos(k, passo = 4) {
  const out = [];
  for (const sh of formas[k]) {
    for (const curva of [sh, ...sh.holes]) {
      const comp = curva.getLength();
      const n = Math.max(40, Math.round(comp / passo));
      out.push(curva.getSpacedPoints(n).slice(0, n));
    }
  }
  return out;
}
const CONT = Object.fromEntries(ORDEM.map((k) => [k, contornos(k)]));

// ---------- tempos das letras ----------
const T_CONT = { K: 1.25, u: 1.5, m: 1.75, o: 2.0 }; // contorno luminoso (0,6 s)
const T_ENCHE = { K: 2.0, u: 2.3, m: 2.6, o: 2.9 }; // a letra se forma (0,85 s)

// contornos luminosos
const contornosLuz = [];
for (const k of ORDEM) {
  for (const c of CONT[k]) {
    const pts = c.map((p) => V(p.x, p.y, FRENTE + 0.8));
    const me = fita(pts, 9, '#f2ffd2', '#5fc743', { fechada: true, duplo: true, nucleo: 0.2, halo: 0.55, ordem: 6 });
    contornosLuz.push({ k, me });
    scene.add(me);
  }
}

// ---------- cena 1: rede de circuitos de fundo ----------
const rnd = aleatorio(7);
function pontoExtremo(x, dir) {
  // ponto do contorno mais acima (dir=-1) ou mais abaixo (dir=+1) perto de x
  let best = null;
  for (const k of ORDEM) for (const c of CONT[k]) for (const p of c) {
    if (Math.abs(p.x - x) > 5) continue;
    if (!best || (dir < 0 ? p.y < best.y : p.y > best.y)) best = p;
  }
  return best;
}
const trilhas = [];
{
  const topo = [330, 600, 905, 1160, 1420, 1640, 1830];
  const base = [380, 700, 1010, 1265, 1560, 1790];
  const fazer = (x, dir, i) => {
    const e = pontoExtremo(x, dir);
    if (!e) return;
    const s = x < 1063 ? -1 : 1;
    const Z = -60;
    const E = V(e.x, e.y + dir * 10, Z);
    const sy = -dir; // no mundo o y é invertido
    const a = 40 + rnd() * 80, b = 60 + rnd() * 110;
    const P1 = E.clone().add(new THREE.Vector3(0, sy * a, 0));
    const P2 = P1.clone().add(new THREE.Vector3(s * b, sy * b, 0));
    const yFim = sy * (560 + rnd() * 150);
    const P3 = new THREE.Vector3(P2.x, yFim, Z);
    const pts = [P3, P2, P1, E];
    const t0 = 0.08 + rnd() * 0.45, dur = 0.8 + rnd() * 0.35;
    const me = fita(pts, 11, '#bff09a', '#6fd052', { nucleo: 0.2, halo: 0.42, cabeca: 1.2, ordem: 2 });
    trilhas.push({ me, t0, dur, ini: P3, fim: E, pts });
    scene.add(me);
  };
  topo.forEach((x, i) => fazer(x, -1, i));
  base.forEach((x, i) => fazer(x, +1, i));
  // duas pela esquerda e duas pela direita
  const lateral = (yRef, lado) => {
    const xRef = lado < 0 ? 262 : 1912;
    const E = V(xRef + lado * 6, yRef, -60);
    const P1 = E.clone().add(new THREE.Vector3(lado * (60 + rnd() * 60), 0, 0));
    const d = 70 + rnd() * 80, sy = yRef < 376 ? 1 : -1;
    const P2 = P1.clone().add(new THREE.Vector3(lado * d, sy * d, 0));
    const P3 = new THREE.Vector3(lado * (1250 + rnd() * 180), P2.y, -60);
    const t0 = 0.2 + rnd() * 0.45, dur = 0.9 + rnd() * 0.3;
    const me = fita([P3, P2, P1, E], 11, '#bff09a', '#6fd052', { nucleo: 0.2, halo: 0.42, cabeca: 1.2, ordem: 2 });
    trilhas.push({ me, t0, dur, ini: P3, fim: E, pts: [P3, P2, P1, E] });
    scene.add(me);
  };
  lateral(250, -1); lateral(450, -1); lateral(330, 1); lateral(440, 1);
}

// ---------- partículas que formam as letras ----------
const listaPart = [];
const ctx2d = document.createElement('canvas').getContext('2d');
const path2d = Object.fromEntries(ORDEM.map((k) => [k, new Path2D(dados.letras[k].path)]));
{
  const r = aleatorio(21);
  const perim = ORDEM.map((k) => CONT[k].reduce((s, c) => s + c.length, 0));
  const totalPerim = perim.reduce((a, b) => a + b, 0);
  ORDEM.forEach((k, li) => {
    const nCont = Math.round((1400 * perim[li]) / totalPerim);
    const todos = CONT[k].flat();
    const alvo = [];
    for (let i = 0; i < nCont; i++) {
      const p = todos[Math.floor((i / nCont) * todos.length)];
      alvo.push(V(p.x, p.y, FRENTE + 1));
    }
    // pontos de dentro
    const xs = todos.map((p) => p.x), ys = todos.map((p) => p.y);
    const [x0, x1, y0, y1] = [Math.min(...xs), Math.max(...xs), Math.min(...ys), Math.max(...ys)];
    let dentro = 0;
    while (dentro < Math.round(nCont * 0.25)) {
      const x = x0 + r() * (x1 - x0), y = y0 + r() * (y1 - y0);
      if (ctx2d.isPointInPath(path2d[k], x, y, 'evenodd')) { alvo.push(V(x, y, FRENTE + 1)); dentro++; }
    }
    const tc = T_CONT[k];
    for (const fim of alvo) {
      const chega = tc - 0.15 + r() * 0.6;
      const dur = 0.85 + r() * 0.55;
      let ini, nasce;
      const tr = trilhas[Math.floor(r() * trilhas.length)];
      let parte = chega - dur;
      if (r() < 0.4 && tr.t0 + tr.dur < chega - 0.5) {
        ini = tr.fim.clone().add(new THREE.Vector3((r() - 0.5) * 30, (r() - 0.5) * 30, (r() - 0.5) * 40));
        parte = Math.max(tr.t0 + tr.dur - 0.05, chega - dur);
        nasce = parte;
      } else {
        nasce = 0.05 + r() * 0.7;
        ini = new THREE.Vector3((r() - 0.5) * 3000, (r() - 0.5) * 1700, -500 + r() * 1300);
        if (ini.distanceTo(fim) < 350) ini.add(new THREE.Vector3(0, 600 * Math.sign(ini.y || 1), 0));
      }
      const meio = ini.clone().lerp(fim, 0.5);
      const ctrl = meio.add(new THREE.Vector3((r() - 0.5) * 420, (r() - 0.5) * 420, (r() - 0.5) * 300));
      const some = T_ENCHE[k] + 0.1 + r() * 0.5;
      listaPart.push({ fim, ini, ctrl, nasce, t: [parte, chega, some, r()], p: [1.0 + r() * 1.0, 0, 0, r() < 0.3 ? 1 : 0] });
    }
  });
}
const particulas = nuvemPontos(listaPart);
scene.add(particulas);

// pontos de luz do começo (nós das trilhas) e poeira de luz ambiente
const listaNos = [];
const invInOutQuad = (f) => (f < 0.5 ? Math.sqrt(f / 2) : 1 - Math.sqrt((1 - f) / 2));
for (const tr of trilhas) {
  // pequenos pontos nas dobras, acesos quando a cabeça do traço passa
  const L = [0];
  for (let i = 1; i < tr.pts.length; i++) L.push(L[i - 1] + tr.pts[i].distanceTo(tr.pts[i - 1]));
  for (let i = 1; i < tr.pts.length - 1; i++) {
    const tq = tr.t0 + tr.dur * invInOutQuad(L[i] / L[L.length - 1]);
    listaNos.push({ fim: tr.pts[i], t: [tq, tq, 2.7 + rnd() * 0.5, rnd()], p: [2.4, 1, 0, 0] });
  }
  listaNos.push({ fim: tr.ini, t: [tr.t0 - 0.12, tr.t0 - 0.12, 3.0 + rnd() * 0.6, rnd()], p: [7.5, 2, 0, 0] });
  listaNos.push({ fim: tr.fim, t: [tr.t0 + tr.dur, tr.t0 + tr.dur, 2.6 + rnd() * 0.6, rnd()], p: [3.0, 1, 0, 0] });
}
const nosCena1 = nuvemPontos(listaNos);
scene.add(nosCena1);

const listaPoeira = [];
{
  const r = aleatorio(33);
  for (let i = 0; i < 110; i++) {
    const p = new THREE.Vector3((r() - 0.5) * 3400, (r() - 0.5) * 1900, -800 + r() * 1300);
    if (Math.abs(p.y) < 330 && Math.abs(p.x) < 1000 && p.z > -100) p.y += 500 * Math.sign(p.y || 1);
    const t = r() * 0.9;
    listaPoeira.push({ fim: p, t: [t, t, 99, r()], p: [2.5 + r() * 4.0, 3, 10 + r() * 22, r() < 0.5 ? 1 : 0] });
  }
}
const poeira = nuvemPontos(listaPoeira);
scene.add(poeira);

// ---------- sombra suave atrás do logo ----------
const SOMBRA_K = 0.5, SOMBRA_M = 90;
function planoSombra(desenhar, desfoque, opac) {
  const cw = Math.round((REFW + 2 * SOMBRA_M) * SOMBRA_K), ch = Math.round((REFH + 2 * SOMBRA_M) * SOMBRA_K);
  const a = document.createElement('canvas'); a.width = cw; a.height = ch;
  const ca = a.getContext('2d');
  ca.setTransform(SOMBRA_K, 0, 0, SOMBRA_K, SOMBRA_M * SOMBRA_K, SOMBRA_M * SOMBRA_K);
  ca.fillStyle = '#fff'; ca.strokeStyle = '#fff'; ca.lineCap = 'round'; ca.lineJoin = 'round';
  desenhar(ca);
  const b = document.createElement('canvas'); b.width = cw; b.height = ch;
  const cb = b.getContext('2d');
  cb.fillStyle = '#000'; cb.fillRect(0, 0, cw, ch);
  cb.filter = `blur(${desfoque * SOMBRA_K}px)`;
  cb.drawImage(a, 0, 0);
  const tex = new THREE.CanvasTexture(b);
  tex.colorSpace = THREE.NoColorSpace;
  const m = new THREE.MeshBasicMaterial({
    color: cs('#5b6a3c'), alphaMap: tex, transparent: true, opacity: 0, depthWrite: false, toneMapped: false,
  });
  const me = new THREE.Mesh(new THREE.PlaneGeometry(REFW + 2 * SOMBRA_M, REFH + 2 * SOMBRA_M), m);
  me.position.copy(V(REFW / 2 + 7, REFH / 2 + 30, -75));
  me.scale.setScalar(1.02);
  me.renderOrder = -10;
  me.userData.max = opac;
  scene.add(me);
  return me;
}
const sombras = Object.fromEntries(ORDEM.map((k) => [k, planoSombra((c) => c.fill(path2d[k], 'evenodd'), 26, 0.26)]));

// ---------- cena 3: vinhas, folhas, fita, fios, bolhas, circuitos ----------
const pv = (arr, z = 0) => arr.map(([x, y, zz]) => V(x, y, zz ?? z));
const vinhas = [];
function vinha(pts, raio, t0, dur, hex = '#4dab3c', o = {}) {
  const g = geoTubo(pts, raio, o.segs ?? 120, o.radial ?? 10);
  const m = materialTubo(hex, { proprio: o.proprio ?? 0.26, luz: o.luz ?? 0.5, rugosidade: o.rug });
  const me = new THREE.Mesh(g, m);
  scene.add(me);
  vinhas.push({ me, t0, dur, ease: o.ease ?? inOutCubic });
  return me;
}
// V1: do lado esquerdo do K, desce e passa por baixo até sumir atrás da perna
vinha(pv([[263, 317], [230, 363], [213, 420], [220, 470], [243, 517], [290, 551], [360, 561], [450, 558], [520, 546, -8], [575, 536, -40]]),
  (u) => 5.5 + 3.2 * Math.sin(Math.PI * Math.min(1, u * 1.4)) * (1 - u * 0.35), 4.0, 0.95);
// caule das folhas do K
vinha(pv([[270, 306], [242, 280], [226, 250], [218, 222]]), (u) => 4.6 - u * 1.4, 4.1, 0.4, '#4dab3c', { segs: 40 });
// V2: do alto do o, contorna a direita
vinha(pv([[1846, 262, 6], [1890, 248, 6], [1945, 258, 6], [1983, 292, 6], [1996, 345, 6], [1985, 400, 6], [1960, 440, 6], [1932, 462, 6]]),
  (u) => 6.5 - u * 2.2, 4.3, 0.85);
// fios de circuito (mais claros, com nós)
const fios = [];
function fio(pts, t0, dur, raio = 2.1) {
  const me = vinha(pts, raio, t0, dur, '#8fd56c', { proprio: 0.45, luz: 1.2, segs: 90, radial: 8, rug: 0.18 });
  fios.push(vinhas[vinhas.length - 1]);
  return me;
}
fio(pv([[1328, 214], [1400, 150], [1500, 108], [1600, 99], [1700, 102], [1785, 122]]), 4.6, 0.8, 2.2);
fio(pv([[905, 556], [1000, 557], [1118, 560]]), 4.45, 0.55, 2.0);
fio(pv([[845, 600], [900, 606], [1009, 607]]), 4.55, 0.55, 2.0);
fio(pv([[1906, 286], [1948, 340], [1962, 400], [1950, 465], [1915, 525], [1860, 568], [1790, 596], [1700, 605]]), 4.8, 0.85, 1.8);
// hastes das gotas
const hasteB1 = vinha(pv([[520, 548, -2], [521, 556, 2], [520, 562, 6]]), 2.0, 5.0, 0.2, '#6cc04f', { segs: 12, radial: 8 });
const hasteB2 = vinha(pv([[1585, 100], [1585, 105], [1585, 110]]), 1.6, 5.25, 0.15, '#8fd56c', { segs: 10, radial: 8 });

// contas de vidro nas pontas dos fios
const contas = [];
function conta(x, y, r, t0, anel = false, z = 0) {
  const geo = anel ? new THREE.TorusGeometry(r, r * 0.26, 14, 40) : new THREE.SphereGeometry(r, 28, 20);
  const m = new THREE.MeshPhysicalMaterial({
    color: cs(anel ? '#7fcf5c' : '#62bd47'), roughness: 0.12, clearcoat: 1, clearcoatRoughness: 0.04,
    emissive: cs('#7fd65a'), emissiveIntensity: 0.25, dithering: true,
  });
  const me = new THREE.Mesh(geo, m);
  me.position.copy(V(x, y, z));
  me.scale.setScalar(0.0001);
  scene.add(me);
  contas.push({ me, t0 });
}
conta(1328, 214, 7, 4.6);
conta(1123, 560, 10, 5.0);
conta(1018, 607, 8.5, 5.1, true);
conta(1906, 286, 4.5, 4.8);
conta(1697, 605, 4.5, 5.6);

// fita-folha sob o m e o o
const fitaFolha = (() => {
  const pts = pv([[1398, 512, 26], [1480, 540, 20], [1580, 565, 14], [1680, 580, 10], [1780, 575, 8], [1860, 545, 6], [1900, 490, 4], [1912, 430, 2]]);
  const g = geoFitaFolha(pts, (u) => 4 + 32 * Math.pow(Math.sin(Math.PI * Math.min(1, u * 1.05)), 0.75) * (1 - 0.35 * u));
  const m = materialFolha();
  m.userData.u.uClara.value = cs('#6fbd3e');
  m.userData.u.uProprio.value = 0.14;
  m.userData.u.uEscura.value = cs('#23772b');
  // a fita cresce ao longo do comprimento
  m.userData.u.uDesenho = { value: 0 };
  const antes = m.onBeforeCompile;
  m.onBeforeCompile = (sh) => {
    antes(sh);
    sh.uniforms.uDesenho = m.userData.u.uDesenho;
    sh.vertexShader = sh.vertexShader
      .replace('attribute vec2 aFolha;', 'attribute vec2 aFolha; attribute float aS; attribute vec3 aCentro; uniform float uDesenho; varying float vS2;')
      .replace('vFolha = aFolha;', `vFolha = aFolha; vS2 = aS;
        float afina = smoothstep(uDesenho + 0.001, uDesenho - 0.05, aS);
        transformed = aCentro + (transformed - aCentro) * max(afina, 0.02);`);
    sh.fragmentShader = sh.fragmentShader
      .replace('varying vec2 vFolha;', 'varying vec2 vFolha; varying float vS2; uniform float uDesenho;')
      .replace('float fu = vFolha.x', 'if (vS2 > uDesenho) discard;\n        float fu = vFolha.x');
  };
  m.customProgramCacheKey = () => 'fitaFolha';
  const me = new THREE.Mesh(g, m);
  scene.add(me);
  return me;
})();

// folhas
const matFolha = materialFolha();
const folhas = [];
function folha(base, ponta, larg, z, t0, o = {}) {
  const b = V(base[0], base[1], z), p = V(ponta[0], ponta[1], z + (o.dz ?? 0));
  const eixo = p.clone().sub(b);
  const comp = eixo.length();
  const ang = Math.atan2(eixo.y, eixo.x);
  // a metade virada para cima-esquerda (luz) fica clara
  const perp = new THREE.Vector2(-Math.sin(ang), Math.cos(ang));
  const lado = perp.dot(new THREE.Vector2(-0.6, 0.8)) > 0 ? 1 : -1;
  const g = geoFolha(comp, larg, { lado, dobra: o.dobra ?? 0.34, arco: o.arco ?? 0.08, curva: (o.curva ?? 0.05) * lado });
  const me = new THREE.Mesh(g, matFolha);
  const piv = new THREE.Group();
  piv.position.copy(b);
  piv.rotation.z = ang;
  const abre = new THREE.Group();
  abre.add(me);
  piv.add(abre);
  scene.add(piv);
  folhas.push({ piv, abre, t0, dur: o.dur ?? 0.75, ang });
}
folha([262, 297], [84, 252], 66, 2, 4.3);
folha([218, 222], [263, 113], 48, 2, 4.42, { curva: -0.06 });
folha([1846, 260], [1796, 114], 80, 12, 4.6);
folha([1932, 462], [1984, 354], 50, 8, 5.0);
folha([1416, 520], [1336, 412], 62, 58, 4.75, { dz: 14 });

// circuitos sobre as letras
const circuitos = [];
function circuito(pts, t0, dur, o = {}) {
  const me = fita(pts.map(([x, y]) => V(x, y, FRENTE + 0.9)), o.larg ?? 8, '#d9f9a8', '#86dc6a', { nucleo: 0.22, halo: 0.4, cabeca: 1.3, ordem: 7 });
  scene.add(me);
  circuitos.push({ me, t0, dur, x: pts[0][0] });
}
function arco(cx, cy, rx, ry, a0, a1, n = 40) {
  const out = [];
  for (let i = 0; i <= n; i++) {
    const a = THREE.MathUtils.degToRad(a0 + (a1 - a0) * (i / n));
    out.push([cx + rx * Math.cos(a), cy + ry * Math.sin(a)]);
  }
  return out;
}
circuito([[306, 209], [306, 330], [322, 346], [322, 478]], 4.2, 0.55);
circuito([[352, 240], [352, 410], [372, 430], [372, 505]], 4.3, 0.55);
circuito([[470, 268], [640, 158], [736, 126]], 4.38, 0.5);
circuito([[520, 410], [660, 497], [790, 560], [816, 569]], 4.5, 0.6);
// no "u" o filete desce a haste esquerda e contorna a tigela até encostar na borda do creme
// (raio medido na referência: 128 px de 180° a 150°, 122 px a 140°); a ponta afina
const filU = [[742.5, 292], [740, 330]];
for (let a = 180; a >= 136; a -= 2) {
  const r = a >= 150 ? 128 : 128 - (150 - a) * 0.6, t = THREE.MathUtils.degToRad(a);
  filU.push([865.5 + r * Math.cos(t), 368.5 + r * Math.sin(t)]);
}
circuito(filU, 4.6, 0.75, { larg: (s) => 8 * (1 - 0.8 * THREE.MathUtils.smoothstep(s, 0.8, 1)) });
circuito([[1265, 330], [1265, 470]], 4.72, 0.4);
circuito(arco(1710, 375.5, 143, 114.5, 198, 262), 4.85, 0.5);
circuito(arco(1710, 375.5, 143, 114.5, 24, 66), 4.95, 0.4);

// nós dos circuitos (anéis e pontos) sobre as letras
const listaNosLetras = [];
const no = (x, y, tam, tipo, t, z = FRENTE + 1.2, mixc = 0) => listaNosLetras.push({ fim: V(x, y, z), t: [t, t, 99, rnd()], p: [tam, tipo, 0, mixc] });
no(306, 200, 9, 2, 4.2);
no(322, 484, 3.6, 1, 4.75);
no(352, 234, 3.6, 1, 4.3);
no(372, 511, 3.6, 1, 4.85);
no(742, 124, 4.2, 1, 4.88);
no(743.5, 277.5, 14.5, 2, 4.6); // anel do circuito do "u": centro e raio medidos na referência (r 14,8)
rnd(); // o ponto que fechava o filete do "u" saiu; a chamada fica para não mudar a sequência aleatória
no(1265, 322, 5.5, 2, 4.72);
no(1265, 485, 4.4, 1, 5.12);
const a1 = arco(1710, 375.5, 143, 114.5, 198, 262, 1);
no(a1[0][0], a1[0][1], 3.6, 1, 4.85);
no(a1[1][0], a1[1][1], 6, 2, 5.35);
const a2 = arco(1710, 375.5, 143, 114.5, 24, 66, 1);
no(a2[1][0], a2[1][1], 3.6, 1, 5.35);
const nosLetras = nuvemPontos(listaNosLetras);
nosLetras.material.uniforms.uNucleo.value = corTela('#f2ffd9');
nosLetras.material.uniforms.uHalo.value = corTela('#7ad863');
scene.add(nosLetras);
// o nó brilhante na ponta da perna do K
const noForte = nuvemPontos([
  { fim: V(825, 572, FRENTE + 1.4), t: [5.1, 5.1, 99, 0.3], p: [40, 3, 0, 1] },
  { fim: V(825, 572, FRENTE + 1.5), t: [5.1, 5.1, 99, 0.3], p: [17, 3, 0, 1] },
  { fim: V(825, 572, FRENTE + 1.6), t: [5.1, 5.1, 99, 0.3], p: [6.5, 1, 0, 1] },
]);
noForte.material.blending = THREE.AdditiveBlending;
noForte.material.uniforms.uHalo.value = corTela('#5ff2c4');
noForte.material.uniforms.uNucleo2.value = corTela('#f6fffb');
scene.add(noForte);

// ---------- gotas e bolhas ----------
const bolhaVert = /* glsl */ `varying vec3 vN; varying vec3 vV;
  void main(){ vec4 mv = modelViewMatrix * vec4(position, 1.0); vN = normalize(normalMatrix * normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix * mv; }`;
const bolhaFrag = /* glsl */ `
  uniform float uOpac, uCorpo; uniform vec3 uTinta, uBorda, uClaro;
  varying vec3 vN; varying vec3 vV;
  void main(){
    vec3 n = normalize(vN), v = normalize(vV);
    float ndv = clamp(dot(n, v), 0.0, 1.0);
    float aro = smoothstep(0.55, 0.93, 1.0 - ndv);
    float topo = smoothstep(-0.1, 0.9, n.y);
    float fundo = smoothstep(0.0, 0.85, -n.y) * smoothstep(0.15, 0.7, ndv);
    vec3 col = uTinta * mix(1.0, 0.8, topo);
    col = mix(col, uClaro, fundo * 0.75);
    col = mix(col, uBorda, aro * 0.9);
    col += uClaro * exp(-pow((0.5 - ndv) / 0.08, 2.0)) * smoothstep(0.2, 0.8, -n.y) * 0.35;
    float s1 = pow(max(dot(n, normalize(normalize(vec3(0.42, 0.62, 0.66)) + v)), 0.0), 260.0) * 1.6;
    float s2 = pow(max(dot(n, normalize(normalize(vec3(0.62, 0.38, 0.68)) + v)), 0.0), 520.0) * 1.2;
    float s3 = pow(max(dot(n, normalize(normalize(vec3(-0.5, -0.55, 0.65)) + v)), 0.0), 40.0) * 0.25;
    float spec = clamp(s1 + s2, 0.0, 1.0);
    col += vec3(0.9, 1.0, 0.7) * s3;
    col = mix(col, vec3(1.0), spec);
    float a = max(mix(uCorpo, 1.0, aro), spec) * uOpac;
    gl_FragColor = vec4(col, clamp(a, 0.0, 1.0));
  }`;
const geoBolha = new THREE.SphereGeometry(1, 48, 32);
const bolhas = [];
function bolha(x, y, r, z, t0, o = {}) {
  const m = new THREE.ShaderMaterial({
    uniforms: { uOpac: { value: 0 }, uCorpo: { value: o.corpo ?? 0.45 },
      uTinta: { value: corTela(o.tinta ?? '#c4e8a4') }, uBorda: { value: corTela(o.borda ?? '#5aae44') }, uClaro: { value: corTela(o.claro ?? '#eefad0') } },
    vertexShader: bolhaVert, fragmentShader: bolhaFrag, transparent: true, depthWrite: false,
  });
  const me = new THREE.Mesh(geoBolha, m);
  me.position.copy(V(x, y, z));
  me.renderOrder = 9;
  scene.add(me);
  bolhas.push({ me, r, t0, base: me.position.clone(), ...o });
}
// contas de vidro verde (cores medidas na referência)
bolha(520, 588, 28, 8, 4.95, { tinta: '#3f8c10', borda: '#195f12', claro: '#8fd040', corpo: 0.95 });
bolha(1585, 128, 19, 4, 5.3, { tinta: '#b0e070', borda: '#3c9a26', claro: '#e2f59a', corpo: 0.9 });
bolha(1929, 216, 23, 12, 5.08, { tinta: '#a6cf40', borda: '#3a8c1e', claro: '#dcf27a', corpo: 0.92 });
bolha(1753, 632, 21, 10, 5.45, { tinta: '#86bd46', borda: '#2c8526', claro: '#c9ec86', corpo: 0.9 });
// bolhas soltas que sobem devagar (somem no fim)
{
  const r = aleatorio(55);
  const lugares = [[150, 640], [420, 70], [980, 660], [1180, 150], [1500, 690], [2040, 560], [60, 470], [1990, 120], [700, 690], [1250, 690]];
  lugares.forEach(([x, y], i) => bolha(x, y, 5 + r() * 9, -40 + r() * 120, 4.5 + i * 0.13, { solta: true, sobe: 40 + r() * 50, fase: r() * 6 }));
}

// brilho final (estrela de 4 pontas)
const estrela = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShaderMaterial({
  uniforms: { uK: { value: 0 }, uRot: { value: 0 } },
  vertexShader: /* glsl */ `varying vec2 vUv; void main(){ vUv = uv; vec4 mv = modelViewMatrix * vec4(0.0, 0.0, 0.0, 1.0);
    float s = length(modelMatrix[0].xyz); mv.xy += position.xy * s; gl_Position = projectionMatrix * mv; }`,
  fragmentShader: /* glsl */ `varying vec2 vUv; uniform float uK, uRot;
    void main(){ vec2 c = (vUv - 0.5) * 2.0; float cr = cos(uRot), sr = sin(uRot); c = mat2(cr, -sr, sr, cr) * c;
      float raio = exp(-abs(c.x) * 26.0) * exp(-abs(c.y) * 2.6) + exp(-abs(c.y) * 26.0) * exp(-abs(c.x) * 2.6);
      float nucleo = exp(-dot(c, c) * 30.0);
      float a = clamp((raio * 0.9 + nucleo) * uK, 0.0, 1.0);
      gl_FragColor = vec4(mix(vec3(0.93, 1.0, 0.85), vec3(1.0), nucleo), a); }`,
  transparent: true, depthWrite: false, depthTest: false,
}));
estrela.position.copy(V(1838, 252, 60));
estrela.scale.setScalar(150);
estrela.renderOrder = 20;
scene.add(estrela);

// sombra dos enfeites (folhas, vinhas, fita, bolhas)
const sombraEnfeites = planoSombra((c) => {
  const elipse = (b, p, w) => {
    const cx = (b[0] + p[0]) / 2, cy = (b[1] + p[1]) / 2, l = Math.hypot(p[0] - b[0], p[1] - b[1]) / 2;
    c.beginPath(); c.ellipse(cx, cy, l, w / 2, Math.atan2(p[1] - b[1], p[0] - b[0]), 0, Math.PI * 2); c.fill();
  };
  elipse([262, 297], [84, 252], 60); elipse([218, 222], [263, 113], 44); elipse([1846, 260], [1796, 114], 74);
  elipse([1932, 462], [1984, 354], 46);
  const linha = (pts, w) => { c.lineWidth = w; c.beginPath(); pts.forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y))); c.stroke(); };
  linha([[263, 317], [230, 363], [213, 420], [220, 470], [243, 517], [290, 551], [360, 561], [450, 558], [520, 546]], 11);
  linha([[1846, 262], [1890, 248], [1945, 258], [1983, 292], [1996, 345], [1985, 400], [1960, 440], [1932, 462]], 10);
  linha([[1400, 515], [1480, 540], [1580, 565], [1680, 580], [1780, 575], [1860, 545], [1900, 490], [1912, 430]], 26);
  for (const [x, y, r] of [[520, 588, 28], [1585, 128, 19], [1929, 216, 23], [1753, 632, 21]]) { c.beginPath(); c.arc(x, y, r, 0, 7); c.fill(); }
}, 22, 0.16);

// ---------- câmera ----------
const CX = -5, CY = 10;
const CAM = [
  { t: 0.0, p: [-640, -300, 4350], a: [-90, -40, 0] },
  { t: 2.0, p: [-470, -215, 4060], a: [-50, -20, 0] },
  { t: 4.0, p: [250, 105, 3430], a: [20, 12, 0] },
  { t: 6.0, p: [160, 65, 3540], a: [12, 10, 0] },
  { t: 7.6, p: [CX, CY, 3700], a: [CX, CY, 0] },
];
function hermite(keys, t, campo) {
  const n = keys.length;
  if (t <= keys[0].t) return keys[0][campo];
  if (t >= keys[n - 1].t) return keys[n - 1][campo];
  let i = 0;
  while (t > keys[i + 1].t) i++;
  const k0 = keys[i], k1 = keys[i + 1], dt = k1.t - k0.t, u = (t - k0.t) / dt;
  const tg = (j) => {
    if (j === n - 1) return [0, 0, 0];
    if (j === 0) return keys[1][campo].map((v, c) => (v - keys[0][campo][c]) / (keys[1].t - keys[0].t));
    return keys[j + 1][campo].map((v, c) => (v - keys[j - 1][campo][c]) / (keys[j + 1].t - keys[j - 1].t));
  };
  const m0 = tg(i), m1 = tg(i + 1);
  const h00 = 2 * u ** 3 - 3 * u ** 2 + 1, h10 = u ** 3 - 2 * u ** 2 + u, h01 = -2 * u ** 3 + 3 * u ** 2, h11 = u ** 3 - u ** 2;
  return k0[campo].map((v, c) => h00 * v + h10 * dt * m0[c] + h01 * k1[campo][c] + h11 * dt * m1[c]);
}
const alvoCam = new THREE.Vector3();

// ---------- linha do tempo ----------
function quadro(t) {
  U.uTempo.value = t;

  // câmera
  cam.position.fromArray(hermite(CAM, t, 'p'));
  alvoCam.fromArray(hermite(CAM, t, 'a'));
  cam.lookAt(alvoCam);

  // fundo
  fundoMat.uniforms.uAura.value = sstep(t, 0.2, 2.2) * (1 - 0.55 * sstep(t, 7.8, 9.0));
  fundoMat.uniforms.uBokeh.value = sstep(t, 0.0, 1.2) * (1 - 0.5 * sstep(t, 8.0, 9.0));

  // cena 1: trilhas de circuito acendem e depois saem
  for (const tr of trilhas) {
    const u = tr.me.material.uniforms;
    u.uProg.value = inOutQuad(lin(t, tr.t0, tr.t0 + tr.dur));
    u.uOpac.value = 0.85 * (1 - sstep(t, 2.3, 3.6));
    u.uDe.value = 0;
  }
  nosCena1.material.uniforms.uGeral.value = 1;
  poeira.material.uniforms.uGeral.value = 0.55 * (1 - 0.8 * sstep(t, 8.0, 8.9));

  // contornos luminosos e formação das letras
  for (const { k, me } of contornosLuz) {
    const u = me.material.uniforms;
    u.uProg.value = inOutCubic(lin(t, T_CONT[k], T_CONT[k] + 0.6));
    u.uOpac.value = 1 - sstep(t, T_ENCHE[k] + 0.55, T_ENCHE[k] + 1.0);
  }
  for (const k of ORDEM) {
    const me = letras[k], u = me.material.userData.u;
    const e = lin(t, T_ENCHE[k], T_ENCHE[k] + 0.85);
    me.visible = e > 0;
    u.uPreench.value = e >= 1 ? 200 : mix(-2, 100, inOutCubic(e));
    u.uBrilhoFrente.value = e > 0 && e < 1 ? Math.sin(Math.PI * Math.min(1, e * 1.15)) : 0;
    u.uEnergia.value = 0.55 * (1 - sstep(t, T_ENCHE[k] + 0.5, T_ENCHE[k] + 1.5)) * (e > 0 ? 1 : 0);
    me.scale.z = mix(0.05, 1, outCubic(lin(t, T_ENCHE[k] + 0.1, T_ENCHE[k] + 1.0)));
    me.material.iridescence = mix(1.0, 0.35, sstep(t, T_ENCHE[k] + 0.6, T_ENCHE[k] + 1.8));
    sombras[k].material.opacity = sombras[k].userData.max * sstep(t, T_ENCHE[k] + 0.2, T_ENCHE[k] + 1.1);
  }
  scene.environmentRotation.y = mix(-0.55, 0, inOutCubic(lin(t, 1.8, 4.8))) + 0.32 * inOutCubic(lin(t, 5.9, 7.6));
  scene.environmentRotation.x = 0.06 * Math.sin(t * 0.6);

  // cena 3: vinhas, fios, folhas, fita, bolhas, circuitos
  for (const vn of vinhas) {
    const u = vn.me.material.userData.u;
    const d = vn.ease(lin(t, vn.t0, vn.t0 + vn.dur));
    u.uDesenho.value = d;
    vn.me.visible = d > 0;
  }
  // correntes de luz nos fios depois de desenhados (e o pulso final)
  fios.forEach((f, i) => {
    const u = f.me.material.userData.u;
    const ciclo = ((t - (f.t0 + f.dur) - i * 0.3) / 1.6) % 1;
    const ativo = t > f.t0 + f.dur && t < 7.8 ? 1 : 0;
    u.uCorrente.value.set(ciclo * 1.3 - 0.15, 0.06, ativo * 0.8);
  });
  fitaFolha.material.userData.u.uDesenho.value = inOutCubic(lin(t, 4.35, 5.25));
  fitaFolha.visible = t > 4.35;
  for (const f of folhas) {
    const e = lin(t, f.t0, f.t0 + f.dur);
    const s = e <= 0 ? 0.0001 : outBack(e, 1.1);
    f.piv.scale.setScalar(Math.max(0.0001, s));
    f.abre.rotation.x = mix(1.25, 0, outCubic(e));
    f.piv.rotation.z = f.ang + mix(-0.35, 0, outCubic(e)) + 0.012 * Math.sin(t * 1.3 + f.t0 * 5) * sstep(t, f.t0 + f.dur, f.t0 + f.dur + 0.5) * (1 - sstep(t, 7.6, 8.6));
    f.piv.visible = e > 0;
  }
  matFolha.userData.u.uProprio.value = 0.2;
  for (const c of contas) {
    const e = lin(t, c.t0, c.t0 + 0.4);
    c.me.scale.setScalar(Math.max(0.0001, e <= 0 ? 0 : outBack(e, 2)));
  }
  for (const b of bolhas) {
    const e = lin(t, b.t0, b.t0 + 0.45);
    let s = e <= 0 ? 0.0001 : outBack(e, 1.6);
    let op = sstep(t, b.t0, b.t0 + 0.25);
    const pos = b.base.clone();
    if (b.solta) {
      op *= 0.9 * (1 - sstep(t, 7.9, 8.8));
      pos.y += (t - b.t0) * b.sobe * 0.35;
      pos.x += Math.sin(t * 0.9 + b.fase) * 6;
    } else {
      pos.y += Math.sin(t * 1.6 + b.r) * 2.5 * (1 - sstep(t, 7.6, 8.6));
    }
    b.me.position.copy(pos);
    b.me.scale.setScalar(Math.max(0.0001, s * b.r));
    b.me.material.uniforms.uOpac.value = op;
    b.me.visible = e > 0 && op > 0.001;
  }
  for (const c of circuitos) {
    const u = c.me.material.uniforms;
    u.uProg.value = inOutCubic(lin(t, c.t0, c.t0 + c.dur));
    u.uOpac.value = 0.9;
    // pulsos que correm de tempos em tempos e o pulso final
    const fase = ((t - c.t0 - c.dur) / 1.9) % 1;
    const corre = t > c.t0 + c.dur + 0.1 && t < 7.7 ? 0.9 : 0;
    const pfx = lin(t, 8.35, 9.35) * 1900 + 150;
    const final = Math.exp(-(((c.x - pfx) / 260) ** 2)) * Math.sin(Math.PI * lin(t, 8.35, 9.35));
    u.uCorrente.value.set(corre ? fase * 1.2 - 0.1 : lin(t, 8.35, 9.35) * 1.4 - 0.2, 40, corre + final * 0.9);
  }
  nosLetras.material.uniforms.uGeral.value = 1;
  noForte.material.uniforms.uGeral.value = 0.85 + 0.15 * Math.sin(t * 3.0);
  sombraEnfeites.material.opacity = sombraEnfeites.userData.max * sstep(t, 4.3, 5.6);

  // cena 4: onda de luz e brilho final
  const v = lin(t, 6.1, 7.4);
  U.uVarre.value.set(mix(-250, 2350, inOutQuad(v)), 130, v > 0 && v < 1 ? 0.75 * Math.sin(Math.PI * v) ** 0.6 : 0);
  const g = lin(t, 7.3, 7.9);
  estrela.material.uniforms.uK.value = Math.sin(Math.PI * g) ** 1.5 * 1.1;
  estrela.material.uniforms.uRot.value = 0.4 * g;

  // cena 5: pulso suave atravessa as letras
  const pz = lin(t, 8.35, 9.35);
  U.uPulso.value.set(mix(150, 2050, inOutQuad(pz)), 120, pz > 0 && pz < 1 ? 0.32 * Math.sin(Math.PI * pz) : 0);
}

window.renderAt = (t) => {
  quadro(t);
  renderer.render(scene, cam);
  renderer.getContext().finish();
};
window.info = () => {
  const gl = renderer.getContext();
  return { gl: gl.getParameter(gl.VERSION), pontoMax: gl.getParameter(gl.ALIASED_POINT_SIZE_RANGE)[1], prog: renderer.info.programs.length, tri: renderer.info.render.triangles, amostras: gl.getParameter(gl.SAMPLES) };
};

// prévia ao vivo quando aberto no navegador (sem ?render)
if (Q.has('t')) window.renderAt(+Q.get('t'));
else if (!Q.has('render')) {
  const t0 = performance.now();
  const loop = () => { window.renderAt(((performance.now() - t0) / 1000) % DUR); requestAnimationFrame(loop); };
  loop();
}
window.pronto = true;
