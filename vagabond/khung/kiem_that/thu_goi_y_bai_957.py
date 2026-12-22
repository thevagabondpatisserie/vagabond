# -*- coding: utf-8 -*-
"""v957 Bài đăng trên ERPNext thật: cột tieu_de_tay có thật, tiêu đề người đặt giữ qua các
lượt tự lưu và đọc lại từ cơ sở dữ liệu, chủ đề giả của ca được đoán đúng. Bài và chủ đề do
ca tạo, lùi về điểm lưu; không gọi AI, không đọc hay sửa bài thật."""

import json

import frappe

from vagabond import bai_dang as x
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, la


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
