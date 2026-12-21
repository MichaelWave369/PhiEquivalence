"""Report repeated local Python fixture timings, never a generalized performance claim."""
import json
import platform
import statistics
import time
import tracemalloc
from phiequivalence.experiments import report
from phiequivalence.pockets import Mesh,Pocket

def probes():
    times=[];cpu=[];peaks=[];pins=[]
    for _ in range(5):
        tracemalloc.start()
        wall=time.perf_counter_ns();start=time.process_time_ns()
        result=report()
        cpu.append(time.process_time_ns()-start);times.append(time.perf_counter_ns()-wall)
        _,p=tracemalloc.get_traced_memory();tracemalloc.stop()
        peaks.append(p);pins.append(result["sha256"])
    if len(set(pins))!=1:raise AssertionError("timed output reproducibility failed")
    mesh=Mesh([Pocket("root",None,(("x","0"),)),Pocket("a","root",(("y","2"),),("c",)),
               Pocket("b","root",(("z","4"),),("c",)),Pocket("c",None,(("w","6"),))])
    mesh.compare("root");cold=[];warm=[]
    for _ in range(25):
        start=time.perf_counter_ns();c=mesh.compare("root",use_cache=False);cold.append(time.perf_counter_ns()-start)
        start=time.perf_counter_ns();w=mesh.compare("root");warm.append(time.perf_counter_ns()-start)
        if c["result"]!=w["result"]:raise AssertionError("cache parity")
    return {"schema":"phiequivalence.timing.v1","classification":"OBSERVED_LOCAL_PYTHON",
            "environment":{"os":platform.system(),"architecture":platform.machine(),"python":platform.python_version()},
            "exact_fixture_sha256":pins[0],"fixture_wall_ns":times,"fixture_cpu_ns":cpu,"peak_traced_python_bytes":peaks,
            "scope":"Python allocator tracing only, one synthetic mesh and exact fixed 27-family deck; not process RSS or hardware qualification",
            "mesh_cold_ns":cold,"mesh_warm_ns":warm,"mesh_cold_median_ns":statistics.median(cold),
            "mesh_warm_median_ns":statistics.median(warm),"mesh_visited_work_cold":c["visited_edges_inclusive"],"mesh_visited_work_warm":w["visited_edges_inclusive"]}
if __name__=="__main__":print(json.dumps(probes(),sort_keys=True))
