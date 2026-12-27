# joins the catalogue and the RDoC page into one page with two views; run after make5.py and rdoc/build.py
import re,json,shutil,os
P='C:/AI-Projects/RodentBatchTrackerEditor-2.9.27/';OUT=P+'website/';os.makedirs(OUT+'c',exist_ok=True)
b=open('C:/AI-Projects/pose-work/page/index5.html',encoding='utf8').read();r=open(P+'rdoc_page/index.html',encoding='utf8').read()
def cut(h):
    css=h.split('<style>')[1].split('</style>')[0];body=h.split('<body>')[1].split('<script>{')[0];js=h.split('<script>{')[1].split('}</script></body>')[0];return css,body,js
def rep(s,*p):
    for a,c in p:assert a in s,a;s=s.replace(a,c)
    return s
(bc,bb,bj),(rc,rb,rj)=cut(b),cut(r)
def scope(css,i):
    v=re.search(r':root\{color-scheme:light dark;(.*?)\}',css)[1]
    css=re.sub(r':root[^{]*\{[^}]*\}','',css);css=re.sub(r'html\{[^}]*\}','',css).replace('*{box-sizing:border-box;min-width:0}','')
    assert 'body{margin:0;' in css;css=re.sub(r'body\{margin:0;([^}]*?);overflow-x:clip\}',r'&{\1}',css);assert 'body' not in css
    return f'#{i}{{{v};\n{css.strip()}\n}}\n'
for a,c in (('q','rq'),('count','rcount'),('list','rlist')):
    rj=rj.replace(f"$('{a}')",f"$('{c}')");rb=rb.replace(f'id="{a}"',f'id="{c}"');rc=re.sub(rf'#{a}\b',f'#{c}',rc)
rj=rj.replace('document.querySelectorAll',"$('rdoc').querySelectorAll");bj=re.sub(r"document\.querySelectorAll\('(video|\.e|\.grp|\.c)'\)",r"$('behaviours').querySelectorAll('\1')",bj);assert "document.querySelectorAll('.e')" not in bj
E=json.loads(re.search(r'^const E=(.*?);?$',bj,re.M)[1]);D=json.loads(re.search(r'^const D=(.*?);?$',rj,re.M)[1]);N={e['n'] for e in E};U={};K={};LF={}
NP='C:/AI-Projects/pose-work/site/num.json';NUM=json.load(open(NP)) if os.path.exists(NP) else {}
os.makedirs(OUT+'b',exist_ok=True)
def num(e,c,k):
    if not c.get('t1'):return 'c/'+c['f']
    n=f"{c['f']}_{k}";NUM.setdefault(n,len(NUM));shutil.copy2('C:/AI-Projects/pose-work/large/'+n+'.mp4',OUT+f'b/{NUM[n]}.mp4');return f'b/{NUM[n]}'
for e in E:
    for c in e['c']:k=K.get(c['f'],0);K[c['f']]=k+1;c['l']=num(e,c,k);LF[(c['f'],round(c.get('t0',0),1))]=c['l'];assert os.path.exists(OUT+c['l']+'.mp4'),c['l']
for d in D:
    for c in d['constructs']:
        for e in [c]+c['subs']:
            for k in e['clips']:k['big']=LF[(k['f'],round(k['a'],1))]
GR={'M':'Main sign','T':'Only in the right test','W':'Weak link'}
WHY={}
for l in open('C:/AI-Projects/pose-work/site/why.txt',encoding='utf8'):
    i,n,g,t,*o=l.rstrip('\n').split('|');WHY[(i,n)]=(GR[g],t,o[0] if o else '')
for d in D:
    for c in d['constructs']:
        for e in [c]+c['subs']:
            e['path']=[d['label'],c['label']]+([e['label']] if e is not c else [])
            for k in e['clips']:
                g,t,o=WHY.pop((e['id'],k['n']));k['g']=g;k['w']=t
                if o:assert o in e['units']['behavior'],(e['id'],o);k['o']=o
                x=U.setdefault(k['n'],[]);x.append([e['id'],' › '.join(e['path']),g,t])
assert not WHY,WHY
PT={e['id']:' › '.join(e['path']) for d in D for c in d['constructs'] for e in [c]+c['subs']}
for l in open('C:/AI-Projects/pose-work/site/why2.txt',encoding='utf8'):
    n,i,*z=l.rstrip('\n').split('|');assert n in N,n
    U.setdefault(n,[]).append(['','','Not in RDoC',z[0]] if i=='-' else [i,PT[i],GR[z[0]],z[1]])
assert not N-set(U),N-set(U)
PU={'Body care':'Body care. Not one of Scott\'s nine','Exploring':'Exploring (investigative)','Several':'Serves several purposes, judge by what follows','Rest and shelter':'Rest and shelter (shelter-seeking)','Eating and drinking':'Eating and drinking (ingestive)','Toilet':'Passing waste (eliminative)','Fighting and defence':'Fighting and defence (agonistic)','Mating':'Mating (sexual)','Caring for others':'Caring for others (epimeletic)','None':'No normal purpose'}
OR={'R':'Reflex, set off by a trigger','I':'Inborn pattern, needs no training','L':'Inborn, and strongly changed by learning','X':'Neither. It is a sign of a brain disorder'}
PH={'S':'Seeking (appetitive)','F':'Final act (consummatory)','':'Seeking or final act does not fit here'}
PS={}
for l in open('C:/AI-Projects/pose-work/site/psy.txt',encoding='utf8'):
    n,p,o,f,t=l.rstrip('\n').split('|');PS[n]=[PU[p],OR[o],PH[f],t]
assert set(PS)==N,(set(PS)^N)
exec(open('C:/AI-Projects/pose-work/site/psypage.py',encoding='utf8').read())
bj=re.sub(r'^const E=.*$',lambda m:'const E='+json.dumps(E)+';',bj,count=1,flags=re.M);rj=re.sub(r'^const D=.*$',lambda m:'const D='+json.dumps(D)+';',rj,count=1,flags=re.M)
for d in D:
    for c in d['constructs']:
        for e in [c]+c['subs']:
            for k in e['clips']:
                if k['n'] not in N:print('no catalogue entry for',k['n'])
act='const act=(l,n)=>`<span class="act"><button type="button" data-big="${l}" data-name="${n}" aria-label="Enlarge ${n}">Enlarge</button><button type="button" data-dl="${l}" data-name="${n}" aria-label="Download ${n}" hidden>Download</button></span>`;'
slug="const slug=s=>s.toLowerCase().replace(/[^a-z0-9]+/g,'-');"
bj=rep(bj,("vs.forEach(v=>{const r=v.getBoundingClientRect();if(r.top<innerHeight&&r.bottom>0){seen.add(v);start(v)}});","const kick=()=>vs.forEach(v=>{const r=v.getBoundingClientRect();if(r.width&&r.top<innerHeight&&r.bottom>0){seen.add(v);start(v)}});kick();addEventListener('kick',kick);"),('</button><small>${from','</button>${act(c.l,e.n)}<small>${from'),('const names=new Set',slug+act+'const U='+json.dumps(U)+';'+'E.forEach((e,i)=>{const k=E.slice(0,i).filter(x=>x.n==e.n).length;e.id="b-"+slug(e.n)+(k?"-"+(k+1):"")});\nconst names=new Set'),
 ('id="b${E.indexOf(e)}"','id="${e.id}"'),('href="#b${E.findIndex(e=>e.n==x[1])}"','href="#b-${slug(x[1])}"'),
 ("+'.'}</p></div><div class=\"g\">","+'.'}</p>${U[e.n]?`<details class=\"rd\" open><summary>How it relates to RDoC${U[e.n][0][0]?` (${U[e.n].length})`:''}</summary><ul>${U[e.n].map(u=>`<li>${u[0]?`<a href=\"#${u[0]}\">${u[1]}</a>`:''}<p><b class=\"gr\">${u[2]}.</b> ${u[3]}</p></li>`).join('')}</ul></details>`+`<p class=\"pp\"><a href=\"#y-${slug(e.n)}\">Its place in psychology</a></p>`:''}</div><div class=\"g\">"))
rj=rep(rj,("card(s,c)).join('')).join('')}</div></div></section>`","card(s,c)).join('')).join('')}<p class=\"back\"><a href=\"#domains\">Back to all domains</a>${D[i+1]?`<a href=\"#${D[i+1].id}\">Next: ${esc(D[i+1].label)}</a>`:''}</p></div></div></section>`"),
 ("vs.forEach(v=>{io.observe(v)","addEventListener('kick',()=>vs.forEach(v=>{const r=v.getBoundingClientRect();if(r.width&&r.top<innerHeight&&r.bottom>0)go(v)}));vs.forEach(v=>{io.observe(v)"),('</video><b>','</video>${act(c.big,c.n)}<b>'),('<b>${esc(c.n)}</b>','<b><a href="#b-${slug(c.n)}">${esc(c.n)}</a></b><p class="why"><b class="gr">${c.g}.</b> ${esc(c.w)}${c.o?` <i>NIMH lists “${esc(c.o)}” here.</i>`:""}</p>'),('${e.clips.length?`<div class="cl">','${e.clips.length?`<h4 class="rel">How these behaviours relate to ${e.path.map(esc).join(" › ")}</h4><div class="cl">'),('const B=',slug+act+'const B='))
rb=rep(rb,('Pick any box.</p>','Pick any box.</p><p class="key">Under each clip you can read how that behaviour relates to its box. <b>Main sign:</b> the behaviour itself is a usual measure. <b>Only in the right test:</b> it counts only in the situation described. <b>Weak link:</b> it has other common causes, so do not rely on it. These grades are our own reading, not NIMH\'s. The clips show what a behaviour looks like, and most were not filmed in that test.</p>'),('<header class="band"','<header id="domains" class="band"'),('<a href="https://claude.ai/artifact/JjgTJAjTtT4WoxyijyD8wR">mouse behaviour catalogue</a>','<a href="#behaviours">behaviour catalogue</a>'))
css=''':root{color-scheme:light dark;--bg:light-dark(#ffffff,#151517);--ink:light-dark(#19191d,#f1f0f3)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}html{scroll-padding-top:150px}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 "Atkinson Hyperlegible",Verdana,sans-serif;overflow-x:clip}
.page[hidden]{display:none}
#site{background:#1c181b;color:#fff;padding:0 max(4vw,16px)}#site div{max-width:1240px;margin:auto;display:flex;gap:4px 26px;flex-wrap:wrap}
#site a{color:#fff;text-decoration:none;font:700 17px/52px "Familjen Grotesk",Arial,sans-serif;border-bottom:4px solid transparent}#site a[aria-current]{border-color:#ff7d9b}#site a:hover{text-decoration:underline}#site a:focus-visible{outline:3px solid #ff7d9b;outline-offset:-3px}
#rdoc .back{display:flex;flex-wrap:wrap;gap:12px;margin:0;padding:8px 0 44px;max-width:none}#rdoc .back a{min-height:44px;padding:10px 18px;font-weight:700;text-decoration:none;border:2px solid var(--c);color:var(--ink)}#rdoc .back a:first-child{background:var(--c);color:var(--bg)}#rdoc .back a:hover{text-decoration:underline}
#rdoc .cl{grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:24px 20px;margin-top:10px;max-width:1100px}#rdoc .cl video{max-width:210px}#rdoc .rel{margin:26px 0 0}#rdoc .why{font-size:15px;line-height:1.45;margin:4px 0 6px}#rdoc .why i{font-style:normal;color:var(--soft)}#rdoc .why .gr,.rd .gr{display:inline;font:inherit;font-weight:700}#rdoc .key{font-size:16px}
@media(max-width:560px){#rdoc .cl{grid-template-columns:minmax(0,1fr)}#rdoc .cl video{max-width:none}}
.rd{margin-top:8px;font-size:15px}.rd summary{cursor:pointer;font-weight:700;min-height:32px;padding:4px 0}.rd ul{margin:4px 0 0;padding:0;list-style:none}.rd li{padding:8px 0;border-top:1px solid var(--line)}.rd li p{margin:2px 0 0}
#allb{padding-block:30px 34px}#allb h2{margin:0}#behaviours .ak{display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center;max-width:none;margin:10px 0 0}#behaviours .ak2{font-size:14px;color:var(--soft);max-width:900px;margin:22px 0 0}
#bmap{columns:6 170px;column-gap:14px;margin-top:22px}#bmap>div{break-inside:avoid;margin-bottom:22px}#bmap h3{font-size:18px;line-height:1.15;margin:0 0 8px}
#behaviours .y{font-size:14px;line-height:1.25;padding:6px 9px;text-decoration:none;color:var(--ink);overflow-wrap:break-word}#bmap .y{display:block;margin-top:5px}
#behaviours .y0{background:var(--pink);color:var(--bg);font-weight:700}#behaviours .y1{box-shadow:inset 0 0 0 2px var(--pink);font-weight:700}#behaviours .y2{border:1px dashed var(--soft);padding:5px 8px;color:var(--soft)}
#behaviours a.y:hover{text-decoration:underline}#behaviours a.y:focus-visible{outline:3px solid var(--ink);outline-offset:2px}.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
#bmap a.y{min-height:36px;padding-block:4px;display:flex;justify-content:space-between;align-items:center;gap:6px}.vs{display:flex;flex:none;gap:3px}.vw{width:auto;height:31px;fill:currentColor;vertical-align:-7px;flex:none}#behaviours .vk{font-size:15px;gap:6px 20px}
@media(max-width:560px){.vw{height:23px}.vs{flex-wrap:wrap;justify-content:end}#bmap{columns:2;column-gap:10px}#bmap a.y{padding-block:9px}}
body .act{display:flex;flex-wrap:wrap;gap:0 14px;margin-top:4px}body .act button{font:700 14px/36px "Atkinson Hyperlegible",Verdana,sans-serif;min-height:36px;padding:0;border:0;background:none;color:inherit;text-decoration:underline;text-underline-offset:3px;cursor:pointer}body .act button[hidden]{display:none}
dialog{width:min(1000px,96vw);max-width:none;max-height:96vh;padding:0;border:0;background:#1c181b;color:#fff;overflow:auto}dialog::backdrop{background:#000c}
dialog video{display:block;width:100%;height:min(70vh,720px);object-fit:contain;background:#000}
.db{padding:14px 18px 18px}.db h2{font:700 24px/1.1 "Familjen Grotesk",Arial,sans-serif;margin:0}.db p{margin:6px 0 0;font-size:15px}.db a{color:#ff9db3}
.dr{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}.dr button{font:700 16px "Atkinson Hyperlegible",Verdana,sans-serif;min-height:44px;padding:0 16px;border:1px solid #8c7f86;background:none;color:#fff;cursor:pointer}.dr button[hidden]{display:none}.dr #dd{background:#ff7d9b;border-color:#ff7d9b;color:#1c0a10}.dr button:focus-visible,.act button:focus-visible{outline:3px solid #ff7d9b;outline-offset:2px}.dr #dx{margin-left:auto}
#toast{position:fixed;left:50%;bottom:24px;translate:-50% 0;z-index:20;background:#1c181b;color:#fff;padding:10px 18px;border:1px solid #8c7f86;max-width:90vw}#toast[hidden]{display:none}
#menu{position:fixed;z-index:15;background:#1c181b;border:1px solid #8c7f86;padding:4px 0}#menu[hidden]{display:none}#menu button{display:block;width:100%;min-height:44px;padding:0 22px;border:0;background:none;color:#fff;text-align:left;font:16px "Atkinson Hyperlegible",Verdana,sans-serif;cursor:pointer}#menu button:hover,#menu button:focus-visible{background:#4a2933;outline:0}#menu button[hidden]{display:none}
@media(min-width:761px){#site{position:sticky;top:0;z-index:9}.page nav{top:56px!important}}
@media(max-width:760px){html{scroll-padding-top:185px}#site a{font-size:16px}}
'''
route='''{
const pages=[...document.querySelectorAll('.page')],tabs=[...document.querySelectorAll('#site a')],at={};let cur='';
const go=()=>{const id=decodeURIComponent(location.hash.slice(1)),el=id&&document.getElementById(id),p=el&&el.closest('.page')||pages[0];
if(cur!=p.id){if(cur)at[cur]=scrollY;cur=p.id;pages.forEach(x=>x.hidden=x!=p);tabs.forEach(t=>t.hash=='#'+p.id?t.setAttribute('aria-current','page'):t.removeAttribute('aria-current'))}
if(!el||el==p)scrollTo(0,at[p.id]||0);else{if(!el.getClientRects().length){const q=p.querySelector('input[type=search]');q.value='';p.querySelector('#sc')&&(p.querySelector('#sc').checked=false);p.querySelector('#views button')?.click();q.dispatchEvent(new Event('input'))}el.scrollIntoView()}setTimeout(()=>dispatchEvent(new Event('kick')),60)};
addEventListener('hashchange',go);let y=0;addEventListener('scroll',()=>{if(cur)at[cur]=scrollY},{passive:true});
tabs.forEach(t=>t.addEventListener('click',e=>{if(t.hasAttribute('aria-current')){e.preventDefault();scrollTo(0,0)}}));go()}'''
big='''{
const $=i=>document.getElementById(i),dg=$('dg'),v=$('dv');let set=[],i=0,dl=null,busy=0,tm;
const say=t=>{(dg.open?dg:document.body).append($('toast'));$('toast').textContent=t;$('toast').hidden=!t;clearTimeout(tm);if(t)tm=setTimeout(()=>$('toast').hidden=true,5000)};
const show=k=>{i=(k+set.length)%set.length;const b=set[i],src=b.closest('.act').parentElement.querySelector('small');v.src=b.dataset.big+'.mp4';v.play().catch(()=>{});$('dn').textContent=b.dataset.name;const wy=b.closest('.act').parentElement.querySelector('.why');$('dw').innerHTML=wy?wy.closest('.e').querySelector('.rel').textContent.replace('these behaviours relate','this relates')+'. '+wy.innerHTML:'';$('dw').hidden=!wy;$('ds').innerHTML=src.innerHTML;$('dc').textContent=`Clip ${i+1} of ${set.length}`};
const save=async(l,n)=>{if(!dl||busy)return;busy=1;say('Getting the clip ready');try{const r=await fetch(l+'.mp4');if(!r.ok)throw Error();const data=await r.blob();say('');await dl.save({filename:n.toLowerCase().replace(/[^a-z0-9]+/g,'-')+'-'+l.replace(/\W+/g,'')+'.mp4',data});say('Clip saved. Its source is written inside the file.')}
catch(e){const c=e&&e.code;say(c=='declined'?'':c=='rate_limited'?'Another download is still open. Try again in a moment.':c=='host_unavailable'?'This app cannot save files. Open the page in a browser.':'The clip could not be saved. Try again.')}busy=0};
document.addEventListener('click',e=>{const b=e.target.closest('[data-big]'),d=e.target.closest('[data-dl]');if(d)save(d.dataset.dl,d.dataset.name);if(b){set=[...b.closest('.page').querySelectorAll('[data-big]')].filter(x=>x.getClientRects().length);dg.showModal();show(set.indexOf(b))}if(e.target==dg)dg.close();if(e.target.closest('#ds a[href^="#"]'))dg.close()});
let mb;const mn=$('menu'),off=()=>mn.hidden=true;
document.addEventListener('contextmenu',e=>{const a=e.target.closest('.page video')?.closest(':has(>.act)')?.querySelector('.act');if(!a)return off();e.preventDefault();mb=a.querySelector('[data-big]');$('md').dataset.dl=mb.dataset.big;$('md').dataset.name=mb.dataset.name;mn.hidden=false;const w=mn.getBoundingClientRect();mn.style.left=Math.max(4,Math.min(e.clientX,innerWidth-w.width-4))+'px';mn.style.top=Math.max(4,Math.min(e.clientY,innerHeight-w.height-4))+'px';$('me').focus({preventScroll:true})});
$('me').onclick=()=>mb.click();document.addEventListener('click',off);addEventListener('scroll',off,{passive:true});document.addEventListener('keydown',e=>{if(e.key=='Escape')off()});
$('dp').onclick=()=>show(i-1);$('dq').onclick=()=>show(i+1);$('dx').onclick=()=>dg.close();$('dd').onclick=()=>save(set[i].dataset.big,set[i].dataset.name);
dg.addEventListener('close',()=>{v.pause();v.removeAttribute('src');v.load();document.body.append($('toast'))});
Promise.resolve(window.claude?.use?.('downloads')).then(d=>{if(!d)return;dl=d;document.querySelectorAll('[data-dl]').forEach(b=>b.hidden=false);$('dd').hidden=false}).catch(()=>{})}'''
route=route.replace("if(cur)at[cur]=scrollY;cur=p.id","cur=p.id").replace("let y=0;","")
# the map of every classified behaviour
import html as _h
def ic(v):
    c,m,b={'above':('translate(11 8) rotate(90)','translate(0 7.300)','2 0 19 23'),'below':('translate(11 15) rotate(-90)','translate(0 -8.300)','2 0 19 23'),'side':('translate(8 11)','translate(13 0)','0 0 33.500 23')}[v]
    return f'<svg class="vw" viewBox="{b}" aria-hidden="true"><g transform="{c}"><rect x="-8" y="-3.800" width="9.600" height="7.600" rx="1.600"/><path d="M2.500-1.200 6-3.400v6.800L2.500 1.200z"/></g><g transform="{m}"><path d="M5 15c0-4 3-6.500 6.500-6.500 2 0 3.300.8 4.300 2a1.900 1.900 0 1 1 2.300 1.900L20 15z"/><path d="M5.500 14.500C3 14.500 2.500 12.500 3.500 11" fill="none" stroke="currentColor" stroke-width="1.300"/></g></svg>'
VT={'above':'above','below':'below','side':'the side'};VO=['above','below','side']
OV={}
for l in open('C:/AI-Projects/pose-work/site/outview.txt',encoding='utf8'):
    if l.strip():a,b=l.strip().split('|');OV[a]=b.split(',') if b else []
NOVID={'Stretched attend','Aggressive bite','Boxing','Post-copulatory grooming'}  # Stanford page is text only: checked, no clip
def vs_(v):return ''.join(ic(x) for x in VO if x in v)
def vt(v):return 'Filmed from '+' and '.join(VT[x] for x in VO if x in v)+'.' if v else 'Camera view not checked.'
LN={'S':"Stanford's ethogram",'M':'the MABe challenge','H':'HomeCageScan','L':'Live Mouse Tracker','D':'DeepOF','A':'a scored set on this page','P':'a research paper'}
T=json.loads(re.search(r'^const T=(.*?);?$',bj,re.M)[1]);TT={x[0]:x for g in T for x in g[1]};seenT=set();seenN=set();cnt=[0,0,0];MAP=[];sl=lambda t:re.sub('[^a-z0-9]+','-',t.lower())
for l in open('C:/AI-Projects/pose-work/site/allmap.txt',encoding='utf8').read().split('\n'):
    if l[:1]=='#':
        if l[1:2]!=' ':MAP.append([l[1:],[]])
        continue
    if not l:continue
    n,k,t=l.split('|');k=k;url='';hit=''
    if t=='=':
        x=TT[n];seenT.add(n);hit=x[1];url='' if hit else (x[2][0] if x[2] else x[3])
    elif t!='-':
        hit=t
        if 'S' in k:seenT.add(n)
    if n in NOVID:url=''
    if hit:assert hit in N,hit;seenN.add(hit)
    i=0 if hit else 1 if url else 2;cnt[i]+=1
    tip=_h.escape('Named by '+', '.join(LN[c] for c in k)+'. '+(f'Shows the clips of “{hit}”.' if hit and hit.lower()!=n.lower() else ['Clip on this page.','Opens a video on another site.','No video found yet.'][i]),True)
    vv={e['v'] for e in E if e['n']==hit} if hit else set(OV[n]) if url else set()
    if hit or url:tip+=' '+_h.escape(vt(vv),True)
    vh=f'<span class="vs">{vs_(vv)}</span><span class="vh">, {vt(vv).lower()[:-1]}</span>' if hit or url else ''
    MAP[-1][1].append(f'<a class="y y0" data-go href="#b-{sl(hit)}" title="{tip}"><span>{n}</span>{vh}</a>' if hit else f'<a class="y y1" href="{_h.escape(url,True)}" title="{tip}"><span>{n}</span>{vh}<span class="vh">, on another site</span></a>' if url else f'<span class="y y2" title="{tip}">{n}<span class="vh">, no video found yet</span></span>')
assert seenT==set(TT),set(TT)-seenT
print('map',cnt,sum(cnt),'catalogue names not in the map:',sorted(N-seenN))
MH=f"""<section class="band" id="allb" aria-labelledby="ah"><div class="in"><h2 id="ah">Behaviours people have classified</h2><p class="ak">{sum(cnt)} names, all we found in seven kinds of source. <span class="y y0">{cnt[0]} filled: clip on this page</span> <span class="y y1">{cnt[1]} thick border: video on another site</span> <span class="y y2">{cnt[2]} dashed: no video found yet</span></p><p class="ak vk"><b>Camera figures:</b> <span>{ic('above')} filmed from above</span> <span>{ic('below')} from below</span> <span>{ic('side')} from the side</span> <span>No figure on a thick border: view not checked</span></p><div id="bmap">"""+''.join(f'<div><h3>{g}</h3>{"".join(x)}</div>' for g,x in MAP)+"""</div><p class="ak2">Names come from <a href="https://mousebehavior.org/">Stanford's mouse ethogram</a>, the <a href="https://www.kaggle.com/competitions/MABe-mouse-behavior-detection">MABe challenge</a>, <a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC6125369/">HomeCageScan</a>, <a href="https://github.com/fdechaumont/lmt-analysis">Live Mouse Tracker</a>, <a href="https://pmc.ncbi.nlm.nih.gov/articles/PMC10354203/">DeepOF</a>, and the scored sets and papers listed below. A filled box can lead to the closest behaviour we have clips of. Names that mean the same thing are joined.</p></div></section>"""
bb=rep(bb,('<div id="wall"',MH+'<div id="wall"'))
m=re.search(r"\$\('tree'\)\.addEventListener\('click',(e=>\{.*?;show\(\)\})\);show\(\);",bj);assert m
bj=bj.replace(m[0],f"const go2={m[1]};$('tree').addEventListener('click',go2);$('bmap').addEventListener('click',go2);show();")

h=f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Mouse behaviour and RDoC</title>
<meta name="claude:search" content="A mouse behaviour library in three views. One is a video catalogue of behaviours and subclasses with source and licence under every clip, camera filters, search and the full Stanford ethogram. The other is the NIMH RDoC matrix, with the official definitions beside mouse questions, tests and what to score. The third places every behaviour in experimental psychology: purpose, inborn or learned, kinds of learning, stages of defence and kinds of aggression. All link to each other. Every clip opens in a large view and can be downloaded. A visual ethogram and research domain criteria guide.">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Familjen+Grotesk:wght@500;700&family=Atkinson+Hyperlegible:wght@400;700&display=swap">
<style>
{css}{scope(bc,'behaviours')}{scope(rc,'rdoc')}{PCSS}</style></head><body>
<nav id="site" aria-label="Site"><div><a href="#behaviours" aria-current="page">Behaviour catalogue</a><a href="#rdoc">RDoC matrix</a><a href="#psychology">Psychology classes</a></div></nav>
<div class="page" id="behaviours">{bb}</div>
<div class="page" id="rdoc" hidden>{rb}</div>
<div class="page" id="psychology" hidden>{PB}</div>
<dialog id="dg" aria-labelledby="dn"><video id="dv" controls muted loop playsinline></video><div class="db"><h2 id="dn"></h2><p id="dw"></p><p id="ds"></p><p id="dc"></p><div class="dr"><button id="dp">Previous</button><button id="dq">Next</button><button id="dd" hidden>Download</button><button id="dx">Close</button></div></div></dialog><div id="menu" role="menu" hidden><button role="menuitem" id="me">Enlarge</button><button role="menuitem" id="md" data-dl="" hidden>Download</button></div><div id="toast" role="status" hidden></div>
<script>{{{bj}}}</script>
<script>{{{rj}}}</script>
<script>{PJS}</script>
<script>{route}</script>
<script>{big}</script></body></html>'''
open(OUT+'index.html','w',encoding='utf8').write(h)
F=sorted(set(re.findall(r'"f": "([^"]+)"',h)))
for f in F:shutil.copy2('C:/AI-Projects/RodentBatchTrackerEditor-2.9.27/behaviour_page/c/'+f+'.mp4',OUT+'c/')
json.dump(NUM,open(NP,'w'));print(len(NUM),'large',len(h)//1024,'KB',len(F),'clips',len(U),'behaviours linked to RDoC')
