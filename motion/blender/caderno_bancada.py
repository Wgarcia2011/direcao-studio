"""Escala e trastes esquemáticos em 3D, PNG RGBA para composição no caderno."""
import argparse
import json
import math
from pathlib import Path
import sys
import bpy
from mathutils import Vector


def rgba(code):
    channels=[int(code[i:i+2],16)/255 for i in (1,3,5)]
    return tuple(c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4 for c in channels)+(1,)


def mat(name, code, metal=0):
    m=bpy.data.materials.new(name);m.use_nodes=True
    bsdf=m.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value=rgba(code)
    bsdf.inputs['Metallic'].default_value=metal
    bsdf.inputs['Roughness'].default_value=.3 if metal else .5
    return m


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--pasta',type=Path,required=True)
    args=parser.parse_args(sys.argv[sys.argv.index('--')+1:]);folder=args.pasta.resolve()
    if (folder/'cena.blend').exists() or (folder/'frames').exists():
        raise ValueError('Cena ou frames já existem; preserve a versão anterior')
    folder.mkdir(parents=True,exist_ok=True);(folder/'frames').mkdir()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if hasattr(bpy.context.preferences.filepaths,'file_preview_type'):
        bpy.context.preferences.filepaths.file_preview_type='NONE'
    sc=bpy.context.scene;sc.render.engine='BLENDER_EEVEE';sc.eevee.taa_render_samples=24
    sc.render.resolution_x=900;sc.render.resolution_y=600;sc.render.resolution_percentage=100
    sc.render.fps=30;sc.frame_start=1;sc.frame_end=120
    sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    sc.render.filepath=str(folder/'frames')+'/'
    sc.view_settings.view_transform='Standard'
    sc.world=bpy.data.worlds.new('Mundo');sc.world.use_nodes=True
    sc.world.node_tree.nodes['Background'].inputs[0].default_value=rgba('#BBC9F0')
    sc.world.node_tree.nodes['Background'].inputs[1].default_value=.5
    wood=mat('Escala ilustrativa','#382633');metal=mat('Trastes ilustrativos','#C9D9E1',.75)
    edge=mat('Borda da escala','#93694C');gold=mat('Marcadores','#FFE368',.25)
    bpy.ops.object.empty_add(location=(0,0,0));rig=bpy.context.object;rig.name='Escala / movimento'
    def parent(obj):
        bpy.context.view_layer.update();matrix=obj.matrix_world.copy();obj.parent=rig;obj.matrix_world=matrix
    def box(name,loc,size,material):
        bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=size
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        b=o.modifiers.new('Arestas','BEVEL');b.width=.06;b.segments=5
        o.modifiers.new('Normais','WEIGHTED_NORMAL');o.data.materials.append(material);parent(o)
        return o
    box('Escala / sem dimensões reais',(0,0,0),(5.4,1.3,.22),wood)
    box('Base de madeira',(0,0,-.15),(5.45,1.34,.12),edge)
    for i,x in enumerate((-2.05,-1.3,-.55,.2,.95,1.7)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=.038,depth=1.38,location=(x,0,.15),rotation=(math.pi/2,0,0))
        fret=bpy.context.object;fret.name=f'Traste ilustrativo {i+1}';fret.data.materials.append(metal)
        for polygon in fret.data.polygons:polygon.use_smooth=True
        parent(fret)
        # Três trastes se afastam para mostrar o volume, depois assentam.
        z=.15
        for frame,offset in [(1,.18 if i%2 else .38),(42,.35 if i%2 else .6),(95,0),(120,0)]:
            fret.location.z=z+offset;fret.keyframe_insert(data_path='location',frame=frame)
    for x in (-1.65,-.15,1.35):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=.07,location=(x,0,.12))
        marker=bpy.context.object;marker.scale.z=.12;marker.data.materials.append(gold);parent(marker)
    for frame,angle in [(1,-12),(60,5),(120,18)]:
        rig.rotation_euler.z=math.radians(angle);rig.keyframe_insert(data_path='rotation_euler',frame=frame)
    bpy.ops.object.camera_add(location=(5.3,-7.2,6.5));camera=bpy.context.object
    camera.rotation_euler=(Vector((0,0,.1))-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.type='ORTHO';camera.data.ortho_scale=7.6;sc.camera=camera
    for loc,power,size in [((0,-3,6),850,5),((4,3,5),1100,4),((-4,0,3),450,4)]:
        bpy.ops.object.light_add(type='AREA',location=loc);light=bpy.context.object;light.data.energy=power;light.data.size=size
        light.rotation_euler=(Vector((0,0,0))-light.location).to_track_quat('-Z','Y').to_euler()
    sc['scope']='Ilustração esquemática de escala e trastes; não é modelo técnico do produto'
    sc['editor']='concat';sc['reviewStatus']='pending';sc.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(folder/'cena.blend'))
    (folder/'manifest.local.json').write_text(json.dumps({'engine':'blender','editor':'concat','reviewStatus':'pending','frames':120,'fps':30,'width':900,'height':600,'alpha':True,'subject':'escala e trastes esquemáticos'},ensure_ascii=False,indent=2),encoding='utf-8')
    bpy.ops.render.render(animation=True)


if __name__=='__main__':main()
