# -*- coding: utf-8 -*-
"""v794 (#704, ca trả tiền trễ): đơn sỉ trả trước, khách trả tiền sau ngày làm dự kiến.

Anh Việt 12/12/2026 (issue #704, comment 7640425630): Bếp xếp thứ Năm 17/12,
giao thứ Sáu 18/12. Thứ Năm chờ tiền nên không cộng. Thứ Sáu đủ tiền thì bảng
báo "Bánh còn trong tủ" dù Bếp chưa làm, lại ẩn nút Đổi ngày làm. Ca đạt:
  1. trả tiền trễ trong ngày giao: không báo bánh đã sẵn; Bếp dời sang hôm nay
     thì đúng một dòng 30 vào số phải làm, ngày giao giữ nguyên;
  2. đơn vào số đúng lịch: mục giao ngày này chỉ nhắc kiểm tra, không cộng
     thêm; đơn giao xong, huỷ không hiện như việc cần làm;
  3. chưa đủ tiền, hay đã quá ngày giao: hiện cần xử lý, không tự cộng, không
     cho xếp lại ngày (máy chủ chặn).
Dữ liệu giả hết, không tên quán thật.
"""

import sys
import types
from unittest import mock

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

gia_lap()
_fr = sys.modules["frappe"]
if "frappe.rate_limiter" not in sys.modules:
	sys.modules["frappe.rate_limiter"] = types.ModuleType("frappe.rate_limiter")
	sys.modules["frappe.rate_limiter"].rate_limit = lambda **k: (lambda f: f)

from vagabond import banh_si as bs  # noqa: E402
from vagabond.khung.kiem_thu.thu_si_ngay_lam_786 import _So, _dong_y  # noqa: E402

THU_TU, THU_NAM, THU_SAU, THU_BAY = "2026-12-16", "2026-12-17", "2026-12-18", "2026-12-19"
CRO = "BAWC00001"


def _don(ma, hen=THU_SAU, lam=THU_NAM, tt="cho_giao", vao=None, sl=30, lich="da_chot"):
	return {"name": "SO-" + ma, "ma": ma, "khach": "Quán Giả " + ma, "lich": lich, "lich_nhan": "Đã chốt",
		"trang_thai": tt, "ngay_hen": hen, "ngay_lam": lam, "lam_da_xep": 1, "ngay_muon": hen, "ngay_xn": hen,
		"vao_bep": vao or "", "dong": [{"ma": CRO, "ten": "Croissant", "sl": sl, "anh": ""}]}


def _ma(ds):
	return [r["ma"] for r in ds]


# ------------------------------------------------------------ phần thuần

@ca("v794 ngày đủ tiền: cộng dồn phiếu theo ngày, bỏ phiếu huỷ, tính phiếu nháp; chưa đủ thì không có")
def _du_tien():
	p = [{"so_tien": 600000, "docstatus": 1, "ngay": THU_SAU}, {"so_tien": 400000, "docstatus": 1, "ngay": THU_TU},
		{"so_tien": 900000, "docstatus": 2, "ngay": "2026-12-15"}]
	la("hai lần trả, đủ ở lần sau (thứ Sáu)", bs.ngay_du_tien(1000000, p), bs.ngay_iso(THU_SAU))
	la("phiếu huỷ không tính", bs.ngay_du_tien(1000000, p[1:]), None)
	la("phiếu nháp tính (tiền đã về)", bs.ngay_du_tien(400000, [dict(p[1], docstatus=0)]), bs.ngay_iso(THU_TU))
	la("không phiếu", bs.ngay_du_tien(1000000, []), None)


@ca("v794 ngày vào số Bếp: công nợ từ ngày đặt; trả trước từ ngày đủ tiền, không sớm hơn ngày đặt; chưa đủ thì không có")
def _vao_bep():
	la("công nợ", bs.ngay_vao_bep(False, "2026-12-14 09:30:00", None), bs.ngay_iso("2026-12-14"))
	la("trả trước đủ thứ Sáu", bs.ngay_vao_bep(True, "2026-12-14 09:30:00", THU_SAU), bs.ngay_iso(THU_SAU))
	la("trả trước, ngày phiếu trước ngày đặt", bs.ngay_vao_bep(True, "2026-12-14 09:30:00", "2026-12-13"), bs.ngay_iso("2026-12-14"))
	la("trả trước chưa đủ", bs.ngay_vao_bep(True, "2026-12-14 09:30:00", None), None)


@ca("v794 nghiệm thu ca 1: trả tiền thứ Sáu (ngày giao), Bếp xếp thứ Năm: tờ thứ Sáu KHÔNG ở mục giao (bánh trong tủ), ở mục Ngày làm dự kiến đã qua, không cộng, còn đổi được")
def _ca1_bang():
	d = _don("BSI26120001", vao=THU_SAU)
	m = bs.nhom_bep([d], THU_SAU, THU_SAU)
	la("không báo bánh đã làm", m["giao_hom_nay"], [])
	la("ở mục ngày làm đã qua", _ma(m["qua_lam"]), ["BSI26120001"])
	la("lý do: vào số trễ", m["qua_lam"][0]["ly_do"], "vao_tre")
	la("còn đổi ngày làm được", m["qua_lam"][0]["doi_duoc"], 1)
	la("tách khỏi tổng phải làm", (m["tong"], m["da_chot"]), ([], []))
	# Trả tiền đúng thứ Năm (ngày làm): Bếp có thể đã lên mẻ từ sáng, vẫn nhắc kiểm tra.
	la("trả đúng ngày làm cũng nhắc", bs.nhom_bep([_don("Y", vao=THU_NAM)], THU_SAU, THU_SAU)["qua_lam"][0]["ly_do"], "vao_tre")
	# Giao thứ Bảy, trả thứ Sáu, làm thứ Năm: tờ thứ Sáu (hôm nay) hiện cần xử lý.
	la("giao sau hôm nay cũng hiện", _ma(bs.nhom_bep([_don("Z", hen=THU_BAY, vao=THU_SAU)], THU_SAU, THU_SAU)["qua_lam"]), ["Z"])


@ca("v794 nghiệm thu ca 1: Bếp dời ngày làm sang hôm nay (thứ Sáu): lưu ngày, ngày giao giữ nguyên; tờ thứ Sáu có đúng một dòng 30; giữ chỗ chỉ thứ Sáu, không hai lần")
def _ca1_doi():
	so = _So(lam=THU_NAM)
	so.chay(bs.xep_ngay_lam, "SO-SI", THU_SAU, them=(mock.patch.object(bs, "_hom_nay", lambda: THU_SAU),))
	la("ô ngày làm thứ Sáu", so.o["vgb_si_ngay_lam"], THU_SAU)
	la("ngày giao giữ nguyên", (so.o["delivery_date"], so.o["vgb_si_ngay_xn"]), (THU_SAU, THU_SAU))
	la("đo lại thứ Năm (nhả) và thứ Sáu", so.do, [[THU_NAM, THU_SAU]])
	m = bs.nhom_bep([_don("BSI26120001", lam=THU_SAU, vao=THU_SAU)], THU_SAU, THU_SAU)
	la("đúng một dòng 30", [(x["ma"], x["sl"]) for x in m["tong"]], [(CRO, 30.0)])
	la("hết ở mục cần xử lý, không ở mục giao", (m["qua_lam"], m["giao_hom_nay"]), ([], []))
	la("giữ chỗ chỉ thứ Sáu", bs.ngay_giu_si(THU_SAU, THU_SAU), [THU_SAU])


@ca("v794 ca 2: đơn vào số trước ngày làm (trả trước sớm, hay công nợ): thứ Sáu ở mục giao để kiểm tra, không cộng thêm; đơn giao xong, huỷ không hiện")
def _ca2():
	sach = [_don("A", vao="2026-12-15"), _don("B", tt="da_giao", vao="2026-12-15"), _don("C", tt="da_huy", vao="2026-12-15")]
	m = bs.nhom_bep(sach, THU_SAU, THU_SAU)
	la("chỉ đơn còn mở ở mục giao", _ma(m["giao_hom_nay"]), ["A"])
	la("không cần xử lý, không cộng", (m["qua_lam"], m["tong"], m["da_chot"], m["cho_xep"]), ([], [], [], []))
	la("thứ Năm (ngày làm) vẫn có 30 như cũ", bs.nhom_bep(sach, THU_NAM, THU_NAM)["tong"][0]["sl"], 30.0)


@ca("v794 ca 3: chưa đủ tiền mà ngày làm đã qua: hiện chờ tiền, không cộng, không cho đổi; quá ngày giao: hiện cho Sales, không cho đổi")
def _ca3_bang():
	m = bs.nhom_bep([_don("U", tt="cho_tt")], THU_SAU, THU_SAU)
	la("chờ tiền", [(r["ma"], r["ly_do"], r["doi_duoc"]) for r in m["qua_lam"]], [("U", "cho_tien", 0)])
	la("không tự cộng", (m["tong"], m["giao_hom_nay"]), ([], []))
	q = bs.nhom_bep([_don("Q", hen=THU_NAM, lam=THU_TU, vao=THU_TU)], THU_SAU, THU_SAU)["qua_lam"]
	la("quá ngày giao", [(r["ma"], r["ly_do"], r["doi_duoc"]) for r in q], [("Q", "qua_giao", 0)])


@ca("v794 ca 3 máy chủ: chưa đủ tiền, ngày làm đã qua thì xếp lại bị chặn (chờ tiền); quá ngày giao bị chặn; không ghi gì")
def _ca3_chan():
	so = _So(tt="cho_tt", lam=THU_NAM)
	nem("chờ tiền", lambda: so.chay(bs.xep_ngay_lam, "SO-SI", THU_SAU, them=(mock.patch.object(bs, "_hom_nay", lambda: THU_SAU),)), Exception)
	la("chờ tiền: không ghi", (so.o["vgb_si_ngay_lam"], so.do), (THU_NAM, []))
	so2 = _So(lam=THU_TU, giao=THU_NAM)
	nem("quá ngày giao", lambda: so2.chay(bs.xep_ngay_lam, "SO-SI", THU_SAU, them=(mock.patch.object(bs, "_hom_nay", lambda: THU_SAU),)), Exception)
	la("quá ngày giao: không ghi", (so2.o["vgb_si_ngay_lam"], so2.do), (THU_TU, []))
	# Đơn chưa đủ tiền mà ngày làm chưa tới: vẫn đổi được như v786.
	so3 = _So(tt="cho_tt", lam=THU_BAY, giao=THU_BAY)
	so3.chay(bs.xep_ngay_lam, "SO-SI", THU_SAU, them=(mock.patch.object(bs, "_hom_nay", lambda: THU_SAU),))
	la("chưa tới ngày làm: đổi được", so3.o["vgb_si_ngay_lam"], THU_SAU)


@ca("v794 cờ đổi ngày làm: đơn mở còn kịp giao thì được (kể cả ngày làm đã qua khi đủ tiền); đã giao, huỷ, quá ngày giao, chờ tiền mà ngày làm đã qua thì không")
def _doi_duoc():
	for nhan, d, mong in (("đủ tiền, ngày làm đã qua", _don("A"), True), ("ngày làm chưa tới, chờ tiền", _don("B", hen=THU_BAY, lam=THU_BAY, tt="cho_tt"), True),
			("chờ tiền, ngày làm đã qua", _don("C", tt="cho_tt"), False), ("quá ngày giao", _don("D", hen=THU_NAM), False),
			("đã giao", _don("E", tt="da_giao"), False), ("đã huỷ", _don("F", tt="da_huy"), False)):
		la(nhan, bs.doi_lam_duoc(d, THU_SAU), mong)


@ca("v794 tờ ngày khác hôm nay: không có mục cần xử lý; tờ ngày giao sau hôm nay vẫn hiện đơn ở mục giao (chỉ nhắc kiểm tra)")
def _ngay_khac():
	d = _don("Z", hen=THU_BAY, vao=THU_SAU)
	bay = bs.nhom_bep([d], THU_BAY, THU_SAU)
	la("thứ Bảy: không mục cần xử lý", bay["qua_lam"], [])
	la("thứ Bảy: mục giao", _ma(bay["giao_hom_nay"]), ["Z"])
	la("thứ Năm (đã qua): như cũ, không mục cần xử lý", bs.nhom_bep([d], THU_NAM, THU_SAU)["qua_lam"], [])
	la("không truyền hôm nay (gọi cũ): không mục cần xử lý", bs.nhom_bep([d], THU_SAU)["qua_lam"], [])


@ca("v794 đơn cho Bếp mang ngày vào số, không lọt tiền")
def _an():
	t = dict(_don("A", vao=THU_SAU), tong=1, con_lai=2, chua_vat=3, vat=4, trang_thai="cho_giao", nhan="Chờ giao", lich_nhan="Đã chốt", ghi_chu="")
	r = bs._an_cho_bep(t)
	la("vao_bep", r["vao_bep"], THU_SAU)
	dung("không tiền", not ({"tong", "con_lai", "chua_vat", "vat"} & set(r)))


@ca("v794 Kiểm bánh: người có quyền xếp ngày làm thì sua_lam=1; vai không có quyền thì 0 (màn ẩn nút Đổi ngày làm); đơn mang cờ doi_duoc")
def _sua_lam():
	d = _don("A", vao="2026-12-15")
	for vai, mong in ((("Manufacturing User",), 1), (("Website User",), 0)):
		with mock.patch.object(bs, "don_mo_si", lambda: ["SO-A"]), mock.patch.object(bs, "tom_tat", lambda n, khoa=False: dict(d, tong=1)), \
				mock.patch.object(bs, "_hom_nay", lambda: THU_SAU), mock.patch.object(bs, "_vai", lambda: set(vai)):
			m = bs.don_bep(THU_SAU)
		la(vai[0], m["sua_lam"], mong)
		la(vai[0] + ": cờ đổi được trên đơn", m["giao_hom_nay"][0]["doi_duoc"], 1)


@ca("v804 #758: ngày vào Bếp là mốc muộn hơn giữa chốt lịch và đủ tiền, không suy từ ngày hẹn")
def _moc_chot_lich():
	for nhan, tra, du, chot, mong in (
			("khách đã trả thứ Tư, chốt thứ Sáu", True, THU_TU, THU_SAU, THU_SAU),
			("chốt thứ Tư, tiền về thứ Sáu", True, THU_SAU, THU_TU, THU_SAU),
			("không đợi tiền, chốt thứ Sáu", False, None, THU_SAU, THU_SAU),
			("chưa đủ tiền", True, None, THU_SAU, None),
			("đơn cũ chưa lưu mốc chốt, giữ cách tính cũ", True, THU_TU, None, THU_TU)):
		n = bs.ngay_vao_bep(tra, "2026-12-15 09:00:00", du, chot)
		la(nhan, str(n) if n else None, mong)


def _tom_tat_thu(so, du_tien):
	"""Đọc đúng phép tom_tat, giá/phiếu giả; không đụng dữ liệu thực."""
	from vagabond import ung_truoc_don

	row = _fr._dict(name="SO-SI", vgb_si_ma="BSI26120001", vgb_si_tt=bs.PT_TRA_TRUOC, vgb_si_du_lieu="{}",
		creation="2026-12-15 09:00:00", docstatus=1, rounded_total=300000, grand_total=300000,
		net_total=300000, total_taxes_and_charges=0, customer="QUAN-GIA", customer_name="Quán Giả",
		transaction_date="2026-12-15", **so.o)
	phieu = [{"name": "PT-KIEM", "so_tien": 300000, "docstatus": 1, "posting_date": du_tien}] if du_tien else []

	def get_value(dt, name, fields, **kwargs):
		assert dt == "Sales Order" and name == "SO-SI"
		return _fr._dict({f: row.get(f) for f in fields})

	with mock.patch.object(_fr.db, "get_value", get_value), mock.patch.object(ung_truoc_don, "ds_phieu", lambda *a: phieu), \
			mock.patch.object(bs, "_hoa_don_cua", lambda *a: None), \
			mock.patch.object(bs, "_hang_don", lambda *a: [{"ma": CRO, "ten": "Croissant", "sl": 30, "anh": "", "gia": 10000}]):
		return bs.tom_tat("SO-SI")


@ca("v804 #758 từ khách tới Kiểm bánh: trả đủ thứ Tư, làm thứ Năm, thứ Sáu khách đồng ý; cần xử lý, không tính 30 vào số làm, Bếp xếp lại thì đúng 30")
def _khach_chot_tre():
	so = _So(giao=THU_TU)
	so.chay(bs.xep_lich, "SO-SI", THU_SAU, vai=("Sales User",), them=(mock.patch.object(bs, "_hom_nay", lambda: THU_TU),))
	so.chay(bs.xep_ngay_lam, "SO-SI", THU_NAM, them=(mock.patch.object(bs, "_hom_nay", lambda: THU_TU),))
	truoc = bs._an_cho_bep(_tom_tat_thu(so, THU_TU))
	m = bs.nhom_bep([truoc], THU_NAM, THU_NAM)
	la("thứ Năm: còn chờ khách, chưa cộng", (truoc["lich"], _ma(m["cho_xep"]), m["tong"]),
		("cho_khach", ["BSI26120001"], []))
	_dong_y(so, THU_SAU, THU_SAU)
	sau = bs._an_cho_bep(_tom_tat_thu(so, THU_TU))
	m = bs.nhom_bep([sau], THU_SAU, THU_SAU)
	la("chốt ngày giao đúng thứ Sáu, giữ nguyên ngày đã xếp", (sau["lich"], sau["ngay_hen"], sau["ngay_lam"], sau["vao_bep"]),
		("da_chot", THU_SAU, THU_NAM, THU_SAU))
	la("thứ Sáu: cần kiểm tra, được xếp lại, chưa cộng và không ở mục giao",
		([(d["ma"], d["ly_do"], d["doi_duoc"]) for d in m["qua_lam"]], m["tong"], m["giao_hom_nay"]),
		([("BSI26120001", "vao_tre", 1)], [], []))
	dung("Bếp không nhận giá riêng hoặc mốc chốt nội bộ", not ({"tong", "phieu", "vgb_si_ngay_chot_lich"} & set(sau))
		and all("gia" not in d for d in sau["dong"]))
	so.chay(bs.xep_ngay_lam, "SO-SI", THU_SAU, them=(mock.patch.object(bs, "_hom_nay", lambda: THU_SAU),))
	sau = bs._an_cho_bep(_tom_tat_thu(so, THU_TU))
	m = bs.nhom_bep([sau], THU_SAU, THU_SAU)
	la("sắp lại: đúng 30 cùng mã, không đổi lịch giao", (m["tong"][0]["sl"], _ma(m["da_chot"]), m["qua_lam"], sau["ngay_hen"]),
		(30.0, ["BSI26120001"], [], THU_SAU))


@ca("v804 #758 Sales chốt đúng ngày khách muốn: ghi mốc, lưu lại đúng lịch không ghi đè; lịch đang chờ không mang mốc của lần trước")
def _sales_chot_va_luu_lai():
	so = _So(giao=THU_SAU)
	so.o["vgb_si_ngay_xn"] = None
	so.chay(bs.xep_lich, "SO-SI", THU_SAU, vai=("Sales User",), them=(mock.patch.object(bs, "_hom_nay", lambda: THU_TU),))
	la("mốc chốt lần đầu", so.o.get("vgb_si_ngay_chot_lich"), THU_TU)
	so.chay(bs.xep_lich, "SO-SI", THU_SAU, vai=("Sales User",), them=(mock.patch.object(bs, "_hom_nay", lambda: THU_SAU),))
	la("lưu cùng lịch ngày giao không đổi mốc", so.o.get("vgb_si_ngay_chot_lich"), THU_TU)
	m = bs.nhom_bep([bs._an_cho_bep(_tom_tat_thu(so, THU_TU))], THU_SAU, THU_SAU)
	la("đúng mốc cũ vẫn chỉ ở nhóm giao", (m["qua_lam"], _ma(m["giao_hom_nay"])), ([], ["BSI26120001"]))
	so.chay(bs.xep_lich, "SO-SI", THU_BAY, vai=("Sales User",), them=(mock.patch.object(bs, "_hom_nay", lambda: THU_SAU),))
	la("đề xuất khác xoá mốc chốt cũ", (so.t()["lich"], so.o.get("vgb_si_ngay_chot_lich")), ("cho_khach", None))
