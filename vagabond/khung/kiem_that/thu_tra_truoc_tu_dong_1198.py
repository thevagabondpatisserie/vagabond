"""v1198: phiếu trả trước nhà cung cấp tự ghi sổ và tự có thư báo, trên ERPNext thật.

Cổng kế toán H10.5. Đường ghi sổ mới: anh Việt chọn 29/12/2026 trên thẻ quyết định. Thao tác duyệt là
chữ ký giám đốc trên đúng số tiền và nơi nhận; bằng chứng là uỷ nhiệm chi cùng MỘT dòng sao kê mang mã
phiếu, đúng số tiền, đúng tài khoản, còn nguyên. Ca chứng minh:
  - đủ thì Nợ phải trả đúng nhà cung cấp, Có đúng tài khoản, đúng số, một lần, sao kê nối đủ;
  - thiếu bất kỳ điều nào thì KHÔNG có bút toán, chữ ký giám đốc còn, kế toán vẫn bấm được;
  - ghi xong mà không nối được sao kê thì lùi cả bút toán.
Không kết nối hộp thư, mọi chứng từ và địa chỉ là của ca.
"""
import contextlib
from email import message_from_string
from email.utils import getaddresses
from unittest.mock import patch

import frappe
from frappe.utils import flt

from vagabond import duyet_chi as dc
from vagabond import ho_so_tt as hs
from vagabond import lo_chi as lc
from vagabond import thu_ncc, thu_tra_truoc, tin_ho_so_tt
from vagabond import tu_ghi_nhan_app as tg
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, cong_ty, dung, la
from vagabond.khung.kiem_that.thu_lo_chi_816 import _tao_lo
from vagabond.khung.kiem_that.thu_lo_chi_848 import _dong_gop_gia
from vagabond.khung.kiem_that.thu_lo_chi_tra_truoc_1020 import PE, _duyet, _kiem_so_cai, _phieu, _so_cai, _workflow
from vagabond.khung.kiem_that.thu_tra_truoc_mot_man_1187 import _bam, _dinh, _loi, _o, _tien_ra
from vagabond.khung.kiem_that.thu_tu_ghi_nhan_727 import _dem_that, _ngan_hang_gia


@contextlib.contextmanager
def _hop_thu():
	from frappe.email.doctype.email_queue.email_queue import EmailQueue, QueueBuilder

	gia = frappe.get_doc({"doctype": "Email Account", "email_id": "fixture@example.com"})
	with patch.object(QueueBuilder, "get_outgoing_email_account", return_value=gia), \
			patch.object(EmailQueue, "send", side_effect=AssertionError("Cấm SMTP trong bench")):
		yield


def _co_email(ncc):
	c = frappe.get_doc({"doctype": "Contact", "first_name": "KT1198", "links": [{"link_doctype": "Supplier", "link_name": ncc}],
		"email_ids": [{"email_id": "chinh1198@ncc.example.com", "is_primary": 1}, {"email_id": "phu1198@ncc.example.com"}]})
	c.insert(ignore_permissions=True)
	_DA_TAO.append(("Contact", c.name))


def _thu(ten):
	ds = frappe.get_all("Email Queue", filters={"reference_doctype": PE, "reference_name": ten}, fields=["name", "message", "message_id"])
	_DA_TAO.extend(("Email Queue", r.name) for r in ds)
	return ds


def _chua_ghi(ten, buoc=dc.TT_DA_DUYET_CHI):
	la("không bút toán, giữ bước", (_so_cai(ten), _o(ten, "docstatus", "workflow_state")), ([], (0, buoc)))


@ca("v1198 giám đốc duyệt khi đã có uỷ nhiệm chi và sao kê: máy ghi sổ đúng Nợ/Có một lần, nối sao kê, thư báo tới nhà cung cấp và bản sao kế toán, bấm lại không ghi hay gửi thêm")
def _tron():
	truoc = _dem_that()
	with _workflow(), _hop_thu():
		tk_ba = _ngan_hang_gia(cong_ty())
		po, pe = _phieu(tk_ba, 2310000)
		_co_email(po.supplier)
		_dinh(pe.name)
		g = _tien_ra(pe, tk_ba[1], 2310000)
		_chua_ghi(pe.name, dc.TT_CHO_GD)
		kq = _bam(pe.name, "Duyệt chi")
		la("máy ghi sổ: %s" % kq, (kq["tu_ghi_nhan"]["ok"], kq["tu_ghi_nhan"]["but_toan"], kq["buoc"]), (1, pe.name, dc.TT_DA_GHI_SO))
		la("thư đã xếp hàng", kq["tu_ghi_nhan"]["thu"]["gui"], 1)
		pe.reload()
		la("đã ghi sổ", pe.docstatus, 1)
		_kiem_so_cai(po, pe, tk_ba[0], 2310000)
		g.reload()
		la("sao kê nối đúng phiếu, hết tiền", (g.status, [(r.payment_entry, flt(r.allocated_amount)) for r in g.payment_entries], flt(g.unallocated_amount)),
			("Reconciled", [(pe.name, 2310000.0)], 0.0))

		thu = {r.message_id: message_from_string(r.message) for r in _thu(pe.name)}
		la("hai thư", sorted(thu), sorted(thu_ncc.ma_thu(pe.name, x) for x in ("ncc", "ke-toan")))
		toi = lambda m: {x[1] for x in getaddresses(m.get_all("To", []) + m.get_all("Cc", []))}
		m = thu[thu_ncc.ma_thu(pe.name, "ncc")]
		la("đủ địa chỉ nhà cung cấp", toi(m), {"chinh1198@ncc.example.com", "phu1198@ncc.example.com"})
		la("bản sao riêng", toi(thu[thu_ncc.ma_thu(pe.name, "ke-toan")]), {hs.EMAIL_KE_TOAN})
		dung("kèm uỷ nhiệm chi", [p.get_filename() for p in m.walk() if p.get_filename()][0].startswith("UNC-"))
		than = "".join(p.get_payload(decode=True).decode("utf-8") for p in m.walk() if p.get_content_type() == "text/html")
		dung("lời thư: trả trước, đơn mua, số tiền", all(x in than for x in ("chuyển tiền trả trước", po.name, "2.310.000")))
		dung("không nói thanh toán hoá đơn hay đối chiếu công nợ", "hoá đơn dưới đây" not in than and "đối chiếu công nợ" not in than)

		h = hs.chi_tiet(pe.name)["ho_so"]
		la("màn: đã gửi, đủ bằng chứng", (h["email_da_gui"], len(h["thu_bang_chung"]), h["email_gui_toi"]), (1, 2, "chinh1198@ncc.example.com"))
		dung("chuỗi duyệt đủ bốn bước, có ngày", all(b["xong"] and b["luc"] for b in h["chuoi"]))
		la("không còn việc gửi lại thư", tin_ho_so_tt.con_thu_chua_gui(pe.name), False)
		dung("tin nhờ kế toán chuyển tiền bị bỏ", not dc.con_cho_chuyen_tien(pe.name))

		so = len(_so_cai(pe.name))
		la("thử lại: báo đã làm rồi", tg.thu_sau_duyet(pe.name).get("da_lam_roi"), 1)
		la("đính thêm uỷ nhiệm chi khi đã ghi sổ: không thử nữa", tg.thu_sau_dinh_unc(pe.name), None)
		_loi(lambda: dc.xac_nhan_da_chuyen(pe.name))
		la("gửi lại báo đã có", hs.gui_email_ncc(pe.name).get("da_co"), 1)
		frappe.db.delete("Email Queue", {"reference_doctype": PE, "reference_name": pe.name})
		la("hàng đợi bị dọn vẫn nhớ đã gửi", hs.gui_email_ncc(pe.name).get("da_co"), 1)
		la("không thêm bút toán, không thêm thư", (len(_so_cai(pe.name)), len(_thu(pe.name))), (so, 0))
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v1198 giám đốc duyệt trước, kế toán đính uỷ nhiệm chi sau: lúc đính đủ thì máy ghi sổ đúng Nợ/Có")
def _dinh_sau():
	truoc = _dem_that()
	with _workflow():
		tk_ba = _ngan_hang_gia(cong_ty())
		po, pe = _phieu(tk_ba, 1420000)
		tu = _bam(pe.name, "Duyệt chi")["tu_ghi_nhan"]
		dung("nói thiếu uỷ nhiệm chi: %s" % tu, not tu["ok"] and "uỷ nhiệm chi" in tu["vi_sao"])
		_tien_ra(pe, tk_ba[1], 1420000)
		_chua_ghi(pe.name)
		tu = _dinh(pe.name)["tu_ghi_nhan"]
		la("đính xong máy ghi: %s" % tu, tu["ok"], 1)
		pe.reload()
		_kiem_so_cai(po, pe, tk_ba[0], 1420000)
		dung("nhà cung cấp không có email: đã ghi sổ, nói rõ thư chưa gửi", not tu["thu"]["gui"] and "email" in tu["thu"]["vi_sao"].lower())
		dung("vẫn còn việc gửi thư", tin_ho_so_tt.con_thu_chua_gui(pe.name))
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v1198 cổng chặn: thiếu uỷ nhiệm chi, sao kê lệch tiền, hai dòng, khác tài khoản, người duyệt không có vai kế toán thì KHÔNG ghi sổ, chữ ký còn, không có thư")
def _chan():
	truoc = _dem_that()
	with _workflow(), _hop_thu():
		tk_ba, khac = _ngan_hang_gia(cong_ty()), _ngan_hang_gia(cong_ty())
		for ten, unc, ds in (("thiếu uỷ nhiệm chi", 0, [(tk_ba, 1510000)]), ("chưa có sao kê", 1, []), ("lệch tiền", 1, [(tk_ba, 1500000)]),
				("hai dòng", 1, [(tk_ba, 1510000), (tk_ba, 1510000)]), ("khác tài khoản", 1, [(khac, 1510000)])):
			po, pe = _phieu(tk_ba, 1510000)
			_co_email(po.supplier)
			if unc:
				_dinh(pe.name)
			for tk, tien in ds:
				_tien_ra(pe, tk[1], tien)
			kq = _bam(pe.name, "Duyệt chi")
			dung("%s: có lý do, nhận %s" % (ten, kq["tu_ghi_nhan"]), not kq["tu_ghi_nhan"]["ok"] and kq["tu_ghi_nhan"]["vi_sao"])
			_chua_ghi(pe.name)
			la("%s: chưa có thư" % ten, _thu(pe.name), [])
			dung("%s: gửi tay cũng bị chặn" % ten, _loi(lambda: hs.gui_email_ncc(pe.name)))

		po, pe = _phieu(tk_ba, 1530000)
		_bam(pe.name, "Duyệt chi")
		_tien_ra(pe, tk_ba[1], 1530000)
		with patch.object(tg, "thu_sau_dinh_unc", return_value=None):
			_dinh(pe.name)
		with patch.object(frappe, "get_roles", lambda *a: ["AP Giám đốc"]):
			tu = tg.thu_sau_duyet(pe.name)
		dung("chỉ vai giám đốc: %s" % tu, "quyền kế toán" in tu["vi_sao"])
		_chua_ghi(pe.name)
		dc.xac_nhan_da_chuyen(pe.name)
		pe.reload()
		_kiem_so_cai(po, pe, tk_ba[0], 1530000)
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v1198 ghi sổ xong mà không nối được sao kê: lùi cả bút toán, đơn mua không bị tính đã trả, chữ ký giám đốc còn")
def _lui():
	truoc = _dem_that()
	with _workflow():
		tk_ba = _ngan_hang_gia(cong_ty())
		po, pe = _phieu(tk_ba, 1640000)
		_dinh(pe.name)
		g = _tien_ra(pe, tk_ba[1], 1640000)
		with patch.object(dc, "noi_sao_ke", return_value="dòng vừa bị người khác dùng"):
			tu = _bam(pe.name, "Duyệt chi")["tu_ghi_nhan"]
		dung("nói lý do: %s" % tu, not tu["ok"] and "người khác dùng" in tu["vi_sao"])
		_chua_ghi(pe.name)
		la("đơn mua chưa trả trước", flt(frappe.db.get_value("Purchase Order", po.name, "advance_paid")), 0.0)
		g.reload()
		la("sao kê còn nguyên", (len(g.payment_entries), flt(g.unallocated_amount)), (0, 1640000.0))
		la("chữ ký còn", next(b["xong"] for b in hs.chi_tiet(pe.name)["ho_so"]["chuoi"] if b["ma"] == "gd"), 1)
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v1198 dòng MB trừ gộp cả lô: máy không tự ghi khi giám đốc duyệt; kế toán bấm Ghi nhận ở lô thì ghi đúng và có thư báo")
def _lo_gop():
	truoc = _dem_that()
	with _workflow(), _hop_thu():
		tk_ba = _ngan_hang_gia(cong_ty())
		cap = [_phieu(tk_ba, t) for t in (1110000, 880000)]
		for po, _pe in cap:
			_co_email(po.supplier)
		lo = _tao_lo([pe.name for _po, pe in cap])
		_dong_gop_gia(tk_ba[1], lo["ma"], 1990000, 2)
		for _po, pe in cap:
			_dinh(pe.name)
		_duyet(lo)
		for _po, pe in cap:
			tu = tg.thu_sau_duyet(pe.name)
			dung("dòng gộp để kế toán: %s" % tu, not tu["ok"] and tu["vi_sao"])
			_chua_ghi(pe.name)
		# Gọi thẳng cửa của lô: hàm `_ghi` dùng chung của ca 816 chặn thư.
		kq = lc.ghi_nhan_khop(lo["ma"])
		la("lô ghi nhận: %s" % kq["ket_qua"], [x["ok"] for x in kq["ket_qua"]], [1, 1])
		for po, pe in cap:
			pe.reload()
			_kiem_so_cai(po, pe, tk_ba[0], pe.paid_amount)
			la("đủ hai thư", len(_thu(pe.name)), 2)
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v1199 giám đốc duyệt ở màn Lô chi: phiếu đủ uỷ nhiệm chi và dòng sao kê riêng thì máy ghi sổ đúng Nợ/Có một lần, có thư báo; phiếu thiếu thì chỉ có chữ ký")
def _duyet_o_lo():
	truoc = _dem_that()
	with _workflow(), _hop_thu():
		tk_ba = _ngan_hang_gia(cong_ty())
		po, pe = _phieu(tk_ba, 1230000)
		_co_email(po.supplier)
		_po2, thieu = _phieu(tk_ba, 760000)
		lo = _tao_lo([pe.name, thieu.name])
		_dinh(pe.name)
		_tien_ra(pe, tk_ba[1], 1230000)
		la("duyệt cả lô: %s" % (_duyet(lo)["ket_qua"]), len(_so_cai(pe.name)) > 0, True)
		pe.reload()
		la("đã ghi sổ", (pe.docstatus, pe.workflow_state), (1, dc.TT_DA_GHI_SO))
		_kiem_so_cai(po, pe, tk_ba[0], 1230000)
		la("đủ hai thư", len(_thu(pe.name)), 2)
		_chua_ghi(thieu.name)
		so = len(_so_cai(pe.name))
		la("duyệt lại không ghi thêm", (tg.thu_sau_duyet(pe.name).get("da_lam_roi"), len(_so_cai(pe.name))), (1, so))
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v1198 thư của phiếu trả trước: xem trước và gửi thử được khi chưa trả, không tính là đã gửi")
def _gui_thu():
	truoc = _dem_that()
	with _workflow(), _hop_thu():
		tk_ba = _ngan_hang_gia(cong_ty())
		po, pe = _phieu(tk_ba, 1750000)
		dung("xem trước nêu đơn mua", po.name in hs.gui_email_ncc(pe.name, gui_that=0)["html"])
		_dinh(pe.name)
		la("gửi thử", hs.gui_email_ncc(pe.name, email="thu@example.com", thu_nghiem=1)["thu_nghiem"], 1)
		la("một thư, không bản sao", len(_thu(pe.name)), 1)
		la("chưa tính đã gửi", (thu_tra_truoc.da_gui([pe.name]), hs.chi_tiet(pe.name)["ho_so"]["email_da_gui"]), ({}, 0))
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)
