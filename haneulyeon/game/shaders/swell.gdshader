shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_always, cull_disabled, shadows_disabled, fog_disabled;
#include "res://shaders/common.gdshaderinc"
// the great wave: bands of water that climb the hollow front, foam that breaks from the lip in claws. uv.x across, uv.y along the section (0 foot, 0.47 lip, 1 back)
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform sampler2DArray shapes : filter_linear_mipmap, repeat_enable;
uniform sampler2D t_h : filter_linear;
uniform float grow = 1.0;
uniform float fade = 1.0;
uniform float t = 0.0;
varying vec3 wp;
varying vec3 wn;

void vertex() {
	vec3 v = VERTEX;
	v.y *= grow; v.z *= mix(0.6, 1.0, grow);
	v.y += 0.10 * grow * sin(v.x * 1.9 + t * 7.0) * smoothstep(0.0, 1.2, v.y);
	wp = (MODEL_MATRIX * vec4(v, 1.0)).xyz;
	wp.y += clamp(textureLod(t_h, (wp.xz / 640.0 + 0.5) * (512.0 / 513.0) + 0.5 / 513.0, 0.0).r - MODEL_MATRIX[3].y, -2.5, 2.5) * smoothstep(3.0, 0.0, v.y);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(wp, 1.0);
}

void fragment() {
	vec2 uv = UV; float side = abs(uv.x * 2.0 - 1.0); vec3 c; float a;
	vec3 L = mix(vec3(0.62, 0.74, 1.0), mix(g_sun_col.rgb, vec3(1.0), 0.45), 1.0 - 0.45 * g_night);
	if (uv.y > 1.5) {                       // spray that stands on the crest, painted like every splash
		vec3 m = texture(shapes, vec3(uv.x * 2.6 - t * 0.25, clamp(uv.y - 2.0, 0.01, 0.985), 10.0)).rgb;
		c = mix(vec3(0.36, 0.80, 0.94), vec3(1.0), smoothstep(0.15, 0.6, m.g)); a = m.r * smoothstep(1.0, 0.86, side) * smoothstep(0.0, 0.25, grow) * smoothstep(0.0, 0.4, fade);
	} else {
		float n = texture(noise, vec2(uv.x * 1.7, uv.y * 0.9 - t * 0.55)).g;
		float n2 = texture(noise, vec2(uv.x * 4.6 + 0.3, uv.y * 1.8 - t * 0.9)).b;
		float front = smoothstep(0.50, 0.44, uv.y);
		float top = mix(1.0 - (uv.y - 0.5) * 2.0, uv.y * 2.1, front);       // 0 at the foot, 1 at the crest, on both sides
		// water: dark at the foot, light shines through the crest
		c = mix(vec3(0.05, 0.27, 0.52), vec3(0.10, 0.58, 0.78), smoothstep(0.02, 0.50, top + (n - 0.5) * 0.25));
		c = mix(c, vec3(0.48, 0.92, 0.92), smoothstep(0.42, 0.98, top + (n - 0.5) * 0.3));
		// currents drawn with a brush, climbing to the crest
		float w = uv.x * 13.0 + (uv.x - 0.5) * 7.0 * (1.0 - top) + sin(uv.y * 7.0 - t * 2.4 + uv.x * 9.0) * 0.34 + (texture(noise, vec2(uv.x * 0.7, uv.y * 0.35 - t * 0.2)).g - 0.5) * 0.8;
		float band = abs(fract(w) - 0.5) * 2.0; float thick = 0.10 + 0.14 * texture(noise, vec2(uv.x * 2.2, uv.y * 0.7 - t * 0.8)).r;
		c = mix(c, vec3(0.03, 0.20, 0.44), smoothstep(1.0 - thick * 2.1, 1.0 - thick * 1.7, band) * 0.45 * smoothstep(0.05, 0.3, top));
		c = mix(c, vec3(0.90, 1.0, 1.0), smoothstep(1.0 - thick, 1.0 - thick * 0.6, band) * smoothstep(0.05, 0.35, top) * 0.95);
		// foam: claws that hang from the lip, tongues that run down the back, a belt at the foot
		float claw = 0.34 + 0.16 * texture(noise, vec2(uv.x * 2.6, t * 0.25)).r + 0.07 * sin(uv.x * 70.0 + n * 9.0);
		float tongue = 0.60 + 0.17 * texture(noise, vec2(uv.x * 3.1 + 0.4, t * 0.18)).r + 0.05 * sin(uv.x * 48.0 + n * 7.0);
		float foam = smoothstep(claw - 0.015, claw + 0.015, uv.y) * smoothstep(tongue + 0.015, tongue - 0.015, uv.y);
		float shade = foam * smoothstep(0.05, 0.0, min(uv.y - claw, tongue - uv.y));
		foam = max(foam, smoothstep(0.10 + 0.06 * n2, 0.05, uv.y)); foam = max(foam, smoothstep(0.91, 0.95, uv.y + 0.05 * n2)); foam = max(foam, smoothstep(0.93 - 0.10 * n2, 0.99, side));
		vec3 fo = mix(vec3(0.74, 0.92, 0.99), vec3(1.0), smoothstep(0.35, 0.60, n2 + 0.2)); fo = mix(fo, vec3(0.52, 0.82, 0.95), shade * 0.8);
		c = mix(c, fo, foam);
		a = mix(0.93, 1.0, foam) * smoothstep(0.0, 0.03, uv.y) * smoothstep(1.0, 0.96, uv.y) * smoothstep(1.0, 0.97, side);
		a *= smoothstep(0.0, 0.12, fade * 1.15 - n2 * 0.9 + 0.02);          // breaks up into drops when it is spent
	}
	ALBEDO = fog_only(c * L, wp, CAMERA_POSITION_WORLD) * a; ALPHA = a;
}
