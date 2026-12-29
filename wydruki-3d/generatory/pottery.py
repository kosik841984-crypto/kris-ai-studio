import bpy, math, json, bmesh, traceback
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi
p=Path(__file__).parent/'pottery'
for d in ['models','preview']: (p/d).mkdir(parents=True,exist_ok=True)
results=[]
def mesh_obj(name,verts,faces):
 m=bpy.data.meshes.new(name);m.from_pydata(verts,[],faces);m.update()
 o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o)
 bm=bmesh.new();bm.from_mesh(m);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(m);bm.free()
 return o
def pot(kind,style):
 bowl=kind=='bowl'; vase=kind=='vase'
 h=([38,48,55,42,60,45,52,36][style] if bowl else ([125,145,115,155,130,140,110,150][style] if not vase else [125,145,115,135][style]))
 base=([35,42,48,38,45,40,44,32][style] if bowl else 29+style%3*3)
 top=([72,80,85,76,88,78,82,69][style] if bowl else 34+style%3*3)
 ribs=[0,24,16,32,12,20,0,28][style]
 amp=[0,1.1,1.6,0.9,1.8,1.3,0,1.2][style]
 wall=3.2 if bowl else 3.6
 def radius(t,a):
  if bowl: r=base+(top-base)*sin(t*pi/2)**0.9
  else: r=base+(top-base)*t+ (12 if not vase else 18)*sin(pi*t)**1.3
  return r+amp*sin(ribs*a)*sin(pi*t)**0.7 if ribs else r
 n=128; verts=[(0,0,0)];faces=[]; rings=[]
 def ring(coords):
  ids=[]
  for v in coords: ids.append(len(verts));verts.append(v)
  if rings:
   old=rings[-1]
   for j in range(n): k=(j+1)%n;faces.append((old[j],old[k],ids[k],ids[j]))
  else:
   for j in range(n):faces.append((0,ids[(j+1)%n],ids[j]))
  rings.append(ids)
 def point(t,a,inner=False):
  r=radius(t,a)-(wall if inner else 0)
  z=(4+(h-4)*t) if inner else h*t
  if not bowl and not vase:
   sp=max(0,cos(a))**18 * t**12
   r+=9*sp;z+=5*sp
  return (r*cos(a),r*sin(a),z)
 for i in range(25):
  t=i/24
  ring([point(t,2*pi*j/n) for j in range(n)])
 for i in range(24,-1,-1):
  t=i/24
  ring([point(t,2*pi*j/n,True) for j in range(n)])
 end=len(verts);verts.append((0,0,4))
 for j in range(n):faces.append((rings[-1][j],rings[-1][(j+1)%n],end))
 obj=mesh_obj('Vessel',verts,faces)
 if not bowl and not vase:
  # Swept handle, fused to the vessel wall at both ends.
  low=.24; high=.81; path=[]
  for i in range(49):
   t=i/48; z=h*(low+(high-low)*t); r=radius(low+(high-low)*t,pi)
   path.append(Vector((-r+1.6-22*sin(pi*t),0,z)))
  hv=[];hf=[]; sides=16; tube=5
  for i,c in enumerate(path):
   tangent=(path[min(i+1,48)]-path[max(i-1,0)]).normalized()
   u=Vector((0,1,0));v=tangent.cross(u).normalized()
   for j in range(sides):
    a=2*pi*j/sides;hv.append(tuple(c+tube*(cos(a)*u+sin(a)*v)))
  for i in range(48):
   for j in range(sides):
    k=(j+1)%sides;hf.append((i*sides+j,i*sides+k,(i+1)*sides+k,(i+1)*sides+j))
  hf.extend([tuple(reversed(range(sides))),tuple(48*sides+j for j in range(sides))])
  handle=mesh_obj('Handle',hv,hf)
  bpy.context.view_layer.objects.active=obj
  mod=obj.modifiers.new('Fuse handle','BOOLEAN');mod.operation='UNION';mod.solver='EXACT';mod.object=handle
  bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(handle,do_unlink=True)
 bm=bmesh.new();bm.from_mesh(obj.data)
 bad=sum(not e.is_manifold for e in bm.edges);bm.free()
 assert bad==0, f'{bad} non-manifold edges'
 return obj
for kind,count in [('bowl',8),('jug',8),('vase',4)]:
 for style in range(count):
  slug=f'kris-{kind}-{style+1:02}'
  try:
   bpy.ops.wm.read_factory_settings(use_empty=True)
   obj=pot(kind,style)
   bpy.ops.object.select_all(action='DESELECT');obj.select_set(True);bpy.context.view_layer.objects.active=obj
   bpy.ops.wm.stl_export(filepath=str(p/'models'/(slug+'.stl')),export_selected_objects=True)
   pts=[v.co for v in obj.data.vertices]
   lo=Vector(tuple(min(v[i] for v in pts) for i in range(3)));hi=Vector(tuple(max(v[i] for v in pts) for i in range(3)))
   size=hi-lo;center=(lo+hi)/2;radius=size.length
   mat=bpy.data.materials.new('Ceramic');mat.diffuse_color=(0.22,0.62,0.56,1);obj.data.materials.append(mat)
   bpy.ops.object.camera_add(location=center+Vector((1.3,-1.7,1.35))*radius)
   cam=bpy.context.object;cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler()
   cam.data.type='ORTHO';cam.data.ortho_scale=radius*1.4;cam.data.clip_end=10000
   sc=bpy.context.scene;sc.camera=cam;sc.render.engine='BLENDER_WORKBENCH'
   sc.display.shading.light='STUDIO';sc.display.shading.color_type='MATERIAL';sc.display.shading.show_cavity=True
   sc.display.shading.background_type='VIEWPORT';sc.display.shading.background_color=(.08,.13,.17)
   sc.render.resolution_x=720;sc.render.resolution_y=480;sc.render.resolution_percentage=100
   sc.render.image_settings.file_format='JPEG';sc.render.filepath=str(p/'preview'/(slug+'.jpg'))
   bpy.ops.render.render(write_still=True)
   results.append(dict(slug=slug,kind=kind,style=style+1,dimensions_mm=[round(v,1) for v in size]))
   print('SUCCESS',slug,flush=True)
  except Exception as e: print('FAILED',slug,str(e),flush=True);traceback.print_exc()
(p/'results.json').write_text(json.dumps(results,indent=2),encoding='utf8')
