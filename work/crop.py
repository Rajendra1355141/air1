
import pymupdf,re,json,os,gzip,sys,io,numpy as np,time,collections
from PIL import Image
R='/home/user/p/';O='/home/user/x/';os.makedirs(O,exist_ok=True)
FT=re.compile(r'mathongo|#Paper|#Math|Join|Relevant|links\.|Questions$|Bank$|Playstore|MARKS',re.I)
def info(d):
    M=[];B=[];end=None
    for pi,p in enumerate(d):
        W=p.get_text('words');H=p.rect.height;wd=p.rect.width
        L=collections.defaultdict(list)
        for w in W:L[(w[5],w[6])].append(w)
        top,bot=0,H;rows=[]
        for l in L.values():
            l.sort(key=lambda w:w[0]);t=' '.join(w[4] for w in l);y0=min(w[1] for w in l);y1=max(w[3] for w in l);rows.append((y0,y1,t,l[0][0]))
        for y0,y1,t,x in rows:
            head=re.search(r'mathongo|JEE Main (Previous|20\d\d)|Question Paper|Question Bank|Chapter-wise|Questions with|Answer Keys?$|#\w+|Join the Most|MARKS app|^Questions$|JEE Mains? 20',t,re.I)
            if head and not re.match(r'^Q\d',t):
                if y1<H*.11:top=max(top,y1)
                elif y0>H*.88:bot=min(bot,y0)
            if re.match(r'^(ANSWER KEYS?|Answer Keys?)$',t.strip()) and y0<H*.9:B.append((pi,y0))
        # chapter name printed in footer/header next to the known strings
        for y0,y1,t,x in rows:
            if y0>H*.88 and y0>=bot-26 and y1<=bot+2 and len(t)<60 and not re.match(r'^\(?[1-4]\)|^Q\d',t) and bot<H:pass
        for w in W:
            m=re.match(r'^Q(\d+)\.?',w[4])
            if m and w[0]<wd*.2:M.append((pi,w[1],w[3]))
        info.tb[pi]=(top,bot)
    M.sort();return M,sorted(B)
info.tb={}
Z=2.1
def run(items,src,lim=None):
    d=pymupdf.open(R+src+'.pdf');info.tb={};M,B=info(d);tb=dict(info.tb);pix={}
    def pg(i):
        if i not in pix:
            for k in [k for k in pix if k<i-1]:del pix[k]
            p=d[i].get_pixmap(matrix=pymupdf.Matrix(Z,Z));pix[i]=np.frombuffer(p.samples,np.uint8).reshape(p.h,p.w,p.n)[:,:,:3]
        return pix[i]
    out=[]
    for id,_,pi,yy in items:
        f=O+id+'.webp'
        if os.path.exists(f):continue
        k=min(range(len(M)),key=lambda j:(M[j][0]!=pi,abs(M[j][1]-yy)));a=M[k];nx=M[k+1] if k+1<len(M) else (a[0],tb[a[0]][1]-2,0)
        for b in B:
            if b>(a[0],a[1]) and b<(nx[0],nx[1]):nx=(b[0],b[1],0);break
        parts=[]
        for q in range(a[0],min(nx[0],a[0]+2)+1):
            I=pg(q);top,bot=tb[q];ink=(I<150).any(2)
            y0=int((a[1])*Z) if q==a[0] else int((top+2)*Z);y1=int(nx[1]*Z) if q==nx[0] else int((bot-2)*Z)
            if q==a[0]:
                yc=y0  # go up to the blank line above the question number
                lo=max(0,y0-int(22*Z));r=ink[:,int(20*Z):-int(10*Z)].any(1)
                while yc>lo and (r[yc-3:yc+1].any()):yc-=1
                y0=yc
            if q==nx[0]:
                yc=y1;lo=max(0,y1-int(22*Z));r=ink[:,int(20*Z):-int(10*Z)].any(1)
                while yc>lo and (r[yc-3:yc+1].any()):yc-=1
                y1=yc
            if y1-y0<8:continue
            J=I[y0:y1].copy();J[J.min(2)>212]=255;kk=(J<200).any(2);rr=np.where(kk.any(1))[0]
            if len(rr)<3:continue
            parts.append(J[max(0,rr[0]-4):rr[-1]+6])
        if not parts:out.append((id,'empty'));continue
        w=max(x.shape[1] for x in parts);J=np.vstack([np.pad(x,((0,0),(0,w-x.shape[1]),(0,0)),constant_values=255) for x in parts])
        cc=np.where((J<200).any(2).any(0))[0];J=J[:,max(0,cc[0]-6):cc[-1]+7]
        im=Image.fromarray(J);sat=(J.max(2).astype(int)-J.min(2)).max()
        if sat<60:im=im.convert('L')
        if im.width>900:im=im.resize((900,round(im.height*900/im.width)),Image.LANCZOS)
        im.save(f,'WEBP',quality=58,method=4);out.append((id,im.width,im.height,os.path.getsize(f)))
    return out

if __name__=='__main__':
    import zipfile
    os.makedirs('/home/user/xz',exist_ok=True)
    by=collections.defaultdict(list)
    for x in json.load(open('/home/user/crop.json')):by[x[1]].append(x)
    for s,v in by.items():
        zf='/home/user/xz/'+s+'.zip'
        if os.path.exists(zf):continue
        t=time.time()
        if os.path.exists(zf+'.ok'):continue
        try:r=run(v,s)
        except Exception as e:print('FAIL',s,e,flush=True);continue
        z=zipfile.ZipFile('/home/user/t.zip','w')
        for x in v:
            if os.path.exists(O+x[0]+'.webp'):z.write(O+x[0]+'.webp',x[0]+'.webp')
        z.writestr('info.json',json.dumps(r));z.close();import shutil;shutil.copy('/home/user/t.zip',zf);print(s,len(r),round(time.time()-t),flush=True)
    print('ALLDONE',flush=True)
