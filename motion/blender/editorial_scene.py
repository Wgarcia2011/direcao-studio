"""Executar somente no Blender: cena procedural sintética, sem editor de montagem."""
import argparse
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector


def linear_color(value):
    values = [int(value[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in values) + (1,)


def material(name, color, emission=False):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = linear_color(color)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = linear_color(color)
    shader.inputs['Roughness'].default_value = .42
    shader.inputs['Metallic'].default_value = .08
    if emission:
        shader.inputs['Emission Color'].default_value = linear_color(color)
        shader.inputs['Emission Strength'].default_value = 1
        shader.inputs['Base Color'].default_value = (0, 0, 0, 1)
    return mat


def text_object(name, text, location, size, font, mat, parent=None):
    data = bpy.data.curves.new(name, 'FONT')
    data.body = text
    data.size = size
    data.font = font
    data.space_line = 1.12
    data.extrude = 0
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.data.materials.append(mat)
    if parent:
        obj.parent = parent
    return obj


def build(folder):
    p = json.loads((folder / 'plano.local.json').read_text(encoding='utf-8'))
    identity = json.loads((folder / 'tokens.json').read_text(encoding='utf-8'))
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if hasattr(bpy.context.preferences.filepaths, 'file_preview_type'):
        bpy.context.preferences.filepaths.file_preview_type = 'NONE'
    scene = bpy.context.scene
    scene.render.engine = 'BLENDER_EEVEE'
    scene.eevee.taa_render_samples = 24
    scene.render.resolution_x = p['width']
    scene.render.resolution_y = p['height']
    scene.render.resolution_percentage = 100
    scene.render.fps = p['fps']
    scene.frame_start = 1
    scene.frame_end = round(p['duration'] * p['fps'])
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA' if p['transparent'] else 'RGB'
    scene.render.film_transparent = p['transparent']
    scene.render.filepath = str(folder / 'frames') + '/'
    scene.view_settings.view_transform = 'Standard'
    scene.world = bpy.data.worlds.new('Mundo editorial')
    scene.world.use_nodes = True
    scene.world.node_tree.nodes['Background'].inputs[0].default_value = linear_color(identity['colors']['ink'])
    scene.world.node_tree.nodes['Background'].inputs[1].default_value = .35
    ink = material('Tinta', identity['colors']['ink'])
    paper = material('Papel', identity['colors']['paper'])
    accent = material('Vermelho queimado', identity['colors']['accent'])
    label_mat = material('Texto papel', identity['colors']['paper'], emission=True)
    small_mat = material('Texto secundário', identity['colors']['paper'], emission=True)
    fonts = {role: bpy.data.fonts.load(str(next((folder / 'assets').glob(role + '.*')))) for role in ('display', 'sans', 'mono')}
    # Um sinal editorial abstrato, feito só de cubos. Nenhuma mídia externa.
    bpy.ops.object.empty_add(location=(1.7, 0, .15))
    rig = bpy.context.object
    rig.name = 'Sinal editorial / animacao'
    def parent_world(obj, parent):
        bpy.context.view_layer.update()
        world = obj.matrix_world.copy()
        obj.parent = parent
        obj.matrix_world = world

    def box(name, location, dimensions, mat, parent=rig):
        bpy.ops.mesh.primitive_cube_add(size=1, location=location)
        obj = bpy.context.object
        obj.name = name
        obj.dimensions = dimensions
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        bevel = obj.modifiers.new('Arestas suaves', 'BEVEL')
        bevel.width = .07
        bevel.segments = 5
        obj.modifiers.new('Normais', 'WEIGHTED_NORMAL')
        obj.data.materials.append(mat)
        parent_world(obj, parent)
        return obj

    def ball(name, location, radius, mat):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=radius, location=location)
        obj = bpy.context.object
        obj.name = name
        obj.data.materials.append(mat)
        for polygon in obj.data.polygons:
            polygon.use_smooth = True
        parent_world(obj, rig)
        return obj

    if p['subject'] == 'personagem':
        box('Tronco', (1.7, 0, 1.65), (.8, .55, 1.05), accent)
        box('Perna esquerda', (1.44, 0, .62), (.29, .4, 1.1), paper)
        box('Perna direita', (1.96, 0, .62), (.29, .4, 1.1), paper)
        ball('Cabeça', (1.7, 0, 2.66), .46, paper)
        ball('Olho esquerdo', (1.53, -.421, 2.74), .045, ink)
        ball('Olho direito', (1.85, -.421, 2.74), .045, ink)
        box('Braço esquerdo', (1.12, 0, 1.65), (.25, .34, .95), paper)
        bpy.ops.object.empty_add(location=(2.22, 0, 2.08))
        shoulder = bpy.context.object
        shoulder.name = 'Ombro / pivô do aceno'
        parent_world(shoulder, rig)
        box('Braço do aceno', (2.22, 0, 1.65), (.25, .34, .95), paper, shoulder)
        for fraction, angle in [(0, -130), (.25, -165), (.5, -130), (.75, -165), (1, -130)]:
            shoulder.rotation_euler.y = math.radians(angle)
            shoulder.keyframe_insert(data_path='rotation_euler', frame=1 + round((scene.frame_end - 1) * fraction))
    elif p['subject'] == 'texto':
        model = text_object('Texto extrudado', 'CRIE', (1.7, 0, 1.15), .85, fonts['sans'], accent)
        model.data.align_x = 'CENTER'
        model.data.extrude = .14
        model.data.bevel_depth = .012
        model.data.bevel_resolution = 3
        model.rotation_euler.x = math.pi / 2
        parent_world(model, rig)
        box('Base tipográfica', (1.7, 0, .72), (2.75, .8, .14), paper)
    else:
        for i, height in enumerate((2.6, 1.9, 1.2)):
            box(f'Coluna {i + 1}', (1.05 + i * .78, 0, height / 2 + .15), (.52, .75, height), accent if i != 1 else paper)
    # Palco físico preservado no .blend, silencioso e sem sequenciador de vídeo.
    if not p['transparent']:
        bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -.02))
        bpy.context.object.name = 'Palco verde'
        bpy.context.object.data.materials.append(ink)
    bpy.ops.object.camera_add(location=(7, -12, 7))
    camera = bpy.context.object
    target = Vector((0, 0, 1.6))
    camera.rotation_euler = (target - camera.location).to_track_quat('-Z', 'Y').to_euler()
    camera.data.type = 'ORTHO'
    portrait = p['height'] > p['width']
    camera.data.ortho_scale = 9.8 if not portrait else 7.5
    scene.camera = camera
    for name, location, energy, size in [('Principal', (1, -4, 7), 1100, 5), ('Recorte', (5, 3, 5), 1300, 4), ('Preenchimento', (-4, -2, 4), 550, 5)]:
        bpy.ops.object.light_add(type='AREA', location=location)
        light = bpy.context.object
        light.name = name
        light.data.energy = energy
        light.data.shape = 'DISK'
        light.data.size = size
        light.rotation_euler = (Vector((1, 0, 1)) - light.location).to_track_quat('-Z', 'Y').to_euler()
    # Tipografia no plano da câmera: a posição não depende da perspectiva do objeto.
    scale_x = camera.data.ortho_scale / 2
    scale_y = scale_x * p['height'] / p['width']
    left, top = -scale_x * .82, scale_y * .80
    text_object('Marca', p['brand'], (left, top, -8), .14 if not portrait else .19, fonts['sans'], label_mat, camera)
    title_y = .6 if not portrait else -1.8
    title_size = .55 if not portrait else .52
    text_object('Título', p['title'], (left, title_y, -8), title_size, fonts['display'], label_mat, camera)
    subtitle_y = title_y - title_size * 2.7
    text_object('Subtítulo', 'MOTION 3D / BLENDER', (left, subtitle_y, -8), .13 if not portrait else .16, fonts['mono'], small_mat, camera)
    footer = 'FIXTURE SINTÉTICA / REVISÃO PENDENTE' if p['fixture'] else 'AMOSTRA / REVISÃO PENDENTE'
    text_object('Revisão', footer, (left, -scale_y * .84, -8), .10 if not portrait else .13, fonts['mono'], small_mat, camera)
    if portrait:
        rig.location.z += .7
    # Pontos de movimento explícitos e finitos. Sem handlers, relógio ou scripts no .blend.
    end = scene.frame_end
    for frame, angle, rise in [(1, -18, -.18), (round(end * .3), -5, .10), (round(end * .75), 12, .16), (end, 18, 0)]:
        rig.rotation_euler.z = math.radians(angle)
        rig.keyframe_insert(data_path='rotation_euler', frame=frame)
        rig.location.z = (.85 if portrait else .15) + rise
        rig.keyframe_insert(data_path='location', frame=frame)
    scene['direcao_editor'] = 'concat'
    scene['direcao_review'] = 'pending'
    scene['direcao_identity'] = identity['id']
    scene.frame_set(1)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(folder / 'cena.blend'))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--pasta', type=Path, required=True)
    parser.add_argument('--modo', choices=('preparar', 'renderizar'), required=True)
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:])
    folder = args.pasta.resolve()
    if args.modo == 'preparar':
        build(folder)
    else:
        bpy.ops.wm.open_mainfile(filepath=str(folder / 'cena.blend'))
        bpy.context.scene.render.filepath = str(folder / 'frames') + '/'
        bpy.ops.render.render(animation=True)


if __name__ == '__main__':
    main()
