// Menu panel, pointer handling and direct interaction with objects in the room.
#include "world.h"
#include "audio.h"
#include <algorithm>

// L("...") marks every string that must exist in the glyph atlas (tools/build_ui.py scans for it)
#define L(s) s

static vec4 hex(uint32_t h, float a = 1) {
    auto f = [](float v) { return v <= .04045f ? v / 12.92f : powf((v + .055f) / 1.055f, 2.4f); };
    return {f(((h >> 16) & 255) / 255.f), f(((h >> 8) & 255) / 255.f), f((h & 255) / 255.f), a};
}
static const float PW = 1080, PH = 720, PX = 1.36f / PW;   // panel pixels, metres per pixel
static const uint32_t C_BG = 0x141a26, C_BTN = 0x263043, C_HOV = 0x3a4965, C_ON = 0x5aa7ff, C_TXT = 0xeef3fb, C_DIM = 0x93a1b8, C_ONTXT = 0x0a1424;

struct UiBuilder {
    World& w;
    float mx = -1, my = -1;
    bool click = false;
    int key = 0;
    explicit UiBuilder(World& ww) : w(ww) {}
    void quad(float x, float y, float ww, float h, vec4 uv0, vec4 uv1, vec4 c, vec4 k) {
        // uv0 = (u0,v0,u1,v1) corners; uv1.xy = constant zw for sdf
        World::UiV v[4];
        for (int i = 0; i < 4; i++) {
            float a = (i & 1), b = (i >> 1);
            v[i] = {(x + ww * a - PW / 2) * PX, (PH / 2 - (y + h * b)) * PX, mixf(uv0.x, uv0.z, a), mixf(uv0.y, uv0.w, b), uv1.x, uv1.y, c.x, c.y, c.z, c.w, k.x, k.y, k.z, k.w};
        }
        for (int i : {0, 2, 1, 1, 2, 3}) w.uiv.push_back(v[i]);
    }
    void box(float x, float y, float ww, float h, float r, vec4 c, float border = 0, float soft = 0) {
        float p = 2;
        quad(x - p, y - p, ww + 2 * p, h + 2 * p, {-ww / 2 - p, -h / 2 - p, ww / 2 + p, h / 2 + p}, {ww / 2, h / 2, 0, 0}, c, {0, r, border, soft});
    }
    float width(const char* s, float size) { auto it = w.glyphs.find(s); return it == w.glyphs.end() ? 0 : it->second.z * size / 48; }
    // align: 0 left, 1 centre, 2 right; y is the vertical centre
    void text(const char* s, float x, float y, float size, vec4 c, int align = 0) {
        auto it = w.glyphs.find(s);
        if (it == w.glyphs.end()) { LOGE("missing label: %s", s); return; }
        vec4 g = it->second;
        float k = size / 48, ww = g.z * k, h = g.w * k;
        if (align == 1) x -= ww / 2;
        if (align == 2) x -= ww;
        quad(x, y - h / 2, ww, h, {g.x / w.atlasW, g.y / w.atlasH, (g.x + g.z) / w.atlasW, (g.y + g.w) / w.atlasH}, {}, c, {1, 0, 0, 0});
    }
    void digits(const char* s, float x, float y, float size, vec4 c, int align) {
        float ww = 0;
        char b[2] = {};
        for (const char* p = s; *p; p++) { b[0] = *p; ww += width(b, size) - 6 * size / 48; }
        if (align == 2) x -= ww;
        if (align == 1) x -= ww / 2;
        for (const char* p = s; *p; p++) { b[0] = *p; text(b, x, y, size, c); x += width(b, size) - 6 * size / 48; }
    }
    bool hot(float x, float y, float ww, float h) {
        key++;
        bool in = mx >= x && mx < x + ww && my >= y && my < y + h;
        if (in) w.hotKey = key;
        return in;
    }
    bool button(const char* s, float x, float y, float ww, float h, bool on, float size = 27) {
        bool hv = hot(x, y, ww, h);
        box(x, y, ww, h, 14, on ? hex(C_ON) : hex(hv ? C_HOV : C_BTN));
        if (hv) box(x, y, ww, h, 14, hex(0xffffff, .55f), 2.5f);
        text(s, x + ww / 2, y + h / 2, size, on ? hex(C_ONTXT) : hex(C_TXT), 1);
        return hv && click;
    }
    // a labelled row of choices; returns the clicked index or -1
    int row(const char* title, float y, std::initializer_list<const char*> items, int sel) {
        text(title, 44, y + 30, 26, hex(C_DIM));
        float x = 176, gap = 12, ww = (PW - 40 - x - gap * (items.size() - 1)) / items.size();
        ww = fminf(ww, 210);
        int i = 0, r = -1;
        for (const char* s : items) { if (button(s, x, y, ww, 60, i == sel)) r = i; x += ww + gap; i++; }
        return r;
    }
};

void World::interact(const std::string& n) {
    gAudio.click++;
    if (n == "ceiling") set.ceiling = !set.ceiling;
    else if (n == "mood") set.mood = !set.mood;
    else if (n == "curtain") set.curtainClosed = !set.curtainClosed;
    else if (n == "tv") set.tv = (set.tv + 1) % 5;
    else if (n == "fridge") set.fridge = !set.fridge;
    else if (n == "washer") set.washer = !set.washer;
    else if (n == "fire") set.campfire = !set.campfire;
    else if (n == "terrace") set.terraceLight = !set.terraceLight;
    else if (n == "deck") set.deckLight = !set.deckLight;
    changed(false);
}

vec3 World::panelPoint(float px, float py, float out) const { return xform(rigidInverse(rig) * menuM, {(px - PW / 2) * PX * menuS, (PH / 2 - py) * PX * menuS, out}); }

static bool rayBox(vec3 o, vec3 d, vec3 lo, vec3 hi, float& t) {
    float t0 = 0, t1 = 20;
    const float *O = &o.x, *D = &d.x, *A = &lo.x, *B = &hi.x;
    for (int i = 0; i < 3; i++) {
        float iv = 1 / (fabsf(D[i]) < 1e-6f ? 1e-6f : D[i]), a = (A[i] - O[i]) * iv, b = (B[i] - O[i]) * iv;
        if (a > b) std::swap(a, b);
        t0 = fmaxf(t0, a); t1 = fminf(t1, b);
    }
    t = t0;
    return t0 <= t1;
}

// a deliberate pointing hand: index stretched out, the other fingers curled
static bool pointing(const Pointer& h) {
    vec3 w = h.joints[1];
    return h.hasJoints && length(h.joints[10] - w) > length(h.joints[15] - w) + .022f;
}

void World::updateUi(float dt, const InputState& in) {
    if (in.menu) openMenu(!menu);
    menuA = approach(menuA, menu ? 1.f : 0.f, dt / .18f);
    bool hands = in.hand[0].hasJoints || in.hand[1].hasJoints;
    if (menu && !menuPlace && length(headPos - vec3(menuM.m[12], menuM.m[13], menuM.m[14])) > 2.4f) menuPlace = true;   // walked away: bring it along
    // switched between bare hands and controllers while the menu is open: move it to the matching distance
    bool ctrl = (in.hand[0].active && !in.hand[0].hasJoints) || (in.hand[1].active && !in.hand[1].hasJoints);
    if (menu && ((hands && !ctrl && menuS > .9f) || (ctrl && !hands && menuS < .9f))) menuPlace = true;
    if (menuPlace && fade < .9f) {
        // in front of the user, a little below eye level and tilted to face them;
        // with bare hands it comes within arm's reach so it can simply be touched
        menuPlace = false;
        menuS = hands ? .46f : 1.f;
        vec3 f(-head.m[8], 0, -head.m[10]);
        f = normalize(f);
        vec3 p = headPos + f * (hands ? .60f : 1.45f);
        p.y = hands ? fmaxf(headPos.y - .17f, .45f) : clampf(headPos.y - .20f, .85f, 1.75f);
        vec3 z = normalize(vec3(headPos.x, headPos.y - .04f, headPos.z) - p), x = normalize(cross({0, 1, 0}, z));
        menuM = basis(x, cross(z, x), z, p);
    }
    uiv.clear();
    prevHot = hotKey;
    hotKey = -1;

    // the hand that acted last owns the pointer
    for (int i = 0; i < 2; i++) if (in.hand[i].active && in.hand[i].click) activeHand = i;
    if (!in.hand[activeHand].active && in.hand[1 - activeHand].active) activeHand = 1 - activeHand;
    UiBuilder u(*this);
    bool onPanel = false, live = menuA > .5f && fade < .5f;
    float cursor = 9;
    std::string hov;
    teleOk = false;
    touchCool = fmaxf(0, touchCool - dt);
    auto button = [&](int i, const std::string& what) { interact(what); if (!in.hand[i].hasJoints) haptic[i]++; };

    // --- direct touch: fingertip on the panel, or a pointing finger on something in the room
    for (int i = 0; i < 2; i++) {
        const Pointer& h = in.hand[i];
        bool wasNear = pokeNear[i];
        pokeNear[i] = false;
        if (!h.active || !h.hasJoints) { pokeDown[i] = pokeArmed[i] = false; touchName[i].clear(); continue; }
        vec3 tip = xform(rig, h.joints[10]);
        if (live) {
            vec3 q = xform(rigidInverse(menuM), tip);
            float px = q.x / (PX * menuS) + PW / 2, py = PH / 2 - q.y / (PX * menuS), m = .02f / (PX * menuS);
            if (px > -m && px < PW + m && py > -m && py < PH + m && q.z < .085f && q.z > -.06f) {
                pokeNear[i] = true;
                activeHand = i;
                bool press = false;
                // must approach from the front, cross the surface once, and lift off before the next press
                if (q.z > .016f) { pokeArmed[i] = true; pokeDown[i] = false; }
                else if (q.z < .006f && pokeArmed[i] && !pokeDown[i]) { pokeDown[i] = true; pokeArmed[i] = false; press = true; }
                u.mx = px; u.my = py; u.click = press; onPanel = true;
                cursor = 7 + 16 * clampf(q.z / .085f, 0, 1);
                continue;
            }
        }
        if (wasNear) pokeArmed[i] = pokeDown[i] = false;
        std::string t;
        if (!menu && pointing(h) && fade < .3f)
            for (auto& n : sc[set.scene].nodes)
                if (!strncmp(n.name, "hit_", 4) && tip.x > n.lo.x - .008f && tip.x < n.hi.x + .008f && tip.y > n.lo.y - .008f && tip.y < n.hi.y + .008f && tip.z > n.lo.z - .008f && tip.z < n.hi.z + .008f) { t = n.name + 4; break; }
        if (auto c = t.find('.'); c != std::string::npos) t.resize(c);
        if (!t.empty() && touchName[i].empty() && touchCool <= 0) { button(i, t); touchCool = .7f; }
        touchName[i] = t;
    }

    // --- small menu button that floats over the left palm while the user looks at it
    {
        const Pointer &l = in.hand[0], &r = in.hand[1];
        bool show = false;
        if (l.active && l.hasJoints && fade < .3f) {
            mat4 pm = rig * l.jointM[0];
            vec3 p = xform(pm, {}), down = normalize(xform(pm, {0, -1, 0}, 0)), to = normalize(headPos - p), fw(-head.m[8], -head.m[9], -head.m[10]);
            show = dot(down, to) > .72f && dot(fw, to * -1.f) > .80f;
            if (show) {
                vec3 c = p + normalize(cross({0, 1, 0}, to)) * .105f + vec3(0, .02f, 0) + to * .02f, z = normalize(headPos - c), x = normalize(cross({0, 1, 0}, z));
                palmM = basis(x, cross(z, x), z, c);
            }
        }
        palmA = approach(palmA, show ? 1.f : 0.f, dt / .15f);
        if (palmA > .6f && r.active && r.hasJoints) {
            float d = length(xform(rig, r.joints[10]) - vec3(palmM.m[12], palmM.m[13], palmM.m[14]));
            if (d < .030f && !palmDown) { palmDown = true; openMenu(!menu); gAudio.click++; }
            else if (d > .055f) palmDown = false;
        }
    }

    // --- far pointing: ray from the hand or the controller
    for (int i = 0; i < 2; i++) {
        const Pointer& h = in.hand[i];
        bool press = h.active && h.click, release = wasHeld[i] && !h.held;
        wasHeld[i] = h.active && h.held;
        if (gestureHand == i && (!h.active || h.cancel)) teleArm = turnArm = false;
        rayHit[i] = false;
        rayLen[i] = 1.2f;
        if (!h.active || pokeNear[i]) continue;
        vec3 o = xform(rig, h.origin), d = normalize(xform(rig, h.dir, 0));
        if (live && !pokeNear[1 - i]) {
            mat4 inv = rigidInverse(menuM);
            vec3 lo = xform(inv, o), ld = xform(inv, d, 0);
            if (ld.z < -1e-4f && lo.z > 0) {
                float t = -lo.z / ld.z, x = lo.x + ld.x * t, y = lo.y + ld.y * t;
                float px = x / (PX * menuS) + PW / 2, py = PH / 2 - y / (PX * menuS);
                if (px > -30 && px < PW + 30 && py > -30 && py < PH + 30) {
                    rayLen[i] = t; rayHit[i] = true;
                    if (i == activeHand) { u.mx = px; u.my = py; u.click = press; onPanel = true; }
                    continue;
                }
            }
        }
        if (i != activeHand || fade > .3f) continue;
        // objects first, then the floor
        float best = 12;
        if (!teleArm && !turnArm)
            for (auto& n : sc[set.scene].nodes) {
                if (strncmp(n.name, "hit_", 4)) continue;
                float t;
                if (rayBox(o, d, n.lo, n.hi, t) && t < best) { best = t; hov = n.name + 4; }
            }
        if (auto c = hov.find('.'); c != std::string::npos) hov.resize(c);
        if (!hov.empty()) { rayLen[i] = best; rayHit[i] = true; hoverPos = o + d * best; if (press) button(i, hov); continue; }
        bool floor = d.y < -.08f;
        if (floor) {
            float t = -o.y / d.y; vec3 p = o + d * t;
            if (t < 7 && walkable(p.x, p.z)) { teleOk = true; telePos = p; rayLen[i] = t; rayHit[i] = teleArm; }
        }
        // hold to aim, let go to move: a stray pinch never throws the user across the room
        if (press && !menu) {
            gestureHand = i;
            teleArm = floor; turnArm = !floor;
            turnAt = (h.hasJoints ? h.joints[1] : h.origin);
            vec3 hr(head.m[0], 0, head.m[2]);
            turnRight = normalize(xform(rigidInverse(rig), hr, 0));
        }
        if (teleArm && gestureHand == i && release) {
            if (teleOk) { rigPos = rigPos + vec3(telePos.x - headPos.x, 0, telePos.z - headPos.z); vig = 1; gAudio.whoosh++; if (!h.hasJoints) haptic[i]++; }
            teleArm = false;
        }
        if (turnArm && gestureHand == i) {      // pinch in the air and pull sideways: turn in 30 degree steps
            float dx = dot((h.hasJoints ? h.joints[1] : h.origin) - turnAt, turnRight);
            if (h.hasJoints && fabsf(dx) > .075f) { float s = dx > 0 ? 1.f : -1.f; snapTurn(s * PI / 6); turnAt = turnAt + turnRight * (s * .075f); }
            if (!h.held) turnArm = false;
        }
    }
    if (menu) teleArm = turnArm = false;
    hoverA = approach(hoverA, (teleOk && teleArm) || !hov.empty() ? 1.f : 0.f, dt / .12f);
    hoverName = hov;
    struct Tail {   // the palm button goes after the panel, with its own matrix
        World& w; UiBuilder& u;
        ~Tail() {
            w.nPanel = (int)w.uiv.size();
            if (w.palmA <= .01f) return;
            u.mx = u.my = -1e4f;
            u.box(PW / 2 - 62, PH / 2 - 62, 124, 124, 62, hex(0x141a26, .92f * w.palmA));
            u.box(PW / 2 - 62, PH / 2 - 62, 124, 124, 62, hex(0x5aa7ff, w.palmA), 5);
            u.text(L("메뉴"), PW / 2, PH / 2, 42, hex(C_TXT, w.palmA), 1);
        }
    } tail{*this, u};

    if (menuA <= 0) return;
    // ---- panel -------------------------------------------------------------------------
    Settings& s = set;
    int sc0 = s.scene;
    u.box(-14, -14, PW + 28, PH + 28, 44, hex(0x000000, .35f), 0, 26);
    u.box(0, 0, PW, PH, 34, hex(C_BG, .95f));
    u.box(0, 0, PW, PH, 34, hex(0x6c86b5, .55f), 2);
    static const char* names[] = {L("우주"), L("숲속"), L("도시"), L("우리 집")};
    static const char* subs[] = {L("우주정거장 전망대"), L("호숫가 모닥불"), L("고층 테라스"), L("8평 풀옵션 원룸")};
    static const uint32_t cols[] = {0x5b46c9, 0x2f8f57, 0x2c6fc4, 0xc9793a};
    int show = pendingScene >= 0 ? pendingScene : sc0;
    for (int i = 0; i < 4; i++) {
        float x = 40 + i * 253.f, y = 34, w0 = 241, h = 112;
        bool hv = u.hot(x, y, w0, h), on = i == show;
        vec4 c = hex(cols[i]);
        if (!on) c = {c.x * .30f, c.y * .30f, c.z * .30f, 1};
        if (hv && !on) c = {c.x * 1.7f, c.y * 1.7f, c.z * 1.7f, 1};
        u.box(x, y, w0, h, 20, c);
        if (on || hv) u.box(x, y, w0, h, 20, hex(0xffffff, on ? .9f : .4f), 3);
        u.text(names[i], x + w0 / 2, y + 42, 36, hex(C_TXT), 1);
        u.text(subs[i], x + w0 / 2, y + 82, 21, hex(on ? 0xe8eefc : 0xa9b6cc), 1);
        if (hv && u.click) goTo(i);
    }
    float y = 170, dy = 74;
    int r, &tm = s.time[sc0], &wx = s.weather[sc0], &ev = s.event[sc0];
    auto timeRow = [&] { if ((r = u.row(L("시간"), y, {L("실시간"), L("아침"), L("낮"), L("노을"), L("밤")}, tm)) >= 0) { tm = r; changed(); } y += dy; };
    auto wxRow = [&] { if ((r = u.row(L("날씨"), y, {L("맑음"), L("구름"), L("안개"), L("비"), L("천둥비"), L("눈")}, wx)) >= 0) { wx = r; changed(); } y += dy; };
    auto pick = [&](const int* ids, int i) { ev = ev == ids[i] ? EV_NONE : ids[i]; evT = 0; changed(false); };
    auto idx = [&](const int* ids, int n) { for (int i = 0; i < n; i++) if (ids[i] == ev) return i; return -1; };
    auto daylight = [&] { if (timeOf() == TM_NIGHT || timeOf() == TM_REAL) tm = TM_NOON; if (wx >= WX_FOG) wx = WX_CLEAR; changed(); };
    if (sc0 == SC_SPACE) {
        if ((r = u.row(L("행성"), y, {L("푸른 행성"), L("고리 행성"), L("붉은 행성"), L("얼음 행성")}, s.planet)) >= 0) { s.planet = r; changed(false); }
        y += dy;
        if ((r = u.row(L("성운"), y, {L("보라"), L("청록"), L("황금"), L("고요")}, s.nebula)) >= 0) { s.nebula = r; changed(); }
        y += dy;
        static const int E[] = {EV_METEOR, EV_COMET, EV_SUPERNOVA, EV_ECLIPSE, EV_FLEET};
        if ((r = u.row(L("이벤트"), y, {L("유성우"), L("혜성"), L("초신성"), L("일식"), L("우주선")}, idx(E, 5))) >= 0) pick(E, r);
        y += dy;
        if ((r = u.row(L("조명"), y, {L("켜기"), L("끄기")}, s.deckLight ? 0 : 1)) >= 0) { s.deckLight = r == 0; changed(false); }
        y += dy;
    } else if (sc0 == SC_FOREST) {
        timeRow(); wxRow();
        if ((r = u.row(L("계절"), y, {L("봄"), L("여름"), L("가을"), L("겨울")}, s.season)) >= 0) { s.season = r; changed(); }
        y += dy;
        static const int E[] = {EV_AURORA, EV_METEOR, EV_RAINBOW};
        u.text(L("즐기기"), 44, y + 30, 26, hex(C_DIM));
        if (u.button(L("모닥불"), 176, y, 158, 60, s.campfire)) { s.campfire = !s.campfire; changed(false); }
        if (u.button(L("반딧불"), 346, y, 158, 60, s.fireflies)) { s.fireflies = !s.fireflies; changed(false); }
        if (u.button(L("오로라"), 516, y, 158, 60, ev == EV_AURORA)) { pick(E, 0); if (ev == EV_AURORA && tm != TM_NIGHT) { tm = TM_NIGHT; if (wx >= WX_FOG) wx = WX_CLEAR; changed(); } }
        if (u.button(L("별똥별"), 686, y, 158, 60, ev == EV_METEOR)) { pick(E, 1); if (ev == EV_METEOR && tm != TM_NIGHT) { tm = TM_NIGHT; if (wx >= WX_FOG) wx = WX_CLEAR; changed(); } }
        if (u.button(L("무지개"), 856, y, 158, 60, ev == EV_RAINBOW)) { pick(E, 2); if (ev) daylight(); }
        y += dy;
    } else if (sc0 == SC_CITY) {
        timeRow(); wxRow();
        static const int E[] = {EV_FIREWORKS, EV_DRONES, EV_AURORA, EV_RAINBOW};
        if ((r = u.row(L("이벤트"), y, {L("불꽃놀이"), L("드론쇼"), L("오로라"), L("무지개")}, idx(E, 4))) >= 0) { pick(E, r); if (ev == EV_RAINBOW) daylight(); else if (ev != EV_NONE && tm != TM_NIGHT) { tm = TM_NIGHT; if (r == 2 && wx >= WX_CLOUDY) wx = WX_CLEAR; changed(); } }
        y += dy;
        if ((r = u.row(L("조명"), y, {L("켜기"), L("끄기")}, s.terraceLight ? 0 : 1)) >= 0) { s.terraceLight = r == 0; changed(false); }
        y += dy;
    } else {
        if (s.outside != SC_SPACE) { timeRow(); wxRow(); }
        else { if ((r = u.row(L("행성"), y, {L("푸른 행성"), L("고리 행성"), L("붉은 행성"), L("얼음 행성")}, s.planet)) >= 0) { s.planet = r; changed(false); } y += dy;
               if ((r = u.row(L("성운"), y, {L("보라"), L("청록"), L("황금"), L("고요")}, s.nebula)) >= 0) { s.nebula = r; changed(); } y += dy; }
        static const int O[] = {SC_CITY, SC_FOREST, SC_SPACE};
        int cur = s.outside == SC_CITY ? 0 : s.outside == SC_FOREST ? 1 : 2;
        u.text(L("창밖"), 44, y + 30, 26, hex(C_DIM));
        static const char* on[] = {L("도시"), L("숲속"), L("우주")};
        for (int i = 0; i < 3; i++) if (u.button(on[i], 176 + i * 152.f, y, 140, 60, i == cur)) { if (i != cur) { s.outside = O[i]; ev = EV_NONE; pendingScene = SC_HOME; keepRig = true; } }
        int e2 = s.outside == SC_CITY ? EV_FIREWORKS : s.outside == SC_FOREST ? EV_AURORA : EV_METEOR;
        const char* en = s.outside == SC_CITY ? L("불꽃놀이") : s.outside == SC_FOREST ? L("오로라") : L("유성우");
        if (u.button(en, 660, y, 180, 60, ev == e2)) { ev = ev == e2 ? EV_NONE : e2; if (ev && e2 != EV_METEOR) { tm = TM_NIGHT; if (wx >= WX_FOG) wx = WX_CLEAR; } changed(); }
        if (u.button(L("커튼"), 852, y, 160, 60, s.curtainClosed)) interact("curtain");
        y += dy;
        u.text(L("조명"), 44, y + 30, 26, hex(C_DIM));
        if (u.button(L("천장등"), 176, y, 150, 60, s.ceiling)) interact("ceiling");
        if (u.button(L("무드등"), 338, y, 150, 60, s.mood)) interact("mood");
        static const uint32_t mc[] = {0xff9a4d, 0xff5e8a, 0x8f6bff, 0x3d9bff, 0x4fe08a};
        for (int i = 0; i < 5; i++) {
            float x = 512 + i * 72.f;
            bool hv = u.hot(x, y, 60, 60);
            u.box(x + 4, y + 4, 52, 52, 26, hex(mc[i], s.mood ? 1 : .45f));
            if (hv || i == s.moodColor) u.box(x, y, 60, 60, 30, hex(0xffffff, i == s.moodColor ? .95f : .5f), 3);
            if (hv && u.click) { s.moodColor = i; s.mood = true; changed(false); gAudio.click++; }
        }
        y += dy;
        if ((r = u.row(L("TV"), y, {L("끄기"), L("벽난로"), L("수족관"), L("오로라"), L("바다")}, s.tv)) >= 0) { s.tv = r; changed(false); }
        y += dy;
    }
    // ---- footer ------------------------------------------------------------------------
    float fy = PH - 134;
    u.box(40, fy - 14, PW - 80, 2, 1, hex(0x3a4660));
    if (u.button(L("자동 변화"), 40, fy + 4, 190, 60, s.autoChange, 25)) { s.autoChange = !s.autoChange; autoT = 20; changed(false); }
    auto stepper = [&](const char* nm, float x, int& v, int lo, int hi) {
        u.text(nm, x, fy + 34, 25, hex(C_DIM));
        float bx = x + 74;
        if (u.button("-", bx, fy + 4, 58, 60, false, 34) && v > lo) { v--; changed(false); }
        float gx = bx + 70, gw = 120;
        u.box(gx, fy + 29, gw, 10, 5, hex(C_BTN));
        if (v > lo) u.box(gx, fy + 29, gw * float(v - lo) / (hi - lo), 10, 5, hex(C_ON));
        if (u.button("+", gx + gw + 12, fy + 4, 58, 60, false, 34) && v < hi) { v++; changed(false); }
    };
    stepper(L("소리"), 262, s.volume, 0, 10);
    stepper(L("밝기"), 622, s.brightness, 0, 5);
    if (u.button(L("닫기"), PW - 40 - 82, fy + 4, 82, 60, false, 25)) menu = false;
    u.text(hands ? (sc0 == SC_HOME ? L("바닥을 향해 핀치했다 놓으면 이동 · 허공에서 핀치하고 옆으로 끌면 회전 · 가전은 손끝으로") : L("바닥을 향해 핀치했다 놓으면 이동 · 허공에서 핀치하고 옆으로 끌면 회전"))
                 : (sc0 == SC_HOME ? L("바닥에 대고 트리거를 눌렀다 놓으면 이동 · 왼쪽 스틱으로 걷기 · 가전과 조명도 눌러 보세요") : L("바닥에 대고 트리거를 눌렀다 놓으면 이동 · 오른쪽 스틱으로 방향 전환")), 44, PH - 38, 21, hex(C_DIM));
    int mins = localMinutes ? localMinutes() : 0;
    char clk[8];
    snprintf(clk, sizeof clk, "%02d:%02d", (mins / 60) % 24, mins % 60);
    u.digits(clk, PW - 44, PH - 38, 27, hex(C_TXT), 2);
    if (onPanel) u.box(u.mx - cursor, u.my - cursor, cursor * 2, cursor * 2, cursor, hex(0xffffff, cursor > 9 ? .55f : .95f), cursor > 9 ? 3.f : 0.f);
    if (u.click && hotKey >= 0) { gAudio.click++; if (!in.hand[activeHand].hasJoints) haptic[activeHand]++; }
}

void World::drawUi() {
    if (!nUi || (menuA <= 0 && palmA <= 0)) return;
    glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
    glDisable(GL_CULL_FACE); glDisable(GL_DEPTH_TEST);   // furniture must never cut into the menu
    glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, atlas);
    pUi.use();
    glBindVertexArray(vaoUi);
    if (menuA > 0 && nPanel) {
        pUi.m("uM", menuM * scaling(vec3(menuS * (.94f + .06f * menuA)))); pUi.f("uAlpha", menuA);
        glDrawArrays(GL_TRIANGLES, 0, nPanel);
    }
    if (nUi > nPanel) {
        pUi.m("uM", palmM * scaling(vec3(.34f))); pUi.f("uAlpha", 1);
        glDrawArrays(GL_TRIANGLES, nPanel, nUi - nPanel);
    }
    glDisable(GL_BLEND); glEnable(GL_DEPTH_TEST); glEnable(GL_CULL_FACE);
}

void World::drawHands() {
    if (fade > .95f) return;
    pHand.use();
    pHand.f("uTip", {0, -99, 0, 0});
    bool panel = menuA > .5f;
    for (int i = 0; i < 2; i++) {
        const Pointer& h = lastIn.hand[i];
        if (!h.active) continue;
        // hands must stay visible in front of the panel, which ignores depth
        glEnable(GL_CULL_FACE); glEnable(GL_DEPTH_TEST);
        if (panel || palmA > 0) glDepthRangef(0, .02f);
        const HandMesh& hm = handMesh[i];
        if (h.hasJoints) {
            pHand.f("uTip", vec4(xform(rig, h.joints[10]), h.pinch));
            pHand.f("uHC", {.50f, .53f, .60f, .90f});
            int count; GLenum type;
            if (!hm.index.empty()) {
                mat4 pal[26];
                for (int k = 0; k < 26; k++) pal[k] = rig * h.jointM[k] * hm.invBind[k];
                static std::vector<vec3> v;
                v.resize(hm.pos.size() * 2);
                for (size_t k = 0; k < hm.pos.size(); k++) {
                    vec3 p, n;
                    for (int j = 0; j < 4; j++) {
                        float w = hm.weight[k * 4 + j];
                        if (w <= 0) continue;
                        const mat4& m = pal[hm.joint[k * 4 + j] % 26];
                        p = p + xform(m, hm.pos[k]) * w; n = n + xform(m, hm.nrm[k], 0) * w;
                    }
                    v[k * 2] = p; v[k * 2 + 1] = normalize(n);
                }
                glBindVertexArray(vaoSkin);
                glBindBuffer(GL_ARRAY_BUFFER, vboSkin);
                glBufferData(GL_ARRAY_BUFFER, v.size() * sizeof(vec3), v.data(), GL_STREAM_DRAW);
                glBufferData(GL_ELEMENT_ARRAY_BUFFER, hm.index.size() * 2, hm.index.data(), GL_STREAM_DRAW);
                pHand.f("uInst", 0); pHand.m("uM", mat4());
                count = (int)hm.index.size(); type = GL_UNSIGNED_SHORT;
                // depth first, then colour, so the inside of the translucent hand never shows
                glDisable(GL_CULL_FACE);
                glColorMask(0, 0, 0, 0);
                glDrawElements(GL_TRIANGLES, count, type, nullptr);
                glColorMask(1, 1, 1, 1);
                glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
                glDrawElements(GL_TRIANGLES, count, type, nullptr);
                glDisable(GL_BLEND);
            } else {
                // joints plus beads along every bone read as a soft glove
                static const int bones[][2] = {{1, 2}, {2, 3}, {3, 4}, {4, 5}, {1, 6}, {6, 7}, {7, 8}, {8, 9}, {9, 10}, {1, 11}, {11, 12}, {12, 13}, {13, 14}, {14, 15}, {1, 16}, {16, 17}, {17, 18}, {18, 19}, {19, 20}, {1, 21}, {21, 22}, {22, 23}, {23, 24}, {24, 25}, {7, 12}, {12, 17}, {17, 22}, {3, 7}};
                std::vector<vec4> v;
                for (auto& b : bones) for (int k = 0; k < 8; k++) { float t = k / 8.f; v.push_back(vec4(xform(rig, mix(h.joints[b[0]], h.joints[b[1]], t)), mixf(h.radius[b[0]], h.radius[b[1]], t) * .92f)); }
                for (int t : {5, 10, 15, 20, 25}) v.push_back(vec4(xform(rig, h.joints[t]), h.radius[t] * .92f));
                glBindBuffer(GL_ARRAY_BUFFER, vboHand);
                glBufferData(GL_ARRAY_BUFFER, v.size() * 16, v.data(), GL_STREAM_DRAW);
                pHand.f("uInst", 1);
                glBindVertexArray(vaoHand);
                glColorMask(0, 0, 0, 0);
                glDrawElementsInstanced(GL_TRIANGLES, nSphere, GL_UNSIGNED_INT, nullptr, (int)v.size());
                glColorMask(1, 1, 1, 1);
                glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
                glDrawElementsInstanced(GL_TRIANGLES, nSphere, GL_UNSIGNED_INT, nullptr, (int)v.size());
                glDisable(GL_BLEND);
            }
        } else {
            pHand.f("uInst", 0); pHand.f("uHC", {.10f, .11f, .13f, 1});
            glBindVertexArray(vaoSphere);
            mat4 g = rig * h.grip;
            for (auto& q : {std::pair<vec3, vec3>{{0, 0, .035f}, {.017f, .019f, .062f}}, {{0, .012f, -.032f}, {.028f, .019f, .034f}}}) {
                pHand.m("uM", g * translation(q.first) * scaling(q.second));
                glDrawElements(GL_TRIANGLES, nSphere, GL_UNSIGNED_INT, nullptr);
            }
        }
        pHand.f("uTip", {0, -99, 0, 0});
        glDepthRangef(0, 1);
        // the beam only appears when it points at something that reacts, or while aiming a move
        bool aim = rayHit[i] && !pokeNear[i] && i == activeHand && (panel || hoverA > .01f);
        if (!aim) continue;
        vec3 o = xform(rig, h.origin), d = normalize(xform(rig, h.dir, 0));
        float len = rayLen[i];
        vec3 x = normalize(cross(fabsf(d.y) > .95f ? vec3(1, 0, 0) : vec3(0, 1, 0), d)), y = cross(d, x);
        if (panel) glDisable(GL_DEPTH_TEST);
        glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA); glDepthMask(GL_FALSE);
        pHand.f("uInst", 0); pHand.f("uHC", {.55f, .80f, 1, h.held ? .75f : .45f});
        glBindVertexArray(vaoSphere);
        vec3 a = o + d * .06f, c = (a + o + d * len) * .5f;
        float hl = fmaxf((len - .06f) * .5f, .01f);
        pHand.m("uM", basis(x * .0014f, y * .0014f, d * hl, c));
        glDrawElements(GL_TRIANGLES, nSphere, GL_UNSIGNED_INT, nullptr);
        pHand.f("uHC", {.8f, .92f, 1, .98f});
        pHand.m("uM", translation(o + d * len) * scaling(vec3((.005f + .003f * len) * (h.held ? .7f : 1.f))));
        glDrawElements(GL_TRIANGLES, nSphere, GL_UNSIGNED_INT, nullptr);
        glDepthMask(GL_TRUE); glDisable(GL_BLEND); glEnable(GL_DEPTH_TEST);
    }
    glEnable(GL_CULL_FACE);
    glBindVertexArray(0);
}
