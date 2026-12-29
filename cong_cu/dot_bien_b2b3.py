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
        (st,'ton_kho','kiem_doc_o("STOCK", lambda: None)','None',t.stock_cua),
        (xk,'hang_chuyen_ve','kiem_doc_o("NHANDC", lambda: None)','None',t.nhandc),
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
        (tr,'ds_phieu','kiem_doc_o("XKTRA", _kiem_quyen)','None',t.cac_cua),
        (si,'ds_phieu','kiem_doc_o("XKSI", _kiem_quyen)','None',t.cac_cua),
        (si,'tim_khach','_kiem_quyen()','None',t.xksi),
        (pv,'_doc_bang_dem','"" if cong_ty is not None else (m.get("image") or "")','m.get("image") or ""',t.xkpv),
        (tc,'ton_theo_chang','kiem_doc_o("TONCHANG", lambda: None)','None',t.tonchang),
        (xk,'_can_kiem_loai_doc','duoc_vao(o) is False','False',t.cua_cheo),
        (xk,'_tai_anh_doc_kho','"attached_to_name": name','"attached_to_name": "KHAC"',t.anh_phieu),
    ]
    from vagabond.khung.kiem_thu import thu_quyen_b2b3_2 as u
    from vagabond import ke_hoach_sx as kh,giay_bep as gi,in_bep as ib,cong_thuc as ct,de_xuat_cong_thuc as dx,tiec, gom_mua as gm,ke_hoach_mua as km,duyet_ycmh as dy
    cases += [
        (st,'chi_tiet_ma','return _doc_chi_tiet_ma(ma)','return dict(_doc_chi_tiet_ma(ma), chi_doc=1)',t.stock_nen),
        (xk,'hang_chuyen_ve','return _doc_hang_chuyen_ve(so_ngay, kho)','return dict(_doc_hang_chuyen_ve(so_ngay, kho), chi_doc=1)',t.nhandc),
        (tc,'ton_theo_chang','return _doc_ton_theo_chang(bep, chang, tim, gioi_han)','return dict(_doc_ton_theo_chang(bep, chang, tim, gioi_han), chi_doc=1)',t.tonchang),
        (kh,'xem','kiem_doc_o("KHSX", _chan)','None',u.khsx),
        (kh,'_kiem_cong_ty_doc','if not frappe.db.exists','if False and not frappe.db.exists',u.khsx_nguon),
        (kh,'xem','d.get(o) not in kho_doc','False',u.khsx_nguon),
        (gi,'tep_in','kiem_doc_o("INGIAY", _kiem_quyen)','None',u.ingiay),
        (gi,'_btp_dang_dung','**({"company": cong_ty} if cong_ty is not None else {})','**{}',u.ingiay),
        (ib,'danh_sach','kiem_doc_o("BILLBEP",','(lambda *a: None)("BILLBEP",',u.billbep),
        (ib,'danh_sach','loc["phieu"] = ["in", phieu_doc or [""]]','pass',u.billbep),
        (ct,'chi_tiet','kiem_doc_o("CTBOM", _kiem_xem)','None',u.ctbom),
        (ct,'_kiem_bom_doc','if cong_ty is not None','if False',u.ctbom),
        (ct,'chi_tiet','None if cong_ty is not None else _gia_von(b)','_gia_von(b)',u.ctbom),
        (dx,'chi_tiet','kiem_doc_o("DXCT", _kiem_lap)','None',u.dxct),
        (dx,'_phieu_doc','cs == {cong_ty}','cong_ty in cs',u.dxct),
        (dx,'_phieu_doc','if d.bom_goc and frappe.db.exists','if not d.bom_goc or frappe.db.exists',u.dxct),
        (dx,'tai_anh','"attached_to_name": name','"attached_to_name": "KHAC"',u.dxct),
        (tiec,'don_tiec','kiem_doc_o("TIEC", _duoc_xem)','None',u.tiec),
        (tiec,'_kiem_tiec_doc','if cong_ty is not None','if False',u.tiec),
        (gm,'ds','kiem_doc_o("GOMMUA", _kiem_quyen)','None',u.gommua),
        (gm,'dong_cho_gom','dk += " and mr.company = %(cong_ty)s"','dk += ""',u.gommua),
    ]
    cases += [
        (km,'xem','kiem_doc_o("KHMUA", _chan_xem)','None',u.khmua),
        (km,'_doc_cong_thuc','**({"company": cong_ty} if cong_ty is not None else {})','**{}',u.khmua),
        (km,'_don_vi','{} if chi_doc else gia_mua.gia_kho(list(ra))','gia_mua.gia_kho(list(ra))',u.khmua),
        (dy,'boi_canh_hang','" and po.company = %(cong_ty)s"','""',u.khmua),
    ]
    from vagabond.khung.kiem_thu import thu_quyen_b2b3_po as po
    from vagabond import mua_hang, bao_gia_mua
    cases += [
        (mua_hang,'ds_po','kiem_doc_o("PO", _kiem_quyen)','None',po.po),
        (mua_hang,'xem_po','kiem_doc_o("PO", _kiem_quyen)','None',po.po),
        (mua_hang,'_doc_ds_po_them','"company": cong_ty','"company": "CT-B"',po.po),
        (mua_hang,'_doc_xem_po_them','"company": cong_ty','"company": "CT-B"',po.po),
        (mua_hang,'_po_doc','"chi_doc": 1','"chi_doc": 1, "grand_total": 987650',po.po),
        (bao_gia_mua,'tai_bo','kiem_doc_o("PO", lambda: None)','None',po.po_tep),
        (bao_gia_mua,'tai_bo','_quyen("xem đơn mua hàng")','None',po.po_tep),
    ]
    for mod,fn,role in [(ct,'xuat_excel','_kiem_xuat()'),(ct,'banh_trong_hop','_kiem_soan()'),
                        (dx,'tu_cong_thuc','_kiem_lap()'),(dx,'goi_y_ma','_kiem_lap()'),
                        (dx,'goi_y_size_dong','_kiem_lap()'),(dx,'gia_ma','_kiem_lap()'),
                        (gm,'tim_ncc','_kiem_quyen()'),(pv,'bang_dem','xuat_kho._duoc_xuat()'),(nb,'tim_mon','_quyen()'),(nb,'mon_hay_nhan','_quyen()'),
                        (tr,'phieu_cua_ncc','_kiem_quyen()'),(tr,'dong_cua_phieu','_kiem_quyen()')]:
        cases.append((mod,fn,role,'None',po.cua_phu))
    from vagabond.khung.kiem_thu import thu_che_lien_he_crm as cc
    from vagabond import crm
    cases += [
        (crm,'ds_khach_loc','r["sdt"] = AN_SDT','pass',cc._nhom),
        (crm,'ds_khach_loc','"h.name", _co(CRM_XEM)','"h.name"',cc._nhom),
        (crm,'ds_khach_loc','_loc_doc(loc)','loc_sach(loc)',cc._nhom),
        (crm,'ho_so_nhom','_loc_doc(loc)','loc_sach(loc)',cc._nhom),
        (crm,'ho_so_nhom','r["ghi_chu"] = ""','pass',cc._con_lai),
        (crm,'nhom_khach','if not _loc_theo_sdt(b["loc"])','',cc._con_lai),
        (crm,'doc_chien_dich','d["loc"].pop("sdt", None)','None',cc._con_lai),
        (crm,'so_dong_y','tim_sdt = _co(CRM_XEM)','tim_sdt = True',cc._so_dong_y),
    ]
    return [thu(*args) for args in cases]


if __name__=='__main__':
    ra=chay();print('%d/%d đột biến bị bắt'%(sum(ra),len(ra)))
    raise SystemExit(0 if all(ra) else 1)
