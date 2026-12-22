// Fog density field: valley mist hugging water, thicker spray by the falls, slow drifting structure.
uniform vec4 uMist;      // xyz falls, w strength
uniform vec4 uFog;       // base density, height falloff, reference height, pond mist
float fogDensity(vec3 p) {
  vec2 d = vec2(uTime * .012, uTime * .007); float n = texture(uNoise, p.xz * .0105 + d + p.y * .006).r * .65 + texture(uNoise, p.xz * .037 - d * 2.1 + p.y * .021).g * .35;
  float base = uFog.x * exp(-max(p.y - uFog.z, 0.) * uFog.y) * (.45 + 1.1 * n); vec3 q = p - uMist.xyz; float fall = uMist.w * exp(-dot(q * vec3(.075, .10, .085), q * vec3(1., 1., 1.)) * .55) * (.4 + 1.2 * n);
  float pond = uFog.w * exp(-max(p.y, 0.) * 1.5) * exp(-dot((p.xz - vec2(4., 42.)) * .034, (p.xz - vec2(4., 42.)) * .034)) * smoothstep(.35, .75, n); return base + fall + pond;
}
float phase(float c, float g) { float g2 = g * g; return (1. - g2) / (12.566 * pow(1. + g2 - 2. * g * c, 1.5)); }
