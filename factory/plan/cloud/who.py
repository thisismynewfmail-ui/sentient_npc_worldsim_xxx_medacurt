"""who.py - which packages are this machine's to run, save and push.  A helper machine: its own lists (F/farm_packages.txt, F/farm_extra.txt).  The main machine (it has no such list): every package that no
helper has (machines.json).  `python3 who.py <id>...` prints the ones of these that are ours."""
import json, os, sys
F = os.environ.get("S", "/tmp/claude-0/s/700943689241/scratchpad") + "/factory"
def _words(p):
    try: return open(p).read().split()
    except OSError: return []
HERE = _words(F + "/farm_packages.txt") + _words(F + "/farm_extra.txt")[1:]
try: GIVEN = {i for l in json.load(open(F + "/plan/cloud/machines.json")).values() for i in l}
except (OSError, ValueError): GIVEN = set()
def mine(i):
    base = i[:-3] if i.endswith("-r2") else i
    return (i in HERE or base in HERE or (i not in GIVEN and base not in GIVEN)) if HERE else (i not in GIVEN and base not in GIVEN)
if __name__ == "__main__": print(*[i for i in sys.argv[1:] if mine(i)])
