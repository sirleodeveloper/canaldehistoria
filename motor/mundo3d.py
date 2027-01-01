import json
"""Peças de cena 3D (Blender/Cycles). Rodar com ~/tools/blender/.venv/bin/python.
Quadro a quadro: a cena define quadro(f) e chama rodar(quadro, ini, fim, pasta)."""
import bpy,bmesh,math,os,sys,time,random
from mathutils import Vector,Euler,Matrix
PH=os.path.expanduser('~/tools/ph'); rad=math.radians
def ss(a,b,x): u=min(1,max(0,(x-a)/(b-a))); return u*u*(3-2*u)
def lerp(a,b,u): return a+(b-a)*u
def nova(w=720,h=1280,amostras=14,alfa=False,borrao=True,expo=0.):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.samples=amostras; c.use_adaptive_sampling=True; c.adaptive_threshold=.06; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter=os.environ.get('DP','ACCURATE'); c.denoising_quality=os.environ.get('DQ','HIGH'); c.use_denoising=os.environ.get('DN','1')=='1'; c.max_bounces=4; c.diffuse_bounces=2; c.glossy_bounces=3; c.transparent_max_bounces=8; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.resolution_percentage=int(os.environ.get('ESC','100')); s.render.fps=30; s.render.film_transparent=alfa; s.render.use_motion_blur=borrao; s.render.motion_blur_shutter=.5; s.render.use_persistent_data=True; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=expo; s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA' if alfa else 'RGB'; s.render.image_settings.compression=30; s.world=bpy.data.worlds.new('w'); s.world.use_nodes=True; return s
def ceu(arq=None,forca=1.,giro=0.,cor=None):
    n=bpy.context.scene.world.node_tree; b=n.nodes['Background']; b.inputs[1].default_value=forca
    if cor: b.inputs[0].default_value=(*cor,1); return
    e=n.nodes.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(f'{PH}/h/{arq}.hdr'); m=n.nodes.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value[2]=giro; t=n.nodes.new('ShaderNodeTexCoord'); n.links.new(t.outputs['Generated'],m.inputs[0]); n.links.new(m.outputs[0],e.inputs[0]); n.links.new(e.outputs[0],b.inputs[0])
def degrade(baixo,meio,alto,forca=1.,m=.52):
    """céu em degradê pela altura: horizonte, meio e topo"""
    n=bpy.context.scene.world.node_tree; N=n.nodes; L=n.links; b=N['Background']; b.inputs[1].default_value=forca; t=N.new('ShaderNodeTexCoord'); x=N.new('ShaderNodeSeparateXYZ'); r=N.new('ShaderNodeValToRGB'); e=r.color_ramp; e.elements[0].position=.0; e.elements[0].color=(*baixo,1); e.elements[1].position=.75; e.elements[1].color=(*alto,1); q=e.elements.new(.18); q.color=(*meio,1); L.new(t.outputs['Generated'],x.inputs[0]); L.new(x.outputs[2],r.inputs[0]); L.new(r.outputs[0],b.inputs[0])
def img(p,cor=True):
    i=bpy.data.images.load(os.path.abspath(p),check_existing=True)
    if not cor: i.colorspace_settings.name='Non-Color'
    return i
def mat(nome='m',cor=(.8,.8,.8),metal=0.,rug=.5,emis=None,ef=1.):
    m=bpy.data.materials.new(nome); m.use_nodes=True; p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(*cor,1); p.inputs['Metallic'].default_value=metal; p.inputs['Roughness'].default_value=rug
    if emis: p.inputs['Emission Color'].default_value=(*emis,1); p.inputs['Emission Strength'].default_value=ef
    return m
def textura(pasta,esc=(1,1,1),tom=(1,1,1),relevo=.05,caixa=True,brilho=1.,rot=(0,0,0)):
    """material Poly Haven por projeção de caixa (não precisa de UV)"""
    m=mat(pasta); t=m.node_tree; N=t.nodes; L=t.links; p=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=esc; mp.inputs['Rotation'].default_value=rot; L.new(tc.outputs['Object' if caixa else 'UV'],mp.inputs[0])
    def T(a,c):
        x=N.new('ShaderNodeTexImage'); x.image=img(f'{PH}/t/{pasta}/{a}.jpg',c); L.new(mp.outputs[0],x.inputs[0])
        if caixa: x.projection='BOX'; x.projection_blend=.25
        return x
    mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; L.new(T('Diffuse',True).outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(tom[0]*brilho,tom[1]*brilho,tom[2]*brilho,1); L.new(mx.outputs[2],p.inputs['Base Color']); L.new(T('Rough',False).outputs[0],p.inputs['Roughness'])
    b=N.new('ShaderNodeBump'); b.inputs['Distance'].default_value=relevo; L.new(T('Displacement',False).outputs[0],b.inputs['Height']); L.new(b.outputs[0],p.inputs['Normal']); return m
def decalque(arq,metal=0.,rug=.5,relevo=0.,alfa=False,emis=0.,gama=1.):
    """material com uma imagem nossa por UV; relevo tirado do claro-escuro"""
    m=mat(os.path.basename(arq),metal=metal,rug=rug); t=m.node_tree; N=t.nodes; L=t.links; p=N['Principled BSDF']; x=N.new('ShaderNodeTexImage'); x.image=img(arq); x.extension='EXTEND'; g=N.new('ShaderNodeGamma'); g.inputs[1].default_value=gama; L.new(x.outputs[0],g.inputs[0]); L.new(g.outputs[0],p.inputs['Base Color'])
    if relevo: b=N.new('ShaderNodeBump'); b.inputs['Distance'].default_value=relevo; L.new(x.outputs[0],b.inputs['Height']); L.new(b.outputs[0],p.inputs['Normal'])
    if alfa: L.new(x.outputs[1],p.inputs['Alpha'])
    if emis: L.new(g.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=emis
    return m
def malha(nome,V,F,uv=None,m=None,suave=False):
    me=bpy.data.meshes.new(nome); me.from_pydata(V,[],F); 
    if uv:
        l=me.uv_layers.new(); [setattr(l.data[i],'uv',uv[me.loops[i].vertex_index]) for i in range(len(me.loops))]
    me.update(); o=bpy.data.objects.new(nome,me); bpy.context.collection.objects.link(o)
    if m: me.materials.append(m)
    if suave: [setattr(p,'use_smooth',True) for p in me.polygons]
    return o
def caixa(c,t,m=None,chanfro=0.):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c); o=bpy.context.object; o.scale=t; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if chanfro: b=o.modifiers.new('b','BEVEL'); b.width=chanfro; b.segments=2
    if m: o.data.materials.append(m)
    return o
def luz(tipo,loc,forca,cor=(1,1,1),tam=1.,alvo=None,ang=45):
    d=bpy.data.lights.new('l',tipo); d.energy=forca; d.color=cor; o=bpy.data.objects.new('l',d); bpy.context.collection.objects.link(o); o.location=loc
    if tipo=='AREA': d.size=tam
    elif tipo=='SUN': d.angle=rad(tam)
    else: d.shadow_soft_size=tam
    if tipo=='SPOT': d.spot_size=rad(ang); d.spot_blend=.6
    if alvo is not None: o.rotation_euler=(Vector(alvo)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o
def camera(lente=35,foco=None,abertura=2.8):
    d=bpy.data.cameras.new('c'); d.sensor_fit='VERTICAL'; d.sensor_height=36; d.lens=lente; d.clip_end=2000; d.clip_start=.01; o=bpy.data.objects.new('c',d); bpy.context.collection.objects.link(o); bpy.context.scene.camera=o
    if foco: d.dof.use_dof=True; d.dof.focus_distance=foco; d.dof.aperture_fstop=abertura
    return o
def olha(o,de,para,giro=0.): o.location=de; o.rotation_euler=((Vector(para)-Vector(de)).to_track_quat('-Z','Y')@Euler((0,0,giro)).to_quaternion()).to_euler()
def modelo(nome):
    """traz um modelo Poly Haven e devolve os objetos, presos a um pai vazio"""
    with bpy.data.libraries.load(f'{PH}/m/{nome}/{nome}.blend') as(a,b): b.objects=[n for n in a.objects]
    O=[o for o in b.objects if o and o.type=='MESH']; pai=bpy.data.objects.new(nome,None); bpy.context.collection.objects.link(pai)
    for o in O:
        bpy.context.collection.objects.link(o)
        if o.parent is None or o.parent not in O: o.parent=pai
    return pai,O
def nevoa(m,cor,dist):
    """névoa barata: o material some na cor conforme a distância da câmera"""
    t=m.node_tree; N=t.nodes; L=t.links; o=next(n for n in N if n.type=='OUTPUT_MATERIAL'); a=o.inputs[0].links[0].from_socket; c=N.new('ShaderNodeCameraData'); q=N.new('ShaderNodeMath'); q.operation='MULTIPLY'; q.inputs[1].default_value=-1/dist; e=N.new('ShaderNodeMath'); e.operation='EXPONENT'; x=N.new('ShaderNodeMixShader'); g=N.new('ShaderNodeEmission'); g.inputs[0].default_value=(*cor,1); L.new(c.outputs['View Distance'],q.inputs[0]); L.new(q.outputs[0],e.inputs[0]); L.new(e.outputs[0],x.inputs[0]); L.new(g.outputs[0],x.inputs[1]); L.new(a,x.inputs[2]); L.new(x.outputs[0],o.inputs[0]); return m
def rodar(quadro,ini,fim,pasta,passo=1,antes=None,pontos=None):
    """chaves de animação vêm de quadro(f): gravadas em f-1, f e f+1 para o borrão de movimento sair certo"""
    s=bpy.context.scene; os.makedirs(pasta,exist_ok=True); s.frame_start=ini; s.frame_end=fim
    for f in range(ini-1,fim+2): s.frame_set(f); quadro(f)
    if pontos:                                                  # onde cada ponto do mundo cai na tela (x,y de 0 a 1, distância)
        from bpy_extras.object_utils import world_to_camera_view as w; J={}
        for f in range(ini,fim+1): s.frame_set(f); bpy.context.view_layer.update(); J[f]={k:[round(x,5) for x in(lambda v:(v.x,1-v.y,v.z))(w(s,s.camera,Vector(p() if callable(p) else p)))] for k,p in pontos.items()}
        json.dump(J,open(pasta+'/pontos.json','w'))
    if os.environ.get('SO_PONTOS'): return
    t=time.time(); n=0
    for f in range(ini,fim+1,passo):
        o=f'{pasta}/{f:04d}.png'
        if os.path.exists(o) and not os.environ.get("REFAZ"): continue
        s.frame_set(f); antes and antes(f); s.render.filepath=o; bpy.ops.render.render(write_still=True); n+=1
    print('FEITO',pasta,n,'quadros em',round(time.time()-t),'s',flush=True)
def chave(o,f,*c): [o.keyframe_insert(k,frame=f) for k in(c or('location','rotation_euler'))]
