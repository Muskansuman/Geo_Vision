import argparse, json, csv
from pathlib import Path
from .db import init_db, connect
from .models import AssetManifest
from .ingestion import register_asset
from .pipeline import run_pipeline
from .agent import investigate

def main():
    p=argparse.ArgumentParser(prog="geovision")
    sub=p.add_subparsers(dest="cmd",required=True)
    sub.add_parser("init")
    imp=sub.add_parser("import-manifest"); imp.add_argument("manifest")
    sub.add_parser("run")
    inv=sub.add_parser("investigate"); inv.add_argument("run_id")
    args=p.parse_args()
    init_db()
    if args.cmd=="init": print("Database initialized.")
    elif args.cmd=="import-manifest":
        data=json.loads(Path(args.manifest).read_text())
        rows=data if isinstance(data,list) else [data]
        print(json.dumps([register_asset(AssetManifest(**x)) for x in rows],indent=2))
    elif args.cmd=="run": print(json.dumps(run_pipeline(),indent=2))
    elif args.cmd=="investigate": print(json.dumps(investigate(args.run_id),indent=2))

if __name__=="__main__": main()
