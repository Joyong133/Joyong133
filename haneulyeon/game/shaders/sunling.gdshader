shader_type spatial;
render_mode unshaded, shadows_disabled;
#include "res://shaders/common.gdshaderinc"
// The second sun, small enough to be carried. Its face looks to -Z. heat 1 wild .. 0 calm, mood 0 crying .. 1 asleep and smiling
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform float heat = 1.0;
uniform float mood = 0.0;
uniform float k = 1.0;
varying vec3 o;
varying vec3 wn;
varying vec3 wp;
void vertex() {
	o = normalize(VERTEX); float s = 1.0 + heat * 0.045 * sin(o.x * 5.0 + g_time * 7.0) * sin(o.y * 6.0 - g_time * 5.3) + mix(0.03 * sin(g_time * 9.0), 0.022 * sin(g_time * 1.5), 1.0 - heat);
	VERTEX *= s; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = mat3(MODEL_MATRIX) * NORMAL;
}
float stroke(float d, float w) { return smoothstep(w, w * 0.45, abs(d)); }
void fragment() {
	float f = clamp(dot(normalize(wn), normalize(CAMERA_POSITION_WORLD - wp)), 0.0, 1.0);
	vec2 uv = vec2(atan(o.x, -o.z) * 0.159155, o.y * 0.5); float sp = 0.25 + heat;
	float a = textureLod(noise, uv * vec2(4.0, 1.7) + vec2(0.03, 0.09) * g_time * sp, 1.0).r; float b = textureLod(noise, uv * vec2(6.0, 2.8) + vec2(-0.05, 0.13) * g_time * sp + a * 0.25, 1.0).r;
	float g = smoothstep(0.30, 0.72, a * 0.55 + b * 0.55);
	vec3 wild = mix(vec3(1.0, 0.50, 0.14), vec3(1.0, 0.90, 0.52), g); vec3 calm = mix(vec3(1.0, 0.80, 0.42), vec3(1.0, 0.94, 0.72), g);
	vec3 c = mix(calm, wild, heat); c = mix(mix(vec3(1.0, 0.62, 0.30), vec3(1.0, 0.32, 0.08), heat), c, smoothstep(0.12, 0.62, f)); c += vec3(0.20, 0.16, 0.06) * pow(f, 3.0);
	if (o.z < 0.0) {
		vec2 p = o.xy; float q = abs(p.x) - 0.36; vec3 ink = vec3(0.58, 0.20, 0.05);
		float cry = 1.0 - mood; float shake = cry * 0.012 * sin(g_time * 23.0); p.y += shake;
		float lid = mix(0.13 - 0.52 * q - 1.2 * q * q, 0.02 + 2.3 * q * q, mood);          // squeezed shut, then a sleeping arc
		float e = stroke(p.y - lid, 0.052) * smoothstep(0.175, 0.13, abs(q));
		float lash = mood * stroke(p.y - 0.06 + (q - 0.17) * 0.9, 0.040) * step(0.13, q) * step(q, 0.235);
		float open = smoothstep(1.0, 0.86, length(vec2(p.x / 0.135, (p.y + 0.30) / (0.115 + 0.030 * sin(g_time * 11.0))))) * smoothstep(0.55, 0.35, mood);
		float smile = stroke(p.y + 0.235 - 1.9 * p.x * p.x, 0.045) * smoothstep(0.155, 0.11, abs(p.x)) * smoothstep(0.45, 0.65, mood);
		float tear = cry * smoothstep(0.052, 0.030, abs(abs(p.x) - 0.47 - 0.05 * max(-p.y, 0.0))) * step(p.y, 0.05) * smoothstep(-0.75, -0.5, p.y) * (0.55 + 0.45 * step(0.35, fract(p.y * 2.2 + g_time * 1.7)));
		c = mix(c, vec3(1.0, 0.52, 0.42), 0.55 * smoothstep(0.17, 0.05, length(vec2(q - 0.17, (p.y + 0.14) * 1.3))) * mix(0.5, 1.0, mood));
		c = mix(c, vec3(0.90, 0.97, 1.0), tear * 0.85); c = mix(c, vec3(0.55, 0.10, 0.03), open); c = mix(c, ink, max(max(e, lash), smile) * 0.92);
	}
	ALBEDO = mix(c, vec3(1.0, 0.98, 0.90), 1.0 - k);
}
