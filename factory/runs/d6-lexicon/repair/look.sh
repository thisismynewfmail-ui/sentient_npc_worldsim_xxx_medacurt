# look.sh N : run.py fails, fit, pose, sketch -> x.png
W=/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/fp-d6-lexicon; R=/tmp/claude-0/s/700943689241/scratchpad/factory/runs/d6-lexicon
cd $R/../devkit/demo/look; export PYTHONDONTWRITEBYTECODE=1
K="$W/web/js/hollow/kind_lexicon.js $W/web/js/hollow/pose_lexicon.js --repo $W"
python3 -B ../client/run.py --kind lexicon --tree $W | grep -a "FAIL\|near:\|far:\|static" | cut -c1-330
bash $R/fit.sh | grep -a "FAIL\|deeper\|cm at\|soles\|hand" | head -20
python3 -B check_pose.py $W/web/js/hollow/pose_lexicon.js --repo $W --name lexicon --hx '{"ear":[0,1]}' 2>&1 | grep -a "FAIL\|miss\|off by" | head
python3 -B sketch.py $K --out $R/repair/$1.png --size 960x720 $2 $3 | grep -a "pixels"
python3 -c "
from PIL import Image
im=Image.open('$R/repair/$1.png');w,h=960,720
o=Image.new('RGB',(w*2,h*2))
for k,(c,r) in enumerate([(0,0),(0,1),(1,1),(2,2)]): o.paste(im.crop((c*w,r*h,c*w+w,r*h+h)),((k%2)*w,(k//2)*h))
o.save('$R/repair/x.png')"
