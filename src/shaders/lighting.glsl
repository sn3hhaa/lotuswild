// Shared by every surface: sun + hemispheric sky, hardware PCF shadows, canopy occlusion, wetness and caustics.
#define PI 3.14159265
uniform float uTime; uniform vec3 uSunDir, uSunCol, uSkyCol, uGroundCol, uCam; uniform highp sampler2DShadow uShadow; uniform mat4 uShadowMat; uniform float uShadowTexel, uClipY, uWorld;
uniform sampler2D uCanopy, uNoise, uLevel;
float sat(float x) { return clamp(x, 0., 1.); }
uniform float uFrame;
float ign(vec2 p) { p += 5.588238 * uFrame; return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }
vec2 worldUV(vec2 xz) { return xz / uWorld + .5; }
float canopy(vec2 xz) { return texture(uCanopy, worldUV(xz)).r; }
float shadowAt(vec3 wp, float bias) {
  vec4 s = uShadowMat * vec4(wp, 1.); vec3 q = s.xyz * .5 + .5; q.z -= bias; vec2 e = abs(q.xy - .5) * 2.; float edge = max(e.x, e.y); float far = 1. - .82 * smoothstep(.25, .75, canopy(wp.xz + uSunDir.xz / uSunDir.y * 7.));
  if (edge > 1. || q.z > 1.) return far;
  float a = ign(gl_FragCoord.xy) * 6.2831, r = 0.; vec2 cs = vec2(cos(a), sin(a)); mat2 R = mat2(cs.x, cs.y, -cs.y, cs.x);
  const vec2 K[6] = vec2[6](vec2(.35, .1), vec2(-.5, .42), vec2(.12, -.72), vec2(.8, .5), vec2(-.86, -.32), vec2(-.05, .95));
  for (int i = 0; i < 6; i++) r += texture(uShadow, vec3(q.xy + R * K[i] * uShadowTexel * 2.1, q.z));
  return mix(r / 6., far, smoothstep(.86, 1., edge));
}
float ggx(vec3 n, vec3 v, vec3 l, float rough) { vec3 h = normalize(v + l); float a = rough * rough, a2 = a * a, nh = sat(dot(n, h)), nl = sat(dot(n, l)), nv = sat(dot(n, v)) + 1e-3, d = nh * nh * (a2 - 1.) + 1.; float k = a * .5; float vis = .25 / ((nl * (1. - k) + k) * (nv * (1. - k) + k)); float f = .04 + .96 * pow(1. - sat(dot(v, h)), 5.); return a2 / (PI * d * d) * vis * f * nl; }
vec3 skyRad(vec3 d) { float up = d.y; vec3 c = mix(uSkyCol * 1.15, uSkyCol * vec3(.62, .82, 1.05), sat(up * 1.3)); c = mix(uGroundCol * .9, c, smoothstep(-.12, .16, up)); float s = sat(dot(d, uSunDir)); return c + uSunCol * (.05 * pow(s, 6.) + .20 * pow(s, 60.)); }
vec3 ambient(vec3 n, vec3 wp, float ao) { float open = 1. - .62 * canopy(wp.xz) * sat(1.25 - wp.y / 60.); vec3 a = mix(uGroundCol, uSkyCol, n.y * .5 + .5); return a * open * ao; }
float caustic(vec2 p, float t) {   // interference of three warped cell fields
  float c = 0.; for (int i = 0; i < 3; i++) { float f = float(i); vec2 q = p * (.55 + .22 * f) + vec2(t * .021 * (f + 1.), -t * .017) + 7. * f; vec2 w = texture(uNoise, q * .11 + t * .008).rg - .5; c += texture(uNoise, q * .28 + w * .22).b; } c = c / 3.; return pow(sat(1. - abs(c - .60) * 7.), 3.) * 1.7; }
struct Surf { vec3 alb; vec3 n; float rough; float ao; float wet; };
vec3 shade(Surf s, vec3 wp, vec3 gn) {
  vec3 v = normalize(uCam - wp); float level = texture(uLevel, worldUV(wp.xz)).r, dep = level - wp.y; float wet = max(s.wet, 1. - smoothstep(-.02, .20, wp.y - level)); if (level < -50.) wet = s.wet;
  s.alb *= mix(1., .48, wet); s.rough = mix(s.rough, .16, wet * .85); s.n = normalize(mix(s.n, gn, wet * .25));
  float sh = shadowAt(wp + gn * .035, .0004); vec3 sun = uSunCol * sh; float nl = sat(dot(s.n, uSunDir));
  if (dep > 0. && level > -50.) { float c = caustic(wp.xz + uSunDir.xz * dep, uTime * 3.); sun *= (.35 + 1.7 * c * exp(-dep * .55)); }
  vec3 c = s.alb * (sun * nl / PI * 3.1416 + ambient(s.n, wp, s.ao));
  float fr = .04 + .96 * pow(1. - sat(dot(s.n, v)), 5.); vec3 r = reflect(-v, s.n);
  c += sun * ggx(s.n, v, uSunDir, max(s.rough, .12)) * (.6 + 1.2 * wet); c += skyRad(r) * fr * (1. - s.rough) * (1. - .7 * canopy(wp.xz)) * s.ao * (.35 + .9 * wet); return c;
}
