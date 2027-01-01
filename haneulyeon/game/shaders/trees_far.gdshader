shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_opaque, alpha_to_coverage;
#include "res://shaders/common.gdshaderinc"
// Trees on the horizon: one upright picture each, taken of the detailed tree from eight sides (tools: dev/bake_far.gd).
// VERTEX = middle axis at the lower or upper edge, UV2 = first picture, half width with the side as its sign, COLOR = tint / 1.25, COLOR.a = distance (x255 m) inside which the detailed tree is drawn
uniform sampler2DArray far : filter_linear_mipmap, repeat_disable;       // R brightness, G sunlight, B second colour, A cover
uniform vec3 pal[32];
uniform vec3 pal2[32];              // bark, or flowers and fruit
uniform vec3 centre;
uniform float reach = 1.0;
global uniform vec3 g_eye;
varying vec3 wp;
varying vec3 uvk;
varying flat vec3 hue;
varying flat vec3 hue2;
varying flat vec2 lay;

void vertex() {
	vec3 b = VERTEX;
	float hw = abs(UV2.y);
	float s = UV.y < 0.5 ? 1.0 : -1.0;
	b.y -= s * hw;                            // middle of the picture
	vec3 v = normalize(g_eye - b);
	vec2 d = normalize(g_eye.xz - b.xz + vec2(1e-4));
	vec3 rt = vec3(d.y, 0.0, -d.x);
	vec3 u = normalize(vec3(0.0, 1.0, 0.0) - v * v.y * 0.75);
	wp = b + rt * UV2.y + u * s * hw;
	float a = atan(d.x, d.y) / 6.2831853 * 8.0 + 8.0;
	float k = floor(a);
	lay = vec2(mod(k, 8.0), mod(k + 1.0, 8.0)) + floor(UV2.x + 0.5);
	uvk = vec3(UV, smoothstep(0.30, 0.70, a - k));
	int kind = int(floor(UV2.x / 8.0 + 0.01));
	hue = pal[kind] * COLOR.rgb * 1.25; hue2 = pal2[kind];
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp, 1.0);
	if (distance(VERTEX.xz, centre.xz) < COLOR.a * 255.0 * reach) POSITION = vec4(2.0, 2.0, 2.0, 1.0);
}

void fragment() {
	vec4 t = mix(texture(far, vec3(uvk.xy, lay.x)), texture(far, vec3(uvk.xy, lay.y)), uvk.z);
	vec2 dx = dFdx(uvk.xy); vec2 dy = dFdy(uvk.xy);
	float lod = max(0.0, 0.5 * log2(max(dot(dx, dx), dot(dy, dy)) * 36864.0));
	float cut = clamp((t.a * (1.0 + lod * 0.16) - 0.46) / max(fwidth(t.a), 0.02) + 0.5, 0.0, 1.0);
	vec3 a = mix(hue, hue2, t.b) * t.r * 2.0;
	float lit = t.g;
	vec3 shade = g_shade_col.rgb * mix(0.84, 1.02, lit) + g_amb_col.rgb * 0.45;
	vec3 as = mix(a, a * a * 1.3, 0.34);
	vec3 col = mix(as * shade, a * g_sun_col.rgb * mix(0.96, 1.10, lit), lit);
	ALBEDO = toon_fog(col, wp, CAMERA_POSITION_WORLD);
	ALPHA = cut; ALPHA_SCISSOR_THRESHOLD = 0.06; ALPHA_ANTIALIASING_EDGE = 0.0; ALPHA_TEXTURE_COORDINATE = uvk.xy * 192.0;
}
