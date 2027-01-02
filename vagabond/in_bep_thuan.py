"""Bill bếp (v948): phép THUẦN của việc tự in Yêu cầu sản xuất ra máy in bill ở bếp.

Anh Việt 22/12/2026: bếp hạn chế điện thoại, có Yêu cầu sản xuất là tự in ra bill như quán ăn,
in bằng máy Xprinter khổ 80mm. Tệp này không chạm Frappe: chọn bếp nhận, soạn nội dung bill,
xếp dòng, đổi ảnh thành lệnh máy in. Phần chạm hệ ở in_bep.py.
"""

import re

# Bếp có thể gắn máy in, đúng chữ của ô custom_bep_nhan trên phiếu.
CAC_BEP = ("Bếp Pastry", "Bếp Baker", "Bếp Lab")
CA_HAI = "Cả hai bếp"
KHONG_BAN = "KHÔNG BÁN"

MOI, HUY, THU = "Mới", "Huỷ", "In thử"
CHO, DANG, DA, BO = "Chờ in", "Đang in", "Đã in", "Bỏ qua"

RONG = 576          # số điểm in được trên giấy 80mm, máy 203 dpi
LE = 14
GIAN_TOI_DA = 220   # chiều cao một mảnh ảnh gửi máy in (bộ nhớ máy rẻ nhỏ)


def bep_nhan(gia_tri, dang_bat):
	"""Các bếp phải in phiếu này, chỉ trong những bếp đang bật máy in.

	"Cả hai bếp" là Pastry và Baker. Phiếu CHƯA RÕ bếp thì in ở mọi bếp đang bật, bill ghi
	"CHƯA RÕ BẾP": thà thừa một tờ còn hơn mất phiếu."""
	g = (gia_tri or "").strip()
	bat = [b for b in CAC_BEP if b in set(dang_bat or ())]
	if g in CAC_BEP:
		return [g] if g in bat else []
	if g == CA_HAI:
		return [b for b in bat if b in ("Bếp Pastry", "Bếp Baker")]
	return bat


def so_luong(x):
	"""1.0 thành "1", 0.5 thành "0,5"."""
	v = round(float(x or 0), 3)
	return ("%d" % v) if v == int(v) else ("%.3f" % v).rstrip("0").replace(".", ",")


def gio(v):
	"""Giờ HH:MM từ chuỗi, time hay timedelta. Rỗng thì rỗng; 00:00 là giờ thật người dùng ghi."""
	if v is None or v == "":
		return ""
	m = re.match(r"^(?:\d+ days?, )?(\d{1,2}):(\d{2})", str(v))
	return "%02d:%s" % (int(m.group(1)), m.group(2)) if m else ""


def tach_ten(ten):
	"""("Bánh Ổ Epi", "size 16cm") từ "Bánh Ổ Epi, size 16cm"; không có size thì dòng phụ rỗng."""
	t = re.sub(r"\s+", " ", str(ten or "")).strip()
	m = re.match(r"^(.*?),\s*(size\b.*)$", t, re.I)
	return (m.group(1).strip(), m.group(2).strip()) if m else (t, "")


def ghi_chu_dong(mo_ta, ten):
	"""Ghi chú riêng của món: app lưu mô tả dạng "Tên món - ghi chú"."""
	mt = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", str(mo_ta or ""))).strip()
	dau = re.sub(r"\s+", " ", str(ten or "")).strip() + " - "
	return mt[len(dau):].strip() if mt.startswith(dau) else ""


def soan_bill(d, mon, hom_nay, bep, loai=MOI, lan=1, nghi_trung=False, ghi_chu=None):
	"""Nội dung bill thành danh sách khối, in ĐỦ mọi dòng món.

	d: {ten, bep_nhan, can (YYYY-MM-DD), kho, nguoi, chup_hinh}; mon: [{ten, sl, dvt, gio, ghi_chu}].
	hom_nay là ngày LÚC IN: phiếu gửi tối qua cần hôm nay thì sáng nay in ra phải là GẤP."""
	ra = []
	if loai == THU:
		return [("dai", "IN THỬ"), ("to", bep.upper()), ("giua", "Máy in bill của bếp đã nối"), ("ke",),
			("mon", "1", "Bánh Ổ Thử Dấu Tiếng Việt", ["size 16cm"], True, False), ("ke",),
			("nho", "Đọc rõ chữ, giấy cắt gọn là được")]
	can = str(d.get("can") or "")[:10]
	huy = loai == HUY
	gap = not huy and bool(can) and can <= str(hom_nay)[:10]
	if huy:
		ra.append(("dai", "HUỶ"))
	elif gap:
		ra.append(("dai", "GẤP"))
	if d.get("chup_hinh") and not huy:
		ra += [("dai", KHONG_BAN), ("giua", "BÁNH CHỤP HÌNH, GIAO MARKETING")]
	if nghi_trung or lan > 1:
		ra.append(("giua", "IN LẠI, xem đã có bill này chưa" if nghi_trung else "IN LẠI LẦN %d" % lan))
	ra.append(("to", bep.upper()))
	if not (d.get("bep_nhan") or "").strip():
		ra.append(("giua", "CHƯA RÕ BẾP, hỏi lại người gửi"))
	elif d.get("bep_nhan") == CA_HAI:
		ra.append(("giua", "PHIẾU CHUNG CẢ HAI BẾP"))
	ra.append(("giua", "BỎ PHIẾU NÀY, KHÔNG LÀM" if huy else "YÊU CẦU SẢN XUẤT"))
	ra.append(("ke",))
	ngay = "%s/%s" % (can[8:10], can[5:7]) if len(can) == 10 else "chưa ghi"
	ra.append(("hai", "Cần HÔM NAY" if gap and can == str(hom_nay)[:10] else "Cần ngày", ngay))
	if d.get("kho"):
		ra.append(("thuong", ("Để tại: " if d.get("chup_hinh") else "Giao: ") + d["kho"]))
	if d.get("nguoi"):
		ra.append(("thuong", d["nguoi"]))
	for g in ghi_chu or []:
		if (g or "").strip():
			ra.append(("dam", "Ghi chú: " + g.strip()))
	ra.append(("ke",))
	for m in mon or []:
		ten, phu = tach_ten(m.get("ten"))
		duoi = [x for x in (phu, "") if x]
		dvt = (m.get("dvt") or "").strip()
		if dvt and dvt.lower() not in ("món", "cái"):
			duoi.append("Đơn vị: " + dvt)
		if gio(m.get("gio")):
			duoi.append("Lấy lúc " + gio(m.get("gio")))
		if (m.get("ghi_chu") or "").strip():
			duoi.append("Ghi chú: " + m["ghi_chu"].strip())
		ra.append(("mon", so_luong(m.get("sl")), ten, duoi, not huy, huy))
	ra.append(("ke",))
	ra.append(("dam", "%s %d dòng món" % ("Huỷ" if huy else "Đủ", len(mon or []))))
	ra.append(("nho", str(d.get("ten") or "")))
	return ra


def ngat_dong(chu, rong, do_chu):
	"""Ngắt chữ theo từ cho vừa `rong`; từ dài hơn cả dòng thì cắt giữa từ, không để tràn mất chữ."""
	ra, dang = [], ""
	for tu in str(chu or "").split():
		thu = (dang + " " + tu) if dang else tu
		if do_chu(thu) <= rong:
			dang = thu
			continue
		if dang:
			ra.append(dang)
			dang = ""
		while do_chu(tu) > rong and len(tu) > 1:
			k = len(tu) - 1
			while k > 1 and do_chu(tu[:k]) > rong:
				k -= 1
			ra.append(tu[:k])
			tu = tu[k:]
		dang = tu
	if dang:
		ra.append(dang)
	return ra or [""]


def lenh_in(diem, rong, cao, keu=0):
	"""Lệnh ESC/POS từ ảnh đen trắng (bit 1 là chấm đen, mỗi hàng rong/8 byte).

	keu: số tiếng kêu báo bếp (ESC B), 0 là không kêu."""
	byte = rong // 8
	if rong % 8 or len(diem) != byte * cao:
		raise ValueError("Ảnh bill sai kích thước.")
	ra = [b"\x1b@"]
	for y in range(0, cao, GIAN_TOI_DA):
		h = min(GIAN_TOI_DA, cao - y)
		ra.append(b"\x1dv0\x00" + bytes((byte % 256, byte // 256, h % 256, h // 256)))
		ra.append(diem[y * byte:(y + h) * byte])
	ra.append(b"\n\n\n\n\x1dVB\x00")
	if keu:
		ra.append(b"\x1bB" + bytes((max(1, min(9, int(keu))), 3)))
	return b"".join(ra)


def ip_noi_bo(ip):
	"""Địa chỉ máy in chỉ được nằm trong mạng nội bộ của bếp."""
	m = re.match(r"^(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})$", str(ip or "").strip())
	if not m:
		return False
	a = [int(x) for x in m.groups()]
	if max(a) > 255:
		return False
	return a[0] == 10 or (a[0] == 192 and a[1] == 168) or (a[0] == 172 and 16 <= a[1] <= 31)


def tinh_trang_hop(giay):
	"""(màu, chữ) của chương trình in theo số giây kể từ lần gọi gần nhất; None là chưa thấy."""
	if giay is None:
		return "do", "Chưa thấy chương trình in"
	if giay <= 90:
		return "xanh", "Chương trình in đang chạy"
	return "do", "Chương trình in mất kết nối"
