// the kind's own hatch easing (frame() step 1): 8 s of board (dock 2), then dock 1
let hat=0.999; const dt=1/60;
for (let i=0;i<480;i++) hat+=(1-hat)*(1-Math.exp(-dt*2.2));
console.log('after 8 s of board: drawn open '+hat.toFixed(3));
for (let i=1;i<=180;i++) { hat-=hat*(1-Math.exp(-dt*1.5)); if (i===30||i===60||i===120) console.log('dock 1 + '+i/60+' s: '+hat.toFixed(2)); }
