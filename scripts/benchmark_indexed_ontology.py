#!/usr/bin/env python3
"""Moved to scripts/core/benchmark_indexed_ontology.py. This forwarding file keeps the old command path working during the transition; call the new path."""
import runpy, sys
from pathlib import Path
_target = Path(__file__).resolve().parent / 'core' / 'benchmark_indexed_ontology.py'
sys.argv[0] = str(_target)
runpy.run_path(str(_target), run_name='__main__')
