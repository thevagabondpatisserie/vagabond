"""Đột biến cửa nhân sự trong bộ nhớ; không sửa tệp hay gọi site."""
import ast
import importlib
import os
import subprocess
import tempfile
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
    tests = (t.cac_cua, t.td, t.kpi, t.nhan_vien, t.cai_dat, t.bao_cao_bien_dong, t.td_nen, t.ra_1_nguoi_ban, t.ra_2_viec_toi, t.ra_3_man_con, t.ra_4_ho_so, t.ra_5_kpi_toi, t.hieu_luc_chung, t.onboard_bo_phan)
    for test in tests:
        test()
    cases = []
    for cell, entries in t.cua_doc().items():
        for mod, fn, _args in entries:
            m = importlib.import_module('vagabond.' + mod)
            if mod == 'cong_viec' and fn == 'chi_tiet': fn = '_doc_chi_tiet'
            # Thay mọi lời gọi cổng trong hàm: có cửa gọi lại cùng ô cho vai cũ.
            cases.append((m, fn, 'kiem_doc_o(', '(lambda *a: None)(', t.cac_cua))
    from vagabond import tuyen_dung as td, kpi, ho_so_nhan_su as hs, cham_cong as cc, bao_cao_ns as bc, cong_viec as cv, quyen_vao as q
    cases += [
        (td, '_tong_quan_chi_doc', 'cong_ty=_cong_ty_doc()', 'cong_ty="CT-B"', t.td),
        (td, '_tong_quan_chi_doc', '"ho_ten": r.get("ho_ten")', '"ho_ten": r.get("ho_ten"), "sdt": r.get("sdt")', t.td),
        (td, 'bo_phan_onboard', 'return _bo_phan_tuyen_dung()', 'kiem_doc_o("TD", lambda: None)\n\treturn _bo_phan_tuyen_dung()', t.td),
        (kpi, '_nguoi_doc', 'cong_ty[r["user_id"]] == {ct}', 'True', t.kpi),
        (kpi, '_phieu_chi_doc', '"chi_doc": 1', '"chi_doc": 1, "hoa_hong": 987654321', t.kpi),
        (hs, '_tom_tat_cong_ty', 'cong_ty=cong_ty', 'cong_ty="CT-B"', t.nhan_vien),
        (hs, '_tom_tat_cong_ty', '"ho_ten": r.get("ho_ten")', '"ho_ten": r.get("ho_ten"), "email": r.get("email")', t.nhan_vien),
        (cc, '_cai_dat_chi_doc', 'cong_ty=_cong_ty_doc()', 'cong_ty="CT-B"', t.cai_dat),
        (bc, '_bao_cao_chi_doc', 'chi_hs=hoso', 'chi_hs=None', t.bao_cao_bien_dong),
        (td, 'tong_quan', 'return _doc_tong_quan()', 'return dict(_doc_tong_quan(), chi_doc=1)', t.td_nen),
    ]
    cases += [
        (kpi, 'nguoi_dung', '_kiem_quyen()', 'from vagabond.quyen_vao import kiem_doc_o\n\tkiem_doc_o("KPI", lambda: None)\n\t_kiem_quyen()', t.ra_1_nguoi_ban),
        (cv, 'danh_sach', 'if not hs:', 'if True:', t.ra_2_viec_toi),
        (cv, 'danh_sach', 'pv = None', 'pass', t.ra_2_viec_toi),
        (cv, '_doc_chi_tiet', 'not (v and _la_viec_cua_toi(v, hs))', 'True', t.ra_2_viec_toi),
        (cv, 'xem_tep', 'if not cua_toi:', 'if True:', t.ra_2_viec_toi),
        (q, 'o_vao', '(ma,) + cha', '(ma,)', t.ra_3_man_con),
        (cc, 'cai_dat_xem', 'o_vao("NSCDC", "NSCD")', '"NSCDC"', t.ra_3_man_con),
        (cc, 'cai_dat_xem_nsq', 'o_vao("NSQ", "NSCD")', '"NSQ"', t.ra_3_man_con),
        (kpi, 'cai_dat', 'o_vao("KPICD", "KPI", "NSCD")', '"KPICD"', t.ra_3_man_con),
        (kpi, 'chi_tiet', 'frappe.db.get_value(DT, ma, "nguoi") != frappe.session.user', 'True', t.ra_5_kpi_toi),
    ]
    cases += [
        (q, 'dang_ap', "cs is not None and ma_o in cs.get('pham_vi', O_THU_DUOC)", 'True', t.hieu_luc_chung),
        (td, 'bo_phan_onboard', 'return _bo_phan_tuyen_dung()', 'return _doc_tong_quan()["bo_phan"]', t.onboard_bo_phan),
    ]
    # Lõi dùng chung phải được kiểm bằng chính cổng thật.
    td.kiem_doc_o = importlib.import_module('vagabond.quyen_vao').kiem_doc_o
    try:
        return [thu(*args) for args in cases] + thu_man() + chay_cai_dat()
    finally:
        del td.kiem_doc_o


def thu_man():
    """Chạy app ghép thật từ tệp tạm, tuyệt đối không ghi đè nguồn sản phẩm."""
    cmd = ['node', 'vagabond/khung/kiem_thu/hanh_vi/quyen_b2b4.cjs']
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    src = Path('vagabond/public/js/app_bep.js').read_text()
    cases = [
        ('NSCV chặn nhầm nhân viên', 'S.chamCong && +S.chamCong.ql && !+S.chamCong.nv && qvChan', 'qvChan'),
        ('NSCV chặn nhầm quản lý có hồ sơ', '!+S.chamCong.nv && qvChan', 'qvChan'),
        ('Bộ lọc trạng thái chỉ hiểu một giá trị', "locKhop(loc.tt, r.tt)", '(!loc.tt || loc.tt === r.tt)'),
        ('Bộ lọc bỏ chọn nhiều', "tatCa: tatCa, nhieu: 1, ds: ds.map", 'tatCa: tatCa, ds: ds.map'),
        ('NSCV chặn nhầm việc của quản lý', 'async function scrCvCt(ma) {', "async function scrCvCt(ma) { if (qvChan('NSCV', 'Công việc')) return;"),
        ('Màn con quên cha ở qvChanMot', 'cacMa.some(tcCo)', 'tcCo(cacMa[0])'),
        ('Màn con quên cha ở qvCo', '(Array.isArray(ma) ? ma : [ma]).some(tcCo)', '(Array.isArray(ma) ? [ma[0]] : [ma]).some(tcCo)'),
    ]
    ra = []
    with tempfile.TemporaryDirectory(prefix='b2b4-dot-bien-') as folder:
        for ten, cu, moi in cases:
            assert cu in src, ten
            p = Path(folder)/'app_bep.js';p.write_text(src.replace(cu, moi))
            r = subprocess.run(cmd, env=dict(os.environ, NGUON_APP=str(p)), capture_output=True, text=True)
            caught = r.returncode != 0
            print('BẮT' if caught else 'SÓT', ten)
            ra.append(caught)
    return ra




def chay_cai_dat():
    """Thử cổng, phạm vi công ty, che bí mật và caller cũ trong bộ nhớ."""
    from unittest.mock import patch
    import frappe
    from vagabond.khung.kiem_thu import thu_quyen_b2b4_2 as c
    c.cdsp();c.cac_cua();c.cdtk();c.cdse();c.nhapsk();c.cdzrds();c.man_cha();c.cau_hinh_hong();c.xem_thu()
    ra=[]
    with c.cua_ban():
        for cell,entries in c.cua_doc().items():
            for mod,fn,args in entries:
                m=c.nhap_mod(mod)
                def test(m=m,fn=fn,args=args):
                    with c._world(scope=list(c.cua_doc())),patch('vagabond.ncc._cong_ty_doc',side_effect=AssertionError('Đọc công ty trước cửa')),patch.object(frappe,'get_all',side_effect=AssertionError('Đọc trước cửa')),patch.object(frappe,'get_doc',side_effect=AssertionError('Đọc trước cửa')),patch.object(frappe.db,'get_value',side_effect=AssertionError('Đọc trước cửa')):
                        assert c.bi_chan(getattr(m,fn),**args)[1]=='Bạn chưa được vào mục này.'
                test()
                ra.append(thu(m,fn,'kiem_doc_o(', '(lambda *a: None)(',test))
        from vagabond import tai_khoan,sepay,nhap_sao_ke,zalo_rieng,diem_ban
        ra += [
            thu(tai_khoan,'danh_sach_cdtk','"chi_doc": 1','"chi_doc": 1, "so_tk": c["mac_dinh"]["stk"]',c.cdtk),
            thu(sepay,'soi_khoa','"chi_doc": 1','"chi_doc": 1, "duoi": "BI-MAT-THU"',c.cdse),
            thu(nhap_sao_ke,'danh_sach_tai_khoan','"company": _cong_ty_doc()','"company": "CT-B"',c.nhapsk),
            thu(zalo_rieng,'danh_sach','"company": _cong_ty_doc()','"company": "CT-B"',c.cdzrds),
            thu(diem_ban,'danh_sach_cddb',"o_vao('CDDB', 'BGDB')","'CDDB'",c.man_cha),
            thu(tai_khoan,'danh_sach_cdtk','cai(ghi_loi=False)','cai()',c.cau_hinh_hong),
        ]
    return ra


if __name__ == '__main__':
    ra = chay()
    print('%d/%d đột biến B2b.4 bị bắt' % (sum(ra), len(ra)))
    raise SystemExit(0 if all(ra) else 1)
