// Clear ice grown into blades. UV = metres from the middle of the facet and above its foot, COLOR * 1.25 = (number of the facet, its width here in metres, how open it lies), COLOR.a = baked sun, UV2.y below zero = open sky above
uniform vec3 pale : source_color = vec3(0.93, 0.98, 1.0);
uniform vec3 mid : source_color = vec3(0.47, 0.78, 0.97);
uniform vec3 deep : source_color = vec3(0.12, 0.38, 0.78);
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
varying vec3 wp;
varying vec3 wn;
varying float open_sky;

void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = normalize(mat3(MODEL_MATRIX) * NORMAL); open_sky = max(-UV2.y, 0.0);
}

// colour, and how much of it stands before what lies behind
vec4 crystal(vec2 uv, vec4 c_, vec3 cam) {
	vec3 k = c_.rgb * 1.25; vec3 n = normalize(wn); vec3 v = normalize(cam - wp); float f = clamp(dot(n, v), 0.0, 1.0);
	float e = 0.5 * k.g - abs(uv.x); float edge = clamp(k.g * 0.075, 0.012, 0.040);          // distance to the next edge
	vec3 t = normalize(cross(vec3(0.0, 1.0, 0.0), n) + vec3(0.0001, 0.0, 0.0)); vec2 s = vec2(dot(v, t), v.y) / max(f, 0.35);          // what is inside slides as one walks by
	vec2 q = vec2(uv.x * 0.34 + k.r * 7.3, uv.y * 0.22 + k.r * 3.1) - s * 0.045;
	float a = mix(0.47, texture(noise, q * 0.46).r, 1.25); float b = texture(noise, q * 1.9 + 0.31).r;
	float l = dot(n, normalize(vec3(g_sun_dir.x, 0.55, g_sun_dir.z))) * 0.5 + 0.5;
	float tone = l * 0.46 + k.r * 0.32 + (a - 0.44) * 1.05 + smoothstep(0.2, 3.6, uv.y) * 0.24 - 0.03;
	vec3 c = mix(deep, mid, smoothstep(0.14, 0.50, tone)); c = mix(c, pale, smoothstep(0.56, 0.86, tone) * 0.80);
	float pl = fract(uv.x * 0.9 + uv.y * 0.42 + a * 0.8 + k.r * 5.0 - s.x * 0.10); c = mix(c, pale, smoothstep(0.50, 0.53, pl) * smoothstep(0.92, 0.53, pl) * 0.30);          // a plane inside that catches the light
	float crack = smoothstep(0.016, 0.004, abs(b - 0.47)); c = mix(c, pale, crack * 0.40);
	float ed = smoothstep(edge, edge * 0.4, e); c = mix(c, vec3(0.97, 0.99, 1.0), ed * 0.88);
	float rim = pow(1.0 - f, 3.0); c = mix(c, pale, rim * 0.55);
	float foot = smoothstep(0.46, 0.08, uv.y + (a - 0.44) * 0.9); c = mix(c, vec3(0.94, 0.97, 1.0), foot * 0.85);
	float top = smoothstep(0.42, 0.62, n.y * open_sky + (b - 0.5) * 0.3); c = mix(c, vec3(0.95, 0.97, 1.0), top);
	float sun = smoothstep(0.25, 0.75, c_.a) * (0.50 + 0.50 * smoothstep(-0.15, 0.35, dot(n, g_sun_dir)));
	vec3 day = mix(g_shade_col.rgb * 0.86 + g_amb_col.rgb * 0.42, g_sun_col.rgb * 1.02, sun);
	vec3 col = c * day * mix(0.74, 1.0, k.b);
	col += mix(mid, pale, tone) * g_sun_col.rgb * smoothstep(0.25, 0.75, c_.a) * pow(clamp(-dot(v, g_sun_dir) * 0.5 + 0.5, 0.0, 1.0), 4.0) * 0.16;          // light that comes through from behind
	col += mix(deep, mid, 0.55) * g_night * 0.20 * (1.0 - foot);
	col += c * fx_light(wp, n) * 1.5;
	return vec4(col, clamp(0.26 + ed * 0.60 + rim * 0.45 + crack * 0.22 + foot * 0.70 + top * 0.7 + smoothstep(0.55, 0.95, tone) * 0.20, 0.0, 0.97));
}
