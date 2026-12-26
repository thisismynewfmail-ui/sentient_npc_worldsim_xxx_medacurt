// The running game: renderer, scene, server messages, main loop and global key actions.
import * as THREE from 'three';
import { Emitter, clamp, titleCase, h } from './util.js';
import { Link, apiGet, apiPost } from './net.js';
import { World } from './world.js';
import { Environment } from './env.js';
import { FarLand } from './far/index.js';
import { Entities } from './entities.js';
import { Player } from './player.js';
import { UI } from './ui.js';
import * as P from './panels.js';
import { Admin } from './admin.js';
import { Debug } from './debug.js';
import { MapWindow } from './map.js';
import { TravelOverlay } from './travel.js';
import { MarkerBeacon } from './beacon.js';
import { Audio } from './audio.js';
import { SettingsWindow } from './settings.js';
import { Chain } from './chain.js';
import { SignBoards } from './signs.js';
import { signEditor } from './signedit.js';
import { DisplayFields } from './display.js';
import { displayMenu } from './displaymenu.js';
import { BreederMachines } from './breeder.js';
import { breederMenu } from './breedermenu.js';
import { matureAck } from './mature.js';
import { DIRS } from './shapes.js';
import { uiAlert } from './dialog.js';
import { Hollow } from './hollow/index.js';
import { Androids } from './android/index.js';
import { Arsenal, weaponSound, shotSoundKind } from './weapons/index.js';
import { setArsenal } from './weapons/npcweapon.js';
import { freePanel } from './hollow/devpanel.js';
import { Behind } from './behind.js';
import { keepPrograms, warmPrograms } from './shaders.js';

// what the server says of weapons, and of bodies under them: weapons/index.js shows it
const ARSENAL_FX = new Set(['shot', 'melee', 'arc', 'reload', 'jam', 'drop_held', 'kicked', 'slam', 'doused', 'purse', 'npc_wind', 'vomit', 'cough', 'bash', 'scoop', 'thrown', 'scrub']);

// what a furnishing of the kit is for (its "use": sentient/sim/kituse.py): pressing E, and pressing it crouched
const USE_WORDS = {
  drink: ['pick up (crouch: drink it here)', 'drink it here'], eat: ['pick up (crouch: eat it here)', 'eat it here'], take_fruit: ['take one', 'eat one here'], clear: ['clear away'], sit: ['sit'], write: ['write'],
  mirror: ['look at yourself'], switch: ['switch'], draw: ['draw the curtain'], cook: ['cook'], wash_hands: ['wash'], brew: ['make tea'], brew_coffee: ['make coffee'], chop: ['cook'], tea: ['pour a cup'], pour: ['take a bottle'], relieve: ['use'],
  bathe: ['wash'], dry: ['dry off'], drink_water: ['drink'], play_music: ['play'], play_game: ['play a round'], throw_darts: ['throw'], paint: ['paint'], stargaze: ['look through it'], globe: ['turn it'],
  watch_fish: ['watch'], watch_bird: ['listen'], read: ['read'], news: ['read'], phone: ['ring somebody'], time: ['what time is it?'], smell: ['smell'], bin: ['look through it (crouch: throw away what you hold)', 'throw away what you hold'],
  mend: ['sew'], spin: ['spin'], toys: ['play'], pray: ['pray'], train: ['practise'], buy: ['buy'], weigh: ['weigh what you carry'], vend: ['buy something'], post: ['post a letter'], notices: ['read'], signpost: ['read'], prices: ['read the prices'], hours: ['read the hours'], history: ['read'], dead: ['read the names'], trough: ['drink'], rock: ['rock it'], travel: ['choose a journey'],
  grave: ['read'], warm: ['warm yourself'], forage: ['gather', 'look'], rummage: ['search'], valve: ['turn'], gauges: ['read'], examine: ['examine yourself'], medicine: ['take something'], tinker: ['work'], look: ['look'],
};
function kitName(reg, b, meta) {
  const v = (meta || 0) >> 2, K = reg.kit || {}, L = b.vt === 'drink' ? K.drinks : b.vt === 'food' ? K.foods : null;
  const n = L && L[v] ? L[v][0].replace(/_/g, ' ') : b.label;
  return n[0].toUpperCase() + n.slice(1);
}

// the messages that open a window, or belong to one that is open: all answers to something asked for on this page
const OPENS = new Set(['board', 'phone', 'npc_menu', 'npc_inspect', 'parley', 'shop', 'market', 'container', 'station', 'read', 'write_open', 'travel_open', 'sign_edit',
  'display_open', 'breeder_open', 'hdev_open', 'android_menu', 'plant_panel', 'plant_intake', 'plant_store', 'plant_sure', 'plant_desk', 'andw', 'realty']);

export class Game extends Emitter {
  constructor(boot) {
    super();
    this.boot = boot;
    this.reg = boot.reg;
    this.tex = boot.tex;
    this.settings = boot.settings;
    this.input = boot.input;
    this.canvas = boot.canvas;
    this.renderer = boot.renderer;
    this.link = new Link();
    this.inv = { slots: [], outfit: {}, hotbar: 0, wallet: 0, grid: [null, null, null, null] };
    this.arsenal = new Arsenal(this);       // weapon specs, and the effects of every shot and blow (weapons/index.js)
    setArsenal(this.arsenal);
    this.hud = null;
    this.tags = {};
    this.journal = [];
    this.running = false;
    this.underwater = false;
    this.mapInfo = null;
    this.bookmarks = [];       // the map's address book: [{id, kind (town, site, spot), name, x, z, sub}], newest first
    this.panels = { read: (t, x) => this.openRead(t, x), write: (slot, it) => this.openWrite(slot, it) };
  }

  async start() {
    const scene = this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(this.settings.controls.fov || 90, window.innerWidth / window.innerHeight, 0.05, 3400);
    this.world = new World(this);
    this.world.viewDist = this.settings.graphics.view_distance || 7;
    this.world.init(this.reg, this.tex, scene);
    this.world.signs = new SignBoards(this, this.world);       // the lettering on signs (signs.js)
    this.env = new Environment(this);
    this.env.init(scene, this.camera);
    this.far = new FarLand(this);                              // the land and the towns beyond the loaded chunks (far/)
    this.far.init(scene, this.reg, this.tex, this.env);
    this.behind = new Behind(this.renderer, this.world);   // who and what is behind a wall just now (behind.js)
    this.entities = new Entities(this);
    this.entities.init(scene);
    this.arsenal.init(scene);
    this.ui = boot_ui(this);
    this.player = new Player(this);
    this.player.init(this.camera);
    this.audio = this.boot.audio || new Audio(this);
    this.audio.game = this;
    this.admin = new Admin(this);
    this.debug = new Debug(this);
    this.travel = new TravelOverlay(this);
    this.beacon = new MarkerBeacon(this);         // the map marker in the world and on the compass (beacon.js)
    this.displays = new DisplayFields(this);      // NPC Display Stands: their fields, cuffs, glow and effects (display.js)
    this.breeders = new BreederMachines(this);    // the Breeder machine: its canister, frame and accent light (breeder.js)
    this.hollow = new Hollow(this);               // the Hollow: devices, harrow-ships, tethers, effects (hollow/index.js)
    this.androids = new Androids(this);           // androids: machines with heads in them, parts, their windows (android/index.js)
    warmPrograms(this.renderer, scene, this.camera, this.arsenal.stains.ready(this.world));      // (what a fight will want: compiled now, not at the first shot)
    this._bindActions();
    this._bindMessages();
    await this.link.connect();
    this.watching = false;                        // another browser has the controls (_wheel)
    this.link.send({ t: 'join', mature: matureAck() });      // (the 18+ notice accepted in this browser: mature.js)
    // after a dropped connection the link reconnects by itself: join the world again
    let first = true;
    this._offs = this._offs || [];
    this._offs.push(this.link.on('open', () => {
      if (first) { first = false; return; }
      if (this.running) {
        this.link.send({ t: 'join', mature: matureAck(), watch: this.watching || undefined });
        if (this.hollow && this.hollow.rejoin) this.hollow.rejoin();      // (an open device panel asks for itself again)
        this.ui.notify('system', 'Reconnected to the world.');
      }
    }));
    this._offs.push(this.link.on('close', () => { if (this.running) this.ui.notify('system', 'Connection to the world server lost - retrying...'); }));
    this.running = true;
    this.last = performance.now();
    this.ui.show(true);
    this._frame = this._frame.bind(this);
    requestAnimationFrame(this._frame);
    this._resize = () => {
      const pr = Math.min(window.devicePixelRatio || 1, 2) * (this.settings.graphics.pixel_ratio || 1);
      this.renderer.setPixelRatio(pr);
      this.renderer.setSize(window.innerWidth, window.innerHeight, false);
      this.camera.aspect = window.innerWidth / window.innerHeight;
      this.camera.updateProjectionMatrix();
    };
    window.addEventListener('resize', this._resize);
    this._resize();
    this._unload = (e) => { if (this.running) { e.preventDefault(); e.returnValue = ''; } };
    window.addEventListener('beforeunload', this._unload);
    try { this.mapInfo = await apiGet('worldmap.json'); } catch (e) { /* the map is optional */ }
    this.repTimer = setInterval(() => this.link.send({ t: 'party_view', silent: true }), 20000);
    this.input.wantLock = true;
    this.input.uiMode = false;
    this.input.lock();
  }

  stop() {
    this.running = false;
    // every step on its own: one failing must never leave the game half torn down (and the menu never shown)
    const steps = [
      () => clearInterval(this.repTimer),
      () => window.removeEventListener('resize', this._resize),
      () => window.removeEventListener('beforeunload', this._unload),
      () => { this.input.wantLock = false; this.input.unlock(); },
      () => this.ui.closeAll(),
      () => this.ui.show(false),
      () => this.link.close(),
      () => this.entities.clear(),
      () => { for (const c of (this.chains || new Map()).values()) c.dispose(); this.chains = new Map(); this.leash = null; for (const id of [...(this.hooks || new Map()).keys()]) this._hookMesh(id, null); },
      () => { if (this._wpm) { this.scene.remove(this._wpm.grp); this._wpm.label.remove(); this._wpm.tex.dispose(); this._wpm = null; } this.waypoint = null; },
      () => { if (this.displays) this.displays.dispose(); this.displays = null; },
      () => { if (this.breeders) this.breeders.dispose(); this.breeders = null; },
      () => { if (this.hollow) this.hollow.dispose(); this.hollow = null; },
      () => { if (this.androids) this.androids.dispose(); this.androids = null; },
      () => { if (this.far) this.far.dispose(); this.far = null; },
      () => { if (this.env && this.env.cloudMap) this.env.cloudMap.dispose(); if (this.behind) this.behind.dispose(); },
      () => this.world.dispose(),
      () => this.travel && this.travel.dispose(),
      () => { if (this.beacon) this.beacon.dispose(); this.beacon = null; this.marker = null; this.mapView = null; },
      () => this.debug.shutdown(),
      () => this.admin.disable(true),
      () => { for (const off of this._offs || []) off(); this._offs = []; },
      () => this.ui.dispose(),                       // (last: your live portrait stops, the HUD leaves the page)
    ];
    for (const fn of steps) { try { fn(); } catch (e) { console.error('stop:', e); } }
  }

  playerApp() {
    const a = this.settings.gameplay.appearance || {};
    return { sex: a.sex || 'm', age: 28, h: a.height || 1.78, w: 72, fat: a.fat ?? 0.18, build: 0, skin: a.skin || '#e6bc98', eye: a.eye || '#4a6a8a',
      hair: a.hair || '#3a2a1a', hairtex: 'straight', hairstyle: { style: a.style || (a.sex === 'f' ? 'shoulder' : 'crew'), facial: a.facial || 'none' },
      face: a.sex === 'f' ? { hips: 0.4, shoulders: -0.3, jaw: -0.3, bust: 0.4, eye_size: 0.4 } : { shoulders: 0.3, jaw: 0.3 }, traits: [], outfit: this.inv.outfit || {}, seed: 4242,
      form: a.form || null, skinfile: a.skinfile || null, layers: a.layers || null };
  }

  // ------------------------------------------------------------------ messages
  _bindMessages() {
    const L = this.link;
    // (while one only looks on - _wheel - nothing opens a window here: an answer that came late, a word that went to every browser)
    const on = (t, fn) => { this._offs = this._offs || []; this._offs.push(L.on(t, OPENS.has(t) ? (m) => { if (!this.watching) fn(m); } : fn)); };
    on('welcome', (m) => {
      this.worldName = m.world;
      this.playerName = m.player.name || null;
      this.player.setPos(m.player.pos);
      this.player.yaw = m.player.yaw || 0;
      this.player.pitch = m.player.pitch || 0;
      this.player.ready = true;
      this.tags = m.player.tags || {};
      this.hud = m.player.hud;
      this.env.skyLift = m.gen >= 4 ? 44 : 0;
      this.env.setClock(m.clock);
      this.env.setWeather(m.weather);
      this.favorite = m.favorite;
      if (this.travel) this.travel.onWelcome();
      this.ui.updatePortrait(true);
      this.ui.notify('world', 'Welcome to ' + m.world + '.');
    });
    on('inv', (m) => {
      this.inv.slots = m.inv.slots;
      this.arsenal.learnInventory(m.inv.slots);
      this.inv.outfit = m.outfit || {};
      // (an inventory sent before the server heard of a slot you just picked would put the old one back - and Q would
      // then drop the wrong thing: a choice made in the last second stands)
      if (!(performance.now() - (this._hotbarT || -1e9) < 1000)) this.inv.hotbar = m.hotbar;
      this.inv.wallet = m.wallet;
      this.inv.grid = m.grid || [null, null, null, null];
      this.inv.ammo = m.ammo || {};
      this.ui.updateHotbar(this.inv);
      this.player.setOutfitColor(this.inv.outfit);
      for (const k of ['inventory', 'container', 'station', 'shop']) { const w = this.ui.find(k); if (w && w.obj) w.obj.refresh(); }
      if (this.admin && this.admin.active && this.admin.refreshPlayerInv) this.admin.refreshPlayerInv();
      if (this.androids) this.androids.onInv();
    });
    // the waypoint: where it stands (null: none set) - its marker is drawn through the world while shown (O)
    on('waypoint', (m) => { this.waypoint = m.pos || null; });
    // the world map's view and its marker, kept with the player on the server (map.js, beacon.js)
    on('map_state', (m) => { this.mapView = m.view || null; this.marker = m.marker || null; this.bookmarks = m.bookmarks || []; });
    // the map's address book, as the server keeps it (an open map lists it again)
    on('bookmarks', (m) => { this.bookmarks = m.list || []; const w = this.ui.find('map'); if (w && w.obj && w.obj.onBookmarks) w.obj.onBookmarks(); });
    on('marker', (m) => { this.marker = m.marker || null; const w = this.ui.find('map'); if (w && w.obj && w.obj.onMarker) w.obj.onMarker(); });
    // the NPC Collar: whose chain is in your hand (null: none)
    on('leash', (m) => { this.leash = m.id ? { id: m.id, len: m.len || 4.2 } : null; });
    on('capsules', (m) => {
      const before = (this.capsules || []).map((c) => c.id);
      this.capsules = m.list || [];
      if (m.creative !== undefined) this.creative = !!m.creative;
      // someone new caught: they're selected; otherwise keep the selection on the same person if they're still in there
      const n = this.capsules.length;
      const fresh = this.capsules.find((c) => !before.includes(c.id));
      const keepId = before[this.capSel ?? -1];
      if (fresh) this.capSel = this.capsules.indexOf(fresh);
      else if (keepId && this.capsules.some((c) => c.id === keepId)) this.capSel = this.capsules.findIndex((c) => c.id === keepId);
      else this.capSel = n ? Math.min(this.capSel ?? n - 1, n - 1) : null;
      this.ui.updateCanister(this.capsules, this.creative, this.capSel);
    });
    on('hud', (m) => {
      const prev = this.hud;
      this.hud = m.hud;
      if (!!m.hud.creative !== !!this.creative) {
        this.creative = !!m.hud.creative;
        this.ui.updateCanister(this.capsules || [], this.creative, this.capSel);
        const iw = this.ui.find('inventory');
        if (iw && iw.obj) iw.obj.render();             // the palette comes and goes with creative mode
      }
      this.env.setClock(m.clock);
      this.env.setWeather(m.weather);
      this.ui.updateHud(m.hud, m.clock, m.weather);
      if (prev && m.hud.health < prev.health - 0.02) { this.ui.damageFlash(clamp((prev.health - m.hud.health) * 4, 0.25, 0.9)); this.audio.hurt(); }
      if (!m.hud.alive && !this.player.dead) { this.player.dead = true; if (!this.watching) this.openWin(P.deathWindow(this, ''), { sticky: true }); }
      if (m.hud.alive && this.player.dead) this.player.dead = false;
      this._townCheck();
    });
    on('blocks', (m) => { for (const b of m.list) this.world.set(b[0], b[1], b[2], b[3], b[4], b[5] || null); });
    on('ents', (m) => this.entities.onSnapshot(m));
    on('npc_app', (m) => this.entities.onApps(m.apps));
    on('npc_look', (m) => this.entities.onLook(m));
    on('player_look', (m) => { this.inv.outfit = m.outfit; });
    on('wheel', (m) => this._wheel(m));
    on('eyes', (m) => { this.player.follow(m); if (this.watching && m.h !== undefined && m.h !== this.inv.hotbar) { this.inv.hotbar = m.h; this.ui.updateHotbar(this.inv); } });
    on('unloaded', () => this._closedElsewhere());
    on('correct', (m) => {
      this.player.setPos(m.pos);
      if (m.respawn) { this.player.dead = false; this.player.setFlying(false); const w = this.ui.find('death'); if (w) this.ui.close(w); }
    });
    on('notify', (m) => { this.ui.notify(m.kind, m.text); if (m.kind === 'damage') this.audio.hurt(); });
    on('chat', (m) => this.ui.chat(m.from, m.text));
    on('say', (m) => {
      this.entities.say(m.id, m.text, m.name);
      const e = this.entities.map.get(m.id);
      if (e && e.dist < 14) { this.ui.say(m.name || '', m.text); this.audio.voice(m.id, m.text, e.dist); }
    });
    on('npc_reply', (m) => {
      this.entities.say(m.id, m.text);
      const w = this.ui.find('npc');
      if (this.androids && this.androids.onReply(m)) { if (!m.dark) this.audio.voice(m.id, m.text, 2); return; }
      if (w && w.obj.id === m.id) w.obj.refresh(m); else this.ui.say(this.entities.map.get(m.id)?.last?.name || '', m.text);
      this.audio.voice(m.id, m.text, 2);
    });
    // androids: their own window (android/panel.js) - who it is, its parts in their sockets, what it carries, what can be done
    on('android_menu', (m) => { if (this.androids) this.androids.onMenu(m); });
    on('android_state', (m) => { if (this.androids) this.androids.onState(m); });
    on('android_close', (m) => { if (this.androids) this.androids.onClose(m); });
    on('android_picked', (m) => { if (this.androids) this.androids.onPicked(m); });
    on('hotbar', (m) => { if (Number.isInteger(m.i)) this.selectHotbar(m.i); });
    // the factory and the recycler (android/works.js)
    on('plant', (m) => { if (this.androids) this.androids.onPlant(m); });
    on('andop', (m) => { if (this.androids) this.androids.onOp(m); });
    on('plant_desk', (m) => { if (this.androids) this.androids.onDesk(m); });
    for (const t of ['plant_panel', 'plant_intake', 'plant_store', 'plant_sure', 'plant_close']) on(t, (m) => { if (this.androids) this.androids.onPlantWindow(m); });
    on('andw', (m) => { if (this.androids) this.androids.onWorks(m); });
    on('andw_close', () => { if (this.androids) this.androids.onWorksClose(); });
    on('andw_sure', (m) => { if (this.androids) this.androids.onSure(m); });
    // a word with somebody: everything else stands still until the last window is shut (sentient/ai/parley.py)
    on('parley', (m) => { this.parley = m.on ? m : null; const w = this.ui.find('npc'); if (w && w.obj && w.obj.id === m.id && w.obj.parley) w.obj.parley(m); });
    on('board', (m) => { const w = this.ui.find('board'); if (w && w.obj) w.obj.refresh(m); else this.openWin(new P.BoardWindow(this, m)); });
    on('offer', (m) => { const w = this.ui.find('npc'); if (w && w.obj && w.obj.id === m.who && w.obj.offer) w.obj.offer(m); });
    on('deal_over', (m) => { const w = this.ui.find('npc'); if (w && w.obj && w.obj.offerOver) w.obj.offerOver(m.id); });
    on('phone', (m) => this.openWin(new P.PhoneWindow(this, m)));
    // (somebody else who is in it speaks up: in the same window)
    on('parley_say', (m) => { const w = this.ui.find('npc'); if (w && w.obj && w.obj.addLog) w.obj.addLog('o', m.name + ': ' + m.text); });
    // (they have had enough, and end it themselves: a blow, a run, a turned back)
    on('parley_over', (m) => { this.parley = null; const w = this.ui.find('npc'); setTimeout(() => { if (w && w.obj && w.obj.id === m.id) this.ui.close(w); }, m.why === 'leave' ? 1100 : 450); });
    on('sheathe', () => { this.player.drawn = false; this.player.wTold = 0; });
    on('npc_menu', (m) => { const w = this.openWin(new P.NPCMenu(this, m), { veil: 'talk' }); freePanel(this, w, m); });
    on('npc_rel', (m) => { const w = this.ui.find('npc'); if (w && w.obj.id === m.id) w.obj.refresh(m); });
    on('npc_thoughts', (m) => {
      const w = this.ui.find('npc');
      if (w && w.obj.id === m.id) w.obj.refresh(m);
      else this.openRead(m.name + "'s thoughts", m.thoughts.slice().reverse().map((t) => '“' + t[1] + '”').join('\n') + '\n\n' + (m.emotions || []).map(([k, v, why]) => `${k} ${Math.round(v * 100)}%${why ? ' — ' + why : ''}`).join('\n'));
    });
    on('npc_inspect', (m) => {
      if (this.admin.active) { this.admin.onInspect(m.data); return; }
      const w = this.ui.find('inspect');
      if (w && w.obj.data.id === m.data.id) w.obj.refresh(m); else this.openWin(new P.InspectWindow(this, m.data));
    });
    on('shop', (m) => { const w = this.ui.find('shop'); if (w) w.obj.refresh(m); else this.openWin(new P.ShopWindow(this, m.view)); });
    on('market', (m) => { const w = this.ui.find('market'); if (w) w.obj.refresh(m); else this.openWin(new P.MarketWindow(this, m.view)); });
    on('container', (m) => {
      // (refresh: an open chest's contents again - it comes to no window when the player has closed it meanwhile, and never sounds)
      const w = this.ui.find('container');
      if (w) w.obj.refresh(m);
      else if (!m.refresh) this.openWin(new P.ContainerWindow(this, m));
      if (!m.refresh) this.audio.open();
    });
    on('container_close', () => { const w = this.ui.find('container'); if (w) this.ui.close(w); });
    on('station', (m) => { const w = this.ui.find('station'); if (w) w.obj.refresh(m); else this.openWin(new P.StationWindow(this, m)); });
    on('read', (m) => this.openRead(m.title, m.text));
    on('write_open', (m) => { const it = this.inv && this.inv.slots[m.slot]; if (it) this.openWrite(m.slot, it); });
    on('travel_open', () => this.openMap());
    on('sign_edit', (m) => this.openWin(signEditor(this, m), { sticky: true }));
    // the NPC Display Stand: its settings panel (docked on the right, the world still seen), its live state, the presets
    on('display_open', (m) => {
      const w = this.ui.find('display');
      if (w && w.obj && w.obj.samePos(m.pos)) w.obj.refresh(m); else this.openWin(displayMenu(this, m), { sticky: true, dim: false });
    });
    on('display_state', (m) => { if (this.displays) this.displays.onState(m); const w = this.ui.find('display'); if (w && w.obj) w.obj.onState(m); });
    on('display_presets', (m) => { const w = this.ui.find('display'); if (w && w.obj) w.obj.onPresets(m.list); });
    // the Breeder: its control panel (docked on the right, the world still seen) and its live state (breedermenu.js)
    on('breeder_open', (m) => {
      const w = this.ui.find('breeder');
      if (w && w.obj && w.obj.samePos(m.pos)) w.obj.refresh(m); else this.openWin(breederMenu(this, m), { sticky: true, dim: false });
    });
    on('breeder_state', (m) => { if (this.breeders) this.breeders.onState(m); });
    // the Hollow (hollow/index.js): a device's live state, its panel, and the faction's own messages
    on('hdev_state', (m) => { if (this.hollow) this.hollow.onDeviceState(m); });
    on('hdev_open', (m) => { if (this.hollow) this.hollow.openPanel(m); });
    on('hdev_close', (m) => { if (this.hollow && this.hollow.closePanel) this.hollow.closePanel(m); });
    // panel v2 (CONTROLS 2.1, 6.3): the open device panel takes its live values, the answers to its acts, the census's rows
    // and its kind's presets - each checks the device (or kind) it is for
    on('hdev_live', (m) => this._hdevPanel('onLive', m));
    on('hdev_result', (m) => this._hdevPanel('onResult', m));
    on('hdev_found', (m) => this._hdevPanel('onFound', m));
    on('hdev_presets', (m) => this._hdevPanel('onPresets', m));
    on('hollow', (m) => { if (this.hollow) this.hollow.onMsg(m); });
    // chunks the server changed wholesale (a hive grown into land already loaded): drop them, the next update fetches them anew
    on('chunks_refresh', (m) => {
      // a Hollow hive was stamped into chunks already sent (sentient/hollow/stamp.py): drop them (and any fetch of the
      // old copy still in flight) - the loader fetches them again on its next pass
      for (const c of (m.list || [])) {
        const k = this.world.key(c[0], c[1]), ch = this.world.chunks.get(k);
        const ctl = this.world.loading.get(k);
        if (ctl) ctl.abort();
        if (ch) this.world._unload(k, ch);
      }
    });
    on('realty', (m) => { const w = this.ui.find('realty'); if (w) w.obj.refresh(m); else this.openWin(new P.RealtyWindow(this, m)); });
    on('party', (m) => {
      this.tags = m.tags || this.tags;
      this.rep = m.rep;
      this._townCheck();
      const w = this.ui.find('party');
      if (w) w.obj.refresh(m); else if (this._wantParty) { this._wantParty = false; this.openWin(new P.PartyWindow(this, m)); }
    });
    on('crafted', () => this.audio.craft());
    on('reload', (m) => {
      if (m.w) {
        // the arsenal: the reload played for its time (nothing fires until it is done)
        this.player.reloadUntil = performance.now() / 1000 + (m.time || 1.5);
        if (this.player.wvm) this.player.wvm.reload(m.time, null, m.n);
        const hw = this.player.heldItem();
        if (hw && hw.w && hw.w.id === m.w) hw.ld = m.ld;
        this.ui.updateHotbar(this.inv);
        return;
      }
      this.ui.notify('combat', 'Reloading (' + m.n + ')'); this.audio.reload();
    });
    // the arsenal: a weapon's magazine after a shot, a jam, a dry pull; the specs asked for; hits taken and given
    on('ammo', (m) => { const it = this.inv.slots[m.slot]; if (it && it.w) { it.ld = m.ld; if (m.d !== undefined && m.d !== null) it.d = m.d; this.ui.updateHotbar(this.inv); } });
    on('jam', () => { weaponSound(this.audio, 'jam', 0); if (this.player.wvm) this.player.wvm.jam(); });
    on('dry', () => weaponSound(this.audio, 'dry', 0));
    on('wspec', (m) => this.arsenal.onSpecs(m));
    on('hit', (m) => this.arsenal.onHit(m));
    on('stains', (m) => this.arsenal.stains.on(m));
    on('sleep', (m) => {
      if (m.on) { this.player.sleeping = { head: m.head, pos: m.pos }; this.ui.sleepOverlay(true); this.ui.closeAll(); }
      else { this.player.sleeping = null; this.ui.sleepOverlay(false); }
    });
    on('sit', (m) => { this.player.sitting = m; this.player.setPos(m.pos); this.player.yaw = m.yaw; });
    on('stand', (m) => { this.player.sitting = null; this.player.setPos(m.pos); });
    on('fx', (m) => this._fx(m));
    on('combat', (m) => { if (m.a === 'player' || m.t2 === 'player') this.ui.notify('combat', m.text); this.audio.impact(m.res && m.res.hit); });
    on('lightning', (m) => { if (!(this.travel && this.travel.active)) this.env.lightning(m); });
    // fast travel: the screen while on the road (travel.js); a hidden town found joins the map
    on('travel', (m) => this.travel.onMessage(m));
    // a town come into sight, a site come upon: on your map now (the map, if it is open, asks what is on it)
    on('map_found', () => { const w = this.ui.find('map'); if (w && w.obj) w.obj.refresh(); });
    on('map_dirty', async () => {
      try { this.mapInfo = await apiGet('worldmap.json'); const w = this.ui.find('map'); if (w && w.obj) w.obj.refresh(); } catch (e) { /* later */ }
    });
    on('news', (m) => this.ui.notify('news', m.item.text));
    on('news_all', (m) => { for (const n of m.news.slice(-3)) this.journal.push({ kind: 'news', text: n.text, t: Date.now() }); });
    on('pickup', (m) => { if (this.arsenal && this.arsenal.lifted) this.arsenal.lifted(m); this.entities.forget(m.id); if (m.by === 'player') this.audio.pickup(); });   // gone at once, not a snapshot later
    on('close', () => {});
  }

  // creative mode: J on a person catches them in a capsule; J at a spot sets the last one caught down there; J at an NPC
  // Display Stand puts the chosen one into its field (or, with the canister empty, takes its occupant out); J at one of
  // the Hollow's devices does the same for a free place in it (hollow/devices.py place_from_capsule)
  _capsule() {
    const p = this.player;
    const t = p.targetEnt;
    if (t && t.last && t.last.type === 'npc' && !t.last.dead) { this.link.send({ t: 'capsule', op: 'capture', id: t.id }); return; }
    const origin = this.camera.position.clone();
    const dir = new THREE.Vector3(0, 0, -1).applyQuaternion(this.camera.quaternion);
    const hit = this.world.raycast(origin, dir, 14);
    // (the stand before the nearest-looked cone, which would grab the person floating just above the plate, and before
    // the 'near' rule, which would grab a bystander beside it)
    if (hit && this.displays && hit.id === this.displays.standId) {
      const st = this.displays.standAt(hit.x, hit.y, hit.z);
      const occ = (st && st.occ) || (this.world.getTile(hit.x, hit.y, hit.z) || {}).occ || null;
      if (this.capsules && this.capsules.length) {
        const sel = this.capsules[this.capSel ?? this.capsules.length - 1];
        this.link.send({ t: 'capsule', op: 'display', x: hit.x, y: hit.y, z: hit.z, id: sel ? sel.id : null });
      } else if (occ) this.link.send({ t: 'capsule', op: 'capture', id: occ });
      else this.ui.notify('system', 'Catch someone with J first - then J at the stand puts them in its field.');
      return;
    }
    // the Breeder, same gesture: the machine under the crosshair (the slot their sex fits: the man the canister, the
    // woman the frame; sim/breeder.py place_from_capsule)
    if (hit && this.breeders && hit.id === this.breeders.blockId) {
      const st = this.breeders.machineAt(hit.x, hit.y, hit.z);
      const occ = (st && (st.male || st.female)) || null;
      if (this.capsules && this.capsules.length) {
        const sel = this.capsules[this.capSel ?? this.capsules.length - 1];
        this.link.send({ t: 'capsule', op: 'breeder', x: hit.x, y: hit.y, z: hit.z, id: sel ? sel.id : null });
      } else if (occ) this.link.send({ t: 'capsule', op: 'capture', id: occ });
      else this.ui.notify('system', 'Catch someone with J first - then J at the machine puts them in the slot their sex fits.');
      return;
    }
    // the Hollow's devices, same gesture: the device under the crosshair (the person in it is the crosshair's first,
    // as at the stand; the device's own map is what this browser knows, so an unloaded one is nobody's to J)
    if (hit && this.hollow) {
      const dev = this.hollow.deviceAt(hit.x, hit.y, hit.z);
      if (dev) {
        const occ = (dev.occ || []).find((o) => o) || null;
        if (this.capsules && this.capsules.length) {
          const sel = this.capsules[this.capSel ?? this.capsules.length - 1];
          this.link.send({ t: 'capsule', op: 'hdev', x: hit.x, y: hit.y, z: hit.z, id: sel ? sel.id : null });
        } else if (occ) this.link.send({ t: 'capsule', op: 'capture', id: occ });
        else this.ui.notify('system', 'Catch someone with J first - then J at the device puts them in.');
        return;
      }
    }
    const n = this._nearestLooked();
    if (n && n.last && n.last.type === 'npc' && !n.last.dead) { this.link.send({ t: 'capsule', op: 'capture', id: n.id }); return; }
    if (!this.capsules || !this.capsules.length) { this.ui.notify('system', 'Look at someone and press J to catch them in a capsule.'); return; }
    if (!hit) { this.ui.notify('system', 'Look at the ground where they should go.'); return; }
    // aiming at the ground right beside someone (lying there, say): it's them you mean - catch them, don't set
    // someone else down on top of them
    const near = [...this.entities.map.values()].find((e) => e.last && e.last.type === 'npc' && !e.last.dead && e.pos &&
      Math.hypot(e.pos[0] - (hit.x + 0.5), e.pos[2] - (hit.z + 0.5)) < 1.4 && Math.abs(e.pos[1] - (hit.y + 1)) < 2);
    if (near) { this.link.send({ t: 'capsule', op: 'capture', id: near.id }); return; }
    const off = [[0, -1, 0], [0, 1, 0], [0, 0, -1], [0, 0, 1], [-1, 0, 0], [1, 0, 0]][hit.face] || [0, 1, 0];
    const sel = this.capsules[this.capSel ?? this.capsules.length - 1];
    this.link.send({ t: 'capsule', op: 'release', x: hit.x + off[0], y: hit.y + off[1], z: hit.z + off[2], id: sel ? sel.id : null });
  }

  _capsuleFx(pos, into) {
    // a glowing sphere: shrinking into a streak toward you when someone is caught, bursting open when set down
    const geo = new THREE.SphereGeometry(0.9, 18, 12);
    const mat = new THREE.MeshBasicMaterial({ color: 0x7fe8ff, transparent: true, opacity: 0.75, blending: THREE.AdditiveBlending, depthWrite: false });
    const ball = new THREE.Mesh(geo, mat);
    const start = new THREE.Vector3(pos[0], pos[1] + 1.0, pos[2]);
    ball.position.copy(start);
    this.scene.add(ball);
    const t0 = performance.now();
    const dur = into ? 520 : 650;
    const step = () => {
      const f = Math.min(1, (performance.now() - t0) / dur);
      if (into) {
        const eye = this.camera.position;
        ball.position.lerpVectors(start, new THREE.Vector3(eye.x, eye.y - 0.4, eye.z), f * f);
        ball.scale.setScalar(Math.max(0.02, 1.2 * (1 - f)));
        mat.opacity = 0.8 * (1 - f * 0.5);
      } else {
        ball.scale.setScalar(0.1 + f * 1.6);
        mat.opacity = 0.8 * (1 - f);
      }
      if (f >= 1) { this.scene.remove(ball); geo.dispose(); mat.dispose(); return; }
      requestAnimationFrame(step);
    };
    step();
    this.audio && this.audio.pickup && this.audio.pickup();
  }

  _fx(m) {
    if (m.kind === 'capsule_in' || m.kind === 'capsule_out') { if (m.pos) this._capsuleFx(m.pos, m.kind === 'capsule_in'); return; }
    if (typeof m.kind === 'string' && m.kind.startsWith('hollow_')) { if (this.hollow) this.hollow.onFx(m); return; }
    if (m.kind === 'andr') { if (this.androids) this.androids.onFx(m); return; }
    if (typeof m.kind === 'string' && m.kind.startsWith('display_')) {
      // a Display Stand's field coming up, collapsing, breaking, pried at (display.js) - with the capsule's own burst
      // where someone comes out of one or is set down (not when they are caught out of it, nor for a death)
      if (this.displays) this.displays.onFx(m);
      const burst = m.kind === 'display_in' || (m.kind === 'display_out' && m.why !== 'capture' && m.why !== 'death');
      const at = m.pos || (Array.isArray(m.at) ? [m.at[0] + 0.5, m.at[1], m.at[2] + 0.5] : null);
      if (burst && at) this._capsuleFx(at, false);
      return;
    }
    if (ARSENAL_FX.has(m.kind) && (m.w || m.kind !== 'shot')) {
      this.arsenal.onFx(m);
      return;
    }
    if (m.kind === 'shot') {
      this.audio.gunshot(m.from ? Math.hypot(m.from[0] - this.player.pos[0], m.from[2] - this.player.pos[2]) : 0);
      if (m.from && m.to) {
        const g = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(...m.from), new THREE.Vector3(...m.to)]);
        const line = new THREE.Line(g, new THREE.LineBasicMaterial({ color: 0xffe0a0, transparent: true, opacity: 0.9 }));
        this.scene.add(line);
        const t0 = performance.now();
        const fade = () => { const f = 1 - (performance.now() - t0) / 180; if (f <= 0) { this.scene.remove(line); g.dispose(); return; } line.material.opacity = f; requestAnimationFrame(fade); };
        fade();
      }
    } else if (m.kind === 'block_hit' || m.kind === 'block_break') {
      // someone pounding on a door or a wall (or breaking through it): heard, fading with distance
      const d = m.pos ? Math.hypot(m.pos[0] - this.player.pos[0], m.pos[1] - this.player.pos[1], m.pos[2] - this.player.pos[2]) : 0;
      if (d < 48) {
        const loud = Math.max(0.08, 1 - d / 48) * (m.kind === 'block_hit' ? 1.6 : 1.2);
        if (m.kind === 'block_hit') this.audio.hit(m.mat, loud); else this.audio.breakBlock(m.mat, loud);
      }
    } else if (m.kind === 'waypoint_tp') {
      this.audio.open && this.audio.open();
      this.ui.notify('system', 'Back at your waypoint.');
    } else if (m.kind === 'collar_hook' || m.kind === 'collar_unhook') {
      this.audio.chain(1.0, true);
      setTimeout(() => this.audio.chain(0.5, false), 120);
    } else if (m.kind === 'collar_tug') {
      const c = this.chains && this.chains.get(m.id);
      if (c && c.tug && !(this.leash && this.leash.id === m.id)) c.tug();     // (your own yank already moved it)
    } else if (m.kind === 'collar') {
      // the collar snapping shut (or opening): a heavy metallic clack
      this.audio.chain(1.0, true);
      setTimeout(() => this.audio.chain(0.6, false), 90);
    } else if (m.kind === 'steam' || m.kind === 'smoke' || m.kind === 'sparks' || m.kind === 'build' || m.kind === 'post') {
      // small things that happen to things: a kettle boils, a belt feeds the fire or the breaker, a road is tamped down, a letter drops
      const at = m.pos, d = at ? Math.hypot(at[0] - this.player.pos[0], at[1] - this.player.pos[1], at[2] - this.player.pos[2]) : 99, P = this.env && this.env.particles; if (d > 44) return;
      const loud = Math.max(0.06, 1 - d / 30);
      if (P && m.kind !== 'post') P.puff(m.kind === 'build' ? 'dust' : m.kind, at[0], at[1] + (m.kind === 'steam' ? 0.9 : 0.1), at[2], m.kind === 'build' ? 7 : 9);
      if (m.kind === 'steam') this.audio.breath && this.audio.breath(loud); else if (m.kind === 'post') this.audio.place('wood'); else if (m.kind === 'build') this.audio.hit(m.mat || 'stone', loud * 0.8); else this.audio.breath && this.audio.breath(loud * 0.6);
    } else if (m.kind === 'music') this.audio.music(m.inst, m.skill);
    else if (m.kind === 'privacy') this.ui.notify('npc', m.text || 'They want some privacy.');
    else if (m.text) this.ui.notify('npc', m.text);
  }

  _townCheck() {
    if (!this.mapInfo) return;
    const p = this.player.pos;
    let best = null;
    for (const t of this.mapInfo.towns) {
      const d = Math.hypot(t.x - p[0], t.z - p[2]);
      if (d < t.r * 1.15 && (!best || d < best[0])) best = [d, t];
    }
    const t = best ? best[1] : null;
    if ((t && t.id) !== (this.currentTown && this.currentTown.id)) {
      this.currentTown = t;
      this.townName = t ? t.name : null;
      if (t) this.ui.notify('town', 'You enter ' + t.name + ' (' + titleCase(t.type) + ')');
    }
    if (t && this.rep) { const r = this.rep.find((x) => x.key === t.id); this.standing = r ? r.standing : 'stranger'; } else this.standing = t ? 'stranger' : null;
  }

  // ------------------------------------------------------------------ windows
  openWin(obj, opts = {}) {
    const el = obj.el;
    const win = this.ui.open(el, Object.assign({ kind: obj.kind, onclose: () => { if (obj.dispose) obj.dispose(); } }, opts));
    win.obj = obj;
    return win;
  }
  // a panel v2 message for the open device panel (hollow/devpanel.js), if it takes that message
  _hdevPanel(fn, m) {
    try { const w = this.ui.find('hdev'); if (w && w.obj && typeof w.obj[fn] === 'function') w.obj[fn](m); } catch (e) { console.warn('hdev ' + fn + ':', e); }
  }
  openRead(title, text) { this.openWin(P.readWindow(this, title, text), {}); }
  openWrite(slot, it) { this.openWin(P.writeWindow(this, slot, it), { sticky: true }); }
  openSettings() { this.openWin(new SettingsWindow(this.boot, this), { sticky: true }); }
  openJournal(tab) { this.openWin(new P.JournalWindow(this, tab)); }
  openMap() { this.openWin(new MapWindow(this)); }
  // "Map" on a house or a lot for sale: the map opens on it, with a pin there (not your marker)
  mapMark(x, z, label) {
    this.mapPin = { x, z, label };
    this.mapView = { cx: x, cz: z, scale: Math.max(1, (this.mapView && this.mapView.scale) || 0) };
    this.openMap();
  }

  onUIClosed() {
    if (this.parley) { this.parley = null; this.link.send({ t: 'npc_bye' }); }
    if (this.watching) return;                    // (another browser plays: the mouse stays free here)
    this.input.uiMode = false;
    // (after Escape, the pointer comes back once the key is up: input.js lockSoon)
    if (this.running && !this.admin.active && !this.player.dead) this.input.lockSoon();
  }

  selectHotbar(i) {
    this.inv.hotbar = i;
    this._hotbarT = performance.now();
    this.ui.updateHotbar(this.inv);
    this.link.send({ t: 'hotbar', i });
  }

  // There is one of you, however many browsers have the world open (main.py --listen shares it on the network; two tabs do the same):
  // the last one to come in plays, the others look on through your eyes (player.js follow) until one of them takes over - which is
  // to come in again - or the one that plays is gone (session.py _wheel).
  _wheel(m) {
    const was = this.watching;
    this.watching = !m.on;
    if (this.watching && !was) {
      if (this.admin.active) this.admin.disable(true);
      this.ui.closeAll();
      this.ui.clickToPlay(false);
      this.input.unlock();
      this.input.uiMode = true;
    } else if (was && !this.watching) {
      if (m.p) { this.player.setPos(m.p); this.player.yaw = m.yaw; this.player.pitch = m.pitch; }
      if (m.left) this.takeOver();
      this.onUIClosed();
      if (this.player.dead) this.openWin(P.deathWindow(this, ''), { sticky: true });
      else if (!this._lockedOnce) this.ui.clickToPlay(true);
    }
    this.player.follow(this.watching ? m : null);
    this.ui.watchBar(this.watching);
  }
  takeOver() { this.link.send({ t: 'join', mature: matureAck() }); }

  // the world was closed, or another one opened, from another browser
  async _closedElsewhere() {
    if (!this.running || this._quitting) return;
    this._quitting = true;
    this.stop();
    try { await this.boot.showMenu(); } catch (e) { console.error(e); }
    uiAlert('This world was closed from another browser, or with the server. It is saved.', { title: 'World closed', icon: 'save' });
  }

  async quitToMenu() {
    if (this._quitting) return;              // a second click while saving does nothing
    this._quitting = true;
    if (this.watching) {                     // (somebody else plays: the world goes on without this browser)
      this.stop();
      try { await this.boot.showMenu(); } catch (e) { console.error(e); }
      return;
    }
    try { this.ui.closeAll(); } catch (e) { console.error(e); }
    const note = h('div', { class: 'saving-note' }, h('i', { class: 'ri ri-seal' }), 'Saving the world...');
    document.body.appendChild(note);
    // the server answers once the save is on disk; never wait forever for it
    const saved = apiPost('quit', {}).then(() => true, () => false);
    const ok = await Promise.race([saved, new Promise((r) => setTimeout(() => r(null), 45000))]);
    if (ok === null) console.warn('quit: the server is taking unusually long to save; returning to the menu');
    this.stop();
    note.remove();
    try { await this.boot.showMenu(); } catch (e) { console.error(e); }
  }

  creatureMenu(e) { this.openWin(P.creatureWindow(this, e)); }

  _bindActions() {
    this.ui.creatureMenu = (e) => this.creatureMenu(e);
    const off = this.input.on('action', (a, e) => {
      if (!this.running || this.input.listening) return;
      if (this.travel && this.travel.active && a !== 'screenshot') return;      // on the road (travel.js)
      if (this.watching && a !== 'screenshot') return;                          // another browser plays
      const open = this.ui.isOpen();
      const top = this.ui.top();
      const toggle = (kind, fn) => { const w = this.ui.find(kind); if (w) { this.ui.close(w); return; } if (!open || (top && top.kind !== 'death')) fn(); };
      switch (a) {
        case 'inventory': if (top && top.kind !== 'inventory' && open) { this.ui.closeAll(); return; } toggle('inventory', () => this.openWin(new P.InventoryWindow(this))); break;
        case 'map': toggle('map', () => this.openMap()); break;
        case 'journal':
          // in creative mode J is the capsule key (it shares J with the journal by default)
          if (this.creative && e && (this.settings.controls.keys.capsule || []).includes(e.code)) break;
          toggle('journal', () => this.openJournal()); break;
        case 'creative': this.link.send({ t: 'creative', on: !this.creative }); break;
        case 'waypoint_show':
          if (open) break;
          if (!this.waypoint) { this.ui.notify('system', 'No waypoint yet: set one down first (it\'s in your pack).'); break; }
          this.waypointShow = !this.waypointShow;
          try { localStorage.setItem('waypoint_show', this.waypointShow ? '1' : '0'); } catch (e2) { /* private mode */ }
          this.ui.notify('system', this.waypointShow ? 'Waypoint marker shown.' : 'Waypoint marker hidden.');
          break;
        case 'waypoint_tp': if (!open) this.link.send({ t: 'waypoint', op: 'tp' }); break;
        case 'capsule': if (this.creative && !open) this._capsule(); break;
        case 'capsule_prev': case 'capsule_next':
          if (this.creative && this.capsules && this.capsules.length) {
            const n = this.capsules.length;
            this.capSel = ((this.capSel ?? n - 1) + (a === 'capsule_prev' ? -1 : 1) + n) % n;
            this.ui.updateCanister(this.capsules, this.creative, this.capSel);
          }
          break;
        case 'party': toggle('party', () => { this._wantParty = true; this.link.send({ t: 'party_view' }); }); break;
        case 'market': toggle('market', () => this.link.send({ t: 'market_open' })); break;
        case 'chat': if (!open) this.ui.openChat(e && e.code === 'Slash' ? '/' : ''); break;
        case 'inspect_npc': {
          const t = this.player.targetEnt || this._nearestLooked();
          if (t && t.last.type === 'npc') { this.link.send({ t: 'npc_inspect', id: t.id }); this.input.unlock(); }
          else this.ui.notify('system', 'Look at someone to inspect them.');
          break;
        }
        case 'thoughts': {
          // with a gun (or a prod) of the arsenal in hand, R reloads it instead
          const hw = this.player.heldItem();
          if (hw && hw.w && hw.w.st && hw.w.st.ammo && !open) { this.link.send({ t: 'reload' }); break; }
          const t = this.player.targetEnt || this._nearestLooked();
          if (t && t.last.type === 'npc') this.link.send({ t: 'npc_action', id: t.id, a: 'thoughts' });
          else this.ui.notify('system', 'Look at someone to read their thoughts.');
          break;
        }
        case 'admin': this.admin.toggle(); break;
        case 'debug': this.debug.toggle(); break;
        case 'npc_debug': this.debug.setNpcDebug(!this.debug.npcDebug); this.ui.notify('system', 'Full NPC debug ' + (this.debug.npcDebug ? 'on' : 'off')); break;
        case 'touch_zones': this.debug.setTouchZones(!this.debug.touchZones); this.ui.notify('system', 'Touch-zone highlight ' + (this.debug.touchZones ? 'on' : 'off')); break;
        case 'screenshot': this._screenshot(); break;
        case 'pause': {
          // one press of Escape does one thing: close the window on top, leave the admin view, or pause - never two
          const esc = !!(e && e.code === 'Escape');
          if (esc && this.input.escUsed) break;
          if (esc && top && top.kind === 'pause' && performance.now() - (this._pauseByLock || -1e9) < 400) { this.input.escUsed = true; break; }
          if (esc) this.input.escUsed = true;
          if (open) { const w = this.ui.top(); if (w && w.kind !== 'death') this.ui.close(w); else if (!w) this.ui.closeChat(); }
          else if (this.admin.active) this.admin.toggle();
          else this.openWin(P.pauseWindow(this));
          break;
        }
        default: break;
      }
    });
    const offLock = this.input.on('lock', (locked) => {
      if (locked) { this._lockedOnce = true; this.ui.clickToPlay(false); return; }
      if (!this.running || this.ui.isOpen() || this.admin.active || this.player.dead || this.input.listening) return;
      // before the first capture (the browser needs a click) show a hint instead of pausing
      if (!this._lockedOnce) { this.ui.clickToPlay(true); return; }
      // let go by the very Escape press that has just closed a window: back to the game, not the pause menu
      if (this.input.escapeEcho()) { this.input.lockSoon(); return; }
      this.input.escUsed = true;
      this._pauseByLock = performance.now();
      this.openWin(P.pauseWindow(this));
    });
    const offErr = this.input.on('lockerror', () => { if (this.running && !this.ui.isOpen() && !this.admin.active) this.ui.clickToPlay(true); });
    const offEsc = this.input.on('escape', () => {
      if (this.input.escUsed) return;               // (Escape in a text field: it closes that window and nothing else)
      this.input.escUsed = true;
      if (this.ui.isOpen()) { const w = this.ui.top(); if (w) this.ui.close(w); else if (!this.watching) this.ui.closeChat(); }
    });
    this._offs = [off, offLock, offErr, offEsc];
  }

  _nearestLooked() {
    // the NPC closest to the crosshair within 8 m
    let best = null;
    const cam = this.camera;
    const dir = new THREE.Vector3(0, 0, -1).applyQuaternion(cam.quaternion);
    for (const e of this.entities.map.values()) {
      if (!e.pos || e.last.type !== 'npc') continue;
      const s = e.last;
      // (held in a device of the Hollow: lying only in a berth or curled in a cradle - out cold in a frame, she still
      // stands, as entities.pick() reckons it)
      const hk = s.hold && s.hold.k;
      const lying = !s.disp && (hk ? hk === 'berth' || hk === 'cradle'
        : !!(s.dead || s.uncon || s.sleep || s.anim === 'faint' || s.anim === 'unconscious'));
      // aim at the chest - or, for someone lying down, at the body on the ground (a wider cone: it is longer)
      const v = new THREE.Vector3(e.pos[0] - cam.position.x, e.pos[1] + (lying ? 0.3 : 1.4) - cam.position.y, e.pos[2] - cam.position.z);
      const d = v.length();
      if (d > 8) continue;
      const a = v.normalize().dot(dir);
      if (a > (lying ? 0.86 : 0.93) && (!best || a > best[0])) best = [a, e];
    }
    return best ? best[1] : null;
  }

  _screenshot() {
    this.renderer.render(this.scene, this.camera);
    const url = this.canvas.toDataURL('image/png');
    const a = document.createElement('a');
    a.href = url; a.download = 'sentient-' + Date.now() + '.png'; a.click();
    this.ui.notify('system', 'Screenshot saved to your downloads.');
  }

  // ------------------------------------------------------------------ loop
  // the next picture.  Where there is time to spare, as soon as the screen wants one.  On a machine that has none, a picture that begins the moment the last one is
  // done leaves nothing else a turn: what the server says is taken in at a message or two a picture, and the world one sees falls a second, and then a minute, behind the
  // one that is there.  So there it waits a breath first, in which everything that has come is read (tests/test_link.py; net.js)
  // (only there, under twenty a second: the breath ends when the screen shows its next picture, so where one takes a little over the sixtieth of a second there is it made
  // thirty of what could be fifty - a few busy moments, and for a while everything went at half the pace)
  _next(t) {
    const gap = t - (this._cb || t); this._cb = t; this._slow = (this._slow || 0) * 0.9 + (gap > 50 ? 0.1 : 0);
    if (this._slow > 0.25) setTimeout(() => requestAnimationFrame(this._frame), 2); else requestAnimationFrame(this._frame);
  }

  _frame(t) {
    if (!this.running) return;
    const t0 = performance.now();
    this._next(t);
    // (a limit is seldom a whole share of what the screen shows: 60 on one of 144 a second, counted from the last picture, was every third - 48.  So each is due so long after
    // the one before it was due, not after it was drawn, and on average it is what was asked for)
    const maxFps = this.settings.graphics.max_fps || 0;
    if (maxFps) { const gap = 1000 / maxFps, due = this._due || 0; if (t - this.last < gap - 1 && t < due - 1) return; this._due = Math.min(t, t - due < gap ? due : t) + gap; }
    const dt = Math.min(0.1, (t - this.last) / 1000);
    this.last = t;
    this.fps = this.fps ? this.fps * 0.95 + (1 / Math.max(dt, 1e-3)) * 0.05 : 60;
    const p = this.player;
    this.world.setCenter(this.admin.active ? this.admin.focus.x : p.pos[0], this.admin.active ? this.admin.focus.z : p.pos[2]);
    this.world.update();
    this.player.update(dt);
    // the camera drawn: the overseer's (F6) while in that view or flying between it and your eyes, else your own
    if (this.admin.camOn) this.admin.update(dt);
    const view = this.admin.camOn ? this.admin.camera : this.camera;
    this.far.update(dt, view.position);
    this.env.update(dt, view.position);
    this.entities.update(dt, view);
    this.arsenal.update(dt);
    this._chains(dt);
    if (this.displays) this.displays.update(dt);     // (after the people are posed: the cuffs follow their joints)
    if (this.breeders) this.breeders.update(dt);     // (the frame's accent and the canister's lid follow the machine)
    if (this.androids) this.androids.update(dt, view);
    if (this.hollow) this.hollow.update(dt, view);   // (after the people: tethers, tubes and sleeves follow their joints)
    this._waypointMarker();
    if (this.beacon) this.beacon.update(dt);
    this.debug.update(dt);
    this.ui.tick();
    this._closeGoneNpcMenu();
    this.ui.updateCompass(p.yaw);
    this._targetText();
    document.getElementById('underwater').style.opacity = this.underwater ? '1' : '0';
    this.entities.aside(view);                           // (whoever is well out of the picture)
    try { this.renderer.render(this.scene, view); } finally { this.entities.aside(null); }
    this.behind.look(view);                              // (the picture's depth is still there: who could not be seen in it?)
    this.player.renderViewmodel(this.renderer);          // (nothing while the arm is out of sight: player.js)
    keepPrograms(this.renderer);
    this.input.endFrame();
    this.entities.frameTook(performance.now() - t0);
  }

  // collar chains: the one in your hand runs from your hand to their collar; one nobody holds hangs from the collar
  // and trails along the ground behind them (see chain.js for the physics)
  _chains(dt) {
    this.chains = this.chains || new Map();
    const want = new Map();
    for (const e of this.entities.map.values()) {
      if (e.last && e.last.collar && !e.last.disp && e.model && e.model.collarPoint && !(e.dist > 48)) want.set(e.id, e);
    }
    for (const [id, c] of this.chains) if (!want.has(id)) { c.dispose(); this.chains.delete(id); this._hookMesh(id, null); }
    const b = this._chainB || (this._chainB = new THREE.Vector3());
    const a = this._chainA || (this._chainA = new THREE.Vector3());
    for (const [id, e] of want) {
      let c = this.chains.get(id);
      // the leash is measured body to body; the chain itself runs from the hand (half a metre out in front) to the
      // ring at the front of the collar - so it is that much shorter, and goes taut just as the leash does
      if (!c) { c = new Chain(this.scene, this.world, Math.max(1.5, ((this.leash && this.leash.len) || 4.2) - 0.75), 34, this.audio); this.chains.set(id, c); }
      if (!e.model.collarPoint(b)) continue;
      const hk = e.last.hook;
      this._hookMesh(id, hk);
      const full = (this.leash && this.leash.len) || 4.2;
      c.setLength(Math.max(1.5, hk ? full - 0.25 : full - 0.75));
      if (hk) {
        a.set(hk[0], hk[1], hk[2]);              // fixed to its hook on the wall
        c.update(dt, a, b);
      } else if (this.leash && this.leash.id === id && !this.player.dead) {
        if (this.admin.camOn) {
          const p = this.player;
          a.set(p.pos[0] - Math.sin(p.yaw) * 0.35 + Math.cos(p.yaw) * 0.25, p.pos[1] + 1.05, p.pos[2] - Math.cos(p.yaw) * 0.35 - Math.sin(p.yaw) * 0.25);
        } else {
          this.camera.updateMatrixWorld();
          a.set(0.27, -0.3, -0.5);
          this.camera.localToWorld(a);       // in your hand, where the viewmodel's hand is
        }
        c.update(dt, a, b);
      } else c.update(dt, null, b);
    }
  }

  // the waypoint's marker: a pillar of light from the stone up into the sky and a glowing diamond over it with the
  // distance, both drawn through everything in between so it can always be found (O shows or hides it)
  _waypointMarker() {
    if (this.waypointShow === undefined) {
      try { this.waypointShow = localStorage.getItem('waypoint_show') !== '0'; } catch (e) { this.waypointShow = true; }
    }
    const wp = this.waypoint;
    const on = !!(wp && this.waypointShow && !this.admin.camOn);
    if (!this._wpm) {
      if (!on) return;
      const grp = new THREE.Group();
      const beamMat = new THREE.MeshBasicMaterial({ color: 0x6ab8ff, transparent: true, opacity: 0.28, depthTest: false, depthWrite: false, blending: THREE.AdditiveBlending });
      const beam = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.12, 80, 8, 1, true), beamMat);
      beam.position.y = 40.5;
      beam.renderOrder = 998;
      const c = document.createElement('canvas'); c.width = c.height = 64;
      const x = c.getContext('2d');
      x.translate(32, 32); x.rotate(Math.PI / 4);
      x.fillStyle = 'rgba(120,200,255,0.95)'; x.fillRect(-16, -16, 32, 32);
      x.strokeStyle = 'rgba(255,255,255,0.95)'; x.lineWidth = 4; x.strokeRect(-16, -16, 32, 32);
      const tex = new THREE.CanvasTexture(c);
      const icon = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, depthTest: false, depthWrite: false, transparent: true }));
      icon.renderOrder = 999;
      grp.add(beam, icon);
      this.scene.add(grp);
      const label = h('div', { class: 'wp-label' });         // (a small plate edged in the waypoint's blue: style.css)
      document.body.appendChild(label);
      this._wpm = { grp, beam, icon, label, tex };
    }
    const m = this._wpm;
    m.grp.visible = on;
    m.label.style.display = 'none';
    if (!on) return;
    const cam = this.camera;
    m.grp.position.set(wp[0] + 0.5, wp[1] + 1, wp[2] + 0.5);
    const d = Math.hypot(wp[0] + 0.5 - cam.position.x, wp[1] + 1 - cam.position.y, wp[2] + 0.5 - cam.position.z);
    const hy = 1.2 + Math.min(6, d * 0.04);
    m.icon.position.y = hy;
    const sc = Math.max(0.5, d * 0.045);                     // about the same size on screen, near or far
    m.icon.scale.set(sc, sc, 1);
    m.beam.material.opacity = Math.min(0.32, 0.08 + d * 0.004);
    const v = new THREE.Vector3(wp[0] + 0.5, wp[1] + 1 + hy, wp[2] + 0.5).project(cam);
    if (v.z < 1 && Math.abs(v.x) < 1.05 && Math.abs(v.y) < 1.05) {
      m.label.style.display = '';
      m.label.style.left = ((v.x + 1) / 2 * window.innerWidth) + 'px';
      m.label.style.top = ((1 - v.y) / 2 * window.innerHeight - 14) + 'px';
      m.label.textContent = 'Waypoint ' + Math.round(d) + ' m';
    }
  }

  // the hook a chain is fixed to: a steel plate on the block's face with a ring standing out from it
  _hookMesh(id, hk) {
    this.hooks = this.hooks || new Map();
    const cur = this.hooks.get(id);
    const key = hk ? hk.join(',') : null;
    if (cur && cur.key === key) return;
    if (cur) { this.scene.remove(cur.grp); cur.grp.traverse((o) => { if (o.geometry) o.geometry.dispose(); if (o.material) o.material.dispose(); }); this.hooks.delete(id); }
    if (!hk) return;
    const N = [[0, -1, 0], [0, 1, 0], [0, 0, -1], [0, 0, 1], [-1, 0, 0], [1, 0, 0]][hk[3]] || [0, 0, -1];
    const n = new THREE.Vector3(N[0], N[1], N[2]);
    const mat = new THREE.MeshPhongMaterial({ color: 0x7b8088, specular: 0xe6e9f0, shininess: 70, emissive: 0x16181c });
    const grp = new THREE.Group();
    const plate = new THREE.Mesh(new THREE.BoxGeometry(0.24, 0.24, 0.05), mat);
    plate.position.z = 0.025;
    const boss = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.06, 0.08), mat);
    boss.position.z = 0.07;
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.065, 0.016, 6, 14), mat);
    ring.rotation.y = Math.PI / 2;              // the ring stands out from the wall
    ring.position.z = 0.12;
    for (const bolt of [[-0.08, -0.08], [0.08, -0.08], [-0.08, 0.08], [0.08, 0.08]]) {
      const bm = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.03, 0.02), mat);
      bm.position.set(bolt[0], bolt[1], 0.055);
      grp.add(bm);
    }
    grp.add(plate, boss, ring);
    // on the block's face: the group's +z points out of the block
    grp.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), n);
    grp.position.set(hk[4] + 0.5 + N[0] * 0.5, hk[5] + 0.5 + N[1] * 0.5, hk[6] + 0.5 + N[2] * 0.5);
    this.scene.add(grp);
    this.hooks.set(id, { grp, key });
  }

  // which person's chain is hooked to the block at (x, y, z), if any
  hookOn(x, y, z) {
    for (const e of this.entities.map.values()) {
      const hk = e.last && e.last.hook;
      if (hk && hk[4] === x && hk[5] === y && hk[6] === z) return e.id;
    }
    return null;
  }

  // the collar chain at its end: walking on away from them means dragging them - slower the harder they pull back -
  // and at the end of the slack, no further.  {ux, uz: away from them, k: share of the outward speed it takes}
  leashPull(pos) {
    if (!this.leash) return null;
    const e = this.entities.map.get(this.leash.id);
    if (!e || !e.pos || !e.last) return null;
    const dx = pos[0] - e.pos[0], dz = pos[2] - e.pos[2];
    const d = Math.hypot(dx, dz);
    const over = d - this.leash.len;
    if (over <= 0 || d < 1e-3) return null;
    const res = e.last.leash ?? 0.3;
    const k = over > 1.3 ? 1 : Math.min(1, (over / 1.3) * (0.3 + res * 0.65));
    return { ux: dx / d, uz: dz / d, k };
  }

  // a conversation window whose person has died, vanished (caught, gone out of range) or walked off: it closes
  _closeGoneNpcMenu() {
    const w = this.ui.find('npc');
    if (!w || !w.obj) return;
    const e = this.entities.map.get(w.obj.id);
    const gone = !e || !e.last || e.last.dead || (e.pos && Math.hypot(e.pos[0] - this.player.pos[0], e.pos[2] - this.player.pos[2]) > 14);
    if (gone) { this._npcGoneT = (this._npcGoneT || 0) + 1; if (this._npcGoneT > 20) { this._npcGoneT = 0; this.ui.close(w); } } else this._npcGoneT = 0;
  }

  // what you are looking at: its name on the message line, the corner marks round it (ui.js setTarget, setBrackets)
  _targetText() {
    const p = this.player, ui = this.ui;
    const e = p.targetEnt;
    if (e && e.last) {
      const s = e.last;
      if (s.type === 'npc') ui.setTarget(s.name, (s.act || '') + (s.dead ? ' (dead)' : s.uncon ? ' (unconscious)' : ''), 'npc');
      else if (s.type === 'creature') ui.setTarget(s.name || titleCase(s.sp), s.dead ? 'dead' : s.hostile ? 'hostile' : '', s.hostile ? 'hostile' : 'npc');
      else ui.setTarget('', '', '');
      ui.setBrackets(s.type === 'npc' || s.type === 'creature' ? this._entBox(e) : null, s.hostile ? 'hostile' : 'npc');
      return;
    }
    // blocks and things on the ground are not labelled under the crosshair - but for the furnishings one can use: what they are for.
    // Whatever one can use has the marks round it (player.js marked); a plain block has its thin black outline, never both
    const t = p.target, b = t && t.id && this.reg.blocks[t.id], w = b && b.use && USE_WORDS[b.use];
    const works = b && String(b.name).startsWith('plant_') && this.androids ? this.androids.pointed(b, t) : null;
    if (works) ui.setTarget(works[0], works[1], '');
    else if (w) ui.setTarget(kitName(this.reg, b, t.meta), p.crouch && w[1] ? w[1] : w[0], '');
    else ui.setTarget('', '', '');
    ui.setBrackets(t && p.marked ? this._blockBox(t) : null, '');
  }

  // where somebody is on the screen: a box round them as they stand - or lie
  _entBox(e) {
    const s = e.last, o = e.obj && e.obj.position;
    if (!o || !e.obj.visible) return null;
    const app = this.entities.apps.get(e.id) || {};
    const tall = s.type === 'npc' ? (app.h || 1.7) : Math.max(0.25, (s.h || 0.9) * (s.size || 1)), wide = s.type === 'npc' ? 0.34 : Math.max(0.2, (s.w || 0.7) * (s.size || 1) * 0.6);
    const low = s.dead || s.uncon || s.sleep || (s.pose && /lie|lying|sleep|down/.test(String(s.pose)));
    const r = low ? Math.max(wide, tall * 0.42) : wide, up = low ? Math.max(0.35, wide) : tall + 0.06;
    return this._boxOn(o.x - r, o.y, o.z - r, o.x + r, o.y + up, o.z + r);
  }

  // ... and a block, as large as it is - all of it, where it is one thing in two cells
  _blockBox(t) {
    let b = null;
    const add = (dx, dy, dz, id, meta) => { for (const q of this.world.shapeBoxes(t.x + dx, t.y + dy, t.z + dz, id, meta)) { const r = [q[0] + dx, q[1] + dy, q[2] + dz, q[3] + dx, q[4] + dy, q[5] + dz]; b = b ? [0, 1, 2, 3, 4, 5].map((i) => (i < 3 ? Math.min(b[i], r[i]) : Math.max(b[i], r[i]))) : r; } };
    try {
      const m = t.meta || 0, D = this.reg.blocks[t.id], d = D.shape === 'door' ? [0, m & 16 ? -1 : 1, 0] : D.shape === 'bed' ? [DIRS[m & 3][0] * (m & 4 ? -1 : 1), 0, DIRS[m & 3][1] * (m & 4 ? -1 : 1)] : null;
      add(0, 0, 0, t.id, m);
      if (d) { const id = this.world.get(t.x + d[0], t.y + d[1], t.z + d[2]); if (id === t.id) add(d[0], d[1], d[2], id, this.world.getMeta(t.x + d[0], t.y + d[1], t.z + d[2])); }
    } catch (err) { b = b || null; }
    if (!b) b = [0, 0, 0, 1, 1, 1];
    return this._boxOn(t.x + b[0], t.y + b[1], t.z + b[2], t.x + b[3], t.y + b[4], t.z + b[5]);
  }

  // a box in the world as a rectangle on the screen, or null where it is behind you; never smaller than its marks, and
  // kept within the picture
  _boxOn(x0, y0, z0, x1, y1, z1) {
    const cam = this.camera, W = window.innerWidth, H = window.innerHeight, v = this._bv || (this._bv = new THREE.Vector3());
    let l = Infinity, t = Infinity, r = -Infinity, b = -Infinity;
    for (let i = 0; i < 8; i++) {
      v.set(i & 1 ? x1 : x0, i & 2 ? y1 : y0, i & 4 ? z1 : z0).applyMatrix4(cam.matrixWorldInverse);
      if (v.z > -0.08) v.z = -0.08;                      // (a corner beside or behind the eye: at its edge)
      v.applyMatrix4(cam.projectionMatrix);
      const x = (v.x + 1) / 2 * W, y = (1 - v.y) / 2 * H;
      l = Math.min(l, x); r = Math.max(r, x); t = Math.min(t, y); b = Math.max(b, y);
    }
    if (!isFinite(l + r + t + b) || r < 0 || b < 0 || l > W || t > H) return null;
    const cx = (l + r) / 2, cy = (t + b) / 2, hw = Math.max(20, (r - l) / 2 + 5), hh = Math.max(20, (b - t) / 2 + 5);
    return [Math.max(6, cx - hw), Math.max(6, cy - hh), Math.min(W - 6, cx + hw), Math.min(H - 6, cy + hh)];
  }
}

function boot_ui(game) {
  const ui = new UI(game);
  ui.init();
  return ui;
}
