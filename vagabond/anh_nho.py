"""Bản ảnh nhỏ cho bảng Chọn món (v1047, 25/12/2026).

Bảng Chọn món hiện ảnh 36 điểm nhưng app tải ảnh gốc. Đo trên site 25/12/2026: 282 ảnh món nặng
86 MB, có ảnh 3,5 MB; mạng quầy 8 Mbps thì mở bảng mười giây mới ra được khoảng 16 ảnh.

Cách làm: việc nền (nhịp 30 phút) thu mỗi ảnh món đang bán về cạnh `CANH`, lưu ở thư mục công khai
/files/vgb_nho để máy chủ web trả thẳng, không qua luồng xử lý của Frappe. App hỏi một lần bảng
{ảnh gốc: ảnh nhỏ} (`ds`); ảnh chưa có bản nhỏ thì KHÔNG có trong bảng và app dùng ảnh gốc, không
gọi thử đường dẫn (tệp thiếu là một lượt 404 rơi về luồng của Frappe).

Ảnh gốc không bị đụng tới. Tên bản nhỏ gồm mốc sửa và cỡ của tệp gốc: thay ảnh là có tên mới, bản
cũ được dọn ở nhịp sau.
"""

import hashlib
import os
from urllib.parse import unquote

import frappe

CANH = 360            # ô ảnh món trên lưới Tính tiền khoảng 100 x 140 điểm, màn hai tới ba lần điểm ảnh
THU_MUC = "vgb_nho"
DUOI_NHAN = (".jpg", ".jpeg", ".png", ".webp")


def ten_nho(url, moc, co):
	"""THUẦN. Tên bản nhỏ của ảnh gốc `url` có mốc sửa `moc` và cỡ `co`."""
	chuoi = "%s|%s|%s|%s" % (url, int(moc), int(co), CANH)
	return hashlib.sha1(chuoi.encode("utf-8")).hexdigest()[:20] + ".jpg"


def ten_goc(url):
	"""THUẦN. Tên tệp nằm thẳng trong thư mục /files, hoặc "" nếu không phải (ảnh riêng tư, ảnh ngoài,
	thư mục con, đường dẫn lạ)."""
	url = str(url or "").strip().split("?")[0].split("#")[0]
	if not url.startswith("/files/"):
		return ""
	ten = unquote(url[len("/files/"):])
	if not ten or "/" in ten or "\\" in ten or ten.startswith(".") or "\0" in ten:
		return ""
	return ten if ten.lower().endswith(DUOI_NHAN) else ""


def tep_trong_may(url):
	"""Đường dẫn trên đĩa của ảnh /files của tiệm, hoặc "" khi ảnh nằm nơi khác hay thiếu tệp."""
	ten = ten_goc(url)
	duong = os.path.join(frappe.get_site_path("public", "files"), ten) if ten else ""
	return duong if duong and os.path.isfile(duong) else ""


def thu_nho(noi_dung, canh=CANH):
	"""THUẦN (cần Pillow). Byte JPEG cạnh dài tối đa `canh`; nền trong thành nền trắng."""
	from io import BytesIO

	from PIL import Image, ImageOps

	with Image.open(BytesIO(noi_dung)) as goc:
		goc.draft("RGB", (canh * 2, canh * 2))
		anh = ImageOps.exif_transpose(goc)
		anh.thumbnail((canh, canh), Image.LANCZOS)
		anh = anh.convert("RGBA")
		nen = Image.new("RGBA", anh.size, "white")
		nen.alpha_composite(anh)
		ra = BytesIO()
		nen.convert("RGB").save(ra, "JPEG", quality=80, optimize=True)
	return ra.getvalue()


def _anh_mon():
	"""Các ảnh đang gắn ở món bán và combo, mỗi đường dẫn một lần."""
	ra = set(frappe.get_all("Item", filters={"is_sales_item": 1, "disabled": 0, "image": ["is", "set"]},
		pluck="image", limit_page_length=0))
	ra |= set(frappe.get_all("Vagabond Combo", filters={"bat": 1, "anh": ["is", "set"]}, pluck="anh",
		limit_page_length=0))
	return sorted(x for x in ra if x)


def _cap(urls):
	"""[(ảnh gốc, tệp gốc trên đĩa, tên bản nhỏ)] cho các ảnh có tệp thật."""
	goc = frappe.get_site_path("public", "files")
	ra = []
	for u in urls:
		ten = ten_goc(u)
		if not ten:
			continue
		duong = os.path.join(goc, ten)
		try:
			st = os.stat(duong)
		except OSError:
			continue
		ra.append((u, duong, ten_nho(u, st.st_mtime, st.st_size)))
	return ra


def _da_co(thu_muc):
	try:
		return set(os.listdir(thu_muc))
	except OSError:
		return set()


@frappe.whitelist()
def ds():
	"""{ảnh gốc: ảnh nhỏ} của các ảnh món đã có bản nhỏ."""
	if not frappe.has_permission("Item", "read"):
		return {}
	return nho_cua(_anh_mon())


def nho_cua(urls):
	"""{ảnh gốc: ảnh nhỏ} cho các ảnh trong urls đã có bản nhỏ."""
	co = _da_co(frappe.get_site_path("public", "files", THU_MUC))
	if not co:
		return {}
	return {u: "/files/%s/%s" % (THU_MUC, ten) for u, _d, ten in _cap(urls) if ten in co}


def tao_thieu():
	"""Nhịp 30 phút: làm bản nhỏ còn thiếu, dọn bản không còn ảnh món nào dùng.

	Một ảnh hỏng thì bỏ qua ảnh đó (app dùng ảnh gốc). Trả (số làm mới, số bỏ qua, số dọn)."""
	thu_muc = frappe.get_site_path("public", "files", THU_MUC)
	os.makedirs(thu_muc, exist_ok=True)
	cap = _cap(_anh_mon())
	co = _da_co(thu_muc)
	lam = bo = don = 0
	for _u, duong, ten in cap:
		if ten in co:
			continue
		try:
			with open(duong, "rb") as f:
				nho = thu_nho(f.read())
			tam = os.path.join(thu_muc, "%s.%s.tam" % (ten, os.getpid()))
			with open(tam, "wb") as f:
				f.write(nho)
			os.replace(tam, os.path.join(thu_muc, ten))
			co.add(ten)
			lam += 1
		except Exception:
			bo += 1
	can = {ten for _u, _d, ten in cap}
	for ten in co - can:
		try:
			os.remove(os.path.join(thu_muc, ten))
			don += 1
		except OSError:
			pass
	return lam, bo, don
