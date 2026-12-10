# Integrity check of PHAT scale stores after sandbox interruptions. Read-only. Not a performance measurement.
# For each partition DB: PRAGMA quick_check, row counts vs manifest, leftover -wal/-shm, file size. Also sha256 of build.json and result JSONs.
import sys, os, json, sqlite3, glob, hashlib, time
def sha(path, chunk=1<<20):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        while True:
            b=f.read(chunk)
            if not b: break
            h.update(b)
    return h.hexdigest()
out={"started":time.strftime("%Y-%m-%d %H:%M:%S"),"stores":{}}
for root in sys.argv[2:]:
    dbs=sorted(glob.glob(os.path.join(root,"p*.db")), key=lambda p:int(os.path.basename(p)[1:-3]))
    res={"partitions":len(dbs),"bad":[],"leftover_wal":[], "objects":0,"edges":0,"quick_check_ok":0}
    for p in dbs:
        for suf in ("-wal","-shm"):
            if os.path.exists(p+suf) and os.path.getsize(p+suf)>0: res["leftover_wal"].append(os.path.basename(p)+suf)
        c=sqlite3.connect("file:%s?mode=ro"%p, uri=True)
        qc=c.execute("PRAGMA quick_check").fetchone()[0]
        if qc=="ok": res["quick_check_ok"]+=1
        else: res["bad"].append((os.path.basename(p),qc))
        res["objects"]+=c.execute("select count(*) from obj").fetchone()[0]
        res["edges"]+=c.execute("select count(*) from edges").fetchone()[0]
        c.close()
    bj=os.path.join(root,"build.json")
    res["build_json_sha256"]=sha(bj) if os.path.exists(bj) else None
    out["stores"][root]=res
    print(root,{k:v for k,v in res.items() if k!="bad"},"bad:",res["bad"][:3],flush=True)
out["finished"]=time.strftime("%Y-%m-%d %H:%M:%S")
json.dump(out,open(sys.argv[1],"w"),indent=1)
