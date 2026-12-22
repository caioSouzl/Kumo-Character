// Monta um arquivo .stretch (ZIP com project.json + textures/) com as camadas do Kumo e as curvas de tempo do teste 2D.
import JSZip from 'jszip';
import fs from 'fs';
const A = '../estilo-camaleao-2d';                                   // pasta animacao-2d (camadas/ e poses.json)
const poses = JSON.parse(fs.readFileSync('poses.json', 'utf8'));
const W = 615, H = 888, FPS = 24, DUR = (poses.length) / FPS * 1000;
const T = (x, y, r = 0, sx = 1, sy = 1, px = 0, py = 0) => ({ x, y, rotation: r, scaleX: sx, scaleY: sy, pivotX: px, pivotY: py });
const quad = () => ({ vertices: [{ x: 0, y: 0, restX: 0, restY: 0 }, { x: W, y: 0, restX: W, restY: 0 }, { x: W, y: H, restX: W, restY: H }, { x: 0, y: H, restX: 0, restY: H }],
  uvs: [0, 0, 1, 0, 1, 1, 0, 1], triangles: [[0, 1, 2], [0, 2, 3]], edgeIndices: [[0, 1], [1, 2], [2, 3], [3, 0]] });
const part = (id, name, parent, order, pv = [0, 0]) => ({ id, type: 'part', name, parent, draw_order: order, opacity: 1, visible: true, clip_mask: null,
  transform: T(0, 0, 0, 1, 1, pv[0], pv[1]), meshOpts: null, mesh: quad(), blendShapes: [], blendShapeValues: {} });
const group = (id, name, parent, pv) => ({ id, type: 'group', name, parent, opacity: 1, visible: true, transform: T(0, 0, 0, 1, 1, pv[0], pv[1]) });
const nodes = [
  group('tronco', 'tronco', null, [307, 888]),
  part('corpo', 'corpo', 'tronco', 0),
  group('g_braco_E', 'braço E', 'tronco', [160, 485]), part('braco_E', 'braço E', 'g_braco_E', 1, [160, 485]),
  group('g_braco_D', 'braço D', 'tronco', [310, 485]), part('braco_D', 'braço D', 'g_braco_D', 2, [310, 485]),
  group('g_cabeca', 'cabeça', 'tronco', [237, 468]), part('cabeca', 'cabeça', 'g_cabeca', 3, [237, 468]),
  part('iris_E', 'íris E', 'g_cabeca', 4), part('iris_D', 'íris D', 'g_cabeca', 5),
];
const PARTS = ['corpo', 'braco_E', 'braco_D', 'cabeca', 'iris_E', 'iris_D'];
// curvas: uma chave por quadro, linear (o teste 2D já está em 2 quadros fora do bote)
const K = (fn) => poses.map(p => ({ time: p.f / FPS * 1000, value: fn(p), easing: 'linear' }));
const tracks = [
  { nodeId: 'tronco', property: 'y', keyframes: K(p => p.dy) },
  { nodeId: 'tronco', property: 'scaleY', keyframes: K(p => p.sy) },
  { nodeId: 'tronco', property: 'scaleX', keyframes: K(p => 1 / Math.sqrt(p.sy)) },
  { nodeId: 'g_cabeca', property: 'rotation', keyframes: K(p => p.cabeca) },
  { nodeId: 'g_braco_E', property: 'rotation', keyframes: K(p => p.braco_E) },
  { nodeId: 'g_braco_D', property: 'rotation', keyframes: K(p => p.braco_D) },
  { nodeId: 'iris_E', property: 'x', keyframes: K(p => p.olhar_x) },
  { nodeId: 'iris_D', property: 'x', keyframes: K(p => p.olhar_x) },
  { nodeId: 'iris_E', property: 'y', keyframes: K(p => p.olhar_y) },
  { nodeId: 'iris_D', property: 'y', keyframes: K(p => p.olhar_y) },
];
const project = { version: 1, canvas: { width: W, height: H, x: 0, y: 0, bgEnabled: true, bgColor: '#ede5d3' },
  textures: PARTS.map(id => ({ id, source: `textures/${id}.png` })), nodes,
  animations: [{ id: 'anim_cam', name: 'camaleao_para_balanca_estala', duration: DUR, fps: FPS, tracks, audioTracks: [] }],
  parameters: [], physics_groups: [], physicsRules: [] };
const zip = new JSZip();
zip.file('project.json', JSON.stringify(project));
const tx = zip.folder('textures');
for (const id of PARTS) tx.file(`${id}.png`, fs.readFileSync(`${A}/camadas/${id}.png`));
fs.writeFileSync('kumo_camaleao.stretch', await zip.generateAsync({ type: 'nodebuffer' }));
console.log('ok', nodes.length, 'nós', tracks.length, 'trilhas', DUR, 'ms');
