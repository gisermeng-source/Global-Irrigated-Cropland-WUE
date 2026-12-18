"""Run the available scientific analyses and retain their outputs separately."""
from pathlib import Path
import subprocess
import sys

if __name__=='__main__':
    for name in ('wue','et','vpd','drivers','storage','validation'):
        subprocess.run([sys.executable,str(Path(__file__).with_name('analysis_'+name+'.py'))],check=True)
