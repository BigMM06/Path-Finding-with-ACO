import os
import sys

# Make the project's top-level modules (Problem, Ant, ACO) importable from tests.
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
