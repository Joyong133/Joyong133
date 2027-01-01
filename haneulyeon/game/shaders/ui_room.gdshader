shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled, depth_draw_opaque;
// The night around the menus: old round star chart, milky way, a sea of clouds below, the colour of an element at the horizon
uniform sampler2D chart : filter_linear_mipmap_anisotropic, repeat_disable;     // R lines, G stars, B milky way
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform vec4 tint = vec4(0.3, 0.55, 0.9, 1.0);
uniform vec3 mid = vec3(0.0, 0.1, -1.0);       // where the middle of the chart hangs
uniform float clock = 0.0;
varying vec3 d0;
void vertex() { d0 = VERTEX; }
void fragment() {
	vec3 d = normalize(d0); float y = d.y;
	vec3 c = mix(vec3(0.045, 0.065, 0.155) + tint.rgb * 0.20, vec3(0.010, 0.016, 0.055), smoothstep(-0.15, 0.75, y));
	c += tint.rgb * 0.20 * exp(-pow((y + 0.05) * 5.0, 2.0));
	vec3 f = normalize(mid); vec3 r = normalize(cross(f, vec3(0.0, 1.0, 0.0))); vec3 u = cross(r, f); float z = dot(d, f);
	vec2 p = vec2(dot(d, r), dot(d, u)) / max(z, 0.05) * 0.60; float a = clock * 0.006; p = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))) * p;
	float in_ = step(0.05, z) * smoothstep(0.500, 0.492, length(p));
	vec3 t = textureGrad(chart, p + 0.5, dFdx(p), dFdy(p)).rgb * in_;
	c += tint.rgb * t.b * 0.30 + vec3(0.12, 0.14, 0.22) * t.b;
	c += vec3(0.95, 0.80, 0.52) * t.r * 0.38;
	c += (vec3(1.0, 0.97, 0.90) + tint.rgb * 0.2) * t.g * (0.75 + 0.25 * sin(clock * 1.7 + p.x * 90.0 + p.y * 70.0));
	// loose stars beside the chart
	vec2 s = vec2(atan(d.x, d.z) * 1.9, y * 3.4); vec2 sf = fract(s); float st = textureGrad(chart, sf, dFdx(s), dFdy(s)).g; c += vec3(0.9, 0.95, 1.0) * st * (1.0 - in_) * smoothstep(-0.05, 0.25, y) * 0.8;
	// clouds underfoot
	if (y < 0.02) {
		vec2 q = d.xz / (0.10 - y) * 0.16 + vec2(clock * 0.004, 0.0); float n = texture(noise, q).a * 0.62 + texture(noise, q * 2.7 + 0.3).b * 0.38; float n2 = texture(noise, q + vec2(-0.02, 0.025)).a * 0.62 + texture(noise, q * 2.7 + 0.3 + vec2(-0.05, 0.06)).b * 0.38;
		float l = clamp((n - n2) * 4.0 + 0.45, 0.0, 1.0); vec3 k = mix(vec3(0.05, 0.075, 0.17) + tint.rgb * 0.10, vec3(0.30, 0.36, 0.56) + tint.rgb * 0.34, l * (0.45 + n * 0.55));
		c = mix(c, k, smoothstep(0.02, -0.16, y) * smoothstep(0.24, 0.52, n + smoothstep(-0.05, -0.55, y) * 0.35));
	}
	ALBEDO = c;
}
