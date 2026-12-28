"""B3a: giao dịch riêng trên kết nối riêng, không phá savepoint của nen.

Chỉ fixture của B1; Single và khóa mang namespace ca. Hai lượt chạy liên tiếp.
Không phát chính sách thử vào Single sản phẩm.
"""
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from threading import Barrier
from unittest.mock import patch
import uuid
import frappe
from vagabond.khung.kiem_that import nen, thu_quyen_bo_phan_1128 as b1_fixture
from vagabond.khung.kiem_that.nen import ca
from vagabond.khung.kiem_that.thu_quyen_bo_phan_1128 import _the_gioi, _vai_toan_bo, _chan, _user


@contextmanager
def ket_noi(site, sites_path):
    frappe.init(site=site, sites_path=sites_path)
    frappe.connect()
    frappe.set_user('Administrator')
    frappe.flags.mute_emails = True
    frappe.flags.vagabond_kiem_that = True
    frappe.flags.in_test = True
    try:
        yield
    finally:
        frappe.db.rollback()
        frappe.destroy()


def single_rieng(single):
    original_set = frappe.db.set_single_value
    def ghi(dt, field, value, **kw):
        if dt != single:
            return original_set(dt, field, value, **kw)
        frappe.db.sql('delete from tabSingles where doctype=%s and field=%s',(single,field))
        frappe.db.sql('insert into tabSingles (doctype,field,value) values (%s,%s,%s)',(single,field,value))
    return ghi


def bo_phan_khong_doi_cay(tag):
    """Chỉ cần Link Department cho fixture, không chạy NestedSet đổi cây thật.

    Không kiểm nghiệp vụ Department ở ca này. db_insert chỉ tạo hàng giả,
    còn User/Employee, Role Profile và dịch vụ quyền đều chạy validate thật.
    """
    name = ('Bếp thử B3 ' if tag.startswith('B1bep') else 'Quầy thử B3 ') + tag
    d = frappe.get_doc({'doctype':'Department','name':name,'department_name':name,
                       'company':nen.cong_ty(), 'is_group':0, 'lft':0, 'rgt':0})
    d.db_insert()
    nen._DA_TAO.append(('Department',name))
    return name


def _luu_mau(rp):
    """Role Profile.on_update khoá tệp rồi chờ việc nền trải vai. Việc nền bị khung
    chặn nên khoá không ai gỡ: ca tự gỡ và tự trải như việc nền sẽ làm."""
    rp.unlock()
    rp.save()
    rp.unlock()
    rp.update_all_users()


def _luot(site, sites_path, parent_id):
    from vagabond import quyen_hieu_luc as h, quyen_bo_phan as b, quyen_vao as v
    from vagabond import crm, vai_cua_hang as vc, nguoi_dung as nd
    from vagabond import cham_cong, tai_chinh, atelier, onboard, ho_so_nhan_su as hs
    from frappe.model.base_document import BaseDocument
    singles=(cham_cong.DT_CD,tai_chinh.DT_CAI,atelier.DT_CD,onboard.DT_CD,'Vagabond Settings')
    tag = 'b3-' + uuid.uuid4().hex
    single = h.SINGLE + '-' + tag
    dau = len(nen._DA_TAO)
    with ket_noi(site, sites_path):
        assert frappe.db.sql('select connection_id()')[0][0] != parent_id
        insert=BaseDocument.db_insert
        def ghi_nhan(doc, *args, **kwargs):
            result=insert(doc, *args, **kwargs)
            # Ghi nhận cả Contact, DocShare, Notification Settings, Permission
            # Log... do hook tạo, ngay sau insert trước khi hook tiếp theo lỗi.
            if not doc.meta.istable:
                nen._DA_TAO.append((doc.doctype,doc.name))
            return result
        def lich():
            x = frappe.db.sql('select max(the_he) from `tabVagabond Lan Quyen` where khoa_bam like %s', (tag+'%',))
            return int(x[0][0]) if x and x[0][0] is not None else None
        with patch.object(h,'SINGLE',single), patch.object(h,'_the_he_lich_su',lich), \
                patch.object(frappe.db,'set_single_value',single_rieng(single)), \
                patch.object(b1_fixture,'_bo_phan_rieng',bo_phan_khong_doi_cay), \
                patch.object(BaseDocument,'db_insert',ghi_nhan), \
                patch.object(nen.clt,'ten_gia',lambda dt:dt+' ~'+tag):
            try:
                with _the_gioi() as g, nen.singles_rieng('Vagabond Settings'):
                    frappe.set_user('Administrator')
                    u=frappe.get_doc('User',g['nv']);role=nd.GOI_THEO_KEY['bep']['vai'][0]
                    u.set('roles',[r for r in u.roles if r.role!=role]);u.save(ignore_permissions=True)
                    frappe.clear_cache(user=g['nv']);assert role in frappe.get_roles(g['nv'])
                    # Role Profile.on_update trước bật vẫn đưa vai trở lại.
                    frappe.db.delete('Has Role',{'parent':g['nv'],'parenttype':'User','role':role})
                    rp=frappe.get_doc('Role Profile',u.role_profiles[0].role_profile)
                    _luu_mau(rp)
                    frappe.clear_cache(user=g['nv']);assert role in frappe.get_roles(g['nv'])
                    rp.set('roles',[r for r in rp.roles if r.role!=role]);_luu_mau(rp)
                    with patch.object(vc,'BANG_VAI',[{'vai':role,'ho_so':rp.name,'them_san':[]}]):vc.dung()
                    frappe.clear_cache(user=g['nv']);assert role in frappe.get_roles(g['nv'])
                    if not frappe.db.exists('Role','Sales User'):
                        frappe.get_doc({'doctype':'Role','role_name':'Sales User','desk_access':1}).insert(ignore_permissions=True)
                        nen._DA_TAO.append(('Role','Sales User'))
                    frappe.get_doc('User',g['kt']).add_roles('Sales User')
                    frappe.set_user(g['gd'])
                    before = _vai_toan_bo()
                    b.soan_de_xuat(ban=0)
                    # Ghi bằng dịch vụ, chỉ ô trong đợt; người soạn có vai bảo vệ.
                    p=b.xem()
                    b.luu_bo_phan(g['bp'], 'nhan_vien', ['CRMCD'], p['phien_ban'])
                    b.luu_nguoi(g['kt'],[],[{'ma_o':'CRMNHOM','cach':'Bớt','ly_do':'Ca thử thu quyền'}],b.xem()['phien_ban'])
                    frappe.db.commit()
                    def run(fn, *args, **kw):
                        ans=fn(*args, **kw);frappe.db.commit()
                        assert _vai_toan_bo()==before
                        return ans
                    p=h.xem_truoc()
                    a=run(h.ap_dung,p['phien_ban'],p['the_he'],p['ma_xem'],tag+'-apply')
                    assert run(h.ap_dung,p['phien_ban'],p['the_he'],p['ma_xem'],tag+'-apply')==a
                    _chan(lambda:h.ap_dung(p['phien_ban'],p['the_he'],p['ma_xem'],tag+'-stale'))
                    frappe.db.rollback()
                    frappe.set_user(g['nv']);h._xoa_nho()
                    assert crm.ds_chien_dich(tim=tag)['ds']==[]  # Chỉ tìm mã ngẫu nhiên của ca.
                    frappe.set_user(g['kt']);h._xoa_nho()
                    assert 'Sales User' in frappe.get_roles(g['kt'])
                    _chan(lambda:crm.nhom_khach())
                    assert v.kiem_doc_o('KH',lambda:'cũ')=='cũ'
                    frappe.set_user('Administrator')
                    fresh=_user(tag,'moi',[])
                    # Người mới mời có hồ sơ và bộ phận nhưng chưa có vai: khung để là tài khoản
                    # web, vẫn thuộc danh sách quản lý nhờ hồ sơ người mới.
                    moi=frappe.new_doc(hs.DT);moi.name='KT-B3a-'+tag
                    moi.nguoi_dung,moi.bo_phan,moi.trang_thai=fresh,g['bp'],hs.CHUA_GUI
                    moi.db_insert()
                    g['ids'].append(fresh)
                    frappe.db.commit();h._xoa_nho()
                    frappe.set_user(fresh)
                    assert v.duoc_vao('CRMCD') is None
                    assert v.kiem_doc_o('CRMCD',lambda:'cũ')=='cũ'
                    frappe.set_user(g['gd']);before=_vai_toan_bo()
                    assert h.trang_thai()['chua_co_trong_ban']==1
                    assert h.trang_thai()['de_xuat_da_doi']
                    _chan(lambda:frappe.get_doc(h.DT,a['lan']).save())
                    from frappe import client
                    frappe.is_whitelisted(client.set_value)
                    _chan(lambda:client.set_value(h.DT,a['lan'],'ly_do','Không được sửa'))
                    frappe.db.rollback()
                    p=h.xem_truoc('Tắt');run(h.tat,p['phien_ban'],p['the_he'],p['ma_xem'],tag+'-off')
                    assert h.da_ngung_cap_bu() and v.doc_chinh_sach_hieu_luc() is None
                    p=h.xem_truoc('Quay lại',a['lan'])
                    run(h.quay_lai,a['lan'],p['phien_ban'],p['the_he'],p['ma_xem'],tag+'-back')
                    assert not v.duoc_vao('CRMNHOM',g['kt'])
                    assert v.duoc_vao('CRMCD',g['nv'])
                    # Hai DB cùng một mã xem; khóa B1 riêng vẫn là khóa dịch vụ thật.
                    p=h.xem_truoc();frappe.db.commit();pv=h._xem();frappe.db.commit();print('DO ma main',p['ma_xem']==pv['ma_xem'],flush=True)
                    barrier=Barrier(2)
                    def race(i):
                        with ket_noi(site,sites_path):
                            frappe.set_user(g['gd'])
                            # Mỗi kết nối dùng riêng adapter Single giả.
                            with patch.object(frappe.db,'set_single_value',single_rieng(single)), nen.singles_rieng(*singles):
                                connection=frappe.db.sql('select connection_id()')[0][0]
                                barrier.wait(timeout=20)
                                import time as _t, traceback as _tb
                                _goc=frappe.db.sql;_vet=[]
                                def _ghi(q,*aa,**kk):
                                    t0=_t.time();r=_goc(q,*aa,**kk);x=' '.join(str(q).split()).lower()
                                    if any(w in x for w in ('get_lock','release_lock','commit','rollback','start tr','tabsingles','lan quyen')) and 'savepoint' not in x:
                                        kq=str(r)[:160] if ('lock' in x or single in str(aa)) else ''
                                        ng=[f.name for f in _tb.extract_stack()[-9:-1]] if x.startswith(('commit','rollback')) else ''
                                        _vet.append((round(t0%1000,3),round(_t.time()%1000,3),x[:90],str(aa)[:90],kq,ng))
                                    return r
                                frappe.db.sql=_ghi
                                try:
                                    h.ap_dung(p['phien_ban'],p['the_he'],p['ma_xem'],tag+'-race-'+str(i))
                                    frappe.db.commit()
                                    print('DO THANG',i,connection,p['the_he'],flush=True)
                                    for _v in _vet: print('DO',i,_v,flush=True)
                                    return True,connection
                                except frappe.ValidationError as error:
                                    assert 'Xem lại' in str(error)
                                    frappe.db.rollback()
                                    h._xoa_nho();q=h._xem()
                                    def lech(x,y,d=''):
                                        if type(x)!=type(y): return [(d,str(x)[:200],str(y)[:200])]
                                        if isinstance(x,dict): return sum([lech(x.get(k),y.get(k),d+'/'+str(k)) for k in sorted(set(x)|set(y))],[])
                                        if isinstance(x,list) and len(x)==len(y): return sum([lech(m,n,d+'/%d'%i) for i,(m,n) in enumerate(zip(x,y))],[])
                                        return [] if x==y else [(d,str(x)[:300],str(y)[:300])]
                                    print('DO',i,str(error),lech(pv,q)[:25],flush=True)
                                    return False,connection
                    with ThreadPoolExecutor(max_workers=2) as pool:
                        results=list(pool.map(race,[1,2]))
                        assert sorted(x[0] for x in results)==[False,True]
                        assert len({x[1] for x in results})==2
                    frappe.db.rollback()  # Bỏ read view trước hai kết nối vừa commit.
                    assert _vai_toan_bo()==before
                    # Không trải lại profile sau bật, cả User.save và Role Profile.save.
                    frappe.set_user('Administrator');h._xoa_nho()
                    u=frappe.get_doc('User',g['nv']);profile=u.role_profiles[0].role_profile
                    role=nd.GOI_THEO_KEY['bep']['vai'][0]
                    u.set('roles',[r for r in u.roles if r.role!=role]);u.save();frappe.db.commit()
                    u.reload();u.save()
                    rp=frappe.get_doc('Role Profile',profile);_luu_mau(rp)
                    frappe.clear_cache(user=g['nv']);assert role not in frappe.get_roles(g['nv'])
                    rp.set('roles',[r for r in rp.roles if r.role!=role]);_luu_mau(rp)
                    with patch.object(vc,'BANG_VAI',[{'vai':role,'ho_so':profile,'them_san':[]}]):vc.dung()
                    frappe.db.commit();frappe.clear_cache(user=g['nv'])
                    assert role not in frappe.get_roles(g['nv'])
                    assert role not in {r.role for r in frappe.get_doc('Role Profile',profile).roles}
                    assert nd.xep_goi_nguoi_moi(fresh,g['bp'])[0]
                    frappe.db.commit()
                    saved=frappe.get_roles(fresh)
                    nd.xep_goi_nguoi_moi(fresh,g['bp']);frappe.db.commit();frappe.clear_cache(user=fresh)
                    assert set(saved)==set(frappe.get_roles(fresh))
            finally:
                frappe.db.rollback();frappe.set_user('Administrator')
                # Chỉ tên đã được fixture ghi nhận, kể cả khi ca nổ giữa chừng.
                users=[name for dt,name in nen._DA_TAO[dau:] if dt=='User']
                if users:
                    frappe.db.delete('User Permission',{'user':['in',users]})
                    frappe.db.delete('DefaultValue',{'parent':['in',users]})
                    frappe.db.sql('delete from `__Auth` where doctype=%s and name in %s',('User',tuple(users)))
                events=frappe.get_all(h.DT,filters={'khoa_bam':['like',tag+'%']},fields=['name','the_he','ban_dich'])
                for e in events:
                    frappe.cache.delete_value('vgb_b3a:%s:%s'%(e.the_he,e.name))
                    if e.ban_dich:frappe.cache.delete_value('vgb_b3a:%s:%s'%(e.the_he,e.ban_dich))
                    frappe.db.delete(h.DT,{'name':e.name})
                for dt in (single, *(dt+' ~'+tag for dt in singles)):
                    frappe.db.sql('delete from tabSingles where doctype=%s',(dt,))
                for dt,name in reversed(list(dict.fromkeys(nen._DA_TAO[dau:]))):
                    frappe.db.delete('Version',{'ref_doctype':dt,'docname':name})
                    for f in frappe.get_meta(dt).get_table_fields():
                        frappe.db.delete(f.options,{'parent':name,'parenttype':dt})
                    frappe.db.delete(dt,{'name':name})
                    frappe.clear_document_cache(dt,name)
                frappe.db.commit()
                # Kiểm bằng read view mới của kết nối đã commit, không dựa vào
                # savepoint cũ ở kết nối nen (nó có thể không thấy hàng còn sót).
                assert not frappe.db.sql('select value from tabSingles where doctype=%s',(single,))
                assert not frappe.db.exists(h.DT,{'khoa_bam':['like',tag+'%']})
                for dt,name in dict.fromkeys(nen._DA_TAO[dau:]):
                    assert not frappe.db.exists(dt,name), (dt,name)
                h._xoa_nho()


@ca('B3a giao dịch/cấp bù/hai kết nối: hai lượt liên tiếp sạch, chỉ dữ liệu giả')
def dich_vu():
    assert frappe.conf.get('vagabond_bench_thu')
    site,sites_path=frappe.local.site,frappe.local.sites_path
    parent_id=frappe.db.sql('select connection_id()')[0][0]
    # Không commit kết nối đang giữ savepoint của nen. Chủ repo duyệt kết nối riêng.
    with ThreadPoolExecutor(max_workers=1) as pool:
        for _ in range(2):pool.submit(_luot,site,sites_path,parent_id).result(timeout=180)
