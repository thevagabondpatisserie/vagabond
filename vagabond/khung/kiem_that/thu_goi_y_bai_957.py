# -*- coding: utf-8 -*-
"""v957 Bài đăng trên ERPNext thật: cột tieu_de_tay có thật, tiêu đề người đặt giữ qua các
lượt tự lưu và đọc lại từ cơ sở dữ liệu, chủ đề giả của ca được đoán đúng. Bài và chủ đề do
ca tạo, lùi về điểm lưu; không gọi AI, không đọc hay sửa bài thật."""

import json

import frappe

from vagabond import bai_dang as x
from vagabond import goi_y_bai
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la


@ca("957 Bài đăng: đặt tiêu đề, sửa nội dung, tải lại thì tiêu đề còn; xoá trắng về dòng đầu; chủ đề của ca được gợi ý và chọn được")
def _tieu_de_chu_de():
	cd = frappe.get_doc({"doctype": x.DT_CHU_DE, "ten": "Chủ đề Kiểm 957 xanh", "bieu_tuong": "🍂", "thu_tu": 957, "thuong_hieu": "Vagabond"})
	cd.flags.vgb_bai_dang = True
	cd.insert(ignore_permissions=True)
	nen._DA_TAO.append((x.DT_CHU_DE, cd.name))
	b = x.tao()["bai"]
	nen._DA_TAO.append((x.DT, b["name"]))

	def luu(**thay):
		return x.luu(ma=b["name"], ban_luu=frappe.db.get_value(x.DT, b["name"], "ban_luu"), thay=json.dumps(thay))["bai"]

	def dong():
		return tuple(frappe.db.get_value(x.DT, b["name"], ["tieu_de", "tieu_de_tay"]))
	r = luu(y_chinh="Chủ đề Kiểm 957 xanh, dòng đầu.\nThân bài giả.")
	la("chưa đặt: theo dòng đầu", dong(), ("Chủ đề Kiểm 957 xanh, dòng đầu", 0))
	la("gợi ý đúng chủ đề của ca", [c["ma"] for c in r["goi_y_cd"]][:1], [cd.name])
	luu(tieu_de="Tiêu đề giả 957")
	luu(y_chinh="Nội dung giả đã đổi hẳn")
	la("giữ tiêu đề người đặt", dong(), ("Tiêu đề giả 957", 1))
	r = luu(chu_de=cd.name)
	la("chọn chủ đề", (r["chu_de"]["ma"], x.xem(b["name"])["bai"]["tieu_de"]), (cd.name, "Tiêu đề giả 957"))
	luu(tieu_de="")
	la("xoá trắng về dòng đầu", dong(), ("Nội dung giả đã đổi hẳn", 0))


@ca("957 Điền giúp cả bài trên ERPNext thật: điền tiêu đề, chủ đề, thẻ, giờ, chân bài vào ô trống, lưu một lần, vẫn là Nháp; bấm lần hai không đổi ô đã có")
def _dien_giup():
	cau = "Câu chân bài giả của ca 957"
	cd = frappe.get_doc({"doctype": x.DT_CHU_DE, "ten": "Chủ đề Kiểm 957 tím", "bieu_tuong": "🍂", "thu_tu": 958, "thuong_hieu": "Vagabond", "cta": cau})
	cd.flags.vgb_bai_dang = True
	cd.insert(ignore_permissions=True)
	nen._DA_TAO.append((x.DT_CHU_DE, cd.name))
	b = x.tao()["bai"]
	nen._DA_TAO.append((x.DT, b["name"]))
	x.luu(ma=b["name"], ban_luu=b["ban_luu"], thay=json.dumps({"y_chinh": "Bánh giả 957"}))
	that, goi = x._goi_ai, []

	def gia(doc, noi, hieu, he=None):
		chu = noi[0]["text"]
		goi.append(he)
		so = [d.split(". ", 1)[0] for d in chu.split("\n") if d.endswith(". Chủ đề Kiểm 957 tím")][0]
		cta = [d.split(". ", 1)[0] for d in chu.split("\n") if d.endswith(". " + cau)][0]
		return json.dumps({"tieu_de": ["Tên giả 957"], "chu_de": [int(so)], "the": ["kiem957"], "chan_bai": int(cta)})
	x._goi_ai = gia
	try:
		ban = frappe.db.get_value(x.DT, b["name"], "ban_luu")
		r = x.dien_giup(ma=b["name"], ban_luu=ban)
		d = frappe.get_doc(x.DT, b["name"])
		la("đã điền", (d.tieu_de, d.tieu_de_tay, d.chu_de, d.the_bai, d.chan_bai), ("Tên giả 957", 1, cd.name, "#kiem957", cau))
		la("có giờ, vẫn nháp, một lần lưu", (bool(d.hen_luc), d.trang_thai, d.ban_luu, goi), (True, x.TT_NHAP, int(ban) + 1, [goi_y_bai.LOI_DAN]))
		la("chân bài đã vào từng kênh trừ Threads (v1250), chữ vẫn tính là trống", (all((k.chu or "") == ("" if k.ma_kenh == "th" else cau) for k in d.kenh), r["bai"]["kenh_trong"]), (True, r["bai"]["kenh_chon"]))
		x.dien_giup(ma=b["name"], ban_luu=d.ban_luu)
		la("lần hai không gọi AI, không ghi", (len(goi), frappe.db.get_value(x.DT, b["name"], "ban_luu")), (1, d.ban_luu))
	finally:
		x._goi_ai = that
	dung("thẻ vừa dùng vào danh sách thẻ, bài chưa duyệt không tính thói quen kênh", isinstance(x._the_da_dung(), list) and x._kenh_bai_chu_de("", cd.name) == [])
