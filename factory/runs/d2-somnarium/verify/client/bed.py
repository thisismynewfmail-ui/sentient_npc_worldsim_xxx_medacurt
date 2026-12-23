# how low the sleeper's hide and head go; also: how long after `cutclock` does the hand change?
import re,sys
s=open(sys.argv[1]+"/web/js/hollow/kind_somnarium.js").read()
print(re.findall(r"v\.last\[1\] > \d+",s))
