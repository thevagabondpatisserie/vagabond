"""B2b.1: cửa đọc, dispatcher, bản chụp 12 ô cũ và sổ API xuyên tệp."""
import ast
import importlib
import json
from contextlib import contextmanager, ExitStack
from pathlib import Path
from unittest.mock import patch
import frappe
from vagabond import quyen_vao as q
from vagabond.khung.kiem_thu.nen import ca

CUA = {
    'BCSANG': [('phan_tich', 'bang_sang', {}), ('phan_tich', 'nguoi_de_giao', {'khoa':'THU'})],
    'BCHUB': [('bao_cao', 'danh_sach', {})],
    'BGIA': [('bang_gia','danh_sach',{}), ('bang_gia','mau_excel',{})],
    'TRUKHO': [('tru_kho_bu','ds_chua_tru_kho',{}), ('khung.cong_cu_ds','xuat_excel',{'man':'tru_kho'})],
    'CP242': [('chi_phi_242','danh_sach',{}), ('chi_phi_242','danh_muc',{}), ('chi_phi_242','chi_tiet',{'ten':'THU'}), ('chi_phi_242','xem_thang',{'ky':'2026-12'})],
    'DSMETA': [('chi_phi_meta','ds_thang',{}), ('chi_phi_meta','chi_tiet_thang',{'ky':'2026-12'})],
}
for _ma in ('BC03','BC04','BC05','BC08','BC07'):
    CUA['BC:'+_ma] = [('bao_cao', 'chay', {'ma':_ma}), ('bao_cao', 'xuat_excel', {'ma':_ma})]
for _ma in ('DMSP','DMNSP','DMDVT','DMQD','DMKHO','DMBOM','DMNCC','DMNNCC','DMGIA','DMKH','DMNKH','DMPT','DMNH','DMTK','DMTHUE','DMTHUEM'):
    CUA['DM:'+_ma] = [('khung.ds','chay',{'ma':_ma})]
CU_12 = {'HOMNAY','CRMGOI','CRMNHOM','CRMDY','CRMCD','CRMHQ','CRMZL','MAUZL','QCMETA','GRABLAI','GIAMGIA','MONDK'}


def _throw(msg, cls=None, **kw):
    raise (cls or frappe.ValidationError)(msg)


def _cs(*allow, scope=None):
    return {'luoc_do':1, 'phien_ban':2, 'pham_vi':list(CUA if scope is None else scope),
            'nguoi':{'thu@example.invalid':{'creation':'2026-12-28', 'bao_ve':False, 'o':list(allow)}}}


@contextmanager
def _world(allow=(), scope=None, roles=()):
    with ExitStack() as st:
        st.enter_context(patch.object(q,'doc_chinh_sach_hieu_luc',return_value=_cs(*allow,scope=scope)))
        st.enter_context(patch.object(q,'_danh_tinh',return_value={'creation':'2026-12-28','enabled':1}))
        st.enter_context(patch.object(frappe.session,'user','thu@example.invalid'))
        st.enter_context(patch.object(frappe,'get_roles',return_value=list(roles)))
        st.enter_context(patch.object(frappe,'PermissionError',PermissionError,create=True))
        st.enter_context(patch.object(frappe,'throw',side_effect=_throw))
        st.enter_context(patch.object(frappe,'get_module',side_effect=importlib.import_module,create=True))
        yield


def _call(mod, fn, args):
    return getattr(importlib.import_module('vagabond.'+mod),fn)(**args)


@ca('B2b.1 27 ô: mọi cửa trực tiếp bị thu trước khi đọc dữ liệu')
def tat_ca_cua():
    assert q.O_THU_DUOC == CU_12  # Chưa công bố: còn chênh một SQL đọc dấu trên request lạnh.
    with _world(roles=['Accounts Manager','Vagabond Bao cao']), patch.object(frappe,'get_all',side_effect=AssertionError('đọc khi bị thu')):
        for cell, entries in CUA.items():
            for mod, fn, args in entries:
                try: _call(mod,fn,args)
                except PermissionError as e: assert str(e) == 'Bạn chưa được vào mục này.', (cell,fn,str(e))
                else: raise AssertionError((cell,fn,'bỏ lọt cửa'))


@ca('B2b.1 bản 12 ô đã áp dụng không thu hay cấp 27 ô của đợt sau')
def ban_cu():
    with _world(scope=CU_12):
        for cell in CUA:
            called=[]
            def old(): called.append(1); return 'cũ'
            assert q.kiem_doc_o(cell,old) == 'cũ'
            assert called == [1]
        k={'o_trang_chu':{'ma':['ACC','DM:DMSP','BC:BC03','BGIA']}}
        q.ghep_boot(k)
        assert set(k['o_trang_chu']['ma']) == {'ACC','DM:DMSP','BC:BC03','BGIA'}


@ca('B2b.1 mã danh mục kín: thêm một ô không mở ô khác hoặc tạo danh mục')
def danh_muc():
    from vagabond.khung import ds
    with _world(['DM:DMDVT']), patch.object(frappe,'get_all',return_value=[]):
        r=ds.chay(' dmdvt ')
        assert r['ma']=='DMDVT' and not r['tao']
        for fn, args in [(ds.chay,{'ma':'DMNH'}),(ds.tao_moi,{'ma':'DMDVT','gt':{}}),(ds.tim_lien_ket,{'ma':'DMDVT','o':'ten'})]:
            try: fn(**args)
            except (PermissionError,frappe.ValidationError): pass
            else: raise AssertionError('mở ô hoặc thao tác khác')
        try: ds.chay('SAI')
        except frappe.ValidationError as e: assert str(e)=='Không có màn danh sách mã SAI.'
        else: raise AssertionError('mã lạ lọt')


@ca('B2b.1 lõi danh mục không đổi cửa vai của PO, HDM và bộ chọn chung')
def dung_chung():
    from vagabond.khung import ds
    b=ds.lay_bang('DMDVT')
    with _world(['DM:DMDVT']), patch.object(frappe,'get_all',side_effect=AssertionError('vượt cửa cũ')):
        try: ds.dung(b)
        except frappe.ValidationError as e: assert str(e)==b['loi_quyen']
        else: raise AssertionError('lõi dùng chung bị mở rộng')
    with _world(scope=CU_12), patch.object(ds,'dung',return_value={'cũ':1}) as old:
        assert ds.chay('PO')=={'cũ':1}; old.assert_called_once()


@ca('B2b.1 báo cáo theo đúng mã, không lộ tổng từ danh sách khi chỉ có một báo cáo')
def bao_cao():
    from vagabond import bao_cao as bc
    with _world(['BC:BC03']), patch.object(bc,'_hoa_don',return_value=[]):
        assert bc.chay('BC03')['ma']=='BC03'
        for fn,args in [(bc.chay,{'ma':'BC04'}),(bc.xuat_excel,{'ma':'BC04'}),(bc.danh_sach,{})]:
            try: fn(**args)
            except PermissionError: pass
            else: raise AssertionError('mở rộng báo cáo/tổng doanh thu')
        # Báo cáo không có ô riêng không được mở chỉ bằng BCHUB.
    with _world(['BCHUB']), patch.object(bc,'_hoa_don',side_effect=AssertionError('đọc tổng qua báo cáo khác')):
        try: bc.chay('BC01')
        except frappe.ValidationError: pass
        else: raise AssertionError('BCHUB cấp toàn bộ báo cáo')


@ca('B2b.1 cấp đọc không chạy ghi bù bảng giá, 242 và dựng bảng sáng')
def khong_ghi_bu():
    from vagabond import bang_gia as bg, chi_phi_242 as cp, phan_tich as pt
    import datetime
    with _world(['BGIA','CP242','BCSANG']), patch.object(frappe,'get_all',return_value=[]), patch.object(frappe.db,'sql',return_value=[]), patch.object(frappe.db,'get_value',return_value=None), patch.object(frappe.db,'exists',return_value=False):
        with patch.object(bg,'_bao_dam_bang_gia',side_effect=AssertionError('ghi bảng giá')):
            bg.danh_sach()
        with patch.object(cp,'_cty',return_value='Công ty thử'), patch.object(cp,'_rows',return_value=[]), patch.object(cp,'_co_242_chua_gan',return_value=[]), patch.object(cp,'quet',side_effect=AssertionError('ghi 242')):
            cp.danh_sach()
        with patch.object(pt,'_doc_bang',return_value=None), patch.object(pt,'_viec_bang_sang',return_value=[]), patch.object(pt,'_hom_nay',return_value=datetime.date(2026,12,28)), patch.object(pt,'_xep_dung',side_effect=AssertionError('xếp lịch ghi')):
            pt.bang_sang()


@ca('B2b.1 quyền ghi giữ nguyên khi thêm mọi ô đọc')
def khong_mo_ghi():
    from vagabond import bang_gia as bg, chi_phi_242 as cp, chi_phi_meta as cm, phan_tich as pt
    with _world(CUA), patch.object(cp,'_cty',return_value='Công ty thử'):
        for fn,args in [(bg.dat_gia,{'ma_mon':'THU','gia':1}),(cp.khai,{'ten':'THU'}),(cp.ghi_so_thang,{'ky':'2026-12'}),(cm.lap,{'ky':'2026-12'}),(pt.tinh_lai,{})]:
            try: fn(**args)
            except (PermissionError,frappe.ValidationError): pass
            else: raise AssertionError('cấp ô mở ghi '+fn.__name__)


@ca('B2b.1 so nền: kết quả, lỗi và truy vấn nghiệp vụ trước/sau với cùng dữ liệu rỗng')
def so_nen():
    import types, datetime
    fixture=json.loads(Path(__file__).with_name('mau_quyen_b2b1.json').read_text())
    choices={
        'khung/ds':[('chay',{'ma':cell[3:]}) for cell in CUA if cell.startswith('DM:')]+[('chay',{'ma':'SAI'})],
        'bang_gia':[('danh_sach',{})],
        'tru_kho_bu':[('ds_chua_tru_kho',{}),('xuat_ds',{})],
        'chi_phi_242':[('danh_sach',{})],
        'chi_phi_meta':[('ds_thang',{})],
        'phan_tich':[('bang_sang',{}),('dem_trang_chu',{})],
        'bao_cao':[('danh_sach',{}),('chay',{'ma':'BC03'}),('chay',{'ma':'BC04'}),('chay',{'ma':'SAI'})],
    }
    def run(obj, fn, args, roles, state):
        calls=[]
        def record(kind, value):
            def read(*a,**kw): calls.append((kind,a,kw)); return value
            return read
        with ExitStack() as st:
            st.enter_context(patch.object(frappe,'get_roles',return_value=roles))
            st.enter_context(patch.object(frappe,'PermissionError',PermissionError,create=True))
            st.enter_context(patch.object(frappe,'get_module',side_effect=importlib.import_module,create=True))
            st.enter_context(patch.object(frappe,'throw',side_effect=_throw))
            st.enter_context(patch.object(frappe,'get_all',side_effect=record('get_all',[])))
            for key,val in [('sql',[]),('get_value',None),('exists',True),('count',0)]:
                st.enter_context(patch.object(frappe.db,key,side_effect=record(key,val),create=True))
            # Dấu đã đọc bởi cơ chế chung B3a. Ca riêng bên dưới đo cả request lạnh.
            st.enter_context(patch.object(q,'doc_chinh_sach_hieu_luc',return_value=state))
            fixes={'_cty':lambda *a:'Công ty thử','_rows':lambda c:[], '_co_242_chua_gan':lambda c:[],
                   '_ds_ky':lambda n:[], '_doc_bang':lambda:{}, '_viec_bang_sang':lambda:[],
                   '_hom_nay':lambda:datetime.date(2026,12,28),'_tap':lambda *a:[],
                   '_hoa_don':lambda *a,**kw:[], '_diem_ban':lambda:[]}
            if obj.__name__ != 'vagabond.phan_tich': fixes.pop('_doc_bang')
            st.enter_context(patch.dict(obj.__dict__,{k:v for k,v in fixes.items() if k in obj.__dict__}))
            try: outcome=('ok',getattr(obj,fn)(**args))
            except Exception as e: outcome=(type(e).__name__,str(e))
        assert outcome[0] in ('ok','ValidationError','PermissionError'), (obj.__name__,fn,outcome)
        return outcome,calls
    total=0
    for mod,cases in choices.items():
        current=importlib.import_module('vagabond.'+mod.replace('/','.'))
        old=types.ModuleType('nen_'+mod); old.__dict__.update(current.__dict__)
        exec(compile('\n\n'.join(fixture[mod].values()),'nen_b2b1_'+mod,'exec'),old.__dict__)
        for fn,args in cases:
            for roles in [[],['Accounts User'],['Accounts Manager'],['Vagabond Bao cao']]:
                for state in [None,_cs(scope=CU_12)]:
                    with patch.object(frappe.session,'user','thu@example.invalid'):
                        a=run(old,fn,args,roles,state); b=run(current,fn,args,roles,state)
                    assert a==b,(mod,fn,args,roles,a,b)
                    total+=1
    assert total==224, total


@ca('B2b.1 đo riêng dấu B3a: request lạnh thêm đúng một SQL, đọc tiếp dùng bộ nhớ')
def do_dau_lanh():
    from vagabond import quyen_hieu_luc as h
    sql=[]
    def read(*a,**kw):
        sql.append((a,kw));return [(json.dumps({'da_tung_bat':False,'the_he':0,'ban':'','pham_vi':[]}),)]
    with patch.object(frappe.local,'_vgb_b3a_dau',None,create=True), patch.object(frappe.db,'sql',side_effect=read):
        assert h.doc_dau()['da_tung_bat'] is False
        for cell in CUA: q.kiem_doc_o(cell,lambda:None)
        assert len(sql)==1


def _kiem_ke(env=None):
    import subprocess, os
    p=Path(__file__).parent
    declared=json.loads((p/'cua_doc_b2b1.json').read_text())
    en=dict(os.environ, **(env or {}), VGB_QUET_ROOTS=json.dumps(list(declared['man'])))
    actual=json.loads(subprocess.run(['node',str(p/'quet_cua_b2a.cjs')],env=en,capture_output=True,text=True,check=True).stdout)
    for name, got in actual.items():
        assert sorted(got['apis']) == sorted(declared['man'][name]['api']), name
        assert got['unknown']==declared['man'][name]['chua_ro'], name
        for api in got['apis']:
            row=declared['api'][api]
            assert len(row['ly_do'])>30
            if not declared['man'][name]['da_ra']: continue
            assert row['loai']!='chua_thu', (name,api)
            if row['loai']!='cua': continue
            mod,fn=api.rsplit('.',1)
            code=Path(mod.replace('.','/')+'.py').read_text()
            node=next(n for n in ast.parse(code).body if isinstance(n,ast.FunctionDef) and n.name==fn)
            assert row['ham_gac']+'(' in ast.unparse(node), api
    from vagabond.khung import cong_cu_ds
    assert cong_cu_ds.MAN_XUAT['tru_kho']=='vagabond.tru_kho_bu.xuat_ds'
    from vagabond import tru_kho_bu
    import inspect
    assert 'kiem_doc_o(' in inspect.getsource(tru_kho_bu.xuat_ds)


@ca('B2b.1 kiểm kê API xuyên mọi tab, sheet, xem thêm, xuất và lời gọi ở tệp khác')
def kiem_ke():
    _kiem_ke()


@ca('B2b.1 thêm API chưa khai vào màn danh mục thì chốt kiểm kê phải đỏ')
def api_moi():
    try: _kiem_ke({'VGB_B2B_THEM_API':'1'})
    except AssertionError: pass
    else: raise AssertionError('bỏ lọt API mới chưa gác')
