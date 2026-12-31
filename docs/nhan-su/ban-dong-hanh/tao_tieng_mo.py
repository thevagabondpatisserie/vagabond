"""Tạo tiếng gõ mõ cho màn Gõ mõ tịnh khẩu (anh Việt duyệt 30/12/2026).

    python3 docs/nhan-su/ban-dong-hanh/tao_tieng_mo.py vagabond/public/am_thanh/go_mo

Techno, Lofi, Handpan tổng hợp bằng toán. Piano Satie là nhạc có sẵn giấy phép CC BY 3.0, xem README.md.
Cần numpy, ffmpeg và mạng.
Mỗi bộ có <bộ>.mp3 (các tiếng chạm nối nhau) và có thể có <bộ>-nen.mp3 (nhạc nền lặp).
In ra vị trí từng tiếng để chép vào BO_TIENG trong tinh_tam_toan_man.js.
App tự dò chỗ bắt đầu có tiếng nên phần đệm của MP3 không làm trễ tiếng hay lệch nhịp.
"""
import hashlib
import json
import os
import subprocess
import sys
import urllib.request
import wave

import numpy as np

SR=44100; R=np.random.default_rng(7); OUT=sys.argv[1]
T=lambda d:np.arange(int(d*SR))/SR
def chuan(x,p=1.):return x*p/np.max(np.abs(x))
def duoi(x,s=.01):
    n=min(len(x),int(s*SR));x=x.copy();x[-n:]*=np.linspace(1,0,n);return x
def loc(x,lo=0,hi=1e9,m=.15):
    n=2*len(x);f=np.fft.rfftfreq(n,1/SR);g=1/(1+(f/hi)**6)
    if lo:g=g*(1-1/(1+(f/lo)**6))
    return np.fft.irfft(np.fft.rfft(x,n)*g,n)[:len(x)]
def tp(ds,d,cao=1.):  # đúng công thức taoAm trong app
    t=T(d);return duoi(sum(a*np.sin(2*np.pi*f*cao*t+k*2.399*(k>0))*np.exp(-t/tt)*(1-np.exp(-t/v)) for k,(f,a,tt,v) in enumerate(ds)),d*.25)
MO=[(640,1,.0145,.0005),(1143,.07,.012,.0005),(566,.13,.03,.002),(632,.1,.14,.03),(646,.09,.14,.03),(574,.045,.15,.04),(654,.031,.13,.03),(680,.024,.12,.04),(610,.018,.15,.04),(544,.02,.14,.04)]
CH=[(317.8,.09,8,.004),(318.2,.08,8,.004),(888.9,.2,6,.003),(889.12,.17,6,.003),(1644,.42,3.6,.002),(1661,.05,2.2,.002),(2569,.16,.95,.002),(3649,.05,.4,.001),(4824,.012,.2,.001)]
mo=lambda c=1.:chuan(tp(MO,.6,c)); chuong=lambda c=1.,d=6:chuan(tp(CH,d,c))
hz=lambda m:440*2**((m-69)/12)
def kick():
    t=T(.42);f=48+190*np.exp(-t/.028);x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.15)
    x=np.tanh(4.5*x)+.35*loc(R.normal(size=len(t)),1500,6000)*np.exp(-t/.004);return chuan(duoi(x))
def hat(d=.05):t=T(d*5);return chuan(duoi(loc(R.normal(size=len(t)),7000,14000)*np.exp(-t/d)))
def clap():
    t=T(.3);e=sum(np.where(t>=o,np.exp(-(t-o)/.009),0) for o in(0,.011,.022))+.5*np.where(t>.03,np.exp(-(t-.03)/.07),0)
    return chuan(duoi(loc(R.normal(size=len(t)),900,5000)*e))
def cua(f,t,h=30):
    return sum(np.sin(2*np.pi*f*k*t)/k for k in range(1,h) if f*k<15000)
def stab(root=57,d=1.1):
    t=T(d);x=0
    for m in(0,3,7,10,12):
        for l in(.996,1.004):x=x+cua(hz(root+m)*l,t)
    return chuan(duoi((loc(x,150,3200)*np.exp(-t/.09)+.5*loc(x,150,900)*np.exp(-t/.28)),.1))
def acid(m,d,mo_loc):
    t=T(d);f=hz(m);x=0
    for k in range(1,40):
        if f*k>12000:break
        fc=200+mo_loc*np.exp(-t/.07);r=f*k/fc
        x=x+np.sin(2*np.pi*f*k*t)/k/np.sqrt((1-r*r)**2+(r/5)**2+1e-9)
    return chuan(duoi(np.tanh(.6*x)*np.exp(-t/.16),.02))
def rhodes(ms,d):
    t=T(d);x=0
    for m in ms:
        f=hz(m);x=x+np.sin(2*np.pi*f*t+1.3*np.exp(-t/.35)*np.sin(2*np.pi*f*t))*np.exp(-t/1.4)
    return chuan(duoi(loc(x,0,2600)*(1-np.exp(-t/.006))*(1+.12*np.sin(2*np.pi*4.5*t)),.25))
def pan(m,d=3.2):
    f=hz(m);return chuan(tp([(f,1,1.1,.002),(2*f,.55,.7,.002),(3.002*f,.3,.4,.001),(f*1.004,.3,1.,.002),(5.1*f,.05,.05,.0005)],d))
class Ban:
    def __init__(s,d):s.x=np.zeros(int((d+3)*SR));s.v=np.zeros_like(s.x);s.d=d
    def dat(s,t,a,g=1,vang=0):
        i=int(t*SR);n=min(len(a),len(s.x)-i)
        if n>0:s.x[i:i+n]+=g*a[:n];s.v[i:i+n]+=g*vang*a[:n]
    def tre(s,b,fb=.45):  # tiếng dội theo nhịp
        k=int(b*SR);y=s.v.copy();y[:k]=0;y[k:]=s.v[:-k]*fb
        for i in range(k,len(y),k):y[i:i+k]+=fb*y[i-k:i][:len(y[i:i+k])]
        s.x+=loc(y,250,4500)


IM=.1  # đoạn im đầu tệp, để app dò tiếng đầu tiên
THEM=1.  # nền chép dư 1 giây sau vòng, để chỗ nối nằm giữa tệp
def ghi(ten,x):
    w='/tmp/'+ten+'.wav'
    with wave.open(w,'wb') as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(SR);f.writeframes((np.clip(x,-1,1)*32767).astype('<i2').tobytes())
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',w,'-map_metadata','-1','-ac','1','-b:a','80k',os.path.join(OUT,ten+'.mp3')],check=True)
def don(*lop,tre=None,fb=.45,d=3.):  # một tiếng chạm: các lớp (lúc, tiếng, to, vang)
    s=Ban(d)
    for l in lop:s.dat(*l)
    if tre:s.tre(tre,fb)
    n=int(d*SR);return duoi(s.x[:n],d*.35)
def vong(s,L):  # quấn đuôi về đầu để nền lặp không hở
    n=int(round(L*SR));x=s.x[:n].copy();r=s.x[n:]
    for i in range(0,len(r),n):x[:len(r[i:i+n])]+=r[i:i+n]
    return x
def bo(ten,tieng,nen=None,to=.8):
    """to: đỉnh của tiếng chạm to nhất. Nền giữ đúng tỉ lệ với tiếng chạm, đỉnh nền tối đa 0,75."""
    k=to/max(np.max(np.abs(t)) for t in tieng)
    if nen is not None:k=min(k,.75/np.max(np.abs(nen)))
    x=[np.zeros(int(IM*SR))];vt=[];p=0.
    for t in tieng:
        vt.append([round(p,3),round(len(t)/SR,3)]);x+= [t*k,np.zeros(int(.12*SR))];p+=len(t)/SR+int(.12*SR)/SR
    ghi(ten,np.concatenate(x));ra={'cat':vt}
    if nen is not None:
        n=len(nen);ghi(ten+'-nen',np.concatenate([np.zeros(int(IM*SR)),nen*k,nen[:int(THEM*SR)]*k]));ra['nenDai']=round(n/SR,6);ra['dinhNen']=round(float(np.max(np.abs(nen*k))),2)
    print(ten,json.dumps(ra))

def techno():
    cao=[1,1,1.335,1,.75]
    t=[don((0,kick(),.6),(0,mo(c),1.,.45),tre=.35,d=1.3) for c in cao[:3]+cao[4:]]
    t+=[don((0,stab(r),.6,.6),tre=.35,d=2.4) for r in(57,53)]+[don((0,hat(.035),.2),d=.25)]
    bo('techno',t)
def nhip():
    b=60/126;L=16*b;s=Ban(L);bs=[45,45,57,45,48,45,43,57]
    for k in range(16):
        s.dat(k*b,kick(),.55);s.dat((k+.5)*b,hat(.045),.2)
        if k%2:s.dat(k*b,clap(),.28)
        mo_loc=700+1500*(.5-.5*np.cos(2*np.pi*k/16))
        for q in(1,2,3):s.dat((k+q/4)*b,acid(bs[(k*3+q)%8],b/4*.95,mo_loc),.3)
    t=[don((0,mo(c),1.,.45),tre=b*.75,d=1.8) for c in(1,1.189,1.335,.891)]+[don((0,chuong(hz(69)/888.9*2,2.5),.25,.3),tre=b*.75,d=3)]
    bo('nhip',t,vong(s,L))
def lofi():
    b=60/76;L=16*b;s=Ban(L);hop=[(53,57,60,64),(52,55,59,62),(50,53,57,60),(48,52,55,59)]
    for bar in range(4):
        s.dat(bar*4*b,rhodes(hop[bar],4*b),.42,.1)
        for q,g in((0,.7),(2.5,.45)):s.dat((bar*4+q)*b,loc(kick(),0,1800),g)
        for q in(1,3):s.dat((bar*4+q)*b,loc(clap(),0,3000),.2)
        for q in range(8):s.dat((bar*4+q/2+(.07 if q%2 else 0))*b,hat(.02),.05)
    x=vong(s,L);r=(R.random(len(x))>.9998)*R.normal(size=len(x));x+=loc(r,800,5000)*.12
    t=[don((0,mo(c),.5,.4),tre=b*.75,fb=.3,d=2.) for c in(.9,1.008,1.2,.8)]+[don((0,chuong(hz(69)/888.9,5),.13),d=4.5)]
    bo('lofi',t,x,.62)
def handpan():
    t=[don((0,pan(m),.55,.35),(0,mo(),.12),tre=.42,fb=.4,d=2.8) for m in(62,69,65,72,57,67,74,64)]
    t+=[don((0,pan(50),.5,.3),(0,chuong(hz(81)/888.9),.1),tre=.42,fb=.4,d=4.)]
    bo('handpan',t,to=.7)
def satie():
    """Gymnopédie số 1 của Erik Satie, bản Kevin MacLeod. Cắt một vòng chỗ hai đầu giống nhau nhất, mõ gỗ khẽ đặt lên trên."""
    tep='/tmp/satie-50943.mp3'
    if not os.path.exists(tep):urllib.request.urlretrieve('https://huggingface.co/datasets/Lucasgitguy-co/FMA-CC-BY-Text-to-Music/resolve/main/audio/50943.mp3',tep)
    with open(tep,'rb') as f:assert hashlib.sha256(f.read()).hexdigest()=='205774774f70c12f431059408a63e0590d05a49aa39fd91661041f75b3b2555d','tệp nhạc đã đổi, kiểm lại giấy phép'
    x=np.frombuffer(subprocess.run(['ffmpeg','-loglevel','error','-i',tep,'-ac','1','-ar',str(SR),'-f','f32le','-'],check=True,stdout=subprocess.PIPE).stdout,'<f4').astype(float)
    a,L=1591296,2782315;k=int(.35*SR);w=np.linspace(0,np.pi/2,k)
    y=x[a:a+L].copy();y[:k]=y[:k]*np.sin(w)+x[a+L:a+L+k]*np.cos(w)
    y=y*.085/np.sqrt(np.mean(y**2));y=.9*np.tanh(y/.9)
    bo('satie',[mo()*.3,duoi(chuong(),2.)*.06],y,.4)
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    for f in(techno,nhip,lofi,handpan,satie):f()
