"""B2b.3: chạy cửa sản phẩm và so nền có dữ liệu 117e6668."""
import ast
import copy
import importlib
import json
import types
from contextlib import contextmanager, ExitStack
from pathlib import Path
from unittest.mock import patch
import frappe
from vagabond import tra_ton as tt, ncc
from vagabond.khung.kiem_thu.nen import ca
from vagabond.khung.kiem_thu.thu_quyen_b2b1 import _world, CU_12
from vagabond.khung.kiem_thu.thu_quyen_chi_mua import Dong, bi_chan, khop


def nen_cu(mod):
    src=json.loads(Path(__file__).with_name('mau_b2b3.json').read_text())[mod.__name__.split('.')[-1]]
    old=types.ModuleType('nen_b2b3');old.__dict__.update(mod.__dict__)
    exec('\n\n'.join(src.values()),old.__dict__)
    return old


@contextmanager
def kho_data():
    calls=[]
    rows={'Warehouse':[Dong(name='KHO-'+x,company='CT-'+x,is_group=0,disabled=0) for x in ('A','B')],
        'Bin':[Dong(name='BIN-'+x,warehouse='KHO-'+x,item_code='BANH-THU',actual_qty=2,stock_uom='Cái',stock_value=200) for x in ('A','B')],
        'Item':[Dong(name='BANH-THU',item_name='Bánh thử',item_group='Thành phẩm',image='',has_batch_no=0,stock_uom='Cái')]}
    def read(dt,filters=None,fields=None,pluck=None,**kw):
        calls.append(('all',dt,copy.deepcopy((filters,fields,pluck,kw))))
        out=[copy.deepcopy(r) for r in rows.get(dt,[]) if khop(r,filters or {})]
        return [r.get(pluck) for r in out] if pluck else out
    def value(dt,key,fields=None,**kw):
        calls.append(('value',dt,key,fields,kw))
        rs=[r for r in rows.get(dt,[]) if khop(r,key if isinstance(key,dict) else {'name':key})]
        if not rs:return None
        return copy.deepcopy(rs[0]) if isinstance(fields,list) else rs[0].get(fields)
    with ExitStack() as st:
        st.enter_context(patch.object(frappe,'get_all',side_effect=read))
        st.enter_context(patch.object(frappe.db,'get_value',side_effect=value))
        st.enter_context(patch.object(frappe.db,'exists',side_effect=lambda dt,key:bool(value(dt,key,'name'))))
        st.enter_context(patch.object(ncc,'_cong_ty_doc',return_value='CT-A'))
        yield calls,rows


@ca('B2b3 STOCK: thu trước dữ liệu, có ô giữ mọi kho và che giá trị theo vai, lõi vẫn đọc')
def stock_cua():
    for fn,args in ((tt.ton_kho,('KHO-A',)),(tt.chi_tiet_ma,('BANH-THU',))):
        with _world(scope=['STOCK']),patch.object(frappe,'get_all',side_effect=AssertionError('đọc trước cửa')):
            assert bi_chan(fn,*args)[1]=='Bạn chưa được vào mục này.'
    with _world(['STOCK'],scope=['STOCK']),kho_data():
        r=tt.ton_kho('KHO-A');assert r['ds'] and not r['xem_gia_tri'] and 'gia_tri' not in r['ds'][0]
        assert len(tt.chi_tiet_ma('BANH-THU')['kho'])==2
        assert tt.ton_kho('KHO-B')['ds']
    with _world(scope=['STOCK']),kho_data():
        assert tt._doc_ton_kho('KHO-B')['ds']


@ca('B2b3 STOCK: chưa bật và ảnh 12 ô giữ dữ liệu, lỗi và truy vấn nền')
def stock_nen():
    old=nen_cu(tt)
    for fn,args in [('ton_kho',('KHO-A',)),('chi_tiet_ma',('BANH-THU',))]:
        for scope in ([],CU_12,['STOCK']):
            out=[]
            for mod in (old,tt):
                with _world(['STOCK'],scope=scope),kho_data() as (calls,_):out.append((getattr(mod,fn)(*args),copy.deepcopy(calls)))
            assert out[0]==out[1],fn
    for mod in (old,tt):
        with _world(scope=[]),kho_data():assert bi_chan(mod.ton_kho,'')[1]=='Chưa chọn kho.'


@contextmanager
def nhan_data(mod=None):
    from vagabond import xuat_kho as xk,nhan_dieu_chuyen as ndc
    mod=mod or xk
    with kho_data() as (calls,rows),patch.dict(mod.__dict__,{'_kho_phu_trach':lambda:[], '_kho_that':lambda ct:[Dong(name='KHO-A')]}),patch.object(ndc,'phai_bam_nhan',return_value=False):
        rows['Stock Entry']=[Dong(name='DC-'+x,company='CT-'+x,docstatus=1,stock_entry_type='Material Transfer',posting_date='2099-01-01',posting_time='10:00',owner='thu@example.invalid',remarks='Ghi chú',vgb_nhan_tt='',vgb_nhan_boi='') for x in ('A','B')]
        rows['Stock Entry Detail']=[Dong(parent='DC-'+x,docstatus=1,item_code='BANH-THU',item_name='Bánh thử',qty=2,uom='Cái',s_warehouse='KHO-X',t_warehouse='KHO-A') for x in ('A','B')]
        yield calls,rows


@ca('B2b3 NHANDC: thu, có ô giữ kho phụ trách, không nhận và nền giữ kho phụ trách')
def nhandc():
    from vagabond import xuat_kho as xk,nhan_dieu_chuyen as ndc
    with _world(scope=['NHANDC']),patch.object(frappe,'get_all',side_effect=AssertionError('trước cửa')):bi_chan(xk.hang_chuyen_ve)
    with _world(['NHANDC'],scope=['NHANDC']),nhan_data():
        r=xk.hang_chuyen_ve();assert r['co_kho']==0 and r['nhac'] and not r['ds']
        bi_chan(xk.hang_chuyen_ve,kho='KHO-B')
        bi_chan(ndc.xac_nhan,phieu='DC-A',dong=[])

    old=nen_cu(xk)
    for scope in ([],CU_12,['NHANDC']):
        out=[]
        for mod in (old,xk):
            with _world(['NHANDC'],scope=scope),nhan_data(mod) as (calls,_),patch.dict(mod.__dict__,{'_kho_phu_trach':lambda:['KHO-A']}):
                r=mod.hang_chuyen_ve();assert r['ds'];out.append((r,copy.deepcopy(calls)))
        assert out[0]==out[1]


@contextmanager
def nb_data(mod):
    from vagabond import diem_ban
    with kho_data() as (calls,rows),patch.object(diem_ban,'ds',return_value=[]),patch.dict(mod.__dict__,{
        '_ban_ghi':lambda *a:None,'_bang_tho':lambda *a:([dict(ma_hang='BANH-THU',ten_banh='Bánh thử',tong_co=2,tong_nhan=2)],1),
        '_yeu_cau_ngay':lambda *a,**kw:[],'_ten_mon':lambda *a:{},'_han_mon':lambda *a:{},'_noi_in':lambda *a:{'diem':'THU'}}):
        yield calls


@ca('B2b3 NBANH: bốn cửa, công ty, không dò máy in; sáu thao tác vẫn vai quầy cũ')
def nbanh():
    from vagabond import nhan_banh as nb
    for fn,args in [('bang',('2026-12-28','KHO-A')),('diem_nhan',()),('tim_mon',()),('mon_hay_nhan',('KHO-A',))]:
        with _world(scope=['NBANH']),patch.object(frappe,'get_all',side_effect=AssertionError('trước cửa')):bi_chan(getattr(nb,fn),*args)
    with _world(['NBANH'],scope=['NBANH']),nb_data(nb):
        got=nb.bang('2026-12-28','KHO-A');assert got['dong'] and got['chi_doc']==1 and got['noi_in']=={}
        bi_chan(nb.bang,'2026-12-28','KHO-B');bi_chan(nb.mon_hay_nhan,'KHO-B')
        assert nb.diem_nhan()['ds']==['KHO-A']
        for fn in ('ghi_nhan','in_tem','sua_so','dat_ton_dau','xoa_mon','chot_ngay'):bi_chan(getattr(nb,fn))
    old=nen_cu(nb)
    for scope in ([],CU_12):
        for fn,args in [('bang',('2026-12-28','KHO-A')),('diem_nhan',()),('tim_mon',()),('mon_hay_nhan',('KHO-A',))]:
            out=[]
            for mod in (old,nb):
                with _world(scope=scope,roles=['Sales User']),nb_data(mod) as calls:
                    out.append((getattr(mod,fn)(*args),copy.deepcopy(calls)))
            assert out[0]==out[1],fn
    with _world(scope=['NBANH'],roles=['Sales User']),nb_data(nb):
        nb._quyen();assert nb._doc_bang('2026-12-28','KHO-A')['dong']
    # Chạy từng đường sau ghi bằng việc bọc lõi thật, không đổi cửa thao tác.
    tree=ast.parse(Path(nb.__file__).read_text())
    for name in ('ghi_nhan','in_tem','sua_so','dat_ton_dau','xoa_mon','chot_ngay'):
        node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name)
        calls=[c.func.id for c in ast.walk(node) if isinstance(c,ast.Call) and isinstance(c.func,ast.Name)]
        assert '_doc_bang' in calls and 'bang' not in calls,name


@contextmanager
def xuat_data():
    from vagabond import xuat_kho as xk
    calls=[]
    docs={}
    for loai,dt,purpose,md,ret in [('huy','Stock Entry','Material Issue','',0),('chuyen','Stock Entry','Material Transfer','',0),('nb','Stock Entry','Material Issue','an_ca',0),('pv','Stock Entry','Material Issue',xk.MA_PHUC_VU_BAN,0),('tra','Purchase Receipt','','',1),('nhap','Purchase Receipt','','',0),('si','Delivery Note','','',0)]:
        for x in ('A','B'):
            name=loai+'-'+x
            docs[dt,name]=Dong(name=name,company='CT-'+x,docstatus=1,purpose=purpose,stock_entry_type=purpose,vgb_muc_dich_xuat=md,vgb_huy=0,
                posting_date='2099-01-01',from_warehouse='KHO-'+x,to_warehouse='KHO-'+x,set_warehouse='KHO-'+x,owner='thu@example.invalid',remarks='Ghi chú thử',
                total_outgoing_value=200,grand_total=200,is_return=ret,supplier='NCC-THU',supplier_name='Nhà cung cấp thử',customer='KH-THU',customer_name='Khách thử',return_against='nhap-'+x,
                vgb_anh_xuat='',vgb_anh_tra='',modified_by='thu@example.invalid',modified='2099-01-01',items=[Dong(item_code='BANH-THU',item_name='Bánh thử',qty=2,uom='Cái',amount=200,rate=100,s_warehouse='KHO-'+x,t_warehouse='KHO-'+x,warehouse='KHO-'+x)])
            docs[dt,name].update(vgb_bo_sao_ke='DU-LIEU-KIN-THU',bank_account='DU-LIEU-KIN-THU',contact_mobile='DU-LIEU-KIN-THU',address_display='DU-LIEU-KIN-THU')
    def val(dt,key,fields=None,**kw):
        calls.append(('value',dt,copy.deepcopy(key),fields,kw))
        if dt=='User':return 'Người thử'
        if dt=='Warehouse':return 'CT-A'
        d=docs.get((dt,key)) if isinstance(key,str) else next((v for (typ,_),v in docs.items() if typ==dt and khop(v,key)),None)
        if not d:return None
        return Dong({f:copy.deepcopy(d.get(f)) for f in fields}) if isinstance(fields,list) else d.get(fields)
    def all_(dt,filters=None,fields=None,**kw):
        calls.append(('all',dt,copy.deepcopy(filters),fields,kw))
        rs=[d for (typ,_),d in docs.items() if typ==dt and khop(d,filters or {})]
        return [Dong({f:copy.deepcopy(d.get(f)) for f in fields}) for d in rs] if fields else copy.deepcopy(rs)
    def doc(dt,name,**kw):
        calls.append(('doc',dt,name));d=copy.deepcopy(docs[dt,name]);obj=types.SimpleNamespace(**d);obj.get=d.get;return obj
    with ExitStack() as st:
        st.enter_context(patch.object(frappe,'get_all',side_effect=all_));st.enter_context(patch.object(frappe,'get_list',side_effect=all_,create=True))
        st.enter_context(patch.object(frappe.db,'get_value',side_effect=val));st.enter_context(patch.object(frappe.db,'count',return_value=1,create=True))
        st.enter_context(patch.object(frappe.db,'exists',side_effect=lambda dt,key:bool(val(dt,key,'name'))))
        st.enter_context(patch.object(frappe,'get_doc',side_effect=doc));st.enter_context(patch.object(ncc,'_cong_ty_doc',return_value='CT-A'))
        st.enter_context(patch.object(xk,'_cong_ty',return_value='CT-A'));st.enter_context(patch.object(xk,'_kho_that',return_value=[Dong(name='KHO-A')]))
        yield calls,docs


@ca('B2b3 XKH: loại thật, công ty, che giá và cửa ghi; nền có dữ liệu')
def xkh():
    from vagabond import xuat_kho as xk
    with _world(scope=['XKH'],roles=['Stock User']),patch.object(frappe,'get_doc',side_effect=AssertionError('trước cửa')):
        for fn,kw in [(xk.ds_phieu,{}),(xk.chi_tiet,{'name':'huy-A','cua':'huy'}),(xk.khoi_dong,{'cua':'huy'}),(xk.ds_da_huy,{}),(xk.tai_anh_huy,{'name':'huy-A'})]:bi_chan(fn,**kw)
    with _world(['XKH'],scope=['XKH','XKD']),xuat_data():
        assert [d['name'] for d in xk.ds_phieu()]==['huy-A']
        got=xk.chi_tiet('huy-A','huy');assert got['dong'] and got['chi_doc'] and got['tong_tien'] is None and got['dong'][0]['tien'] is None
        for name in ('huy-B','chuyen-A','nb-A','pv-A'):bi_chan(xk.chi_tiet,name,'huy')
        for fn in (xk.luu_xuat_huy,xk.ghi_so_xuat_huy,xk.xoa_ban_nhap,xk.luu_dieu_chuyen,xk.go_anh_xuat_huy):bi_chan(fn)
        assert xk.khoi_dong('huy')['duoc_duyet']==0
        bi_chan(xk.ds_phieu,'chuyen')
    old=nen_cu(xk)
    for scope in ([],CU_12):
        for fn,args in [('ds_phieu',()),('chi_tiet',('huy-A',)),('khoi_dong',())]:
            out=[]
            for mod in (old,xk):
                with _world(scope=scope,roles=['Stock User']),xuat_data(),patch.dict(mod.__dict__,{'_cong_ty':lambda:'CT-A','_kho_that':lambda ct:[Dong(name='KHO-A')]}):
                    # Separate capture excludes the fixture setup itself.
                    with xuat_data() as (calls,_):out.append((getattr(mod,fn)(*args),copy.deepcopy(calls)))
            assert out[0]==out[1],fn
    with _world(scope=['XKH'],roles=['Stock User']),xuat_data():
        bi_chan(xk.chi_tiet,'huy-A')
        assert xk._doc_chi_tiet('huy-A')['dong']
        assert xk.khoi_dong()['kho']


def thu_xuat(mod,cell,loai):
    from vagabond import bo_phan
    with _world(scope=[cell]),patch.object(frappe,'get_all',side_effect=AssertionError('trước cửa')):
        for fn,args in [('ds_phieu',()),('chi_tiet',(loai+'-A',)),('khoi_dong',())]:bi_chan(getattr(mod,fn),*args)
    with _world([cell],scope=[cell]),xuat_data(),patch.object(bo_phan,'danh_sach',return_value={'khoi':[]}):
        assert [r['name'] for r in mod.ds_phieu()]==[loai+'-A']
        got=mod.chi_tiet(loai+'-A');assert got['dong'] and got['tong_tien'] is None and got['chi_doc']
        assert 'DU-LIEU-KIN-THU' not in json.dumps([got,mod.ds_phieu()])
        with patch.object(frappe,'get_doc',side_effect=AssertionError('đọc phiếu trước phạm vi')):
            bi_chan(mod.chi_tiet,loai+'-B')
        if loai in ('nb','pv'):
            for other in ('huy','chuyen','nb','pv'):
                if other!=loai:bi_chan(mod.chi_tiet,other+'-A')
        bi_chan(mod.luu)
        if hasattr(mod,'ghi_so'):bi_chan(mod.ghi_so)
        assert mod.khoi_dong()['chi_doc']
    old=nen_cu(mod)
    for scope in ([],CU_12):
        for fn,args in [('ds_phieu',()),('chi_tiet',(loai+'-A',)),('khoi_dong',())]:
            out=[]
            for m in (old,mod):
                with _world(scope=scope,roles=['Stock User']),xuat_data() as (calls,_),patch.object(bo_phan,'danh_sach',return_value={'khoi':[]}):
                    out.append((getattr(m,fn)(*args),copy.deepcopy(calls)))
            assert out[0]==out[1],(cell,fn)


@ca('B2b3 XKNB: chỉ phiếu nội bộ, công ty, không ghi; nền không đổi')
def xknb():
    from vagabond import xuat_noi_bo
    thu_xuat(xuat_noi_bo,'XKNB','nb')


@ca('B2b3 XKPV: chỉ phiếu phục vụ, không tráo nội bộ, nền giữ nguyên')
def xkpv():
    from vagabond import xuat_phuc_vu_ban
    thu_xuat(xuat_phuc_vu_ban,'XKPV','pv')
    with _world(scope=['XKPV']):bi_chan(xuat_phuc_vu_ban.bang_dem,'KHO-A')
    with _world(['XKPV'],scope=['XKPV']),kho_data() as (_,rows):
        bi_chan(xuat_phuc_vu_ban.bang_dem,'KHO-B')
        rows['Item'][0]['image']='/private/files/banh.jpg'
        with patch.object(xuat_phuc_vu_ban,'trong_pham_vi',return_value=True):
            assert xuat_phuc_vu_ban.bang_dem('KHO-A')['dong'][0]['anh']==''


@ca('B2b3 XKD: điều chuyển không tráo huỷ, cửa cũ giữ bộ chọn và None')
def xkd():
    from vagabond import xuat_kho as xk,quyen_vao as q
    with _world(scope=['XKD'],roles=['Stock User']),patch.object(frappe,'get_doc',side_effect=AssertionError('trước cửa')):
        for fn,kw in [(xk.ds_phieu,{'loai':'chuyen'}),(xk.chi_tiet,{'name':'chuyen-A','cua':'chuyen'}),(xk.khoi_dong,{'cua':'chuyen'}),(xk.ds_da_huy,{'loai':'chuyen'})]:bi_chan(fn,**kw)
    with _world(['XKD'],scope=['XKH','XKD']),xuat_data():
        assert [d['name'] for d in xk.ds_phieu('chuyen')]==['chuyen-A']
        assert xk.chi_tiet('chuyen-A','chuyen')['chi_doc']
        for name in ('chuyen-B','huy-A','nb-A','pv-A'):bi_chan(xk.chi_tiet,name,'chuyen')
        bi_chan(xk.ds_phieu,'huy');bi_chan(xk.luu_dieu_chuyen)
    old=nen_cu(xk)
    for scope in ([],CU_12):
        out=[]
        for mod in (old,xk):
            with _world(scope=scope,roles=['Stock User']),xuat_data() as (calls,_):out.append((mod.ds_phieu('chuyen'),copy.deepcopy(calls)))
        assert out[0]==out[1]
    with _world(scope=['XKH','XKD'],roles=['Stock User']),patch.object(q,'duoc_vao',return_value=None),xuat_data():
        assert xk.chi_tiet('chuyen-A')['dong']


@ca('B2b3 XKTRA: phiếu trả thật, nguồn nhập cùng công ty và không trả hàng')
def xktra():
    from vagabond import tra_ncc as tr
    thu_xuat(tr,'XKTRA','tra')
    with _world(['XKTRA'],scope=['XKTRA']),xuat_data():
        bi_chan(tr.chi_tiet,'nhap-A');bi_chan(tr.dong_cua_phieu,'nhap-B')
        assert [r['name'] for r in tr.phieu_cua_ncc('NCC-THU')]==['nhap-A']
        # Returned quantities read through same-company return parents.
        with patch.object(tr,'_da_tra_theo_ma',return_value={}) as read:
            r=tr.dong_cua_phieu('nhap-A');assert r['dong'][0]['don_gia'] is None
            assert read.call_args.kwargs['cong_ty']=='CT-A'
    with _world(scope=['XKTRA']):
        bi_chan(tr.dong_cua_phieu,'nhap-A');bi_chan(tr.phieu_cua_ncc,'NCC-THU')


@ca('B2b3 XKSI: phiếu giao cùng công ty, che liên hệ và không lập')
def xksi():
    from vagabond import xuat_ban as xb
    with patch.object(xb,'canh_bao_trung_kho',return_value=''):
        thu_xuat(xb,'XKSI','si')
    with _world(scope=['XKSI']):bi_chan(xb.tim_khach)
    with _world(['XKSI'],scope=['XKSI']),xuat_data() as (_,docs):
        docs['Delivery Note','si-A']['customer']='KH-A'
        docs['Delivery Note','si-B']['customer']='KH-B'
        for x in ('A','B'):
            docs['Customer','KH-'+x]=Dong(name='KH-'+x,customer_name='Khách thử '+x,disabled=0)
        assert [d['name'] for d in xb.tim_khach()]==['KH-A']
        docs['Delivery Note','si-A']['vgb_dien_giai']='Số điện thoại thử'
        r=xb.ds_phieu()[0];assert not r['vgb_dien_giai'] and not r['remarks']
        docs['Delivery Note','si-A']['is_return']=1
        bi_chan(xb.chi_tiet,'si-A')


@contextmanager
def chang_data(mod):
    with kho_data() as (calls,rows),patch.dict(mod.__dict__,{'kho_cua_bep':lambda bep:[{'kho':'KHO-'+x,'bep':'baker','chang':'thanh_pham'} for x in ('A','B')], '_chang_theo_bom':lambda:{'BANH-THU':'thanh_pham'}}):
        yield calls


@ca('B2b3 TONCHANG: thu trước dữ liệu, giữ tồn mọi công ty, lõi việc khác và nền giữ nguyên')
def tonchang():
    from vagabond import ton_chang as tc
    with _world(scope=['TONCHANG']),patch.object(frappe,'get_all',side_effect=AssertionError('trước cửa')):bi_chan(tc.ton_theo_chang)
    with _world(['TONCHANG'],scope=['TONCHANG']),chang_data(tc):
        r=tc.ton_theo_chang();assert r['ds'][0]['sl']==4 and not r['lap_duoc']
        assert [k['kho'] for k in r['ds'][0]['kho']]==['KHO-A','KHO-B']
        bi_chan(tc.tao_phieu_ve_dung_kho,'BANH-THU','KHO-A',2)
    old=nen_cu(tc)
    for scope in ([],CU_12,['TONCHANG']):
        out=[]
        for mod in (old,tc):
            with _world(['TONCHANG'],scope=scope),chang_data(mod) as calls:out.append((mod.ton_theo_chang(),copy.deepcopy(calls)))
        assert out[0]==out[1]
    with _world(scope=['TONCHANG']),chang_data(tc):assert tc._doc_ton_theo_chang()['ds'][0]['sl']==4


def cua_doc():
    import inspect
    d=json.loads(Path(__file__).with_name('cua_doc_b2b3.json').read_text())
    for api,row in d['api'].items():
        if row['loai']!='cua':continue
        mod,fn=api.rsplit('.',1);f=getattr(importlib.import_module(mod),fn)
        for args in row.get('ca_thu',[{}]):
            kw={k:'THU' for k,v in inspect.signature(f).parameters.items() if v.default is inspect.Parameter.empty}
            kw.update(args);yield api,f,kw


@ca('B2b3: mọi cửa kiểm kê từ chối trước dữ liệu, kể cả hai nhánh dùng chung')
def cac_cua():
    from vagabond.quyen_vao_thuan import O_THU_DUOC
    for api,fn,kw in cua_doc():
        with _world(scope=O_THU_DUOC,roles=['Stock User']),patch.object(frappe,'get_all',side_effect=AssertionError(api)),patch.object(frappe.db,'get_value',side_effect=AssertionError(api)),patch.object(frappe,'get_doc',side_effect=AssertionError(api)),patch.object(frappe.db,'exists',side_effect=AssertionError(api)):
            assert bi_chan(fn,**kw)[1]=='Bạn chưa được vào mục này.',api


@ca('B2b3: ảnh phiếu kiểm quan hệ trước bytes và chọn cách mở theo tên tệp')
def anh_phieu():
    from vagabond import xuat_kho as xk,xuat_noi_bo as nb,tra_ncc as tr
    for cell,fn,dt,name,field in [('XKH',xk.tai_anh_huy,'Stock Entry','huy-A','vgb_anh_xuat'),('XKNB',nb.tai_anh,'Stock Entry','nb-A','vgb_anh_xuat'),('XKTRA',tr.tai_anh,'Purchase Receipt','tra-A','vgb_anh_tra')]:
        with _world([cell],scope=[cell]),xuat_data() as (_,docs):
            docs[dt,name][field]='/private/files/thu.svg'
            val=frappe.db.get_value;doc=frappe.get_doc
            def value(typ,key,*a,**kw):
                if typ=='File':
                    assert key=={'file_url':'/private/files/thu.svg','attached_to_doctype':dt,'attached_to_name':name}
                    return 'TEP-THU'
                return val(typ,key,*a,**kw)
            f=types.SimpleNamespace(file_name='thu.svg',get_content=lambda:b'<svg/>')
            with patch.object(frappe.db,'get_value',side_effect=value),patch.object(frappe,'get_doc',side_effect=lambda typ,key:f if typ=='File' else doc(typ,key)),patch.object(frappe.local,'response',{},create=True):
                fn(name);assert frappe.local.response['display_content_as']=='attachment';assert frappe.local.response['filecontent']==b'<svg/>'
            with patch.object(frappe,'get_doc',side_effect=AssertionError('không đọc bytes ngoài quan hệ')):bi_chan(fn,name)
            bi_chan(fn,name[:-1]+'B')


@ca('B2b3: ô ngoài ảnh chụp không thành đường vòng đọc phiếu của ô bị thu')
def cua_cheo():
    from vagabond import xuat_noi_bo as nb,xuat_phuc_vu_ban as pv,xuat_kho as xk
    with _world(scope=['XKH'],roles=['Stock User']),xuat_data():
        bi_chan(nb.chi_tiet,'huy-A');bi_chan(pv.chi_tiet,'huy-A');bi_chan(xk.chi_tiet,'huy-A','chuyen')
        assert nb.chi_tiet('nb-A')['dong']


@ca('B2b3: dấu chỉ đọc một lần mỗi yêu cầu, không tải ảnh chụp ngoài phạm vi')
def dau_mot_lan():
    from vagabond import quyen_hieu_luc as h
    from vagabond.khung.kiem_thu.thu_quyen_ncc_no import cua_ban_that
    for api,fn,kw in cua_doc():
        for state in ({'da_tung_bat':False,'the_he':0,'ban':'','pham_vi':[]},{'da_tung_bat':True,'the_he':1,'ban':'BAN-THU','pham_vi':sorted(CU_12)}):
            calls=[]
            def sql(query,*a,**k):
                assert 'tabSingles' in query,api
                calls.append(query);return [(json.dumps(state),)]
            with cua_ban_that(),patch.object(frappe,'PermissionError',PermissionError,create=True),patch.object(frappe.local,'_vgb_b3a_dau',None,create=True),patch.object(frappe.db,'sql',side_effect=sql),patch.object(frappe,'get_roles',return_value=[]),patch.object(h,'doc_ban',side_effect=AssertionError('ảnh ngoài đợt')),patch.object(frappe,'get_all',return_value=[]),patch.object(frappe.db,'get_value',return_value=None),patch.object(frappe.db,'exists',return_value=False):
                for _ in range(2):
                    try:fn(**kw)
                    except (frappe.ValidationError,PermissionError):pass
                assert len(calls)==1,(api,calls)


def _kiem_ke(cwd=None):
    import os,subprocess
    d=json.loads(Path(__file__).with_name('cua_doc_b2b3.json').read_text())
    from vagabond.quyen_vao_thuan import O_THU_DUOC
    assert set(d['o_cong_bo'])=={'STOCK','NHANDC','NBANH','XKH','XKNB','XKPV','XKD','XKTRA','XKSI','TONCHANG','KHSX','INGIAY','BILLBEP','CTBOM','DXCT','TIEC','GOMMUA','KHMUA'}
    assert set(d['o_cong_bo'])<=O_THU_DUOC
    assert not set(d['man']) & set(d['ranh_man'])
    en=dict(os.environ,VGB_QUET_ROOTS=json.dumps(list(d['man'])),VGB_QUET_STOP=json.dumps(d['ranh_man']))
    actual=json.loads(subprocess.check_output(['node',str(Path(__file__).with_name('quet_cua_b2a.cjs').resolve())],env=en,text=True,cwd=cwd))
    for root,v in actual.items():
        r=d['man'][root];assert r['da_ra'] and v['apis'],root
        assert set(v['apis'])==set(r['api']),(root,set(v['apis'])^set(r['api']))
        assert set(v['apis'])<=set(d['api']);assert v['unknown']==r['chua_ro']
    for api,row in d['api'].items():
        assert row['loai'] in ('cua','ghi','dung_chung') and len(row['ly_do'])>30
        if row['loai']=='cua':
            mod,fn=api.rsplit('.',1);node=next(n for n in ast.parse(Path(mod.replace('.','/')+'.py').read_text()).body if isinstance(n,ast.FunctionDef) and n.name==fn)
            assert 'kiem_doc_o(' in ast.unparse(node),api


@ca('B2b3: kiểm kê xuyên màn đầy đủ, API mới chưa khai phải đỏ')
def kiem_ke():
    _kiem_ke()
    # Chạy riêng bộ đọc kiểm kê của bench, không nạp Frappe/ERPNext hay gọi site.
    tep=Path(__file__).parents[1]/'kiem_that/thu_quyen_b2b3.py'
    tree=ast.parse(tep.read_text());fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='_cua')
    env={'ast':ast,'json':json,'Path':Path,'__file__':str(tep)}
    exec(compile(ast.Module(body=[fn],type_ignores=[]),str(tep),'exec'),env)
    cua=env['_cua']()
    d=json.loads(Path(__file__).with_name('cua_doc_b2b3.json').read_text())
    assert set(cua)==set(d['o_cong_bo'])
    assert sum(map(len,cua.values()))==sum(1 for _ in cua_doc())
    import tempfile, shutil
    with tempfile.TemporaryDirectory() as tmp:
        bep=Path(tmp)/'vagabond/public/js/bep'
        shutil.copytree('vagabond/public/js/bep',bep)
        p=bep/'05-san-xuat.js'
        p.write_text(p.read_text().replace('async function scrStock() {', "async function scrStock() { api('vagabond.thu_moi.chua_khai');"))
        try:_kiem_ke(tmp)
        except AssertionError:pass
        else:raise AssertionError('lọt API mới')


@ca('B2b3: nguyên app mở mười ô, chỉ đọc không hiện nút ghi hoặc tự in')
def giao_dien():
    import subprocess
    subprocess.run(['node',str(Path(__file__).parent/'hanh_vi/quyen_b2b3.cjs')],check=True)


@ca('B2b3 NBANH: Sales User không có vai kho vẫn ghi rồi đọc lõi dù ô bị thu')
def nbanh_quay():
    from vagabond import nhan_banh as nb
    doc=types.SimpleNamespace(ngay='2026-12-28',diem='KHO-A',tinh_trang='Dang nhan')
    data={'ton':[]};doc.get=data.get;doc.set=lambda k,v:data.__setitem__(k,v);doc.append=lambda k,v:data[k].append(Dong(v));doc.save=lambda **kw:None
    with _world(scope=['NBANH'],roles=['Sales User']),patch.object(nb,'_ban_ghi',return_value=doc),patch.object(nb,'_ten_mon',return_value={'BANH-THU':{'ten':'Bánh thử'}}),patch.object(nb,'_doc_bang',return_value={'dong':[{'ma_hang':'BANH-THU'}]}) as core,patch.object(frappe.db,'commit') as commit:
        r=nb.dat_ton_dau('2026-12-28','KHO-A','BANH-THU',2)
        assert r['dong'] and data['ton'][0].so_luong==2
        core.assert_called_once_with('2026-12-28','KHO-A');commit.assert_called_once()
        bi_chan(nb.bang,'2026-12-28','KHO-A')


@ca('B2b3: nền lỗi vai cũ giữ nguyên cho mọi cửa có vai, không phát sinh truy vấn')
def nen_loi():
    for name in ('xuat_kho','nhan_banh','xuat_noi_bo','xuat_phuc_vu_ban','tra_ncc','xuat_ban'):
        mod=importlib.import_module('vagabond.'+name);old=nen_cu(mod)
        fs=json.loads(Path(__file__).with_name('mau_b2b3.json').read_text())[name]
        for fn in fs:
            if fn=='hang_chuyen_ve':continue
            for scope in ([],CU_12):
                with _world(scope=scope),patch.object(frappe,'get_all',side_effect=AssertionError('vai cũ trước dữ liệu')),patch.object(frappe.db,'get_value',side_effect=AssertionError('vai cũ trước dữ liệu')):
                    assert bi_chan(getattr(old,fn))==bi_chan(getattr(mod,fn)),(name,fn)


@ca('B2b3 ảnh món: URL hẹp, đổi món hoặc kho bị từ chối trước File')
def anh_mon():
    from vagabond import xuat_kho as xk,xuat_phuc_vu_ban as pv,nhan_banh as nb
    with _world(['XKPV'],scope=['XKPV']),xuat_data(),patch.object(xk,'anh_theo_ma',return_value={'BANH-THU':'/private/files/banh.jpg'}):
        assert 'xuat_phuc_vu_ban.tai_anh?' in pv.chi_tiet('pv-A')['dong'][0]['anh']
        with patch.object(tt,'_tai_anh_mon',side_effect=AssertionError('món không thuộc phiếu')):bi_chan(pv.tai_anh,'pv-A','MON-KHAC')
    with _world(['NBANH'],scope=['NBANH']),nb_data(nb),patch.object(tt,'_tai_anh_mon',side_effect=AssertionError('món ngoài sổ')):bi_chan(nb.tai_anh,'MON-KHAC','KHO-A','2026-12-28')


@ca('B2b3 NBANH: nguồn yêu cầu sản xuất lọc công ty trước khi cộng')
def nbanh_yeu_cau():
    from vagabond import nhan_banh as nb
    with patch.object(frappe.db,'get_value',return_value=[1,10]),patch.object(frappe.db,'sql',return_value=[]) as sql:
        nb._yeu_cau_ngay('2026-12-28','KHO-A',cong_ty='CT-A')
        assert 'm.company = %(cong_ty)s' in sql.call_args.args[0]
        assert sql.call_args.args[1]['cong_ty']=='CT-A'
