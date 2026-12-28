"""Gemeinsamer Importpfad: Wurzelordner der Demo (Module krt_*) und der Testordner (independent.py, seqform_oracle.py)."""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE))
