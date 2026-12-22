// Two water personalities built on one refraction core. POND: planar mirror, ripples. STREAM: flow-advected normals, foam, screen-space reflections.
varying vec3 vWp; varying vec4 vFlow; varying vec2 vUv2; varying float vFade;
uniform sampler2D uScene, uDepth, uMirror, uWaterN; uniform mat4 uInvVP, uVP, uMirrorVP; uniform vec2 uRes; uniform vec3 uAbsorb, uScatter; uniform float uNear, uFar, uCalm;
float lin(float d) { float z = d * 2. - 1.; return 2. * uNear * uFar / (uFar + uNear - z * (uFar - uNear)); }
vec3 posAt(vec2 uv) { float d = texture(uDepth, uv).r; vec4 p = uInvVP * vec4(vec3(uv, d) * 2. - 1., 1.); return p.xyz / p.w; }
vec2 wn(vec2 uv) { return texture(uWaterN, uv).xy * 2. - 1.; }
void main() {
  vec2 uv = gl_FragCoord.xy / uRes; float sceneD = texture(uDepth, uv).r; if (gl_FragCoord.z > sceneD) discard;
  vec3 v = normalize(uCam - vWp); float dist = length(uCam - vWp); float t = uTime; vec2 sl; float crest = 0., foam = 0.;
#ifdef POND
  vec2 p = vWp.xz; float gust = texture(uNoise, p * .012 + t * .004).r; sl = wn(p * .085 + vec2(t * .010, t * .006)) * .50 + wn(p * .23 - vec2(t * .017, -t * .012)) * .30 + wn(p * .71 + vec2(-t * .03, t * .026)) * .16; sl *= mix(.045, .16, smoothstep(.40, .72, gust)) * uCalm; vec3 rg = rings(p); sl += rg.xy * .30; crest = rg.z;
#else
  float sp = vFlow.x, ph1 = fract(t * .45), ph2 = fract(t * .45 + .5); vec2 f = vUv2 * vec2(.62, .30); vec2 adv = vec2(0., -sp * 1.05); float w = abs(ph1 * 2. - 1.); vec2 wrp = (texture(uNoise, vWp.xz * .11).rg - .5) * .35;
  vec2 a = wn(f + wrp + adv * ph1) + .6 * wn(f * 2.7 + adv * 2. * ph1), b = wn(f + wrp + .37 + adv * ph2) + .6 * wn(f * 2.7 + .61 + adv * 2. * ph2); sl = mix(a, b, w) * (.10 + .26 * sat(sp * .55)) ; sl = sl.x * vFlow.zw.yx * vec2(1., -1.) + sl.y * vFlow.zw;
  float n1 = mix(texture(uNoise, f * 1.7 + adv * 1.6 * ph1).g, texture(uNoise, f * 1.7 + .43 + adv * 1.6 * ph2).g, w), n2 = mix(texture(uNoise, f * 4.3 + adv * 4. * ph1).b, texture(uNoise, f * 4.3 + .2 + adv * 4. * ph2).b, w); foam = min(vFlow.y, .92);
#endif
  vec3 n = normalize(vec3(-sl.x, 1., -sl.y)); vec3 bp = posAt(uv); float thick = length(bp - vWp), vdep = max(vWp.y - bp.y, 0.);
  vec2 off = n.xz * sat(thick * .9) * .16 / max(1., dist * .22); vec2 ruv = clamp(uv + off, .001, .999); vec3 rp = posAt(ruv); if (rp.y > vWp.y || texture(uDepth, ruv).r < gl_FragCoord.z) { ruv = uv; rp = bp; } thick = length(rp - vWp);
  vec3 refr = texture(uScene, ruv).rgb; float sh = shadowAt(vWp, .0004); vec3 sun = uSunCol * sh; vec3 amb = ambient(vec3(0., 1., 0.), vWp, 1.);
  vec3 T = exp(-uAbsorb * thick); vec3 col = refr * T + uScatter * (1. - exp(-thick * .55)) * (amb * .8 + sun * .35);
  float fr = .02 + .98 * pow(1. - sat(dot(n, v)), 5.); vec3 r = reflect(-v, n); r.y = abs(r.y); vec3 refl;
#ifdef POND
  vec4 m = uMirrorVP * vec4(vWp.x, 0., vWp.z, 1.); vec2 mu = m.xy / m.w * .5 + .5; mu += n.xz * vec2(1., 1.) * .30 / max(1., dist * .10); refl = texture(uMirror, clamp(mu, .002, .998)).rgb;
#else
  refl = skyRad(r) * mix(1., .28, canopy(vWp.xz)); vec3 q = vWp + r * .15; float stp = .35 + dist * .02; for (int i = 0; i < 14; i++) { q += r * stp; stp *= 1.28; vec4 c = uVP * vec4(q, 1.); vec3 s = c.xyz / c.w * .5 + .5; if (s.x < 0. || s.x > 1. || s.y < 0. || s.y > 1. || c.w < 0.) break; float dz = lin(s.z) - lin(texture(uDepth, s.xy).r); if (dz > 0. && dz < stp * 1.6 + .3) { vec2 ed = smoothstep(0., .12, s.xy) * smoothstep(0., .12, 1. - s.xy); refl = mix(refl, texture(uScene, s.xy).rgb, ed.x * ed.y); break; } }
#endif
  col = mix(col, refl, fr); col += sun * min(ggx(n, v, uSunDir, .10), 18.) * 1.4;
#ifndef POND
  float edge = 1. - smoothstep(.0, .20 + .16 * sat(sp), vdep); vec2 sx = vec2(vUv2.x + (wrp.x + n1 * .16) * .5, vUv2.y); float o1 = sp * 2.22 * ph1, o2 = sp * 2.22 * ph2; float str = mix(texture(uNoise, vec2(sx.x * .85, (sx.y - o1) * .085)).g * .6 + texture(uNoise, vec2(sx.x * 2.3, (sx.y - o1) * .16)).g * .4, texture(uNoise, vec2(sx.x * .85 + .4, (sx.y - o2) * .085)).g * .6 + texture(uNoise, vec2(sx.x * 2.3 + .7, (sx.y - o2) * .16)).g * .4, w); float fm = foam * .82 + edge * (.06 + .34 * sat(sp * .6)); float k = smoothstep(.70 - fm * .46, 1.02 - fm * .36, str * .74 + n1 * .20 + n2 * .06); k = sat(k); col = mix(col, (amb * 1.05 + sun * .62) * vec3(.86, .92, .92), k * .88);
#else
  col += crest * (amb * .10 + sun * .05);
#endif
  float shore = smoothstep(.0, .055, vdep);
#ifndef POND
  shore *= vFade;
#endif
  gl_FragColor = vec4(mix(texture(uScene, uv).rgb, col, shore), 1.);
}
