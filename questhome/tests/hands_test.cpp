// Checks the hand pointer logic with synthetic tracking data.
// g++ -std=c++17 -I../app/src/main/cpp hands_test.cpp ../app/src/main/cpp/gfx.cpp -lGLESv2 -lEGL && ./a.out
#include "hands.h"
#include <cstdio>
std::vector<uint8_t> loadAsset(const std::string&) { return {}; }
static int bad = 0;
static void check(bool c, const char* what) { printf("%s %s\n", c ? "ok  " : "FAIL", what); bad += !c; }
static HandSample hand(float gap, vec3 off = {}, bool aim = false, float pinch = 0, vec3 dir = {0, 0, -1}) {
    HandSample s;
    s.valid = true;
    for (int i = 0; i < 26; i++) s.joints[i] = vec3(.2f, 1.2f, -.3f) + off;
    s.joints[5] = s.joints[10] + vec3(gap, 0, 0);
    s.aimValid = aim; s.aimPos = s.joints[7]; s.aimDir = normalize(dir); s.pinch = pinch;
    return s;
}
int main() {
    const float dt = 1 / 90.f;
    mat4 head = translation({0, 1.6f, 0});
    Rng r(3);
    {   // pinch from joint distance: one click, held, one release
        HandFilter f(1); int clicks = 0; bool held = false;
        for (int i = 0; i < 40; i++) clicks += f.step(hand(.06f), head, dt).click;
        check(clicks == 0, "open hand never clicks");
        for (int i = 0; i < 40; i++) { auto p = f.step(hand(.011f + r.r(-.004f, .006f)), head, dt); clicks += p.click; held = p.held; }
        check(clicks == 1 && held, "noisy pinch gives exactly one click and stays held");
        for (int i = 0; i < 40; i++) held = f.step(hand(.06f), head, dt).held;
        check(!held, "opening the hand releases");
    }
    {   // a hand that enters view already pinched must not click
        HandFilter f(0); int clicks = 0;
        for (int i = 0; i < 90; i++) clicks += f.step(hand(.005f), head, dt).click;
        check(clicks == 0, "hand appearing while pinched does not click");
    }
    {   // short dropouts keep the drag, long ones cancel it
        HandFilter f(1);
        for (int i = 0; i < 40; i++) f.step(hand(.06f), head, dt);
        for (int i = 0; i < 10; i++) f.step(hand(.008f), head, dt);
        Pointer p; for (int i = 0; i < 8; i++) p = f.step(HandSample(), head, dt);
        check(p.active && p.held && !p.click, "90 ms dropout keeps holding");
        for (int i = 0; i < 20; i++) p = f.step(HandSample(), head, dt);
        check(!p.active && p.cancel && !p.held, "long dropout cancels");
    }
    {   // ray steadiness and responsiveness
        HandFilter f(1); float raw = 0, out = 0; Pointer p;
        for (int i = 0; i < 300; i++) {
            vec3 d(r.r(-.01f, .01f), r.r(-.01f, .01f), -1);
            p = f.step(hand(.06f, {}, true, 0, d), head, dt);
            if (i > 60) { raw += d.x * d.x; out += p.dir.x * p.dir.x; }
        }
        printf("     jitter reduced %.1fx\n", sqrtf(raw / out));
        check(raw > out * 9, "jitter reduced at least 3x");
        for (int i = 0; i < 12; i++) p = f.step(hand(.06f, {}, true, 0, {.5f, 0, -1}), head, dt);
        check(p.dir.x > .36f, "fast 27 degree move is mostly followed within 130 ms");
    }
    {   // closing the fingers tips the ray down by 5 degrees; the click must land where the user aimed
        HandFilter f(1); Pointer p; float at = 9;
        for (int i = 0; i < 60; i++) p = f.step(hand(.06f, {}, true, 0), head, dt);
        for (int i = 0; i < 12; i++) { float k = i / 11.f; p = f.step(hand(.06f, {}, true, k, {0, -.09f * k, -1}), head, dt); if (p.click) at = p.dir.y; }
        printf("     ray moved %.2f degrees at the click\n", fabsf(at) * 57.3f);
        check(fabsf(at) < .018f, "click lands within 1 degree of the aim");
    }
    {   // system gesture swallows the pinch; menu gesture fires once
        HandFilter f(0); int clicks = 0, menus = 0;
        for (int i = 0; i < 40; i++) f.step(hand(.06f, {}, true, 0), head, dt);
        for (int i = 0; i < 40; i++) { auto s = hand(.005f, {}, true, 1); s.systemGesture = true; s.menuPressed = i > 10; clicks += f.step(s, head, dt).click; menus += f.menu; }
        check(clicks == 0 && menus == 1, "system gesture does not click, menu gesture fires once");
    }
    return bad;
}
