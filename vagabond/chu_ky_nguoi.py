"""Chữ ký của từng người trên giấy tờ (anh Việt 31/12/2026: "Anh muốn app tự map chữ ký của đúng người vào đây luôn",
"Có thể ký tay hoặc là ký hình chụp gửi lên máy tự tạo thành chữ ký đẹp").

- Mỗi người tự làm chữ ký của CHÍNH MÌNH ở màn Tài khoản: ký trên màn hình, hoặc chụp chữ ký trên giấy để máy bỏ nền.
  Không có cửa nào nhận tên người khác.
- Ảnh nằm ở ô có sẵn User.custom_chu_ky (mẫu Chứng từ thanh toán đã đọc ô này từ tháng 7/2026), tệp để RIÊNG TƯ.
- Ký lại thì tệp cũ vẫn giữ: giấy đã ký trước ngày đó in lại vẫn ra chữ ký cũ.
- Giấy chỉ hiện chữ ký khi chính người đó đã bấm trên app (nơi in truyền tài khoản của người đã bấm và lúc bấm).
"""
import base64
import io
import uuid

O = "custom_chu_ky"
DAU_TEP = "chu-ky-"
MB_ANH = 8
TRIEU_DIEM = 40        # ảnh nhiều điểm ảnh hơn thì không mở
CAO, RONG = 240, 900   # cỡ ảnh lưu, đủ nét khi in cao 15 mm
MUC = (16, 18, 20)     # màu mực của bộ giấy tờ (#101214)

TRUONG_MOI = {"User": [{
	"fieldname": O, "label": "Chữ ký (ảnh nền trong suốt)", "fieldtype": "Attach Image", "insert_after": "user_image"}]}


# ------------------------------------------------------------- THUẦN (chỉ cần Pillow)


class KhongThayNet(ValueError):
	"""Ảnh không có nét ký đọc được."""


def _khoi_net(mat_na):
	"""Khung (trái, trên, phải, dưới) quanh chữ ký, bỏ mép giấy, ngón tay, chấm bẩn. mat_na: ảnh L, nét là 255.

	Chia ảnh thành lưới ô thô rồi gom các ô có mực dính nhau: khối nhiều mực nhất là chữ ký; khối khác
	chỉ giữ khi đủ lớn và không chạm mép ảnh."""
	from PIL import Image

	w, h = mat_na.size
	o = max(1, max(w, h) // 96)
	gw, gh = -(-w // o), -(-h // o)
	khung = Image.new("L", (gw * o, gh * o), 0)
	khung.paste(mat_na, (0, 0))
	muc = list(khung.resize((gw, gh), Image.BOX).getdata())
	co = {i for i, v in enumerate(muc) if v >= 6}
	khoi, da = [], set()
	for goc in co:
		if goc in da:
			continue
		da.add(goc)
		cho, gom = [goc], []
		while cho:
			i = cho.pop()
			gom.append(i)
			x, y = i % gw, i // gw
			for dy in (-2, -1, 0, 1, 2):
				for dx in (-2, -1, 0, 1, 2):
					j = (y + dy) * gw + x + dx
					if 0 <= x + dx < gw and 0 <= y + dy < gh and j in co and j not in da:
						da.add(j)
						cho.append(j)
		xs, ys = [i % gw for i in gom], [i // gw for i in gom]
		khoi.append({"o": gom, "luong": sum(muc[i] for i in gom), "k": (min(xs), min(ys), max(xs), max(ys)),
			"mep": min(xs) == 0 or min(ys) == 0 or max(xs) == gw - 1 or max(ys) == gh - 1})
	if not khoi:
		raise KhongThayNet("Không thấy nét ký nào.")
	trong = [k for k in khoi if not k["mep"]]
	chinh = max(trong or khoi, key=lambda k: k["luong"])
	cx0, cy0, cx1, cy1 = chinh["k"]
	lx, ly = (cx1 - cx0) * 0.15 + 1, (cy1 - cy0) * 0.25 + 1

	def gan(k):
		"""Dấu, dấu chấm nằm sát chữ ký: nhỏ hơn vẫn giữ."""
		return k["k"][0] >= cx0 - lx and k["k"][2] <= cx1 + lx and k["k"][1] >= cy0 - ly and k["k"][3] <= cy1 + ly
	giu = [chinh] + [k for k in trong if k is not chinh and k["luong"] >= chinh["luong"] * (0.008 if gan(k) else 0.04)]
	bo = Image.new("L", (gw, gh), 0)
	diem = bo.load()
	for k in giu:
		for i in k["o"]:
			diem[i % gw, i // gw] = 255
	bo = bo.resize((gw * o, gh * o), Image.NEAREST).crop((0, 0, w, h))
	x0, y0 = min(k["k"][0] for k in giu), min(k["k"][1] for k in giu)
	x1, y1 = max(k["k"][2] for k in giu), max(k["k"][3] for k in giu)
	return bo, (x0 * o, y0 * o, min(w, (x1 + 1) * o), min(h, (y1 + 1) * o))


def _dong(net):
	"""Mặt nạ nét ký thành PNG mực đen nền trong suốt, cắt sát, vừa CAO x RONG."""
	from PIL import Image

	sat = net.point(lambda v: 255 if v > 40 else 0).getbbox()
	if not sat or sat[2] - sat[0] < 20 or sat[3] - sat[1] < 8:
		raise KhongThayNet("Nét ký quá nhỏ hoặc quá mờ.")
	net = net.crop(sat)
	phan = sum(net.resize((60, 60), Image.BOX).getdata()) / (3600.0 * 255)
	if phan > 0.6:
		raise KhongThayNet("Ảnh tối hoặc không phải chữ ký trên giấy trắng.")
	ti = min(CAO / float(net.height), RONG / float(net.width))
	net = net.resize((max(1, round(net.width * ti)), max(1, round(net.height * ti))), Image.LANCZOS)
	anh = Image.new("RGBA", net.size, MUC + (0,))
	anh.putalpha(net)
	ra = io.BytesIO()
	anh.save(ra, "PNG", optimize=True)
	return ra.getvalue()


def _mo(du):
	from PIL import Image

	try:
		anh = Image.open(io.BytesIO(du or b""))
		if anh.format not in ("PNG", "JPEG", "WEBP") or anh.width * anh.height > TRIEU_DIEM * 1000000:
			raise ValueError
		anh.load()
		return anh
	except Exception:
		raise KhongThayNet("Không đọc được ảnh này. Chụp lại hoặc chọn ảnh JPG, PNG khác.")


def tu_anh_chup(du):
	"""Ảnh chụp chữ ký trên giấy thành PNG nền trong suốt. Ném KhongThayNet khi không ra nét ký.

	So từng điểm với màu giấy quanh nó, nên bóng tay, giấy ngả vàng, đèn lệch một bên vẫn tách được."""
	from PIL import ImageChops, ImageFilter, ImageOps

	anh = ImageOps.exif_transpose(_mo(du))
	if "A" in anh.getbands():
		from PIL import Image
		nen = Image.new("RGBA", anh.size, (255, 255, 255, 255))
		anh = Image.alpha_composite(nen, anh.convert("RGBA"))
	xam = anh.convert("RGB").convert("L")
	xam.thumbnail((1200, 1200))
	nho = xam.resize((max(1, xam.width // 6), max(1, xam.height // 6)))
	giay = nho.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(4)).resize(xam.size)
	dam = ImageChops.subtract(giay, xam).filter(ImageFilter.MedianFilter(3))
	dem = dam.histogram()
	tong, cong, dinh = float(sum(dem)), 0, 0
	for v in range(255, -1, -1):
		cong += dem[v]
		if cong >= tong * 0.002:
			dinh = v
			break
	if dinh < 35:
		raise KhongThayNet("Nét ký quá mờ. Ký bằng bút đậm trên giấy trắng rồi chụp gần, đủ sáng.")
	thap, cao = dinh * 0.28, dinh * 0.62
	mat_na = dam.point(lambda v: int(max(0, min(255, (v - thap) * 255 / (cao - thap)))))
	bo, khung = _khoi_net(mat_na)
	return _dong(ImageChops.multiply(mat_na, bo).crop(khung))


def tu_nen_trong(du):
	"""PNG nền trong suốt (ký trên màn hình, hoặc ảnh máy vừa tách) thành ảnh chữ ký chuẩn."""
	anh = _mo(du)
	if "A" not in anh.getbands():
		raise KhongThayNet("Ảnh chữ ký phải có nền trong suốt.")
	return _dong(anh.convert("RGBA").getchannel("A"))


def doc_data_url(chu):
	"""data:image/png;base64,... thành bytes; sai dạng hoặc quá lớn thì None."""
	dau = "data:image/png;base64,"
	chu = str(chu or "")
	if not chu.startswith(dau) or len(chu) > 2 * 1024 * 1024:
		return None
	try:
		return base64.b64decode(chu[len(dau):], validate=True)
	except Exception:
		return None


def data_url(png):
	return "data:image/png;base64," + base64.b64encode(png).decode()


def nhung(du):
	"""Ảnh chữ ký đã lưu thành chữ nhúng thẳng vào giấy. Ảnh gắn tay trên Desk có thể là JPG, WEBP: đổi sang PNG vì trình
	dựng PDF không đọc được WEBP. Không phải ảnh thì chuỗi rỗng."""
	if (du or b"")[:4] == b"\x89PNG":
		return data_url(du)
	try:
		anh = _mo(du)
	except KhongThayNet:
		return ""
	ra = io.BytesIO()
	anh.convert("RGBA").save(ra, "PNG")
	return data_url(ra.getvalue())


def ban_theo_luc(ban, luc):
	"""Bản chữ ký đang dùng vào lúc ký. ban: [(lúc tạo, tệp)] mọi thứ tự. Ký trước khi có chữ ký thì lấy bản đầu tiên."""
	ds = sorted((str(b[0]), b[1]) for b in ban or [])
	if not ds:
		return None
	truoc = [t for tao, t in ds if tao <= str(luc)] if luc else [ds[-1][1]]
	return truoc[-1] if truoc else ds[0][1]


def phai_co(cd, theo_vai):
	"""Tài khoản phải có chữ ký: phụ trách bộ phận, phụ trách điểm ở Cài đặt nhân sự, cộng người mang vai lập và
	duyệt chứng từ chi."""
	ra = {u for v in ((cd or {}).get("bo_phan") or {}).values() for u in v.get("phu_trach") or []}
	ra |= {d.get("phu_trach") for d in (cd or {}).get("diem") or []}
	return {u for u in ra | set(theo_vai or ()) if u and u not in ("Administrator", "Guest")}


# ------------------------------------------------------------- phần chạm Frappe

import frappe  # noqa: E402

VAI_KY = ("AP Officer", "AP Kiểm soát (FIN)", "AP Giám đốc", "Accounts Manager")


def _nguoi():
	u = frappe.session.user
	if not u or u == "Guest":
		frappe.throw("Đăng nhập rồi mới làm được chữ ký.", frappe.PermissionError)
	return u


def _noi_dung(ten_tep):
	try:
		noi = frappe.get_doc("File", ten_tep).get_content()
		return noi.encode("latin-1") if isinstance(noi, str) else noi
	except Exception:
		frappe.log_error(frappe.get_traceback(), "chu_ky_nguoi: đọc tệp chữ ký")
		return b""


def _tep(nguoi):
	"""[(lúc tạo, tên tệp)] mọi bản chữ ký của một người, kể cả tệp gắn tay trên Desk."""
	dang = frappe.db.get_value("User", nguoi, O) or ""
	if not dang:
		return []
	ds = frappe.get_all("File", filters={"attached_to_doctype": "User", "attached_to_name": nguoi, "attached_to_field": O},
		fields=["name", "creation"], limit_page_length=0)
	ds += frappe.get_all("File", filters={"attached_to_doctype": "User", "attached_to_name": nguoi, "file_url": dang,
		"name": ["not in", [r.name for r in ds] or [""]]}, fields=["name", "creation"], limit_page_length=1)
	return [(r.creation, r.name) for r in ds]


def vgb_chu_ky(nguoi, luc=None):
	"""Ảnh chữ ký để nhúng thẳng vào giấy tờ (wkhtmltopdf không tải được tệp riêng tư). Chưa có thì chuỗi rỗng.

	Nơi gọi chỉ truyền người ĐÃ bấm trên app và lúc bấm."""
	if not nguoi or "@" not in str(nguoi):
		return ""
	khoa = "vgb_chu_ky:%s:%s" % (nguoi, luc or "")
	nho = getattr(frappe.local, "vgb_chu_ky", None)
	if nho is None:
		nho = frappe.local.vgb_chu_ky = {}
	if khoa not in nho:
		ten = ban_theo_luc(_tep(nguoi), luc)
		nho[khoa] = nhung(_noi_dung(ten)) if ten else ""
	return nho[khoa]


def _can_ky():
	from vagabond.cham_cong import _cd

	theo_vai = frappe.get_all("Has Role", filters={"parenttype": "User", "role": ["in", VAI_KY]}, pluck="parent", limit_page_length=0)
	ds = phai_co(_cd(), theo_vai)
	return set(frappe.get_all("User", filters={"name": ["in", list(ds) or [""]], "enabled": 1}, pluck="name", limit_page_length=0))


def viec(nguoi):
	"""Việc cần làm loại chu_ky: người phải có chữ ký mà chưa làm. Làm xong thì dòng này tự mất."""
	if frappe.db.get_value("User", nguoi, O) or nguoi not in _can_ky():
		return []
	from vagabond import viec_tu_dong as vtd

	d = vtd.dong_viec("chu_ky", nguoi, "Chữ ký của bạn", "Ký hoặc chụp một lần, app tự đặt chữ ký lên phiếu bạn lập và duyệt", "", False)
	d["tt"], d["tieu_de"] = "cho_lam", "Tạo chữ ký"
	return [d]


@frappe.whitelist()
def cua_toi():
	"""Chữ ký đang dùng của người đăng nhập."""
	u = _nguoi()
	return {"anh": vgb_chu_ky(u), "can": 1 if u in _can_ky() else 0}


@frappe.whitelist(methods=["POST"])
def tach_anh():
	"""Ảnh chụp gửi kèm (tên "file") thành chữ ký để XEM TRƯỚC, chưa lưu gì."""
	_nguoi()
	f = frappe.request.files.get("file") if getattr(frappe, "request", None) and frappe.request.files else None
	if not f:
		frappe.throw("Chưa có ảnh.")
	du = f.stream.read(MB_ANH * 1024 * 1024 + 1)
	if len(du) > MB_ANH * 1024 * 1024:
		frappe.throw("Ảnh lớn hơn %d MB. Chọn ảnh khác." % MB_ANH)
	try:
		return {"anh": data_url(tu_anh_chup(du))}
	except KhongThayNet as e:
		frappe.throw(str(e))


def luu_cho(nguoi, anh):
	"""Phần làm của luu (ca bench gọi thẳng với tài khoản giả của ca)."""
	du = doc_data_url(anh)
	if du is None:
		frappe.throw("Ảnh chữ ký không đúng dạng. Ký lại hoặc chụp lại.")
	try:
		png = tu_nen_trong(du)
	except KhongThayNet as e:
		frappe.throw(str(e))
	if not frappe.db.sql("select name from `tabUser` where name=%s for update", (nguoi,)):
		frappe.throw("Không thấy tài khoản.")
	# Ảnh gắn tay trên Desk có thể không ghi thuộc ô nào: ghi nhận trước khi thay, để giấy ký trước hôm nay vẫn ra ảnh cũ.
	for _luc, ten in _tep(nguoi):
		frappe.db.set_value("File", ten, "attached_to_field", O, update_modified=False)
	f = frappe.get_doc({"doctype": "File", "file_name": "%s%s.png" % (DAU_TEP, uuid.uuid4().hex[:16]), "content": png, "is_private": 1,
		"attached_to_doctype": "User", "attached_to_name": nguoi, "attached_to_field": O})
	f.flags.ignore_permissions = True
	f.insert(ignore_permissions=True)
	frappe.db.set_value("User", nguoi, O, f.file_url, update_modified=False)
	frappe.local.vgb_chu_ky = None
	frappe.clear_cache(user=nguoi)
	return {"anh": data_url(png)}


@frappe.whitelist(methods=["POST"])
def luu(anh):
	"""Lưu chữ ký của CHÍNH người đang đăng nhập."""
	return luu_cho(_nguoi(), anh)


def dua_ve_rieng_tu(nguoi=None):
	"""after_migrate: tệp chữ ký gắn tay trên Desk từng để công khai, ai có đường dẫn cũng tải được. Chuyển về riêng tư.
	nguoi: chỉ xét một tài khoản (ca bench chỉ chạm tài khoản giả của ca)."""
	n = 0
	try:
		loc = dict({O: ["like", "/files/%"]}, **({"name": nguoi} if nguoi else {}))
		for u in frappe.get_all("User", filters=loc, fields=["name", O], limit_page_length=0):
			ten = frappe.db.get_value("File", {"file_url": u[O], "attached_to_doctype": "User", "attached_to_name": u.name}, "name")
			if not ten:
				continue
			f = frappe.get_doc("File", ten)
			f.is_private = 1
			f.attached_to_field = O
			f.save(ignore_permissions=True)
			frappe.db.set_value("User", u.name, O, f.file_url, update_modified=False)
			n += 1
	except Exception:
		frappe.log_error(frappe.get_traceback(), "chu_ky_nguoi: đưa tệp chữ ký về riêng tư")
	return n
