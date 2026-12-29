"""Cửa nhân sự: chạy sản phẩm với dữ liệu giả, không mở mạng."""
import ast
import copy
import importlib
import json
import types
from contextlib import contextmanager, ExitStack
from pathlib import Path
from unittest.mock import patch
import frappe
from vagabond.khung.kiem_thu.nen import ca
from vagabond.khung.kiem_thu.thu_quyen_b2b1 import _world as _world_b2b1, CU_12
from vagabond.khung.kiem_thu.thu_quyen_chi_mua import Dong, bi_chan, khop


@contextmanager
def _world(allow=(), scope=None, roles=()):
    with _world_b2b1(allow, scope=scope, roles=roles):
        if scope == []:
            with patch('vagabond.quyen_vao.doc_chinh_sach_hieu_luc', return_value=None):
                yield
        else:
            yield


def nen_cu(mod):
    data=json.loads(Path(__file__).with_name('mau_b2b4.json').read_text())
    old=types.ModuleType('nen_b2b4');old.__dict__.update(mod.__dict__)
    exec('\n\n'.join(data[mod.__name__.split('.')[-1]].values()),old.__dict__)
    return old


@contextmanager
def data_ns(rows):
    calls=[]
    def read(dt,filters=None,fields=None,pluck=None,**kw):
        calls.append(('all',dt,copy.deepcopy((filters,fields,pluck,kw))))
        loc_or=kw.get('or_filters') or {}
        def match_or(r):
            if not loc_or:return True
            if isinstance(loc_or,dict):return any(khop(r,{k:v}) for k,v in loc_or.items())
            return any(bool(r.get(k)) if op=='is' else r.get(k)==v for k,op,v in loc_or)
        out=[copy.deepcopy(r) for r in rows.get(dt,[]) if khop(r,filters or {}) and match_or(r)]
        return [r.get(pluck) for r in out] if pluck else out
    def value(dt,key,fields=None,**kw):
        calls.append(('value',dt,key,fields,kw))
        rs=[r for r in rows.get(dt,[]) if khop(r,key if isinstance(key,dict) else {'name':key})]
        if not rs:return None
        return copy.deepcopy(rs[0]) if isinstance(fields,list) else rs[0].get(fields)
    with ExitStack() as st:
        st.enter_context(patch.object(frappe,'get_meta',return_value=types.SimpleNamespace(has_field=lambda f: True),create=True))
        st.enter_context(patch.object(frappe,'get_all',side_effect=read))
        st.enter_context(patch.object(frappe.db,'get_value',side_effect=value))
        st.enter_context(patch.object(frappe.db,'exists',side_effect=lambda dt,key:bool(value(dt,key,'name'))))
        st.enter_context(patch.object(frappe.db,'commit',side_effect=AssertionError('Không ghi khi đọc')))
        st.enter_context(patch('vagabond.ncc._cong_ty_doc',return_value='CT-A'))
        yield calls


def rieng_tu(d):
    text=json.dumps(d,ensure_ascii=False,default=str)
    for v in ('RIENG-TU', '987654321', 'kin@example.invalid', '/private/files/cv.pdf'):
        assert v not in text,(v,d)


@ca('B2b4 TD: thu mọi cửa, thêm chỉ đọc hồ sơ đúng công ty, giữ bộ chọn nhận việc')
def td():
    from vagabond import tuyen_dung as m
    for f,a in [('tong_quan',()),('xem_cv',('UV-A',)),('anh_ung_vien',('UV-A',)),('ho_so_ai',('UV-A',))]:
        with _world(scope=['TD']),patch.object(frappe,'get_all',side_effect=AssertionError('Đọc trước cửa')),patch.object(frappe.db,'get_value',side_effect=AssertionError('Đọc trước cửa')):
            assert bi_chan(getattr(m,f),*a)[1]=='Bạn chưa được vào mục này.'
    rows={'Department':[Dong(name='BP-A',company='CT-A'),Dong(name='BP-B',company='CT-B')],
          m.VT:[Dong(name='VT-'+x,bo_phan='BP-'+x,tieu_de='Bếp thử',dang_tuyen=1) for x in 'AB'],
          m.UV:[Dong(name='UV-'+x,vi_tri='VT-'+x,ho_ten='Ứng viên thử',trang_thai='Mới',creation='2026-12-01',da_an_danh=0,tien_cong_thu=0,da_tra_cong=0,sdt='987654321',email='kin@example.invalid',tep_cv='/private/files/cv.pdf',ai_ket_qua='RIENG-TU') for x in 'AB']}
    with _world(['TD'],scope=['TD']),data_ns(rows):
        d=m.tong_quan();assert d['chi_doc']==1 and [x['name'] for x in d['rows']]==['UV-A'];rieng_tu(d)
        for f in ('xem_cv','anh_ung_vien','ho_so_ai','cham_lai'):
            bi_chan(getattr(m,f),'UV-A')
    with _world(scope=['TD'],roles=[m.VAI_TUYEN_DUNG]),patch.object(m,'_doc_tong_quan',side_effect=AssertionError('Không đọc ứng viên')),patch.object(m,'_bo_phan_tuyen_dung',return_value=[{'k':'BP-A','ten':'Bếp thử'}]):
        assert m.bo_phan_onboard()==[{'k':'BP-A','ten':'Bếp thử'}]


@ca('B2b4 TD: chưa bật và ảnh cũ giữ lỗi, dữ liệu, truy vấn tuyển dụng')
def td_nen():
    from vagabond import tuyen_dung as m, onboard
    for scope in ([],CU_12):
        old=nen_cu(m)
        with _world(scope=scope):assert bi_chan(old.tong_quan)==bi_chan(m.tong_quan)
        out=[]
        for obj in (old,m):
            uv=Dong(name='UV-A',vi_tri='VT-A',ho_ten='Ứng viên thử',sdt='987654321',creation='2026-12-01',da_an_danh=0,tien_cong_thu=0,da_tra_cong=0)
            with _world(scope=scope,roles=m.QUYEN_TUYEN_DUNG),data_ns({m.UV:[uv]}) as calls, ExitStack() as st:
                for key,val in {'_ds_vi_tri':[], 'qua_han_goi':False,'buoc_cua':1,'tom_tat':{'so':1},'_noi_lam_mau':[], '_link_ung_tuyen':'', 'mau_tin_app':{}}.items():
                    st.enter_context(patch.dict(obj.__dict__,{key:lambda *a,v=val,**k:v}))
                st.enter_context(patch.object(onboard,'nhan_theo_ung_vien',return_value={}))
                got=obj.tong_quan();assert got['rows'];out.append((got,calls))
        assert out[0]==out[1]


@ca('B2b4 KPI: hai cửa cấu hình độc lập, dữ liệu đúng công ty và không tiền, không mở ghi')
def kpi():
    from vagabond import kpi as m
    entries=[('KPI','danh_sach',()),('KPI','cai_dat_kpi',()),('KPICD','cai_dat',())]
    for cell,f,a in entries:
        with _world(scope=[cell,"KPI","NSCD"]),patch.object(frappe,'get_doc',side_effect=AssertionError('Đọc trước cửa')),patch.object(frappe,'get_all',side_effect=AssertionError('Đọc trước cửa')):
            assert bi_chan(getattr(m,f),*a)[1]=='Bạn chưa được vào mục này.'
    rows={'Employee':[Dong(name='NV-'+x,user_id='u'+x,employee_name='Nhân viên thử',department='BP-'+x,company='CT-'+x) for x in 'AB'],
          m.DT:[Dong(name='K-'+x,nguoi='u'+x,ky='2026-12',trang_thai=m.TT_QUAN_LY,hoa_hong='987654321',nhan_xet='RIENG-TU') for x in 'AB']}
    with _world(['KPI'],scope=['KPI','KPICD']),data_ns(rows):
        d=m.danh_sach('2026-12');assert [x['name'] for x in d['ds']]==['K-A'];rieng_tu(d)
        bi_chan(m.chi_tiet,'K-A');bi_chan(m.chi_tiet,'K-B')
        for f,a in [('nguoi_dung',()),('cai_dat_kpi',()),('dung_phieu',()),('luu_cai_dat',())]:bi_chan(getattr(m,f),*a)
    with _world(['KPICD'],scope=['KPI','KPICD']),patch.object(m,'cau_hinh',return_value={'bo':{'sales':{'ten':'RIENG-TU'}},'bac':[{'tien':987654321}]}):
        d=m.cai_dat();assert d=={'chi_doc':1,'so_bo':1,'so_bac':1,'sua_duoc':0};rieng_tu(d)
    # Mọi người vẫn đọc phiếu chính mình qua KPITOI dù mất ô duyệt.
    with _world(['KPITOI'],scope=['KPI','KPITOI']),patch.object(frappe.db,'get_value',return_value='K-A'),patch.object(m,'_doc_chi_tiet',return_value={'name':'K-A','hoa_hong':123}):
        assert m.cua_toi('2026-12')['hoa_hong']==123


@ca('B2b4 KPI: nền có phiếu, cấu hình và lỗi giữ nguyên khi chưa áp dụng')
def kpi_nen():
    from vagabond import kpi as m, gioi_thieu
    for scope in ([],CU_12):
        old=nen_cu(m)
        with _world(scope=scope):assert bi_chan(old.danh_sach)==bi_chan(m.danh_sach)
        for fn in ('danh_sach','cai_dat'):
            out=[]
            for obj in (old,m):
                r=Dong(name='K-A',nguoi='uA',ky='2026-12',hoa_hong=123)
                with _world(scope=scope,roles=m.VAI_XEM),data_ns({m.DT:[r]}) as calls,patch.object(m,'cau_hinh',return_value=m.gop_cau_hinh({})),patch.object(gioi_thieu,'hh_theo_phieu',return_value={}),patch.dict(obj.__dict__,{'cau_hinh':m.cau_hinh,'so_lieu_tu_dong':lambda *a:{}}):
                    got=getattr(obj,fn)(*(['2026-12'] if fn=='danh_sach' else []));out.append((got,calls))
            assert out[0]==out[1]


def ho_so_data():
    from vagabond import ho_so_nhan_su as hs
    return {'Department':[Dong(name='BP-'+x,company='CT-'+x) for x in 'AB'],
            'Employee':[Dong(name='NV-'+x,employee_name='Nhân viên thử',department='BP-'+x,designation='Bếp thử',company='CT-'+x,status='Active',date_of_joining='2026-12-01') for x in 'AB'],
            hs.DT:[Dong(name='HS-'+x,ho_ten='Nhân viên thử',bo_phan='BP-'+x,ten_bo_phan='Bếp thử',nhan_vien='NV-'+x,trang_thai='Chờ điền',nguon='Mời nhân viên',ngay_bat_dau='2026-12-01',creation='2026-12-01',email='kin@example.invalid',sdt='987654321',ghi_chu='RIENG-TU') for x in 'AB']}


@ca('B2b4 NSNV, NSMOI: cùng công ty, DTO không liên hệ, thêm ô không mời hoặc xuất')
def nhan_vien():
    from vagabond import thu_viec as tv, moi_nhan_vien as mn, bao_cao_ns as bc, cham_cong as cc
    for o,f in [('NSNV',tv.nhan_vien),('NSMOI',mn.danh_sach)]:
        with _world(scope=[o,'NSCD']):assert bi_chan(f)[1]=='Bạn chưa được vào mục này.'
    with _world(['NSNV','NSMOI'],scope=['NSNV','NSMOI']),data_ns(ho_so_data()),patch.object(cc,'la_quan_ly_nv',return_value=False):
        from vagabond.ho_so_nhan_su import _tom_tat_cong_ty
        rieng_tu(_tom_tat_cong_ty('CT-A'))
        d=tv.nhan_vien();assert [r['k'] for r in d['dong']]==['HS-A'];rieng_tu(d)
        d=mn.danh_sach();assert [r['k'] for r in d['dong']]==['HS-A'];rieng_tu(d)
        for f,a in [(bc.xuat_excel,('nhan_vien',)),(mn.moi,()),(mn.gui_lai,('HS-A',)),(tv.ghi_nhan_tv,())]:bi_chan(f,*a)
    for scope in ([],CU_12):
        with _world(scope=scope),patch.object(cc,'la_quan_ly_nv',return_value=False):
            assert bi_chan(nen_cu(tv).nhan_vien)==bi_chan(tv.nhan_vien)
            assert bi_chan(nen_cu(mn).danh_sach)==bi_chan(mn.danh_sach)
    # Lõi nhân viên còn phục vụ báo cáo, không phụ thuộc NSNV.
    with _world(scope=['NSNV']),patch.object(tv,'danh_sach_nv',return_value={'dong':[{'k':'HS-A'}]}),patch.object(tv,'la_nguoi_duyet',return_value=True):
        assert tv._doc_nhan_vien(set())['dong']


@ca('B2b4 NSCD, NSQ, NSCDC: cấu hình che, cửa cố định độc lập, không xem trước hoặc cấp quyền')
def cai_dat():
    from vagabond import cham_cong as cc, bao_cao_ns as bc, quyen_bo_phan as qb, quyen_hieu_luc as qh
    entries=[('NSCD',bc.cai_dat_tong_quan),('NSCD',qb.xem),('NSCD',qb.xem_nguoi),('NSCD',qb.xem_truoc),('NSCD',qh.trang_thai),('NSCD',qh.lich_su),('NSCD',qh.xem_truoc),('NSQ',cc.cai_dat_xem_nsq),('NSQ',cc.ds_nguoi_nsq),('NSCDC',cc.cai_dat_xem),('NSCDC',cc.ds_nguoi_nscdc)]
    for o,f in entries:
        with _world(scope=[o,'NSCD']):assert bi_chan(f)[1]=='Bạn chưa được vào mục này.'
    rows={'Department':[Dong(name='Bếp thử A',company='CT-A',disabled=0,is_group=0),Dong(name='Bếp thử B',company='CT-B',disabled=0,is_group=0)]}
    for o,f in [('NSCD',bc.cai_dat_tong_quan),('NSCD',qb.xem),('NSQ',cc.cai_dat_xem_nsq),('NSCDC',cc.cai_dat_xem)]:
        with _world([o],scope=['NSCD','NSQ','NSCDC']),data_ns(rows),patch.object(cc,'la_cai_dat_ns',return_value=False):
            assert f()=={'chi_doc':1,'bo_phan':[{'ten':'Bếp thử A'}]}
    with _world(['NSCD','NSQ','NSCDC'],scope=['NSCD','NSQ','NSCDC']),patch.object(cc,'la_cai_dat_ns',return_value=False):
        for f in (qb.xem_truoc,qb.xem_nguoi,qb.soan_de_xuat,cc.ds_nguoi_nsq,cc.ds_nguoi_nscdc):bi_chan(f)
    for mod,fn in [(bc,'cai_dat_tong_quan'),(qb,'xem'),(cc,'cai_dat_xem')]:
        for scope in ([],CU_12):
            with _world(scope=scope),patch.object(cc,'la_cai_dat_ns',return_value=False):
                assert bi_chan(getattr(nen_cu(mod),fn))==bi_chan(getattr(mod,fn))
    # NSNV cùng dùng bảng quyền: vẫn dùng lõi vai cũ dù thu NSCD.
    with _world(['NSNV'],scope=['NSNV','NSCD']),patch.object(qb,'_doc_xem',return_value={'dong':[{'bo_phan':'BP-A'}]}):
        assert qb.xem_nsnv()['dong']


@ca('B2b4 NSDY, NSXL, NSBC, NSCV: thu màn không đổi phạm vi quản lý, giữ đường bắt buộc')
def pham_vi_cu():
    from vagabond import ho_so_nhan_su as hs, yeu_cau_ns as yc, cham_cong as cc, cong_viec as cv, luong_ky as lk
    cases=[('NSDY',yc,'ds_duyet',()),('NSXL',cc,'xep_lich_xem',()),('NSBC',cc,'bang_cong',()),('NSBC',cc,'chi_tiet_ca',('CA-A',)),('NSBC',cc,'xuat',()),('NSBC',lk,'tai_tep',()),('NSCV',cv,'diem_hoan_thanh',()),('NSCV',cv,'xuat_diem',())]
    for cell,m,f,a in cases:
        with _world(scope=[cell]),patch.object(frappe.db,'get_value',side_effect=AssertionError('Đọc trước cửa')),patch.object(frappe,'get_all',side_effect=AssertionError('Đọc trước cửa')):
            assert bi_chan(getattr(m,f),*a)[1]=='Bạn chưa được vào mục này.'
    # Tăng ô không cấp phạm vi quản lý; giữ nguyên câu lỗi của vai cũ.
    def deny(*a,**kw):frappe.throw('Ngoài phạm vi thử',frappe.PermissionError)
    for cell,m,f,a in cases:
        if cell=='HSNS' or f in ('xem_tep','tai_tep'):continue
        with _world([cell],scope=[cell]),patch.object(cc,'_kiem_quan_ly',side_effect=deny),patch.object(cv,'_pham_vi_xem',side_effect=deny),patch.object(cv,'_pham_vi',side_effect=deny):
            assert bi_chan(getattr(m,f),*a)[1]=='Ngoài phạm vi thử'
    # Dữ liệu của mình không bị mất khi thu màn hồ sơ.
    with _world(scope=['HSNS']),patch.object(frappe.db,'get_value',return_value='HS-A'),patch.object(frappe,'get_doc',return_value=Dong(name='HS-A')),patch.object(hs,'_cho_man',side_effect=lambda d:{'ma':d.name}):
        assert hs.cua_toi()=={'ma':'HS-A'}
    # Hàm ghi chấm điểm vẫn dùng lõi chi tiết, không gọi lại cửa bị thu.
    src=Path(cv.__file__).read_text();node=next(n for n in ast.parse(src).body if isinstance(n,ast.FunctionDef) and n.name=='cham_diem')
    assert any(isinstance(n,ast.Call) and getattr(n.func,'id','')=='_doc_chi_tiet' for n in ast.walk(node))


@ca('B2b4 NSBAO, NSBD: lọc trước tổng, che nhận xét và lý do, không mở xuất hay đề xuất')
def bao_cao_bien_dong():
    from vagabond import bao_cao_ns as bc, bien_dong_ns as bd, cham_cong as cc, yeu_cau_ns as yc
    rows=ho_so_data();rows[bd.DT]=[Dong(name='BD-'+x,ho_so='HS-'+x,nhan_vien='NV-'+x,loai='Nghỉ việc',trang_thai='Chờ duyệt',ngay_hieu_luc='2026-12-15',ly_do='RIENG-TU',luong=987654321) for x in 'AB']
    rows[cc.DT_LICH]=[Dong(name='CA-'+x,nhan_vien='NV-'+x,bo_phan='BP-'+x) for x in 'AB']
    rows[yc.DT]=[Dong(name='YC-'+x,nhan_vien='NV-'+x,bo_phan='BP-'+x) for x in 'AB']
    def report(thang,diem,**kw):
        assert kw=={'chi_hs':['HS-A'],'chi_nv':['NV-A'],'chi_lich':['CA-A'],'chi_yc':['YC-A']}
        return {'thang':'2026-12','bo_phan':[{'ma':'BP-A','ten':'Bếp thử','quan_so':1,'ly_do':'RIENG-TU'}],'thu_viec':[{'ho_ten':'Nhân viên thử','ten_bo_phan':'Bếp thử','het':'2026-12-31','email':'kin@example.invalid'}]}
    for cell,f in [('NSBAO',bc.bao_cao_tong_quan),('NSBD',bd.ds),('NSBD',bd.nguoi_chon_nsbd),('NSBD',bd.cu_cua_nsbd)]:
        with _world(scope=[cell]):assert bi_chan(f)[1]=='Bạn chưa được vào mục này.'
    with _world(['NSBAO','NSBD'],scope=['NSBAO','NSBD']),data_ns(rows),patch.object(bd,'_pham_vi',return_value=None),patch.object(bc,'lam_bao_cao',side_effect=report):
        d=bc.bao_cao_tong_quan();assert d['bo_phan'][0]['quan_so']==1;rieng_tu(d)
        d=bd.ds();assert [r['ma'] for r in d['dong']]==['BD-A'];rieng_tu(d)
        for f in (bd.nguoi_chon_nsbd,bd.cu_cua_nsbd,bd.tao):bi_chan(f)
    for mod,fn in [(bc,'bao_cao_tong_quan'),(bd,'ds')]:
        for scope in ([],CU_12):
            with _world(scope=scope),patch.object(bd,'_pham_vi',return_value=None):
                assert bi_chan(getattr(nen_cu(mod),fn))==bi_chan(getattr(mod,fn))


def cua_doc():
    return json.loads(Path(__file__).with_name('cua_doc_b2b4.json').read_text())['cua']


@ca('B2b4: gọi thẳng mọi cửa trong kiểm kê, thu trước truy vấn nghiệp vụ')
def cac_cua():
    from vagabond import cong_viec as cv, kpi
    def identity(dt, *a, **kw):
        if dt == cv.DT: return Dong(name='CV-A',tep='/private/files/thu.jpg')
        if dt == kpi.DT: return 'khac@example.invalid'
        raise AssertionError('Đọc trước cửa: '+dt)
    for cell,entries in cua_doc().items():
        for mod,fn,args in entries:
            with _world(scope=list(cua_doc())),patch.object(cv,'_loc_pham_vi',side_effect=AssertionError('Đọc phạm vi việc trước cửa')),patch.object(cv,'_pham_vi_xem',return_value=((True,set(),set()),None)),patch.object(cv,'_hs',return_value=None),patch('vagabond.ncc._cong_ty_doc',side_effect=AssertionError('Đọc công ty trước cửa')),patch('vagabond.quyen_bo_phan._gd',return_value=False),patch.object(frappe,'get_all',side_effect=AssertionError('Đọc trước cửa')),patch.object(frappe,'get_doc',side_effect=AssertionError('Đọc trước cửa')),patch.object(frappe.db,'get_value',side_effect=identity):
                call_args=dict(args)
                if mod=='cong_viec' and fn in ('chi_tiet','xem_tep'):call_args={'ma':'CV-A'}
                assert bi_chan(getattr(importlib.import_module('vagabond.'+mod),fn),**call_args)[1]=='Bạn chưa được vào mục này.',(cell,mod,fn)


@ca('B2b4: kiểm kê màn thật, có cửa cố định và ca cho đủ 14 ô')
def kiem_ke():
    import os,subprocess
    d=json.loads(Path(__file__).with_name('cua_doc_b2b4.json').read_text())
    from vagabond.quyen_vao_thuan import O_THU_DUOC
    assert set(d['o_cong_bo'])==set('TD KPI KPICD NSNV NSMOI NSCD NSDY NSXL NSCV NSBC NSCDC NSQ NSBAO NSBD'.split())
    assert set(d['o_cong_bo'])<=O_THU_DUOC and set(d['cua'])==set(d['o_cong_bo'])
    en=dict(os.environ,VGB_QUET_ROOTS=json.dumps(list(d['man'])),VGB_QUET_STOP=json.dumps(d['ranh_man']))
    actual=json.loads(subprocess.check_output(['node',str(Path(__file__).with_name('quet_cua_b2a.cjs'))],env=en,text=True))
    for name,r in d['man'].items():
        assert r['da_ra'] and set(r['api'])==set(actual[name]['apis']),name
        assert r['chua_ro']==actual[name]['unknown'],name


@ca('B2b4: màn sản phẩm chỉ đọc không có nút thao tác, không lộ dữ liệu riêng')
def man():
    import subprocess
    subprocess.run(['node','vagabond/khung/kiem_thu/hanh_vi/quyen_b2b4.cjs'],check=True)


@ca('B2b4: cửa thật chỉ thêm một SQL dấu mỗi yêu cầu, không tải ảnh chụp ngoài đợt')
def dau_mot_lan():
    from vagabond import quyen_hieu_luc as h, cham_cong as cc
    from vagabond.khung.kiem_thu.thu_quyen_ncc_no import cua_ban_that
    with cua_ban_that():
        for entries in cua_doc().values():
            for mod,name,args in entries:
                fn=getattr(importlib.import_module('vagabond.'+mod),name)
                for state in ({'da_tung_bat':False,'the_he':0,'ban':'','pham_vi':[]},{'da_tung_bat':True,'the_he':1,'ban':'BAN-THU','pham_vi':sorted(CU_12)}):
                    calls=[]
                    def sql(query,*a,**kw):
                        if 'tabSingles' in query and 'trang_thai_json' in str(a):
                            calls.append(query);return [(json.dumps(state),)]
                        return []
                    with patch.object(frappe,'PermissionError',PermissionError,create=True),patch.object(frappe.local,'_vgb_b3a_dau',None,create=True),patch.object(frappe.db,'sql',side_effect=sql),patch.object(frappe,'get_roles',return_value=[]),patch('vagabond.quyen_bo_phan._gd',return_value=False),patch.object(h,'doc_ban',side_effect=AssertionError('Tải ảnh ngoài đợt')),patch.object(frappe,'get_all',return_value=[]),patch.object(frappe.db,'get_value',return_value=None),patch.object(frappe.db,'exists',return_value=False),patch.object(cc,'toi',return_value=None),patch.object(frappe,'get_doc',side_effect=frappe.ValidationError('Không có phiếu thử')):
                        for _ in range(2):
                            try:fn(**args)
                            except (frappe.ValidationError,PermissionError):pass
                        assert len(calls)==(0 if mod=='cong_viec' and name in ('danh_sach','chi_tiet','xem_tep') else 1),(mod,name,calls)


@ca('B2b4: nền nhân viên và lời mời có dữ liệu, giữ nguyên kết quả và truy vấn')
def nhan_vien_nen():
    from vagabond import thu_viec as tv, moi_nhan_vien as mn, cham_cong as cc
    for m,fn in [(tv,'nhan_vien'),(mn,'danh_sach')]:
        old=nen_cu(m)
        for scope in ([],CU_12):
            out=[]
            for obj in (old,m):
                with _world(scope=scope,roles=['Accounts Manager']),data_ns(ho_so_data()) as calls,patch.object(cc,'la_quan_ly_nv',return_value=True):
                    d=getattr(obj,fn)();assert d['dong'];out.append((d,calls))
            assert out[0]==out[1],fn


@ca('B2b4: nền màn cá nhân, báo cáo và phạm vi cũ giữ dữ liệu từ lõi, không đọc thêm')
def loi_nen():
    from vagabond import kpi as kp, ho_so_nhan_su as hs, bao_cao_ns as bc, cham_cong as cc, yeu_cau_ns as yc
    # Lõi vẫn nhận đúng tham số và chỉ được gọi một lần; dữ liệu chứa tiền của mình được giữ nguyên.
    cases=[(kp,'cua_toi','cua_toi','_doc_chi_tiet',{'co':1,'name':'K-A','hoa_hong':123},('2026-12',)),
           (hs,'cua_toi','cua_toi','_cho_man',{'ma':'HS-A','ho_ten':'Người thử','email':'kin@example.invalid'},()),
           (bc,'bao_cao_tong_quan','bao_cao_tong_quan','lam_bao_cao',{'bo_phan':[{'ma':'BP-A','quan_so':2}]},('2026-12',)),
           (cc,'bang_cong','bang_cong','lam_bang_cong',{'dong':[{'ma':'CA-A','gio':8}]},()),
           (yc,'ds_duyet','ds_duyet','lam_ds_duyet',{'dong':[{'ma':'YC-A','tt':'Chờ duyệt'}]},())]
    for m,old_name,new_name,leaf,payload,args in cases:
        old=nen_cu(m)
        for scope in ([],CU_12):
            out=[]
            for obj,name in ((old,old_name),(m,new_name)):
                with _world(scope=scope,roles=['Accounts Manager']),data_ns({}) as calls,patch.object(cc,'_kiem_quan_ly'),patch.object(cc,'la_ke_toan_gd',return_value=True),patch.object(frappe.db,'get_value',return_value='PHIEU-A'),patch.object(frappe,'get_doc',return_value=Dong(name='HS-A')):
                    # Cua_toi cũ gọi chi_tiet; cửa màn mới dùng cùng lõi không gác KPI.
                    key='chi_tiet' if obj is old and m is kp else leaf
                    with patch.dict(obj.__dict__,{key:lambda *a,**kw:copy.deepcopy(payload)}):
                        if m is hs and obj is m:
                            with patch.object(hs,'_cho_man',return_value=payload):d=getattr(obj,name)(*args)
                        else:d=getattr(obj,name)(*args)
                        assert d;out.append((d,calls))
            assert out[0]==out[1],(m.__name__,new_name)


@ca('B2b4: nền cấu hình ba ô giữ dữ liệu, không thêm lượt đọc bộ phận')
def cau_hinh_nen():
    from vagabond import cham_cong as cc, bao_cao_ns as bc, onboard, kpi, cong_viec
    for m,truoc,sau in [(cc,'cai_dat_xem','cai_dat_xem'),(cc,'cai_dat_xem','cai_dat_xem_nsq'),(bc,'cai_dat_tong_quan','cai_dat_tong_quan')]:
        for scope in ([],CU_12):
            out=[]
            for cu in (True,False):
                with _world(scope=scope,roles=['Accounts Manager']),data_ns(ho_so_data()) as calls,patch.object(cc,'_cd',return_value=cc.lay_cai_dat({})),patch.object(cc,'_mau_tho',return_value=[]),patch.object(cc,'_soat_diem_gan_day',return_value=[]),patch.object(cc,'_ban_cd',return_value=7),patch.object(cc,'_ip',return_value=''),patch.object(onboard,'_ten_bp',side_effect=lambda x:x),patch.object(onboard,'_cai_dat_tho',return_value={}),patch.object(kpi,'cau_hinh',return_value={}),patch.object(cong_viec,'cai_dat',return_value={}):
                    obj=nen_cu(m) if cu else m
                    d=getattr(obj,truoc if cu else sau)();assert d;out.append((d,calls))
            assert out[0]==out[1],sau


@ca('B2b4: nền xếp lịch có ca, biến động có phiếu và công việc có việc, giữ truy vấn và phạm vi')
def pham_vi_nen():
    from vagabond import cham_cong as cc, bien_dong_ns as bd, cong_viec as cv, onboard, lich_tu_chay as lt
    rows=ho_so_data()
    rows[bd.DT]=[Dong(name='BD-A',loai='Thay đổi',trang_thai='Chờ duyệt',bo_phan='BP-A',ho_ten='Người thử',ngay_hieu_luc='2026-08-15')]
    rows[cv.DT]=[Dong(name='CV-A',diem='D-A',ngay='2026-08-15',han_den='2026-08-15 18:00',trang_thai='Chưa làm',ten_viec='Việc thử')]
    ca=Dong(name='CA-A',nhan_vien='NV-A',bo_phan='BP-A',diem='D-A',ngay='2026-08-15',gio_vao='06:00',gio_ra='14:00',ho_ten='Người thử')
    for m,fn,args in [(bd,'ds',()),(cc,'xep_lich_xem',('2026-08-15','D-A','BP-A')),(cv,'danh_sach',())]:
        for scope in ([],CU_12):
            out=[]
            for cu in (True,False):
                with _world(scope=scope,roles=['Accounts Manager']),data_ns(rows) as calls,patch.object(frappe.utils,'get_fullname',side_effect=lambda x:x or '',create=True),patch.object(cc,'_cd',return_value=cc.lay_cai_dat({})),patch.object(cc,'_mau_tho',return_value=[]),patch.object(cc,'_chip_bo_phan',return_value=['BP-A']),patch.object(cc,'dong_lich',return_value=[ca]),patch.object(cc,'quan_ly_cua',return_value=(True,set(),set())),patch.object(onboard,'_ten_bp',side_effect=lambda x:x),patch.object(lt,'cho_xep_lich',return_value={}),patch.object(cv,'_pham_vi_xem',return_value=(None,Dong(nhan_vien='NV-A'))),patch.object(cv,'_viec_cua_toi',return_value=rows[cv.DT]),patch.object(cv,'_thanh_vien',return_value=({},None)),patch.object(cv,'_cho_man_ql',side_effect=lambda v,*a:{'ma':v.name,'diem':v.diem,'ten':v.ten_viec,'k':'chua'}):
                    obj=nen_cu(m) if cu else m
                    d=getattr(obj,fn)(*args);assert d['dong'];out.append((d,calls))
            assert out[0]==out[1],fn


@ca('B2b4 rà 1: thu KPI vẫn chọn người bán bill, giữ vai và dữ liệu cũ')
def ra_1_nguoi_ban():
    from vagabond import kpi as m
    rows={'User':[Dong(name='ban@example.invalid',full_name='Người bán thử',enabled=1,user_type='System User')]}
    with _world(scope=['KPI'],roles=['Accounts Manager']),data_ns(rows):
        assert m.nguoi_dung()=={'ds':[{'ma':'ban@example.invalid','ten':'Người bán thử'}]}
    with _world(['KPI'],scope=['KPI']),data_ns(rows):
        assert bi_chan(m.nguoi_dung)==bi_chan(nen_cu(m).nguoi_dung)


@ca('B2b4 rà 2: nhân viên và quản lý mất NSCV vẫn mở việc của chính mình')
def ra_2_viec_toi():
    from vagabond import cong_viec as cv, cham_cong as cc
    hs=Dong(nhan_vien='NV-A')
    v=Dong(name='CV-A',nv_xong='NV-A',ngay='2026-08-15',diem='D-A',ten_viec='Việc thử',trang_thai=cv.XONG,tep='/private/files/thu.jpg')
    with _world(scope=['NSCV']),patch.object(cv,'_pham_vi_xem',return_value=(None,hs)),patch.object(cv,'_viec_cua_toi',return_value=[v]),patch.object(cv,'_thanh_vien',return_value=({},None)),patch.object(cv,'_cho_man_ql',return_value={'ma':'CV-A','diem':'D-A','k':'xong'}),patch.object(cc,'_cd',return_value=cc.lay_cai_dat({})),patch.object(cv,'tinh_viec',return_value={'k':'xong','vi_pham':0,'tien':0}),patch.object(frappe.db,'get_value',return_value=v),patch.object(cv,'_hs',return_value=hs),patch.object(frappe,'get_doc',return_value=types.SimpleNamespace(get_content=lambda:b'anh-thu')):
        assert cv.danh_sach()['dong'][0]['ma']=='CV-A'
        assert cv.chi_tiet('CV-A')['ma']=='CV-A'
        assert cv.xem_tep('CV-A')['tep'].startswith('data:image/jpeg;')
        with patch.object(cv,'_pham_vi_xem',return_value=((True,set(),set()),hs)),patch.object(cv,'_loc_pham_vi',return_value=[v]):
            assert cv.chi_tiet('CV-A')['ma']=='CV-A'
            # Codex PR 1241: danh sách cũng hạ về việc của mình, không đọc việc của người khác, không còn cờ quản lý.
            with patch.object(cv,'_dam_bao_khoang',side_effect=AssertionError('dựng việc trong phạm vi quản lý')),patch.object(cv,'_loc_pham_vi',side_effect=AssertionError('đọc phạm vi quản lý')):
                d=cv.danh_sach()
                assert [r['ma'] for r in d['dong']]==['CV-A'] and d['ql']==0 and d['sua_cau_hinh']==0
        # Việc khác bị chặn trước khi đọc thành viên hay tệp.
        with patch.object(cv,'_la_viec_cua_toi',return_value=False):
            assert bi_chan(cv.chi_tiet,'CV-A')[1]=='Bạn chưa được vào mục này.'
            assert bi_chan(cv.xem_tep,'CV-A')[1]=='Bạn chưa được vào mục này.'


@ca('B2b4 rà 3: cấu hình con đi qua cha hợp lệ hoặc ngoài đợt, tất cả mất mới chặn')
def ra_3_man_con():
    from vagabond import cham_cong as cc, kpi, bo_phan_ns as bp, quyen_bo_phan as qb
    entries=[('NSCDC',['NSCD'],cc,'cai_dat_xem','_doc_cai_dat_xem'),('NSCDC',['NSCD'],cc,'ds_nguoi_nscdc','ds_nguoi'),('NSCDC',['NSCD'],bp,'ds_nscdc','ds'),('NSCDC',['NSCD'],qb,'xem_nscdc','_doc_xem'),('NSQ',['NSCD'],cc,'cai_dat_xem_nsq','_doc_cai_dat_xem'),('NSQ',['NSCD'],cc,'ds_nguoi_nsq','ds_nguoi'),('KPICD',['KPI','NSCD'],kpi,'cai_dat','_doc_cai_dat')]
    for cell,parents,m,fn,leaf in entries:
        for allowed,scope in [([p],[cell]+parents) for p in parents]+[([],[cell]),([] ,CU_12)]:
            with _world(allowed,scope=scope,roles=['Accounts Manager']),patch.object(cc,'la_cai_dat_ns',return_value=True),patch.object(m,leaf,return_value={'dong':[{'ten':'Dữ liệu thử'}]}):
                assert getattr(m,fn)()=={'dong':[{'ten':'Dữ liệu thử'}]},(cell,fn,allowed)
        with _world(scope=[cell]+parents):
            assert bi_chan(getattr(m,fn))[1]=='Bạn chưa được vào mục này.'


@ca('B2b4 rà 4: HSNS không thu, hồ sơ bắt buộc của người chưa xếp bộ phận luôn còn')
def ra_4_ho_so():
    from vagabond import quyen_vao as q, ho_so_nhan_su as hs
    from vagabond.quyen_vao_thuan import O_THU_DUOC
    with _world(scope=O_THU_DUOC):
        boot={'o_trang_chu':{'ma':['HSNS']}}
        q.ghep_boot(boot)
        assert 'HSNS' in boot['o_trang_chu']['ma']
        with patch.object(frappe.db,'get_value',return_value='HS-A'),patch.object(frappe,'get_doc',return_value=Dong(name='HS-A')),patch.object(hs,'_cho_man',return_value={'ma':'HS-A'}):
            assert hs.cua_toi()=={'ma':'HS-A'}


@ca('B2b4 rà 5: KPI cá nhân luôn đọc được, thêm KPI không đọc phiếu người khác')
def ra_5_kpi_toi():
    from vagabond import kpi as m, quyen_vao as q
    from vagabond.quyen_vao_thuan import O_THU_DUOC
    with _world(scope=['KPI','KPITOI']),patch.object(frappe.db,'get_value',return_value='K-A'),patch.object(m,'_doc_chi_tiet',return_value={'name':'K-A'}):
        assert m.cua_toi('2026-12')['name']=='K-A'
    with _world(scope=O_THU_DUOC):
        boot={'o_trang_chu':{'ma':['KPITOI']}};q.ghep_boot(boot)
        assert 'KPITOI' in boot['o_trang_chu']['ma']
    doc=Dong(name='K-A',nguoi='thu@example.invalid',ky='2026-12',trang_thai=m.TT_DA_CHI)
    doc.as_dict=lambda:dict(name='K-A',nguoi=doc.nguoi,ky=doc.ky,trang_thai=doc.trang_thai)
    with _world(scope=['KPI']),patch.object(frappe,'get_doc',return_value=doc),patch.object(frappe.db,'get_value',side_effect=lambda dt,key,f,**kw:doc.nguoi if f=='nguoi' else None),patch.object(m,'duoc_bam',return_value=(False,'Chỉ xem')),patch.object(m.tep_dinh_kem,'hien',return_value=[]):
        assert m.chi_tiet('K-A')['la_cua_toi']==1
    doc.nguoi='khac@example.invalid'
    with _world(['KPI'],scope=['KPI']),patch.object(frappe.db,'get_value',return_value=doc.nguoi),patch.object(frappe,'get_doc',return_value=doc):
        assert bi_chan(m.chi_tiet,'K-A')==bi_chan(m._kiem_quyen)


@ca('B2b4 rà 7: dang_ap dùng cùng nguồn, o_vao giữ lối ngoài đợt và None')
def hieu_luc_chung():
    from vagabond import quyen_vao as q
    for policy,expected in [(None,False),({'luoc_do':1,'pham_vi':['NSCD']},False),({'luoc_do':1,'pham_vi':['NSNV']},True)]:
        with patch.object(q,'doc_chinh_sach_hieu_luc',return_value=policy) as doc:
            assert q.dang_ap('NSNV') is expected
            doc.assert_called_once_with('NSNV')
    for values,expected in [([False,None],'NSCD'),([False,False],'NSCDC'),([True],'NSCDC')]:
        with patch.object(q,'duoc_vao',side_effect=values):assert q.o_vao('NSCDC','NSCD')==expected


@ca('B2b4 rà 8: nhận việc chỉ đọc bộ phận, không đọc hồ sơ ứng viên')
def onboard_bo_phan():
    from vagabond import tuyen_dung as td
    rows={'Department':[Dong(name='BP-A',disabled=0,is_group=0)]}
    with _world(scope=['TD'],roles=['VGB - Tuyển dụng']),data_ns(rows) as calls,patch.object(td,'_ten_bo_phan',side_effect=lambda x:x),patch.object(td,'_doc_tong_quan',side_effect=AssertionError('Đọc hồ sơ ứng viên')):
        assert td.bo_phan_onboard()==[{'k':'BP-A','ten':'BP-A'}]
        assert [c[1] for c in calls]==['Department']


@ca('B2b4 NSCV: lỗi cũ và chi tiết có dữ liệu giữ nguyên ngoài đợt')
def viec_toi_nen():
    from vagabond import cong_viec as cv, cham_cong as cc
    v=Dong(name='CV-A',nv_xong='NV-A',ngay='2026-08-15',diem='D-A',ten_viec='Việc thử',trang_thai=cv.XONG,tep='/private/files/thu.jpg')
    for scope in ([],CU_12):
        for exists in (True,False):
            out=[]
            for old in (True,False):
                with _world(scope=scope),patch.object(cv,'_pham_vi_xem',return_value=(None,Dong(nhan_vien='NV-A'))),patch.object(cv,'_thanh_vien',return_value=({},None)),patch.object(cv,'_cho_man_ql',return_value={'ma':'CV-A','diem':'D-A','k':'xong'}),patch.object(cc,'_cd',return_value=cc.lay_cai_dat({})),patch.object(cv,'tinh_viec',return_value={'k':'xong','vi_pham':0,'tien':0}),patch.object(frappe.db,'get_value',return_value=v if exists else None) as read:
                    obj=nen_cu(cv) if old else cv
                    got=obj.chi_tiet('CV-A') if exists else bi_chan(obj.chi_tiet,'CV-A')
                    out.append((got,read.call_args_list))
            assert out[0]==out[1]
