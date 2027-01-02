"""B1: phép thuần, dịch vụ thật trên kho giả, hành vi nguyên app. Không mạng."""
import ast
from contextlib import contextmanager, ExitStack
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import types
from unittest.mock import patch

from vagabond import quyen_bo_phan_thuan as t
from vagabond.khung.kiem_thu.nen import ca

GOC = Path(__file__).resolve().parents[3]


def dong(bp='Bếp thử', cap='nhan_vien', ma='KIT'):
    return {'bo_phan': bp, 'cap': cap, 'ma_o': ma}


def nguoi(user='nv@example.invalid', bp='Bếp thử', **them):
    return dict({'user': user, 'ten': 'Nhân viên thử', 'bo_phan': bp, 'cap': 'nhan_vien',
                 'vai': [], 'goi': ['bep'], 'hien_nay': ['KIT', 'POS', 'ACC'], 'user_type': 'System User'}, **them)


for _ma in sorted(t.AI_CUNG_VAO):
    def dang_ky(ma):
        @ca('v1130 ai cũng vào: ' + t.O[ma]['ten'])
        def chung():
            assert ma in t.tinh_de_xuat(nguoi(bp=''), [], ngoai_le=[{'ma_o': ma, 'cach': 'Bớt'}])
    dang_ky(_ma)


@ca('v1130 tập ai cũng vào riêng, không có Xuất kho, Kiểm kê hoặc sản xuất')
def tap_chung():
    assert t.AI_CUNG_VAO == {'NSCC','NSLV','NSDK','Purchase','DNC','DXMON','TBI','BMH','ACC','CDTB','CDZR','HHGT'}
    assert not {'XKH','XKD','KK','STOCK','Manufacture'} & t.AI_CUNG_VAO


@ca('v1130 hai bộ phận cộng ô nhưng cấp quản lý không lan sang bộ phận kia')
def cap_rieng():
    n = nguoi(cap='ql_bo_phan')
    rows = [dong(cap='ql_bo_phan'), dong('Quầy thử', 'nhan_vien', 'POS'), dong('Quầy thử', 'ql_bo_phan', 'CRMCD')]
    ra = t.tinh_de_xuat(n, rows, [{'bo_phan': 'Quầy thử', 'cap': 'nhan_vien'}])
    assert {'KIT','POS'} <= set(ra) and 'CRMCD' not in ra


@ca('v1130 ngoại lệ bớt thắng cả bộ phận và ngoại lệ thêm')
def bot_thang():
    ra = t.tinh_de_xuat(nguoi(), [dong()], ngoai_le=[{'ma_o':'KIT','cach':'Thêm'}, {'ma_o':'KIT','cach':'Bớt'}, {'ma_o':'ACC','cach':'Bớt'}])
    assert 'KIT' not in ra and 'ACC' in ra


@ca('v1130 chưa xếp bộ phận chỉ có ô chung, không soạn ngoại lệ')
def chua_bp():
    n = nguoi(bp='', hien_nay=['BRIEF','KIT','TCTQ'])
    assert set(t.tinh_de_xuat(n, [dong()], ngoai_le=[{'ma_o':'KIT','cach':'Thêm'}])) == t.AI_CUNG_VAO
    assert t.giu_hien_nay(n, [dong()]) == []
    assert t.xem_truoc(n, [])['viec'] == 'Xếp bộ phận'


@ca('v1130 mẫu theo số đông, hoà bậc thấp; người giám đốc và quản trị không làm mẫu')
def mau_goi():
    goi = {'bep':{'bac':2}, 'sales':{'bac':3}}
    ds = [nguoi(), nguoi(goi=['sales'])] + [nguoi(goi=['sales'],vai=['System Manager'])]*10
    assert t.chon_goi(ds, goi, '') == 'bep'
    assert t.chon_goi(ds+[nguoi(goi=['sales'])],goi,'') == 'sales'
    assert t.chon_goi([],goi,'bep') == 'bep'


@ca('v1130 soạn lại giữ nhóm đã sửa kể cả nhóm bị bỏ hết')
def giu_sua():
    args = ([nguoi()], ['Bếp thử'], {'bep':{'bac':2}}, {'Bếp thử':'bep'}, {'bep':['KIT','ACC']})
    assert not [r for r in t.soan(*args, cu=[], nhom_da_sua=[['Bếp thử','nhan_vien']]) if r['cap']=='nhan_vien']
    assert [r for r in t.soan(*args) if r['cap']=='nhan_vien'] == [dong()]


@ca('v1130 phần hơn được máy soạn, Sales và Quầy không giữ Marketing, ô theo người không tick')
def ngoai_le():
    for goi in ('sales','quay'):
        n=nguoi(goi=[goi],hien_nay=['POS','CRMCD','BRIEF','TCTQ'])
        assert [r['ma_o'] for r in t.giu_hien_nay(n, [])] == ['POS']
    n=nguoi(hien_nay=['BRIEF','KHMKT','TCTQ','TIMSI'])
    assert set(n['hien_nay']) <= set(t.tinh_de_xuat(n, []))
    for ma in ('BRIEF','KHMKT','TCTQ','TIMSI'):
        try: t.kiem_o([ma])
        except ValueError: pass
        else: raise AssertionError(ma)


@ca('v1130 phiên bản cũ, rỗng, số lẻ đều không được ghi')
def phien_ban():
    t.kiem_ban('3',3)
    for x in (2,None,'',3.5,'03'):
        try: t.kiem_ban(x,3)
        except ValueError: pass
        else: raise AssertionError('bỏ lọt phiên bản '+str(x))


def quet_khong_ghi_vai(source):
    tree=ast.parse(source)
    for n in ast.walk(tree):
        if isinstance(n,ast.Call):
            f=n.func
            assert not (isinstance(f,ast.Attribute) and f.attr in ('add_roles','remove_roles')), 'ghi vai'
            if isinstance(f,ast.Attribute) and f.attr in ('get_doc','new_doc','set_value','delete','delete_doc') and n.args:
                a=n.args[0]
                assert not (isinstance(a,ast.Constant) and a.value in ('User','Has Role','Has Role Profile','Role Profile')), 'ghi tài liệu quyền'
        if isinstance(n,ast.Constant) and isinstance(n.value,str):
            assert not any(x in n.value.lower() for x in ('update `tabhas role`','delete from `tabhas role`','insert into `tabhas role`')), 'SQL ghi vai'


@ca('v1130 quét mọi mã B1: không ghi vai, User hoặc profile; không gieo trong migration')
def khong_ghi_vai():
    for name in ('quyen_bo_phan.py','quyen_bo_phan_doc.py','quyen_bo_phan_thuan.py'):
        quet_khong_ghi_vai((GOC/'vagabond'/name).read_text())
    patches=(GOC/'vagabond/patches/dong_bo_cau_truc.py').read_text()
    assert 'quyen_bo_phan' not in patches
    assert 'vai_cua_hang.dung' in (GOC/'vagabond/truong_tu_them.py').read_text()


class D(dict):
    def __getattr__(self,k): return self.get(k)
    def __setattr__(self,k,v): self[k]=v
    def as_dict(self): return dict(self)
    def set(self,k,v): self[k]=[D(x) for x in v] if isinstance(v,list) else v
    def is_new(self): return self.get('__islocal',False)
    def save(self, **kwargs):
        from vagabond import quyen_bo_phan as q
        q.TaiLieuDeXuat.validate(self)
        assert self.doctype in (q.DT,q.PC),'B1 ghi nhầm tài liệu'
        self.name=self.name or self.nguoi_dung
        self.__islocal=False
        self._kho[(self.doctype,self.name)]=self
        return self


def nap_dich_vu():
    import frappe
    for name in ('frappe.core','frappe.core.doctype','frappe.core.doctype.user','frappe.core.doctype.user.user'):
        sys.modules.setdefault(name,types.ModuleType(name))
    if not hasattr(sys.modules['frappe.core.doctype.user.user'],'User'):
        sys.modules['frappe.core.doctype.user.user'].User=object
    if not hasattr(frappe.utils,'get_url'): frappe.utils.get_url=lambda *a,**k:'https://example.invalid'
    from vagabond import quyen_bo_phan as q, cham_cong as cc, nguoi_dung
    return q,cc,nguoi_dung


@contextmanager
def he_gia(vai=('Accounts Manager',), user='quanly@example.invalid'):
    import frappe
    q,cc,nd=nap_dich_vu()
    kho={}; sql=[]; callbacks=[]
    def doc(*args,**kwargs):
        if isinstance(args[0],dict):
            d=D(args[0]);d._kho=kho
            for k in ('dong','kiem_nhiem','ngoai_le'):
                if k in d:d.set(k,d[k])
            return d
        return kho[(args[0],args[1])]
    def get_all(dt,**kw):
        if dt==q.PC:return [D(name=n,nguoi_dung=d.nguoi_dung,sua_ngoai_le=d.sua_ngoai_le) for (ty,n),d in kho.items() if ty==dt]
        field={'Vagabond Quyen Kiem Nhiem':'kiem_nhiem','Vagabond Quyen Ngoai Le':'ngoai_le'}.get(dt)
        if field:return [D(dict(r,parent=d.name)) for (ty,n),d in kho.items() if ty==q.PC for r in d.get(field,[])]
        return []
    ds=[nguoi(),nguoi('chua@example.invalid',bp='')]
    for n in ds:n['hien_nay']=sorted(set(n['hien_nay']) | t.AI_CUNG_VAO)
    with ExitStack() as st:
        st.enter_context(patch.object(frappe,'get_roles',return_value=list(vai)))
        st.enter_context(patch.object(frappe.session,'user',user))
        st.enter_context(patch.object(frappe,'PermissionError',frappe.ValidationError,create=True))
        st.enter_context(patch.object(frappe,'get_doc',side_effect=doc))
        st.enter_context(patch.object(frappe,'get_all',side_effect=get_all))
        st.enter_context(patch.object(frappe.db,'exists',side_effect=lambda dt,n:(dt,n) in kho))
        st.enter_context(patch.object(frappe.db,'get_value',side_effect=lambda dt,n,*a,**kw:n if (dt,n) in kho else None))
        st.enter_context(patch.object(frappe.db,'sql',side_effect=lambda *a,**k:sql.append(a) or [[1]]))
        for hook in ('after_commit','after_rollback'):
            st.enter_context(patch.object(frappe.db,hook,types.SimpleNamespace(add=callbacks.append),create=True))
        st.enter_context(patch.object(q,'_nguoi_hien_nay',side_effect=lambda:deepcopy(ds)))
        st.enter_context(patch.object(q.doc_lo,'doc_nguoi',side_effect=lambda chi=None:[deepcopy(n) for n in ds if chi is None or n['user'] in chi]))
        st.enter_context(patch.object(q,'_bo_phan',return_value=[D(name='Bếp thử'),D(name='Quầy thử')]))
        st.enter_context(patch.object(q.doc_lo,'o_cua_goi',return_value={'bep':['KIT'],'quay':['POS']}))
        yield q,kho,ds,sql,callbacks


@ca('v1130 dịch vụ cùng cửa Cài đặt nhân sự, người thường bị từ chối trước khi đọc')
def cua_dich_vu():
    with he_gia(vai=()) as (q,kho,ds,sql,cb):
        for call in (q.xem,q.xem_truoc,lambda:q.soan_de_xuat(0),lambda:q.luu_bo_phan('Bếp thử','nhan_vien',[],0),lambda:q.xem_nguoi('nv@example.invalid'),lambda:q.luu_nguoi('nv@example.invalid',[],[],0)):
            try: call()
            except Exception as e: assert 'Cài đặt nhân sự' in str(e)
            else: raise AssertionError('lọt cửa quyền')
        assert not kho and not sql


@ca('v1130 dịch vụ soạn, soạn lại, sửa nhóm rỗng, xem trước, phiên bản lệch')
def dich_vu():
    with he_gia() as (q,kho,ds,sql,cb):
        assert q.xem()['phien_ban']==0 and not kho
        r=q.soan_de_xuat(0);assert r['phien_ban']==1
        p=q.xem_truoc();assert p['nguoi'][0]['viec']=='Xếp bộ phận'
        q.luu_bo_phan('Bếp thử','nhan_vien',[],1)
        q.soan_de_xuat(2)
        assert not [r for r in q.xem()['dong'] if r['bo_phan']=='Bếp thử' and r['cap']=='nhan_vien']
        q.soan_de_xuat(3,tu_dau=1)
        assert [r for r in q.xem()['dong'] if r['bo_phan']=='Bếp thử' and r['cap']=='nhan_vien']
        try:q.luu_bo_phan('Bếp thử','nhan_vien',[],3)
        except Exception as e:assert 'người khác sửa' in str(e)
        else:raise AssertionError('ghi đè phiên bản')
        assert q.xem()['phien_ban']==4
        assert cb and not any('release_lock' in x[0] for x in sql)


@ca('v1130 ghi ngoại lệ đóng dấu máy chủ, giữ dấu cũ, không tin người cấp từ client')
def dau_ngoai_le():
    with he_gia() as (q,kho,ds,sql,cb):
        q.soan_de_xuat(0)
        row={'ma_o':'KIT','cach':'Bớt','ly_do':'Phân công thử','nguoi_cap':'gia@example.invalid','luc_cap':'1900-01-01'}
        q.luu_nguoi('nv@example.invalid', [{'bo_phan':'Quầy thử','cap':'nhan_vien'}], [row],1)
        p=q._phan_cong_lo()['nv@example.invalid']
        assert p['ngoai_le'][0]['nguoi_cap']=='quanly@example.invalid'
        assert not p['ngoai_le'][0]['may_soan']
        q.soan_de_xuat(2)
        assert q._phan_cong_lo()['nv@example.invalid']['ngoai_le']==p['ngoai_le']
        assert q.xem_truoc()['nguoi'][1]['bot']==['KIT', 'POS']


@ca('v1130 tự sửa ngoại lệ, người cài đặt sửa giám đốc, ô theo người đều bị chặn')
def tu_sua():
    with he_gia(vai=('Accounts Manager',),user='nv@example.invalid') as (q,kho,ds,sql,cb):
        q.soan_de_xuat(0)
        for call,chu in ((lambda:q.luu_nguoi('nv@example.invalid',[],[],1),'Không tự sửa'),
                         (lambda:q.luu_bo_phan('Quầy thử','nhan_vien',['HNGD'],1),'Chỉ Giám đốc'),
                         (lambda:q.luu_bo_phan('Quầy thử','nhan_vien',['CDLOI'],1),'Chỉ Giám đốc'),
                         (lambda:q.luu_bo_phan('Quầy thử','nhan_vien',['TCTQ'],1),'theo người'),
                         (lambda:q.luu_bo_phan('Bếp thử','nhan_vien',['KIT','POS'],1),'Không tự thêm')):
            try:call()
            except Exception as e:assert chu in str(e),str(e)
            else:raise AssertionError('lọt '+chu)


@ca('v1130 API tài liệu không được giả cờ để ghi, đọc, xoá, đổi tên')
def cua_tai_lieu():
    with he_gia() as (q,kho,ds,sql,cb):
        d=D(doctype=q.DT,trang_thai='Đề xuất',flags={'vgb_b1_dich_vu':True,'ignore_permissions':True})
        for fn in (q.TaiLieuDeXuat.validate,q.TaiLieuDeXuat.check_permission,q.TaiLieuDeXuat.on_trash,q.TaiLieuDeXuat.before_rename):
            try:fn(d)
            except Exception as e:assert 'chỉ đọc và sửa qua' in str(e)
            else:raise AssertionError('API tài liệu lọt')
        assert q.loc_tai_lieu()=='1=0' and not q.quyen_tai_lieu()


@ca('v1130 soạn từ đầu bởi người cài đặt không xoá dấu giữ phần giám đốc đã sửa')
def reset_giu_dau_giam_doc():
    import frappe
    with he_gia(vai=('Giám đốc',)) as (q,kho,ds,sql,cb):
        q.soan_de_xuat(0)
        q.luu_bo_phan('Bếp thử','nhan_vien',['KIT','HNGD'],1)
        q.luu_nguoi('nv@example.invalid',[],[{'ma_o':'HNGD','cach':'Thêm','ly_do':'Phân công đã được duyệt'}],2)
        with patch.object(frappe,'get_roles',return_value=['Accounts Manager']):
            q.soan_de_xuat(3,tu_dau=1)
        assert ['Bếp thử','nhan_vien'] in json.loads(q._bang().nhom_da_sua)
        assert q._phan_cong_lo()['nv@example.invalid']['sua_ngoai_le']
        q.soan_de_xuat(4)
        assert any(r['ma_o']=='HNGD' for r in q.xem()['dong'])
        assert next(r for r in q._phan_cong_lo()['nv@example.invalid']['ngoai_le'] if r['ma_o']=='HNGD')['ly_do']=='Phân công đã được duyệt'


@ca('v1130 mọi API ghi chỉ nhận POST; doctype không mở quyền tài liệu')
def post_va_schema():
    q,_,_=nap_dich_vu()
    for name in ('soan_de_xuat','luu_bo_phan','luu_nguoi'):
        assert getattr(q,name).__vgb_methods__ == ['POST']
    for slug in ('vagabond_bang_quyen','vagabond_phan_cong_quyen'):
        d=json.loads((GOC/'vagabond/vagabond/doctype'/slug/(slug+'.json')).read_text())
        assert d['permissions']==[]
    d=json.loads((GOC/'vagabond/vagabond/doctype/vagabond_bang_quyen/vagabond_bang_quyen.json').read_text())
    assert next(x for x in d['fields'] if x['fieldname']=='trang_thai')['options']=='Đề xuất'


@ca('v1130 phép thuần nhập được khi chặn cả Frappe và requests')
def nhap_thuan():
    code="import sys; sys.modules['frappe']=None; sys.modules['requests']=None; from vagabond.quyen_bo_phan_thuan import tinh_de_xuat; assert 'NSCC' in tinh_de_xuat({},[])"
    r=subprocess.run([sys.executable,'-B','-c',code],cwd=str(GOC),capture_output=True,text=True)
    assert r.returncode==0,r.stderr


@ca('v1130 hành vi nguyên app: ba màn, 0/1/60 người, lọc, chi tiết, sửa, lỗi và thử lại')
def hanh_vi():
    r=subprocess.run(['node',str(GOC/'vagabond/khung/kiem_thu/gia_lap_trang.js'),'--quyen-bo-phan'],capture_output=True,text=True,timeout=60)
    assert r.returncode==0,r.stderr[-4000:]


@ca('v1130 quyền cấp giám đốc dùng quy ước hiện có của gói Chủ công ty')
def chu_cong_ty():
    for roles,expected in ((['System Manager'],True),(['Giám đốc'],True),(['AP Giám đốc'],False),(['Accounts Manager'],False)):
        with he_gia(vai=roles) as (q,*_):
            assert q._gd() == expected


@ca('v1130 đọc 60 người theo lô: nguồn Employee thắng tài khoản, web không bị giấu, cấp không lấy chức danh')
def doc_60():
    import frappe
    from vagabond import quyen_bo_phan_doc as dl
    q,cc,nd=nap_dich_vu()
    users=[D(name='lo-%d@example.invalid'%i,full_name='Người thử %d'%i,user_type='Website User' if i%2 else 'System User',custom_phong_ban='Bộ phận cũ') for i in range(60)]
    hs=[D(name='HS%d'%i,nguoi_dung=u.name,nhan_vien='NV%d'%i,bo_phan='Hồ sơ cũ',chuc_vu='ql_bo_phan' if i==1 else '',trang_thai='Đã duyệt') for i,u in enumerate(users)]
    emps=[D(name='NV%d'%i,user_id=u.name,department='Bếp thử',status='Active',designation='Giám đốc') for i,u in enumerate(users)]
    emps[-1].status='Left'
    tables={'User':users,'Has Role':[D(parent=u.name,role='Sales User') for u in users],
            'Vagabond Ho So Nhan Su':hs,'Employee':emps,'DefaultValue':[],
            'Role':[r for r in sorted(nd.VAI_QUAN_LY)]}
    calls=[]
    def all_(dt,**kw):
        calls.append((dt,kw))
        return tables[dt]
    with patch.object(frappe,'get_all',side_effect=all_), patch.object(frappe,'get_meta',return_value=types.SimpleNamespace(has_field=lambda f:True),create=True):
        rows=dl.doc_nguoi()
        assert len(calls)==6
        calls.clear()
        dl.doc_nguoi(['Administrator', 'Guest', users[0].name])
        assert calls[0][1]['filters']['name']==['in', [users[0].name]]
    assert len(rows)==60 and len(calls)==6  # Người đã nghỉ nhưng User bật vẫn phải được xem.
    assert all(n['bo_phan']=='Bếp thử' for n in rows)
    assert rows[1]['cap']=='ql_bo_phan' and rows[0]['cap']=='nhan_vien'
    assert 'Desk User' not in rows[1]['vai'] and 'All' in rows[1]['vai']
    assert 'Desk User' in rows[0]['vai']
    assert next(kw for dt,kw in calls if dt=='User')['filters']['enabled']==1


@ca('v1130 người Sales chưa có gói vẫn không được máy giữ Marketing')
def sales_chua_goi():
    n=nguoi(goi=[],sales_quay=True,hien_nay=['POS','CRMCD'])
    assert [r['ma_o'] for r in t.giu_hien_nay(n,[])]==['POS']


@ca('v1130 người được bảo vệ luôn giữ hiện nay, kể cả không bộ phận và ngoại lệ bớt')
def bao_ve_giu_nguyen():
    for vai in t.VAI_BAO_VE:
        for bp in ('', 'Bếp thử'):
            n=nguoi(bp=bp,vai=[vai],hien_nay=['KIT','POS','BRIEF'])
            assert t.tinh_de_xuat(n,[],ngoai_le=[{'ma_o':'KIT','cach':'Bớt'}])==sorted(n['hien_nay'])
            assert t.giu_hien_nay(n,[])==[]
            r=t.xem_truoc(n,[])
            assert not r['them'] and not r['bot'] and not r['chua_bo_phan'] and r['viec']=='Giữ nguyên'
    with he_gia(vai=('Giám đốc',),user='nv@example.invalid') as (q,kho,ds,sql,cb):
        ds[0]['vai']=['Giám đốc'];ds[0]['bo_phan']=''
        q.soan_de_xuat(0)
        assert ds[0]['user'] not in q._phan_cong_lo()
        assert not q.xem_nguoi(ds[0]['user'])['sua_duoc']
        try:q.luu_nguoi(ds[0]['user'],[],[],1)
        except Exception as e:assert 'giữ nguyên quyền' in str(e)
        else:raise AssertionError('sửa người được bảo vệ')


@ca('v1130 kiêm nhiệm không được nâng ô bảo vệ gián tiếp')
def kiem_nhiem_bao_ve():
    import frappe
    with he_gia(vai=('Giám đốc',)) as (q,kho,ds,sql,cb):
        q.soan_de_xuat(0)
        q.luu_bo_phan('Quầy thử','nhan_vien',['HNGD'],1)
        with patch.object(frappe,'get_roles',return_value=['Accounts Manager']):
            try:q.luu_nguoi('nv@example.invalid',[{'bo_phan':'Quầy thử','cap':'nhan_vien'}],[],2)
            except Exception as e:assert 'bảo vệ' in str(e)
            else:raise AssertionError('kiêm nhiệm cấp ô giám đốc')


@ca('v1130 soạn thường và từ đầu không tự lấy lại ô của mình')
def soan_tu_tang():
    import frappe
    for reset in (0,1):
        with he_gia(vai=('Giám đốc',)) as (q,kho,ds,sql,cb):
            q.soan_de_xuat(0)
            q.luu_bo_phan('Bếp thử','nhan_vien',[],1)
            q.luu_nguoi('nv@example.invalid',[],[],2)
            # Thay đổi mẫu chưa đánh dấu sửa để thử cả soạn thường.
            if not reset:kho[(q.DT,q.TEN)].nhom_da_sua='[]'
            with patch.object(frappe.session,'user','nv@example.invalid'),patch.object(frappe,'get_roles',return_value=['Accounts Manager']):
                r=q.soan_de_xuat(3,tu_dau=reset)
            row=next(x for x in q.xem_truoc()['nguoi'] if x['user']=='nv@example.invalid')
            assert 'KIT' not in row['de_xuat'], 'tự lấy lại KIT'
            assert r['nhom_can_xem']>=1


@ca('v1130 thu ô bảo vệ qua bỏ kiêm nhiệm cũng bị chặn; bảng xét cả người khác')
def bot_bao_ve():
    import frappe
    with he_gia(vai=('Giám đốc',)) as (q,kho,ds,sql,cb):
        q.soan_de_xuat(0)
        q.luu_bo_phan('Quầy thử','nhan_vien',['HNGD'],1)
        q.luu_nguoi('nv@example.invalid',[{'bo_phan':'Quầy thử','cap':'nhan_vien'}],[],2)
        with patch.object(frappe,'get_roles',return_value=['Accounts Manager']):
            for ham in (lambda:q.luu_nguoi('nv@example.invalid',[],[],3),
                        lambda:q.luu_bo_phan('Quầy thử','nhan_vien',[],3)):
                # Cửa hiệu dụng vẫn bắt được khi không dựa vào kiểm dòng trực tiếp.
                with patch.object(q,'_kiem_gd',return_value=None):
                    try:ham()
                    except Exception as e:assert 'bảo vệ' in str(e)
                    else:raise AssertionError('thu ô bảo vệ')


@ca('v1130 soạn đầu lấy hiện nay làm mốc tự tăng và vẫn soạn nhóm khác')
def soan_dau_tu_tang():
    with he_gia(user='nv@example.invalid') as (q,kho,ds,sql,cb):
        ds[0]['hien_nay']=sorted(t.AI_CUNG_VAO)
        r=q.soan_de_xuat(0)
        rows=q.xem()['dong']
        assert not any(x['bo_phan']=='Bếp thử' and x['cap']=='nhan_vien' and x['ma_o']=='KIT' for x in rows)
        assert any(x['bo_phan']=='Quầy thử' and x['ma_o']=='POS' for x in rows)
        assert r['nhom_can_xem']==1
