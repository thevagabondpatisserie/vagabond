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
    frappe.defaults.set_user_default('Company',tag+'A',user=user)
    for name in frappe.get_all('DefaultValue',filters={'parent':user},pluck='name'):
        nen._DA_TAO.append(('DefaultValue',name))
    frappe.clear_cache(user=user)
    frappe.set_user(user)
    return dict(w,khac=user)


@contextmanager
def _dem():
    dts=('Stock Entry','Stock Entry Detail','Stock Ledger Entry','Bin','Purchase Receipt','Delivery Note','Vagabond Nhan Banh')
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
            nen.la('đúng kho',tt.chi_tiet_ma(tag)['kho'],[{'kho':tag+'A','sl':2.0}])
            _chi_mua_chan(tt.ton_kho,tag+'B')
            _chi_mua_chan(tc.tao_phieu_ve_dung_kho,tag,tag+'A',2)


@nen.ca('B2b3 NHANDC bench: chỉ hàng tới công ty, không mở nhận, GL không đổi')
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
            got=xk.hang_chuyen_ve();nen.la('chỉ công ty A',[r['ma'] for r in got['ds']],[tag+'A'])
            nen.la('chỉ xem',got['ds'][0]['chi_doc'],1)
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
            r=tc.ton_theo_chang();nen.la('chỉ kho A',r['ds'][0]['sl'],2)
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
        with _policy(w,['XKNB'],scope=['XKNB']),_dem(),patch.object(File,'get_content',return_value=b'<svg/>') as doc,patch.object(frappe.local,'response',frappe._dict(),create=True):
            nb.tai_anh(tag,ma=tag)
            nen.la('cách mở theo tên',frappe.local.response.display_content_as,cach_mo_tep(tag+'.svg'))
            doc.assert_called_once()
            _chi_mua_chan(nb.tai_anh,tag,tag+'-KHAC')
            frappe.db.set_value('File',tag+'-F','attached_to_name',tag+'-KHAC',update_modified=False)
            _chi_mua_chan(nb.tai_anh,tag,tag)
            doc.assert_called_once()
            nen.la('không đổi riêng tư',frappe.db.get_value('File',tag+'-F','is_private'),1)
