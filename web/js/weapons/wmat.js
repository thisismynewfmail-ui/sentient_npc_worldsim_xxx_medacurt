// A weapon out in the world - in someone's hands, on their hip or across their back, lying on the ground - is lit as people are
// (person.js shadedMaterial: the sky, the sun wrapping round it, lamps and fires, all by the light where it is), so that a gun is
// never darker than the fist that holds it.  Two things of its own: black iron does not take the soft rim of light that skin and
// cloth have (on it that reads as dust), and it is lifted a little, nearer to its paint; and what shines on it - cells, crystals,
// slag, screens - is added after the light, so that night does not dim it.
// (In your own hands it is drawn in the viewmodel's scene, with the material wmodel.js gives it.)
import { shadedMaterial } from '../person.js';

export const WEAPON_LIFT = 1.32;

// asset (wmodel.js) -> its material; light it with lightWeapon
export function weaponMaterial(A) {
  const m = shadedMaterial({ map: A.tex, alphaTest: 0 }), glow = !!A.gtex;
  const base = m.onBeforeCompile, u = { uLift: { value: WEAPON_LIFT } };
  if (glow) u.uGlowMap = { value: A.gtex };
  m.onBeforeCompile = (sh) => {
    base(sh);
    Object.assign(sh.uniforms, u);
    sh.fragmentShader = sh.fragmentShader
      .replace('uniform float uRot;', 'uniform float uRot;\nuniform float uLift;' + (glow ? '\nuniform sampler2D uGlowMap;' : ''))
      .replace('#include <alphatest_fragment>', `{
        float rim0 = pow( 1.0 - max( dot( normalize( vWN ), normalize( cameraPosition - vWP ) ), 0.0 ), 3.0 ) * 0.22 * ( 0.4 + 0.6 * uDirect );
        diffuseColor.rgb = max( diffuseColor.rgb - rim0 * uSunColor * uLight * 0.52, 0.0 ) * uLift;
        ${glow ? 'diffuseColor.rgb += texture2D( uGlowMap, vMapUv ).rgb;' : ''}
      }`);
  };
  m.customProgramCacheKey = () => 'person-shaded-v3-weapon' + (glow ? '-lit' : '');
  return m;
}

// the light where it is: f 0.06 pitch dark .. 1.15 noon, torch: how much of it is lamps and fires (person.js setLight, entities.js)
export function lightWeapon(w, f, torch = 0) {
  const m = w && w.material, u = m && m.userData;
  if (!m) return;
  if (u.uLight) { u.uLight.value = f; u.uTorch.value = torch; } else m.color.setScalar(f);
}
