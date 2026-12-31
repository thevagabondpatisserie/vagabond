# -*- coding: utf-8 -*-
"""Logo app nhân viên theo dịp (anh Việt 31/12/2026: "như Google vẫn hay đổi logo mỗi đợt có dịp gì đó").

DIP là nguồn duy nhất: tới ngày thì máy tự đổi, hết ngày thì tự về logo thường, không phải deploy lại.
Thêm dịp: thêm một dòng ở DIP và một thư mục ảnh public/pwa/dip/<ma>/ đủ năm tệp trong TEP.

Chỉ đổi cho app /bep. Tệp public/pwa/icon-*.png còn dùng ở trang khách nên giữ nguyên. Ảnh theo dịp phải
nằm ở địa chỉ KHÁC logo thường: Chrome trên Android chỉ hỏi đổi biểu tượng khi địa chỉ ảnh trong manifest đổi.
iPhone đã thêm app ra màn hình chính thì giữ biểu tượng lúc thêm, không đường nào đổi từ xa.
"""

import json
import os
import re

try:
	import frappe
except ImportError:  # CI tay không: phép thuần vẫn kiểm được
	frappe = None

# Hai đầu ngày đều tính. Tết Đinh Mùi 06/02/2027, Rằm tháng Giêng 20/02/2027.
DIP = (
	{"ma": "tet-2027", "ten": "Tết Đinh Mùi 2027", "tu": "2026-12-31", "den": "2027-02-20"},
)
GOC_ANH = "/assets/vagabond/pwa/"
TEP = ("icon-180.png", "icon-192.png", "icon-512.png", "icon-512-maskable.png", "dau.png")
_THU_MUC = os.path.dirname(os.path.abspath(__file__))


def dip_ngay(ngay, ds=DIP):
	"""Dịp của một ngày "yyyy-mm-dd", không có thì None. THUẦN."""
	n = str(ngay or "")[:10]
	for d in ds:
		if d["tu"] <= n <= d["den"]:
			return d
	return None


def manifest_dip(goc, dip):
	"""Bản khai app với bộ biểu tượng của dịp, mọi mục khác giữ nguyên. THUẦN."""
	kq = dict(goc)
	kq["icons"] = [dict(i, src=re.sub("^" + re.escape(GOC_ANH), "%sdip/%s/" % (GOC_ANH, dip["ma"]), i["src"])) for i in goc["icons"]]
	return kq


def dau_trang(dip):
	"""Đoạn chèn vào <head> trang app: app đọc meta để vẽ hình ở Trang chủ, iPhone đọc apple-touch-icon. THUẦN."""
	if not dip:
		return ""
	return ('<meta name="vgb-dip" content="%(ma)s" data-ten="%(ten)s">\n'
		'<link rel="apple-touch-icon" sizes="180x180" href="%(g)sdip/%(ma)s/icon-180.png">') % {"ma": dip["ma"], "ten": dip["ten"], "g": GOC_ANH}


def dip_hom_nay():
	return dip_ngay(frappe.utils.nowdate())


try:
	from frappe.website.page_renderers.base_renderer import BaseRenderer
except Exception:  # bộ kiểm khung không có Frappe
	BaseRenderer = object


class TrangManifest(BaseRenderer):
	"""Phát /manifest.json trong dịp. Ngoài dịp, hay lỗi bất kỳ, thì để Frappe phát tệp www/manifest.json như cũ."""

	def __init__(self, path=None, http_status_code=None):
		self.path = str(path or "").strip("/ ")
		self.http_status_code = http_status_code or 200
		self.headers = None
		self.than = None
		if self.path != "manifest.json":
			return
		try:
			dip = dip_hom_nay()
			if dip:
				with open(os.path.join(_THU_MUC, "www", "manifest.json"), encoding="utf-8") as f:
					self.than = json.dumps(manifest_dip(json.load(f), dip), ensure_ascii=False)
		except Exception:
			self.than = None

	def can_render(self):
		return bool(self.than)

	def render(self):
		from werkzeug.wrappers import Response
		r = Response(self.than, mimetype="application/manifest+json")
		r.headers["Cache-Control"] = "public, max-age=3600"
		return r
