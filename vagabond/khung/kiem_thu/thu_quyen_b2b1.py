"""B2b.1: cửa đọc, dispatcher, bản chụp 12 ô cũ và sổ API xuyên tệp."""
import ast
import importlib
import json
import types
from contextlib import contextmanager, ExitStack
from pathlib import Path
from unittest.mock import patch
import frappe
from vagabond import quyen_vao as q
from vagabond.khung.kiem_thu.nen import ca

CUA = {
    'SKCHO': [('sao_ke_cho','danh_sach',{}),('sao_ke_cho','but_toan_cho',{'giao_dich':'THU'})],
    'BT': [('but_toan','danh_sach',{}),('but_toan','xem_bt',{'ma':'THU'}),('but_toan','danh_sach_mau_bt',{})],
    'HT': [('hoan_tien',f,{}) for f in ('ds','xuat_excel')] + [('hoan_tien','chi_tiet_ht',{'ho_so':'THU'})] + [('hoan_tien',f,{'ho_so':'THU','tep':'THU'}) for f in ('tai_tep_ht','anh_ht')],
    'DSVN': [('doi_soat_vendor', f, {}) for f in ('ds','chi_tiet','bill_doi_tac','suc_khoe','hop_thu','ds_thu','tai_thu_goc','xem_truoc','ung_vien_tien_ve')] + [('doi_soat_vendor', f, {'name':'THU'}) for f in ('tai_thu_nguon','tai_tep_nguon')],
    "DCM": [("doi_chieu_mua", "danh_sach", {})] + [("doi_chieu_mua", f, {"name": "THU"}) for f in ("xem", "so_sanh")],
    "HDMUA": [("ke_toan", "ds_hoa_don_mua", {}), ("ke_toan", "tai_tep_hdmua", {"hoa_don": "THU", "loai": "pdf"})],
    "DSTTNB": [("de_nghi_chi", "ds_man", {}), ("de_nghi_chi", "xuat_excel", {}), ("de_nghi_chi", "ds_man_dsttnb", {}), ("de_nghi_chi", "xuat_excel_dsttnb", {}), ("de_nghi_chi", "chi_tiet_dsttnb", {"ma_phieu": "THU"}), ("de_nghi_chi", "tai_tep_dsttnb", {"ma_phieu": "THU", "tep": "THU"})],
    "APPTT": [("ho_so_tt", f + "_apptt", {}) for f in ("danh_sach", "xuat_excel")] + [("ho_so_tt", f + "_apptt", {"name": "THU"}) for f in ("chi_tiet", "xuat_ho_so", "xem_to_app", "phieu_tra_truoc")] + [("ho_so_tt", f + "_apptt", {"name": "THU", "tep": "THU"}) for f in ("tai_tep", "tep_tra_truoc")],
    "DUCHI": [("du_chi", "ds", {})] + [("du_chi", f, {"ma": "THU"}) for f in ("chi_tiet", "ds_chuyen_khoan")] + [("lich_du_chi", "lich", {}), ("lich_du_chi", "chi_tiet_muc", {"name": "THU"})] + [("ho_so_tt", f + "_duchi", {"name": "THU"}) for f in ("chi_tiet", "xuat_ho_so", "xem_to_app")] + [("ho_so_tt", "tai_tep_duchi", {"name": "THU", "tep": "THU"})],
    "CNPT": [("cong_no_ncc","danh_sach",{}), ("cong_no_ncc","tai_unc",{"hoa_don":"THU","tep":"THU"})] + [("cong_no_ncc",f,{"hoa_don":"THU"}) for f in ("khoan_da_tra","xem_truoc_erp")] + [("doi_chieu_ncc",f,{}) for f in ("danh_sach","chi_tiet","tai_tep","tai_bien_ban")] + [("khung.cong_cu_ds","xuat_excel",{"man":"cong_no_ncc"})],
    "CN": [("cong_no",f,{"name":"THU"}) for f in ("xem_phieu","xem_truoc_phieu","xuat_phieu","xem_truoc_thu")] + [("cong_no",f,{}) for f in ("ds_khach_no","ds_phieu","ds_tien_da_ve")] + [("cong_no","tai_unc",{"phieu":"THU","hoa_don":"THU","tep":"THU"}), ("khung.cong_cu_ds","xuat_excel",{"man":"cong_no"}), ("khung.cong_cu_ds","xuat_excel",{"man":"tien_da_ve"})],
    "SODU": [['tra_truoc_khach', 'ds', {}], ['tra_truoc_khach', 'so_khach', {'khach': 'THU'}], ['tra_truoc_khach', 'xem_hoan_coc', {'khach': 'THU', 'ten': 'THU'}]],
    "GHDSI": [['gia_si', 'ds_hd', {}], ['gia_si', 'tai_tep_hd', {'name': 'THU'}]],
    "NCC": [['ncc', 'danh_sach', {}], ['ncc', 'chi_tiet', {'ncc': 'THU'}], ['ncc', 'mon_chua_gan', {}], ['ncc', 'xuat_excel', {}]],
    'BGSI': [['gia_si', 'ds_bang', {}], ['gia_si', 'xem_bang', {'ten': 'THU'}], ['gia_si', 'xuat_excel_bang', {'ten': 'THU'}]],
    'TS': [['tai_san','cai_dat',{'that_su':0}],['tai_san','mo_khoa_ccdc',{'that_su':0}],['tai_san', 'danh_sach', {}], ['tai_san', 'chi_tiet', {'ma': 'THU'}], ['tai_san', 'xem_truoc_khau_hao', {}], ['tai_san', 'so_tai_san', {}]],

    'GVT': [('gia_von_tam','tinh',{}),('gia_von_tam','chi_tiet',{'ma':'THU'}),('gia_von_tam','ds_thu',{}),('gia_von_tam','tinh_thu',{'phieu':{}}),('gia_von_tam','tim_nl',{'tu_khoa':'THU'})],
    'BCSANG': [('phan_tich', 'bang_sang', {}), ('phan_tich', 'nguoi_de_giao', {'khoa':'THU'})],
    'BCHUB': [('bao_cao', 'danh_sach', {}), ('bo_ho_so','tai',{'tu':'2026-08-01','den':'2026-08-31','nhom':'sai','so':1,'dau':'sai'})],
    'BGIA': [('bang_gia','danh_sach',{}), ('bang_gia','mau_excel',{})],
    'TRUKHO': [('tru_kho_bu','ds_chua_tru_kho',{}), ('khung.cong_cu_ds','xuat_excel',{'man':'tru_kho'})],
    'CP242': [('chi_phi_242','danh_sach',{}), ('chi_phi_242','danh_muc',{}), ('chi_phi_242','chi_tiet',{'ten':'THU'}), ('chi_phi_242','xem_thang',{'ky':'2026-12'})],
    'DSMETA': [('chi_phi_meta','ds_thang',{}), ('chi_phi_meta','chi_tiet_thang',{'ky':'2026-12'})],
}
for _suffix, _cell in [('_bntm','BNTM'),('','NQ')]:
    CUA[_cell] = [('nop_quy',f+_suffix,{}) for f in ('danh_sach','xuat_excel')] + [
        ('nop_quy',f+_suffix,{'ma':'THU'}) for f in ('chi_tiet','xuat_pdf')] + [
        ('nop_quy','tai_anh_'+_cell.lower(),{'ma':'THU'}),('nop_quy','diem_'+_cell.lower(),{})]
for _suffix, _cell in [('so_tang','SOTANG'),('duyet_tang','DUYETTANG')]:
    CUA[_cell] = [('hang_tang','ds_'+_suffix,{}),('hang_tang','chi_tiet_'+_suffix,{'name':'THU'}),
        ('hang_tang','bao_cao_'+_suffix,{}),('hang_tang','tai_anh_'+_suffix,{'name':'THU','tep':'THU'}),
        ('khung.cong_cu_ds','xuat_excel',{'man':_suffix})]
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
    if mod in ('cong_no','hang_tang','nop_quy','de_nghi_chi','hoan_tien','don_huy') or (mod == 'khung.cong_cu_ds' and args.get('man') in ('cong_no','tien_da_ve','so_tang','duyet_tang')):
        from vagabond.khung.kiem_thu.thu_quyen_ncc_no import cua_ban_that
        with cua_ban_that():
            return getattr(importlib.import_module('vagabond.'+mod),fn)(**args)
    return getattr(importlib.import_module('vagabond.'+mod),fn)(**args)


@ca('B2b.1 27 ô: mọi cửa trực tiếp bị thu trước khi đọc dữ liệu')
def tat_ca_cua():
    assert q.O_THU_DUOC == CU_12 | set(CUA) | {'BGDB','CDCN','CDDB','CDHT','CDKHO','CDKS','CDMI','CDMU','CDPT','CDQQ','CDSE','CDSP','CDTDH','CDTK','CDTL','CDWEB','CDZRDS','NHAPSK','TD','KPI','KPICD','NSNV','NSMOI','NSCD','NSDY','NSXL','NSCV','NSBC','NSCDC','NSQ','NSBAO','NSBD','PO','KHSX','INGIAY','BILLBEP','CTBOM','DXCT','TIEC','GOMMUA','KHMUA','STOCK','NHANDC','NBANH','XKH','XKNB','XKPV','XKD','XKTRA','XKSI','TONCHANG','EVSAP','EVT','QLDT','DDT','TQV','DATBAN','BTM','KM','GMBQR','KH','KSK','VD','CPX','OTP','TDW','DGQ','KBM','BSI','BSIKH','HDG','DSCK','DSCOD','PHIAPP','CBTT','PHHUY'}
    with _world(roles=['Accounts Manager','Vagabond Bao cao']), patch.object(frappe,'get_all',side_effect=AssertionError('đọc khi bị thu')), patch.object(frappe,'get_doc',side_effect=AssertionError('đọc hồ sơ khi bị thu')), patch('vagabond.tai_san._cty',side_effect=AssertionError('đọc công ty khi bị thu')), patch.object(frappe.db,'get_value',side_effect=AssertionError('đọc giá trị khi bị thu')), patch.object(frappe.db,'sql',side_effect=AssertionError('SQL khi bị thu')), patch.object(frappe,'defaults',types.SimpleNamespace(get_user_default=lambda key: (_ for _ in ()).throw(AssertionError('đọc mặc định khi bị thu'))),create=True):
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
    # Mỗi ranh giới chỉ dừng ở màn khác; vẫn quét đủ tab, sheet và helper của ô.
    nhom={}
    for name,row in declared['man'].items():
        nhom.setdefault(tuple(row.get('ranh_man', [])), []).append(name)
    actual={}
    for ranh,roots in nhom.items():
        en=dict(os.environ, **(env or {}), VGB_QUET_ROOTS=json.dumps(roots), VGB_QUET_STOP=json.dumps(ranh))
        actual.update(json.loads(subprocess.run(['node',str(p/'quet_cua_b2a.cjs')],env=en,capture_output=True,text=True,check=True).stdout))
    for name, got in actual.items():
        # Màn chưa công bố không chốt, để PR khác sửa màn đó không bị đỏ oan.
        if not declared['man'][name]['da_ra']: continue
        lech=sorted(set(got['apis']) ^ set(declared['man'][name]['api']))
        assert not lech, '%s đổi API %s: gắn kiem_doc_o nếu là cửa đọc của ô rồi khai vào cua_doc_b2b1.json' % (name,lech)
        assert got['unknown']==declared['man'][name]['chua_ro'], name
        for api in got['apis']:
            row=declared['api'][api]
            assert len(row['ly_do'])>30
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


@ca('B2b.1 sự cố không rõ phạm vi chỉ giữ 12 ô B3a, biết phạm vi thì giữ đúng dấu')
def su_co_co_dinh():
    from vagabond import quyen_hieu_luc as h
    from vagabond.quyen_vao_thuan import pham_vi_su_co
    for scope in ([],['DM:DMDVT']):
        state={'su_co':True,'pham_vi':scope,'the_he':-1,'ban':''}
        with patch.object(h,'doc_dau',return_value=state), patch.object(h,'doc_ban',side_effect=ValueError('hỏng')):
            result=q.doc_chinh_sach_hieu_luc()
            assert set(result['pham_vi'])==set(scope or CU_12)
            assert set(pham_vi_su_co(state))==set(scope or CU_12)
            with patch.object(q,'_danh_tinh',return_value={'enabled':1}), patch.object(frappe,'get_roles',return_value=[]), patch.object(frappe.session,'user','thu@example.invalid'):
                k={'o_trang_chu':{'ma':['DM:DMDVT','CRMCD','ACC']}}
                q.ghep_boot(k)
                assert set(k['o_trang_chu']['ma'])==({'CRMCD','ACC'} if scope else {'DM:DMDVT','ACC'})
                if not scope:
                    called=[];q.kiem_doc_o('DM:DMDVT',lambda:called.append(1));assert called==[1]


@ca('B2b.1 SQL dấu qua cửa thật: lần đầu +1, lần hai +0 trong cùng request')
def dau_qua_cua():
    from vagabond.khung import ds
    from vagabond import quyen_hieu_luc as h
    for state in ({'da_tung_bat':False,'the_he':0,'ban':'','pham_vi':[]},
                  {'da_tung_bat':True,'the_he':1,'ban':'BAN-12-THU','pham_vi':sorted(CU_12)}):
        calls=[]
        def sql(*a,**kw):
            calls.append(a);return [(json.dumps(state),)]
        with patch.object(frappe.local,'_vgb_b3a_dau',None,create=True), patch.object(frappe.db,'sql',side_effect=sql), patch.object(frappe,'get_roles',return_value=['Accounts User']), patch.object(frappe,'get_all',return_value=[]), patch.object(frappe,'get_module',side_effect=importlib.import_module,create=True), patch.object(h,'doc_ban',side_effect=AssertionError('Không đọc ảnh chụp ngoài đợt')) as snap:
            ds.dung(ds.lay_bang('DMDVT'));assert len(calls)==0
            ds.chay('DMDVT');assert len(calls)==1
            ds.chay('DMDVT');assert len(calls)==1
            from vagabond import bao_cao as bc
            with patch.object(bc,'_duoc_bao_cao',return_value=True):
                assert bc._bao_cao_hien({'ma':'BC03'}) is True
            assert len(calls)==1
            snap.assert_not_called()


@ca('B2b.1 so nền có dữ liệu của bảy họ cửa, kết quả và lời gọi nguồn bằng nhau')
def so_nen_co_dong():
    import types, datetime
    fixture=json.loads(Path(__file__).with_name('mau_quyen_b2b1.json').read_text())
    class Row(dict):
        __getattr__=dict.get
    mon=Row(name='NL-THU',item_name='Bột thử',stock_uom='Kg',purchase_uom='Kg',item_group='Nhóm thử')
    cp=Row(name='CP-THU',ngay='2026-08-15',trang_thai_hien='Đang phân bổ',nguon_loai='Hoá đơn mua',nguyen_gia=120000,da_phan_bo=10000,con_lai=110000)
    hd=Row(name='HD-THU',grand_total=250000,docstatus=1,vgb_quay='',vgb_nguon_don='Web',vgb_pt_thanh_toan='Tiền mặt')
    cases=[('khung/ds','chay',{'ma':'DMDVT'},{}, {'UOM':[Row(name='Khay thử',uom_name='Khay thử',must_be_whole_number=1,enabled=1)]}),
           ('bang_gia','danh_sach',{}, {}, {'Item':[mon]}),
           ('bao_cao','chay',{'ma':'BC03'}, {'_hoa_don':lambda *a,**k:[hd], '_diem_ban':lambda:[]}, {}),
           ('tru_kho_bu','ds_chua_tru_kho',{'chang':''}, {'_tap':lambda *a:[Row(name='HD-THU',dong=[],tt_kho='Chưa trừ kho',nhan='cho')]}, {}),
           ('chi_phi_242','danh_sach',{}, {'_cty':lambda *a:'Công ty thử','_rows':lambda c:[cp], '_co_242_chua_gan':lambda c:[]}, {}),
           ('chi_phi_meta','ds_thang',{}, {'_cty':lambda *a:'Công ty thử','_ds_ky':lambda n:['2026-08'], '_sao_ke_cho_duyet':lambda c:[], 'tinh_thang':lambda *a:dict(trang_thai='Chưa lập',da_tieu=100,da_tru=100,da_ghi_so=0,giao_dich=[{'ma':'THU'}],con_quyet=[],thieu=[],cho_ky_sau=[])}, {}),
           ('phan_tich','bang_sang',{}, {'_doc_bang':lambda:dict(nhan_dinh=[],nhan_tuan=['Ghi nhận thử']), '_viec_bang_sang':lambda:[], '_hom_nay':lambda:datetime.date(2026,8,15)}, {})]
    for mod,fn,args,fix,rows in cases:
        current=importlib.import_module('vagabond.'+mod.replace('/','.'))
        old=types.ModuleType('old');old.__dict__.update(current.__dict__)
        exec('\n\n'.join(fixture[mod].values()),old.__dict__)
        for state in (None,_cs(scope=CU_12)):
            results=[]
            for obj in (old,current):
                queries=[]
                def read(dt,**kw): queries.append((dt,kw));return rows.get(dt,[])
                with ExitStack() as st:
                    st.enter_context(patch.object(q,'doc_chinh_sach_hieu_luc',return_value=state))
                    st.enter_context(patch.object(frappe,'get_roles',return_value=['Accounts Manager','Vagabond Bao cao','Giám đốc']))
                    st.enter_context(patch.object(frappe,'get_all',side_effect=read))
                    st.enter_context(patch.object(frappe,'get_module',side_effect=importlib.import_module,create=True))
                    for key,value in [('sql',[]),('exists',True),('get_value',None)]:
                        def db(*a,_key=key,_val=value,**kw): queries.append((_key,a,kw));return _val
                        st.enter_context(patch.object(frappe.db,key,side_effect=db))
                    st.enter_context(patch.dict(obj.__dict__,fix))
                    from vagabond import gia_mua, but_toan_nhap
                    st.enter_context(patch.object(gia_mua,'gia_kho',return_value={'NL-THU':{'gia':15000}}))
                    st.enter_context(patch.object(but_toan_nhap,'doc_ban_ghi',return_value=None))
                    results.append((getattr(obj,fn)(**args),queries))
            assert results[0]==results[1],(mod,results)
            payload=results[1][0]
            if mod=='bao_cao': assert payload['so_hoa_don']==1
            elif mod=='phan_tich': assert payload['nhan_tuan']==['Ghi nhận thử']
            elif mod=='tru_kho_bu': assert len(payload['hd'])==1
            elif mod!='khung/ds': assert len(payload['rows'])==1
            else: assert 'Khay thử' in json.dumps(payload,ensure_ascii=False)


@ca('B2b.1 tải BC20 bị thu trước khi đọc tệp, cấp ô không vượt quyền xuất bộ cũ')
def tep_bc20():
    from vagabond import bo_ho_so as b
    with _world(), patch.object(b,'_chan',side_effect=AssertionError('đã vượt cửa ô')), patch.object(b,'danh_sach',side_effect=AssertionError('đã đọc tệp')):
        try:b.tai('2026-08-01','2026-08-31','sai',1,'sai')
        except PermissionError:pass
        else:raise AssertionError('lọt cửa tải')
    with _world(['BCHUB']), patch.object(b,'danh_sach',side_effect=AssertionError('mở tệp bằng ô đọc')):
        try:b.tai('2026-08-01','2026-08-31','sai',1,'sai')
        except (frappe.ValidationError,PermissionError):pass
        else:raise AssertionError('bỏ cửa vai xuất bộ')


@ca('B2b.1 trạng thái và xem trước tắt khớp phạm vi sự cố của boot')
def su_co_dich_vu():
    from vagabond.khung.kiem_thu.thu_quyen_hieu_luc_1132 import may
    for scope in ([],['CP242']):
        with may() as (h,s,c,r,n):
            state={'da_tung_bat':True,'su_co':True,'pham_vi':scope,'the_he':-1,'ban':''}
            with patch.object(h,'doc_dau',return_value=state):
                expected=set(scope or CU_12)
                assert set(h.xem_truoc('Tắt')['pham_vi'])==expected
                assert h.trang_thai()['so_muc']==len(expected)


@ca('B2b duoc_vao có ba kết quả: nơi gọi phải so với False, không dùng như đúng/sai')
def ba_ket_qua():
    import ast
    from pathlib import Path
    goc=Path(__file__).resolve().parents[2]
    sai=[];thay=0
    for p in goc.rglob('*.py'):
        rel=p.relative_to(goc).as_posix()
        if rel.startswith('khung/') or rel=='quyen_vao.py':continue
        nguon=p.read_text(encoding='utf-8')
        if 'duoc_vao(' not in nguon:continue
        cay=ast.parse(nguon);dung_cach=set()
        for n in ast.walk(cay):
            if isinstance(n,ast.Compare) and isinstance(n.left,ast.Call) and isinstance(n.ops[0],(ast.Is,ast.IsNot)):
                dung_cach.add(id(n.left))
        for n in ast.walk(cay):
            if isinstance(n,ast.Call) and getattr(n.func,'id',getattr(n.func,'attr',''))=='duoc_vao':
                thay+=1
                if id(n) not in dung_cach:sai.append('%s:%s'%(rel,n.lineno))
    assert thay>=4 and not sai,(thay,sai)


@ca('B2b hàng tặng: người chưa có trong bản quyền giữ phạm vi cũ, chỉ người bị thu mới thu hẹp')
def pham_vi_tang_ba_ket_qua():
    from unittest.mock import patch
    import frappe
    from vagabond import hang_tang as t, quyen_vao as v
    with patch.object(frappe.session,'user','moi@example.invalid'):
        for kq,hep in ((None,False),(True,False),(False,True)):
            with patch.object(v,'duoc_vao',lambda ma,user=None:kq):
                assert (t._pham_vi_dtq() is not None)==hep,kq
