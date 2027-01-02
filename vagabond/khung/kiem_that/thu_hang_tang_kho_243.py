"""#243: BOM -> sản xuất có lô -> SI tặng -> SLE/GL -> huỷ, trong savepoint.

Không xuất HĐĐT. Lỗi core phải làm ca đỏ. Rollback cục bộ của controller
được kiểm TRƯỚC rollback cuối ca, nên không che lỗi bằng khung thử.
"""
import json
import frappe
from unittest.mock import patch
from frappe.utils import flt
from vagabond import hang_tang, diem_ban
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, la, dung
from vagabond.khung.kiem_that.thu_ma_cap_so import _mon_thu, _bom_thu, _lo_thu
from vagabond.khung.kiem_that.thu_cua_thue_243 import _nen as _nen_thue
from vagabond.khung.kiem_that.thu_hang_tang_227 import _gl


def _luu(d):
    d.insert(ignore_permissions=True); nen._DA_TAO.append((d.doctype,d.name))
    return d


def _nen(so_tai_khoan='1551'):
    frappe.db.set_single_value('Vagabond Settings','hang_tang_xuat_kho_that',1)
    ct,tk,mau=_nen_thue()
    for truong, gia_tri in (('enable_serial_and_batch_no_for_item',1), ('use_serial_batch_fields',1), ('allow_negative_stock',0)):
        frappe.db.set_single_value('Stock Settings',truong,gia_tri)
    frappe.clear_document_cache('Stock Settings')
    tai=frappe.db.get_value('Account',{'company':ct,'account_number':so_tai_khoan,'account_type':'Stock','is_group':0,'disabled':0},'name')
    if not tai:
        tai=_luu(frappe.get_doc(dict(doctype='Account',account_name='Tồn kho kiểm #243 '+so_tai_khoan+' '+frappe.generate_hash(length=8),
            account_number=so_tai_khoan+'243'+str(int(frappe.generate_hash(length=8), 36)),
            company=ct,parent_account=frappe.db.get_value('Account',{'company':ct,'root_type':'Asset','is_group':1},'name'),
            account_type='Stock',account_currency='VND',is_group=0))).name
    kho=_luu(frappe.get_doc(dict(doctype='Warehouse',warehouse_name='KT243-'+frappe.generate_hash(length=9),company=ct,account=tai))).name
    cfg=diem_ban.ds()
    for d in cfg:
        if not d['quay']: d['kho_tang']=kho
    frappe.db.set_single_value('Vagabond Settings',diem_ban.TRUONG,json.dumps(cfg,ensure_ascii=False))
    nvl=_mon_thu('KT243-NVL-'+frappe.generate_hash(length=8))
    tp=_mon_thu('KT243-TP-'+frappe.generate_hash(length=8),theo_lo=1)
    from erpnext.stock.doctype.stock_entry.stock_entry_utils import make_stock_entry
    ph=make_stock_entry(item_code=nvl,qty=10,company=ct,to_warehouse=kho,rate=12000,do_not_save=True)
    _luu(ph);ph.submit()
    bom=_bom_thu(tp,nvl,ct)
    wo=_luu(frappe.get_doc(dict(doctype='Work Order',company=ct,production_item=tp,bom_no=bom.name,
        qty=5,skip_transfer=1,source_warehouse=kho,wip_warehouse=kho,fg_warehouse=kho,use_multi_level_bom=1)))
    wo.submit()
    from erpnext.manufacturing.doctype.work_order.work_order import make_stock_entry as lam
    sx=frappe.get_doc(lam(wo.name,'Manufacture',qty=5))
    lo=_lo_thu(tp)
    for d in sx.items:
        if d.item_code==tp: d.batch_no=lo.name;d.use_serial_batch_fields=1
    _luu(sx);sx.submit()
    hd=frappe.get_doc(dict(doctype='Sales Invoice',company=ct,currency='VND',conversion_rate=1,
        customer=frappe.db.get_value('Customer',{'disabled':0,'is_internal_customer':0},'name'),
        taxes_and_charges=mau.name,vgb_pt_thanh_toan='Hàng tặng',vgb_tang_loai='marketing',
        vgb_tang_ly_do='Ca kiểm giá vốn từ mẻ sản xuất #243',items=[dict(item_code=tp,qty=2,rate=108000)]))
    _luu(hd);hang_tang._ghi_duyet(hd,'Ca kiểm trong điểm lưu, không giao bánh thật')
    hd.reload();hd.flags.ignore_permissions=True
    return hd,kho,lo.name


def _sle(hd):
    return frappe.get_all('Stock Ledger Entry',filters={'voucher_type':hd.doctype,'voucher_no':hd.name,'is_cancelled':0},
        fields=['warehouse','actual_qty','stock_value_difference','serial_and_batch_bundle'])


@ca('#243 kho thật: sản xuất có lô rồi tặng, giá vốn khớp SLE và huỷ đảo đủ')
def _xuyen_luong():
    _xuyen_luong_tai_khoan('1551')


@ca('#225 kho điểm bán 152: tặng lấy giá vốn SLE, Có đúng kho và huỷ đảo đủ')
def _kho_diem_ban_152():
    _xuyen_luong_tai_khoan('152')


@ca('#225 kho điểm bán 156: tặng lấy giá vốn SLE, Có đúng kho và huỷ đảo đủ')
def _kho_diem_ban_156():
    _xuyen_luong_tai_khoan('156')


def _xuyen_luong_tai_khoan(so):
    hd,kho,lo=_nen(so);hd.submit();hd.reload()
    la('tự bật xuất',hd.update_stock,1);la('không chờ giá vốn',hd.vgb_tang_cho_gia_von,0)
    sle=_sle(hd);la('xuất đúng lượng',sum(d.actual_qty for d in sle),-2)
    dung('đúng kho',all(d.warehouse==kho for d in sle))
    tk=frappe.db.get_value('Account',{'company':hd.company,'account_number':'64181'},'name')
    gia=-sum(d.stock_value_difference for d in sle)
    dung('giá vốn thực dương',gia>0)
    la('64181 từ sổ kho',round(sum(d.debit-d.credit for d in _gl(hd) if d.account==tk),2),round(gia,2))
    tk_kho=frappe.db.get_value('Warehouse',kho,'account')
    la('Có đúng tài khoản kho '+so,round(sum(d.credit-d.debit for d in _gl(hd) if d.account==tk_kho),2),round(gia,2))
    dung('không sinh Customer GL',all(not d.party_type for d in _gl(hd)))
    la('GL cân',round(sum(d.debit-d.credit for d in _gl(hd)),2),0)
    la('không nợ',hd.outstanding_amount,0)
    # Gọi lại chính object đã submit không được xuất thêm.
    try: hd.submit()
    except frappe.ValidationError: pass
    la('gọi lại không xuất hai lần',sum(d.actual_qty for d in _sle(hd)),-2)
    hd.reload();hd.flags.ignore_permissions=True;hd.cancel()
    la('huỷ đảo đủ giá vốn',round(sum(d.debit-d.credit for d in _gl(hd) if d.account==tk),2),0)
    la('huỷ đảo tài khoản kho '+so,round(sum(d.debit-d.credit for d in _gl(hd) if d.account==tk_kho),2),0)


@ca('#243 kho thật: lỗi sau GL hoàn nguyên ngay cả khi caller bắt lỗi')
def _loi_giua_chung():
    hd,kho,lo=_nen()
    lop=type(hd);goc=lop.make_gl_entries
    doi_truoc=list(frappe.db.after_commit._functions)
    def hong(self,*a,**kw):
        goc(self,*a,**kw)
        frappe.db.after_commit.add(lambda: None)
        raise RuntimeError('KT243 lỗi sau ghi GL')
    with patch.object(lop,'make_gl_entries',hong):
        try: hd.submit()
        except RuntimeError as e: dung('lỗi đúng điểm', 'sau ghi GL' in str(e))
        else: dung('phải ném lỗi',False)
    # Chưa lùi savepoint nen.py: nếu controller không nguyên khối ca này đỏ.
    la('DB còn nháp',frappe.db.get_value('Sales Invoice',hd.name,'docstatus'),0)
    la('không giữ job sau lỗi',list(frappe.db.after_commit._functions),doi_truoc)
    la('không SLE dở',len(_sle(hd)),0);la('không GL dở',len(_gl(hd)),0)
    hd.reload();hd.flags.ignore_permissions=True;hd.submit()
    la('thử lại chỉ xuất một lần',sum(d.actual_qty for d in _sle(hd)),-2)


def _bu(hd):
    return frappe.get_all('Stock Entry',filters={'vgb_hd_tru_bu':hd.name,'docstatus':1},pluck='name')


def _so_bu(hd,so):
    """(Nợ trừ Có vào tài khoản số `so`, tổng lệch sổ, giá trị kho giảm) của các phiếu trừ bù."""
    ph=_bu(hd) or ['']
    gl=frappe.get_all('GL Entry',filters={'voucher_type':'Stock Entry','voucher_no':['in',ph],'is_cancelled':0},fields=['account','debit','credit'])
    sle=frappe.get_all('Stock Ledger Entry',filters={'voucher_type':'Stock Entry','voucher_no':['in',ph],'is_cancelled':0},fields=['stock_value_difference'])
    tk=frappe.db.get_value('Account',{'company':hd.company,'account_number':so},'name')
    return (round(sum(d.debit-d.credit for d in gl if d.account==tk),2),round(sum(d.debit-d.credit for d in gl),2),
        round(-sum(d.stock_value_difference for d in sle),2))


def _nhap_kho(ct,kho,ma,sl,lo=None):
    from erpnext.stock.doctype.stock_entry.stock_entry_utils import make_stock_entry
    ph=make_stock_entry(item_code=ma,qty=sl,company=ct,to_warehouse=kho,rate=15000,do_not_save=True)
    if lo: ph.items[0].batch_no=lo;ph.items[0].use_serial_batch_fields=1
    _luu(ph);ph.submit()


@ca('#243 kho thật, v1262: thiếu tồn vẫn ghi sổ, trừ phần đang có, hàng về trừ nốt, tất cả vào 64181; huỷ thì trả đủ')
def _thieu_ton():
    hd,kho,lo=_nen()
    frappe.db.set_single_value('Stock Settings','allow_negative_stock',1)
    frappe.clear_document_cache('Stock Settings')
    hd.items[0].qty=6;hd.save(ignore_permissions=True)
    hang_tang._ghi_duyet(hd,'Kiểm thiếu tồn, không giao thật');hd.reload();hd.flags.ignore_permissions=True
    ma=hd.items[0].item_code
    hd.submit();hd.reload()
    la('đã ghi sổ',hd.docstatus,1);la('hoá đơn không tự xuất',(hd.update_stock,len(_sle(hd))),(0,0))
    vat=[d for d in _gl(hd) if not d.is_cancelled]
    la('hoá đơn chỉ ghi VAT, sổ cân',(round(sum(d.debit for d in vat),2),round(sum(d.debit-d.credit for d in vat),2)),(flt(hd.vgb_tang_tien_thue),0))
    la('một phần, còn chờ giá vốn',(hd.vgb_tru_bu,hd.vgb_chua_tru_kho,hd.vgb_tang_cho_gia_von),('Một phần',1,1))
    no,lech,giam=_so_bu(hd,'64181')
    dung('đã trừ phần đang có',giam>0);la('64181 bằng giá trị kho giảm, sổ cân',(no,lech),(giam,0))
    la('không xuất âm',frappe.db.get_value('Bin',{'item_code':ma,'warehouse':kho},'actual_qty'),0)
    _nhap_kho(hd.company,kho,ma,3,lo)
    from vagabond import tru_kho_bu as tb
    r=tb.tru_bu(hd.name);la('trừ nốt',(r.get('ok'),r.get('con_thieu')),(1,{}))
    hd.reload();la('hết chờ',(hd.vgb_tru_bu,hd.vgb_chua_tru_kho,hd.vgb_tang_cho_gia_von),('Đủ',0,0))
    no,lech,giam2=_so_bu(hd,'64181');dung('thêm phần về sau',giam2>giam);la('64181 đủ, sổ cân',(no,lech),(giam2,0))
    la('không lọt vào 632',_so_bu(hd,'632')[0],0)
    la('kho còn đúng 2',frappe.db.get_value('Bin',{'item_code':ma,'warehouse':kho},'actual_qty'),2)
    tb.tru_bu(hd.name);la('chạy lại không trừ thêm',_so_bu(hd,'64181')[2],giam2)
    hd.reload();hd.flags.ignore_permissions=True;hd.cancel()
    la('huỷ thì không còn phiếu bù',_bu(hd),[])
    la('hàng về lại kho',frappe.db.get_value('Bin',{'item_code':ma,'warehouse':kho},'actual_qty'),8)


@ca('v1262 kho tặng: điểm bán chưa khai kho vẫn duyệt, lưu, ghi sổ; khai kho rồi thì trừ bù vào 64181')
def _chua_khai_kho():
    hd,kho,lo=_nen()
    cu=diem_ban.ds()
    def dat(k):
        cfg=diem_ban.ds()
        for d in cfg:
            if not d['quay']: d['kho_tang']=k
        frappe.db.set_single_value('Vagabond Settings',diem_ban.TRUONG,json.dumps(cfg,ensure_ascii=False))
    dat('');hd.save();hd.submit();hd.reload()
    la('đã ghi sổ, chờ trừ',(hd.docstatus,hd.update_stock,hd.vgb_chua_tru_kho,hd.vgb_tang_cho_gia_von),(1,0,1,1))
    dung('lý do chỉ chỗ khai','Điểm bán' in (hd.vgb_ly_do_chua_tru_kho or ''))
    la('chưa phiếu bù',_bu(hd),[])
    dat(kho)
    from vagabond import tru_kho_bu as tb
    r=tb.tru_bu(hd.name);hd.reload()
    la('trừ bù đủ',(r.get('ok'),hd.vgb_tru_bu,hd.vgb_tang_cho_gia_von),(1,'Đủ',0))
    no,lech,giam=_so_bu(hd,'64181');dung('có giá vốn',giam>0);la('đúng 64181, sổ cân',(no,lech),(giam,0))
    dung('danh sách điểm bán còn nguyên',len(cu)==len(diem_ban.ds()))


@ca('v1262 kho tặng: lõi báo lỗi lúc trừ kho thì ghi sổ lại không trừ, đánh dấu chờ')
def _loi_loi_kho():
    hd,kho,lo=_nen()
    lop=type(hd);goc=lop.update_stock_ledger;dem=[]
    def hong(self,*a,**kw):
        if self.name==hd.name and self.docstatus==1:
            dem.append(1);frappe.throw('KT1262 lõi từ chối trừ kho')
        return goc(self,*a,**kw)
    with patch.object(lop,'update_stock_ledger',hong): hd.submit()
    hd.reload();la('lõi bị gọi đúng một lần',len(dem),1)
    la('đã ghi sổ, hoá đơn không tự xuất',(hd.docstatus,hd.update_stock,len(_sle(hd))),(1,0,0))
    no,lech,giam=_so_bu(hd,'64181');dung('trừ bù ngay bằng phiếu',giam>0);la('64181, sổ cân',(no,lech,hd.vgb_tru_bu),(giam,0,'Đủ'))


@ca('v1262 kho tặng: đơn tặng bộ sản phẩm đủ hàng thì hoá đơn trừ đúng từng thành phần')
def _bo_du():
    _bo_san_pham(10,'')


@ca('v1262 kho tặng: đơn tặng bộ sản phẩm thiếu hàng thì trừ phần đang có, còn chờ phần thiếu')
def _bo_thieu():
    _bo_san_pham(3,'Một phần')


def _bo_san_pham(ton,o_bu):
    hd,kho,lo=_nen()
    cha=_mon_thu('KT1262-BO-'+frappe.generate_hash(length=8));con=_mon_thu('KT1262-CON-'+frappe.generate_hash(length=8))
    frappe.db.set_value('Item',cha,'is_stock_item',0);frappe.clear_document_cache('Item',cha)
    _luu(frappe.get_doc(dict(doctype='Product Bundle',new_item_code=cha,items=[dict(item_code=con,qty=2)])))
    _nhap_kho(hd.company,kho,con,ton)
    hd.set('items',[]);hd.append('items',dict(item_code=cha,qty=2,rate=108000));hd.save(ignore_permissions=True)
    hang_tang._ghi_duyet(hd,'Ca kiểm bộ sản phẩm, không giao thật');hd.reload();hd.flags.ignore_permissions=True
    hd.submit();hd.reload()
    la('ghi sổ, ô trừ bù %s'%ton,(hd.docstatus,hd.vgb_tru_bu or ''),(1,o_bu))
    la('tồn thành phần %s'%ton,frappe.db.get_value('Bin',{'item_code':con,'warehouse':kho},'actual_qty'),max(0,ton-4))
    if ton==10:
        tk=frappe.db.get_value('Account',{'company':hd.company,'account_number':'64181'},'name')
        la('64181 theo thành phần',round(sum(d.debit-d.credit for d in _gl(hd) if d.account==tk),2),60000.0)
    else:
        la('64181 phần đã trừ',_so_bu(hd,'64181'),(45000.0,0,45000.0));la('còn chờ',hd.vgb_chua_tru_kho,1)


def _ghi_theo_ngay(lech,xuat):
    from frappe.utils import add_days, today
    from vagabond import hang_tang_kho as k
    try:
        hd,kho,lo=_nen()
        frappe.db.set_single_value('Vagabond Settings',k.O_TU,add_days(today(),lech))
        hd.save();hd.submit();hd.reload()
        la('ngày bắt đầu lệch %s'%lech,(hd.docstatus,hd.update_stock,hd.vgb_tang_cho_gia_von,len(_sle(hd))>0,hd.vgb_chua_tru_kho),(1,xuat,1-xuat,bool(xuat),0))
    finally:
        _xoa_o_tang()


def _xoa_o_tang():
    # Ô ngày rò sang ca khác qua cache Settings (bài học _tat của v542).
    from vagabond import hang_tang_kho as k
    frappe.db.sql('delete from `tabSingles` where doctype=%s and field in (%s,%s)',('Vagabond Settings',k.O_BAT,k.O_TU))
    frappe.clear_document_cache('Vagabond Settings');frappe.clear_cache(doctype='Vagabond Settings')


@ca('v1262 kho tặng: ghi trước ngày bắt đầu thì chỉ ghi VAT, không trừ kho')
def _truoc_ngay():
    _ghi_theo_ngay(1,0)


@ca('v1262 kho tặng: ghi đúng ngày bắt đầu thì trừ kho')
def _tu_ngay():
    _ghi_theo_ngay(0,1)


@ca('v1262 bản vá: đặt 01/01/2027 và bật, chạy lại không đổi, kế toán đã tự bật thì giữ')
def _ban_va():
    from vagabond import hang_tang_kho as k
    from vagabond.patches import v1262_hang_tang_xuat_kho as va
    def doc():
        return dict(frappe.db.sql('select field, value from `tabSingles` where doctype=%s and field in (%s,%s)',('Vagabond Settings',k.O_BAT,k.O_TU)))
    try:
        _xoa_o_tang();la('bản vá đặt',va.execute(),1);la('ô bật và ngày',(str(doc()[k.O_BAT]),str(doc()[k.O_TU])[:10]),('1','2027-01-01'))
        la('chạy lại không đổi',va.execute(),0)
        _xoa_o_tang();frappe.db.set_single_value('Vagabond Settings',k.O_BAT,1)
        la('kế toán đã tự bật thì giữ',(va.execute(),doc().get(k.O_TU)),(0,None))
    finally:
        _xoa_o_tang()


@ca('#243 kho thật: sai lô không âm thầm đổi sang lô khác')
def _sai_lo():
    hd,kho,lo=_nen()
    sai=_lo_thu(_mon_thu('KT243-KHAC-'+frappe.generate_hash(length=8),theo_lo=1))
    for pt in ('Hàng tặng', 'Tiền mặt'):
        for thao_tac in ('save', 'submit'):
            hd.reload();hd.flags.ignore_permissions=True
            hd.vgb_pt_thanh_toan=pt
            hd.items[0].batch_no=sai.name;hd.items[0].use_serial_batch_fields=1
            try: getattr(hd,thao_tac)()
            except frappe.ValidationError as e:
                dung('báo đúng lô và món cần sửa',sai.name in str(e) and 'Chọn lại đúng lô' in str(e))
            else: dung('phải chặn lô sai món '+pt+' '+thao_tac,False)
            la('không SLE',len(_sle(hd)),0);la('không GL',len(_gl(hd)),0)
            la('vẫn nháp',frappe.db.get_value('Sales Invoice',hd.name,'docstatus'),0)


@ca('#243 kho thật: đổi tặng sang bán thường không giữ cờ xuất/64181')
def _doi_loai():
    hd,kho,lo=_nen()
    hd.vgb_pt_thanh_toan='Tiền mặt';hd.save(ignore_permissions=True);hd.reload()
    la('trở lại luồng bán thường',hd.update_stock,0)
    la('gỡ kho tặng',hd.vgb_tang_kho,None)
    dung('gỡ 64181',all(not d.expense_account or frappe.get_cached_value('Account',d.expense_account,'account_number')!='64181' for d in hd.items))


@ca('#243 kho thật: phiếu xuất tay tham chiếu SI mới bị chặn tại Document')
def _chan_trung():
    hd,kho,lo=_nen();hd.submit();hd.reload()
    d=frappe.get_doc(dict(doctype='Stock Entry',company=hd.company,stock_entry_type='Material Issue',purpose='Material Issue',
        vgb_hoa_don_tang=hd.name,items=[dict(item_code=hd.items[0].item_code,qty=1,s_warehouse=kho,
        expense_account=hd.items[0].expense_account,batch_no=lo,use_serial_batch_fields=1)]))
    try: d.insert(ignore_permissions=True)
    except frappe.ValidationError as e: dung('chặn đúng xuất lần hai','tự xuất kho' in str(e))
    else:
        nen._DA_TAO.append((d.doctype,d.name));dung('phải chặn insert',False)


@ca('#243 core: insert thẳng docstatus 1 bị chặn trước khi tạo chứng từ')
def _insert_ghi_so():
    hd,kho,lo=_nen()
    moi=frappe.copy_doc(hd);moi.docstatus=1
    truoc=frappe.db.count('Sales Invoice')
    try: moi.insert(ignore_permissions=True)
    except frappe.ValidationError as e: dung('chỉ đúng lưu nháp trước','nháp trước' in str(e))
    else:
        nen._DA_TAO.append((moi.doctype,moi.name));dung('phải chặn',False)
    la('không thêm SI',frappe.db.count('Sales Invoice'),truoc)


# Codex #1301: mọi ca của tệp dùng Cài đặt riêng, khung kiểm Cài đặt nền giữ nguyên ngay trong ca.
nen.cai_dat_rieng_cho_tep(__name__,'Vagabond Settings','Stock Settings','Accounts Settings')
