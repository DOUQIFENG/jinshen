"""铜人堂的顶点烘焙：窗里透进来的天光、月光反弹、烛光。python tools/hall2_bake.py [采样] → build/bake_hall2.pkl"""
import sys,time,pickle; sys.path.insert(0,'tools'); import bpy,numpy as np, mathutils as M
t0=time.time(); SPP=int(sys.argv[1]) if len(sys.argv)>1 else 48; b=lambda p:(p[0],-p[2],p[1])
MOON=(-.72,.60,-.34); CAND=[(s*7.75,1.72,z) for s in (-1,1) for z in (10.,5.,0.,-5.,-10.,-15.)]; ALTC=[(s*2.55,2.42,-21.5) for s in (-1,1)]+[(s*4.9,2.42,-21.5) for s in (-1,1)]
LUN=[(0,4.95,z) for z in (10.,0.,-10.)]
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.samples=SPP; S.cycles.max_bounces=5; S.cycles.use_denoising=False; S.cycles.sample_clamp_indirect=6; S.render.threads_mode='FIXED'; S.render.threads=4
    ALB=dict(brick=(.10,.10,.10),block=(.34,.34,.32),wall=(.36,.09,.055),lacq=(.30,.07,.05),paint=(.10,.20,.22),gold=(.55,.36,.14),qian=(.42,.24,.09)); objs={}
    def add(name,v,n,f,alb,bake=True):
        me=bpy.data.meshes.new(name); w=np.stack([v[:,0],-v[:,2],v[:,1]],1); me.vertices.add(len(w)); me.vertices.foreach_set('co',w.astype('f4').ravel()); me.loops.add(len(f)*3); me.loops.foreach_set('vertex_index',f.astype('i4').ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,len(f)*3,3,dtype='i4')); me.update(); mt=bpy.data.materials.new(name); mt.use_nodes=True; nt=mt.node_tree; nt.nodes.clear(); d=nt.nodes.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(*alb,1); o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(d.outputs[0],o.inputs[0]); me.materials.append(mt); ob=bpy.data.objects.new(name,me); S.collection.objects.link(ob)
        if bake: objs[name]=ob; me.normals_split_custom_set_from_vertices(np.stack([n[:,0],-n[:,2],n[:,1]],1).astype('f4').tolist())
    D=pickle.load(open('build/hall2.pkl','rb'))
    for m,(v,n,uv,f,c) in D['hall'].items():
        if m in ALB: add(m,v,n,f,ALB[m])
    # 门、镜子、外墙外面：只挡光
    def slab(c,h): c=np.array(c,float);h=np.array(h,float); v=np.array([[x,y,z] for x in (-1,1) for y in (-1,1) for z in (-1,1)],float)*h+c; f=np.array([[0,1,3],[0,3,2],[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]]); add('blk'+str(len(bpy.data.meshes)),v,v,f,(.25,.12,.08),False)
    slab((0,2.5,15.05),(2.4,2.6,.04)); slab((0,3.55,-22.5),(1.75,1.75,.03)); slab((0,-.2,-4),(30,.02,30))
    for sx in (-1,1): slab((sx*10.75,2.3,-3.7),(.03,2.4,19.)); slab((sx*10.75,7.35,-3.7),(.03,.7,19.))
    wd=bpy.data.worlds.new('w'); S.world=wd; wd.use_nodes=True; bg=wd.node_tree.nodes['Background']; bg.inputs[0].default_value=(.36,.55,1,1)
    def sun(d,e,ang,col): L=bpy.data.lights.new('s','SUN'); L.energy=e; L.angle=ang; L.color=col; o=bpy.data.objects.new('s',L); o.rotation_euler=M.Vector(b(d)).to_track_quat('Z','Y').to_euler(); S.collection.objects.link(o); return o
    def pt(p,w,col,r): L=bpy.data.lights.new('p','POINT'); L.energy=w; L.color=col; L.shadow_soft_size=r; o=bpy.data.objects.new('p',L); o.location=b(p); S.collection.objects.link(o); return o
    def run(flt,strength):
        bg.inputs[1].default_value=strength; R={}
        for k,o in objs.items():
            me=o.data
            if 'B' not in me.color_attributes: me.color_attributes.active_color=me.color_attributes.new('B','FLOAT_COLOR','POINT')
            bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.bake(type='DIFFUSE',pass_filter=flt,target='VERTEX_COLORS',margin=0); q=np.empty(len(me.vertices)*4,'f4'); me.color_attributes['B'].data.foreach_get('color',q); R[k]=q.reshape(-1,4)[:,:3].copy()
        return R
    s=sun(MOON,1.,.04,(.62,.76,1)); A2=run({'INDIRECT'},0.); bpy.data.objects.remove(s); print('月反弹',round(time.time()-t0,1),flush=True)
    A1=run({'DIRECT','INDIRECT'},1.); print('天光',round(time.time()-t0,1),flush=True)
    WARM=(1,.50,.19)
    for p in CAND: pt(p,34,WARM,.13)
    for p in ALTC: pt(p,95,WARM,.30)
    for p in LUN: pt(p,150,WARM,.75)
    pt((0,5.9,-20.8),60,WARM,.5); B=run({'DIRECT','INDIRECT'},0.); print('烛',round(time.time()-t0,1),flush=True)
    O={k:dict(sky=A1[k],moon=A2[k],lamp=B[k]) for k in objs}; pickle.dump(O,open('build/bake_hall2.pkl','wb'))
    for k in O: print(k,len(O[k]['sky']),*[np.round(np.percentile(O[k][q].max(1),[5,50,95,99]),4).tolist() for q in ('sky','moon','lamp')])
