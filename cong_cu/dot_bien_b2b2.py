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


if __name__=='__main__':
    ra=chay();print('%s/%s đột biến bắt được' % (sum(ra),len(ra)))
    raise SystemExit(0 if all(ra) else 1)
