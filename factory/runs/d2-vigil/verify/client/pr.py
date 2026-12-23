import _mods,tempfile,sys,json
W=sys.argv[1];t=tempfile.mkdtemp()
three,key=_mods.draft(W,t,W+'/web/js/hollow/kind_vigil.js',W+'/web/js/hollow/pose_vigil.js')
print(json.dumps(_mods.run(t,three,'sketch.mjs',{"key":key,"all":True,"occ":0,"clothes":_mods.clothes(W)}),indent=0))
