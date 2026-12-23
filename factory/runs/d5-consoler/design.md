# The Consoler: design (WP-D5.2)

The hive measured that fear spoils its work, and grew somebody. It does not know what it copied. The horror of this one is
that it is gentle, that it is wrong, and that it works.

## 1. The machine as one organism

Seen from the hall: a dark niche of bone, two seats wide, and in the left seat a figure of clouded amber that glows from the
inside like a lamp in fog. It has no face. The right seat is empty or holds her. Between the two seats one very long hand.

**Silhouette.** A pointed bone arch (chitin plates overlapping like the edge of a shell, asymmetric, one side broken and
regrown thicker) over a low long bench; under it the pale upright ovoid of a head on a slack slender neck, tilted toward the
free seat; the long diagonal of the near arm, shoulder to her wrist. At 40 blocks: an amber upright drop with one light line
reaching out of it.

**Spine.** One vertebral column carries all of it: it rises out of the wall under the bench, runs along the bench's back as
its back-rest (vertebrae the size of fists), climbs INSIDE the effigy (seen through the resin as a dark ladder), and ends in
the reed-crown behind its neck. Bench, effigy and voice are one animal that grew out of the wall.

**Joined by** rootFlare (bench feet into the floor), ribs of the bench back into the wall, webbing between arch and bench
back, tendonWrap round the throat of the effigy where the reeds root, boneKnots at the seat edge. Wear: her seat is
polished by many; the cuff cord is mended with a paler splice.

**Moving parts (every one shows a true state):**

| part | moves | true state |
|---|---|---|
| amber light inside the torso and head | swells with its breath, runs brighter when it hums | `st.hum`, held or empty |
| veins in the resin | crawl slowly outward to the near arm while the hand rests | `st.hand` |
| near arm: shoulder, elbow, wrist, 6 fingers x 3 joints (skinned bone) | reaches to her left wrist by two-bone IK; the fingers come down one after the other; lifts 0.25 m and waits, fingers open | `st.hand` |
| far arm | lies in its own lap as hers does, a copy, one beat late | - (it is grown still) |
| head | tilts and turns to her over 4 s; when empty it hangs forward, facing the hall | occupied |
| seven glass reeds behind the throat | glow in turn, the running phrase of the hum; all brighter with a kept voice; a violet run at each new phrase | `st.hum`, `st.vc`, `st.ph` |
| cuff and cord | a loose ring of bone round her right wrist, a slack cord to the bench: never tight | occupied |
| chest | breathes 0.2 Hz, 1.5 %, and slows to hers when she leans | hold mode |

## 2. The procedure as a causal chain

1. A Keeper seats her (`put`), the bone cuff closes loosely on her right wrist. Nothing else holds her.
2. It turns its head to her: 4 s. The reeds wake (`hum` rises from 0.1).
3. 6 s: the long hand comes down over the back of her left hand. Warm. (`hand` 1; event `hand`.)
4. It searches the voices the hive has kept. If one belongs to somebody she loves (a daughter, sister, friend whose voice the
   Echo Cistern holds) and the hive has a reed of it, the hum changes: `vc` 1, event `voice`. She knows it. That is grief, a
   memory, and a piece of news: *she is here somewhere* (a `kin` rumour the ward can carry).
5. Warmth, hum and hand lower her fear 0.15 and stress 0.1 a game hour. Under the hum lies the ward call, very quiet: hush
   0.02 and the call pattern 0.02 a game hour. That is what the hive wants beside the calm.
6. She pulls away (`turn`): it lets go at once, lifts the hand and waits, 10 s, and tries again. It never grips. While she
   turns away it gives half the comfort and three tenths of the hush.
7. At fear under 0.25, or after 2 game hours, she goes on to where she was going. The reeds sink. The seat is still warm.

Occupied, it adds 0.05 to its deck's `calm`.

**Closed form (one function for tick, bg, exposure, exit):** `comfort = base(1.0) - 0.35 silent - 0.25 lifted + 0.25 song`,
`x (1 - 0.5 turn)`; `hush = 0.02 x under x (0.5 plain) x (0 if silent or song) x (1 - 0.7 turn)`; `calls` the same but 0 when
plain (a plain hum has no call under it). Multiplied by the time the machine really ran.

## 3. Verbs

| verb | class | what it does | the clue |
|---|---|---|---|
| `plain` | care | the kept voice and the call under it are gone: a plain hum; hush halved, nothing learnt | reeds lose the violet run |
| `silence` | care | no hum: no hush; less comfort | reeds dark, amber low |
| `lift` | care | its hand stays off hers; less comfort, no touch | the hand hovers |
| dial `under` | care | how loud the call lies under the hum (1 -> 0), one way | lamp row on the panel |
| `song` | care, align lock on seven reeds | the player tunes the reeds to a real song of her town. The machine sings it without understanding: more comfort, no hush, no call, and hope. The hive's own comforter becomes hers | reeds glow gold, not violet |
| `speak` | care | the fixed phrases, through it: help, hold, name, look | the reeds flare once |
| `free` | release | opens the cuff | cuff open |
| `reed` | loot | the kept voice: voice_reed 1 | a gap in the crown, vc 0 |
| `pith` | sabotage | packs its throat: the hum stops (jam) until a Wright clears it | reeds dark, fault lamp |
| `collar` | sabotage, match lock (sigil passes it) | turns the throat collar: the hive's orders do not find this seat for 2 h (lockout) | collar askew on the panel |
| `ov_open`, `ov_push` | sabotage | the framework's overload | |

Each easing first lowers her session's end to the finish the hive would have had (F4). After she has left, the hive's own
service (chore `attune`, unseen after 3 h) sets all of it back.

## 4. Her mind

Modes and three voices each (a proud one, a frightened one, one who thinks):

- **rigid** [endure]: "I'm not leaning on that." / "Is it breathing? Tell me it isn't breathing." / "It hums before it moves. First the hum, then the hand."
- **turn** [resist]: "Keep your hand. I've a hand of my own." / "Don't. Don't be kind to me." / "It lets go when I pull. Every time. Why does it let go?"
- **lean** [calm]: "Only a minute. Don't you dare tell anyone." / "It's warm. I'm so tired of cold." / "I know what it is. I know exactly what it is. Move over."
- **weep** [despair]: "She used to hum that at the wash-tub." / "Why did you have to make it gentle?" / "I'd rather it shouted."
- **listen** [listen]: "That's a real tune. Somebody taught it that." / "Again. Do the low part again." / "It breathes in the wrong places. She never did."
- **ask** [talk]: "What do they call you, then?" / "Does anyone sit with you?" / "Who did you take that voice from?"

Will flag `turn` from mode turn: strongest in the proud and stubborn, dulled by hush. Mode scores: lean grows with fear and
tiredness and shrinks with stubbornness; every time she has been fooled by the voice, turn grows (cm.fooled) until she is
used to it.

Feelings: warmth against shame. Leaning brings relief AND shame at the relief; turning brings pride AND cold.

## 5. Scenes that must happen by themselves

1. **The mother's voice.** The Cistern keeps a mother's voice on day two. On day four her daughter is seated here in fright.
   The effigy hums; she knows it in one bar. Grief - and by the evening the ward knows that Anna is alive on this deck.
2. **The proud one.** She sits turned to the wall for two hours with its hand in the air beside her. The hive notes a session
   that gave half. It seats her again; she turns again.
3. **The leaner.** Frantic at the frame, brought here; in half an hour she leans, asleep almost, hating it; and goes back to
   the frame calmer. That is the point, and she says so.
4. **The song.** The player tunes the reeds to a mill song of her town. The hive's Consoler sings a captives' song all night,
   hush goes nowhere, and the Cantor cannot see why this alcove's women no longer answer the bells.
5. **Two seats in a row.** A donor waits here before her turn. She asks the effigy what the machine is like. It hums.

## 6. Open questions, answered

- *Whose voice, exactly?* Only a woman in her own `rel`/family (kin, or liked over 0.45) whose record says her voice is kept
  (`med.voice` / `taken.voice`), or the loved one a lure names. No such woman: the plain hum of the hive.
- *Is the reed a stock?* Yes: one unit of `voices`, drawn from the bank into the throat when a voice is needed, a real item
  in the tray; the economy counts it. Looted: no voice until the bank has another and six game hours have passed.
- *Does the cuff grip?* No. It is loose, on the right wrist, on a slack cord. The hand never closes.
- *What if the player silences it while she leans?* She stirs, looks at it: event `still`.
- *Which pattern does it teach?* `calls["ward"]`: the bell that means "back to your niche" (told to the Carillon's builder).
- *No mind out of the world:* `turn` is 0.2 there; the hush moves, fear is not modelled.
