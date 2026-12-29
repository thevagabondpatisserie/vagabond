# -*- coding: utf-8 -*-
"""v1196 bản vá đổi link /banh, /banh# trong chân bài và câu mẫu, chạy execute() thật trên bench.
Bản vá chỉ nhận chủ đề do ca đưa vào; chủ đề C đứng ngoài danh sách để chứng minh bản ghi khác không bị đụng; Cài đặt hộp thư chạy trên tên giả (singles_rieng)."""
import frappe

from vagabond import bai_dang as x
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, la

W = "https://thevagabondpatisserie.com"


@ca("1196 bản vá link gọn: chân bài và câu mẫu đổi đúng phần link, bản không có link cũ giữ nguyên, chạy lại không đổi")
def _ban_va():
	from vagabond.patches import v1196_link_gon as bv

	def tao(ten, cta):
		d = frappe.get_doc({"doctype": x.DT_CHU_DE, "ten": ten, "bieu_tuong": "🍂", "thu_tu": 1196, "thuong_hieu": "Vagabond", "cta": cta})
		d.flags.vgb_bai_dang = True
		d.insert(ignore_permissions=True)
		nen._DA_TAO.append((x.DT_CHU_DE, d.name))
		return d.name

	a = tao("Chủ đề giả 1196 A", "💻Website: %s/banh\nTại quầy: %s/banh#/in-store" % (W, W))
	b = tao("Chủ đề giả 1196 B", "Bánh sỉ: %s/banh-si" % W)
	cu_c = "Website: %s/banh" % W
	c = tao("Chủ đề giả 1196 C", cu_c)
	with nen.singles_rieng(bv.CD):
		frappe.db.set_single_value(bv.CD, "so_tay", "## Đặt web\nMời Quý khách xem %s/banh nhé" % W, update_modified=False)
		for lan in (1, 2):
			bv.execute({x.DT_CHU_DE: [a, b]})
			la("bản ghi ngoài danh sách giữ nguyên, lần %d" % lan, frappe.db.get_value(x.DT_CHU_DE, c, "cta"), cu_c)
			la("chân bài đổi, lần %d" % lan, frappe.db.get_value(x.DT_CHU_DE, a, "cta"), "💻Website: %s\nTại quầy: %s/in-store" % (W, W))
			la("chân bài khác giữ, lần %d" % lan, frappe.db.get_value(x.DT_CHU_DE, b, "cta"), "Bánh sỉ: %s/banh-si" % W)
			la("câu mẫu, lần %d" % lan, frappe.db.get_single_value(bv.CD, "so_tay", cache=False), "## Đặt web\nMời Quý khách xem %s nhé" % W)
