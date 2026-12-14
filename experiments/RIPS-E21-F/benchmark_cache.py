"""Microbenchmark cached versus uncached E21-F pair construction.

Measures pair construction and observation-operator SVD only; it does not
integrate trajectories or alter the preregistered numerical experiment.
"""
from __future__ import annotations
import json
import time
import numpy as np
import run_experiment as e21f

def batch(use_cache):
    rows=[]
    layout=e21f.layouts(4)[7]
    for nu in e21f.E21C.NU_VALUES:
        for seed in e21f.E21C.SEEDS:
            for level in e21f.E21C.PERTURBATION_LEVELS:
                a,b,meta=e21f.make_phase_pair(nu,seed,level,4,layout,use_cache=use_cache)
                rows.append((a,b,meta))
    return rows

def main():
    e21f.clear_caches()
    t0=time.perf_counter()
    uncached=batch(False)
    uncached_seconds=time.perf_counter()-t0

    e21f.clear_caches()
    t0=time.perf_counter()
    cached=batch(True)
    cached_seconds=time.perf_counter()-t0

    if len(cached)!=len(uncached):
        raise RuntimeError("benchmark cardinality mismatch")
    max_abs=0.0
    for (ua,ub,um),(ca,cb,cm) in zip(uncached,cached):
        max_abs=max(max_abs,float(np.max(np.abs(ua-ca))),float(np.max(np.abs(ub-cb))))
        if um["pair_id"]!=cm["pair_id"]:
            raise RuntimeError("pair identity mismatch")
    if max_abs>1e-13:
        raise RuntimeError(f"cached/uncached parity failed: {max_abs}")

    print(json.dumps({
        "pairs":len(cached),
        "uncached_seconds":uncached_seconds,
        "cached_seconds":cached_seconds,
        "speedup":uncached_seconds/cached_seconds if cached_seconds else None,
        "max_abs_state_difference":max_abs,
        "base_cache":e21f._cached_base.cache_info()._asdict(),
        "observation_cache":e21f._cached_observation_rowspace.cache_info()._asdict(),
        "scope":"pair construction only; no time integration"
    },indent=2))

if __name__=="__main__":
    main()
