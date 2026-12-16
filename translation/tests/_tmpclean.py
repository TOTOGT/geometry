"""Remove every temp directory the tests create (the workspace disk is small)."""
import atexit, shutil, tempfile
_made, _orig = [], tempfile.mkdtemp
def _mk(*a, **k):
    d = _orig(*a, **k); _made.append(d); return d
tempfile.mkdtemp = _mk
atexit.register(lambda: [shutil.rmtree(d, True) for d in _made])
