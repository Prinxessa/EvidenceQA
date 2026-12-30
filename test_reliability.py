"""HTTP and inference checks with both pinned readers."""
from io import BytesIO
from app import app
c=app.test_client()
def ask(q,docs=None,status=200,**settings):
    data={'q':q,'t':'6',**settings}
    if docs:
        data['docs']=[(BytesIO(raw),name) for name,raw in docs]
    res=c.post('/ask',headers={'X-Local':'yes'},data=data)
    assert res.status_code==status,(res.status_code,res.data[:250])
    return res.json
if __name__=='__main__':
    for options in [{'t':'nan'},{'mode':'invalid'},{'t':'inf'},{'t':'21'}]:
        ask('Cost?',status=400,**options)
    for docs in [[('one.txt',b'and or the')],[('one.pdf',b'bad data')],[('one.txt',b'\xff')],[('a.txt',b'first'),('a.txt',b'second')]]:
        ask('Cost?',docs,400)
    assert ask('Where are the zebras?',mode='both')['best'] is None
    q='What is the housing deposit?'
    for mode in ['mini','roberta','both']:
        r=ask(q,mode=mode)
        print(mode,r['answer'],r['best']['margin'])
        assert r['answer']=='800 yuan'
        for h in r['hits']:
            assert h['text'][h['start']:h['end']]==h['answer']
    docs=[('old.txt',b'The housing deposit is 650 yuan.'),('new.txt',b'The housing deposit is 970 yuan.')]
    r=ask(q,docs,conflict='on')
    assert r['conflict'] and r['answer'] is None,r
    assert ask('Where will interviews take place?',guard='on')['answer'] is None
    assert ask('When will interviews take place?',guard='on',verify='on')['answer']=='April'
    assert ask('When will applicants receive their acceptance letters?',verify='on')['answer'] is None
    assert ask('What is the Aurora Fellowship application fee?',guard='on')['answer'] is None
    print('Reliability checks passed')
