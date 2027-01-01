#include "res://shaders/common.gdshaderinc"
// Every spell effect: one mesh, one progress value. kind 0 slash arc, 1 ring, 2 crown of flames, water, rocks .., 3 star flash, 4 shell, 5 seal on the ground, 6 beam/trail, 7 whirl, 8 guardian spirit
// The shapes are painted (tools/uigen/fxart.py): R cover, G heat, B the order in which it dissolves. style 0-4 the elements, 5 plain
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform sampler2DArray shapes : filter_linear_mipmap, repeat_enable;
uniform sampler2DArray circles : filter_linear_mipmap, repeat_disable;
uniform sampler2DArray spirits : filter_linear_mipmap, repeat_disable;
uniform sampler2D t_h : filter_linear;      // height of the ground, 640 m across
uniform vec4 deep : source_color = vec4(0.3, 0.2, 0.05, 1.0);
uniform vec4 col : source_color = vec4(1.0);
uniform vec4 core : source_color = vec4(1.0);
uniform float t = 0.0;
uniform int kind = 0;
uniform int style = 5;
uniform float gain = 1.0;
uniform float seed = 0.0;
uniform float tile = 2.0;
uniform float hug = 0.0;                    // 1: lies on the ground
uniform float solid = 0.0;                  // 1: ink, covers what is behind
uniform float fill = 0.0;                   // 1: a warning, the seal fills with time
varying vec3 wn;
varying vec3 wp;

void vertex() {
	vec3 v = VERTEX;
	wn = normalize(mat3(MODEL_MATRIX) * (kind == 2 || kind == 7 ? vec3(v.x, 0.12, v.z) : NORMAL));
	if (kind == 3) {
		mat4 mv = VIEW_MATRIX * MODEL_MATRIX;
		float s = length(MODEL_MATRIX[0].xyz);
		vec4 p = mv * vec4(0.0, 0.0, 0.0, 1.0);
		float c = cos(seed * 6.28), q = sin(seed * 6.28);
		p.xy += mat2(vec2(c, q), vec2(-q, c)) * v.xy * s;
		wp = (INV_VIEW_MATRIX * p).xyz;
		POSITION = PROJECTION_MATRIX * p;
	} else {
		if (kind == 8 && style == 1) v.z += pow(abs(v.x), 1.4) * (0.34 + 0.40 * sin(t * 22.0));        // wings beat
		wp = (MODEL_MATRIX * vec4(v, 1.0)).xyz;
		if (hug > 0.5) wp.y += clamp(textureLod(t_h, (wp.xz / 640.0 + 0.5) * (512.0 / 513.0) + 0.5 / 513.0, 0.0).r - MODEL_MATRIX[3].y, -3.0, 3.0) + (kind == 2 ? -0.05 : 0.05);
		POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp, 1.0);
		if (hug > 0.5) {                          // drawn as if a little nearer, so that the coarser ground far away does not swallow it
			vec4 q = PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp + normalize(CAMERA_POSITION_WORLD - wp) * 0.3, 1.0);
			POSITION.z = q.z / q.w * POSITION.w;
		}
	}
}

float melt(float order, float er) { return smoothstep(er - 0.10, er + 0.03, order); }

vec2 turn(vec2 uv, float a) { vec2 p = uv - 0.5; return mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))) * p + 0.5; }

vec4 fx(vec2 uv, vec3 cam) {
	float a = 0.0; float hot = 0.0;
	if (kind == 0) {
		float head = 1.06 * (1.0 - pow(1.0 - min(t / 0.55, 1.0), 2.2));
		float s = 1.0 - (head - uv.x) / 0.96;
		vec3 m = texture(shapes, vec3(clamp(s, 0.004, 0.996), clamp(uv.y, 0.01, 0.99), float(style))).rgb;
		a = m.r * step(uv.x, head) * smoothstep(0.0, 0.05, s) * melt(m.b, smoothstep(0.34, 1.0, t) * 1.12);
		hot = m.g + 0.35 * smoothstep(0.25, 0.0, t);
	} else if (kind == 1) {
		vec3 m = texture(shapes, vec3(uv.x * tile + seed, clamp(uv.y, 0.02, 0.99), 6.0 + float(style))).rgb;
		float lip = smoothstep(0.90, 0.955, uv.y) * smoothstep(1.0, 0.985, uv.y);
		a = max(m.r * melt(m.b, 0.10 + 1.05 * t), lip * (1.0 - t)) * smoothstep(0.0, 0.10, uv.y) * smoothstep(1.0, 0.55, t);
		hot = max(m.g, lip);
	} else if (kind == 2) {
		float up = 1.0 - pow(1.0 - min(t / 0.38, 1.0), 2.4);
		float y = 1.0 - (1.0 - uv.y) / max(up, 0.02);
		vec3 m = texture(shapes, vec3(uv.x * tile + seed + t * 0.10, clamp(y, 0.01, 0.985), 6.0 + float(style))).rgb;
		a = m.r * step(0.0, y) * melt(m.b, smoothstep(0.30, 1.0, t) * 1.12);
		hot = m.g + 0.3 * smoothstep(0.2, 0.0, t);
		a *= smoothstep(1.0, 0.86, uv.y + 0.05 * sin(uv.x * 90.0)) * smoothstep(0.02, 0.22, abs(dot(normalize(cam - wp), normalize(wn))));
	} else if (kind == 3) {
		vec2 p = uv * 2.0 - 1.0; float r = length(p); float an = atan(p.y, p.x);
		float ray = pow(abs(cos(an * 2.0)), 22.0) + 0.55 * pow(abs(cos(an * 2.0 + 0.785)), 30.0);
		float k = 1.0 - t;
		a = max(smoothstep(0.30 * k + 0.04, 0.16 * k, r), smoothstep(0.06, 0.22, ray * (1.0 - r) * (0.35 + 0.65 * k))) * smoothstep(0.0, 0.35, k) + smoothstep(0.75, 0.0, r) * 0.25 * k;
		hot = smoothstep(0.62, 0.05, r) + 0.2;
	} else if (kind == 4) {
		float fr = 1.0 - abs(dot(normalize(cam - wp), wn));
		float n = texture(noise, uv * vec2(4.0, 2.0) + vec2(g_time * 0.03, g_time * 0.05)).g;
		vec2 h = vec2(uv.x * 26.0, uv.y * 13.0); h.x += 0.5 * step(1.0, mod(h.y, 2.0));
		vec2 q = abs(fract(h) - 0.5); float net = smoothstep(0.42, 0.49, max(q.x, q.y)) * smoothstep(0.35, 0.75, n + fr * 0.4);
		a = pow(fr, 2.4) * 0.85 + n * 0.16 * (0.3 + fr) + 0.04 + net * 0.20;
		a *= smoothstep(0.0, 0.1, t) * smoothstep(1.0, 0.9, t);
		hot = pow(fr, 5.0) + net * 0.5 + 0.35;
	} else if (kind == 5) {
		vec3 m = texture(circles, vec3(turn(uv, g_time * 0.22 + seed * 6.28), float(style))).rgb;
		a = m.r * smoothstep(0.0, 0.10, t * 3.2 - m.b * 0.28) * melt(m.b, smoothstep(0.78, 1.0, t) * 1.12);
		hot = m.g + 0.4 * smoothstep(0.16, 0.0, t);
		if (fill > 0.5) { float r = length(uv - 0.5) * 2.0; float e = smoothstep(0.10, 0.0, abs(r - t)); a = max(a, max(0.30 * step(r, t), 0.8 * e) * step(r, 0.985)); hot = max(hot * step(0.3, m.r), 0.45 + 0.4 * e); }
	} else if (kind == 6) {
		float n = texture(noise, vec2(uv.x * 0.8 - t * 2.0 + seed, uv.y * 0.4)).b;
		float d = abs(uv.y - 0.5) * 2.0; float w = (1.0 - t) * smoothstep(0.0, 0.35, uv.x) * smoothstep(1.0, 0.84, uv.x) * (0.75 + 0.5 * n);
		a = max(smoothstep(w, w * 0.55, d) * 0.9 * step(0.03, w), smoothstep(1.0, 0.1, d) * 0.30 * (1.0 - t)) * smoothstep(0.0, 0.12, uv.x);
		hot = smoothstep(w * 0.75, w * 0.20, d) + 0.25;
	} else if (kind == 7) {
		vec3 m = texture(shapes, vec3(uv.x * tile - g_time * 0.75 + seed, clamp(uv.y, 0.01, 0.985), 6.0 + float(style))).rgb;
		vec3 k = texture(shapes, vec3(uv.x * tile * 1.5 - g_time * 1.25 + seed * 3.0, clamp(1.0 - fract(uv.y * 0.98 + 0.4), 0.01, 0.985), 6.0 + float(style))).rgb;
		a = max(m.r, k.r * 0.55) * smoothstep(0.0, 0.16, uv.y) * smoothstep(1.0, 0.86, uv.y) * smoothstep(0.0, 0.10, t) * melt(m.b, smoothstep(0.80, 1.0, t) * 1.12);
		hot = m.r > 0.4 ? m.g : k.g * 0.7;
		a *= smoothstep(0.03, 0.35, abs(dot(normalize(cam - wp), normalize(wn))));      // no hard outline where the wall turns away
	} else {
		vec3 m = texture(spirits, vec3(turn(uv, style == 0 ? -t * 5.0 : style == 4 ? t * 0.7 : 0.0), float(style))).rgb;
		a = m.r * smoothstep(0.0, 0.12, t * 2.6 - m.b * 0.55 + 0.02) * melt(m.b, smoothstep(0.62, 1.0, t) * 1.12);
		hot = m.g + 0.5 * smoothstep(0.30, 0.0, t) * (1.0 - solid);
	}
	hot = clamp(hot, 0.0, 1.0);
	vec3 c = mix(deep.rgb, col.rgb, smoothstep(0.0, 0.5, hot)); c = mix(c, core.rgb, smoothstep(0.52, 0.95, hot));
	return vec4(c, clamp(a * gain, 0.0, 1.0) * col.a);
}
