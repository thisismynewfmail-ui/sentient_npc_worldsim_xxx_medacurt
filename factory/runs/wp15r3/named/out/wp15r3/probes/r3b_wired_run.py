"""Runs r3b_wired.py so that spawned workers import nothing of it."""
if __name__ == "__main__":
    exec(compile(open("/tmp/claude-0/s/700943689241/scratchpad/factory/out/wp15r3/probes/r3b_wired.py").read(), "r3b_wired.py", "exec"), globals())
