"""B2b.3: dữ liệu giả riêng trong giao dịch bench, không commit."""
import ast
import importlib
import inspect
import json
from pathlib import Path
from contextlib import contextmanager
from unittest.mock import patch
import frappe
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.thu_quyen_bo_phan_1128 import _user
from vagabond.khung.kiem_that.thu_quyen_b2b2 import _can_cot
from vagabond.khung.kiem_that.thu_quyen_b2b1 import (
    _nguoi_thu, _policy, _chi_mua_fixture, _chi_mua_dem, _chi_mua_chan,
    _chi_mua_doc_rieng, _vai_toan_bo,
)


def _cua():
    goc=Path(__file__).parents[2];ra={}
    for api,row in json.loads((goc/'khung/kiem_thu/cua_doc_b2b3.json').read_text())['api'].items():
        if row['loai']!='cua':continue
        mod,fn=api.rsplit('.',1)
        node=next(n for n in ast.parse((goc/(mod.split('.',1)[1]+'.py')).read_text()).body if isinstance(n,ast.FunctionDef) and n.name==fn)
        cells=[c.args[0].value for c in ast.walk(node) if isinstance(c,ast.Call) and getattr(c.func,'id','')=='kiem_doc_o' and isinstance(c.args[0],ast.Constant)]
        for args in row.get('ca_thu',[{}]):
            cell=({'huy':'XKH','chuyen':'XKD'}[args.get('cua',args.get('loai'))] if len(set(cells))>1 else cells[0])
            ra.setdefault(cell,[]).append((mod,fn,args))
    return ra


@nen.ca('B2b3 bench: mọi cửa trong kiểm kê từ chối khi thu ô trước dữ liệu')
def cac_cua():
    with _nguoi_thu() as w:
        truoc=_vai_toan_bo()
        from vagabond.quyen_vao_thuan import O_THU_DUOC
        with _policy(w,[],scope=O_THU_DUOC):
            for o,ds in _cua().items():
                for mod,fn,provided in ds:
                    f=getattr(importlib.import_module(mod),fn);frappe.is_whitelisted(f)
                    args={k:'B2B3-KHONG-CO' for k,v in inspect.signature(f).parameters.items() if v.default is v.empty and v.kind not in (v.VAR_KEYWORD,v.VAR_POSITIONAL)}
                    args.update(provided)
                    try:frappe.call(f,**args)
                    except frappe.PermissionError as e:
                        nen.la(o+'.'+fn,str(e),'Bạn chưa được vào mục này.');frappe.clear_messages()
                    else:raise AssertionError('Lọt cửa '+o+'.'+fn)
        nen.la('Vai không đổi',_vai_toan_bo(),truoc)


def _nguoi_cong_ty(w, tag):
    """Người và hồ sơ riêng, không gắn lại nhân viên của _the_gioi()."""
    user=_user(tag.lower(),'doc',[],web=True)
    _chi_mua_fixture('Employee',tag+'-NV',employee_name='Nhân viên thử kho',
                    user_id=user,company=tag+'A',status='Active')
    # Frappe đọc khoá viết thường trước, khoá chung của site sẽ thắng nếu đặt 'Company'.
    frappe.defaults.set_user_default('company',tag+'A',user=user)
    for name in frappe.get_all('DefaultValue',filters={'parent':user},pluck='name'):
        nen._DA_TAO.append(('DefaultValue',name))
    frappe.clear_cache(user=user)
    frappe.set_user(user)
    nen.la('công ty của người thử',frappe.defaults.get_user_default('Company'),tag+'A')
    return dict(w,khac=user)


@contextmanager
def _tra_ve():
    """Hộp trả về riêng, trả lại hộp cũ: patch.object xoá hẳn response của phiên."""
    cu=getattr(frappe.local,'response',None)
    frappe.local.response=frappe._dict()
    try:yield
    finally:frappe.local.response=cu if cu is not None else frappe._dict()


@contextmanager
def _dem():
    dts=('Stock Entry','Stock Entry Detail','Stock Ledger Entry','Bin','Purchase Receipt','Delivery Note','Vagabond Nhan Banh','Production Plan','BOM','Material Request','Purchase Order','Vagabond De Xuat Cong Thuc','Vagabond Bill Bep','Hop Dong Ban Hang')
    truoc={d:frappe.db.count(d) for d in dts}
    with _chi_mua_dem(),patch.object(frappe.db,'commit',side_effect=AssertionError('Không commit khi đọc')):yield
    nen.la('Kho và chứng từ không đổi',{d:frappe.db.count(d) for d in dts},truoc)


@nen.ca('B2b3 STOCK bench: tồn thật hai công ty, chỉ đọc và GL không đổi')
def stock():
    from vagabond import tra_ton as tt,ton_chang as tc
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B3-ST-'+frappe.generate_hash(length=10)
        _chi_mua_fixture('Item',tag,item_name='Bánh thử',item_group='Products',stock_uom='Nos',has_batch_no=0)
        for x in ('A','B'):
            _chi_mua_fixture('Company',tag+x,company_name=tag+x,abbr=tag[-5:]+x,default_currency='VND')
            _chi_mua_fixture('Warehouse',tag+x,warehouse_name=tag+x,company=tag+x,is_group=0,disabled=0)
            _chi_mua_fixture('Bin',tag+x,item_code=tag,warehouse=tag+x,actual_qty=2,stock_uom='Nos',stock_value=200)
        w=_nguoi_cong_ty(w,tag)
        with _policy(w,['STOCK'],scope=['STOCK']),_dem(),_chi_mua_doc_rieng({'Warehouse':[tag+'A',tag+'B'],'Bin':[tag+'A',tag+'B'],'Item':[tag]}):
            r=tt.ton_kho(tag+'A');nen.la('đọc tồn',r['ds'][0]['ton'],2)
            nen.la('che giá trị',r['xem_gia_tri'],0)
            nen.la('giữ hai kho',len(tt.chi_tiet_ma(tag)['kho']),2)
            nen.la('đọc kho B',tt.ton_kho(tag+'B')['ds'][0]['ton'],2)
            _chi_mua_chan(tc.tao_phieu_ve_dung_kho,tag,tag+'A',2)


@nen.ca('B2b3 NHANDC bench: giữ kho phụ trách, không mở nhận, GL không đổi')
def nhandc():
    from vagabond import xuat_kho as xk,nhan_dieu_chuyen as ndc
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B3-ND-'+frappe.generate_hash(length=10)
        for x in ('A','B'):
            _chi_mua_fixture('Company',tag+x,company_name=tag+x,abbr=tag[-5:]+x,default_currency='VND')
            _chi_mua_fixture('Warehouse',tag+x,warehouse_name=tag+x,company=tag+x,is_group=0,disabled=0)
            _chi_mua_fixture('Stock Entry',tag+x,company=tag+x,docstatus=1,purpose='Material Transfer',stock_entry_type='Material Transfer',posting_date=frappe.utils.nowdate(),posting_time='10:00:00')
            _chi_mua_fixture('Stock Entry Detail',tag+x,parent=tag+x,parenttype='Stock Entry',parentfield='items',docstatus=1,item_code=tag,item_name='Bánh thử',qty=2,uom='Nos',s_warehouse=tag+x,t_warehouse=tag+x)
        w=_nguoi_cong_ty(w,tag)
        with _policy(w,['NHANDC'],scope=['NHANDC']),_dem(),_chi_mua_doc_rieng({'Warehouse':[tag+'A',tag+'B'],'Stock Entry':[tag+'A',tag+'B'],'Stock Entry Detail':[tag+'A',tag+'B']}),patch.object(xk,'_kho_phu_trach',return_value=[]):
            got=xk.hang_chuyen_ve();nen.la('chưa khai kho',got['co_kho'],0)
            nen.dung('giữ lời nhắc',bool(got['nhac']))
            with patch.object(xk,'_kho_phu_trach',return_value=[tag+'A',tag+'B']):
                nen.la('giữ hai kho',len(xk.hang_chuyen_ve()['ds']),2)
            _chi_mua_chan(ndc.xac_nhan,tag+'A',[])


@nen.ca('B2b3 NBANH bench: sổ thật cùng công ty, thêm ô không nhận hoặc in')
def nbanh():
    from vagabond import nhan_banh as nb
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B3-NB-'+frappe.generate_hash(length=10)
        for x in ('A','B'):
            _chi_mua_fixture('Company',tag+x,company_name=tag+x,abbr=tag[-5:]+x,default_currency='VND')
            _chi_mua_fixture('Warehouse',tag+x,warehouse_name=tag+x,company=tag+x,is_group=0,disabled=0)
        name='NB-%s-%s'%(nb.ma_ngan(tag+'A'),frappe.utils.nowdate())
        _chi_mua_fixture(nb.DT,name,ngay=frappe.utils.nowdate(),diem=tag+'A',ma_diem=nb.ma_ngan(tag+'A'),tinh_trang='Dang nhan')
        _chi_mua_fixture('Item',tag,item_name='Bánh thử nhận',item_group='Products',stock_uom='Nos')
        _chi_mua_fixture('Vagabond Nhan Banh Dong',tag+'-D',parent=name,parenttype=nb.DT,parentfield='dong',idx=1,
                        ma_hang=tag,ten_banh='Bánh thử nhận',so_luong=2,dot=1,so_tem=2,da_in=0)
        w=_nguoi_cong_ty(w,tag)
        with _policy(w,['NBANH'],scope=['NBANH']),_dem(),_chi_mua_doc_rieng({'Warehouse':[tag+'A',tag+'B'],'Material Request':[],'Item':[tag]}),patch.object(nb,'_yeu_cau_ngay',return_value=[]):
            got=nb.bang(diem=tag+'A');nen.la('sổ thật',got['co_so'],1);nen.la('không máy in',got['noi_in'],{})
            nen.la('bánh trên sổ',got['dong'][0]['tong_nhan'],2)
            _chi_mua_chan(nb.bang,None,tag+'B')
            for fn in ('ghi_nhan','in_tem','sua_so','dat_ton_dau','xoa_mon','chot_ngay'):_chi_mua_chan(getattr(nb,fn),None,tag+'A')


def _xuat(o,mod,loai):
    from vagabond import xuat_kho as xk
    _can_cot('Stock Entry','vgb_huy','vgb_muc_dich_xuat')
    dt='Purchase Receipt' if loai=='tra' else ('Delivery Note' if loai=='si' else 'Stock Entry')
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B3-X-'+frappe.generate_hash(length=10)
        dt_con='Stock Entry Detail' if dt=='Stock Entry' else dt+' Item'
        _chi_mua_fixture('Item',tag,item_name='Bánh thử',item_group='Products',stock_uom='Nos')
        for x in ('A','B'):
            _chi_mua_fixture('Company',tag+x,company_name=tag+x,abbr=tag[-5:]+x,default_currency='VND')
        for x in ('A','B','C'):
            # C cùng công ty A nhưng khác loại phiếu: đổi mã không mở được.
            kind=loai if x!='C' else ('chuyen' if loai!='chuyen' else 'huy')
            _chi_mua_fixture(dt,tag+x,company=tag+('A' if x=='C' else x),docstatus=1,posting_date=frappe.utils.nowdate(),
                purpose='Material Transfer' if kind=='chuyen' else 'Material Issue',stock_entry_type='Material Transfer' if kind=='chuyen' else 'Material Issue',
                vgb_muc_dich_xuat=xk.MA_PHUC_VU_BAN if kind=='pv' else ('an_ca' if kind=='nb' else ''),vgb_huy=0,
                is_return=(1 if loai=='tra' else 0) if x!='C' else (0 if loai=='tra' else 1),grand_total=100,total_outgoing_value=100)
            _chi_mua_fixture(dt_con,tag+'-D'+x,parent=tag+x,parenttype=dt,parentfield='items',idx=1,
                item_code=tag,item_name='Bánh thử',qty=2,uom='Nos',stock_uom='Nos',amount=100,rate=50)
        w=_nguoi_cong_ty(w,tag)
        with _policy(w,[o],scope=[o]),_dem(),_chi_mua_doc_rieng({dt:[tag+x for x in ('A','B','C')],dt_con:[tag+'-D'+x for x in ('A','B','C')],'Item':[tag]}):
            kw={'loai':loai} if mod is xk else {}
            got=mod.ds_phieu(**kw);nen.la('đúng công ty '+o,[r['name'] for r in got],[tag+'A'])
            args=(tag+'A',loai) if mod is xk else (tag+'A',)
            detail=mod.chi_tiet(*args)
            nen.la('chi tiết chỉ xem '+o,detail['chi_doc'],1)
            nen.la('ẩn tiền từng dòng '+o,detail['dong'][0]['tien'],None)
            args=(tag+'C',loai) if mod is xk else (tag+'C',)
            _chi_mua_chan(mod.chi_tiet,*args)
            args=(tag+'B',loai) if mod is xk else (tag+'B',)
            _chi_mua_chan(mod.chi_tiet,*args)
            _chi_mua_chan(mod.luu_xuat_huy if mod is xk else mod.luu)
            if mod is xk:_chi_mua_chan(xk.ghi_so_xuat_huy,tag+'A');_chi_mua_chan(xk.luu_dieu_chuyen)
            elif hasattr(mod,'ghi_so'):_chi_mua_chan(mod.ghi_so,tag+'A')


@nen.ca('B2b3 XKH bench: chứng từ thật đúng công ty, ghi và GL không đổi')
def xkh():
    from vagabond import xuat_kho
    _xuat('XKH',xuat_kho,'huy')


@nen.ca('B2b3 XKNB bench: chỉ nội bộ cùng công ty, không ghi và GL không đổi')
def xknb():
    from vagabond import xuat_noi_bo
    _xuat('XKNB',xuat_noi_bo,'nb')


@nen.ca('B2b3 XKPV bench: phiếu phục vụ đúng công ty, không ghi và GL không đổi')
def xkpv():
    from vagabond import xuat_phuc_vu_ban
    _xuat('XKPV',xuat_phuc_vu_ban,'pv')


@nen.ca('B2b3 XKD bench: điều chuyển đúng công ty, không lập và GL không đổi')
def xkd():
    from vagabond import xuat_kho
    _xuat('XKD',xuat_kho,'chuyen')


@nen.ca('B2b3 XKTRA bench: phiếu trả cùng công ty, không lập trả, GL không đổi')
def xktra():
    from vagabond import tra_ncc
    _xuat('XKTRA',tra_ncc,'tra')


@nen.ca('B2b3 XKSI bench: giao hàng đúng công ty, không lập và GL không đổi')
def xksi():
    from vagabond import xuat_ban
    _xuat('XKSI',xuat_ban,'si')


@nen.ca('B2b3 TONCHANG bench: Bin hai công ty, không chuyển kho và GL không đổi')
def tonchang():
    from vagabond import ton_chang as tc
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B3-TC-'+frappe.generate_hash(length=10)
        _chi_mua_fixture('Item',tag,item_name='Bánh thử',item_group='Products',stock_uom='Nos',is_stock_item=1)
        for x in ('A','B'):
            _chi_mua_fixture('Company',tag+x,company_name=tag+x,abbr=tag[-5:]+x,default_currency='VND')
            _chi_mua_fixture('Warehouse',tag+x,warehouse_name=tag+x,company=tag+x,is_group=0,disabled=0)
            _chi_mua_fixture('Bin',tag+x,item_code=tag,warehouse=tag+x,actual_qty=2,stock_uom='Nos')
        w=_nguoi_cong_ty(w,tag)
        with _policy(w,['TONCHANG'],scope=['TONCHANG']),_dem(),_chi_mua_doc_rieng({'Warehouse':[tag+'A',tag+'B'],'Bin':[tag+'A',tag+'B'],'Item':[tag],'BOM':[]}),patch.object(tc,'kho_cua_bep',return_value=[{'kho':tag+x,'bep':'baker','chang':'thanh_pham'} for x in ('A','B')]),patch.object(tc,'_chang_theo_bom',return_value={tag:'thanh_pham'}):
            r=tc.ton_theo_chang();nen.la('giữ hai kho',r['ds'][0]['sl'],4)
            nen.la('không lập',r['lap_duoc'],0)
            _chi_mua_chan(tc.tao_phieu_ve_dung_kho,tag,tag+'A',2)


@nen.ca('B2b3 ảnh bench: File và món thuộc phiếu thật, đổi liên kết bị chặn, không đổi quyền tệp')
def anh():
    from frappe.core.doctype.file.file import File
    from vagabond import xuat_noi_bo as nb
    from vagabond.quyen_vao import cach_mo_tep
    _can_cot('Stock Entry','vgb_huy','vgb_muc_dich_xuat')
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B3-ANH-'+frappe.generate_hash(length=10)
        _chi_mua_fixture('Company',tag+'A',company_name=tag+'A',abbr=tag[-5:],default_currency='VND')
        url='/private/files/'+tag+'.svg'
        _chi_mua_fixture('Item',tag,item_name='Bánh thử ảnh',item_group='Products',stock_uom='Nos',image=url)
        _chi_mua_fixture('Stock Entry',tag,company=tag+'A',purpose='Material Issue',vgb_muc_dich_xuat='an_ca',vgb_huy=0,docstatus=1,posting_date=frappe.utils.nowdate())
        _chi_mua_fixture('Stock Entry Detail',tag+'-D',parent=tag,parenttype='Stock Entry',parentfield='items',item_code=tag,qty=2)
        _chi_mua_fixture('File',tag+'-F',file_name=tag+'.svg',file_url=url,is_private=1,attached_to_doctype='Item',attached_to_name=tag)
        w=_nguoi_cong_ty(w,tag)
        with _policy(w,['XKNB'],scope=['XKNB']),_dem(),patch.object(File,'get_content',return_value=b'<svg/>') as doc,_tra_ve():
            nb.tai_anh(tag,ma=tag)
            nen.la('cách mở theo tên',frappe.local.response.display_content_as,cach_mo_tep(tag+'.svg'))
            doc.assert_called_once()
            _chi_mua_chan(nb.tai_anh,tag,tag+'-KHAC')
            frappe.db.set_value('File',tag+'-F','attached_to_name',tag+'-KHAC',update_modified=False)
            _chi_mua_chan(nb.tai_anh,tag,tag)
            doc.assert_called_once()
            nen.la('không đổi riêng tư',frappe.db.get_value('File',tag+'-F','is_private'),1)


@nen.ca('B2b3 KHSX bench: đọc kế hoạch giả, không lập hoặc tạo lệnh, GL giữ nguyên')
def khsx():
    from vagabond import ke_hoach_sx as m
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B3-KH-'+frappe.generate_hash(length=10)
        for x in ('A','B'):
            _chi_mua_fixture('Company',tag+x,company_name=tag+x,abbr=tag[-5:]+x,default_currency='VND')
            _chi_mua_fixture('Production Plan',tag+'-PP-'+x,company=tag+x,posting_date=frappe.utils.nowdate(),docstatus=0,status='Draft',total_planned_qty=2)
        w=_nguoi_cong_ty(w,tag)
        with _policy(w,['KHSX'],scope=['KHSX']),_dem(),_chi_mua_doc_rieng({'Production Plan':[tag+'-PP-A',tag+'-PP-B'],'Production Plan Item':[], 'BOM':[], 'Warehouse':[], 'Item':[]}):
            r=m.xem(ten=tag+'-PP-A');nen.la('đọc phiếu',r['ten'],tag+'-PP-A')
            nen.la('chỉ đọc',r['chi_doc'],1)
            _chi_mua_chan(m.xem,None,tag+'-PP-B')
            _chi_mua_chan(m.lap)
            _chi_mua_chan(m.chot,tag+'-PP-A')
            _chi_mua_chan(m.tao_lenh,tag+'-PP-A','DONG-THU')


@nen.ca('B2b3 INGIAY bench: công thức thật cùng công ty, không lập, chứng từ giữ nguyên')
def ingiay():
    from vagabond import giay_bep as g,cong_thuc as ct
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B3-IG-'+frappe.generate_hash(length=10);mon=[]
        for i,x in enumerate(('A','B')):
            _chi_mua_fixture('Company',tag+x,company_name=tag+x,abbr=tag[-5:]+x,default_currency='VND')
            from vagabond.khung.kiem_that.thu_giay_bep_929 import _ma_btp
            ma=_ma_btp();mon.append(ma)
            _chi_mua_fixture('Item',ma,item_name='Kem thử '+x,item_group='Products',stock_uom='Gram',disabled=0)
            _chi_mua_fixture('BOM',tag+x,item=ma,company=tag+x,uom='Gram',quantity=100,is_active=1,is_default=1,docstatus=1)
        w=_nguoi_cong_ty(w,tag)
        with _policy(w,['INGIAY'],scope=['INGIAY']),_dem(),_chi_mua_doc_rieng({'BOM':[tag+'A',tag+'B'],'Item':mon}):
            r=g.danh_sach_btp()['ds'];nen.la('một công thức công ty A',len(r),1)
            nen.dung('đọc bản giấy',bool(g.tep_in('so_lenh')['html']))
            _chi_mua_chan(ct.tao_moi,'MON-THU',1)


@nen.ca('B2b3 BILLBEP bench: bill thuộc phiếu công ty, không in lại, chứng từ giữ nguyên')
def billbep():
    from vagabond import in_bep as m
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B3-BB-'+frappe.generate_hash(length=10)
        for x in ('A','B'):
            _chi_mua_fixture('Company',tag+x,company_name=tag+x,abbr=tag[-5:]+x,default_currency='VND')
            _chi_mua_fixture('Material Request',tag+'-MR-'+x,company=tag+x,material_request_type='Manufacture',docstatus=1,schedule_date=frappe.utils.nowdate())
            _chi_mua_fixture(m.BILL,tag+'-BILL-'+x,phieu=tag+'-MR-'+x,bep='Pastry',loai='Mới',lan=1,trang_thai='Đã in',loi='Liên hệ thử cần che')
        w=_nguoi_cong_ty(w,tag)
        with _policy(w,['BILLBEP'],scope=['BILLBEP']),_dem(),_chi_mua_doc_rieng({'Material Request':[tag+'-MR-A',tag+'-MR-B'],m.BILL:[tag+'-BILL-A',tag+'-BILL-B'],'Material Request Item':[],m.MAY:[]}):
            r=m.danh_sach();nen.la('bill công ty A',[d['name'] for d in r['ds']],[tag+'-BILL-A'])
            nen.la('che lời tự do',r['ds'][0]['loi'],'')
            _chi_mua_chan(m.in_lai,tag+'-BILL-A')
            _chi_mua_chan(m.in_thu,'Pastry')


@nen.ca('B2b3 CTBOM bench: công thức hai công ty, che giá và không ghi sổ')
def ctbom():
    from vagabond import cong_thuc as m
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B3-CT-'+frappe.generate_hash(length=10)
        _chi_mua_fixture('Item',tag,item_name='Bánh thử',item_group='Products',stock_uom='Nos')
        for x in ('A','B'):
            _chi_mua_fixture('Company',tag+x,company_name=tag+x,abbr=tag[-5:]+x,default_currency='VND')
            _chi_mua_fixture('BOM',tag+x,company=tag+x,item=tag,item_name='Bánh thử',quantity=1,uom='Nos',docstatus=1,is_active=1,is_default=1,total_cost=98765)
            _chi_mua_fixture('BOM Item',tag+'-D-'+x,parent=tag+x,parenttype='BOM',parentfield='items',item_code=tag,item_name='Bánh thử',qty=2,uom='Nos',rate=100,amount=200)
        w=_nguoi_cong_ty(w,tag)
        with _policy(w,['CTBOM'],scope=['CTBOM']),_dem(),_chi_mua_doc_rieng({'BOM':[tag+'A',tag+'B'],'BOM Item':[tag+'-D-A',tag+'-D-B'],'Item':[tag],'Version':[],'Comment':[]}):
            r=m.chi_tiet(tag+'A');nen.la('đọc dòng',r['dong'][0]['sl'],2)
            nen.la('che giá',r['gia_von'],None)
            _chi_mua_chan(m.chi_tiet,tag+'B')
            _chi_mua_chan(m.ghi_so,tag+'A')
            _chi_mua_chan(lambda: m.xuat_excel(bom=tag+'A'))
            _chi_mua_chan(m.banh_trong_hop,tag)
            _chi_mua_chan(m.tao_moi,tag,1)


@nen.ca('B2b3 DXCT bench: phiếu theo người lập, ảnh quan hệ thật, AI và ghi không mở')
def dxct():
    from vagabond import de_xuat_cong_thuc as m,doc_so_cong_thuc as ai
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B3-DX-'+frappe.generate_hash(length=10)
        for x in ('A','B'):
            _chi_mua_fixture('Company',tag+x,company_name=tag+x,abbr=tag[-5:]+x,default_currency='VND')
        w=_nguoi_cong_ty(w,tag)
        user=w['khac'];frappe.set_user('Administrator')
        _chi_mua_fixture('BOM',tag,company=tag+'A',item=tag,quantity=1)
        _chi_mua_fixture(m.DT,tag,bom_goc=tag,nguoi_de_xuat=user,loai='Mới',ten_banh='Bánh thử',trang_thai='Nháp',du_lieu=json.dumps({'sizes':['16'],'dong':[{'id':'d1','ma':'NL-THU','gram':{'16':2},'bank_account':'KIN-THU'}]}),anh_so=json.dumps(['/private/files/'+tag+'.svg']))
        _chi_mua_fixture('File',tag,file_name=tag+'.svg',file_url='/private/files/'+tag+'.svg',is_private=1,attached_to_doctype=m.DT,attached_to_name=tag)
        frappe.set_user(user)
        with _policy(w,['DXCT'],scope=['DXCT']),_dem(),_chi_mua_doc_rieng({m.DT:[tag],'Employee':[tag+'-NV']}):
            r=m.chi_tiet(tag);nen.la('đọc dòng',r['du_lieu']['dong'][0]['gram']['16'],2)
            nen.dung('không lộ trường lạ','KIN-THU' not in str(r))
            _chi_mua_chan(m.luu,tag)
            _chi_mua_chan(m.gui,tag)
            _chi_mua_chan(ai.doc_anh,[])
            for fn,args in [(m.tu_cong_thuc,(tag,)),(m.goi_y_ma,('Bột',)),(m.goi_y_size_dong,({},[])),(m.gia_ma,(tag,))]:
                _chi_mua_chan(fn,*args)
            from frappe.core.doctype.file.file import File
            with patch.object(File,'get_content',return_value=b'<svg/>'),_tra_ve():
                m.tai_anh(tag);nen.la('ảnh đúng phiếu',frappe.local.response.filecontent,b'<svg/>')
                frappe.db.set_value('File',tag,'attached_to_name',tag+'-KHAC',update_modified=False)
                _chi_mua_chan(m.tai_anh,tag)
            nen.la('giữ quyền riêng tư',frappe.db.get_value('File',tag,'is_private'),1)


@nen.ca('B2b3 TIEC bench: hợp đồng có xuất kho cùng công ty, che tiền, không xuất thêm')
def tiec():
    from vagabond import tiec as m
    for dt,fields in [('Stock Entry',['vgb_hop_dong']),('Hop Dong Ban Hang',['vgb_du_an'])]:
        _can_cot(dt,*fields)
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B3-TI-'+frappe.generate_hash(length=10)
        for x in ('A','B'):
            _chi_mua_fixture('Company',tag+x,company_name=tag+x,abbr=tag[-5:]+x,default_currency='VND')
            _chi_mua_fixture('Hop Dong Ban Hang',tag+x,ten='Tiệc thử',loai='Event - Catering',trang_thai='Đang thực hiện',ngay_su_kien=frappe.utils.nowdate(),gia_tri=98765,dia_diem_giao='Liên hệ thử')
            _chi_mua_fixture('Stock Entry',tag+x,company=tag+x,vgb_hop_dong=tag+x,docstatus=1,posting_date=frappe.utils.nowdate(),total_outgoing_value=98765)
            _chi_mua_fixture('Stock Entry Detail',tag+'-D'+x,parent=tag+x,parenttype='Stock Entry',parentfield='items',item_code=tag,item_name='Bánh thử',qty=2,uom='Nos',amount=98765)
        w=_nguoi_cong_ty(w,tag)
        with _policy(w,['TIEC'],scope=['TIEC']),_dem(),_chi_mua_doc_rieng({'Hop Dong Ban Hang':[tag+'A',tag+'B'],'Stock Entry':[tag+'A',tag+'B'],'Stock Entry Detail':[tag+'-DA',tag+'-DB']}):
            r=m.chi_tiet_tiec(tag+'A');nen.la('đọc dòng',r['phieu'][0]['dong'][0]['sl'],2)
            nen.la('che tiền',r['phieu'][0]['gia_tri'],None)
            _chi_mua_chan(m.chi_tiet_tiec,tag+'B');_chi_mua_chan(m.xuat_nvl)
            nen.la('che lãi lỗ',m.lai_lo(tag+'A')['doanh_thu'],None)


@nen.ca('B2b3 GOMMUA bench: phiếu yêu cầu hai công ty, không chốt đơn và không đổi GL')
def gommua():
    from vagabond import gom_mua as m
    _can_cot('Material Request Item','nguoi_duyet_dong','duyet_luc','sl_duyet')
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B3-GM-'+frappe.generate_hash(length=10)
        _chi_mua_fixture('Item',tag,item_name='Bột thử',item_group='Products',stock_uom='Nos')
        for x in ('A','B'):
            _chi_mua_fixture('Company',tag+x,company_name=tag+x,abbr=tag[-5:]+x,default_currency='VND')
            _chi_mua_fixture('Material Request',tag+x,company=tag+x,material_request_type='Purchase',docstatus=1,status='Pending',schedule_date=frappe.utils.nowdate())
            _chi_mua_fixture('Material Request Item',tag+'-D'+x,parent=tag+x,parenttype='Material Request',parentfield='items',item_code=tag,item_name='Bột thử',qty=2,stock_qty=2,ordered_qty=0,conversion_factor=1,stock_uom='Nos',uom='Nos',schedule_date=frappe.utils.nowdate())
        w=_nguoi_cong_ty(w,tag)
        with _policy(w,['GOMMUA'],scope=['GOMMUA']),_dem(),_chi_mua_doc_rieng({'Material Request':[tag+'A',tag+'B'],'Item':[tag]}):
            r=m.ds();nen.la('một phiếu công ty',r['so_phieu'],1)
            nen.la('số mua',r['nhom'][0]['mon'][0]['xin'],2)
            nen.la('che giá',r['nhom'][0]['mon'][0]['gia'],None)
            _chi_mua_chan(m.tim_ncc)
            _chi_mua_chan(m.chot,'NCC-THU',[])


@nen.ca('B2b3 KHMUA bench: kế hoạch chung, tồn/công thức công ty, Excel che giá và không lập')
def khmua():
    from vagabond import ke_hoach_mua as m,kho_san_xuat as ksx
    import base64,io,openpyxl
    _can_cot('Vagabond Mua Vu Dong','du_ban','du_ban_luc')
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B3-KM-'+frappe.generate_hash(length=10)
        for ma in (tag,tag+'-NL'):
            _chi_mua_fixture('Item',ma,item_name='Bánh thử' if ma==tag else 'Bột thử',item_group='Products',stock_uom='Nos',purchase_uom='Nos',is_stock_item=1)
        for x in ('A','B'):
            _chi_mua_fixture('Company',tag+x,company_name=tag+x,abbr=tag[-5:]+x,default_currency='VND')
            _chi_mua_fixture('Warehouse',tag+x,warehouse_name=tag+x,company=tag+x,is_group=0,disabled=0)
            _chi_mua_fixture('Bin',tag+x,item_code=tag+'-NL',warehouse=tag+x,actual_qty=2 if x=='A' else 100,stock_uom='Nos')
            _chi_mua_fixture('BOM',tag+x,company=tag+x,item=tag,quantity=1,is_active=1,is_default=1,docstatus=1)
            _chi_mua_fixture('BOM Item',tag+'-D'+x,parent=tag+x,parenttype='BOM',parentfield='items',item_code=tag+'-NL',stock_qty=3,qty=3,conversion_factor=1,uom='Nos')
        _chi_mua_fixture('Vagabond Mua Vu',tag,ten_mua='Mùa thử',tinh_trang='Dang ban',tu_ngay=frappe.utils.nowdate(),den_ngay=frappe.utils.nowdate())
        _chi_mua_fixture('Vagabond Mua Vu Dong',tag,parent=tag,parenttype='Vagabond Mua Vu',parentfield='dong',ma_hang=tag,ten_banh='Bánh thử',du_ban=10,du_ban_luc=frappe.utils.now_datetime(),san_xuat=2)
        w=_nguoi_cong_ty(w,tag)
        with _policy(w,['KHMUA'],scope=['KHMUA']),_dem(),patch.object(ksx,'KHO_GOC',tag+'A'),_chi_mua_doc_rieng({'Vagabond Mua Vu':[tag],'BOM':[tag+'A',tag+'B'],'BOM Item':[tag+'-DA',tag+'-DB'],'Item':[tag,tag+'-NL'],'UOM Conversion Detail':[]}):
            r=m.xem(tag);nen.la('nhu cầu',r['nvl'][0]['can'],24)
            nen.la('tồn công ty',r['nvl'][0]['ton'],2)
            nen.la('che giá',r['nvl'][0]['gia_mua'],None)
            wb=openpyxl.load_workbook(io.BytesIO(base64.b64decode(m.xuat_excel(tag)['b64'])),read_only=True,data_only=True)
            row=list(wb[m.TEN_SHEET_NVL].values)[1];nen.la('Excel che giá',row[14:16],(None,None))
            _chi_mua_chan(m.luu_du_ban,tag,[]);_chi_mua_chan(m.tao_yeu_cau_mua,tag,[])


@nen.ca('B2b3 PO bench: hai công ty, số lượng thật, không tải hồ sơ/lập/duyệt; GL không đổi')
def po():
    from vagabond import mua_hang as m, bao_gia_mua as bg, sua_don_mua, don_mua_cho, nhan_du, ten_ho_so
    from frappe.core.doctype.file.file import File
    with _nguoi_thu() as w:
        frappe.set_user('Administrator');tag='B2B3-PO-'+frappe.generate_hash(length=10)
        _chi_mua_fixture('Supplier',tag,supplier_name='Nhà cung cấp thử',supplier_group='All Supplier Groups',supplier_type='Company')
        _chi_mua_fixture('Item',tag,item_name='Bột thử',item_group='Products',stock_uom='Nos')
        for x in ('A','B'):
            _chi_mua_fixture('Company',tag+x,company_name=tag+x,abbr=tag[-5:]+x,default_currency='VND')
            _chi_mua_fixture('Purchase Order',tag+x,company=tag+x,supplier=tag,supplier_name='Nhà cung cấp thử',
                transaction_date=frappe.utils.nowdate(),schedule_date=frappe.utils.nowdate(),docstatus=1,status='To Receive and Bill',
                currency='VND',grand_total=987650,net_total=987650,total_qty=10,per_received=30,per_billed=0,terms='Thông tin thử đang che')
            _chi_mua_fixture('Purchase Order Item',tag+'-D-'+x,parent=tag+x,parenttype='Purchase Order',parentfield='items',idx=1,
                item_code=tag,item_name='Bột thử',qty=10,received_qty=3,uom='Nos',stock_uom='Nos',conversion_factor=1,rate=98765,amount=987650)
        _chi_mua_fixture('File',tag,file_name=tag+'.txt',file_url='/private/files/'+tag+'.txt',is_private=1,
            attached_to_doctype='Purchase Order',attached_to_name=tag+'A')
        w=_nguoi_cong_ty(w,tag)
        with _policy(w,['PO'],scope=['PO']),_dem(),_chi_mua_doc_rieng({'Purchase Order':[tag+'A',tag+'B'],'Purchase Order Item':[tag+'-D-A',tag+'-D-B'],'Item':[tag]}):
            r=m.ds_po(0);nen.la('chỉ công ty A',[d['name'] for d in r['don']],[tag+'A'])
            r=m.xem_po(tag+'A');nen.la('đọc số lượng thật',(r['mon'][0]['sl'],r['mon'][0]['da_nhan'],r['mon'][0]['con_lai']),(10,3,7))
            nen.dung('không giá/hồ sơ/người lập',not {'tong','ho_so','owner','hoa_don','phieu_nhap','gui_thu','ghi_chu'} & set(r))
            _chi_mua_chan(m.xem_po,tag+'B')
            for fn,args in [(bg.tai_bo,(tag+'A',)),(bg.xac_nhan,(tag+'A',)),(bg.them_ho_so,(tag+'A',[])),(bg.doc_bao_gia,([],)),
                            (sua_don_mua.sua,(tag+'A',tag+'-D-A',1)),(don_mua_cho.hen_lai,(tag+'A','2099-01-03')),(nhan_du.duyet,(tag+'A',))]:
                _chi_mua_chan(fn,*args)
            with patch.object(File,'get_content',side_effect=AssertionError('Không đọc bytes hồ sơ')):
                _chi_mua_chan(lambda: ten_ho_so.mo(tep=tag))
        with _policy(w,[],scope=['PO']),_dem():
            _chi_mua_chan(m.ds_po)
            _chi_mua_chan(m.xem_po,tag+'A')
            _chi_mua_chan(bg.tai_bo,tag+'A')


@nen.ca('B2b3 kho bench: thêm ô không mở sáu cửa phụ phục vụ lập phiếu')
def cua_phu_kho():
    from vagabond import nhan_banh as nb, xuat_ban as xb, tra_ncc as tr, xuat_phuc_vu_ban as pv
    with _nguoi_thu() as w:
        with _dem():
            for cell,fn,args in [('NBANH',nb.tim_mon,()),('NBANH',nb.mon_hay_nhan,()),
                                 ('XKSI',xb.tim_khach,()),('XKTRA',tr.phieu_cua_ncc,()),
                                 ('XKTRA',tr.dong_cua_phieu,('PHIEU-THU-KHONG-CO',)),('XKPV',pv.bang_dem,())]:
                with _policy(w,[cell],scope=[cell]):
                    _chi_mua_chan(fn,*args)
