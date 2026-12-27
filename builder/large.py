# one file per clip for the large view and download, from the originals where they are on disk
import json,re,subprocess,os,glob,sys,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor as T
cv2.setNumThreads(1)
FF='C:/AI-Projects/rodent-target/stage/tools/ffmpeg/ffmpeg.exe';OUT='C:/AI-Projects/pose-work/large/';os.makedirs(OUT,exist_ok=True)
E=json.loads(re.search(r'^const E=(.*?);?$',open('page/index5.html',encoding='utf8').read(),re.M)[1])
src=open('pcut.py').read();ns={'json':json,'os':os};exec(src[src.index('S=['):src.index('J={}')],ns);S={'x_p_'+a:d for a,b,d in ns['S']}
X=json.load(open('hunt/new.json'));PV='hunt/pv/';NEW={'x_p_attend':[(PV+'vig.mp4',43.6,3.8),(PV+'vig.mp4',53.6,5.8)],'x_p_nurse':[(PV+'en1.mp4',2,6)],'x_p_pupdrag':[(PV+'en3.mp4',0,9)],'x_p_puphostile':[(PV+'elife-64680-video1.mp4',8,8),(PV+'elife-64680-video4.mp4',6,8)]}
U={f['name']:f['download_url'] for f in json.load(open('hunt/rat.json'))['files']};RZ=json.load(open('hunt/rz.json'));RC={(r[0],r[1]):r for r in json.load(open('hunt/rc.json'))}
RT={n:[r for r in RZ if r[0]==t] for n,t in(('x_rat_side','lateralthreat'),('x_rat_box','uprightposture'),('x_rat_pin','keepdown'))}
CR={}
for f in sorted(glob.glob('crim/f/*.npz')):
    m=re.search(r'([^\\/]+)_([ts])_([a-z_]+)_(\d+)\.npz',f);CR.setdefault(f'x_crim_{m[3]}_{m[2]}',[]).append(f)
SRC=dict(stu='Sturman et al. 2020, zenodo.org/records/3608658, CC BY 4.0',deg='DeepEthogram 2021, github.com/jbohnslav/deepethogram, no licence stated: ask the authors before sharing',etho='DeepEthoProfile, zenodo.org/records/14782614, MIT licence',crim='CRIM13, Caltech, data.caltech.edu/records/4emt5-b0t10, CC BY',rat='Rat Social Behavior Dataset 2025, doi.org/10.6084/m9.figshare.30393298, shared without restrictions')
def meta(e,c):
    s=f"{c['mouse']}, {c['u']}, {c['lic']}" if c.get('u') else SRC.get(e['s'],SRC['deg'])+', '+c['mouse']
    return ['-metadata','title='+e['n'],'-metadata','comment=Source: '+s+'. Cropped and shortened.']
V=['-an','-c:v','libx264','-crf','23','-pix_fmt','yuv420p','-threads','2','-movflags','+faststart']
def job(a):
    e,c,k=a;f=c['f'];o=f'{OUT}{f}_{k}.mp4'
    if os.path.exists(o) and '-f' not in sys.argv:return o,'have',e['s']
    M=meta(e,c);sz="scale='min(960,iw)':-2,scale=trunc(iw/2)*2:trunc(ih/2)*2,setsar=1"
    def run(i,vf,L=None,why=''):
        r=subprocess.run([FF,'-y','-v','error',*i,*(['-t',str(L)] if L else []),'-vf',vf,*V,*M,o],capture_output=True,text=True);assert r.returncode==0,(o,r.stderr[-200:]);return o,why,e['s']
    if f in CR:
        z=np.load(CR[f][k]);F=z['f'];lo,hi=np.percentile(F[::5],[1,99.5]);g=1.0 if np.median(F)>90 else .75;H,W=F[0].shape
        t=(255*(np.clip((np.arange(256)-lo)/max(hi-lo,1),0,1)**g)).astype('u1');W2,H2=W//2*2,H//2*2
        subprocess.run([FF,'-y','-v','error','-f','rawvideo','-pix_fmt','gray','-s',f'{W2}x{H2}','-r','25','-i','-',*V,*M,o],input=t[F[:,:H2,:W2]].tobytes(),check=True);return o,'big',e['s']
    if f in S:
        i,a,b,cr=S[f][k];p=glob.glob(f'papers/{i:03d}.*')[0]
        if cr is None:
            v=cv2.VideoCapture(p);fps=v.get(5) or 25;v.set(1,int(a*fps));m=0
            for j in range(int((b-a)*fps)):
                ok,q=v.read()
                if not ok:break
                if j%5==0:m=np.maximum(m,q.max(2))
            H,W=m.shape;y,x=np.nonzero(m>40);cr=(x.min()/W,y.min()/H,(x.max()+1)/W,(y.max()+1)/H)
            if i==25:cr=(cr[0]+.01,cr[1],cr[2],cr[1]+(cr[3]-cr[1])*.36)
        return run(['-ss',str(a),'-i',p],f'crop=iw*{cr[2]-cr[0]:.4f}:ih*{cr[3]-cr[1]:.4f}:iw*{cr[0]:.4f}:ih*{cr[1]:.4f},'+sz,round(b-a,2),'big')
    if f in NEW:p,a,L=NEW[f][k];return run(['-ss',str(a),'-i',p],sz,L,'big')
    if f in RT:
        r=RT[f][k];x,y=r[7],r[8];q=RC[(r[0],r[1])]
        return run(['-ss',str(q[5]),'-i',U[r[1]+'.mp4']],f'crop=696:696:{2*x}:{2*y},setsar=1',q[6],'big')
    p=f'page/c/{f}.mp4'
    return run((['-ss',str(c['t0']),'-i',p] if c.get('t1') else ['-i',p]),sz,round(c['t1']-c['t0'],3) if c.get('t1') else None,'same')
n={};J=[]
for e in E:
    for c in e['c']:k=n.get(c['f'],0);n[c['f']]=k+1;J.append((e,c,k))
def safe(j):
    try:return job(j)
    except Exception as x:return (j[1]['f'],'ERR '+repr(x)[:260],j[0]['s'])
with T(4) as p:R=list(p.map(safe,J))
from collections import Counter
print(Counter((r[2],r[1][:4]) for r in R));print([r for r in R if r[1].startswith('ERR')][:6]);print(len(glob.glob(OUT+'*')),sum(os.path.getsize(x) for x in glob.glob(OUT+'*'))//10**6,'MB')
