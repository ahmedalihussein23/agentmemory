"""CLI for local agent memory management."""
from __future__ import annotations
import argparse
import json
import os
import sys
from pathlib import Path
from .store import MemoryStore


def main():
    parser = argparse.ArgumentParser(prog="agentmemory", description="Manage local SQLite project memories.")
    parser.add_argument("--db", default=os.environ.get("AGENTMEMORY_DB", "agentmemory.sqlite3"))
    sub = parser.add_subparsers(dest="command", required=True)
    add = sub.add_parser("add"); add.add_argument("project"); add.add_argument("content"); add.add_argument("--tag", action="append", default=[]); add.add_argument("--ttl-seconds", type=int)
    search = sub.add_parser("search"); search.add_argument("project"); search.add_argument("query"); search.add_argument("--limit", type=int, default=50)
    listing = sub.add_parser("list"); listing.add_argument("project"); listing.add_argument("--limit", type=int, default=100)
    delete = sub.add_parser("delete"); delete.add_argument("memory_id", type=int)
    delete_project = sub.add_parser("delete-project"); delete_project.add_argument("project")
    purge = sub.add_parser("purge-expired")
    args = parser.parse_args()
    try:
        dbpath = Path(args.db).expanduser()
        if not dbpath.parent.exists():
            raise ValueError("database parent directory does not exist; create it explicitly first")
        store = MemoryStore(dbpath)
        if args.command == "add":
            print(json.dumps({"id": store.add(args.project,args.content,tags=args.tag,ttl_seconds=args.ttl_seconds)}))
        elif args.command == "search": print(json.dumps(store.search(args.project,args.query,limit=args.limit),ensure_ascii=False,indent=2))
        elif args.command == "list": print(json.dumps(store.list(args.project,limit=args.limit),ensure_ascii=False,indent=2))
        elif args.command == "delete": print(json.dumps({"deleted":store.delete(args.memory_id)}))
        elif args.command == "delete-project": print(json.dumps({"deleted_count":store.delete_project(args.project)}))
        else: print(json.dumps({"purged_count":store.purge_expired()}))
    except (OSError, ValueError) as exc:
        print(f"agentmemory: {exc}",file=sys.stderr); raise SystemExit(2) from exc

if __name__ == "__main__": main()
