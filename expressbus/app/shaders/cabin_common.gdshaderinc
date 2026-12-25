#include "common.gdshaderinc"
global uniform vec3 cab_l;      // mean radiance entering through the left / right / front+rear glass
global uniform vec3 cab_r;
global uniform vec3 cab_f;
global uniform vec3 cab_lamp;   // ceiling LED level
global uniform vec4 cab_sweep;  // passing lamps (tunnel, street): xy = phase z, spacing ; z = left level, w = right level
global uniform vec3 cab_sweepc;
global uniform vec4 cab_sun;    // x sun visibility front, y rear (terrain/trees), z = tree flicker amount, w = travelled distance (m, mod 4096)
global uniform mat4 cab_sunm;   // bus space -> sun map
global uniform sampler2D cab_sunmap : filter_nearest, repeat_disable;
global uniform sampler2D cab_env : source_color, filter_linear_mipmap, repeat_enable; // rgb interior lit by unit sky, a = solid
global uniform float cab_gain;  // eye adaptation of the interior
const vec3 GLASS_T = vec3(0.80, 0.86, 0.83);
vec4 lm_dec(vec4 e) { return e * e * e * vec4(0.6, 0.6, 0.6, 2.0); } // stored as 4th root; cubing lifts the shadows the way the eye adapts locally
vec4 env_probe(vec3 p, vec3 r, float lod) { vec3 lo = vec3(-1.19, 1.32, -5.6), hi = vec3(1.19, 3.29, 5.2); vec3 ir = 1.0 / (r + vec3(0.00001)); vec3 t = max((lo - p) * ir, (hi - p) * ir); float d = max(min(t.x, min(t.y, t.z)), 0.0); vec3 h = normalize(p + r * d - vec3(0.25, 2.57, -0.2)); vec2 uv = vec2(atan(h.x, -h.z) / 6.2831853 + 0.5, acos(clamp(h.y, -1.0, 1.0)) / 3.14159265); return textureLod(cab_env, uv, lod); }
// probe colour -> radiance: strips above 0.6 are the ceiling lamps
vec3 probe_light(vec3 c) { vec3 led = max(c - 0.6, vec3(0.0)); c = min(c, vec3(0.6)); return c * ((cab_l + cab_r + cab_f) * 0.13 + cab_lamp * 0.35 + cab_sweepc * (cab_sweep.z + cab_sweep.w) * 0.10) + led * cab_lamp * 3.0; }
float sun_depth(vec2 uv) { vec2 e = texture(cab_sunmap, uv).rg; return e.x + e.y / 255.0; } // depth packed 8+8
float sun_shadow(vec3 p, vec3 ng) {
	vec4 q = cab_sunm * vec4(p + ng * 0.012, 1.0); vec2 uv = q.xy; if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) return 0.0; float z = q.z - 0.0016; vec2 st = uv * 1024.0 - 0.5; vec2 f = fract(st); vec2 b = (floor(st) + 0.5) / 1024.0; const float o = 1.0 / 1024.0;
	float s00 = step(z, sun_depth(b)), s10 = step(z, sun_depth(b + vec2(o, 0.0))), s01 = step(z, sun_depth(b + vec2(0.0, o))), s11 = step(z, sun_depth(b + vec2(o, o))); return mix(mix(s00, s10, f.x), mix(s01, s11, f.x), f.y);
}
float sun_vis(vec3 p) { float v = mix(cab_sun.x, cab_sun.y, clamp((p.z + 5.0) * 0.1, 0.0, 1.0)); if (cab_sun.z > 0.01) { float t = texture(noise_tex, vec2((cab_sun.w - p.z) * 0.006 + p.y * 0.002, 0.37)).g; v *= mix(1.0, smoothstep(0.42, 0.62, t), cab_sun.z); } return v; }
float sweep(float z) { if (cab_sweep.y < 1.0) return 0.0; float p = mod(z - cab_sweep.x + cab_sweep.y * 0.5, cab_sweep.y) - cab_sweep.y * 0.5; return exp(-p * p * 0.11) * 1.4 + 0.18; }
vec3 cabin_light(vec3 p, vec3 n, vec3 ng, vec4 b) {
	vec3 dn = (n - ng) * 1.1; vec4 m = clamp(vec4(1.0 - dn.x + 0.3 * dn.y, 1.0 + dn.x + 0.3 * dn.y, 1.0 - dn.z, 1.0 + dn.y), 0.25, 2.0); b *= m; float w = sweep(p.z); return b.r * (cab_l + cab_sweepc * cab_sweep.z * w) + b.g * (cab_r + cab_sweepc * cab_sweep.w * w) + b.b * cab_f + b.a * cab_lamp;
}
// local adaptation: the eye sees detail in the shade next to a bright window
vec3 adapt_in(vec3 c) { float l = max(dot(c, vec3(0.3, 0.6, 0.1)), 0.0006); return c * pow(min(l / 0.42, 1.0), -0.36); }
vec3 cabin_shade(vec3 p, vec3 n, vec3 ng, vec3 v, vec3 a, float rough, float metal, vec4 b, float emis) {
	vec3 e = cabin_light(p, n, ng, b); e = mix(e, dot(e, vec3(0.3, 0.6, 0.1)) * vec3(1.05, 1.0, 0.92), 0.45); float nds = dot(n, sun_dir); vec3 s = vec3(0.0); float ngs = smoothstep(0.0, 0.12, dot(ng, sun_dir)); if (nds > 0.0 && ngs > 0.0 && cab_sun.x + cab_sun.y > 0.01) { float sh = sun_shadow(p, ng) * sun_vis(p) * ngs; s = sun_col * GLASS_T * nds * sh; }
	float amb = max(b.r + b.g + b.b, 0.0); vec3 r = reflect(-v, normalize(mix(n, ng, rough * 0.8))); float nv = clamp(dot(normalize(mix(n, ng, 0.65)), v), 0.0, 1.0); float f0 = mix(0.035, 0.75, metal); float sm = (1.0 - rough) * (1.0 - rough); float fr = f0 + (max(sm, f0) - f0) * pow(1.0 - nv, 5.0); vec4 pr = env_probe(p, r, 1.0 + rough * 5.0); vec3 inside = probe_light(pr.rgb); vec3 outs = sky_cheap(r) * GLASS_T; vec3 rf = mix(outs, inside, pr.a); float occ = clamp(amb * 14.0 + b.a * 3.0, 0.12, 1.0);
	vec3 c = a * (e * cab_gain + s * (0.6 + 0.13 * cab_gain)) * (1.0 - metal * 0.85); vec3 sc = metal > 0.5 ? a * 1.5 : vec3(1.0); c += rf * fr * occ * sc * cab_gain * (1.0 - rough * 0.55); if (nds > 0.0) c += s * smoothstep(0.0, 0.35, nds) * sc * pow(max(dot(r, sun_dir), 0.0), mix(180.0, 10.0, rough)) * mix(0.9, 0.05, rough);
	c = mix(c, a * (0.25 * (e * cab_gain) + cab_lamp * 5.0), emis); return tonemap(adapt_in(c));
}
