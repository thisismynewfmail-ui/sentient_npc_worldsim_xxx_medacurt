"""A small GLES3-capable context without a browser: Xvfb + GLX (Mesa llvmpipe) through ctypes."""
import ctypes as C, os, subprocess, tempfile, atexit, time

class Ctx: pass

def make(display=None):
    env = os.environ
    env.setdefault("LIBGL_ALWAYS_SOFTWARE", "1")
    env.setdefault("GALLIUM_DRIVER", "llvmpipe")
    env.setdefault("LP_NUM_THREADS", "2")
    env.pop("LD_LIBRARY_PATH", None)
    r, w = os.pipe()
    p = subprocess.Popen(["Xvfb", "-displayfd", str(w), "-screen", "0", "64x64x24", "-nolisten", "tcp", "+extension", "GLX"], pass_fds=(w,),
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    atexit.register(lambda: (p.terminate(), p.wait(5)))
    os.close(w)
    num = b""
    while not num.endswith(b"\n"):
        ch = os.read(r, 16)
        if not ch: raise RuntimeError("Xvfb did not start")
        num += ch
    dpy = (":%s" % num.decode().strip()).encode()
    X = C.CDLL("libX11.so.6"); G = C.CDLL("libGL.so.1")
    X.XOpenDisplay.restype = C.c_void_p; X.XOpenDisplay.argtypes = [C.c_char_p]
    X.XDefaultRootWindow.restype = C.c_ulong; X.XDefaultRootWindow.argtypes = [C.c_void_p]
    d = X.XOpenDisplay(dpy)
    if not d: raise RuntimeError("no display")
    G.glXChooseFBConfig.restype = C.POINTER(C.c_void_p); G.glXChooseFBConfig.argtypes = [C.c_void_p, C.c_int, C.POINTER(C.c_int), C.POINTER(C.c_int)]
    at = (C.c_int * 13)(0x8010, 0x0004, 0x8011, 1, 8, 8, 9, 8, 10, 8, 12, 24, 0)     # PBUFFER, RGBA, r g b 8, depth 24
    n = C.c_int()
    fb = G.glXChooseFBConfig(d, 0, at, C.byref(n))
    if not n.value: raise RuntimeError("no fbconfig")
    G.glXGetProcAddressARB.restype = C.c_void_p; G.glXGetProcAddressARB.argtypes = [C.c_char_p]
    cca = C.CFUNCTYPE(C.c_void_p, C.c_void_p, C.c_void_p, C.c_void_p, C.c_int, C.POINTER(C.c_int))(G.glXGetProcAddressARB(b"glXCreateContextAttribsARB"))
    ca = (C.c_int * 7)(0x2091, 3, 0x2092, 0, 0x9126, 4, 0)          # major 3, minor 0, PROFILE_MASK = ES2 (es3)
    ctx = cca(d, fb[0], None, 1, ca)
    if not ctx: raise RuntimeError("no ES3 context")
    G.glXCreatePbuffer.restype = C.c_ulong; G.glXCreatePbuffer.argtypes = [C.c_void_p, C.c_void_p, C.POINTER(C.c_int)]
    pb = G.glXCreatePbuffer(d, fb[0], (C.c_int * 5)(0x8041, 16, 0x8040, 16, 0))
    G.glXMakeContextCurrent.argtypes = [C.c_void_p, C.c_ulong, C.c_ulong, C.c_void_p]
    if not G.glXMakeContextCurrent(d, pb, pb, ctx): raise RuntimeError("make current failed")
    c = Ctx(); c.G = G; c.X = X; c.d = d; c.ctx = ctx; c.proc = p
    return c

class GL:
    """gl functions by name, resolved on first use; argument types are left to the call (ints, floats, pointers)."""
    def __init__(self, ctx):
        self._g = ctx.G; self._c = {}
    def __getattr__(self, name):
        if name.startswith("_"): raise AttributeError(name)
        return self.fn(name)
    def fn(self, name, res=None, *args):
        k = (name, res, args)
        f = self._c.get(k)
        if f is None:
            p = self._g.glXGetProcAddressARB(name.encode())
            if not p: raise AttributeError(name)
            f = C.CFUNCTYPE(res, *args)(p)
            self._c[k] = f
        return f

if __name__ == "__main__":
    c = make()
    g = GL(c)
    gs = g.fn("glGetString", C.c_char_p, C.c_uint)
    for e in (0x1F00, 0x1F01, 0x1F02, 0x8B8C): print(gs(e))
    gi = g.fn("glGetIntegerv", None, C.c_uint, C.POINTER(C.c_int))
    v = C.c_int(); gi(0x88FF, C.byref(v)); print("array layers", v.value)
    f = C.c_float(); g.fn("glGetFloatv", None, C.c_uint, C.POINTER(C.c_float))(0x84FF, C.byref(f)); print("aniso", f.value)
