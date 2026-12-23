import { D, dev, out } from './_device.mjs';
const col=()=>'#'+dev.u.uGlowC.getHexString(), o={};
const st=(n)=>{for(let i=0;i<n;i++) (D.update.length?D.update(1/20,CAM):D.update(1/20));};
const base=Object.assign({},dev.cfg);
o.none=col();
for (const [k,c] of Object.entries({hive_preset:{hue:'#ffb36b'},embers_preset:{hue:'#ff7a3a'},pale_preset:{hue:'#e8e0c8'},own_red:{hue:'#ff0000'},framework_lk_hue:{lk_hue:'#ff0000'}})) { D.preview([dev.x??8,dev.y??40,dev.z??8],c); dev.cfg=Object.assign({},base,c); D._looks(dev); o[k]=col(); dev.cfg=base; D._looks(dev); }
console.log(JSON.stringify(o));
