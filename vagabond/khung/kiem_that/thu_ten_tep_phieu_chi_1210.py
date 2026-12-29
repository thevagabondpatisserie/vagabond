"""v1210, trên ERPNext thật: tên tệp phiếu chi đúng loại giấy, bản vá tên cũ, và ngày ghi sổ phiếu trả trước.

Cổng kế toán H10.5: không thêm đường ghi sổ. Phiếu trả trước vẫn chỉ vào sổ sau chữ ký giám đốc, uỷ nhiệm
chi và sao kê; ca đối chiếu Nợ/Có, số tiền, tài khoản và NGÀY bút toán với dòng sao kê nguồn."""
from unittest.mock import patch

import frappe
from frappe.utils import add_days, flt, today

from vagabond import duyet_chi as dc
from vagabond import ho_so_tt as hs
from vagabond import phieu_tra_truoc_app as tta
from vagabond import ten_ho_so as th
from vagabond import thu_tra_truoc
from vagabond import viec_can_lam as vcl
from vagabond.khung.kiem_that.nen import ca, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_bo_ho_so_1066 import _luu, _tep
from vagabond.khung.kiem_that.thu_lo_chi_tra_truoc_1020 import PE, _kiem_so_cai, _phieu, _so_cai, _workflow
from vagabond.khung.kiem_that.thu_tra_truoc_mot_man_1187 import _bam, _dinh, _loi, _o, _tien_ra
from vagabond.khung.kiem_that.thu_tu_ghi_nhan_727 import _dem_that, _ngan_hang_gia


def _loai(ten):
	return frappe.db.get_value("File", ten, th.O_LOAI) or ""


def _ten(ten):
	return frappe.db.get_value("File", ten, th.O_TEN) or ""


def _tep_o_desk(pe):
	"""Ảnh tên bất kỳ tải thẳng vào ô "Đính uỷ nhiệm chi khách gửi" trên Desk: Frappe tạo dòng File mang
	tên ô, ô danh sách của phiếu còn trống tới khi bấm Lưu."""
	return _luu(frappe.get_doc({"doctype": "File", "file_name": "IMG-GIA-%s.txt" % frappe.generate_hash(length=6), "is_private": 1,
		"content": "UNC gia " + frappe.generate_hash(length=16), "attached_to_doctype": PE, "attached_to_name": pe,
		"attached_to_field": "vgb_thu_unc_tep"})).name


@ca("v1210 thật: phiếu xuất kho đính lúc lập phiếu là chứng từ, tờ đính ở ô uỷ nhiệm chi là uỷ nhiệm chi, chuyển chứng từ sang ô UNC thì tên đổi theo, gỡ ra thì bỏ tên")
def _dat_ten():
	truoc = _dem_that()
	with _workflow():
		_po, pe = _phieu(_ngan_hang_gia(cong_ty()), 1310000)
		ct, _b = _tep(PE, pe.name, "phieu-xuat-kho-gia.pdf")
		la("tệp lúc lập", _loai(ct.name), "chung-tu")
		desk = _tep_o_desk(pe.name)
		la("ảnh vừa tải vào ô Desk, phiếu chưa lưu", (_loai(desk), "_uy-nhiem-chi_" in _ten(desk)), ("uy-nhiem-chi", True))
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
		o_desk = _tep_o_desk(pe.name)
		ds = [unc, kho.name, desk.name, o_desk]
		for i, f in enumerate(ds):
			frappe.db.set_value("File", f, {th.O_TEN: "%s_uy-nhiem-chi_%d.pdf" % (pe.name, i + 1), th.O_LOAI: "uy-nhiem-chi"})
		ten_cu = [_ten(f) for f in ds]
		goc = frappe.db.get_value("File", kho.name, ["file_name", "file_url", "attached_to_name"])
		la("chỉ một tệp sai", v.execute(ds), 1)
		la("tệp đúng giữ tên", (_ten(unc), _ten(desk.name), _ten(o_desk)), (ten_cu[0], ten_cu[2], ten_cu[3]))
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


@ca("v1210 thật, cổng chặn: kế toán bấm xác nhận mà sao kê đi từ tài khoản khác hoặc đã dùng cho chứng từ khác thì KHÔNG có bút toán; đổi đúng tài khoản chi thì ghi Có đúng nơi tiền ra")
def _xac_nhan_tay():
	truoc = _dem_that()
	with _workflow():
		a, b = _ngan_hang_gia(cong_ty()), _ngan_hang_gia(cong_ty())
		po, pe = _phieu(a, 1360000)
		_bam(pe.name, "Duyệt chi")
		_tien_ra(pe, b[1], 1360000)
		_dinh(pe.name)
		loi = _loi(lambda: dc.xac_nhan_da_chuyen(pe.name))
		dung("nói tài khoản tiền ra: %s" % loi, b[1] in loi and "Chọn tài khoản chi" in loi)
		la("không bút toán, giữ bước", (_so_cai(pe.name), _o(pe.name, "docstatus", "workflow_state")), ([], (0, dc.TT_DA_DUYET_CHI)))
		hs.chon_tk_chi(pe.name, b[1])
		dc.xac_nhan_da_chuyen(pe.name)
		pe.reload()
		_kiem_so_cai(po, pe, b[0], 1360000)
		la("tài khoản cũ không bị trừ", frappe.db.count("GL Entry", {"account": a[0]}), 0)

		_po1, dau = _phieu(a, 1370000)
		_bam(dau.name, "Duyệt chi")
		g = _tien_ra(dau, a[1], 1370000)
		_dinh(dau.name)
		la("phiếu đầu đã dùng dòng", _o(dau.name, "docstatus"), (1,))
		_po2, sau = _phieu(a, 1370000)
		_bam(sau.name, "Duyệt chi")
		with patch.object(dc, "_so_unc", return_value=1), patch.object(dc, "tien_ra", return_value={"chi": 1370000.0, "so_gd": 1,
				"ma_gd": g.name, "lo": "", "vi_sao": "", "ngay": today(), "ds_gd": [g.name]}):
			dung("dòng đã dùng", "chứng từ khác" in _loi(lambda: dc.xac_nhan_da_chuyen(sau.name)))
		la("không bút toán thứ hai", _so_cai(sau.name), [])
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v1210 thật: khoản trả trước chuyển hai lần, kế toán xác nhận: một bút toán đủ số theo ngày lần cuối, cả hai dòng sao kê nối đủ, thư lấy ngày và mã của cả bộ; chạy lại không nối thêm")
def _hai_lan():
	truoc = _dem_that()
	hom_qua = add_days(today(), -1)
	with _workflow():
		tk = _ngan_hang_gia(cong_ty())
		po, pe = _phieu(tk, 1380000)
		_bam(pe.name, "Duyệt chi")
		g1, g2 = _tien_ra(pe, tk[1], 400000), _tien_ra(pe, tk[1], 980000)
		for g, n in ((g1, add_days(today(), -2)), (g2, hom_qua)):
			frappe.db.set_value("Bank Transaction", g.name, "date", n)
		tu = _dinh(pe.name)["tu_ghi_nhan"]
		la("máy không tự ghi khoản nhiều dòng", (tu["ok"], _so_cai(pe.name)), (0, []))
		dc.xac_nhan_da_chuyen(pe.name)
		pe.reload()
		_kiem_so_cai(po, pe, tk[0], 1380000)
		la("ngày lần cuối", str(pe.posting_date), hom_qua)

		def noi():
			return [[flt(r.allocated_amount) for r in frappe.get_doc("Bank Transaction", g.name).payment_entries
				if r.payment_entry == pe.name] for g in (g1, g2)]
		la("nối đủ cả hai dòng", noi(), [[400000.0], [980000.0]])
		la("chạy lại", (dc.noi_sao_ke(pe.name), noi()), ("", [[400000.0], [980000.0]]))
		t = thu_tra_truoc.cho_thu(pe.name)
		la("thư theo cả bộ", (str(t.ngay_thanh_toan), set(t.ma_giao_dich.split(", "))), (hom_qua, {g1.reference_number, g2.reference_number}))
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)
