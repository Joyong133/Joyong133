// All GLSL. Common blocks are prepended by the World when programs are built.
#pragma once

static const char* GLSL_FRAME = R"(
layout(std140) uniform Frame {
    mat4 uVP[2];
    vec4 uEye[2];
    mat4 uShadowM;
    vec4 uSunDir;   // w = direct shadow strength
    vec4 uSunCol;
    vec4 uSkyAmb;
    vec4 uGndAmb;
    vec4 uHorizon;  // w = cloud cover
    vec4 uFog;      // density, height falloff, max, sky mip
    vec4 uWx;       // rain, snow cover, wet, wind
    vec4 uTime;     // time, skyMix, night, city lights
    vec4 uLm[4];
    vec4 uPL[3];    // xyz, radius
    vec4 uPLc[3];
    vec4 uSeason;   // rgb tint, amount
    vec4 uMisc;     // exposure, leaf density, probe scale, flash
};
#define T uTime.x
float hash1(float n) { return fract(sin(n) * 43758.5453); }
float hash2(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
vec3 hash3(float n) { return fract(sin(vec3(n, n + 1.7, n + 3.1)) * vec3(43758.5453, 22578.1459, 19642.3490)); }
float vnoise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
    return mix(mix(hash2(i), hash2(i + vec2(1, 0)), f.x), mix(hash2(i + vec2(0, 1)), hash2(i + vec2(1, 1)), f.x), f.y); }
float hash3f(vec3 p) { p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
float vnoise3(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
    return mix(mix(mix(hash3f(i), hash3f(i + vec3(1,0,0)), f.x), mix(hash3f(i + vec3(0,1,0)), hash3f(i + vec3(1,1,0)), f.x), f.y),
               mix(mix(hash3f(i + vec3(0,0,1)), hash3f(i + vec3(1,0,1)), f.x), mix(hash3f(i + vec3(0,1,1)), hash3f(i + vec3(1,1,1)), f.x), f.y), f.z); }
)";

static const char* GLSL_OUT = R"(
layout(location = 0) out vec4 oColor;
vec3 tonemap(vec3 c) {
    c *= uMisc.x;
    return clamp((c * (2.51 * c + .03)) / (c * (2.43 * c + .59) + .14), 0., 1.);
}
vec3 finish(vec3 c) {
    c = tonemap(max(c, vec3(0)));
    // tiny dither keeps dark gradients free of banding
    float n = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) - .5;
    return max(c + n * (.0012 + sqrt(c) * .006), vec3(0));
}
)";

static const char* GLSL_LIGHT = R"(
uniform samplerCube uSkyA, uSkyB, uProbe;
uniform sampler2DShadow uShadow;
vec3 skyLod(vec3 d, float l) { return mix(textureLod(uSkyA, d, l).rgb, textureLod(uSkyB, d, l).rgb, uTime.y); }
float shadowAt(vec3 wp, float ndl) {
    vec4 s = uShadowM * vec4(wp, 1.);
    vec3 c = s.xyz * .5 + .5;
    if (any(lessThan(c, vec3(.002))) || any(greaterThan(c, vec3(.998)))) return 1.;
    c.z -= .0006 + .0016 * (1. - ndl);
    float o = 1.2 / 2048.;
    float v = texture(uShadow, c + vec3(-o, -o * .4, 0)) + texture(uShadow, c + vec3(o * .4, -o, 0)) + texture(uShadow, c + vec3(o, o * .4, 0)) + texture(uShadow, c + vec3(-o * .4, o, 0));
    return mix(1., v * .25, uSunDir.w);
}
vec3 applyFog(vec3 c, vec3 wp, vec3 eye) {
    vec3 d = wp - eye;
    float dist = length(d);
    d /= dist;
    float hf = uFog.y;
    float dens = uFog.x * exp(-max(min(eye.y, wp.y), -20.) * hf);
    float a = min(1. - exp(-dist * dens), uFog.z);
    vec3 fc = mix(uHorizon.rgb, skyLod(normalize(vec3(d.x, max(d.y, .03), d.z)), 5.), .75);
    return mix(c, fc, a);
}
vec3 envBRDF(vec3 f0, float r, float ndv) {
    vec4 q = r * vec4(-1., -.0275, -.572, .022) + vec4(1., .0425, 1.04, -.04);
    float a = min(q.x * q.x, exp2(-9.28 * ndv)) * q.x + q.y;
    vec2 ab = vec2(-1.04, 1.04) * a + q.zw;
    return f0 * ab.x + ab.y;
}
float ggx(float ndh, float r) { float a = r * r; a *= a; float d = ndh * ndh * (a - 1.) + 1.; return a / (3.1416 * d * d); }
)";

// ---- standard surface ---------------------------------------------------------------
static const char* STD_VS = R"(
layout(location = 0) in vec3 aPos;
layout(location = 1) in vec4 aNrm;
layout(location = 2) in vec4 aTan;
layout(location = 3) in vec2 aUV;
layout(location = 4) in vec2 aUV1;
layout(location = 5) in vec4 aCol;
#ifdef INST
layout(location = 6) in vec4 aI0;  // pos, scale
layout(location = 7) in vec4 aI1;  // yaw, tint, random, sway
#endif
uniform mat4 uM;
uniform vec4 uUVx;
out vec3 vW, vN, vV;
out vec4 vT;
out vec2 vUV, vUV1;
out vec4 vC;
#ifdef INST
flat out vec2 vI;
#endif
#ifdef DEPTH
uniform mat4 uLightVP;
#endif
void main() {
    vec3 p = aPos, n = aNrm.xyz, t = aTan.xyz;
#ifdef INST
    float cy = cos(aI1.x), sy = sin(aI1.x);
    mat3 R = mat3(cy, 0., -sy, 0., 1., 0., sy, 0., cy);
    p = R * p * aI0.w + aI0.xyz; n = R * n; t = R * t;
    vI = aI1.yz;
#endif
    vec4 w = uM * vec4(p, 1.);
    n = mat3(uM) * n; t = mat3(uM) * t;
#ifdef LEAF
    float k = aNrm.w * .5 + .5;  // sway weight stored in normal.w
    float g = uWx.w;
    float ph = w.x * .35 + w.z * .27;
    float gust = .55 + .45 * sin(T * .6 + ph * .5);
    w.x += k * g * gust * (.10 * sin(T * 1.3 + ph) + .025 * sin(T * 4.1 + w.y * 3. + ph * 5.));
    w.z += k * g * gust * (.07 * sin(T * 1.1 + ph * 1.3 + 1.) + .02 * cos(T * 3.7 + w.x * 4.));
    w.y += k * g * .015 * sin(T * 3.1 + ph * 7.);
#endif
    vW = w.xyz; vN = n; vT = vec4(t, aTan.w < 0. ? -1. : 1.);
    vUV = aUV * uUVx.xy + uUVx.zw; vUV1 = aUV1; vC = aCol;
#ifdef DEPTH
    gl_Position = uLightVP * w;
#else
    vV = uEye[VIEW].xyz - w.xyz;
    gl_Position = uVP[VIEW] * w;
#endif
}
)";

static const char* DEPTH_FS = R"(
in vec2 vUV; in vec4 vC;
uniform sampler2D uBase;
uniform float uCut;
void main() {
#ifdef LEAF
    if (texture(uBase, vUV).a < uCut) discard;
#endif
}
)";

static const char* STD_FS = R"(
in vec3 vW, vN, vV;
in vec4 vT;
in vec2 vUV, vUV1;
in vec4 vC;
#ifdef INST
flat in vec2 vI;
#endif
uniform sampler2D uBase, uNrm, uArm, uExtra;
uniform sampler2D uL0, uL1, uL2, uL3;
uniform vec4 uColor;
uniform vec4 uRM;    // rough, metal, emissive, normalScale
uniform vec4 uMode;  // outdoor, leafSeason, cut, texScale2
vec3 lmd(sampler2D s) { vec3 v = texture(s, vUV1).rgb; return v * v * 4.; }
void main() {
    vec4 b = texture(uBase, vUV);
#ifdef LEAF
    float cut = uMode.z;
    #ifdef INST
    if (uMode.y > .5) cut = mix(cut, 1.1, step(uMisc.y, vI.y));
    #else
    if (uMode.y > .5) cut = mix(cut, 1.1, step(uMisc.y, vC.b));   // trees: per-leaf random in blue
    #endif
    // keep coverage stable with distance, then hand smooth edges to MSAA
    float a = (b.a - cut) / max(fwidth(b.a), 1e-3) + .5;
    if (a < .1) discard;
#endif
    vec3 alb = b.rgb * uColor.rgb;
    vec3 N = normalize(vN);
#ifdef LEAF
    if (!gl_FrontFacing) N = -N;
#endif
    vec3 arm = texture(uArm, vUV).rgb;
    vec3 nm = texture(uNrm, vUV).xyz * 2. - 1.;
#ifdef TERR
    // three layers blended by vertex colour: base litter, moss/grass, trail
    vec2 uv2 = vUV * .83 + .37;
    vec3 g = texture(uExtra, uv2).rgb, m = texture(uL0, vUV * 1.13).rgb;
    float n0 = vnoise(vW.xz * .9) * .6 + vnoise(vW.xz * 3.1) * .4;
    float wg = smoothstep(.25, .75, vC.r + (n0 - .5) * .7 + (dot(alb, vec3(.33)) - .15));
    float wm = smoothstep(.3, .7, vC.g + (n0 - .5) * .5);
    alb = mix(alb, g, wg); alb = mix(alb, m, wm);
    alb *= .8 + .4 * vnoise(vW.xz * .23);
    alb = mix(alb, dot(alb, vec3(.4, .5, .1)) * uSeason.rgb * 1.6, uSeason.a * .45 * (1. - wm));
    float ao = vC.a;
#else
#ifdef LEAF
    alb *= vC.r;
#else
    alb *= vC.rgb;
#endif
    float ao = vC.a * arm.r;
#endif
#ifdef LEAF
    if (uMode.y > .5) {
        float l = dot(alb, vec3(.35, .55, .1));
        vec3 tint = uSeason.rgb;
        #ifdef INST
        tint = mix(tint, tint * vec3(1.25, .8, .7), vI.y);
        #else
        tint = mix(tint, tint * vec3(1.2, .72, .7), vC.b);
        #endif
        alb = mix(alb, l * tint * 2.4, uSeason.a);
    }
    #ifdef INST
    alb *= .8 + .4 * vI.x;
    #endif
#endif
    vec3 Tn = normalize(vT.xyz), B = cross(N, Tn) * vT.w;
    nm.xy *= uRM.w;
    N = normalize(Tn * nm.x + B * nm.y + N * nm.z);
    float rough = clamp(uRM.x * arm.g, .04, 1.), metal = uRM.y * arm.b;
    if (uMode.x > .5) {
        float up = clamp(N.y, 0., 1.);
#ifndef LEAF
        float puddle = smoothstep(.45, .7, vnoise(vW.xz * 1.1)) * smoothstep(.85, .99, up);
        float wet = uWx.z * ao;
        alb *= 1. - .42 * wet;
        rough = mix(rough, mix(.32, .06, puddle), wet * (.45 + .55 * up));
#endif
        float sn = uWx.y * smoothstep(.25, .75, up + (vnoise(vW.xz * 5.) - .5) * .5 + uWx.y * .15 - .1) * smoothstep(.15, .5, ao);
        alb = mix(alb, vec3(.82, .87, .94), sn);
        rough = mix(rough, .75, sn);
        metal *= 1. - sn;
    }
    vec3 V = normalize(vV);
    float ndv = clamp(dot(N, V), .001, 1.);
    vec3 L = uSunDir.xyz;
    float ndl = dot(N, L);
    float sh = 1.;
    if (uSunCol.w > .5) sh = shadowAt(vW + normalize(vN) * .015, clamp(ndl, 0., 1.));
#ifdef LM
    vec3 dif = lmd(uL0) * uLm[0].rgb + lmd(uL1) * uLm[1].rgb + lmd(uL2) * uLm[2].rgb + lmd(uL3) * uLm[3].rgb;
    dif *= vC.a;
    float occ = clamp(dot(dif, vec3(.6)) + .1, 0., 1.) * arm.r;
#else
    vec3 dif = mix(uGndAmb.rgb, uSkyAmb.rgb, N.y * .5 + .5) * ao;
    float occ = ao;
#endif
    vec3 sun = uSunCol.rgb * sh;
#ifdef LEAF
    dif += sun * (clamp(ndl * .7 + .3, 0., 1.) + pow(clamp(dot(-V, L), 0., 1.), 4.) * 1.2) * mix(.5, 1., ao);
#else
    dif += sun * max(ndl, 0.);
#endif
    vec3 f0 = mix(vec3(.04), alb, metal);
    vec3 H = normalize(L + V);
    vec3 spec = sun * max(ndl, 0.) * min(ggx(max(dot(N, H), 0.), max(rough, .12)), 40.) * .25 * (f0 + (1. - f0) * pow(1. - max(dot(H, V), 0.), 5.));
    for (int i = 0; i < 3; i++) {
        vec3 d = uPL[i].xyz - vW;
        float r2 = dot(d, d), w = clamp(1. - r2 / (uPL[i].w * uPL[i].w), 0., 1.);
        d *= inversesqrt(r2 + 1e-4);
        dif += uPLc[i].rgb * clamp(dot(N, d) * .8 + .2, 0., 1.) * w * w / (r2 + .35);
    }
    vec3 R = reflect(-V, N);
    vec3 env = textureLod(uProbe, R, rough * 7.).rgb * uMisc.z;
#ifdef LEAF
    env *= .35;
#endif
    vec3 c = alb * (1. - metal) * dif + env * envBRDF(f0, rough, ndv) * occ + spec;
    c += uRM.z * b.rgb * uColor.rgb * vC.rgb;
    c = applyFog(c, vW, vW + vV);
    oColor = vec4(finish(c), 1.);
#ifdef LEAF
    oColor.a = clamp(a, 0., 1.);
#endif
#ifdef GLASS
    float fr = .03 + .97 * pow(1. - ndv, 5.);
    oColor = vec4(finish(env * fr * uColor.a * 2.5 + spec), clamp(fr * .9 + .03, 0., 1.));
#endif
}
)";

// ---- sky ----------------------------------------------------------------------------
static const char* QUAD_VS = R"(
out vec2 vP;
void main() { vP = vec2(gl_VertexID == 1 ? 3. : -1., gl_VertexID == 2 ? 3. : -1.); gl_Position = vec4(vP, 0., 1.); }
)";

static const char* SKYGEN_FS = R"(
in vec2 vP;
layout(location = 0) out vec4 oC;
uniform mat4 uFace;
uniform vec3 kZen, kHor, kGnd, kSunC, kSunD, kCloudL, kCloudD;
uniform vec4 kP;   // cover, night, cloudTime, milkyway
uniform vec4 kQ;   // overcast, city glow, -, -
float h2(vec2 p) { vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float h3(vec3 p) { p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * f * (f * (f * 6. - 15.) + 10.);
    return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }
float n3(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f);
    return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y),
               mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z); }
float fbm(vec2 p) { float s = 0., a = .5; for (int i = 0; i < 6; i++) { s += a * n2(p); p = mat2(1.6, 1.2, -1.2, 1.6) * p + 7.1; a *= .5; } return s; }
float fbm3(vec3 p) { float s = 0., a = .5; for (int i = 0; i < 6; i++) { s += a * n3(p); p = p * 2.03 + 11.7; a *= .5; } return s; }
#ifdef NEBULA
uniform vec3 nA, nB, nC;
void main() {
    vec3 d = normalize(mat3(uFace) * vec3(vP, -1.));
    vec3 q = d * 2.1 + 3.7;
    vec3 w = vec3(fbm3(q), fbm3(q + 5.2), fbm3(q + 9.4));
    float f = fbm3(d * 2.6 + w * 1.9);
    float g = fbm3(d * 5.0 + w * 2.6 + 20.);
    vec3 band = normalize(vec3(.35, .86, .30));
    float b = exp(-pow(dot(d, band) * 2.4, 2.));
    float dust = smoothstep(.42, .72, fbm3(d * 4.2 + w));
    float neb = pow(smoothstep(.34, .86, f), 1.6) * (.30 + .9 * b);
    vec3 c = mix(nA, nB, smoothstep(.35, .65, g)) * neb;
    c += nC * pow(smoothstep(.48, .92, g + f * .25), 2.2) * b * 1.0;
    c *= 1. - .75 * dust * b;
    c = c * .62 + vec3(.30, .34, .50) * .035 * b * (1. - dust);   // unresolved star haze; real stars are drawn as points
    c += vec3(.0018, .0022, .0045) + nA * .010 * b;
    oC = vec4(c, 1.);
}
#else
void main() {
    vec3 d = normalize(mat3(uFace) * vec3(vP, -1.));
    float y = d.y, sd = max(dot(d, kSunD), 0.);
    float hz = exp(-max(y, 0.) * 5.0);
    vec3 c = mix(kZen, kHor, hz * (.75 + .25 * sd));
    c = mix(c, kHor * 1.08, exp(-max(y, 0.) * 22.) * .6);
    float low = exp(-max(kSunD.y, 0.) * 5.);
    c += kSunC * (pow(sd, 6.) * .06 * (1. + low) + pow(sd, 48.) * .14 * (1. + low)) * (1. - kQ.x * .85);
    if (y > -.02) {
        // milky way
        if (kP.w > .01) {
            float b = exp(-pow(dot(d, normalize(vec3(.55, .42, -.72))) * 3.2, 2.));
            float f = fbm3(d * 5.) ;
            c += vec3(.55, .62, .95) * (b * pow(f, 2.2) * .16) * kP.w * smoothstep(.0, .35, y);
        }
        vec2 p = d.xz / (max(y, 0.) + .14);
        float t = kP.z;
        float cv = kP.x;
        // broad cumulus / stratus layer
        vec2 q = p * .85 + vec2(t * .010, t * .004);
        float wr = fbm(q * 1.7 + 3.);
        float dn = fbm(q + wr * .55);
        float th = mix(.70, .22, cv);
        float a = smoothstep(th, th + mix(.16, .34, cv), dn);
        float dn2 = fbm(q + wr * .55 + kSunD.xz * .10 + .015);
        float lit = clamp(.62 + (dn - dn2) * 5. , 0., 1.);
        lit = mix(lit, .5 + .35 * (1. - dn), kQ.x);
        vec3 cc = mix(kCloudD, kCloudL, lit * (1. - .55 * smoothstep(th + .1, 1.0, dn)));
        cc += kSunC * pow(sd, 10.) * .22 * (1. - a * .7) * (1. - kQ.x);
        float fade = smoothstep(-.01, .16, y);
        c = mix(c, mix(kHor, cc, .35 + .65 * fade), a * fade * .96);
        // high cirrus
        float ci = fbm(vec2(p.x * .5 + p.y * .25, p.y * 2.1) * .8 + vec2(t * .006, 9.));
        c = mix(c, kCloudL * 1.02, smoothstep(.5, .85, ci) * .32 * fade * (1. - a) * (1. - kQ.x));
    }
    c += vec3(1., .62, .34) * kQ.y * exp(-max(y, 0.) * 4.5);
    c = mix(c, kGnd, smoothstep(.0, -.12, y));
    oC = vec4(c, 1.);
}
#endif
)";

static const char* SKY_VS = R"(
layout(location = 0) in vec3 aPos;
out vec3 vD;
void main() { vD = aPos; vec4 p = uVP[VIEW] * vec4(aPos * 900. + uEye[VIEW].xyz, 1.); gl_Position = vec4(p.xy, p.w * .999999, p.w); }
)";
static const char* SKY_FS = R"(
in vec3 vD;
uniform vec4 uDisc;   // sun/moon dir, size
uniform vec4 uDiscC;  // colour, 1 = moon
uniform vec4 uBow;    // rainbow centre, strength
void main() {
    vec3 d = normalize(vD);
    vec3 c = skyLod(d, 0.);
    float k = dot(d, uDisc.xyz);
    if (k > .9 && uDiscC.w >= 0.) {
        vec3 x = normalize(cross(vec3(0, 1, 0), uDisc.xyz)), y = cross(uDisc.xyz, x);
        vec2 q = vec2(dot(d, x), dot(d, y)) / uDisc.w;
        float r = length(q);
        float m = 1. - smoothstep(.95, 1.03, r);
        if (uDiscC.w > .5) {
            float cr = vnoise(q * 2.4 + 5.) * .5 + vnoise(q * 5.3) * .3 + vnoise(q * 12.) * .2;
            c = mix(c, uDiscC.rgb * (.55 + .6 * smoothstep(.3, .62, cr)) * (1. - .25 * r * r), m);
            c += uDiscC.rgb * .06 * exp(-r * .7);
        } else c += uDiscC.rgb * (m * 8. + .5 * exp(-r * 1.1));
    }
    if (uBow.w > 0.) {
        float a = acos(clamp(dot(d, uBow.xyz), -1., 1.)) * 57.2958;
        float t = (a - 39.6) / 2.6, u = (54.5 - a) / 4.2;          // bright inner bow, faint reversed outer one
        vec3 ph = vec3(.88, .50, .14), w = vec3(.20, .19, .17);
        vec3 b = exp(-pow((vec3(t) - ph) / w, vec3(2.))) + .28 * exp(-pow((vec3(u) - ph) / w, vec3(2.)));
        float hz = smoothstep(-.02, .10, d.y);
        c += (b * vec3(.55, .46, .60) + .05 * smoothstep(41., 34., a)) * uBow.w * hz;
    }
    c += vec3(.62, .68, 1.) * uMisc.w * (.5 + .5 * vnoise3(d * 3.));
    oColor = vec4(finish(c), 1.);
}
)";

static const char* STAR_VS = R"(
layout(location = 0) in vec4 aS;  // dir, magnitude
layout(location = 1) in vec4 aCs; // colour, phase
uniform vec4 uStar;               // intensity, twinkle, size, horizonFade
out vec3 vC;
void main() {
    vec4 p = uVP[VIEW] * vec4(aS.xyz * 880. + uEye[VIEW].xyz, 1.);
    gl_Position = vec4(p.xy, p.w * .99999, p.w);
    float tw = 1. - uStar.y * (.5 + .5 * sin(T * (1.5 + aCs.w * 3.) + aCs.w * 60.));
    float f = mix(1., smoothstep(.02, .3, aS.y), uStar.w);
    float s = uStar.z * (1.6 + aS.w * 3.4);
    gl_PointSize = s;
    vC = aCs.rgb * uStar.x * tw * f * (.12 + aS.w * aS.w * 1.9);
}
)";
static const char* STAR_FS = R"(
in vec3 vC;
void main() {
    vec2 q = gl_PointCoord * 2. - 1.;
    float r = dot(q, q);
    float a = exp(-r * 3.2) * (1. - smoothstep(.75, 1., r));
    oColor = vec4(tonemap(vC * a), 0.);
}
)";

static const char* AURORA_VS = R"(
layout(location = 0) in vec3 aPos;  // u along, v height, ribbon
out vec3 vU; out vec3 vD;
void main() {
    float r = aPos.z, u = aPos.x, v = aPos.y;
    float ang = mix(-1.35, 1.35, u) + r * .25 - .15;
    float t = T * .035;
    float wob = sin(u * 9. + t * 3. + r * 2.) * 26. + sin(u * 23. - t * 5. + r) * 9.;
    float rad = 330. + r * 85. + wob;
    float base = 95. + r * 22. + sin(u * 6. + t * 2.) * 14.;
    vec3 p = vec3(sin(ang) * rad, base + v * (120. + 34. * sin(u * 13. + t * 4. + r * 5.)), -cos(ang) * rad);
    p.x += v * 26.;
    vU = aPos; vD = p;
    vec4 c = uVP[VIEW] * vec4(p + vec3(uEye[VIEW].x, 0., uEye[VIEW].z), 1.);
    gl_Position = c;
}
)";
static const char* AURORA_FS = R"(
in vec3 vU; in vec3 vD;
uniform float uAur;
void main() {
    float u = vU.x, v = vU.y, r = vU.z;
    float ray = vnoise(vec2(u * 95. + r * 17. + T * .12, T * .10 + v * .6)) * .65 + vnoise(vec2(u * 260. - T * .2, r * 9.)) * .35;
    float big = smoothstep(.25, .75, vnoise(vec2(u * 7. - T * .045, r * 5. + T * .03)));
    float a = pow(1. - v, 1.7) * smoothstep(0., .09, v) * (.25 + 1.1 * ray * ray) * big;
    a *= smoothstep(0., .1, u) * smoothstep(1., .9, u);
    vec3 c = mix(vec3(.10, .95, .45), vec3(.45, .22, .95), smoothstep(.18, .85, v + (ray - .5) * .3));
    c = mix(c, vec3(.95, .25, .5), smoothstep(.10, .0, v) * .45);
    oColor = vec4(tonemap(c * a * .62 * uAur), 0.);
}
)";

// ---- billboard trees ------------------------------------------------------------------
static const char* IMP_VS = R"(
layout(location = 0) in vec4 aI0;  // pos, height
layout(location = 1) in vec4 aI1;  // layer, tint, random, aspect(w/h)
uniform float uFlip;
out vec3 vUV; out vec3 vW, vV, vR, vF; out vec2 vI;
flat out float vLeaf;
void main() {
    int i = gl_VertexID;
    vec2 q = vec2((i & 1) == 1 ? 1. : 0., (i & 2) == 2 ? 1. : 0.);
    vec3 c = (uEye[0].xyz + uEye[1].xyz) * .5;
    vec3 f = c - aI0.xyz; f.y = 0.; f = normalize(f);
    vec3 r = vec3(f.z, 0., -f.x);
    float h = aI0.w, w = h * aI1.w;
    float sway = uWx.w * q.y * q.y * h * .006 * sin(T * .9 + aI0.x * .3 + aI0.z * .2);
    vec3 p = aI0.xyz + r * ((q.x - .5) * w + sway);
    p.y += q.y * h - h * .012;
    if (uFlip > .5) p.y = -p.y;
    vUV = vec3(aI1.z > .5 ? 1. - q.x : q.x, 1. - q.y, aI1.x);
    vW = p; vR = aI1.z > .5 ? -r : r; vF = f; vI = aI1.yz;
    vLeaf = aI1.x >= 6. ? 1. : 0.;
    vV = uEye[VIEW].xyz - p;
    gl_Position = uVP[VIEW] * vec4(p, 1.);
}
)";
static const char* IMP_FS = R"(
in vec3 vUV; in vec3 vW, vV, vR, vF; in vec2 vI;
flat in float vLeaf;
uniform sampler2DArray uAlb, uNor;
uniform float uFlip;
void main() {
    if (uFlip > .5 && vW.y > 0.) discard;
    vec4 b = texture(uAlb, vUV);
    float cut = .42;
    if (vLeaf > .5) cut = mix(cut, .8, step(uMisc.y, vI.y) * .9);
    float a = (b.a - cut) / max(fwidth(b.a), 1e-3) + .5;
    if (a < .1) discard;
    vec4 n4 = texture(uNor, vUV);
    vec3 n = n4.xyz * 2. - 1.;
    vec3 N = normalize(vR * n.x + vec3(0, 1, 0) * n.y + vF * n.z);
    vec3 alb = b.rgb * (.50 + .4 * vI.x);
    float l = dot(alb, vec3(.35, .55, .1));
    vec3 tint = mix(uSeason.rgb, uSeason.rgb * vec3(1.25, .8, .7), vI.y);
    alb = mix(alb, l * tint * 2.6, uSeason.a * vLeaf);
    float ao = mix(.35, 1., n4.a);
    alb = mix(alb, vec3(.82, .87, .94), uWx.y * smoothstep(.15, .65, N.y + (n4.a - .5)) * .85);
    vec3 dif = mix(uGndAmb.rgb, uSkyAmb.rgb, N.y * .5 + .5) * ao;
    float ndl = dot(N, uSunDir.xyz);
    vec3 V = normalize(vV);
    dif += uSunCol.rgb * (clamp(ndl * .75 + .25, 0., 1.) + pow(clamp(dot(-V, uSunDir.xyz), 0., 1.), 5.) * .8) * ao * .85;
    for (int i = 0; i < 3; i++) {
        vec3 d = uPL[i].xyz - vW; float r2 = dot(d, d), w = clamp(1. - r2 / (uPL[i].w * uPL[i].w), 0., 1.);
        dif += uPLc[i].rgb * w * w / (r2 + 1.) * .8;
    }
    vec3 c = applyFog(alb * dif, vW, vW + vV);
    oColor = vec4(finish(c), clamp(a, 0., 1.));
}
)";

// ---- water ------------------------------------------------------------------------------
static const char* WATER_VS = R"(
layout(location = 0) in vec3 aPos;
out vec3 vW, vV;
uniform mat4 uM;
void main() { vec4 w = uM * vec4(aPos, 1.); vW = w.xyz; vV = uEye[VIEW].xyz - w.xyz; gl_Position = uVP[VIEW] * w; }
)";
static const char* WATER_FS = R"(
in vec3 vW, vV;
uniform vec4 uWat;   // deep colour, mirrored-geometry mode
uniform vec2 uWave;  // scale, strength
void main() {
    vec2 p = vW.xz * uWave.x;
    float e = .06;
    float t = T * .5;
    #define W(q) (vnoise((q) * .9 + vec2(t, t * .6)) + vnoise((q) * 2.3 - vec2(t * .9, -t * .4)) * .45 + vnoise((q) * 5.1 + vec2(-t, t * 1.3)) * .18)
    float h = W(p);
    vec2 g = vec2(W(p + vec2(e, 0)) - h, W(p + vec2(0, e)) - h) / e;
    if (uWx.x > .01) for (int i = 0; i < 2; i++) {
        vec2 q = vW.xz * (2.2 + float(i) * 1.3) + float(i) * 17.;
        vec2 c = floor(q); vec2 r = hash3(hash2(c) * 97. + float(i)).xy; float ph = fract(T * .9 + r.x * 7.);
        vec2 d = fract(q) - (.3 + .4 * r); float l = length(d);
        g += d / max(l, .01) * sin((l - ph * .42) * 46.) * smoothstep(.09, .0, abs(l - ph * .42)) * (1. - ph) * uWx.x * 1.5;
    }
    float dist = length(vV);
    float s = uWave.y * (.5 + uWx.w * .8) / (1. + dist * .02);
    vec3 N = normalize(vec3(-g.x * s, 1., -g.y * s));
    vec3 V = vV / dist;
    vec3 R = reflect(-V, N); R.y = abs(R.y) + .01;
    float f = .02 + .98 * pow(1. - max(dot(N, V), 0.), 5.);
    vec3 sky = skyLod(R, 1.5);
    vec3 deep = uWat.rgb * (uSkyAmb.rgb * .7 + uSunCol.rgb * .25);
    vec3 c = mix(deep, sky, f);
    c += uSunCol.rgb * pow(max(dot(R, uSunDir.xyz), 0.), 350.) * 9.;
    for (int i = 0; i < 3; i++) {
        vec3 d = uPL[i].xyz - vW; float r2 = dot(d, d);
        c += uPLc[i].rgb * pow(max(dot(R, normalize(d)), 0.), 60.) / (r2 + 2.) * 6. * clamp(1. - r2 / (uPL[i].w * uPL[i].w), 0., 1.);
    }
    float a = 1.;
    if (uWat.w > .5) a = mix(.93, .42, f);   // lets the mirrored trees show at grazing angles
    float ice = smoothstep(.6, 1., uWx.y);
    c = mix(c, (uSkyAmb.rgb + uSunCol.rgb * .4) * (.42 + .2 * vnoise(vW.xz * .8)), ice * .6);
    c = applyFog(c, vW, vW + vV);
    oColor = vec4(finish(c), mix(a, 1., ice * .6));
}
)";

// ---- particles --------------------------------------------------------------------------
// Precipitation wraps around the head so a few thousand quads fill the visible volume.
static const char* WEATHER_VS = R"(
uniform vec4 uKind;   // 0 rain 1 snow 2 petals/leaves 3 dust, amount, count, -
uniform vec4 uKeep;   // indoor box half extents x,z + centre z: no particles inside
uniform vec4 uKeep2;
uniform vec3 uPCol;
out vec2 vQ; out vec4 vC;
void main() {
    float id = float(gl_InstanceID);
    vec3 r = hash3(id * 1.37 + 11.), r2 = hash3(id * 2.11 + 71.);
    vec3 eye = (uEye[0].xyz + uEye[1].xyz) * .5;
    vec2 q = vec2((gl_VertexID & 1) == 1 ? 1. : -1., (gl_VertexID & 2) == 2 ? 1. : -1.);
    vec3 box, v; float sx, sy, al;
    float wn = uWx.w;
    if (uKind.x < .5) { box = vec3(16., 11., 16.); v = vec3(wn * .9, -8.5 - r2.x * 2.5, wn * .4); sx = .0022; sy = .16 + .1 * r2.y; al = .30; }
    else if (uKind.x < 1.5) { box = vec3(15., 9., 15.); v = vec3(wn * .7, -.75 - r2.x * .5, wn * .3); sx = sy = .006 + .007 * r2.y; al = .85; }
    else { box = vec3(16., 7., 16.); v = vec3(.25 + wn * .5, -.42 - r2.x * .3, .15); sx = .016 + .008 * r2.y; sy = sx * .7; al = 1.; }
    vec3 p = r * box + v * T;
    if (uKind.x > .5) p += vec3(sin(T * (.7 + r2.x) + r2.y * 40.), 0., cos(T * (.6 + r2.z) + r2.x * 40.)) * (uKind.x > 1.5 ? .5 : .28);
    p = mod(p - eye + box * .5, box) - box * .5;
    float dist = length(p);
    vec3 w = p + eye;
    vec3 f = -p / max(dist, .01);
    vec3 up = uKind.x < .5 ? -normalize(v) : normalize(vec3(0, 1, 0) - f * f.y);
    vec3 rt = normalize(cross(up, f));
    vec3 o;
    if (uKind.x > 1.5) {
        float a = T * (1. + r2.z * 2.) + r2.x * 30.;
        vec3 A = normalize(vec3(cos(a), .4 * sin(a * 1.3), sin(a))), B = normalize(cross(A, vec3(.3, 1., .2)));
        o = A * q.x * sx + B * q.y * sy;
    } else o = rt * q.x * sx * (1. + dist * .12) + up * q.y * sy;
    bool in_ = abs(w.x - uKeep.x) < uKeep.z && abs(w.z - uKeep.y) < uKeep.w;
    float fade = smoothstep(.45, 1.3, dist) * smoothstep(8., 5.5, dist) * smoothstep(uKeep2.x, uKeep2.x + .3, w.y);
    if (id >= uKind.y * uKind.z || in_ || fade < .01) { gl_Position = vec4(2., 2., 2., 1.); vQ = q; vC = vec4(0); return; }
    vQ = q;
    vC = vec4(uPCol * (uKind.x > 1.5 ? .7 + .6 * r2.y : 1.), al * fade);
    gl_Position = uVP[VIEW] * vec4(w + o, 1.);
}
)";
static const char* WEATHER_FS = R"(
in vec2 vQ; in vec4 vC;
uniform vec4 uKind;
void main() {
    float a;
    if (uKind.x < .5) a = (1. - vQ.x * vQ.x) * (1. - vQ.y * vQ.y);
    else if (uKind.x < 1.5) a = smoothstep(1., .2, dot(vQ, vQ));
    else a = step(vQ.x * vQ.x + vQ.y * vQ.y * (1.6 + vQ.x), 1.);
    a *= vC.a;
    if (a < .01) discard;
    vec3 c = vC.rgb * (uSkyAmb.rgb * .9 + uSunCol.rgb * .35 + .015);
    for (int i = 0; i < 1; i++) c += vC.rgb * uPLc[i].rgb * .02;
    oColor = vec4(finish(c), a);
}
)";

// Generic CPU-driven sprites (sparks, fireworks, drones, meteors, ships' lights...)
static const char* SPRITE_VS = R"(
layout(location = 0) in vec4 aP;   // pos, size
layout(location = 1) in vec4 aC2;  // colour, softness
layout(location = 2) in vec4 aD;   // stretch direction * length, kind
out vec2 vQ; out vec4 vC; flat out float vK;
void main() {
    vec2 q = vec2((gl_VertexID & 1) == 1 ? 1. : -1., (gl_VertexID & 2) == 2 ? 1. : -1.);
    vec3 eye = (uEye[0].xyz + uEye[1].xyz) * .5;
    vec3 f = normalize(eye - aP.xyz);
    vec3 up = vec3(0, 1, 0); float ly = aP.w;
    float L = length(aD.xyz);
    if (L > 1e-5) { up = aD.xyz / L; ly = aP.w + L; }
    vec3 r = normalize(cross(up, f)), u = cross(f, r);
    if (L > 1e-5) u = up;
    vec3 p = aP.xyz + r * q.x * aP.w + u * q.y * ly;
    vQ = q; vC = aC2; vK = aD.w;
    gl_Position = uVP[VIEW] * vec4(p, 1.);
}
)";
static const char* SPRITE_FS = R"(
in vec2 vQ; in vec4 vC; flat in float vK;
void main() {
    float r = dot(vQ, vQ), a;
    if (vK < .5) a = exp(-r * 4.) * (1. - smoothstep(.7, 1., r));                               // glow
    else if (vK < 1.5) a = (1. - vQ.x * vQ.x) * smoothstep(-1., .95, vQ.y) * smoothstep(1., .93, vQ.y); // streak
    else a = exp(-r * 14.) + .14 * exp(-r * 2.5) * (1. - smoothstep(.6, 1., r));                  // star with halo
    oColor = vec4(tonemap(vC.rgb * a), vC.a * a);
}
)";

static const char* FIRE_VS = R"(
uniform vec4 uFire;  // pos, size
out vec2 vQ;
void main() {
    vec2 q = vec2((gl_VertexID & 1) == 1 ? 1. : -1., (gl_VertexID & 2) == 2 ? 1. : 0.);
    vec3 eye = (uEye[0].xyz + uEye[1].xyz) * .5;
    vec3 f = eye - uFire.xyz; f.y = 0.; f = normalize(f);
    float a = float(gl_InstanceID) * 1.05;
    f = vec3(f.x * cos(a) - f.z * sin(a), 0., f.x * sin(a) + f.z * cos(a));
    vec3 r = vec3(f.z, 0., -f.x);
    vQ = q;
    gl_Position = uVP[VIEW] * vec4(uFire.xyz + r * q.x * uFire.w * .75 + vec3(0, q.y * uFire.w * 2.1, 0) , 1.);
}
)";
static const char* FIRE_FS = R"(
in vec2 vQ;
void main() {
    float y = vQ.y, t = T * 1.7;
    float n = vnoise(vec2(vQ.x * 2.6, y * 3.2 - t * 1.6)) * .6 + vnoise(vec2(vQ.x * 6., y * 6.5 - t * 2.9)) * .3 + vnoise(vec2(vQ.x * 13., y * 12. - t * 4.)) * .1;
    float w = mix(.72, .10, pow(y, .8));
    float x = vQ.x + (n - .5) * (.35 + y * .9);
    float a = smoothstep(w, w * .15, abs(x)) * smoothstep(1., .25, y + (n - .5) * .9) * smoothstep(0., .06, y);
    vec3 c = mix(vec3(1.9, .32, .03), vec3(2.6, 1.35, .32), smoothstep(.25, .95, a)) ;
    oColor = vec4(tonemap(c * a * a * .85), 0.);
}
)";
