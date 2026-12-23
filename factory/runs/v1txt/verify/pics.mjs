import { iconSvg } from '/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-v1txt/web/js/icons.js';
import { paint, S } from '/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-v1txt/web/js/textures.js';
import fs from 'node:fs';
let h = '<body style="margin:0;background:#15181a;color:#ccc;font:12px sans-serif">';
for (const bg of ['#15181a','#e8e4da']) { h += '<div style="background:'+bg+';padding:8px">';
 for (const s of [220,64,32,24,16]) h += '<span style="display:inline-block;width:'+s+'px;height:'+s+'px;margin:6px">'+iconSvg('cocoon').replace('<svg','<svg style="width:100%;height:100%"')+'</span>';
 for (const n of ['frame','loom','maw','organ']) h += '<span style="display:inline-block;width:64px;height:64px;margin:6px">'+(iconSvg(n)||'').replace('<svg','<svg style="width:100%;height:100%"')+'</span>';
 h += '</div>'; }
const T = ['cocoon','frame','loom','maw'].flatMap((k)=>['hdev_top:'+k,'hdev_side:'+k]).map((n)=>[n,Array.from(paint(n).d)]);
h += '<div id=t></div><script>for (const [n,d] of '+JSON.stringify(T)+'){const c=document.createElement("canvas");c.width=c.height='+S+';c.getContext("2d").putImageData(new ImageData(new Uint8ClampedArray(d),'+S+','+S+'),0,0);c.style="width:180px;image-rendering:pixelated;margin:6px";c.title=n;t.append(c)}</script>';
fs.writeFileSync('/tmp/claude-0/s/700943689241/scratchpad/factory/runs/v1txt/verify/p.html', h);
import { createRequire } from 'node:module';
const { chromium } = createRequire('/home/user/sentient_npc_worldsim_xxx_medacurt/.claude/worktrees/v-v1txt/')('playwright');
const b = await chromium.launch(); const p = await b.newPage({viewport:{width:900,height:1000}});
await p.goto('file:///tmp/claude-0/s/700943689241/scratchpad/factory/runs/v1txt/verify/p.html'); await p.screenshot({path:'/tmp/claude-0/s/700943689241/scratchpad/factory/runs/v1txt/verify/final.png'}); await b.close();
