#include "res://shaders/common.gdshaderinc"
// albedo alpha: 0 cloth, .25 leather, .33 skin, .5 hair, .75 glow, 1 metal
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec4 glow_col : source_color = vec4(1.0, 0.8, 0.4, 1.0);
uniform float heat = 1.0;            // what glows: 1 as painted, more is hotter, 0 leaves dark cracks and grey stone
uniform vec4 flash_col : source_color = vec4(1.0, 1.0, 1.0, 0.0);
uniform vec4 dye : source_color = vec4(1.0, 1.0, 1.0, 0.0);      // recolours skin texels, a = amount
uniform vec4 aura : source_color = vec4(0.0);                       // element clinging to the body
uniform float dissolve = 0.0;
uniform float ghost = 0.0;           // see-through when the camera is pressed against the back
uniform float near_cut = 0.0;        // seen from inside: what comes this close to the eyes gives way
uniform float sun = 1.0;            // 0 when the character stands in baked shade
uniform vec4 rim_tint : source_color = vec4(1.0);
uniform vec4 shine : source_color = vec4(0.0);                      // light on the hair, a = strength
#ifdef STONE
uniform sampler2D grain : source_color, filter_linear_mipmap_anisotropic, repeat_enable;      // second picture for what is bigger than a house
#endif
varying vec3 wn;
varying vec3 wp;

float refl_up(vec3 r) { return 1.0 - abs(r.y - 0.35) * 2.2; }

void vertex() {
	wn = mat3(MODEL_MATRIX) * NORMAL;
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec4 vp = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	float d = max(length(vp.xyz), 0.05);
	// legs give way to skirts, cloth to the cloth above it; linings (a = 0) come forward from the ink of their outer side
	vp.xyz *= 1.0 + (COLOR.b * 0.13 - (1.0 - COLOR.a) * clamp((d - 0.6) * 0.004, 0.0, 0.02)) / d;
	POSITION = PROJECTION_MATRIX * vp;
}

void fragment() {
	vec4 t = texture(albedo_tex, UV);
	float veil = near_cut > 0.0 ? max(ghost, 1.0 - smoothstep(near_cut, near_cut * 1.8, distance(wp, CAMERA_POSITION_WORLD))) : ghost;
	if (veil > 0.0 && screen_door(FRAGCOORD.xy) < veil) discard;
	if (dissolve > 0.0) {
		float d = fract(sin(dot(floor(wp * 42.0), vec3(12.9898, 78.233, 37.719))) * 43758.5453);
		if (d < dissolve) discard;
	}
	vec3 n = normalize(wn);
	vec3 v = normalize(CAMERA_POSITION_WORLD - wp);
	float ao = COLOR.r;
	float skin = smoothstep(0.27, 0.32, t.a) * smoothstep(0.42, 0.36, t.a);
	float hair = smoothstep(0.42, 0.48, t.a) * smoothstep(0.62, 0.55, t.a);
	float metal = smoothstep(0.86, 0.98, t.a);
	float glow = smoothstep(0.68, 0.73, t.a) * smoothstep(0.84, 0.78, t.a);
	float ndl = dot(n, g_sun_dir);
	float l = ndl + (ao - 1.0) * 0.85 + 0.12;
	float lit = (smoothstep(-0.055, 0.075, l)) * sun;
	float half_lit = smoothstep(-0.75, 0.55, l);
	// warm terminator on skin and cloth
	float edge = smoothstep(-0.13, 0.02, l) * (1.0 - lit);
	vec3 shade = g_shade_col.rgb * mix(0.86, 1.05, half_lit);
	shade = mix(shade, shade * vec3(1.24, 1.0, 0.84), skin);
	vec3 a = t.rgb;
#ifdef STONE
	a *= mix(vec3(1.0), texture(grain, UV2).rgb * 2.0, smoothstep(0.02, 0.06, t.a) * smoothstep(0.11, 0.09, t.a));
#endif
	if (heat < 1.0) {                 // what glowed goes dark, and the scorched stone beside it grey
		float red = a.r - max(a.g, a.b);
		float core = smoothstep(0.02, 0.09, red) * smoothstep(0.20, 0.40, t.a);
		float stain = smoothstep(0.02, 0.09, red - 0.8 * max(a.g - a.b, 0.0)) * (1.0 - core) * smoothstep(0.055, 0.072, t.a);          // petals keep their red
		vec3 cold = mix(a, vec3(dot(a, vec3(0.38, 0.40, 0.22))), stain);
		a = mix(a, mix(cold, vec3(min(dot(a, vec3(0.9, 0.6, 0.3)), 0.12)) * vec3(0.92, 0.98, 1.08), core), 1.0 - heat);
	}
	a = mix(a, dye.rgb * (0.35 + 1.25 * dot(a, vec3(0.45, 0.42, 0.13))), dye.a * skin);
	vec3 col = a * mix(shade + g_amb_col.rgb * mix(0.3, 0.6, ao), g_sun_col.rgb, lit);
	col += a * a * edge * vec3(0.26, 0.07, 0.05) * (0.35 + 0.8 * skin) * g_sun_col.rgb;
	// metal: two hard reflection bands
	vec3 r = reflect(-v, n);
	float refl = smoothstep(0.02, 0.10, r.y) * smoothstep(0.62, 0.50, r.y) + smoothstep(0.80, 0.90, dot(r, g_sun_dir)) * 1.4;
	col = mix(col, a * (0.55 + 1.05 * refl) * mix(shade, g_sun_col.rgb, 0.35 + 0.65 * lit) + vec3(0.10) * refl, metal);
	// silk, leather and gold thread
	float hn = dot(normalize(v + g_sun_dir), n);
	float thread = smoothstep(0.15, 0.24, t.a) * (1.0 - metal) * (1.0 - hair) * (1.0 - skin) * (1.0 - glow);
	float silk = 1.0 - smoothstep(0.02, 0.15, t.a);
	col += (smoothstep(0.90, 0.97, hn) * lit * 0.10 + a * a * (smoothstep(0.45, 0.95, hn) * lit * 0.85 + smoothstep(0.80, 0.90, refl_up(r)) * 0.35)) * thread;
	col += a * g_sun_col.rgb * (smoothstep(0.70, 1.0, hn) * lit * 0.13 * silk);
	// the ring of light around the head: every lock carries its own piece, pointed below
	if (UV2.x > 0.5 && shine.a > 0.0) {
		float s = abs(fract(UV.x * 4.0) - 0.5) * 2.0;
		float q = UV2.y - v.y * 1.1 + (UV2.x - 1.5) * 0.55;
		float ring = smoothstep(1.05, 0.70, q + s * 0.35) * smoothstep(-1.05 + s * 1.25, -0.80 + s * 1.25, q) * smoothstep(0.10, 0.55, dot(n, v));
		col = mix(col, shine.rgb * mix(shade * 0.9, g_sun_col.rgb, 0.25 + 0.75 * lit), ring * shine.a * mix(0.62, 1.0, lit) * hair);
	}
	// rim light, stronger towards the sun
	float fr = 1.0 - max(dot(n, v), 0.0);
	float rim = smoothstep(0.62, 0.78, fr) * (0.30 + 0.70 * smoothstep(-0.3, 0.6, ndl)) * mix(0.35, 1.0, ao);
	col += rim * (a * 0.55 + 0.10) * g_sun_col.rgb * rim_tint.rgb * 0.62;
	col += a * fx_light(wp, n) * 1.6;
	col = mix(col, mix(vec3(0.15, 0.14, 0.17) * mix(shade, g_sun_col.rgb, lit), (a * 1.35 + glow_col.rgb * 0.45) * max(heat, 1.0), min(heat, 1.0)), glow);
	col += aura.rgb * aura.a * (smoothstep(0.35, 0.95, fr) * 0.9 + 0.12);
	col = fog_only(col, wp, CAMERA_POSITION_WORLD);
	col = mix(col, flash_col.rgb, flash_col.a);
	ALBEDO = col;
}
