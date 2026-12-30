"""Tạo tiếng gõ mõ cho màn Gõ mõ tịnh khẩu (anh Việt duyệt 30/12/2026).

    python3 docs/nhan-su/ban-dong-hanh/tao_tieng_mo.py vagabond/public/am_thanh/go_mo

Mọi tiếng tổng hợp bằng toán, không dùng bản thu hay nhạc có sẵn. Cần numpy và ffmpeg.
Mỗi bộ có <bộ>.mp3 (các tiếng chạm nối nhau) và có thể có <bộ>-nen.mp3 (nhạc nền lặp).
In ra vị trí từng tiếng để chép vào BO_TIENG trong tinh_tam_toan_man.js.
App tự dò chỗ bắt đầu có tiếng nên phần đệm của MP3 không làm trễ tiếng hay lệch nhịp.
"""
import json
import os
import subprocess
import sys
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
def tron(n,lo,hi,doc=0.):  # tiếng ồn khép vòng, nối đầu đuôi không hở; doc: độ dốc giảm theo tần số
    f=np.fft.rfftfreq(n,1/SR);g=1/(1+(f/hi)**4)*(1-1/(1+(f/lo)**4))/np.maximum(f,20)**doc
    return chuan(np.fft.irfft(np.fft.rfft(R.normal(size=n))*g,n))
def cham_nhe(cao,hi):  # mõ bọc vải: trầm, cụt, không ngân
    t=T(.5);f=640*cao
    x=np.sin(2*np.pi*f*t)*np.exp(-t/.02)+.35*np.sin(2*np.pi*f*.5*t)*np.exp(-t/.05)
    return chuan(duoi(loc(x*(1-np.exp(-t/.0012)),0,hi)))
def lach(d,lo,hi):  # một tiếng lách tách không cao độ
    t=T(max(.012,d*7));return chuan(duoi(loc(R.normal(size=len(t)),lo,hi)*np.exp(-t/d)))
def mua():
    """Mưa ngoài hiên: tiếng ồn tự nhiên và hạt mưa không cao độ. Chạm thứ 5 là một cơn mưa lướt qua, 20 chạm mới có một tiếng sấm xa. Không giọt "tõm", không vang, không chuông
    (bản đầu bị anh Việt chê giống phim Tây Du Ký, 30/12/2026)."""
    L=12.;n=int(L*SR);t=np.arange(n)/SR;s=Ban(L)
    for _ in range(1500):s.dat(R.random()*L,lach(R.uniform(.0012,.004),R.uniform(900,2500),R.uniform(4000,9000)),.02+.10*R.random()**4)
    for _ in range(90):s.dat(R.random()*L,lach(R.uniform(.006,.014),180,R.uniform(500,1100)),.05+.09*R.random()**2)  # mưa gõ mái hiên
    con=1+.16*np.sin(2*np.pi*t/L)+.09*np.sin(2*np.pi*3*t/L+1)
    x=vong(s,L)+(tron(n,250,7500,.45)*.34+tron(n,70,300)*.07)*con
    k=4.5;tt=T(k);sam=loc(R.normal(size=len(tt)),35,150)*(1-np.exp(-tt/.35))*np.exp(-tt/1.1)
    sam=chuan(sam*(1+.6*np.sin(2*np.pi*1.7*tt+.5)*np.exp(-tt/1.5)));sam=chuan(np.tanh(2.2*sam))  # sấm xa
    tieng=[don((0,cham_nhe(c,1800),.62),d=.5) for c in(.8,.72,.86,.76)]
    tg=T(1.6);con_mua=sum(don((float(R.uniform(.1,1.3)),lach(R.uniform(.0012,.004),R.uniform(900,2500),7000),.12),d=1.6) for _ in range(60))
    tieng+=[duoi(chuan(loc(R.normal(size=len(tg)),400,5000))*np.sin(np.pi*tg/1.6)**2*.3+con_mua,.1),duoi(.42*sam,1.2)]
    bo('mua',tieng,x,.6)
def lo_suoi():
    """Lò sưởi: hơi lửa trầm phập phồng, củi nổ tí tách từng chùm. Chạm thứ 5 thì củi sụp, tàn lửa bung."""
    L=14.;n=int(L*SR);s=Ban(L)
    def no(to):  # một tiếng nổ củi: nhát sắc rồi thân gỗ rất ngắn
        a=lach(R.uniform(.0008,.003),R.uniform(1200,2600),R.uniform(5000,11000));b=lach(R.uniform(.004,.009),300,R.uniform(900,1800))
        x=np.zeros(max(len(a),len(b)));x[:len(a)]+=a;x[:len(b)]+=.55*b*(to>.25);return to*x
    luc=0.
    while luc<L:
        for _ in range(int(R.integers(1,9))):s.dat((luc+R.exponential(.09))%L,no(.05+.5*R.random()**3.2),.8)
        luc+=R.exponential(.42)
    for _ in range(260):s.dat(R.random()*L,no(.02+.05*R.random()),1)
    pp=np.clip(1+.5*tron(n,.2,5),.4,1.7)
    x=vong(s,L)+tron(n,45,420,.5)*.26*pp+tron(n,500,3500,.5)*.035*pp
    def chum(so,rong,to):
        l=[(0,no(to),1)]+[(float(R.exponential(rong)),no(to*R.uniform(.2,.8)),1) for _ in range(so)];return l
    tieng=[don((0,cham_nhe(c,2200),.62),*chum(5,.05,.4),d=.7) for c in(.62,.7,.58,.66)]
    tt=T(1.8);phung=chuan(loc(R.normal(size=len(tt)),60,700)*(1-np.exp(-tt/.12))*np.exp(-tt/.4))
    tieng+=[don((0,phung,.45),(0,cham_nhe(.4,900),.5),*chum(34,.35,.6),d=2.6)]
    bo('lo_suoi',tieng,x,.8)
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    for f in(techno,nhip,lofi,handpan,mua,lo_suoi):f()
