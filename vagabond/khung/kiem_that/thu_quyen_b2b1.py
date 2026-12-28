"""B2b.1: chính sách chỉ trong luồng ca, không ghi dấu, không commit."""
import importlib
import json
from copy import deepcopy
from contextlib import contextmanager
from pathlib import Path
from unittest.mock import patch
import frappe
from vagabond import quyen_vao as q
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.thu_quyen_bo_phan_1128 import _the_gioi, _vai_toan_bo

CUA = json.loads((Path(__file__).parents[1]/'kiem_thu/cua_doc_b2b1.json').read_text())['cua']


@contextmanager
def _nguoi_thu():
    old=frappe.session.user
    frappe.set_user('Administrator')  # Employee.on_update tạo User Permission bằng phiên này.
    try:
        with _the_gioi() as w:
            frappe.set_user(w['khac'])  # Tài khoản web thật, không nhận vai từ Employee.
            yield w
    finally:
        frappe.set_user(old)


@contextmanager
def _policy(w, allow=(), scope=None):
    user=w['khac']
    created=frappe.db.get_value('User',user,'creation')
    cs={'luoc_do':1,'phien_ban':2,'pham_vi':list(CUA if scope is None else scope),
        'nguoi':{user:{'creation':str(created),'bao_ve':False,'o':list(allow)}}}
    with patch.object(q,'doc_chinh_sach_hieu_luc',return_value=cs), patch.object(frappe.local,'_vgb_b3a_nguoi',{},create=True):
        yield


@nen.ca('B2b.1 bench 27 ô: mọi cửa whitelist bị thu, vai/profile không đổi')
def cac_cua():
    with _nguoi_thu() as w:
        before=_vai_toan_bo()
        with _policy(w):
            for cell,entries in CUA.items():
                for mod,name,args in entries:
                    fn=getattr(importlib.import_module('vagabond.'+mod),name)
                    frappe.is_whitelisted(fn)
                    try: frappe.call(fn,**args)
                    except frappe.PermissionError as e:
                        nen.la(cell+'.'+name,str(e),'Bạn chưa được vào mục này.')
                        frappe.clear_messages()
                    else: raise AssertionError('Lọt cửa '+cell+'.'+name)
        nen.la('Has Role và Role Profile không đổi',_vai_toan_bo(),before)


@nen.ca('B2b.1 bench thêm danh mục đọc được bản giả, không tạo và không đổi mã vượt cửa')
def danh_muc():
    from vagabond.khung import ds
    with _nguoi_thu() as w:
        frappe.set_user('Administrator')
        name='B2B1-'+frappe.generate_hash(length=10)
        doc=frappe.get_doc({'doctype':'UOM','uom_name':name,'must_be_whole_number':0}).insert(ignore_permissions=True)
        nen._DA_TAO.append(('UOM',doc.name))
        frappe.set_user(w['khac'])
        before=_vai_toan_bo()
        original=ds.lay_bang
        def own(ma):
            b=deepcopy(original(ma))
            b['dieu_kien']['name']=doc.name  # Chỉ đọc bản ghi của ca.
            return b
        with _policy(w,['DM:DMDVT']), patch.object(ds,'lay_bang',side_effect=own):
            got=ds.chay('DMDVT')
            nen.la('đúng mã danh mục',got['ma'],'DMDVT')
            nen.dung('có dữ liệu UOM giả',doc.name in json.dumps(got,default=str))
            nen.dung('không có nút tạo',not got['tao'])
            for fn,args in [(ds.chay,{'ma':'DMNH'}),(ds.tao_moi,{'ma':'DMDVT','gt':{'ten':'Không tạo'}})]:
                try: fn(**args)
                except (frappe.PermissionError,frappe.ValidationError): frappe.clear_messages()
                else: raise AssertionError('Mở ô hoặc quyền ghi khác')
        nen.la('vai/profile không đổi',_vai_toan_bo(),before)


@nen.ca('B2b.1 bench bản 12 ô cũ giữ nguyên cửa vai, thêm một báo cáo không lộ tổng')
def bao_cao_va_ban_cu():
    from vagabond import bao_cao as bc
    from vagabond.khung import ds
    with _nguoi_thu() as w:
        before=_vai_toan_bo()
        with _policy(w,scope=['CRMCD']):
            try: ds.chay('DMDVT')
            except frappe.ValidationError as e:
                nen.la('giữ nguyên lỗi vai cũ',str(e),ds.lay_bang('DMDVT')['loi_quyen']);frappe.clear_messages()
            else: raise AssertionError('Bản cũ đã cấp ô mới')
        with _policy(w,['BC:BC03']), patch.object(bc,'_hoa_don',return_value=[]), patch.object(bc,'_diem_ban',return_value=[]):
            nen.la('chạy thật báo cáo với nguồn hoá đơn rỗng của ca',bc.chay('BC03')['ma'],'BC03')
            for fn,args in [(bc.danh_sach,{}),(bc.chay,{'ma':'BC04'}),(bc.xuat_excel,{'ma':'BC04'})]:
                try: fn(**args)
                except frappe.PermissionError: frappe.clear_messages()
                else: raise AssertionError('Lộ dữ liệu báo cáo khác')
        nen.la('vai/profile không đổi',_vai_toan_bo(),before)


@nen.ca('B2b.1 bench đọc khoản 242 giả không mở lập, ghi sổ, chi, bỏ nháp; chứng từ và GL giữ nguyên')
def khong_mo_tien():
    from vagabond import chi_phi_242 as cp, chi_phi_meta as cm, ho_so_tt as hs
    with _nguoi_thu() as w:
        frappe.set_user('Administrator')
        doc=frappe.get_doc({'doctype':cp.DT,'company':nen.cong_ty(),
            'khoa':'B2B1-'+frappe.generate_hash(length=16),'nguon_loai':cp.NGUON_KHAC,
            'ngay':'2026-08-01','dien_giai':'Khoản thử quyền đọc','nguyen_gia':120000,
            'da_phan_bo_truoc':0}).insert(ignore_permissions=True)
        nen._DA_TAO.append((cp.DT,doc.name))
        frappe.set_user(w['khac'])
        before=_vai_toan_bo()
        tables=['GL Entry','Journal Entry','Payment Entry','Purchase Invoice','Vagabond Ho So TT',cp.DT]
        counts={dt:frappe.db.count(dt) for dt in tables}
        with _policy(w,CUA), patch.object(cp,'_cty',return_value=nen.cong_ty()), patch.object(cm,'_cty',return_value=nen.cong_ty()):
            got=cp.chi_tiet(doc.name)  # Đọc tài liệu thật của ca, không mock lõi đọc.
            nen.la('đúng khoản của ca',got['name'],doc.name)
            nen.la('nguyên giá đọc được',got['nguyen_gia'],120000)
            nen.dung('không mở nút lập/ghi sổ',not got['duoc_lap'] and not got['duoc_ghi'])
            for fn,args in [(cp.khai,{'ten':doc.name}),(cp.ghi_so_thang,{'ky':'2026-08'}),
                            (hs.danh_dau_da_tra,{'name':'B2B1-KHONG-CO'}),(cm.lap,{'ky':'2026-08'}),(cm.bo_nhap,{'ky':'2026-08','ly_do':'Thử từ chối'})]:
                try:fn(**args)
                except (frappe.PermissionError,frappe.ValidationError) as e:
                    nen.dung('bị từ chối vì quyền '+fn.__name__,'quyền' in str(e))
                    frappe.clear_messages()
                else:raise AssertionError('Đã mở ghi '+fn.__name__)
        nen.la('số chứng từ và GL', {dt:frappe.db.count(dt) for dt in tables},counts)
        nen.la('vai/profile',_vai_toan_bo(),before)


@nen.ca('B2b.1b GVT đọc nguyên liệu giả thật, không mở lưu/chốt, GL và giá giữ nguyên')
def gia_von_tam_doc():
    from vagabond import gia_von_tam as g
    with _nguoi_thu() as w:
        frappe.set_user('Administrator')
        tag='B2B1B-'+frappe.generate_hash(length=10)
        group=frappe.get_doc({'doctype':'Item Group','item_group_name':tag,'parent_item_group':'All Item Groups'}).insert(ignore_permissions=True)
        nen._DA_TAO.append(('Item Group',group.name))
        uom=frappe.get_doc({'doctype':'UOM','uom_name':tag,'must_be_whole_number':0}).insert(ignore_permissions=True)
        nen._DA_TAO.append(('UOM',uom.name))
        item=frappe.get_doc({'doctype':'Item','item_code':tag,'item_name':'Nguyên liệu thử '+tag,
            'item_group':group.name,'stock_uom':uom.name,'is_stock_item':0}).insert(ignore_permissions=True)
        nen._DA_TAO.append(('Item',item.name))
        frappe.set_user(w['khac'])
        before=_vai_toan_bo()
        counts={dt:frappe.db.count(dt) for dt in ['GL Entry','Journal Entry','Item Price',g.DT_THU]}
        with _policy(w,['GVT']), patch.object(g,'pham_vi_nl',return_value=[group.name]):
            result=g.tim_nl(tag)
            nen.la('chỉ nguyên liệu của ca',[r['ma'] for r in result],[item.name])
            for fn,args in [(g.chot,{}),(g.luu_he_so,{'he_so':{}}),(g.luu_thu,{'phieu':{}}),(g.bo_thu,{'name':tag})]:
                try:fn(**args)
                except frappe.ValidationError as e:
                    nen.dung('từ chối vì quyền '+fn.__name__,'quyền' in str(e));frappe.clear_messages()
                else:raise AssertionError('Mở ghi '+fn.__name__)
        nen.la('GL, chứng từ và giá không đổi',{dt:frappe.db.count(dt) for dt in counts},counts)
        nen.la('vai/profile không đổi',_vai_toan_bo(),before)
