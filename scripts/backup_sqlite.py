#!/usr/bin/env python3
"""Online SQLite backup and bounded retention for Bible English (stdlib only)."""
import argparse,datetime,os,sqlite3,subprocess,tempfile,time
from pathlib import Path

def backup(source,output,keep_days=30,prefix="bible-auto"):
    source=Path(source).resolve();output=Path(output).resolve()
    if not source.is_file():raise FileNotFoundError(source)
    if not 1<=keep_days<=3650:raise ValueError("retention must be 1–3650 days")
    if prefix not in ("bible-auto","bible-before-release"):raise ValueError("invalid backup prefix")
    output.mkdir(mode=0o700,parents=True,exist_ok=True)
    stamp=datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    dest=output/f"{prefix}-{stamp}.sqlite3"
    fd,name=tempfile.mkstemp(prefix=".bible-backup-",dir=output)
    os.close(fd);tmp=Path(name)
    try:
        with sqlite3.connect(source.as_uri()+"?mode=ro",uri=True,timeout=30) as src, sqlite3.connect(tmp) as dst:
            src.backup(dst)
            if dst.execute("PRAGMA integrity_check").fetchone()[0]!="ok":raise RuntimeError("backup integrity check failed")
        with sqlite3.connect(tmp.as_uri()+"?mode=ro",uri=True) as checked:
            if checked.execute("PRAGMA integrity_check").fetchone()[0]!="ok":raise RuntimeError("copied backup failed integrity check")
        with tmp.open("rb") as file:os.fsync(file.fileno())
        os.chmod(tmp,0o600);tmp.replace(dest)
    finally:
        if tmp.exists():tmp.unlink()
    cutoff=time.time()-keep_days*86400
    if prefix=="bible-auto":
        for previous in output.glob("bible-auto-*.sqlite3"):
            if previous!=dest and previous.is_file() and previous.stat().st_mtime<cutoff:previous.unlink()
    return dest

def main():
    p=argparse.ArgumentParser(description=__doc__)
    group=p.add_mutually_exclusive_group(required=True)
    group.add_argument("--source",type=Path);group.add_argument("--docker-volume")
    p.add_argument("--output",type=Path,required=True);p.add_argument("--keep-days",type=int,default=30)
    p.add_argument("--prefix",choices=("bible-auto","bible-before-release"),default="bible-auto")
    args=p.parse_args();source=args.source
    if args.docker_volume:
        mount=subprocess.check_output(["docker","volume","inspect",args.docker_volume,"--format","{{.Mountpoint}}"],text=True).strip()
        source=Path(mount)/"bible.sqlite3"
    os.umask(0o077)
    dest=backup(source,args.output,args.keep_days,args.prefix)
    print("Verified SQLite backup:",dest,"bytes:",dest.stat().st_size)
if __name__=="__main__":main()
