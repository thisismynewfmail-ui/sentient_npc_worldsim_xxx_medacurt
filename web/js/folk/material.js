// How the people catch the light: the world's (person.js PERSON_LIGHT, set by env.js each frame), as everybody's does, on a
// body that bends - the normals follow the bones - with what is folded, tucked or overhung in shade (aSh, mesh.js) and a
// painter's shadow: the side away from the sun goes cool before it goes dark. Its uniforms are the names person.js and the
// arsenal set on every person's material: uLight, uTorch, uRot.
import * as THREE from 'three';
import { PERSON_LIGHT } from '../person.js';

export function folkMaterial(params) {
  const m = new THREE.MeshBasicMaterial(Object.assign({ alphaTest: 0.5 }, params));
  const u = { uLight: { value: 1 }, uTorch: { value: 0 }, uRot: { value: 0 } };
  Object.assign(m.userData, u);
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, u, PERSON_LIGHT);
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nattribute float aSh;\nvarying vec3 vWN;\nvarying vec3 vWP;\nvarying float vSh;')
      .replace('#include <project_vertex>', `#include <project_vertex>
      {
        vec3 nn = normal;
        #ifdef USE_SKINNING
          nn = ( bindMatrixInverse * ( skinWeight.x * boneMatX + skinWeight.y * boneMatY + skinWeight.z * boneMatZ + skinWeight.w * boneMatW ) * bindMatrix * vec4( normal, 0.0 ) ).xyz;
        #endif
        vWN = normalize( mat3( modelMatrix ) * nn );
        vWP = ( modelMatrix * vec4( transformed, 1.0 ) ).xyz;
        vSh = aSh;
      }`);
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vWN;\nvarying vec3 vWP;\nvarying float vSh;\nuniform float uLight;\nuniform float uTorch;\nuniform float uRot;\nuniform vec3 uSunDir;\nuniform vec3 uSunColor;\nuniform vec3 uAmbColor;\nuniform float uDirect;')
      .replace('#include <map_fragment>', `#include <map_fragment>
      {
        // after death the colour drains out over the days, skin and clothes alike
        float grey = dot( diffuseColor.rgb, vec3( 0.3, 0.55, 0.15 ) );
        diffuseColor.rgb = mix( diffuseColor.rgb, vec3( grey * 0.86, grey * 0.9, grey * 0.84 ) * ( 1.0 - 0.3 * uRot ), clamp( uRot, 0.0, 1.0 ) * 0.92 );
      }
      {
        vec3 n = normalize( vWN ), v = normalize( cameraPosition - vWP );
        float sh = vSh;
        #ifdef DOUBLE_SIDED
          if ( ! gl_FrontFacing ) { n = - n; sh *= 0.62; }                             // (the inside of a skirt)
        #endif
        float hemi = 0.7 + 0.3 * n.y, ndl = dot( n, uSunDir );
        // the sun wraps softly round the form; what it does not reach is the sky's: cooler, not only darker
        float wrap = clamp( ( ndl + 0.4 ) / 1.4, 0.0, 1.0 ); wrap = wrap * wrap * ( 3.0 - 2.0 * wrap );
        vec3 sky = uAmbColor * hemi, sun = uSunColor * wrap * uDirect;
        // each side of a box a tone of its own even in flat light, so the shape reads
        float form = 0.875 + 0.09 * n.y + 0.055 * abs( n.z * v.z + n.x * v.x ) + 0.03 * n.x;
        vec3 lit = ( sky * ( 1.0 - 0.42 * uDirect ) + sun * 0.84 ) * form * 1.045;
        lit = mix( lit, vec3( 1.08, 0.86, 0.6 ) * ( 0.78 + 0.22 * hemi ) * form, uTorch );
        vec3 shd = mix( vec3( 0.86, 0.9, 1.08 ), vec3( 1.0 ), sh );                 // (tucked away: a cool shade)
        lit *= sh * mix( shd, vec3( 1.0 ), 0.4 );
        float rim = pow( 1.0 - max( dot( n, v ), 0.0 ), 3.0 ) * 0.16 * ( 0.35 + 0.65 * uDirect ) * sh;
        diffuseColor.rgb = diffuseColor.rgb * min( lit, vec3( 1.25 ) ) * uLight + rim * uSunColor * uLight * 0.55;
        diffuseColor.rgb = diffuseColor.rgb / ( 1.0 + 0.22 * max( diffuseColor.rgb - 0.62, 0.0 ) );
      }`);
  };
  m.customProgramCacheKey = () => 'folk-v1';
  return m;
}
