#include "res://shaders/common.gdshaderinc"
// Every spell effect: one mesh, one progress value. kind 0 slash arc, 1 ring, 2 pillar, 3 star flash, 4 shell, 5 rune on the ground, 6 beam/trail, 7 whirl
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform vec4 col : source_color = vec4(1.0);
uniform vec4 core : source_color = vec4(1.0);
uniform float t = 0.0;
uniform int kind = 0;
uniform float gain = 1.0;
uniform float seed = 0.0;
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
		wp = (MODEL_MATRIX * vec4(v, 1.0)).xyz;
		POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp, 1.0);
	}
}

vec4 fx(vec2 uv, vec3 cam) {
	float a = 0.0; float hot = 0.0;
	if (kind == 0) {
		float head = t * 1.75;
		float n = texture(noise, vec2(uv.x * 0.9 - t * 0.8 + seed, uv.y * 0.35)).b;
		float tail = smoothstep(head - 0.85, head - 0.02, uv.x) * step(uv.x, head);
		float edge = smoothstep(0.0, 0.22, uv.y) * smoothstep(1.0, 0.95, uv.y); float fade = smoothstep(1.0, 0.72, t);
		a = tail * edge * smoothstep(0.10, 0.52, n * 0.7 + uv.y * 0.75) * fade;
		float rim = smoothstep(0.74, 0.90, uv.y) * smoothstep(1.0, 0.97, uv.y) * sqrt(tail) * fade;        // the blade itself: a white line at the outer edge
		a = max(a, rim); hot = max(smoothstep(0.50, 0.90, uv.y) * tail, rim);
		a *= smoothstep(0.0, 0.10, uv.x) * smoothstep(1.0, 0.93, uv.x);
	} else if (kind == 1) {
		float n = texture(noise, vec2(uv.x * 3.0 + seed, uv.y * 0.3 - t * 0.4)).b;
		a = smoothstep(0.0, 0.75, uv.y) * smoothstep(1.0, 0.93, uv.y) * smoothstep(0.1, 0.6, n + uv.y * 0.4) * pow(1.0 - t, 1.3);
		hot = smoothstep(0.84, 0.97, uv.y) * 0.8;
	} else if (kind == 2) {
		float n = texture(noise, vec2(uv.x * 2.0 + seed, uv.y * 0.55 + t * 1.6)).b;
		a = smoothstep(0.0, 0.12, 1.0 - uv.y) * pow(uv.y, 1.2) * smoothstep(0.30, 0.75, n + uv.y * 0.35) * smoothstep(0.0, 0.12, t) * smoothstep(1.0, 0.55, t);
		hot = smoothstep(0.80, 1.0, uv.y) * 0.7; a *= smoothstep(0.03, 0.50, abs(dot(normalize(cam - wp), normalize(wn))));
	} else if (kind == 3) {
		vec2 p = uv * 2.0 - 1.0; float r = length(p); float an = atan(p.y, p.x);
		float ray = pow(abs(cos(an * 2.0)), 18.0) + 0.45 * pow(abs(cos(an * 2.0 + 0.785)), 26.0);
		a = (smoothstep(0.42, 0.0, r) + ray * smoothstep(1.0, 0.05, r)) * (1.0 - t);
		hot = smoothstep(0.35, 0.0, r);
	} else if (kind == 4) {
		float fr = 1.0 - abs(dot(normalize(cam - wp), wn));
		float n = texture(noise, uv * vec2(4.0, 2.0) + vec2(g_time * 0.03, g_time * 0.05)).g;
		a = pow(fr, 2.4) * 0.85 + n * 0.22 * (0.3 + fr) + 0.05;
		a *= smoothstep(0.0, 0.1, t) * smoothstep(1.0, 0.9, t);
		hot = pow(fr, 6.0);
	} else if (kind == 5) {
		vec2 p = uv * 2.0 - 1.0; float r = length(p); float an = atan(p.y, p.x) + g_time * 0.35;
		float w = 0.012;
		float l = smoothstep(w, 0.0, abs(r - 0.94)) + smoothstep(w, 0.0, abs(r - 0.84)) * 0.7 + smoothstep(w, 0.0, abs(r - 0.42)) * 0.8;
		float k = mod(an, 1.2566) - 0.6283;
		vec2 q = vec2(cos(k), sin(k)) * r;
		l += smoothstep(0.085, 0.07, length(q - vec2(0.635, 0.0))) * smoothstep(0.045, 0.055, length(q - vec2(0.635, 0.0)));
		l += smoothstep(w, 0.0, abs(q.x - 0.62 + abs(q.y) * 0.55)) * step(abs(q.y), 0.36) * 0.55;
		l += step(0.86, r) * step(r, 0.92) * step(0.5, fract(an * 7.64)) * 0.5;
		float fill = smoothstep(1.0, 0.2, r) * 0.16;
		a = (l + fill) * smoothstep(1.0, 0.985, r) * smoothstep(0.0, 0.12, t) * smoothstep(1.0, 0.8, t);
		hot = l * 0.4;
	} else if (kind == 6) {
		float n = texture(noise, vec2(uv.x * 0.8 - t * 2.0 + seed, uv.y * 0.4)).b;
		a = smoothstep(0.5, 0.12, abs(uv.y - 0.5)) * smoothstep(0.2, 0.6, n + 0.25) * (1.0 - t) * smoothstep(0.0, 0.2, uv.x);
		hot = smoothstep(0.2, 0.0, abs(uv.y - 0.5));
	} else {
		float n = texture(noise, vec2(uv.x * 2.0 - g_time * 0.9 + uv.y * 0.6 + seed, uv.y * 0.7 - g_time * 0.35)).b;
		a = smoothstep(0.42, 0.70, n) * smoothstep(0.0, 0.2, uv.y) * smoothstep(1.0, 0.5, uv.y) * smoothstep(0.0, 0.08, t) * smoothstep(1.0, 0.88, t);
		hot = smoothstep(0.72, 0.86, n) * 0.55; a *= smoothstep(0.03, 0.50, abs(dot(normalize(cam - wp), normalize(wn))));      // no hard outline where the wall turns away
	}
	float w = clamp(hot, 0.0, 1.0) * clamp(a * 1.2, 0.0, 1.0);
	vec3 deep = col.rgb * col.rgb * 1.05;
	return vec4(mix(mix(deep, col.rgb, smoothstep(0.1, 0.75, a)), core.rgb, w), clamp(a * gain, 0.0, 1.0) * col.a);
}
