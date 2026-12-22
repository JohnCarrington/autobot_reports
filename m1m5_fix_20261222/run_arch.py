"""Run the declared corrections on one archive year, reusing mixed_tf run_arch.py unchanged except for the mechanism."""
import sys
sys.path.insert(0, '/home/autobot/research/mixed_tf_20261222')
import mtf, fix
mtf.configs = fix.configs; mtf.run = fix.run
src = open('/home/autobot/research/mixed_tf_20261222/run_arch.py').read()
exec(compile(src, 'run_arch.py', 'exec'))
