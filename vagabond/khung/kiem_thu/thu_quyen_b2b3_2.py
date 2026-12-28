"""Cửa đọc sản xuất và thu mua: dữ liệu có dòng, vai cũ và phạm vi mới."""
import copy
import json
import types
from contextlib import contextmanager, ExitStack
from pathlib import Path
from unittest.mock import patch
import frappe
from vagabond import ncc
from vagabond.khung.kiem_thu.nen import ca
from vagabond.khung.kiem_thu.thu_quyen_b2b1 import _world, CU_12
from vagabond.khung.kiem_thu.thu_quyen_chi_mua import Dong, bi_chan, khop


def nen_cu(mod):
    data=json.loads(Path(__file__).with_name('mau_b2b3_2.json').read_text())[mod.__name__.split('.')[-1]]
    old=types.ModuleType('nen_b2b3_2');old.__dict__.update(mod.__dict__)
    exec('\n\n'.join(data.values()),old.__dict__)
    return old


@contextmanager
def du_lieu(rows):
    """Bảng giả chọn trường như DB; chốt truy vấn và cấm ghi trong cửa đọc."""
    calls=[]
    def all_(dt,filters=None,fields=None,pluck=None,**kw):
        calls.append(('all',dt,copy.deepcopy(filters),fields,pluck,kw))
        out=[copy.deepcopy(r) for r in rows.get(dt,[]) if khop(r,filters or {})]
        if pluck:return [r.get(pluck) for r in out]
        return [Dong({f:r.get(f) for f in fields}) for r in out] if fields and fields!=['*'] else out
    def val(dt,key,fields=None,**kw):
        calls.append(('value',dt,copy.deepcopy(key),fields,kw))
        out=[r for r in rows.get(dt,[]) if khop(r,key if isinstance(key,dict) else {'name':key})]
        if not out:return None
        if isinstance(fields,(list,tuple)):
            return Dong({f:out[0].get(f) for f in fields}) if kw.get('as_dict') else [out[0].get(f) for f in fields]
        return out[0].get(fields or 'name')
    def doc(dt,name):
        calls.append(('doc',dt,name))
        r=copy.deepcopy(next(r for r in rows.get(dt,[]) if r['name']==name))
        return obj(r)
    with ExitStack() as st:
        st.enter_context(patch.object(frappe,'get_all',side_effect=all_))
        st.enter_context(patch.object(frappe,'get_list',side_effect=all_,create=True))
        st.enter_context(patch.object(frappe.db,'get_value',side_effect=val))
        st.enter_context(patch.object(frappe.db,'exists',side_effect=lambda dt,k:bool(val(dt,k))))
        st.enter_context(patch.object(frappe,'get_doc',side_effect=doc))
        st.enter_context(patch.object(frappe.db,'commit',side_effect=AssertionError('đọc không commit')))
        st.enter_context(patch.object(frappe.db,'set_value',side_effect=AssertionError('đọc không ghi')))
        from vagabond import ncc
        st.enter_context(patch.object(ncc,'_cong_ty_doc',return_value='CT-A'))
        yield calls


def obj(r):
    d={k:[obj(x) if isinstance(x,dict) else x for x in v] if isinstance(v,list) else v for k,v in r.items()}
    out=types.SimpleNamespace(**d);out.get=d.get;out.as_dict=lambda:d
    return out


@contextmanager
def khsx_data(mod):
    rows={'Production Plan':[], 'Warehouse':[Dong(name='KHO-'+x,company='CT-'+x) for x in ('A','B')]}
    for x in ('A','B'):
        rows['Production Plan'].append(Dong(name='PP-'+x,company='CT-'+x,vgb_ngay_bep='2099-01-01',docstatus=0,status='Draft',vgb_tu_dong=0,total_planned_qty=2,
            po_items=[Dong(name='DONG-'+x,item_code='BANH-THU',item_name='Bánh thử',stock_uom='Cái',planned_qty=2,warehouse='KHO-'+x)],sub_assembly_items=[],mr_items=[],material_requests=[]))
    with du_lieu(rows) as calls,patch.dict(mod.__dict__,{
        '_kho_bep':lambda:['KHO-A','KHO-B'],'_thanh_phan_bom':lambda *a:{},'_ho_so_cua':lambda *a:{'BANH-THU':{'anh':'/private/files/thu.png','ten':'Bánh thử','quan_ton':1}},
        '_bep_cua_nhieu':lambda *a:{},'_ton_hien_tai':lambda ma,kho:{'BANH-THU':len(kho)*2},'_ton_dau_ngay':lambda *a:{},'_ton_kho_goc':lambda *a:{},
        '_chang_cua':lambda *a,**k:{},'_kho_dich_cua':lambda *a:'KHO-A','_ma_cua_bom':lambda *a:{},'_cac_kho_chon':lambda:['KHO-A','KHO-B']}):
        yield calls,rows


@ca('B2b3 KHSX: thu trước dữ liệu, thêm đọc phiếu công ty, tồn và thao tác giữ vai cũ')
def khsx():
    from vagabond import ke_hoach_sx as m
    with _world(scope=['KHSX']),patch.object(ncc,'_cong_ty_doc',side_effect=AssertionError('phạm vi trước cửa')),patch.object(frappe,'get_doc',side_effect=AssertionError('trước cửa')):
        for fn,args in [(m.xem,()),(m.ds_phieu,()),(m.ton_dong,()),(m.tinh_hinh_giu_cho,())]:bi_chan(fn,*args)
    with _world(['KHSX'],scope=['KHSX']),khsx_data(m):
        r=m.xem(ten='PP-A');assert r['thanh_pham'][0]['can']==2 and r['chi_doc']
        assert r['cac_kho']==['KHO-A'] and r['thanh_pham'][0]['ton_nay']==2
        assert r['thanh_pham'][0]['anh']==''
        bi_chan(m.xem,ten='PP-B');assert [d['ten'] for d in m.ds_phieu()]==['PP-A']
        for fn,args in [(m.lap,()),(m.chot,('PP-A',)),(m.tao_lenh,('PP-A','DONG-A')),(m.dat_ton,('BANH-THU','KHO-A',3)),(m.xin_chuyen_nvl,('PP-A',))]:bi_chan(fn,*args)
    with _world(['KHSX'],scope=['KHSX']),khsx_data(m),patch.object(frappe.db,'sql',return_value=[Dong(name='MR-A',schedule_date='2026-01-01',item_code='BANH-THU',con_lai=2)]) as sql:
        assert m.ton_dong()['so_dong']==1
        assert 'mr.company = %(cong_ty)s' in sql.call_args.args[0] and sql.call_args.args[1]['cong_ty']=='CT-A'


@ca('B2b3 KHSX: nền có dữ liệu, lỗi, truy vấn và vai cũ khi áp dụng giữ nguyên')
def khsx_nen():
    from vagabond import ke_hoach_sx as m
    old=nen_cu(m)
    for scope in ([],CU_12,['KHSX']):
        for fn,kw in [('xem',{'ten':'PP-A'}),('ds_phieu',{})]:
            out=[]
            for mod in (old,m):
                with _world(['KHSX'],scope=scope,roles=['Manufacturing User']),khsx_data(mod) as (calls,_):out.append((getattr(mod,fn)(**kw),copy.deepcopy(calls)))
            assert out[0]==out[1],fn
    for scope in ([],CU_12):
        with _world(scope=scope):assert bi_chan(old.xem)==bi_chan(m.xem)
    # Lõi tính tồn của lệnh vẫn dùng được khi cửa kế hoạch bị thu.
    with _world(scope=['KHSX']),du_lieu({'Bin':[Dong(item_code='BANH-THU',warehouse='KHO-A',actual_qty=2)]}):
        assert m._ton_hien_tai(['BANH-THU'],['KHO-A'])=={'BANH-THU':2}


@contextmanager
def giay_data():
    rows={'BOM':[Dong(name='BOM-'+x,company='CT-'+x,item='BTPB9000'+str(i+1),uom='Gram',is_default=1,is_active=1,docstatus=1,quantity=100,items=[]) for i,x in enumerate(('A','B'))],
          'Item':[Dong(name='BTPB9000'+str(i+1),item_name='Kem thử '+x,disabled=0,image='/private/files/thu.png') for i,x in enumerate(('A','B'))]}
    with du_lieu(rows) as calls:
        yield calls


@ca('B2b3 INGIAY: mọi cửa bị thu, thêm đọc công thức công ty, không mở ghi và giữ lõi')
def ingiay():
    from vagabond import giay_bep as g,cong_thuc as ct
    funcs=[(g.danh_sach_btp,()),(g.danh_sach_thanh_pham,()),(g.danh_sach_mon_huong_dan,()),(g.tep_in,('so_lenh',)),(g.tep_bo_banh,('2026-01-01','BANH-THU')),(g.tom_tat_ycsx,('2026-01-01',)),(g.tep_ycsx,('2026-01-01','so_lenh')),(g.tep_can_me_chon,())]
    with _world(scope=['INGIAY']),patch.object(ncc,'_cong_ty_doc',side_effect=AssertionError('phạm vi trước cửa')),patch.object(frappe,'get_all',side_effect=AssertionError('trước dữ liệu')):
        for fn,args in funcs:bi_chan(fn,*args)
    with _world(['INGIAY'],scope=['INGIAY']),giay_data():
        r=g.danh_sach_btp()['ds'];assert [d['ma'] for d in r]==['BTPB90001'] and not r[0]['anh']
        assert 'html' in g.tep_in('so_lenh')
        bi_chan(g.tep_in,'can_me_in_san','BTPB90002')
        bi_chan(ct.tao_moi,'BTPB90001',100)
    with _world(scope=['INGIAY']),giay_data():assert len(g._btp_dang_dung())==2
    with _world(['INGIAY'],scope=['INGIAY']),du_lieu({}),patch.object(frappe.db,'sql',side_effect=[[],[(0,)]]) as sql:
        g._ycsx('2026-01-01',cong_ty='CT-A')
        for c in sql.call_args_list:assert 'mr.company = %s' in c.args[0] and c.args[1][-1]=='CT-A'


@ca('B2b3 INGIAY: có dữ liệu, lỗi và truy vấn nền không đổi kể cả vai cũ có ô')
def ingiay_nen():
    from vagabond import giay_bep as g
    old=nen_cu(g)
    for scope in ([],CU_12,['INGIAY']):
        out=[]
        for mod in (old,g):
            with _world(['INGIAY'],scope=scope,roles=['Manufacturing User']),giay_data() as calls:
                out.append((mod.danh_sach_btp(),mod.tep_in('so_lenh'),copy.deepcopy(calls)))
        assert out[0]==out[1]
    for scope in ([],CU_12):
        with _world(scope=scope):assert bi_chan(old.danh_sach_btp)==bi_chan(g.danh_sach_btp)


@contextmanager
def bill_data(mod):
    rows={mod.BILL:[Dong(name='BILL-'+x,phieu='MR-'+x,bep='Pastry',loai='Mới',lan=1,trang_thai='Đã in',creation='2099-01-01',in_luc='2099-01-01',loi='Liên hệ kín',nguoi_in_lai='Người thử') for x in ('A','B')],
          'Material Request':[Dong(name='MR-'+x,company='CT-'+x,material_request_type='Manufacture',schedule_date='2099-01-01',docstatus=1,nguoi_yeu_cau='Liên hệ kín') for x in ('A','B')],
          'Material Request Item':[Dong(parent='MR-'+x,item_name='Bánh thử',item_code='BANH-THU',qty=2) for x in ('A','B')]}
    with du_lieu(rows) as calls,patch.dict(mod.__dict__,{'_anh_mon':lambda *a:{},'_ds_may':lambda:[],'_tinh_trang_hop':lambda:{}}),patch.object(frappe,'get_meta',return_value=types.SimpleNamespace(has_field=lambda f:True),create=True):
        yield calls


@ca('B2b3 BILLBEP: đọc công ty, che liên hệ, không in hoặc đánh dấu, giữ tiến trình in')
def billbep():
    from vagabond import in_bep as m
    with _world(scope=['BILLBEP']),patch.object(ncc,'_cong_ty_doc',side_effect=AssertionError('phạm vi trước cửa')),patch.object(frappe,'get_all',side_effect=AssertionError('trước cửa')):bi_chan(m.danh_sach)
    with _world(['BILLBEP'],scope=['BILLBEP']),bill_data(m):
        r=m.danh_sach();assert [d['name'] for d in r['ds']]==['BILL-A'] and r['chi_doc']
        assert 'Liên hệ kín' not in str(r) and not r['duoc_cai']
        for fn,args in [(m.in_lai,('BILL-A',)),(m.in_thu,('Pastry',)),(m.luu_may,('Pastry',)),(m.tao_khoa,())]:bi_chan(fn,*args)
    # Không gác ô vào đường nhận việc, dựng bill hoặc ghi kết quả của máy in.
    with _world(scope=['BILLBEP']),patch.object(m,'ve_anh',return_value=(b'\x00',8,1)),patch.object(m,'khoi_bill',return_value=[]) as core:
        assert m.ve_lenh(Dong(name='BILL-A'))
        core.assert_called_once()


@ca('B2b3 BILLBEP: nền có bill, lỗi/truy vấn như cũ cả khi được giữ ô')
def billbep_nen():
    from vagabond import in_bep as m
    old=nen_cu(m)
    for scope in ([],CU_12,['BILLBEP']):
        out=[]
        for mod in (old,m):
            with _world(['BILLBEP'],scope=scope,roles=['Manufacturing User']),bill_data(mod) as calls:
                out.append((mod.danh_sach(),copy.deepcopy(calls)))
        assert out[0]==out[1]
    for scope in ([],CU_12):
        with _world(scope=scope):assert bi_chan(old.danh_sach)==bi_chan(m.danh_sach)


@contextmanager
def ct_data(mod):
    rows={'BOM':[], 'Item':[Dong(name='BANH-THU',item_name='Bánh thử',item_group='Thành phẩm',custom_bep_phu_trach='Pastry')], 'Version':[], 'Deleted Document':[]}
    for x in ('A','B'):
        rows['BOM'].append(Dong(name='BOM-'+x,company='CT-'+x,item='BANH-THU',item_name='Bánh thử',quantity=1,uom='Cái',docstatus=1,is_active=1,is_default=1,custom_chang='',custom_ban_truoc='',modified='2026-12-28',owner='thu@example.invalid',modified_by='thu@example.invalid',total_cost=98765,
            items=[Dong(item_code='NL-THU',item_name='Bột thử',qty=2,uom='Gram',rate=98765,amount=197530)]))
        rows['Version'].append(Dong(name='V-'+x,ref_doctype='BOM',docname='BOM-'+x,creation='2026-12-28',owner='thu@example.invalid',data='Nội dung giá kín'))
        rows['Deleted Document'].append(Dong(name='XOA-'+x,deleted_doctype='BOM',deleted_name='BOM-X-'+x,creation='2026-12-28',owner='thu@example.invalid',data=json.dumps({'doctype':'BOM','company':'CT-'+x,'name':'BOM-X-'+x,'item':'BANH-THU','quantity':1,'items':[]})))
    with du_lieu(rows) as calls,patch.dict(mod.__dict__,{'_nhom_nuoc':lambda:set(),'_gan_huong_dan':lambda r:None,'_mon_ngung':lambda m:set(),'_gia_von':lambda b:{'tien':98765},'_lich_su_cua':lambda *a:[{'cau':['Nội dung giá kín']}]}):
        yield calls,rows


@ca('B2b3 CTBOM: chi tiết, lịch sử, bản xoá và Excel cùng công ty, không lộ giá hoặc mở ghi')
def ctbom():
    from vagabond import cong_thuc as m
    import sys,io
    with _world(scope=['CTBOM']),patch.object(ncc,'_cong_ty_doc',side_effect=AssertionError('phạm vi trước cửa')),patch.object(frappe,'get_all',side_effect=AssertionError('trước cửa')):
        for fn,args in [(m.danh_sach,()),(m.chi_tiet,('BOM-A',)),(m.lich_su,('BOM-A',)),(m.ban_da_xoa,('XOA-A',)),(m.nhat_ky,()),(m.banh_trong_hop,('BANH-THU',)),(m.xuat_excel,())]:bi_chan(fn,*args)
    with _world(['CTBOM'],scope=['CTBOM']),ct_data(m) as (_,rows):
        assert [r['bom'] for r in m.danh_sach()['ds']]==['BOM-A']
        r=m.chi_tiet('BOM-A');assert r['dong'][0]['sl']==2 and r['gia_von'] is None
        assert 'Nội dung giá kín' not in str(m.lich_su('BOM-A'))
        for fn,args in [(m.chi_tiet,('BOM-B',)),(m.lich_su,('BOM-B',)),(m.ban_da_xoa,('XOA-B',)),(m.xuat_excel,())]:
            if fn==m.xuat_excel:bi_chan(fn,bom='BOM-B')
            else:bi_chan(fn,*args)
        assert m.ban_da_xoa('XOA-A')['bom']=='BOM-X-A'
        assert all(d['bom'].endswith('A') for d in m.nhat_ky()['ds'])
        bang=[];xlsx=types.ModuleType('frappe.utils.xlsxutils');xlsx.make_xlsx=lambda b,*a:bang.extend(b) or io.BytesIO(b'xlsx-thu')
        with patch.dict(sys.modules,{'frappe.utils.xlsxutils':xlsx}):
            assert m.xuat_excel(bom='BOM-A')['so_dong']==1
        assert bang[-1][10:14]==[None]*4
        for fn,args in [(m.tao_moi,('BANH-THU',1)),(m.ghi_so,('BOM-A',)),(m.dieu_chinh,('BOM-A',))]:bi_chan(fn,*args)
    with _world(scope=['CTBOM'],roles=['Manufacturing User']),ct_data(m):
        assert m._doc_danh_sach()['ds']


@ca('B2b3 CTBOM: dữ liệu, lỗi và truy vấn nền giữ nguyên, vai cũ giữ giá vốn')
def ctbom_nen():
    from vagabond import cong_thuc as m
    old=nen_cu(m)
    for scope in ([],CU_12,['CTBOM']):
        out=[]
        for mod in (old,m):
            with _world(['CTBOM'],scope=scope,roles=['Manufacturing User']),ct_data(mod) as (calls,_):out.append((mod.danh_sach(),mod.chi_tiet('BOM-A'),copy.deepcopy(calls)))
        assert out[0]==out[1]
        assert out[1][1]['gia_von']['tien']==98765
    for scope in ([],CU_12):
        with _world(scope=scope):assert bi_chan(old.danh_sach)==bi_chan(m.danh_sach)


@contextmanager
def dx_data(mod):
    rows={mod.DT:[], 'Employee':[], 'User':[], 'BOM':[]}
    for x in ('A','B'):
        user='nguoi-'+x+'@example.invalid'
        rows['Employee'].append(Dong(user_id=user,company='CT-'+x,status='Active'))
        rows['BOM'].append(Dong(name='BOM-'+x,company='CT-'+x))
        rows[mod.DT].append(Dong(name='DX-'+x,nguoi_de_xuat=user,loai='Mới',ten_banh='Bánh thử',trang_thai='Nháp',modified='2026-12-28',bom_goc='BOM-'+x,ly_do='Kín',ghi_chu_khai='Kín',ma_thanh_pham='{}',ket_qua='{}',ai_trang_thai='',ai_loi='',anh_so='["/private/files/thu.svg"]',
            du_lieu=json.dumps({'sizes':['16'],'dong':[{'id':'d1','ma':'NL-THU','ten':'Bột thử','dvt':'Gram','gram':{'16':200},'bank_account':'KIN-THU','rate':98765}]})))
    from vagabond import de_xuat_cong_thuc as reel
    overrides={'_ten':lambda u:'Người thử','_bang_gia':lambda *a:{'NL-THU':100},'_gia_ban':lambda *a:200}
    with du_lieu(rows) as calls,patch.dict(reel.__dict__,overrides),patch.dict(mod.__dict__,overrides):
        yield calls,rows


@ca('B2b3 DXCT: phạm vi người lập, DTO chọn trường, ảnh kiểm quan hệ; AI và ghi vẫn từ chối')
def dxct():
    from vagabond import de_xuat_cong_thuc as m,doc_so_cong_thuc as ai
    with _world(scope=['DXCT']),patch.object(ncc,'_cong_ty_doc',side_effect=AssertionError('phạm vi trước cửa')),patch.object(frappe,'get_all',side_effect=AssertionError('trước cửa')):
        for fn,args in [(m.danh_sach,()),(m.chi_tiet,('DX-A',)),(m.tu_cong_thuc,('BOM-A',)),(m.gia_ma,('NL-THU',)),(m.goi_y_ma,('Bột',)),(m.goi_y_size_dong,({},[])),(m.tai_anh,('DX-A',))]:bi_chan(fn,*args)
    with _world(['DXCT'],scope=['DXCT']),dx_data(m) as (_,rows):
        assert [d['name'] for d in m.danh_sach()['ds']]==['DX-A']
        r=m.chi_tiet('DX-A');assert r['du_lieu']['dong'][0]['gram']['16']==200 and not any(r['quyen'].values())
        assert 'KIN-THU' not in str(r) and '98765' not in str(r) and 'tai_anh?' in r['anh_so'][0]
        bi_chan(m.chi_tiet,'DX-B');assert m.gia_ma('NL-THU')['don_gia'] is None
        for fn,args in [(m.luu,()),(m.gui,('DX-A',)),(m.tao_nhap,('DX-A',)),(m.ghi_so_tat_ca,('DX-A',)),(ai.doc_anh,([],)),(ai.doc_lai,('DX-A',))]:bi_chan(fn,*args)
        rows[m.DT][0]['bom_goc']='';bi_chan(m.chi_tiet,'DX-A');rows[m.DT][0]['bom_goc']='BOM-A'
        rows['Employee'].append(Dong(user_id='nguoi-A@example.invalid',company='CT-B',status='Active'))
        bi_chan(m.chi_tiet,'DX-A')
    with _world(['DXCT'],scope=['DXCT']),dx_data(m),patch.object(frappe.local,'response',{},create=True):
        value=frappe.db.get_value;doc=frappe.get_doc
        def val(dt,key,*a,**kw):
            if dt=='File':
                assert key=={'file_url':'/private/files/thu.svg','attached_to_doctype':m.DT,'attached_to_name':'DX-A'}
                return 'FILE-THU'
            return value(dt,key,*a,**kw)
        with patch.object(frappe.db,'get_value',side_effect=val),patch.object(frappe,'get_doc',side_effect=lambda dt,n:types.SimpleNamespace(file_name='thu.svg',file_url='/private/files/thu.svg',attached_to_doctype=m.DT,attached_to_name='DX-A',get_content=lambda:b'<svg/>') if dt=='File' else doc(dt,n)):
            m.tai_anh('DX-A');assert frappe.local.response['display_content_as']=='attachment'
        bi_chan(m.tai_anh,'DX-A');bi_chan(m.tai_anh,'DX-B');bi_chan(m.tai_anh,'DX-A',-1)


@ca('B2b3 DXCT: nền có phiếu giữ truy vấn/lỗi, lõi giá và máy đọc không bị gác ô')
def dxct_nen():
    from vagabond import de_xuat_cong_thuc as m
    old=nen_cu(m)
    for scope in ([],CU_12,['DXCT']):
        out=[]
        for mod in (old,m):
            with _world(['DXCT'],scope=scope,roles=['Manufacturing Manager']),dx_data(mod) as (calls,_):out.append((mod.danh_sach(),mod.chi_tiet('DX-A'),copy.deepcopy(calls)))
        assert out[0]==out[1]
    for scope in ([],CU_12):
        with _world(scope=scope):assert bi_chan(old.chi_tiet,'DX-A')==bi_chan(m.chi_tiet,'DX-A')
    with _world(scope=['DXCT']),patch.object(m,'_bang_gia',return_value={'NL-THU':100}):
        assert m.gia_von({'sizes':['16'],'dong':[{'ma':'NL-THU','gram':{'16':2}}]}, {'NL-THU':100})['size']['16']==200


@contextmanager
def tiec_data(mod):
    rows={'Hop Dong Ban Hang':[Dong(name='HD-'+x,ten='Tiệc thử',so_hop_dong='',loai='Event - Catering',trang_thai='Đang thực hiện',khach_hang='KH-THU',ten_khach='Khách thử',ngay_su_kien='2099-01-01',gia_tri=98765,dia_diem_giao='Liên hệ kín',thoi_gian_giao='10:00',vgb_du_an='',mo_ta='Liên hệ kín',mon_event=[]) for x in ('A','B')],
        'Stock Entry':[Dong(name='SE-'+x,company='CT-'+x,vgb_hop_dong='HD-'+x,docstatus=1,posting_date='2099-01-01',posting_time='10:00',total_outgoing_value=12345,from_warehouse='KHO-'+x,remarks='Liên hệ kín') for x in ('A','B')],
        'Stock Entry Detail':[Dong(parent='SE-'+x,item_code='NL-THU',item_name='Bột thử',qty=2,uom='Gram',amount=12345,vgb_ghi_chu='Liên hệ kín') for x in ('A','B')]}
    with du_lieu(rows) as calls,patch.dict(mod.__dict__,{'_ten_doc_tiec':lambda ct:['HD-A'],'_goi_y_xuat':lambda h:[]}):yield calls


@ca('B2b3 TIEC: thu, thêm chỉ phiếu công ty, che liên hệ/lãi lỗ và không xuất kho')
def tiec():
    from vagabond import tiec as m
    with _world(scope=['TIEC']),patch.object(ncc,'_cong_ty_doc',side_effect=AssertionError('phạm vi trước cửa')),patch.object(frappe,'get_all',side_effect=AssertionError('trước cửa')):
        for fn,args in [(m.don_tiec,()),(m.chi_tiet_tiec,('HD-A',)),(m.lai_lo,('HD-A',))]:bi_chan(fn,*args)
    with _world(['TIEC'],scope=['TIEC']),tiec_data(m):
        ds=m.don_tiec()['ds'];assert [d['hop_dong'] for d in ds]==['HD-A'] and ds[0]['gia_tri'] is None
        r=m.chi_tiet_tiec('HD-A');assert r['phieu'][0]['dong'][0]['sl']==2 and not r['duoc_xuat']
        assert 'Liên hệ kín' not in str(r) and r['phieu'][0]['gia_tri'] is None
        bi_chan(m.chi_tiet_tiec,'HD-B');bi_chan(m.lai_lo,'HD-B');assert m.lai_lo('HD-A')['doanh_thu'] is None
        bi_chan(m.xuat_nvl);bi_chan(m.huy_xuat_nvl,'SE-A')
    with patch.object(frappe.db,'has_column',return_value=True,create=True),patch.object(frappe.db,'sql',return_value=[('HD-A',)]) as sql:
        assert m._ten_doc_tiec('CT-A')==['HD-A'];q=sql.call_args.args[0]
        assert all('tab'+d in q for d in ('Sales Invoice','Stock Entry','Payment Entry','Project','GL Entry'))
        assert sql.call_args.args[1]=={'ct':'CT-A'}


@ca('B2b3 TIEC: nền có đơn và dòng xuất giữ nguyên cả vai cũ khi áp dụng')
def tiec_nen():
    from vagabond import tiec as m
    old=nen_cu(m)
    for scope in ([],CU_12,['TIEC']):
        out=[]
        for mod in (old,m):
            with _world(['TIEC'],scope=scope,roles=['Sales User']),tiec_data(mod) as calls:
                out.append((mod.don_tiec(),mod.chi_tiet_tiec('HD-A'),mod.lai_lo('HD-A'),copy.deepcopy(calls)))
        assert out[0]==out[1]
    for scope in ([],CU_12):
        with _world(scope=scope):assert bi_chan(old.don_tiec)==bi_chan(m.don_tiec)


@contextmanager
def gom_data(mod):
    from vagabond import duyet_ycmh,gia_mua,don_mua_cho,don_vi_mua,bao_bi,hang_duoc_mua
    rows={'Item Default':[Dong(parent='NL-THU',parenttype='Item',company='CT-'+x,default_supplier='NCC-'+x) for x in ('A','B')],
          'Supplier':[Dong(name='NCC-'+x,supplier_name='Nhà cung cấp '+x,tax_id='MST-THU',disabled=0) for x in ('A','B')],
          'Item':[Dong(name='NL-THU',image='/private/files/thu.png')]}
    sqls=[]
    def sql(q,params=None,**kw):
        sqls.append((q,copy.deepcopy(params),kw))
        if 'from `tabMaterial Request Item`' in q and "nguoi_duyet_dong, '') = ''" in q:
            return [Dong(ten='D-'+x,phieu='MR-'+x,ma='NL-THU',ten_mon='Bột thử',qty=2,ordered_qty=0,cf=1,dvt='Gram',kho='KHO-'+x,ngay='2099-01-01',cong_ty='CT-'+x,nguoi='Người thử',bo_phan='Bếp') for x in ('A','B') if not params.get('cong_ty') or params['cong_ty']=='CT-'+x]
        return []
    with du_lieu(rows) as calls,ExitStack() as st:
        st.enter_context(patch.object(frappe.db,'sql',side_effect=sql))
        for target,key,val in [(duyet_ycmh,'boi_canh_hang',{}),(gia_mua,'gia_kho',{'NL-THU':{'gia':98765}}),(don_mua_cho,'don_mo_theo_mon',{}),(don_vi_mua,'cua_mon',{}),(bao_bi,'gan_gom',None),(hang_duoc_mua,'ma_con_cua',{})]:
            st.enter_context(patch.object(target,key,return_value=val))
        st.enter_context(patch.dict(mod.__dict__,{'_gan_ten_hang':lambda *a:None,'_du_tru':lambda:None,'da_tu_choi':lambda:[]}))
        yield calls,sqls


@ca('B2b3 GOMMUA: chỉ yêu cầu và đơn cùng công ty, không giá hoặc chốt, lõi vẫn dùng được')
def gommua():
    from vagabond import gom_mua as m
    with _world(scope=['GOMMUA']),patch.object(ncc,'_cong_ty_doc',side_effect=AssertionError('phạm vi trước cửa')),patch.object(frappe,'get_all',side_effect=AssertionError('trước dữ liệu')):
        bi_chan(m.ds);bi_chan(m.tim_ncc)
    with _world(['GOMMUA'],scope=['GOMMUA']),gom_data(m) as (_,sqls):
        r=m.ds();assert r['chi_doc'] and r['so_phieu']==1 and r['so_dong']==1
        assert r['nhom'][0]['mon'][0]['xin']==2 and r['nhom'][0]['mon'][0]['gia'] is None
        assert r['nhom'][0]['ncc']=='NCC-A' and '98765' not in str(r) and '/private/' not in str(r)
        assert all(p.get('cong_ty')=='CT-A' for q,p,kw in sqls)
        assert 'mr.company = %(cong_ty)s' in sqls[0][0]
        for q,p,kw in sqls:
            if 'tabPurchase Order' in q:assert 'po.company = %(cong_ty)s' in q
        bi_chan(m.chot,'NCC-A',[])
        assert all(not d['mst'] for d in m.tim_ncc()['ds'])
    with _world(scope=['GOMMUA']),gom_data(m):assert len(m.dong_cho_gom())==2


@ca('B2b3 GOMMUA: nền có yêu cầu, so kết quả và từng truy vấn cả vai cũ có ô')
def gommua_nen():
    from vagabond import gom_mua as m
    old=nen_cu(m)
    for scope in ([],CU_12,['GOMMUA']):
        out=[]
        for mod in (old,m):
            with _world(['GOMMUA'],scope=scope,roles=['Purchase User']),gom_data(mod) as (calls,sqls):out.append((mod.ds(),mod.tim_ncc(),copy.deepcopy(calls),copy.deepcopy(sqls)))
        assert out[0]==out[1]
    for scope in ([],CU_12):
        with _world(scope=scope):assert bi_chan(old.ds)==bi_chan(m.ds)


def thu_zip_theo_quan_he(name, cong_ty):
    """Bản thử PO: gác công ty và từng File rồi chạy bộ nén sản phẩm thật.

    Chỉ ở ca kiểm, không whitelist và không đưa vào O_THU_DUOC: quan hệ đúng
    vẫn không che được thông tin ngân hàng nằm trong nội dung báo giá.
    """
    from vagabond import bao_gia_mua as m,ten_ho_so
    if not frappe.db.exists('Purchase Order',{'name':name,'company':cong_ty}):
        frappe.throw('Khác công ty.',frappe.PermissionError)
    for t in ten_ho_so.tep_cua('Purchase Order',name):
        f=frappe.get_doc('File',t['tep'])
        if f.attached_to_doctype!='Purchase Order' or f.attached_to_name!=name:
            frappe.throw('Khác phiếu.',frappe.PermissionError)
    with patch.object(m,'_quyen',return_value=None):m.tai_bo(name)


@ca('B2b3 PO để ngoài: đã thử ZIP đúng công ty và File vẫn lộ nội dung tài chính')
def po_thu_zip():
    import io,zipfile
    from vagabond import bao_gia_mua as m,ten_ho_so,quyen_vao_thuan as qt
    assert 'PO' not in qt.O_THU_DUOC
    noidung='Báo giá thử; số tài khoản: TK-THU-KIN; đơn giá: 98765'.encode()
    file=types.SimpleNamespace(attached_to_doctype='Purchase Order',attached_to_name='PO-A',is_downloadable=lambda:True)
    with _world(['PO'],scope=['PO']),patch.object(frappe.db,'exists',side_effect=lambda dt,k:k=={'name':'PO-A','company':'CT-A'}),patch.object(frappe.db,'get_value',return_value='Nhà cung cấp thử'),patch.object(frappe,'get_doc',return_value=file),patch.object(ten_ho_so,'tep_cua',return_value=[{'tep':'FILE-THU','ten':'bao-gia.txt'}]),patch.object(ten_ho_so,'noi_dung',return_value=noidung),patch.object(frappe.local,'response',Dong(),create=True):
        bi_chan(m.tai_bo,'PO-A')
        bi_chan(thu_zip_theo_quan_he,'PO-B','CT-A')
        file.attached_to_name='PO-B';bi_chan(thu_zip_theo_quan_he,'PO-A','CT-A');file.attached_to_name='PO-A'
        thu_zip_theo_quan_he('PO-A','CT-A')
        with zipfile.ZipFile(io.BytesIO(frappe.local.response.filecontent)) as z:
            assert b'TK-THU-KIN' in z.read('bao-gia.txt')



@ca('B2b3 KHSX: nguồn BOM/kho khác công ty bị chặn, tồn đọng giữ truy vấn nền')
def khsx_nguon():
    from vagabond import ke_hoach_sx as m
    with _world(['KHSX'],scope=['KHSX']),khsx_data(m) as (_,rows):
        line=rows['Production Plan'][0]['po_items'][0]
        line['warehouse']='KHO-B';bi_chan(m.xem,ten='PP-A');line['warehouse']='KHO-A'
        line['bom_no']='BOM-B';rows['BOM']=[Dong(name='BOM-B',company='CT-B')]
        bi_chan(m.xem,ten='PP-A')
        line.pop('bom_no');line['material_request']='MR-B';rows['Material Request']=[Dong(name='MR-B',company='CT-B')]
        bi_chan(m.xem,ten='PP-A')
    old=nen_cu(m);out=[]
    for mod in (old,m):
        with _world(['KHSX'],scope=['KHSX'],roles=['Manufacturing User']),patch.object(frappe.db,'sql',return_value=[Dong(name='MR-A',schedule_date='2099-01-01',item_code='BANH-THU',con_lai=2)]) as sql:
            r=mod.ton_dong();out.append((r,sql.call_args))
    assert out[0]==out[1]


@ca('B2b3 giao diện phần cuối: nút thao tác, ngày và số lượt gọi khi mở hai lần')
def giao_dien():
    import subprocess
    subprocess.run(['node',str(Path(__file__).parent/'hanh_vi/quyen_b2b3_2.cjs')],check=True)


@contextmanager
def khm_data(mod):
    from vagabond import gia_mua
    from vagabond.khung.kiem_thu.thu_quyen_ncc_no import cua_ban_that
    rows={'Vagabond Mua Vu':[Dong(name='MUA-THU',ten_mua='Mùa thử',tu_ngay='2099-01-01',den_ngay='2099-01-31',tinh_trang='Dang ban',dong=[Dong(ma_hang='BANH-THU',ten_banh='Bánh thử',du_ban=10,du_ban_luc='2099-01-01',san_xuat=2)],dinh_muc=[])],
          'BOM':[Dong(name='BOM-'+x,company='CT-'+x,item='BANH-THU',quantity=1,is_active=1,is_default=1,docstatus=1,modified='2099-01-01') for x in ('A','B')],
          'BOM Item':[Dong(parent='BOM-'+x,parenttype='BOM',item_code='NL-THU',stock_qty=3,qty=3,conversion_factor=1) for x in ('A','B')],
          'Item':[Dong(name='NL-THU',item_name='Bột thử',stock_uom='Gram',purchase_uom='Gram',image='/private/files/thu.svg',custom_hao_so_che=0)]}
    sqls=[]
    def sql(q,p,**kw):
        sqls.append((q,copy.deepcopy(p),kw))
        factor=1 if p.get('cong_ty')=='CT-A' else 10
        if 'tabBin' in q:return [Dong(item_code='NL-THU',sl=factor)]
        if 'tabPurchase Order' in q:return [Dong(item_code='NL-THU',sl=2*factor,so_don=1,hen='2099-01-01')]
        if 'tabMaterial Request' in q:return [Dong(item_code='NL-THU',sl=3*factor,so_phieu=1)]
        raise AssertionError(q)
    with cua_ban_that(),du_lieu(rows) as calls,patch.object(frappe.utils,'get_fullname',return_value='Người thử',create=True),patch.object(frappe.db,'sql',side_effect=sql),patch.object(gia_mua,'gia_kho',return_value={'NL-THU':{'gia':98765}}) as price:
        yield calls,sqls,price


@contextmanager
def workbook_thu():
    """Chỉ thay bộ đóng gói xlsx; giữ nguyên vòng chọn sheet/ô của sản phẩm."""
    import sys
    from collections import defaultdict
    sheets={}
    class Sheet:
        def __init__(self,name):self.name=name;self.rows=[];self.column_dimensions=defaultdict(types.SimpleNamespace)
        def append(self,r):self.rows.append(r)
        def cell(self,**kw):return types.SimpleNamespace(column_letter=str(kw.get('column')))
    class Book:
        active=None
        def remove(self,x):pass
        def create_sheet(self,n):sheets[n]=Sheet(n);return sheets[n]
        def save(self,b):b.write(json.dumps({k:v.rows for k,v in sheets.items()},default=str).encode())
    m=types.ModuleType('openpyxl');m.Workbook=Book
    st=types.ModuleType('openpyxl.styles');st.Font=st.PatternFill=lambda *a,**kw:None
    with patch.dict(sys.modules,{'openpyxl':m,'openpyxl.styles':st}):yield sheets


@ca('B2b3 KHMUA: mùa dùng chung, BOM/tồn/đơn công ty, không giá cả Excel và không lập')
def khmua():
    from vagabond import ke_hoach_mua as m
    from vagabond.khung.kiem_thu.thu_quyen_ncc_no import cua_ban_that
    with cua_ban_that(),_world(scope=['KHMUA']),workbook_thu(),patch.object(ncc,'_cong_ty_doc',side_effect=AssertionError('phạm vi trước cửa')),patch.object(frappe,'get_all',side_effect=AssertionError('trước cửa')):
        bi_chan(m.xem);bi_chan(m.xuat_excel)
    with _world(['KHMUA'],scope=['KHMUA']),khm_data(m) as (calls,sqls,price),workbook_thu() as sheets:
        r=m.xem('MUA-THU');assert r['chi_doc'] and not any(r['quyen'].values())
        n=r['nvl'][0];assert n['can']==24 and n['ton']==1 and n['cho_ve']==2 and n['cho_duyet']==3 and n['thieu']==18
        assert n['gia_mua'] is None and n['tien'] is None and not n['anh'];price.assert_not_called()
        assert all(p.get('cong_ty')=='CT-A' and 'company = %(cong_ty)s' in q for q,p,kw in sqls)
        bom_reads=[c for c in calls if c[:2]==('all','BOM')];assert bom_reads and all(c[2].get('company')=='CT-A' for c in bom_reads)
        r=m.xuat_excel('MUA-THU');assert r['b64'];assert sheets[m.TEN_SHEET_NVL].rows[1][14:16]==['','']
        assert '98765' not in str([v.rows for v in sheets.values()])
        for fn,args in [(m.luu_du_ban,('MUA-THU',[])),(m.luu_hao,('NL-THU',10)),(m.tao_yeu_cau_mua,('MUA-THU',[]))]:bi_chan(fn,*args)


@ca('B2b3 KHMUA: vai Thu mua/Sales giữ kết quả, truy vấn, giá; lõi sau thao tác không gác ô')
def khmua_nen():
    from vagabond import ke_hoach_mua as m,duyet_ycmh as dy
    old=nen_cu(m)
    for roles in (['Purchase User'],['Sales User']):
        for scope in ([],CU_12,['KHMUA']):
            out=[]
            for mod in (old,m):
                with _world(['KHMUA'],scope=scope,roles=roles),khm_data(mod) as (calls,sqls,_):out.append((mod.xem('MUA-THU'),copy.deepcopy(calls),copy.deepcopy(sqls)))
            assert out[0]==out[1]
    with _world(scope=['KHMUA']),khm_data(m):assert m._tinh('MUA-THU')['banh'][0]['du_ban']==10
    out=[]
    for mod in (nen_cu(dy),dy):
        with khm_data(m) as (_,sqls,_):out.append((mod.boi_canh_hang(['NL-THU'],kho='KHO-A'),copy.deepcopy(sqls)))
    assert out[0]==out[1]


@ca('B2b3 cửa động: kiểm kê mọi lời gọi Bill bếp/Đề xuất và chặn thao tác trước dữ liệu')
def cua_dong():
    import importlib
    import inspect
    import re
    data=json.loads(Path(__file__).with_name('cua_doc_b2b3.json').read_text())
    bep=Path(__file__).parents[2]/'public/js/bep'
    for helper,tep,goc,cell in [('bbGoi','27-in-ngam.js','vagabond.in_bep.','BILLBEP'),('dxGoi','72-de-xuat-cong-thuc.js','vagabond.de_xuat_cong_thuc.','DXCT')]:
        s=(bep/tep).read_text()
        ten=re.findall(r"\b"+helper+r"\(\s*'([^']+)'",s)
        assert len(ten)==len(re.findall(r'\b'+helper+r'\(',s))-1, 'Lời gọi động mới cần khai rõ cửa'
        apis={('vagabond.doc_so_cong_thuc.' if helper=='dxGoi' and n=='doc_lai' else goc)+n for n in ten}
        assert apis==set(data['loi_goi_dong_b2b3'][helper])
        for api in apis:
            assert data['api'][api]['loai']=='ghi', api
            mod,fn=api.rsplit('.',1);f=getattr(importlib.import_module(mod),fn)
            kw={k:'THU' for k,v in inspect.signature(f).parameters.items() if v.default is inspect.Parameter.empty}
            with _world([cell],scope=[cell]),patch.object(frappe,'get_doc',side_effect=AssertionError('ghi đã lọt cửa')),patch.object(frappe.db,'get_value',side_effect=AssertionError('đã đọc trước kiểm vai')),patch.object(frappe.db,'sql',side_effect=AssertionError('đã chạy SQL trước kiểm vai')):
                bi_chan(f,**kw)
