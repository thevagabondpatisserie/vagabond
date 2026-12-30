# -*- coding: utf-8 -*-
"""v1251 giám đốc duyệt hình trong chat: chạy thật trên ERPNext với tài khoản máy chỉ có vai VAI_DUA.

Hỏi điều bản giả không trả lời được: tài khoản máy không quyền doctype nào có đọc được đúng bản nộp, tệp riêng tư có tải được
không, câu trả lời có ghi đúng trạng thái, người cũ có bị báo xung đột vì dấu đã gửi không. Dữ liệu giả, chỉ xét brief của ca."""

import io
import json
import unittest.mock as um

import frappe

from vagabond import brief_thiet_ke as B, dat_in, duyet_hinh_chat as D
from vagabond.khung.kiem_that.nen import ca, la
from vagabond.khung.kiem_that.thu_brief_thiet_ke_949 import _dem_that, _nguoi, _tao, _tep, _the_gioi, _theo_vai_cua_ca
from vagabond.khung.kiem_that.thu_de_xuat_mon_732 import _Doi, _nem


def _vao():
	if not frappe.db.exists("Role", D.VAI_DUA):
		frappe.get_doc({"doctype": "Role", "role_name": D.VAI_DUA, "desk_access": 0}).insert(ignore_permissions=True)
	w = _the_gioi()
	w["may"] = _nguoi(w["tag"], "may-dua-hinh", [D.VAI_DUA])
	return w


def _nop(w, d, so):
	with _Doi(w["ds"]):
		if d["trang_thai"] == B.TT_CHO_NHAN:
			d = B.nhan(d["name"])
		return B.nop(d["name"], d["ban_luu"], json.dumps([_tep(w["tag"], so)]))


@ca("v1251 mạng xã hội: máy lấy bản nộp, tải hình, đánh dấu đã gửi, ghi trả lại rồi duyệt; bản cũ không ghi đè; người ngoài vai bị chặn")
def _mxh():
	w, tin = _vao(), []
	that = _dem_that(w["tag"])
	ghi = lambda *a, **k: tin.append((k.get("ma_tin"), k.get("nguoi_giu"), k.get("chi_app")))
	with um.patch("vagabond.kenh_zalo.bao", ghi), _theo_vai_cua_ca(w):
		d = _tao(w, tin)
		ma = d["name"]
		with _Doi(w["may"]):
			la("chưa nộp thì chưa có gì để xem", D.cho_xem(chi_ma=[ma]), [])
		d = _nop(w, d, 2)
		for ai in ("gd", "mkt", "ds"):
			with _Doi(w[ai]):
				_nem("%s không gọi được cửa của máy" % ai, lambda: D.tra_loi(ma, 1, "duyet"), frappe.PermissionError)
		with _Doi(w["may"]):
			_nem("máy không dùng được màn brief", lambda: B.duyet(ma, d["ban_luu"]), frappe.PermissionError)
			ds = D.cho_xem(chi_ma=[ma])
			la("một bản chờ, đủ chữ bắt buộc để soi", [(x["name"], x["vong"], x["chu_bat_buoc"], len(x["tep"]), x["da_dua"]) for x in ds], [(ma, 1, d["chu_bat_buoc"], 1, 0)])
			D.hinh(ma, ds[0]["tep"][0]["ma"])
			from PIL import Image
			la("tải được hình riêng tư", Image.open(io.BytesIO(frappe.local.response.filecontent)).format, "JPEG")
			for o in ("filecontent", "filename", "type"):
				frappe.local.response.pop(o, None)
			mau = [t["ma"] for t in d["tep"] if t["loai"] != "Bản nộp"][0]
			_nem("không tải được tệp khác của brief", lambda: D.hinh(ma, mau), frappe.ValidationError)
			la("đánh dấu, gọi hai lần vẫn một dòng", (D.da_gui(ma, 1), D.da_gui(ma, 1)), ({"ok": 1}, {"ok": 1}))
			la("một dòng nhật ký", (frappe.db.get_value(B.DT, ma, "nhat_ky") or "").count('"dua"'), 1)
			la("đã gửi thì không đưa lại", (D.cho_xem(chi_ma=[ma]), len(D.cho_xem(0, [ma]))), ([], 1))
			la("người đang mở brief không bị báo vừa đổi", frappe.db.get_value(B.DT, ma, "ban_luu"), d["ban_luu"])
			_nem("sửa phải có lời", lambda: D.tra_loi(ma, 1, "sua", " "), frappe.ValidationError)
			tin.clear()
			la("trả lại", D.tra_loi(ma, 1, "sua", "Chữ to hơn"), {"ok": 1, "trang_thai": B.TT_SUA})
			la("báo designer và người giao qua app", tin, [("mkt_brief", [[w["ds"], w["mkt"]]], 1)])
			la("trả lời lần hai không ghi", D.tra_loi(ma, 1, "duyet").get("xung_dot"), 1)
		with _Doi(w["ds"]):
			d = B.chi_tiet(ma)
			la("designer thấy lời giám đốc", d["ly_do_tra"], "Chữ to hơn")
		d = _nop(w, d, 3)
		with _Doi(w["may"]):
			la("câu trả lời cho bản 1 không duyệt nhầm bản 2", (D.tra_loi(ma, 1, "duyet").get("xung_dot"), frappe.db.get_value(B.DT, ma, "trang_thai")), (1, B.TT_DUYET))
			la("bản 2 lại cần xem", [(x["name"], x["vong"]) for x in D.cho_xem(chi_ma=[ma])], [(ma, 2)])
			la("duyệt", D.tra_loi(ma, 2, "duyet"), {"ok": 1, "trang_thai": B.TT_XONG})
			so = len(tin)
			la("đã duyệt rồi thì câu trả lại sau không lật", (D.tra_loi(ma, 2, "sua", "Đổi lại").get("xung_dot"), frappe.db.get_value(B.DT, ma, "trang_thai"), len(tin)), (1, B.TT_XONG, so))
			la("giám đốc đã trả lời thì không đưa lại", D.cho_xem(0, [ma]), [])
		la("nhật ký ghi giám đốc, người bấm là máy", [(x["nguoi"], x["chu"]) for x in json.loads(frappe.db.get_value(B.DT, ma, "nhat_ky"))][-1],
			(w["may"], "Giám đốc duyệt bản 2, trả lời trong chat"))
	la("brief thật giữ nguyên", _dem_that(w["tag"]), that)


@ca("v1251 Marketing duyệt trước: giám đốc vẫn được xem và trả lại; bao bì giám đốc duyệt trong chat thì xong, sang bước báo giá")
def _truoc_va_bao_bi():
	w, tin = _vao(), []
	that = _dem_that(w["tag"])
	ghi = lambda *a, **k: tin.append((k.get("ma_tin"), k.get("nguoi_giu")))
	with um.patch("vagabond.kenh_zalo.bao", ghi), _theo_vai_cua_ca(w):
		d = _nop(w, _tao(w, tin), 2)
		ma = d["name"]
		with _Doi(w["mkt"]):
			B.duyet(ma, d["ban_luu"])
		with _Doi(w["may"]):
			la("vẫn đưa, ghi rõ Marketing đã duyệt", [(x["name"], x["marketing_da_duyet"], x["sua_duoc"]) for x in D.cho_xem(chi_ma=[ma])], [(ma, 1, 1)])
			la("trả lại được", D.tra_loi(ma, 1, "sua", "Đổi nền")["trang_thai"], B.TT_SUA)
		d = _nop(w, _tao(w, tin, "khoa-gia-2"), 5)
		with _Doi(w["gd"]):
			B.duyet(d["name"], d["ban_luu"])
		with _Doi(w["may"]):
			la("giám đốc duyệt trên app thì không đưa lại, không lật", (D.cho_xem(0, [d["name"]]), D.tra_loi(d["name"], 1, "sua", "x").get("xung_dot")), ([], 1))
		la("bỏ người duyệt cũ", frappe.db.get_value(B.DT, ma, "nguoi_duyet"), None)
		d = _nop(w, _tao(w, tin, "khoa-gia-3", loai=B.L_BAO_BI, dai="24", rong="24", cao="8"), 4)
		hop = d["name"]
		tin.clear()
		with _Doi(w["mkt"]):
			la("Marketing duyệt bao bì", B.duyet(hop, d["ban_luu"])["trang_thai"], B.TT_GD)
		la("có máy đưa hình thì giám đốc khỏi nhận tin app", tin, [])
		with _Doi(w["may"]):
			la("giám đốc duyệt", D.tra_loi(hop, 1, "duyet")["trang_thai"], B.TT_XONG)
		la("mở bước báo giá", frappe.db.get_value(B.DT, hop, "in_tt"), dat_in.IN_BG)
	la("brief thật giữ nguyên", _dem_that(w["tag"]), that)
