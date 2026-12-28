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


if __name__=='__main__':
    import sys
    ra=chay_phan_hai() if '--phan-hai' in sys.argv else chay()+chay_phan_hai()
    print('%s/%s đột biến bắt được' % (sum(ra),len(ra)))
    raise SystemExit(0 if all(ra) else 1)
