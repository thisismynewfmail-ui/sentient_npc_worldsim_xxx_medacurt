import os,sys
sys.path[:0]=[os.getcwd(),os.path.join(os.getcwd(),"tests")]
import re
src=open("tests/test_hollow_creative.py").read()
src=src.replace('                check(got is not None, "%s: a device of the hive whose panel offers a sabotage" % mode)',
'''                if got is None:
                    print("DBG used", used, [(d_["id"], d_["kind"], [bool(o) for o in d_.get("occ") or ()], bool(d_.get("stand")), d_.get("broken")) for d_ in H.devices.devices_of(hive) if any(d_.get("occ") or ())])
                check(got is not None, "%s: a device of the hive whose panel offers a sabotage" % mode)''')
src=src.replace("__file__", repr(os.path.abspath("tests/test_hollow_creative.py")))
exec(compile(src,"creative_dbg","exec"))
