// People and creatures. People are the blocky, skin-textured figures of person.js (skins from skin.js,
// faces from face.js); animals are built in fauna/ (hides, body plans, looks, and how they move).
import { setReg } from './reg.js';
import { HumanModel, setPersonOptions, shadedMaterial } from './person.js';
import './folk/index.js';                                  // (the people: folk/model.js registers itself with HumanModel)
import { makeItemMesh } from './itemmesh.js';
import { CreatureModel } from './fauna/model.js';

export { HumanModel, CreatureModel, setPersonOptions, shadedMaterial, makeItemMesh };
export function initModels(reg) { setReg(reg); }
