"""Cửa Giá vốn tạm tính: giữ nguồn tính, không mở lưu/chốt."""
import json
import types
from pathlib import Path
from copy import deepcopy
from unittest.mock import patch
import frappe
from vagabond import gia_von_tam as g
from vagabond.khung.kiem_thu.nen import ca
from vagabond.khung.kiem_thu.thu_quyen_b2b1 import _world, CU_12


@ca('B2b.1b GVT so nền có dòng: cùng kết quả, lỗi và lượt đọc khi ngoài đợt')
def so_nen():
    old=types.ModuleType('gvt_cu');old.__dict__.update(g.__dict__)
    exec('\n\n'.join(json.loads(Path(__file__).with_name('mau_quyen_gvt_b2b1b.json').read_text()).values()),old.__dict__)
    for scope in ([],CU_12):
        for roles in ([],list(g.QUYEN_XEM)):
            results=[]
            for mod in (old,g):
                calls=[]
                def bang():
                    calls.append('bang');return {'dong':[{'ma':'BANH-THU','ten':'Bánh thử','gia_von':12000}]},{}
                with _world(scope=scope,roles=roles), patch.dict(mod.__dict__,{'_bang':bang}):
                    try: result=mod.tinh()
                    except frappe.ValidationError as e: result=(type(e).__name__,str(e))
                    results.append((deepcopy(result),calls))
            assert results[0]==results[1]
            if roles: assert results[1][0]['dong'][0]['gia_von']==12000


@ca('B2b.1b GVT thêm ô chỉ đọc, mọi lưu/chốt/bỏ phiếu vẫn bị chặn')
def doc_khong_ghi():
    def cam_ghi(*a,**k): raise AssertionError('Không được ghi mặc định')
    defaults=types.SimpleNamespace(get_global_default=lambda *a:'{}',set_global_default=cam_ghi)
    with patch.object(frappe,'defaults',defaults,create=True), _world(['GVT']), patch.object(g,'_bang',return_value=({'dong':[{'ma':'BANH-THU','gia_von':12000}]},{})):
        result=g.tinh();assert result['dong'] and not result['sua_duoc']
        for fn,args in [(g.chot,{}),(g.luu_he_so,{'he_so':{}}),(g.luu_thu,{'phieu':{}}),(g.bo_thu,{'name':'THU'})]:
            try: fn(**args)
            except frappe.ValidationError as e: assert 'quyền' in str(e)
            else: raise AssertionError(fn.__name__)


@ca('B2b.1b GVT không gắn cửa vào lõi validate và tính lại phiếu')
def loi_dung_chung():
    import inspect
    for fn in (g.kiem_khi_luu,g.tinh_lai_doc,g._tinh_cac_phieu,g._doc):
        assert 'kiem_doc_o' not in inspect.getsource(fn)
