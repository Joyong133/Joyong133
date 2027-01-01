#include "res://shaders/common.gdshaderinc"
// A burst of little quads whose flight is computed from one progress value. NORMAL = direction, UV2 = (speed, phase), shape 0 dot, 1 spark, 2 leaf, 3 puff, 4 drop, 5 star
uniform vec4 col : source_color = vec4(1.0);
uniform vec4 core : source_color = vec4(1.0);
uniform float t = 0.0;
uniform int shape = 0;
uniform float size = 0.08;
uniform float reach = 1.5;
uniform float fall = 0.6;
uniform float swirl = 0.0;
uniform float gain = 1.0;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
varying vec2 sunward;         // where the light comes from, as seen in the picture
varying float life;
varying float ph;

void vertex() {
	float sp = UV2.x; ph = UV2.y;
	float tt = clamp(t * (0.75 + 0.5 * fract(ph * 7.3)), 0.0, 1.0);
	float e = 1.0 - pow(1.0 - tt, 2.6);
	vec3 d = NORMAL;
	vec3 p = d * sp * reach * e + VERTEX * 0.0;
	float sw = swirl * tt; p.xz = mat2(vec2(cos(sw), sin(sw)), vec2(-sin(sw), cos(sw))) * p.xz;
	p.y -= fall * tt * tt * (0.7 + 0.6 * fract(ph * 3.1));
	life = tt;
	vec3 w = (MODEL_MATRIX * vec4(p, 1.0)).xyz;
	vec2 q = UV * 2.0 - 1.0;
	float s = size * (0.6 + 0.8 * fract(ph * 5.7));
	if (shape == 3) s *= 0.55 + 0.9 * e; else s *= smoothstep(1.0, 0.55, tt);
	vec4 vp = VIEW_MATRIX * vec4(w, 1.0);
	s *= smoothstep(0.25, 1.5, -vp.z);              // nothing bursts right before the eyes
	if (shape == 1 || shape == 4) {
		vec3 vel = mat3(VIEW_MATRIX) * mat3(MODEL_MATRIX) * (d * sp * (1.0 - tt) * 2.0 - vec3(0.0, fall * tt, 0.0) + vec3(0.0001));
		vec2 a = normalize(vel.xy + vec2(0.0001)); vec2 b = vec2(-a.y, a.x);
		vp.xy += a * q.x * s * (shape == 1 ? 2.6 : 1.4) + b * q.y * s * 0.45;
	} else {
		float r = shape == 3 ? 0.0 : ph * 6.28 + (shape == 2 ? tt * (4.0 + 5.0 * fract(ph * 9.1)) : 0.0);
		vec2 k = shape == 2 ? vec2(q.x, q.y * (0.35 + 0.65 * abs(cos(tt * 9.0 + ph * 6.0)))) : q;
		vp.xy += mat2(vec2(cos(r), sin(r)), vec2(-sin(r), cos(r))) * k * s;
	}
	sunward = normalize((mat3(VIEW_MATRIX) * vec3(g_sun_dir.x, max(g_sun_dir.y, 0.5), g_sun_dir.z)).xy + vec2(0.0001));
	POSITION = PROJECTION_MATRIX * vp;
}

vec4 mote(vec2 uv) {
	vec2 q = uv * 2.0 - 1.0; float r = length(q); float a; float hot = 0.0;
	if (shape == 2) { float w = 0.55 * (1.0 - q.x * q.x); a = step(abs(q.y), w); hot = step(abs(q.y), 0.05) * 0.5; }
	else if (shape == 3) {
		// a ball of dust, smoke or snow: painted in two tones, and the air eats it away from the rim
		float n = texture(noise, uv * 0.30 + vec2(ph * 5.3, ph * 2.9 - life * 0.10)).r - 0.5;
		float body = 1.0 - r * r + n * 1.5 - life * 0.85; a = smoothstep(0.02, 0.34, body) * smoothstep(1.0, 0.80, r) * smoothstep(1.0, 0.55, life) * 0.86;
		hot = smoothstep(-0.16, 0.14, dot(q, sunward) * 0.55 + n * 1.3 - 0.02);
	}
	else if (shape == 5) { a = smoothstep(0.32, 0.05, abs(q.x * q.y) * 5.0 + r * 0.32) * step(r, 1.0); hot = smoothstep(0.4, 0.0, r); }
	else { a = smoothstep(1.0, 0.35, r); hot = smoothstep(0.55, 0.1, r); }
	return vec4(mix(col.rgb, core.rgb, hot), clamp(a * gain, 0.0, 1.0) * col.a);
}
