"""v1373 trên ERPNext thật: giám đốc bấm Duyệt chi xong thì phiếu rời Việc cần làm của giám đốc, sang đúng kế toán.

Ca hỏi điều bản giả không trả lời: người dùng thật mang CẢ vai giám đốc lẫn vai kế toán, phiếu thật qua workflow thật.
Ca chỉ đọc danh sách việc, không thêm đường ghi sổ. Nguồn đọc khoá vào phiếu của ca (luật bench #592)."""
from unittest.mock import patch

import frappe

from vagabond import tra_truoc as tt
from vagabond import viec_can_lam as vcl
from vagabond.khung.kiem_that.nen import ca, cong_ty, la
from vagabond.khung.kiem_that.thu_hom_nay_gd_822 import _nguoi
from vagabond.khung.kiem_that.thu_lo_chi_tra_truoc_1020 import _phieu, _so_cai, _workflow
from vagabond.khung.kiem_that.thu_tra_truoc_mot_man_1187 import _bam
from vagabond.khung.kiem_that.thu_tu_ghi_nhan_727 import _dem_that, _ngan_hang_gia


@ca("v1373 thật: trước khi duyệt phiếu ở màn giám đốc, duyệt xong rời màn giám đốc và nằm ở kế toán; không sinh bút toán")
def _roi_man():
	truoc, cu = _dem_that(), frappe.session.user
	gd = _nguoi("kiem-1373-gd@example.test", ["AP Giám đốc", "AP Kiểm soát (FIN)", "Accounts Manager", "Sales User"])
	kt = _nguoi("kiem-1373-kt@example.test", ["AP Kiểm soát (FIN)", "Accounts Manager", "Sales User"])
	that = tt.gom_phieu
	with _workflow():
		_po, pe = _phieu(_ngan_hang_gia(cong_ty()), 1373000)
		khac = {n: (lambda *a, **k: []) for n in dir(vcl) if n.startswith("_viec_") and n not in ("_viec_ho_so_tt", "_viec_tra_truoc")}

		def xem(nguoi):
			frappe.set_user(nguoi)
			try:
				with patch.multiple(vcl, **khac), patch.object(vcl.frappe, "get_all", lambda *a, **k: []), \
						patch.object(tt, "gom_phieu", lambda so_ngay=180: phieu):
					kq = vcl.danh_sach()
				return [(x["ma"], x["tt"]) for x in kq["ds"]], kq["tong"]
			finally:
				frappe.set_user(cu)
		doc = lambda: [x for x in that(so_ngay=180) if x["name"] == pe.name]  # noqa: E731
		phieu = doc()
		la("chờ duyệt: giám đốc thấy, kế toán không", (xem(gd), xem(kt)), (([(pe.name, "cho_duyet")], 1), ([], 0)))
		_bam(pe.name, "Duyệt chi")
		phieu = doc()
		la("duyệt xong: giám đốc hết việc, kế toán có việc", (xem(gd), xem(kt)), (([], 0), ([(pe.name, "cho_chi")], 1)))
		la("không sinh bút toán", _so_cai(pe.name), [])
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)
