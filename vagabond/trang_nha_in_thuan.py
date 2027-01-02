# -*- coding: utf-8 -*-
"""Link gửi nhà in xin báo giá: phần THUẦN của trang_nha_in.py (đường dẫn, ô công khai, dựng trang).
ten_mien.py đọc tệp này ở mỗi lượt gọi tên miền supplier nên ở đây không nạp Frappe."""

import hashlib
import html
import os
import re

DUONG = "bao-gia-in"
DAI_MA = 12
HAN_NGAY = 30
TOI_DA_CHO = 8
DUOI_XEM = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png", "webp": "image/webp", "gif": "image/gif"}
RE_DUONG = re.compile(r"^/%s/([2-9a-hjkmnp-z]{%d})(?:/(\d{1,2}))?/?$" % (DUONG, DAI_MA))
CAU_TEP = "Chỉ nhận tệp PDF, ảnh JPG hoặc PNG, tối đa 8 MB."
CAU_HET = "Link này đã hết hạn hoặc đã được thu hồi. Quý đơn vị vui lòng liên hệ người đã gửi link để nhận link mới."
CAU_SUA = "The Vagabond đang cập nhật file in và quy cách. Quý đơn vị vui lòng mở lại link này sau để xem bản mới và gửi báo giá."
CAU_DOI = "File in hoặc quy cách vừa được cập nhật. Quý đơn vị vui lòng tải lại trang để xem bản mới rồi gửi báo giá."


def tach_duong(duong):
	"""THUẦN: "/bao-gia-in/<mã>" -> (mã, None); "/bao-gia-in/<mã>/2" -> (mã, 2) là tệp thứ hai. Đường khác thì None."""
	m = RE_DUONG.match("/" + str(duong or "").lstrip("/"))
	return (m.group(1), int(m.group(2)) if m.group(2) else None) if m else None


def link(ma):
	from vagabond.ten_mien import MIEN_NCC
	return "https://%s/%s/%s" % (MIEN_NCC, DUONG, ma)


def con_mo(d, bay_gio):
	"""THUẦN: link còn xem được không."""
	from vagabond import dat_in
	tt = dat_in.buoc(d)
	return bool(d.get("link_ma") and d.get("link_het") and str(d.get("link_het")) > str(bay_gio)
		and (dat_in.dang_sua_mau(d) or (tt and tt != dat_in.IN_THOI)))


def nhan_gia(d):
	"""THUẦN: còn nhận báo giá qua link không."""
	from vagabond import dat_in
	return dat_in.buoc(d) in (dat_in.IN_BG, dat_in.IN_DG)


def _ngay_vn(v):
	from vagabond.brief_thiet_ke import ngay
	n = ngay(v)
	return n.strftime("%d/%m/%Y") if n else ""


def tep_in(d):
	"""THUẦN: các dòng tệp của bản đã duyệt, đúng thứ tự trên trang. Đang sửa mẫu thì không phát tệp nào."""
	from vagabond import dat_in
	if dat_in.dang_sua_mau(d):
		return []
	return [t for t in d.get("tep") or [] if int(t.get("vong") or 0) and int(t.get("vong") or 0) == int(d.get("vong") or 0)]


def dau_trang(d):
	"""THUẦN: dấu của đúng quy cách và bản file đang phát. Trang gửi kèm khi báo giá: khác dấu là giá theo bản cũ."""
	from vagabond import brief_thiet_ke as b
	o = [d.get("ten"), d.get("loai"), b.chu_kho(d), d.get("chat_lieu"), d.get("link_loi"), int(d.get("vong") or 0)]
	return hashlib.sha256("\x1f".join(str(x or "") for x in o).encode()).hexdigest()[:16]


def cong_khai(d):
	"""THUẦN: mọi thứ người ngoài được thấy của một brief. Chỉ các ô này."""
	from vagabond import brief_thiet_ke as b
	from vagabond import dat_in
	if dat_in.dang_sua_mau(d):
		return {"ten": d.get("ten") or "", "sua": 1}
	tep = [{"so": i, "ten": t.get("ten_tep") or "", "anh": b.duoi(t.get("ten_tep")) in DUOI_XEM, "link": "" if t.get("file_url") else b.chuan_link(t.get("link"))}
		for i, t in enumerate(tep_in(d), 1)]
	return {"ten": d.get("ten") or "", "loai": d.get("loai") or "", "kho": b.chu_kho(d), "chat_lieu": d.get("chat_lieu") or "", "loi": d.get("link_loi") or "",
		"han": _ngay_vn(d.get("han")), "tep": [t for t in tep if t["ten"] or t["link"]], "nhan": nhan_gia(d), "ma": d.get("link_ma") or "", "dau": dau_trang(d)}


def _e(s):
	return html.escape(str(s if s is not None else ""), quote=True)


def dung_html(x=None):
	"""THUẦN: cả trang. x None là link không mở được."""
	from vagabond import xem_truoc_link
	with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates", "nha_in.html"), encoding="utf-8") as f:
		khung = xem_truoc_link.chen(f.read(), "bao_gia_in")
	tua = "Yêu cầu báo giá in"
	if not x:
		than = '<section class="kinh"><h2>Không mở được yêu cầu này</h2><p>%s</p></section>' % CAU_HET
		return khung.replace("{{TUA}}", tua).replace("{{TEN}}", "").replace("{{THAN}}", than)
	if x.get("sua"):
		than = '<section class="kinh"><h2>Đang cập nhật file in</h2><p>%s</p></section>' % CAU_SUA
		return khung.replace("{{TUA}}", tua).replace("{{TEN}}", _e(x["ten"]), 1).replace("{{THAN}}", than)
	dong = "".join('<div class="k"><span>%s</span><b>%s</b></div>' % (n, _e(v)) for n, v in (
		("Loại", x["loai"]), ("Kích thước", x["kho"]), ("Chất liệu, số lượng", x["chat_lieu"]), ("Quy cách, lưu ý", x["loi"]), ("Cần hàng trước", x["han"])) if v)
	tep = ""
	for t in x["tep"]:
		# Link giữ nguyên khi đổi mẫu, tệp được trình duyệt giữ 10 phút: địa chỉ tệp mang dấu bản mẫu để không hiện file cũ.
		dc = _e(t["link"]) if t["link"] else "/%s/%s/%d?b=%s" % (DUONG, _e(x["ma"]), t["so"], _e(x["dau"]))
		tep += '<div class="tep">' + ('<a href="%s" target="_blank" rel="noopener"><img src="%s" alt="%s" loading="lazy"></a>' % (dc, dc, _e(t["ten"])) if t["anh"] and not t["link"] else "") + \
			'<div class="td"><span>%s</span><a class="vien" href="%s" %s>%s</a></div></div>' % (_e(t["ten"] or "Link file in"), dc,
				'target="_blank" rel="noopener noreferrer"' if t["link"] else "download", "Mở link" if t["link"] else "Tải tệp")
	than = '<section class="kinh"><h2>Quy cách in</h2>%s</section>' % dong
	than += '<section class="kinh"><h2>File in</h2>%s</section>' % (tep or "<p>File in được gửi riêng.</p>")
	if x["nhan"]:
		than += FORM % _e(x["dau"])
	else:
		than += '<section class="kinh"><h2>Đã ngưng nhận báo giá</h2><p>The Vagabond đã chọn xong báo giá cho yêu cầu này. Trân trọng cảm ơn Quý đơn vị.</p></section>'
	# Thay THAN sau cùng: chữ người dùng gõ không bị hiểu thành chỗ thay.
	return khung.replace("{{TUA}}", tua).replace("{{TEN}}", _e(x["ten"]), 1).replace("{{THAN}}", than)


FORM = """<section class="kinh" id="khungGia"><h2>Gửi báo giá</h2><form id="f" data-ban="%s" novalidate>
<label for="ten">Tên nhà in</label><input class="nhap" id="ten" name="ten_nha_in" maxlength="140" autocomplete="organization">
<label for="sl">Số lượng</label><input class="nhap so" id="sl" name="so_luong" inputmode="numeric" maxlength="13" placeholder="Ví dụ: 1.000">
<label for="tong">Tổng tiền phải trả <i>(đồng, đã gồm thuế)</i></label><input class="nhap so" id="tong" name="tong" inputmode="numeric" maxlength="15" placeholder="Ví dụ: 6.960.000">
<label for="ngay">Ngày giao hàng dự kiến <i>(nếu có)</i></label><input class="nhap" id="ngay" name="ngay_giao" type="date">
<label for="ghi">Ghi chú <i>(nếu có)</i></label><textarea class="nhap" id="ghi" name="ghi_chu" maxlength="400" placeholder="Ví dụ: giá chưa gồm phí giao hàng, phí khuôn bế"></textarea>
<label for="tep">Tệp báo giá <i>(nếu có: PDF, JPG, PNG, tối đa 8 MB)</i></label><input class="nhap" id="tep" name="tep" type="file" accept=".pdf,.jpg,.jpeg,.png">
<p class="loi" id="loi" role="alert"></p><button class="nutc" id="gui">Gửi báo giá</button></form></section>"""


def ten_tep_an_toan(ten, thay="tep"):
	"""THUẦN: tên cho tiêu đề tải xuống, bỏ ký tự điều khiển, dấu ngoặc kép, đường dẫn."""
	s = re.sub(r"[\x00-\x1f\x7f\"\\/]+", " ", str(ten or "")).strip()
	return s[:120] or thay
