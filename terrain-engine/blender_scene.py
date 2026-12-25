"""Render an animated 16:9 terrain flyover in Blender background mode."""
import argparse, json, math, sys
from pathlib import Path
import bpy
from mathutils import Vector

def args():
    argv=sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
    p=argparse.ArgumentParser()
    p.add_argument("--mesh",required=True); p.add_argument("--metadata",required=True)
    p.add_argument("--output",required=True); p.add_argument("--fps",type=int,default=25)
    p.add_argument("--seconds",type=int,default=12); p.add_argument("--resolution",type=int,default=1920)
    return p.parse_args(argv)

def aim(obj,target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()

def main():
    a=args(); meta=json.loads(Path(a.metadata).read_text(encoding="utf-8"))
    bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
    mesh_path=str(Path(a.mesh).resolve())
    if hasattr(bpy.ops.wm,"obj_import"): bpy.ops.wm.obj_import(filepath=mesh_path)
    else: bpy.ops.import_scene.obj(filepath=mesh_path)
    meshes=[o for o in bpy.context.selected_objects if o.type=="MESH"]
    if not meshes: raise RuntimeError("OBJ import produced no mesh.")
    terrain=meshes[0]; terrain.name="DEM_TERRAIN"
    mat=bpy.data.materials.new("GeoVerse Natural Rock"); mat.diffuse_color=(0.34,0.29,0.22,1)
    mat.use_nodes=True; mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(0.25,0.22,0.17,1)
    mat.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value=0.88
    terrain.data.materials.append(mat)
    for poly in terrain.data.polygons: poly.use_smooth=True
    sx=float(meta["scene_width"]); sy=float(meta["scene_depth"]); sz=max(float(meta["scene_height"]),2)
    span=max(sx,sy); bpy.ops.object.camera_add()
    cam=bpy.context.object; cam.name="GeoVerse Flyover Camera"; bpy.context.scene.camera=cam
    poses=[(Vector((-sx*.42,-sy*.82,sz+span*.62)),Vector((-sx*.12,0,0))),
           (Vector((sx*.05,-sy*.60,sz+span*.48)),Vector((sx*.05,0,0))),
           (Vector((sx*.42,-sy*.22,sz+span*.55)),Vector((sx*.18,0,0)))]
    scene=bpy.context.scene
    scene.render.engine="BLENDER_EEVEE_NEXT" if hasattr(bpy.types,"BLENDER_EEVEE_NEXT") else "BLENDER_EEVEE"
    scene.render.resolution_x=a.resolution; scene.render.resolution_y=int(a.resolution*9/16)
    scene.render.resolution_percentage=100; scene.render.fps=a.fps
    scene.frame_start=1; scene.frame_end=max(2,a.fps*a.seconds)
    for idx,(pos,look) in enumerate(poses):
        frame=1+idx*(scene.frame_end-1)//2
        cam.location=pos; aim(cam,look)
        cam.keyframe_insert(data_path="location",frame=frame); cam.keyframe_insert(data_path="rotation_euler",frame=frame)
    if cam.animation_data and cam.animation_data.action:
        for fc in cam.animation_data.action.fcurves:
            for kp in fc.keyframe_points: kp.interpolation="BEZIER"
    bpy.ops.object.light_add(type="AREA",location=(-sx*.4,-sy*.5,sz+span))
    light=bpy.context.object; light.data.energy=4500; light.data.shape="DISK"; light.data.size=span*.8; aim(light,(0,0,0))
    world=bpy.data.worlds.new("GeoVerse Sky") if not bpy.data.worlds else bpy.data.worlds[0]
    scene.world=world; world.use_nodes=True
    world.node_tree.nodes["Background"].inputs[0].default_value=(0.035,0.055,0.08,1)
    world.node_tree.nodes["Background"].inputs[1].default_value=0.6
    bpy.ops.object.text_add(location=(-sx*.43,-sy*.48,sz*.65))
    title=bpy.context.object; title.name="GeoVerse Title"; title.data.body=str(meta.get("title","GEOVERSE TERRAIN")).upper()[:48]
    title.data.size=span*.035; title.rotation_euler=(math.radians(90),0,0); title.data.materials.append(mat)
    scene.render.image_settings.file_format="FFMPEG"; scene.render.ffmpeg.format="MPEG4"
    scene.render.ffmpeg.codec="H264"; scene.render.filepath=str(Path(a.output).resolve())
    scene.render.image_settings.color_mode="RGB"; scene.view_settings.view_transform="Standard"
    scene.frame_set(1)
    bpy.ops.wm.save_as_mainfile(filepath=str(Path(a.output).with_suffix(".blend").resolve()))
    bpy.ops.render.render(animation=True)
    print("GeoVerse terrain render completed:",a.output)

if __name__=="__main__": main()
