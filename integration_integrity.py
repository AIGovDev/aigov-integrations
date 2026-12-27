"""Static catalog and archive validation. Never extracts or executes candidate content."""
from __future__ import annotations
import argparse
import gzip
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import tarfile

MAX_COMPRESSED = 2_000_000
MAX_EXPANDED = 8_000_000
MAX_MEMBER = 2_000_000
MAX_MEMBERS = 160
HEX40 = re.compile(r"[0-9a-f]{40}\Z")
HEX64 = re.compile(r"[0-9a-f]{64}\Z")
REPO = "https://github.com/AIGovDev/aigov-integrations"
SHARED = {"README.md", "MANIFEST.sha256"}

def need(ok, message):
    if not ok:
        raise ValueError(message)

def canonical(name, *, root_dir=False):
    need(isinstance(name, str) and len(name) <= 512 and "\\" not in name
         and ":" not in name and not any(ord(c)<32 or ord(c)==127 for c in name),
         "unsafe path characters")
    if name.startswith("./"):
        name = name[2:]
    if root_dir and name in (".", ""):
        return "."
    need(name and all(p not in ("", ".", "..") for p in name.split("/")), "unsafe path")
    return name

def file_path(root, name):
    name = canonical(name)
    p = root
    for part in name.split("/"):
        p = p / part
        need(not p.is_symlink(), f"symlink in repository path: {name}")
    need(p.is_file(), f"missing regular file: {name}")
    return p

def read_file(root, name, limit=MAX_MEMBER):
    p = file_path(root, name)
    need(p.stat().st_size <= limit, f"oversized file: {name}")
    with p.open("rb") as f:
        data = f.read(limit+1)
    need(len(data) <= limit, f"oversized file: {name}")
    return data

def sha(data):
    return hashlib.sha256(data).hexdigest()

def blob(data):
    return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\x00"+data).hexdigest()

def manifest_lines(data):
    result = {}
    for line in data.decode("utf-8").splitlines():
        m = re.fullmatch(r"([0-9a-f]{64}) [ *](.+)", line)
        need(m is not None, "invalid manifest line")
        path = canonical(m[2])
        need(path not in result, f"duplicate manifest entry: {path}")
        result[path] = m[1]
    need(result, "empty manifest")
    return result

class BoundedReader:
    def __init__(self, source, limit=MAX_EXPANDED):
        self.source, self.remaining = source, limit
    def read(self, n=-1):
        need(n>=0 and n<=self.remaining+1, "archive expansion limit")
        result = self.source.read(n)
        self.remaining -= len(result)
        need(self.remaining>=0, "archive expansion limit")
        return result

def archive_check(root, path, *, missing_license=False):
    p=file_path(root,path)
    need(p.stat().st_size<=MAX_COMPRESSED,"compressed archive too large")
    members,files={},{}
    with gzip.open(p,"rb") as raw:
        bounded=BoundedReader(raw)
        with tarfile.open(fileobj=bounded,mode="r|",bufsize=10240) as t:
            for n,m in enumerate(t,1):
                need(n<=MAX_MEMBERS,"archive member count limit")
                name=canonical(m.name, root_dir=m.isdir())
                need(name not in members,"duplicate archive path")
                need(m.isdir() or (m.type in (tarfile.REGTYPE,tarfile.AREGTYPE) and not m.issparse()),"unsupported archive member type")
                need(0<=m.size<=MAX_MEMBER,"member size limit")
                members[name]="directory" if m.isdir() else "file"
                if m.isfile():
                    f=t.extractfile(m)
                    need(f is not None,"missing archive member data")
                    data=f.read(MAX_MEMBER+1)
                    need(len(data)==m.size,"truncated archive member")
                    files[name]=data
        # Consume remaining uncompressed bytes with the same bound, catching
        # giant trailing data and checking the gzip trailer.
        while bounded.read(min(8192,bounded.remaining+1)):
            pass
    for name in members:
        for parent in PurePosixPath(name).parents:
            need(members.get(str(parent))!="file","archive file/directory collision")
    manifests=[n for n in files if PurePosixPath(n).name in ("MANIFEST.sha256","SHA256SUMS","SHA256SUMS.txt")]
    need(manifests,"archive lacks manifest")
    covered=set()
    for name in manifests:
        prefix=PurePosixPath(name).parent
        expect=manifest_lines(files[name])
        for rel,digest in expect.items():
            target=str(prefix/rel)
            need(target in files and target not in manifests,"missing or self-referential manifest member")
            need(sha(files[target])==digest,"archive inner checksum mismatch: "+target)
            covered.add(target)
    need(covered==set(files)-set(manifests),"archive manifest coverage mismatch")
    has_license=any(PurePosixPath(n).name.upper().startswith("LICENSE") for n in files)
    need(has_license or missing_license,"archive lacks distributed license")
    return len(files),len(covered),has_license

def verify_manifest(root,path):
    manifest=manifest_lines(read_file(root,path))
    directory=PurePosixPath(path).parent
    for rel,digest in manifest.items():
        name=str(directory/rel)
        need(sha(read_file(root,name))==digest,"manifest checksum mismatch: "+name)
    return len(manifest)

def render(data):
    """Render a verified repository snapshot, not an upstream adoption claim."""
    from urllib.parse import quote
    def cell(text):
        return str(text).replace("|", r"\|").replace("\n", " ")
    lines=["# Additional integration references","",
      "Snapshot: "+data["snapshot"]+". Main commit: `"+data["base_commit"]+"`. Check each live PR for subsequent updates. Integrity checks are not a native runtime rerun.","",
      "The original [published compatibility inventory](COMPATIBILITY.md) remains unchanged. This additional index distinguishes merged hub references from pending proposals. Neither status claims independent evaluation, production use or upstream approval.",""]
    for merged,heading in ((True,"Merged into the AIGov hub"),(False,"Open or draft proposals")):
        subset=[r for r in data["entries"] if (r["status"]=="merged")==merged]
        lines.extend(["## "+heading,""])
        if not subset:
            lines.extend(["No entries at this snapshot.",""])
            continue
        lines.extend(["| PR / snapshot | Scope | Recorded local validation | Limits |","| --- | --- | --- | --- |"])
        for row in subset:
            label=f"#{row['number']} {row['title']}"
            candidates=[f for f in row["files"] if f["path"] not in SHARED]
            docs=[f for f in candidates if f["path"].endswith(".md")]
            best=(docs or candidates)[0]["path"]
            link=f"{REPO}/blob/{row['head_sha']}/{quote(best,safe='/')}"
            status=("["+row["merge_commit_sha"][:7]+"]("+REPO+"/commit/"+row["merge_commit_sha"]+")"
                    if merged else ("Draft" if row["status"]=="draft_unmerged" else "Open"))
            lines.append(f"| [{cell(label)}]({REPO}/pull/{row['number']}) • {status} • [source snapshot]({link}) | {cell(row['scope'])} | {cell(row['results'])} | {cell(row['review'])} |")
        lines.append("")
    lines += ["Historical snapshots are immutable. If a candidate changes, update its pin and outcomes following review; a mismatch is a failed check, not permission to silently regenerate checksums.",
      "", "For exact commit, merge commit and per-file SHA256/Git-blob hashes, see [pending-integrations.json](pending-integrations.json). The historical filename also accommodates future pending entries.",""]
    return "\n".join(lines)

def validate_metadata(data):
    need(set(data)=={"schema_version","snapshot","repository","base_commit","entries"},"invalid catalog fields")
    need(data["schema_version"]=="pending-v1","unexpected schema")
    need(data["repository"]==REPO and HEX40.fullmatch(data["base_commit"]),"invalid repository/base")
    import datetime
    datetime.date.fromisoformat(data["snapshot"])
    need(isinstance(data["entries"],list) and 0<len(data["entries"])<=300,"invalid entry count")
    seen=set()
    last=0
    for row in data["entries"]:
        need(set(row)=={"number","head_sha","base_sha","merge_commit_sha","url","title","files","scope","results","review","status","remote_ci","production_tested","independent_evaluation"},"invalid entry fields")
        i=row["number"]
        need(type(i) is int and i>last and row["url"]==REPO+"/pull/"+str(i),"invalid PR identity")
        last=i
        need(HEX40.fullmatch(row["base_sha"]) and HEX40.fullmatch(row["head_sha"]),"invalid PR commit")
        need(row["status"] in ("merged","open_unmerged","draft_unmerged") and row["remote_ci"] in ("not_run_at_snapshot","static_only_verified_at_snapshot","static_pending_at_snapshot"),"unsupported status")
        need((row["status"]=="merged" and isinstance(row["merge_commit_sha"],str) and HEX40.fullmatch(row["merge_commit_sha"])) or (row["status"]!="merged" and row["merge_commit_sha"] is None),"inconsistent merge pin")
        need(row["independent_evaluation"] is False and row["production_tested"] is False,"unsupported claim")
        for field in ("title","scope","results","review"):
            need(isinstance(row[field],str) and 0<len(row[field])<=2000,"missing evidence limitations")
        need(isinstance(row["files"],list) and 0<len(row["files"])<=300,"missing files")
        need(any(f["path"] not in SHARED for f in row["files"]),"no candidate payload")
        for f in row["files"]:
            need(set(f)=={"path","git_blob","sha256"},"invalid file pin fields")
            p=canonical(f["path"])
            need(p==f["path"] and p not in seen and HEX40.fullmatch(f["git_blob"]) and HEX64.fullmatch(f["sha256"]),"duplicate or invalid file pin")
            seen.add(p)
    return len(seen)

def validate_tree(root,data,require_all=False):
    validate_metadata(data)
    verified,groups,archive_total,inner_total=0,0,0,0
    for row in data["entries"]:
        candidates=[f for f in row["files"] if f["path"] not in SHARED]
        exists=[(root/f["path"]).exists() or (root/f["path"]).is_symlink() for f in candidates]
        if not any(exists):
            need(not require_all and row["status"]!="merged",f"missing PR #{row['number']} in strict or merged overlay")
            continue
        need(all(exists),f"partial PR #{row['number']} files")
        groups+=1
        for f in candidates:
            name=f["path"]
            data_bytes=read_file(root,name,MAX_COMPRESSED if name.endswith(".tar.gz") else MAX_MEMBER)
            need(sha(data_bytes)==f["sha256"] and blob(data_bytes)==f["git_blob"],f"candidate checksum mismatch: {name}")
            verified+=1
            if name.endswith(".tar.gz"):
                count,checks,license=archive_check(root,name)
                archive_total+=1;inner_total+=checks
            elif PurePosixPath(name).name in ("MANIFEST.sha256","SHA256SUMS","SHA256SUMS.txt"):
                verify_manifest(root,name)
    legacy=verify_manifest(root,"MANIFEST.sha256")
    legacy_paths=manifest_lines(read_file(root,"MANIFEST.sha256"))
    legacy_catalog=json.loads(read_file(root,"compatibility.json"))
    need("compatibility.json" in legacy_paths,"legacy metadata not covered")
    for row in [*legacy_catalog["bundled_entries"], legacy_catalog["case_study"], legacy_catalog["blocked_diagnostic"]]:
        need(canonical(row["archive"]) in legacy_paths,"legacy catalog archive not covered")
    # Preflight legacy archives as well; legacy catalog itself can then safely
    # run using trusted base code, never candidate executable code.
    for name in manifest_lines(read_file(root,"MANIFEST.sha256")):
        if name.endswith(".tar.gz"):
            archive_check(root,name)
    return {"candidate_groups_present":groups,"candidate_files_verified":verified,
            "candidate_archives_verified":archive_total,"candidate_inner_hashes":inner_total,
            "legacy_root_manifest_hashes_verified":legacy}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--root",type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument("--catalog",type=Path,default=Path(__file__).resolve().parent/"pending-integrations.json")
    parser.add_argument("--require-all",action="store_true")
    parser.add_argument("--render",action="store_true")
    args=parser.parse_args()
    data=json.loads(read_file(args.catalog.parent.resolve(),args.catalog.name))
    if args.render:
        validate_metadata(data)
        print(render(data),end="")
    else:
        print(json.dumps(validate_tree(args.root.resolve(),data,args.require_all),sort_keys=True))

if __name__=="__main__":
    main()
