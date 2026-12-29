from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[2]
COMMAND = [sys.executable, "-B", str(ROOT / "agents/math/workbench.py")]
sys.path.insert(0, str(ROOT / "agents/math"))
import workbench


class MathLayoutTests(unittest.TestCase):
    def test_graphlab_selection_matches_native_wrapper(self):
        with patch.dict(os.environ, {"CONDA_DEFAULT_ENV": "graphlab"}, clear=True):
            self.assertEqual(workbench.graphlab_python(), ["python"])
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, {"CONDA_ROOT": tmp}, clear=True):
            conda = Path(tmp) / ("Scripts/conda.exe" if os.name == "nt" else "bin/conda")
            with patch("sys.stderr"):
                self.assertEqual(workbench.graphlab_python(), ["python3"])
            conda.parent.mkdir()
            conda.touch(mode=0o755)
            self.assertEqual(workbench.graphlab_python(),
                             [str(conda), "run", "--no-capture-output", "-n", "graphlab", "python"])

    def test_reassemble_and_check_original_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            tree = Path(tmp) / "standalone"
            subprocess.run(COMMAND + ["restore", str(tree)], check=True, capture_output=True)
            subprocess.run([sys.executable, "-B", str(tree / "tools/update_manifest.py"), "check"],
                           check=True, capture_output=True)
            self.assertEqual((tree / "MANIFEST.sha256").read_bytes(),
                             (ROOT / "docs/math/checksums.txt").read_bytes())
            self.assertNotEqual(subprocess.run(COMMAND + ["restore", str(tree)],
                                               capture_output=True).returncode, 0)
