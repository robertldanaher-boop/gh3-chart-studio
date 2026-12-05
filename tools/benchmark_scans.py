"""Measure GH3 collection scan modes without modifying song files.

Usage: python tools/benchmark_scans.py "C:\\Songs\\Pack" --repeat 2
"""
import argparse
import json
import statistics
import time
from pathlib import Path
from gh3studio.cleaner import discover_charts, inspect_groups


def main():
    parser=argparse.ArgumentParser(description="Benchmark GH3 chart inspection modes.")
    parser.add_argument("source",type=Path)
    parser.add_argument("--repeat",type=int,default=2)
    parser.add_argument("--workers",type=int,default=4)
    args=parser.parse_args()
    if args.repeat<1 or args.workers<1:parser.error("Repeat and workers must be positive")
    folders=discover_charts(args.source)
    print(json.dumps({"song_folders":len(folders),"source":str(args.source)},indent=2))
    if not folders:return
    for name,processes,workers in [("single-thread",False,1),("threads",False,args.workers),("processes",True,args.workers)]:
        measurements=[]
        for _ in range(args.repeat):
            metrics={}
            start=time.perf_counter()
            rows=inspect_groups(folders,processes=processes,workers=workers,scan_metrics=metrics)
            elapsed=time.perf_counter()-start
            measurements.append(elapsed)
            print(json.dumps({"mode":name,"seconds":round(elapsed,3),
                              "songs":len(rows),"songs_per_second":round(len(rows)/max(elapsed,.001),2),
                              "actual_parallel":metrics.get("parallel"),
                              "fallback":metrics.get("process_fallback"),
                              "stage_seconds":metrics.get("song_seconds_by_stage")},ensure_ascii=False))
        print(json.dumps({"mode":name,"median_seconds":round(statistics.median(measurements),3)}))


if __name__=="__main__":main()
