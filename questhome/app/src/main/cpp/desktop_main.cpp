// Headless harness: renders the real app code with Mesa and writes PPM images.
// usage: desktop ASSET_DIR OUT_DIR script   (script lines: see parser below)
#include "world.h"
#include "audio.h"
#include <EGL/egl.h>
#include <EGL/eglext.h>
#include <chrono>
#include <fstream>
#include <iostream>
#include <sstream>
static std::string assetDir;
std::vector<uint8_t> loadAsset(const std::string& n) {
    std::ifstream f(assetDir + "/" + n, std::ios::binary);
    return std::vector<uint8_t>((std::istreambuf_iterator<char>(f)), {});
}
int main(int argc, char** argv) {
    assetDir = argv[1];
    std::string out = argv[2];
    auto gpd = (PFNEGLGETPLATFORMDISPLAYEXTPROC)eglGetProcAddress("eglGetPlatformDisplayEXT");
    EGLDisplay d = gpd(EGL_PLATFORM_SURFACELESS_MESA, EGL_DEFAULT_DISPLAY, nullptr);
    if (!eglInitialize(d, nullptr, nullptr)) { LOGE("egl"); return 1; }
    eglBindAPI(EGL_OPENGL_ES_API);
    EGLint ca[] = {EGL_RENDERABLE_TYPE, EGL_OPENGL_ES3_BIT, EGL_SURFACE_TYPE, EGL_PBUFFER_BIT, EGL_NONE}, n;
    EGLConfig c;
    eglChooseConfig(d, ca, &c, 1, &n);
    EGLint xa[] = {EGL_CONTEXT_MAJOR_VERSION, 3, EGL_CONTEXT_MINOR_VERSION, 2, EGL_NONE};
    EGLContext x = eglCreateContext(d, c, EGL_NO_CONTEXT, xa);
    eglMakeCurrent(d, EGL_NO_SURFACE, EGL_NO_SURFACE, x);
    LOGI("%s | %s", glGetString(GL_RENDERER), glGetString(GL_VERSION));
    World w;
    int mins = 21 * 60;
    w.localMinutes = [&] { return mins; };
    int W = 1100, H = 1100;
    float fov = 1.0f, yaw = 0, pitch = 0, hx = 0, hy = 1.6f, hz = 0;
    const bool MV = getenv("MV") != nullptr;    // render both eyes at once like the headset does, no MSAA
    if (!w.init(MV)) return 1;
    InputState in;
    std::ifstream sf(argv[3]);
    std::string line;
    bool loaded = false;
    GLuint fbo = 0, rb[2] = {}, rfbo = 0, rrb = 0;
    auto setup = [&] {
        if (MV) {
            auto mvt = (void (*)(GLenum, GLenum, GLuint, GLint, GLint, GLsizei))eglGetProcAddress("glFramebufferTextureMultiviewOVR");
            if (fbo) { glDeleteFramebuffers(1, &fbo); glDeleteFramebuffers(1, &rfbo); glDeleteTextures(2, rb); }
            glGenFramebuffers(1, &fbo); glGenFramebuffers(1, &rfbo); glGenTextures(2, rb);
            glBindTexture(GL_TEXTURE_2D_ARRAY, rb[0]); glTexStorage3D(GL_TEXTURE_2D_ARRAY, 1, GL_SRGB8_ALPHA8, W, H, 2);
            glBindTexture(GL_TEXTURE_2D_ARRAY, rb[1]); glTexStorage3D(GL_TEXTURE_2D_ARRAY, 1, GL_DEPTH_COMPONENT24, W, H, 2);
            glBindFramebuffer(GL_FRAMEBUFFER, fbo);
            mvt(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, rb[0], 0, 0, 2); mvt(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, rb[1], 0, 0, 2);
            return;
        }
        if (fbo) { glDeleteFramebuffers(1, &fbo); glDeleteFramebuffers(1, &rfbo); glDeleteRenderbuffers(2, rb); glDeleteRenderbuffers(1, &rrb); }
        glGenFramebuffers(1, &fbo); glGenRenderbuffers(2, rb);
        glBindFramebuffer(GL_FRAMEBUFFER, fbo);
        glBindRenderbuffer(GL_RENDERBUFFER, rb[0]); glRenderbufferStorageMultisample(GL_RENDERBUFFER, 4, GL_SRGB8_ALPHA8, W, H);
        glBindRenderbuffer(GL_RENDERBUFFER, rb[1]); glRenderbufferStorageMultisample(GL_RENDERBUFFER, 4, GL_DEPTH_COMPONENT24, W, H);
        glFramebufferRenderbuffer(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_RENDERBUFFER, rb[0]);
        glFramebufferRenderbuffer(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, GL_RENDERBUFFER, rb[1]);
        glGenFramebuffers(1, &rfbo); glGenRenderbuffers(1, &rrb);
        glBindFramebuffer(GL_FRAMEBUFFER, rfbo);
        glBindRenderbuffer(GL_RENDERBUFFER, rrb); glRenderbufferStorage(GL_RENDERBUFFER, GL_SRGB8_ALPHA8, W, H);
        glFramebufferRenderbuffer(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_RENDERBUFFER, rrb);
    };
    setup();
    auto headM = [&] { return translation({hx, hy, hz}) * rotationY(yaw) * rotationX(pitch); };
    auto frame = [&](float dt) { w.update(dt, headM(), in); in.menu = false; for (auto& h : in.hand) h.click = false; };
    while (std::getline(sf, line)) {
        std::istringstream ss(line);
        std::string k;
        if (!(ss >> k) || k[0] == '#') continue;
        if (k == "size") { ss >> W >> H; setup(); }
        else if (k == "head") { ss >> hx >> hy >> hz >> yaw >> pitch; yaw *= PI / 180; pitch *= PI / 180; }
        else if (k == "fov") { ss >> fov; }
        else if (k == "rig") { float a, b, y; ss >> a >> b >> y; w.setRig({a, 0, b}, y * PI / 180); }
        else if (k == "set") {
            std::string f; int v; ss >> f >> v;
            auto& s = w.set; int i = s.scene;
            if (f == "scene") { s.scene = v; if (loaded) w.goTo(v, true); }
            else if (f == "time") s.time[i] = v; else if (f == "weather") s.weather[i] = v; else if (f == "event") s.event[i] = v;
            else if (f == "season") s.season = v; else if (f == "planet") s.planet = v; else if (f == "nebula") s.nebula = v;
            else if (f == "outside") s.outside = v; else if (f == "ceiling") s.ceiling = v; else if (f == "mood") s.mood = v; else if (f == "moodcolor") s.moodColor = v;
            else if (f == "curtain") s.curtainClosed = v; else if (f == "tv") s.tv = v; else if (f == "fridge") s.fridge = v; else if (f == "washer") s.washer = v;
            else if (f == "deck") s.deckLight = v; else if (f == "terrace") s.terraceLight = v; else if (f == "fire") s.campfire = v; else if (f == "bright") s.brightness = v;
            else if (f == "minutes") mins = v; else if (f == "auto") s.autoChange = v; else LOGE("unknown %s", f.c_str());
            if (loaded && f != "scene") w.settle();
        }
        else if (k == "load") { while (w.loadStep()) {} loaded = true; }
        else if (k == "menu") { in.menu = true; frame(.016f); }
        else if (k == "ray") { vec3 o, t; ss >> o.x >> o.y >> o.z >> t.x >> t.y >> t.z; Pointer& h = in.hand[1]; h.active = true; h.origin = o; h.dir = normalize(t - o); vec3 z = -h.dir, xx = normalize(cross({0, 1, 0}, z)); h.grip = basis(xx, cross(z, xx), z, o); }
        else if (k == "off") { in.hand[0] = in.hand[1] = Pointer(); }
        else if (k == "hold") { int v; ss >> v; auto& h = in.hand[1]; h.click = v && !h.held; h.held = v; h.pinch = v; frame(.016f); }
        else if (k == "mesh") {   // stand-in for the runtime's hand mesh: tapered tubes bound to the joints of the current pose
            for (int i = 0; i < 2; i++) if (in.hand[i].hasJoints) {
                HandMesh m; const Pointer& h = in.hand[i];
                for (int j = 0; j < 26; j++) m.invBind[j] = rigidInverse(h.jointM[j]);
                static const int bones[][2] = {{1, 2}, {2, 3}, {3, 4}, {4, 5}, {1, 6}, {6, 7}, {7, 8}, {8, 9}, {9, 10}, {1, 11}, {11, 12}, {12, 13}, {13, 14}, {14, 15}, {1, 16}, {16, 17}, {17, 18}, {18, 19}, {19, 20}, {1, 21}, {21, 22}, {22, 23}, {23, 24}, {24, 25}};
                for (auto& b : bones) {
                    vec3 a = h.joints[b[0]], c = h.joints[b[1]], d = normalize(c - a), x = normalize(cross(fabsf(d.y) > .9f ? vec3(1, 0, 0) : vec3(0, 1, 0), d)), y = cross(d, x);
                    int base = (int)m.pos.size();
                    for (int e = 0; e < 2; e++) for (int q = 0; q < 12; q++) {
                        float t = q * PI / 6; vec3 n = x * cosf(t) + y * sinf(t);
                        m.pos.push_back((e ? c : a) + n * h.radius[b[e]]); m.nrm.push_back(n);
                        for (int z = 0; z < 4; z++) { m.joint.push_back((uint8_t)b[z == 1 ? 1 - e : e]); m.weight.push_back(z == 0 ? .8f : z == 1 ? .2f : 0.f); }
                    }
                    for (int q = 0; q < 12; q++) { int r = (q + 1) % 12; for (int v : {q, r, q + 12, r, r + 12, q + 12}) m.index.push_back((uint16_t)(base + v)); }
                }
                w.setHandMesh(i, std::move(m));
            }
        }
        else if (k == "poke") {   // px py: right index finger presses that spot on the panel and comes back
            float px, py; ss >> px >> py;
            Pointer h = in.hand[1];
            for (float d : {.07f, .05f, .03f, .018f, .010f, .002f, -.004f, -.010f, -.003f, .004f, .012f, .03f, .06f, .12f}) {
                vec3 o = w.panelPoint(px, py, d) - h.joints[10];
                in.hand[1] = h;
                for (int j = 0; j < 26; j++) { in.hand[1].joints[j] = h.joints[j] + o; in.hand[1].jointM[j] = translation(o) * h.jointM[j]; }
                in.hand[1].origin = h.origin + o;
                frame(.014f);
            }
        }
        else if (k == "hand") {   // hand <0|1> <point|open|palm|pinch> index-tip x y z  yaw: a plausible joint set in tracking space
            int i; std::string pose; vec3 t; float y0 = 0; ss >> i >> pose >> t.x >> t.y >> t.z >> y0;
            Pointer& h = in.hand[i]; bool held = h.held; h = Pointer(); h.held = held; h.active = h.hasJoints = h.isHand = true;
            float sd = i ? 1.f : -1.f; mat4 R = rotationY(y0 * PI / 180) * (pose == "palm" ? rotationX(1.35f) * rotationZ(PI) : rotationX(.25f));
            if (pose == "palm") sd = -sd;
            static const float len[5][4] = {{.045f, .035f, .028f, 0}, {.068f, .042f, .024f, .021f}, {.066f, .046f, .028f, .022f}, {.060f, .042f, .027f, .022f}, {.056f, .034f, .020f, .020f}};
            vec3 J[26]; J[1] = {0, 0, 0}; J[0] = {0, 0, -.055f};
            for (int f = 0; f < 5; f++) {
                float x = sd * (-.030f + .019f * f); bool curl = (pose == "point" && f != 1) || (pose == "pinch" && f > 1); int j0 = f == 0 ? 2 : 6 + (f - 1) * 5, nj = f == 0 ? 4 : 5;
                vec3 p(x * .5f, 0, -.03f), d = normalize(vec3(x * .35f, 0, -1)); if (f == 0) { p = {-sd * .022f, -.01f, -.022f}; d = normalize(vec3(-sd * .75f, -.25f, -.8f)); }
                float a = 0; J[j0] = p;
                for (int q = 1; q < nj; q++) { if (curl && q > 1) a += 1.25f; if (pose == "pinch" && f == 1 && q > 1) a += .55f; vec3 e(d.x * cosf(a), d.y - sinf(a), d.z * cosf(a)); p = p + normalize(e) * len[f][q - 1]; J[j0 + q] = p; }
            }
            vec3 off = t - xform(R, J[10]);
            for (int j = 0; j < 26; j++) { h.joints[j] = xform(R, J[j]) + off; h.jointM[j] = translation(h.joints[j]) * R; h.radius[j] = j < 2 ? .022f : j < 6 ? .011f : (j - 6) % 5 == 0 ? .016f : (j - 6) % 5 == 4 ? .0075f : .0095f; }
            h.origin = h.joints[7]; h.dir = normalize(xform(R, {0, -.12f, -1}, 0)); if (held) h.pinch = 1;
        }
        else if (k == "aim") { vec3 t; int i; ss >> i >> t.x >> t.y >> t.z; in.hand[i].dir = normalize(t - in.hand[i].origin); }
        else if (k == "info") { vec3 b = w.palmButton(); LOGI("palm button %.3f %.3f %.3f", b.x, b.y, b.z); LOGI("scene %d menu %d tv %d ceiling %d mood %d fire %d head %.2f %.2f yaw %.0f time %d weather %d", w.set.scene, w.menuOpen(), w.set.tv, w.set.ceiling, w.set.mood, w.set.campfire, w.where().x, w.where().z, w.heading() * 180 / PI, w.set.time[w.set.scene], w.set.weather[w.set.scene]); }
        else if (k == "click") { in.hand[1].click = true; frame(.016f); }
        else if (k == "stick") { ss >> in.stickL.x >> in.stickL.y >> in.stickR.x; }
        else if (k == "run") { float s; ss >> s; for (float t = 0; t < s; t += 1 / 30.f) frame(1 / 30.f); }
        else if (k == "live") { float s; ss >> s; for (float t = 0; t < s; t += 1 / 30.f) { frame(1 / 30.f); EyeView e{headM(), -fov, fov, -fov * H / W, fov * H / W}; w.prepare(&e, 1); } }
        else if (k == "wav") {
            std::string f; float s; ss >> f >> s;
            std::vector<float> b(int(48000 * s) * 2); synth(b.data(), (int)b.size() / 2, 48000);
            std::ofstream o(out + "/" + f, std::ios::binary); o.write((char*)b.data(), b.size() * 4);
            float pk = 0, e = 0; for (float v : b) { pk = fmaxf(pk, fabsf(v)); e += v * v; }
            LOGI("wav %s peak %.3f rms %.4f", f.c_str(), pk, sqrtf(e / b.size()));
        }
        else if (k == "shot") {
            std::string f; ss >> f;
            EyeView e{headM(), -fov, fov, -fov * H / W, fov * H / W};
            frame(.001f);
            auto t0 = std::chrono::steady_clock::now();
            EyeView e2[2] = {e, e};
            if (MV) for (int i = 0; i < 2; i++) e2[i].viewLocal = headM() * translation({i ? .032f : -.032f, 0, 0});
            w.prepare(e2, MV ? 2 : 1);
            glBindFramebuffer(GL_FRAMEBUFFER, fbo);
            glViewport(0, 0, W, H);
            GLuint q, tris = 0; glGenQueries(1, &q); glBeginQuery(0x8C87 /* GL_PRIMITIVES_GENERATED, ES 3.2 */, q);
            w.render();
            glEndQuery(0x8C87); glGetQueryObjectuiv(q, GL_QUERY_RESULT, &tris); glDeleteQueries(1, &q);
            LOGI("triangles %u", tris);
            if (MV) { glBindFramebuffer(GL_READ_FRAMEBUFFER, rfbo); glFramebufferTextureLayer(GL_READ_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, rb[0], 0, getenv("MV")[0] == '2'); }
            else {
                glBindFramebuffer(GL_READ_FRAMEBUFFER, fbo); glBindFramebuffer(GL_DRAW_FRAMEBUFFER, rfbo);
                glBlitFramebuffer(0, 0, W, H, 0, 0, W, H, GL_COLOR_BUFFER_BIT, GL_NEAREST);
                glBindFramebuffer(GL_READ_FRAMEBUFFER, rfbo);
            }
            std::vector<uint8_t> px(W * H * 4);
            glPixelStorei(GL_PACK_ALIGNMENT, 1);
            glReadPixels(0, 0, W, H, GL_RGBA, GL_UNSIGNED_BYTE, px.data());
            std::ofstream o(out + "/" + f + ".ppm", std::ios::binary);
            o << "P6 " << W << " " << H << " 255\n";
            for (int y = H - 1; y >= 0; y--) for (int i = 0; i < W; i++) o.write((char*)&px[(y * W + i) * 4], 3);
            LOGI("shot %s  gl=0x%x  %lld ms", f.c_str(), glGetError(), (long long)std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::steady_clock::now() - t0).count());
        }
        else LOGE("bad line %s", line.c_str());
    }
}
