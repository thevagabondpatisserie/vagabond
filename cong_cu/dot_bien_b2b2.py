"""Đột biến chạy mã sản phẩm; không ghi thay đổi thử lên đĩa."""
import ast
from pathlib import Path
from vagabond.khung.kiem_thu import nen
nen.gia_lap()
from vagabond.khung.kiem_thu import thu_quyen_b2b2_1 as t
from vagabond import banh_si as bs, hop_dong as hd, van_don as vd, don_huy as dh, doi_soat_ck as ck


def thu(mod, fn, cu, moi, test):
    text=Path(mod.__file__).read_text()
    node=next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef) and n.name==fn)
    src='\n'.join(text.splitlines()[node.lineno-1:node.end_lineno])
    assert cu in src, (fn,cu)
    saved=mod.__dict__.copy()
    try:
        exec(compile(src.replace(cu,moi,1),mod.__file__,'exec'),mod.__dict__)
        try:test()
        except (AssertionError,PermissionError):
            print('BẮT',mod.__name__,fn,cu);return True
        print('SÓT',mod.__name__,fn,cu);return False
    finally:
        mod.__dict__.clear();mod.__dict__.update(saved)


def chay():
    return [thu(ck,"ds_bill_ck",'kiem_doc_o("DSCK", _kiem_doc_dsck)',"None",t.dsck_cua),
        thu(vd,"_doc_doi_soat_cod",'if chi_doc else {})',"if False else {})",t.dscod_cua),
        thu(vd,"_phi_app_quet",'if cong_ty is not None else {})',"if False else {})",t.phiapp_cua),
        thu(vd,"_doc_canh_bao_thanh_toan",'**({"company": cong_ty} if chi_doc else {})',"**{}",t.cbtt_cua),
        thu(dh,"_doc_ds_phieu",'if suy and not chi_doc:',"if suy:",t.phhuy_cua),
        thu(dh,"_doc_tai_tep",'_kiem_ho_so_doc((ho_so or "").strip(), cong_ty)',"None",t.phhuy_cua),
        thu(hd,"danh_sach",'kiem_doc_o("HDG", _quyen)',"None",t.hdg_cua),
        thu(hd,"_tong",'if cong_ty is not None else',"if False else",t.hdg_cua),
        thu(bs,'bang_gia','kiem_doc_o("BSIKH", _kiem_quyen_sales)','None',t.bsikh_cua),
        thu(bs,'_lich_su_gia','if cong_ty is not None else','if False else',t.bsikh_cua),
        thu(bs,'_file_tep_quan_he','if not ten:','if False:',t.bsikh_tep),
        thu(bs,'_doc_tai_tep_khach' if hasattr(bs,'_doc_tai_tep_khach') else 'tai_tep_khach','if loai in ("hop_dong", "giay_phep"):','if False:',t.bsikh_tep),
        thu(bs,'ds_don','kiem_doc_o("BSI", _kiem_quyen_xem)','None',t.bsi_cua),
        thu(bs,'_doc_ds_don','cong_ty=cong_ty','cong_ty=None',t.bsi_cua),
        thu(bs,'_doc_xem_don','if name not in ten_don_man','if False and name not in ten_don_man',t.bsi_cua),
        thu(bs,'_hoa_don_cua','**({"company": cong_ty} if cong_ty is not None else {})','**{}',t.bsi_lien_ket)]


def chay_phan_hai():
    from vagabond.khung.kiem_thu import thu_quyen_b2b2_2 as u
    from vagabond import khach_hang as kh, tiec_web as sk, thu_ho_quay as tdw, don_quay as dg, mua_vu as mv, bao_bi as bb
    ra=[thu(bb,'_doc_tong_ket',' and warehouse in (select name from `tabWarehouse` where company=%(ct)s)','',u.kbm_tong_ket),
        thu(bb,'_doc_tong_ket',' and pr.company=%(ct)s','',u.kbm_tong_ket),
        thu(bb,'lich_giao',' and po.company=%(ct)s and pr.company=%(ct)s','',u.kbm_tong_ket),
        thu(kh,'ds_khach','kiem_doc_o("KH", _kiem_quyen_ban)','None',u.kh_cua),
        thu(kh,'_doc_ho_so','cong_ty=cong_ty','cong_ty=None',u.kh_cua),
        thu(kh,'_kiem_cua_chung_kh','duoc_vao(o) is False','not duoc_vao(o)',u.kh_nen),
        thu(sk,'khach_su_kien','kiem_doc_o("KSK", _kiem_quyen_sk)','None',u.ksk_cua),
        thu(sk,'_doc_khach_su_kien','if chi_doc and str','if False and str',u.ksk_cua),
        thu(vd,'danh_sach_vd','cong_ty=_cong_ty_vd()','cong_ty=None',u.vd_cua),
        thu(vd,'_doc_phieu_in','if cong_ty is None:', 'if True:',u.vd_cua),
        thu(vd,'_doc_mon_van_don','if cong_ty is not None:\n\t\treturn','if False:\n\t\treturn',u.vd_cua),
        thu(vd,'tai_tep_vd','if not tep:', 'if False:',u.vd_tep),
        thu(vd,'_chi_phi_quet','if chi_doc:', 'if False:',u.cpx_cua),
        thu(vd,'tai_tep_cpx','if not tep:', 'if False:',u.cpx_tep),
        thu(tdw,'danh_sach_tdw','cong_ty=_cong_ty_doc_them()','cong_ty=None',u.tdw_cua),
        thu(dg,'danh_sach','cong_ty=_cong_ty_doc_them()','cong_ty=None',u.dgq_cua),
        thu(mv,'bang','_che_khach_kbm(kq)','None',u.kbm_cua),
        thu(mv,'danh_sach','kiem_doc_o("KBM", _kiem_quyen)','None',u.kbm_cua)]
    # Chỉ thử cổng quyền hiển thị, không thay cách sinh hoặc xác minh mã.
    with u.ban_otp() as b:
        def khong_lo_ma():
            with u._world(['OTP'],scope=['OTP']):
                try:got=b.otp_muc()
                except u.frappe.ValidationError as e:raise AssertionError('Phải hiện Đang ẩn') from e
                assert got.get('dang_an')==1
        ra.append(thu(b,'otp_muc','if not (QUYEN_BAN_VA_KE_TOAN & set(frappe.get_roles()) and _otp_la_sep()):','if False:',khong_lo_ma))
    return ra


def chay_phan_ba():
    from vagabond.khung.kiem_thu import thu_quyen_b2b2_3 as u
    from vagabond import don_event as ev, thiet_ke_rieng as ddt, so_don as sd, tang_qua as tq, dat_ban as db, bien_tap_menu as bm, khuyen_mai as km, goi_mon_ban as qr
    ra = []
    for mod,fn,cell,check,test in (
        (ev,'danh_sach','EVT','_kiem_xem',u.event_cua),
        (ev,'danh_sach_evsap','EVSAP','_kiem_xem',u.event_cua),
        (ddt,'ds_don','DDT','_kiem_quyen',u.ddt_cua),
        (sd,'danh_sach','QLDT','_kiem_quyen',u.qldt_cua),
        (tq,'danh_sach','TQV','_kiem_quyen',u.tqv_cua),
        (db,'ds_dat_ban','DATBAN','_kiem_quyen',u.datban_cua),
        (bm,'mo','BTM','_kiem_quyen',u.btm_cua),
        (km,'ds_ctkm_km','KM','_kiem_quyen',u.km_cua),
        (qr,'diem_in_qr','GMBQR','_kiem_quyen_in',u.gmbqr_cua),
    ):
        ra.append(thu(mod,fn,'kiem_doc_o("%s", %s)' % (cell,check),'None',test))
    ra += [thu(ev,'_doc_chi_tiet','if cong_ty is not None and ten not in','if False and ten not in',u.event_cua),
        thu(ddt,'_doc_ds_don','cong_ty=cong_ty','cong_ty=None',u.ddt_cua),
        thu(sd,'_doc_danh_sach','_doc_chat(tu, den, ds_diem, **pv)','_doc_chat(tu, den, ds_diem)',u.qldt_cua),
        thu(sd,'_doc_danh_sach','0 if cong_ty is not None else _gan_erp(rows)','_gan_erp(rows)',u.qldt_cua),
        thu(sd,'_doc_danh_sach','_che_don(r)','None',u.qldt_cua),
        thu(tq,'_doc_danh_sach','_che_tq(x)','None',u.tqv_cua),
        thu(km,'_doc_ds_lo','if chi_doc:','if False:',u.km_cua)]
    return ra


def chay_che():
    """Codex #1228: gỡ từng chỗ che liên hệ, từng chỗ đọc ngày giao đã dời."""
    from vagabond.khung.kiem_thu import thu_che_lien_he as c
    from vagabond import so_don as sd, don_quay as dg, thu_ho_quay as tdw, hop_dong_pdf as pdf, thu_hop_dong as th
    ra=[]
    for mod,fn,cu,moi,test in (
        (bs,'_doc_ds_dang_ky','che_lien_he.che(r)','None',c._khach_si),(bs,'_doc_ds_khach','che_lien_he.che(r)','None',c._khach_si),
        (bs,'_doc_ds_khach','[] if chi_doc else ["vgb_si_sdt"]','["vgb_si_sdt"]',c._khach_si),
        (bs,'_doc_bang_gia','che_lien_he.che(kh)','None',c._khach_si),(bs,'_doc_bang_gia','[che_lien_he.che(dict(n)) for n in kh["nguoi"]]','kh["nguoi"]',c._khach_si),
        (bs,'_che_don_doc','che_lien_he.che(d)','None',c._don_si),(bs,'_che_don_doc','che_lien_he.che(dict(d.get("nguoi_dat") or {}))','d.get("nguoi_dat")',c._don_si),
        (hd,'_doc_chi_tiet','che_lien_he.che(kq["hop_dong"])','None',c._hop_dong),(pdf,'_doc_chi_tiet','che_lien_he.che(d)','None',c._hop_dong),
        (th,'_doc_ds_phieu','che_lien_he.che(d)','None',c._hop_dong),(th,'_doc_xem_phieu','che_lien_he.che(d)','None',c._hop_dong),
        (vd,'_tep_vd_doc','che_lien_he.che(d, bo=("lat", "lng", "tracking_url"))','None',c._van_don),
        (dh,'_doc_ds_phieu',', "sdt", "ma_gd")',')',c._hoan_huy),
        (dg,'_doc_danh_sach','che_lien_he.che(x, bo=("gsm_link",))','None',c._quay),(tdw,'_doc_danh_sach','x["noi"] = che_lien_he.AN','pass',c._quay),
        (sd,'_doc_danh_sach','goc = t.chot_ngay(goc, ngay_vd, tu, den)','None',c._don_doi_ngay),
        (sd,'_doc_danh_sach','if le:','if le and cong_ty is None:',c._don_doi_ngay),
        (sd,'_doc_chat','return _ap_phieu_dat(ra)','return ra if cong_ty is not None else _ap_phieu_dat(ra)',c._don_cung_so),
        (sd,'_che_don','"so", ','',c._don_cung_so)):
        ra.append(thu(mod,fn,cu,moi,test))
    return ra


if __name__=='__main__':
    import sys
    ra=chay_phan_ba() if '--phan-ba' in sys.argv else chay_phan_hai() if '--phan-hai' in sys.argv else chay()+chay_phan_hai()+chay_phan_ba()+chay_che()
    print('%s/%s đột biến bắt được' % (sum(ra),len(ra)))
    raise SystemExit(0 if all(ra) else 1)
