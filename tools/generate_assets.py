#!/usr/bin/env python3
"""Generate original deterministic GLB/PNG assets. Python 3 stdlib only."""
from pathlib import Path
import hashlib
import json
import math
import struct
import zlib

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
catalog = {"schema_version": 1, "meshes": [], "textures": [], "materials": [], "exact_meshes": [
    {"id": "exact_triangle", "path": "assets/meshes/exact/triangle.tres", "primitive": "triangles", "vertices": 3, "indices": 0},
    {"id": "exact_quad_indexed", "path": "assets/meshes/exact/quad_indexed.tres", "primitive": "triangles", "vertices": 4, "indices": 6},
    {"id": "exact_quad_non_indexed", "path": "assets/meshes/exact/quad_non_indexed.tres", "primitive": "triangles", "vertices": 6, "indices": 0},
    {"id": "exact_lines", "path": "assets/meshes/exact/lines.tres", "primitive": "lines", "vertices": 4, "indices": 0},
    {"id": "exact_points", "path": "assets/meshes/exact/points.tres", "primitive": "points", "vertices": 3, "indices": 0},
]}

def write(rel, data):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)
    return hashlib.sha256(data).hexdigest()

def vec_add(a,b): return tuple(x+y for x,y in zip(a,b))
def vec_sub(a,b): return tuple(x-y for x,y in zip(a,b))
def vec_mul(a,k): return tuple(x*k for x in a)
def cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def normalize(a):
    n=math.sqrt(sum(x*x for x in a))
    return tuple(x/n for x in a)
def vertex(p,n,uv,t): return (tuple(p),tuple(n),tuple(uv),tuple(t)+(1.0,))

def surface(slot, vertices, indices):
    return {"slot":slot,"vertices":vertices,"indices":indices}

def face(points, uv=None):
    uv=uv or ([(0,0),(1,0),(0.5,1)] if len(points)==3 else [(0,0),(1,0),(1,1),(0,1)])
    n=normalize(cross(vec_sub(points[1],points[0]),vec_sub(points[2],points[0])))
    t=normalize(vec_sub(points[1],points[0]))
    return [vertex(p,n,a,t) for p,a in zip(points,uv)], [0,1,2] if len(points)==3 else [0,1,2,0,2,3]

def merge(slot, parts):
    vertices, indices=[],[]
    for v,i in parts:
        indices.extend(k+len(vertices) for k in i)
        vertices.extend(v)
    return surface(slot,vertices,indices)

def box(size=(1,1,1), center=(0,0,0), slot="default"):
    parts=[]
    for n,u,v in [
        ((0,0,1),(1,0,0),(0,1,0)),
        ((0,0,-1),(-1,0,0),(0,1,0)),
        ((1,0,0),(0,0,-1),(0,1,0)),
        ((-1,0,0),(0,0,1),(0,1,0)),
        ((0,1,0),(1,0,0),(0,0,-1)),
        ((0,-1,0),(1,0,0),(0,0,1))]:
        def p(s,t):
            return tuple(center[i]+size[i]*.5*(n[i]+u[i]*s+v[i]*t) for i in range(3))
        parts.append(face([p(-1,-1),p(1,-1),p(1,1),p(-1,1)]))
    return merge(slot,parts)

def sphere(slot="default", longitude=24, latitude=12):
    vs=[]; ix=[]
    for j in range(latitude+1):
        theta=math.pi*j/latitude
        for i in range(longitude+1):
            phi=2*math.pi*i/longitude
            n=(math.sin(theta)*math.cos(phi),math.cos(theta),math.sin(theta)*math.sin(phi))
            t=(-math.sin(phi),0,math.cos(phi))
            vs.append(vertex(vec_mul(n,.5),n,(i/longitude,j/latitude),t))
    w=longitude+1
    for j in range(latitude):
        for i in range(longitude):
            a=j*w+i; b=a+w; c=b+1; d=a+1
            # Outward winding: phi then theta.
            if j>0: ix.extend((a,d,b))
            if j<latitude-1: ix.extend((d,c,b))
    return surface(slot,vs,ix)

def glb(rel, surfaces, purpose, bindings, double_sided=()):
    data=bytearray(); views=[]; acc=[]
    def append(values, fmt, ctype, typ, target, bounds=False):
        flat=[x for v in values for x in (v if isinstance(v,(tuple,list)) else (v,))]
        raw=struct.pack("<"+fmt*len(flat),*flat)
        while len(data)%4:data.append(0)
        offset=len(data); data.extend(raw)
        view=len(views); views.append({"buffer":0,"byteOffset":offset,"byteLength":len(raw),"target":target})
        a={"bufferView":view,"componentType":ctype,"count":len(values),"type":typ}
        if bounds:
            a["min"]=[min(v[j] for v in values) for j in range(3)]
            a["max"]=[max(v[j] for v in values) for j in range(3)]
        acc.append(a); return len(acc)-1
    materials=[]; primitives=[]; stats=[]
    for s in surfaces:
        vs, ix, slot=s["vertices"],s["indices"],s["slot"]
        mi=len(materials)
        materials.append({"name":slot,"pbrMetallicRoughness":{"baseColorFactor":[.8,.8,.8,1],"metallicFactor":0,"roughnessFactor":.7},"doubleSided":slot in double_sided})
        prim={"attributes":{
            "POSITION":append([v[0] for v in vs],"f",5126,"VEC3",34962,True),
            "NORMAL":append([v[1] for v in vs],"f",5126,"VEC3",34962),
            "TEXCOORD_0":append([v[2] for v in vs],"f",5126,"VEC2",34962),
            "TANGENT":append([v[3] for v in vs],"f",5126,"VEC4",34962)},
            "material":mi,"mode":4}
        if ix: prim["indices"]=append(ix,"H",5123,"SCALAR",34963)
        primitives.append(prim)
        stats.append({"slot":slot,"vertices":len(vs),"indices":len(ix),"material":bindings[mi]})
    name=Path(rel).stem
    obj={"asset":{"version":"2.0","generator":"GodotRenderingLab deterministic generator"},
        "scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"name":name,"mesh":0}],
        "meshes":[{"name":name,"primitives":primitives}],"materials":materials,
        "buffers":[{"byteLength":len(data)}],"bufferViews":views,"accessors":acc}
    js=json.dumps(obj,separators=(",",":"),ensure_ascii=True).encode()
    js+=b" " * ((-len(js))%4); data.extend(b"\0"*((-len(data))%4))
    out=struct.pack("<4sII",b"glTF",2,12+8+len(js)+8+len(data))+struct.pack("<I4s",len(js),b"JSON")+js+struct.pack("<I4s",len(data),b"BIN\0")+data
    sha=write(rel,out)
    catalog["meshes"].append({"id":name,"path":rel,"purpose":purpose,"surfaces":stats,"sha256":sha})

def gen_meshes():
    p="assets/meshes/primitives/"
    m="assets/meshes/models/"
    v,ix=face([(-.5,-.5,0),(.5,-.5,0),(0,.5,0)])
    glb(p+"triangle.glb",[surface("default",v,[])],"non-indexed input; use exact fixture for actual draw semantics",["opaque_red"])
    v,ix=face([(-.5,-.5,0),(.5,-.5,0),(.5,.5,0),(-.5,.5,0)])
    glb(p+"quad_indexed.glb",[surface("default",v,ix)],"indexed input",["checker"])
    glb(p+"quad_non_indexed.glb",[surface("default",[v[i] for i in ix],[])],"visually identical non-indexed input",["checker"])
    glb(p+"cube.glb",[box()],"24-vertex cube for instancing, sorting and occlusion",["opaque_blue"])
    glb(p+"sphere.glb",[sphere()],"low-poly sphere for lighting and transparency",["lit_neutral"])
    glb(m+"crate.glb",[box((1.2,1.2,1.2),(0,.6,0),"wood")],"textured single-surface model",["crate"])
    # Build the house as two distinct surfaces, with outward face winding.
    walls=box((1.5,1.1,1.2),(0,.55,0),"walls")
    a=(-.85,1.1,.7); b=(.85,1.1,.7); c=(0,1.7,.7)
    d=(-.85,1.1,-.7); e=(.85,1.1,-.7); f=(0,1.7,-.7)
    roof=merge("roof",[face([a,b,c]),face([e,d,f]),face([d,a,c,f]),face([b,e,f,c]),face([d,e,b,a])])
    glb(m+"building.glb",[walls,roof],"two material surfaces, walls and roof",["building_walls","building_roof"])
    trunk=box((.24,1.6,.24),(0,.8,0),"trunk")
    foliage=merge("leaves",[face([(-.9,.8,0),(.9,.8,0),(.9,2.6,0),(-.9,2.6,0)]),
                            face([(0,.8,.9),(0,.8,-.9),(0,2.6,-.9),(0,2.6,.9)])])
    glb(m+"tree.glb",[trunk,foliage],"opaque trunk and double-sided foliage cutout",["tree_trunk","tree_leaves"],("leaves",))

def png(rel,w,h,fn,purpose):
    # Deterministic RGBA PNG, filter 0, no external image dependencies.
    def chunk(kind,body):
        return struct.pack(">I",len(body))+kind+body+struct.pack(">I",zlib.crc32(kind+body)&0xffffffff)
    raw=b"".join(b"\0"+bytes(c for x in range(w) for c in fn(x,y,w,h)) for y in range(h))
    out=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,6,0,0,0))+chunk(b"IDAT",zlib.compress(raw,9))+chunk(b"IEND",b"")
    catalog["textures"].append({"id":Path(rel).stem,"path":rel,"width":w,"height":h,"format":"RGBA8","purpose":purpose,"sha256":write(rel,out)})
def rgba(c,a=255):return (*c,a)
def noise(x,y):return ((x*113+y*37+(x*y)*13)%23)-11
def crate(x,y,w,h):
    edge=min(x,y,w-1-x,h-1-y)<w//12
    diagonal=abs(x-y)<w//18 or abs(x+y-(w-1))<w//18
    plank=y%(h//6)<3
    n=noise(x,y)
    base=(136,83,39) if edge or diagonal else (91,54,28) if plank else (174,109,56)
    return rgba(tuple(max(0,min(255,c+n)) for c in base))
def walls(x,y,w,h):
    row=y//32; off=x+32*(row%2)
    is_mortar=(y%32<3 or off%64<3)
    # one centered blue window and a lower centered door within each face tile.
    if w*.35<x<w*.65 and h*.18<y<h*.43:
        return rgba((64,101,126) if abs(x-w/2)>3 else (214,208,175))
    if w*.4<x<w*.6 and h*.64<y: return rgba((80,49,36))
    n=noise(x,y)
    return rgba((183,170,147) if is_mortar else (158+n,108+n,81+n))
def roof(x,y,w,h):
    band=(y//24)%2
    if y%24<3 or (x+16*band)%32<2:return rgba((65,45,40))
    n=noise(x,y)
    return rgba((133+n,70+n,57+n))
def trunk(x,y,w,h):
    n=noise(x,y)
    ridge=(x+int(5*math.sin(y/13)))%23<4
    return rgba((75+n,48+n,30+n) if ridge else (124+n,79+n,42+n))
def leaves(x,y,w,h):
    u=(x+.5)/w*2-1; v=(y+.5)/h*2-1
    # foliage crown built from several intersecting leaf-shaped lobes
    mask=min(((u-a)/r)**2+((v-b)/s)**2 for a,b,r,s in [(0,-.38,.54,.54),(-.38,-.02,.53,.48),(.38,-.02,.53,.48),(0,.28,.68,.52)])
    alpha=255 if mask<=1 else 0
    vein=abs(u)<.035 or abs(abs(u)-abs(v+.18)*.7)<.025
    n=noise(x,y)
    return rgba((62+n,122+n,51+n) if vein else (36+n,146+n,63+n),alpha)
def normal(x,y,w,h):
    vx=.24*math.cos(x*math.tau/w*4); vy=.24*math.sin(y*math.tau/h*4)
    vz=math.sqrt(1-vx*vx-vy*vy)
    return (round((vx*.5+.5)*255),round((vy*.5+.5)*255),round((vz*.5+.5)*255),255)

def gen_textures():
    p="assets/textures/"
    png(p+"uv_checker.png",256,256,lambda x,y,w,h:rgba((225,225,225) if (x//32+y//32)%2==0 else (40,40,40)),"UV tiling and sampling")
    png(p+"crate_albedo.png",512,512,crate,"crate plank and bracing pattern")
    png(p+"building_walls_albedo.png",512,512,walls,"wall brick/window pattern")
    png(p+"building_roof_albedo.png",256,256,roof,"roof tile bands")
    png(p+"tree_trunk_albedo.png",256,256,trunk,"bark pattern")
    png(p+"tree_leaves_alpha.png",256,256,leaves,"binary-alpha foliage silhouette")
    png(p+"alpha_mask.png",64,64,lambda x,y,w,h:rgba((40,160,80),255 if (x-w/2)**2+(y-h/2)**2<(w*.38)**2 else 0),"binary alpha cutout")
    png(p+"alpha_gradient.png",128,128,lambda x,y,w,h:rgba((40,150,225),round(x/(w-1)*255)),"blended alpha gradient")
    png(p+"normal_waves.png",256,256,normal,"synthetic tangent-space normal map")

def mat(name, color=(1,1,1,1), *, texture=None, normal_tex=None, unlit=False, alpha=None, double=False):
    # Text Godot resources with stable paths; materials are shared by id.
    ext=[]
    if texture:ext.append(f'[ext_resource type="Texture2D" path="res://assets/textures/{texture}.png" id="1"]')
    if normal_tex:ext.append(f'[ext_resource type="Texture2D" path="res://assets/textures/{normal_tex}.png" id="2"]')
    lines=[f'[gd_resource type="StandardMaterial3D" load_steps={len(ext)+1} format=3]',"",*ext,"","[resource]",f'resource_name = "{name}"']
    if unlit:lines.append("shading_mode = 0")
    if alpha=="blend":lines.append("transparency = 1")
    if alpha=="cutout":lines.extend(["transparency = 2","alpha_scissor_threshold = 0.5"])
    if double:lines.append("cull_mode = 2")
    lines.extend([f'albedo_color = Color({", ".join(str(x) for x in color)})',"roughness = 0.8"])
    if texture:lines.append('albedo_texture = ExtResource("1")')
    if normal_tex:lines.extend(['normal_enabled = true','normal_texture = ExtResource("2")'])
    rel=f"assets/materials/{name}.tres"
    sha=write(rel,("\n".join(lines)+"\n").encode())
    catalog["materials"].append({"id":name,"path":rel,"albedo_texture":texture,"normal_texture":normal_tex,"alpha_mode":alpha or "opaque","unlit":unlit,"double_sided":double,"sha256":sha})

def gen_materials():
    mat("opaque_red",(.9,.12,.12,1),unlit=True)
    mat("opaque_green",(.12,.8,.26,1),unlit=True)
    mat("opaque_blue",(.15,.38,.9,1),unlit=True)
    mat("lit_neutral",(.72,.75,.8,1))
    mat("checker",texture="uv_checker",unlit=True,double=True)
    mat("crate",texture="crate_albedo")
    mat("building_walls",texture="building_walls_albedo")
    mat("building_roof",texture="building_roof_albedo")
    mat("tree_trunk",texture="tree_trunk_albedo")
    mat("tree_leaves",texture="tree_leaves_alpha",alpha="cutout",double=True)
    mat("alpha_cutout",texture="alpha_mask",alpha="cutout",unlit=True,double=True)
    mat("alpha_gradient",texture="alpha_gradient",alpha="blend",unlit=True,double=True)
    mat("glass",(.25,.65,.95,.38),alpha="blend",double=True)
    mat("normal_test",texture="uv_checker",normal_tex="normal_waves")

if __name__=="__main__":
    gen_meshes();gen_textures();gen_materials()
    write("assets/manifest.json",(json.dumps(catalog,indent=2,ensure_ascii=False)+"\n").encode())
    print(f"Generated {len(catalog['meshes'])} GLB, {len(catalog['textures'])} PNG, {len(catalog['materials'])} materials.")
