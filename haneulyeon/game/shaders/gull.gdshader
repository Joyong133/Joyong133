shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;
#include "res://shaders/common.gdshaderinc"
// Birds that circle over the shore. Instance: origin = middle of the circle; custom = phase, radius in tens of metres, speed and sense, height of the swing
varying vec3 wp;
varying vec3 wn;
void vertex() {
	vec4 q = INSTANCE_CUSTOM; vec3 o = MODEL_MATRIX[3].xyz; float r = q.y * 10.0; float way = q.z < 0.0 ? -1.0 : 1.0; float a = q.x * 6.2831853 + g_time * q.z * 5.5 / r;
	r *= 1.0 + 0.22 * sin(a * 2.0 + q.x * 40.0);
	float wings = smoothstep(-0.25, 0.35, sin(g_time * 0.55 + q.x * 31.0)); float x = VERTEX.x; float beat = sin(g_time * 8.5 + q.x * 50.0 - abs(x) * 1.6);
	vec3 p = VERTEX; p.y += abs(x) * (wings * beat * 0.42 + (1.0 - wings) * 0.06); p.y += wings * beat * -0.05;
	vec3 f = vec3(-sin(a), 0.0, cos(a)) * way; f = normalize(f + vec3(0.0, 0.18 * cos(a * 3.0 + q.x * 9.0), 0.0)); vec3 s = normalize(cross(f, vec3(0.0, 1.0, 0.0))); vec3 up = cross(s, f);
	vec3 in_ = normalize(vec3(-cos(a), 0.0, -sin(a))); up = normalize(up + in_ * 0.36); s = normalize(cross(f, up));
	wp = o + vec3(cos(a) * r, q.w * sin(a * 3.0 + q.x * 9.0), sin(a) * r) + s * p.x + up * p.y - f * p.z;
	wn = normalize(s * NORMAL.x + up * NORMAL.y - f * NORMAL.z);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp, 1.0);
}
void fragment() {
	float l = smoothstep(-0.05, 0.12, dot(normalize(wn), g_sun_dir)); vec3 c = COLOR.rgb * mix(g_shade_col.rgb, g_sun_col.rgb, l) + COLOR.rgb * g_amb_col.rgb * 0.25;
	ALBEDO = toon_fog(c, wp, CAMERA_POSITION_WORLD);
}
