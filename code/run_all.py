"""Render every figure and table."""
from pathlib import Path
import subprocess
import sys

SCRIPTS = ('Fig1.py', 'Fig2.py', 'Fig3.py', 'FigS6.py', 'FigS15.py',
           'TableS2.py', 'TableS3.py')

if __name__ == '__main__':
    for script in SCRIPTS:
        subprocess.run([sys.executable, str(Path(__file__).resolve().parent / script)],
                       check=True)
