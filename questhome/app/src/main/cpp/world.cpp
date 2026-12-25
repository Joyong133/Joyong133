#include "world.h"
#include "audio.h"
#include "shaders.h"
#include "shaders2.h"
#include <algorithm>
#include <ctime>

static const char* SCENE_FILE[] = {"space.hsc", "forest.hsc", "city.hsc", "home.hsc"};
static const float CITY_H = 112, HOME_H = 62;
static const vec3 FIRE_POS(-1.55f, .12f, -2.75f);
static const float WATER_Y = -.42f;
static const vec3 HOME_FOREST_OFF(1.2f, -.75f, -8.2f);

static vec3 srgb(uint32_t h) {
    auto f = [](float v) { return v <= .04045f ? v / 12.92f : powf((v + .055f) / 1.055f, 2.4f); };
    return {f(((h >> 16) & 255) / 255.f), f(((h >> 8) & 255) / 255.f), f((h & 255) / 255.f)};
}
static float lum(vec3 c) { return c.x * .3f + c.y * .59f + c.z * .11f; }

// ------------------------------------------------------------------ setup
Program& World::std_(int v, bool multi) {
    auto& m = multi ? stdp : stdMono;
    auto it = m.find(v);
    if (it != m.end()) return it->second;
    std::string d;
    if (v & V_LM) d += "#define LM\n";
    if (v & V_LEAF) d += "#define LEAF\n";
    if (v & V_INST) d += "#define INST\n";
    if (v & V_TERR) d += "#define TERR\n";
    if (v & V_GLASS) d += "#define GLASS\n";
    if (v & V_DEPTH) d += "#define DEPTH\n";
    std::string vs = std::string(GLSL_FRAME) + STD_VS;
    std::string fs = std::string(GLSL_FRAME) + (v & V_DEPTH ? std::string(DEPTH_FS) : std::string(GLSL_OUT) + GLSL_LIGHT + STD_FS);
    Program p = makeProgram("std", vs, fs, d, multi && mv && !(v & V_DEPTH));
    p.use();
    p.i("uBase", 0); p.i("uNrm", 1); p.i("uArm", 2); p.i("uExtra", 3);
    p.i("uL0", 4); p.i("uL1", 5); p.i("uL2", 6); p.i("uL3", 7);
    p.i("uSkyA", 8); p.i("uSkyB", 9); p.i("uProbe", 10); p.i("uShadow", 11);
    return m[v] = p;
}
bool World::init(bool multiview) {
    mv = multiview;
    auto mk = [&](const char* n, const char* vs, const char* fs, bool light, bool multi, const char* defs = "") {
        std::string f = GLSL_FRAME;
        Program p = makeProgram(n, std::string(GLSL_FRAME) + vs, f + GLSL_OUT + (light ? GLSL_LIGHT : "") + fs, defs, multi && mv);
        p.use();
        p.i("uSkyA", 8); p.i("uSkyB", 9); p.i("uProbe", 10); p.i("uShadow", 11);
        return p;
    };
    pSkyGen = makeProgram("skygen", QUAD_VS, SKYGEN_FS, "", false);
    pNebGen = makeProgram("nebgen", QUAD_VS, SKYGEN_FS, "#define NEBULA\n", false);
    pPlanetGen = makeProgram("planetgen", QUAD_VS, PLANETGEN_FS, "", false);
    pSky = mk("sky", SKY_VS, SKY_FS, true, true);
    pSkyMono = mk("skym", SKY_VS, SKY_FS, true, false);
    pStar = mk("star", STAR_VS, STAR_FS, false, true);
    pAurora = mk("aurora", AURORA_VS, AURORA_FS, false, true);
    pImp = mk("imp", IMP_VS, IMP_FS, true, true);
    pImp.i("uAlb", 0); pImp.i("uNor", 1);
    pWater = mk("water", WATER_VS, WATER_FS, true, true);
    pWeather = mk("weather", WEATHER_VS, WEATHER_FS, false, true);
    pSprite = mk("sprite", SPRITE_VS, SPRITE_FS, false, true);
    pFire = mk("fire", FIRE_VS, FIRE_FS, false, true);
    pBld = mk("bld", BLD_VS, BLD_FS, true, true);
    pBld.i("uFac", 0); pBld.i("uEmi", 1);
    pCityG = mk("cityg", GROUND_VS, CITYG_FS, true, true);
    pRiver = mk("river", GROUND_VS, RIVER_FS, true, true);
    pCar = mk("car", CAR_VS, CAR_FS, true, true);
    pHill = mk("hill", HILL_VS, HILL_FS, true, true);
    pPart = mk("part", PART_VS, PART_FS, true, true);
    pPlanet = mk("planet", PLANET_VS, PLANET_FS, false, true);
    pPlanet.i("uAlb", 0); pPlanet.i("uCld", 1);
    pAtm = mk("atm", PLANET_VS, ATM_FS, false, true);
    pRing = mk("ring", PLANET_VS, RING_FS, false, true);
    std::string sv = std::string(GLSL_FRAME) + STD_VS;
    pScreen = mk("screen", STD_VS, SCREEN_FS, true, true);
    pScreenMono = mk("screenm", STD_VS, SCREEN_FS, true, false);
    pRainGlass = mk("rainglass", STD_VS, RAINGLASS_FS, true, true);
    pUi = mk("ui", UI_VS, UI_FS, false, true);
    pUi.i("uAtlas", 0);
    pHand = mk("hand", HAND_VS, HAND_FS, false, true);
    pFade = mk("fade", "out vec2 vP; void main() { vP = vec2(gl_VertexID == 1 ? 3. : -1., gl_VertexID == 2 ? 3. : -1.); gl_Position = vec4(vP, 0., 1.); }",
               "in vec2 vP; uniform vec2 uF; void main() { float r = length(vP); oColor = vec4(0., 0., 0., max(uF.x, uF.y * smoothstep(.45, 1.05, r))); }", false, true);
    for (int v : {0, (int)V_LM, (int)V_LEAF, V_LEAF | V_INST, (int)V_INST, (int)V_TERR, (int)V_GLASS}) {
        std_(v, true);
        if (!(v & (V_TERR | V_GLASS))) std_(v, false);
    }
    for (int v : {0, (int)V_LEAF, V_LEAF | V_INST, (int)V_INST}) std_(v | V_DEPTH, false);

    glGenBuffers(1, &ubo);
    glBindBuffer(GL_UNIFORM_BUFFER, ubo);
    glBufferData(GL_UNIFORM_BUFFER, sizeof(FrameU), nullptr, GL_DYNAMIC_DRAW);
    glGenVertexArrays(1, &vaoEmpty);
    glGenVertexArrays(1, &vaoScene);
    for (auto& c : skyCube) c = makeCube(1024, GL_R11F_G11F_B10F, true);
    glGenFramebuffers(1, &skyFbo);
    glGenFramebuffers(1, &planetFbo);
    for (auto& c : probe) c = makeCube(256, GL_R11F_G11F_B10F, true);
    glGenFramebuffers(1, &probeFbo);
    glGenRenderbuffers(1, &probeDepth);
    glBindRenderbuffer(GL_RENDERBUFFER, probeDepth);
    glRenderbufferStorage(GL_RENDERBUFFER, GL_DEPTH_COMPONENT24, 256, 256);
    glGenTextures(1, &shadowTex);
    glBindTexture(GL_TEXTURE_2D, shadowTex);
    glTexStorage2D(GL_TEXTURE_2D, 1, GL_DEPTH_COMPONENT24, 2048, 2048);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_COMPARE_MODE, GL_COMPARE_REF_TO_TEXTURE);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_COMPARE_FUNC, GL_LEQUAL);
    glGenFramebuffers(1, &shadowFbo);
    glBindFramebuffer(GL_FRAMEBUFFER, shadowFbo);
    glFramebufferTexture2D(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, GL_TEXTURE_2D, shadowTex, 0);
    GLenum none = GL_NONE;
    glDrawBuffers(1, &none);
    glReadBuffer(GL_NONE);
    glBindFramebuffer(GL_FRAMEBUFFER, 0);
    memset(&fu, 0, sizeof fu);

    // UI atlas: [u32 w,h,n] n*{char[160], f32 x,y,w,h} then R8 pixels
    auto a = loadAsset("ui.bin");
    if (a.size() > 12) {
        uint32_t h[3];
        memcpy(h, a.data(), 12);
        atlasW = h[0]; atlasH = h[1];
        const uint8_t* p = a.data() + 12;
        for (uint32_t i = 0; i < h[2]; i++, p += 176) {
            float r[4];
            memcpy(r, p + 160, 16);
            glyphs[std::string((const char*)p)] = {r[0], r[1], r[2], r[3]};
        }
        glPixelStorei(GL_UNPACK_ALIGNMENT, 1);
        atlas = makeTexture(h[0], h[1], GL_R8, GL_RED, GL_UNSIGNED_BYTE, p, true, false);
    }
    buildGeometry();
    return true;
}

int World::loadStep() {
    // load the active scene first so the first image appears as early as possible
    if (step == 0) { buildCity(); buildSpace(); step++; return 6; }
    if (step <= SC_COUNT) {
        int i = (set.scene + step - 1) % SC_COUNT;
        loadScene(sc[i], SCENE_FILE[i]);
        if (i == SC_FOREST) buildForest();
        step++;
        return SC_COUNT + 2 - step;
    }
    if (!ready) {
        ready = true;
        goTo(set.scene, true);
        settle();
        fade = 1;
        LOGI("world ready");
    }
    return 0;
}

static GLuint staticBuf(GLenum t, const void* d, size_t n) {
    GLuint b;
    glGenBuffers(1, &b);
    glBindBuffer(t, b);
    glBufferData(t, n, d, GL_STATIC_DRAW);
    return b;
}
static void attr(int i, int n, int stride, size_t off, int div = 0) {
    glEnableVertexAttribArray(i);
    glVertexAttribPointer(i, n, GL_FLOAT, GL_FALSE, stride, (void*)off);
    glVertexAttribDivisor(i, div);
}
struct MeshB {  // position, normal, colour
    std::vector<float> v;
    void tri(vec3 a, vec3 b, vec3 c, vec4 col) {
        vec3 n = normalize(cross(b - a, c - a));
        for (vec3 p : {a, b, c}) v.insert(v.end(), {p.x, p.y, p.z, n.x, n.y, n.z, col.x, col.y, col.z, col.w});
    }
    void quad(vec3 a, vec3 b, vec3 c, vec3 d, vec4 col) { tri(a, b, c, col); tri(a, c, d, col); }
    void beam(vec3 a, vec3 b, float w, float h, vec4 col) {
        vec3 d = normalize(b - a), s = normalize(cross(fabsf(d.y) > .95f ? vec3(0, 0, 1) : vec3(0, 1, 0), d)) * (w / 2), u = normalize(cross(d, s)) * (h / 2);
        vec3 p[8] = {a - s - u, a + s - u, a + s + u, a - s + u, b - s - u, b + s - u, b + s + u, b - s + u};
        int f[6][4] = {{3, 2, 1, 0}, {4, 5, 6, 7}, {0, 1, 5, 4}, {1, 2, 6, 5}, {2, 3, 7, 6}, {3, 0, 4, 7}};
        for (auto& q : f) quad(p[q[0]], p[q[1]], p[q[2]], p[q[3]], col);
    }
    void lathe(vec3 c, std::initializer_list<vec2> prof, vec4 col, int seg = 20) {  // (radius, y)
        const vec2* p = prof.begin();
        for (size_t i = 0; i + 1 < prof.size(); i++)
            for (int k = 0; k < seg; k++) {
                float a = k * 2 * PI / seg, b = (k + 1) * 2 * PI / seg;
                vec3 A(cosf(a) * p[i].x, p[i].y, sinf(a) * p[i].x), B(cosf(b) * p[i].x, p[i].y, sinf(b) * p[i].x);
                vec3 C(cosf(b) * p[i + 1].x, p[i + 1].y, sinf(b) * p[i + 1].x), D(cosf(a) * p[i + 1].x, p[i + 1].y, sinf(a) * p[i + 1].x);
                quad(c + A, c + D, c + C, c + B, col);
            }
    }
};
static void upPart(GLuint& vao, GLuint& vbo, int& n, const MeshB& m) {
    glGenVertexArrays(1, &vao);
    glBindVertexArray(vao);
    vbo = staticBuf(GL_ARRAY_BUFFER, m.v.data(), m.v.size() * 4);
    attr(0, 3, 40, 0); attr(1, 3, 40, 12); attr(2, 4, 40, 24);
    n = int(m.v.size() / 10);
    glBindVertexArray(0);
}

void World::buildGeometry() {
    // unit cube, y from 0 to 1
    std::vector<float> c;
    auto face = [&](vec3 o, vec3 u, vec3 v) {
        vec3 n = normalize(cross(u, v));
        vec3 q[4] = {o, o + u, o + u + v, o + v};
        for (int i : {0, 1, 2, 0, 2, 3}) c.insert(c.end(), {q[i].x, q[i].y, q[i].z, n.x, n.y, n.z});
    };
    face({-.5f, 0, .5f}, {1, 0, 0}, {0, 1, 0}); face({.5f, 0, -.5f}, {-1, 0, 0}, {0, 1, 0});
    face({.5f, 0, .5f}, {0, 0, -1}, {0, 1, 0}); face({-.5f, 0, -.5f}, {0, 0, 1}, {0, 1, 0});
    face({-.5f, 1, .5f}, {1, 0, 0}, {0, 0, -1});
    glGenVertexArrays(1, &vaoCube);
    glBindVertexArray(vaoCube);
    vboCube = staticBuf(GL_ARRAY_BUFFER, c.data(), c.size() * 4);
    attr(0, 3, 24, 0); attr(1, 3, 24, 12);
    // sphere (positions are normals)
    std::vector<float> s;
    std::vector<uint32_t> ix;
    const int U = 96, V = 48;
    for (int j = 0; j <= V; j++)
        for (int i = 0; i <= U; i++) {
            float a = i * 2 * PI / U, b = j * PI / V;
            s.insert(s.end(), {sinf(b) * sinf(a), cosf(b), sinf(b) * cosf(a)});
        }
    for (int j = 0; j < V; j++)
        for (int i = 0; i < U; i++) {
            uint32_t a = j * (U + 1) + i, b = a + U + 1;
            for (uint32_t k : {a, b, a + 1, a + 1, b, b + 1}) ix.push_back(k);
        }
    nSphere = (int)ix.size();
    glGenVertexArrays(1, &vaoSphere);
    glBindVertexArray(vaoSphere);
    vboSphere = staticBuf(GL_ARRAY_BUFFER, s.data(), s.size() * 4);
    attr(0, 3, 12, 0); attr(1, 3, 12, 0);
    iboSphere = staticBuf(GL_ELEMENT_ARRAY_BUFFER, ix.data(), ix.size() * 4);
    // unit plane grid on xz
    std::vector<float> pl;
    const int G = 24;
    for (int j = 0; j < G; j++)
        for (int i = 0; i < G; i++) {
            float x0 = -1 + 2.f * i / G, x1 = -1 + 2.f * (i + 1) / G, z0 = -1 + 2.f * j / G, z1 = -1 + 2.f * (j + 1) / G;
            for (auto q : {vec2{x0, z0}, vec2{x0, z1}, vec2{x1, z1}, vec2{x0, z0}, vec2{x1, z1}, vec2{x1, z0}}) pl.insert(pl.end(), {q.x, 0, q.y});
        }
    nPlane = G * G * 6;
    glGenVertexArrays(1, &vaoPlane);
    glBindVertexArray(vaoPlane);
    vboPlane = staticBuf(GL_ARRAY_BUFFER, pl.data(), pl.size() * 4);
    attr(0, 3, 12, 0);
    // stars
    Rng r(4242);
    std::vector<float> st;
    for (int i = 0; i < 4200; i++) {
        vec3 d;
        do d = {r.r(-1, 1), r.r(-1, 1), r.r(-1, 1)}; while (dot(d, d) > 1 || dot(d, d) < .01f);
        d = normalize(d);
        float m = powf(r.f(), 5.5f);
        float t = r.f();
        vec3 col = t < .25f ? vec3(1, .78f, .58f) : t < .65f ? vec3(1, .97f, .92f) : vec3(.70f, .82f, 1);
        st.insert(st.end(), {d.x, d.y, d.z, m, col.x, col.y, col.z, r.f()});
    }
    nStar = 4200;
    glGenVertexArrays(1, &vaoStar);
    glBindVertexArray(vaoStar);
    vboStar = staticBuf(GL_ARRAY_BUFFER, st.data(), st.size() * 4);
    attr(0, 4, 32, 0); attr(1, 4, 32, 16);
    // aurora ribbons
    std::vector<float> au;
    for (int b = 0; b < 3; b++)
        for (int i = 0; i < 160; i++)
            for (int j = 0; j < 6; j++) {
                float u0 = i / 160.f, u1 = (i + 1) / 160.f, v0 = j / 6.f, v1 = (j + 1) / 6.f;
                for (auto q : {vec2{u0, v0}, vec2{u1, v0}, vec2{u1, v1}, vec2{u0, v0}, vec2{u1, v1}, vec2{u0, v1}}) au.insert(au.end(), {q.x, q.y, (float)b});
            }
    nAur = (int)au.size() / 3;
    glGenVertexArrays(1, &vaoAur);
    glBindVertexArray(vaoAur);
    vboAur = staticBuf(GL_ARRAY_BUFFER, au.data(), au.size() * 4);
    attr(0, 3, 12, 0);
    // ring
    std::vector<float> rg;
    for (int i = 0; i < 160; i++) {
        float a = i * 2 * PI / 160, b = (i + 1) * 2 * PI / 160, q = 1.25f, w = 2.35f;
        vec3 A(cosf(a) * q, 0, sinf(a) * q), B(cosf(b) * q, 0, sinf(b) * q), C(cosf(b) * w, 0, sinf(b) * w), D(cosf(a) * w, 0, sinf(a) * w);
        for (vec3 p : {A, B, C, A, C, D}) rg.insert(rg.end(), {p.x, p.y, p.z});
    }
    nRing = (int)rg.size() / 3;
    glGenVertexArrays(1, &vaoRing);
    glBindVertexArray(vaoRing);
    vboRing = staticBuf(GL_ARRAY_BUFFER, rg.data(), rg.size() * 4);
    attr(0, 3, 12, 0);
    // dynamic buffers
    glGenVertexArrays(1, &vaoSpr);
    glBindVertexArray(vaoSpr);
    glGenBuffers(1, &vboSpr);
    glBindBuffer(GL_ARRAY_BUFFER, vboSpr);
    attr(0, 4, 48, 0, 1); attr(1, 4, 48, 16, 1); attr(2, 4, 48, 32, 1);
    glGenVertexArrays(1, &vaoUi);
    glBindVertexArray(vaoUi);
    glGenBuffers(1, &vboUi);
    glBindBuffer(GL_ARRAY_BUFFER, vboUi);
    attr(0, 2, 56, 0); attr(1, 4, 56, 8); attr(2, 4, 56, 24); attr(3, 4, 56, 40);
    glGenVertexArrays(1, &vaoHand);
    glBindVertexArray(vaoHand);
    glBindBuffer(GL_ARRAY_BUFFER, vboSphere);
    attr(0, 3, 12, 0); attr(1, 3, 12, 0);
    glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, iboSphere);
    glGenBuffers(1, &vboHand);
    glBindBuffer(GL_ARRAY_BUFFER, vboHand);
    attr(2, 4, 16, 0, 1);
    glGenVertexArrays(1, &vaoSkin);
    glBindVertexArray(vaoSkin);
    glGenBuffers(1, &vboSkin);
    glBindBuffer(GL_ARRAY_BUFFER, vboSkin);
    attr(0, 3, 24, 0); attr(1, 3, 24, 12);
    glGenBuffers(1, &iboSkin);
    glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, iboSkin);
    glBindVertexArray(0);
}

static float riverC(float x) { return -660 + 46 * sinf(x * .0021f + .6f); }

void World::buildCity() {
    Rng r(20261);
    std::vector<float> b;
    auto add = [&](float x, float y, float z, float w, float h, float d, int style, float yaw = 0) {
        vec3 t = style < 4 ? vec3(r.r(.85f, 1.1f), r.r(.82f, 1.0f), r.r(.75f, .98f)) : vec3(r.r(.75f, 1.f), r.r(.85f, 1.05f), r.r(.9f, 1.15f));
        b.insert(b.end(), {x, y, z, yaw, w, h, d, (float)style, r.f(), t.x, t.y, t.z});
        nBld++;
    };
    const float BX = 84, BZ = 72;
    for (int i = -21; i <= 21; i++)
        for (int j = -27; j <= 9; j++) {
            float cx = i * BX, cz = j * BZ;
            float rv = fabsf(cz - riverC(cx));
            if (rv < 190) continue;
            if (hypotf(cx + 620, cz + 1290) < 330) continue;          // tower hill
            if (fabsf(cx - 430) < 60 && fabsf(cz + 432) < 60) continue; // spire
            float home = hypotf(cx, cz);
            if (home < 40) continue;
            // same hash as the ground shader's parks would need GPU parity, so parks are simply low plots
            float dt = expf(-hypotf(cx - 160, cz + 300) / 420) * 1.0f + expf(-hypotf(cx - 240, cz + 1080) / 420) * .95f + expf(-hypotf(cx + 520, cz + 180) / 340) * .7f;
            int lots = r.f() < .25f ? 1 : r.f() < .6f ? 2 : 4;
            for (int k = 0; k < lots; k++) {
                float w = lots == 1 ? r.r(30, 50) : lots == 2 ? r.r(20, 26) : r.r(18, 25), d = lots == 4 ? r.r(16, 21) : r.r(24, 44);
                float ox = lots == 1 ? 0 : (k & 1 ? 15.f : -15.f), oz = lots == 4 ? (k & 2 ? 13.f : -13.f) : 0;
                float h = 10 + r.f() * 22 + dt * (18 + 150 * powf(r.f(), 2.1f));
                bool tall = h > 62;
                // keep the sight line to the river and the skyline open
                float z = cz + oz, x = cx + ox;
                if (z < 20 && z > -560) { float cone = fabsf(x) / (fabsf(z) + 60); if (cone < .75f) h = fminf(h, 34 + 34 * cone + r.f() * 14 + fabsf(z) * .018f); }
                if (home < 130) h = fminf(h, 40 + 12 * r.f());
                tall = h > 58;
                int style = tall ? 4 + r.i(4) : r.f() < .7f ? r.i(4) : 4 + r.i(4);
                if (tall && lots > 1) { w = fminf(w, 24); }
                add(x, 0, z, w, h, d, style);
                if (h > 40 && r.f() < .7f) add(x, h, z, w * r.r(.45f, .8f), r.r(4, 16), d * r.r(.45f, .8f), style);
                else add(x + r.r(-4, 4), h, z + r.r(-4, 4), 5, 3.4f, 6, 7);
                if (h > 88) beacons.push_back({{x, h + 14, z}, {1, .06f, .04f}, 1.6f});
            }
        }
    // landmark spire
    float y = 0;
    for (int k = 0; k < 11; k++) { float w = mixf(54, 14, powf(k / 11.f, 1.25f)), h = 33; add(430, y, -432, w, h, w, k % 5 == 4 ? 5 : 4); y += h; }
    beacons.push_back({{430, y + 8, -432}, {1, .06f, .04f}, 3});
    glGenVertexArrays(1, &vaoBld);
    glBindVertexArray(vaoBld);
    glBindBuffer(GL_ARRAY_BUFFER, vboCube);
    attr(0, 3, 24, 0); attr(1, 3, 24, 12);
    vboBld = staticBuf(GL_ARRAY_BUFFER, b.data(), b.size() * 4);
    attr(2, 4, 48, 0, 1); attr(3, 4, 48, 16, 1); attr(4, 4, 48, 32, 1);

    // traffic
    std::vector<float> c;
    auto car = [&](float axis, float line, float lo, float hi, int n) {
        for (int i = 0; i < n; i++) {
            bool f = r.f() < .5f;
            float lane = (r.f() < .5f ? 2.2f : 5.4f) * (f ? 1 : -1);
            float sp = r.r(8, 14) * (axis < .5f ? (f ? -1 : 1) : (f ? 1 : -1));
            c.insert(c.end(), {axis, line - (axis < .5f ? -lane : lane) * (axis < .5f ? 1.f : 1.f), r.f(), sp, lo, hi, r.f(), r.f() < .07f ? 1.f : 0.f});
            nCar++;
        }
    };
    for (int k = -9; k <= 8; k++) {
        float x = (k + .5f) * BX, rv = riverC(x);
        car(1, x, rv + 165, 500, abs(k) < 4 ? 26 : 12);
        car(1, x, -1800, rv - 165, 12);
    }
    for (int k = -8; k <= 3; k++) car(0, (k + .5f) * BZ, -1100, 1100, k > -6 ? 40 : 24);
    for (float x : {126.f, -294.f, 714.f}) car(2, x, riverC(x) - 168, riverC(x) + 168, 26);
    glGenVertexArrays(1, &vaoCar);
    glBindVertexArray(vaoCar);
    glBindBuffer(GL_ARRAY_BUFFER, vboCube);
    attr(0, 3, 24, 0); attr(1, 3, 24, 12);
    vboCar = staticBuf(GL_ARRAY_BUFFER, c.data(), c.size() * 4);
    attr(2, 4, 32, 0, 1); attr(3, 4, 32, 16, 1);
    for (int k = -7; k <= 6; k++)
        for (float z = -560; z < 260; z += 48)
            for (int s : {-1, 1}) if (fabsf(z - riverC(0)) > 150) streetLamps.push_back({{(k + .5f) * BX + s * 10.f, 8, z}, {1, .66f, .34f}, .55f});
    for (float x = -900; x < 900; x += 30) for (int s : {-1, 1}) streetLamps.push_back({{x, 6, riverC(x) + s * 134.f}, {1, .72f, .42f}, .8f});

    // hills: far ridge ring and the tower hill
    auto hn = [](float a, float s) { return sinf(a * 3 + s) * .5f + sinf(a * 7.3f + s * 2) * .28f + sinf(a * 17.1f + s * 3) * .13f + sinf(a * 41 + s) * .05f; };
    MeshB m;
    for (int ring = 0; ring < 2; ring++) {
        const int N = 180;
        for (int i = 0; i < N; i++) {
            float a = i * 2 * PI / N, b2 = (i + 1) * 2 * PI / N, R = ring ? 3000 : 2150;
            // integer frequencies keep the ring closed
            auto H = [&](float q) { return fmaxf(25, (ring ? 330 : 170) + (ring ? 190 : 110) * (sinf(q * 3 + ring) * .5f + sinf(q * 7 + ring * 2) * .28f + sinf(q * 17 + 1) * .16f + sinf(q * 41) * .06f)); };
            float ha = H(a), hb = H(b2);
            for (int k = 0; k < 4; k++) {
                float t0 = k / 4.f, t1 = (k + 1) / 4.f;
                auto P = [&](float q, float h, float t) { float w = 260 * (1 - t) + 40 * sinf(q * 29 + t * 5); return vec3(sinf(q) * (R - w), h * powf(t, .8f) - 5, -cosf(q) * (R - w)); };
                m.quad(P(a, ha, t0), P(b2, hb, t0), P(b2, hb, t1), P(a, ha, t1), {1, 1, 1, 0});
            }
        }
    }
    upPart(vaoHill, vboHill, nHill, m);
    MeshB t;
    const int G = 36;
    auto hill = [&](int i, int j) {
        float x = (i / float(G) * 2 - 1) * 330, z = (j / float(G) * 2 - 1) * 330, d = hypotf(x, z) / 330;
        float h = 165 * powf(fmaxf(0, 1 - d), 1.25f) + 16 * hn(x * .012f, z * .013f) * smooth(1, .6f, d);
        return vec3(-620 + x, h - 1, -1290 + z);
    };
    for (int j = 0; j < G; j++) for (int i = 0; i < G; i++) t.quad(hill(i, j), hill(i, j + 1), hill(i + 1, j + 1), hill(i + 1, j), {1, 1, 1, 0});
    upPart(vaoHill2, vboHill2, nHill2, t);
    MeshB tw;
    vec3 tb(-620, 158, -1290);
    tw.lathe(tb, {{13, 0}, {9, 12}, {5.5f, 30}, {5, 92}}, {.62f, .62f, .60f, .55f}, 24);
    tw.lathe(tb, {{5, 92}, {15, 101}, {17, 104}, {17, 110}, {15, 113}, {15, 119}, {10, 124}, {4, 127}}, {.70f, .70f, .70f, 1.f}, 28);
    tw.lathe(tb, {{3, 127}, {2.4f, 158}, {1.2f, 160}, {.8f, 205}}, {.75f, .25f, .2f, .35f}, 12);
    upPart(ptTower.vao, ptTower.vbo, ptTower.n, tw);
    beacons.push_back({tb + vec3(0, 206, 0), {1, .06f, .04f}, 3});
    MeshB br;
    int bi = 0;
    for (float x : {126.f, -294.f, 714.f}) {
        float z0 = riverC(x) - 168, z1 = riverC(x) + 168;
        br.beam({x, 7.6f, z0}, {x, 7.6f, z1}, 19, 1.8f, {.42f, .43f, .45f, .05f});
        for (int s : {-1, 1}) br.beam({x + s * 9.4f, 9.4f, z0}, {x + s * 9.4f, 9.4f, z1}, .5f, .9f, {.5f, .5f, .5f, 1});
        for (float z = z0 + 24; z < z1; z += 42) br.beam({x, 0, z}, {x, 7, z}, 14, 4, {.36f, .36f, .36f, .12f});
        if (bi != 1) {
            for (float pz : {z0 + 92, z1 - 92}) {
                for (int s : {-1, 1}) {
                    br.beam({x + s * 9.f, 0, pz}, {x + s * 5.f, 74, pz}, 2.6f, 3, {.8f, .8f, .8f, .7f});
                    for (int k = 1; k <= 7; k++) for (int q : {-1, 1}) br.beam({x + s * 5.4f, 72 - k * 3.f, pz}, {x + s * 9, 9, pz + q * k * 11.5f}, .42f, .42f, {.85f, .85f, .85f, .8f});
                }
                br.beam({x - 7, 44, pz}, {x + 7, 44, pz}, 2, 2, {.8f, .8f, .8f, .7f});
            }
        } else {
            for (int s : {-1, 1}) {
                vec3 p0;
                for (int k = 0; k <= 24; k++) {
                    float a = k / 24.f; vec3 p(x + s * 9.2f, 9 + 34 * (1 - powf(a * 2 - 1, 2)), mixf(z0 + 40, z1 - 40, a));
                    if (k) { br.beam(p0, p, 1.4f, 1.6f, {.25f, .5f, .75f, 1}); if (k % 2 == 0) br.beam({p.x, 9, p.z}, p, .3f, .3f, {.6f, .7f, .8f, .6f}); }
                    p0 = p;
                }
            }
        }
        bi++;
    }
    upPart(ptBridge.vao, ptBridge.vbo, ptBridge.n, br);
    glBindVertexArray(0);
    drones.resize(640);
    for (auto& d : drones) d.p = d.target = {r.r(-60, 60), 0, r.r(-30, 30)};
}

void World::buildSpace() {
    MeshB s;  // a small explorer ship, nose towards -z
    vec4 hull(.62f, .65f, .70f, 0), dark(.13f, .14f, .17f, 0), glow(.3f, .6f, 1, 1), win(1, .85f, .6f, 1);
    s.beam({0, 0, -7}, {0, 0, 8}, 3.4f, 2.2f, hull);
    s.beam({0, .1f, -11}, {0, 0, -7}, 1.8f, 1.2f, hull);
    s.beam({0, 1.4f, -3}, {0, 1.6f, 5}, 1.6f, 1.2f, hull);
    s.beam({-9, -.2f, 4.5f}, {9, -.2f, 4.5f}, 4.6f, .35f, hull);
    s.beam({-9, -.1f, 1}, {-9, -.1f, 8.5f}, 1.2f, 1.2f, dark);
    s.beam({9, -.1f, 1}, {9, -.1f, 8.5f}, 1.2f, 1.2f, dark);
    for (float x : {-9.f, 9.f, -1.f, 1.f}) s.beam({x, -.1f, 8.4f}, {x, -.1f, 8.8f}, .95f, .95f, glow);
    for (int k = 0; k < 6; k++) for (int q : {-1, 1}) s.beam({q * 1.68f, .35f, -5.5f + k * 1.7f}, {q * 1.74f, .35f, -4.8f + k * 1.7f}, .1f, .28f, win);
    s.beam({0, 1.9f, -3.3f}, {0, 1.9f, -2.9f}, 1.1f, .4f, win);
    upPart(ptShip.vao, ptShip.vbo, ptShip.n, s);
    glBindFramebuffer(GL_FRAMEBUFFER, planetFbo);
    for (int i = 0; i < 1; i++) {
        texPA[i] = makeTexture(2048, 1024, GL_RGBA8, GL_RGBA, GL_UNSIGNED_BYTE, nullptr, true, true);
        texPC[i] = makeTexture(2048, 1024, GL_R8, GL_RED, GL_UNSIGNED_BYTE, nullptr, true, true);
    }
    glBindFramebuffer(GL_FRAMEBUFFER, 0);
}
void World::bakePlanet(int k) {
    planetShown = k;
    glDisable(GL_DEPTH_TEST); glDisable(GL_CULL_FACE); glDisable(GL_BLEND);
    glBindFramebuffer(GL_FRAMEBUFFER, planetFbo);
    glBindVertexArray(vaoEmpty);
    pPlanetGen.use();
    pPlanetGen.f("uKind", (float)k);
    for (int ps = 0; ps < 2; ps++) {
        GLuint t = ps ? texPC[0] : texPA[0];
        glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, t, 0);
        glViewport(0, 0, 2048, 1024);
        pPlanetGen.f("uPass", (float)ps);
        glDrawArrays(GL_TRIANGLES, 0, 3);
        glBindTexture(GL_TEXTURE_2D, t);
        glGenerateMipmap(GL_TEXTURE_2D);
    }
    glBindFramebuffer(GL_FRAMEBUFFER, 0);
}

void World::buildForest() {
    // distant trees; the builder writes positions into forest_trees.bin: n * {x,y,z,h, layer,tint,flip,aspect}
    auto d = loadAsset("forest_trees.bin");
    nImp = (int)(d.size() / 32);
    if (!nImp) return;
    glGenVertexArrays(1, &vaoImp);
    glBindVertexArray(vaoImp);
    vboImp = staticBuf(GL_ARRAY_BUFFER, d.data(), d.size());
    attr(0, 4, 32, 0, 1); attr(1, 4, 32, 16, 1);
    glBindVertexArray(0);
}

// ------------------------------------------------------------------ environment
int World::timeOf() const {
    int t = set.time[set.scene];
    if (t != TM_REAL) return t;
    int m = localMinutes ? localMinutes() : 12 * 60;
    if (m < 5 * 60 + 30 || m >= 19 * 60 + 30) return TM_NIGHT;
    if (m < 10 * 60) return TM_MORNING;
    if (m < 17 * 60) return TM_NOON;
    return TM_SUNSET;
}
vec3 World::sunDirFor(int out, int tm) const {
    if (out == SC_SPACE) {
        if (set.event[SC_SPACE] == EV_ECLIPSE || (set.scene == SC_HOME && set.event[SC_HOME] == EV_ECLIPSE)) return normalize({-.30f, .335f, -1});
        return normalize({.92f, .42f, -.16f});
    }
    auto d = [](float az, float el) { return vec3(sinf(az) * cosf(el), sinf(el), -cosf(az) * cosf(el)); };
    const float D = PI / 180;
    switch (tm) {
        case TM_MORNING: return d(62 * D, 24 * D);
        case TM_NOON: return d(38 * D, 56 * D);
        case TM_SUNSET: return d(-24 * D, 9 * D);
        default: return d(28 * D, 34 * D);
    }
}
EnvParams World::computeEnv(int out, int tm, int wx) const {
    EnvParams e;
    if (out == SC_SPACE) {
        e.zen = e.hor = e.gnd = vec3(.004f, .005f, .009f);
        e.sunC = vec3(2.6f, 2.45f, 2.25f);
        if (sunDirFor(out, tm).x < 0) e.sunC = e.sunC * .10f;
        e.stars = 1; e.wind = 0; e.exposure = 1; e.night = 1;
        return e;
    }
    switch (tm) {
        case TM_MORNING:
            e.zen = {.20f, .40f, .80f}; e.hor = {.98f, .80f, .64f}; e.gnd = {.20f, .19f, .15f}; e.sunC = {3.0f, 2.25f, 1.5f};
            e.cloudL = {1.25f, 1.10f, .98f}; e.cloudD = {.48f, .50f, .60f}; e.fog = out == SC_FOREST ? .0062f : .00016f; e.exposure = .78f; break;
        case TM_NOON:
            e.zen = {.13f, .33f, .85f}; e.hor = {.60f, .80f, 1.02f}; e.gnd = {.24f, .25f, .20f}; e.sunC = {3.3f, 3.1f, 2.75f};
            e.cloudL = {1.5f, 1.5f, 1.5f}; e.cloudD = {.55f, .62f, .74f}; e.fog = out == SC_FOREST ? .0022f : .00010f; e.exposure = out == SC_CITY ? .56f : .66f; break;
        case TM_SUNSET:
            e.zen = {.13f, .19f, .45f}; e.hor = {1.35f, .60f, .28f}; e.gnd = {.16f, .11f, .10f}; e.sunC = {2.9f, 1.32f, .55f};
            e.cloudL = {1.55f, .74f, .46f}; e.cloudD = {.28f, .20f, .30f}; e.fog = out == SC_FOREST ? .006f : .00018f; e.night = .25f; e.cityLit = .38f; e.exposure = .85f; break;
        default:
            e.zen = {.0045f, .0085f, .024f}; e.hor = {.017f, .027f, .055f}; e.gnd = {.006f, .008f, .012f}; e.sunC = {.105f, .135f, .215f};
            e.cloudL = {.050f, .062f, .095f}; e.cloudD = {.010f, .013f, .024f}; e.fog = out == SC_FOREST ? .006f : .00012f; e.night = 1; e.cityLit = 1; e.stars = 1; e.exposure = 1.35f;
    }
    e.cover = .30f;
    float gray = 0, dim = 1;
    switch (wx) {
        case WX_CLEAR: e.wind = .30f; break;
        case WX_CLOUDY: e.cover = .78f; e.overcast = .55f; gray = .45f; dim = .85f; e.wind = .55f; e.stars *= .25f; break;
        case WX_FOG: e.cover = .55f; e.overcast = .75f; gray = .7f; dim = .85f; e.fog = out == SC_FOREST ? .050f : .0021f; e.wind = .12f; e.stars *= .1f; break;
        case WX_RAIN: e.cover = 1; e.overcast = 1; gray = .85f; dim = .55f; e.fog = fmaxf(e.fog * 1.6f, out == SC_FOREST ? .014f : .00055f); e.rain = .7f; e.wet = 1; e.wind = .55f; e.stars = 0; break;
        case WX_STORM: e.cover = 1; e.overcast = 1; gray = .9f; dim = .33f; e.fog = fmaxf(e.fog * 1.8f, out == SC_FOREST ? .018f : .00075f); e.rain = 1; e.wet = 1; e.wind = 1; e.stars = 0; break;
        case WX_SNOW: e.cover = .97f; e.overcast = .9f; gray = .8f; dim = .85f; e.fog = fmaxf(e.fog * 1.5f, out == SC_FOREST ? .014f : .00060f); e.snow = 1; e.wind = .22f; e.stars = 0; break;
    }
    if (set.season == SE_WINTER && out == SC_FOREST) e.snow = 1;
    auto g = [&](vec3 c, float k) { float l = lum(c); return mix(c, vec3(l * .93f, l * .98f, l * 1.06f), gray * k) * dim; };
    float hl = lum(e.hor);
    e.zen = mix(g(e.zen, 1), vec3(hl * .62f, hl * .67f, hl * .75f) * dim, e.overcast * .8f);
    e.hor = g(e.hor, .85f);
    e.gnd = g(e.gnd, .8f);
    e.cloudL = mix(g(e.cloudL, 1), g(e.cloudL, 1) * .72f, e.overcast);
    e.cloudD = mix(g(e.cloudD, 1), g(e.cloudL, 1) * .8f, e.overcast * .55f);
    e.sunC = e.sunC * (1 - .94f * e.overcast);
    if (e.snow > 0) e.gnd = mix(e.gnd, e.hor * .75f, .7f);
    return e;
}
static EnvParams lerpEnv(const EnvParams& a, const EnvParams& b, float t) {
    EnvParams r;
    const float *x = (const float*)&a, *y = (const float*)&b;
    float* z = (float*)&r;
    for (size_t i = 0; i < sizeof(EnvParams) / 4; i++) z[i] = mixf(x[i], y[i], t);
    return r;
}
void World::changed(bool sky) {
    if (sky) skyDirty = true;
    probeDirty = true;
    if (onSave) onSave();
}
void World::goTo(int s, bool instant) {
    if (!instant) { if (s != set.scene) { pendingScene = s; gAudio.whoosh++; } return; }
    set.scene = s;
    if (!keepRig) { rigPos = {0, 0, 0}; rigYaw = 0; if (s == SC_HOME) { rigPos = {-.6f, 0, .9f}; rigYaw = -.45f; } menuPlace = true; }
    keepRig = false;
    fw.clear(); shells.clear(); mets.clear();
    for (float& e : evAmt) e = 0;
    settle();
    changed();
}
void World::settle() {
    int o = outdoor();
    envT = computeEnv(o, timeOf(), set.weather[set.scene]);
    env = envT;
    sunDir = sunDirT = sunDirFor(o, timeOf());
    sunFade = 1;
    curtain = set.curtainClosed; fridgeA = set.fridge; lampA = set.ceiling; moodA = set.mood; tvA = set.tv > 0; deckA = set.deckLight; fireA = set.campfire; terrA = set.terraceLight;
    leafDensity = set.season == SE_WINTER ? .12f : 1;
    if (o == SC_SPACE && planetShown != set.planet) bakePlanet(set.planet);
    planetFade = 1;
    applyLights();
    skyNow();
    shadowDirty = true; probeDirty = true; probeOk = false;
}

void World::applyLights() {
    int o = outdoor();
    static const vec3 seasonC[4] = {{1.75f, .78f, 1.02f}, {.42f, .62f, .16f}, {1.45f, .55f, .10f}, {.62f, .58f, .50f}};
    static const float seasonA[4] = {.86f, .0f, .88f, .6f};
    seasonTint = vec4(seasonC[set.season], seasonA[set.season]);
    vec3 amb = env.zen * .62f + env.hor * .42f + mix(env.cloudD, env.cloudL, .5f) * (.30f * env.cover);
    float cur = 1 - .93f * curtain;
    vec3 fl = vec3(.62f, .68f, 1) * flash;
    amb = amb + fl * .5f;
    vec3 sun = env.sunC * sunFade;
    bool indoor = set.scene == SC_HOME || set.scene == SC_SPACE;
    fu.sunDir = vec4(sunDir, 1);
    fu.sunCol = vec4(sun, lum(sun) > .02f ? 1.f : 0.f);
    fu.skyAmb = vec4(amb, 0);
    fu.gndAmb = vec4(env.gnd + env.hor * .06f, 0);
    fu.horizon = vec4(env.hor, env.cover);
    fu.fog = vec4(env.fog, o == SC_FOREST ? .06f : o == SC_CITY ? .0035f : 0, o == SC_SPACE ? 0 : 1, 0);
    fu.wx = vec4(env.rain, env.snow, env.wet, env.wind);
    fu.time = vec4(fmodf(time, 3600), skyMix, env.night, env.cityLit);
    fu.season = seasonTint;
    static const float br[] = {.45f, .62f, .80f, 1.f, 1.25f, 1.5f};
    fu.misc = vec4(env.exposure * br[std::max(0, std::min(5, set.brightness))], leafDensity, 1, flash * .35f);
    for (auto& l : fu.lm) l = {};
    for (int i = 0; i < 3; i++) { fu.pl[i] = {0, -100, 0, .1f}; fu.plc[i] = {}; }
    static const vec3 moods[] = {{1.f, .52f, .22f}, {1.f, .28f, .42f}, {.45f, .30f, 1.f}, {.15f, .55f, 1.f}, {.25f, 1.f, .55f}};
    moodC = moods[set.moodColor % 5];
    vec3 ceilC(.86f, .74f, .60f);
    float fl1 = .86f + .08f * sinf(time * 7.3f) + .06f * sinf(time * 12.7f + 1);
    if (set.scene == SC_HOME) {
        fu.lm[0] = vec4(amb * (1.55f * cur) + vec3(.0025f, .003f, .004f), 0);
        fu.lm[1] = vec4(ceilC * (1.0f * lampA), 0);
        fu.lm[2] = vec4(moodC * (1.0f * moodA), 0);
        // the bounce light was baked for a sun shining through the window
        float in = smooth(.02f, .25f, -sunDir.z) * smooth(1.1f, .5f, sunDir.y);
        fu.lm[3] = vec4(sun * (in * cur * .85f), 0);
        fu.sunCol = vec4(sun, (lum(sun) > .02f && curtain < .98f) ? 1.f : 0.f);
        tvC = set.tv == 1 ? vec3(1, .45f, .14f) * fl1 : set.tv == 2 ? vec3(.15f, .55f, .75f) : set.tv == 3 ? vec3(.12f, .55f, .42f) : vec3(.85f, .5f, .35f);
        if (Node* n = sc[SC_HOME].node("tv_screen")) {
            vec3 c = (n->lo + n->hi) * .5f;
            fu.pl[2] = vec4(c.x, c.y, c.z + .25f, 4.2f);
            fu.plc[2] = vec4(tvC * (.24f * tvA), 0);
        }
    } else if (set.scene == SC_SPACE) {
        vec3 pc[4] = {{.35f, .55f, 1}, {1, .82f, .55f}, {1, .5f, .3f}, {.55f, .85f, 1}};
        fu.lm[0] = vec4(pc[set.planet % 4] * .16f + vec3(.02f, .02f, .035f), 0);
        fu.lm[1] = vec4(vec3(1.f, .80f, .60f) * (.75f * deckA), 0);
        fu.lm[2] = vec4(vec3(.30f, .55f, 1.f) * (.55f * (.35f + .65f * deckA)), 0);
    } else if (set.scene == SC_CITY) {
        fu.lm[0] = vec4(amb * 1.0f, 0);
        fu.lm[1] = vec4(vec3(1.f, .70f, .40f) * (.95f * terrA * fmaxf(env.cityLit, .15f)), 0);
        fu.lm[2] = vec4(vec3(1.f, .62f, .36f) * (.05f * env.cityLit), 0);
    }
    if (o == SC_FOREST) {
        vec3 off = set.scene == SC_HOME ? HOME_FOREST_OFF : vec3();
        fu.pl[0] = vec4(FIRE_POS + off + vec3(.03f * sinf(time * 9), .42f, .03f * cosf(time * 8)), 13);
        fu.plc[0] = vec4(vec3(2.6f, 1.05f, .28f) * (fireA * fl1 * (.35f + .65f * env.night) * (1 - .6f * env.rain)), 0);
    }
    if (lum(burstLight) > .002f) { fu.pl[1] = vec4(burstPos, 900); fu.plc[1] = vec4(burstLight * 9000, 0); }
    (void)indoor;
}

// ------------------------------------------------------------------ sky
static mat4 cubeFace(int f) {
    static const vec3 fw[6] = {{1, 0, 0}, {-1, 0, 0}, {0, 1, 0}, {0, -1, 0}, {0, 0, 1}, {0, 0, -1}};
    static const vec3 up[6] = {{0, -1, 0}, {0, -1, 0}, {0, 0, 1}, {0, 0, -1}, {0, -1, 0}, {0, -1, 0}};
    vec3 z = -fw[f], x = normalize(cross(up[f], z)), y = cross(z, x);
    return basis(x, y, z, {0, 0, 0});
}
void World::skyTileRender(int cube, int tile, int tiles) {
    int f = tile / tiles, t = tile % tiles;
    glBindFramebuffer(GL_FRAMEBUFFER, skyFbo);
    glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_CUBE_MAP_POSITIVE_X + f, skyCube[cube], 0);
    glViewport(0, 0, 1024, 1024);
    glEnable(GL_SCISSOR_TEST);
    int h = 1024 / tiles;
    glScissor(0, t * h, 1024, h);
    glDisable(GL_DEPTH_TEST); glDisable(GL_CULL_FACE); glDisable(GL_BLEND);
    glBindVertexArray(vaoEmpty);
    bool sp = outdoor() == SC_SPACE;
    Program& p = sp ? pNebGen : pSkyGen;
    p.use();
    p.m("uFace", cubeFace(f));
    if (sp) {
        static const vec3 N[4][3] = {{{.10f, .03f, .20f}, {.03f, .06f, .24f}, {.42f, .16f, .36f}}, {{.01f, .10f, .13f}, {.02f, .05f, .16f}, {.16f, .42f, .38f}},
                                     {{.16f, .07f, .03f}, {.10f, .03f, .08f}, {.52f, .32f, .12f}}, {{.012f, .015f, .03f}, {.01f, .012f, .025f}, {.05f, .05f, .07f}}};
        auto& n = N[set.nebula % 4];
        p.f("nA", n[0]); p.f("nB", n[1]); p.f("nC", n[2]);
    } else {
        const EnvParams& e = envT;
        p.f("kZen", e.zen); p.f("kHor", e.hor); p.f("kGnd", e.gnd); p.f("kSunC", e.sunC); p.f("kSunD", sunDirT);
        p.f("kCloudL", e.cloudL); p.f("kCloudD", e.cloudD);
        p.f("kP", {e.cover, e.night, fmodf(time, 20000) * .55f + 40, e.stars * (outdoor() == SC_FOREST ? 1.f : .25f)});
        p.f("kQ", {e.overcast, outdoor() == SC_CITY ? .055f * e.cityLit * (1 + e.overcast) : 0, 0, 0});
    }
    glDrawArrays(GL_TRIANGLES, 0, 3);
    glDisable(GL_SCISSOR_TEST);
    glBindFramebuffer(GL_FRAMEBUFFER, 0);
}
void World::skyNow() {
    for (int i = 0; i < 6; i++) skyTileRender(skyCur, i, 1);
    glBindTexture(GL_TEXTURE_CUBE_MAP, skyCube[skyCur]);
    glGenerateMipmap(GL_TEXTURE_CUBE_MAP);
    skyMix = skyCur;
    skyTile = 0; skyBlend = false; skyDirty = false; skyHold = 0;
}
// The sky is painted a strip per frame into the hidden cube map, then cross-faded in.
void World::skyUpdate(float dt) {
    const int TL = 8, N = 6 * TL;
    if (skyBlend) {
        float tgt = float(1 - skyCur);
        skyMix = approach(skyMix, tgt, dt / 2.2f);
        if (skyMix == tgt) { skyCur = 1 - skyCur; skyBlend = false; skyTile = 0; skyHold = 0; }
        return;
    }
    skyHold += dt;
    bool sp = outdoor() == SC_SPACE;
    if (skyTile == 0 && !skyDirty && (sp || skyHold < .4f)) return;
    if (skyTile == 0) skyDirty = false;
    else if (skyDirty) { skyTile = 0; skyDirty = false; }   // settings changed mid-way: start over
    if (skyTile < N) { skyTileRender(1 - skyCur, skyTile, TL); skyTile++; return; }
    glBindTexture(GL_TEXTURE_CUBE_MAP, skyCube[1 - skyCur]);
    glGenerateMipmap(GL_TEXTURE_CUBE_MAP);
    skyBlend = true;
    probeDirty = true;
}

// ------------------------------------------------------------------ shadow + probe
bool World::culled(const Node& n, const mat4& M) const {
    vec3 c[8];
    for (int i = 0; i < 8; i++) c[i] = xform(M, {i & 1 ? n.hi.x : n.lo.x, i & 2 ? n.hi.y : n.lo.y, i & 4 ? n.hi.z : n.lo.z});
    for (int e = 0; e < nEye; e++) {
        const float* v = fu.vp[e].m;
        bool out = false;
        for (int pl = 0; pl < 5 && !out; pl++) {
            int cnt = 0;
            for (auto& p : c) {
                float x = v[0] * p.x + v[4] * p.y + v[8] * p.z + v[12], y = v[1] * p.x + v[5] * p.y + v[9] * p.z + v[13], w = v[3] * p.x + v[7] * p.y + v[11] * p.z + v[15];
                float d = pl == 0 ? w + x : pl == 1 ? w - x : pl == 2 ? w + y : pl == 3 ? w - y : w;
                cnt += d < 0;
            }
            out = cnt == 8;
        }
        if (!out) return false;
    }
    return true;
}
void World::renderShadow() {
    shadowDirty = false;
    float R = set.scene == SC_FOREST ? 19 : set.scene == SC_HOME ? 4.4f : 7.5f;
    vec3 c = set.scene == SC_FOREST ? vec3(0, 1, -4) : set.scene == SC_HOME ? vec3(0, 1.2f, 0) : vec3(0, 1, 0);
    mat4 v = lookAt(c + sunDir * 60, c, {0, 1, 0});
    shadowM = ortho(-R, R, -R, R, 20, 100) * v;
    fu.shadow = shadowM;
    glBindFramebuffer(GL_FRAMEBUFFER, shadowFbo);
    glViewport(0, 0, 2048, 2048);
    glEnable(GL_DEPTH_TEST); glDepthMask(GL_TRUE); glDisable(GL_CULL_FACE); glDisable(GL_BLEND);
    glClear(GL_DEPTH_BUFFER_BIT);
    glEnable(GL_POLYGON_OFFSET_FILL);
    glPolygonOffset(1.5f, 3);
    Scene& s = sc[set.scene];
    glBindVertexArray(vaoScene);
    for (auto& n : s.nodes) {
        if (n.mat < 0 || !n.visible) continue;
        Material& m = s.mats[n.mat];
        if (m.flags & (MF_BLEND | MF_GLASS | MF_NOSHADOW | MF_SCREEN | MF_TERRAIN)) continue;
        int var = V_DEPTH | (m.flags & (MF_ALPHA | MF_FOLIAGE) ? V_LEAF : 0) | (n.instCount ? V_INST : 0);
        Program& p = std_(var, false);
        p.use();
        p.m("uLightVP", shadowM);
        p.m("uM", n.xf);
        p.f("uUVx", {1, 1, 0, 0});
        p.f("uCut", .45f);
        p.i("uBase", 0);
        glActiveTexture(GL_TEXTURE0);
        glBindTexture(GL_TEXTURE_2D, m.tex[0] >= 0 ? s.tex[m.tex[0]] : 0);
        bindSceneVertex(s, n);
        if (n.instCount) glDrawElementsInstanced(GL_TRIANGLES, n.indexCount, GL_UNSIGNED_INT, (void*)(size_t(n.firstIndex) * 4), n.instCount);
        else glDrawElements(GL_TRIANGLES, n.indexCount, GL_UNSIGNED_INT, (void*)(size_t(n.firstIndex) * 4));
    }
    glDisable(GL_POLYGON_OFFSET_FILL);
    glBindVertexArray(0);
    glBindFramebuffer(GL_FRAMEBUFFER, 0);
}
void World::renderProbeFace(int f) {
    int tgt = 1 - probeCur;
    glBindFramebuffer(GL_FRAMEBUFFER, probeFbo);
    glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_CUBE_MAP_POSITIVE_X + f, probe[tgt], 0);
    glFramebufferRenderbuffer(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, GL_RENDERBUFFER, probeDepth);
    glViewport(0, 0, 256, 256);
    glEnable(GL_DEPTH_TEST); glDepthMask(GL_TRUE);
    glClearColor(0, 0, 0, 1);
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT);
    vec3 e = set.scene == SC_HOME ? vec3(.2f, 1.25f, .2f) : vec3(0, 1.4f, 0);
    mat4 cf = cubeFace(f);
    mat4 v = rigidInverse(basis({cf.m[0], cf.m[1], cf.m[2]}, {cf.m[4], cf.m[5], cf.m[6]}, {cf.m[8], cf.m[9], cf.m[10]}, e));
    FrameU sv = fu;
    int ne = nEye;
    nEye = 1;
    fu.vp[0] = fu.vp[1] = perspectiveTan(-1, 1, -1, 1, .05f, 1000) * v;
    fu.eye[0] = fu.eye[1] = vec4(e, 1);
    fu.misc.x = .8f;    // probe stores tone-mapped colour, good enough for reflections
    fu.misc.z = 0;
    uploadFrame();
    glFrontFace(GL_CCW);
    drawNodes(sc[set.scene], 0, mat4(), true);
    drawSky(true);
    fu = sv;
    nEye = ne;
    glBindFramebuffer(GL_FRAMEBUFFER, 0);
}

// ------------------------------------------------------------------ update
bool World::walkable(float x, float z) const {
    const float R = .24f;
    if (set.scene == SC_HOME) { if (fabsf(x) > 3.3f - R || fabsf(z) > 2.0f - R) return false; }
    else if (set.scene == SC_SPACE) { if (hypotf(x, z) > 3.9f) return false; }
    else if (set.scene == SC_CITY) { if (fabsf(x) > 4.6f || z < -3.55f || z > 3.2f) return false; }
    else { if (hypotf(x, z - .5f) > 7.5f || z < -5.2f) return false; }
    for (auto& n : sc[set.scene].nodes)
        if (!strncmp(n.name, "col", 3) && x > n.lo.x - R && x < n.hi.x + R && z > n.lo.z - R && z < n.hi.z + R) return false;
    return true;
}
void World::openMenu(bool o) {
    if (o && !menu) { menuPlace = true; gAudio.chime++; }
    menu = o;
}

void World::snapTurn(float a) {   // about the head, so the viewer stays exactly where they are
    vec3 off = headPos - rigPos; off.y = 0;
    vec3 r2 = rotate(yawQuat(a), off);
    rigPos = rigPos + off - r2;
    rigYaw += a;
    vig = 1;
}

void World::update(float dt, const mat4& headLocal, const InputState& in) {
    dt = clampf(dt, 0, .05f);
    time += dt;
    if (!ready) return;
    // scene switch behind a short fade
    if (pendingScene >= 0) {
        fade = approach(fade, 1, dt / .35f);
        if (fade >= 1) { int s = pendingScene; pendingScene = -1; goTo(s, true); }
    } else fade = approach(fade, 0, dt / .9f);

    int o = outdoor(), wx = set.weather[set.scene], tm = timeOf();
    if (tm != tmNow || wx != wxNow) { tmNow = tm; wxNow = wx; skyDirty = true; }
    envT = computeEnv(o, tm, wx);
    env = lerpEnv(env, envT, 1 - expf(-dt * 1.1f));
    // never sweep the sun across the sky: dim it, move it, bring it back
    vec3 d = sunDirFor(o, tm);
    if (length(d - sunDirT) > .001f) { sunDirT = d; skyDirty = true; }
    if (length(sunDirT - sunDir) > .001f) {
        sunFade = approach(sunFade, 0, dt / 1.1f);
        if (sunFade == 0) { sunDir = sunDirT; shadowDirty = true; }
    } else sunFade = approach(sunFade, 1, dt / 1.6f);

    auto to = [&](float& v, bool on, float t) { float p = v; v = approach(v, on ? 1.f : 0.f, dt / t); if (p != v) probeDirty = true; };
    to(lampA, set.ceiling, .5f); to(moodA, set.mood, .8f); to(tvA, set.tv > 0, .6f); to(deckA, set.deckLight, .9f); to(terrA, set.terraceLight, .8f); to(fireA, set.campfire, 1.4f);
    { float p = curtain; curtain = approach(curtain, set.curtainClosed, dt / 2.4f); if (p != curtain) { probeDirty = true; if (curtain == 0 || curtain == 1) shadowDirty = true; else if (int(p * 14) != int(curtain * 14)) shadowDirty = true; } }
    fridgeA = approach(fridgeA, set.fridge, dt / .9f);
    washSpd = approach(washSpd, set.washer, dt / 2.5f);
    washA += washSpd * dt * 4.2f;
    leafDensity = approach(leafDensity, set.season == SE_WINTER ? .12f : 1.f, dt / 2);
    if (o == SC_SPACE && planetShown != set.planet) { planetFade = approach(planetFade, 0, dt / .7f); if (planetFade == 0) bakePlanet(set.planet); }
    else planetFade = approach(planetFade, 1, dt / 1.2f);

    // soft, slow lightning: a glow rather than a strobe
    if (wx == WX_STORM && o != SC_SPACE) {
        nextFlash -= dt;
        if (nextFlash < 0) { nextFlash = 9 + 13 * rng.f(); flashT = 1.3f; thunderIn = .9f + 2.2f * rng.f(); }
    }
    flashT = fmaxf(0, flashT - dt);
    flash = flashT > 0 ? smooth(1.3f, 1.12f, flashT) * smooth(0, 1.05f, flashT) * .55f : 0;
    if (thunderIn > 0 && (thunderIn -= dt) <= 0) gAudio.thunder++;

    if (set.autoChange) {
        autoT -= dt;
        if (autoT < 0) {
            autoT = 150 + 120 * rng.f();
            int s = set.scene;
            if (o == SC_SPACE) { static const int ev[] = {EV_METEOR, EV_COMET, EV_FLEET, EV_SUPERNOVA, EV_NONE}; set.event[s] = ev[rng.i(5)]; if (rng.f() < .35f) set.nebula = rng.i(4); }
            else {
                static const int w[] = {WX_CLEAR, WX_CLEAR, WX_CLOUDY, WX_RAIN, WX_FOG, WX_SNOW, WX_CLOUDY};
                set.weather[s] = w[rng.i(7)];
                if (set.time[s] != TM_REAL && rng.f() < .5f) set.time[s] = 1 + rng.i(4);
                set.event[s] = o == SC_CITY && rng.f() < .4f ? (rng.f() < .5f ? EV_FIREWORKS : EV_DRONES) : o == SC_FOREST && rng.f() < .3f ? EV_AURORA : EV_NONE;
            }
            changed();
        }
    }

    // --- locomotion: head-relative walking, snap turn, edge vignette while moving
    rig = translation(rigPos) * rotationY(rigYaw);
    head = rig * headLocal;
    headPos = {head.m[12], head.m[13], head.m[14]};
    if (fabsf(in.stickR.x) > .7f && snapReady) {
        snapReady = false;
        snapTurn(in.stickR.x > 0 ? -PI / 6 : PI / 6);
    } else if (fabsf(in.stickR.x) < .35f) snapReady = true;
    float sm = hypotf(in.stickL.x, in.stickL.y);
    if (sm > .18f && !menu) {
        vec3 f(-head.m[8], 0, -head.m[10]);
        f = normalize(f);
        vec3 r(-f.z, 0, f.x);
        vec3 mvv = (r * in.stickL.x + f * in.stickL.y) * (1.25f * dt * smooth(.15f, .9f, sm));
        // axis-separated so walls are slid along; allow leaving when already inside something
        bool was = walkable(headPos.x, headPos.z);
        if (walkable(headPos.x + mvv.x, headPos.z) || !was) rigPos.x += mvv.x;
        if (walkable(headPos.x, headPos.z + mvv.z) || !was) rigPos.z += mvv.z;
        vig = approach(vig, .85f, dt * 4);
    } else vig = approach(vig, 0, dt * 3);
    rigPos.x = clampf(rigPos.x, -12, 12); rigPos.z = clampf(rigPos.z, -12, 12);
    rig = translation(rigPos) * rotationY(rigYaw);
    head = rig * headLocal;
    headPos = {head.m[12], head.m[13], head.m[14]};

    lastIn = in;
    updateEvents(dt);
    updateUi(dt, in);
    applyLights();
    skyUpdate(dt);

    // --- sound targets
    AudioParams& a = gAudio;
    bool ind = set.scene == SC_HOME;
    bool forest = o == SC_FOREST, city = o == SC_CITY, space = o == SC_SPACE;
    float live = 1 - fade * .8f;
    a.master = set.volume / 10.f * live;
    a.wind = space ? 0 : env.wind * (forest ? .8f : .55f);
    a.rain = env.rain;
    a.birds = forest ? (1 - env.night) * (1 - env.rain) * (1 - .7f * env.snow) * (tm == TM_MORNING ? 1.f : .6f) : 0;
    a.crickets = forest ? smooth(.6f, 1, env.night) * (1 - env.rain) * (1 - env.snow) : 0;
    a.fire = (forest ? fireA * (ind ? .3f : 1) * (1 - .5f * env.rain) : 0) + (ind && set.tv == 1 ? tvA * .55f : 0);
    a.city = city ? (ind ? .6f : .8f) : 0;
    a.space = space ? 1 : 0;
    a.water = (forest ? .8f * (1 - env.snow) : 0) + (ind && set.tv == 4 ? .8f * tvA : 0);
    a.room = ind ? 1.f : 0;
    a.indoor = ind ? .85f : 0;
    a.pad = space ? .9f : ind && set.tv == 3 ? .5f * tvA : 0;
    a.washer = ind ? washSpd * .6f : 0;
}

// ------------------------------------------------------------------ events
void World::droneTargets(int shape) {
    Rng r(shape * 31 + 5);
    int n = (int)drones.size();
    for (int i = 0; i < n; i++) {
        float u = (i + .5f) / n; vec3 p, c;
        float ga = i * 2.39996f;
        switch (shape) {
            case 0: { float t = u * 2 * PI * 5, s = 1 - .16f * (i % 5); p = vec3(16 * powf(sinf(t), 3), 13 * cosf(t) - 5 * cosf(2 * t) - 2 * cosf(3 * t) - cosf(4 * t), r.r(-1, 1)) * (2.3f * s); c = mix(vec3(1, .08f, .22f), vec3(1, .45f, .6f), 1 - s); break; }
            case 1: { float y = 1 - 2 * u, q = sqrtf(1 - y * y); bool ring = i % 3 == 0; if (ring) { float t = u * 2 * PI * 3; float R = 44 + 4 * (i % 6 > 2); p = {cosf(t) * R, sinf(t) * R * .30f + cosf(t) * 10, sinf(t) * R * .6f}; c = {1, .72f, .25f}; } else { p = vec3(cosf(ga) * q, y, sinf(ga) * q) * 25; c = mix(vec3(.15f, .5f, 1), vec3(.3f, 1, .9f), y * .5f + .5f); } break; }
            case 2: {  // whale
                float t = r.f(), k = r.f() * 2 * PI; float x = mixf(-34, 30, t); float th = 11 * powf(sinf(PI * powf(1 - t, .62f)), .8f);
                p = {x, cosf(k) * th + 4 * sinf(t * 3), sinf(k) * th * .7f}; if (i % 9 == 0) { float s = r.r(-1, 1); p = {-34 - 13 * fabsf(s), 7 + 8 * fabsf(s), s * 15}; } if (i % 14 == 1) { float s = r.f(); p = {12 - 7 * s, -9 - 13 * s, 7 + 6 * s}; }
                c = cosf(k) < -.35f ? vec3(.9f, .95f, 1) : vec3(.10f, .42f, 1); break; }
            case 3: { float t = u * 6 * PI; float R = 6 + 28 * u; float s = i % 2 ? 1 : -1; p = {cosf(t) * R * .7f * s, 38 - u * 74, sinf(t) * R * .7f}; c = i % 7 == 0 ? vec3(1, .8f, .2f) : i % 11 == 0 ? vec3(1, .1f, .1f) : vec3(.08f, 1, .3f); break; }
            default: { float t = u * 2 * PI; int k = i % 8; float R = 10 + 4 * k; float pet = 1 + .35f * cosf(6 * t); p = {cosf(t) * R * pet, sinf(t) * R * pet, -2.f * k}; c = mix(vec3(1, .8f, .3f), vec3(.8f, .15f, 1), k / 7.f); }
        }
        drones[i].target = p; drones[i].ct = c; drones[i].delay = r.f() * 1.8f;
    }
}
void World::updateEvents(float dt) {
    int ev = set.event[set.scene], o = outdoor();
    bool space = o == SC_SPACE, city = o == SC_CITY;
    for (int i = 0; i < 10; i++) evAmt[i] = approach(evAmt[i], i == ev ? 1.f : 0.f, dt / 2.5f);
    evT += dt;
    // shooting stars: frequent as an event, rare otherwise at night
    nextMet -= dt;
    bool night = space || (env.stars > .5f);
    if (nextMet < 0 && night) {
        nextMet = ev == EV_METEOR ? .25f + .9f * rng.f() : 14 + 25 * rng.f();
        Met m;
        float az = rng.r(-1.25f, 1.25f), el = space ? rng.r(.05f, .9f) : rng.r(.35f, .95f), R = 620;
        m.p = vec3(sinf(az) * cosf(el), sinf(el), -cosf(az) * cosf(el)) * R;
        vec3 v = normalize(vec3(-.8f, -.42f, .15f) + vec3(rng.r(-.12f, .12f), rng.r(-.1f, .1f), 0));
        m.life = rng.r(.9f, 1.9f); m.v = v * rng.r(130, 260); m.t = 0; m.s = rng.r(.6f, 1.5f);
        mets.push_back(m);
    }
    for (auto& m : mets) { m.t += dt; m.p = m.p + m.v * dt; }
    mets.erase(std::remove_if(mets.begin(), mets.end(), [](const Met& m) { return m.t > m.life; }), mets.end());

    // fireworks over the river
    vec3 off = set.scene == SC_HOME ? vec3(0, -HOME_H, 0) : vec3(0, -CITY_H, 0);
    nextShell -= dt;
    if (ev == EV_FIREWORKS && city && nextShell < 0) {
        nextShell = rng.f() < .25f ? .35f : 1.0f + 1.3f * rng.f();
        Shell s;
        s.p = off + vec3(rng.r(-190, 190), 4, -640 + rng.r(-40, 40));
        s.v = {rng.r(-9, 9), rng.r(108, 138), 0}; s.t = 0; s.fuse = 1.9f + .5f * rng.f(); s.style = rng.i(4);
        static const vec3 cc[] = {{1, .35f, .12f}, {.25f, .55f, 1}, {.25f, 1, .4f}, {1, .25f, .6f}, {1, .8f, .35f}, {.7f, .35f, 1}, {.9f, .95f, 1}};
        s.c = cc[rng.i(7)];
        shells.push_back(s);
    }
    burstLight = burstLight * expf(-dt * 2.6f);
    for (auto& s : shells) {
        s.t += dt; s.v.y -= 32 * dt; s.p = s.p + s.v * dt;
        if (s.t > s.fuse && fw.size() < 1500) {
            int n = s.style == 3 ? 90 : 130;
            float sp = rng.r(62, 92);
            for (int i = 0; i < n; i++) {
                float y = 1 - 2 * (i + .5f) / n, q = sqrtf(1 - y * y), a = i * 2.39996f;
                vec3 dir(cosf(a) * q, y, sinf(a) * q);
                Fw f; f.p = s.p; f.t = 0; f.kind = s.style;
                f.v = dir * (sp * (s.style == 1 ? (i % 2 ? 1.f : .5f) : rng.r(.9f, 1.05f)));
                f.life = s.style == 2 ? rng.r(2.8f, 3.6f) : rng.r(1.7f, 2.4f);
                f.c = s.style == 2 ? vec3(1, .62f, .22f) : s.style == 1 && i % 2 ? vec3(1, .85f, .5f) : s.c; f.s = s.style == 3 ? 1.5f : 1.1f;
                fw.push_back(f);
            }
            burstLight = burstLight + s.c * .8f; burstPos = s.p;
            gAudio.boom++;
            s.fuse = -1;
        }
    }
    shells.erase(std::remove_if(shells.begin(), shells.end(), [](const Shell& s) { return s.fuse < 0; }), shells.end());
    for (auto& f : fw) { f.t += dt; float dr = f.kind == 2 ? 1.05f : 1.35f; f.v = f.v * expf(-dr * dt); f.v.y -= (f.kind == 2 ? 11 : 8) * dt; f.p = f.p + f.v * dt; }
    fw.erase(std::remove_if(fw.begin(), fw.end(), [](const Fw& f) { return f.t > f.life; }), fw.end());

    // drone show
    droneAmt = approach(droneAmt, ev == EV_DRONES && city ? 1.f : 0.f, dt / 2);
    if (droneAmt > 0) {
        droneT += dt;
        int sh = int(droneT / 11) % 5;
        if (sh != droneShape) { droneShape = sh; droneTargets(sh); }
        float in = fmodf(droneT, 11);
        for (auto& d : drones) if (in > d.delay) { float k = 1 - expf(-dt * 1.5f); d.p = d.p + (d.target - d.p) * k; d.c = mix(d.c, d.ct, k); }
    } else { droneShape = -1; droneT = 0; }
}

void World::pushSprites() {
    spr.clear();
    int o = outdoor();
    vec3 e = headPos;
    auto add = [&](vec3 p, float s, vec3 c, float k = 0, vec3 d = {}, float a = 0) { spr.push_back({p, s, c, a, d, k}); };
    // small far lights keep a minimum angular size so they do not shimmer
    auto lamp = [&](vec3 p, float s, vec3 c, float k = 0) { float dist = length(p - e), mn = dist * .0021f; float sz = fmaxf(s, mn); add(p, sz, c * ((s * s) / (sz * sz)), k); };
    for (auto& m : mets) {
        float a = smooth(0, .25f, m.t) * smooth(m.life, m.life * .5f, m.t);
        add(m.p + e, .9f * m.s, vec3(.8f, .92f, 1) * (a * 1.7f), 1, m.v * (.16f * m.s * smooth(0, .4f, m.t)));
    }
    if (o == SC_SPACE) {
        if (evAmt[EV_COMET] > 0) {
            float a = evAmt[EV_COMET], t = fmodf(time, 240) / 240;
            vec3 h = normalize(vec3(mixf(.62f, .18f, t), mixf(.38f, .46f, t), -1)) * 600.f + e;
            vec3 tail = normalize(vec3(.72f, .50f, .1f));
            add(h, 26, vec3(.55f, .8f, 1) * (a * .55f), 0); add(h, 7, vec3(1, 1, 1) * (a * 1.7f), 0);
            for (int i = 0; i < 34; i++) { float k = i / 34.f; vec3 p = h + tail * (k * 300) + vec3(k * k * 26 * sinf(i * 7.f), k * k * 20 * cosf(i * 5.f), 0); add(p, 7 + 34 * k, vec3(.30f, .58f, 1) * (a * .16f * (1 - k) * (1 - k * .5f)), 0); }
            for (int i = 0; i < 26; i++) { float k = i / 26.f; vec3 p = h + normalize(tail + vec3(-.25f, .22f, 0)) * (k * 210); add(p, 6 + 28 * k, vec3(1, .78f, .5f) * (a * .10f * (1 - k)), 0); }
        }
        if (evAmt[EV_SUPERNOVA] > 0) {
            float a = evAmt[EV_SUPERNOVA], t = fmodf(evT, 46);
            vec3 c = normalize(vec3(.50f, .56f, -1)) * 640.f + e;
            float br = smooth(0, 3.5f, t) * mixf(1, .45f, smooth(6, 26, t)) * smooth(46, 41, t);
            add(c, 58, vec3(.85f, .9f, 1) * (a * br * 1.0f), 2); add(c, 95, vec3(.55f, .35f, .9f) * (a * br * .22f), 0);
            float R = 10 + 82 * (1 - expf(-t * .085f)), f = smooth(2, 9, t) * smooth(46, 38, t);
            for (int i = 0; i < 90; i++) { float u = i * 2.39996f, y = 1 - 2 * (i + .5f) / 90, q = sqrtf(1 - y * y); vec3 d(cosf(u) * q, y, sinf(u) * q); float w = 1 + .16f * sinf(i * 12.9f); add(c + d * (R * w), 11 + 9 * fabsf(sinf(i * 3.3f)), mix(vec3(.95f, .30f, .28f), vec3(.25f, .55f, 1), .5f + .5f * sinf(i * 5.1f)) * (a * f * .095f)); }
        }
        // station-keeping lights on passing ships are drawn with the ships
        if (evAmt[EV_FLEET] > 0) for (int i = 0; i < 5; i++) {
            float t = fmodf(time * .021f + i * .061f, 1.f);
            vec3 p = vec3(mixf(-330, 330, t), 34 + i * 13.f - 30 * t, -170 - (i % 3) * 46.f) + e;
            for (float x : {-9.f, 9.f, 0.f}) add(p + vec3(-9.5f, 0, x), 5.5f, vec3(.25f, .55f, 1) * (.55f * evAmt[EV_FLEET]), 0, {-7, 0, 0});
        }
    }
    if (o == SC_CITY) {
        vec3 off = set.scene == SC_HOME ? vec3(0, -HOME_H, 0) : vec3(0, -CITY_H, 0);
        float L = env.cityLit, fog = env.fog;
        if (L > .02f) {
            for (size_t i = 0; i < beacons.size(); i++) { auto& b = beacons[i]; float bl = .25f + .75f * powf(.5f + .5f * sinf(time * 1.5f + i * 1.7f), 3); vec3 p = b.p + off; lamp(p, b.s * 2.2f, b.c * (2.2f * bl * L * expf(-length(p - e) * fog)), 2); }
            for (auto& s : streetLamps) { vec3 p = s.p + off; if (p.z > 60) continue; lamp(p, s.s * 2.3f, s.c * (1.3f * L * expf(-length(p - e) * fog * 1.3f))); }
        }
        // slow airliner
        float t = fmodf(time, 150) / 150; vec3 pl = off + vec3(mixf(-1500, 1500, t), 560, -1500);
        lamp(pl, 6, vec3(1, .95f, .85f) * (.9f * env.night), 2); if (fmodf(time, 1.4f) < .22f) lamp(pl + vec3(-14, 0, 0), 6, vec3(1, .1f, .1f) * env.night, 2);
        for (auto& s : shells) add(s.p, 1.6f, vec3(1, .7f, .35f) * 1.4f, 1, {0, -7, 0});
        for (auto& f : fw) {
            float k = f.t / f.life, a = smooth(1, .45f, k) * (f.kind == 3 ? .5f + .5f * sinf(f.t * 23 + f.v.x) : 1);
            vec3 c = mix(vec3(1, .95f, .85f), f.c, smooth(0, .22f, k)) * (a * 2.1f);
            vec3 tr = f.v * (f.kind == 2 ? -.30f : -.13f);
            add(f.p, f.s * (f.kind == 2 ? 1.8f : 2.2f), c, f.kind == 3 ? 2.f : 1.f, f.kind == 3 ? vec3() : -tr);
        }
        if (droneAmt > 0) {
            float sp = droneShape == 1 || droneShape == 3 ? time * .35f : sinf(time * .3f) * .4f;
            mat4 m = translation(off + vec3(-20, 185 + 3 * sinf(time * .4f), -430)) * rotationY(sp) * scaling(vec3(2.1f));
            for (auto& d : drones) add(xform(m, d.p), 1.7f, d.c * (1.9f * droneAmt), 2);
        }
    }
    if (o == SC_FOREST) {
        vec3 off = set.scene == SC_HOME ? HOME_FOREST_OFF : vec3();
        float n = (set.fireflies ? 1.f : 0.f) * smooth(.5f, .95f, env.night) * (1 - env.rain) * (1 - env.snow);
        if (n > .01f) for (int i = 0; i < 90; i++) {
            float f = i * 1.618f, R = 3 + 15 * fmodf(f * 3.7f, 1); float a = f * 2.4f;
            vec3 p(cosf(a) * R + .8f * sinf(time * .31f + f * 9), .35f + 1.6f * fmodf(f * 5.3f, 1) + .25f * sinf(time * .5f + f * 4), sinf(a) * R - 3 + .8f * cosf(time * .27f + f * 7));
            float g = powf(fmaxf(0, sinf(time * (.55f + .3f * fmodf(f, 1)) + f * 20)), 3);
            float ds = length(p + off - e);
            if (ds > .8f) add(p + off, .030f + ds * .0022f, vec3(.75f, 1, .22f) * (g * n * 1.5f), 2);
        }
        if (fireA > .02f) for (int i = 0; i < 26; i++) {
            float ph = fmodf(time * (.22f + .1f * (i % 4)) + i * .137f, 1.f), h = ph * 2.3f;
            vec3 p = FIRE_POS + off + vec3(.16f * sinf(i * 9.f) + .22f * h * sinf(time * .9f + i * 3.f), .2f + h, .16f * cosf(i * 7.f) + .18f * h * cosf(time * .8f + i * 5.f));
            add(p, .008f, vec3(2.4f, .85f, .2f) * (fireA * (1 - ph) * (1 - ph)), 0);
        }
    }
    if (hoverA > .01f && teleOk && teleArm) {
        for (int i = 0; i < 28; i++) { float a = i * 2 * PI / 28 + time * .5f; add(telePos + vec3(cosf(a) * .22f, .015f, sinf(a) * .22f), .018f, vec3(.45f, .8f, 1) * (1.2f * hoverA), 0); }
    }
    if (spr.empty()) return;
    glBindBuffer(GL_ARRAY_BUFFER, vboSpr);
    glBufferData(GL_ARRAY_BUFFER, spr.size() * sizeof(Spr), spr.data(), GL_STREAM_DRAW);
}

// ------------------------------------------------------------------ drawing
void World::uploadFrame() {
    glBindBuffer(GL_UNIFORM_BUFFER, ubo);
    glBufferData(GL_UNIFORM_BUFFER, sizeof fu, &fu, GL_STREAM_DRAW);
    glBindBufferBase(GL_UNIFORM_BUFFER, 0, ubo);
    glActiveTexture(GL_TEXTURE8); glBindTexture(GL_TEXTURE_CUBE_MAP, skyCube[0]);
    glActiveTexture(GL_TEXTURE9); glBindTexture(GL_TEXTURE_CUBE_MAP, skyCube[1]);
    bool in = set.scene == SC_HOME || set.scene == SC_SPACE;
    glActiveTexture(GL_TEXTURE10); glBindTexture(GL_TEXTURE_CUBE_MAP, in && probeOk ? probe[probeCur] : skyCube[skyCur]);
    glActiveTexture(GL_TEXTURE11); glBindTexture(GL_TEXTURE_2D, shadowTex);
    glActiveTexture(GL_TEXTURE0);
}

void World::prepare(const EyeView* ev, int n) {
    if (!ready) return;
    nEye = n;
    for (int i = 0; i < n; i++) {
        eyeV[i] = ev[i];
        mat4 c = rig * ev[i].viewLocal;
        eyeW[i] = {c.m[12], c.m[13], c.m[14]};
        viewW[i] = rigidInverse(c);
        fu.vp[i] = perspectiveTan(ev[i].l, ev[i].r, ev[i].d, ev[i].u, .06f, 5200) * viewW[i];
        fu.eye[i] = vec4(eyeW[i], 1);
    }
    if (n == 1) { fu.vp[1] = fu.vp[0]; fu.eye[1] = fu.eye[0]; }
    fu.time.y = skyMix;
    if (Scene& h = sc[SC_HOME]; set.scene == SC_HOME) {
        auto pose = [&](const char* nm, const mat4& m) { if (Node* q = h.node(nm)) q->xf = m; };
        // curtains gather towards the outer edge; fridge door turns on its hinge
        for (auto& q : h.nodes) {
            if (!strncmp(q.name, "curtainL", 8)) { float e = -2.62f; q.xf = translation({e, 0, 0}) * scaling({mixf(.24f, 1, curtain), 1, 1}) * translation({-e, 0, 0}); }
            if (!strncmp(q.name, "curtainR", 8)) { float e = 2.62f; q.xf = translation({e, 0, 0}) * scaling({mixf(.24f, 1, curtain), 1, 1}) * translation({-e, 0, 0}); }
            if (!strncmp(q.name, "fridgedoor", 10)) if (Node* p = h.node("piv_fridge")) { vec3 c = (p->lo + p->hi) * .5f; float s = fridgeA * fridgeA * (3 - 2 * fridgeA); q.xf = translation(c) * rotationY(s * 1.75f) * translation(-c); }
            if (!strncmp(q.name, "drum", 4)) if (Node* p = h.node("piv_drum")) { vec3 c = (p->lo + p->hi) * .5f; q.xf = translation(c) * rotationX(washA) * translation(-c); }
        }
        (void)pose;
    }
    if (shadowDirty) renderShadow();
    fu.shadow = shadowM;
    bool in = set.scene == SC_HOME || set.scene == SC_SPACE;
    if (in) {
        auto fin = [&] { glBindTexture(GL_TEXTURE_CUBE_MAP, probe[1 - probeCur]); glGenerateMipmap(GL_TEXTURE_CUBE_MAP); probeCur = 1 - probeCur; probeFace = 0; };
        if (!probeOk) { for (int f = 0; f < 6; f++) renderProbeFace(f); fin(); probeOk = true; probeDirty = false; }
        else if (probeFace > 0 || probeDirty) {
            if (probeFace == 0) probeDirty = false;
            renderProbeFace(probeFace++);
            if (probeFace == 6) fin();
        }
    }
    pushSprites();
    // UI geometry
    nUi = (int)uiv.size();
    if (nUi) { glBindBuffer(GL_ARRAY_BUFFER, vboUi); glBufferData(GL_ARRAY_BUFFER, uiv.size() * sizeof(UiV), uiv.data(), GL_STREAM_DRAW); }
    uploadFrame();
}

void World::drawNodes(Scene& s, int pass, const mat4& M, bool mono) {
    if (!s.loaded) return;
    bool home = &s == &sc[SC_HOME], deck = &s == &sc[SC_SPACE];
    bool outd = !home && !deck;
    glBindVertexArray(vaoScene);
    int lastVar = -1, lastMat = -1;
    Program* p = nullptr;
    for (auto& n : s.nodes) {
        if (n.mat < 0 || !n.visible) continue;
        Material& m = s.mats[n.mat];
        bool glass = m.flags & MF_GLASS;
        if ((pass == 1) != glass) continue;
        if (!mono || nEye == 2 || true) { mat4 w = M * n.xf; if (culled(n, w)) continue; }
        if (m.flags & MF_SCREEN) {
            Program& q = mono ? pScreenMono : pScreen;
            q.use(); lastVar = -1; lastMat = -1;
            q.m("uM", M * n.xf); q.f("uUVx", {1, 1, 0, 0}); q.f("uMode", tvA > 0 ? (float)(set.tv ? set.tv : 1) : 0.f); q.f("uPow", tvA);
            bindSceneVertex(s, n);
            glDrawElements(GL_TRIANGLES, n.indexCount, GL_UNSIGNED_INT, (void*)(size_t(n.firstIndex) * 4));
            continue;
        }
        bool leaf = m.flags & (MF_ALPHA | MF_FOLIAGE);
        int var = 0;
        if (glass) var = V_GLASS;
        else if (m.flags & MF_TERRAIN) var = V_TERR;
        else if (leaf) var = V_LEAF | (n.instCount ? V_INST : s.lm[0] ? V_LM : 0);
        else if (n.instCount) var = V_INST;
        else if (s.lm[0] && !(m.flags & MF_NOLM)) var = V_LM;
        if (var != lastVar) {
            p = &std_(var, !mono);
            p->use();
            lastVar = var; lastMat = -1;
            for (int i = 0; i < 4; i++) { glActiveTexture(GL_TEXTURE4 + i); glBindTexture(GL_TEXTURE_2D, var & V_LM ? (s.lm[i] ? s.lm[i] : s.lm[0]) : (var == V_TERR && i == 0) ? s.texture("terr_c") : 0); }
        }
        if (lastMat != n.mat) {
            lastMat = n.mat;
            for (int i = 0; i < 4; i++) { glActiveTexture(GL_TEXTURE0 + i); glBindTexture(GL_TEXTURE_2D, m.tex[i] >= 0 ? s.tex[m.tex[i]] : 0); }
            float em = m.emissive;
            vec4 col = m.color;
            if (!strncmp(m.name, "lampC", 5)) em *= home ? lampA : deck ? deckA : terrA * fmaxf(env.cityLit, .15f);
            if (!strncmp(m.name, "lampM", 5)) { em *= home ? moodA : 1; if (home) { col = vec4(mix(vec3(1), moodC, .75f), 1); } }
            if (!strncmp(m.name, "stripB", 6)) em *= .4f + .6f * deckA;
            p->f("uColor", col);
            p->f("uRM", {m.rough, m.metal, em, m.normalScale});
            p->f("uMode", {outd ? 1.f : 0.f, m.flags & MF_LEAF ? 1.f : 0.f, m.flags & MF_LEAF ? .40f : .45f, 1});
            if (m.flags & MF_FOLIAGE) glDisable(GL_CULL_FACE); else if (m.flags & MF_ALPHA) glDisable(GL_CULL_FACE); else glEnable(GL_CULL_FACE);
            if (leaf && !mono) glEnable(GL_SAMPLE_ALPHA_TO_COVERAGE); else glDisable(GL_SAMPLE_ALPHA_TO_COVERAGE);
        }
        p->m("uM", M * n.xf);
        p->f("uUVx", {1, 1, 0, 0});
        bindSceneVertex(s, n);
        if (n.instCount) glDrawElementsInstanced(GL_TRIANGLES, n.indexCount, GL_UNSIGNED_INT, (void*)(size_t(n.firstIndex) * 4), n.instCount);
        else glDrawElements(GL_TRIANGLES, n.indexCount, GL_UNSIGNED_INT, (void*)(size_t(n.firstIndex) * 4));
    }
    glDisable(GL_SAMPLE_ALPHA_TO_COVERAGE);
    glEnable(GL_CULL_FACE);
    glActiveTexture(GL_TEXTURE0);
    glBindVertexArray(0);
}

void World::drawSky(bool mono) {
    Program& p = mono ? pSkyMono : pSky;
    glDepthFunc(GL_LEQUAL); glDepthMask(GL_FALSE); glDisable(GL_CULL_FACE);
    p.use();
    int o = outdoor();
    vec4 dc(0, 0, 0, -1), dd(sunDir, .022f);
    bool ec = o == SC_SPACE && sunDir.x < 0;
    if (o == SC_SPACE) { dc = vec4(vec3(1, .95f, .88f) * (sunFade * (ec ? .8f : 1.4f)), 0); dd.w = .028f; }
    else if (tmNow == TM_NIGHT && env.night > .6f) { dc = vec4(vec3(.85f, .92f, 1.05f) * (sunFade * (1 - env.overcast) * 1.1f), 1); dd.w = .034f; }
    else dc = vec4(env.sunC * (sunFade * (1 - env.overcast) * .5f), 0);
    if (o != SC_SPACE && sunFade * (1 - env.overcast) < .04f) dc.w = -1;      // hidden behind the clouds
    p.f("uDisc", dd); p.f("uDiscC", dc);
    // opposite the sun when that is in front of the user, otherwise over the lake or river
    vec3 anti = normalize(vec3(-sunDir.x, 0, -sunDir.z));
    if (anti.z > -.5f) anti = normalize(vec3(.35f, 0, -1));
    p.f("uBow", vec4(normalize(anti + vec3(0, -.30f, 0)), o == SC_SPACE ? 0 : evAmt[EV_RAINBOW] * (1 - env.night) * .55f));
    glBindVertexArray(vaoSphere);
    glDrawElements(GL_TRIANGLES, nSphere, GL_UNSIGNED_INT, nullptr);
    glDepthMask(GL_TRUE); glEnable(GL_CULL_FACE); glDepthFunc(GL_LEQUAL);
    glBindVertexArray(0);
}
void World::drawParts(Part& pt, const mat4& m, vec4 glow) {
    pPart.use();
    pPart.m("uM", m); pPart.f("uGlowC", glow);
    glDisable(GL_CULL_FACE);
    glBindVertexArray(pt.vao);
    glDrawArrays(GL_TRIANGLES, 0, pt.n);
    glEnable(GL_CULL_FACE);
}
void World::drawForestFar(vec3 off) {
    if (!nImp || !sc[SC_FOREST].loaded) return;
    // impostors live in forest space; shifting the eye is cheaper than touching every instance
    FrameU sv = fu;
    for (int i = 0; i < 2; i++) { fu.vp[i] = fu.vp[i] * translation(off); fu.eye[i] = vec4(vec3(fu.eye[i].x, fu.eye[i].y, fu.eye[i].z) - off, 1); }
    for (auto& l : fu.pl) { l.x -= off.x; l.y -= off.y; l.z -= off.z; }
    uploadFrame();
    glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D_ARRAY, sc[SC_FOREST].texture("imp_alb"));
    glActiveTexture(GL_TEXTURE1); glBindTexture(GL_TEXTURE_2D_ARRAY, sc[SC_FOREST].texture("imp_nor"));
    glDisable(GL_CULL_FACE);
    pImp.use();
    pImp.f("uFlip", 0);
    glBindVertexArray(vaoImp);
    glEnable(GL_SAMPLE_ALPHA_TO_COVERAGE);
    glDrawArraysInstanced(GL_TRIANGLE_STRIP, 0, 4, nImp);
    // mirrored copy seen through the pond: stands in for a planar reflection
    for (int i = 0; i < 2; i++) { fu.vp[i] = fu.vp[i] * translation({0, 2 * WATER_Y, 0}); }
    uploadFrame();
    pImp.f("uFlip", 1);
    glDrawArraysInstanced(GL_TRIANGLE_STRIP, 0, 4, nImp);
    glDisable(GL_SAMPLE_ALPHA_TO_COVERAGE);
    glEnable(GL_CULL_FACE);
    fu = sv;
    uploadFrame();
    glBindTexture(GL_TEXTURE_2D, 0);
    glBindVertexArray(0);
}
void World::drawCity(vec3 off) {
    Scene& s = sc[SC_CITY];
    glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D_ARRAY, s.texture("fac_alb"));
    glActiveTexture(GL_TEXTURE1); glBindTexture(GL_TEXTURE_2D_ARRAY, s.texture("fac_emi"));
    pBld.use();
    pBld.f("uOff", off);
    glBindVertexArray(vaoBld);
    glDrawArraysInstanced(GL_TRIANGLES, 0, 30, nBld);
    vec4 g(1.f, .72f, .42f, env.cityLit * .9f);
    drawParts(ptTower, translation(off), {.35f, .6f, 1.f, env.cityLit * .9f});
    drawParts(ptBridge, translation(off), g);
    pHill.use();
    pHill.f("uOff", off);
    glDisable(GL_CULL_FACE);
    pHill.f("uHill", {.045f, .075f, .03f});
    glBindVertexArray(vaoHill2); glDrawArrays(GL_TRIANGLES, 0, nHill2);
    pCar.use(); pCar.f("uOff", off); pCar.f("uGlow", 0);
    glBindVertexArray(vaoCar); glDrawArraysInstanced(GL_TRIANGLES, 0, 30, nCar);
    pCityG.use(); pCityG.f("uOff", off); pCityG.f("uScale", {2300, 1, 2300, 0});
    glBindVertexArray(vaoPlane); glDrawArrays(GL_TRIANGLES, 0, nPlane);
    pRiver.use(); pRiver.f("uOff", off + vec3(0, -3, -660)); pRiver.f("uScale", {2300, 1, 210, 0});
    glDrawArrays(GL_TRIANGLES, 0, nPlane);
    pHill.use(); pHill.f("uHill", {.05f, .075f, .04f});
    glBindVertexArray(vaoHill); glDrawArrays(GL_TRIANGLES, 0, nHill);
    glEnable(GL_CULL_FACE);
    glBindVertexArray(0);
}
void World::drawSpaceFar() {
    // planet, atmosphere and ring sit beyond everything else
    static const vec4 atm[4] = {{.30f, .58f, 1, 1.f}, {.95f, .78f, .5f, .35f}, {1, .55f, .32f, .45f}, {.55f, .85f, 1, .7f}};
    int k = planetShown < 0 ? 0 : planetShown;
    float R = k == 1 ? 1050 : 1500;
    vec3 c = k == 1 ? vec3(-900, 120, -2600) : vec3(-780, -420, -2350);
    float roll = k == 1 ? .42f : .32f;
    mat4 m = translation(c) * rotationZ(roll) * rotationY(time * .0045f + 1.2f) * scaling(vec3(R));
    vec4 at = atm[k];
    at.w *= planetFade;
    glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, texPA[0]);
    glActiveTexture(GL_TEXTURE1); glBindTexture(GL_TEXTURE_2D, texPC[0]);
    glActiveTexture(GL_TEXTURE0);
    glEnable(GL_CULL_FACE); glFrontFace(GL_CCW);
    pPlanet.use();
    pPlanet.m("uM", m); pPlanet.f("uShell", 1); pPlanet.f("uAtm", at); pPlanet.f("uPk", {(float)k, time * .0006f, 0, 0});
    // lighting direction kept separate from the deck's sun so the terminator stays cinematic
    vec3 ps = sunDir.x < 0 ? normalize(vec3(.12f, .25f, -1)) : normalize(vec3(.80f, .52f, .42f));
    vec3 sl = ps;
    pPlanet.f("uPSun", sl);
    glBindVertexArray(vaoSphere);
    glDrawElements(GL_TRIANGLES, nSphere, GL_UNSIGNED_INT, nullptr);
    glEnable(GL_BLEND); glBlendFunc(GL_ONE, GL_ONE); glDepthMask(GL_FALSE);
    glCullFace(GL_FRONT);
    pAtm.use();
    pAtm.m("uM", m); pAtm.f("uShell", k == 0 ? 1.045f : 1.03f); pAtm.f("uAtm", at); pAtm.f("uPSun", sl);
    glDrawElements(GL_TRIANGLES, nSphere, GL_UNSIGNED_INT, nullptr);
    glCullFace(GL_BACK);
    if (k == 1) {
        glDisable(GL_CULL_FACE);
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
        pRing.use();
        pRing.m("uM", translation(c) * rotationZ(roll) * rotationX(.36f) * scaling(vec3(R))); pRing.f("uShell", 1); pRing.f("uPSun", sl); pRing.f("uPc", c); pRing.f("uPr", R);
        glBindVertexArray(vaoRing);
        glDrawArrays(GL_TRIANGLES, 0, nRing);
        glEnable(GL_CULL_FACE);
    }
    glDepthMask(GL_TRUE); glDisable(GL_BLEND);
    if (evAmt[EV_FLEET] > 0) for (int i = 0; i < 5; i++) {
        float t = fmodf(time * .021f + i * .061f, 1.f);
        vec3 p = vec3(mixf(-330, 330, t), 34 + i * 13.f - 30 * t, -170 - (i % 3) * 46.f) + headPos;
        drawParts(ptShip, translation(p) * rotationZ(-.09f) * rotationY(-PI / 2) * scaling(vec3(evAmt[EV_FLEET] * (1.0f + .25f * (i % 2)))), {.8f, .9f, 1.f, 1.6f});
    }
    glBindVertexArray(0);
}
void World::drawOutdoor(int o, vec3 off, bool home) {
    if (o == SC_FOREST) {
        if (home) drawNodes(sc[SC_FOREST], 0, translation(off), false);
        drawForestFar(off);
    } else if (o == SC_CITY) drawCity(home ? vec3(0, -HOME_H, 0) : vec3(0, -CITY_H, 0));
    drawSky(false);
    glEnable(GL_BLEND); glDepthMask(GL_FALSE); glDisable(GL_CULL_FACE);
    glBlendFunc(GL_ONE, GL_ONE);
    float st = env.stars * (o == SC_CITY ? .35f : 1);
    if (st > .01f) {
        pStar.use();
        float px = mv ? 1.f : 1.f;
        pStar.f("uStar", {st * 1.1f, o == SC_SPACE ? .12f : .4f, px, o == SC_SPACE ? 0.f : 1.f});
        glBindVertexArray(vaoStar);
        glDrawArrays(GL_POINTS, 0, nStar);
    }
    if (evAmt[EV_AURORA] > 0 && o != SC_SPACE) {
        pAurora.use(); pAurora.f("uAur", evAmt[EV_AURORA] * smooth(.2f, .9f, env.night) * (1 - .8f * env.overcast));
        glBindVertexArray(vaoAur); glDrawArrays(GL_TRIANGLES, 0, nAur);
    }
    glDepthMask(GL_TRUE); glDisable(GL_BLEND); glEnable(GL_CULL_FACE);
    if (o == SC_SPACE) drawSpaceFar();
    glBindVertexArray(0);
}
void World::drawTransparent() {
    int o = outdoor();
    bool home = set.scene == SC_HOME;
    vec3 off = home ? HOME_FOREST_OFF : vec3();
    glEnable(GL_BLEND); glDepthMask(GL_FALSE); glDisable(GL_CULL_FACE);
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
    if (o == SC_FOREST) {
        pWater.use();
        pWater.m("uM", translation(off + vec3(0, WATER_Y, -30)) * scaling({46, 1, 26})); pWater.f("uWat", {.020f, .045f, .040f, 1}); pWater.f("uWave", 1.1f, .055f);
        glBindVertexArray(vaoPlane); glDrawArrays(GL_TRIANGLES, 0, nPlane);
    }
    glBlendFunc(GL_ONE, GL_ONE_MINUS_SRC_ALPHA);
    if (o == SC_CITY && env.cityLit > .02f) {
        pCar.use(); pCar.f("uOff", home ? vec3(0, -HOME_H, 0) : vec3(0, -CITY_H, 0)); pCar.f("uGlow", 1);
        glEnable(GL_POLYGON_OFFSET_FILL); glPolygonOffset(-2, -4);
        glBindVertexArray(vaoCar); glDrawArraysInstanced(GL_TRIANGLES, 24, 6, nCar);
        glDisable(GL_POLYGON_OFFSET_FILL);
    }
    if (o == SC_FOREST && fireA > .02f) {
        pFire.use(); pFire.f("uFire", vec4(FIRE_POS + off, fireA * .42f));
        glBindVertexArray(vaoEmpty); glDrawArraysInstanced(GL_TRIANGLE_STRIP, 0, 4, 3);
    }
    if (!spr.empty()) {
        pSprite.use();
        glBindVertexArray(vaoSpr);
        glDrawArraysInstanced(GL_TRIANGLE_STRIP, 0, 4, (int)spr.size());
    }
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
    // precipitation and petals
    vec4 keep(999, 999, 0, 0); float ymin = -100;
    if (home) { keep = {0, 0, 3.45f, 2.12f}; }
    auto wx = [&](int kind, float amt, int cnt, vec3 col) {
        if (amt < .01f) return;
        pWeather.use();
        pWeather.f("uKind", {(float)kind, amt, (float)cnt, 0}); pWeather.f("uKeep", keep); pWeather.f("uKeep2", {ymin, 0, 0, 0}); pWeather.f("uPCol", col);
        glBindVertexArray(vaoEmpty); glDrawArraysInstanced(GL_TRIANGLE_STRIP, 0, 4, cnt);
    };
    if (o != SC_SPACE) {
        wx(0, env.rain, 3200, {.75f, .82f, .95f});
        if (set.weather[set.scene] == WX_SNOW || env.snow > .02f) wx(1, set.weather[set.scene] == WX_SNOW ? env.snow : (set.season == SE_WINTER && o == SC_FOREST ? .18f : env.snow), 3000, {1, 1, 1});
        if (o == SC_FOREST && env.rain < .3f) {
            if (set.season == SE_SPRING) wx(2, .9f, 420, {1.0f, .50f, .62f});
            if (set.season == SE_AUTUMN) wx(2, .7f, 300, {.80f, .30f, .05f});
        }
    }
    if (home) {
        if (env.rain > .02f) for (auto& n : sc[SC_HOME].nodes) if (!strncmp(n.name, "glass_win", 9)) {
            pRainGlass.use(); pRainGlass.m("uM", n.xf); pRainGlass.f("uUVx", {1, 1, 0, 0}); pRainGlass.f("uAmt", env.rain);
            glBindVertexArray(vaoScene); bindSceneVertex(sc[SC_HOME], n);
            glDrawElements(GL_TRIANGLES, n.indexCount, GL_UNSIGNED_INT, (void*)(size_t(n.firstIndex) * 4));
        }
    }
    glBlendFunc(GL_ONE, GL_ONE_MINUS_SRC_ALPHA);
    drawNodes(sc[set.scene], 1, mat4(), false);
    glDisable(GL_BLEND); glDepthMask(GL_TRUE); glEnable(GL_CULL_FACE);
}

void World::render() {
    glClearColor(0, 0, 0, 1);
    glClearDepthf(1);
    glDepthMask(GL_TRUE);
    glEnable(GL_DEPTH_TEST);
    glDepthFunc(GL_LEQUAL);
    glDisable(GL_BLEND);
    glEnable(GL_CULL_FACE);
    glCullFace(GL_BACK);
    glFrontFace(GL_CCW);
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT);
    if (!ready) return;
    int o = outdoor();
    bool home = set.scene == SC_HOME;
    if (fade < 1) {
        drawNodes(sc[set.scene], 0, mat4(), false);
        bool vis = !(home && curtain >= .999f && false);
        if (vis) drawOutdoor(o, home ? HOME_FOREST_OFF : vec3(), home);
        drawTransparent();
    }
    drawUi();
    drawHands();
    if (fade > 0 || vig > .01f) {
        glDisable(GL_DEPTH_TEST); glEnable(GL_BLEND); glDisable(GL_CULL_FACE);
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
        pFade.use(); pFade.f("uF", fade * fade * (3 - 2 * fade), vig * .9f);
        glBindVertexArray(vaoEmpty); glDrawArrays(GL_TRIANGLES, 0, 3);
        glDisable(GL_BLEND); glEnable(GL_DEPTH_TEST);
    }
    glBindVertexArray(0);
}
