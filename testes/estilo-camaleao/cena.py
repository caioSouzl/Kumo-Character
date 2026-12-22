import bpy,math,mathutils
def rig(): return [o for o in bpy.data.objects if o.type=="ARMATURE"][0]
def cena(w=420,h=560,az=25,dist=5.2,alvo=(-.05,.12,.95),lens=50,el=8):
    sc=bpy.context.scene
    for o in list(bpy.data.objects):
        if o.type in("LIGHT","CAMERA"): bpy.data.objects.remove(o)
    for e in("BLENDER_EEVEE","BLENDER_EEVEE_NEXT"):
        try: sc.render.engine=e;break
        except: pass
    sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100
    try: sc.eevee.taa_render_samples=8
    except: pass
    sc.view_settings.view_transform="Standard"
    wd=bpy.data.worlds.new("w");sc.world=wd;wd.use_nodes=True
    bg=[n for n in wd.node_tree.nodes if n.type=="BACKGROUND"]
    if bg: bg[0].inputs[0].default_value=(.75,.8,.86,1);bg[0].inputs[1].default_value=.9
    l=bpy.data.objects.new("sol",bpy.data.lights.new("sol","SUN"));l.data.energy=2.2;l.rotation_euler=(.8,.2,-.5);sc.collection.objects.link(l)
    bpy.ops.mesh.primitive_plane_add(size=30);bpy.context.object.name="chao"
    c=bpy.data.objects.new("cam",bpy.data.cameras.new("cam"));sc.collection.objects.link(c);sc.camera=c;c.data.lens=lens
    a=mathutils.Vector(alvo);z=math.radians(az);e=math.radians(el)
    c.location=a+mathutils.Vector((dist*math.sin(z)*math.cos(e),-dist*math.cos(z)*math.cos(e),dist*math.sin(e)))
    c.rotation_euler=(a-c.location).to_track_quat("-Z","Y").to_euler()
    return c
