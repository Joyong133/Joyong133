#include "gfx.h"

mat4 translation(vec3 t) { mat4 r; r.m[12] = t.x; r.m[13] = t.y; r.m[14] = t.z; return r; }
mat4 scaling(vec3 s) { mat4 r; r.m[0] = s.x; r.m[5] = s.y; r.m[10] = s.z; return r; }
mat4 rotationX(float a) { mat4 r; r.m[5] = cosf(a); r.m[6] = sinf(a); r.m[9] = -sinf(a); r.m[10] = cosf(a); return r; }
mat4 rotationY(float a) { mat4 r; r.m[0] = cosf(a); r.m[2] = -sinf(a); r.m[8] = sinf(a); r.m[10] = cosf(a); return r; }
mat4 rotationZ(float a) { mat4 r; r.m[0] = cosf(a); r.m[1] = sinf(a); r.m[4] = -sinf(a); r.m[5] = cosf(a); return r; }
mat4 basis(vec3 x, vec3 y, vec3 z, vec3 p) {
    mat4 r;
    float v[16] = {x.x, x.y, x.z, 0, y.x, y.y, y.z, 0, z.x, z.y, z.z, 0, p.x, p.y, p.z, 1};
    memcpy(r.m, v, sizeof v);
    return r;
}
mat4 poseMatrix(quat q, vec3 p) { return basis(rotate(q, {1, 0, 0}), rotate(q, {0, 1, 0}), rotate(q, {0, 0, 1}), p); }
mat4 rigidInverse(const mat4& a) {
    mat4 r;
    for (int i = 0; i < 3; i++)
        for (int j = 0; j < 3; j++) r.m[j * 4 + i] = a.m[i * 4 + j];
    vec3 t(a.m[12], a.m[13], a.m[14]), n = xform(r, t, 0);
    r.m[12] = -n.x; r.m[13] = -n.y; r.m[14] = -n.z;
    return r;
}
mat4 ortho(float l, float r, float b, float t, float n, float f) {
    mat4 o;
    o.m[0] = 2 / (r - l); o.m[5] = 2 / (t - b); o.m[10] = -2 / (f - n);
    o.m[12] = -(r + l) / (r - l); o.m[13] = -(t + b) / (t - b); o.m[14] = -(f + n) / (f - n);
    return o;
}
mat4 perspectiveTan(float l, float r, float d, float u, float n, float f) {
    mat4 o;
    memset(o.m, 0, sizeof o.m);
    o.m[0] = 2 / (r - l); o.m[5] = 2 / (u - d);
    o.m[8] = (r + l) / (r - l); o.m[9] = (u + d) / (u - d);
    o.m[10] = -(f + n) / (f - n); o.m[11] = -1; o.m[14] = -2 * f * n / (f - n);
    return o;
}
mat4 lookAt(vec3 eye, vec3 at, vec3 up) {
    vec3 z = normalize(eye - at), x = normalize(cross(up, z)), y = cross(z, x);
    return rigidInverse(basis(x, y, z, eye));
}

static GLuint compile(const char* name, GLenum type, const std::string& src) {
    GLuint s = glCreateShader(type);
    const char* p = src.c_str();
    glShaderSource(s, 1, &p, nullptr);
    glCompileShader(s);
    GLint ok = 0;
    glGetShaderiv(s, GL_COMPILE_STATUS, &ok);
    if (!ok) {
        char log[4096] = {};
        glGetShaderInfoLog(s, sizeof log, nullptr, log);
        LOGE("shader %s %s: %s", name, type == GL_VERTEX_SHADER ? "vs" : "fs", log);
    }
    return s;
}
Program makeProgram(const char* name, const std::string& vs, const std::string& fs, const std::string& defs, bool mv) {
    std::string head = "#version 300 es\n";
    std::string vh = head, fh = head;
    if (mv) vh += "#extension GL_OVR_multiview2 : require\nlayout(num_views=2) in;\n#define VIEW int(gl_ViewID_OVR)\n";
    else vh += "#define VIEW 0\n";
    std::string prec = "precision highp float;\nprecision highp int;\nprecision highp sampler2DShadow;\nprecision mediump sampler2DArray;\n";
    Program p;
    p.id = glCreateProgram();
    GLuint v = compile(name, GL_VERTEX_SHADER, vh + prec + defs + vs), f = compile(name, GL_FRAGMENT_SHADER, fh + prec + defs + fs);
    glAttachShader(p.id, v);
    glAttachShader(p.id, f);
    glLinkProgram(p.id);
    GLint ok = 0;
    glGetProgramiv(p.id, GL_LINK_STATUS, &ok);
    if (!ok) {
        char log[4096] = {};
        glGetProgramInfoLog(p.id, sizeof log, nullptr, log);
        LOGE("link %s: %s", name, log);
    }
    glDeleteShader(v);
    glDeleteShader(f);
    GLuint b = glGetUniformBlockIndex(p.id, "Frame");
    if (b != GL_INVALID_INDEX) glUniformBlockBinding(p.id, b, 0);
    return p;
}

GLuint makeTexture(int w, int h, GLenum ifmt, GLenum fmt, GLenum type, const void* data, bool mips, bool repeat) {
    GLuint t;
    glGenTextures(1, &t);
    glBindTexture(GL_TEXTURE_2D, t);
    int levels = 1;
    if (mips) while ((std::max(w, h) >> levels) > 0) levels++;
    glTexStorage2D(GL_TEXTURE_2D, levels, ifmt, w, h);
    if (data) glTexSubImage2D(GL_TEXTURE_2D, 0, 0, 0, w, h, fmt, type, data);
    if (mips) glGenerateMipmap(GL_TEXTURE_2D);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, mips ? GL_LINEAR_MIPMAP_LINEAR : GL_LINEAR);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, repeat ? GL_REPEAT : GL_CLAMP_TO_EDGE);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, repeat ? GL_REPEAT : GL_CLAMP_TO_EDGE);
    return t;
}
GLuint makeCube(int size, GLenum ifmt, bool mips) {
    GLuint t;
    glGenTextures(1, &t);
    glBindTexture(GL_TEXTURE_CUBE_MAP, t);
    int levels = 1;
    if (mips) while ((size >> levels) > 0) levels++;
    glTexStorage2D(GL_TEXTURE_CUBE_MAP, levels, ifmt, size, size);
    glTexParameteri(GL_TEXTURE_CUBE_MAP, GL_TEXTURE_MIN_FILTER, mips ? GL_LINEAR_MIPMAP_LINEAR : GL_LINEAR);
    glTexParameteri(GL_TEXTURE_CUBE_MAP, GL_TEXTURE_MAG_FILTER, GL_LINEAR);
    return t;
}

Node* Scene::node(const char* name) {
    for (auto& n : nodes) if (!strcmp(n.name, name)) return &n;
    return nullptr;
}
GLuint Scene::texture(const char* name) {
    for (size_t i = 0; i < tex.size(); i++) if (texName[i] == name) return tex[i];
    return 0;
}

#pragma pack(push, 1)
struct HTex { char name[48]; uint32_t fmt, w, h, mips, srgb, layers, size; };  // followed by data
struct HNode { char name[48]; int32_t mat; uint32_t firstIndex, indexCount, baseVertex, instFirst, instCount; float xf[16]; float lo[3], hi[3]; };
#pragma pack(pop)

bool loadScene(Scene& s, const std::string& asset) {
    auto d = loadAsset(asset);
    if (d.size() < 32 || memcmp(d.data(), "HSC1", 4)) { LOGE("bad scene %s (%zu)", asset.c_str(), d.size()); return false; }
    const uint8_t* p = d.data() + 4;
    uint32_t h[6];
    memcpy(h, p, 24);
    p += 24;  // nTex nMat nNode nVtxBytes nIdx nInst
    GLint maxAniso = 1;
    glGetIntegerv(GL_MAX_TEXTURE_MAX_ANISOTROPY_EXT, &maxAniso);
    for (uint32_t i = 0; i < h[0]; i++) {
        HTex t;
        memcpy(&t, p, sizeof t);
        p += sizeof t;
        GLuint id;
        glGenTextures(1, &id);
        GLenum tgt = t.layers > 1 ? GL_TEXTURE_2D_ARRAY : GL_TEXTURE_2D;
        glBindTexture(tgt, id);
        // fmt = astc block size (4,5,6,8), 0 = RGBA8, 1 = R8
        GLenum f = GL_RGBA8;
        int bs = t.fmt;
        if (t.fmt == 0) f = t.srgb ? GL_SRGB8_ALPHA8 : GL_RGBA8;
        else if (t.fmt == 1) f = GL_R8;
        else if (t.fmt == 4) f = t.srgb ? GL_COMPRESSED_SRGB8_ALPHA8_ASTC_4x4_KHR : GL_COMPRESSED_RGBA_ASTC_4x4_KHR;
        else if (t.fmt == 5) f = t.srgb ? GL_COMPRESSED_SRGB8_ALPHA8_ASTC_5x5_KHR : GL_COMPRESSED_RGBA_ASTC_5x5_KHR;
        else if (t.fmt == 6) f = t.srgb ? GL_COMPRESSED_SRGB8_ALPHA8_ASTC_6x6_KHR : GL_COMPRESSED_RGBA_ASTC_6x6_KHR;
        else f = t.srgb ? GL_COMPRESSED_SRGB8_ALPHA8_ASTC_8x8_KHR : GL_COMPRESSED_RGBA_ASTC_8x8_KHR;
        const uint8_t* q = p;
        if (t.layers > 1) glTexStorage3D(tgt, t.mips, f, t.w, t.h, t.layers);
        else glTexStorage2D(tgt, t.mips, f, t.w, t.h);
        glPixelStorei(GL_UNPACK_ALIGNMENT, 1);
        for (uint32_t l = 0; l < t.layers; l++)
            for (uint32_t m = 0; m < t.mips; m++) {
                int w = std::max(1u, t.w >> m), hh = std::max(1u, t.h >> m);
                size_t sz = t.fmt == 0 ? w * hh * 4 : t.fmt == 1 ? w * hh : size_t((w + bs - 1) / bs) * ((hh + bs - 1) / bs) * 16;
                if (t.fmt < 2) {
                    GLenum ef = t.fmt ? GL_RED : GL_RGBA;
                    if (t.layers > 1) glTexSubImage3D(tgt, m, 0, 0, l, w, hh, 1, ef, GL_UNSIGNED_BYTE, q);
                    else glTexSubImage2D(tgt, m, 0, 0, w, hh, ef, GL_UNSIGNED_BYTE, q);
                } else if (t.layers > 1) glCompressedTexSubImage3D(tgt, m, 0, 0, l, w, hh, 1, f, sz, q);
                else glCompressedTexSubImage2D(tgt, m, 0, 0, w, hh, f, sz, q);
                q += sz;
            }
        p += t.size;
        glTexParameteri(tgt, GL_TEXTURE_MIN_FILTER, t.mips > 1 ? GL_LINEAR_MIPMAP_LINEAR : GL_LINEAR);
        glTexParameteri(tgt, GL_TEXTURE_MAG_FILTER, GL_LINEAR);
        bool lm = !strncmp(t.name, "lm", 2) && t.name[3] == 0;
        if (lm) {
            glTexParameteri(tgt, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE);
            glTexParameteri(tgt, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE);
            s.lm[t.name[2] - '0'] = id;
        } else if (t.srgb && maxAniso >= 4) glTexParameterf(tgt, GL_TEXTURE_MAX_ANISOTROPY_EXT, 4);
        s.tex.push_back(id);
        s.texName.push_back(t.name);
    }
    s.mats.resize(h[1]);
    memcpy(s.mats.data(), p, h[1] * sizeof(Material));
    p += h[1] * sizeof(Material);
    for (uint32_t i = 0; i < h[2]; i++) {
        HNode n;
        memcpy(&n, p, sizeof n);
        p += sizeof n;
        Node o;
        memcpy(o.name, n.name, 48);
        o.mat = n.mat; o.firstIndex = n.firstIndex; o.indexCount = n.indexCount; o.baseVertex = n.baseVertex;
        o.instFirst = n.instFirst; o.instCount = n.instCount;
        memcpy(o.xf.m, n.xf, 64);
        o.lo = {n.lo[0], n.lo[1], n.lo[2]}; o.hi = {n.hi[0], n.hi[1], n.hi[2]};
        s.nodes.push_back(o);
    }
    glBindVertexArray(0);
    glGenBuffers(1, &s.vbo);
    glBindBuffer(GL_ARRAY_BUFFER, s.vbo);
    glBufferData(GL_ARRAY_BUFFER, h[3], p, GL_STATIC_DRAW);
    p += h[3];
    glGenBuffers(1, &s.ibo);
    glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, s.ibo);
    glBufferData(GL_ELEMENT_ARRAY_BUFFER, h[4] * 4, p, GL_STATIC_DRAW);
    p += h[4] * 4;
    if (h[5]) {
        glGenBuffers(1, &s.inst);
        glBindBuffer(GL_ARRAY_BUFFER, s.inst);
        glBufferData(GL_ARRAY_BUFFER, h[5] * 32, p, GL_STATIC_DRAW);
    }
    s.loaded = true;
    LOGI("scene %s: %u tex %u mat %u nodes %u KB vtx %u tris %u inst", asset.c_str(), h[0], h[1], h[2], h[3] / 1024, h[4] / 3, h[5]);
    return true;
}

void bindSceneVertex(const Scene& s, const Node& n) {
    // pos f32x3 | normal i8x4 | tangent i8x4 | uv0 f32x2 | uv1 u16x2 | color u8x4  = 36 bytes
    const int st = 36;
    size_t b = size_t(n.baseVertex) * st;
    glBindBuffer(GL_ARRAY_BUFFER, s.vbo);
    glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, s.ibo);
    glEnableVertexAttribArray(0); glVertexAttribPointer(0, 3, GL_FLOAT, 0, st, (void*)(b));
    glEnableVertexAttribArray(1); glVertexAttribPointer(1, 4, GL_BYTE, 1, st, (void*)(b + 12));
    glEnableVertexAttribArray(2); glVertexAttribPointer(2, 4, GL_BYTE, 1, st, (void*)(b + 16));
    glEnableVertexAttribArray(3); glVertexAttribPointer(3, 2, GL_FLOAT, 0, st, (void*)(b + 20));
    glEnableVertexAttribArray(4); glVertexAttribPointer(4, 2, GL_UNSIGNED_SHORT, 1, st, (void*)(b + 28));
    glEnableVertexAttribArray(5); glVertexAttribPointer(5, 4, GL_UNSIGNED_BYTE, 1, st, (void*)(b + 32));
    if (n.instCount) {
        size_t o = size_t(n.instFirst) * 32;
        glBindBuffer(GL_ARRAY_BUFFER, s.inst);
        glEnableVertexAttribArray(6); glVertexAttribPointer(6, 4, GL_FLOAT, 0, 32, (void*)o); glVertexAttribDivisor(6, 1);
        glEnableVertexAttribArray(7); glVertexAttribPointer(7, 4, GL_FLOAT, 0, 32, (void*)(o + 16)); glVertexAttribDivisor(7, 1);
    } else {
        glDisableVertexAttribArray(6);
        glDisableVertexAttribArray(7);
    }
}
