# -*- coding: utf-8 -*-
"""v1035 (anh Việt chọn 24/12/2026, "Ba việc, anh vẫn bấm duyệt"): máy làm thay ba việc.

1. Đính uỷ nhiệm chi vào hồ sơ giám đốc ĐÃ duyệt thì thử tự ghi nhận, cùng hàng rào
   v727. Giám đốc chưa duyệt thì tuyệt đối không thử.
2. Mỗi ngày một tin gộp cho giám đốc thay cho mỗi hồ sơ một tin.
3. Dòng đơn mua 0 đ điền giá lần mua trước, và những lúc KHÔNG được điền.

Dữ liệu trong ca là dữ liệu giả.
"""
import os
import subprocess
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()
import frappe  # noqa: E402

if not hasattr(frappe.utils, "get_url"):
	frappe.utils.get_url = lambda *a, **k: "https://vagabond.test"

from vagabond import gia_don_mua as gd  # noqa: E402
from vagabond import ho_so_tt as hs  # noqa: E402
from vagabond import kenh_zalo as kz  # noqa: E402
from vagabond import ra_app  # noqa: E402
from vagabond import tin_ho_so_tt as th  # noqa: E402
from vagabond import tra_tien_app as tt  # noqa: E402
from vagabond import tu_ghi_nhan_app as tg  # noqa: E402

GOI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@ca("v1035 đính uỷ nhiệm chi: chỉ hồ sơ Đã duyệt mới thử ghi nhận; chưa duyệt, đã trả, từ chối, huỷ thì không")
def _chi_da_duyet():
	for tt_hs in (hs.TT_CHO_FIN, hs.TT_CHO_GD, hs.TT_DA_TRA, "Tu choi", "Huy", None):
		with patch.object(frappe.db, "get_value", return_value=tt_hs), patch.object(tg, "_thu") as thu:
			la("%s: không thử" % tt_hs, (tg.thu_sau_dinh_unc("APP-GIA"), thu.call_count), (None, 0))
	with patch.object(frappe.db, "get_value", return_value=hs.TT_DA_DUYET), \
			patch.object(tg, "_xet", return_value="Chưa thấy dòng sao kê."), patch.object(hs, "_ghi_nhan_da_tra") as than, \
			patch.object(hs, "_ghi_vet") as vet, patch.object(frappe.db, "rollback"):
		kq = tg.thu_sau_dinh_unc("APP-GIA")
	la("thiếu điều kiện: không vào thân ghi sổ", (kq, than.call_count), ({"ok": 0, "vi_sao": "Chưa thấy dòng sao kê."}, 0))
	dung("vết nói đúng lúc thử", "khi đính uỷ nhiệm chi" in vet.call_args[0][1])


@ca("v1035 đính uỷ nhiệm chi: người khác vừa ghi nhận xong thì không ghi vết hay gửi thư lần hai")
def _da_lam_roi():
	with patch.object(frappe.db, "get_value", return_value=hs.TT_DA_DUYET), patch.object(tg, "_xet", return_value=""), \
			patch.object(hs, "_ghi_nhan_da_tra", return_value={"ok": 1, "da_lam_roi": 1, "but_toan": "PE-GIA"}), \
			patch.object(hs, "_ghi_vet") as vet, patch.object(frappe.db, "rollback") as lui:
		kq = tg.thu_sau_dinh_unc("APP-GIA")
	la("kết quả", (kq["ok"], kq["but_toan"], vet.call_count, lui.call_count), (1, "PE-GIA", 0, 0))


@ca("v1035 nút Đính uỷ nhiệm chi: tờ được LƯU trước rồi mới thử ghi nhận; kết quả thử đi kèm, không thử thì không có")
def _thu_tu():
	for tu in ({"ok": 1, "but_toan": "PE-GIA"}, {"ok": 0, "vi_sao": "Lý do"}, None):
		nhat = []
		with patch.object(hs, "_kiem"), patch.object(tt, "_vai", return_value=(set(), set(), set())), \
				patch.object(tt, "_kiem_ho_so"), patch.object(hs, "_tep_hop_le", return_value=["F1"]), \
				patch.object(tt, "ds_unc_tho", return_value=[]), patch.object(tt, "ds_unc", return_value={"tep": [1]}), \
				patch.object(frappe.db, "get_value", return_value=frappe._dict(file_name="a.pdf", file_size=10)), \
				patch.object(frappe.db, "set_value", side_effect=lambda dt, n, v, **k: nhat.append(dt), create=True), \
				patch.object(frappe.db, "commit", side_effect=lambda: nhat.append("commit")), \
				patch.object(hs, "_ghi_vet"), \
				patch.object(tg, "thu_sau_dinh_unc", side_effect=lambda n: nhat.append("thu") or tu):
			kq = tt.dinh_unc("APP-GIA", tep='["F1"]')
		la("thứ tự", nhat, ["Vagabond Ho So TT", "File", "commit", "thu"])
		la("trả về màn", kq, dict({"tep": [1]}, **({"tu_ghi_nhan": tu} if tu else {})))


def _hang(ma, muc, tien=1000000, cau="Lý do"):
	return {"ma": ma, "ten": "Công ty Giả " + ma, "tien": tien, "muc": muc, "ly": [] if muc == "Dat" else [{"cau": cau + " " + ma}]}


@ca("v1035 tin gộp: đếm đủ ba nhóm, đủ tiền, nêu hồ sơ phải xem trước, nhiều thì chỉ đếm; hết hồ sơ thì không tin")
def _tin_gop():
	la("không còn hồ sơ", th.ke_hoach_gop([], ["gd@vi-du.vn"], "2026-12-25"), None)
	rows = [_hang("D%d" % i, "Dat") for i in range(8)] + [_hang("V%d" % i, "Can xem", 2000000) for i in range(6)] + \
		[_hang("X1", "Bi chan", 5000000, "Sai tài khoản " + "rất dài " * 40)]
	k = th.ke_hoach_gop(rows, ["gd@vi-du.vn"], "2026-12-25")
	la("tiêu đề đếm cả ba nhóm", k["tieu_de"], "15 hồ sơ thanh toán chờ giám đốc duyệt")
	la("bốn dòng đầu", k["dong"][:4], ["Tổng: 25.000.000 đ", "Nên duyệt: 8 hồ sơ, 8.000.000 đ",
		"Cần xem: 6 hồ sơ, 12.000.000 đ", "Chưa nên duyệt: 1 hồ sơ, 5.000.000 đ"])
	neu = k["dong"][4:-1]
	dung("chưa nên duyệt nêu trước", "Giả X1" in neu[0])
	la("tối đa 5 hồ sơ rồi đếm phần còn lại", (len(neu), neu[-1]), (6, "và 2 hồ sơ nữa phải xem"))
	from vagabond.kenh_zalo import soan_tin
	tin = soan_tin(k["loai"], k["tieu_de"], k["dong"], link=k["link"])
	dung("mỗi dòng tin chỉ một gạch đầu dòng", "- - " not in tin and tin.count("\n- ") == len(k["dong"]))
	dung("lý do dài bị cắt", len(neu[0]) < 200 and neu[0].endswith("..."))
	la("link mở thẳng màn Rà", k["link"], "/ho-so-thanh-toan?ra=1")
	la("đúng người, đúng mã", (k["nguoi_giu"], k["ma_tin"], k["kiem"]), ([["gd@vi-du.vn"]], "bgd_hstt_cho_duyet", "hstt_con_cho_gd"))
	dung("khoá theo ngày", k["khoa"] != th.ke_hoach_gop(rows, [], "2026-12-26")["khoa"])
	la("cùng ngày cùng khoá, chạy lại không gửi hai lần", k["khoa"], th.ke_hoach_gop(rows[:1], [], "2026-12-25")["khoa"])


@ca("v1035 lịch 17:00: một lời gọi phát; rà hỏng vẫn báo đủ số hồ sơ; giám đốc duyệt hết trước lúc gửi thì bỏ tin")
def _lich():
	phat = []
	with patch.object(th, "_phat", side_effect=phat.append), patch.object(th, "_gd_ds", return_value=["gd@vi-du.vn"]), \
			patch.object(frappe.utils, "nowdate", return_value="2026-12-25", create=True):
		with patch.object(ra_app, "ra_het", return_value=[_hang("A", "Dat"), _hang("B", "Dat")]):
			th.tin_gop_giam_doc()
		with patch.object(ra_app, "ra_het", return_value=[]):
			th.tin_gop_giam_doc()
		la("hai lượt, một tin", [p["tieu_de"] for p in phat], ["2 hồ sơ thanh toán chờ giám đốc duyệt"])
		with patch.object(ra_app, "ra_het", side_effect=RuntimeError("hỏng")), \
				patch.object(frappe, "log_error", create=True) as loi, patch.object(frappe, "get_traceback", return_value="", create=True), \
				patch.object(frappe, "get_all", return_value=[frappe._dict(name="A", ten_ncc="Giả A", tong_tien=5),
					frappe._dict(name="B", ten_ncc="", tong_tien=7)]):
			th.tin_gop_giam_doc()
	dung("rà hỏng: có lỗi ghi lại, tin vẫn đi, không hồ sơ nào thành Nên duyệt",
		loi.call_count == 1 and phat[1]["tieu_de"].startswith("2 hồ sơ") and not any("Nên duyệt" in d for d in phat[1]["dong"]))
	for con in (None, "APP-GIA"):
		with patch.object(frappe.db, "exists", return_value=con):
			la("còn hồ sơ chờ: %s" % con, th.con_ho_so_cho_gd("cho-giam-doc"), bool(con))
	from vagabond import hooks
	la("lịch đăng ký đúng một lần", hooks.scheduler_events["cron"]["0 17 * * *"].count("vagabond.tin_ho_so_tt.tin_gop_giam_doc"), 1)
	dung("câu kiểm trỏ đúng hàm", kz.DIEU_KIEN["hstt_con_cho_gd"].endswith(".con_ho_so_cho_gd"))


@ca("v1035 giá đơn mua: chọn lần mua gần nhất cùng nhà cung cấp, không có mới lấy nhà khác")
def _chon_lan():
	def l(ncc, ngay, gia, luc="1"):
		return {"ncc": ncc, "ngay": ngay, "luc": luc, "hd": ncc + ngay, "gia": gia}
	ds = [l("A", "2026-10-01", 10), l("A", "2026-11-01", 11), l("B", "2026-12-01", 20), l("A", "2026-12-20", 0)]
	la("cùng nhà cung cấp trước", gd.chon_lan(ds, "A")["gia"], 11)
	la("nhà mới thì lấy gần nhất của nhà khác", gd.chon_lan(ds, "C")["gia"], 20)
	la("cùng ngày lấy tờ lập sau", gd.chon_lan([l("A", "2026-11-01", 5, "2"), l("A", "2026-11-01", 6, "1")], "A")["gia"], 5)
	la("chưa mua", gd.chon_lan([], "A"), None)


@ca("v1035 giá đơn mua: đổi về đơn vị của dòng; chưa mua, thiếu quy đổi, lệch từ 10 lần so bảng giá thì KHÔNG điền")
def _tinh():
	lan = {"gia": 20.0}
	la("một ký bằng 1000 gram", gd.tinh(lan, 21, 1000), (20000.0, ""))
	la("bảng giá trống vẫn điền", gd.tinh(lan, None, 1), (20.0, ""))
	for ten, k, chu in (("chưa mua", (None, 20, 1), "chưa từng mua"), ("thiếu quy đổi", (lan, 20, 0), "quy đổi"),
			("bảng giá gấp 10", (lan, 200, 1), "sai đơn vị"), ("bảng giá bằng một phần mười", (lan, 2, 1), "sai đơn vị")):
		gia, vi = gd.tinh(*k)
		dung("%s: không điền, nói lý do" % ten, gia is None and chu in vi)


class _Dong(frappe._dict):
	"""Như frappe._dict thật: gán thuộc tính là gán khoá."""

	def __setattr__(self, k, v):
		self[k] = v


class _Don(frappe._dict):
	def __init__(self, dong, truoc=None, **k):
		super().__init__(dict(dict(doctype="Purchase Order", docstatus=0, company="CTY", currency="VND", supplier="A"), **k),
			items=dong, flags=_Dong())
		self["_truoc"] = truoc

	def get_doc_before_save(self):
		return self["_truoc"]

	def add_comment(self, loai, chu):
		self.setdefault("vet", []).append(chu)


def _chay(don, mau=None, gia=25.5, khai=None, loi_dien=0):
	"""loi_dien: giá ERPNext lấy từ Bảng giá mua cho dòng chưa có ô giá bảng, sau before_validate."""
	tin = []
	lan = [{"ncc": "A", "ngay": "2026-12-01", "luc": "1", "hd": "HD-GIA", "gia": gia}]
	from vagabond import gia_mua
	with patch.object(frappe, "get_cached_value", side_effect=lambda dt, n, f: {"default_currency": "VND", "stock_uom": "Gram"}.get(f, "Bột giả"), create=True), \
			patch.object(frappe.db, "get_value", side_effect=lambda dt, *a, **k: "MAU" if mau is not None else None), \
			patch.object(frappe, "get_all", side_effect=lambda dt, **k: mau or []), \
			patch.object(gd, "_lan_mua", side_effect=lambda ma, cty: {m: lan for m in ma if m != "MOI"}) as doc_hd, \
			patch.object(gia_mua, "gia_kho", return_value=khai or {}), \
			patch.object(frappe, "msgprint", side_effect=lambda c, **k: tin.append(c), create=True):
		gd.dien_gia_trong(don)
		for r in don["items"]:
			if r.get("price_list_rate") is None and not r.rate:
				r.rate = loi_dien
		gd.ghi_vet(don)
		gd.ghi_vet(don)
	return tin, doc_hd.call_count


def _d(**k):
	return _Dong(dict(dict(item_code="BOT", item_name="Bột giả", qty=1, uom="Kg", conversion_factor=1000, rate=0, price_list_rate=0), **k))


@ca("v1035 đơn mua: dòng mới 0 đ được điền và ghi vết; giá người gõ, hàng tặng, dòng người lập để lại 0 thì giữ nguyên")
def _hook():
	dong = [_d(), _d(rate=9), _d(price_list_rate=9), _d(is_free_item=1), _d(item_code="MOI", item_name="Món mới"), _d(uom="Gram", conversion_factor=0)]
	don = _Don(dong)
	tin, _n = _chay(don)
	la("giá từng dòng", [r.rate for r in dong], [25500, 9, 0, 0, 0, 25.5])
	dung("nói rõ giá tạm, theo hoá đơn nào, món nào còn 0", len(tin) == 1 and "giá tạm" in tin[0] and "HD-GIA" in tin[0] and "25.500 đ mỗi Kg" in tin[0] and "Món mới: chưa từng mua" in tin[0])
	la("vết ghi đúng một lần", len(don.vet), 1)
	cu = _Don([_d(name="r1"), _d(name="r2", item_code="KHAC")])
	dong = [_d(name="r1"), _d(name="r2"), _d(name="r3")]
	_chay(_Don(dong, truoc=cu))
	la("dòng cũ người lập để 0: giữ 0; dòng đổi món, dòng thêm: điền", [r.rate for r in dong], [0, 25500, 25500])


@ca("v1056 (Codex #1032) đơn soạn từ báo giá: giá 0 đ người soạn đã xem thì giữ 0; ô Giá đã gồm VAT của đơn quyết việc điền giá")
def _gia_da_xem():
	don = _Don([_d()])
	don.flags["vgb_gia_da_xem"] = 1
	la("giữ 0, không nhắc", (_chay(don), don["items"][0].rate), (([], 0), 0))
	gom = [_d(included_in_print_rate=1)]
	for ten, k, mau, mong in (("chọn đã gồm VAT, bảng thuế còn trống", {"vgb_thue_chon": "10%", "vgb_thue_gom": 1}, None, 0),
			("chọn chưa gồm VAT, mẫu mặc định lại gồm", {"vgb_thue_chon": "10%", "vgb_thue_gom": 0}, gom, 25500)):
		don = _Don([_d()], **k)
		_chay(don, mau)
		la(ten, don["items"][0].rate, mong)


@ca("v1035 (Codex #1008) đơn mua dùng thuế đã gồm trong giá: không điền giá trước thuế vào, nhắc người lập; thuế cộng ngoài thì điền")
def _gom_thue():
	co, khong = [_d(included_in_print_rate=0), _d(included_in_print_rate=1)], [_d(included_in_print_rate=0)]
	for ten, k, mau in (("dòng thuế trên đơn", {"taxes": co}, None), ("bảng thuế trống, lấy từ mẫu", {}, co),
			("mẫu ghi trên đơn", {"taxes_and_charges": "MAU"}, co)):
		don = _Don([_d()], **k)
		tin, n = _chay(don, mau)
		la("%s: để 0, không đọc hoá đơn" % ten, (don["items"][0].rate, n), (0, 0))
		dung("%s: nói lý do" % ten, "đã gồm trong giá" in tin[0] and "giá tạm" not in tin[0])
	for ten, k, mau in (("dòng thuế cộng ngoài", {"taxes": khong}, co), ("mẫu cộng ngoài", {}, khong)):
		don = _Don([_d()], **k)
		_chay(don, mau)
		la("%s: điền" % ten, don["items"][0].rate, 25500)


@ca("v1035 (bench #1008) ERPNext tự lấy Bảng giá mua sau hook: không đưa lại giá vừa từ chối; đã có giá thì không nhắc còn 0")
def _loi_dien_sau():
	d = _d(price_list_rate=None)
	tin, _n = _chay(_Don([d], taxes=[_d(included_in_print_rate=1)]), loi_dien=42000)
	la("thuế đã gồm trong giá: vẫn 0, có nhắc", (d.rate, "đã gồm trong giá" in tin[0]), (0, True))
	d = _d(price_list_rate=None)
	tin, _n = _chay(_Don([d]), khai={"BOT": {"gia": 25500}}, loi_dien=25500000)
	la("bảng giá lệch 1000 lần: vẫn 0, có nhắc", (d.rate, "sai đơn vị" in tin[0]), (0, True))
	d = _d(price_list_rate=None, item_code="MOI", item_name="Món mới")
	tin, _n = _chay(_Don([d]), loi_dien=30000)
	la("chưa từng mua mà Bảng giá mua có giá: ERPNext lấy giá đó, không nhắc", (d.rate, tin), (30000, []))
	d = _d(price_list_rate=None, item_code="MOI", item_name="Món mới")
	tin, _n = _chay(_Don([d]))
	la("chưa từng mua, bảng giá cũng trống: có nhắc", (d.rate, "chưa từng mua" in tin[0]), (0, True))


@ca("v1035 đơn mua KHÔNG đụng: đơn đã xác nhận, đơn ngoại tệ, đơn gia công; đơn đủ giá thì không đọc hoá đơn")
def _khong_dung():
	for ten, k in (("đã xác nhận", dict(docstatus=1)), ("ngoại tệ", dict(currency="USD")), ("gia công", dict(is_subcontracted=1))):
		don = _Don([_d()], **k)
		tin, n = _chay(don)
		la("%s: nguyên 0, không tin" % ten, (don["items"][0].rate, tin, n), (0, [], 0))
	la("đủ giá", _chay(_Don([_d(rate=5)])), ([], 0))


@ca("v1035 màn Hồ sơ thanh toán: đính uỷ nhiệm chi báo đúng kết quả, link ?ra=1 mở màn Rà (hanh_vi/may_lam_thay_1035.js)")
def _man():
	r = subprocess.run(["node", os.path.join(GOI, "khung", "kiem_thu", "hanh_vi", "may_lam_thay_1035.js")],
		capture_output=True, text=True, timeout=120)
	dung("bộ hành vi chạy đạt:\n" + (r.stdout + r.stderr)[-2500:], r.returncode == 0)
