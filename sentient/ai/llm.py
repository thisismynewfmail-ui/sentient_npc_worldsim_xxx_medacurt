"""LLM 'brain' client for an OpenAI-compatible endpoint (llama.cpp server, vLLM, text-generation-webui, LM Studio...).

* probe(): lists models, reads the server's own sampling defaults and context size (llama.cpp /props),
  and previews the chat template (llama.cpp /apply-template, falling back to the raw Jinja template)
* sampling: either the endpoint's defaults ("use_endpoint_sampling") or the values from Settings
* think level: off / low / medium / high (reasoning_effort + chat_template_kwargs.enable_thinking, and
  <think> blocks are stripped from replies)
* thinking budget ("max_thinking_tokens", Settings > AI / LLM > Max thinking tokens): while thinking is on, how many
  tokens the model may reason for, sent as reasoning_budget_tokens (llama.cpp server b9982 and later) and
  thinking_budget_tokens (older llama.cpp builds); blank sends nothing - the endpoint's own budget (llama-server
  --reasoning-budget, unlimited unless set there; a negative number means the same, as it does to llama-server) -
  and 0 ends the thinking at once. A reply's max_tokens is raised by the budget, so the thinking never eats the reply
  (the server counts both against max_tokens)
* tool calling: OpenAI 'tools'; replies with tool_calls are parsed, otherwise JSON is extracted from text
* requests run on a small worker pool so the simulation never blocks; when the endpoint is unreachable
  callers receive None and use the built-in generators (the game always works offline)
"""
import itertools
import json
import queue
import re
import threading
import time
import urllib.error
import urllib.request

_THINK = re.compile(r"<think>.*?</think>", re.S | re.I)


def thinking_budget(cfg):
    """The thinking budget of the settings (llm.max_thinking_tokens) as the endpoint takes it: None (not sent - blank, a
    negative number, which llama-server reads as "its own budget" anyway, or anything that is not a number: the
    endpoint's own budget), or the tokens (0 = no thinking; at most 2**31 - 1, llama-server's limit)."""
    v = (cfg or {}).get("max_thinking_tokens")
    if v is None or isinstance(v, bool) or v == "":
        return None
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    if f != f or f in (float("inf"), float("-inf")):
        return None
    if f < 0:
        return None
    return min(int(f), 2 ** 31 - 1)


class LLMClient:
    def __init__(self, app):
        self.app = app
        self.q = queue.PriorityQueue()       # (the lowest number first; those alike in the order they came)
        self.seq = itertools.count()
        self.workers = []
        self.available = None
        self.last_probe = 0.0
        self.probe_cache = None
        self.stats = {"requests": 0, "ok": 0, "fail": 0, "tokens": 0, "avg_ms": 0.0, "queued": 0, "last_error": None}
        self.lock = threading.Lock()
        self.configure()

    # ------------------------------------------------------------------
    @property
    def cfg(self):
        return self.app.settings.get("llm", {})

    def configure(self):
        n = max(1, int(self.cfg.get("concurrency", 2)))
        while len(self.workers) < n:
            t = threading.Thread(target=self._worker, name="llm-%d" % len(self.workers), daemon=True)
            t.start()
            self.workers.append(t)
        self.available = None
        self.probe_cache = None

    def base(self):
        ep = (self.cfg.get("endpoint") or "").rstrip("/")
        return ep

    def root(self):
        ep = self.base()
        return ep[:-3] if ep.endswith("/v1") else ep

    def _http(self, method, url, body=None, timeout=None):
        data = json.dumps(body).encode("utf-8") if body is not None else None
        req = urllib.request.Request(url, data=data, method=method)
        req.add_header("Content-Type", "application/json")
        key = self.cfg.get("api_key")
        if key:
            req.add_header("Authorization", "Bearer " + key)
        with urllib.request.urlopen(req, timeout=timeout or float(self.cfg.get("timeout", 25))) as r:
            raw = r.read()
        return json.loads(raw.decode("utf-8")) if raw else {}

    # ------------------------------------------------------------------ probe
    def probe(self, force=False):
        """Ask the endpoint what it is: models, context, sampling defaults, chat template preview."""
        if not self.cfg.get("enabled", True):
            return {"ok": False, "error": "LLM disabled in settings", "endpoint": self.base()}
        if self.probe_cache and not force and time.time() - self.last_probe < 30:
            return self.probe_cache
        out = {"ok": False, "endpoint": self.base(), "models": [], "sampling": {}, "n_ctx": None, "template": None,
               "template_preview": None, "server": None}
        try:
            m = self._http("GET", self.base() + "/models", timeout=4)
            out["models"] = [x.get("id") for x in m.get("data", []) if isinstance(x, dict)]
            out["ok"] = True
        except Exception as e:
            out["error"] = "models: %s" % e
        # llama.cpp style props
        for url in (self.root() + "/props", self.base() + "/props"):
            try:
                p = self._http("GET", url, timeout=4)
                gs = p.get("default_generation_settings") or {}
                params = gs.get("params") or gs
                keys = ("temperature", "top_k", "top_p", "min_p", "typical_p", "repeat_penalty", "repeat_last_n",
                        "presence_penalty", "frequency_penalty", "mirostat", "mirostat_tau", "mirostat_eta", "dry_multiplier",
                        "xtc_probability", "n_predict", "seed")
                out["sampling"] = {k: params.get(k) for k in keys if k in params}
                out["n_ctx"] = gs.get("n_ctx") or p.get("n_ctx")
                out["template"] = p.get("chat_template")
                out["server"] = "llama.cpp"
                out["ok"] = True
                break
            except Exception:
                continue
        if out["server"] is None:
            try:
                info = self._http("GET", self.base() + "/internal/model/info", timeout=4)
                out["server"] = "text-generation-webui"
                out["models"] = out["models"] or [info.get("model_name")]
            except Exception:
                pass
        # template preview from the server itself
        sample = [{"role": "system", "content": "You are Mira, a baker in Oakhollow."},
                  {"role": "user", "content": "Good morning! What's fresh today?"}]
        for url in (self.root() + "/apply-template", self.base() + "/apply-template"):
            try:
                r = self._http("POST", url, {"messages": sample}, timeout=4)
                if r.get("prompt"):
                    out["template_preview"] = r["prompt"]
                    break
            except Exception:
                continue
        if not out["template_preview"] and out.get("template"):
            out["template_preview"] = out["template"][:4000]
        self.available = out["ok"]
        self.last_probe = time.time()
        self.probe_cache = out
        out["stats"] = dict(self.stats)
        out["settings"] = {k: self.cfg.get(k) for k in ("temperature", "top_p", "top_k", "min_p", "repeat_penalty",
                                                         "use_endpoint_sampling", "think", "context", "max_tokens",
                                                         "max_thinking_tokens", "model")}
        return out

    # ------------------------------------------------------------------ requests
    def _payload(self, messages, max_tokens=None, tools=None, json_mode=False, temperature=None):
        c = self.cfg
        model = c.get("model") or (self.probe_cache or {}).get("models", [None])[0] if self.probe_cache else c.get("model")
        body = {"messages": messages, "max_tokens": int(max_tokens or c.get("max_tokens") or 320), "stream": False}
        if model:
            body["model"] = model
        if not c.get("use_endpoint_sampling", True):
            for k in ("temperature", "top_p", "top_k", "min_p", "repeat_penalty"):
                v = c.get(k)
                if v is not None:
                    body[k] = v
        if temperature is not None:
            body["temperature"] = temperature
        think = c.get("think", "off")
        if think == "off":
            body["chat_template_kwargs"] = {"enable_thinking": False}
            body["reasoning_effort"] = "low"
        else:
            body["chat_template_kwargs"] = {"enable_thinking": True}
            body["reasoning_effort"] = think
            budget = thinking_budget(c)
            if budget is not None:
                body["reasoning_budget_tokens"] = budget
                body["thinking_budget_tokens"] = budget
                if budget > 0:
                    body["max_tokens"] += budget        # (room for the thinking and then the reply itself)
        if tools:
            body["tools"] = tools
            body["tool_choice"] = "auto"
        if json_mode:
            body["response_format"] = {"type": "json_object"}
        return body

    def chat_sync(self, messages, max_tokens=None, tools=None, json_mode=False, temperature=None, timeout=None):
        """Blocking call (worker threads only).  Returns dict(text, tool_calls) or None.  timeout: seconds for this request
        (default: the Settings timeout) - long answers such as the world's lore (world/lore.py) need more."""
        if not self.cfg.get("enabled", True):
            return None
        if self.available is False and time.time() - self.last_probe < 60:
            return None
        if self.available is None or (self.available is False and time.time() - self.last_probe >= 60):
            # find out quickly whether the endpoint is there before committing to a long request
            try:
                self._http("GET", self.base() + "/models", timeout=3)
                self.available = True
            except Exception as e:
                self.available = False
                self.last_probe = time.time()
                with self.lock:
                    self.stats["last_error"] = "unreachable: %s" % str(e)[:160]
                return None
        t0 = time.time()
        with self.lock:
            self.stats["requests"] += 1
        try:
            r = self._http("POST", self.base() + "/chat/completions", self._payload(messages, max_tokens, tools, json_mode, temperature),
                           timeout=timeout)
        except Exception as e:
            with self.lock:
                self.stats["fail"] += 1
                self.stats["last_error"] = str(e)[:200]
            self.available = False
            self.last_probe = time.time()
            return None
        self.available = True
        try:
            ch = r["choices"][0]["message"]
        except (KeyError, IndexError, TypeError):
            return None
        text = ch.get("content") or ""
        text = _THINK.sub("", text).strip()
        calls = []
        for tc in ch.get("tool_calls") or []:
            fn = tc.get("function", {})
            a = fn.get("arguments")
            try:
                args = a if isinstance(a, dict) else json.loads(a or "{}")     # (some servers send the arguments as an object)
            except (ValueError, TypeError):
                args = {}
            calls.append({"name": fn.get("name"), "args": args})
        ms = (time.time() - t0) * 1000
        with self.lock:
            self.stats["ok"] += 1
            self.stats["avg_ms"] = self.stats["avg_ms"] * 0.9 + ms * 0.1 if self.stats["avg_ms"] else ms
            u = r.get("usage") or {}
            self.stats["tokens"] += int(u.get("total_tokens") or 0)
        return {"text": text, "tool_calls": calls}

    def request(self, messages, callback, max_tokens=None, tools=None, json_mode=False, temperature=None, priority=5):
        """Queue an asynchronous request; callback(result_or_None) runs on a worker thread.  priority: 0 for somebody who is
        standing there waiting for the answer, before whatever is being written in the background."""
        self.stats["queued"] = self.q.qsize() + 1
        if self.q.qsize() > 64 and priority > 0:
            callback(None)
            return False
        self.q.put((priority, next(self.seq), time.time(), messages, callback, max_tokens, tools, json_mode, temperature))
        return True

    def _worker(self):
        while True:
            item = self.q.get()
            try:
                _, _, t_in, messages, cb, mt, tools, jm, temp = item
                if time.time() - t_in > 60:
                    cb(None)
                    continue
                res = self.chat_sync(messages, mt, tools, jm, temp)
                cb(res)
            except Exception as e:
                try:
                    item[4](None)
                except Exception:
                    pass
            finally:
                self.stats["queued"] = self.q.qsize()


def extract_json(text):
    """Pull the first JSON object out of a model reply."""
    if not text:
        return None
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return None
    s = m.group(0)
    for end in range(len(s), 1, -1):
        try:
            return json.loads(s[:end])
        except ValueError:
            continue
    return None
