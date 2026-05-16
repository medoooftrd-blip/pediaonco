#!/usr/bin/env python3
"""
PédiaOnco — Outil d'apprentissage en soins pédiatriques
Basé sur le cours du Pr TARRAD Mohammed
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import PédiaOncoApp

if __name__ == "__main__":
    app = PédiaOncoApp()
    app.mainloop()
