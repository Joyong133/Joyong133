// OpenXR shell: session, swapchain, controllers, hands. All drawing lives in World.
#ifdef __ANDROID__
#include <android/asset_manager.h>
#include <android_native_app_glue.h>
#include <jni.h>
#include <unistd.h>
#define XR_USE_PLATFORM_ANDROID
#define XR_USE_GRAPHICS_API_OPENGL_ES
#else
#define XR_USE_PLATFORM_EGL          // desktop build runs against a simulated headset
#define XR_USE_GRAPHICS_API_OPENGL_ES
#endif
#include "audio.h"
#include "hands.h"
#include <EGL/egl.h>
#include <EGL/eglext.h>
#include <openxr/openxr.h>
#include <openxr/openxr_platform.h>
#include <ctime>
#include <fstream>
#include <set>

#ifdef __ANDROID__
static android_app* gApp = nullptr;
std::vector<uint8_t> loadAsset(const std::string& n) {
    std::vector<uint8_t> r;
    AAsset* a = AAssetManager_open(gApp->activity->assetManager, n.c_str(), AASSET_MODE_STREAMING);
    if (!a) { LOGE("asset %s missing", n.c_str()); return r; }
    r.resize(AAsset_getLength64(a));
    size_t at = 0;
    while (at < r.size()) { int k = AAsset_read(a, r.data() + at, r.size() - at); if (k <= 0) break; at += k; }
    AAsset_close(a);
    return r;
}
#else
static std::string gAssetDir = "assets";
std::vector<uint8_t> loadAsset(const std::string& n) {
    std::ifstream f(gAssetDir + "/" + n, std::ios::binary);
    return std::vector<uint8_t>((std::istreambuf_iterator<char>(f)), {});
}
#endif

static XrInstance inst = XR_NULL_HANDLE;
static bool ok(XrResult r, const char* what) {
    if (XR_SUCCEEDED(r)) return true;
    char b[XR_MAX_RESULT_STRING_SIZE] = "?";
    if (inst) xrResultToString(inst, r, b);
    LOGE("%s: %s (%d)", what, b, r);
    return false;
}
static vec3 v3(const XrVector3f& v) { return {v.x, v.y, v.z}; }
static mat4 pm(const XrPosef& p) { return poseMatrix({p.orientation.x, p.orientation.y, p.orientation.z, p.orientation.w}, v3(p.position)); }
static constexpr XrPosef IDENT = {{0, 0, 0, 1}, {0, 0, 0}};

typedef void (GL_APIENTRY* PFN_MV)(GLenum, GLenum, GLuint, GLint, GLint, GLsizei);
typedef void (GL_APIENTRY* PFN_MVMS)(GLenum, GLenum, GLuint, GLint, GLsizei, GLint, GLsizei);

struct Xr {
    XrSystemId sys = XR_NULL_SYSTEM_ID;
    XrSession ses = XR_NULL_HANDLE;
    XrSpace base = XR_NULL_HANDLE, viewSp = XR_NULL_HANDLE;
    float baseY = 0;                          // only when no floor-level space exists
    std::set<std::string> ext;
    bool running = false, quit = false, focused = false;
    EGLDisplay dpy = EGL_NO_DISPLAY; EGLConfig cfg = nullptr; EGLContext ctx = EGL_NO_CONTEXT; EGLSurface surf = EGL_NO_SURFACE;

    XrSwapchain sw = XR_NULL_HANDLE;
    std::vector<XrSwapchainImageOpenGLESKHR> img;
    std::vector<GLuint> fbo;
    GLuint depth = 0;
    int W = 0, H = 0;
    float scale = 1;

    XrActionSet as = XR_NULL_HANDLE;
    XrAction aAim, aGrip, aSelect, aStick, aMenu, aHaptic;
    XrPath side[2];
    XrSpace aimSp[2] = {}, gripSp[2] = {};
    XrHandTrackerEXT trk[2] = {};
    HandFilter filt[2] = {HandFilter(0), HandFilter(1)};
    bool selWas[2] = {}, menuWas = false;

    PFN_xrLocateHandJointsEXT locateJoints = nullptr;
    PFN_xrGetHandMeshFB getMesh = nullptr;
    PFN_xrRequestDisplayRefreshRateFB setRate = nullptr;
    PFN_xrEnumerateDisplayRefreshRatesFB enumRates = nullptr;
    PFN_xrCreateFoveationProfileFB mkFov = nullptr;
    PFN_xrDestroyFoveationProfileFB rmFov = nullptr;
    PFN_xrUpdateSwapchainFB updSw = nullptr;
    PFN_xrPerfSettingsSetPerformanceLevelEXT perf = nullptr;
    int quality = 0, slow = 0, frames = 0;
    XrTime lastT = 0;
    std::vector<float> rates;

    bool has(const char* e) const { return ext.count(e) > 0; }
    template <class T> void fn(const char* n, T& f) { if (XR_FAILED(xrGetInstanceProcAddr(inst, n, (PFN_xrVoidFunction*)&f))) f = nullptr; }

    bool createInstance() {
#ifdef __ANDROID__
        PFN_xrInitializeLoaderKHR il = nullptr;
        xrGetInstanceProcAddr(XR_NULL_HANDLE, "xrInitializeLoaderKHR", (PFN_xrVoidFunction*)&il);
        if (il) {
            XrLoaderInitInfoAndroidKHR li{XR_TYPE_LOADER_INIT_INFO_ANDROID_KHR};
            li.applicationVM = gApp->activity->vm;
            li.applicationContext = gApp->activity->clazz;
            il((XrLoaderInitInfoBaseHeaderKHR*)&li);
        }
#endif
        uint32_t n = 0;
        if (!ok(xrEnumerateInstanceExtensionProperties(nullptr, 0, &n, nullptr), "extensions")) return false;
        std::vector<XrExtensionProperties> pr(n, {XR_TYPE_EXTENSION_PROPERTIES});
        xrEnumerateInstanceExtensionProperties(nullptr, n, &n, pr.data());
        std::set<std::string> avail;
        for (auto& p : pr) avail.insert(p.extensionName);
        std::vector<const char*> use;
        for (const char* e : {
                 XR_KHR_OPENGL_ES_ENABLE_EXTENSION_NAME,
#ifdef __ANDROID__
                 XR_KHR_ANDROID_CREATE_INSTANCE_EXTENSION_NAME,
#else
                 XR_MNDX_EGL_ENABLE_EXTENSION_NAME,
#endif
                 XR_EXT_LOCAL_FLOOR_EXTENSION_NAME, XR_EXT_HAND_TRACKING_EXTENSION_NAME, XR_FB_HAND_TRACKING_AIM_EXTENSION_NAME, XR_FB_HAND_TRACKING_MESH_EXTENSION_NAME,
                 XR_FB_DISPLAY_REFRESH_RATE_EXTENSION_NAME, XR_FB_SWAPCHAIN_UPDATE_STATE_EXTENSION_NAME, XR_FB_FOVEATION_EXTENSION_NAME,
                 XR_FB_FOVEATION_CONFIGURATION_EXTENSION_NAME, XR_EXT_PERFORMANCE_SETTINGS_EXTENSION_NAME})
            if (avail.count(e)) { use.push_back(e); ext.insert(e); } else LOGI("no %s", e);
        XrInstanceCreateInfo ci{XR_TYPE_INSTANCE_CREATE_INFO};
#ifdef __ANDROID__
        XrInstanceCreateInfoAndroidKHR ca{XR_TYPE_INSTANCE_CREATE_INFO_ANDROID_KHR};
        ca.applicationVM = gApp->activity->vm;
        ca.applicationActivity = gApp->activity->clazz;
        ci.next = &ca;
#endif
        strcpy(ci.applicationInfo.applicationName, "My Home");
        strcpy(ci.applicationInfo.engineName, "none");
        ci.applicationInfo.applicationVersion = 1;
        ci.applicationInfo.apiVersion = XR_MAKE_VERSION(1, 0, 0);
        ci.enabledExtensionCount = (uint32_t)use.size();
        ci.enabledExtensionNames = use.data();
        if (!ok(xrCreateInstance(&ci, &inst), "instance")) return false;
        XrSystemGetInfo gi{XR_TYPE_SYSTEM_GET_INFO};
        gi.formFactor = XR_FORM_FACTOR_HEAD_MOUNTED_DISPLAY;
        return ok(xrGetSystem(inst, &gi, &sys), "system");
    }

    bool createGl() {
#ifdef __ANDROID__
        dpy = eglGetDisplay(EGL_DEFAULT_DISPLAY);
#else
        auto gpd = (PFNEGLGETPLATFORMDISPLAYEXTPROC)eglGetProcAddress("eglGetPlatformDisplayEXT");
        dpy = gpd(EGL_PLATFORM_SURFACELESS_MESA, EGL_DEFAULT_DISPLAY, nullptr);
#endif
        if (!eglInitialize(dpy, nullptr, nullptr)) return false;
        eglBindAPI(EGL_OPENGL_ES_API);
        const EGLint want[] = {EGL_RED_SIZE, 8, EGL_GREEN_SIZE, 8, EGL_BLUE_SIZE, 8, EGL_ALPHA_SIZE, 8, EGL_DEPTH_SIZE, 0, EGL_STENCIL_SIZE, 0, EGL_SAMPLES, 0,
                               EGL_RENDERABLE_TYPE, EGL_OPENGL_ES3_BIT, EGL_SURFACE_TYPE, EGL_PBUFFER_BIT, EGL_NONE};
        EGLint n = 0;
        if (!eglChooseConfig(dpy, want, &cfg, 1, &n) || !n) { LOGE("no egl config"); return false; }
        const EGLint ca[] = {EGL_CONTEXT_CLIENT_VERSION, 3, EGL_NONE};
        ctx = eglCreateContext(dpy, cfg, EGL_NO_CONTEXT, ca);
        const EGLint pa[] = {EGL_WIDTH, 16, EGL_HEIGHT, 16, EGL_NONE};
        surf = eglCreatePbufferSurface(dpy, cfg, pa);
        if (!eglMakeCurrent(dpy, surf, surf, ctx)) { LOGE("egl make current %x", eglGetError()); return false; }
        LOGI("%s | %s", glGetString(GL_RENDERER), glGetString(GL_VERSION));
        return true;
    }

    bool createSession() {
        // the specification requires this call before the session is created
        PFN_xrGetOpenGLESGraphicsRequirementsKHR req = nullptr;
        fn("xrGetOpenGLESGraphicsRequirementsKHR", req);
        XrGraphicsRequirementsOpenGLESKHR gr{XR_TYPE_GRAPHICS_REQUIREMENTS_OPENGL_ES_KHR};
        if (!req || !ok(req(inst, sys, &gr), "gl requirements")) return false;
        XrSessionCreateInfo si{XR_TYPE_SESSION_CREATE_INFO};
#ifdef __ANDROID__
        XrGraphicsBindingOpenGLESAndroidKHR gb{XR_TYPE_GRAPHICS_BINDING_OPENGL_ES_ANDROID_KHR};
        gb.display = dpy; gb.config = cfg; gb.context = ctx;
#else
        XrGraphicsBindingEGLMNDX gb{XR_TYPE_GRAPHICS_BINDING_EGL_MNDX};
        gb.getProcAddress = eglGetProcAddress; gb.display = dpy; gb.config = cfg; gb.context = ctx;
#endif
        si.next = &gb;
        si.systemId = sys;
        if (!ok(xrCreateSession(inst, &si, &ses), "session")) return false;

        uint32_t n = 0;
        xrEnumerateReferenceSpaces(ses, 0, &n, nullptr);
        std::vector<XrReferenceSpaceType> rs(n);
        xrEnumerateReferenceSpaces(ses, n, &n, rs.data());
        auto hasSp = [&](XrReferenceSpaceType t) { for (auto r : rs) if (r == t) return true; return false; };
        XrReferenceSpaceCreateInfo ri{XR_TYPE_REFERENCE_SPACE_CREATE_INFO};
        ri.poseInReferenceSpace = IDENT;
        ri.referenceSpaceType = XR_REFERENCE_SPACE_TYPE_VIEW;
        if (!ok(xrCreateReferenceSpace(ses, &ri, &viewSp), "view space")) return false;
        // floor level and re-centred with the system button; stage would ignore re-centring
        if (has(XR_EXT_LOCAL_FLOOR_EXTENSION_NAME) && hasSp(XR_REFERENCE_SPACE_TYPE_LOCAL_FLOOR_EXT)) ri.referenceSpaceType = XR_REFERENCE_SPACE_TYPE_LOCAL_FLOOR_EXT;
        else if (hasSp(XR_REFERENCE_SPACE_TYPE_STAGE)) ri.referenceSpaceType = XR_REFERENCE_SPACE_TYPE_STAGE;
        else { ri.referenceSpaceType = XR_REFERENCE_SPACE_TYPE_LOCAL; ri.poseInReferenceSpace.position.y = -1.6f; }
        LOGI("reference space %d", ri.referenceSpaceType);
        return ok(xrCreateReferenceSpace(ses, &ri, &base), "base space");
    }

    bool createSwapchain(bool& mv) {
        uint32_t n = 0;
        XrViewConfigurationView vc[2] = {{XR_TYPE_VIEW_CONFIGURATION_VIEW}, {XR_TYPE_VIEW_CONFIGURATION_VIEW}};
        if (!ok(xrEnumerateViewConfigurationViews(inst, sys, XR_VIEW_CONFIGURATION_TYPE_PRIMARY_STEREO, 2, &n, vc), "views")) return false;
        W = vc[0].recommendedImageRectWidth; H = vc[0].recommendedImageRectHeight;
        xrEnumerateSwapchainFormats(ses, 0, &n, nullptr);
        std::vector<int64_t> f(n);
        xrEnumerateSwapchainFormats(ses, n, &n, f.data());
        bool srgb = false;
        for (auto q : f) srgb |= q == GL_SRGB8_ALPHA8;
        if (!srgb) { LOGE("no sRGB swapchain format"); return false; }
        XrSwapchainCreateInfo ci{XR_TYPE_SWAPCHAIN_CREATE_INFO};
        XrSwapchainCreateInfoFoveationFB cf{XR_TYPE_SWAPCHAIN_CREATE_INFO_FOVEATION_FB};
        cf.flags = XR_SWAPCHAIN_CREATE_FOVEATION_SCALED_BIN_BIT_FB;
        if (has(XR_FB_FOVEATION_EXTENSION_NAME) && has(XR_FB_FOVEATION_CONFIGURATION_EXTENSION_NAME) && has(XR_FB_SWAPCHAIN_UPDATE_STATE_EXTENSION_NAME)) ci.next = &cf;
        ci.usageFlags = XR_SWAPCHAIN_USAGE_COLOR_ATTACHMENT_BIT | XR_SWAPCHAIN_USAGE_SAMPLED_BIT;
        ci.format = GL_SRGB8_ALPHA8;
        ci.sampleCount = 1; ci.width = W; ci.height = H; ci.faceCount = 1; ci.arraySize = 2; ci.mipCount = 1;
        if (!ok(xrCreateSwapchain(ses, &ci, &sw), "swapchain")) return false;
        xrEnumerateSwapchainImages(sw, 0, &n, nullptr);
        img.assign(n, {XR_TYPE_SWAPCHAIN_IMAGE_OPENGL_ES_KHR});
        if (!ok(xrEnumerateSwapchainImages(sw, n, &n, (XrSwapchainImageBaseHeader*)img.data()), "swapchain images")) return false;

        std::set<std::string> gl;
        GLint k = 0;
        glGetIntegerv(GL_NUM_EXTENSIONS, &k);
        for (int i = 0; i < k; i++) gl.insert((const char*)glGetStringi(GL_EXTENSIONS, i));
        auto fMv = (PFN_MV)eglGetProcAddress("glFramebufferTextureMultiviewOVR");
        auto fMs = (PFN_MVMS)eglGetProcAddress("glFramebufferTextureMultisampleMultiviewOVR");
        mv = gl.count("GL_OVR_multiview2") && fMv;
#ifndef __ANDROID__
        if (getenv("NO_MULTIVIEW")) mv = false;
#endif
        bool ms = mv && gl.count("GL_OVR_multiview_multisampled_render_to_texture") && fMs;
        LOGI("swapchain %dx%d x%d, multiview %d, msaa %d", W, H, n, mv, ms ? 4 : 1);
        glGenTextures(1, &depth);
        glBindTexture(GL_TEXTURE_2D_ARRAY, depth);
        glTexStorage3D(GL_TEXTURE_2D_ARRAY, 1, GL_DEPTH_COMPONENT24, W, H, 2);
        fbo.resize(mv ? n : n * 2);
        glGenFramebuffers((int)fbo.size(), fbo.data());
        for (uint32_t i = 0; i < fbo.size(); i++) {
            glBindFramebuffer(GL_DRAW_FRAMEBUFFER, fbo[i]);
            GLuint c = img[mv ? i : i / 2].image;
            if (ms) {
                fMs(GL_DRAW_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, c, 0, 4, 0, 2);
                fMs(GL_DRAW_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, depth, 0, 4, 0, 2);
            } else if (mv) {
                fMv(GL_DRAW_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, c, 0, 0, 2);
                fMv(GL_DRAW_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, depth, 0, 0, 2);
            } else {
                glFramebufferTextureLayer(GL_DRAW_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, c, 0, i & 1);
                glFramebufferTextureLayer(GL_DRAW_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, depth, 0, i & 1);
            }
            GLenum st = glCheckFramebufferStatus(GL_DRAW_FRAMEBUFFER);
            if (st != GL_FRAMEBUFFER_COMPLETE) { LOGE("framebuffer %x", st); return false; }
        }
        glBindFramebuffer(GL_FRAMEBUFFER, 0);
        return true;
    }

    bool createActions() {
        XrActionSetCreateInfo si{XR_TYPE_ACTION_SET_CREATE_INFO};
        strcpy(si.actionSetName, "main"); strcpy(si.localizedActionSetName, "Main");
        if (!ok(xrCreateActionSet(inst, &si, &as), "action set")) return false;
        xrStringToPath(inst, "/user/hand/left", &side[0]);
        xrStringToPath(inst, "/user/hand/right", &side[1]);
        auto mk = [&](XrAction& a, const char* n, const char* l, XrActionType t) {
            XrActionCreateInfo c{XR_TYPE_ACTION_CREATE_INFO};
            strcpy(c.actionName, n); strcpy(c.localizedActionName, l);
            c.actionType = t; c.countSubactionPaths = 2; c.subactionPaths = side;
            ok(xrCreateAction(as, &c, &a), n);
        };
        mk(aAim, "aim", "Aim", XR_ACTION_TYPE_POSE_INPUT);
        mk(aGrip, "grip", "Grip", XR_ACTION_TYPE_POSE_INPUT);
        mk(aSelect, "select", "Select", XR_ACTION_TYPE_FLOAT_INPUT);
        mk(aStick, "stick", "Move and turn", XR_ACTION_TYPE_VECTOR2F_INPUT);
        mk(aMenu, "menu", "Open menu", XR_ACTION_TYPE_BOOLEAN_INPUT);
        mk(aHaptic, "haptic", "Tick", XR_ACTION_TYPE_VIBRATION_OUTPUT);
        auto P = [&](const char* s) { XrPath p = 0; ok(xrStringToPath(inst, s, &p), s); return p; };
        // the simple-controller profile is left out on purpose: Quest feeds it from the hands,
        // which would hide the real hand tracking behind an emulated controller
        XrActionSuggestedBinding b[] = {
            {aAim, P("/user/hand/left/input/aim/pose")}, {aAim, P("/user/hand/right/input/aim/pose")},
            {aGrip, P("/user/hand/left/input/grip/pose")}, {aGrip, P("/user/hand/right/input/grip/pose")},
            {aSelect, P("/user/hand/left/input/trigger/value")}, {aSelect, P("/user/hand/right/input/trigger/value")},
            {aStick, P("/user/hand/left/input/thumbstick")}, {aStick, P("/user/hand/right/input/thumbstick")},
            {aMenu, P("/user/hand/left/input/menu/click")}, {aMenu, P("/user/hand/left/input/x/click")}, {aMenu, P("/user/hand/right/input/a/click")},
            {aHaptic, P("/user/hand/left/output/haptic")}, {aHaptic, P("/user/hand/right/output/haptic")}};
        XrInteractionProfileSuggestedBinding sb{XR_TYPE_INTERACTION_PROFILE_SUGGESTED_BINDING};
        sb.interactionProfile = P("/interaction_profiles/oculus/touch_controller");
        sb.suggestedBindings = b; sb.countSuggestedBindings = sizeof b / sizeof *b;
        ok(xrSuggestInteractionProfileBindings(inst, &sb), "bindings");
        for (int i = 0; i < 2; i++) {
            XrActionSpaceCreateInfo c{XR_TYPE_ACTION_SPACE_CREATE_INFO};
            c.poseInActionSpace = IDENT; c.subactionPath = side[i];
            c.action = aAim; ok(xrCreateActionSpace(ses, &c, &aimSp[i]), "aim space");
            c.action = aGrip; ok(xrCreateActionSpace(ses, &c, &gripSp[i]), "grip space");
        }
        XrSessionActionSetsAttachInfo ai{XR_TYPE_SESSION_ACTION_SETS_ATTACH_INFO};
        ai.countActionSets = 1; ai.actionSets = &as;
        return ok(xrAttachSessionActionSets(ses, &ai), "attach actions");
    }

    void createHands(World& w) {
        if (!has(XR_EXT_HAND_TRACKING_EXTENSION_NAME)) return;
        XrSystemHandTrackingPropertiesEXT hp{XR_TYPE_SYSTEM_HAND_TRACKING_PROPERTIES_EXT};
        XrSystemProperties sp{XR_TYPE_SYSTEM_PROPERTIES};
        sp.next = &hp;
        xrGetSystemProperties(inst, sys, &sp);
        if (!hp.supportsHandTracking) { LOGI("hand tracking not supported or switched off"); return; }
        PFN_xrCreateHandTrackerEXT mk = nullptr;
        fn("xrCreateHandTrackerEXT", mk);
        fn("xrLocateHandJointsEXT", locateJoints);
        if (has(XR_FB_HAND_TRACKING_MESH_EXTENSION_NAME)) fn("xrGetHandMeshFB", getMesh);
        if (!mk || !locateJoints) return;
        for (int i = 0; i < 2; i++) {
            XrHandTrackerCreateInfoEXT c{XR_TYPE_HAND_TRACKER_CREATE_INFO_EXT};
            c.hand = i ? XR_HAND_RIGHT_EXT : XR_HAND_LEFT_EXT;
            c.handJointSet = XR_HAND_JOINT_SET_DEFAULT_EXT;
            if (!ok(mk(ses, &c, &trk[i]), "hand tracker")) { trk[i] = XR_NULL_HANDLE; continue; }
            loadMesh(w, i);
        }
    }

    bool meshDone[2] = {}; int meshTry[2] = {};
    void loadMesh(World& w, int i) {
        if (!getMesh || !trk[i] || meshDone[i] || meshTry[i]++ > 20) return;
        XrHandTrackingMeshFB m{XR_TYPE_HAND_TRACKING_MESH_FB};
        if (XR_FAILED(getMesh(trk[i], &m)) || !m.vertexCountOutput || !m.indexCountOutput || m.jointCountOutput != 26) return;
        uint32_t nv = m.vertexCountOutput, ni = m.indexCountOutput;
        std::vector<XrPosef> bind(26); std::vector<float> rad(26); std::vector<XrHandJointEXT> par(26);
        std::vector<XrVector3f> p(nv), nr(nv); std::vector<XrVector2f> uv(nv); std::vector<XrVector4sFB> bi(nv); std::vector<XrVector4f> bw(nv); std::vector<int16_t> ix(ni);
        m.jointCapacityInput = 26; m.vertexCapacityInput = nv; m.indexCapacityInput = ni;
        m.jointBindPoses = bind.data(); m.jointRadii = rad.data(); m.jointParents = par.data();
        m.vertexPositions = p.data(); m.vertexNormals = nr.data(); m.vertexUVs = uv.data(); m.vertexBlendIndices = bi.data(); m.vertexBlendWeights = bw.data(); m.indices = ix.data();
        if (!ok(getMesh(trk[i], &m), "hand mesh")) return;
        HandMesh h;
        for (int k = 0; k < 26; k++) h.invBind[k] = rigidInverse(pm(bind[k]));
        for (uint32_t k = 0; k < nv; k++) {
            h.pos.push_back(v3(p[k])); h.nrm.push_back(v3(nr[k]));
            for (int16_t q : {bi[k].x, bi[k].y, bi[k].z, bi[k].w}) h.joint.push_back((uint8_t)(q < 0 ? 0 : q));
            for (float q : {bw[k].x, bw[k].y, bw[k].z, bw[k].w}) h.weight.push_back(q);
        }
        for (int16_t q : ix) if ((uint16_t)q >= nv) { LOGE("hand mesh index out of range"); return; }
        h.index.assign(ix.begin(), ix.end());
        LOGI("hand mesh %d: %u vertices", i, nv);
        w.setHandMesh(i, std::move(h));
        meshDone[i] = true;
    }

    // --- quality: start high, step down once if the headset cannot keep up
    void applyQuality() {
        if (setRate && !rates.empty()) {
            float want = quality == 0 ? 90.f : 72.f, best = 0;
            for (float r : rates) if (r <= want + .5f && r > best) best = r;
            if (best > 0) ok(setRate(ses, best), "refresh rate");
        }
        if (mkFov && updSw) {
            XrFoveationLevelProfileCreateInfoFB l{XR_TYPE_FOVEATION_LEVEL_PROFILE_CREATE_INFO_FB};
            l.level = quality < 2 ? XR_FOVEATION_LEVEL_MEDIUM_FB : XR_FOVEATION_LEVEL_HIGH_FB;
            l.dynamic = XR_FOVEATION_DYNAMIC_DISABLED_FB;
            XrFoveationProfileCreateInfoFB c{XR_TYPE_FOVEATION_PROFILE_CREATE_INFO_FB};
            c.next = &l;
            XrFoveationProfileFB pr = XR_NULL_HANDLE;
            if (ok(mkFov(ses, &c, &pr), "foveation")) {
                XrSwapchainStateFoveationFB s{XR_TYPE_SWAPCHAIN_STATE_FOVEATION_FB};
                s.profile = pr;
                ok(updSw(sw, (XrSwapchainStateBaseHeaderFB*)&s), "foveation state");
                if (rmFov) rmFov(pr);
            }
        }
        scale = quality < 3 ? 1.f : quality == 3 ? .86f : .74f;
        LOGI("quality step %d", quality);
    }
    void watch(XrTime t, XrDuration period) {
        if (lastT && period > 0) {
            frames++;
            if (t - lastT > period * 3 / 2) slow++;
            if (frames >= 360) {
                if (slow > 36 && quality < 4) { quality++; applyQuality(); }
                frames = slow = 0;
            }
        }
        lastT = t;
    }

    bool init(World& w) {
        if (!createInstance() || !createGl() || !createSession()) return false;
        bool mv = false;
        if (!createSwapchain(mv) || !createActions()) return false;
        if (!w.init(mv)) return false;
        createHands(w);
        if (has(XR_FB_DISPLAY_REFRESH_RATE_EXTENSION_NAME)) {
            fn("xrRequestDisplayRefreshRateFB", setRate);
            fn("xrEnumerateDisplayRefreshRatesFB", enumRates);
            uint32_t n = 0;
            if (enumRates && XR_SUCCEEDED(enumRates(ses, 0, &n, nullptr))) { rates.resize(n); enumRates(ses, n, &n, rates.data()); }
        }
        if (has(XR_FB_FOVEATION_EXTENSION_NAME) && has(XR_FB_FOVEATION_CONFIGURATION_EXTENSION_NAME) && has(XR_FB_SWAPCHAIN_UPDATE_STATE_EXTENSION_NAME)) {
            fn("xrCreateFoveationProfileFB", mkFov); fn("xrDestroyFoveationProfileFB", rmFov); fn("xrUpdateSwapchainFB", updSw);
        }
        if (has(XR_EXT_PERFORMANCE_SETTINGS_EXTENSION_NAME)) fn("xrPerfSettingsSetPerformanceLevelEXT", perf);
        return true;
    }

    void events() {
        XrEventDataBuffer e{XR_TYPE_EVENT_DATA_BUFFER};
        while (xrPollEvent(inst, &e) == XR_SUCCESS) {
            if (e.type == XR_TYPE_EVENT_DATA_SESSION_STATE_CHANGED) {
                auto& s = *(XrEventDataSessionStateChanged*)&e;
                LOGI("session state %d", s.state);
                focused = s.state == XR_SESSION_STATE_FOCUSED;
                if (s.state == XR_SESSION_STATE_READY) {
                    XrSessionBeginInfo b{XR_TYPE_SESSION_BEGIN_INFO};
                    b.primaryViewConfigurationType = XR_VIEW_CONFIGURATION_TYPE_PRIMARY_STEREO;
                    running = ok(xrBeginSession(ses, &b), "begin");
                    lastT = 0; frames = slow = 0;
                    if (running) {
                        applyQuality();
                        if (perf) { perf(ses, XR_PERF_SETTINGS_DOMAIN_CPU_EXT, XR_PERF_SETTINGS_LEVEL_SUSTAINED_LOW_EXT); perf(ses, XR_PERF_SETTINGS_DOMAIN_GPU_EXT, XR_PERF_SETTINGS_LEVEL_SUSTAINED_HIGH_EXT); }
                        audioStart();
                    }
                } else if (s.state == XR_SESSION_STATE_STOPPING) {
                    running = false;
                    audioStop();
                    ok(xrEndSession(ses), "end");
                } else if (s.state == XR_SESSION_STATE_EXITING || s.state == XR_SESSION_STATE_LOSS_PENDING) { running = false; quit = true; }
            } else if (e.type == XR_TYPE_EVENT_DATA_INSTANCE_LOSS_PENDING) { running = false; quit = true; }
            e = {XR_TYPE_EVENT_DATA_BUFFER};
        }
    }

    InputState input(World& w, XrTime t, const mat4& head, float dt) {
        InputState in;
        if (!focused) {          // a system menu is open: hands and controllers belong to it
            for (int i = 0; i < 2; i++) { filt[i].step(HandSample(), head, .05f); in.hand[i].cancel = true; selWas[i] = true; }
            menuWas = true;
            return in;
        }
        XrActiveActionSet aa{as, XR_NULL_PATH};
        XrActionsSyncInfo sy{XR_TYPE_ACTIONS_SYNC_INFO};
        sy.countActiveActionSets = 1; sy.activeActionSets = &aa;
        if (xrSyncActions(ses, &sy) != XR_SUCCESS) return in;
        const XrSpaceLocationFlags need = XR_SPACE_LOCATION_POSITION_VALID_BIT | XR_SPACE_LOCATION_ORIENTATION_VALID_BIT;
        bool menuNow = false;
        for (int i = 0; i < 2; i++) {
            XrActionStateGetInfo g{XR_TYPE_ACTION_STATE_GET_INFO};
            g.subactionPath = side[i];
            XrActionStatePose ps{XR_TYPE_ACTION_STATE_POSE};
            g.action = aAim; xrGetActionStatePose(ses, &g, &ps);
            XrSpaceLocation la{XR_TYPE_SPACE_LOCATION}, lg{XR_TYPE_SPACE_LOCATION};
            Pointer& p = in.hand[i];
            if (ps.isActive && XR_SUCCEEDED(xrLocateSpace(aimSp[i], base, t, &la)) && (la.locationFlags & need) == need) {
                XrActionStateFloat f{XR_TYPE_ACTION_STATE_FLOAT};
                XrActionStateVector2f v{XR_TYPE_ACTION_STATE_VECTOR2F};
                XrActionStateBoolean b{XR_TYPE_ACTION_STATE_BOOLEAN};
                g.action = aSelect; xrGetActionStateFloat(ses, &g, &f);
                g.action = aStick; xrGetActionStateVector2f(ses, &g, &v);
                g.action = aMenu; xrGetActionStateBoolean(ses, &g, &b);
                mat4 m = pm(la.pose);
                p.active = true;
                p.origin = v3(la.pose.position);
                p.dir = normalize(xform(m, {0, 0, -1}, 0));
                p.grip = XR_SUCCEEDED(xrLocateSpace(gripSp[i], base, t, &lg)) && (lg.locationFlags & need) == need ? pm(lg.pose) : m;
                bool sel = f.isActive && f.currentState > (selWas[i] ? .35f : .6f);
                p.held = sel; p.click = sel && !selWas[i];
                selWas[i] = sel;
                if (v.isActive) (i ? in.stickR : in.stickL) = {v.currentState.x, v.currentState.y};
                menuNow |= b.isActive && b.currentState;
                filt[i].step(HandSample(), head, .05f);
                continue;
            }
            selWas[i] = true;    // a trigger that is already down when the controller comes back is not a click
            HandSample s;
            if (trk[i]) {
                XrHandJointLocationEXT jl[XR_HAND_JOINT_COUNT_EXT];
                XrHandJointLocationsEXT ls{XR_TYPE_HAND_JOINT_LOCATIONS_EXT};
                ls.jointCount = XR_HAND_JOINT_COUNT_EXT; ls.jointLocations = jl;
                XrHandTrackingAimStateFB am{XR_TYPE_HAND_TRACKING_AIM_STATE_FB};
                XrHandTrackingScaleFB sc{XR_TYPE_HAND_TRACKING_SCALE_FB};
                sc.sensorOutput = sc.currentOutput = 1;
                void** tail = &ls.next;
                if (has(XR_FB_HAND_TRACKING_AIM_EXTENSION_NAME)) { *tail = &am; tail = (void**)&am.next; }
                if (getMesh) *tail = &sc;
                XrHandJointsLocateInfoEXT li{XR_TYPE_HAND_JOINTS_LOCATE_INFO_EXT};
                li.baseSpace = base; li.time = t;
                if (XR_SUCCEEDED(locateJoints(trk[i], &li, &ls)) && ls.isActive) {
                    s.valid = true;
                    float k = sc.currentOutput > .4f && sc.currentOutput < 2.5f ? sc.currentOutput : 1;
                    for (int j = 0; j < 26; j++) {
                        if ((jl[j].locationFlags & need) != need) { s.valid = false; break; }
                        s.joints[j] = v3(jl[j].pose.position);
                        s.jointM[j] = pm(jl[j].pose) * scaling(vec3(k));
                        s.radius[j] = jl[j].radius;
                    }
                    if (s.valid && has(XR_FB_HAND_TRACKING_AIM_EXTENSION_NAME)) {
                        s.systemGesture = am.status & XR_HAND_TRACKING_AIM_SYSTEM_GESTURE_BIT_FB;
                        s.menuPressed = am.status & XR_HAND_TRACKING_AIM_MENU_PRESSED_BIT_FB;
                        if (am.status & XR_HAND_TRACKING_AIM_VALID_BIT_FB) {
                            s.aimValid = true;
                            s.aimPos = v3(am.aimPose.position);
                            s.aimDir = normalize(xform(pm(am.aimPose), {0, 0, -1}, 0));
                            s.pinch = fmaxf(am.pinchStrengthIndex, am.status & XR_HAND_TRACKING_AIM_INDEX_PINCHING_BIT_FB ? 1.f : 0.f);
                        }
                    }
                    if (s.valid) loadMesh(w, i);
                }
            }
            p = filt[i].step(s, head, dt);
            if (filt[i].menu) in.menu = true;
        }
        if (menuNow && !menuWas) in.menu = true;
        menuWas = menuNow;
        return in;
    }

    void frame(World& w, bool loaded) {
        XrFrameState fs{XR_TYPE_FRAME_STATE};
        XrFrameWaitInfo fw{XR_TYPE_FRAME_WAIT_INFO};
        if (!ok(xrWaitFrame(ses, &fw, &fs), "wait")) return;
        XrFrameBeginInfo fb{XR_TYPE_FRAME_BEGIN_INFO};
        xrBeginFrame(ses, &fb);
        XrFrameEndInfo fe{XR_TYPE_FRAME_END_INFO};
        fe.displayTime = fs.predictedDisplayTime;
        fe.environmentBlendMode = XR_ENVIRONMENT_BLEND_MODE_OPAQUE;
        XrCompositionLayerProjection lp{XR_TYPE_COMPOSITION_LAYER_PROJECTION};
        XrCompositionLayerProjectionView pv[2] = {{XR_TYPE_COMPOSITION_LAYER_PROJECTION_VIEW}, {XR_TYPE_COMPOSITION_LAYER_PROJECTION_VIEW}};
        const XrCompositionLayerBaseHeader* layers[] = {(XrCompositionLayerBaseHeader*)&lp};
        XrView vw[2] = {{XR_TYPE_VIEW}, {XR_TYPE_VIEW}};
        XrViewState vs{XR_TYPE_VIEW_STATE};
        XrViewLocateInfo vl{XR_TYPE_VIEW_LOCATE_INFO};
        vl.viewConfigurationType = XR_VIEW_CONFIGURATION_TYPE_PRIMARY_STEREO;
        vl.displayTime = fs.predictedDisplayTime; vl.space = base;
        uint32_t n = 0;
        float dt = lastT ? clampf((fs.predictedDisplayTime - lastT) * 1e-9f, .001f, .1f) : .011f;
        watch(fs.predictedDisplayTime, loaded ? fs.predictedDisplayPeriod : 0);
        if (loaded && fs.shouldRender && XR_SUCCEEDED(xrLocateViews(ses, &vl, &vs, 2, &n, vw)) && (vs.viewStateFlags & XR_VIEW_STATE_ORIENTATION_VALID_BIT)) {
            XrSpaceLocation h{XR_TYPE_SPACE_LOCATION};
            xrLocateSpace(viewSp, base, fs.predictedDisplayTime, &h);
            mat4 head = pm(h.pose);
            InputState in = input(w, fs.predictedDisplayTime, head, dt);
            w.update(dt, head, in);
            for (int i = 0; i < 2; i++) if (w.haptic[i]) {
                w.haptic[i] = 0;
                XrHapticActionInfo ha{XR_TYPE_HAPTIC_ACTION_INFO};
                ha.action = aHaptic; ha.subactionPath = side[i];
                XrHapticVibration hv{XR_TYPE_HAPTIC_VIBRATION};
                hv.amplitude = .25f; hv.duration = 18000000; hv.frequency = XR_FREQUENCY_UNSPECIFIED;
                xrApplyHapticFeedback(ses, &ha, (XrHapticBaseHeader*)&hv);
            }
            EyeView ev[2];
            for (int i = 0; i < 2; i++) ev[i] = {pm(vw[i].pose), tanf(vw[i].fov.angleLeft), tanf(vw[i].fov.angleRight), tanf(vw[i].fov.angleDown), tanf(vw[i].fov.angleUp)};
            uint32_t k = 0;
            XrSwapchainImageWaitInfo wi{XR_TYPE_SWAPCHAIN_IMAGE_WAIT_INFO};
            wi.timeout = XR_INFINITE_DURATION;
            if (ok(xrAcquireSwapchainImage(sw, nullptr, &k), "acquire") && ok(xrWaitSwapchainImage(sw, &wi), "wait image")) {
                int rw = int(W * scale) & ~7, rh = int(H * scale) & ~7;
                bool mv = fbo.size() == img.size();
                for (int e = 0; e < (mv ? 1 : 2); e++) {
                    w.prepare(ev + e, mv ? 2 : 1);
                    glBindFramebuffer(GL_FRAMEBUFFER, fbo[mv ? k : k * 2 + e]);
                    glViewport(0, 0, rw, rh);
                    glEnable(GL_SCISSOR_TEST); glScissor(0, 0, rw, rh);
                    w.render();
                    glDisable(GL_SCISSOR_TEST);
                    const GLenum dz = GL_DEPTH_ATTACHMENT;
                    glInvalidateFramebuffer(GL_FRAMEBUFFER, 1, &dz);
                    if (onImage) onImage(e, rw, rh, img[k].image);
                }
                glBindFramebuffer(GL_FRAMEBUFFER, 0);
                glFlush();
                xrReleaseSwapchainImage(sw, nullptr);
                for (int i = 0; i < 2; i++) {
                    pv[i].pose = vw[i].pose; pv[i].fov = vw[i].fov;
                    pv[i].subImage.swapchain = sw; pv[i].subImage.imageArrayIndex = i;
                    pv[i].subImage.imageRect = {{0, 0}, {rw, rh}};
                }
                lp.space = base; lp.viewCount = 2; lp.views = pv;
                fe.layerCount = 1; fe.layers = layers;
            }
        }
        ok(xrEndFrame(ses, &fe), "end frame");
    }
    std::function<void(int, int, int, GLuint)> onImage;

    void shutdown() {
        audioStop();
        if (ses) xrDestroySession(ses);
        if (inst) xrDestroyInstance(inst);
        inst = XR_NULL_HANDLE; ses = XR_NULL_HANDLE;
        if (dpy != EGL_NO_DISPLAY) { eglMakeCurrent(dpy, EGL_NO_SURFACE, EGL_NO_SURFACE, EGL_NO_CONTEXT); if (ctx) eglDestroyContext(dpy, ctx); if (surf) eglDestroySurface(dpy, surf); eglTerminate(dpy); }
    }
};

static bool loadSettings(const std::string& path, Settings& s) {
    std::ifstream f(path, std::ios::binary);
    Settings t;
    if (!f.read((char*)&t, sizeof t) || t.version != Settings::VERSION) return false;
    auto in = [](int v, int n) { return v >= 0 && v < n; };
    if (!in(t.scene, SC_COUNT) || !in(t.outside, SC_COUNT) || !in(t.season, 4) || !in(t.volume, 11) || !in(t.brightness, 11)) return false;
    for (int i = 0; i < SC_COUNT; i++) if (!in(t.time[i], 5) || !in(t.weather[i], 6) || !in(t.event[i], 10)) return false;
    s = t;
    return true;
}
static void saveSettings(const std::string& path, const Settings& s) {
    std::string tmp = path + ".tmp";
    { std::ofstream f(tmp, std::ios::binary); f.write((const char*)&s, sizeof s); if (!f) return; }
    rename(tmp.c_str(), path.c_str());
}
static int clockMinutes() { time_t t = ::time(nullptr); tm l; localtime_r(&t, &l); return l.tm_hour * 60 + l.tm_min; }

#ifdef __ANDROID__
void android_main(android_app* app) {
    gApp = app;
    JNIEnv* env = nullptr;
    app->activity->vm->AttachCurrentThread(&env, nullptr);
    std::string cfg = std::string(app->activity->internalDataPath) + "/settings.bin";
    {
        World w;
        w.localMinutes = clockMinutes;
        bool known = loadSettings(cfg, w.set), loaded = false;
        w.onSave = [&] { saveSettings(cfg, w.set); };
        Xr xr;
        bool good = xr.init(w);
        if (!good) LOGE("start-up failed");
        while (!app->destroyRequested) {
            int ev;
            android_poll_source* src = nullptr;
            while (ALooper_pollOnce(xr.running || !good ? 0 : 50, nullptr, &ev, (void**)&src) >= 0) { if (src) src->process(app, src); if (app->destroyRequested) break; }
            if (!good) { ANativeActivity_finish(app->activity); usleep(50000); continue; }
            xr.events();
            if (xr.quit) { ANativeActivity_finish(app->activity); xr.quit = false; good = false; continue; }
            if (!xr.running) continue;
            if (!loaded && !w.loadStep()) { loaded = true; if (!known) w.openMenu(true); }
            xr.frame(w, loaded);
        }
        if (known || loaded) saveSettings(cfg, w.set);
        xr.shutdown();
    }
    app->activity->vm->DetachCurrentThread();
    _exit(0);   // start clean next time: globals and driver state do not survive a relaunch in the same process
}
#else
// usage: xrtest ASSET_DIR OUT_PREFIX FRAMES [scene]
int main(int argc, char** argv) {
    gAssetDir = argv[1];
    World w;
    w.localMinutes = clockMinutes;
    if (argc > 4) w.set.scene = atoi(argv[4]);
    Xr xr;
    if (!xr.init(w)) return 1;
    int left = atoi(argv[3]);
    bool loaded = false;
    xr.onImage = [&](int eye, int rw, int rh, GLuint tex) {
        if (left != 1) return;
        GLuint f;
        glGenFramebuffers(1, &f);
        for (int l = 0; l < 2; l++) {
            if (xr.fbo.size() != xr.img.size() && l != eye) continue;
            glBindFramebuffer(GL_FRAMEBUFFER, f);
            glFramebufferTextureLayer(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, tex, 0, l);
            std::vector<uint8_t> px(rw * rh * 4);
            glReadPixels(0, 0, rw, rh, GL_RGBA, GL_UNSIGNED_BYTE, px.data());
            std::ofstream o(std::string(argv[2]) + (l ? "R.ppm" : "L.ppm"), std::ios::binary);
            o << "P6 " << rw << " " << rh << " 255\n";
            for (int y = rh - 1; y >= 0; y--) for (int x = 0; x < rw; x++) o.write((char*)&px[(y * rw + x) * 4], 3);
        }
        LOGI("image eye %d gl=0x%x", eye, glGetError());
    };
    while (left > 0 && !xr.quit) {
        xr.events();
        if (!xr.running) continue;
        if (!loaded && !w.loadStep()) { loaded = true; w.openMenu(true); }
        xr.frame(w, loaded);
        if (loaded) left--;
    }
    xr.shutdown();
    LOGI("done");
}
#endif
