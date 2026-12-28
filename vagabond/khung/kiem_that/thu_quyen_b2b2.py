"""B2b.2: chứng từ giả trong giao dịch thử; không commit."""
from unittest.mock import patch
import ast, importlib, inspect, json
from pathlib import Path
import frappe
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.thu_quyen_b2b1 import (
    _nguoi_thu, _policy, _chi_mua_fixture, _chi_mua_dem, _chi_mua_chan,
    _chi_mua_doc_rieng, _vai_toan_bo,
)


def _can_cot(dt, *fields):
    """Không bỏ điều kiện lọc/SQL để ca xanh khi bench thiếu cấu trúc.

    Khác với cột hiển thị, những cột này quyết định tập chứng từ. Thiếu
    cấu trúc thì ca phải đỏ rõ tên cột, trước khi tạo chứng từ thử.
    """
    thieu = [f for f in fields if not frappe.db.has_column(dt, f)]
    nen.dung('Bench cần cấu trúc %s: %s' % (dt, ', '.join(thieu)), not thieu)


def _cua():
    """{ô: [(mô đun, hàm)]} đọc từ kiểm kê và tên ô ghi trong chính thân hàm, không khai tay lần hai."""
    goc=Path(__file__).parents[2]; ra={}
    kiem_ke=json.loads((goc/'khung/kiem_thu/cua_doc_b2b2.json').read_text())['api']
    for api,dong in kiem_ke.items():
        if dong['loai']!='cua': continue
        mod,fn=api.rsplit('.',1); mod=mod.split('.',1)[1]
        node=next(n for n in ast.parse((goc/(mod+'.py')).read_text()).body if isinstance(n,ast.FunctionDef) and n.name==fn)
        if not node.decorator_list: continue
        for c in ast.walk(node):
            if isinstance(c,ast.Call) and getattr(c.func,'id','')=='kiem_doc_o' and isinstance(c.args[0],ast.Constant):
                ra.setdefault(c.args[0].value,[]).append((mod,fn)); break
    return ra


CUA=_cua()


@nen.ca('B2b2 bench: mọi cửa whitelist của ô bị thu đều từ chối, vai/profile không đổi')
def cac_cua():
    with _nguoi_thu() as w:
        truoc=_vai_toan_bo()
        # Thu mọi ô đang công bố: cửa dùng chung nhiều ô chỉ chặn khi không còn ô nào.
        from vagabond.quyen_vao_thuan import O_THU_DUOC
        with _policy(w,[],scope=O_THU_DUOC):
            for o,ds in CUA.items():
                for mod,ten in ds:
                    fn=getattr(importlib.import_module('vagabond.'+mod),ten); frappe.is_whitelisted(fn)
                    can={k:'B2B2-KHONG-CO' for k,v in inspect.signature(fn).parameters.items() if v.default is v.empty and v.kind not in (v.VAR_KEYWORD,v.VAR_POSITIONAL)}
                    try: frappe.call(fn,**can)
                    except frappe.PermissionError as e:
                        nen.la(o+'.'+ten,str(e),'Bạn chưa được vào mục này.'); frappe.clear_messages()
                    else: raise AssertionError('Lọt cửa '+o+'.'+ten)
        nen.la('Has Role và Role Profile không đổi',_vai_toan_bo(),truoc)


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
    _can_cot('Sales Invoice', 'vgb_huy')
    # Ô nối hợp đồng khai trên Desk của site, bench cài mới không có cột. Hoá đơn thử trùng tên
    # hợp đồng thử, nên khi thiếu cột ca đọc cột name thay vào; câu lọc công ty vẫn chạy thật.
    co_cot=frappe.db.has_column('Sales Invoice','custom_hop_dong')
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
            if not co_cot: query=str(query).replace('custom_hop_dong','name')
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
    dt=('Sales Invoice','Sales Order','Van Don','Customer','Hop Dong Ban Hang',
        'Chi Phi Shipper','Vagabond Don Web','Vagabond Dang Ky Tiec',
        'Vagabond Mua Vu','Vagabond Mua Vu Dong','Vagabond So Diem')
    truoc={d:frappe.db.count(d) for d in dt}
    with _chi_mua_dem(), patch.object(frappe.db,'commit',side_effect=AssertionError('Ca chỉ đọc không được commit')):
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


@nen.ca('B2b2 KH bench: hồ sơ đúng công ty, sổ điểm không ghi bù, thao tác từ chối')
def kh():
    from vagabond import khach_hang as k, ncc
    _can_cot('Sales Invoice','vgb_huy')
    _can_cot('Customer','vgb_diem')
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B2-KH2-'+frappe.generate_hash(length=10)
        _chi_mua_fixture('Customer',tag,customer_name='Khách thử',disabled=0,vgb_diem=9)
        for x in ('A','B'):
            _chi_mua_fixture('Company',tag+x,company_name=tag+x,abbr=tag[-5:]+x,default_currency='VND')
            _chi_mua_fixture('Sales Invoice',tag+x,customer=tag,company=tag+x,posting_date=frappe.utils.nowdate(),docstatus=1,grand_total=100,vgb_huy=0)
            _chi_mua_fixture(k.SO_DIEM,tag+x,khach=tag,hoa_don=tag+x,diem=1,ngay=frappe.utils.now_datetime(),loai='Tich tu hoa don')
        frappe.set_user(w['khac'])
        with _policy(w,['KH'],scope=['KH']),_dem(),_chi_mua_doc_rieng({'Sales Invoice':[tag+'A',tag+'B'],'Vagabond Hang Khach':[]}),patch.object(ncc,'_cong_ty_doc',return_value=tag+'A'):
            got=k.ho_so_kh(tag)
            nen.la('một hoá đơn',[r['name'] for r in got['don_gan_day']],[tag+'A'])
            nen.la('che liên hệ',got['lien_he']['sdt'],'Đang ẩn. Chỉ Bán hàng và Kế toán xem được.')
            nen.la('điểm đúng công ty',k.so_diem_kh(tag)['so_du'],1)
            nen.la('không ghi bù điểm',frappe.db.get_value('Customer',tag,'vgb_diem'),9)
            _chi_mua_chan(k.dat_hang,tag,'THU');_chi_mua_chan(k.sua_diem,tag,1,'Thử');_chi_mua_chan(k.luu_ho_so,tag,{})


@nen.ca('B2b2 KSK bench: vé giả đọc được, không đánh dấu vào cửa, số chứng từ không đổi')
def ksk():
    from vagabond import tiec_web as t, noi_dung_web as nd
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B2-SK-'+frappe.generate_hash(length=10)
        _chi_mua_fixture(t.DOCTYPE,tag,tiec_id=tag,ten='Khách thử',so_ve=2,trang_thai='Đã xác nhận',da_vao_cua=0)
        frappe.set_user(w['khac'])
        with _policy(w,['KSK'],scope=['KSK']),_dem(),_chi_mua_doc_rieng({t.DOCTYPE:[tag]}),patch.object(nd,'_ban_cong_khai',return_value={'khoi':[{'id':tag,'loai':'tiec','bat_dau':'2099-01-01'}]}):
            nen.la('đọc vé',t.khach_su_kien(tag)['tong']['so_ve'],2)
            _chi_mua_chan(t.vao_cua,tag)
            nen.la('chưa vào cửa',frappe.db.get_value(t.DOCTYPE,tag,'da_vao_cua'),0)


@nen.ca('B2b2 VD bench: đọc vận đơn công ty thử, không ghi bù hoặc giao hàng')
def vd_doc():
    with _nguoi_thu() as w,_van_don_thu(w,'VD') as (v,tag):
        with patch.object(v,'_ghi_mon',side_effect=AssertionError('ghi món')),patch.object(v,'_don_pancake',side_effect=AssertionError('gọi mạng')),patch.object(v,'_chup_in',side_effect=AssertionError('ghi dấu in')):
            nen.la('một vận đơn',[r['name'] for r in v.danh_sach_vd()],[tag+'A'])
            nen.la('chi tiết',v.chi_tiet_vd(tag+'A')['name'],tag+'A')
            _chi_mua_chan(v.chi_tiet_vd,tag+'B')
            _chi_mua_chan(v.gan_shipper,tag+'A',w['nv']);_chi_mua_chan(v.giao_xong,tag+'A')


@nen.ca('B2b2 CPX bench: chi phí thuộc nhân viên cùng công ty, không duyệt hoặc tạo')
def cpx():
    from vagabond import van_don as v, ncc
    _can_cot('Employee','user_id','company')
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B2-CP-'+frappe.generate_hash(length=10)
        for x,u in [('A',w['nv']),('B',w['khac'])]:
            _chi_mua_fixture('Company',tag+x,company_name=tag+x,abbr=tag[-5:]+x,default_currency='VND')
            _chi_mua_fixture('Employee',tag+x,employee_name='Nhân viên thử',company=tag+x,user_id=u,status='Active')
            _chi_mua_fixture('Chi Phi Shipper',tag+x,shipper=u,ngay=frappe.utils.nowdate(),loai='Đổ xăng',so_tien=100,trang_thai='Chờ duyệt')
        frappe.set_user(w['khac'])
        with _policy(w,['CPX'],scope=['CPX']),_dem(),_chi_mua_doc_rieng({'Chi Phi Shipper':[tag+'A',tag+'B']}),patch.object(ncc,'_cong_ty_doc',return_value=tag+'A'):
            nen.la('một khoản chi',[r['name'] for r in v.chi_phi_danh_sach()['rows']],[tag+'A'])
            _chi_mua_chan(v.tao_chi_phi,'Đổ xăng',100);_chi_mua_chan(v.duyet_chi_phi,tag+'A','duyet')


@nen.ca('B2b2 OTP bench: thêm ô chỉ thấy thông báo ẩn, không mở mã hay ghi chứng từ')
def otp():
    from vagabond import ban_hang as b
    with _nguoi_thu() as w:
        frappe.set_user(w['khac'])
        with _policy(w,['OTP'],scope=['OTP']),_dem(),patch.object(b,'_otp_ma',side_effect=AssertionError('không sinh mã')):
            nen.la('mã đang ẩn',b.otp_muc().get('dang_an'),1)
            _chi_mua_chan(b.otp_hien_tai)


@nen.ca('B2b2 TDW bench: đơn có hoá đơn đúng công ty, thu và gỡ vẫn bị từ chối')
def tdw():
    from vagabond import thu_ho_quay as q, ncc
    _can_cot(q.DT,'sales_invoice','vgb_bill_quay','pancake_id','pancake_display_id')
    _can_cot('Sales Invoice','custom_pancake_id')
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B2-TDW-'+frappe.generate_hash(length=10)
        for x in ('A','B'):
            _chi_mua_fixture('Company',tag+x,company_name=tag+x,abbr=tag[-5:]+x,default_currency='VND')
            _chi_mua_fixture('Sales Invoice',tag+x,company=tag+x,docstatus=0,posting_date=frappe.utils.nowdate(),grand_total=100)
            _chi_mua_fixture(q.DT,tag+x,ho_ten='Khách thử',sales_invoice=tag+x,tien_banh=100,snapshot='{}',vgb_kenh='',creation=frappe.utils.now_datetime())
        frappe.set_user(w['khac'])
        with _policy(w,['TDW'],scope=['TDW']),_dem(),_chi_mua_doc_rieng({q.DT:[tag+'A',tag+'B']}),patch.object(ncc,'_cong_ty_doc',return_value=tag+'A'),patch.object(q,'_cac_diem',return_value=[{'ma':'DIEM-THU','ten':'Điểm thử'}]):
            nen.la('đơn đúng công ty',[r['ma'] for r in q.danh_sach_tdw()['ds']],[tag+'A'])
            _chi_mua_chan(q.thu,tag+'A','DIEM-THU','Tiền mặt',100);_chi_mua_chan(q.huy,tag+'A','Thử')


@nen.ca('B2b2 DGQ bench: đơn tại điểm đúng công ty, không xác nhận hay giao')
def dgq():
    from vagabond import don_quay as q, bien_tap_menu as b, ncc
    _can_cot('Sales Invoice','custom_pancake_id')
    _can_cot(q.DT,'sales_invoice','vgb_bill_quay','pancake_id','pancake_display_id','vgb_kenh','vgb_diem','vgb_tt_quay')
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B2-DG-'+frappe.generate_hash(length=10)
        for x in ('A','B'):
            _chi_mua_fixture('Company',tag+x,company_name=tag+x,abbr=tag[-5:]+x,default_currency='VND')
            _chi_mua_fixture('Sales Invoice',tag+x,company=tag+x,docstatus=0,posting_date=frappe.utils.nowdate(),grand_total=100)
            _chi_mua_fixture(q.DT,tag+x,ho_ten='Khách thử',vgb_bill_quay=tag+x,tien_banh=100,snapshot='{}',vgb_kenh=q.KENH,vgb_diem='DIEM-THU',vgb_tt_quay=q.TT_CHO_XN,creation=frappe.utils.now_datetime())
        frappe.set_user(w['khac'])
        with _policy(w,['DGQ'],scope=['DGQ']),_dem(),_chi_mua_doc_rieng({q.DT:[tag+'A',tag+'B']}),patch.object(ncc,'_cong_ty_doc',return_value=tag+'A'),patch.object(b,'_diem_co_quay',return_value=[{'ma':'DIEM-THU','ten':'Điểm thử'}]),patch.object(q,'_diem_giao',return_value={'ma':'DIEM-THU','ten':'Điểm thử'}):
            nen.la('đơn đúng công ty',[r['ma'] for r in q.danh_sach()['ds']],[tag+'A'])
            for fn in (q.xac_nhan,q.tu_choi,q.goi_xe,q.xong):_chi_mua_chan(fn,tag+'A')


@nen.ca('B2b2 KBM bench: mùa có bánh đọc được, không đổi số lượng, không xin đồng bộ')
def kbm():
    from vagabond import mua_vu as m
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B2-MUA-'+frappe.generate_hash(length=10)
        _chi_mua_fixture(m.DT,tag,ten_mua='Mùa thử',tu_ngay='2026-12-01',den_ngay='2026-12-31',tinh_trang='Dang chay')
        _chi_mua_fixture('Vagabond Mua Vu Dong',tag,parent=tag,parenttype=m.DT,parentfield='dong',idx=1,ma_hang=tag,ten_banh='Bánh thử',san_xuat=10,co_the_ban=8)
        frappe.set_user(w['khac'])
        with _policy(w,['KBM'],scope=['KBM']),_dem(),_chi_mua_doc_rieng({m.DT:[tag],'Item':[]}):
            nen.la('mùa thử',m.danh_sach()['ds'][0]['name'],tag)
            nen.la('sản lượng',m.bang(tag)['dong'][0]['san_xuat'],10)
            nen.dung('bảng ngày có bánh',bool(m.bang_ngay(tag,'2026-12-28')['dong']))
            _chi_mua_chan(m.luu_o,tag,tag,'san_xuat',20);_chi_mua_chan(m.xin_dong_bo,tag)
            _chi_mua_chan(m.ngung_ngay,tag,'2026-12-28',1)
            nen.la('số lượng không đổi',frappe.db.get_value('Vagabond Mua Vu Dong',tag,'san_xuat'),10)
