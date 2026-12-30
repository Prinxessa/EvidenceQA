"""CPU inference for the two frozen BERT-family checkpoints, without a JIT."""
from pathlib import Path
import json, time
import numpy as np
from scipy.special import erf
from safetensors import safe_open
from tokenizers import BertWordPieceTokenizer, ByteLevelBPETokenizer, processors

class Reader:
    def __init__(self,folder):
        p=Path(folder)
        self.config=c=json.loads((p/'config.json').read_text())
        self.kind=c['model_type']
        self.roberta=self.kind=='roberta'
        assert self.kind in ('bert','roberta') and c['hidden_act']=='gelu'
        if self.roberta:
            self.tok=ByteLevelBPETokenizer(str(p/'vocab.json'),str(p/'merges.txt'))
            self.tok._tokenizer.post_processor=processors.RobertaProcessing(('</s>',2),('<s>',0))
        else:
            self.tok=BertWordPieceTokenizer(str(p/'vocab.txt'))
        self.tok.enable_truncation(384,stride=128,strategy='only_second')
        with safe_open(p/'model.safetensors',framework='numpy') as f:
            self.w={k:f.get_tensor(k) for k in f.keys()}
        self.size=(p/'model.safetensors').stat().st_size
    def forward(self,enc):
        w,c=self.w,self.config
        n=len(enc.ids)
        h=c['num_attention_heads']
        d=c['hidden_size']//h
        def dense(x,k):
            return x@w[k+'.weight'].T+w[k+'.bias']
        def norm(x,k):
            x=x-x.mean(-1,keepdims=True)
            return x/np.sqrt((x*x).mean(-1,keepdims=True)+c['layer_norm_eps'])*w[k+'.weight']+w[k+'.bias']
        k=self.kind+'.embeddings.'
        x=w[k+'word_embeddings.weight'][enc.ids]+w[k+'token_type_embeddings.weight'][enc.type_ids]
        x=norm(x+w[k+'position_embeddings.weight'][np.arange(n)+(2 if self.roberta else 0)],k+'LayerNorm')
        for i in range(c['num_hidden_layers']):
            k=f'{self.kind}.encoder.layer.{i}.'
            q,key,v=[dense(x,k+'attention.self.'+a).reshape(n,h,d).transpose(1,0,2) for a in ('query','key','value')]
            scores=(q@key.transpose(0,2,1))/np.float32(d**.5)
            scores-=scores.max(-1,keepdims=True)
            np.exp(scores,out=scores)
            scores/=scores.sum(-1,keepdims=True)
            y=(scores@v).transpose(1,0,2).reshape(n,h*d)
            x=norm(x+dense(y,k+'attention.output.dense'),k+'attention.output.LayerNorm')
            y=dense(x,k+'intermediate.dense')
            y=.5*y*(1+erf(y*np.float32(.5**.5)))
            x=norm(x+dense(y,k+'output.dense'),k+'output.LayerNorm')
        return dense(x,'qa_outputs').T
    def predict(self,q,text):
        start=time.perf_counter()
        enc=self.tok.encode(q,text)
        best=(-float('inf'),0,0)
        null=[]
        for win in [enc]+enc.overflowing:
            s,e=self.forward(win)
            null.append(float(s[0]+e[0]))
            idx=np.flatnonzero(np.array(win.sequence_ids)==1)
            if not idx.size: continue
            i=idx[:,None]
            j=idx[None,:]
            score=np.where((j>=i)&(j-i<30),s[i]+e[j],-np.inf)
            a,b=np.unravel_index(score.argmax(),score.shape)
            if score[a,b]>best[0]:
                best=float(score[a,b]),win.offsets[idx[a]][0],win.offsets[idx[b]][1]
        if not np.isfinite(best[0]): raise ValueError('No readable tokens')
        return dict(answer=text[best[1]:best[2]],start=best[1],end=best[2],margin=best[0]-min(null),span_score=best[0],null_score=min(null),windows=len(null),seconds=time.perf_counter()-start)
