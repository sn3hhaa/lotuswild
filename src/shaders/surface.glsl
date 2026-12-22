// Layered natural materials from texture arrays: 0 floor 1 soil 2 moss 3 rock 4 riverbed 5 oak bark 6 beech bark
uniform sampler2DArray uSurfA, uSurfN;
vec4 lay(sampler2DArray t, vec2 uv, float l) { return texture(t, vec3(uv, l)); }
void layer(vec2 uv, float l, out vec3 a, out vec3 n) { a = lay(uSurfA, uv, l).rgb; vec3 q = lay(uSurfN, uv, l).rgb; n = vec3(q.xy * 2. - 1., q.z); }
void triplanar(vec3 p, vec3 gn, float sc, float l, out vec3 a, out vec3 n, out float h) {
  vec3 w = pow(abs(gn), vec3(5.)); w /= w.x + w.y + w.z; vec3 ax, ay, az, nx, ny, nz; layer(p.zy * sc, l, ax, nx); layer(p.xz * sc, l, ay, ny); layer(p.xy * sc, l, az, nz);
  a = ax * w.x + ay * w.y + az * w.z; h = nx.z * w.x + ny.z * w.y + nz.z * w.z; vec3 t = vec3(0., nx.y, nx.x) * w.x + vec3(ny.x, 0., ny.y) * w.y + vec3(nz.xy, 0.) * w.z; n = t;
}
vec3 mossCol(vec2 uv, out vec3 mn, out float mh) { vec3 a, b, nb; layer(uv, 2., a, mn); mh = mn.z; float v = texture(uNoise, uv * .07).r; a = mix(vec3(dot(a, vec3(.3, .6, .1))), a, .72); return a * mix(vec3(.60, .70, .60), vec3(.98, .88, .60), v); }
