"""Cửa đọc bảng giá sỉ, tài sản và hợp đồng chung của hai ô tặng."""
import json
import ast
import types
from pathlib import Path
from unittest.mock import patch
import frappe
from vagabond import gia_si as g, tai_san as ts
from vagabond.khung.kiem_thu.nen import ca
from vagabond.khung.kiem_thu.thu_quyen_b2b1 import _world, CU_12


@ca('B2b BGSI thêm đọc không dựng bảng, không mở lưu; bộ chọn Sales giữ nguyên')
def bang_gia():
    with _world(['BGSI']), patch.object(g,'dam_bao',side_effect=AssertionError('ghi bù')), patch.object(frappe,'get_all',return_value=[]), patch.object(frappe.db,'sql',return_value=[]):
        assert g.ds_bang()['sua']==0
        try:g.luu_bang('THU',[])
        except frappe.ValidationError as e:assert 'quyền' in str(e) or 'giám đốc' in str(e).lower()
        else:raise AssertionError('mở lưu')
    with _world(),patch.object(frappe.db,'table_exists',return_value=True,create=True),patch.object(frappe,'get_all',return_value=[]):
        assert g.ds_bang_chon()==[]


@ca('B2b TS đọc lịch khấu hao giới hạn công ty; chạy và ghi sổ vẫn bị từ chối')
def tai_san():
    def sql(text,args,**kw):
        assert 'a.company = %s' in text and args[-1]=='Công ty thử'
        return []
    with _world(['TS']),patch.object(ts,'_cty',return_value='Công ty thử'),patch.object(frappe.db,'sql',side_effect=sql):
        assert ts.xem_truoc_khau_hao()['so_ky']==0
        for fn,args in [(ts.chay_khau_hao,{}),(ts.ghi_so,{'ma':'THU'}),(ts.cai_dat,{'that_su':1})]:
            try:fn(**args)
            except frappe.ValidationError as e:assert 'quyền' in str(e)
            else:raise AssertionError('mở ghi')
    with _world(['TS']),patch.object(ts,'_cty',return_value='Công ty thử'),patch.object(frappe.db,'get_value',return_value='Công ty khác'):
        try:ts.chi_tiet('TS-KHAC')
        except PermissionError as e:assert 'công ty' in str(e)
        else:raise AssertionError('đọc tài sản khác pháp nhân')


@ca('B2b so nền có dòng bảng giá và lịch khấu hao: kết quả, lỗi, truy vấn bằng nhau')
def so_nen():
    fixtures=json.loads(Path(__file__).with_name('mau_b2b_bang_gia_tai_san.json').read_text())
    class Row(dict):__getattr__=dict.get
    for mod,fn,roles in [(g,'ds_bang',g.QUYEN_XEM_BANG),(ts,'xem_truoc_khau_hao',ts.QUYEN_XEM)]:
        old=types.ModuleType('nen');old.__dict__.update(mod.__dict__)
        exec('\n\n'.join(fixtures[mod.__name__.split('.')[-1]].values()),old.__dict__)
        for scope in ([],CU_12):
            results=[]
            for obj in (old,mod):
                calls=[]
                def sql(*a,**k):
                    calls.append(('sql',a,k))
                    return [] if mod is g else [dict(name='TS-THU',asset_name='Máy thử',asset_category='Nhóm thử',schedule_date='2026-12-01',depreciation_amount=12000)]
                def get_all(*a,**k):
                    calls.append(('get_all',a,k));return [Row(name='Bảng thử',ap_tu='2026-12-01')]
                with _world(scope=scope,roles=roles),patch.object(frappe,'get_all',side_effect=get_all),patch.object(frappe.db,'sql',side_effect=sql),patch.dict(obj.__dict__,{'dam_bao':lambda:calls.append('dam_bao')}):
                    result=getattr(obj,fn)();assert result['rows'];results.append((json.loads(json.dumps(result,default=str)),calls))
            assert results[0]==results[1]
        for scope in ([],CU_12):
            errors=[]
            for obj in (old,mod):
                with _world(scope=scope),patch.object(frappe,'get_all',side_effect=AssertionError('đọc trước quyền')),patch.object(frappe.db,'sql',side_effect=AssertionError('SQL trước quyền')):
                    try:getattr(obj,fn)()
                    except frappe.ValidationError as e:errors.append((type(e),str(e)))
                    else:raise AssertionError('bỏ cửa vai cũ')
            assert errors[0]==errors[1]


@ca('B2b thử tách hai ô tặng: DTQ và Duyệt tặng hiện cùng cửa và cùng tập mặc định')
def thu_tach_tang():
    from vagabond import hang_tang as t
    row={'name':'TANG-THU','docstatus':0,'vgb_tang_ql_tt':t.QL_CHO,'grand_total':12000,'creation':'2026-08-15','posting_date':'2026-08-15'}
    with patch.object(t,'_quyen_ql',return_value=None),patch.object(frappe,'get_all',side_effect=lambda *a,**k:[dict(row)]),patch.object(t,'_diem_cua_don',return_value='THU'),patch.object(t.ten_nguoi,'gan',return_value=None),patch.object(t,'_ten_diem',return_value=[]),patch.object(t,'_thieu_tai_khoan',return_value=[]),patch.object(t,'duoc_duyet',return_value=False):
        assert t.ds_don()['dong'][0]['name']=='TANG-THU'
        assert t.ds_don(chang='cho_quan_ly')['dong'][0]['name']=='TANG-THU'
        assert t.ds_don(chang='hoan_tat')['dong']==[]
        # Sổ tặng đổi từ chip Hoàn tất sang Mọi chặng gọi lại cùng cửa mặc định.
        assert t.ds_don(chang='')['dong'][0]['name']=='TANG-THU'


@ca('B2b thử cửa tặng cố định: cửa mới chặn nhưng API DTQ cũ vẫn đọc, chưa được công bố')
def thu_cua_tang_co_dinh():
    from vagabond import hang_tang as t, quyen_vao as q
    # Thử tách ngay thân thật trong bộ nhớ, không thêm API chưa an toàn vào sản phẩm.
    source=Path(t.__file__).read_text()
    node=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=='ds_don')
    body='\n'.join(source.splitlines()[node.lineno-1:node.end_lineno])
    core=body.replace('def ds_don(', 'def _doc_ds_don(',1).replace('\t_quyen_ql()\n','',1)
    trial=dict(t.__dict__,kiem_doc_o=q.kiem_doc_o)
    exec(core,trial)
    for fn,cell in [('ds_so_tang','SOTANG'),('ds_duyet_tang','DUYETTANG')]:
        exec('def '+fn+'(**loc):\n\tkiem_doc_o('+repr(cell)+', _quyen_ql)\n\treturn _doc_ds_don(**loc)\n',trial)
    row={'name':'TANG-THU','docstatus':1,'grand_total':12000,'creation':'2026-08-15','posting_date':'2026-08-15'}
    with _world(scope=['SOTANG','DUYETTANG'],roles=['VGB - Quản lý cửa hàng']),patch.object(frappe,'get_all',side_effect=lambda *a,**k:[dict(row)]),patch.object(t,'_diem_cua_don',return_value='THU'),patch.object(t.ten_nguoi,'gan',return_value=None),patch.object(t,'_ten_diem',return_value=[]),patch.object(t,'_thieu_tai_khoan',return_value=[]),patch.object(t,'duoc_duyet',return_value=False):
        for fn in ('ds_so_tang','ds_duyet_tang'):
            try:trial[fn]()
            except PermissionError:pass
            else:raise AssertionError('cửa thử không chặn')
        # App DTQ đang gọi chính đường này khi chọn Mọi chặng. Bỏ đường này
        # thì đổi hành vi DTQ; giữ nguyên thì vẫn đọc được Sổ tặng vừa bị thu.
        assert t.ds_don(chang='')['dong'][0]['name']=='TANG-THU'
        with _world(['SOTANG'],scope=['SOTANG','DUYETTANG'],roles=['VGB - Quản lý cửa hàng']),patch.dict(trial,{
                '_ten_diem':t._ten_diem,'_thieu_tai_khoan':t._thieu_tai_khoan,'duoc_duyet':t.duoc_duyet}):
            assert trial['ds_so_tang']()['dong'][0]['name']=='TANG-THU'
            try:trial['ds_duyet_tang']()
            except PermissionError:pass
            else:raise AssertionError('cửa cố định đọc chéo')
        assert not {'SOTANG','DUYETTANG'} & q.O_THU_DUOC


@ca('B2b màn BGSI và TS chỉ đọc chạy app thật, không hiện nút tạo/cài đặt')
def man():
    import subprocess
    subprocess.run(['node','vagabond/khung/kiem_thu/hanh_vi/quyen_bang_gia_tai_san.cjs'],check=True)
