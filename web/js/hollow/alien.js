// The true form of an alien and a Mask's tells (docs/hollow.md "Appearance"): used by skin.js, face.js and person.js.
// Placeholder until the person-model module is written.
export function isAlienApp(app) { return !!(app && app.alien && app.alien.form === 'true'); }
