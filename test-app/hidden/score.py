"""Run the hidden checks against the app in the current folder; print how many pass."""
import io, os, sys, unittest
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.getcwd())
import hidden_check
suite = unittest.defaultTestLoader.loadTestsFromModule(hidden_check)
log = io.StringIO()
r = unittest.TextTestRunner(stream=log, verbosity=0).run(suite)
sys.stderr.write(log.getvalue())
print(r.testsRun - len(r.failures) - len(r.errors))
