"""Làm hỏng thử B2b.1 trong bộ nhớ, không sửa tệp sản phẩm.
TZ=UTC PYTHONPATH=/tmp/chanreq:. python3 -B cong_cu/dot_bien_b2b1.py
"""
import ast
from pathlib import Path
from vagabond.khung.kiem_thu import nen
nen.gia_lap()
from vagabond.khung.kiem_thu import thu_quyen_b2b1 as t
from vagabond import quyen_vao as q, chi_phi_242 as cp, bao_cao as bc
from vagabond.khung import ds

results=[]
def thu(name, test):
    try: test()
    except (AssertionError,PermissionError,ValueError) as e:
        results.append((name,True));print('BẮT',name,type(e).__name__)
    else:
        results.append((name,False));print('SÓT',name)


def mutate(mod, function, old, new, name, test):
    source=Path(mod.__file__).read_text()
    node=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name==function)
    text='\n'.join(source.splitlines()[node.lineno-1:node.end_lineno])
    assert old in text,(name,old)
    saved=mod.__dict__.copy()
    try:
        exec(compile(text.replace(old,new,1),mod.__file__,'exec'),mod.__dict__)
        thu(name,test)
    finally:
        mod.__dict__.clear();mod.__dict__.update(saved)

mutate(q,'kiem_doc_o','return kiem_cu()','return None','1 mất cửa vai khi chưa bật',t.so_nen)
mutate(q,'kiem_doc_o',"('luoc_do' in cs and ma_o not in cs['pham_vi'])",'False','2 thu ô ngoài ảnh chụp cũ',t.ban_cu)
mutate(ds,'_khai_tao','if not (t["quyen"] & set(frappe.get_roles())):','if False:', '3 cờ tạo dựa vào quyền đọc',t.danh_muc)
mutate(cp,'danh_sach','if set(frappe.get_roles()) & BN.QUYEN_XEM:','if True:', '4 đọc 242 ghi bù',t.khong_ghi_bu)
mutate(ds,'chay','"DM:" + b["ma"]','"DM:DMDVT"', '5 đổi mã vượt ô danh mục',t.danh_muc)
mutate(bc,'danh_sach',"kiem_doc_o('BCHUB', lambda: _kiem_quyen())",'pass', '5 danh sách làm lộ tổng doanh thu',t.bao_cao)
mutate(ds,'dung','_cong_quyen(b)','pass', '6 mở lõi danh mục cho bộ chọn chung',t.dung_chung)
thu('10 API mới chưa khai trong màn',lambda:t._kiem_ke({'VGB_B2B_THEM_API':'1'}))
from vagabond import quyen_vao_thuan as qt, bo_ho_so
mutate(qt,'pham_vi_su_co','sorted(PHAM_VI_SU_CO_B3A)','sorted(O_THU_DUOC)', 'sự cố khoá cả ô mới',t.su_co_co_dinh)
mutate(bo_ho_so,'tai','kiem_doc_o("BCHUB", lambda: None)','pass','tải BC20 vượt ô',t.tep_bc20)
mutate(q,'doc_chinh_sach_hieu_luc','ma_o is not None and ma_o not in scope','False','đọc thừa ảnh chụp ngoài đợt',t.dau_qua_cua)
from vagabond import gia_von_tam as g
from vagabond.khung.kiem_thu import thu_quyen_gvt_b2b1b as gt
mutate(g,'tinh','kiem_doc_o("GVT", lambda: _kiem(QUYEN_XEM, "xem giá vốn tạm tính"))','pass','GVT bỏ cửa đọc',t.tat_ca_cua)
mutate(g,'luu_he_so','_kiem(QUYEN_CHOT, "đặt hệ số mục tiêu")','pass','GVT cấp đọc mở lưu',gt.doc_khong_ghi)
from vagabond import gia_si as gs, tai_san as ts
from vagabond.khung.kiem_thu import thu_quyen_bang_gia_tai_san as bt
mutate(gs,'ds_bang','if set(QUYEN_XEM_BANG) & _vai():','if True:','BGSI đọc tạo bù',bt.bang_gia)
mutate(gs,'xem_bang','kiem_doc_o("BGSI", _kiem_xem)','pass','BGSI bỏ cửa',t.tat_ca_cua)
mutate(ts,'xem_truoc_khau_hao','cty = None if QUYEN_XEM & set(frappe.get_roles()) else _cty()','cty = None','TS mất phạm vi pháp nhân',bt.tai_san)
mutate(ts,'danh_sach','kiem_doc_o("TS", lambda: _kiem(QUYEN_XEM, "xem sổ tài sản"))','pass','TS bỏ cửa',t.tat_ca_cua)
from vagabond import ncc
from vagabond.khung.kiem_thu import thu_quyen_ncc_no as nn
mutate(ncc,'danh_sach','kiem_doc_o("NCC", lambda: _kiem("xem danh mục nhà cung cấp"))','pass','NCC bỏ cửa đọc',nn.ncc_thu)
mutate(ncc,'chi_tiet','{} if chi_doc else _tai_khoan(ncc)','_tai_khoan(ncc)','NCC lộ tài khoản',nn.ncc_them)
mutate(ncc,'danh_sach','if chi_doc else {}','if False else {}','NCC đọc khác công ty',nn.ncc_them)
mutate(gs,'ds_hd','kiem_doc_o("GHDSI", _kiem_xem_hd)','pass','GHDSI bỏ cửa đọc',nn.ghd_them)
mutate(gs,'tai_tep_hd','f.attached_to_doctype != DT_HD or f.attached_to_name != name or f.file_url != url','False','GHDSI mất quan hệ tệp',nn.ghd_tep)
from vagabond import tra_truoc_khach as sd
mutate(sd,'ds','kiem_doc_o("SODU", _quyen)','pass','SODU bỏ cửa danh sách',nn.sodu_thu)
mutate(sd,'xem_hoan_coc','"khach": chuoi(khach)','"khach": "KH-THU"','SODU đọc phiếu khách khác',nn.sodu_them)
mutate(sd,'so_khach','chi_doc=True','chi_doc=False','SODU lộ tài khoản hoàn',nn.sodu_them)
mutate(sd,'so_khach','"company": _cong_ty(), "customer": khach','"customer": khach','SODU hoá đơn phân bổ khác công ty',nn.sodu_hoa_don)
from vagabond.khung.kiem_thu import thu_quyen_cn_tang_quy as ct
with nn.cua_ban_that():
    from vagabond import cong_no as cn
    mutate(cn,'ds_khach_no','kiem_doc_o("CN", _kiem_quyen_cong_no)','pass','CN bỏ cửa',t.tat_ca_cua)
    mutate(cn,'ds_khach_no','cong_ty=_cong_ty_doc_cn()','cong_ty=None','CN mất công ty',ct.cn_them)
    mutate(cn,'tai_unc','f.attached_to_name != phieu','False','CN tệp khác phiếu',ct.cn_tep)
from vagabond import cong_no_ncc as cnpt
mutate(cnpt,'danh_sach','kiem_doc_o("CNPT", lambda: True)','None','CNPT bỏ cửa',t.tat_ca_cua)
mutate(cnpt,'_cong_ty_doc_cnpt','if cong_ty and cong_ty != ten:','if False:','CNPT đổi công ty',ct.cnpt_them)
mutate(cnpt,'tai_unc','not lien_ket','False','CNPT tệp bút toán khác',ct.cnpt_tep)
from vagabond import hang_tang as ht
mutate(ht,'ds_so_tang','kiem_doc_o("SOTANG", _quyen_ql)','pass','SOTANG bỏ cửa',t.tat_ca_cua)
mutate(ht,'ds_duyet_tang','kiem_doc_o("DUYETTANG", _quyen_ql)','pass','DUYETTANG bỏ cửa',t.tat_ca_cua)
mutate(ht,'_pham_vi_dtq','if duoc_vao("SOTANG") and duoc_vao("DUYETTANG"):','if True:','DTQ đọc lại toàn sổ',ct.tang_dtq)
mutate(ht,'_tai_anh_tang','f.attached_to_name != name','False','Tặng ảnh khác đơn',ct.tang_anh)
from vagabond import nop_quy as nq
mutate(nq,'danh_sach','kiem_doc_o("NQ", _kiem_quyen)','pass','NQ bỏ cửa',t.tat_ca_cua)
mutate(nq,'danh_sach_bntm','kiem_doc_o("BNTM", lambda: (_kiem_quyen(), True)[1])','None','BNTM bỏ cửa',t.tat_ca_cua)
mutate(nq,'_pham_vi_quy','if chi_toi:','if False:','BNTM mất người nộp',ct.quy_them)
mutate(nq,'_noi_dung_anh_quy','f.attached_to_name != ma','False','NQ ảnh khác phiếu',ct.quy_file)
with nn.cua_ban_that():
    from vagabond import cong_no as cn
    mutate(cn,'_sepay_theo_ma_cn','if cong_ty else ""','if False else ""','CN SePay khác công ty',ct.cn_tong_cong_ty)
print('%d/%d đột biến bắt được' % (sum(ok for _,ok in results),len(results)))
raise SystemExit(0 if all(ok for _,ok in results) else 1)
