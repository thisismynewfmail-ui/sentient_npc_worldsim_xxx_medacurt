"""client.md's new text: 'names in `file.js`' - do the exports it credits to a file live there?"""
import re, os
src={f:open('web/js/hollow/'+f,encoding='utf-8').read() for f in os.listdir('web/js/hollow') if f.endswith('.js')}
src['person.js']=open('web/js/person.js',encoding='utf-8').read(); src['textures.js']=open('web/js/textures.js',encoding='utf-8').read(); src['entities.js']=open('web/js/entities.js',encoding='utf-8').read(); src['game.js']=open('web/js/game.js',encoding='utf-8').read(); src['chain.js']=open('web/js/chain.js',encoding='utf-8').read()
want={'poses.js':'registerPose HOLD_KINDS MODES SEATS KICKS holdPose holdGroup holdLying holdSpeed holdSpeedTo gaze face stand seat seatLow arms restArms breathe floorSit lieBack recline walkLegs flinch kickEnv ECHO_SEAT'.split(),
'standins.js':'parseLook lookOfApp'.split(),
'index.js':'kindDef crowdDraws crowdRadius holdExtras carriedFrame crownOf serviceTarget kick kickAt tileLooks tileGeom'.split(),
'devices.js':'kindMeta kindDef pickDevice haloOf'.split(),
'kinds_common.js':'TIERS TIER_LOD TIER_BUDGET stubKind glowStep glowTo pulseStep collect'.split(),
'biomech.js':'xf box cyl sph torus lathe tube merge num c01 toward setHex rawCol hexCol seeded hashKey sweep tubeGrid vertebra vertebralArch spineColumn ribBand ribCage ribArch longBone spar conduit collarAt ribTube cable cableBundle rootFlare tendonWrap boneClamp boneKnot knuckles spinePiston ribBellows piston bellowsGeo flask vessel ringTube lamp sac gland webbing carapace plates plateX iris tendril tendrilBundle glyphBand filaments coral horn capsule seatGeo SEAT_DEFS mergeX frames frameAt pathLength latheX pathArc pathHelix pathCatenary ringPoints around armChain seatRow flexTubes ribbonStrips spanMatrix ik2'.split(),
'bmat.js':'makeUniforms makeMaterials shaderMaterial APPLY deviceTextures SURF stepTone stepSheen SURF_STEP stepLamp PROGRAM_FORMS warmScene FLUIDS CONDUITS setWord'.split(),
'anchors.js':'TAU HIVE_GLOW DIRS GEM GEODE PANES GLAND_C HALO_C LOOM_BASES PIPES WHEEL_R COCOON CHRYS BELL ARCH VINE GLYPHS glyphOf glyphZones'.split(),
'widgets.js':'makeWidget orderGlyphs'.split(),'devpanel.js':'devicePanel DevicePanel freePanel doingWords KIND_WORDS MODE_WORDS'.split(),
'panel_math.js':'dialRange dialTake timingGlow GLYPHS cleanCos presetName FUNCS'.split(),'textures.js':['bioLayers']}
for f,ns in want.items():
    s=src[f]; bad=[n for n in ns if not re.search(r'(?:export\s+(?:const|let|function|class)\s+|export\s*\{[^}]*\b|^\s+(?:async\s+)?|const\s+|function\s+|class\s+|[,{]\s*)%s\b'%re.escape(n), s, re.M)]
    exp=[n for n in ns if not re.search(r'export\s+(?:const|let|function|class)\s+%s\b|export\s*\{[^}]*\b%s\b'%(re.escape(n),re.escape(n)), s) ]
    print('%-16s %d names; missing: %s; there but not exported: %s'%(f,len(ns),bad,exp))
