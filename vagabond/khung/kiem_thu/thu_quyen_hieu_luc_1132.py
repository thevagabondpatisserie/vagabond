"""B3a: ảnh chụp và mã xác nhận, không gọi site."""
from copy import deepcopy
from vagabond.khung.kiem_thu.nen import ca
from vagabond import quyen_hieu_luc_thuan as t


def mau():
    n = [{'user':'thu@example.invalid','creation':'2026-12-28 00:00:00',
          'bo_phan':'Bộ phận thử','cap':'nhan_vien','vai':[], 'hien_nay':[]}]
    d = [{'bo_phan':'Bộ phận thử','cap':'nhan_vien','ma_o':'CRMCD'}]
    return n, d


@ca('B3a ảnh chụp không đổi theo đề xuất hoặc bộ phận nguồn sau khi chụp')
def bat_bien():
    n, d = mau()
    r = t.chup(n,d,{},['CRMCD'],4)
    n[0]['bo_phan'] = 'Bộ phận khác'; d.clear()
    s = t.doc_chup(r['noi_dung'], r['dau'])
    assert s['nguoi']['thu@example.invalid']['o'] == ['CRMCD']
    s['nguoi'].clear()
    assert r['noi_dung']['nguoi']


@ca('B3a người mới, email tái dùng và người tắt không nhận ảnh chụp của người cũ')
def danh_tinh():
    n,d=mau(); s=t.chup(n,d,{},['CRMCD'],1)['noi_dung']
    assert t.duoc_doc(s,'CRMCD',n[0]['user'],n[0]['creation']) is True
    assert t.duoc_doc(s,'CRMCD',n[0]['user'],'mới') is None
    assert t.duoc_doc(s,'CRMCD','moi@example.invalid',n[0]['creation']) is None
    assert t.duoc_doc(s,'CRMCD',n[0]['user'],n[0]['creation'],enabled=False) is False


@ca('B3a tập ô đóng băng, người bảo vệ sống luôn giữ cửa cũ')
def pham_vi():
    n,d=mau(); s=t.chup(n,d,{},['CRMCD'],1)['noi_dung']
    assert t.duoc_doc(s,'QCMETA',n[0]['user'],n[0]['creation']) is None
    for role in t.VAI_BAO_VE:
        assert t.duoc_doc(s,'CRMCD','moi@example.invalid','mới',[role]) is None
    assert t.duoc_doc(s,'CRMCD','Administrator','') is None
    assert t.duoc_doc(s,'CRMCD','Guest','') is False


@ca('B3a sửa nội dung, phiên bản lược đồ hoặc quyền ngoài phạm vi phải báo hỏng')
def toan_ven():
    n,d=mau(); r=t.chup(n,d,{},['CRMCD'],1)
    for field, value in [('luoc_do',99),('nguoi',{}),('pham_vi',[])]:
        x=deepcopy(r['noi_dung']); x[field]=value
        try: t.doc_chup(x,r['dau'])
        except ValueError: pass
        else: raise AssertionError(field)


@ca('B3a mã xem trước so người và nguồn, số đếm bằng nhau vẫn phải xem lại')
def xac_nhan():
    x={'phien_ban':2,'the_he':3,'nguoi':['a@example.invalid'],'them':1}
    code=t.ma_xem(x)
    t.kiem_xem_truoc(code,x,2,3)
    for key,val in [('nguoi',['b@example.invalid']),('the_he',4),('phien_ban',3)]:
        y=dict(x);y[key]=val
        try: t.kiem_xem_truoc(code,y,2,3)
        except ValueError: pass
        else: raise AssertionError(key)
    assert t.ma_xem(dict(reversed(list(x.items())))) == code


@ca('B3a xem trước chỉ tính đợt, phần chưa thu được tách riêng')
def chenh():
    assert t.doi_nguoi(['KH','CRMCD'],['QCMETA','BRIEF'],['CRMCD','QCMETA']) == {
        'them':['QCMETA'],'bot':['CRMCD'],'chua_them':['BRIEF'],'chua_bot':['KH']}


@ca('B3a profile không trải lại khi đã từng bật, kể cả hiện đã tắt')
def profile():
    assert t.co_trai_profile(False,False,['A'],['A'],False)
    assert t.co_trai_profile(True,True,[],['A'],False)
    assert not t.co_trai_profile(True,False,['A'],['A'],True)
    assert not t.co_trai_profile(True,False,['A'],['B'],False)
    assert t.co_trai_profile(True,False,['A'],['B'],True)


@ca('B3a người đã mất vai bảo vệ không giữ quyền bảo vệ từ snapshot')
def mat_vai():
    n,d=mau();n[0].update(vai=['Giám đốc'],hien_nay=['CRMCD'])
    s=t.chup(n,d,{},['CRMCD'],1)['noi_dung']
    assert t.duoc_doc(s,'CRMCD',n[0]['user'],n[0]['creation'],['Giám đốc']) is None
    assert t.duoc_doc(s,'CRMCD',n[0]['user'],n[0]['creation'],[]) is None


@ca('B3a dấu chưa bật hợp lệ chỉ đọc một truy vấn trong yêu cầu, không tự bật')
def mot_truy_van():
    import frappe
    from unittest.mock import patch
    from vagabond import quyen_hieu_luc as q
    with patch.object(frappe.local,'_vgb_b3a_dau',None,create=True), patch.object(frappe.db,'sql',return_value=[['{"da_tung_bat":false,"the_he":0,"ban":"","pham_vi":[]}']]) as sql:
        for _ in range(10):
            s=q.doc_dau();assert not s['da_tung_bat'];s['da_tung_bat']=True
        assert sql.call_count == 1
        assert not q.da_ngung_cap_bu()


@ca('B3a dấu DB lỗi hoặc JSON hỏng không được hiểu là chưa từng bật')
def loi_dau():
    import frappe
    from unittest.mock import patch
    from vagabond import quyen_hieu_luc as q
    for error, value in [(RuntimeError('DB lỗi'),None),(None,[['{hong']])]:
        with patch.object(frappe.local,'_vgb_b3a_dau',None,create=True), patch.object(frappe.db,'sql',side_effect=error,return_value=value):
            assert q.da_ngung_cap_bu()
            assert q.doc_dau()['su_co']


from contextlib import contextmanager, ExitStack
from unittest.mock import patch


@contextmanager
def may():
    import frappe
    from types import SimpleNamespace
    from vagabond import quyen_hieu_luc as q, quyen_bo_phan as b1
    n,d=mau();n[0].update(ten='Người thử',hien_nay=[])
    state={'value':None,'events':{},'sql':[],'release':0}
    committed={'value':None,'events':{}}
    class Callbacks:
        def __init__(self): self.f=[]
        def add(self,f): self.f.append(f)
        def run(self):
            if self is commit:
                committed.update(value=safe_copy(state['value']), events=safe_copy(state['events']))
            else:
                state.update(value=safe_copy(committed['value']), events=safe_copy(committed['events']))
            fs,self.f=self.f,[]
            commit.f=[];rollback.f=[]
            for f in fs: f()
    safe_copy=deepcopy
    commit,rollback=Callbacks(),Callbacks()
    def sql(query,args):
        state['sql'].append(query)
        if 'release_lock' in query: state['release']+=1; return [[1]]
        if 'get_lock' in query: return [[1]]
        return [[state['value']]] if state['value'] else []
    def value(dt,key,fields,**kw):
        if dt=='User':return frappe._dict(creation=n[0]['creation'],enabled=1)
        if isinstance(key,dict):
            return next((r for r in state['events'].values() if r.khoa_bam==key['khoa_bam']),None)
        return state['events'].get(key)
    class Doc(dict):
        __getattr__=dict.get
        def insert(self,**kw):
            self['name']='LAN-'+str(len(state['events'])+1)
            state['events'][self['name']]=frappe._dict(self)
    def draft(): return SimpleNamespace(phien_ban=1,da_soan=1), n, t.chup(n,d,{},['CRMCD'],1)
    with ExitStack() as st:
        for obj,key,val in [(frappe.db,'sql',sql),(frappe.db,'get_value',value),
            (frappe.db,'after_commit',commit),(frappe.db,'after_rollback',rollback),
            (frappe.db,'transaction_writes',0),(frappe.db,'rollback',rollback.run),
            (frappe.db,'set_single_value',lambda dt,f,v:state.update(value=v)),
            (frappe,'get_meta',lambda dt:SimpleNamespace(has_field=lambda f:True)),
            (frappe,'get_doc',lambda dat:Doc(dat)),(frappe,'generate_hash',lambda **kw:'khoa-khan-cap-thu'),(frappe,'as_json',lambda x:__import__('json').dumps(x,default=str)),
            (frappe,'get_roles',lambda *a:[]),(frappe,'PermissionError',PermissionError),
            (frappe.session,'user','gd@example.invalid'),(b1,'_gd',lambda:True),(b1,'_quyen',lambda:None),
            (q,'_the_he_lich_su',lambda: max([r.the_he for r in state['events'].values()] or [0]) or None),(q,'_du_lieu',draft),(q,'CHAN_AP_DUNG_CHO_NGUNG_CAP_BU',False),
            (frappe.local,'_vgb_b3a_dau',None),(frappe.local,'_vgb_b3a_nguoi',{}),
            (frappe,'cache',SimpleNamespace(get_value=lambda k:None,set_value=lambda *a:None))]:
            st.enter_context(patch.object(obj,key,val,create=True))
        yield q,state,commit,rollback,n


@ca('B3a dịch vụ: áp dụng, bấm lặp, tắt và quay lại giữ dấu từng bật')
def dich_vu():
    with may() as (q,s,c,r,n):
        p=q.xem_truoc();a=q.ap_dung(1,0,p['ma_xem'],'khoa-bam-thu-01')
        assert s['release']==0
        c.run();assert s['release']==1
        assert q.doc_dau()['da_tung_bat']
        again=q.ap_dung(1,0,p['ma_xem'],'khoa-bam-thu-01')
        assert again==a and len(s['events'])==1
        c.run()
        p=q.xem_truoc('Tắt');q.tat(1,1,p['ma_xem'],'khoa-bam-thu-02');c.run()
        assert q.doc_dau()['da_tung_bat'] and not q.doc_dau()['ban']
        p=q.xem_truoc('Quay lại',a['lan']);q.quay_lai(a['lan'],1,2,p['ma_xem'],'khoa-bam-thu-03');c.run()
        assert q.doc_dau()['ban']==a['lan'] and q.doc_dau()['the_he']==3


@ca('B3a dịch vụ: phân công đổi sau xem, thế hệ lệch, mã bấm dùng lại khác nội dung bị từ chối')
def dich_vu_lech():
    with may() as (q,s,c,r,n):
        p=q.xem_truoc();n[0]['bo_phan']='Khác'
        try:q.ap_dung(1,0,p['ma_xem'],'khoa-bam-thu-01')
        except Exception as e:assert 'Xem lại' in str(e)
        else:raise AssertionError('đè đầu vào mới')
        assert not s['events']
        p=q.xem_truoc();q.ap_dung(1,0,p['ma_xem'],'khoa-bam-thu-01');c.run()
        try:q.ap_dung(1,0,'khác','khoa-bam-thu-01')
        except Exception:pass
        else:raise AssertionError('mượn mã bấm')
        assert len(s['events'])==1


@ca('B3a hằng chặn áp dụng và cửa giám đốc kiểm trước mọi ghi')
def chan_ap_dung():
    from vagabond import quyen_bo_phan as b1
    with may() as (q,s,c,r,n):
        p=q.xem_truoc()
        with patch.object(q,'CHAN_AP_DUNG_CHO_NGUNG_CAP_BU',True):
            try:q.ap_dung(1,0,p['ma_xem'],'khoa-bam-thu-01')
            except Exception:pass
            else:raise AssertionError('bật nửa vời')
        with patch.object(b1,'_gd',return_value=False):
            for f in [q.xem_truoc,lambda:q.ap_dung(1,0,p['ma_xem'],'khoa-bam-thu-01')]:
                try:f()
                except Exception:pass
                else:raise AssertionError('mất cửa giám đốc')
        assert not s['events']


@ca('B3a cửa đọc/boot: ảnh chụp, danh tính thật, ngoài phạm vi và sự cố')
def cua():
    import frappe
    from vagabond import quyen_vao as v
    with may() as (q,s,c,r,n):
        p=q.xem_truoc();q.ap_dung(1,0,p['ma_xem'],'khoa-bam-thu-01');c.run()
        with patch.object(frappe.session,'user',n[0]['user']):
            assert v.duoc_vao('CRMCD')
            assert v.duoc_vao('QCMETA')
            n[0]['creation']='mới';q._xoa_nho();assert v.duoc_vao('CRMCD') is None
            s['events']['LAN-1'].noi_dung='{hong';q._xoa_nho()
            assert not v.duoc_vao('CRMCD') and v.duoc_vao('QCMETA')
            b={'o_trang_chu':{'ma':['ACC','CRMCD','QCMETA']}}
            v.ghep_boot(b);assert b['o_trang_chu']['ma']==['ACC','QCMETA']
            with patch.object(frappe,'get_roles',return_value=['Giám đốc']):
                assert v.duoc_vao('CRMCD')


@ca('PR 1125 hai người bấm Áp dụng cùng lúc: người chờ khóa phải đọc lại bản người trước vừa lưu, không dùng số liệu trước lúc chờ')
def cho_khoa_doc_moi():
    import frappe
    with may() as (q,s,c,r,n):
        p=q.xem_truoc();cu={'value':s['value'],'events':deepcopy(s['events'])}
        q.ap_dung(1,0,p['ma_xem'],'khoa-bam-nguoi-1');c.run()
        goc=frappe.db.sql
        def sql(query,args):
            ket=goc(query,args)
            if 'get_lock' in query and 'release' not in query:
                s.update(value=cu['value'],events=deepcopy(cu['events']))  # Đang nhìn ảnh cũ mở lúc chờ.
            return ket
        with patch.object(frappe.db,'sql',sql):
            try:q.ap_dung(1,0,p['ma_xem'],'khoa-bam-nguoi-2')
            except Exception as e:assert 'Xem lại' in str(e),e
            else:raise AssertionError('hai lượt cùng áp dụng')
        assert len(s['events'])==1


@ca('B3a khóa bận không ghi; nhả sau rollback; lỗi ghi không để memo bản mới')
def khoa_va_loi():
    import frappe
    with may() as (q,s,c,r,n):
        p=q.xem_truoc()
        with patch.object(frappe.db,'sql',return_value=[[0]]):
            try:q.ap_dung(1,0,p['ma_xem'],'khoa-bam-thu-01')
            except Exception:pass
            else:raise AssertionError('không khóa vẫn ghi')
        assert not s['events']
        with patch.object(frappe.db,'set_single_value',side_effect=RuntimeError('ghi lỗi')):
            try:q.ap_dung(1,0,p['ma_xem'],'khoa-bam-thu-02')
            except RuntimeError:pass
            else:raise AssertionError('nuốt lỗi ghi')
        assert s['value'] is None and not s['events'] and s['release']==1


@ca('B3a tắt khẩn cấp không giải mã snapshot hỏng, chỉ Administrator có lý do')
def khan_cap():
    import frappe
    with may() as (q,s,c,r,n):
        p=q.xem_truoc();q.ap_dung(1,0,p['ma_xem'],'khoa-bam-thu-01');c.run()
        s['events']['LAN-1'].noi_dung='{hong'
        try:q.tat_khan_cap('Khôi phục',1)
        except Exception:pass
        else:raise AssertionError('mở cứu hộ cho người thường')
        with patch.object(frappe.session,'user','Administrator'):
            q.tat_khan_cap('Khôi phục',1)
        c.run()
        assert q.doc_dau()['da_tung_bat'] and not q.doc_dau()['ban']


@ca('B3a API ghi POST, cứu hộ không whitelist, không ghi vai trong dịch vụ')
def cau_truc():
    import ast
    from pathlib import Path
    from vagabond import quyen_hieu_luc as q
    tree=ast.parse(Path(q.__file__).read_text())
    for f in tree.body:
        if isinstance(f,ast.FunctionDef):
            if f.name in ('ap_dung','quay_lai','tat'):
                assert "methods=['POST']" in ast.unparse(f.decorator_list[0])
            if f.name=='tat_khan_cap': assert not f.decorator_list
    for n in ast.walk(tree):
        if isinstance(n,ast.Attribute):assert n.attr not in ('add_roles','remove_roles','append_roles')


@ca('B3a cửa chưa hiệu lực chỉ thêm một SQL mỗi request, lỗi cửa cũ không đổi')
def chua_bat_cua():
    import frappe
    from vagabond import quyen_vao as v
    with patch.object(frappe.local,'_vgb_b3a_dau',None,create=True), patch.object(frappe.db,'sql',return_value=[['{"da_tung_bat":false,"the_he":0,"ban":"","pham_vi":[]}']]) as sql:
        for _ in range(5):
            try:v.kiem_doc_o('CRMCD',lambda:(_ for _ in ()).throw(ValueError('cửa cũ')))
            except ValueError as e:assert str(e)=='cửa cũ'
            else:raise AssertionError('mất cửa cũ')
        assert sql.call_count==1


@ca('B3a Administrator qua cửa sự cố dù bộ đọc vai lỗi')
def admin_su_co():
    import frappe
    from vagabond import quyen_vao as v
    cs={'luoc_do':1,'su_co':True,'nguoi':{},'pham_vi':['CRMCD'],'phien_ban':-1}
    with patch.object(v,'doc_chinh_sach_hieu_luc',return_value=cs), patch.object(frappe,'get_roles',side_effect=RuntimeError('lỗi vai')), patch.object(frappe.session,'user','Administrator'):
        assert v.duoc_vao('CRMCD')
        assert v.kiem_doc_o('CRMCD',lambda:'cũ')=='cũ'


@ca('B3a đọc lại sau chờ khóa; nguồn đổi trong lúc chờ phải xem lại')
def doc_sau_khoa():
    import frappe
    with may() as (q,s,c,r,n):
        p=q.xem_truoc()
        sql=frappe.db.sql
        def cho(query,args):
            if 'get_lock' in query:
                n[0]['bo_phan']='Bộ phận vừa sửa'
            return sql(query,args)
        with patch.object(frappe.db,'sql',cho):
            try:q.ap_dung(1,0,p['ma_xem'],'khoa-bam-thu-01')
            except Exception as e:assert 'Xem lại' in str(e)
            else:raise AssertionError('dùng dữ liệu trước khóa')
        assert not s['events'] and s['release']==1


@ca('B3a lịch sử/trạng thái chỉ đọc; tài liệu không ghi trực tiếp')
def doc_va_cam_ghi():
    import frappe
    from types import SimpleNamespace
    with may() as (q,s,c,r,n):
        p=q.xem_truoc();a=q.ap_dung(1,0,p['ma_xem'],'khoa-bam-thu-01');c.run()
        assert q.trang_thai()['ban']==a['lan']
        with patch.object(frappe,'get_all',side_effect=[[frappe._dict(name=a['lan'],nguoi='thu@example.invalid')],[frappe._dict(name='thu@example.invalid',full_name='Người thử')]]) as get:
            assert q.lich_su()[0]['ten_nguoi']=='Người thử'
            assert get.call_args_list[0].kwargs['limit_page_length']==100
        for dt in (q.DT,q.SINGLE):
            fake=SimpleNamespace(doctype=dt,is_new=lambda:True)
            for method in ('validate','on_trash','before_rename'):
                try:getattr(q.BanQuyenBatBien,method)(fake)
                except Exception:pass
                else:raise AssertionError('ghi trực tiếp '+method)
        token=q._GHI.set(True)
        try:
            fake=SimpleNamespace(doctype=q.DT,is_new=lambda:False)
            try:q.BanQuyenBatBien.validate(fake)
            except Exception:pass
            else:raise AssertionError('sửa ảnh chụp đã lưu')
        finally:q._GHI.reset(token)


@ca('B3a cài app mới: lõi dựng dòng Single rỗng được, mọi lối tạo khác vẫn bị cấm')
def cai_moi():
    import frappe
    from types import SimpleNamespace
    with may() as (q,s,c,r,n):
        def thu(dt=q.SINGLE, co=True, dau='', san=()):
            fake=SimpleNamespace(doctype=dt,flags=SimpleNamespace(ignore_validate=co),get=lambda f:dau)
            fake._khung_trong=lambda:q.BanQuyenBatBien._khung_trong(fake)
            with patch.object(frappe.db,'sql',lambda *a,**k:list(san)):
                try:return q.BanQuyenBatBien.check_permission(fake,'create')
                except Exception:return 'cấm'
        assert thu() is True
        assert thu(co=False)=='cấm', 'thiếu cờ của lõi'
        assert thu(dau='{}')=='cấm', 'mang dấu tự khai'
        assert thu(san=[(1,)])=='cấm', 'DB đã có dấu'
        assert thu(dt=q.DT)=='cấm', 'tạo thẳng lần áp dụng'


@ca('B3a snapshot lệch phạm vi dấu chỉ khóa đúng phạm vi dấu')
def lech_pham_vi():
    import frappe
    import json
    from vagabond import quyen_vao as v
    with may() as (q,s,c,r,n):
        p=q.xem_truoc();q.ap_dung(1,0,p['ma_xem'],'khoa-bam-thu-01');c.run()
        state=json.loads(s['value']);state['pham_vi']=['QCMETA'];s['value']=json.dumps(state)
        q._xoa_nho()
        with patch.object(frappe.session,'user',n[0]['user']):
            assert not v.duoc_vao('QCMETA') and v.duoc_vao('CRMCD')
            try:v.kiem_doc_o('QCMETA',lambda:True)
            except Exception as e:assert str(e)=='Chưa đọc được quyền của mục này. Các việc khác vẫn dùng được.'
            else:raise AssertionError('không báo sự cố')


@ca('B3c tắt được dấu JSON hỏng, mất Single còn lịch sử và ảnh chụp hỏng')
def cuu_ho():
    import frappe
    for broken in ('{hong', None, 'payload', '{"the_he":80}'):
        for emergency in (False,True):
            with may() as (q,s,c,r,n):
                p=q.xem_truoc();q.ap_dung(1,0,p['ma_xem'],'khoa-bam-thu-01');c.run()
                s['events']['LAN-30']=frappe._dict(dict(s['events']['LAN-1'],name='LAN-30',the_he=30,khoa_bam='khoa-bam-thu-30'))
                if broken=='payload':s['events']['LAN-1'].noi_dung='{hong'
                else:s['value']=broken
                c.run();q._xoa_nho()
                if emergency:
                    with patch.object(frappe.session,'user','Administrator'):
                        q.tat_khan_cap('Khôi phục thử',q.doc_dau()['the_he'])
                else:
                    p=q.xem_truoc('Tắt')
                    assert p['pham_vi']  # Khớp phạm vi cửa lỗi, kể cả mất toàn bộ dấu.
                    q.tat(1,p['the_he'],p['ma_xem'],'khoa-bam-thu-02')
                c.run()
                assert q.doc_dau()['da_tung_bat'] and q.doc_dau()['the_he']==(81 if broken=='{"the_he":80}' else 31) and not q.doc_dau()['ban']


@ca('B3c người mới đi cửa cũ, boot giữ nguyên, trạng thái báo cần áp dụng lại')
def nguoi_ngoai_ban():
    import frappe
    from vagabond import quyen_vao as v
    with may() as (q,s,c,r,n):
        p=q.xem_truoc();q.ap_dung(1,0,p['ma_xem'],'khoa-bam-thu-01');c.run()
        n[0]['creation']='mới';q._xoa_nho()
        assert q.trang_thai()['chua_co_trong_ban']==1 and q.trang_thai()['de_xuat_da_doi']
        with patch.object(frappe.session,'user',n[0]['user']):
            assert v.kiem_doc_o('CRMCD',lambda:'cũ')=='cũ'
            boot={'o_trang_chu':{'ma':['ACC']}}
            v.ghep_boot(boot);assert boot['o_trang_chu']['ma']==['ACC']


@ca('B3c mất dấu phải kiểm lịch sử thật, không giấu truy vấn qua bản giả')
def doc_khi_mat_dau():
    import frappe
    from vagabond import quyen_hieu_luc as q
    for exists, generation in ((False,None),(True,None),(True,7)):
        calls=[]
        def sql(query, *args):
            calls.append(query)
            return [[generation]] if 'max(the_he)' in query else []
        def table(*args):
            calls.append('DocType')
            return exists
        with patch.object(frappe.local,'_vgb_b3a_dau',None,create=True), patch.object(frappe.db,'sql',sql), patch.object(frappe.db,'exists',table):
            state=q.doc_dau()
            assert state['da_tung_bat']==(generation is not None)
            assert bool(state.get('su_co'))==(generation is not None)
            q.doc_dau()
            assert len(calls)==(3 if exists else 2)
