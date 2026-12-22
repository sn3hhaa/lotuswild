import * as THREE from 'three';
import lighting from '../shaders/lighting.glsl?raw'; import surface from '../shaders/surface.glsl?raw'; import foliage from '../shaders/foliage.glsl?raw';
import type { AssetManager } from './AssetManager';
export type Uni = Record<string, THREE.IUniform>;
/** One shared uniform block: every material holds references to these same objects, so a single write updates the world. */
export function makeUniforms(A: AssetManager): Uni {
  const u = <T>(value: T) => ({ value });
  return { uTime: u(0), uSunDir: u(new THREE.Vector3(.7, .6, -.3).normalize()), uSunCol: u(new THREE.Color(5.0, 4.45, 3.55)), uSkyCol: u(new THREE.Color(.40, .54, .57)), uGroundCol: u(new THREE.Color(.10, .125, .065)), uCam: u(new THREE.Vector3()), uShadow: u(null), uShadowMat: u(new THREE.Matrix4()), uShadowTexel: u(1 / 4096), uClipY: u(-1e4), uWorld: u(A.layout.size),
    uCanopy: u(A.canopy), uNoise: u(A.tex.noise), uLevel: u(null), uWind: u(new THREE.Vector4(.83, .55, 1, 1)), uSurfA: u(A.surfA), uSurfN: u(A.surfN), uRings: u(Array.from({ length: 10 }, () => new THREE.Vector4(0, 0, -99, 0))), uLodScale: u(1), uFrame: u(0) };
}
export interface Mat { main: THREE.ShaderMaterial; depth: THREE.ShaderMaterial }
const LODV = /* glsl */`uniform vec4 uLod; uniform float uLodScale; varying float vLod;
// 1 = solid, (0,1) = fading in, (-1,0) = fading out (complementary dither), 0 = culled
float lodFade(vec3 o, vec3 cam) { float d = length(o - cam) / uLodScale; if (uLod.z > 0. && d > uLod.z) { float f = 1. - smoothstep(uLod.z, uLod.w, d); return f <= 0. ? 0. : -f; } return uLod.x < 0. ? 1. : smoothstep(uLod.x, uLod.y, d); }`;
const LODF = /* glsl */`varying float vLod; float dith(vec2 p) { return fract(52.9829189 * fract(dot(floor(p), vec2(.06711056, .00583715)))); }
void lodClip() { if (vLod >= .999) return; float d = dith(gl_FragCoord.xy); if (vLod > 0. ? d > vLod : 1. - d > -vLod) discard; }`;
/** Instanced plants, trees and wood. kind: leaf = alpha card with transmission, solid = vertex coloured plant geometry, bark = wood with moss. */
export function plantMat(U: Uni, o: { kind: 'leaf' | 'solid' | 'bark'; map?: THREE.Texture; nmap?: THREE.Texture; bark?: number; sway?: number; flutter?: number; lod?: [number, number, number, number]; tint?: [number, number, number]; vary?: number; trans?: number; gloss?: number; petal?: boolean; float?: boolean; rigid?: "HEAD" | "STEM"; wet?: number }): Mat {
  const own: Uni = { uMap: { value: o.map ?? null }, uNMap: { value: o.nmap ?? null }, uLod: { value: new THREE.Vector4(...(o.lod ?? [-1, 0, 0, 0])) }, uSway: { value: new THREE.Vector2(o.sway ?? .1, o.flutter ?? 0) }, uTint: { value: new THREE.Color(...(o.tint ?? [1, 1, 1])) }, uVary: { value: o.vary ?? .25 }, uTrans: { value: o.trans ?? 1 }, uGloss: { value: o.gloss ?? .55 }, uBark: { value: o.bark ?? 5 }, uWet: { value: o.wet ?? 0 } };
  const defs: Record<string, string> = { [o.kind.toUpperCase()]: '1' }; if (o.petal) defs.PETAL = '1'; if (o.float) defs.FLOATY = '1'; if (o.rigid) defs[o.rigid] = '1'; const uniforms = { ...U, ...own };
  const vs = (depth: boolean) => /* glsl */`${depth ? foliage : foliage} ${LODV} uniform vec3 uCam; uniform vec2 uSway; attribute vec4 color; varying vec2 vU; varying vec4 vC; varying vec3 vWp, vN; varying vec4 vI; varying vec3 vOp; uniform sampler2D uNoise;
  void main() { mat4 M = modelMatrix;
  #ifdef USE_INSTANCING
    M = modelMatrix * instanceMatrix;
  #endif
    vec4 o = M * vec4(0., 0., 0., 1.); vec4 w = M * vec4(position, 1.); float sc = length(M[0].xyz); vU = uv; vC = color; vOp = position; vN = normalize(mat3(M) * normal); float id = fract(sin(dot(o.xz, vec2(12.989, 78.233))) * 43758.5453); vI = vec4(id, fract(id * 17.3), fract(id * 91.7), sc);
  #ifdef FLOATY
    vec2 p = o.xz; float t = uTime; w.y += .010 * sin(t * .9 + p.x * .8 + p.y * .6) + .006 * sin(t * 1.7 + p.x * 2.1); vec2 dl = w.xz - o.xz; w.y += dot(dl, vec2(sin(t * .7 + p.x), cos(t * .6 + p.y))) * .016; w.xz += .02 * vec2(sin(t * .23 + p.y), cos(t * .19 + p.x));
  #elif defined(HEAD)
    w.xyz += windOffset(o.xyz, o.xyz, uSway.x, id, 0.);
  #elif defined(STEM)
    w.xyz += windOffset(o.xyz, o.xyz, uSway.x * pow(clamp(1. + position.y, 0., 1.), 2.), id, 0.);
  #else
    #ifdef SOLID
    float sw = color.a * color.a;
    #else
    float sw = color.r;
    #endif
    w.xyz += windOffset(w.xyz, o.xyz, sw * uSway.x * sc, fract(color.g + id), uSway.y * sw);
  #endif
    vLod = lodFade(o.xyz, uCam); if (vLod == 0.) { gl_Position = vec4(2., 2., 2., 1.); return; } vWp = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`;
  const alpha = /* glsl */`uniform sampler2D uMap; varying vec2 vU; float cardA(out vec4 t) { t = texture(uMap, vU); vec2 ts = vec2(textureSize(uMap, 0)); vec2 dx = dFdx(vU) * ts, dy = dFdy(vU) * ts; float ml = max(0., .5 * log2(max(dot(dx, dx), dot(dy, dy)))); float a = t.a * (1. + ml * .28); return a; }`;
  const fs = /* glsl */`${lighting} ${surface} ${LODF} ${alpha} varying vec4 vC; varying vec3 vWp, vN; varying vec4 vI; varying vec3 vOp; uniform sampler2D uNMap; uniform vec3 uTint; uniform float uVary, uTrans, uGloss, uBark, uWet;
  void main() { if (vWp.y < uClipY) discard; lodClip(); vec3 v = normalize(uCam - vWp); vec3 n = normalize(vN);
  #ifdef LEAF
    vec4 t; float a = cardA(t); a = (a - .45) / max(fwidth(a), 1e-3) + .5; if (a < .04) discard; vec3 px = dFdx(vWp), py = dFdy(vWp); vec3 fn = normalize(cross(px, py)); if (dot(fn, v) < 0.) fn = -fn; vec2 dx = dFdx(vU), dy = dFdy(vU); vec3 T = normalize(px * dy.y - py * dx.y + 1e-6), B = normalize(-px * dy.x + py * dx.x + 1e-6); vec3 nt = texture(uNMap, vU).xyz * 2. - 1.;
    vec3 sn = normalize(n * .9 + fn * .35 + (T * nt.x - B * nt.y) * .55); vec3 alb = t.rgb * uTint * vec3(.80, .84, 1.0); alb = mix(vec3(dot(alb, vec3(.3, .6, .1))), alb, .86); float hv = vC.a - .5, iv = vI.x - .5; alb *= 1. + uVary * hv; alb *= mix(vec3(1.), vec3(1.15, 1.0, .72), sat(iv * 1.3 + hv * .5)); alb *= mix(vec3(1.), vec3(.78, .95, 1.05), sat(-iv * 1.4)); float ao = vC.b; float sh = shadowAt(vWp + n * .06, .0005); float dep = 1.; vec3 sun = uSunCol * sh;
    float nl = sat(dot(sn, uSunDir) * .75 + .25); float back = sat(dot(-fn, uSunDir) * sign(dot(fn, v)) * .5 + .5); float vl = pow(sat(dot(-v, uSunDir)), 3.); vec3 tr = pow(alb, vec3(.92)) * vec3(.95, 1.10, .50) * uTrans * (.22 + .95 * vl) * mix(.5, 1., back);
    vec3 c = alb * (sun * nl * mix(.55, 1., ao) + ambient(sn, vWp, ao * .95) * 1.15) + tr * sun * .55 * ao; float fr = .03 + .5 * pow(1. - sat(dot(sn, v)), 5.); c += (sun * ggx(sn, v, uSunDir, uGloss) * .5 + skyRad(reflect(-v, sn)) * fr * .16 * ao * (1. - .75 * canopy(vWp.xz))); gl_FragColor = vec4(c, clamp(a, 0., 1.));
  #endif
  #ifdef SOLID
    if (!gl_FrontFacing) n = -n; vec3 alb = vC.rgb * uTint;
    #ifndef PETAL
    alb *= vec3(.78, .82, 1.0); alb = mix(vec3(dot(alb, vec3(.3, .6, .1))), alb, .86);
    #endif
    float iv = vI.x - .5;
    #ifdef PETAL
    float dep = 0.; float yl = sat((min(alb.r, alb.g) - alb.b) * 6.); vec3 pk = vec3(alb.r * .90 + .06, alb.g * 1.22 + .05, alb.b * 1.16 + .07); alb = mix(pk, alb, yl); alb = mix(alb, mix(alb, vec3(.92, .82, .82), .55), sat(iv * 1.8)); alb = mix(alb, alb * vec3(.98, .72, .92), sat(-iv * 1.4)); float sh = shadowAt(vWp + n * .01, .0003); vec3 sun = uSunCol * sh; float nl = sat(dot(n, uSunDir) * .7 + .3), tl = sat(dot(-n, uSunDir) * .7 + .3); vec3 c = alb * (sun * nl + ambient(n, vWp, .55 + .45 * vC.a) * 1.6) * vec3(1.10, 1., .94) + pow(alb, vec3(1.2)) * vec3(1.0, .86, .98) * sun * tl * .62 * vC.a; c += sun * ggx(n, v, uSunDir, .42) * .5;
    #else
    alb *= mix(vec3(1.), vec3(1.18, 1.02, .74), sat(iv * 1.5)) * (1. + .25 * (vI.y - .5)); float mot = texture(uNoise, vWp.xz * 1.7 + vWp.y).g; alb *= .82 + .36 * mot; float sh = shadowAt(vWp + n * .02, .0003); vec3 sun = uSunCol * sh; float nl = sat(dot(n, uSunDir) * .85 + .15), tl = sat(dot(-n, uSunDir)), vl = pow(sat(dot(-v, uSunDir)), 4.); float rough = uGloss; float lev = texture(uLevel, worldUV(vWp.xz)).r; float un = lev > -50. ? sat((lev - vWp.y) * 2.) : 0.;
    vec3 c = alb * (sun * nl + ambient(n, vWp, .55 + .45 * vC.a)) + alb * vec3(1.0, 1.12, .55) * sun * (tl * .8 + vl * .7) * uTrans * .6; float fr = .035 + .75 * pow(1. - sat(dot(n, v)), 5.); c += sun * ggx(n, v, uSunDir, rough) * .75 + skyRad(reflect(-v, n)) * fr * (1. - rough) * .8 * (1. - .7 * canopy(vWp.xz)); c *= 1. - .4 * un;
    #endif
    gl_FragColor = vec4(c, 1.);
  #endif
  #ifdef BARK
    vec3 alb, nt; vec3 dpx = dFdx(vWp), dpy = dFdy(vWp); vec2 dx = dFdx(vU), dy = dFdy(vU); layer(vU, uBark, alb, nt); vec3 a2, n2; layer(vU * vec2(3.1, 2.3) + .37, uBark, a2, n2); alb *= .62 + 1.1 * n2.z * .7; vec3 T = normalize(dpx * dy.y - dpy * dx.y + 1e-6), B = normalize(-dpx * dy.x + dpy * dx.x + 1e-6); vec3 gn = n; vec2 nn = nt.xy + n2.xy * .5; n = normalize(n + (T * nn.x + B * nn.y) * .95); float ht = nt.z;
    alb *= mix(vec3(.82, .85, .85), vec3(1.22, 1.1, .95), vI.x); vec3 mn; float mh; vec3 mc = mossCol(vU * vec2(1.3, .9), mn, mh); float mz = texture(uNoise, vWp.xz * .13 + vWp.y * .09).r, m2 = texture(uNoise, vU * .7).g; float north = dot(gn, normalize(vec3(-uSunDir.x, .35, -uSunDir.z))) * .5 + .5;
    float moss = smoothstep(.44, .74, vC.a * .60 + gn.y * .42 + north * .22 + (mz - .5) * .85 + (m2 - .5) * .35 + (ht - .5) * .18 - .22); alb = mix(alb, mc, moss); n = normalize(mix(n, normalize(gn + vec3(mn.x, 0., mn.y) * .8), moss)); Surf s = Surf(alb, n, mix(.82, .95, moss), vC.b * mix(.45, 1., ht), uWet);
    vec3 c = shade(s, vWp, gn); float rim = pow(1. - sat(dot(n, v)), 3.); c += mc * rim * moss * (uSunCol * .10 + uSkyCol * .5) * .8; gl_FragColor = vec4(c, 1.);
  #endif
  }`;
  const fd = /* glsl */`${LODF} ${alpha} varying vec3 vWp; void main() { lodClip();
  #ifdef LEAF
    vec4 t; if (cardA(t) < .42) discard;
  #endif
    gl_FragColor = vec4(1.); }`;
  const side = o.kind === 'bark' ? THREE.FrontSide : THREE.DoubleSide; const main = new THREE.ShaderMaterial({ uniforms, defines: defs, vertexShader: vs(false), fragmentShader: fs, side }); if (o.kind === 'leaf') main.alphaToCoverage = true;
  return { main, depth: new THREE.ShaderMaterial({ uniforms, defines: { ...defs }, vertexShader: vs(true), fragmentShader: fd, side: THREE.DoubleSide }) };
}
/** Rock, cliff and boulder surface: triplanar stone with moss on ledges and wet bases. */
export function rockMat(U: Uni, o: { lod?: [number, number, number, number]; spray?: THREE.Vector4 } = {}): Mat {
  const uniforms = { ...U, uLod: { value: new THREE.Vector4(...(o.lod ?? [-1, 0, 0, 0])) }, uSpray: { value: o.spray ?? new THREE.Vector4(14, 9, -53, 12) } };
  const vertexShader = /* glsl */`${LODV} uniform vec3 uCam; attribute vec4 color; varying vec4 vC; varying vec3 vWp, vN; varying float vId; void main() { mat4 M = modelMatrix;
  #ifdef USE_INSTANCING
    M = modelMatrix * instanceMatrix;
  #endif
    vec4 w = M * vec4(position, 1.); vec3 o = M[3].xyz; vC = color; vWp = w.xyz; vN = normalize(mat3(M) * normal); vId = fract(sin(dot(o.xz, vec2(12.989, 78.233))) * 43758.5453); vLod = lodFade(o, uCam); gl_Position = vLod == 0. ? vec4(2., 2., 2., 1.) : projectionMatrix * viewMatrix * w; }`;
  const fragmentShader = /* glsl */`${lighting} ${surface} ${LODF} varying vec4 vC; varying vec3 vWp, vN; varying float vId; uniform vec4 uSpray;
  void main() { if (vWp.y < uClipY) discard; lodClip(); vec3 gn = normalize(vN), a, t, a2, t2; float h, h2; vec3 p = vWp + vId * 17.; triplanar(p, gn, .30, 3., a, t, h); triplanar(p, gn, 1.35, 3., a2, t2, h2); vec3 n = normalize(gn + t * .85 + t2 * .55); vec3 a3, t3; layer((abs(gn.y) > .6 ? p.xz : abs(gn.x) > abs(gn.z) ? p.zy : p.xy) * 4.3, 3., a3, t3); n = normalize(n + (abs(gn.y) > .6 ? vec3(t3.x, 0., t3.y) : abs(gn.x) > abs(gn.z) ? vec3(0., t3.y, t3.x) : vec3(t3.xy, 0.)) * .45); vec3 alb = a * (.30 + .95 * h2 + .60 * t3.z * t3.z) * mix(vec3(.88, .92, .92), vec3(1.12, 1.04, .92), vId); alb *= mix(.35, 1., vC.r); alb = mix(alb, alb * 1.45 + .02, vC.b * .5); alb = mix(vec3(dot(alb, vec3(.3, .6, .1))), alb, .6) * vec3(.50, .54, .50);
    float strat = texture(uNoise, vec2(vWp.y * .55 + texture(uNoise, vWp.xz * .04).r * .4, vId)).g; alb *= .75 + .5 * strat; float nz = texture(uNoise, vWp.xz * .17 + vWp.y * .11).r, nf = texture(uNoise, vWp.xz * 1.1 + vWp.y * .7).g; float lev = texture(uLevel, worldUV(vWp.xz)).r; float over = lev > -50. ? vWp.y - lev : 9.;
    vec3 mn; float mh; vec3 mc = mossCol((abs(gn.y) > .55 ? p.xz : abs(gn.x) > abs(gn.z) ? p.zy : p.xy) * .62, mn, mh); float moss = smoothstep(.40, .78, gn.y * .62 + (nz - .5) * 1.25 + (nf - .5) * .5 + (h - .5) * .3 + (1. - vC.r) * .3 + .17) * smoothstep(.02, .30, over + (nf - .5) * .25); float alg = smoothstep(.35, .0, abs(over - .06)) * .55; alb = mix(alb, vec3(.045, .055, .022), alg * (1. - moss)); alb = mix(alb, mc, moss); n = normalize(mix(n, normalize(gn + vec3(mn.x, 0., mn.y) * .9), moss));
    vec3 q = (vWp - uSpray.xyz) * vec3(1., .75, 1.); float wet = smoothstep(uSpray.w, uSpray.w * .45, length(q) + (nz - .5) * 6.) * (1. - .55 * moss); Surf s = Surf(alb, n, mix(.70 - .2 * h2, .95, moss), vC.r * mix(.6, 1., h), wet); vec3 c = shade(s, vWp, gn); float rim = pow(1. - sat(dot(n, normalize(uCam - vWp))), 3.); c += mc * rim * moss * (uSunCol * .10 + uSkyCol * .5) * .8; gl_FragColor = vec4(c, 1.); }`;
  return { main: new THREE.ShaderMaterial({ uniforms, vertexShader, fragmentShader }), depth: new THREE.ShaderMaterial({ uniforms, vertexShader, fragmentShader: `${LODF} void main() { lodClip(); gl_FragColor = vec4(1.); }`, side: THREE.DoubleSide }) };
}
/** Ground: blends leaf litter, soil, moss, wet mud, stream bed and exposed rock by slope, moisture and noise. */
export function terrainMat(U: Uni, mask: THREE.Texture): Mat {
  const uniforms = { ...U, uMask: { value: mask } };
  const vertexShader = /* glsl */`varying vec3 vWp, vN; void main() { vWp = position; vN = normal; gl_Position = projectionMatrix * viewMatrix * vec4(position, 1.); }`;
  const fragmentShader = /* glsl */`${lighting} ${surface} uniform sampler2D uMask; varying vec3 vWp, vN;
  void main() { if (vWp.y < uClipY) discard; vec3 gn = normalize(vN); vec2 p = vWp.xz; vec4 m = texture(uMask, worldUV(p)); float lev = texture(uLevel, worldUV(p)).r, over = lev > -50. ? vWp.y - lev : 9.; float n1 = texture(uNoise, p * .021).r, n2 = texture(uNoise, p * .13).g, n3 = texture(uNoise, p * .57).r; vec3 a, t, aa, nt; vec2 rot = mat2(.8, .6, -.6, .8) * p;
    layer(p * .36, 0., a, t); layer(rot * .83 + .3, 0., aa, nt); float k = smoothstep(.35, .65, n2); a = mix(a, aa, k); t = mix(t, nt, k); a *= mix(vec3(.62, .68, .60), vec3(1.05, .98, .88), n1);
    vec3 sa, sn; layer(p * .42, 1., sa, sn); float so = sat(m.g * 1.25 + smoothstep(1.1, .12, over) * .9 + smoothstep(.60, .74, n2 * .6 + n1 * .5) * .6 + (sn.z - t.z) * .6); so = smoothstep(.35, .65, so); a = mix(a, sa * mix(1., .62, smoothstep(.9, .05, over)), so); t = mix(t, sn, so); a = mix(vec3(dot(a, vec3(.3, .6, .1))), a, .72) * vec3(.62, .62, .52);
    vec3 mn; float mh; vec3 mc = mossCol(p * .62, mn, mh); float ms = smoothstep(.46, .66, n1 * .62 + n3 * .30 + mh * .22 + m.r * .16 - m.g * .55 - .04) * smoothstep(.02, .28, over); a = mix(a, mc * .92, ms); t = mix(t, mn, ms);
    float steep = smoothstep(.80, .60, gn.y + (n3 - .5) * .22); if (steep > .01) { vec3 ra, rn; float rh; triplanar(vWp, gn, .33, 3., ra, rn, rh); ra *= .55 + .7 * rh; float mz = smoothstep(.45, .7, n1 * .5 + n3 * .6); ra = mix(ra, mc, mz * .75); a = mix(a, ra, steep); t = mix(t, vec3(rn.x, rn.z, rh), steep); }
    float bed = smoothstep(.10, -.08, over + (n3 - .5) * .16); vec3 ba, bn; layer(p * .48, 4., ba, bn); float mud = smoothstep(-.7, -1.6, over); a = mix(a, mix(ba * vec3(.85, .85, .70), sa * vec3(.55, .60, .42), mud), bed); t = mix(t, bn, bed); vec3 n = normalize(gn + vec3(t.x, 0., t.y) * 1.05);
    Surf s = Surf(a, n, .9, mix(.45, 1., t.z) , smoothstep(.45, .0, over) * .7); gl_FragColor = vec4(shade(s, vWp, gn), 1.); }`;
  return { main: new THREE.ShaderMaterial({ uniforms, vertexShader, fragmentShader }), depth: new THREE.ShaderMaterial({ uniforms, vertexShader, fragmentShader: 'void main(){gl_FragColor=vec4(1.);}', side: THREE.DoubleSide }) };
}
