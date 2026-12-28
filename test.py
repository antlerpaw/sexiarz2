import json,os
D=json.load(open('data/demots.json'));assert len(D)==8
assert all(os.path.exists(f"rizzrywka/demot/{d['slug']}/index.html") for d in D)
assert os.path.getsize('index.html')<100000
print('ok',len(D),'demot pages',os.path.getsize('index.html'),'bytes')
