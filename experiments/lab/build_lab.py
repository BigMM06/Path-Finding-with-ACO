"""Inline the JS port and the benchmark grids into lab.html (one self-contained page)."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
t = open(os.path.join(HERE, "lab_template.html"), encoding="utf-8").read()
core = open(os.path.join(HERE, "aco_core.js"), encoding="utf-8").read()
probs = json.load(open(os.path.join(HERE, "..", "results", "snapshots", "problems.json")))
t = t.replace("/*CORE*/", core).replace("/*PROBLEMS*/", json.dumps(probs, separators=(",", ":")))
open(os.path.join(HERE, "lab.html"), "w", encoding="utf-8").write(t)
print("lab.html", len(t.encode()), "bytes")
