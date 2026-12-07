"""Sơ đồ trang /sitemap.xml cho Google (v643, còn tồn v605).

Trước v643 /sitemap.xml là bản mặc định của Frappe: ghi địa chỉ nội bộ
vagabond.s.frappe.cloud và liệt kê cả trang dành cho nhân viên (kho-v2,
in-tem, kiem-banh, sop-san-xuat, suc-khoe...). Google lấy đó làm trang của
tiệm. Từ v643 sơ đồ chỉ gồm các trang khách trên tên miền chính.

Phần dựng chuỗi XML là THUẦN để kiểm không cần site.
"""
from xml.sax.saxutils import escape

from vagabond.google_merchant import duong_cua

GOC = "https://thevagabondpatisserie.com"

# (đường dẫn, độ ưu tiên). Chỉ trang khách công khai. Thêm trang khách mới thì
# thêm ở đây; trang của nhân viên TUYỆT ĐỐI không đưa vào.
TRANG_CONG_KHAI = (
	# v692: trang đặt bánh ở "/" và các màn đường sạch (không còn /banh#/...).
	("/", "1.0"),
	("/dat-truoc", "0.9"),
	# v708: trang bánh theo mùa (Giáng sinh, Tết...), tiêu đề tự đổi theo mùa đang chạy.
	("/in-season", "0.9"),
	("/uu-dai", "0.6"),
	("/tuyen-dung", "0.5"),
	("/dat-ban", "0.8"),
	("/thanh-vien", "0.7"),
	("/banh-si", "0.7"),
	("/ung-tuyen", "0.5"),
	("/chinh-sach-bao-mat", "0.3"),
	("/dieu-khoan", "0.3"),
	("/giao-hang-doi-tra", "0.3"),
)


UU_TIEN_MON = "0.6"


def trang_mon(ds):
	"""THUẦN: trang /mon/<mã> của từng bánh đang đưa lên Google (v672).

	ds là kết quả google_merchant.mon_dua_google(), cùng nguồn với tệp
	/google-merchant.xml và trang /mon, nên sơ đồ không tự giữ danh sách bánh
	riêng. Mã trùng hoặc rỗng chỉ ghi một lần."""
	ra, da = [], set()
	for m in ds or ():
		ma = str((m or {}).get("ma") or "").strip()
		if ma and ma not in da:
			da.add(ma)
			ra.append((duong_cua(dict(m, ma=ma), goc=""), UU_TIEN_MON))
	return tuple(ra)


UU_TIEN_CHI_TIET = {"banh": "0.7", "uu-dai": "0.5", "tuyen-dung": "0.4"}


def trang_chi_tiet(ds):
	"""THUẦN (v728): trang một bánh /banh/<bánh>, một ưu đãi, một vị trí tuyển vào sơ đồ trang.
	ds là in_san_web.duong_chi_tiet (các trang khách đang mở được). Đường lạ thì bỏ."""
	ra, da = [], set()
	for d in ds or ():
		p = str(d or "").split("/")
		if len(p) == 3 and not p[0] and p[1] in UU_TIEN_CHI_TIET and p[2] and d not in da:
			da.add(d)
			ra.append((d, UU_TIEN_CHI_TIET[p[1]]))
	return tuple(ra)


UU_TIEN_BLOG = {"/blog": "0.6", "chu-de": "0.4", "bai": "0.6"}


def trang_blog(ds):
	"""THUẦN (v728): [(đường, ngày sửa)] của blog.duong_so_do thành (đường, ưu tiên, ngày sửa)."""
	ra = []
	for d, ngay in ds or ():
		p = str(d or "").split("/")
		if d == "/blog":
			ra.append((d, UU_TIEN_BLOG["/blog"], ngay))
		elif len(p) >= 3 and p[1] == "blog" and p[2]:
			ra.append((d, UU_TIEN_BLOG["chu-de" if p[2] == "chu-de" else "bai"], ngay))
	return tuple(ra)


def xml_so_do(ngay, goc=GOC, trang=TRANG_CONG_KHAI):
	"""THUẦN: chuỗi XML sơ đồ trang. ngay dạng YYYY-MM-DD."""
	dong = ['<?xml version="1.0" encoding="UTF-8"?>',
		'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
	# v728: một trang có thể mang ngày sửa riêng (bài Blog): (đường, ưu tiên, ngày sửa).
	for x in trang:
		duong, uu_tien = x[0], x[1]
		lastmod = x[2] if len(x) > 2 and x[2] else ngay
		dong.append("<url><loc>%s</loc><lastmod>%s</lastmod><priority>%s</priority></url>"
			% (escape(goc.rstrip("/") + duong), escape(str(lastmod)), uu_tien))
	dong.append("</urlset>")
	return "\n".join(dong) + "\n"


# v708 (anh Việt 02/12/2026): /robots.txt chỉ cho Google đường tới sơ đồ trang.
DONG_SO_DO = "Sitemap: " + GOC + "/sitemap.xml"
# Dùng khi Website Settings chưa ghi gì: đúng nội dung site đang phát ngày 01/12/2026.
ROBOTS_MAC_DINH = "User-agent: *\nDisallow: /app\nDisallow: /desk\nDisallow: /bep\nDisallow: /web_moi\nDisallow: /login"


def robots_txt(noi_dung, dong_so_do=DONG_SO_DO):
	"""THUẦN: nội dung /robots.txt. Giữ nguyên mọi dòng đang có (ô robots.txt của
	Website Settings), thêm dòng Sitemap vào cuối khi chưa có dòng Sitemap nào."""
	dong = [d.rstrip() for d in str(noi_dung or "").replace("\r\n", "\n").replace("\r", "\n").split("\n")]
	while dong and not dong[-1]:
		dong.pop()
	while dong and not dong[0]:
		dong.pop(0)
	if not dong:
		dong = ROBOTS_MAC_DINH.split("\n")
	if not any(d.strip().lower().startswith("sitemap:") for d in dong):
		dong += ["", dong_so_do]
	return "\n".join(dong) + "\n"
