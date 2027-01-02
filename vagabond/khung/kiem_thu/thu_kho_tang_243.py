"""#243: giữ chuyển loại, marker lịch sử và chặn xuất tay tại máy chủ."""
from types import SimpleNamespace
from contextlib import contextmanager
from unittest.mock import patch
from vagabond import hang_tang_kho as kho, diem_ban, hach_toan_kho as hk
from vagabond.khung.kiem_thu.nen import ca, la, dung


class To(dict):
    __getattr__=dict.get
    __setattr__=dict.__setitem__
    def is_new(self): return bool(self.get('moi'))


def _hd(**them):
    d=To(doctype='Sales Invoice',name='HD',docstatus=0,moi=1,company='CT',vgb_pt_thanh_toan='Hàng tặng',
        posting_date='2027-01-02',flags=To(),meta=SimpleNamespace(has_field=lambda x:True))
    d.update(them)
    # Bản thật: doc.get('items') và doc.items là cùng một danh sách.
    d['items']=[To(item_code='BANH',idx=1,qty=1,stock_qty=1,warehouse='KHO-NVL')]
    object.__setattr__(d,'items',d['items'])
    return d


def _f(cu=0):
    def nem(s): raise ValueError(s)
    def gt(dt,ten,o):
        if dt=='Item': return 1 if o=='is_stock_item' else 0
        if dt=='Account': return '64181' if ten=='64181' else '632'
        return 'CC'
    return SimpleNamespace(throw=nem,get_cached_value=gt,clear_last_message=lambda:None,ValidationError=ValueError,
        db=SimpleNamespace(get_single_value=lambda *a:1,exists=lambda *a:False,get_value=lambda *a,**k:To(docstatus=0,vgb_tang_kho_moi=cu)))


def _tk_that(kho_ten,ct):
    if kho_ten=='KHO-HONG': raise ValueError('Kế toán gắn tài khoản tồn kho cho kho KHO-HONG')
    return '64181'


@contextmanager
def _cau_hinh(cu=0,kho_diem='KHO-TP',tu=None,bat=1,bo=()):
    f=_f(cu);f.db.get_single_value=lambda *a:bat
    with patch.object(kho,'frappe',f), patch.object(hk,'frappe',f), patch.object(kho,'tk_gia_von',_tk_that), \
         patch.object(kho,'_moc_bat',lambda:tu), patch.object(hk,'_la_bo',lambda ma:ma in bo), \
         patch.object(diem_ban,'ma_theo_quay',return_value='SALES'), \
         patch.object(diem_ban,'theo_ma',return_value={'kho_tang':kho_diem}):
        yield f


def _chuan(d,cu=0,**k):
    with _cau_hinh(cu,**k):
        kho.chuan_bi(d)


def _ghi(d,xet=None,**k):
    """Chạy truoc_ghi_so thật; xet thay phần đếm tồn đã có ca riêng ở bán trừ kho."""
    goi=[]
    def dem(doc):
        goi.append(doc.vgb_tang_kho)
        if xet: hk._bo_tru_kho(doc,xet)
    with _cau_hinh(1,**k), patch.object(hk,'xet_ton',dem):
        kho.truoc_ghi_so(d)
    return goi


@ca('#243 kho: SI mới dùng kho điểm bán và 64181, không kho mặc định nguyên liệu')
def _moi():
    d=_hd();_chuan(d)
    la('marker mới',d.vgb_tang_kho_moi,1)
    la('xuất kho',d.update_stock,1)
    la('đúng kho',d.items[0].warehouse,'KHO-TP')
    la('đúng giá vốn tặng',d.items[0].expense_account,'64181')


@ca('#243 kho: không nhận marker giả trên SI nháp cũ')
def _cu():
    d=_hd(moi=0,vgb_tang_kho_moi=1,update_stock=0);_chuan(d,0)
    la('dùng dấu DB',d.vgb_tang_kho_moi,0)
    la('không tự xuất phiếu cũ',d.update_stock,0)


@ca('#243 kho: đổi tặng sang bán thường gỡ cờ kho và tài khoản tặng')
def _doi():
    d=_hd();_chuan(d)
    d.moi=0;d.vgb_pt_thanh_toan='Tiền mặt';_chuan(d,1)
    la('không xuất thêm',d.update_stock,0)
    la('gỡ 64181',d.items[0].expense_account,None)
    la('gỡ dấu kho',d.vgb_tang_kho,None)
    d.vgb_pt_thanh_toan='Hàng tặng';_chuan(d,1)
    la('đổi lại kiểm kho lại',d.update_stock,1)


@ca('v1262 kho tặng: lô chọn ở kho khác thì bỏ để máy chia lại lô tại kho điểm bán, không chặn lưu')
def _lo():
    d=_hd();d.items[0].batch_no='LO';_chuan(d)
    la('kho và lô',(d.items[0].warehouse,d.items[0].batch_no),('KHO-TP',None))
    d=_hd();d.items[0].batch_no='LO';d.items[0].warehouse='KHO-TP';_chuan(d)
    la('lô chọn đúng kho thì giữ',d.items[0].batch_no,'LO')


@ca('v1262 kho tặng: điểm bán chưa khai kho hoặc kho hỏng vẫn lưu được, ghi sổ được, để trừ bù')
def _khong_chan():
    for kho_diem,chu in (('','chưa khai kho xuất'),('KHO-HONG','KHO-HONG')):
        d=_hd();_chuan(d,kho_diem=kho_diem)
        la('lưu không trừ kho',(d.vgb_tang_kho_moi,d.update_stock,d.vgb_tang_kho),(1,0,None))
        goi=_ghi(d,kho_diem=kho_diem)
        la('không đếm tồn ở kho không có',goi,[])
        la('mang dấu chờ trừ bù',(d.update_stock,d.vgb_tru_kho_ban,d.vgb_chua_tru_kho,d.vgb_tang_cho_gia_von),(0,1,1,1))
        dung('nói đúng lý do',chu in d.vgb_ly_do_chua_tru_kho)


@ca('v1262 kho tặng: đủ hàng thì hoá đơn tự trừ, thiếu hàng thì chờ trừ bù, đều không ném')
def _du_thieu():
    d=_hd();_chuan(d);la('đếm tồn đúng một lần tại kho điểm bán',_ghi(d),['KHO-TP'])
    la('đủ hàng',(d.update_stock,d.vgb_tru_kho_ban,d.vgb_chua_tru_kho,d.vgb_tang_cho_gia_von),(1,1,0,0))
    d=_hd();_chuan(d);_ghi(d,xet='Thiếu hàng: BANH')
    la('thiếu hàng',(d.update_stock,d.vgb_tru_kho_ban,d.vgb_chua_tru_kho,d.vgb_tang_cho_gia_von),(0,1,1,1))


@ca('v1262 kho tặng: kho điểm bán đổi hoặc đổi sang Hàng tặng ngay lúc ghi sổ thì không xuất theo kho cũ')
def _doi_luc_ghi():
    d=_hd();_chuan(d);la('không đếm tồn',_ghi(d,kho_diem='KHO-MOI'),[])
    la('chờ trừ bù',(d.update_stock,d.vgb_chua_tru_kho),(0,1))
    d=_hd(vgb_tang_kho_moi=1,update_stock=1)
    la('không dùng kho nguyên liệu trên dòng',_ghi(d),[]);la('chờ trừ bù 2',(d.update_stock,d.vgb_chua_tru_kho),(0,1))


@ca('v1262 kho tặng: lõi từ chối trừ kho thì lượt ghi lại giữ nguyên dấu và lý do')
def _lui():
    d=_hd(vgb_chua_tru_kho=1,vgb_ly_do_chua_tru_kho='Lõi báo lỗi');d.flags.vgb_lui_tru_kho=True
    _chuan(d);la('không bật lại trừ kho',d.update_stock,0)
    la('không đếm lại tồn',_ghi(d),[])
    la('giữ dấu',(d.vgb_tru_kho_ban,d.vgb_chua_tru_kho,d.vgb_ly_do_chua_tru_kho,d.vgb_tang_cho_gia_von),(1,1,'Lõi báo lỗi',1))


@ca('v1262 kho tặng: bộ sản phẩm được trừ theo thành phần; món không theo dõi tồn không bị đánh dấu thiếu')
def _bo():
    d=_hd();d.items[0].item_code='BO'
    with _cau_hinh(bo=('BO',)) as f:
        goc=f.get_cached_value;f.get_cached_value=lambda dt,ten,o:0 if dt=='Item' else goc(dt,ten,o)
        kho.chuan_bi(d)
    la('bộ vẫn xuất kho',(d.update_stock,d.items[0].expense_account,d.items[0].warehouse),(1,'64181','KHO-TP'))
    d=_hd()
    with _cau_hinh() as f:
        goc=f.get_cached_value;f.get_cached_value=lambda dt,ten,o:0 if dt=='Item' else goc(dt,ten,o)
        kho.chuan_bi(d);kho.truoc_ghi_so(d)
    la('món không tồn kho',(d.update_stock,d.vgb_tru_kho_ban,d.vgb_chua_tru_kho,d.vgb_tang_cho_gia_von),(0,1,0,0))


@ca('v1262 kho tặng: ngày bắt đầu chia đúng 31/12 và 01/01, áp cả đơn nháp lập trước ngày bật')
def _ngay():
    for ngay,moi in (('2026-12-31',0),('2027-01-01',1),('2027-01-02',1)):
        for nhap_cu in (0,1):
            d=_hd(moi=1-nhap_cu,posting_date=ngay);_chuan(d,0,tu='2027-01-01')
            la('%s, nháp cũ %s'%(ngay,nhap_cu),(d.vgb_tang_kho_moi,d.update_stock),(moi,moi))
    d=_hd();_chuan(d,tu='2027-01-01',bat=0);la('ô bật tắt thì ngày không có tác dụng',d.vgb_tang_kho_moi,0)


@ca('v1262 kho tặng: đổi từ tặng sang bán ngay lúc ghi sổ không chặn, giá vốn không vào 64181')
def _sang_ban():
    for bat in (True,False):
        d=_hd();_chuan(d)
        with _cau_hinh(), patch.object(hk,'ban_tru_kho_dang_bat',lambda *a:bat):kho.doi_sang_ban(d)
        la('gỡ dấu tặng',(d.vgb_tang_kho,d.vgb_tang_kho_moi,d.items[0].expense_account,d.update_stock),(None,0,None,0))
        la('chờ trừ bù khi bán trừ kho đang bật',(d.vgb_tru_kho_ban,d.vgb_chua_tru_kho),(1,1) if bat else (None,None))


@ca('#243 kho: phiếu xuất 64181 thiếu nguồn hoặc nguồn SI tự xuất đều chặn')
def _trung():
    for ten in (None,'HD'):
        d=_hd(vgb_hoa_don_tang=ten)
        d.items[0].expense_account='64181';d.items[0].s_warehouse='KHO-TP'
        f=_f();f.get_doc=lambda *a:To(company='CT',vgb_tang_kho_moi=1)
        with patch.object(kho,'frappe',f):
            try: kho.chan_xuat_tay(d)
            except ValueError: pass
            else: dung('phải chặn '+str(ten),False)
            d.vgb_hd_tru_bu='HD'
            try: kho.chan_xuat_tay(d)
            except ValueError: pass
            else: dung('tự khai ô trừ bù vẫn phải chặn',False)
            d.flags.vgb_may_tru_bu=1;kho.chan_xuat_tay(d)


@ca('#243 kho: bán hay tặng dùng tài khoản tồn kho thực tế, không ép tiền tố 155')
def _tk_kho():
    for so,dat in [('152',True),('1551',True),('155',True),('156',True)]:
        f=_f()
        f.get_cached_doc=lambda dt,ten: (To(company='CT',is_group=0,disabled=0,account='TK') if dt=='Warehouse'
            else To(company='CT',is_group=0,disabled=0,root_type='Asset',account_type='Stock',account_currency='VND',account_number=so))
        with patch.object(kho,'frappe',f):
            try: kho.kiem_kho('KHO','CT')
            except ValueError: la('chặn đúng tài khoản '+so,dat,False)
            else: la('chấp nhận đúng tài khoản '+so,dat,True)


@ca('v1265 hai đơn tặng ghi sổ cùng lúc: deadlock làm mất điểm lưu thì vẫn ném đúng lỗi khoá, không ném lỗi SAVEPOINT; lỗi khác giữ nguyên đường cũ')
def _deadlock_mat_diem_luu():
    import importlib, sys, types
    class SI:
        def _save(self): raise self.nem
    def mo(ten,**k):
        m=types.ModuleType(ten); m.__dict__.update(k); return m
    ten='vagabond.hoa_don_hang_tang'
    goi='erpnext.accounts.doctype.sales_invoice.sales_invoice','erpnext.controllers.stock_controller'
    gia={goi[0]:mo(goi[0],SalesInvoice=SI),goi[1]:mo(goi[1],StockController=object)}
    for g in goi:
        for i in range(1,g.count('.')+1): gia['.'.join(g.split('.')[:i])]=mo('.'.join(g.split('.')[:i]))
    class Khoa(Exception): pass
    class Mat(Exception): pass
    hang=SimpleNamespace(_functions=['truoc'])
    def lui(save_point):
        if db.mat: raise Mat(1305,'SAVEPOINT si_x does not exist')
        db.da_lui+=1
    db=SimpleNamespace(mat=1,da_lui=0,get_value=lambda *a,**k:0,savepoint=lambda m:None,rollback=lui,
        before_commit=hang,after_commit=hang,_disable_transaction_control=0)
    with patch.dict(sys.modules,gia):
        cu=sys.modules.pop(ten,None)
        try: mod=importlib.import_module(ten)
        finally:
            sys.modules.pop(ten,None)
            if cu: sys.modules[ten]=cu
    def thu(loi,mat):
        db.mat,hang._functions=mat,['truoc']
        d=mod.HoaDonHangTang.__new__(mod.HoaDonHangTang)
        d.docstatus,d.name,d.nem,d.nap=1,'HD',loi,0
        d.is_new=lambda:False; d.get=lambda *a:None
        d.reload=lambda:setattr(d,'nap',d.nap+1)
        try: d._save()
        except Exception as e: return e,d.nap,db._disable_transaction_control
    with patch.object(mod,'frappe',SimpleNamespace(db=db,generate_hash=lambda length:'x')):
        khoa=Khoa(1213,'Deadlock found')
        la('deadlock mất điểm lưu: đúng lỗi khoá',thu(khoa,1),(khoa,0,0))
        cho=Khoa(1205,'Lock wait timeout')
        la('chờ khoá quá hạn, điểm lưu còn: lùi rồi ném',(thu(cho,0),db.da_lui),((cho,1,0),1))
        khac=ValueError('sai')
        la('lỗi thường mà mất điểm lưu: không giấu',type(thu(khac,1)[0]),Mat)
