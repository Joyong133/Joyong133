shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_opaque, alpha_to_coverage;
#include "res://shaders/common.gdshaderinc"
// Plants in one piece: stems (texture layer + 64) and leaf cluster cards. UV2.x = layer, UV2.y = wind weight, COLOR = tint / 1.25, COLOR.a = baked sun visibility, NORMAL = smooth crown normal
uniform sampler2DArray cards : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2DArray tex : source_color, filter_linear_mipmap, repeat_enable;
varying vec3 wn;
varying vec3 wp;
varying flat float layer;
varying flat vec4 own;            // colour of one corner: keeps thin, edge-on cards from running to black

void vertex() {
	layer = floor(UV2.x + 0.01);
	own = COLOR;
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = normalize(mat3(MODEL_MATRIX) * NORMAL);
	float g = g_time * 1.25 + dot(w.xz, vec2(0.10, 0.07));
	float gust = 0.55 + 0.45 * sin(g * 0.37 + w.x * 0.02);
	vec3 off = vec3(sin(g + w.y * 0.35) + 0.45 * sin(g * 2.7 + w.z * 1.3), 0.30 * sin(g * 2.1 + w.x * 1.7), 0.7 * cos(g * 0.83 + w.y * 0.3) + 0.35 * sin(g * 3.1 + w.x * 1.1));
	if (layer < 63.5) off += vec3(sin(g * 4.3 + w.y * 5.0 + UV.x * 2.5), sin(g * 3.7 + w.x * 5.0 + UV.y * 2.0), 0.0) * 0.22;
	w += off * UV2.y * gust * 0.16;
	wp = w;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(w, 1.0);
}

void fragment() {
	bool solid = layer > 63.5;
	vec2 px = UV * 512.0; vec2 dx = dFdx(UV); vec2 dy = dFdy(UV);
	vec4 t = solid ? textureGrad(tex, vec3(UV, layer - 64.0), dx, dy) : textureGrad(cards, vec3(UV, layer), dx, dy);
	vec3 v = normalize(CAMERA_POSITION_WORLD - wp);
	vec3 n = normalize(wn);
	float cut = 1.0;
	float grain = 0.0;
	if (!solid) {
		float lod = max(0.0, 0.5 * log2(max(dot(dx, dx), dot(dy, dy)) * 262144.0));
		cut = clamp((t.a * (1.0 + lod * 0.20) - 0.46) / max(fwidth(t.a), 0.02) + 0.5, 0.0, 1.0);
		vec3 g = cross(dFdx(wp), dFdy(wp)); cut *= smoothstep(0.12, 0.34, abs(dot(g, v)) / max(length(g), 1e-9));      // cards seen edge-on melt away
		grain = (t.g - 0.74) * 0.35;
	}
	vec4 tint = clamp(COLOR, own * 0.55, min(own * 1.6 + 0.02, vec4(1.0)));
	vec3 a = t.rgb * tint.rgb * 1.25;
	float ndl = dot(n, g_sun_dir) + grain;
	float lit = (solid ? smoothstep(-0.06, 0.16, ndl) : smoothstep(-0.10, 0.22, ndl)) * smoothstep(0.25, 0.75, tint.a);
	vec3 shade = g_shade_col.rgb * mix(0.80, 1.06, ndl * 0.5 + 0.5) + g_amb_col.rgb * (0.35 + 0.35 * n.y);
	vec3 as = mix(a, a * a * 1.3, 0.30);
	vec3 col = mix(as * shade, a * g_sun_col.rgb * mix(0.94, 1.10, smoothstep(0.2, 0.9, ndl)), lit);
	float back = solid ? 0.0 : pow(clamp(dot(-v, g_sun_dir), 0.0, 1.0), 3.0);        // sun shining through
	col += a * a * back * g_sun_col.rgb * tint.a * 0.55;
	col += a * fx_light(wp, n) * 1.5;
	ALBEDO = toon_fog(col, wp, CAMERA_POSITION_WORLD);
	ALPHA = cut; ALPHA_SCISSOR_THRESHOLD = 0.06; ALPHA_ANTIALIASING_EDGE = 0.0; ALPHA_TEXTURE_COORDINATE = px;
}
