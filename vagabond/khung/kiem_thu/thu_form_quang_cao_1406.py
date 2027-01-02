# -*- coding: utf-8 -*-
"""v1406 (anh Việt chọn 02/01/2027): khách điền form quảng cáo vào thẳng Madeleine. Dữ liệu giả. Bảng thật: kiem_that/thu_form_quang_cao_1406.py."""

import datetime as dt
import json
from unittest.mock import patch

from vagabond import doi_chieu_tin as D
from vagabond import form_quang_cao as F
from vagabond import hop_thu_thuan as t
from vagabond.khung.kiem_thu.nen import Doi, ca, dung, la
from vagabond.khung.kiem_thu.thu_hop_thu_729 import BAY_GIO, CD_BAT, Kho, Moi, _ht_mo, loc_hoac
from vagabond.khung.kiem_thu.thu_khong_sot_tin_1372 import _gio


def _lead(ma="L1", phut=30, **o):
	o = o or {"full_name": "Khách Giả", "phone_number": "+84900000123", "bạn_cần_bao_nhiêu_hộp?": "20"}
	return {"id": ma, "created_time": _gio(phut), "field_data": [{"name": k, "values": [v]} for k, v in o.items()]}


@ca("v1406 đọc một lượt điền form: đủ tên, số, câu hỏi tự đặt; thiếu số vẫn nhận; điền thử của Meta, lượt trống thì bỏ")
def _doc():
	x = F.doc_lead(_lead(), "Hộp Tết thử", t.tim_sdt)
	la("tên, số", (x["ma"], x["ten"], x["sdt"]), ("L1", "Khách Giả", "0900000123"))
	la("chữ Sales đọc", x["chu"], 'Khách điền form quảng cáo "Hộp Tết thử":\nHọ tên: Khách Giả\nSố điện thoại: +84900000123\nBạn cần bao nhiêu hộp? 20')
	x = F.doc_lead(_lead(last_name="Trần", first_name="Thử", email="thu@vi-du.example"), "", t.tim_sdt)
	la("không có số", (x["ten"], x["sdt"], F.thanh_tin(x)["ma_khach"], x["chu"].split("\n")[0]), ("Trần Thử", "", "L1", "Khách điền form quảng cáo:"))
	la("bỏ", [F.doc_lead(y, "", t.tim_sdt) for y in (_lead(full_name="<test lead: dummy data for full_name>"), _lead(full_name=" "), {"id": "L2", "field_data": []}, dict(_lead(), created_time=""))], [None] * 4)
	la("cùng số thì một khách", {F.thanh_tin(F.doc_lead(_lead(m), "", t.tim_sdt))["ma_khach"] for m in ("A", "B")}, {"0900000123"})


@ca("v1406 kênh Form quảng cáo: không gửi được tin dù bị bật nhầm, trợ lý không đọc, tắt Nhận thì không ghi, có công tắc ở Kết nối kênh")
def _kenh():
	tin = F.thanh_tin(F.doc_lead(_lead(), "Thử", t.tim_sdt))
	kho = Kho(dict(CD_BAT, fqc_nhan=0))
	with Moi(kho) as hk:
		la("tắt", (hk.ghi_tin(dict(tin)), len(kho.bang["Vagabond Tin Nhan"])), ("", 0))
	kho = Kho(dict(CD_BAT, fqc_nhan=1, tro_ly_bat=1, goi_y_bat=1))
	with Moi(kho) as hk:
		dung("bật", hk.ghi_tin(dict(tin)))
		h = list(kho.bang["Vagabond Hoi Thoai"].values())[0]
		la("vào Chưa trả lời", (h["kenh"], h["cho_tra_loi"], h["sdt"], h["ten_hien"]), ("form_qc", 1, "0900000123", "Khách Giả"))
		la("trợ lý không soạn, không hẹn đọc", (bool(h.get("goi_y_cho")), any("soan" in a[0][0] for a in kho.hang_doi)), (False, False))
		_ht_mo(kho, kenh="form_qc")
		la("không gửi được", hk.gui_bat(hk.cd(), "form_qc"), False)
		dung("câu chặn bảo gọi điện", "Gọi điện" in hk.kiem_truoc_gui(Doi(kho.bang["Vagabond Hoi Thoai"]["HT-1"]), "Chào", hk.cd(), BAY_GIO))
	la("công tắc", t.kiem_ket_noi({"fqc_nhan": 1}), ({"fqc_nhan": 1}, []))
	la("mọi kênh đủ tên, đủ giờ", [k for k in t.KENH if not t.TEN_KENH.get(k) or not t.CUA_SO_GIO.get(k)], [])
	la("máy im ở đúng ba kênh", [k for k in t.KENH if t.may_im(k)], ["facebook_so", "instagram_so", "form_qc"])


class _HK:
	"""Cửa Meta giả: hai form, form đầu hai trang."""
	t = t

	class LoiGui(Exception):
		pass

	def __init__(s, loi=None):
		s.goi, s.loi = [], loi

	def _graph_trang(s, pt, duong, *, kenh, params):
		s.goi.append((pt, duong, kenh, params))
		if s.loi:
			raise s.loi
		if duong == "me/leadgen_forms":
			return {"data": [{"id": "F1", "name": "Một"}, {"id": "F2", "name": "Hai"}]}
		if duong == "F1/leads" and not params.get("after"):
			return {"data": [_lead("L1", 60)], "paging": {"cursors": {"after": "s2"}, "next": "x"}}
		return {"data": [_lead("L2", 90), _lead("L3", 0)] if duong == "F1/leads" else [_lead("L4", 30)], "paging": {"cursors": {"after": "het"}}}


def _chay(H, ghi):
	tt = []
	log = type("L", (), {"ghi": staticmethod(lambda *a, **k: tt.append(("log", a[0])))})
	fr = type("Fr", (), {"db": type("D", (), {"commit": staticmethod(lambda: None), "rollback": staticmethod(lambda: None)}), "get_traceback": staticmethod(lambda: "vết")})
	with patch.object(F, "ghi", ghi), patch.object(F, "don_trung", lambda: 0), patch.object(F, "_ghi_tt", lambda ok, chu="": tt.append((bool(ok), chu))), \
			patch.object(F, "frappe", fr), patch.object(F, "now_datetime", lambda: BAY_GIO), \
			patch.object(D, "_ms_site", lambda H, d: int((d - dt.timedelta(hours=7)).replace(tzinfo=dt.timezone.utc).timestamp() * 1000)), \
			patch.object(F, "add_to_date", lambda d, days=0, minutes=0: d + dt.timedelta(days=days, minutes=minutes)):
		return F.chay(H, log, lambda s: s), tt


@ca("v1406 một số nằm ở nhiều chat: chỉ ghép khi chắc là một người, xét trên mọi chat kể cả chat hết giờ nhắn hay im lặng")
def _nhieu_chat():
	h = lambda ten, khach=None, mo=1: type("H", (), {"name": ten, "khach": khach, "kenh": "facebook", "ma_khach_kenh": ten, "mo": mo, "khach_nhan_cuoi": mo})
	P = type("P", (), {"RIENG": "zalo_rieng", "la_nhom": staticmethod(lambda m: m.startswith("g"))})
	H = type("HK", (), {"P": P, "SO": type("S", (), {"KENH": ()}), "DT_HT": "HT"})

	def ten(ds):
		with patch.object(F, "frappe", type("Fr", (), {"get_all": staticmethod(lambda dt, **k: list(ds))})):
			return [x.name for x in F._chat_cung_so(H, "0900000001")]
	la("không có, một chat", (ten([]), ten([h("A")])), ([], ["A"]))
	la("chung hồ sơ thì giữ đủ, mới nhất trước", ten([h("A", "K1"), h("B", "K1", 0)]), ["A", "B"])
	la("chưa chắc một người", (ten([h("A"), h("B", mo=0)]), ten([h("A", "K1"), h("B")]), ten([h("A", "K1"), h("B", "K2")])), ([], [], []))
	la("nhóm chat không tính là người thứ hai", ten([h("A"), h("g1")]), ["A"])


@ca("v1406 lượt lấy khách: lật đủ trang, mọi form, cũ trước; khách vừa điền thì chờ lượt sau; một khách hỏng không chặn khách khác")
def _luot():
	da, H = [], _HK()

	def ghi(x):
		da.append(x["ma"])
		if x["ma"] == "L1":
			raise ValueError("hỏng")
		return "moi"
	kq, tt = _chay(H, ghi)
	la("thứ tự, bỏ L3 vừa điền", da, ["L2", "L1", "L4"])
	la("đếm", kq, {"moi": 2, "chat_cu": 0, "hong": 1})
	la("tình trạng báo còn khách chưa ghi", (tt[-1][0], "1 khách" in tt[-1][1]), (False, True))
	la("chỉ đọc Meta", {g[0] for g in H.goi}, {"GET"})
	la("lọc 14 ngày", json.loads(H.goi[1][3]["filtering"])[0]["value"], int((BAY_GIO - dt.timedelta(days=14, hours=7)).replace(tzinfo=dt.timezone.utc).timestamp()))


@ca("v1406 Meta từ chối: không ghi gì, tình trạng nói rõ thiếu quyền gì")
def _loi():
	kq, tt = _chay(_HK(_HK.LoiGui("Meta chưa cho.")), lambda x: 1 / 0)
	la("báo lỗi", kq, {"loi": 1})
	dung("nêu quyền", "leads_retrieval" in tt[0][1] and tt[0][0] is False)


@ca("v1406 khung chat form quảng cáo chạy thật: nút Gọi, Nhắn Zalo đúng số, Đã liên hệ và Nhắc lại sau gọi đúng cửa, lỗi thì mở lại nút; công tắc chỉ có Nhận")
def _man():
	import os
	import subprocess

	r = subprocess.run(["node", os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "form_quang_cao_1406.js")], capture_output=True, timeout=60)
	la("kết quả", json.loads(r.stdout.decode("utf-8") or "{}"), {
		"cho": {"goi": "tel:0900000123", "zalo": "https://zalo.me/0900000123", "nut": [True, True, True], "o_soan": False}, "da": [True, False, False], "khong_so": [False, False, True],
		"da_goi": ["vagabond.form_quang_cao.da_goi", {"ht": "HT-1"}], "sau": [1, 1], "loi": [False, 1],
		"lai": ["vagabond.hop_thu_khach.hua_nhan_lai", {"ht": "HT-1", "bat": 1, "hen_luc": "2027-01-03 09:00:00"}], "len_don": 1, "ve_lai": [False, True, False, True],
		"cong_tac": ["fqc_nhan"], "goi_luu": {"bat": 1, "fqc_nhan": 1}, "tt": [True, True]})


@ca("v1406 phiếu form nằm trong chat Facebook: trợ lý soạn tin, gợi ý, Điền từ chat chỉ đọc tin khách nhắn; dòng Form quảng cáo thì Điền từ chat bị chặn")
def _tro_ly_khong_doc():
	import frappe

	from vagabond import hop_thu_tro_ly as tl
	from vagabond.khung.kiem_thu import thu_dien_tu_chat_754 as DC, thu_goi_y_sales_777 as GY, thu_tro_ly_810 as TL

	phieu = Doi(name="P1", chieu="Vào", noi_dung="Khách điền form quảng cáo:\nGhi chú: CHỈ Ở PHIẾU", luc="2026-12-10 10:05:00", ma_tin="form_qc:L1")
	tin = [Doi(name="T1", chieu="Vào", noi_dung="Bánh còn không tiệm", luc="2026-12-10 10:00:00", ma_tin="facebook:m1"), phieu]
	luu, hoi = GY._doc_mot(tin, {"loai": "Hỏi giá", "tom_tat": "x", "viec": []}, moc=None)
	la("gợi ý Sales: không có chữ phiếu, mốc là tin khách nhắn", ("CHỈ Ở PHIẾU" in hoi, "Bánh còn không" in hoi, luu["tin"]), (False, True, "T1"))
	la("chỉ có phiếu thì không gọi", GY._doc_mot([phieu], {}, moc=None), (None, ""))
	def kenh(k):
		return patch.object(frappe.db, "get_value", lambda dt, ten, cot, *a, **kw: k if cot == "kenh" else None)
	with kenh("facebook"):
		_kq, ghi = DC._chay(tin)
	la("Điền từ chat", ("CHỈ Ở PHIẾU" in ghi["goi"][0][1], "Bánh còn không" in ghi["goi"][0][1]), (False, True))
	with kenh("form_qc"):
		kq, ghi = DC._chay(tin)
	la("dòng form: chặn trước khi gọi", (str(kq).startswith("LỖI: Trợ lý không đọc phiếu form"), ghi["goi"]), (True, []))
	kho, hoi = TL._kho(), []
	kho.bang["Vagabond Tin Nhan"]["P1"] = dict(phieu, hoi_thoai="HT-1", trang_thai="Đã nhận", luc=BAY_GIO - dt.timedelta(minutes=5))
	that = tl.t.hoi_thoai_theo_luot
	with patch.object(tl.t, "hoi_thoai_theo_luot", lambda ds: hoi.append([x.noi_dung for x in ds]) or that(ds)):
		TL._soan(kho, {"tra_loi": "Dạ tiệm xem giúp ạ.", "chu_de": "hoi_gia"}, ["Bánh còn không tiệm"])
	la("soạn tin", hoi, [["Bánh còn không tiệm"]])


@ca("1406 chat dài vừa đủ giới hạn đọc, phiếu form mới nhất: tin khách cũ nhất vẫn tới trợ lý, tin không có mã vẫn giữ")
def _phieu_khong_chiem_cho():
	import frappe

	from vagabond import hop_thu_don as HD, hop_thu_goi_y as HG, hop_thu_tro_ly as tl, tro_ly_hoc
	from vagabond.khung.kiem_thu import thu_dien_tu_chat_754 as DC, thu_goi_y_sales_777 as GY, thu_tro_ly_810 as TL

	def day(n):
		ra = [Doi(name="R%d" % i, chieu="Ra", noi_dung="Tiệm đáp %d" % i, luc="2026-12-10 10:01:%02d" % i, ma_tin=None if i % 2 else "facebook:r%d" % i) for i in range(n - 1)]
		return [Doi(name="T0", chieu="Vào", noi_dung="Bánh còn không tiệm", luc="2026-12-10 10:00:00", ma_tin="facebook:m1")] + ra + [
			Doi(name="P1", chieu="Vào", noi_dung="Khách điền form quảng cáo:\nGhi chú: CHỈ Ở PHIẾU", luc="2026-12-10 10:05:00", ma_tin="form_qc:L1")]

	def du(chu, n):
		return ("Bánh còn không" in chu, chu.count("Tiệm đáp"), "CHỈ Ở PHIẾU" in chu) == (True, n - 1, False)
	dung("gợi ý Sales", du(GY._doc_mot(day(HG.SO_TIN), {"loai": "Hỏi giá", "tom_tat": "x", "viec": []}, moc=None)[1], HG.SO_TIN))
	with patch.object(frappe.db, "get_value", lambda dt, ten, cot, *a, **kw: "facebook" if cot == "kenh" else None):
		dung("Điền từ chat", du(DC._chay(day(HD.SO_TIN_DIEN))[1]["goi"][0][1], HD.SO_TIN_DIEN))
	kho, hoi = TL._kho(), []
	for i, x in enumerate(day(tl.SO_TIN)[1:]):
		kho.bang["Vagabond Tin Nhan"][x.name] = dict(x, hoi_thoai="HT-1", trang_thai="Đã gửi" if x.chieu == "Ra" else "Đã nhận", luc=BAY_GIO - dt.timedelta(seconds=500 - i))
	that = tl.t.hoi_thoai_theo_luot
	with patch.object(tl.t, "hoi_thoai_theo_luot", lambda ds: hoi.append("\n".join(x.noi_dung for x in ds)) or that(ds)):
		TL._soan(kho, {"tra_loi": "Dạ tiệm xem giúp ạ.", "chu_de": "hoi_gia"}, ["Bánh còn không tiệm"])
	dung("soạn tin", len(hoi) == 1 and du(hoi[0], tl.SO_TIN))
	with patch.object(frappe, "get_all", lambda *a, **k: loc_hoac([x for x in reversed(day(2)) if x.chieu == "Vào"], k.get("or_filters"))[:k["limit_page_length"]]):
		la("câu khách kèm câu mẫu", tro_ly_hoc._khach_truoc(Doi(hoi_thoai="HT-1", luc=BAY_GIO)), "Bánh còn không tiệm")
