"""B2a: gọi cửa thật bằng tài khoản fixture, không truy vấn dữ liệu nghiệp vụ thật."""
from contextlib import contextmanager
from unittest.mock import patch
import importlib
import frappe
from vagabond import quyen_vao as q
from vagabond.khung.kiem_that.nen import ca, la, dung
from vagabond.khung.kiem_that.thu_quyen_bo_phan_1128 import _the_gioi, _vai_toan_bo


@contextmanager
def chinh_sach_thu(cs):
    with patch.object(q, 'doc_chinh_sach_hieu_luc', return_value=cs):
        yield


CUA = {'HOMNAY': [('co_hoi', 'hom_nay')],
 'CRMGOI': [('crm', 'ds_goi_cua_toi'), ('crm', 'ho_so_goi')],
 'CRMNHOM': [('crm', 'nhom_khach'), ('crm', 'ds_khach_loc'), ('crm', 'ho_so_nhom')],
 'CRMDY': [('crm', 'so_dong_y'), ('crm', 'ho_so_dong_y')],
 'CRMCD': [('crm', 'ds_chien_dich'), ('crm', 'doc_chien_dich'), ('crm', 'bo_loc_cho_chien_dich')],
 'CRMHQ': [('crm', 'ds_chien_dich_hieu_qua'), ('crm', 'hieu_qua_chien_dich')],
 'CRMZL': [('zalo_kich_ban', 'ds_kich_ban'), ('zalo_kich_ban', 'ds_tin'), ('crm', 'ho_so_tin')],
 'MAUZL': [('mau_zalo', 'ds'), ('mau_zalo', 'xem'), ('mau_zalo', 'doc_ban')],
 'QCMETA': [('quang_cao_meta', 'tong_quan'),
            ('quang_cao_meta', 'chi_tiet_ngay'),
            ('quang_cao_meta_gio', 'tong_hop')],
 'GRABLAI': [('grab_lai', 'lai_grab'), ('grab_qc', 'ds_nhap')],
 'GIAMGIA': [('giam_gia_app', 'de_xuat'), ('giam_gia_app', 'danh_sach'), ('giam_gia_app', 'chi_tiet')],
 'MONDK': [('goi_y_mua', 'man_hinh'),
           ('goi_y_mua', 'danh_muc'),
           ('goi_y_mua', 'duoi_muc_giu'),
           ('goi_y_mua', 'bao_cao_goi_y')]}


@ca('B2a bench 12 ô: gọi trực tiếp cửa whitelist bị thu, không thay vai/profile')
def cac_cua():
    with _the_gioi() as w:
        truoc = _vai_toan_bo()
        cu = frappe.session.user
        try:
            frappe.set_user(w['nv'])
            cs = {'phien_ban':1, 'nguoi':{w['nv']:{'vai':[], 'bo_phan':w['bp'], 'cap':'nhan_vien', 'hien_nay':[]}}, 'dong':[]}
            la('đủ mọi ô được khai hỗ trợ', set(CUA), set(q.O_THU_DUOC))
            with chinh_sach_thu(cs):
                for ma, ds in CUA.items():
                    for mod, name in ds:
                        args = {'ngay':'2026-12-28'} if name == 'chi_tiet_ngay' else {}
                        fn = getattr(importlib.import_module('vagabond.'+mod), name)
                        frappe.is_whitelisted(fn)
                        try:
                            frappe.call(fn, **args)
                        except frappe.PermissionError as e:
                            dung('đúng lời báo '+ma+'.'+name, 'Bạn chưa được vào mục này.' in str(e))
                            frappe.clear_messages()
                        else:
                            raise AssertionError('Bỏ lọt '+ma+'.'+name)
                        la('vai/profile giữ nguyên '+ma+'.'+name, _vai_toan_bo(), truoc)
            la('không để chính sách thử tồn tại', q.doc_chinh_sach_hieu_luc(), None)
        finally:
            frappe.set_user(cu)


@ca('B2a bench thêm Chiến dịch chỉ đọc, không cấp lập hoặc duyệt')
def them_chien_dich():
    from vagabond import crm
    from vagabond.khung.kiem_that import nen
    with _the_gioi() as w, nen.singles_rieng('Vagabond Settings'):
        doc = frappe.get_doc({'doctype':crm.DT_CD, 'ten':'Chiến dịch B2a thử', 'trang_thai':'Đang chạy', 'loc':'{}'}).insert(ignore_permissions=True)
        nen._DA_TAO.append((doc.doctype,doc.name))
        truoc = _vai_toan_bo()
        cu = frappe.session.user
        try:
            frappe.set_user(w['nv'])
            frappe.clear_cache(user=w['nv'])
            cs = {'phien_ban':1,'nguoi':{w['nv']:{'vai':list(frappe.get_roles()),'bo_phan':w['bp'],'cap':'nhan_vien','hien_nay':[]}},'dong':[{'bo_phan':w['bp'],'cap':'nhan_vien','ma_o':'CRMCD'}]}
            with chinh_sach_thu(cs):
                r = crm.doc_chien_dich(doc.name)
                la('đọc đúng chiến dịch giả', r['name'], doc.name)
                la('không có cờ lập', r['duoc_lap'], 0)
                la('không có cờ duyệt', r['duoc_duyet'], 0)
                for fn,args,chu in [(crm.luu_chien_dich,{'dat':{'ten':'Không được tạo'}},'lập chiến dịch'),(crm.duyet_kich_ban,{'name':doc.name},'duyệt kịch bản')]:
                    try: fn(**args)
                    except frappe.ValidationError as e: dung('đúng cửa thao tác', chu in str(e))
                    else: raise AssertionError('Thêm ô đã mở ghi')
            la('vai/profile không thay đổi', _vai_toan_bo(), truoc)
        finally:
            frappe.set_user(cu)


def _them(dt, **fields):
    from vagabond.khung.kiem_that import nen
    doc = frappe.get_doc(dict(doctype=dt, **fields)).insert(ignore_permissions=True)
    nen._DA_TAO.append((dt, doc.name))
    return doc


def _policy(w, *ma):
    return {'phien_ban':1, 'nguoi':{w['nv']:{'vai':list(frappe.get_roles(w['nv'])),
            'bo_phan':w['bp'], 'cap':'nhan_vien','hien_nay':[]}},
            'dong':[{'bo_phan':w['bp'],'cap':'nhan_vien','ma_o':m} for m in ma]}


def _goi(fn, **args):
    """Dispatcher giữ whitelist thật, đo bất biến sau cả lời gọi lỗi."""
    truoc = _vai_toan_bo()
    frappe.is_whitelisted(fn)
    try:
        return frappe.call(fn, **args)
    finally:
        la('không ghi vai/profile: '+fn.__name__, _vai_toan_bo(), truoc)


def _chan_doc(fn, **args):
    try:
        _goi(fn, **args)
    except frappe.PermissionError:
        frappe.clear_messages()
    else:
        raise AssertionError('Phải từ chối '+fn.__name__)


@ca('B2a bench hồ sơ hẹp: dòng thật, khách thật của ca; không mượn cuộc gọi người khác')
def ho_so_hep():
    from vagabond import crm, zalo_kich_ban as z
    from vagabond.khung.kiem_that import nen
    from vagabond.khung.kiem_that.thu_crm_614 import _khach
    with _the_gioi() as w, nen.singles_rieng('Vagabond Settings'):
        kh = _khach(1131)
        crm._ho_so(kh, tao=True)
        nen._DA_TAO.append((crm.DT_HO_SO,kh))
        cd = _them(crm.DT_CD, ten='B2a gọi thử '+frappe.generate_hash(length=10), trang_thai='Đang chạy', loc='{}')
        goi = _them(crm.DT_CD_KHACH, chien_dich=cd.name, khach=kh, sales=w['nv'], nhanh='Nhận')
        khac = _them(crm.DT_CD_KHACH, chien_dich=cd.name, khach=kh, sales=w['kt'], nhanh='Nhận')
        so = _them(crm.DT_NHAT_KY, khach=kh, kenh='Gọi điện', trang_thai='Đồng ý', noi_ghi='Hồ sơ khách')
        kb = _them(z.DT_KB, ma='b2a-thu-'+frappe.generate_hash(length=10), bat=0)
        tin = _them('Vagabond Tin Zalo Khach', kich_ban=kb.name, khach=kh, khoa='b2a-'+frappe.generate_hash(length=20))
        cu = frappe.session.user
        try:
            frappe.set_user(w['nv'])
            with chinh_sach_thu(_policy(w, 'CRMGOI','CRMNHOM','CRMDY','CRMZL')):
                r = _goi(crm.ho_so_goi, dong=goi.name)
                dung('hồ sơ có nhật ký và nhóm', 'lien_he' in r and 'nhom' in r)
                _chan_doc(crm.ho_so_goi, dong=khac.name)
                r2 = _goi(crm.ho_so_nhom, khach=kh, loc={'nhom':['Chưa mua']})
                la('cùng hồ sơ',r2['nhom'],r['nhom'])
                _chan_doc(crm.ho_so_nhom, khach=kh, loc={'nhom':['Trung thành']})
                for fn,dong in [(crm.ho_so_dong_y,so.name),(crm.ho_so_tin,tin.name)]:
                    la('khách lấy từ dòng thật',_goi(fn,dong=dong)['nhom'],r['nhom'])
                    _chan_doc(fn,dong='B2A-KHONG-CO-'+frappe.generate_hash(length=12))
                # Vai Bếp không vào cửa CRM cũ; quyền hẹp không nới cửa dùng chung.
                try: _goi(crm.ho_so_crm, khach=kh)
                except frappe.ValidationError: frappe.clear_messages()
                else: raise AssertionError('Cửa dùng chung bị mở theo ô')
        finally:
            frappe.set_user(cu)


@ca('B2a bench Hiệu quả không lấy nháp; MAUZL đọc bản có sẵn, không mở quyền Desk')
def doc_va_desk():
    from vagabond import crm, mau_zalo as m
    from vagabond.khung.kiem_that import nen
    from frappe import client
    with _the_gioi() as w, nen.singles_rieng('Vagabond Settings'):
        tag = 'B2a-'+frappe.generate_hash(length=18)
        cd = _them(crm.DT_CD, ten=tag, trang_thai='Nháp', loc='{}')
        chot = _them(crm.DT_CD, ten=tag+' đã chốt', trang_thai='Đang chạy', ngay_chot=frappe.utils.now_datetime(), loc='{}')
        ban = _them(m.DT, ten_mau=tag, noi_dung='{"ten_mau":"Mẫu thử B2a","doan":["Nội dung thử"]}')
        cu = frappe.session.user
        try:
            frappe.set_user(w['nv'])
            # Chỉ đọc đúng tài liệu giả; DocPerm trước/sau phải như nhau.
            def desk():
                ra = []
                for fn,args in [(client.get,{'doctype':crm.DT_CD,'name':cd.name}),
                                (client.get_list,{'doctype':crm.DT_CD,'filters':{'name':cd.name},'fields':['name']})]:
                    try:
                        value = _goi(fn,**args)
                        ra.append(('ok',frappe.as_json(value)))
                    except frappe.PermissionError:
                        frappe.clear_messages(); ra.append(('tu_choi',))
                return ra
            truoc = desk()
            with chinh_sach_thu(_policy(w,'CRMHQ','MAUZL')):
                k = _goi(crm.ds_chien_dich_hieu_qua,tim=tag,da_chot=0)
                la('chỉ chiến dịch đã chốt', [r.name for r in k['ds']], [chot.name])
                _chan_doc(crm.doc_chien_dich,name=cd.name)
                _chan_doc(crm.nhom_khach)
                d = _goi(m.doc_ban,name=ban.name)
                la('đọc đúng bản thử',d['ban']['name'],ban.name)
                la('chỉ đọc bản',d['sua'],0)
                try: _goi(m.luu_ban,name=ban.name,mau={})
                except frappe.ValidationError: frappe.clear_messages()
                else: raise AssertionError('Quyền xem mẫu mở sửa')
                la('DocPerm không mở theo ô',desk(),truoc)
        finally:
            frappe.set_user(cu)
