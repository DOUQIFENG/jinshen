"""快速看模型：Cycles 泥模渲染。view([(v,f,color)],out,cam,target)"""
import bpy, numpy as np, math
def view(ms,out,cam=(3,2,6),at=(0,1.2,0),fov=35,size=(700,800),spp=24,key=(-.5,.8,.7),env=.25,rough=.7):
    bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.samples=spp; S.cycles.use_denoising=True; S.cycles.max_bounces=3; S.render.resolution_x,S.render.resolution_y=size; S.render.filepath=out; S.view_settings.view_transform='AgX'
    b=lambda p:(p[0],-p[2],p[1])
    for i,m in enumerate(ms):
        v,f,c=m[:3]; me=bpy.data.meshes.new(str(i)); w=np.stack([v[:,0],-v[:,2],v[:,1]],1); me.from_pydata([],[],[]); me.vertices.add(len(w)); me.vertices.foreach_set('co',w.astype('f4').ravel()); me.loops.add(len(f)*3); me.loops.foreach_set('vertex_index',f.astype('i4').ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,len(f)*3,3,dtype='i4')); me.update(); me.validate(); me.shade_smooth()
        mt=bpy.data.materials.new(str(i)); mt.use_nodes=True; p=mt.node_tree.nodes['Principled BSDF']; p.inputs['Roughness'].default_value=rough
        if isinstance(c,np.ndarray) and c.ndim==2:
            a=me.color_attributes.new('c','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.hstack([c,np.ones((len(c),1))]).astype('f4').ravel()); n=mt.node_tree.nodes.new('ShaderNodeVertexColor'); n.layer_name='c'; mt.node_tree.links.new(n.outputs[0],p.inputs['Base Color'])
        else: p.inputs['Base Color'].default_value=(*c,1)
        o=bpy.data.objects.new(str(i),me); me.materials.append(mt); S.collection.objects.link(o)
    W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(.5,.6,.8,1); W.node_tree.nodes['Background'].inputs[1].default_value=env
    import mathutils as M
    L=bpy.data.lights.new('k','SUN'); L.energy=3.2; L.angle=.15; o=bpy.data.objects.new('k',L); o.rotation_euler=M.Vector(b(key)).to_track_quat('Z','Y').to_euler(); S.collection.objects.link(o)
    c=bpy.data.cameras.new('c'); c.angle=math.radians(fov); o=bpy.data.objects.new('c',c); o.location=b(cam); o.rotation_euler=(M.Vector(b(cam))-M.Vector(b(at))).to_track_quat('Z','Y').to_euler(); S.collection.objects.link(o); S.camera=o
    bpy.ops.render.render(write_still=True)
