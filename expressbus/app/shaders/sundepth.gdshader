shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
#include "cabin_common.gdshaderinc"
varying float z;
void vertex() { vec4 q = cab_sunm * vec4(VERTEX, 1.0); z = q.z; POSITION = vec4(q.xy * 2.0 - 1.0, 1.0 - 2.0 * q.z, 1.0); }
vec3 inv(vec3 c) { return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c)); }
void fragment() { float e = clamp(z, 0.0, 0.99999) * 255.0; float i = floor(e); ALBEDO = inv(vec3(i / 255.0, floor((e - i) * 255.0 + 0.5) / 255.0, 0.0)); }
