# -*- coding: utf-8 -*-
"""v762 Màn Quảng cáo Meta: khung giờ, chiến dịch, gợi ý và nút Áp dụng ngân sách
(quang_cao_meta_gio, 80-chi-phi-meta.js).

Anh Việt duyệt 09/12/2026, chọn B "Có nút Áp dụng". Ca chốt các bẫy: Meta trả
nhiều loại lượt mua chồng nhau (không được cộng), giờ sai dạng, chiến dịch đặt
ngân sách ở nhóm quảng cáo (không có nút), đổi quá 20%, bấm hai lần trong 24 giờ,
người khác vừa đổi trong Ads Manager, Meta nhận mà đọc lại không khớp, nhật ký
phải ghi chắc trước khi nhả khoá. Dữ liệu là dữ liệu giả cùng dạng.
"""

import json
import os
import re
import subprocess
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import quang_cao_meta_gio as X  # noqa: E402

TK = "act_100000762"


def _act(tin=0, mua=0, dt=0, kieu=("omni_purchase", "purchase", "offsite_conversion.fb_pixel_purchase")):
	a = [{"action_type": X.TIN, "value": str(tin)}] + [{"action_type": k, "value": str(mua)} for k in kieu]
	v = [{"action_type": k, "value": str(dt)} for k in kieu]
	return a, v


@ca("v762 QC Meta: lượt mua lấy MỘT loại (omni trước), không cộng ba loại chồng nhau; tin nhắn, doanh thu đúng")
def _rut():
	a, v = _act(tin=7, mua=3, dt=900000)
	la("ba loại cùng có", X.rut_ket_qua(a, v), {"tin": 7, "don": 3, "doanh_thu": 900000})
	a, v = _act(tin=0, mua=2, dt=500000, kieu=("offsite_conversion.fb_pixel_purchase",))
	la("chỉ có pixel", X.rut_ket_qua(a, v), {"tin": 0, "don": 2, "doanh_thu": 500000})
	la("rỗng", X.rut_ket_qua(None, None), {"tin": 0, "don": 0, "doanh_thu": 0})
	la("giá trị sai dạng là 0", X.rut_ket_qua([{"action_type": X.TIN, "value": "abc"}]), {"tin": 0, "don": 0, "doanh_thu": 0})


@ca("v762 QC Meta: 24 giờ đủ, giờ thiếu là 0, nhãn giờ sai dạng bị bỏ, cộng dồn nhiều dòng cùng giờ")
def _gio():
	la("15h", X.gio_tu_nhan("15:00:00 - 15:59:59"), 15)
	la("0h", X.gio_tu_nhan("00:00:00 - 00:59:59"), 0)
	la("sai dạng", (X.gio_tu_nhan("xx"), X.gio_tu_nhan("25:00:00"), X.gio_tu_nhan(None)), (None, None, None))
	a, v = _act(tin=2, mua=1)
	g = X.gop_gio([
		{"hourly_stats_aggregated_by_advertiser_time_zone": "09:00:00 - 09:59:59", "spend": "100000", "actions": a, "action_values": v},
		{"hourly_stats_aggregated_by_advertiser_time_zone": "09:00:00 - 09:59:59", "spend": "50000.4", "actions": a},
		{"hourly_stats_aggregated_by_advertiser_time_zone": "rác", "spend": "999999"},
	])
	la("24 giờ", len(g), 24)
	la("cộng dồn 9h", g[9], {"gio": 9, "tien": 150000, "tin": 4, "tien_tin": 150000})
	la("giờ rác không cộng vào đâu", sum(x["tien"] for x in g), 150000)
	la("giờ không có là 0", g[3], {"gio": 3, "tien": 0, "tin": 0, "tien_tin": 0})
	dung("không có số đơn theo giờ (Meta không trả)", all("don" not in x for x in g))


def _dong_gio(gio, cd, tien, tin=0, mua=0):
	a, v = _act(tin=tin, mua=mua)
	return {"hourly_stats_aggregated_by_advertiser_time_zone": "%02d:00:00 - %02d:59:59" % (gio, gio),
		"campaign_id": cd, "spend": str(tien), "actions": a, "action_values": v}


@ca("v762 QC Meta khung giờ (Codex #698 vòng 2): Meta không trả đơn web theo giờ; giờ chỉ có chiến dịch web không bị coi là tốn tiền, so theo tin của chiến dịch ra tin")
def _gio_khong_don():
	# Chiến dịch 21 ra tin (sáng, chiều); chiến dịch 22 chạy chuyển đổi web, tiêu nhiều lúc đêm, giờ Meta không trả lượt mua.
	dong = [_dong_gio(10, "21", 600000, tin=20), _dong_gio(16, "21", 400000, tin=20), _dong_gio(1, "22", 900000)]
	g = X.gop_gio(dong)
	la("tiền chiến dịch ra tin", (g[1]["tien"], g[1]["tien_tin"], g[16]["tien_tin"]), (900000, 0, 400000))
	k = {(x["dau"], x["cuoi"]): x for x in X.gop_khung(g)}
	la("khung đêm chỉ có chiến dịch web: Theo dõi, không Tốn tiền", k[(0, 6)]["loai"], "theo")
	la("khung chiều rẻ hơn mức chung", k[(15, 18)]["loai"], "tot")
	la("phần trăm vẫn theo tổng tiền", k[(0, 6)]["phan_tram"], 47)
	gy = X.goi_y(list(k.values()), [], 14)
	dung("không gợi ý bớt tiền khung đêm", not [x for x in gy if x["ma"] == "khung:0-6"])
	dung("gợi ý dồn tiền khung chiều theo tin", [x for x in gy if x["ma"] == "khung:15-18" and "tin" in x["ly_do"]])
	# Cả khoảng không có tin nhắn nào: không đủ để xếp khung, mọi khung Theo dõi.
	k2 = X.gop_khung(X.gop_gio([_dong_gio(1, "22", 900000, mua=3), _dong_gio(10, "22", 100000, mua=1)]))
	la("không tin nào: mọi khung Theo dõi", {x["loai"] for x in k2}, {"theo"})
	la("không tin nào: không gợi ý khung", X.goi_y(k2, [], 14), [])
	# Chiến dịch tin nhắn tiêu nhiều lúc đêm mà không ra tin thì vẫn là Tốn tiền.
	k3 = {(x["dau"], x["cuoi"]): x for x in X.gop_khung(X.gop_gio(dong + [_dong_gio(2, "21", 300000)]))}
	la("chiến dịch tin nhắn tiêu đêm không ra tin: Tốn tiền", k3[(0, 6)]["loai"], "ton")


@ca("v762 QC Meta: xếp loại so với giá chung: rẻ hơn 20% tốt, đắt hơn 50% tốn, tiêu nhiều không ra là tốn, tiêu ít chưa ra là theo dõi")
def _xep():
	la("rẻ 20%", X.xep_loai(80, 1, 100, 1000), "tot")
	la("rẻ 19%", X.xep_loai(81, 1, 100, 1000), "theo")
	la("đắt 50%", X.xep_loai(150, 1, 100, 1000), "ton")
	la("đắt 49%", X.xep_loai(149, 1, 100, 1000), "theo")
	la("tiêu 5% không ra", X.xep_loai(50, 0, 100, 1000), "ton")
	la("tiêu 4% không ra", X.xep_loai(40, 0, 100, 1000), "theo")
	la("không tiêu", X.xep_loai(0, 0, 100, 1000), "theo")
	la("dưới 5 đơn thì so theo tin", (X.chi_so(4), X.chi_so(5), X.chi_so(None)), ("tin", "don", "tin"))


def _gio24(ds):
	"""(giờ, tiền, tin): mọi tiền là của chiến dịch ra tin."""
	g = X.gio_rong()
	for i, tien, tin in ds:
		g[i] = {"gio": i, "tien": tien, "tin": tin, "tien_tin": tien}
	return g


@ca("v762 QC Meta: bảy khung giờ cộng đúng, phần trăm tiền, khung đêm tốn tiền, khung chiều tốt")
def _khung():
	g = _gio24([(1, 300000, 1), (16, 400000, 20), (17, 300000, 15), (10, 1000000, 15)])
	k = X.gop_khung(g)
	la("bảy khung", [(x["dau"], x["cuoi"]) for x in k], list(X.KHUNG))
	d = {(x["dau"], x["cuoi"]): x for x in k}
	la("khung 15-18", (d[(15, 18)]["tien"], d[(15, 18)]["tin"], d[(15, 18)]["phan_tram"]), (700000, 35, 35))
	la("khung đêm", d[(0, 6)]["loai"], "ton")
	la("khung chiều", d[(15, 18)]["loai"], "tot")
	la("khung không tiêu", d[(21, 24)]["loai"], "theo")
	la("tổng phần trăm", sum(x["phan_tram"] for x in k), 100)


def _cds():
	a1, v1 = _act(tin=50, mua=20, dt=20000000)
	a2, v2 = _act(tin=10, mua=1, dt=900000)
	a3, v3 = _act(tin=5, mua=0)
	a4, v4 = _act(tin=30, mua=9, dt=8000000)
	ins = [
		{"campaign_id": "11", "campaign_name": "Bánh tiệc", "spend": "4000000", "actions": a1, "action_values": v1, "clicks": "900"},
		{"campaign_id": "12", "campaign_name": "Bánh mùa", "spend": "3000000", "actions": a2, "action_values": v2, "clicks": "1200"},
		{"campaign_id": "13", "campaign_name": "Nhóm tự đặt", "spend": "2000000", "actions": a3, "action_values": v3, "clicks": "300"},
		{"campaign_id": "14", "campaign_name": "Nhận biết", "spend": "500000", "objective": "OUTCOME_AWARENESS", "clicks": "5"},
		{"campaign_id": "15", "campaign_name": "Voucher", "spend": "3000000", "actions": a4, "action_values": v4, "clicks": "700"},
	]
	cd = [
		{"id": "11", "daily_budget": "300000", "effective_status": "ACTIVE"},
		{"id": "12", "daily_budget": "250000", "effective_status": "ACTIVE"},
		{"id": "13", "effective_status": "ACTIVE"},
		{"id": "14", "daily_budget": "50000", "effective_status": "ACTIVE"},
		{"id": "15", "daily_budget": "200000", "effective_status": "PAUSED"},
	]
	ds = X.doc_chien_dich(ins, cd)
	for c in ds:
		c["tai_khoan"] = TK
	return X.xep_loai_cd(ds)


@ca("v762 QC Meta: chiến dịch ghép ngân sách ngày, ngân sách ở nhóm là None, đã dừng, nhận biết xám; xếp theo tiền giảm dần")
def _cd():
	ds = {c["ma"]: c for c in _cds()}
	la("thứ tự", [c["ma"] for c in _cds()], ["11", "12", "15", "13", "14"])
	la("ngân sách ngày", ds["11"]["ngan_sach_ngay"], 300000)
	la("ngân sách ở nhóm", ds["13"]["ngan_sach_ngay"], None)
	la("đã dừng", ds["15"]["dang_chay"], 0)
	la("loại", {k: v["loai"] for k, v in ds.items()}, {"11": "tot", "12": "ton", "13": "ton", "14": "xam", "15": "tot"})
	la("lượt bấm", ds["12"]["bam"], 1200)


@ca("v762 QC Meta: gợi ý tối đa 3, tăng chiến dịch tốt đang chạy có ngân sách, giảm chiến dịch tốn; số mới qua được chặn 20%")
def _goi_y():
	cds = _cds()
	k = X.gop_khung(_gio24([(1, 300000, 1), (16, 400000, 40), (10, 1000000, 30)]))
	g = X.goi_y(k, cds, 14)
	la("tối đa 3", len(g), 3)
	la("thứ tự", [x["ma"] for x in g], ["tang:11", "giam:12", "khung:0-6"])
	h = g[0]["hanh_dong"]
	la("tăng 20%", (h["cu"], h["moi"], h["tai_khoan"], h["chien_dich"]), (300000, 360000, TK, "11"))
	la("giảm 20%", (g[1]["hanh_dong"]["cu"], g[1]["hanh_dong"]["moi"]), (250000, 200000))
	la("số mới qua chặn", [X.kiem_muc_doi(x["hanh_dong"]["cu"], x["hanh_dong"]["moi"]) for x in g[:2]], ["", ""])
	la("khung giờ không có nút", g[2]["hanh_dong"], None)
	dung("lý do có số thật", "20 đơn" in g[0]["ly_do"] and "14 ngày" in g[0]["ly_do"])
	# Chiến dịch tốn nhất đặt ngân sách ở nhóm quảng cáo thì chỉ gợi ý xem lại, không có nút.
	for c in cds:
		if c["ma"] == "12":
			c["loai"] = "theo"
	g = X.goi_y(k, cds, 14)
	la("xem lại khi ngân sách ở nhóm", (g[1]["ma"], g[1]["hanh_dong"]), ("xem:13", None))
	la("ngân sách lẻ: số làm tròn vẫn qua chặn", X.kiem_muc_doi(12345, X.lam_tron(12345 * 1.2)), "")
	la("không có gì để gợi ý", X.goi_y([], [], 14), [])
	# Chiến dịch tốt nhưng đã dừng (15) thì không gợi ý tăng ngân sách.
	for c in cds:
		if c["ma"] == "11":
			c["loai"] = "theo"
	dung("không tăng chiến dịch đã dừng", not [x for x in X.goi_y(k, cds, 14) if x["ma"].startswith("tang:")])


@ca("v762 QC Meta: chặn mức đổi: tối đa 20% (cho lệch 1.000đ làm tròn), không cho số âm, số lẻ, bằng số cũ, ngân sách ở nhóm")
def _muc():
	la("tăng 20%", X.kiem_muc_doi(300000, 360000), "")
	la("giảm 20%", X.kiem_muc_doi(300000, 240000), "")
	la("làm tròn", X.kiem_muc_doi(255000, 306000 + 1000), "")
	dung("21%", X.kiem_muc_doi(300000, 363001) != "")
	dung("giảm 30%", X.kiem_muc_doi(300000, 210000) != "")
	dung("bằng nhau", X.kiem_muc_doi(300000, 300000) != "")
	dung("số âm", X.kiem_muc_doi(300000, -1) != "")
	dung("số lẻ", X.kiem_muc_doi(300000, 300000.5) != "")
	dung("chưa có ngân sách", "nhóm" in X.kiem_muc_doi(0, 100000) or "cấp chiến dịch" in X.kiem_muc_doi(0, 100000))


class _Loi(Exception):
	pass


def _ap(roles=("Marketing",), ma="MA-SUA-GIA", khoa=1, vua_doi=False, hien=None, dat_loi=None, doc_lai=360000,
		cu=300000, moi=360000, dat_loai=None):
	"""Chạy ap_dung với Frappe giả, ghi vết từng bước theo thứ tự."""
	vet = []
	db = X.frappe.db

	def sql(q, v=None, *a, **k):
		vet.append(("sql", q.split("(")[0].strip()))
		return [[khoa]] if "get_lock" in q else []
	lan = {"n": 0}

	def doc(cd, m, p):
		lan["n"] += 1
		vet.append(("doc", cd))
		if lan["n"] == 1:
			return hien if hien is not None else {"daily_budget": "300000", "account_id": TK[4:], "name": "Bánh tiệc"}
		return {"daily_budget": str(doc_lai), "account_id": TK[4:]}

	def dat(cd, m, mk, p):
		vet.append(("dat", cd, m))
		if dat_loi:
			raise X.Q.LoiMeta(dat_loai or X.Q.LOI_TU_CHOI, dat_loi)

	def ghi(**gt):
		vet.append(("nk", gt.get("ket_qua"), gt.get("ngan_sach_doc_lai")))
		return "NK-1"

	def throw(m, *a, **k):
		raise _Loi(m)
	ra = None
	with um.patch.object(X.frappe, "get_roles", lambda *a: list(roles)), \
			um.patch.object(X.frappe, "throw", throw), \
			um.patch.object(X.frappe, "PermissionError", _Loi, create=True), \
			um.patch.object(X, "_ma_sua", lambda: ma), \
			um.patch.object(X, "_tai_khoan", lambda tk: [TK]), \
			um.patch.object(X.Q, "_phien_ban", lambda: "v23.0"), \
			um.patch.object(X, "_doc_ngan_sach", doc), um.patch.object(X, "_dat_ngan_sach", dat), \
			um.patch.object(X, "_ghi_nk", ghi), \
			um.patch.object(db, "sql", sql), \
			um.patch.object(db, "exists", vua_doi if callable(vua_doi) else (lambda *a, **k: vua_doi)), \
			um.patch.object(db, "commit", lambda: vet.append(("commit",))), \
			um.patch.object(X.frappe, "cache", lambda: um.Mock()):
		try:
			ra = X.ap_dung(TK, "11", cu, moi, "tang:11")
		except _Loi as e:
			ra = ("lỗi", str(e))
	return ra, vet


@ca("v762 QC Meta Áp dụng: thành công đọc trước, đặt đúng số, đọc lại, ghi nhật ký và commit TRƯỚC khi nhả khoá")
def _ap_ok():
	ra, vet = _ap()
	la("kết quả", (ra["ok"], ra["doc_lai"]), (1, 360000))
	la("thứ tự", [v[0] for v in vet], ["sql", "doc", "dat", "doc", "nk", "commit", "sql"])
	la("đặt đúng số", vet[2], ("dat", "11", 360000))
	la("nhật ký thành công", vet[4][1:], ("Thành công", 360000))
	dung("nhả khoá cuối cùng", "release_lock" in vet[-1][1])


@ca("v762 QC Meta Áp dụng: thiếu quyền, thiếu mã sửa, quá 20%, có người đang đổi, vừa đổi trong 24 giờ thì dừng và không gọi Meta")
def _ap_chan():
	for nhan, k, chu in (
			("thiếu quyền", dict(roles=("Sales User",)), "quyền"),
			("thiếu mã sửa", dict(ma=""), "mã sửa"),
			("quá 20%", dict(moi=400000), "20%"),
			("đang có người đổi", dict(khoa=0), "Đang có người"),
			("vừa đổi trong 24 giờ", dict(vua_doi=True), "24 giờ")):
		ra, vet = _ap(**k)
		dung(nhan + ": báo đúng lý do", isinstance(ra, tuple) and chu in ra[1])
		la(nhan + ": không gọi Meta", [v for v in vet if v[0] in ("doc", "dat")], [])
	ra, vet = _ap(vua_doi=True)
	dung("bị chặn vẫn nhả khoá", "release_lock" in vet[-1][1])


def _nk_gan(ket_qua):
	"""db.exists giả: trong 24 giờ có MỘT nhật ký Áp dụng với ket_qua cho trước; trả đúng như bộ lọc thật."""
	def exists(dt, f, *a, **k):
		kq = f.get("ket_qua")
		khop = ket_qua in kq[1] if isinstance(kq, (list, tuple)) and kq and kq[0] == "in" else kq == ket_qua
		return f.get("loai") == "Áp dụng" and khop
	return exists


@ca("v762 QC Meta Áp dụng (Codex #698 vòng 2): lần trước Chưa khớp (Meta có thể đã đổi) vẫn chặn 24 giờ; lần trước Lỗi thì cho bấm lại")
def _ap_chua_khop_chan():
	ra, vet = _ap(vua_doi=_nk_gan("Chưa khớp"))
	dung("Chưa khớp: bị chặn 24 giờ", isinstance(ra, tuple) and "24 giờ" in ra[1])
	la("Chưa khớp: không gọi Meta", [v for v in vet if v[0] in ("doc", "dat")], [])
	ra, vet = _ap(vua_doi=_nk_gan("Thành công"))
	dung("Thành công: bị chặn 24 giờ", isinstance(ra, tuple) and "24 giờ" in ra[1])
	ra, vet = _ap(vua_doi=_nk_gan("Lỗi"))
	la("Lỗi: được đổi lại", (ra["ok"], [v[0] for v in vet if v[0] == "dat"]), (1, ["dat"]))


@ca("v762 QC Meta Áp dụng (Codex #698 vòng 2): lỗi mạng hay máy chủ Meta lúc gửi thì ghi Chưa khớp (vẫn chờ 24 giờ), Meta từ chối rõ thì ghi Lỗi")
def _ap_loi_mang():
	for loai in (X.Q.LOI_MANG, X.Q.LOI_MAY_CHU):
		ra, vet = _ap(dat_loi="hết giờ", dat_loai=loai)
		la(loai + ": ghi Chưa khớp", [v[1] for v in vet if v[0] == "nk"], ["Chưa khớp"])
		dung(loai + ": báo không chắc, kiểm Ads Manager", isinstance(ra, tuple) and "Không chắc" in ra[1] and "Ads Manager" in ra[1])
		la(loai + ": commit trước khi nhả khoá", [v[0] for v in vet][-2:], ["commit", "sql"])
	ra, vet = _ap(dat_loi="ngân sách quá thấp", dat_loai=X.Q.LOI_TU_CHOI)
	la("từ chối: ghi Lỗi", [v[1] for v in vet if v[0] == "nk"], ["Lỗi"])


@ca("v762 QC Meta Áp dụng: Meta đang khác số trên màn, hay chiến dịch thuộc tài khoản khác thì dừng, không đặt số mới")
def _ap_lech():
	ra, vet = _ap(hien={"daily_budget": "320000", "account_id": TK[4:]})
	dung("báo có người vừa đổi", isinstance(ra, tuple) and "Ads Manager" in ra[1])
	la("không đặt", [v for v in vet if v[0] == "dat"], [])
	ra, vet = _ap(hien={"daily_budget": "300000", "account_id": "999"})
	dung("báo khác tài khoản", isinstance(ra, tuple) and "không thuộc" in ra[1])
	la("không đặt", [v for v in vet if v[0] == "dat"], [])


@ca("v762 QC Meta Áp dụng: Meta từ chối thì ghi nhật ký Lỗi chắc rồi mới báo; Meta nhận mà đọc lại khác thì Chưa khớp")
def _ap_loi():
	ra, vet = _ap(dat_loi="ngân sách quá thấp")
	dung("báo lỗi Meta", isinstance(ra, tuple) and "Meta chưa nhận" in ra[1])
	la("nhật ký lỗi rồi commit", [v[0] for v in vet if v[0] in ("nk", "commit")], ["nk", "commit"])
	la("ghi Lỗi", [v[1] for v in vet if v[0] == "nk"], ["Lỗi"])
	ra, vet = _ap(doc_lai=300000)
	la("chưa khớp", (ra["ok"], [v[1] for v in vet if v[0] == "nk"]), (0, ["Chưa khớp"]))
	dung("nói rõ phải kiểm lại", "Ads Manager" in ra["loi_nhan"])


@ca("v762 QC Meta: Đã chỉnh và Bỏ qua cần quyền, chỉ nhận hai lựa chọn")
def _danh_dau():
	ghi = []

	def throw(m, *a, **k):
		raise _Loi(m)
	with um.patch.object(X.frappe, "throw", throw), um.patch.object(X.frappe, "PermissionError", _Loi, create=True), \
			um.patch.object(X, "_ghi_nk", lambda **k: ghi.append(k) or "NK-2"):
		with um.patch.object(X.frappe, "get_roles", lambda *a: ["Marketing"]):
			la("đã chỉnh", X.danh_dau("khung:0-6", "Đã chỉnh", "Bớt tiền khung 0h-6h")["ok"], 1)
			try:
				X.danh_dau("khung:0-6", "Xoá")
				dung("lựa chọn lạ bị chặn", False)
			except _Loi:
				pass
		with um.patch.object(X.frappe, "get_roles", lambda *a: ["Sales User"]):
			try:
				X.danh_dau("khung:0-6", "Bỏ qua")
				dung("thiếu quyền bị chặn", False)
			except _Loi:
				pass
	la("chỉ ghi một lần", [(k["loai"], k["ma_goi_y"]) for k in ghi], [("Đã chỉnh", "khung:0-6")])


@ca("v762 QC Meta: tin Zalo sáng thứ Hai có tên tài khoản và từng gợi ý; không có gợi ý thì không gửi")
def _tin():
	g = [{"tieu_de": "Tăng ngân sách A", "ly_do": "Lý do 1"}]
	la("tin", X.soan_tin_tuan("Công ty", g), ["Công ty: 1 gợi ý", "- Tăng ngân sách A. Lý do 1"])
	la("rỗng", X.soan_tin_tuan("Công ty", []), [])


@ca("v762 QC Meta: ô mã sửa là mật khẩu, đứng sau công tắc gửi đơn quầy; lịch thứ Hai, mã tin Zalo có ở cả máy chủ và màn Cài đặt")
def _dang_ky():
	o = X.TRUONG_MOI["Vagabond Settings"]
	la("ô mã sửa", (o[1]["fieldname"], o[1]["fieldtype"]), ("meta_ads_ma_sua", "Password"))
	la("neo", o[0]["insert_after"], "meta_don_that_quay")
	import sys
	if not hasattr(sys.modules["frappe"].utils, "get_url"):
		sys.modules["frappe"].utils.get_url = lambda *a, **k: "https://vagabond.test"
	from vagabond import hooks, kenh_zalo
	dung("lịch thứ Hai", "vagabond.quang_cao_meta_gio.gui_goi_y_tuan" in hooks.scheduler_events["cron"]["17 8 * * 1"])
	dung("mã tin", X.MA_TIN_TUAN in kenh_zalo.TIN)
	goc = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
	js = open(os.path.join(goc, "public", "js", "cai_dat_loi_chung.js"), encoding="utf-8").read()
	dung("màn Cài đặt có nhãn mã tin", "mkt_meta_goi_y:" in js)


def _node(vao):
	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "qc_meta_762.js")
	r = subprocess.run(["node", tep], input=json.dumps(vao, ensure_ascii=False), capture_output=True, text=True, timeout=60)
	if r.returncode:
		raise AssertionError(r.stderr[-800:])
	return json.loads(r.stdout)


def _du_lieu(duoc_ap=1, trang_thai=None):
	cds = _cds()
	k = X.gop_khung(_gio24([(1, 300000, 1), (16, 400000, 40), (10, 1000000, 30)]))
	g = X.goi_y(k, cds, 14)
	if trang_thai:
		g[0]["trang_thai"] = trang_thai
	return {"chi_so": "don", "goi_y": g, "chien_dich": cds, "khung": k, "gio": _gio24([(1, 300000, 1), (16, 400000, 40)]),
		"tong": X.tong(cds), "duoc_ap": duoc_ap, "co_ma_sua": duoc_ap, "duoc_danh_dau": 1}


@ca("v762 QC Meta màn (nạp hàm thật): thẻ Gợi ý có Áp dụng khi có mã sửa, Đã chỉnh khi không; đã áp dụng thì hiện trạng thái, không còn nút")
def _man_gy():
	ra = _node({
		"co_ma": {"ve": "qcgTheGy", "d": _du_lieu(1)},
		"khong_ma": {"ve": "qcgTheGy", "d": _du_lieu(0)},
		"da_ap": {"ve": "qcgTheGy", "d": _du_lieu(1, {"loai": "Áp dụng", "ket_qua": "Thành công", "luc": "2026-12-09 10:00", "nguoi": "a"})},
		"ap_loi": {"ve": "qcgTheGy", "d": _du_lieu(1, {"loai": "Áp dụng", "ket_qua": "Lỗi", "luc": "2026-12-09 10:00", "nguoi": "a"})},
		"chua_khop": {"ve": "qcgTheGy", "d": _du_lieu(1, {"loai": "Áp dụng", "ket_qua": "Chưa khớp", "luc": "2026-12-09 10:00", "nguoi": "a"})},
	})
	la("có mã: 2 nút Áp dụng (tăng, giảm)", ra["co_ma"].count("data-qcgap="), 2)
	la("có mã: khung giờ có Đã chỉnh", ra["co_ma"].count(">Đã chỉnh<"), 1)
	la("không mã: không nút Áp dụng", ra["khong_ma"].count("data-qcgap="), 0)
	la("không mã: ba Đã chỉnh", ra["khong_ma"].count(">Đã chỉnh<"), 3)
	dung("không mã: nói vì sao", "Chưa có mã sửa ngân sách" in ra["khong_ma"])
	la("đã áp dụng: còn 1 nút Áp dụng", ra["da_ap"].count("data-qcgap="), 1)
	dung("đã áp dụng: chip trạng thái", "Đã áp dụng" in ra["da_ap"])
	# Codex #698 vòng 2: nhật ký Lỗi không được hiện như đã xong.
	dung("áp dụng lỗi: không hiện Đã áp dụng", "Đã áp dụng" not in ra["ap_loi"] and "Áp dụng lỗi" in ra["ap_loi"])
	la("áp dụng lỗi: vẫn còn 2 nút Áp dụng", ra["ap_loi"].count("data-qcgap="), 2)
	dung("áp dụng lỗi: nói ngân sách chưa đổi", "ngân sách vẫn như cũ" in ra["ap_loi"])
	dung("chưa khớp: chip Chưa xác minh, không Đã áp dụng", "Chưa xác minh" in ra["chua_khop"] and "Đã áp dụng" not in ra["chua_khop"])
	la("chưa khớp: không cho bấm lại", ra["chua_khop"].count("data-qcgap="), 1)
	dung("chưa khớp: bảo kiểm Ads Manager", "Ads Manager" in ra["chua_khop"])


@ca("v762 QC Meta màn (nạp hàm thật): Chiến dịch có chip đếm theo loại, lọc đúng, lọc rỗng có Bỏ lọc; Khung giờ đủ 7 dòng")
def _man_cd():
	d = _du_lieu()
	ra = _node({"tat_ca": {"ve": "qcgTheCd", "d": d}, "ton": {"ve": "qcgTheCd", "d": d, "loai": "ton"},
		"tot_rong": {"ve": "qcgTheCd", "d": dict(d, chien_dich=[c for c in d["chien_dich"] if c["loai"] != "tot"]), "loai": "tot"},
		"gio": {"ve": "qcgTheGio", "d": d},
		"gio_web": {"ve": "qcgTheGio", "d": dict(d, gio=X.gop_gio([_dong_gio(1, "22", 900000), _dong_gio(10, "21", 100000, tin=5)]),
			khung=X.gop_khung(X.gop_gio([_dong_gio(1, "22", 900000), _dong_gio(10, "21", 100000, tin=5)])))}})
	dung("chip đếm Tốn tiền 2", "Tốn tiền 2</button>" in ra["tat_ca"])
	la("lọc Tốn tiền còn 2 dòng", ra["ton"].count("Ngân sách"), 2)
	dung("ngân sách ở nhóm nói rõ", "Ngân sách đặt ở nhóm quảng cáo" in ra["tat_ca"])
	dung("lọc rỗng có Bỏ lọc", "data-qcgbo" in ra["tot_rong"])
	la("bảy khung", ra["gio"].count("% tiền"), 7)
	dung("khung giờ không có số đơn, giá mỗi đơn", "/đơn" not in ra["gio"] and not re.search(r"\d+ đơn", ra["gio"]))
	dung("nói vì sao so theo tin", "không trả số đơn web theo giờ" in ra["gio"])
	dung("khung chỉ có chiến dịch web nói rõ", "Không có chiến dịch tin nhắn" in ra["gio_web"])


@ca("v762 QC Meta màn (nạp hàm thật): bấm Áp dụng hỏi lại có số cũ, số mới; không đồng ý thì không gọi máy chủ; đồng ý gọi đúng tham số")
def _man_ap():
	d = _du_lieu()
	ra = _node({"khong": {"bam": "ap", "i": 0, "d": d, "dong_y": False}, "co": {"bam": "ap", "i": 0, "d": d, "dong_y": True},
		"dd": {"bam": "dd", "i": 2, "d": d, "loai_dd": "Bỏ qua"}})
	dung("hỏi lại có số", "300k" in ra["khong"]["hoi"][0] and "360k" in ra["khong"]["hoi"][0])
	la("không đồng ý: không gọi", ra["khong"]["goi"], [])
	la("đồng ý: gọi ap_dung rồi vẽ lại", [g[0] for g in ra["co"]["goi"]], ["vagabond.quang_cao_meta_gio.ap_dung", "ve_lai"])
	la("tham số", ra["co"]["goi"][0][1], {"tai_khoan": TK, "chien_dich": "11", "cu": 300000, "moi": 360000, "ma_goi_y": "tang:11"})
	la("Bỏ qua gửi đúng mã", ra["dd"]["goi"][0][1]["ma_goi_y"], "khung:0-6")
