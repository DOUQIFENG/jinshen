"""顶点烘焙：天光+月光反弹、灯笼光、积雪露天度。python env_bake.py near|far|terrain"""
import sys,time,pickle; sys.path.insert(0,'tools'); import bpy,numpy as np; from kit import V
t0=time.time(); W=sys.argv[1]; PART=W[4:]; W=W[:4] if W.startswith('near') else W; SPP=int(sys.argv[2]) if len(sys.argv)>2 else 64; b=lambda p:(p[0],-p[2],p[1])
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.samples=SPP; S.cycles.max_bounces=4; S.cycles.use_denoising=False; S.cycles.sample_clamp_indirect=8; S.render.threads_mode='FIXED'; S.render.threads=int(sys.argv[3]) if len(sys.argv)>3 else 4
ALB=dict(block=(.42,.42,.40),wall=(.45,.10,.06),tile=(.55,.58,.62),paint=(.12,.25,.28),gold=(.6,.4,.15),glow=(.8,.6,.3),lacq=(.4,.10,.07),floor=(.50,.52,.55),snow=(.78,.82,.88))
objs={}
def add(name,v,f,alb,bake=True):
    me=bpy.data.meshes.new(name); w=np.stack([v[:,0],-v[:,2],v[:,1]],1); me.vertices.add(len(w)); me.vertices.foreach_set('co',w.astype('f4').ravel()); me.loops.add(len(f)*3); me.loops.foreach_set('vertex_index',f.astype('i4').ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,len(f)*3,3,dtype='i4')); me.update(); mt=bpy.data.materials.new(name); mt.use_nodes=True; nt=mt.node_tree; nt.nodes.clear(); d=nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(*alb,1); o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(d.outputs[0],o.inputs[0]); me.materials.append(mt); ob=bpy.data.objects.new(name,me); S.collection.objects.link(ob)
    if bake: objs[name]=ob
    return ob
def norms(name,n): me=objs[name].data; me.normals_split_custom_set_from_vertices(np.stack([n[:,0],-n[:,2],n[:,1]],1).astype('f4').tolist())
G=pickle.load(open('build/ground.pkl','rb')); N={}
if W=='near':
    H=pickle.load(open('build/hall.pkl','rb'))
    for g in ('hall','yard'):
        for m,(v,n,uv,f,c) in H[g].items(): k=g+'.'+m; add(k,v,f,ALB[m]); N[k]=n
    v,n,uv,f,_=G['yard']; add('yard.floor',v,f,ALB['floor']); N['yard.floor']=n; v,n,uv,f,_=G['terrain']; add('terr',v,f,ALB['snow'],False)
elif W=='far':
    H=pickle.load(open('build/hall_far.pkl','rb'))
    for m,(v,n,uv,f,c) in H['hall'].items(): k='far.'+m; add(k,v,f,ALB[m]); N[k]=n
    v=np.array([[-60,0,40],[60,0,40],[60,0,-80],[-60,0,-80]],float); add('g',v,np.array([[0,1,2],[0,2,3]]),ALB['snow'],False)
else:
    v,n,uv,f,_=G['terrain']; add('terr.snow',v,f,ALB['snow']); N['terr.snow']=n
    for m,(v,n,uv,f,c) in G['stairs'].items(): k='stairs.'+m; add(k,v,f,ALB[m]); N[k]=n
for k in N: norms(k,N[k])
BIG=('hall.lacq','hall.gold')
if PART: objs={k:o for k,o in objs.items() if (k in BIG)==(PART=='1')}
wd=bpy.data.worlds.new('w'); S.world=wd; wd.use_nodes=True; bg=wd.node_tree.nodes['Background']; bg.inputs[0].default_value=(.36,.55,1,1)
import mathutils as M
def sun(d,e,ang,col=(1,1,1)): L=bpy.data.lights.new('s','SUN'); L.energy=e; L.angle=ang; L.color=col; o=bpy.data.objects.new('s',L); o.rotation_euler=M.Vector(b(d)).to_track_quat('Z','Y').to_euler(); S.collection.objects.link(o); return o
def pt(p,w,col,r=.35): L=bpy.data.lights.new('p','POINT'); L.energy=w; L.color=col; L.shadow_soft_size=r; o=bpy.data.objects.new('p',L); o.location=b(p); S.collection.objects.link(o); return o
def area(p,to,w,col,size): L=bpy.data.lights.new('a','AREA'); L.energy=w; L.color=col; L.shape='DISK'; L.size=size; o=bpy.data.objects.new('a',L); o.location=b(p); o.rotation_euler=(-(M.Vector(b(to))-M.Vector(b(p)))).to_track_quat('Z','Y').to_euler(); S.collection.objects.link(o); return o
def run(flt,strength):
    bg.inputs[1].default_value=strength; R={}
    for k,o in objs.items():
        me=o.data; 
        if 'B' not in me.color_attributes: a=me.color_attributes.new('B','FLOAT_COLOR','POINT'); me.color_attributes.active_color=a
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.bake(type='DIFFUSE',pass_filter=flt,target='VERTEX_COLORS',margin=0); q=np.empty(len(me.vertices)*4,'f4'); me.color_attributes['B'].data.foreach_get('color',q); R[k]=q.reshape(-1,4)[:,:3].copy()
    return R
MOON=(-.55,.52,.50); OUT={}
s=sun(MOON,1.0,.05,(.62,.76,1)); A2=run({'INDIRECT'},0.); print('月反弹',round(time.time()-t0,1),flush=True); bpy.data.objects.remove(s)
A1=run({'DIRECT','INDIRECT'},1.); print('天光',round(time.time()-t0,1),flush=True)
u=sun((-.10,1,.12),1.0,1.05); E=run({'DIRECT'},0.); bpy.data.objects.remove(u); print('露天',round(time.time()-t0,1),flush=True)
WARM=(1,.46,.16); RED=(1,.30,.10); L=[]
if W in('near','far'):
    for x in (-10.5,-5.6,5.6,10.5): L.append(pt((x,6.45,-14.7),150,RED,.40))
    for x in (-10.5,-5.6,5.6,10.5): L.append(area((x,5.05,-16.6),(x*1.02,2.5,-10),130,WARM,1.9))
    L.append(pt((0,4.4,-21.5),420,WARM,.5))
elif W=='terrain':
    for p in G['lamps']: L.append(pt(p,60,WARM,.2))
    for hx,hy,hz,sc,r in G['halls']: L.append(pt((hx-14*sc*.6,hy+8*sc,hz+14*sc*.8),5200*sc,WARM,2)); 
B=run({'DIRECT','INDIRECT'},0.); print('灯',round(time.time()-t0,1),flush=True)
for k in objs: OUT[k]=dict(sky=A1[k],moon=A2[k],sn=E[k][:,1],lamp=B[k])
pickle.dump(OUT,open(f'build/bake_{W}{PART}.pkl','wb'))
for k in OUT: print(k,len(OUT[k]['sn']),*[np.round(np.percentile(OUT[k][q].max(1) if OUT[k][q].ndim>1 else OUT[k][q],[5,50,95]),3).tolist() for q in ('sky','moon','sn','lamp')])
