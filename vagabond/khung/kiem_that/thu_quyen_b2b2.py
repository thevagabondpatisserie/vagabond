"""B2b.2: chứng từ giả trong giao dịch thử; không commit."""
from unittest.mock import patch
import frappe
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.thu_quyen_b2b1 import (
    _nguoi_thu, _policy, _chi_mua_fixture, _chi_mua_dem, _chi_mua_chan,
    _chi_mua_doc_rieng,
)


def _can_cot(dt, *fields):
    """Không bỏ điều kiện lọc/SQL để ca xanh khi bench thiếu cấu trúc.

    Khác với cột hiển thị, những cột này quyết định tập chứng từ. Thiếu
    cấu trúc thì ca phải đỏ rõ tên cột, trước khi tạo chứng từ thử.
    """
    thieu = [f for f in fields if not frappe.db.has_column(dt, f)]
    nen.dung('Bench cần cấu trúc %s: %s' % (dt, ', '.join(thieu)), not thieu)


@nen.ca('B2b2 BSI bench: đơn đúng công ty, chỉ đọc, chứng từ và GL không đổi')
def bsi():
    from vagabond import banh_si as bs, ncc
    _can_cot('Sales Order', 'vgb_si_ma', 'vgb_si_tt', 'vgb_si_du_lieu',
             'vgb_si_ngay_muon', 'vgb_si_ngay_xn', 'vgb_si_ngay_dong_y', 'vgb_si_ngay_lam')
    _can_cot('Sales Invoice', 'custom_pancake_id')
    with _nguoi_thu() as w:
        frappe.set_user('Administrator')
        tag='B2B2-SI-'+frappe.generate_hash(length=10)
        for x in ('A','B'):
            _chi_mua_fixture('Company',tag+x,company_name=tag+x,abbr=tag[-5:]+x,default_currency='VND')
            _chi_mua_fixture('Sales Order',tag+x,company=tag+x,customer_name='Quán thử',docstatus=1,
                status='To Deliver and Bill',delivery_date=frappe.utils.nowdate(),vgb_si_ma=tag+x,
                grand_total=100,net_total=100,vgb_si_tt='Cuối kỳ',vgb_si_du_lieu='{}')
        frappe.set_user(w['khac'])
        sql=frappe.db.sql
        def rieng(query,values=None,**kw):
            # Chỉ SQL danh sách dùng dữ liệu thử. Không đụng đơn thật.
            if 'from `tabSales Order` so' in query:
                query=query.replace('where ', 'where so.name in %(thu)s and ',1)
                # Hai truy vấn sản phẩm dùng tham số vị trí: thêm tên bằng cú pháp thoát của DB.
                query=query.replace('%(thu)s', '('+', '.join(frappe.db.escape(tag+x) for x in ('A','B'))+')')
            return sql(query,values,**kw)
        with _policy(w,['BSI'],scope=['BSI']),_dem(), \
                _chi_mua_doc_rieng({'Sales Order Item':[], 'Customer':[]}), \
                patch.object(ncc,'_cong_ty_doc',return_value=tag+'A'),patch.object(frappe.db,'sql',side_effect=rieng):
            got=bs.ds_don()
            nen.la('chỉ đơn công ty đang xem',[r['name'] for r in got['rows']],[tag+'A'])
            nen.la('che tiền',got['rows'][0]['tong'],None)
            nen.la('đọc chi tiết',bs.xem_don(tag+'A')['name'],tag+'A')
            _chi_mua_chan(bs.xem_don,tag+'B')
            _chi_mua_chan(bs.kiem_tien_ve,tag+'A')
            _chi_mua_chan(bs.ghi_so_phieu,tag+'A','PE-THU')


@nen.ca('B2b2 BSIKH bench: khách thử đọc được, không mở duyệt hoặc lưu')
def bsikh():
    from vagabond import banh_si as bs, gia_si as gs, ncc
    _can_cot('Customer', 'vgb_si_web')
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B2-KH-'+frappe.generate_hash(length=10)
        _chi_mua_fixture('Customer',tag,customer_name='Quán thử',vgb_si_web=1,disabled=0)
        frappe.set_user(w['khac'])
        with _policy(w,['BSIKH'],scope=['BSIKH']),_dem(), \
                _chi_mua_doc_rieng({'Customer':[tag],'Item Price':[]}), \
                patch.object(ncc,'_cong_ty_doc',return_value='CT-THU'), \
                patch.object(gs,'bang_quan_moi',return_value=''),patch.object(gs,'bac_cua_khach',return_value=''):
            nen.la('đọc khách thử',[r.name for r in bs.ds_khach()['rows']],[tag])
            _chi_mua_chan(bs.duyet,tag)
            _chi_mua_chan(bs.luu_khach,tag)
            _chi_mua_chan(bs.luu_nguoi_dat,tag,[])


@nen.ca('B2b2 HDG bench: hợp đồng liên kết đúng công ty, không mở ghi và gửi')
def hdg():
    from vagabond import hop_dong as hd, ncc
    _can_cot('Sales Invoice', 'custom_hop_dong', 'vgb_huy')
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B2-HD-'+frappe.generate_hash(length=10)
        for x in ('A','B'):
            _chi_mua_fixture('Company',tag+x,company_name=tag+x,abbr=tag[-5:]+x,default_currency='VND')
            _chi_mua_fixture('Hop Dong Ban Hang',tag+x,ten='Hợp đồng thử',trang_thai='Nhap',gia_tri=100)
            _chi_mua_fixture('Sales Invoice',tag+x,company=tag+x,custom_hop_dong=tag+x,docstatus=1,grand_total=100,outstanding_amount=40)
        sql=frappe.db.sql
        def rieng(query,values=None,**kw):
            if 'select h.name from `tabHop Dong Ban Hang`' in query:
                query=query.replace('where ', 'where h.name in ('+', '.join(frappe.db.escape(tag+x) for x in ('A','B'))+') and ',1)
            return sql(query,values,**kw)
        frappe.set_user(w['khac'])
        with _policy(w,['HDG'],scope=['HDG']),_dem(),_chi_mua_doc_rieng({'Hop Dong Ban Hang':[tag+'A',tag+'B'],'Sales Invoice':[tag+'A',tag+'B']}),patch.object(ncc,'_cong_ty_doc',return_value=tag+'A'),patch.object(frappe.db,'sql',side_effect=rieng):
            got=hd.danh_sach();nen.la('đúng hợp đồng',[r.name for r in got['rows']],[tag+'A'])
            nen.la('đúng tổng',got['rows'][0]['da_xuat'],100)
            _chi_mua_chan(hd.chi_tiet,tag+'B')
            _chi_mua_chan(hd.gan_hoa_don,tag+'A',tag+'A')
            _chi_mua_chan(hd.doi_trang_thai,tag+'A','Huy')


@nen.ca('B2b2 DSCK bench: bill đúng công ty, không gắn giao dịch, GL không đổi')
def dsck():
    from vagabond import doi_soat_ck as ck, ban_hang as bh, ncc
    _can_cot('Sales Invoice', 'vgb_pt_thanh_toan', 'vgb_huy', 'vgb_tam_tinh')
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B2-CK-'+frappe.generate_hash(length=10)
        for x in ('A','B'):
            _chi_mua_fixture('Company',tag+x,company_name=tag+x,abbr=tag[-5:]+x,default_currency='VND')
            _chi_mua_fixture('Sales Invoice',tag+x,company=tag+x,posting_date=frappe.utils.nowdate(),docstatus=1,grand_total=100,vgb_pt_thanh_toan='Chuyển khoản',vgb_huy=0,vgb_tam_tinh=0)
        frappe.set_user(w['khac'])
        with _policy(w,['DSCK'],scope=['DSCK']),_dem(),_chi_mua_doc_rieng({'Sales Invoice':[tag+'A',tag+'B']}),patch.object(ncc,'_cong_ty_doc',return_value=tag+'A'),patch.object(ck,'_diem_ds_he',return_value=[]),patch.object(bh,'_sepay_theo_ma_bill',return_value=({},[])),patch.object(bh,'_gan_can_ck'):
            nen.la('đọc bill cùng công ty',[r['name'] for r in ck.ds_bill_ck()['rows']],[tag+'A'])
            _chi_mua_chan(bh.pos_gan_tien,tag+'A','GD-THU')


from contextlib import contextmanager


@contextmanager
def _dem():
    dt=('Sales Invoice','Sales Order','Van Don','Customer','Hop Dong Ban Hang')
    truoc={d:frappe.db.count(d) for d in dt}
    with _chi_mua_dem():
        yield
    nen.la('số đơn và hoá đơn không đổi',{d:frappe.db.count(d) for d in dt},truoc)


@contextmanager
def _van_don_thu(w, cell):
    from vagabond import van_don as vd, ncc
    _can_cot('Sales Invoice', 'custom_pancake_id')
    _can_cot('Van Don', 'hoa_don', 'don_si', 'pancake_id')
    frappe.set_user('Administrator');tag='B2B2-VD-'+frappe.generate_hash(length=10)
    for x in ('A','B'):
        _chi_mua_fixture('Company',tag+x,company_name=tag+x,abbr=tag[-5:]+x,default_currency='VND')
        _chi_mua_fixture('Sales Invoice',tag+x,company=tag+x,docstatus=1,posting_date=frappe.utils.nowdate(),grand_total=100,custom_pancake_id=tag+x,vgb_pt_thanh_toan='',custom_nguon='Quầy',owner=w['khac'])
        _chi_mua_fixture('Van Don',tag+x,hoa_don=tag+x,pancake_id=tag+x,ngay_giao=frappe.utils.nowdate(),trang_thai='Đã giao',kenh='Ahamove',phi_giao=100,tien_thu_ho=100,shipper=w['nv'])
    sql=frappe.db.sql
    def rieng(query,values=None,**kw):
        if 'select v.name from `tabVan Don`' in query:
            query=query.replace('where ', 'where v.name in ('+', '.join(frappe.db.escape(tag+x) for x in ('A','B'))+') and ',1)
        return sql(query,values,**kw)
    frappe.set_user(w['khac'])
    with _policy(w,[cell],scope=[cell]),_dem(),_chi_mua_doc_rieng({'Van Don':[tag+'A',tag+'B'],'Sales Invoice':[tag+'A',tag+'B']}),patch.object(frappe.db,'sql',side_effect=rieng),patch.object(ncc,'_cong_ty_doc',return_value=tag+'A'):
        yield vd,tag


@nen.ca('B2b2 DSCOD bench: đọc một công ty, không xác nhận nhận tiền')
def dscod():
    with _nguoi_thu() as w,_van_don_thu(w,'DSCOD') as (vd,tag):
        got=vd.doi_soat_cod();nen.la('một vận đơn',sum(g['so_don'] for g in got),1)
        _chi_mua_chan(vd.xac_nhan_cod,w['nv'])


@nen.ca('B2b2 PHIAPP bench: tổng phí một công ty, không mở thao tác')
def phiapp():
    with _nguoi_thu() as w,_van_don_thu(w,'PHIAPP') as (vd,tag):
        got=vd.phi_book_app(chi_tiet=1);nen.la('một vận đơn',len(got['don']),1)
        nen.la('đúng phí',got['tong_tien'],100)
        _chi_mua_chan(vd.xac_nhan_cod,w['nv'])


@nen.ca('B2b2 CBTT bench: cảnh báo đúng công ty, không xác nhận nhận tiền')
def cbtt():
    with _nguoi_thu() as w,_van_don_thu(w,'CBTT') as (vd,tag):
        # Fixture db_insert mang owner Administrator; không thử quy tắc loại
        # dữ liệu chuyển hệ ở đây, kể cả bench thiếu cột custom_nguon.
        got=vd.canh_bao_thanh_toan(ke_ca_nhap_lieu=1);nen.la('một hoá đơn',[r['hoa_don'] for r in got['rows']],[tag+'A'])
        _chi_mua_chan(vd.xac_nhan_cod,w['nv'])


@nen.ca('B2b2 PHHUY bench: đọc không ghi bù, không hoàn thành phiếu; chứng từ và GL không đổi')
def phhuy():
    from vagabond import don_huy as dh, hoan_tien as ht, ncc
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B2-PH-'+frappe.generate_hash(length=10)
        for x in ('A','B'):
            _chi_mua_fixture('Company',tag+x,company_name=tag+x,abbr=tag[-5:]+x,default_currency='VND')
            _chi_mua_fixture('Sales Invoice',tag+x,company=tag+x,posting_date=frappe.utils.nowdate(),docstatus=0,grand_total=100)
            _chi_mua_fixture(ht.DT,tag+x,hoa_don=tag+x,so_tien=100,trang_thai='Cho chi',loai_hoan='Tra hang',so_tk='TK-GIA-THU',diem_ban='')
        before={x:frappe.db.get_value(ht.DT,tag+x,'diem_ban') for x in ('A','B')}
        sql_list=frappe.db.sql_list
        def rieng(query,*args,**kw):
            if not frappe.db.has_column(ht.DT,'phieu_thu'):query=query.replace('h.phieu_thu','NULL')
            return sql_list(query,*args,**kw)
        frappe.set_user(w['khac'])
        with _policy(w,['PHHUY'],scope=['PHHUY']),_dem(),_chi_mua_doc_rieng({ht.DT:[tag+'A',tag+'B'],'Sales Invoice':[tag+'A',tag+'B']}),patch.object(ncc,'_cong_ty_doc',return_value=tag+'A'),patch.object(frappe.db,'sql_list',side_effect=rieng),patch.object(dh,'diem_cua_phieu',return_value='DIEM-THU'):
            got=dh.ds_phieu();nen.la('chỉ phiếu đúng công ty',[r['name'] for r in got['dong']],[tag+'A'])
            nen.la('che số tài khoản',got['dong'][0]['so_tk'],'')
            nen.la('Excel chỉ một phiếu',dh.xuat_excel_phieu()['tong_dong'],1)
            _chi_mua_chan(dh.tai_tep,tag+'B','F-THU')
            _chi_mua_chan(ht.hoan_thanh,tag+'A')
            nen.la('không ghi bù',{x:frappe.db.get_value(ht.DT,tag+x,'diem_ban') for x in ('A','B')},before)
