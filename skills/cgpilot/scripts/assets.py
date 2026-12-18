#!/usr/bin/env python3
"""Find cached assets or Poly Haven entries, fetch one checked bundle, inspect glTF offline."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit, unquote

MIB = 1024**2
API = "https://api.polyhaven.com/"
ALLOWED = {"api.polyhaven.com", "dl.polyhaven.org", "dl.polyhaven.com"}
DATA = Path.home() / "Documents/Codex/cgPilot"
LEGACY_POOL = DATA.parent / "Blender Assets"
CACHE = Path(os.getenv("CGPILOT_ASSET_CACHE") or os.getenv("BLENDER_ASSET_CACHE") or DATA / "Cache").expanduser()
POOL = Path(os.getenv("CGPILOT_ASSET_POOL") or os.getenv("BLENDER_ASSET_POOL")
            or (LEGACY_POOL if LEGACY_POOL.is_dir() else DATA / "Library")).expanduser()
KINDS = {"model": ("models", "models.json"), "texture": ("textures", "ph_textures_index.json"),
         "hdri": ("hdris", "hdris.json")}
EXT = {".glb", ".gltf", ".fbx", ".blend", ".usdz", ".obj", ".abc", ".usd", ".usdc", ".usda",
       ".ma", ".mb", ".c4d", ".hip", ".hiplc", ".hipnc", ".max", ".3dm", ".stl", ".ply"}
ID = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,112}")

def require(test, message):
    if not test:
        raise ValueError(message)

def read_json(p):
    require(p.stat().st_size <= 16*MIB, f"oversized metadata {p.name}")
    return json.loads(p.read_bytes())

def request(url, cap):
    u = urlsplit(url)
    require(u.scheme == "https" and u.netloc in ALLOWED and not u.fragment, "untrusted source")
    data = subprocess.check_output(["curl", "-q", "--fail", "--silent", "--show-error",
            "--proto", "=https", "--max-time", "24", "--connect-timeout", "6",
            "--max-filesize", str(cap), "--user-agent", "cgPilot-Scout/1.0 (Poly Haven assets)",
            "--url", url])
    require(len(data) <= cap, "oversized response")
    return data

def words(value):
    return re.findall(r"[^\W_]+", value.casefold())

def catalog(kind, online):
    entity, name = KINDS[kind]
    f = CACHE / "maps" / name
    if online:
        return json.loads(request(API + "assets?t=" + entity, 12*MIB))
    return read_json(f) if f.is_file() else {}

def library_entries(root, kind):
    """Keep prepared bundles together and find standalone files at any depth."""
    extensions = {
        "model": EXT,
        "texture": {".jpg", ".jpeg", ".exr", ".png", ".tif", ".tiff", ".webp"},
        "hdri": {".hdr", ".exr"},
    }[kind]
    for base, dirs, files in os.walk(root, followlinks=False):
        dirs[:] = sorted(d for d in dirs if not d.startswith("."))
        manifest = Path(base) / "source.json"
        if "source.json" in files and not manifest.is_symlink() and manifest.is_file():
            try:
                data = read_json(manifest)
                if isinstance(data, dict) and data.get("provider") == "Poly Haven":
                    key = data["id"]
                    require(data["kind"] in KINDS and ID.fullmatch(key), "invalid bundle identity")
                    require(isinstance(data["source"], str) and data["source"].strip(), "missing source")
                    if data["kind"] == kind:
                        yield key, key.replace("_", " "), [], {
                            "file": str(manifest.parent), "source": data["source"],
                            "author": data.get("author"), "license_label": "CC0",
                            "status": "previously staged, verify before use"}
                    dirs.clear()
                    continue
            except (ValueError, TypeError, KeyError, OSError):
                pass
        for filename in sorted(files):
            f = Path(base) / filename
            if filename.startswith(".") or f.suffix.lower() not in extensions:
                continue
            if not f.is_symlink() and f.is_file():
                yield f.stem, filename, [f.parent.name], {
                    "file": str(f), "status": "user folder, check rights and contents"}

def entries(kind, online):
    if kind == "model":
        for path in sorted((CACHE/"library").glob("*.glb")):
            key, _, num = path.stem.rpartition("_")
            meta = path.with_name(key+"_api.json")
            if not (meta.is_file() and num.isdigit()):
                continue
            results = read_json(meta).get("results", [])
            if int(num) >= len(results):
                continue
            item = results[int(num)]
            if not re.fullmatch("[a-f0-9]{32}", item.get("uid", "")):
                continue
            yield path.stem, item["name"], [t.get("name", "") for t in item.get("tags", []) if isinstance(t,dict)], {
                "file": str(path), "MiB": round(path.stat().st_size/MIB, 2),
                "source": "https://sketchfab.com/models/" + item["uid"],
                "author": item["user"]["displayName"], "license_label": (item.get("license") or {}).get("label"),
                "status": "local glb, verify metadata against source"}
    if kind == "texture":
        for path in sorted((CACHE/"maps").glob("Asphalt*_Color.jpg")):
            key = path.name.split("_")[0]
            yield key, key, ["asphalt","road","pavement"], {"file": str(path), "source": "https://ambientcg.com/a/"+key,
                  "maps": sorted(p.stem.split("_")[-1] for p in path.parent.glob(key+"_*.jpg")), "status":"local maps"}
    cached_path = {
        "model": "props/{}/geometry.gltf",
        "texture": "maps/{}_diffuse.jpg",
        "hdri": "maps/{}.hdr",
    }[kind]
    for key, row in catalog(kind, online).items():
        if not ID.fullmatch(key):
            continue
        meta = {"source":"https://polyhaven.com/a/"+key, "author":list(row.get("authors",{})),
                "license_label":"CC0", "status":"catalog only"}
        for k in ("polycount", "dimensions"):
            if k in row:
                meta[k] = row[k]
        local = CACHE / cached_path.format(key)
        if local.is_file():
            meta.update(file=str(local),status="cache, check bundle before import")
        yield key, row.get("name",key), (row.get("tags") or []) + (row.get("categories") or []), meta

def find(args):
    q = set(words(args.query))
    require(q, "empty query")
    matches = []
    def add(key, title, tags, meta, *, library=False):
        names = set(words(key+" "+title))
        terms = names | set(words(" ".join(tags)))
        if "silverado" in names:
            terms.update(("pickup","truck","car"))
        if names & {"cadillac","fleetwood","wagon"}:
            terms.update(("car","vehicle"))
        if "cadillac" in names:
            terms.add("sedan")
        if not q <= terms:
            return
        rank = (library, "file" in meta, key.casefold() == args.query.casefold(), len(names & q), -len(names))
        matches.append((rank, {"id":key, "name":title, **meta}))
    folder = args.folder_only or args.folder
    roots = []
    if folder:
        require(not (args.folder_only and (args.folder or args.online)), "folder-only excludes other sources")
        root = folder.expanduser().resolve(strict=True)
        require(root.is_dir(), "folder required")
        roots.append(root)
    if not args.folder_only and POOL.is_dir() and POOL.resolve() not in roots:
        roots.append(POOL.resolve())
    for root in roots:
        for row in library_entries(root, args.kind):
            add(*row, library=True)
    if not args.folder_only:
        for row in entries(args.kind,args.online):
            add(*row)
    matches.sort(key=lambda i:i[0],reverse=True)
    best = {}
    local_sources = set()
    for _,entry in matches:
        source = entry.get("source")
        # Two on-disk resolutions can share a URL. Suppress only the extra listing.
        if "file" in entry:
            best.setdefault(entry["file"], entry)
            if isinstance(source, str):
                local_sources.add(source)
        elif source not in local_sources:
            best.setdefault(source, entry)
    return list(best.values())[:args.limit]

def relative(name):
    name = unquote(name)
    require(all(re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_. +()-]*", part) for part in name.split("/")),
            "unsafe or unsupported relative URI")
    return Path(name)

def probe(path):
    size = path.stat().st_size
    binary = path.suffix.lower()==".glb"
    if binary:
        with path.open("rb") as f:
            magic, version, length, n, typ = struct.unpack("<4sIIII",f.read(20))
            require((magic,version,length,typ)==(b"glTF",2,size,0x4e4f534a) and n<=16*MIB and 20+n<=size,"invalid GLB header")
            doc = json.loads(f.read(n))
            if doc.get("buffers") and "uri" not in doc["buffers"][0]:
                length, typ = struct.unpack("<II",f.read(8))
                require(typ==0x004e4942 and doc["buffers"][0]["byteLength"]<=length<=size-f.tell(), "invalid GLB binary buffer")
    else:
        require(path.suffix.lower()==".gltf", "probe reads GLB and glTF only")
        doc = read_json(path)
    require(doc["asset"]["version"]=="2.0", "expected glTF 2.0")
    issues = []
    for group in ("buffers","images"):
        for i,item in enumerate(doc.get(group,[])):
            uri = item.get("uri")
            if not uri:
                if not ((group=="buffers" and binary and i==0) or (group=="images" and "bufferView" in item)):
                    issues.append(f"{group}[{i}] has no data")
                continue
            if uri.startswith("data:"):
                continue
            rel = relative(uri)
            f = path.parent/rel
            require(path.parent.resolve() in f.resolve().parents, "resource escapes model folder")
            if not f.is_file() or f.stat().st_size < max(1,item.get("byteLength",0)):
                issues.append(str(rel))
    tris = primitives = uv = normals = 0
    for m in doc.get("meshes",[]):
        for p in m["primitives"]:
            attrs=p["attributes"]
            primitives+=1
            uv+=int("TEXCOORD_0" in attrs)
            normals+=int("NORMAL" in attrs)
            n=doc["accessors"][p.get("indices",attrs["POSITION"])]["count"]
            mode=p.get("mode",4)
            tris += n//3 if mode==4 else max(0,n-2) if mode in (5,6) else 0
    return {"file": str(path),"MiB_main":round(size/MIB,2),"mesh_triangles_before_instances":tris,
            "primitives":primitives,"with_uv0":uv,"with_normals":normals,
            **{k:len(doc.get(k,[])) for k in ("meshes","images","materials","animations","skins")},
            "required_extensions":doc.get("extensionsRequired",[]),"missing_or_short":issues}

def bundle(meta, kind, size, lossless=False):
    if kind=="model":
        main = meta["gltf"][size]["gltf"]
        yield "geometry.gltf", main
        for name, rec in main.get("include",{}).items():
            require(relative(name).suffix.lower() in {".jpg",".png",".jpeg",".bin",".webp"},"unexpected sidecar type")
            yield name, rec
    elif kind=="hdri":
        yield "environment.hdr", meta["hdri"][size]["hdr"]
    else:
        for channel in ("Diffuse","Rough","nor_gl","Metal","AO","Displacement","Alpha"):
            variants = meta.get(channel,{}).get(size,{})
            order = ("png","jpg") if lossless or channel=="Alpha" else ("jpg","png")
            typ = next((t for t in order if t in variants),None)
            if typ:
                yield channel+"."+typ, variants[typ]
            else:
                require(channel not in ("Diffuse","Rough","nor_gl"),"incomplete PBR set, missing "+channel)

def valid(data, rec):
    return len(data)==rec["size"] and hashlib.md5(data).hexdigest()==rec["md5"]

def lookup(folder, key, rel, rec):
    urlname = Path(urlsplit(rec["url"]).path).name
    candidates = [rel, Path(rel.name), Path(key+"_"+rel.name.lower()), Path(relative(urlname).name)]
    if folder.is_dir() and folder.parent.name=="props":
        candidates += list(Path(f.name) for f in folder.iterdir())
    for name in dict.fromkeys(candidates):
        f = folder/name
        if folder.resolve() in f.resolve().parents and f.is_file() and f.stat().st_size==rec["size"]:
            data = f.read_bytes()
            if valid(data,rec):
                return data

def get(args):
    key,kind = args.key,args.kind
    require(ID.fullmatch(key),"use one Poly Haven ID")
    out = args.out.expanduser().resolve()
    dest = out / (key+"-"+args.size+("-png" if kind=="texture" and args.prefer_png else ""))
    require(not dest.exists() and not dest.is_symlink(),"destination exists, reuse or select new output")
    folder = CACHE/"props"/key if kind=="model" else CACHE/"maps"
    f = folder/("files.json" if kind=="model" else key+".json")
    if f.is_file():
        meta=read_json(f)
    else:
        require(args.online,"no cached file list, use --online if allowed")
        meta=json.loads(request(API+"files/"+key, 3*MIB))
    plan=list(bundle(meta,kind,args.size,args.prefer_png))
    require(0<len(plan)<=96 and all(type(r["size"]) is int and r["size"]>0 for _,r in plan),"bad file list")
    total=sum(r["size"] for _,r in plan)
    require(total<=args.max_mib*MIB,f"{total/MIB:.1f} MiB exceeds budget")
    row=catalog(kind,False).get(key,{})
    result={"id":key,"provider":"Poly Haven","kind":kind,"author":list(row.get("authors",{})),
            "source":"https://polyhaven.com/a/"+key,"license":"CC0","terms":"https://polyhaven.com/license",
            "bytes":total,"downloaded_bytes":0,"files":{}}
    out.mkdir(parents=True,exist_ok=True)
    partial = out/(".partial-"+dest.name)
    require(not partial.is_symlink(), "linked partial cache")
    pending=[]
    with tempfile.TemporaryDirectory(dir=out,prefix=".asset-") as tmp:
        stage=Path(tmp)/"bundle"
        stage.mkdir()
        for name,rec in plan:
            rel=relative(name)
            item=stage/rel
            require(re.fullmatch(r"[a-f0-9]{32}",rec["md5"]), "invalid file digest")
            part=partial/rec["md5"]
            require(not part.is_symlink(), "linked part")
            data=lookup(folder,key,rel,rec)
            if part.is_file() and part.stat().st_size==rec["size"]:
                stored=part.read_bytes()
                if valid(stored, rec):
                    data=stored
                    pending.append(part)
            if data is None:
                require(args.online, f"cache miss: {name}, use --online if allowed")
                data=request(rec["url"],rec["size"])
                require(valid(data,rec),f"size or digest mismatch: {name}")
                result["downloaded_bytes"]+=len(data)
                if not part.exists():
                    partial.mkdir(exist_ok=True)
                    verified=Path(tmp)/rec["md5"]
                    with verified.open("xb") as h:
                        h.write(data)
                    verified.rename(part)
                    pending.append(part)
            item.parent.mkdir(parents=True,exist_ok=True)
            if part in pending:
                os.link(part,item)
            else:
                with item.open("xb") as h:
                    h.write(data)
            result["files"][name]=hashlib.sha256(data).hexdigest()
        if kind=="model":
            info=probe(stage/"geometry.gltf")
            require(info["primitives"] and not info["missing_or_short"],"incomplete model")
        with (stage/"source.json").open("x", encoding="utf-8") as h:
            json.dump(result,h,ensure_ascii=False,indent=2)
        require(not dest.exists() and not dest.is_symlink(),"destination exists")
        stage.rename(dest)
    for part in set(pending):
        if not part.is_symlink() and part.is_file():
            part.unlink()
    if pending:
        try:
            partial.rmdir()
        except OSError:
            pass
    return {"folder":str(dest),**result}

def check(folder):
    folder=folder.expanduser().resolve(strict=True)
    require(not (folder/"source.json").is_symlink(),"linked manifest")
    manifest=read_json(folder/"source.json")
    require(manifest.get("provider")=="Poly Haven" and manifest["kind"] in KINDS, "not a prepared Poly Haven bundle")
    require(0<len(manifest["files"])<=96, "empty or oversized manifest")
    total=0
    channels=set()
    for name,digest in manifest["files"].items():
        file=folder/relative(name)
        require(file.is_file() and file.resolve()==file, "missing or linked file: "+name)
        sha=hashlib.sha256()
        with file.open("rb") as stream:
            for data in iter(lambda:stream.read(MIB), b""):
                sha.update(data)
                total+=len(data)
        require(sha.hexdigest()==digest, "SHA256 mismatch: "+name)
        channels.add(file.stem)
    require(manifest["bytes"]==total,"length mismatch")
    result={"folder":str(folder),"id":manifest["id"],"bytes":total,"checked":len(manifest["files"])}
    if manifest["kind"]=="model":
        require("geometry.gltf" in manifest["files"],"missing model")
        result["geometry"]=probe(folder/"geometry.gltf")
        require(not result["geometry"]["missing_or_short"],"broken model dependencies")
    if manifest["kind"]=="texture":
        require({"Diffuse","Rough","nor_gl"}<=channels,"missing required PBR channels")
        result["channels"]=sorted(channels)
    if manifest["kind"]=="hdri":
        require("environment.hdr" in manifest["files"],"missing environment")
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    commands=parser.add_subparsers(dest="action",required=True)
    q=commands.add_parser("find",help="shared library first, then cache and optional live Poly Haven listings")
    q.add_argument("query")
    q.add_argument("--folder-only",type=Path,help="search only this folder, group prepared sets")
    q.add_argument("--folder",type=Path,help="additional asset folder to search by filename")
    q.add_argument("--limit",type=int,default=5,choices=range(1,31),metavar="1..30")
    g=commands.add_parser("get",help="assemble one checked Poly Haven bundle into a new directory")
    g.add_argument("key")
    g.add_argument("--out",default=POOL,type=Path,help="new bundles under this directory")
    g.add_argument("--prefer-png",action="store_true",help="prefer lossless texture maps if listed")
    g.add_argument("--max-mib",type=int,default=64)
    g.add_argument("--size",choices=["1k","2k","4k"],default="1k")
    for p in (q,g):
        p.add_argument("--kind",choices=KINDS,default="model")
        p.add_argument("--online",action="store_true",help="allow Poly Haven requests")
    c=commands.add_parser("check",help="verify a previously prepared bundle without writing")
    c.add_argument("folder",type=Path)
    p=commands.add_parser("probe",help="read glTF 2.0 metadata and check sidecars offline")
    p.add_argument("file",type=Path)
    args=parser.parse_args()
    if args.action=="find":
        result=find(args)
    elif args.action=="check":
        result=check(args.folder)
    elif args.action=="get":
        result=get(args)
    else:
        result=probe(args.file)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    if args.action=="probe" and result["missing_or_short"]:
        return 2
    return 0

if __name__=="__main__":
    try:
        sys.exit(main())
    except (OSError,ValueError,TypeError,KeyError,IndexError,struct.error,subprocess.CalledProcessError) as err:
        sys.exit("Asset check failed: "+str(err))
