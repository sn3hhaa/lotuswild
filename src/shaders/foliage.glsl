// Vertex wind shared by trees, ferns, grass, vines, reeds and lotus stems (+ their shadow passes).
uniform float uTime; uniform vec4 uWind;   // xy dir, z strength, w gust speed
vec3 windOffset(vec3 wp, vec3 origin, float sway, float phase, float flutter) {
  float t = uTime * uWind.w, g = sin(dot(origin.xz, vec2(.045, .061)) - t * .55) * .5 + .5; g = .35 + .9 * g * g; float ph = phase * 6.283 + dot(origin.xz, vec2(.31, .47));
  float s = (sin(t * .85 + ph) * .6 + sin(t * 1.73 + ph * 1.7) * .28 + .45) * sway * g; vec3 o = vec3(uWind.x, -.18, uWind.y) * s;
  float f = flutter * g; o += f * vec3(sin(t * 5.3 + wp.x * 3.1 + wp.y * 2.), .7 * sin(t * 6.1 + wp.z * 3.7 + phase * 9.), cos(t * 4.7 + wp.y * 3.3)); return o * uWind.z;
}
