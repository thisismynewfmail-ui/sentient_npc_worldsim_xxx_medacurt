"""The language model's settings as the endpoint receives them (sentient/ai/llm.py, Settings > AI / LLM).

    python tests/test_llm_settings.py            (a few seconds)

  * Max thinking tokens (llm.max_thinking_tokens): off by default (blank: the endpoint's own budget); while Thinking is
    on it is sent as reasoning_budget_tokens and thinking_budget_tokens, and a reply's max_tokens grows by it (the server
    counts the thinking against max_tokens); 0 ends the thinking at once and adds nothing; a negative number is the
    endpoint's own budget, as blank (llama-server reads -1 so) and sends nothing; a huge one is held to 2**31 - 1; with
    Thinking off nothing of it is sent; junk (text, NaN, true) sends nothing;
  * a blank Max reply tokens falls back to 320 instead of breaking every request;
  * the request really reaches an OpenAI-compatible server (a fake one on 127.0.0.1) with those fields, and the reply's
    <think> block is stripped;
  * the Settings tab has the row, under Max reply tokens, and the probe reports the setting.
"""
import json
import os
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from sentient.ai.llm import LLMClient, thinking_budget  # noqa: E402
from sentient.app import DEFAULT_SETTINGS  # noqa: E402

FAILS = []


def check(cond, msg):
    print(("ok   " if cond else "FAIL ") + msg)
    if not cond:
        FAILS.append(msg)


class FakeApp:
    def __init__(self, **llm):
        self.settings = {"llm": dict(DEFAULT_SETTINGS["llm"], **llm)}


def payload(**llm):
    c = LLMClient(FakeApp(**llm))
    return c._payload([{"role": "user", "content": "hi"}], None)


def main():
    # -- the default: nothing is sent, the endpoint decides
    check("max_thinking_tokens" in DEFAULT_SETTINGS["llm"] and DEFAULT_SETTINGS["llm"]["max_thinking_tokens"] is None,
          "the default settings have max_thinking_tokens, blank")
    b = payload(think="low")
    check("reasoning_budget_tokens" not in b and "thinking_budget_tokens" not in b and b["max_tokens"] == 320,
          "blank: no budget is sent and max_tokens is the reply's (%s)" % b["max_tokens"])
    # -- a budget while thinking
    b = payload(think="medium", max_tokens=400, max_thinking_tokens=1500)
    check(b.get("reasoning_budget_tokens") == 1500 and b.get("thinking_budget_tokens") == 1500,
          "a budget is sent as reasoning_budget_tokens and thinking_budget_tokens")
    check(b["max_tokens"] == 1900, "max_tokens makes room for the thinking and the reply (%s)" % b["max_tokens"])
    check(b["chat_template_kwargs"] == {"enable_thinking": True} and b["reasoning_effort"] == "medium",
          "the think level is still sent with it")
    c = LLMClient(FakeApp(think="high", max_thinking_tokens=800))
    b = c._payload([{"role": "user", "content": "hi"}], 120)
    check(b["max_tokens"] == 920 and b["reasoning_budget_tokens"] == 800, "a caller's own max_tokens grows by the budget too (%s)" % b["max_tokens"])
    for neg in (-1, -50):
        b = payload(think="low", max_thinking_tokens=neg)
        check("reasoning_budget_tokens" not in b and "thinking_budget_tokens" not in b and b["max_tokens"] == 320,
              "%d: the endpoint's own budget, as blank - nothing sent, max_tokens unchanged" % neg)
    check(thinking_budget({"max_thinking_tokens": 1e10}) == 2 ** 31 - 1, "a huge budget is held to llama-server's limit")
    b = payload(think="low", max_thinking_tokens=0)
    check(b.get("reasoning_budget_tokens") == 0 and b["max_tokens"] == 320, "0: the thinking ends at once")
    b = payload(think="low", max_thinking_tokens=256.7)
    check(b.get("reasoning_budget_tokens") == 256, "a fraction is cut to whole tokens")
    # -- thinking off: nothing of the budget
    b = payload(think="off", max_thinking_tokens=2000)
    check("reasoning_budget_tokens" not in b and b["max_tokens"] == 320 and b["chat_template_kwargs"] == {"enable_thinking": False},
          "Thinking off: no budget is sent")
    # -- junk
    for junk in ("lots", float("nan"), True, "", [], {}):
        check(thinking_budget({"max_thinking_tokens": junk}) is None, "junk %r sends nothing" % (junk,))
    check(thinking_budget({"max_thinking_tokens": "2048"}) == 2048, "a number written as text is taken")
    # -- a blank Max reply tokens
    b = payload(max_tokens=None)
    check(b["max_tokens"] == 320, "a blank Max reply tokens falls back to 320")

    # -- the request at a real (fake) server
    seen = []

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _send(self, obj):
            raw = json.dumps(obj).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def do_GET(self):
            self._send({"data": [{"id": "fake-model"}]})

        def do_POST(self):
            n = int(self.headers.get("Content-Length") or 0)
            seen.append(json.loads(self.rfile.read(n) or b"{}"))
            self._send({"choices": [{"message": {"content": "<think>hmm, bread</think>Fresh rye, still warm."}}],
                        "usage": {"total_tokens": 9}})

    srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        app = FakeApp(endpoint="http://127.0.0.1:%d/v1" % srv.server_address[1], think="low", max_tokens=300,
                      max_thinking_tokens=700)
        r = LLMClient(app).chat_sync([{"role": "user", "content": "What's fresh?"}])
        check(bool(r) and r["text"] == "Fresh rye, still warm.", "the reply comes back without its <think> block (%r)" % (r and r["text"]))
        body = seen[-1] if seen else {}
        check(body.get("reasoning_budget_tokens") == 700 and body.get("thinking_budget_tokens") == 700 and body.get("max_tokens") == 1000,
              "the server receives the budget and the widened max_tokens (%s)" % {k: body.get(k) for k in ("reasoning_budget_tokens", "thinking_budget_tokens", "max_tokens")})
        p = LLMClient(app).probe(force=True)
        check(p.get("settings", {}).get("max_thinking_tokens") == 700, "the probe reports the setting")
    finally:
        srv.shutdown()

    # -- the Settings tab
    js = open(os.path.join(ROOT, "web", "js", "settings.js"), encoding="utf-8").read()
    i_reply, i_think = js.find("'Max reply tokens'"), js.find("'Max thinking tokens'")
    check(i_reply > 0 and i_think > i_reply and "llm.max_thinking_tokens" in js and js.find("'Thinking'", i_reply) > i_think,
          "Settings > AI / LLM has Max thinking tokens right under Max reply tokens")

    print("%d failure(s)" % len(FAILS))
    if FAILS:
        sys.exit(1)
    print("ALL OK")


if __name__ == "__main__":
    main()
