// Expanding ripple rings on still water: xy centre, z birth time, w amplitude. Returns slope + crest for pond normals.
uniform vec4 uRings[10];
vec3 rings(vec2 p) { vec3 r = vec3(0.); for (int i = 0; i < 10; i++) { vec4 k = uRings[i]; float age = uTime - k.z; if (age < 0. || age > 7. || k.w == 0.) continue; vec2 d = p - k.xy; float l = length(d) + 1e-3, front = age * .42; float env = exp(-pow((l - front * .8) * 3.2 / (1. + age * .3), 2.)) * exp(-age * .62) * k.w; float w = sin((l - front) * 38.); r += vec3(d / l * cos((l - front) * 38.) * env, w * env); } return r; }
