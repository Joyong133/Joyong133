// City, space, screens and UI shaders.
#pragma once

static const char* BLD_VS = R"(
layout(location = 0) in vec3 aPos;
layout(location = 1) in vec3 aNrm;
layout(location = 2) in vec4 aB0;  // base pos, yaw
layout(location = 3) in vec4 aB1;  // w, h, d, style
layout(location = 4) in vec4 aB2;  // seed, tint rgb-ish (hue, value), crown
uniform vec3 uOff;
out vec3 vW, vN, vV; out vec2 vF; flat out vec4 vS; flat out float vStyle; out float vH;
void main() {
    float c = cos(aB0.w), s = sin(aB0.w);
    mat3 R = mat3(c, 0, -s, 0, 1, 0, s, 0, c);
    vec3 p = aPos * vec3(aB1.x, aB1.y, aB1.z);
    vec3 w = R * p + aB0.xyz + uOff;
    vN = R * aNrm; vW = w; vV = uEye[VIEW].xyz - w;
    float u = abs(aNrm.x) > .5 ? p.z + aB1.z * .5 : p.x + aB1.x * .5;
    vF = vec2(u, p.y + aB0.y); vS = aB2; vStyle = aB1.w; vH = aPos.y;
    if (abs(aNrm.y) > .5) { vF = p.xz; vStyle = -1.; }
    gl_Position = uVP[VIEW] * vec4(w, 1.);
}
)";
static const char* BLD_FS = R"(
in vec3 vW, vN, vV; in vec2 vF; flat in vec4 vS; flat in float vStyle; in float vH;
uniform sampler2DArray uFac, uEmi;
void main() {
    vec3 N = normalize(vN), V = normalize(vV);
    vec3 alb, em = vec3(0); float gloss = 0.;
    float night = uTime.z;
    if (vStyle < -.5) {
        alb = vec3(.24, .25, .26) * (.75 + .4 * vnoise(vF * .35 + vS.x * 9.)) ;
        vec2 g = abs(fract(vF * .11 + vS.x) - .5);
        alb *= .85 + .3 * step(.38, max(g.x, g.y));
        alb = mix(alb, vec3(.8, .85, .92), uWx.y * .9);
    } else {
        const vec2 cell = vec2(3., 3.3);
        vec2 off = floor(vec2(vS.x * 71., vS.x * 37.));
        vec2 wn = vF / cell;
        vec3 uv = vec3((wn.x + off.x) / 8., (wn.y + off.y) / 8., vStyle);
        vec4 f = texture(uFac, vec3(uv.x, 1. - uv.y, uv.z));
        vec4 e = texture(uEmi, vec3(uv.x, 1. - uv.y, uv.z));
        alb = f.rgb * mix(vec3(1.), vS.yzw, .85); gloss = f.a;
        vec2 id = floor(wn + off);
        float far = smoothstep(.35, 1.1, max(fwidth(wn.x), fwidth(wn.y)));
        float on = vStyle > 3.5 ? .40 : .34;
        float h = hash2(id + vS.x * 131.);
        // offices go dark by whole floors, homes window by window
        if (vStyle > 3.5) h = mix(h, hash2(vec2(id.y, vS.x * 77.)), .55);
        float lit = mix(smoothstep(on + .02, on - .02, h) * (.5 + .9 * hash2(id * 1.7 + 3.)), on * .85, far);
        vec3 warm = mix(vec3(1., .70, .40), vec3(.82, .92, 1.), step(.62, hash2(id + 7.3)) * (vStyle > 3.5 ? 1. : .5));
        em = e.rgb * lit * mix(warm, vec3(1., .80, .56), far) * uTime.w * .80;
        float g0 = vF.y;
        // ground floor shops
        if (g0 < 5.) { em += vec3(1., .75, .45) * uTime.w * .8 * step(.25, hash2(vec2(floor(vF.x / 6.), vS.x * 9.))) * smoothstep(5., 4., g0); }
        em += mix(vec3(.9, .55, .3), vec3(.3, .5, 1.), step(.5, vS.x)) * uTime.w * .05 * exp(-max(vW.y - uFog.w * 0. - vF.y + g0, 0.) * .0) * exp(-g0 * .07);
    }
    float ndl = max(dot(N, uSunDir.xyz), 0.);
    float ao = mix(.45, 1., smoothstep(0., 40., vF.y));
    vec3 dif = mix(uGndAmb.rgb, uSkyAmb.rgb, N.y * .5 + .5) * ao + uSunCol.rgb * ndl * .9;
    vec3 c = alb * dif;
    vec3 R = reflect(-V, N);
    float fr = .05 + .95 * pow(1. - max(dot(N, V), 0.), 5.);
    vec3 sky = skyLod(R, 2.5);
    c = mix(c, sky, gloss * mix(.28, 1., fr));
    c += gloss * uSunCol.rgb * pow(max(dot(R, uSunDir.xyz), 0.), 180.) * 5.;
    c *= 1. - .25 * uWx.z;
    c += em;
    oColor = vec4(finish(applyFog(c, vW, vW + vV)), 1.);
}
)";

static const char* GROUND_VS = R"(
layout(location = 0) in vec3 aPos;
uniform vec3 uOff; uniform vec4 uScale;
out vec3 vW, vV; out vec3 vL;
void main() { vec3 p = aPos * uScale.xyz; vL = p; vec3 w = p + uOff; vW = w; vV = uEye[VIEW].xyz - w; gl_Position = uVP[VIEW] * vec4(w, 1.); }
)";
static const char* CITYG_FS = R"(
in vec3 vW, vV; in vec3 vL;
float riverC(float x) { return -660. + 46. * sin(x * .0021 + .6); }
void main() {
    vec2 p = vL.xz;
    float rv = abs(p.y - riverC(p.x));
    vec2 B = vec2(84., 72.), hw = vec2(9., 7.);
    vec2 q = abs(fract(p / B) - .5) * B;          // distance from road centre lines (roads sit on cell borders + half)
    vec2 e = max(fwidth(p), vec2(.02));
    vec2 rd = smoothstep(hw + e, hw - e, q);
    float road = max(rd.x, rd.y);
    float walk = max(smoothstep(hw.x + 4. + e.x, hw.x + 4. - e.x, q.x), smoothstep(hw.y + 3. + e.y, hw.y + 3. - e.y, q.y));
    float n = vnoise(p * .21) * .5 + vnoise(p * .06) * .5;
    vec2 cell = floor(p / B + .0);
    float park = step(.86, hash2(cell + 3.));
    vec3 blk = mix(vec3(.21, .20, .19), vec3(.055, .10, .04), max(park, smoothstep(190., 150., rv))) * (.7 + .6 * n);
    vec3 c = mix(blk, vec3(.30, .29, .28), walk * .8);
    c = mix(c, vec3(.055, .057, .062) * (.85 + .3 * n), road);
    // lane markings fade out before they alias
    float fx = smoothstep(.25, .05, e.x), fy = smoothstep(.25, .05, e.y);
    float inter = rd.x * rd.y;
    c += fx * (1. - inter) * rd.x * .5 * (smoothstep(.16, .10, abs(q.x - .25)) * vec3(.8, .6, .1) + smoothstep(.1, .05, abs(mod(q.x, 3.) - 1.5)) * step(.5, fract(p.y / 9.)) * step(1., q.x));
    c += fy * (1. - inter) * rd.y * .5 * (smoothstep(.16, .10, abs(q.y - .25)) * vec3(.8, .6, .1));
    c = mix(c, vec3(.8, .85, .92), uWx.y * (.85 - .5 * road));
    vec3 dif = uSkyAmb.rgb * .75 + uSunCol.rgb * max(uSunDir.y, 0.) * .6;
    c *= dif * (1. - .35 * uWx.z);
    // pools of street light
    vec2 s1 = vec2(q.x - 10., fract(p.y / 24.) * 24. - 12.), s2 = vec2(fract(p.x / 24.) * 24. - 12., q.y - 8.);
    float pool = exp(-dot(s1, s1) * .012) * walk + exp(-dot(s2, s2) * .012) * walk;
    pool = mix(pool, .32 * walk, smoothstep(4., 14., max(e.x, e.y)));
    c += vec3(1., .66, .34) * pool * uTime.w * .55 * (1. - park * .4) * smoothstep(130., 160., rv);
    vec3 V = normalize(vV);
    float fr = pow(1. - max(V.y, 0.), 4.);
    c += skyLod(reflect(-V, vec3(0, 1, 0)), 4.) * uWx.z * road * (.10 + .6 * fr);
    c += vec3(1., .68, .38) * uTime.w * uWx.z * road * .06;
    // quay road glow
    c += vec3(1., .62, .3) * uTime.w * .35 * smoothstep(9., 0., abs(rv - 138.)) * smoothstep(135., 138., rv);
    if (rv < 128.) discard;
    oColor = vec4(finish(applyFog(c, vW, vW + vV)), 1.);
}
)";
// river reflecting vertical streaks of city light
static const char* RIVER_FS = R"(
in vec3 vW, vV; in vec3 vL;
void main() {
    vec2 p = vL.xz;
    float t = T * .35;
    float d = length(vV);
    vec2 g = vec2(vnoise(p * .22 + t) - .5 + .5 * (vnoise(p * .61 - t) - .5), vnoise(p * .22 - t + 9.) - .5 + .5 * (vnoise(p * .55 + t + 4.) - .5));
    vec3 N = normalize(vec3(g.x * .10, 1., g.y * .10));
    vec3 V = vV / d;
    vec3 R = reflect(-V, N); R.y = abs(R.y) + .02;
    float f = .03 + .97 * pow(1. - max(dot(N, V), 0.), 5.);
    vec3 c = mix(vec3(.018, .035, .04) * (uSkyAmb.rgb + uSunCol.rgb * .3), skyLod(R, 2.), f);
    c += uSunCol.rgb * pow(max(dot(R, uSunDir.xyz), 0.), 260.) * 6.;
    float col = vnoise(vec2(p.x * .045 + g.x * .8, 3.)) ;
    float col2 = hash2(vec2(floor(p.x * .09 + g.x * .7), 5.));
    float far = smoothstep(-560., -780., p.y);
    vec3 tint = mix(vec3(1., .62, .30), mix(vec3(.4, .65, 1.), vec3(1., .35, .5), step(.6, col2)), step(.55, col2));
    c += tint * pow(col, 3.) * (.35 + g.y * .7) * far * uTime.w * 1.1;
    for (int i = 0; i < 3; i++) { vec3 L = uPL[i].xyz - vW; float r2 = dot(L, L); c += uPLc[i].rgb * pow(max(dot(R, L * inversesqrt(r2)), 0.), 22.) / (r2 + 50.) * 1.6; }
    oColor = vec4(finish(applyFog(c, vW, vW + vV)), 1.);
}
)";
static const char* CAR_VS = R"(
layout(location = 0) in vec3 aPos;
layout(location = 1) in vec3 aNrm;
layout(location = 2) in vec4 aK0;  // axis, line, phase, speed
layout(location = 3) in vec4 aK1;  // min, max, hue, type
uniform vec3 uOff; uniform float uGlow;
out vec3 vN; out vec4 vC; out vec2 vQ; out vec3 vW, vV; out float vF;
void main() {
    float L = aK1.y - aK1.x;
    float a = aK1.x + mod(aK0.z * L + aK0.w * T, L);
    float dir = sign(aK0.w);
    vec3 sz = aK1.w > .8 ? vec3(2.4, 3., 10.5) : vec3(1.8, 1.4, 4.4);
    vec3 p = aPos * sz; p.z *= dir; p.x *= dir;
    vec3 n = aNrm; n.z *= dir; n.x *= dir;
    float edge = smoothstep(0., 12., min(a - aK1.x, aK1.y - a));
    p *= edge;
    if (uGlow > .5) {  // light quad: front white beam, rear red
        float fr = aPos.z;                 // -.5 .. .5
        p = vec3(aPos.x * 3.6, .35, (fr > 0. ? .5 + fr * 0. : 0.));
        p.z = (aPos.z > 0. ? 11. : -5.) * dir; p *= edge;
    }
    vec3 w = aK0.x < .5 ? vec3(p.z + a, p.y, aK0.y - p.x) : vec3(aK0.y + p.x, p.y, p.z + a);
    vN = aK0.x < .5 ? vec3(n.z, n.y, -n.x) : n;
    w.y += .1 + step(1.5, aK0.x) * 9.;
    w += uOff;
    vec3 h = hash3(aK1.z * 51.);
    vC = vec4(h.x < .35 ? vec3(.75) : h.x < .6 ? vec3(.03) : h.x < .8 ? vec3(.3, .31, .33) : mix(vec3(.4, .03, .03), vec3(.04, .1, .35), h.y), 1.);
    if (aK1.w > .8) vC.rgb = vec3(.06, .22, .55);
    vQ = vec2(aPos.x * 2., aPos.z * 2.); vF = n.z * dir * 0. + aNrm.z;
    vW = w; vV = uEye[VIEW].xyz - w;
    gl_Position = uVP[VIEW] * vec4(w, 1.);
}
)";
static const char* CAR_FS = R"(
in vec3 vN; in vec4 vC; in vec2 vQ; in vec3 vW, vV; in float vF;
uniform float uGlow;
void main() {
    if (uGlow > .5) {
        float z = vQ.y;  // -1 rear .. 1 front
        float x = 1. - vQ.x * vQ.x;
        float t = (z * .5 + .5) * 16. - 5.;
        vec3 c = vec3(1., .93, .78) * smoothstep(1.4, 3., t) * exp(-max(t - 2.2, 0.) * .34) * 1.1;
        c += vec3(1., .05, .03) * smoothstep(-1.2, -2.4, t) * exp(-max(-2.4 - t, 0.) * 1.5) * 1.5;
        float d = length(vV);
        oColor = vec4(tonemap(c * x * uTime.w * exp(-d * uFog.x * 1.4)), 0.);
        return;
    }
    vec3 N = normalize(vN);
    vec3 dif = mix(uGndAmb.rgb, uSkyAmb.rgb, N.y * .5 + .5) + uSunCol.rgb * max(dot(N, uSunDir.xyz), 0.);
    vec3 c = vC.rgb * dif + skyLod(reflect(-normalize(vV), N), 3.) * .08;
    c += (vF > .5 ? vec3(1., .95, .8) * 2. : vF < -.5 ? vec3(1., .05, .03) : vec3(0)) * uTime.w;
    oColor = vec4(finish(applyFog(c, vW, vW + vV)), 1.);
}
)";
static const char* HILL_VS = R"(
layout(location = 0) in vec3 aPos;
layout(location = 1) in vec3 aNrm;
uniform vec3 uOff;
out vec3 vW, vV, vN;
void main() { vec3 w = aPos + uOff; vW = w; vN = aNrm; vV = uEye[VIEW].xyz - w; gl_Position = uVP[VIEW] * vec4(w, 1.); }
)";
static const char* HILL_FS = R"(
in vec3 vW, vV, vN;
uniform vec3 uHill;
void main() {
    vec3 N = normalize(vN);
    float n = vnoise(vW.xz * .045) * .5 + vnoise(vW.xz * .15) * .5;
    N = normalize(N + (vec3(vnoise(vW.xz * .09), .5, vnoise(vW.zx * .09)) - .5) * .7);
    vec3 a = uHill * (.55 + .9 * n);
    a = mix(a, dot(a, vec3(.4, .5, .1)) * uSeason.rgb * 1.7, uSeason.a * .7);
    a = mix(a, vec3(.7, .76, .84), uWx.y * .75 * smoothstep(.3, .8, N.y + n * .3));
    vec3 c = a * (mix(uGndAmb.rgb, uSkyAmb.rgb, N.y * .5 + .5) + uSunCol.rgb * max(dot(N, uSunDir.xyz), 0.));
    oColor = vec4(finish(applyFog(c, vW, vW + vV)), 1.);
}
)";
// generic lit landmark parts (tower, bridges, airship): vertex colour + emissive in alpha
static const char* PART_VS = R"(
layout(location = 0) in vec3 aPos;
layout(location = 1) in vec3 aNrm;
layout(location = 2) in vec4 aCol;
uniform mat4 uM;
out vec3 vW, vV, vN; out vec4 vC;
void main() { vec4 w = uM * vec4(aPos, 1.); vW = w.xyz; vN = mat3(uM) * aNrm; vC = aCol; vV = uEye[VIEW].xyz - w.xyz; gl_Position = uVP[VIEW] * w; }
)";
static const char* PART_FS = R"(
in vec3 vW, vV, vN; in vec4 vC;
uniform vec4 uGlowC;
void main() {
    vec3 N = normalize(vN), V = normalize(vV);
    vec3 c = vC.rgb * (mix(uGndAmb.rgb, uSkyAmb.rgb, N.y * .5 + .5) + uSunCol.rgb * max(dot(N, uSunDir.xyz), 0.));
    c += skyLod(reflect(-V, N), 4.) * .10;
    c += uGlowC.rgb * vC.a * uGlowC.a;
    oColor = vec4(finish(applyFog(c, vW, vW + vV)), 1.);
}
)";

// ---- space ------------------------------------------------------------------------------
static const char* PLANETGEN_FS = R"(
in vec2 vP;
layout(location = 0) out vec4 oA;
uniform float uKind;
uniform float uPass;
float h3(vec3 p) { p = fract(p * .1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
float n3(vec3 p) { vec3 i = floor(p), f = fract(p); f = f * f * f * (f * (f * 6. - 15.) + 10.);
    return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y),
               mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z); }
float fbm(vec3 p, int o) { float s = 0., a = .5; for (int i = 0; i < o; i++) { s += a * n3(p); p = p * 2.07 + vec3(3.1, 7.7, 1.9); a *= .5; } return s; }
float craters(vec3 p, float s) { vec3 q = p * s, i = floor(q); float r = 0.;
    for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++) {
        vec3 c = i + vec3(x, y, z); vec3 o = c + vec3(h3(c), h3(c + 9.1), h3(c + 4.7)); float R = .15 + .4 * h3(c + 2.2);
        float d = length(q - o) / R; r += (smoothstep(1.25, 1., d) * smoothstep(.7, 1., d) * .6 - smoothstep(.95, .3, d) * .5) * step(.45, h3(c + 6.)); }
    return r; }
void main() {
    float lon = vP.x * 3.14159265, lat = vP.y * 1.57079633;
    vec3 d = vec3(cos(lat) * sin(lon), sin(lat), cos(lat) * cos(lon));
    float al = abs(d.y);
    if (uPass > .5) {   // clouds
        vec3 w = vec3(fbm(d * 2.2, 5), fbm(d * 2.2 + 7., 5), fbm(d * 2.2 + 13., 5));
        float swirl = fbm(d * vec3(2.6, 5.5, 2.6) + w * 2.4, 8);
        float fine = fbm(d * 16. + w * 5., 5);
        float band = .06 * cos(lat * 6.);
        float a = smoothstep(.47 - band, .74, swirl * .82 + fine * .2);
        if (uKind > .5) a = uKind > 2.5 ? a * .5 : uKind < 1.5 ? 0. : a * .10;
        oA = vec4(vec3(a), 1.); return;
    }
    vec3 c; float x = 0.;
    if (uKind < .5) {          // earth-like: x = -ocean mask / city lights
        vec3 w = vec3(fbm(d * 1.7 + 2., 4), fbm(d * 1.7 + 8., 4), fbm(d * 1.7 + 5., 4)) - .5;
        float h = fbm(d * 1.55 + w * 1.35 + 21.3, 9);
        float land = smoothstep(.505, .515, h);
        float hum = fbm(d * 3.1 + 40., 6);
        float mt = smoothstep(.57, .70, h + (fbm(d * 14., 5) - .5) * .16);
        vec3 green = mix(vec3(.045, .10, .028), vec3(.10, .13, .04), fbm(d * 9., 5));
        vec3 desert = mix(vec3(.42, .29, .15), vec3(.30, .19, .10), fbm(d * 11., 5));
        float dry = smoothstep(.44, .60, hum + .20 * exp(-pow((al - .38) * 5.5, 2.)));
        c = mix(green, desert, dry);
        c = mix(c, vec3(.17, .14, .11), mt * .65);
        c = mix(c, vec3(.13, .15, .10), smoothstep(.72, .85, al) * .7);
        float shelf = smoothstep(.44, .51, h);
        vec3 sea = mix(vec3(.004, .016, .055), vec3(.010, .075, .115), shelf * shelf);
        c = mix(sea, c, land);
        float ice = smoothstep(.86, .90, al + (fbm(d * 8., 5) - .5) * .16) ;
        c = mix(c, vec3(.78, .84, .90), ice);
        float pop = smoothstep(.50, .68, fbm(d * 6. + 3., 5)) * land * (1. - mt) * (1. - ice) * (1. - dry * .6);
        float dots = pow(n3(d * 190.), 5.) * 2.2 + pow(n3(d * 80.), 4.) * .6;
        x = land > .5 ? .5 + .5 * clamp(pop * dots * 1.7 + smoothstep(.515, .525, h) * smoothstep(.55, .53, h) * dots * .5, 0., 1.) : (1. - ice) * .4;
    } else if (uKind < 1.5) {  // ringed gas giant
        float w = fbm(d * vec3(3., 9., 3.), 6) - .5;
        float b = fbm(vec3(2., d.y * 9. + w * .7, 5.), 6);
        float b2 = n3(vec3(9., d.y * 26. + w * 1.6, 1.));
        c = mix(vec3(.62, .46, .28), vec3(.84, .73, .54), smoothstep(.3, .7, b));
        c = mix(c, vec3(.50, .34, .20), smoothstep(.55, .85, b2) * .5);
        c = mix(c, vec3(.42, .45, .44), smoothstep(.75, .97, al) * .6);
    } else if (uKind < 2.5) {  // red planet
        float h = fbm(d * 2.1 + 3., 8), f = fbm(d * 11. + 1., 6);
        c = mix(vec3(.30, .105, .045), vec3(.60, .27, .12), smoothstep(.32, .68, h));
        c = mix(c, vec3(.13, .062, .042), smoothstep(.52, .68, fbm(d * 1.6 + 17., 7)) * .75);
        c *= .72 + .6 * f + craters(d, 7.) * .30 + craters(d, 17.) * .22;
        float cany = smoothstep(.022, .0, abs(d.y + .08 + (fbm(d * 5., 5) - .5) * .22)) * smoothstep(.1, .5, d.x);
        c *= 1. - .6 * cany;
        c = mix(c, vec3(.80, .78, .76), smoothstep(.91, .94, al + (fbm(d * 9., 4) - .5) * .09));
    } else {                   // ice planet
        float h = fbm(d * 2.4 + 9., 8);
        vec3 q = d * 5. + (fbm(d * 4., 5) - .5) * 1.6;
        float cr = 1. - smoothstep(.0, .035, abs(n3(q) - .5)); float cr2 = 1. - smoothstep(0., .04, abs(n3(q * 2.7 + 5.) - .5));
        c = mix(vec3(.30, .48, .62), vec3(.72, .84, .90), smoothstep(.3, .7, h));
        c = mix(c, vec3(.10, .30, .46), cr * .7 + cr2 * .35);
    }
    oA = vec4(sqrt(c), x);
}
)";
static const char* PLANET_VS = R"(
layout(location = 0) in vec3 aPos;
uniform mat4 uM; uniform float uShell;
out vec3 vO, vN, vV;
void main() {
    vec3 p = aPos * uShell;
    vec4 w = uM * vec4(p, 1.);
    // the planet follows the head: it is infinitely far away
    w.xyz += (uEye[0].xyz + uEye[1].xyz) * .5;
    vO = aPos; vN = normalize(mat3(uM) * aPos); vV = uEye[VIEW].xyz - w.xyz;
    gl_Position = uVP[VIEW] * w;
}
)";
static const char* PLANET_FS = R"(
in vec3 vO, vN, vV;
uniform sampler2D uAlb, uCld;
uniform vec4 uAtm;     // colour, strength
uniform vec4 uPk;      // kind, cloud rotation, ring, eclipse
uniform vec3 uPSun;
vec2 eq(vec3 d) { return vec2(atan(d.x, d.z) / 6.2831853 + .5, asin(clamp(d.y, -1., 1.)) / 3.14159265 + .5); }
void main() {
    vec3 d = normalize(vO), N = normalize(vN), V = normalize(vV);
    vec2 uv = eq(d);
    // derivative-safe lookup across the date line
    vec2 dx = dFdx(uv), dy = dFdy(uv); dx.x -= floor(dx.x + .5); dy.x -= floor(dy.x + .5);
    vec4 a = textureGrad(uAlb, uv, dx, dy); a.rgb *= a.rgb;
    vec2 cu = uv + vec2(uPk.y, 0.);
    float cl = textureGrad(uCld, cu, dx, dy).r;
    float cs = textureGrad(uCld, cu + vec2(.0025, .002), dx, dy).r;
    float ndl = dot(N, uPSun);
    float day = smoothstep(-.08, .28, ndl);
    float h = dot(a.rgb, vec3(.33));
    vec3 bn = N;
    if (uPk.x > .5) { vec3 tx = normalize(cross(vec3(0, 1, 0), N)), ty = cross(N, tx); bn = normalize(N - (tx * dFdx(h) * 0. )); }
    vec3 c = a.rgb * max(ndl, 0.) * 2.5 * (1. - cs * .55);
    if (uPk.x < .5 && a.a < .49) {
        vec3 H = normalize(uPSun + V);
        c += vec3(1., .86, .66) * pow(max(dot(N, H), 0.), 90.) * .45 * day * (1. - cl) * (a.a / .4);
    }
    c = mix(c, vec3(.94, .97, 1.) * max(ndl * 1.05 + .02, 0.) * 1.25, cl * .93);
    if (uPk.x < .5) c += vec3(1., .66, .30) * smoothstep(.5, 1., a.a) * (1. - cl * .8) * smoothstep(.06, -.16, ndl) * 1.15;
    float rim = pow(1. - max(dot(N, V), 0.), 2.6);
    vec3 at = mix(vec3(1., .42, .16) * uAtm.w * .8, uAtm.rgb, smoothstep(-.05, .30, ndl));
    c += at * uAtm.w * rim * smoothstep(-.18, .25, ndl) * 1.25;
    c += uAtm.rgb * uAtm.w * .055 * day;
    oColor = vec4(finish(c), 1.);
}
)";
static const char* ATM_FS = R"(
in vec3 vO, vN, vV;
uniform vec4 uAtm; uniform vec3 uPSun;
void main() {
    // back faces of a slightly larger shell: glow that dies off outward
    vec3 N = normalize(vN), V = normalize(vV);
    float m = max(-dot(N, V), 0.);
    float k = smoothstep(0., .30, m);
    float ndl = dot(N, uPSun);
    vec3 at = mix(vec3(1., .45, .2), uAtm.rgb, smoothstep(-.1, .3, ndl));
    oColor = vec4(tonemap(at * uAtm.w * k * k * smoothstep(-.35, .3, ndl) * 1.3), 0.);
}
)";
static const char* RING_FS = R"(
in vec3 vO, vN, vV;
uniform vec3 uPSun; uniform vec3 uPc; uniform float uPr;
void main() {
    float r = length(vO.xz);     // 1.25 .. 2.35
    float k = (r - 1.25) / 1.1;
    float b = vnoise(vec2(k * 34., 1.)) * .5 + vnoise(vec2(k * 120., 4.)) * .3 + vnoise(vec2(k * 330., 8.)) * .2;
    float a = smoothstep(.0, .06, k) * smoothstep(1., .93, k) * (.25 + .85 * b);
    a *= 1. - .92 * smoothstep(.018, .008, abs(k - .62));
    a *= mix(.35, 1., smoothstep(.12, .3, k));
    // planet shadow across the ring
    vec3 w = -vV; vec3 rel = w - uPc; float s = dot(rel, uPSun);
    float sh = 1. - smoothstep(uPr * 1.01, uPr * .97, length(rel - uPSun * s)) * step(s, 0.);
    vec3 c = mix(vec3(.52, .42, .31), vec3(.88, .80, .66), b) * (1.35 * sh + .01);
    oColor = vec4(finish(c), a * .92);
}
)";

// ---- screens, glass, UI -------------------------------------------------------------------
static const char* SCREEN_FS = R"(
in vec3 vW, vN, vV; in vec4 vT; in vec2 vUV, vUV1; in vec4 vC;
uniform float uMode, uPow;
vec3 scene(vec2 u, float m) {
    vec2 p = vec2(u.x * 1.78, u.y);
    if (m < 1.5) {        // fireplace
        float t = T * 1.3; vec3 c = vec3(.012, .006, .004);
        for (int i = 0; i < 3; i++) {
            float fi = float(i); vec2 q = vec2((p.x - .89) * (1.1 + fi * .25) + fi * .13 - .12, u.y - .13);
            float n = vnoise(vec2(q.x * 5. + fi * 9., q.y * 5. - t * (1.4 + fi * .3))) * .6 + vnoise(vec2(q.x * 12., q.y * 11. - t * 2.6)) * .4;
            float w = .42 * (1. - smoothstep(0., .85, q.y)) ;
            float a = smoothstep(w, 0., abs(q.x + (n - .5) * .35 * (q.y + .3))) * smoothstep(.85, .0, q.y + (n - .5) * .7) * smoothstep(-.06, .03, q.y);
            c += mix(vec3(1.1, .16, .01), vec3(1.5, .72, .14), a) * a * a * .75;
        }
        float lg = smoothstep(.075, .06, abs(u.y - .11 - .03 * sin(p.x * 2.))) * smoothstep(.62, .55, abs(p.x - .89));
        float em = vnoise(p * vec2(18., 24.) + vec2(0., T * .15));
        c = mix(c, vec3(.05, .02, .01) + vec3(1.2, .25, .02) * pow(em, 4.) * (1.2 + .5 * sin(T * 2.)), lg);
        return c;
    } else if (m < 2.5) { // aquarium
        vec3 c = mix(vec3(.0, .05, .13), vec3(.02, .32, .48), u.y);
        float ray = vnoise(vec2(p.x * 5. + u.y * 1.6 + T * .12, T * .15)) * vnoise(vec2(p.x * 11. + u.y * 2. - T * .1, 3.));
        c += vec3(.25, .6, .65) * ray * u.y * 1.1;
        float sand = smoothstep(.12, .10, u.y - .03 * sin(p.x * 4.));
        c = mix(c, vec3(.30, .27, .19) * (.6 + .5 * vnoise(p * 40.)), sand);
        for (int i = 0; i < 5; i++) { float f = float(i); float x = .15 + f * .37 + .05 * sin(f * 9.); float hh = .30 + .22 * fract(f * .37);
            float sw = sin(u.y * 9. + T * .8 + f * 2.) * .03 * u.y; float w = .020 * (1. - u.y / hh);
            for (int k = 0; k < 3; k++) { float xx = x + float(k - 1) * .045; c = mix(c, vec3(.03, .30, .13) * (1. + u.y), smoothstep(w, w * .5, abs(p.x - xx - sw)) * step(u.y, hh)); } }
        for (int i = 0; i < 9; i++) {
            float f = float(i); vec3 r = hash3(f * 3.7 + 1.); float dir = r.x > .5 ? 1. : -1.;
            float x = mod(r.y * 2.2 + dir * T * (.045 + .05 * r.z), 2.2) - .2; float y = .28 + .60 * fract(r.z * 7.3) + .02 * sin(T * .7 + f * 2.);
            vec2 q = (p - vec2(x, y)) * vec2(dir, 1.) / (.045 + .045 * r.x);
            float body = 1. - smoothstep(.9, 1., length(q * vec2(1., 1.9)));
            vec2 tq = q + vec2(1.15, 0.); float tail = step(tq.x, .25) * step(-.38, tq.x) * smoothstep(.05, 0., abs(tq.y) + tq.x * .75 - .22 + .05 * sin(T * 9. + f));
            vec3 col = mix(vec3(1., .42, .06), mix(vec3(.95, .85, .2), vec3(.25, .45, 1.), step(.6, r.z)), step(.4, r.z));
            col = mix(col, vec3(1.), smoothstep(.12, .08, abs(q.x - .15)) * step(r.z, .4));
            c = mix(c, col * (.65 + .5 * q.y), max(body, tail)); c = mix(c, vec3(.01), smoothstep(.13, .09, length(q - vec2(.58, .1))));
        }
        for (int i = 0; i < 8; i++) { float f = float(i); vec2 q = p - vec2(1.35 + .03 * sin(T * 2. + f * 3.), fract(T * .09 + f * .125)); float l = length(q); c += vec3(.5, .8, .9) * smoothstep(.004, 0., abs(l - .008 - f * .0008)) * .6; }
        return c * 1.1;
    } else if (m < 3.5) { // aurora over a lake
        float hy = .34; float y = u.y > hy ? (u.y - hy) / (1. - hy) : (hy - u.y) / hy * .8;
        float px = p.x + (u.y < hy ? .012 * sin(u.y * 220. + T * 1.5) : 0.);
        vec3 c = mix(vec3(.02, .05, .09), vec3(.004, .008, .03), y);
        float w = .35 + .13 * sin(px * 2.6 + T * .16) + .06 * sin(px * 6. - T * .2);
        float r = vnoise(vec2(px * 30., T * .25)) * .6 + vnoise(vec2(px * 75., T * .4)) * .4;
        float a = smoothstep(w - .03, w + .02, y) * exp(-(y - w) * 4.2) * (.35 + r);
        c += mix(vec3(.1, .95, .5), vec3(.5, .2, .9), smoothstep(0., .5, y - w)) * a;
        float st = step(.9975, hash2(floor(vec2(px, y) * 260.))); c += st * .6 * (1. - a);
        float m1 = .13 * vnoise(vec2(px * 3. + 2., 1.)) + .05 * vnoise(vec2(px * 11., 2.)) + .02; if (y < m1) c = vec3(.004, .007, .012);
        if (u.y < hy) c *= .62;
        return c;
    }
    // waves at sunset
    float hy = .52; vec3 c;
    vec2 s = vec2(.95, .60);
    if (u.y > hy) { float y = (u.y - hy) / (1. - hy); c = mix(vec3(1.2, .48, .20), vec3(.16, .15, .38), pow(y, .7)); float l = length(p - s); c += vec3(1.4, .8, .35) * (smoothstep(.062, .056, l) * 1.3 + .22 * exp(-l * 4.5));
        float cl = vnoise(vec2(p.x * 2.4 + T * .012, y * 9.)) * .6 + vnoise(vec2(p.x * 6. + T * .02, y * 22.)) * .4; c = mix(c, vec3(1.3, .5, .32) * (1. - y * .5), smoothstep(.5, .8, cl) * .55); }
    else { float y = (hy - u.y) / hy; float z = 1. / (y + .04); float w = vnoise(vec2(p.x * z * 1.8, z * 3.2 + T * .8)) * .6 + vnoise(vec2(p.x * z * 5. - T * .4, z * 8. + T * 1.3)) * .4;
        c = mix(vec3(.80, .35, .22), vec3(.03, .07, .13), smoothstep(0., .6, y)) * (.55 + .8 * w); c += vec3(1.5, .75, .3) * smoothstep(.55, .75, w) * exp(-abs(p.x - s.x) * (3.2 + 2. * y)) * (1. - y * .5);
        float sh = .84 + .035 * sin(T * .45) + .02 * sin(p.x * 5. + T * .3); float f = smoothstep(.035, 0., abs(y - sh)); c = mix(c, vec3(.52, .36, .27) * (.6 + .4 * y), smoothstep(sh - .01, sh + .02, y)); c += f * vec3(.7, .55, .5) * vnoise(vec2(p.x * 26., T)); }
    return c;
}
void main() {
    vec3 N = normalize(vN), V = normalize(vV);
    vec3 R = reflect(-V, N);
    float fr = .04 + .96 * pow(1. - max(dot(N, V), 0.), 5.);
    vec3 c = textureLod(uProbe, R, 1.5).rgb * uMisc.z * fr + vec3(.003);
    if (uMode > .5) c += scene(vec2(vUV.x, 1. - vUV.y), uMode) * uPow * 1.15;
    oColor = vec4(finish(c), 1.);
}
)";
static const char* RAINGLASS_FS = R"(
in vec3 vW, vN, vV; in vec4 vT; in vec2 vUV, vUV1; in vec4 vC;
uniform float uAmt;
vec3 drop(vec2 p, float s, float t) {
    vec2 q = p * s; float col = floor(q.x); float sp = .15 + .5 * hash1(col * 1.31);
    q.y += t * sp * step(.6, hash1(col * 7.7)) * 1.4;
    vec2 i = floor(q), f = fract(q) - .5; vec3 r = hash3(hash2(i + s) * 211.);
    vec2 o = (r.xy - .5) * .6; float R = .10 + .22 * r.z; vec2 d = (f - o) / R;
    float l = length(d); float on = step(1. - uAmt * .55, r.x * .5 + r.y * .5);
    return vec3(d, smoothstep(1., .8, l) * on);
}
void main() {
    vec2 p = vec2(dot(vW, normalize(vT.xyz)), vW.y);
    vec3 a = drop(p, 34., T), b = drop(p + 3.3, 62., 0.), c = drop(p + 7.7, 15., T * 1.3);
    vec3 k = c.z > .01 ? c : a.z > .01 ? a : b;
    if (k.z < .02 || uAmt < .01) discard;
    vec3 V = normalize(vV);
    vec3 dir = normalize(-V + vec3(normalize(vT.xyz).x * -k.x, -k.y, 0.) * .55);
    vec3 col = skyLod(vec3(dir.x, abs(dir.y) * .8 + .02, dir.z), 3.) * (.75 + .25 * k.y) + smoothstep(.5, .1, length(k.xy - vec2(-.35, .4))) * uSkyAmb.rgb * .8;
    col += uTime.w * vec3(1., .7, .42) * .06 * (.6 - .4 * k.y);
    oColor = vec4(finish(col), k.z * .72);
}
)";

static const char* UI_VS = R"(
layout(location = 0) in vec2 aP;
layout(location = 1) in vec4 aUV;   // atlas uv or local px, half size px
layout(location = 2) in vec4 aC;
layout(location = 3) in vec4 aX;    // kind, radius, border, -
uniform mat4 uM;
out vec4 vU; out vec4 vC; flat out vec4 vX; out vec2 vP;
void main() { vU = aUV; vC = aC; vX = aX; vP = aP; gl_Position = uVP[VIEW] * (uM * vec4(aP, 0., 1.)); }
)";
static const char* UI_FS = R"(
in vec4 vU; in vec4 vC; flat in vec4 vX; in vec2 vP;
uniform sampler2D uAtlas; uniform float uAlpha;
void main() {
    vec4 c = vC;
    if (vX.x > .5) c.a *= texture(uAtlas, vU.xy).r;
    else {
        vec2 q = abs(vU.xy) - vU.zw + vX.y;
        float d = length(max(q, 0.)) + min(max(q.x, q.y), 0.) - vX.y;
        float w = fwidth(d) + 1e-5;
        float a = clamp(.5 - d / w, 0., 1.);
        if (vX.z > 0.) a *= clamp(.5 + (d + vX.z) / w, 0., 1.);
        if (vX.w > 0.) a = smoothstep(0., -vX.w, d);
        c.a *= a;
    }
    c.a *= uAlpha;
    if (c.a < .004) discard;
    oColor = vec4(c.rgb, c.a);
}
)";
static const char* HAND_VS = R"(
layout(location = 0) in vec3 aPos;
layout(location = 1) in vec3 aNrm;
layout(location = 2) in vec4 aHP;   // position, radius
uniform mat4 uM; uniform float uInst;
out vec3 vN, vV, vPos;
void main() {
    vec3 p = uInst > .5 ? aPos * aHP.w + aHP.xyz : (uM * vec4(aPos, 1.)).xyz;
    vN = uInst > .5 ? aNrm : normalize(mat3(uM) * aNrm); vV = uEye[VIEW].xyz - p;
    gl_Position = uVP[VIEW] * vec4(p, 1.); vPos = p;
}
)";
static const char* HAND_FS = R"(
in vec3 vN, vV, vPos; uniform vec4 uHC;
uniform vec4 uTip;    // index fingertip, pinch strength
void main() {
    vec3 N = normalize(vN); float f = pow(1. - max(dot(N, normalize(vV)), 0.), 2.);
    // hands follow the brightness of the room but never disappear or glare
    float room = clamp(dot(uSkyAmb.rgb, vec3(.5)) + dot(uLm[1].rgb + uLm[2].rgb, vec3(.22)), .10, .85);
    float l = (.55 + .45 * N.y) * (uHC.a > .97 ? 1. : room / .85);
    vec3 c = uHC.rgb * l + f * .30 * mix(.35, 1., room);
    c = mix(c, vec3(.35, .72, 1.), uTip.w * .85 * smoothstep(.030, .004, distance(vPos, uTip.xyz)));
    oColor = vec4(c, uHC.a);
}
)";
