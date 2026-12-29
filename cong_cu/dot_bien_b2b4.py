"""Đột biến cửa nhân sự trong bộ nhớ; không sửa tệp hay gọi site."""
import ast
import importlib
from pathlib import Path
from vagabond.khung.kiem_thu import nen
nen.gia_lap()
from vagabond.khung.kiem_thu import thu_quyen_b2b4_1 as t


def thu(mod, fn, cu, moi, test):
    text = Path(mod.__file__).read_text()
    node = next(n for n in ast.parse(text).body if isinstance(n, ast.FunctionDef) and n.name == fn)
    src = '\n'.join(text.splitlines()[node.lineno - 1:node.end_lineno])
    assert cu in src, (fn, cu)
    saved = mod.__dict__.copy()
    try:
        exec(compile(src.replace(cu, moi), mod.__file__, 'exec'), mod.__dict__)
        try:
            test()
        except (AssertionError, PermissionError):
            print('BẮT', mod.__name__, fn)
            return True
        print('SÓT', mod.__name__, fn)
        return False
    finally:
        mod.__dict__.clear()
        mod.__dict__.update(saved)


def chay():
    # Ca gốc phải xanh trước khi đột biến, tránh tính lỗi fixture thành bắt được.
    tests = (t.cac_cua, t.td, t.kpi, t.nhan_vien, t.cai_dat, t.bao_cao_bien_dong, t.td_nen)
    for test in tests:
        test()
    cases = []
    for cell, entries in t.cua_doc().items():
        for mod, fn, _args in entries:
            m = importlib.import_module('vagabond.' + mod)
            # Thay mọi lời gọi cổng trong hàm: có cửa gọi lại cùng ô cho vai cũ.
            cases.append((m, fn, 'kiem_doc_o(', '(lambda *a: None)(', t.cac_cua))
    from vagabond import tuyen_dung as td, kpi, ho_so_nhan_su as hs, cham_cong as cc, bao_cao_ns as bc
    cases += [
        (td, '_tong_quan_chi_doc', 'cong_ty=_cong_ty_doc()', 'cong_ty="CT-B"', t.td),
        (td, '_tong_quan_chi_doc', '"ho_ten": r.get("ho_ten")', '"ho_ten": r.get("ho_ten"), "sdt": r.get("sdt")', t.td),
        (td, 'bo_phan_onboard', 'return {"bo_phan":', 'kiem_doc_o("TD", lambda: None)\n\treturn {"bo_phan":', t.td),
        (kpi, '_nguoi_doc', 'cong_ty[r["user_id"]] == {ct}', 'True', t.kpi),
        (kpi, '_phieu_chi_doc', '"chi_doc": 1', '"chi_doc": 1, "hoa_hong": 987654321', t.kpi),
        (hs, '_tom_tat_cong_ty', 'cong_ty=cong_ty', 'cong_ty="CT-B"', t.nhan_vien),
        (hs, '_tom_tat_cong_ty', '"ho_ten": r.get("ho_ten")', '"ho_ten": r.get("ho_ten"), "email": r.get("email")', t.nhan_vien),
        (cc, '_cai_dat_chi_doc', 'cong_ty=_cong_ty_doc()', 'cong_ty="CT-B"', t.cai_dat),
        (bc, '_bao_cao_chi_doc', 'chi_hs=hoso', 'chi_hs=None', t.bao_cao_bien_dong),
        (td, 'tong_quan', 'return _doc_tong_quan()', 'return dict(_doc_tong_quan(), chi_doc=1)', t.td_nen),
    ]
    # Lõi dùng chung phải được kiểm bằng chính cổng thật.
    td.kiem_doc_o = importlib.import_module('vagabond.quyen_vao').kiem_doc_o
    try:
        return [thu(*args) for args in cases]
    finally:
        del td.kiem_doc_o


if __name__ == '__main__':
    ra = chay()
    print('%d/%d đột biến B2b.4 bị bắt' % (sum(ra), len(ra)))
    raise SystemExit(0 if all(ra) else 1)
