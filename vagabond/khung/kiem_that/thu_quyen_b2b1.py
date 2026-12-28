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


@nen.ca('B2b BGSI đọc bảng giả thật, không dựng bảng hay mở lưu giá; GL và vai giữ nguyên')
def bang_gia_si_doc():
    from vagabond import gia_si as g
    with _nguoi_thu() as w:
        frappe.set_user('Administrator')
        doc=frappe.get_doc({'doctype':g.DT_BANG,'ten':'B2B-BANG-'+frappe.generate_hash(length=10),'kieu':g.KIEU_MOT}).insert(ignore_permissions=True)
        nen._DA_TAO.append((g.DT_BANG,doc.name))
        frappe.set_user(w['khac'])
        before=_vai_toan_bo();counts={dt:frappe.db.count(dt) for dt in ['GL Entry','Journal Entry','Item Price',g.DT_BANG]}
        read=frappe.get_all
        def own(dt,*a,**kw):
            if dt==g.DT_BANG:kw['filters']={'name':doc.name}
            return read(dt,*a,**kw)
        with _policy(w,['BGSI']),patch.object(frappe,'get_all',side_effect=own),patch.object(g,'dam_bao',side_effect=AssertionError('ghi bù')):
            got=g.ds_bang();nen.la('đúng bảng giả',[r.name for r in got['rows']],[doc.name]);nen.la('không sửa',got['sua'],0)
            try:g.luu_bang(doc.name,[])
            except (frappe.PermissionError,frappe.ValidationError):frappe.clear_messages()
            else:raise AssertionError('mở lưu giá')
        nen.la('chứng từ, giá, bảng không đổi',{dt:frappe.db.count(dt) for dt in counts},counts)
        nen.la('vai không đổi',_vai_toan_bo(),before)


@nen.ca('B2b TS đọc lịch thật của tài sản giả, không đọc pháp nhân khác hoặc mở ghi')
def tai_san_doc():
    from vagabond import tai_san as ts
    with _nguoi_thu() as w:
        frappe.set_user('Administrator')
        tag='B2B-TS-'+frappe.generate_hash(length=16)
        def fixture(dt, suffix, **fields):
            # Dữ liệu đọc giả, không submit Asset hay chạy kế toán để dựng lịch.
            # SQL và quan hệ ba bảng chạy thật. Cả hai pháp nhân chỉ có trong ca.
            doc=frappe.get_doc(dict(doctype=dt,name=tag+suffix,owner=w['khac'],
                creation=frappe.utils.now_datetime(),modified=frappe.utils.now_datetime(),
                modified_by=w['khac'],**fields))
            doc.db_insert();nen._DA_TAO.append((dt,doc.name))
            return doc.name
        for i in (1,2):
            asset=fixture('Asset','-A'+str(i),docstatus=1,asset_name='Tài sản thử '+str(i),
                company=tag+'-CTY'+str(i),asset_category='Nhóm tài sản thử')
            schedule=fixture('Asset Depreciation Schedule','-S'+str(i),docstatus=1,asset=asset)
            fixture('Depreciation Schedule','-D'+str(i),docstatus=1,parent=schedule,
                parenttype='Asset Depreciation Schedule',parentfield='depreciation_schedule',idx=1,
                schedule_date='2026-08-01',depreciation_amount=12000*i,journal_entry=None)
        frappe.set_user(w['khac'])
        before=_vai_toan_bo();counts={dt:frappe.db.count(dt) for dt in
            ['GL Entry','Journal Entry','Asset','Asset Depreciation Schedule','Depreciation Schedule']}
        with _policy(w,['TS']),patch.object(ts,'_cty',return_value=tag+'-CTY1'):
            got=ts.xem_truoc_khau_hao('2026-08-31')
            nen.la('chỉ đọc tài sản đúng pháp nhân',[r['ma'] for r in got['rows']],[tag+'-A1'])
            nen.la('đúng số tiền lịch thật',got['tong'],12000)
            nen.la('không mở nút chạy',got['sua_duoc'],0)
            for fn,args in [(ts.chay_khau_hao,{}),(ts.ghi_so,{'ma':'B2B-TS-THU'}),(ts.cai_dat,{'that_su':1})]:
                try:fn(**args)
                except (frappe.PermissionError,frappe.ValidationError):frappe.clear_messages()
                else:raise AssertionError('mở ghi tài sản')
        nen.la('chứng từ và GL không đổi',{dt:frappe.db.count(dt) for dt in counts},counts)
        nen.la('vai không đổi',_vai_toan_bo(),before)


@nen.ca('B2b NCC đọc nhà cung cấp giả thật, tài khoản bị che, không gán hay sửa tài khoản')
def nha_cung_cap_doc():
    from vagabond import ncc
    with _nguoi_thu() as w:
        frappe.set_user('Administrator')
        tag='B2B-NCC-'+frappe.generate_hash(length=12)
        doc=frappe.get_doc(dict(doctype='Supplier',supplier_name=tag,supplier_type='Company')).insert(ignore_permissions=True)
        nen._DA_TAO.append(('Supplier',doc.name))
        frappe.set_user(w['khac'])
        counts={dt:frappe.db.count(dt) for dt in ['GL Entry','Journal Entry','Purchase Invoice','Bank Account','Item Supplier']}
        before=_vai_toan_bo()
        read=frappe.get_all
        def own(dt,*args,**kw):
            if dt=='Supplier':kw['filters']={'name':doc.name}
            elif dt=='Item':kw['filters']={'name':tag+'-KHONG-CO'}
            elif dt=='Item Supplier':kw['filters']={'supplier':doc.name}
            return read(dt,*args,**kw)
        with _policy(w,['NCC']),patch.object(ncc,'_cong_ty_doc',return_value=tag+'-CTY'),patch.object(ncc,'_tai_khoan',side_effect=AssertionError('đọc số tài khoản')),patch.object(frappe,'get_all',side_effect=own):
            nen.la('danh sách đúng nhà giả',[r['name'] for r in ncc.danh_sach()['rows']],[doc.name])
            nen.dung('Excel đọc được',bool(ncc.xuat_excel()['b64']))
            nen.la('mặt hàng chưa gán chỉ trong ca',ncc.mon_chua_gan()['rows'],[])
            got=ncc.chi_tiet(doc.name)
            nen.la('đọc đúng nhà giả',got['ncc']['ma'],doc.name)
            nen.la('không đọc tài khoản',got['tai_khoan'],{})
            for fn,args in [(ncc.gan,('NL-THU',doc.name)),(ncc.bo_gan,('NL-THU',doc.name)),(ncc.gan_hang_loat,([],)),(ncc.luu_tai_khoan,(doc.name,))]:
                try:fn(*args)
                except (frappe.ValidationError,frappe.PermissionError):frappe.clear_messages()
                else:raise AssertionError('Mở ghi '+fn.__name__)
        nen.la('chứng từ và GL không đổi',{dt:frappe.db.count(dt) for dt in counts},counts)
        nen.la('vai không đổi',_vai_toan_bo(),before)


@nen.ca('B2b GHDSI đọc hợp đồng và quan hệ File thật, không duyệt giá hay đổi GL')
def gia_hop_dong_doc():
    from vagabond import gia_si as g
    from frappe.core.doctype.file.file import File
    with _nguoi_thu() as w:
        frappe.set_user('Administrator')
        tag='B2B-GHD-'+frappe.generate_hash(length=12)
        # Dựng bản đọc bằng db_insert, không gọi nghiệp vụ duyệt/ghi giá.
        doc=frappe.get_doc(dict(doctype=g.DT_HD,name=tag,khach=tag+'-KH',mon=tag+'-MON',
            gia=100,gia_san=120,trang_thai=g.TT_CHO,tep='/private/files/'+tag+'.pdf'))
        doc.db_insert();nen._DA_TAO.append((g.DT_HD,doc.name))
        f=frappe.get_doc(dict(doctype='File',name=tag+'-F',file_name=tag+'.pdf',file_url=doc.tep,
            is_private=1,attached_to_doctype=g.DT_HD,attached_to_name=tag))
        f.db_insert();nen._DA_TAO.append(('File',f.name))
        frappe.set_user(w['khac'])
        counts={dt:frappe.db.count(dt) for dt in ['GL Entry','Journal Entry','Item Price',g.DT_HD,'File']}
        before=_vai_toan_bo()
        read=frappe.get_all
        def own(dt,*args,**kw):
            if dt==g.DT_HD:kw['filters']={'name':tag}
            return read(dt,*args,**kw)
        with _policy(w,['GHDSI']),patch.object(frappe,'get_all',side_effect=own),patch.object(File,'get_content',return_value=b'THU'):
            got=g.ds_hd();nen.la('đúng hợp đồng giả',[r.name for r in got['rows']],[tag]);nen.la('không duyệt',got['duyet'],0)
            g.tai_tep_hd(tag);nen.la('tải đúng nội dung giả',frappe.local.response.filecontent,b'THU')
            for fn,args in [(g.duyet_hd,(tag,)),(g.tra_lai_hd,(tag,)),(g.gui_gia_hd,(tag+'-KH',tag+'-MON',100))]:
                try:fn(*args)
                except (frappe.ValidationError,frappe.PermissionError):frappe.clear_messages()
                else:raise AssertionError('Mở ghi '+fn.__name__)
            frappe.set_user('Administrator')
            frappe.db.set_value('File',f.name,'attached_to_name',tag+'-KHAC')
            frappe.set_user(w['khac'])
            try:g.tai_tep_hd(tag)
            except frappe.PermissionError:frappe.clear_messages()
            else:raise AssertionError('Tải tệp hợp đồng khác')
        nen.la('chứng từ và GL không đổi',{dt:frappe.db.count(dt) for dt in counts},counts)
        nen.la('vai không đổi',_vai_toan_bo(),before)


@nen.ca('B2b SODU đọc phiếu nạp/hoàn giả thật, không lộ tài khoản và không đổi chứng từ/GL')
def so_du_khach_doc():
    from vagabond import tra_truoc_khach as t, hoan_coc as h
    with _nguoi_thu() as w:
        frappe.set_user('Administrator')
        tag='B2B-SODU-'+frappe.generate_hash(length=12)
        def fixture(dt,suffix,**fields):
            d=frappe.get_doc(dict(doctype=dt,name=tag+suffix,**fields));d.db_insert()
            nen._DA_TAO.append((dt,d.name));return d.name
        kh=fixture('Customer','-KH',customer_name='Khách thử')
        pe=fixture(t.PE,'-NAP',docstatus=0,company=tag,party_type='Customer',party=kh,payment_type='Receive',
            posting_date='2026-12-01',paid_amount=100,unallocated_amount=100,**{t.CO:1})
        hc=fixture(h.DT,'-HC',cong_ty=tag,khach=kh,ten_khach='Khách thử',so_tien=10,
            trang_thai=h.TT_CHO,so_tk='TK-GIA-THU',ly_do='tra_du')
        khac=fixture(h.DT,'-HC-KHAC',cong_ty=tag+'-KHAC',khach=kh,so_tien=20,trang_thai=h.TT_CHO)
        frappe.set_user(w['khac'])
        counts={dt:frappe.db.count(dt) for dt in ['GL Entry',t.PE,t.JE,h.DT]};before=_vai_toan_bo()
        with _policy(w,['SODU']),patch.object(t,'_cong_ty',return_value=tag):
            nen.la('danh sách đúng khách giả',[r['khach'] for r in t.ds()['khach']],[kh])
            got=t.so_khach(kh)
            nen.dung('có phiếu nạp thật',pe in [r['chung_tu'] for r in got['dong']])
            nen.la('chỉ hoàn đúng công ty',[r['name'] for r in got['hoan']],[hc])
            nen.la('che tài khoản',got['hoan'][0]['so_tk'],'')
            nen.la('hồ sơ hẹp',t.xem_hoan_coc(kh,hc)['name'],hc)
            try:t.xem_hoan_coc(kh,khac)
            except frappe.PermissionError:frappe.clear_messages()
            else:raise AssertionError('đọc khác công ty')
            for fn,args in [(t.tao_phieu_nap,(kh,100,'gd_thu_ho')),(t.ghi_so_phieu_nap,(t.PE,pe)),
                    (t.ap_dung,('HD-THU',kh)),(h.huy,(hc,)),(h.ghi_so,(hc,)),(h.do_tien_ra,(hc,)),
                    (h.noi_sao_ke,(hc,'GD-THU')),(h.luu_tk_gd,())]:
                try:fn(*args)
                except (frappe.ValidationError,frappe.PermissionError):frappe.clear_messages()
                else:raise AssertionError('Mở ghi '+fn.__name__)
        nen.la('chứng từ và GL không đổi',{dt:frappe.db.count(dt) for dt in counts},counts)
        nen.la('vai không đổi',_vai_toan_bo(),before)
