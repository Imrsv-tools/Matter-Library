"""Disposable probe: one dressed character in three skins and a strand hair shader (Cycles).

  $MATTER_BLENDER -b --factory-startup -P probe.py -- <character.usdc> <MatterLibrary dir> <out dir> <variant> [reference tiles dir]

variant: today      the article's maps as bound now (one square picture on a six-tile body, no uv_scale)
         clean      the tone alone, no picture; pores at true size, scaled per tile
         reference  six per-tile colour pictures (local only), pores as clean
"""
import bpy, sys, math, numpy as np
from mathutils import Vector
char, lib, out, variant, *rest = sys.argv[sys.argv.index("--")+1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.usd_import(filepath=char, import_materials=True)
S=bpy.context.scene; S.render.engine='CYCLES'
p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.refresh_devices()
for d in p.devices: d.use = d.type=='OPTIX'
S.cycles.device='GPU'; S.cycles.samples=160; S.cycles.use_denoising=True
S.view_settings.view_transform='AgX'
tex=lib+'/textures/'; fit=tex+'fit/makehuman/skin/'; tis=tex+'base/biological/tissue/'
def new(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; m.node_tree.nodes.clear(); t=m.node_tree
    o=t.nodes.new('ShaderNodeOutputMaterial'); return m,t,o
def img(t,f,vec,srgb=False,ext='REPEAT'):
    n=t.nodes.new('ShaderNodeTexImage'); n.image=bpy.data.images.load(f,check_existing=True)
    n.image.colorspace_settings.name='sRGB' if srgb else 'Non-Color'; n.extension=ext
    t.links.new(vec,n.inputs['Vector']); return n.outputs['Color']
UNIT={0:.489,1:1.149,2:.868,3:.414,4:1.141,5:.049}
def skin(tile):  # UNIT: metres of skin one map unit covers, per tile
    m,t,o=new(f'skin_{variant}_{tile}'); L=t.links.new; N=t.nodes.new
    b=N('ShaderNodeBsdfPrincipled'); L(b.outputs[0],o.inputs[0])
    uv=N('ShaderNodeUVMap').outputs[0]
    mp=N('ShaderNodeMapping'); L(uv,mp.inputs['Vector'])
    k=1.0 if variant=='today' else UNIT[tile]/0.01
    mp.inputs['Scale'].default_value=(k,k,1)
    def mul(a,c):
        x=N('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1
        L(a,x.inputs[6]); x.inputs[7].default_value=(*c,1); return x.outputs[2]
    if variant=='today':
        col=mul(img(t,fit+'FitzpatrickII_basecolor_sUKN.png',uv,True),(.99,.5987,.4507))
        rough=img(t,fit+'Skin_roughness_sUKN.png',uv)
    elif variant=='clean':
        r=N('ShaderNodeRGB'); r.outputs[0].default_value=(.799,.485,.347,1); col=r.outputs[0]; rough=None
    else:
        col=img(t,f'{rest[0]}/worn_{1001+tile}.png',uv,True); rough=None
    L(col,b.inputs['Base Color'])
    if rough: L(rough,b.inputs['Roughness'])
    else: b.inputs['Roughness'].default_value=.5
    b.inputs['IOR'].default_value=1.4
    b.inputs['Subsurface Weight'].default_value=1; b.inputs['Subsurface Scale'].default_value=.00241
    b.inputs['Subsurface Radius'].default_value=(1,.351,.226)
    nm=N('ShaderNodeNormalMap'); L(img(t,tis+'Skin_Pores_normal_s001.png',mp.outputs[0]),nm.inputs['Color'])
    nm.inputs['Strength'].default_value=1 if variant=='today' else .5
    L(nm.outputs[0],b.inputs['Normal']); return m
def hair():
    m,t,o=new('strand'); L=t.links.new; N=t.nodes.new
    h=N('ShaderNodeBsdfHairPrincipled'); h.parametrization='COLOR'; L(h.outputs[0],o.inputs[0])
    i=N('ShaderNodeHairInfo'); r=N('ShaderNodeValToRGB'); L(i.outputs['Intercept'],r.inputs[0])
    r.color_ramp.elements[0].color=(.035,.018,.009,1); r.color_ramp.elements[1].color=(.16,.085,.04,1)
    L(r.outputs[0],h.inputs['Color'])
    for k,v in {'Roughness':.28,'Radial Roughness':.35,'Coat':.0,'Random Roughness':.2}.items():
        if k in h.inputs: h.inputs[k].default_value=v
    L(i.outputs['Random'],h.inputs['Random']); return m
def flat(name,c,r=.6):
    m,t,o=new(name); b=t.nodes.new('ShaderNodeBsdfPrincipled'); t.links.new(b.outputs[0],o.inputs[0])
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; return m
for ob in list(S.objects):
    if ob.type not in('MESH','CURVES','CURVE'): continue
    n=ob.name; print('OBJ',n,ob.type,[u.name for u in ob.data.uv_layers] if ob.type=='MESH' else len(ob.data.curves))
    if n.startswith('Body'):
        me=ob.data; me.materials.clear()
        for k in range(6): me.materials.append(skin(k))
        u=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].uv.foreach_get('vector',u); u=u.reshape(-1,2)
        st=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get('loop_start',st)
        tile=np.floor((u[st]+u[st+1]+u[st+2]+u[st+3])[:,0]/4).astype(np.int32)
        me.polygons.foreach_set('material_index',tile); me.update()
    elif ob.type!='MESH': ob.data.materials.clear(); ob.data.materials.append(hair())
    elif n.startswith(('Outfit','Clothes','Shoes')): ob.data.materials.clear(); ob.data.materials.append(flat(n,(.12,.14,.17),.85))
    elif n.startswith(('Iris','Sclera','Pupil','Eyebrows','Eyelashes')):
        d=char.rsplit('/',1)[0]; part='Eyes' if n[0] in 'ISP' else n.split('.')[0]
        m,t,o=new(n+'_m'); b=t.nodes.new('ShaderNodeBsdfPrincipled'); t.links.new(b.outputs[0],o.inputs[0]); v=t.nodes.new('ShaderNodeUVMap').outputs[0]
        if part=='Eyes': t.links.new(img(t,d+'/pictures/Eyes.png',v,True),b.inputs['Base Color']); b.inputs['Roughness'].default_value=.12
        else: b.inputs['Base Color'].default_value=(.05,.03,.018,1); t.links.new(img(t,d+f'/cutouts/{part}.png',v),b.inputs['Alpha'])
        ob.data.materials.clear(); ob.data.materials.append(m)
    elif n.startswith('Nails'): ob.data.materials.clear(); ob.data.materials.append(flat(n,(.75,.45,.36),.3))
    if ob.type=='MESH': ob.data.shade_smooth()
bpy.context.view_layer.update()
def bounds(prefix):
    o=next(o for o in S.objects if o.name.startswith(prefix) and o.type!='EMPTY'); c=[o.matrix_world@Vector(x) for x in o.bound_box]
    return Vector([min(v[i] for v in c) for i in range(3)]),Vector([max(v[i] for v in c) for i in range(3)])
lo,hi=bounds('Body'); eye=sum(bounds('Pupil_L'),Vector())/4+sum(bounds('Pupil_R'),Vector())/4
print('BOUNDS',lo,hi,'EYE',eye)
front=Vector((0,-1,0)) if eye.y<(lo.y+hi.y)/2 else Vector((0,1,0))
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.5,.55,.6,1); w.node_tree.nodes['Background'].inputs[1].default_value=.35
side=Vector((front.y,0,0))
def light(at,size,e,to):
    l=bpy.data.lights.new('l','AREA'); l.size=size; l.energy=e; o=bpy.data.objects.new('l',l); S.collection.objects.link(o); o.location=at; o.rotation_euler=(to-at).to_track_quat('-Z','Y').to_euler()
light(eye+front*1.5+side*1.2+Vector((0,0,.8)),.8,45,eye); light(eye+front*1.6-side*1.6,1.5,10,eye); light(eye-front*1.3-side*.8+Vector((0,0,.9)),.6,45,eye)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); S.collection.objects.link(cam); S.camera=cam
def shot(name,at,to,lens,w_,h_):
    cam.location=at; cam.data.lens=lens; cam.rotation_euler=(to-at).to_track_quat('-Z','Y').to_euler()
    S.render.resolution_x=w_; S.render.resolution_y=h_; S.render.filepath=f'{out}/{variant}_{name}.png'; bpy.ops.render.render(write_still=True)
f=eye+Vector((0,0,-.01))
shot('face',f+front*.95+side*.35,f,85,1200,1400)
arm=Vector((.36*side.x if side.x else .36,(lo.y+hi.y)/2+.02,1.0))
c=next(o for o in S.objects if o.name.startswith('Nails')); n0=[c.matrix_world@v.co for v in c.data.vertices]; n0=[v for v in n0 if v.x*side.x>.2 and v.z>.4]
hand=sum(n0,Vector())/len(n0); shot('hand',hand+front*.75+side*.35+Vector((0,0,.45)),hand+Vector((-.12*side.x,0,.12)),50,1200,1000)
