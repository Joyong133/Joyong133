// Small GLES3 layer: math, shader/texture helpers and the .hsc scene container.
#pragma once
#include <GLES3/gl3.h>
#include <GLES2/gl2ext.h>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <map>
#include <string>
#include <vector>

#ifdef __ANDROID__
#include <android/log.h>
#define LOGI(...) __android_log_print(ANDROID_LOG_INFO, "HomeVR", __VA_ARGS__)
#define LOGE(...) __android_log_print(ANDROID_LOG_ERROR, "HomeVR", __VA_ARGS__)
#else
#include <cstdio>
#define LOGI(...) (fprintf(stderr, __VA_ARGS__), fputc('\n', stderr))
#define LOGE(...) (fprintf(stderr, "ERROR: " __VA_ARGS__), fputc('\n', stderr))
#endif

constexpr float PI = 3.14159265f;
struct vec2 { float x = 0, y = 0; };
struct vec3 {
    float x = 0, y = 0, z = 0;
    vec3() = default;
    vec3(float a, float b, float c) : x(a), y(b), z(c) {}
    explicit vec3(float a) : x(a), y(a), z(a) {}
};
struct vec4 {
    float x = 0, y = 0, z = 0, w = 0;
    vec4() = default;
    vec4(float a, float b, float c, float d) : x(a), y(b), z(c), w(d) {}
    vec4(vec3 v, float d) : x(v.x), y(v.y), z(v.z), w(d) {}
};
inline vec3 operator+(vec3 a, vec3 b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
inline vec3 operator-(vec3 a, vec3 b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
inline vec3 operator-(vec3 a) { return {-a.x, -a.y, -a.z}; }
inline vec3 operator*(vec3 a, float s) { return {a.x * s, a.y * s, a.z * s}; }
inline vec3 operator*(vec3 a, vec3 b) { return {a.x * b.x, a.y * b.y, a.z * b.z}; }
inline float dot(vec3 a, vec3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
inline vec3 cross(vec3 a, vec3 b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
inline float length(vec3 a) { return sqrtf(dot(a, a)); }
inline vec3 normalize(vec3 a) { float l = length(a); return l > 1e-9f ? a * (1 / l) : vec3(0, 1, 0); }
inline float clampf(float v, float a, float b) { return v < a ? a : v > b ? b : v; }
inline float mixf(float a, float b, float t) { return a + (b - a) * t; }
inline vec3 mix(vec3 a, vec3 b, float t) { return a + (b - a) * t; }
inline float smooth(float a, float b, float x) { float t = clampf((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }
inline float approach(float v, float target, float step) { return v < target ? fminf(v + step, target) : fmaxf(v - step, target); }

struct quat { float x = 0, y = 0, z = 0, w = 1; };
inline quat operator*(quat a, quat b) {
    return {a.w * b.x + a.x * b.w + a.y * b.z - a.z * b.y, a.w * b.y - a.x * b.z + a.y * b.w + a.z * b.x,
            a.w * b.z + a.x * b.y - a.y * b.x + a.z * b.w, a.w * b.w - a.x * b.x - a.y * b.y - a.z * b.z};
}
inline vec3 rotate(quat q, vec3 v) {
    vec3 u(q.x, q.y, q.z), t = cross(u, v) * 2.f;
    return v + t * q.w + cross(u, t);
}
inline quat yawQuat(float a) { return {0, sinf(a / 2), 0, cosf(a / 2)}; }

struct mat4 {  // column major
    float m[16] = {1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1};
};
inline mat4 operator*(const mat4& a, const mat4& b) {
    mat4 r;
    for (int c = 0; c < 4; c++)
        for (int i = 0; i < 4; i++) {
            float s = 0;
            for (int k = 0; k < 4; k++) s += a.m[k * 4 + i] * b.m[c * 4 + k];
            r.m[c * 4 + i] = s;
        }
    return r;
}
inline vec3 xform(const mat4& a, vec3 v, float w = 1) {
    return {a.m[0] * v.x + a.m[4] * v.y + a.m[8] * v.z + a.m[12] * w, a.m[1] * v.x + a.m[5] * v.y + a.m[9] * v.z + a.m[13] * w,
            a.m[2] * v.x + a.m[6] * v.y + a.m[10] * v.z + a.m[14] * w};
}
mat4 translation(vec3 t);
mat4 scaling(vec3 s);
mat4 rotationX(float a);
mat4 rotationY(float a);
mat4 rotationZ(float a);
mat4 poseMatrix(quat q, vec3 p);
mat4 basis(vec3 x, vec3 y, vec3 z, vec3 p);
mat4 rigidInverse(const mat4& m);
mat4 ortho(float l, float r, float b, float t, float n, float f);
mat4 perspectiveTan(float l, float r, float d, float u, float n, float f);
mat4 lookAt(vec3 eye, vec3 at, vec3 up);

struct Rng {
    uint32_t s;
    explicit Rng(uint32_t seed) : s(seed * 2654435761u + 1) {}
    float f() { s ^= s << 13; s ^= s >> 17; s ^= s << 5; return (s >> 8) / 16777216.f; }
    float r(float a, float b) { return a + (b - a) * f(); }
    int i(int n) { return int(f() * n) % n; }
};

// platform hook
std::vector<uint8_t> loadAsset(const std::string& name);

struct Program {
    GLuint id = 0;
    std::map<std::string, GLint> loc;
    GLint u(const char* n) {
        auto it = loc.find(n);
        if (it != loc.end()) return it->second;
        return loc[n] = glGetUniformLocation(id, n);
    }
    void use() { glUseProgram(id); }
    void f(const char* n, float a) { glUniform1f(u(n), a); }
    void f(const char* n, float a, float b) { glUniform2f(u(n), a, b); }
    void f(const char* n, vec3 v) { glUniform3f(u(n), v.x, v.y, v.z); }
    void f(const char* n, vec4 v) { glUniform4f(u(n), v.x, v.y, v.z, v.w); }
    void i(const char* n, int a) { glUniform1i(u(n), a); }
    void m(const char* n, const mat4& a) { glUniformMatrix4fv(u(n), 1, GL_FALSE, a.m); }
};
// multiview = compile for GL_OVR_multiview2 with two views
Program makeProgram(const char* name, const std::string& vs, const std::string& fs, const std::string& defs, bool multiview);

struct Material {
    char name[32];
    int32_t tex[4];  // base, normal, arm, extra
    vec4 color;
    float rough, metal, emissive, normalScale;
    uint32_t flags;
};
enum MatFlags { MF_ALPHA = 1, MF_FOLIAGE = 2, MF_BLEND = 4, MF_TERRAIN = 8, MF_LEAF = 16, MF_NOLM = 32, MF_SCREEN = 64, MF_GLASS = 128, MF_NOSHADOW = 256, MF_CUTDECOR = 512 };
struct Node {
    char name[48];
    int32_t mat;
    uint32_t firstIndex, indexCount, baseVertex, instFirst, instCount;
    mat4 xf;
    vec3 lo, hi;
    bool visible = true;
};
struct Scene {
    std::vector<GLuint> tex;
    std::vector<std::string> texName;
    std::vector<Material> mats;
    std::vector<Node> nodes;
    GLuint vbo = 0, ibo = 0, inst = 0;
    GLuint lm[4] = {0, 0, 0, 0};
    bool loaded = false;
    Node* node(const char* name);
    GLuint texture(const char* name);
};
bool loadScene(Scene& s, const std::string& asset);
void bindSceneVertex(const Scene& s, const Node& n);

GLuint makeTexture(int w, int h, GLenum ifmt, GLenum fmt, GLenum type, const void* data, bool mips, bool repeat);
GLuint makeCube(int size, GLenum ifmt, bool mips);
