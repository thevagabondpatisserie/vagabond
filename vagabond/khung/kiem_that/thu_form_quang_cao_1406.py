# -*- coding: utf-8 -*-
"""Bench v1406: khách điền form quảng cáo vào Madeleine, chạy thật trên MariaDB. Khách, số, form đều giả; Cài đặt đọc ghi ở bản riêng; không gọi
Meta; don_trung chỉ xét hội thoại của ca. Không ghi sổ, không kho."""

from contextlib import contextmanager
from unittest.mock import patch

import frappe
from frappe.utils import add_to_date, get_datetime, now_datetime

from vagabond import form_qc_ten as FQ, form_quang_cao as F, hop_thu_khach as H
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_gop_kenh_1060 import _ht, _khach, _quyen, _so


def _x(so, phut, ma=None):
	return {"ma": ma or "kt1406" + frappe.generate_hash(length=12), "luc_ms": _ms(phut), "ten": "Khách Kiểm Form", "sdt": so,
		"chu": "Khách điền form quảng cáo:\nSố điện thoại: %s" % so}


def _ms(phut):
	from vagabond.doi_chieu_tin import _ms_site

	return _ms_site(H, add_to_date(now_datetime(), minutes=-phut).replace(microsecond=0))


@contextmanager
def _rieng():
	"""Cài đặt riêng của ca. Dùng with thường: dựng dở mà lỗi thì mọi chỗ thay đều được trả lại, rollback của nen vẫn chạy (Codex #1502)."""
	with nen.singles_rieng(H.DT_CD), _quyen(), patch.object(frappe.db, "commit", lambda *a, **k: None), patch.object(frappe.db, "rollback", lambda *a, **k: None), \
			patch.object(frappe, "enqueue", lambda *a, **k: None), patch.object(H, "_graph", side_effect=AssertionError("ca không được gọi Meta")):
		for o in ("bat", FQ.O_BAT, "fb_nhan", "fb_gui", "tro_ly_bat", "goi_y_bat"):
			frappe.db.set_single_value(H.DT_CD, o, 1, update_modified=False)
		yield


def _cua(so, kenh=F.KENH):
	return frappe.get_all(H.DT_HT, filters={"sdt": so, "kenh": kenh}, fields=["name", "khach", "cho_tra_loi", "so_chua_doc", "khach_nhan_cuoi", "sales", "giai_doan",
		"hua_nhan_lai", "goi_y_cho", "han_nhan"])


@ca("1406 khách điền form: một dòng ở Chưa trả lời, bấm Đã liên hệ thì rời; đọc lại không ghi hai lần; đúng một hồ sơ trùng số thì nối")
def _moi():
	so, so2 = _so(), _so()
	k = _khach(so2)
	with _rieng():
		x = _x(so, 30)
		la("ghi, đọc lại", (F.ghi(x), F.ghi(x)), ("moi", ""))
		la("điền form thứ hai", F.ghi(_x(so, 20)), "moi")
		h = _cua(so)
		la("một dòng, hai tin mới, trợ lý không đọc", (len(h), h[0].cho_tra_loi, h[0].so_chua_doc, bool(h[0].goi_y_cho)), (1, 1, 2, False))
		dung("đúng giờ khách điền", abs((get_datetime(h[0].khach_nhan_cuoi) - add_to_date(now_datetime(), minutes=-20)).total_seconds()) < 90)
		ht = h[0].name
		la("danh sách Chưa trả lời, lọc đúng kênh", [r["name"] for r in H.danh_sach(tt="chua_tra_loi", kenh=F.KENH, so_ngay=0, tim=so)["ds"]], [ht])
		m = H.mo(ht)
		la("khung chat: không có ô gửi, đủ hai phiếu", (m["gui_bat"], len(m["tin"]), m["ht"]["sdt"]), (0, 2, so))
		try:
			H.gui_trong_khoa(ht, "Chào", "Sales", frappe.session.user, "kt" + frappe.generate_hash(length=8))
			dung("gửi tin phải bị chặn", False)
		except frappe.ValidationError as e:
			dung("câu chặn bảo gọi điện", "Gọi điện" in str(e))
		la("đã gọi, bấm hai lần", (F.da_goi(ht)["ok"], F.da_goi(ht)["ok"]), (1, 1))
		h = _cua(so)[0]
		la("rời Chưa trả lời, có người phụ trách", (h.cho_tra_loi, h.so_chua_doc, h.sales, h.giai_doan), (0, 0, frappe.session.user, "Tư vấn"))
		la("một dòng ghi lại", frappe.db.count(H.DT_TIN, {"hoi_thoai": ht, "chieu": "Nội bộ"}), 1)
		F.ghi(_x(so2, 15))
		la("nối hồ sơ trùng số", _cua(so2)[0].khach, k)
		try:
			F.da_goi(_ht("facebook", _so(), 5))
			dung("Đã liên hệ ở kênh khác phải bị chặn", False)
		except frappe.ValidationError:
			dung("Đã liên hệ ở kênh khác bị chặn", True)


@ca("1406 khách đã có chat: điền xong nhắn luôn thì không thành dòng thứ hai, không dựng lại Chưa trả lời; chat còn giờ nhắn thì nối vào và báo; hết giờ thì thành dòng gọi")
def _chat_cu():
	a, b, c, d = _so(), _so(), _so(), _so()
	with _rieng():
		fa = _ht("facebook", a, 10, cho=0)
		frappe.db.set_value(H.DT_TIN, {"hoi_thoai": fa}, "noi_dung", "Tôi đã điền mẫu. Số %s" % a)
		frappe.db.set_value(H.DT_HT, fa, "so_chua_doc", 0)
		la("đã nhắn", F.ghi(_x(a, 11)), "chat_cu")
		la("không dựng lại", (frappe.db.get_value(H.DT_HT, fa, ["cho_tra_loi", "so_chua_doc"]), _cua(a)), ((0, 0), []))
		fb = _ht("facebook", b, 600, cho=0)
		moc = frappe.db.get_value(H.DT_HT, fb, "khach_nhan_cuoi")
		la("chat còn giờ", F.ghi(_x(b, 20)), "chat_cu")
		la("báo Sales, không dời giờ nhắn của Facebook", frappe.db.get_value(H.DT_HT, fb, ["cho_tra_loi", "khach_nhan_cuoi", "tin_cuoi"]), (1, moc, "Vừa điền form quảng cáo"))
		dung("phiếu nằm trong khung chat", any("form quảng cáo" in (x["noi_dung"] or "") for x in H.mo(fb)["tin"]))
		_ht("facebook", c, 3000, cho=0)
		la("chat hết giờ nhắn", (F.ghi(_x(c, 20)), len(_cua(c))), ("moi", 1))
		_ht("facebook_so", d, 30, cho=0)
		la("chat Sonneto không đụng tới", (F.ghi(_x(d, 20)), len(_cua(d))), ("moi", 1))


def _don(ten):
	"""don_trung chỉ xét các dòng form của ca."""
	that = frappe.get_all

	def chi_cua_ca(dt, *v, **k):
		fl = k.get("filters")
		if dt == H.DT_HT and isinstance(fl, dict) and fl.get("kenh") == F.KENH:
			k["filters"] = dict(fl, name=["in", ten])
		return that(dt, *v, **k)
	with patch.object(frappe, "get_all", chi_cua_ca):
		return F.don_trung()


def _nhan(so, chu, kenh="facebook", khach=None):
	f = _ht(kenh, so, 5, khach=khach)
	frappe.db.set_value(H.DT_TIN, {"hoi_thoai": f}, "noi_dung", chu)
	return f


def _phieu(ht):
	return [t["noi_dung"] for t in H.mo(ht)["tin"] if "Khách điền form" in (t["noi_dung"] or "")]


@ca("1406 khách điền form, lát sau mới nhắn: dòng form rời Chưa trả lời, Sales đọc đủ phiếu ngay trong chat; khách chưa nhắn hay chỉ trùng số thì giữ")
def _muon():
	a, b, c = _so(), _so(), _so()
	with _rieng():
		x = dict(_x(a, 60), chu="Khách điền form quảng cáo:\nNgày giao: 20 Tết")
		for g in (x, _x(b, 60), _x(c, 60)):
			F.ghi(g)
		ten = [_cua(s)[0].name for s in (a, b, c)]
		F.da_goi(ten[2])
		fa, fb, fc = _nhan(a, "Mình vừa điền form, số %s" % a), _nhan(b, "Bánh còn không"), _nhan(c, "Số %s" % c)
		moc = frappe.db.get_value(H.DT_HT, fa, ["khach_nhan_cuoi", "cho_tra_loi", "so_chua_doc"])
		la("hai dòng chuyển, chạy lại không chuyển nữa", (_don(ten), _don(ten)), (2, 0))
		# Đọc trước khi mở chat: mở là đánh dấu đã đọc.
		la("không dời giờ nhắn, không thêm việc ở chat", frappe.db.get_value(H.DT_HT, fa, ["khach_nhan_cuoi", "cho_tra_loi", "so_chua_doc"]), moc)
		la("đúng dòng rời", [_cua(s)[0].cho_tra_loi for s in (a, b, c)], [0, 1, 0])
		la("đọc nguyên phiếu trong chat, một lần", (_phieu(fa), _phieu(fb), len(_phieu(fc))), ([x["chu"]], [], 1))
		dung("dòng form ghi khách ở đâu", any("Khách đã nhắn qua Facebook" in (t["noi_dung"] or "") for t in H.mo(ten[0])["ghi_chu"]))
		la("lượt quét sau đọc lại form cũ", F.ghi(x), "")
		la("điền thêm form khác lúc đang chat", (F.ghi(_x(a, 4)), len(_phieu(fa)), _cua(a)[0].cho_tra_loi, _don(ten)), ("chat_cu", 2, 0, 0))


@ca("1406 một số nằm ở hai chat chưa rõ cùng người: không tự ghép, kể cả khi chỉ một chat vừa nhắn số hay còn giờ nhắn; đã chung hồ sơ thì nối")
def _hai_nguoi():
	a, b, c = _so(), _so(), _so()
	k = _khach(b)
	with _rieng():
		F.ghi(_x(a, 60))
		ten = [_cua(a)[0].name]
		hai = [_nhan(a, "Số %s" % a), _nhan(a, "Bánh còn không", kenh="instagram")]
		la("một chat nhắn số, không chuyển", (_don(ten), _cua(a)[0].cho_tra_loi, [_phieu(h) for h in hai]), (0, 1, [[], []]))
		_ht("facebook", c, 30)
		_ht("instagram", c, 3000)
		la("một chat còn giờ nhắn, không nối", (F.ghi(_x(c, 20)), len(_cua(c))), ("moi", 1))
		_ht("facebook", b, 30, khach=k)
		_ht("instagram", b, 3000, khach=k)
		la("chung hồ sơ thì nối", (F.ghi(_x(b, 20)), _cua(b)), ("chat_cu", []))


@ca("1406 Sales đã bấm Không phải hay Bỏ nối ở một chat: phiếu form không vào chat đó, khách đứng riêng chờ gọi")
def _bo_noi():
	from vagabond import gop_kenh

	a, b, c = _so(), _so(), _so()
	with _rieng():
		for so, bam in ((a, gop_kenh.khong_gop), (b, H.bo_noi_khach)):
			bam(_ht("facebook", so, 30))
			la("chat còn giờ nhắn nhưng đã loại", (F.ghi(_x(so, 20)), len(_cua(so))), ("moi", 1))
		F.ghi(_x(c, 60))
		f, ten = _nhan(c, "Số %s" % c), [_cua(s)[0].name for s in (a, b, c)]
		gop_kenh.khong_gop(f)
		la("khách nhắn số ở chat đã loại, không chuyển", (_don(ten), _phieu(f)), (0, []))
		frappe.db.set_value(H.DT_HT, f, "khong_tu_noi", 0)
		gop_kenh.khong_gop(ten[2])
		la("dòng form đã bỏ nối thì giữ nguyên", (_don(ten), _cua(c)[0].cho_tra_loi), (0, 1))


@contextmanager
def _mo_hinh():
	"""Mô hình giả: chỉ giữ lại chữ được đưa tới, không gọi ra ngoài. Tắt cờ của nen để việc nền chạy thật tới chỗ gọi mô hình."""
	from vagabond import hop_thu_don as D, hop_thu_tro_ly as L, lib, mo_hinh_ai

	doc, co = [], frappe.flags.vagabond_kiem_that

	def goi(c, he, hoi, *a, **k):
		doc.append(mo_hinh_ai.chuoi_nguoi(hoi))
		raise L.AiTamDung("ca kiểm không gọi mô hình")
	with patch.object(L, "_goi", goi), patch.object(lib, "key", lambda *a: "khoa-gia"), patch.object(D, "_dem_dien", lambda: 1), patch.object(D, "so_dien_hom_nay", lambda: 0), \
			patch.object(D, "_co_ai", lambda: 1), patch.object(frappe, "log_error", lambda *a, **k: None):
		frappe.flags.vagabond_kiem_that = False
		try:
			yield doc
		finally:
			frappe.flags.vagabond_kiem_that = co


@ca("1406 phiếu form nằm trong chat Facebook: Sales thấy, trợ lý chỉ nhận tin khách nhắn ở cả soạn tin, gợi ý, Điền từ chat, câu mẫu; dòng form thì không có nút Điền từ chat")
def _tro_ly_khong_doc():
	from vagabond import hop_thu_don as D, hop_thu_goi_y as G, hop_thu_tro_ly as L, tro_ly_hoc

	a, b, kin = _so(), _so(), "KTFORM" + frappe.generate_hash(length=10)
	with _rieng():
		F.ghi(dict(_x(a, 60), chu="Khách điền form quảng cáo:\nGhi chú: " + kin))
		dong, chat = _cua(a)[0].name, _nhan(a, "Bánh còn không, số %s" % a)
		_don([dong])
		F.ghi(dict(_x(a, 2), chu="Khách điền form quảng cáo:\nGhi chú: " + kin))
		la("Sales thấy đủ hai phiếu", sum(kin in x for x in _phieu(chat)), 2)
		frappe.db.set_value(H.DT_HT, chat, "cho_tra_loi", 1)
		# Câu trợ lý soạn chưa có ma_tin: lọc phiếu không được làm rơi các dòng này.
		frappe.get_doc({"doctype": H.DT_TIN, "hoi_thoai": chat, "chieu": "Ra", "loai": "Chữ", "noi_dung": "Tiệm đáp không mã", "nguon": "Sales",
			"trang_thai": "Đã gửi", "luc": add_to_date(now_datetime(), minutes=-4)}).insert(ignore_permissions=True)
		F.ghi(dict(_x(b, 30), chu="Khách điền form quảng cáo:\nGhi chú: " + kin))
		with _mo_hinh() as doc:
			L.soan(chat, ep=1)
			G.doc_mot(chat)
			for ht in (chat, _cua(b)[0].name):
				try:
					D.dien_tu_chat(ht)
					dung("mô hình giả phải dừng lượt này", False)
				except frappe.ValidationError as e:
					dung("dòng form bị chặn đúng câu" if ht != chat else "chat thường đi tới mô hình", ("không đọc phiếu form" in str(e)) == (ht != chat))
			la("ba chỗ đọc, đều có tin khách và tin tiệm, không có chữ của phiếu", [("Bánh còn không" in x, "Tiệm đáp không mã" in x, kin in x) for x in doc], [(True, True, False)] * 3)
			la("nút Điền từ chat", (D._the_tao_don(chat)["ai"], D._the_tao_don(_cua(b)[0].name)["ai"]), (1, 0))
		tin = frappe._dict(hoi_thoai=chat, luc=now_datetime())
		la("câu khách kèm câu mẫu", (kin in tro_ly_hoc._khach_truoc(tin), "Bánh còn không" in tro_ly_hoc._khach_truoc(tin)), (False, True))
		la("giờ tin khách cuối của Gợi ý khớp tin trợ lý đọc", G._tin_khach_cuoi(chat), frappe.db.get_value(H.DT_TIN, {"hoi_thoai": chat, "ma_tin": ["not like", "form_qc:%"], "chieu": "Vào"}, "luc"))


@ca("1406 chat dài vừa đủ giới hạn đọc rồi có phiếu form mới hơn: trợ lý vẫn đọc tới tin khách cũ nhất, không đọc phiếu")
def _phieu_khong_chiem_cho():
	from vagabond import hop_thu_don as D, hop_thu_goi_y as G, hop_thu_tro_ly as L

	kin = "KTFORM" + frappe.generate_hash(length=10)
	with _rieng():
		for n, doc_chat in ((L.SO_TIN, lambda ht: L.soan(ht, ep=1)), (G.SO_TIN, G.doc_mot), (D.SO_TIN_DIEN, D.dien_tu_chat)):
			so = _so()
			chat = _nhan(so, "Bánh còn không, số %s" % so)
			for i in range(n - 1):
				frappe.get_doc({"doctype": H.DT_TIN, "hoi_thoai": chat, "chieu": "Ra", "loai": "Chữ", "noi_dung": "Tiệm đáp %d" % i, "nguon": "Sales", "trang_thai": "Đã gửi",
					"ma_tin": "kt1406:" + frappe.generate_hash(length=12) if i % 2 else None, "luc": add_to_date(now_datetime(), minutes=-4)}).insert(ignore_permissions=True)
			F.ghi(dict(_x(so, 2), chu="Khách điền form quảng cáo:\nGhi chú: " + kin))
			la("phiếu nằm trong chat", sum(kin in x for x in _phieu(chat)), 1)
			with _mo_hinh() as doc:
				try:
					doc_chat(chat)
				except frappe.ValidationError:
					pass  # Điền từ chat báo lỗi khi mô hình giả dừng lượt.
			la("giới hạn %d dòng" % n, [("Bánh còn không" in x, x.count("Tiệm đáp"), kin in x) for x in doc], [(True, n - 1, False)])
