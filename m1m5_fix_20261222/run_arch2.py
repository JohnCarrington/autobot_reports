import sys, json, atexit
sys.path.insert(0, '/home/autobot/research/mixed_tf_20261222'); sys.path.insert(0, '/home/autobot/research/m1m5_fix_20261222')
import mtf, fix2
SH = {}
def run(P, c, fl=()):
    a = fix2.run(P, c, fl); SH.setdefault(c["name"], []).extend(t for t in a if t.get("shadow")); return [t for t in a if not t.get("shadow")]
mtf.configs = fix2.configs; mtf.run = run
atexit.register(lambda: json.dump(SH, open(sys.argv[2].replace(".json", "_shadows.json"), "w"), default=float))
exec(compile(open('/home/autobot/research/mixed_tf_20261222/run_arch.py').read(), 'run_arch.py', 'exec'))
