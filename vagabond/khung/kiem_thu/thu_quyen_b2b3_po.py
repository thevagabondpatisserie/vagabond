"""PO và các cửa phụ: quyền ô không thay quyền thao tác hoặc quyền tệp."""
import copy
import io
import json
import types
from pathlib import Path
from contextlib import contextmanager
from unittest.mock import patch
import frappe
from vagabond import mua_hang as m, ncc
from vagabond.khung.kiem_thu.nen import ca
from vagabond.khung.kiem_thu.thu_quyen_b2b1 import _world, CU_12
from vagabond.khung.kiem_thu.thu_quyen_b2b3_2 import du_lieu, Dong, bi_chan, ct_data, nen_cu


@contextmanager
def po_data(mod=m):
    from vagabond import nhan_hang, ncc_tra_loi, hang_duoc_mua, sua_don_mua, ten_ho_so, nhan_du, dat_san, thue_don_mua
    rows={'Purchase Order':[], 'Purchase Order Item':[]}
    for x in ('A','B'):
        dong=Dong(name='DONG-'+x,parent='PO-'+x,parenttype='Purchase Order',item_code='NL-THU',item_name='Bột thử',qty=10,received_qty=3,uom='Gram',warehouse='KHO-'+x,rate=98765,amount=987650,vgb_dan_ncc='KIN-THU')
        rows['Purchase Order Item'].append(dong)
        rows['Purchase Order'].append(Dong(name='PO-'+x,company='CT-'+x,supplier='NCC-THU',supplier_name='Nhà cung cấp thử',transaction_date='2099-01-01',schedule_date='2099-01-02',status='To Receive and Bill',docstatus=1,per_received=30,per_billed=0,items=[dong],vgb_huy=0,terms='KIN-THU',owner='nguoi-thu@example.invalid',grand_total=987650,net_total=987650,total_taxes_and_charges=0,total_qty=10,bank_account='TK-THU-KIN'))
    with du_lieu(rows) as calls, patch.dict(mod.__dict__, {'_o_gui_thu':lambda *a:[], '_o_giao_du':lambda:[], '_o_hen_lai':lambda:[], '_lich_su_nhan_po':lambda *a:[], '_tinh_trang_gui_thu':lambda *a:{}}), \
            patch.object(nhan_hang,'con_lai_theo_don',return_value={'PO-A':{'sl_con':7,'so_mon_con':1}}), \
            patch.object(ncc_tra_loi,'don_cho_xu',return_value=set()),patch.object(ncc_tra_loi,'con_hieu_luc',return_value={}), \
            patch.object(ncc_tra_loi,'lich_nghi',return_value=[]),patch.object(hang_duoc_mua,'gan',return_value=None), \
            patch.object(sua_don_mua,'khoa_vi',return_value=''),patch.object(ten_ho_so,'tep_cua',return_value=[]), \
            patch.object(nhan_du,'thong_tin',return_value=None),patch.object(dat_san,'khoi',return_value=None), \
            patch.object(thue_don_mua,'thue_hien',return_value={}),patch.object(m._cho,'don_dang_nhan',return_value=set()), \
            patch.object(m._dmhd,'doc',return_value={}):
        yield calls,rows


def po_nen_cu():
    old=types.ModuleType('nen_po');old.__dict__.update(m.__dict__)
    exec('\n\n'.join(json.loads(Path(__file__).with_name('mau_b2b3_po.json').read_text()).values()),old.__dict__)
    return old


@ca('B2b3 PO: thu trước dữ liệu, thêm đọc đúng công ty và DTO không có tiền, hồ sơ, người lập')
def po():
    from vagabond import bao_gia_mua as bg, sua_don_mua as sua, don_mua_cho as cho, nhan_du
    with _world(scope=['PO']),patch.object(ncc,'_cong_ty_doc',side_effect=AssertionError('phạm vi trước cửa')),patch.object(frappe,'get_all',side_effect=AssertionError('đọc trước cửa')),patch.object(frappe.db,'get_value',side_effect=AssertionError('đọc trước cửa')):
        bi_chan(m.ds_po);bi_chan(m.xem_po,'PO-A');bi_chan(bg.tai_bo,'PO-A')
    with _world(['PO'],scope=['PO']),po_data() as (calls,rows):
        ds=m.ds_po(0);assert [d['name'] for d in ds['don']]==['PO-A'] and ds['chi_doc']
        r=m.xem_po('PO-A');assert r['mon']==[{'ma':'NL-THU','ten':'Bột thử','sl':10,'da_nhan':3,'con_lai':7,'dvt':'Gram'}]
        assert set(r)=={'name','ncc','ten_ncc','ngay','hen','nhom','trang_thai','docstatus','chi_doc','mon'}
        assert set(ds['don'][0])=={'name','supplier','supplier_name','ngay','hen','nhom','trang_thai','docstatus','chi_doc'}
        assert '98765' not in str([r,ds]) and 'KIN-THU' not in str([r,ds]) and 'nguoi-thu' not in str([r,ds])
        assert not any(c[0]=='doc' for c in calls)
        before=len(calls);bi_chan(m.xem_po,'PO-B');assert not any(c[:2]==('all','Purchase Order Item') for c in calls[before:])
        assert not m.ds_po(0,ncc='NCC-KHAC')['don']
        # Bộ lọc nhiều lựa chọn và hoá đơn nối qua phiếu nhập: người chỉ xem thấy đúng như người mua hàng.
        nhom=ds['don'][0]['nhom'];nhieu=nhom+'|huy'
        assert [d['name'] for d in m.ds_po(0,nhom=nhieu)['don']]==['PO-A'] and not m.ds_po(0,nhom='huy|dong')['don']
        with patch.object(m,'_nhom_po',side_effect=lambda d,hd=None:'co' if hd=={'PO-A':1} else 'khong'),patch.object(m._dmhd,'doc',return_value={'PO-A':1}):
            assert m.ds_po(0)['don'][0]['nhom']=='co' and m.xem_po('PO-A')['nhom']=='co'
        assert not m.ds_po(0,tu_khoa='PO-B')['don']
        for fn,args in [(bg.tai_bo,('PO-A',)),(bg.xac_nhan,('PO-A',)),(bg.them_ho_so,('PO-A',[])),(bg.doc_bao_gia,([],)),(bg.luu,('{}',)),(sua.sua,('PO-A','DONG-A',100)),(cho.hen_lai,('PO-A','2099-01-03')),(nhan_du.duyet,('PO-A',))]:
            bi_chan(fn,*args)


@ca('B2b3 PO: nền có dòng và lỗi cũ giữ nguyên; thu ô không chặn lõi nhận hàng, gom mua')
def po_nen():
    old=po_nen_cu()
    for scope in ([],CU_12,['PO']):
        out=[]
        for mod in (old,m):
            with _world(['PO'],scope=scope,roles=['Purchase User']),po_data(mod) as (calls,_):
                out.append((mod.ds_po(0),mod.xem_po('PO-A'),copy.deepcopy(calls)))
        assert out[0]==out[1]
    for scope in ([],CU_12):
        with _world(scope=scope):
            assert bi_chan(old.ds_po)==bi_chan(m.ds_po)
            assert bi_chan(old.xem_po,'PO-A')==bi_chan(m.xem_po,'PO-A')
    with _world(scope=['PO'],roles=['Purchase User']),po_data():
        bi_chan(m.ds_po);assert m._doc_ds_po(0)['don'] and m._doc_xem_po('PO-A')['mon']
        # Các lõi đang dùng bởi nhận hàng và gom mua không đi qua cửa PO.
        from vagabond import nhan_hang, gom_mua
        assert nhan_hang.con_lai_theo_don(['PO-A'])['PO-A']['sl_con']==7
        from vagabond.khung.kiem_thu.thu_quyen_b2b3_2 import gom_data
        with gom_data(gom_mua):assert gom_mua.dong_cho_gom()


@ca('B2b3 PO: bộ hồ sơ gác ô rồi vai cũ; cửa mở tệp dùng chung giữ quyền File')
def po_tep():
    from vagabond import bao_gia_mua as bg,ten_ho_so as hs
    f=types.SimpleNamespace(attached_to_doctype='Purchase Order',attached_to_name='PO-A',file_name='thu.txt',get=lambda k:None,is_downloadable=lambda:True,get_content=lambda **kw:b'THU')
    with patch.object(frappe,'get_doc',return_value=f),patch.object(frappe.db,'exists',return_value=True),patch.object(frappe.db,'get_value',return_value='Nhà cung cấp thử'),patch.object(hs,'tep_cua',return_value=[{'tep':'F-THU','ten':'thu.txt'}]),patch.object(frappe.local,'response',Dong(),create=True):
        for scope in ([],CU_12,['PO']):
            with _world(['PO'],scope=scope,roles=['Purchase User']):
                bg.tai_bo('PO-A');assert frappe.local.response.filecontent.startswith(b'PK')
                hs.mo(tep='F-THU');assert frappe.local.response.filecontent==b'THU'
        # Thu ô PO chặn cả bộ hồ sơ của màn, không đụng cửa mở tệp dùng chung với nhận hàng, hoá đơn.
        with _world(scope=['PO'],roles=['Purchase User']):
            bi_chan(bg.tai_bo,'PO-A')
            hs.mo(tep='F-THU');assert frappe.local.response.filecontent==b'THU'
        with _world(['PO'],scope=['PO']):
            bi_chan(bg.tai_bo,'PO-A')
            f.is_downloadable=lambda:False;bi_chan(hs.mo,tep='F-THU')


@ca('B2b3 cửa phụ: thêm ô không thay vai xuất/soạn công thức, lập đề xuất và chọn món kho')
def cua_phu():
    from vagabond import cong_thuc as ct,de_xuat_cong_thuc as dx,gom_mua as gm,nhan_banh as nb,xuat_ban as xb,tra_ncc as tr,xuat_phuc_vu_ban as pv
    cases=[('CTBOM',ct.xuat_excel,()),('CTBOM',ct.banh_trong_hop,('THU',)),
           ('DXCT',dx.tu_cong_thuc,('THU',)),('DXCT',dx.goi_y_ma,('THU',)),('DXCT',dx.goi_y_size_dong,({},[])),('DXCT',dx.gia_ma,('THU',)),
           ('GOMMUA',gm.tim_ncc,()),('NBANH',nb.tim_mon,()),('NBANH',nb.mon_hay_nhan,()),
           ('XKPV',pv.bang_dem,()),('XKSI',xb.tim_khach,()),('XKTRA',tr.phieu_cua_ncc,()),('XKTRA',tr.dong_cua_phieu,('THU',))]
    vai_cu={'CTBOM':ct._kiem_soan,'DXCT':dx._kiem_lap,'GOMMUA':gm._kiem_quyen,
            'NBANH':nb._quyen,'XKSI':xb._kiem_quyen,'XKTRA':tr._kiem_quyen,'XKPV':pv.xuat_kho._duoc_xuat}
    for cell,fn,args in cases:
        with _world([cell],scope=[cell]),patch.object(frappe,'get_all',side_effect=AssertionError('vai chưa qua đã đọc')),patch.object(frappe,'get_doc',side_effect=AssertionError('vai chưa qua đã đọc')),patch.object(frappe.db,'sql',side_effect=AssertionError('vai chưa qua đã đọc')),patch.object(frappe.db,'get_value',side_effect=AssertionError('vai chưa qua đã đọc')):
            expected=bi_chan(ct._kiem_xuat if fn is ct.xuat_excel else vai_cu[cell])
            assert bi_chan(fn,*args)==expected, fn.__name__+' phải báo đúng lỗi quyền cũ, không lấy lỗi thiếu đầu vào thay quyền'
    # Vai xem CTBOM chưa bao giờ được xuất: so đúng loại/câu lỗi với nền.
    old=nen_cu(ct)
    with _world(['CTBOM'],scope=['CTBOM'],roles=['Manufacturing User']):
        assert bi_chan(ct.xuat_excel)==bi_chan(old.xuat_excel)
    import sys
    xlsx=types.ModuleType('frappe.utils.xlsxutils');xlsx.make_xlsx=lambda b,*a:io.BytesIO(json.dumps(b,default=str).encode())
    for scope in ([],CU_12,['CTBOM']):
        out=[]
        for mod in (old,ct):
            with _world(['CTBOM'],scope=scope,roles=['Manufacturing Manager']),ct_data(mod) as (calls,_),patch.dict(sys.modules,{'frappe.utils.xlsxutils':xlsx}):
                out.append((mod.xuat_excel(bom='BOM-A'),copy.deepcopy(calls)))
        assert out[0]==out[1]


@ca('B2b3 PO: cửa khung cũ bị thu, thêm ô không mở vai; lõi dùng chung giữ nguyên')
def po_khung():
    from vagabond.khung import ds
    with patch.object(ds,'lay_bang',return_value=m.BANG_PO),patch.object(ds,'_doc_bang',return_value={'dong':[{'name':'PO-A'}]}) as read:
        with _world(scope=['PO'],roles=['Purchase User']):bi_chan(ds.chay,'PO');read.assert_not_called()
        with _world(['PO'],scope=['PO']):bi_chan(ds.chay,'PO');read.assert_not_called()
        for scope in ([],CU_12,['PO']):
            with _world(['PO'],scope=scope,roles=['Purchase User']):assert ds.chay('PO')['dong']
        with _world(scope=['PO'],roles=['Purchase User']):assert ds.dung(m.BANG_PO,{})['dong']
