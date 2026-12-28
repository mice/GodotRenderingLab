#!/usr/bin/env python3
"""Verify source data manifest, geometry accessors/indices, PNG dimensions and alpha."""
import hashlib
import json
from pathlib import Path
import struct
import zlib

ROOT = Path(__file__).resolve().parents[1]
data = json.loads((ROOT / "assets/manifest.json").read_text())
assert len({item["id"] for item in data["materials"]}) == len(data["materials"])
mat_ids = {item["id"] for item in data["materials"]}
tex_ids = {item["id"] for item in data["textures"]}
checked = 0

def file_bytes(entry):
    global checked
    b = (ROOT / entry["path"]).read_bytes()
    assert hashlib.sha256(b).hexdigest() == entry["sha256"], entry["path"]
    checked += 1
    return b

for entry in data["meshes"]:
    b = file_bytes(entry)
    magic, version, length = struct.unpack_from("<4sII", b)
    assert magic == b"glTF" and version == 2 and length == len(b), entry["id"]
    jlen, typ = struct.unpack_from("<I4s", b, 12)
    assert typ == b"JSON"
    doc = json.loads(b[20:20+jlen])
    blen, typ = struct.unpack_from("<I4s", b, 20+jlen)
    assert typ == b"BIN\0" and 28+jlen+blen == len(b)
    bin_data = b[28+jlen:]
    assert doc["buffers"][0]["byteLength"] <= len(bin_data)
    for a in doc["accessors"]:
        v=doc["bufferViews"][a["bufferView"]]
        assert v["byteOffset"]%4==0 and v["byteOffset"]+v["byteLength"] <= len(bin_data)
    prims=doc["meshes"][0]["primitives"]
    assert len(prims)==len(entry["surfaces"]), entry["id"]
    for prim, s in zip(prims,entry["surfaces"]):
        attr=prim["attributes"]
        n=doc["accessors"][attr["POSITION"]]["count"]
        assert n == s["vertices"] and all(doc["accessors"][attr[key]]["count"] == n for key in ("NORMAL","TANGENT","TEXCOORD_0"))
        if "indices" in prim:
            a=doc["accessors"][prim["indices"]]
            v=doc["bufferViews"][a["bufferView"]]
            idx=struct.unpack_from("<"+"H"*a["count"],bin_data,v["byteOffset"])
            assert len(idx)==s["indices"] and max(idx)<n and a["count"]%3==0
        else:
            assert s["indices"]==0 and n%3==0
        assert s["material"] in mat_ids
    print("GLB",entry["id"],"surfaces=",len(prims))

for entry in data["textures"]:
    b=file_bytes(entry)
    assert b[:8]==b"\x89PNG\r\n\x1a\n"
    w,h,depth,mode,*_=struct.unpack_from(">IIBBBBB",b,16)
    assert (w,h)==(entry["width"],entry["height"]) and depth==8 and mode==6
    offset=8; idat=b""
    while offset<len(b):
        count,kind=struct.unpack_from(">I4s",b,offset)
        chunk=b[offset+8:offset+8+count]
        crc=struct.unpack_from(">I",b,offset+8+count)[0]
        assert zlib.crc32(kind+chunk)&0xffffffff==crc
        if kind==b"IDAT":idat+=chunk
        offset+=count+12
    raw=zlib.decompress(idat)
    row_bytes=1+4*w
    assert len(raw)==row_bytes*h
    assert all(raw[i*row_bytes]==0 for i in range(h))
    alphas={raw[y*row_bytes+4+4*x] for y in range(h) for x in range(w)}
    if entry["id"] in ("alpha_mask","tree_leaves_alpha"):
        assert alphas=={0,255}, entry["id"]
    elif entry["id"]=="alpha_gradient":
        assert 0 in alphas and 255 in alphas and len(alphas)>32
    else:
        assert alphas=={255}
    print("PNG",entry["id"],f"{w}x{h}","alpha_values=",len(alphas))

for entry in data["materials"]:
    file_bytes(entry)
    for key in ("albedo_texture","normal_texture"):
        assert entry[key] is None or entry[key] in tex_ids
for entry in data["exact_meshes"]:
    assert (ROOT/entry["path"]).is_file(), entry["id"]
print("SOURCE_ASSET_VALIDATION PASS hashed=",checked,"exact_files=",len(data["exact_meshes"]))
