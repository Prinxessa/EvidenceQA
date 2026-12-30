from functools import lru_cache
import os
from pathlib import Path
from portable import Reader

SOURCES = {
    'mini': ('deepset/minilm-uncased-squad2','934656cdda79824eabf503ed56e15c01ddbdbe3f',['vocab.txt']),
    'roberta': ('deepset/roberta-base-squad2','adc3b06f79f797d1c575d5479d6f5efe54a9e3b4',['merges.txt','vocab.json'])
}
def folder(name):
    path=os.getenv('QA_MODEL' if name=='mini' else 'QA_ROBERTA')
    if path:
        return Path(path)
    from huggingface_hub import hf_hub_download
    repo,revision,files=SOURCES[name]
    for filename in [*files,'config.json','model.safetensors']:
        target=hf_hub_download(repo,filename,revision=revision)
    return Path(target).parent

@lru_cache(maxsize=2)
def model(name):
    return Reader(folder(name))

if __name__=='__main__':
    for key in SOURCES:
        print(key,folder(key))
