"""Cửa đọc bảng giá sỉ và tài sản. Hai ô tặng kiểm ở thu_quyen_cn_tang_quy."""
import json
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


@ca('B2b màn BGSI và TS chỉ đọc chạy app thật, không hiện nút tạo/cài đặt')
def man():
    import subprocess
    subprocess.run(['node','vagabond/khung/kiem_thu/hanh_vi/quyen_bang_gia_tai_san.cjs'],check=True)
