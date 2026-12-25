shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
#include "common.gdshaderinc"
// vertex colour: r material (0 paint .1 glass .2 black .3 chrome .4 tyre .5 headlamp .6 taillamp .7 plate/white .8 cargo), g ao ; instance colour = paint
uniform float lights_on = 0.0;
varying vec3 wp; varying vec3 wn; varying vec2 m; varying vec3 pc; varying vec3 op;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = mat3(MODEL_MATRIX) * NORMAL; op = VERTEX; m = UV; pc = COLOR.rgb; POSITION = zout(PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp, 1.0)); }
void fragment() {
	vec3 v = wp - CAMERA_POSITION_WORLD; float dist = length(v); vec3 d = v / dist; vec3 n = normalize(wn); float id = floor(m.x * 10.0 + 0.5); float ao = m.y; vec3 a = pc; float f0 = 0.045, gl = 1.0, sp = 220.0; vec3 em = vec3(0.0); if (id == 1.0) { a = vec3(0.012); f0 = 0.08; } else if (id == 2.0) { a = vec3(0.018); f0 = 0.03; gl = 0.35; sp = 20.0; } else if (id == 3.0) { a = vec3(0.35); f0 = 0.55; } else if (id == 4.0) { a = vec3(0.016); gl = 0.12; sp = 8.0; } else if (id == 5.0) { a = vec3(0.45); f0 = 0.12; em = vec3(1.0, 0.95, 0.86) * (0.5 + 11.0 * night); } else if (id == 6.0) { a = vec3(0.22, 0.008, 0.008); f0 = 0.08; em = vec3(1.0, 0.03, 0.02) * (0.05 + 3.2 * night); } else if (id == 7.0) { a = vec3(0.68); gl = 0.4; } else if (id == 8.0) { a = vec3(0.60, 0.61, 0.62); gl = 0.35; sp = 30.0; }
	vec3 r = reflect(d, n); float fr = f0 + (1.0 - f0) * pow(1.0 - max(dot(-d, n), 0.0), 5.0); float ndl = max(dot(n, sun_dir), 0.0); vec3 e = sky_cheap(r); float hz = smoothstep(-0.04, 0.04, r.y + 0.03 * sin(r.x * 9.0)); e = mix(gnd_amb * 0.7, e, hz); vec3 col = a * (sun_col * ndl + ambient(n) + headlight(wp, n)) * ao + (e * ao + sun_col * pow(max(dot(r, sun_dir), 0.0), sp) * 5.0) * fr * gl + em; ALBEDO = tonemap(fog(col, d, dist));
}
