"""Làm hỏng thử từng cửa sản phẩm; trả lại hàm sau mỗi phép, không sửa tệp."""
import ast
from pathlib import Path
from vagabond.khung.kiem_thu import nen
nen.gia_lap()
from vagabond.khung.kiem_thu import thu_quyen_b2b3_1 as t
from vagabond import tra_ton as st, xuat_kho as xk, nhan_banh as nb, xuat_noi_bo as xn
from vagabond import xuat_phuc_vu_ban as pv, tra_ncc as tr, xuat_ban as si, ton_chang as tc


def thu(mod, fn, cu, moi, test):
    text=Path(mod.__file__).read_text()
    node=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef) and n.name==fn)
    src='\n'.join(text.splitlines()[node.lineno-1:node.end_lineno])
    assert cu in src,(fn,cu)
    saved=mod.__dict__.copy()
    try:
        exec(compile(src.replace(cu,moi,1),mod.__file__,'exec'),mod.__dict__)
        try:test()
        except (AssertionError,PermissionError):
            print('BẮT',mod.__name__,fn);return True
        print('SÓT',mod.__name__,fn);return False
    finally:
        mod.__dict__.clear();mod.__dict__.update(saved)


def chay():
    cases=[
        (st,'ton_kho','kiem_doc_o("STOCK", lambda: cu.append(True))','cu.append(True)',t.stock_cua),
        (st,'_doc_ton_kho','_kiem_kho_doc(kho, cong_ty)','None',t.stock_cua),
        (st,'_doc_chi_tiet_ma','_kho_doc(cong_ty)','["KHO-A", "KHO-B"]',t.stock_cua),
        (xk,'hang_chuyen_ve','kiem_doc_o("NHANDC", lambda: cu.append(True))','cu.append(True)',t.nhandc),
        (xk,'_doc_hang_chuyen_ve','**({"company": cong_ty} if cong_ty is not None else {})','**{}',t.nhandc),
        (nb,'bang','kiem_doc_o("NBANH", _quyen)','None',t.cac_cua),
        (nb,'_doc_bang','_kiem_kho_doc(kho, cong_ty)','None',t.nbanh),
        (nb,'_doc_bang','{} if cong_ty is not None else _noi_in(kho)','_noi_in(kho)',t.nbanh),
        (xk,'ds_phieu','kiem_doc_o("XKH", _duoc_xuat)','None',t.xkh),
        (xk,'ds_phieu','kiem_doc_o("XKD", _duoc_xuat)','None',t.xkd),
        (xk,'_doc_ds_phieu','**({"company": cong_ty} if cong_ty is not None else {})','**{}',t.xkh),
        (xk,'_kiem_phieu_doc','_loai_phieu_doc(dt, d) != loai','False',t.xkh),
        (xk,'_kiem_phieu_doc','d.get("company") != cong_ty','False',t.xkd),
        (xk,'_che_doc_kho','"tong_tien", "total_outgoing_value"','"bo_qua", "total_outgoing_value"',t.xkh),
        (xn,'chi_tiet','xuat_kho._kiem_phieu_doc("Stock Entry", name, "nb", ct)','None',t.xknb),
        (pv,'chi_tiet','xuat_kho._kiem_phieu_doc("Stock Entry", name, "pv", ct)','None',t.xkpv),
        (tr,'ds_phieu','kiem_doc_o("XKTRA", vai_cu)','None',t.cac_cua),
        (si,'ds_phieu','kiem_doc_o("XKSI", vai_cu)','None',t.cac_cua),
        (si,'_doc_tim_khach','"company": cong_ty','"company": "CT-B"',t.xksi),
        (pv,'_doc_bang_dem','"" if cong_ty is not None else (m.get("image") or "")','m.get("image") or ""',t.xkpv),
        (tc,'ton_theo_chang','kiem_doc_o("TONCHANG", lambda: cu.append(True))','cu.append(True)',t.tonchang),
        (tc,'_doc_ton_theo_chang','kho = [k for k in kho if k["kho"] in duoc]','kho = kho',t.tonchang),
        (xk,'_can_kiem_loai_doc','duoc_vao(o) is False','False',t.cua_cheo),
        (xk,'_tai_anh_doc_kho','"attached_to_name": name','"attached_to_name": "KHAC"',t.anh_phieu),
    ]
    return [thu(*args) for args in cases]


if __name__=='__main__':
    ra=chay();print('%d/%d đột biến bị bắt'%(sum(ra),len(ra)))
    raise SystemExit(0 if all(ra) else 1)
