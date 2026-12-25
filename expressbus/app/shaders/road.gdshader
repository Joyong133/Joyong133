shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
#include "common.gdshaderinc"
uniform sampler2D tex_asph : source_color, filter_linear_mipmap_anisotropic, repeat_enable; // rgb albedo, a roughness
uniform sampler2D tex_conc : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray tex_detail : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 wp; varying vec3 rt; varying vec4 cc;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; cc = COLOR; POSITION = zout(PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp, 1.0)); }
float line(float x, float c, float w, float aa) { return clamp((w * 0.5 + aa * 0.5 - abs(x - c)) / aa, 0.0, 1.0) * min(1.0, w / aa * 1.0 + 0.0); }
void fragment() {
	vec3 v = wp - CAMERA_POSITION_WORLD; float dist = length(v); vec3 d = v / dist; int ty = int(UV2.y + 0.5); float x = UV.x, s = UV.y, hw = UV2.x; float ax = max(fwidth(x), 0.004), as_ = max(fwidth(s), 0.01);
	float sd = floor(cc.r * 16.0 + 0.5) * 0.0625; float tun = step(0.9, cc.b); float conc = step(0.3, cc.b) * (1.0 - tun); vec3 n = vec3(0.0, 1.0, 0.0); float rough = 0.85; vec3 alb;
	if (ty == 5) { vec3 g = texture(tex_detail, vec3(vec2(x, s) * 0.28, 7.0)).rgb; vec3 g2 = texture(tex_detail, vec3(vec2(x, s) * 0.3, season > 1.6 ? 2.0 : 0.0)).rgb; float m = smoothstep(0.35, 1.5, abs(x) - (hw > 1.5 ? hw + 1.0 : 0.0) + (vnoise(vec2(x, s) * 1.7) - 0.5)); alb = mix(g * vec3(0.58, 0.56, 0.53), g2 * 0.55, m); }
	else {
		vec4 t = texture(tex_asph, vec2(x, s) * 0.29); vec4 t2 = texture(tex_asph, vec2(s, x) * 0.071 + 0.37); alb = t.rgb * (0.62 + 0.75 * t2.g / 0.25 * 0.25) * mix(0.88, 1.12, sd); rough = t.a;
		if (conc > 0.5) { alb = texture(tex_conc, vec2(x, s) * 0.25).rgb * 0.62 * (0.9 + 0.2 * h21(floor(vec2((x + hw) / 3.6, s / 6.0)))); alb *= 1.0 - 0.5 * line(mod(s, 6.0), 3.0, 0.02, as_); alb *= 1.0 - 0.10 * (0.5 + 0.5 * sin(x * 260.0)) * smoothstep(0.02, 0.004, ax); rough = 0.8; }
		float wide = smoothstep(0.0, 400.0, dist); float br = cc.a; if (br > 0.5) { float j = mod(s, 48.0); float jl = line(j, 24.0, 0.26, as_); alb = mix(alb, vec3(0.17, 0.165, 0.16), line(j, 24.0, 0.9, as_) * 0.6); alb = mix(alb, vec3(0.045), jl); }
		float mk = 0.0; vec3 mc = vec3(0.62); float lw = ty == 1 ? hw : 3.6; float nl = max(1.0, floor(2.0 * hw / 3.55 + 0.5)); if (ty == 0 || ty == 4 || ty == 1) lw = 2.0 * hw / nl;
		if (ty == 8) { // coach park: bays along the route, car bays across it (rest area)
			float zone = step(x, 24.0); float row = mod(s + 22.0, 44.0) - 22.0; if (hw < 0.5 || hw > 1.5) row = s; float lx = mod(x - 1.9 + 1.9, 3.8) - 1.9; mk = zone * max(line(lx, 0.0, 0.14, ax) * step(abs(row), 7.6), line(row, 7.6, 0.14, as_)); float cs = mod(x - 24.0, 17.0); float cy = mod(s + 1.25, 2.5) - 1.25; mk = max(mk, (1.0 - zone) * max(line(cy, 0.0, 0.12, as_) * step(cs, 10.0), line(cs, 5.0, 0.12, ax))); alb *= 0.86 + 0.22 * vnoise(vec2(x, s) * 0.9); float ol = smoothstep(0.55, 0.9, vnoise(vec2(x * 1.3 + 9.0, s * 0.6))) * zone * step(abs(row), 6.5); alb *= 1.0 - 0.4 * ol; mk *= 0.75 + 0.35 * vnoise(vec2(x * 5.0, s * 4.0)); }
		else if (ty != 3) {
			float u = (x + hw) / lw; float k = floor(u + 0.5); float lx = (u - k) * lw; float wt = exp(-pow((abs(fract(u) - 0.5) * lw - 0.88) / 0.34, 2.0)); alb *= 1.0 - 0.14 * wt * (1.0 - conc * 0.4); alb *= 1.0 - 0.10 * exp(-pow((fract(u) - 0.5) * lw / 0.35, 2.0));
			float dash = ty == 1 ? step(mod(s, 8.0), 3.0) : 0.0; if (ty != 1) { float ph = mod(s, 20.0); dash = clamp((5.0 + as_ * 0.5 - abs(ph - 5.0)) / as_, 0.0, 1.0); }
			float inner = step(0.5, k) * step(k, nl - 0.5);
			if (ty == 1) { float cl = max(line(abs(x), 0.13, 0.13, ax), 0.0); mk = max(cl, line(lx, 0.0, 0.12, ax) * dash * inner * step(0.6, abs(x))); if (cl > 0.01) mc = vec3(0.62, 0.36, 0.04); mk = max(mk, line(abs(x), hw - 0.3, 0.12, ax)); }
			else { mk = line(lx, 0.0, 0.15, ax) * dash * inner; float le = line(x, -hw - 0.12, 0.17, ax), re = line(x, hw + 0.10, 0.17, ax); if (ty == 4 && k == 1.0) { float bl = max(line(lx, 0.12, 0.12, ax), line(lx, -0.12, 0.12, ax) * dash); mk = bl; mc = vec3(0.03, 0.14, 0.42); } if (le > mk) { mk = le; mc = vec3(0.62, 0.36, 0.04); } if (re > mk) { mk = re; mc = vec3(0.62); }
				float rum = step(mod(s, 0.3), 0.14) * step(hw + 0.42, x) * step(x, hw + 0.72) * smoothstep(0.10, 0.02, as_); alb *= 1.0 - 0.11 * rum; }
			mk *= 0.72 + 0.28 * t2.r * 3.0; mk *= 0.80 + 0.2 * step(0.2, vnoise(vec2(x * 9.0, s * 3.0)));
			alb *= 1.0 - 0.32 * step(0.86, h21(floor(vec2(u, s / 37.0)) + sd)) * step(mod(s, 37.0), 22.0) * (1.0 - conc);
			float sx = (floor(u) + 0.5) * lw - hw + (vnoise(vec2(s * 0.35, floor(u) * 7.0 + sd * 40.0)) - 0.5) * 1.3 + (h21(vec2(floor(s / 60.0), floor(u))) - 0.5) * 2.0; alb *= 1.0 - 0.5 * line(x, sx, 0.045, ax) * step(0.72, h21(vec2(floor(s / 60.0), floor(u) + sd))) * (1.0 - conc) * exp(-dist * 0.012);
		}
		alb = mix(alb, mc, clamp(mk, 0.0, 1.0) * 0.95); alb = mix(alb, alb * 0.55, wet * 0.85 * (1.0 - tun)); alb = mix(vec3(0.075), alb, 1.0);
	}
	vec3 col; if (tun > 0.5) { float p = mod(s + 5.0, 10.0) - 5.0; float l = 0.55 + 0.45 * exp(-p * p * 0.09); col = alb * vec3(1.0, 0.93, 0.80) * l * 1.15; vec3 rd = reflect(d, n); float gl = pow(clamp(1.0 - max(-d.y, 0.0), 0.0, 1.0), 4.0); col += vec3(1.0, 0.92, 0.78) * gl * 0.18 * l; }
	else { float ndl = max(sun_dir.y, 0.0); col = alb * (sun_col * ndl + ambient(n) + headlight(wp, n)); float fr = pow(clamp(1.0 + d.y, 0.0, 1.0), 5.0); vec3 r = reflect(d, n); float gloss = mix(0.10 * (1.0 - rough), 0.75, wet * smoothstep(0.25, 0.6, vnoise(vec2(x * 0.6, s * 0.08)) + 0.25)); col += (sky_cheap(r) * fr * gloss + sun_col * pow(max(dot(r, sun_dir), 0.0), mix(14.0, 90.0, wet)) * mix(0.05, 0.6, wet)) * (ty == 5 ? 0.2 : 1.0);
		if (night > 0.02 && ty != 5) { float ph = mod(s + 22.0, 44.0) - 22.0; col += alb * vec3(1.0, 0.86, 0.62) * night * 0.85 * (0.25 + 0.75 * exp(-ph * ph * 0.008)) * cc.g; } }
	ALBEDO = tonemap(tun > 0.5 ? col : fog(col, d, dist));
}
