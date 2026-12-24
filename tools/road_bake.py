"""山道的顶点烘焙：天光、月光反弹、灯火、积雪露天度。python tools/road_bake.py 块[,块…] [采样] [线程] → build/bake_road_<块>.pkl"""
import sys,time,pickle; sys.path.insert(0,'tools'); import bpy,numpy as np, mathutils as M; from kit import V
t0=time.time(); C=sys.argv[1].split(','); SPP=int(sys.argv[2]) if len(sys.argv)>2 else 32; b=lambda p:(p[0],-p[2],p[1]); D=pickle.load(open('build/road.pkl','rb')); G=pickle.load(open('build/ground.pkl','rb'))
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.samples=SPP; S.cycles.max_bounces=3; S.cycles.use_denoising=False; S.cycles.sample_clamp_indirect=6; S.render.threads_mode='FIXED'; S.render.threads=int(sys.argv[3]) if len(sys.argv)>3 else 2
ALB=dict(block=(.46,.47,.48),rock=(.42,.44,.47),tile=(.55,.58,.62),paint=(.12,.25,.28),gold=(.6,.4,.15),glow=(.8,.6,.3),lacq=(.32,.12,.08),road=(.66,.70,.76),snowS=(.72,.77,.83),snowc=(.8,.84,.9),ice=(.34,.48,.58),rope=(.2,.15,.1),cloth=(.4,.2,.08),sign=(.2,.12,.05)); objs={}
def add(name,v,n,f,alb,bake):
    me=bpy.data.meshes.new(name); w=np.stack([v[:,0],-v[:,2],v[:,1]],1); me.vertices.add(len(w)); me.vertices.foreach_set('co',w.astype('f4').ravel()); me.loops.add(len(f)*3); me.loops.foreach_set('vertex_index',f.astype('i4').ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,len(f)*3,3,dtype='i4')); me.update(); mt=bpy.data.materials.new(name); mt.use_nodes=True; nt=mt.node_tree; nt.nodes.clear(); d=nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(*alb,1); o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(d.outputs[0],o.inputs[0]); me.materials.append(mt); ob=bpy.data.objects.new(name,me); S.collection.objects.link(ob)
    if bake: objs[name]=ob; me.normals_split_custom_set_from_vertices(np.stack([n[:,0],-n[:,2],n[:,1]],1).astype('f4').tolist())
for c,P in D['parts'].items():
    for m,(v,n,uv,f,co) in P.items(): add(c+'.'+m,np.asarray(v,float),np.asarray(n,float),f,ALB[m],c in C)
v,n,uv,f,_=G['terrain']; add('yard',np.asarray(v),n,f[(np.asarray(v)[f].mean(1)[:,2]<24.6)],(.7,.75,.8),False)
wd=bpy.data.worlds.new('w'); S.world=wd; wd.use_nodes=True; bg=wd.node_tree.nodes['Background']; bg.inputs[0].default_value=(.36,.55,1,1)
def sun(d,e,ang,col=(1,1,1)): L=bpy.data.lights.new('s','SUN'); L.energy=e; L.angle=ang; L.color=col; o=bpy.data.objects.new('s',L); o.rotation_euler=M.Vector(b(d)).to_track_quat('Z','Y').to_euler(); S.collection.objects.link(o); return o
def pt(p,w,col,r=.2): L=bpy.data.lights.new('p','POINT'); L.energy=w; L.color=col; L.shadow_soft_size=r; o=bpy.data.objects.new('p',L); o.location=b(p); S.collection.objects.link(o)
def run(flt,strength):
    bg.inputs[1].default_value=strength; R={}
    for k,o in objs.items():
        me=o.data
        if 'B' not in me.color_attributes: a=me.color_attributes.new('B','FLOAT_COLOR','POINT'); me.color_attributes.active_color=a
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.bake(type='DIFFUSE',pass_filter=flt,target='VERTEX_COLORS',margin=0); q=np.empty(len(me.vertices)*4,'f4'); me.color_attributes['B'].data.foreach_get('color',q); R[k]=q.reshape(-1,4)[:,:3].copy()
    return R
s=sun((-.55,.52,.50),1.0,.05,(.62,.76,1)); A2=run({'INDIRECT'},0.); bpy.data.objects.remove(s); print(C,'月',round(time.time()-t0,1),flush=True)
A1=run({'DIRECT','INDIRECT'},1.); print(C,'天',round(time.time()-t0,1),flush=True)
u=sun((-.10,1,.12),1.0,1.05); E=run({'DIRECT'},0.); bpy.data.objects.remove(u)
lo=np.min([np.asarray(o.bound_box)@np.eye(3) for o in objs.values()],axis=(0,1)); hi=np.max([np.asarray(o.bound_box) for o in objs.values()],axis=(0,1))
for x,y,z,w,k in D['J']['lamps']:
    if 's' in C or lo[0]-30<x<hi[0]+30 and lo[1]-30<-z<hi[1]+30: pt((x,y,z),w,(1,.30,.10) if k else (1,.46,.16))
B=run({'DIRECT','INDIRECT'},0.); print(C,'灯',round(time.time()-t0,1),flush=True)
pickle.dump({k:dict(sky=A1[k],moon=A2[k],sn=E[k][:,1],lamp=B[k]) for k in objs},open(f'build/bake_road_{"".join(C)}.pkl','wb'))
