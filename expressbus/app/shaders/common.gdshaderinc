global uniform vec3 sun_dir;   // bus space, towards sun
global uniform vec3 sun_col;
global uniform vec3 sky_amb;
global uniform vec3 gnd_amb;
global uniform vec3 fog_sun;
global uniform vec3 fog_anti;
global uniform float fog_dens;
global uniform float exposure;
global uniform float night;
global uniform float wet;
global uniform float season;   // 0 spring 1 summer 2 autumn 3 winter
global uniform float wtime;
global uniform vec4 lot_o;      // lit stop area: centre (bus space), w = lamp level
global uniform vec4 lot_x;      // its right axis (bus space), w = 1 rest area, 0 terminal
global uniform sampler2D noise_tex : repeat_enable, filter_linear_mipmap;
global uniform mat4 to_geo;    // bus space -> geographic (x east, y up, z south)

float h21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vnoise(vec2 p) { return texture(noise_tex, p * 0.015625).r; } // 64-cell tileable value noise, mip-mapped
float fbm(vec2 p) { return texture(noise_tex, p * 0.015625).g; }
vec3 tonemap(vec3 c) { c = max(c * exposure, vec3(0.0)); float l = dot(c, vec3(0.2126, 0.7152, 0.0722)); c = mix(c, vec3(l), smoothstep(0.8, 6.0, l) * 0.6); return clamp((c * (2.51 * c + 0.03)) / (c * (2.43 * c + 0.59) + 0.14), 0.0, 1.0); }
vec3 ambient(vec3 n) { return mix(gnd_amb, sky_amb, n.y * 0.5 + 0.5); }
vec3 horizon(vec3 d) { float s = clamp(dot(normalize(vec3(d.x, 0.0, d.z)), normalize(vec3(sun_dir.x, 0.001, sun_dir.z))) * 0.5 + 0.5, 0.0, 1.0); return mix(fog_anti, fog_sun, s * s * s); }
vec3 sky_cheap(vec3 d) { vec3 h = horizon(d); vec3 z = sky_amb * 0.8; return d.y > 0.0 ? mix(h, z, sqrt(clamp(d.y, 0.0, 1.0))) : mix(h * 0.6, gnd_amb, clamp(-d.y * 5.0, 0.0, 1.0)); }
vec3 fog(vec3 c, vec3 d, float dist) { float f = 1.0 - exp(-dist * fog_dens * (1.0 - 0.35 * clamp(d.y * 6.0, 0.0, 1.0))); return mix(c, horizon(d), f); }
// area lamps of terminals and rest areas (posts on a 31.5 x 36 m grid)
vec3 lotlight(vec3 p, vec3 n) {
	vec3 c = vec3(0.0);
	if (lot_o.w > 0.01) { vec3 q = p - lot_o.xyz; vec2 l = vec2(dot(q, lot_x.xyz), q.z * lot_x.x - q.x * lot_x.z); vec2 e = abs(l - vec2(17.0, 0.0)) - vec2(38.0, 58.0); float ed = smoothstep(26.0, -6.0, max(e.x, e.y)); vec2 g = vec2(mod(l.x + 9.0 + 15.75, 31.5) - 15.75, mod(l.y + 18.0, 36.0) - 18.0); float pool = exp(-dot(g, g) * 0.0062); c = vec3(1.0, 0.94, 0.82) * lot_o.w * ed * (0.16 + 0.84 * pool) * (0.55 + 0.45 * max(n.y, 0.0)) * smoothstep(13.0, 9.0, q.y); }
	return c;
}
// headlight pool of the bus on the road ahead (bus space)
vec3 busbeam(vec3 p, vec3 n) { if (night < 0.02) return vec3(0.0); vec3 q = p - vec3(0.0, 0.9, -7.0); float z = -q.z; if (z < 0.0) return vec3(0.0); float w = exp(-pow(q.x / (2.4 + z * 0.36), 2.0)) * exp(-pow(max(q.y, -0.95 + 0.0 * z) / (1.1 + z * 0.02), 2.0) * step(0.0, q.y)); return vec3(1.0, 0.95, 0.86) * night * w * 2.2 * smoothstep(1.0, 16.0, z) * exp(-z * 0.024); }
vec3 headlight(vec3 p, vec3 n) { return busbeam(p, n) + lotlight(p, n); }

// Depth partition: cabin uses ndc 1..0 (5 cm - 40 m), outside world uses 0..-1 (1 m - infinity) for stable depth at any range.
vec4 zout(vec4 p) { p.z = -p.w * 0.999999 + 1.0; return p; }
vec4 zin(vec4 p) { p.z = p.w * -0.00125 + 0.05006; return p; }
