#pragma once
#include "gfx.h"
#include <functional>

enum SceneId { SC_SPACE, SC_FOREST, SC_CITY, SC_HOME, SC_COUNT };
enum TimeId { TM_REAL, TM_MORNING, TM_NOON, TM_SUNSET, TM_NIGHT };
enum WeatherId { WX_CLEAR, WX_CLOUDY, WX_FOG, WX_RAIN, WX_STORM, WX_SNOW };
enum SeasonId { SE_SPRING, SE_SUMMER, SE_AUTUMN, SE_WINTER };
enum EventId { EV_NONE, EV_METEOR, EV_COMET, EV_SUPERNOVA, EV_ECLIPSE, EV_FLEET, EV_AURORA, EV_FIREWORKS, EV_DRONES, EV_RAINBOW };

struct Settings {  // persisted as plain bytes; bump VERSION when the layout changes
    static constexpr int VERSION = 4;
    int version = VERSION;
    int scene = SC_HOME;
    int time[SC_COUNT] = {TM_NIGHT, TM_MORNING, TM_NIGHT, TM_SUNSET};
    int weather[SC_COUNT] = {WX_CLEAR, WX_CLEAR, WX_CLEAR, WX_CLEAR};
    int season = SE_SUMMER;
    int event[SC_COUNT] = {EV_NONE, EV_NONE, EV_NONE, EV_NONE};
    int planet = 0, nebula = 0;
    int outside = SC_CITY;      // what the home window looks onto
    bool deckLight = true, campfire = true, fireflies = true, terraceLight = true;
    bool ceiling = true, mood = true;
    int moodColor = 0;
    bool curtainClosed = false, washer = false, fridge = false;
    int tv = 3;
    bool autoChange = false;
    int volume = 6, brightness = 3;
};

struct Pointer {
    bool active = false, isHand = false;
    vec3 origin, dir;           // tracking space
    mat4 grip;                  // tracking space
    bool click = false, held = false;
    vec3 joints[26];            // OpenXR joint order: 0 palm, 1 wrist, 5 thumb tip, 10 index tip ...
    mat4 jointM[26];            // full joint poses, used to skin the hand mesh
    float radius[26] = {};
    bool hasJoints = false;
    float pinch = 0;            // 0..1 how closed thumb and index are
    bool cancel = false;        // tracking was lost or a system gesture took over: drop anything in progress
};
struct HandMesh {               // supplied by the runtime; without it the hand is drawn from its joints
    std::vector<vec3> pos, nrm;
    std::vector<uint8_t> joint; // 4 per vertex
    std::vector<float> weight;  // 4 per vertex
    std::vector<uint16_t> index;
    mat4 invBind[26];
};
struct InputState {
    Pointer hand[2];
    vec2 stickL, stickR;
    bool menu = false;          // edge
};
struct EyeView { mat4 viewLocal; float l, r, d, u; };   // eye pose in tracking space (camera to tracking), tangents

struct EnvParams {
    vec3 zen, hor, gnd, sunC, cloudL, cloudD;
    float cover = 0, overcast = 0, night = 0, fog = 0, rain = 0, snow = 0, wet = 0, wind = .3f, stars = 0, cityLit = 0, exposure = 1;
};

class World {
public:
    Settings set;
    float time = 0;
    std::function<void()> onSave;
    std::function<int()> localMinutes;    // minutes since midnight, device clock

    bool init(bool multiview);
    int loadStep();                       // returns remaining steps
    void update(float dt, const mat4& headLocal, const InputState& in);
    // off-screen work (shadow, sky, probe). Call once per frame before render().
    void prepare(const EyeView* eyes, int n);
    void render();                        // into the currently bound framebuffer
    void goTo(int scene, bool instant = false);
    void settle();                        // tests: finish all transitions at once
    void openMenu(bool open);
    vec3 where() const { return headPos; }
    vec3 palmButton() const { return palmA > .5f ? xform(rigidInverse(rig), {palmM.m[12], palmM.m[13], palmM.m[14]}) : vec3(0, -9, 0); }   // tracking space, for tests
    vec3 panelPoint(float px, float py, float out) const;   // tracking space, for tests
    float heading() const { return rigYaw; }
    bool menuOpen() const { return menu; }
    void setRig(vec3 p, float yaw) { rigPos = p; rigYaw = yaw; }
    void setHandMesh(int hand, HandMesh m) { handMesh[hand] = std::move(m); }
    int haptic[2] = {0, 0};               // set when a controller should give a short tick

private:
    friend struct UiBuilder;
    bool mv = false, ready = false;
    int step = 0;
    Scene sc[SC_COUNT];
    GLuint ubo = 0, vaoEmpty = 0, vaoScene = 0;
    struct FrameU {
        mat4 vp[2]; vec4 eye[2]; mat4 shadow;
        vec4 sunDir, sunCol, skyAmb, gndAmb, horizon, fog, wx, time, lm[4], pl[3], plc[3], season, misc;
    } fu;
    static_assert(sizeof(mat4) == 64, "");

    // programs: std variants keyed by bits
    enum { V_LM = 1, V_LEAF = 2, V_INST = 4, V_TERR = 8, V_GLASS = 16, V_DEPTH = 32 };
    std::map<int, Program> stdp;
    Program &std_(int v, bool multi);
    std::map<int, Program> stdMono;
    Program pSkyGen, pNebGen, pSky, pSkyMono, pStar, pAurora, pImp, pImpMono, pWater, pWeather, pSprite, pFire, pFireMono, pBld, pCityG, pRiver, pCar, pHill, pPart,
        pPlanetGen, pPlanet, pAtm, pRing, pScreen, pScreenMono, pRainGlass, pUi, pHand, pVig, pFade;

    // sky
    GLuint skyCube[2] = {}, skyFbo = 0; int skyCur = 0, skyTile = 0; float skyMix = 0; bool skyBlend = false; int skyKind = -1; bool skyDirty = true;
    float skyHold = 0;
    void skyTileRender(int cube, int tile, int tiles);
    void skyNow();
    void skyUpdate(float dt);
    void bindLight(Program& p);
    // shadow + probe
    GLuint shadowTex = 0, shadowFbo = 0; bool shadowDirty = true; mat4 shadowM;
    void renderShadow();
    GLuint probe[2] = {}, probeDepth = 0, probeFbo = 0; int probeFace = 0, probeCur = 0; bool probeDirty = true; bool probeOk = false; float probeT = 0;
    void renderProbeFace(int f);

    // environment
    EnvParams env, envT;
    int wxNow = 0, tmNow = 0;
    vec3 sunDir{0, 1, 0}, sunDirT{0, 1, 0}; float sunFade = 1;
    int outdoor() const { return set.scene == SC_HOME ? set.outside : set.scene; }
    int timeOf() const;
    EnvParams computeEnv(int out, int tm, int wx) const;
    vec3 sunDirFor(int out, int tm) const;
    void applyLights();
    float flash = 0, flashT = 0, nextFlash = 6, thunderIn = -1;
    vec4 seasonTint; float leafDensity = 1;

    // rig + view
    vec3 rigPos; float rigYaw = 0; mat4 rig, head; vec3 headPos;
    EyeView eyeV[2]; int nEye = 1; mat4 vpw[2], viewW[2]; vec3 eyeW[2];
    bool snapReady = true; float moveSpeed = 0, vig = 0;
    bool walkable(float x, float z) const;
    // fade
    float fade = 1; int pendingScene = -1; bool started = false;

    // geometry
    GLuint vaoCube = 0, vboCube = 0, vaoSphere = 0, vboSphere = 0, iboSphere = 0; int nSphere = 0;
    GLuint vaoPlane = 0, vboPlane = 0; int nPlane = 0;
    GLuint vaoStar = 0, vboStar = 0; int nStar = 0;
    GLuint vaoAur = 0, vboAur = 0; int nAur = 0;
    GLuint vaoRing = 0, vboRing = 0; int nRing = 0;
    GLuint vaoBld = 0, vboBld = 0; int nBld = 0;
    GLuint vaoCar = 0, vboCar = 0; int nCar = 0;
    GLuint vaoHill = 0, vboHill = 0; int nHill = 0;
    GLuint vaoHill2 = 0, vboHill2 = 0; int nHill2 = 0;
    struct Part { GLuint vao = 0, vbo = 0; int n = 0; } ptTower, ptBridge, ptShip, ptSpire, ptRig;
    GLuint vaoImp = 0, vboImp = 0; int nImp = 0;
    GLuint vaoSpr = 0, vboSpr = 0;
    GLuint vaoUi = 0, vboUi = 0; int nUi = 0;
    GLuint vaoHand = 0, vboHand = 0, vaoSkin = 0, vboSkin = 0, iboSkin = 0;
    GLuint texPA[2] = {}, texPC[2] = {}, planetFbo = 0; int planetShown = -1; float planetFade = 1;
    void bakePlanet(int k);
    struct Lamp { vec3 p; vec3 c; float s; };
    std::vector<Lamp> beacons, streetLamps;
    void buildGeometry(); void buildCity(); void buildForest(); void buildSpace();

    // sprites
    struct Spr { vec3 p; float s; vec3 c; float a; vec3 d; float k; };
    std::vector<Spr> spr;
    struct Fw { vec3 p, v; float t, life; vec3 c; float s; int kind; };
    std::vector<Fw> fw;
    struct Shell { vec3 p, v; float t, fuse; int style; vec3 c; };
    std::vector<Shell> shells;
    struct Met { vec3 p, v; float t, life, s; };
    std::vector<Met> mets;
    struct Drone { vec3 p, target; vec3 c, ct; float delay; };
    std::vector<Drone> drones; int droneShape = -1; float droneT = 0, droneAmt = 0;
    void droneTargets(int shape);
    float evT = 0, evAmt[10] = {}; float nextShell = 0, nextMet = 0;
    float autoT = 60;
    Rng rng{77};
    vec3 burstLight{0, 0, 0}, burstPos;
    void updateEvents(float dt);
    void pushSprites();

    // home animation
    float curtain = 0, fridgeA = 0, washA = 0, washSpd = 0, lampA = 1, moodA = 1, tvA = 1, deckA = 1, fireA = 1, terrA = 1;
    vec3 moodC, tvC;

    // draw
    void uploadFrame();
    void drawNodes(Scene& s, int pass, const mat4& M, bool mono);
    void drawOutdoor(int o, vec3 off, bool home);
    void drawSky(bool mono);
    void drawForestFar(vec3 off);
    void drawCity(vec3 off);
    void drawSpaceFar();
    void drawTransparent();
    void drawUi(); void drawHands(); void drawParts(Part& p, const mat4& m, vec4 glow);
    bool culled(const Node& n, const mat4& M) const;

    // ui + interaction
    bool menu = false; mat4 menuM; float menuA = 0, menuS = 1; bool menuPlace = false;
    HandMesh handMesh[2];
    bool pokeDown[2] = {}, pokeNear[2] = {}, pokeArmed[2] = {}; std::string touchName[2]; float touchCool = 0;
    bool teleArm = false, turnArm = false; int gestureHand = 0; vec3 turnAt, turnRight; bool wasHeld[2] = {};
    float palmA = 0; bool palmDown = false; mat4 palmM; int nPanel = 0;
    void snapTurn(float a);
    struct UiV { float x, y, u0, u1, u2, u3; float r, g, b, a; float k, rad, bor, z; };
    std::vector<UiV> uiv;
    std::map<std::string, vec4> glyphs; GLuint atlas = 0; int atlasW = 1, atlasH = 1;
    GLuint thumbs = 0;
    int activeHand = 1; float rayLen[2] = {3, 3}; bool rayHit[2] = {false, false};
    std::string hoverName; vec3 hoverPos; float hoverA = 0; std::string tip;
    vec3 telePos; bool teleOk = false; int hotKey = -1; int prevHot = -1;
    void updateUi(float dt, const InputState& in);
    void interact(const std::string& what);
    float toastT = 0; std::string toast;
    void changed(bool sky = true);
    InputState lastIn; bool keepRig = false;
};
