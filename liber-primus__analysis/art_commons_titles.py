"""Per-day title lists (CSV) of the Internet Archive copies of Wikimedia Commons, uploads before 2014. Needs cv.json: archive.org advancedsearch for\nidentifier:wikimediacommons-20* (fields identifier,item_size; JSON). Three connections, stops after repeated refusals. argv: folder"""
import json,os,sys,calendar,subprocess,time,gzip
from concurrent.futures import ThreadPoolExecutor
os.chdir(sys.argv[1]); J=[]
for d in json.load(open('cv.json'))['response']['docs']:
    i=d['identifier']; k=i[17:]
    if k[:4]>='2014': continue
    if len(k)==6: J+=[(i,f'{k[:4]}-{k[4:]}-{n:02d}') for n in range(1,calendar.monthrange(int(k[:4]),int(k[4:]))[1]+1)]
    else: J.append((i,k))
J.sort(key=lambda t:t[1]); log=open('log.txt','a'); bad=[0]
def one(j):
    i,day=j; f=f'csv/{day}.csv.gz'
    if os.path.exists(f) or bad[0]>12: return
    for t in range(3):
        r=subprocess.run(['curl','-sS','-m','60','-A','image-research-script/1.0','-w','\n%{http_code}',f'https://archive.org/cors/{i}/{day}.csv'],capture_output=True)
        b,_,c=r.stdout.rpartition(b'\n')
        if c==b'200': gzip.open(f,'wb',3).write(b); bad[0]=0; return
        if c in(b'429',b'403'): bad[0]+=1; time.sleep(20)
        elif c==b'404': break
        else: time.sleep(3)
    log.write(f'{i} {day} {c.decode()}\n'); log.flush()
print(len(J),'days',J[0][1],J[-1][1],flush=True)
with ThreadPoolExecutor(3) as e: list(e.map(one,J))
print('done',len(os.listdir('csv')),'refusals',bad[0])
