#include "audio.h"
#include <cmath>
#include <cstring>
#ifdef __ANDROID__
#include <aaudio/AAudio.h>
#endif
AudioParams gAudio;
namespace {
uint32_t rs = 1234567;
inline float wn() { rs ^= rs << 13; rs ^= rs >> 17; rs ^= rs << 5; return int32_t(rs) / 2147483648.f; }
inline float uf() { return wn() * .5f + .5f; }
struct LP { float y = 0; float op(float x, float c) { return y += c * (x - y); } };
struct BP {  // state variable filter
    float l = 0, b = 0;
    float op(float x, float f, float q) { l += f * b; float h = x - l - q * b; b += f * h; return b; }
};
float cf(float hz, float r) { return 1 - expf(-6.2832f * hz / r); }
struct Sm { float v = 0; float to(float t, float k) { return v += (t - v) * k; } };
Sm s[14];
LP w1[2], w2[2], r1[2], r2[2], c1[2], c2[2], sp[2], f1[2], wa[2], th[2], bm[2], in1[2], in2[2], ws[2];
BP wb[2], rb[2], fb[2], cb[2];
double clk = 0;
struct Chirp { float t = 9, len = .1f, f0 = 3000, f1 = 4000, pan = 0, g = 0; float ph = 0; int rep = 0; float gap = 0, wob = 0; } ch[5];
struct Crackle { float e = 0, d = .99f, pan = 0; } cr[4];
float drip = 0, dripPh = 0, dripF = 0, dripPan = 0;
float thT = 9; int thSeen = 0;
float bmT[3] = {9, 9, 9}; int bmSeen = 0, bmI = 0;
float ckT = 9, whT = 9, chT = 9; int ckSeen = 0, whSeen = 0, chSeen = 0;
float pp[8] = {}, padT = 0; int padI = 0; float padMix[4] = {1, 0, 0, 0};
}  // namespace
void synth(float* out, int n, float R) {
    AudioParams& a = gAudio;
    const float kS = 1 - expf(-1.f / (R * .8f)), dt = 1 / R;
    float tg[13] = {a.master, a.wind, a.rain, a.birds, a.crickets, a.fire, a.city, a.space, a.water, a.room, a.indoor, a.pad, a.washer};
    if (a.thunder != thSeen) { thSeen = a.thunder; thT = 0; }
    if (a.boom != bmSeen) { bmSeen = a.boom; bmT[bmI] = -.12f * uf(); bmI = (bmI + 1) % 3; }
    if (a.click != ckSeen) { ckSeen = a.click; ckT = 0; }
    if (a.whoosh != whSeen) { whSeen = a.whoosh; whT = 0; }
    if (a.chime != chSeen) { chSeen = a.chime; chT = 0; }
    const float c200 = cf(200, R), c90 = cf(90, R), c500 = cf(500, R), c60 = cf(60, R), c5k = cf(5200, R), c900 = cf(900, R), c380 = cf(380, R);
    static const float chord[4][4] = {{110, 164.81f, 220, 277.18f}, {92.5f, 138.59f, 220, 277.18f}, {73.42f, 146.83f, 220, 293.66f}, {82.41f, 164.81f, 246.94f, 329.63f}};
    for (int i = 0; i < n; i++) {
        clk += dt;
        float t = float(fmod(clk, 6283.185307));
        float v[13];
        for (int k = 0; k < 13; k++) v[k] = s[k].to(tg[k], kS);
        float o[2] = {0, 0};
        float gust = .55f + .25f * sinf(t * .23f) + .2f * sinf(t * .61f + 1);
        // events

        if (v[3] > .02f) for (auto& c : ch) {
            c.t += dt;
            if (c.t > c.len + c.gap) {
                if (c.rep > 0) { c.rep--; c.t = 0; }
                else if (uf() < dt * .22f * v[3]) { c.t = 0; c.rep = 1 + int(uf() * 6); c.len = .05f + .12f * uf(); c.gap = .03f + .1f * uf(); c.f0 = 2300 + 2600 * uf(); c.f1 = c.f0 * (.75f + .6f * uf()); c.pan = wn(); c.g = .010f + .030f * uf() * uf(); c.wob = uf() < .4f ? 400 * uf() : 0; }
                else c.t = c.len + c.gap + 1;
            }
            if (c.t < c.len) {
                float k = c.t / c.len, f = c.f0 + (c.f1 - c.f0) * k + c.wob * sinf(k * 40);
                c.ph += f * dt; c.ph -= floorf(c.ph);
                float x = (sinf(c.ph * 6.2832f) + .2f * sinf(c.ph * 12.566f)) * sinf(k * 3.1416f) * c.g * v[3];
                o[0] += x * (1 - c.pan * .7f); o[1] += x * (1 + c.pan * .7f);
            }
        }
        if (v[4] > .01f) {
            for (int k = 0; k < 3; k++) {
                float rate = 15 + k * 1.7f, pulse = fmaxf(0.f, sinf(t * rate));
                float grp = fmaxf(0.f, sinf(t * (.9f + k * .23f) + k * 2.f));
                float x = sinf(t * 6.2832f * (3950 + k * 420)) * pulse * pulse * (grp > .15f ? fminf(1.f, (grp - .15f) * 4) : 0) * .0075f * v[4];
                float p = k == 0 ? -.6f : k == 1 ? .7f : .1f;
                o[0] += x * (1 - p); o[1] += x * (1 + p);
            }
        }
        if (v[5] > .01f && uf() < dt * 16 * v[5]) { auto& c = cr[int(uf() * 3.99f)]; c.e = .05f + .30f * uf() * uf() * uf(); c.d = expf(-1 / (R * (.0012f + .006f * uf()))); c.pan = wn() * .3f; }
        if ((v[8] > .01f || v[2] > .2f) && uf() < dt * (2.2f * v[8])) { drip = .02f + .02f * uf(); dripF = 700 + 1300 * uf(); dripPh = 0; dripPan = wn() * .6f; }
        dripPh += dripF * dt; dripF *= 1 + dt * 5; drip *= 1 - dt * 28;
        thT += dt;
        float thEnv = thT < 9 ? (1 - expf(-thT * 2.2f)) * expf(-thT * .62f) * (.7f + .3f * sinf(thT * 7.f + sinf(thT * 3.1f) * 2)) : 0;
        float bE = 0;
        for (float& b : bmT) { b += dt; if (b > 0 && b < 3) bE += expf(-b * 3.6f) * (1 - expf(-b * 220)); }
        ckT += dt; whT += dt; chT += dt; padT += dt;
        if (padT > 11) { padT = 0; padI = (padI + 1) % 4; }
        for (int k = 0; k < 4; k++) padMix[k] += ((k == padI ? 1.f : 0.f) - padMix[k]) * dt * .45f;
        float pad = 0;
        if (v[11] > .005f || v[7] > .005f) {
            for (int k = 0; k < 4; k++) {
                float f = 0; for (int q = 0; q < 4; q++) f += chord[q][k] * padMix[q];
                f = chord[padI][k];
                pp[k] += f * dt; pp[k] -= floorf(pp[k]); pp[k + 4] += f * 1.0031f * dt; pp[k + 4] -= floorf(pp[k + 4]);
                float e = fminf(1.f, padT * .35f) * fminf(1.f, (11 - padT) * .35f);
                pad += (sinf(pp[k] * 6.2832f) + sinf(pp[k + 4] * 6.2832f) + .25f * sinf(pp[k] * 12.566f)) * e * (.8f + .2f * sinf(t * (.31f + k * .07f)));
            }
            pad *= .016f * (v[11] + .4f * v[7]);
        }
        for (int c = 0; c < 2; c++) {
            float w = wn(), x = 0;
            float wl = w1[c].op(w, c500);
            x += (w2[c].op(wl, c200) * 1.6f + wb[c].op(w, .055f + .03f * gust + (c ? .004f : 0), .35f) * .05f) * v[1] * gust * .55f;       // wind
            float rr = w - r1[c].op(w, c900);
            x += (r2[c].op(rr, c5k) * .085f + rb[c].op(w, .12f, .8f) * .035f) * v[2] * (.9f + .1f * gust);                       // rain
            x += (c1[c].op(w, c90) * .9f + c2[c].op(w, c380) * .10f + cb[c].op(w, .045f, .6f) * .012f * gust) * v[6] * .5f;       // city rumble
            float sl = sp[c].op(w, c60);
            x += (sl * .9f + sinf(t * 6.2832f * 48.f + c * .4f) * .012f + sinf(t * 6.2832f * 72.3f) * .005f) * v[7] * .55f;        // station hum
            x += (f1[c].op(w, c200) * .20f + fb[c].op(w, .05f, .9f) * .02f) * v[5] * (.75f + .25f * sinf(t * 5.1f + 2 * sinf(t * 2.3f)));  // fire bed
            x += wa[c].op(w, c900) * .035f * v[8] * (.6f + .4f * sinf(t * .8f + c));                                            // shore
            x += (sinf(t * 6.2832f * 60.f) * .0035f + ws[c].op(w, c380) * .008f) * v[9];                                           // fridge / air
            x += (c1[c].y * .5f + sinf(t * 6.2832f * 24.f) * .02f) * v[12] * (.6f + .4f * sinf(t * 4.2f)) * .7f;                      // washer
            for (auto& q : cr) { x += w * q.e * v[5] * (c ? 1 + q.pan : 1 - q.pan) * .7f; if (c) q.e *= q.d; }
            x += sinf(dripPh * 6.2832f) * drip * (c ? 1 + dripPan : 1 - dripPan) * .6f * v[8];
            x += (th[c].op(w, c90 * (1 + 2 * expf(-thT * 1.2f))) * 3.4f) * thEnv * .75f;
            x += (bm[c].op(w, c200) * 1.5f) * bE * .55f;
            // outdoor sounds are muffled when a window is between us and them
            float muff = in2[c].op(in1[c].op(x, c500), c900) * .62f;
            float ind = v[10];
            float dry = w * .0f;
            if (ckT < .05f) dry += sinf(ckT * 6.2832f * 1500) * expf(-ckT * 110) * .10f;
            if (whT < .6f) dry += wl * sinf(whT / .6f * 3.1416f) * .22f;
            if (chT < 1.6f) dry += (sinf(chT * 6.2832f * 659.3f) + .6f * sinf(chT * 6.2832f * 987.8f) * (chT > .09f)) * expf(-chT * 3.6f) * .045f * fminf(1.f, chT * 200);
            float y = (x + (muff - x) * ind + (x - muff) * 0 + dry + pad + o[c] * (1 - .8f * ind)) * v[0] * 1.5f;
            out[i * 2 + c] = tanhf(y);
        }
    }
}
#ifdef __ANDROID__
static AAudioStream* st = nullptr;
static aaudio_data_callback_result_t cb_(AAudioStream* s, void*, void* d, int32_t n) { synth((float*)d, n, (float)AAudioStream_getSampleRate(s)); return AAUDIO_CALLBACK_RESULT_CONTINUE; }
bool audioStart() {
    if (st) return true;
    AAudioStreamBuilder* b;
    if (AAudio_createStreamBuilder(&b) != AAUDIO_OK) return false;
    AAudioStreamBuilder_setFormat(b, AAUDIO_FORMAT_PCM_FLOAT);
    AAudioStreamBuilder_setChannelCount(b, 2);
    AAudioStreamBuilder_setSampleRate(b, 48000);
    AAudioStreamBuilder_setPerformanceMode(b, AAUDIO_PERFORMANCE_MODE_NONE);
    AAudioStreamBuilder_setUsage(b, AAUDIO_USAGE_GAME);
    AAudioStreamBuilder_setDataCallback(b, cb_, nullptr);
    aaudio_result_t r = AAudioStreamBuilder_openStream(b, &st);
    AAudioStreamBuilder_delete(b);
    if (r != AAUDIO_OK) { st = nullptr; return false; }
    return AAudioStream_requestStart(st) == AAUDIO_OK;
}
void audioStop() { if (st) { AAudioStream_requestStop(st); AAudioStream_close(st); st = nullptr; } }
#else
bool audioStart() { return true; }
void audioStop() {}
#endif
