shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_opaque, alpha_to_coverage;
#include "res://shaders/common.gdshaderinc"
// Plants in one piece: stems (texture layer + 64) and leaf cluster cards. UV2.x = layer, UV2.y = wind weight, COLOR = tint / 1.25, COLOR.a = baked sun visibility, NORMAL = smooth crown normal
uniform sampler2DArray cards : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2DArray tex : source_color, filter_linear_mipmap, repeat_enable;
uniform float cover = 0.0;         // a land of snow: cushions of snow get the strokes of the snow on the ground
global uniform vec4 g_hero;
global uniform vec3 g_eye;
global uniform vec4 g_open0;      // trees whose leaves make room for the view: where they stand, w = how far from the line eye - hero
global uniform vec4 g_open1;
global uniform vec4 g_open2;
global uniform vec4 g_open3;
varying vec3 wn;
varying vec3 wp;
varying float there;              // 0 = has made room
varying flat float layer;
varying flat float soft;           // 1 = turns towards the viewer
varying flat float limb;           // 1 = a branch above the head: gives way as the leaves do
varying flat vec4 own;            // colour of one corner: keeps thin, edge-on cards from running to black

void vertex() {
	layer = floor(UV2.x + 0.01);
	own = COLOR;
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = normalize(mat3(MODEL_MATRIX) * NORMAL);
	float g = g_time * 1.25 + dot(w.xz, vec2(0.10, 0.07));
	float gust = 0.55 + 0.45 * sin(g * 0.37 + w.x * 0.02);
	vec3 off = vec3(sin(g + w.y * 0.35) + 0.45 * sin(g * 2.7 + w.z * 1.3), 0.30 * sin(g * 2.1 + w.x * 1.7), 0.7 * cos(g * 0.83 + w.y * 0.3) + 0.35 * sin(g * 3.1 + w.x * 1.1));
	float size = (UV2.x - layer) * 8.0;
	bool gone = false;
	soft = 0.0;
	if (layer < 63.5 && size > 0.03) {          // a bunch of leaves that turns towards the viewer: every corner arrives in the middle and is moved out here
		vec3 mid = w;
		vec3 f = normalize(g_eye - mid);
		float back = dot(wn, f);
		gone = back < -0.42;                     // on the far side of the crown
		float a = fract(sin(dot(VERTEX.xz, vec2(12.9898, 78.233)) + VERTEX.y * 3.17) * 43758.5453) * 6.2831853 + 0.10 * sin(g * 1.9 + mid.y * 2.0) * UV2.y;
		vec3 t0 = normalize(cross(wn, abs(wn.y) < 0.9 ? vec3(0.0, 1.0, 0.0) : vec3(1.0, 0.0, 0.0)));
		vec3 b0 = cross(t0, wn);
		vec3 h = (wn + f) / max(1.0 + back, 0.15);
		vec3 t = t0 - h * dot(f, t0); vec3 b = b0 - h * dot(f, b0);
		int k = VERTEX_ID & 3;
		vec2 q = vec2((k == 1 || k == 2) ? 0.5 : -0.5, k >= 2 ? 0.5 : -0.5);
		q = vec2(q.x * cos(a) - q.y * sin(a), q.x * sin(a) + q.y * cos(a));
		vec3 d = (t * q.x + b * q.y) * (layer > 2.5 && layer < 3.5 ? vec3(1.0, 0.62, 1.0) : vec3(1.0));
		w += d * size * length(MODEL_MATRIX[0].xyz);
		wn = normalize(wn + d * 0.62);           // rounded: the bunch takes light like a small ball
		soft = 1.0;
	}
	if (layer < 63.5 && soft < 0.5) off += vec3(sin(g * 4.3 + w.y * 5.0 + UV.x * 2.5), sin(g * 3.7 + w.x * 5.0 + UV.y * 2.0), 0.0) * 0.22;
	w += off * UV2.y * gust * 0.16;
	wp = w;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(w, 1.0);
	there = 1.0;
	vec3 o = MODEL_MATRIX[3].xyz;
	limb = step(63.5, layer) * step(2.1, w.y - o.y) * step(0.9, distance(w.xz, o.xz));
	if (limb > 0.5 || layer < 63.5 || (layer > 81.5 && layer < 85.5) || (layer < 64.5 && UV2.y > 0.2)) {        // cards, the dense heart of a crown (LEAF, FAN, STAR, NEEDLE in kit.py), fruit and blossoms
		float r = max(max(g_open0.w * step(distance(o, g_open0.xyz), 0.2), g_open1.w * step(distance(o, g_open1.xyz), 0.2)), max(g_open2.w * step(distance(o, g_open2.xyz), 0.2), g_open3.w * step(distance(o, g_open3.xyz), 0.2)));
		there = smoothstep(0.40, 1.10, distance(w, g_eye));
		if (r > 0.0) {
			vec3 b = g_hero.xyz + vec3(0.0, 1.2, 0.0) - g_eye;
			float d = distance(w, g_eye + b * clamp(dot(w - g_eye, b) / max(dot(b, b), 0.01), 0.0, 1.0));
			there *= smoothstep(r - 1.3, r, d);
			if (d < r - 3.4 && limb < 0.5) gone = true;        // long gone: nothing to fill
		}
	}
	if (gone) POSITION = vec4(0.0, 0.0, -2.0, 1.0);
}

void fragment() {
	bool solid = layer > 63.5;
	if (there < 0.03) discard;
	vec2 px = UV * 512.0; vec2 dx = dFdx(UV); vec2 dy = dFdy(UV);
	vec4 t = solid ? textureGrad(tex, vec3(UV, layer - 64.0), dx, dy) : textureGrad(cards, vec3(UV, layer), dx, dy);
	vec3 v = normalize(CAMERA_POSITION_WORLD - wp);
	vec3 n = normalize(wn);
	float cut = limb > 0.5 ? there * smoothstep(0.55, 1.50, distance(wp, g_eye)) : there;
	float grain = 0.0;
	if (!solid) {
		float lod = max(0.0, 0.5 * log2(max(dot(dx, dx), dot(dy, dy)) * 262144.0));
		cut *= clamp((t.a * (1.0 + lod * 0.20) - 0.46) / max(fwidth(t.a), 0.02) + 0.5, 0.0, 1.0);
		if (soft < 0.5 && layer != 10.0 && layer != 12.0) { vec3 g = cross(dFdx(wp), dFdy(wp)); cut *= smoothstep(0.12, 0.34, abs(dot(g, v)) / max(length(g), 1e-9)); }      // cards seen edge-on melt away
		grain = (t.g - 0.74) * 0.55;
	}
	vec4 tint = clamp(COLOR, own * 0.55, min(own * 1.6 + 0.02, vec4(1.0)));
	vec3 a = t.rgb * tint.rgb * 1.25;
	if (cover > 0.0 && solid && layer < 64.5 && tint.r > tint.b * 0.86 && tint.b > tint.r * 0.98) { float w = 1.0 + 4.0 * (texture(tex, vec3(wp.xz * 0.42 + wp.y * vec2(0.31, -0.24), 24.0)).r - 0.542); a *= pow(vec3(w), vec3(1.35, 1.05, 0.55)); }
	float ndl = dot(n, g_sun_dir) + grain;
	float lit = (solid ? smoothstep(-0.10, 0.30, ndl) : smoothstep(-0.16, 0.40, ndl)) * smoothstep(0.12, 0.80, tint.a);
	vec3 shade = g_shade_col.rgb * mix(0.76, 1.06, ndl * 0.5 + 0.5) + g_amb_col.rgb * (0.35 + 0.35 * n.y);
	vec3 as = mix(a, a * a * 1.3, 0.34);
	vec3 col = mix(as * shade, a * g_sun_col.rgb * mix(0.96, 1.14, smoothstep(0.25, 0.95, ndl)), lit);
	float back = solid ? 0.0 : pow(clamp(dot(-v, g_sun_dir), 0.0, 1.0), 3.0);        // sun shining through
	col += a * a * back * g_sun_col.rgb * tint.a * 0.55;
	col += a * fx_light(wp, n) * 1.5;
	ALBEDO = toon_fog(col, wp, CAMERA_POSITION_WORLD);
	ALPHA = cut; ALPHA_SCISSOR_THRESHOLD = 0.06; ALPHA_ANTIALIASING_EDGE = 0.0; ALPHA_TEXTURE_COORDINATE = px;
}
