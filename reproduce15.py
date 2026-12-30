"""Reproduce the paired CPU experiment. Run from the repository root."""
import sys,subprocess,urllib.request
from pathlib import Path
from models15 import folder

if __name__=='__main__':
    dataset=Path('.data/dev-v2.0.json')
    dataset.parent.mkdir(exist_ok=True)
    if not dataset.exists():
        urllib.request.urlretrieve('https://raw.githubusercontent.com/rajpurkar/SQuAD-explorer/master/dataset/dev-v2.0.json',dataset)
    for key in ('mini','roberta'):
        subprocess.run([sys.executable,'expand.py',dataset,folder(key),key],check=True)
    for script in ('stats15.py','build15.py'):
        subprocess.run([sys.executable,script],check=True)
