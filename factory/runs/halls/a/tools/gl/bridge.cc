// A generic bridge to the system's OpenGL ES 3 (Mesa llvmpipe through GLX) for Node: one call() for every function.
// Integer/pointer arguments and floats travel in separate register classes (System V x86-64), so two call shapes cover GLES.
#include <node_api.h>
#include <X11/Xlib.h>
#include <dlfcn.h>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>
typedef void* (*GetProc)(const char*);
static GetProc getProc = nullptr;
static Display* dpy = nullptr;
static std::vector<void*> procs;
#define ERR(m) do { napi_throw_error(env, nullptr, m); return nullptr; } while (0)

static napi_value Init(napi_env env, napi_callback_info info) {
  size_t argc = 1; napi_value a[1]; napi_get_cb_info(env, info, &argc, a, nullptr, nullptr);
  char disp[64]; size_t n; napi_get_value_string_utf8(env, a[0], disp, 64, &n);
  void* G = dlopen("libGL.so.1", RTLD_NOW | RTLD_GLOBAL);
  void* X = dlopen("libX11.so.6", RTLD_NOW | RTLD_GLOBAL);
  if (!G || !X) ERR("no libGL or libX11");
  auto open = (Display* (*)(const char*))dlsym(X, "XOpenDisplay");
  dpy = open(disp); if (!dpy) ERR("cannot open the display");
  getProc = (GetProc)dlsym(G, "glXGetProcAddressARB");
  auto choose = (void** (*)(Display*, int, const int*, int*))dlsym(G, "glXChooseFBConfig");
  auto mkpb = (unsigned long (*)(Display*, void*, const int*))dlsym(G, "glXCreatePbuffer");
  auto cur = (int (*)(Display*, unsigned long, unsigned long, void*))dlsym(G, "glXMakeContextCurrent");
  auto mkctx = (void* (*)(Display*, void*, void*, int, const int*))getProc("glXCreateContextAttribsARB");
  const int at[] = {0x8010, 0x0004, 0x8011, 1, 8, 8, 9, 8, 10, 8, 11, 8, 12, 24, 0};
  int nf = 0; void** fb = choose(dpy, 0, at, &nf); if (!nf) ERR("no framebuffer config");
  const int ca[] = {0x2091, 3, 0x2092, 0, 0x9126, 4, 0};
  void* ctx = mkctx(dpy, fb[0], nullptr, 1, ca); if (!ctx) ERR("no ES 3 context");
  const int pa[] = {0x8041, 16, 0x8040, 16, 0};
  unsigned long pb = mkpb(dpy, fb[0], pa);
  if (!cur(dpy, pb, pb, ctx)) ERR("make current failed");
  return nullptr;
}
static napi_value Proc(napi_env env, napi_callback_info info) {
  size_t argc = 1; napi_value a[1]; napi_get_cb_info(env, info, &argc, a, nullptr, nullptr);
  char nm[128]; size_t n; napi_get_value_string_utf8(env, a[0], nm, 128, &n);
  void* p = getProc(nm); napi_value r;
  if (!p) { napi_create_int32(env, -1, &r); return r; }
  procs.push_back(p); napi_create_int32(env, (int)procs.size() - 1, &r); return r;
}
static bool ptrOf(napi_env env, napi_value v, uint64_t* out) {
  bool is; void* d; size_t len, off; napi_value ab; napi_typedarray_type t;
  if (napi_is_typedarray(env, v, &is) == napi_ok && is) { napi_get_typedarray_info(env, v, &t, &len, &d, &ab, &off); *out = (uint64_t)d; return true; }
  if (napi_is_arraybuffer(env, v, &is) == napi_ok && is) { napi_get_arraybuffer_info(env, v, &d, &len); *out = (uint64_t)d; return true; }
  if (napi_is_dataview(env, v, &is) == napi_ok && is) { napi_get_dataview_info(env, v, &len, &d, &ab, &off); *out = (uint64_t)d; return true; }
  return false;
}
// call(proc, floats, a0, a1, ...): floats = a bit mask of the arguments that are floats; returns the integer result
static napi_value Call(napi_env env, napi_callback_info info) {
  size_t argc = 16; napi_value a[16]; napi_get_cb_info(env, info, &argc, a, nullptr, nullptr);
  int32_t pi; uint32_t mask; napi_get_value_int32(env, a[0], &pi); napi_get_value_uint32(env, a[1], &mask);
  uint64_t I[13] = {0}; float F[8] = {0}; int ni = 0, nf = 0;
  for (size_t k = 2; k < argc; k++) {
    napi_valuetype t; napi_typeof(env, a[k], &t); double d = 0;
    if (t == napi_number) napi_get_value_double(env, a[k], &d);
    else if (t == napi_boolean) { bool b; napi_get_value_bool(env, a[k], &b); d = b; }
    if (mask & (1u << (k - 2))) { F[nf++] = (float)d; continue; }
    uint64_t v = 0;
    if (t == napi_object) { if (!ptrOf(env, a[k], &v)) v = 0; } else v = (uint64_t)(int64_t)d;
    I[ni++] = v;
  }
  uint64_t r;
  if (nf) r = ((uint64_t (*)(uint64_t, uint64_t, uint64_t, uint64_t, uint64_t, uint64_t, float, float, float, float, float, float, float, float))procs[pi])(I[0], I[1], I[2], I[3], I[4], I[5], F[0], F[1], F[2], F[3], F[4], F[5], F[6], F[7]);
  else r = ((uint64_t (*)(uint64_t, uint64_t, uint64_t, uint64_t, uint64_t, uint64_t, uint64_t, uint64_t, uint64_t, uint64_t, uint64_t, uint64_t))procs[pi])(I[0], I[1], I[2], I[3], I[4], I[5], I[6], I[7], I[8], I[9], I[10], I[11]);
  napi_value out; napi_create_int64(env, (int64_t)(int32_t)(uint32_t)r, &out); return out;
}
// source(proc of glShaderSource, shader, text)
static napi_value Source(napi_env env, napi_callback_info info) {
  size_t argc = 3; napi_value a[3]; napi_get_cb_info(env, info, &argc, a, nullptr, nullptr);
  int32_t pi, sh; napi_get_value_int32(env, a[0], &pi); napi_get_value_int32(env, a[1], &sh);
  size_t n; napi_get_value_string_utf8(env, a[2], nullptr, 0, &n); std::string s(n + 1, 0); napi_get_value_string_utf8(env, a[2], &s[0], n + 1, &n);
  const char* p = s.c_str(); ((void (*)(unsigned, int, const char**, const int*))procs[pi])(sh, 1, &p, nullptr); return nullptr;
}
static napi_value Mod(napi_env env, napi_value ex) {
  napi_property_descriptor d[] = {{"init", 0, Init, 0, 0, 0, napi_default, 0}, {"proc", 0, Proc, 0, 0, 0, napi_default, 0},
    {"call", 0, Call, 0, 0, 0, napi_default, 0}, {"source", 0, Source, 0, 0, 0, napi_default, 0}};
  napi_define_properties(env, ex, 4, d); return ex;
}
NAPI_MODULE(glbridge, Mod)
