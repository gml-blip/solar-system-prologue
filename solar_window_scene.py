import bpy, math, random
from mathutils import Vector
from pathlib import Path
b=bpy; b.ops.wm.read_factory_settings(use_empty=True)
root=Path(__file__).resolve().parent
rng=random.Random(21)
def material(name,color,rough=.6):
    m=b.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough
    return m
def assign(o,m):o.data.materials.append(m);return o
def box(name,loc,dims,mat):
    b.ops.mesh.primitive_cube_add(size=1,location=loc);o=b.context.object;o.name=name;o.dimensions=dims;b.ops.object.transform_apply(location=False,rotation=False,scale=True)
    assign(o,mat);v=o.modifiers.new('Soft edge','BEVEL');v.width=.018;v.segments=3
    return o
def tube(a,c,r,m):
    v=Vector(c)-Vector(a)
    b.ops.mesh.primitive_cylinder_add(vertices=10,radius=r,depth=v.length,location=(Vector(c)+Vector(a))/2)
    o=b.context.object;o.rotation_euler=v.to_track_quat('Z','Y').to_euler();assign(o,m)
def mesh(name,vs,fs,m):
    data=b.data.meshes.new(name);data.from_pydata(vs,[],fs);data.update()
    o=b.data.objects.new(name,data);b.context.collection.objects.link(o);assign(o,m);return o
wood=material('Oiled oak',(.38,.2,.08))
nt=wood.node_tree;tc=nt.nodes.new('ShaderNodeTexCoord');vm=nt.nodes.new('ShaderNodeVectorMath');vm.operation='MULTIPLY';vm.inputs[1].default_value=(.8,18,2);nt.links.new(tc.outputs['Object'],vm.inputs[0])
noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=3;noise.inputs['Distortion'].default_value=.6;nt.links.new(vm.outputs[0],noise.inputs[0])
r=nt.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=(.105,.044,.018,1);r.color_ramp.elements[1].color=(.48,.29,.15,1);nt.links.new(noise.outputs[0],r.inputs[0]);nt.links.new(r.outputs[0],nt.nodes.get('Principled BSDF').inputs['Base Color'])
ivory=material('Limewashed ivory',(.70,.64,.50));cer=material('Sandstone',(.49,.33,.20),.84)
greens=[material('Eucalyptus',c) for c in [(.09,.20,.092),(.15,.29,.155),(.18,.30,.16),(.105,.245,.14)]]
stem=material('Branches',(.14,.13,.052))
box('Window seat',(0,0,-.16),(20,9,.32),wood)
# Window at the rear, its mullions cast actual shadows across the seat.
for x in [-5,-2.4,0,2.4,5]:box('Mullion',(x,1.42,2.7),(.095,.18,5.4),ivory)
for z in [.16,2.45,5.3]:box('Crossbar',(0,1.42,z),(16,.25,.13),ivory)
box('Window ledge',(0,1.42,.09),(16,.55,.18),ivory)
# A turned ceramic vessel with a lip and a recessed opening.
cx,cy=.68,.18
profile=[(.21,.01),(.28,.06),(.34,.23),(.35,.44),(.30,.59),(.18,.72),(.14,.78),(.15,.81),(.118,.812),(.11,.70)]
vs=[];fs=[]
for j,(rad,z) in enumerate(profile):
    for i in range(80):
        a=math.tau*i/80;vs.append((cx+rad*math.cos(a),cy+rad*math.sin(a),z))
        if j: fs.append(((j-1)*80+i,(j-1)*80+(i+1)%80,j*80+(i+1)%80,j*80+i))
o=mesh('Stoneware bud vase',vs,fs,cer)
for face in o.data.polygons:face.use_smooth=True
def leaf(base,tip,width,mat):
    p=Vector(base);v=Vector(tip)-p;side=v.cross(Vector((.18,-1,.38))).normalized()
    vs=[];fs=[]
    for i in range(13):
        t=i/12;w=math.sin(math.pi*t)**.72*width;mid=p+t*v+Vector((0,0,.05*math.sin(t*math.pi)))
        for k in [-1,0,1]:vs.append(tuple(mid+side*k*w+Vector((0,.024*(1-abs(k))*math.sin(t*math.pi),0))))
        if i:
            a=(i-1)*3;fs.extend([(a,a+1,a+4,a+3),(a+1,a+2,a+5,a+4)])
    mesh('Leaf blade',vs,fs,mat)
for j,(dx,dy,dz) in enumerate([(-.72,.12,1.55),(.50,.02,1.32),(.15,.13,1.85),(-.39,-.13,1.10)]):
    start=Vector((cx,cy,.73));v=Vector((dx,dy,dz));tube(start,start+v,.011,stem)
    for i in range(3,11):
        p=start+v*i/11;side=(-1)**(i+j);a=rng.uniform(.16,.32)
        end=p+Vector((side*a,rng.uniform(-.18,.18),rng.uniform(.07,.22)))
        leaf(p,end,rng.uniform(.055,.10),rng.choice(greens))
# Out-of-focus garden beyond the glass.
for i in range(55):
    x=rng.uniform(-12,12);y=rng.uniform(6,16);z=rng.uniform(-1,4.2)
    b.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=rng.uniform(.6,2),location=(x,y,z))
    assign(b.context.object,rng.choice(greens))
s=b.context.scene;s.world=b.data.worlds.new('Ambient');s.world.use_nodes=True
bg=s.world.node_tree.nodes.get('Background');bg.inputs[0].default_value=(.78,.87,1,1);bg.inputs[1].default_value=.48
b.ops.object.light_add(type='SUN',location=(-4,5,7));sun=b.context.object;sun.rotation_euler=Vector((.72,-1,-.49)).to_track_quat('-Z','Y').to_euler();sun.data.energy=5.2;sun.data.angle=.035;sun.data.color=(1,.76,.49)
b.ops.object.camera_add();cam=b.context.object;s.camera=cam
cam.location=(2.1,-4.15,1.73);target=Vector((.18,.38,.97));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
cam.data.lens=43;cam.data.dof.use_dof=True;cam.data.dof.focus_distance=(Vector((cx,cy,1.04))-cam.location).length;cam.data.dof.aperture_fstop=2
s.render.engine='CYCLES';s.cycles.samples=20;s.cycles.use_denoising=True;s.render.resolution_x=1360;s.render.resolution_y=2240;s.render.resolution_percentage=100
s.render.filepath=str(root/'solar-window-plate.jpg');s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96;b.ops.render.render(write_still=True)
# A short physical trucking shot, rendered at discrete camera positions for optical-flow interpolation.
from math import radians
for ob in b.context.scene.objects:
    if ob.name.startswith('Icosphere'):
        for poly in ob.data.polygons:poly.use_smooth=True
cam.data.dof.aperture_fstop=.7
base=cam.location.copy(); orient=Vector((.18,.38,.97))
nodes=cer.node_tree.nodes;noise=nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=180
bump=nodes.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.19;bump.inputs['Distance'].default_value=.006
cer.node_tree.links.new(noise.outputs[0],bump.inputs['Height']);cer.node_tree.links.new(bump.outputs[0],nodes.get('Principled BSDF').inputs['Normal'])
folder=root/'solar-window-frames';folder.mkdir(exist_ok=True)
s.render.resolution_x=864;s.render.resolution_y=1536;s.cycles.samples=5
for i in range(26):
    u=i/25
    cam.location=base+Vector((-.68*u,.45*u,.12*u))
    cam.rotation_euler=(orient+Vector((.13*u,0,-.15*u))-cam.location).to_track_quat('-Z','Y').to_euler()
    sun.rotation_euler=Vector((.72-.12*u,-1,-.49-.035*u)).to_track_quat('-Z','Y').to_euler()
    s.render.filepath=str(folder/f'w{i:03d}.jpg');b.ops.render.render(write_still=True)
