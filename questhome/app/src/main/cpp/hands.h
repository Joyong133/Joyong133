// Turns raw hand-tracking samples into a steady pointer. No OpenXR types here, so it can be tested on a desktop.
#pragma once
#include "world.h"

struct HandSample {
    bool valid = false;          // joints located this frame
    vec3 joints[26]; mat4 jointM[26]; float radius[26] = {};
    bool aimValid = false;       // the runtime supplied its own aim ray and pinch strength
    vec3 aimPos, aimDir; float pinch = 0;
    bool systemGesture = false, menuPressed = false;
};

class HandFilter {
public:
    explicit HandFilter(int side) : sd(side ? 1.f : -1.f) {}
    bool menu = false;           // edge: the runtime's menu gesture was made

    Pointer step(const HandSample& s, const mat4& head, float dt) {
        dt = clampf(dt, .001f, .05f);
        menu = s.menuPressed && !menuWas;
        menuWas = s.menuPressed;
        if (!s.valid) {          // ride out short dropouts, then let go without triggering anything
            lost += dt;
            if (lost < .15f && last.active) { last.click = false; return last; }
            seen = 0; held = false; have = false; nHist = 0;
            last = Pointer();
            last.cancel = true;
            return last;
        }
        lost = 0;
        seen += dt;
        Pointer p;
        p.active = p.isHand = p.hasJoints = true;
        for (int i = 0; i < 26; i++) { p.joints[i] = s.joints[i]; p.jointM[i] = s.jointM[i]; p.radius[i] = s.radius[i]; }

        // --- pinch, with hysteresis so that it neither chatters nor drops while dragging
        float gap = length(s.joints[5] - s.joints[10]);
        float str = s.aimValid ? s.pinch : clampf(1 - (gap - .012f) / .040f, 0, 1);
        bool was = held;
        if (s.systemGesture) { held = false; armed = false; p.cancel = true; }
        else if (!held) { if (str < .55f) armed = true; if (armed && str > .85f && seen > .25f) { held = true; armed = false; } }
        else if (str < .55f) { held = false; armed = true; }
        p.pinch = s.systemGesture ? 0 : str;
        p.held = held;
        p.click = held && !was;

        // --- ray
        vec3 o, d;
        if (s.aimValid) { o = s.aimPos; d = s.aimDir; }
        else {                   // from an estimated shoulder through the knuckle of the index finger
            vec3 hp(head.m[12], head.m[13], head.m[14]), rx = normalize(vec3(head.m[0], 0, head.m[2]));
            o = s.joints[7];
            d = normalize(o - (hp + rx * (.17f * sd) + vec3(0, -.20f, 0)));
        }
        if (!have) { fo = o; fd = d; have = true; vFresh = true; }
        auto k = [&](float fc) { float r = 6.2832f * fc * dt; return r / (r + 1); };   // slow hand: strong smoothing, fast hand: almost none
        // speed comes from a low-passed velocity vector, so that shaking back and forth cancels out instead of counting as motion
        if (vFresh) { po = o; pd0 = d; velO = velD = vec3(); vFresh = false; }
        velO = mix(velO, (o - po) * (1 / dt), k(4)); velD = mix(velD, (d - pd0) * (1 / dt), k(4));
        po = o; pd0 = d;
        fo = mix(fo, o, k(1.6f + 9.f * fminf(length(velO), 4)));
        fd = normalize(mix(fd, d, k(1.0f + 6.f * fmaxf(0, fminf(length(velD), 5) - .12f))));
        // closing the fingers tips the hand: use the ray from just before the pinch, and keep that offset while it is held
        t += dt;
        if (p.click) {
            vec3 pd = fd;
            for (int i = 0; i < nHist; i++) { const H& h = hist[(iHist - 1 - i + N) % N]; pd = h.d; if (t - h.t > .07f) break; }
            off = pd - fd;
        }
        if (!held) off = off * expf(-dt * 12);
        hist[iHist] = {t, fd};
        iHist = (iHist + 1) % N;
        if (nHist < N) nHist++;
        p.origin = fo;
        p.dir = normalize(fd + off);
        last = p;
        return p;
    }

private:
    static constexpr int N = 24;
    struct H { float t; vec3 d; } hist[N];
    int nHist = 0, iHist = 0;
    float sd, t = 0, lost = 1, seen = 0;
    bool held = false, armed = false, have = false, menuWas = false;
    vec3 fo, fd, off, po, pd0, velO, velD;
    bool vFresh = true;
    Pointer last;
};
