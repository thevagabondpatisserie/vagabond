# -*- coding: utf-8 -*-
"""v1212 (anh Việt 29/12/2026): tin Facebook, Instagram của Sonneto về Madeleine thành hai kênh riêng. Mã đều giả."""

import datetime as dt
import json
import sys
import types
import unittest.mock as um

from vagabond import da_xem, kenh_sonneto as SO, ten_goi
from vagabond import hop_thu_thuan as t
from vagabond.khung.kiem_thu.nen import Doi, ca, dung, la, nem
from vagabond.khung.kiem_thu.thu_hop_thu_729 import BAY_GIO, CD_BAT, Kho, Moi, _ht_mo

BANG = SO.bang_ma("SOPAGE", "SOIG")
CD_SO = dict(CD_BAT, ig_nhan=1, fbso_nhan=1, fbso_gui=1, igso_nhan=1, igso_gui=1, so_fb_trang="SOPAGE", so_ig_trang="SOIG")
MS = int((BAY_GIO - dt.timedelta(hours=7)).timestamp() * 1000) - 60000


def _goi(vat, *trang, nga="messaging", vong=False):
	return {"object": vat, "entry": [{"id": m, nga: [{"sender": {"id": m if vong else "K1"}, "recipient": {"id": "K1" if vong else m},
		"timestamp": MS, "message": dict({"mid": "mid-" + m, "text": "chào"}, **({"is_echo": True} if vong else {}))}]} for m in trang]}


@ca("v1212 tách kênh theo mã Trang: một gói hai Trang ra hai kênh; tin Pancake còn giữ, tin vọng, sự kiện đã xem đều đúng kênh; chưa đăng ký thì như cũ")
def _tach():
	def kenh(g, b=BANG):
		return [(x["kenh"], x["ma_kenh"], x["chieu"]) for x in t.doc_meta(g, b)]
	la("Messenger hai Trang", kenh(_goi("page", "PAGE1", "SOPAGE")), [("facebook", "PAGE1", "Vào"), ("facebook_so", "SOPAGE", "Vào")])
	la("Instagram hai tài khoản", kenh(_goi("instagram", "IG1", "SOIG")), [("instagram", "IG1", "Vào"), ("instagram_so", "SOIG", "Vào")])
	la("Pancake còn giữ", kenh(_goi("page", "SOPAGE", nga="standby")), [("facebook_so", "SOPAGE", "Vào")])
	la("tin vọng", kenh(_goi("instagram", "SOIG", vong=True)), [("instagram_so", "SOIG", "Ra")])
	la("mã không đúng nền tảng thì không đổi", kenh(_goi("instagram", "SOPAGE")), [("instagram", "SOPAGE", "Vào")])
	la("chưa đăng ký", (kenh(_goi("page", "SOPAGE"), None), SO.bang_ma("", None)), ([("facebook", "SOPAGE", "Vào")], {}))
	xem = {"object": "page", "entry": [{"id": m, "messaging": [{"sender": {"id": "K1"}, "timestamp": MS, "read": {"watermark": MS}}]} for m in ("PAGE1", "SOPAGE")]}
	la("đã xem", [x["kenh"] for x in da_xem.doc_meta(xem, BANG)], ["facebook", "facebook_so"])
	la("mọi kênh đủ tên, đủ giờ nhắn", [k for k in t.KENH if not t.TEN_KENH.get(k) or not t.CUA_SO_GIO.get(k)], [])
	la("tên máy đặt tạm", [ten_goi._TAM.match("Khách " + t.TEN_KENH[k]) is not None for k in SO.KENH], [True, True])


@ca("v1212 nhận tin Sonneto: công tắc riêng, vẫn đọc số điện thoại, trợ lý không đọc không soạn dù đang bật")
def _nhan():
	tin = t.doc_meta(_goi("page", "SOPAGE"), BANG)[0]
	kho = Kho(dict(CD_SO, fbso_nhan=0))
	with Moi(kho) as hk:
		la("tắt Nhận Sonneto thì không ghi, dù Facebook The Vagabond đang bật", (hk.ghi_tin(dict(tin)), len(kho.bang["Vagabond Tin Nhan"])), ("", 0))
	for goi_y in (0, 1):
		for kenh, mong in ((SO.FB, False), ("facebook", True)):
			kho = Kho(dict(CD_SO, tro_ly_bat=1, goi_y_bat=goi_y))
			with Moi(kho) as hk:
				from vagabond import hop_thu_goi_y as gy

				with um.patch.object(gy, "bat", lambda c: bool(goi_y)):
					dung("ghi được", hk.ghi_tin(dict(tin, kenh=kenh, noi_dung="số mình 0900 000 123")))
				h = list(kho.bang["Vagabond Hoi Thoai"].values())[0]
				la("%s: kênh, số điện thoại" % kenh, (h["kenh"], h["sdt"]), (kenh, "0900000123"))
				la("%s: trợ lý (gợi ý %s)" % (kenh, goi_y), bool(h.get("goi_y_cho")) or any("soan" in a[0][0] for a in kho.hang_doi), mong)


@ca("v1212 gửi từ chat Sonneto dùng mã Trang Sonneto, chat The Vagabond dùng mã The Vagabond; tắt Trả lời thì chặn; máy không tự gửi")
def _gui():
	from vagabond import mxh

	for kenh, ma in ((SO.FB, "TOK-sonneto"), (SO.IG, "TOK-sonneto"), ("facebook", "TOK-vagabond")):
		kho, goi = Kho(CD_SO), []
		_ht_mo(kho, kenh=kenh)
		with Moi(kho) as hk, um.patch.dict(sys.modules, {"frappe.utils.password": Doi(encrypt=str, decrypt=str)}), um.patch.object(mxh, "_cfg", lambda: {}), um.patch.object(mxh, "nguon_cua", lambda c, hieu: ["t", hieu, ""]), \
				um.patch.object(mxh, "_trang_hieu", lambda c, hieu: {"token": "TOK-" + hieu}), \
				um.patch.object(hk, "_graph", lambda pt, d, tok, **k: goi.append((d, tok)) or {"message_id": "m-ra"}):
			r = hk.gui_trong_khoa("HT-1", "Dạ còn ạ.", "Sales", "sales@gia.test", "k-" + kenh)
			la("%s: gửi đúng mã Trang" % kenh, (r["ok"], goi), (1, [("me/messages", ma)]))
	kho, goi = Kho(CD_SO), []
	_ht_mo(kho, kenh=SO.IG)
	with Moi(kho) as hk, um.patch.object(hk, "_gui_kenh", lambda *a, **k: goi.append(1) or "m"):
		r = hk.gui_trong_khoa("HT-1", "Dạ còn ạ.", "Trợ lý", "", "tl-1")
		la("máy tự gửi: chặn trước khi gọi kênh", (r["ok"], r["loi"], goi), (0, SO.CHU_MAY, []))
	kho = Kho(dict(CD_SO, fbso_gui=0))
	_ht_mo(kho, kenh=SO.FB)
	with Moi(kho) as hk, um.patch.object(hk, "_gui_kenh", lambda *a, **k: goi.append(1) or "m"):
		nem("tắt Trả lời Sonneto thì chặn", lambda: hk.gui_trong_khoa("HT-1", "Dạ còn ạ.", "Sales", "sales@gia.test", "s-1"))
		la("chưa gọi kênh", goi, [])


@ca("v1212 đăng ký Trang Sonneto: ghi mã Trang, mã Instagram rồi mới gọi Meta; Trang chưa nối Instagram thì dừng; thương hiệu lạ bị từ chối")
def _dang_ky():
	from vagabond import mxh

	viec = []

	class CD(Doi):
		def set(self, o, v):
			self[o] = v

		def save(self):
			viec.append(("ghi", self.get("so_fb_trang"), self.get("so_ig_trang")))

	def chay(hieu, ig):
		del viec[:]
		kho = Kho()
		kho.cd = CD(flags=types.SimpleNamespace())
		req = types.SimpleNamespace(post=lambda url, **k: viec.append(("meta", url.split("/")[-2])) or types.SimpleNamespace(content=b"x", json=lambda: {"success": True}))
		with Moi(kho, vai=("System Manager",)) as hk, um.patch.dict(sys.modules, {"requests": req}), um.patch.object(mxh, "_cfg", lambda: {}), \
				um.patch.object(mxh, "_trang_hieu", lambda c, h: {"id": "P-" + h, "ten": h, "token": "x", "ig": ig}):
			try:
				hk.dang_ky_trang(hieu)
			except Exception as e:
				return str(e), list(viec)
		return "", list(viec)

	ig = {"id": "IG-1", "username": "gia"}
	la("Sonneto: ghi trước, gọi sau", chay("sonneto", ig), ("", [("ghi", "P-sonneto", "IG-1"), ("meta", "P-sonneto")]))
	la("The Vagabond: không đụng ô Sonneto", chay(None, ig), ("", [("meta", "P-vagabond")]))
	chu, v = chay("sonneto", {})
	la("thiếu Instagram: dừng, không ghi, không gọi Meta", ("Instagram" in chu, v), (True, []))
	chu, v = chay("khac", ig)
	la("thương hiệu lạ", (chu, v), ("Thương hiệu không hợp lệ.", []))


@ca("v1212 trợ lý không soạn câu ở chat Sonneto kể cả khi Sales bấm Soạn lại; chat The Vagabond vẫn soạn")
def _khong_soan():
	from vagabond import hop_thu_tro_ly as tl

	for kenh, mong in ((SO.FB, 0), (SO.IG, 0), ("facebook", 1)):
		kho = Kho(dict(CD_SO, tro_ly_bat=1, che_do="Duyệt từng tin"))
		_ht_mo(kho, kenh=kenh)
		kho.bang["Vagabond Tin Nhan"]["T1"] = {"name": "T1", "hoi_thoai": "HT-1", "chieu": "Vào", "noi_dung": "Giá Panettone?",
			"luc": BAY_GIO - dt.timedelta(minutes=5), "trang_thai": "Đã nhận"}
		with Moi(kho) as hk, um.patch.object(tl, "now_datetime", lambda: BAY_GIO), um.patch.object(tl, "_dem_hom_nay", lambda: 0), \
				um.patch.object(tl, "_mon_tro_ly", lambda: []), um.patch.object(tl, "_goi", lambda *a: json.dumps({"tra_loi": "Dạ còn ạ", "chu_de": "hoi_gia"})), \
				um.patch("vagabond.lib.cfg", lambda: Doi(), create=True), um.patch.object(hk, "_gui_kenh", lambda h, c: "x"):
			tl.soan("HT-1", ep=1)
			la("%s: số câu nháp" % kenh, len([x for x in kho.bang["Vagabond Tin Nhan"].values() if x["trang_thai"] == "Chờ duyệt"]), mong)


@ca("v1212 khách Sonneto khen: không gợi ý, không gửi được lời mời đánh giá Google của The Vagabond; khách The Vagabond vẫn mời được")
def _khong_moi_danh_gia():
	from vagabond import tin_tu_dong as td

	for kenh, duoc in ((SO.FB, 0), (SO.IG, 0), ("facebook", 1)):
		kho, goi = Kho(CD_SO), []
		_ht_mo(kho, kenh=kenh)
		kho.bang["Vagabond Tin Nhan"]["T1"] = {"name": "T1", "hoi_thoai": "HT-1", "chieu": "Vào", "noi_dung": "Bánh ngon lắm, cảm ơn tiệm nhé", "nhom": "",
			"luc": BAY_GIO - dt.timedelta(minutes=5), "trang_thai": "Đã nhận"}
		cai = {"link_danh_gia": {"Q3": "https://vi-du.test/dg"}}
		with Moi(kho) as hk, um.patch.object(td, "now_datetime", lambda: BAY_GIO), um.patch.object(td, "get_datetime", lambda v: v), um.patch.object(td, "cai", lambda *a: cai), \
				um.patch.object(td, "ds_cua_hang", lambda: [{"ma": "Q3", "ten": "Q3"}]), um.patch.object(td, "_hts_cua_khach", lambda ht, k: [ht]), \
				um.patch.object(td, "_tin_khach", lambda *a: ["Bánh ngon lắm, cảm ơn tiệm nhé"]), um.patch.object(td, "soan", lambda *a: "mời"), um.patch.object(td, "ten_cua_hang", lambda m: m), \
				um.patch.object(hk, "gui_trong_khoa", lambda *a, **k: goi.append(1) or {"ok": 1}):
			la("%s: được mời, có gợi ý" % kenh, [td.danh_gia("HT-1")[o] for o in ("duoc", "goi_y")], [duoc, duoc])
			if duoc:
				td.moi_danh_gia("HT-1", "Q3", "k1")
			else:
				nem("%s: cửa gửi chặn" % kenh, lambda: td.moi_danh_gia("HT-1", "Q3", "k1"))
			la("%s: số tin mời đã gửi" % kenh, len(goi), duoc)
