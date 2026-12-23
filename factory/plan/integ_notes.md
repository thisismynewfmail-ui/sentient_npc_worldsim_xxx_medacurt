# integration notes (scratch)

## from LAYOUT
- decks ints 0..3 everywhere (adopted)
- dev spec v2: id "kind:n", kind, deck, a, f, slots, stand, room (+hall same value), sc, fp, path/walk/wheel/hub/hang/gates
- tile v1 shape {"type":"hdev","kind","dev","v":1,"f","occ":[None]*slots,"pw":1.0,"st":{},"cfg":{}}
- hollow_socket block + hpart tile {"type":"hpart","dev":"<hid>:kind:n"}; plan consoles [{cell,dev,stand}]
- 8.5 block shapes/light (layout) vs econ R1 block col (differ widely)
- 8.3 table: somnarium 1/2/3 (labor+1), cap 2/4/5  vs ECON R8 2/3/5 (labor +1)
- layout room names: hub, tally_room, shelf_n/shelf_s, bell_well, lavage_lane, paddock, atelier, flight_works, landing_d1..3, sanguine, mill_gallery, warm_gallery, lower_ward, root_hall, recovery, cognition_vault, choir_crown, coil_hall, mill_hall, galley_hall, well_hall, night_ward, wright_studio, atelier_hands, racks, deep_rock, loom_hall, keepers_hall, mending_hall, quarters_d3
- ECON hall keys: intake_hub, count_room, shelf_wards, bell_well, intake_lane, paddock, atelier_faces, flight_works, breath_hall, sanguine_hall, mill_gallery, warm_gallery, lower_ward, root_hall, recovery_wing, column_mid, choir_crown, coil_hall, mill_hall, galley_hall, well_hall, gut_hall, night_ward, wrights_studio, atelier_hands, stations, long_throat, column_landing, racks, deep_rock, loom_hall, mending_hall
- plan message 20.6: {t:'hollow',kind:'plan',hive,gen:2,rot,ext,surf,decks:[{id,y0,y1}],wells:[{id,box,decks}],portals:[{id,box,a,b}],halls:[{id,name,deck,box}],runs:[{id,type,deck,r,pts}],stations:[{dev,run,s}]}
- tubes kinds -> type: spine/branches/chute trachea, ganglion nerve, line shaft shaft, sap, water, heat, conduit power, speaking speak, optic, haem, ichor, plasma
- tanks kinds: cistern, sap, haem bank, gel crop, serum rack, resin store
- R-8 econ names build_hive_v2; layout build_hive2
- econ 4.5 "hive_gen_v1.py" -> layout: hive_gen.py IS v1

## from ECON
- resources: stored lines sap,pneuma,water(units),charge,brine; inst torque,rhythm,flow,temper,nerve[d],calm[d],heat[d],light(per vigil st.lt),mainspring (st.wind)
- stocks: haem, clotsilk, ichor, serum, towndust, bloom, salt, resin, designs, gel, food, plates, silk, lumen(hive["lumen"]), crowns, gems, geodes, tools, medicine, faces, reach
- items named: haem_flask, clot_silk, ichor_vial, serum_vial, bloom_flask, salt, hush_resin, design_slate, hollow_gel, chitin_plate, neural_silk, lumen_cell, thrall_crown, voice_reed, mimic_reel, hive_band, 'Gel of <town>'
- effect keys: stop, jam, line_zero:<line>:<h>, stock_spoil:<res>:<n>, stale:<what>, lockout:<h>, false_sum, nerve_zero:<d>:<h>, break
- med new: tone, hb, plt, titre, dose, mob, grade, band, calls (+v1 plasma, strain, hoarse, hush); ah.eye, ah.ns
- chores R6: repair regrow restart unjam collect crown spark brine turn scrape refill elute cut tonic grow apply install resin tools carry water bowl crank keep meet free_capsule goods answer wake (+breathe mentioned in 6.5 not in table)
- R-8 test "build_hive_v2"
- somnarium 2/3/5
