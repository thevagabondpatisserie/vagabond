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
