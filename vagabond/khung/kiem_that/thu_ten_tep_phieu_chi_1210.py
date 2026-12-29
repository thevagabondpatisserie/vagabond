"""v1210, trên ERPNext thật: tên tệp phiếu chi đúng loại giấy, bản vá tên cũ, và ngày ghi sổ phiếu trả trước.

Cổng kế toán H10.5: không thêm đường ghi sổ. Phiếu trả trước vẫn chỉ vào sổ sau chữ ký giám đốc, uỷ nhiệm
chi và sao kê; ca đối chiếu Nợ/Có, số tiền, tài khoản và NGÀY bút toán với dòng sao kê nguồn."""
from unittest.mock import patch

import frappe
from frappe.utils import add_days, today

from vagabond import duyet_chi as dc
from vagabond import ho_so_tt as hs
from vagabond import phieu_tra_truoc_app as tta
from vagabond import ten_ho_so as th
from vagabond import viec_can_lam as vcl
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_bo_ho_so_1066 import _tep
from vagabond.khung.kiem_that.thu_lo_chi_tra_truoc_1020 import PE, _kiem_so_cai, _phieu, _so_cai, _workflow
from vagabond.khung.kiem_that.thu_tra_truoc_mot_man_1187 import _bam, _dinh, _o, _tien_ra
from vagabond.khung.kiem_that.thu_tu_ghi_nhan_727 import _dem_that, _ngan_hang_gia


def _loai(ten):
	return frappe.db.get_value("File", ten, th.O_LOAI) or ""


def _ten(ten):
	return frappe.db.get_value("File", ten, th.O_TEN) or ""


@ca("v1210 thật: phiếu xuất kho đính lúc lập phiếu là chứng từ, tờ đính ở ô uỷ nhiệm chi là uỷ nhiệm chi, chuyển chứng từ sang ô UNC thì tên đổi theo, gỡ ra thì bỏ tên")
def _dat_ten():
	truoc = _dem_that()
	with _workflow():
		_po, pe = _phieu(_ngan_hang_gia(cong_ty()), 1310000)
		ct, _b = _tep(PE, pe.name, "phieu-xuat-kho-gia.pdf")
		la("tệp lúc lập", _loai(ct.name), "chung-tu")
		unc = _dinh(pe.name)["tep"][0]
		la("tờ ở ô uỷ nhiệm chi", _loai(unc["file"]), "uy-nhiem-chi")
		tta.dinh_unc(pe.name, [ct.name])
		la("chuyển sang ô uỷ nhiệm chi", _loai(ct.name), "uy-nhiem-chi")
		dung("tên theo loại mới: " + _ten(ct.name), "_uy-nhiem-chi_" in _ten(ct.name) and _ten(ct.name) != _ten(unc["file"]))
		tta.go_unc(pe.name, ct.name)
		la("gỡ ra thì bỏ tên", (_loai(ct.name), _ten(ct.name)), ("", ""))
		dung("tệp còn", frappe.db.exists("File", ct.name))
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v1210 thật: bản vá chỉ trả tệp sai loại về hàng đặt tên, tờ uỷ nhiệm chi thật giữ nguyên tên; quét xong đúng loại, chạy lại không đổi")
def _va():
	from vagabond.patches import v1210_ten_tep_phieu_chi as v

	truoc = _dem_that()
	with _workflow():
		_po, pe = _phieu(_ngan_hang_gia(cong_ty()), 1320000)
		unc = _dinh(pe.name)["tep"][0]["file"]
		kho, _b = _tep(PE, pe.name, "phieu-xuat-kho-gia-2.pdf")
		desk, _b = _tep(PE, pe.name, "UNC dinh tren Desk.pdf")
		ds = [unc, kho.name, desk.name]
		for i, f in enumerate(ds):
			frappe.db.set_value("File", f, {th.O_TEN: "%s_uy-nhiem-chi_%d.pdf" % (pe.name, i + 1), th.O_LOAI: "uy-nhiem-chi"})
		ten_cu = [_ten(f) for f in ds]
		goc = frappe.db.get_value("File", kho.name, ["file_name", "file_url", "attached_to_name"])
		la("chỉ một tệp sai", v.execute(ds), 1)
		la("tệp đúng giữ tên", (_ten(unc), _ten(desk.name)), (ten_cu[0], ten_cu[2]))
		la("quét", th.quet(ds), 1)
		dung("đặt lại là chứng từ: " + _ten(kho.name), "_chung-tu_" in _ten(kho.name))
		la("tên gốc, đường dẫn, chứng từ giữ nguyên", frappe.db.get_value("File", kho.name, ["file_name", "file_url", "attached_to_name"]), goc)
		la("chạy lại", (v.execute(ds), v.execute([])), (0, 0))
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v1210 thật: phiếu trả trước lập trước, tiền ra ngày khác: bút toán mang ngày sao kê ở cả hai đường máy tự ghi và kế toán bấm; Nợ/Có không đổi")
def _ngay_ghi_so():
	truoc = _dem_that()
	ra = add_days(today(), -1)
	with _workflow():
		for tien, tu_dong in ((1330000, 1), (1340000, 0)):
			tk_ba = _ngan_hang_gia(cong_ty())
			po, pe = _phieu(tk_ba, tien)
			la("phiếu mang ngày lập", str(_o(pe.name, "posting_date")[0]), today())
			if tu_dong:
				_dinh(pe.name)
			g = _tien_ra(pe, tk_ba[1], tien)
			frappe.db.set_value("Bank Transaction", g.name, "date", ra)
			kq = _bam(pe.name, "Duyệt chi")["tu_ghi_nhan"]
			if not tu_dong:
				la("thiếu uỷ nhiệm chi thì chưa ghi", (kq["ok"], _so_cai(pe.name)), (0, []))
				with patch("vagabond.tu_ghi_nhan_app.thu_sau_dinh_unc", return_value=None):
					_dinh(pe.name)
				dc.xac_nhan_da_chuyen(pe.name)
			pe.reload()
			_kiem_so_cai(po, pe, tk_ba[0], tien)
			la("ngày phiếu và ngày bút toán là ngày tiền ra", (str(pe.posting_date), {str(x) for x in frappe.get_all("GL Entry",
				filters={"voucher_no": pe.name}, pluck="posting_date")}), (ra, {ra}))
			lap = next(b for b in hs.chi_tiet(pe.name)["ho_so"]["chuoi"] if b["ma"] == "lap")
			la("bước lập vẫn ghi ngày lập", str(lap["luc"])[:10], str(pe.creation)[:10])
			dong = next(r for r in hs.danh_sach(tu=ra, den=today(), loai="Tra truoc")["rows"] if r["name"] == pe.name)
			la("danh sách có ngày trả", dong["ngay_thanh_toan"], ra)
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v1210 thật: giám đốc duyệt mà chưa chuyển tiền thì phiếu nằm ở Việc cần làm nhóm chờ chuyển tiền, ghi sổ xong thì tự mất")
def _viec():
	truoc = _dem_that()
	with _workflow():
		tk_ba = _ngan_hang_gia(cong_ty())
		_po, pe = _phieu(tk_ba, 1350000)
		_bam(pe.name, "Duyệt chi")
		xem = lambda: [x["buoc"] for x in vcl._viec_tra_truoc(set(vcl.VAI_KE_TOAN)) if x["ma"] == pe.name]  # noqa: E731
		la("chờ chuyển tiền", xem(), ["cho_chi"])
		_tien_ra(pe, tk_ba[1], 1350000)
		_dinh(pe.name)
		la("đã ghi sổ", _o(pe.name, "docstatus"), (1,))
		la("hết việc", xem(), [])
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)
