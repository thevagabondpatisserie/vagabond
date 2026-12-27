"""#243: hai cửa phát hành phải thật sự gửi hai SI độc lập tới HTTP giả.

Chỉ bench riêng. Chạy trọn Python và Server Script execute_method/safe_exec,
không thay helper tính tiền. Khóa mọi HTTP requests còn lại và hoàn nguyên
DB/callback bằng khung cách ly. Kịch bản nạp Pancake cũng thực thi thật.
"""
import json
from unittest.mock import patch

import frappe
import requests
from frappe.utils.password import set_encrypted_password
from vagabond import ban_hang, minvoice_kich_ban as kich_ban
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.thu_cua_thue_243 import _nen, _mon
from vagabond.thue_vnd import doc_dong


def _bang(nhan, duoc, mong):
    if duoc != mong:
        raise AssertionError('%s: %r != %r' % (nhan, duoc, mong))


def _hoa_don(don_vgb=False):
    ct, tk, mau = _nen()
    # v1122: đơn mã VGB nằm trong ERP. Mã giả năm 99, không trùng đơn thật.
    ma = 'VGB9912E%06d' % (int(frappe.generate_hash(length=8), 16) % 1000000) if don_vgb else 'KT243-' + frappe.generate_hash(length=12)
    hd = frappe.get_doc(dict(doctype='Sales Invoice', company=ct, currency='VND', conversion_rate=1,
        customer=frappe.db.get_value('Customer', {'disabled':0,'is_internal_customer':0}, 'name'),
        custom_nguon='Pancake', custom_pancake_display_id=ma, custom_pancake_id=ma,
        vgb_pt_thanh_toan='Chuyển khoản', taxes_and_charges=mau.name,
        apply_discount_on='Grand Total', discount_amount=777,
        # Đơn VGB không còn kịch bản nạp điền người mua: đồng bộ đơn và cửa ghi sổ (ban_hang) điền sẵn tên này.
        vgb_xhd_ten=ban_hang.XHD_MAC_DINH if don_vgb else '',
        items=[dict(item_code=_mon(tk,8),qty=1,rate=150000),
               dict(item_code=_mon(tk,10),qty=1,rate=70000)]))
    hd.flags.ignore_permissions = True
    hd.insert(ignore_permissions=True)
    nen._DA_TAO.append((hd.doctype, hd.name))
    hd.submit()
    hd.reload()
    _bang('gross sau giảm', hd.grand_total, 219223)
    return hd


CONG_TY = dict(company_tax_id='0312345678', company_name='CÔNG TY TNHH KIỂM THỬ HAI BỐN BA',
    company_address='1 Đường Thử, Phường Thử, Thành phố Hồ Chí Minh', company_email='ketoan@kiemthu.invalid.vn')


def _don_xin_hoa_don(hd):
    """Đơn ERP có khối Xuất hoá đơn, lập SAU khi hoá đơn bán đã ghi sổ với người mua mặc định."""
    don = frappe.get_doc(dict(doctype='Vagabond So Don', du_lieu=json.dumps(dict(status=3, items=[],
        invoice_info_list=[dict(invoice_type='company', is_requested=True, invoice_detail=CONG_TY)]))))
    don.flags.qua_cua_don = True
    don.insert(ignore_permissions=True, ignore_links=True, ignore_mandatory=True, set_name=hd.custom_pancake_id)


def _nguoi_mua_cong_ty(hd, goi):
    dd = goi['data'][0]
    for cot, mong in (('inv_buyerLegalName', CONG_TY['company_name']), ('inv_buyerDisplayName', ''),
                      ('inv_buyerTaxCode', CONG_TY['company_tax_id']), ('inv_buyerEmail', CONG_TY['company_email'])):
        _bang('người mua ' + cot, dd[cot], mong)
    _bang('có địa chỉ người mua', '1 Đường Thử' in dd['inv_buyerAddressLine'], True)
    hd.reload()
    _bang('tên lưu trên hoá đơn', hd.vgb_xhd_ten, CONG_TY['company_name'])
    _bang('mã số thuế lưu trên hoá đơn', hd.vgb_xhd_mst, CONG_TY['company_tax_id'])


def _cau_hinh():
    for dt, vals in (
        ('Vagabond Settings', dict(minvoice_host='https://minvoice.invalid', minvoice_username='kiem',
          minvoice_series='1C26TAA', pancake_shop_id='kiem243', tu_xuat_hddt=0)),
        ('MInvoice Phat Hanh Settings', dict(api2_base='https://minvoice.invalid', api2_username='kiem',
          ky_hieu='1C26TAA', thue_suat=8, ma_hang_gop='', nguon='Pancake'))):
        for k,v in vals.items():
            frappe.db.set_single_value(dt,k,v)
        frappe.clear_document_cache(dt,dt)
    for dt, field in (('Vagabond Settings','minvoice_password'),
                      ('Vagabond Settings','pancake_api_key'),
                      ('MInvoice Phat Hanh Settings','api2_password')):
        set_encrypted_password(dt,dt,'mat-khau-gia',field)
    # Lưu Single theo cửa Document như cấu hình ở Desk, rồi đọc lại cả
    # trường thường và mật khẩu. Không đợi script nuốt mất lỗi nền.
    st = frappe.get_doc('MInvoice Phat Hanh Settings')
    st.api2_base = 'https://minvoice.invalid'
    st.api2_username = 'kiem'
    st.api2_password = 'mat-khau-gia'
    st.save(ignore_permissions=True)
    st = frappe.get_doc('MInvoice Phat Hanh Settings')
    _bang('base phát hành đọc lại', st.api2_base, 'https://minvoice.invalid')
    _bang('user phát hành đọc lại', st.api2_username, 'kiem')
    _bang('mật khẩu giả đọc lại', bool(st.get_password('api2_password', raise_exception=False)), True)
    for ten, loai, _cu, _sua in kich_ban.BO:
        ma = frappe.db.get_value('Server Script',ten,'script')
        _bang('script đã migrate '+loai, ma, kich_ban.ban_moi(loai))


def _doi_chieu(hd, goi):
    hd.reload()
    dd = goi['data'][0]
    ds = [d for nhom in dd['details'] for d in nhom['data']]
    da_luu = doc_dong(hd)
    _bang('số dòng',len(ds),len(hd.items))
    for i,(gui,luu,it) in enumerate(zip(ds,da_luu,hd.items),1):
        _bang('mã dòng %s'%i,gui['inv_itemCode'],it.item_code)
        _bang('qty dòng %s'%i,gui['inv_quantity'],it.qty)
        for khoa, cot in (('net','inv_TotalAmountWithoutVat'),('vat','inv_vatAmount'),('gross','inv_TotalAmount')):
            _bang('%s dòng %s'%(khoa,i),gui[cot],luu[khoa])
        _bang('thuế suất dòng %s'%i,gui['ma_thue'],luu['rate'])
    for cot,gia in (('inv_TotalAmountWithoutVat',hd.net_total),
                    ('inv_vatAmount',hd.total_taxes_and_charges),('inv_TotalAmount',hd.grand_total)):
        _bang(cot,dd[cot],gia)
    _bang('khóa theo SI',dd['key_api'],hd.name)
    return dict(phieu=hd.name, net=hd.net_total, vat=hd.total_taxes_and_charges,
                gross=hd.grand_total, dong=da_luu)


def chay():
    if not frappe.conf.get('vagabond_bench_thu'):
        raise RuntimeError('Chỉ chạy kiem_minvoice_243 trên bench riêng vagabond_bench_thu=1.')
    form_cu = getattr(frappe.local,'form_dict',None)
    dap_cu = getattr(frappe.local,'response',None)
    gui, nap = [], []

    def chan(*a,**kw):
        raise AssertionError('HTTP ngoài stub bị chặn trong bench #243')

    def post(url,data=None,**kw):
        if url == 'https://minvoice.invalid/api/Account/Login':
            return dict(ok=True,code='00',token='token-gia')
        if url == 'https://minvoice.invalid/api/InvoiceApi78/Save':
            goi = kw.get('json') if 'json' in kw else json.loads(data)
            gui.append(goi)
            return dict(ok=True,code='00',data=dict(inv_invoiceAuth_id='KT243-'+str(len(gui)),inv_invoiceNumber=str(len(gui))))
        return chan()

    class PhanHoi:
        def __init__(self,than): self.than=than
        def json(self): return self.than
        def raise_for_status(self): pass

    def post_python(url,**kw): return PhanHoi(post(url,**kw))

    def get(url,**kw):
        dau='https://pos.pages.fm/api/v1/shops/kiem243/orders/'
        if url.startswith(dau):
            ma=url[len(dau):]
            nap.append(ma)
            return dict(success=True,data=dict(id=ma,display_id=ma,
                note_print='Tên khách: Khách kiểm thử 243'))
        return chan()

    def script(ten,phieu):
        frappe.local.form_dict=frappe._dict(phieu=phieu,che_do='day',khong_commit=1)
        frappe.local.response=frappe._dict(docs=[])
        frappe.get_doc('Server Script',ten).execute_method()
        return dict(frappe.local.response.get('message') or {})

    kq=[]
    try:
        with patch.object(requests.sessions.Session,'request',chan), \
             patch.object(ban_hang.requests,'post',post_python), \
             nen.gia_http(get=get,post=post), nen._cach_ly():
            diem='minvoice243_'+frappe.generate_hash(length=8)
            frappe.db.savepoint(diem)
            try:
                _cau_hinh()
                # Mỗi cửa có SI riêng: ID từ cửa trước không được làm cửa sau bỏ qua.
                for cua in ('tay_python','rai_server_script','vgb_tay_python','vgb_rai_server_script',
                            'vgb_congty_tay_python','vgb_congty_rai_server_script'):
                    vgb=cua.startswith('vgb_')
                    hd=_hoa_don(vgb)
                    cong_ty='congty' in cua
                    if cong_ty:
                        _don_xin_hoa_don(hd)
                    truoc_gui=len(gui); truoc_nap=len(nap)
                    # Chỉ mở cờ sau khi toàn bộ HTTP đã bị thay bằng stub.
                    # Không sửa guard production để làm cho ca kiểm xanh.
                    frappe.flags.vagabond_kiem_that=False
                    try:
                        if cua.endswith('tay_python'):
                            ra=script(kich_ban.TEN_NAP,hd.name)
                            _bang('nạp không lỗi',ra.get('loi') or [],[])
                            hd.reload()
                            _bang('nạp đúng khách',hd.vgb_xhd_ten or '',
                                ban_hang.XHD_MAC_DINH if vgb else 'Khách kiểm thử 243')
                            ban_hang.xuat_hoa_don_dien_tu(hd.name)
                        else:
                            ra=script(kich_ban.TEN_PHAT_HANH,hd.name)
                            if ra.get('loi'):
                                raise AssertionError('Server Script phát hành: ' + json.dumps(ra, ensure_ascii=False, default=str))
                            _bang('script tạo 1',ra.get('tao_ok'),1)
                    finally:
                        frappe.flags.vagabond_kiem_that=True
                    _bang('cửa gửi đúng một payload',len(gui)-truoc_gui,1)
                    _bang('nạp đúng SI riêng',nap[truoc_nap:],[] if vgb else [hd.custom_pancake_id])
                    dong=_doi_chieu(hd,gui[-1]); dong['cua']=cua
                    if cong_ty:
                        _nguoi_mua_cong_ty(hd,gui[-1])
                    _bang('ID ghi xuống DB',bool(hd.get('custom_hddt_id') or hd.get('custom_minvoice_id')),True)
                    _bang('cờ đối chiếu đã gỡ',int(hd.get('vgb_hddt_cho_doi_chieu') or 0),0)
                    kq.append(dong)
                _bang('sáu SI độc lập',len({x['phieu'] for x in kq}),6)
            finally:
                frappe.db.rollback(save_point=diem)
        for d in kq:
            _bang('SI thử đã hoàn nguyên',bool(frappe.db.exists('Sales Invoice',d['phieu'])),False)
        return dict(dat=True,cac_cua=kq,so_goi=len(gui),nap_pancake=len(nap),http_that=0)
    finally:
        frappe.local.form_dict=form_cu
        frappe.local.response=dap_cu
