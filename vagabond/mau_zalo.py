# -*- coding: utf-8 -*-
"""Màn Mẫu tin Zalo (v964): xem mẫu đã duyệt chưa, gửi thử, tạo mẫu mới.

Anh Việt 22/12/2026: khỏi đăng nhập trang ZBS của Zalo chỉ để gửi thử, tạo mẫu
hay xem mẫu duyệt chưa. Ba việc đó đi qua API quản lý mẫu của Zalo.

Tài liệu chính thức (đọc 22/12/2026), https://docs.zaloplatforms.com/docs/ZBS :
  - GET  /template/all          danh sách, mỗi lượt tối đa 100 mẫu;
  - GET  /template/info/v2      một mẫu, zalo.doc_mau đã dùng từ v621;
  - GET  /template/sample-data  dữ liệu mẫu để điền sẵn tin thử;
  - POST /upload/image          logo PNG 400x96, tối đa 500 KB;
  - POST /template/create       gửi duyệt mẫu mới, 100 lượt một ngày;
  - POST /template/edit         chỉ sửa được mẫu BỊ TỪ CHỐI, phải gửi đủ bố cục.
Nhóm quyền của app Zalo: "Quản lý Message Template" (doc_mau đang dùng được).
Tài liệu ghi API tạo và sửa đòi thêm "Quản lý tài sản".

API đọc một mẫu KHÔNG trả câu chữ của mẫu. Vì vậy mẫu soạn trên app được lưu ở
doctype Vagabond Mau Zalo: bị từ chối thì mở lại sửa và gửi lại; mẫu tạo trên
trang Zalo thì app chỉ xem và gửi thử.

Không gửi trùng: khoá theo từng bản ghi, ghi "Đang gửi" rồi MỚI gọi Zalo. Mất
mạng giữa chừng thì hỏi lại Zalo (mẫu mới dò theo tên, tên không cho trùng)
trước khi gửi lần nữa.

Phần THUẦN ở đầu tệp. Phần chạm hệ nạp trong thân hàm.
"""

import json
import os
import re
from datetime import datetime, timedelta

DT = "Vagabond Mau Zalo"
NHAP, DANG_GUI, DA_GUI = "Nháp", "Đang gửi", "Đã gửi Zalo"

MOI_TRANG = 100
# Trần an toàn cho vòng đọc danh sách; chạm trần thì màn nói rõ là chưa đủ.
TRANG_TOI_DA = 30
CHO_GUI_GIAY = 120

TRANG_THAI = (
	("ENABLE", "Đã duyệt"), ("PENDING_REVIEW", "Chờ Zalo duyệt"), ("REJECT", "Bị từ chối"),
	("DISABLE", "Đã tắt"), ("DELETE", "Đã xoá"), ("NHAP", "Nháp"), ("DANG_GUI", "Chưa rõ đã gửi"),
)

LOAI_TIN = (
	{"k": "1", "ten": "Giao dịch", "phu": "Báo việc khách đã làm: xác nhận đơn, mã đăng nhập, tiền đã nhận."},
	{"k": "2", "ten": "Chăm sóc", "phu": "Cảm ơn, báo điểm, nhắc lịch, mời góp ý. Không kèm ưu đãi."},
	{"k": "3", "ten": "Khuyến mãi", "phu": "Ưu đãi, mời mua. Zalo giới hạn số tin mỗi tháng và chỉ gửi khách từng nhận tin của tiệm."},
)

# Loại ô tự điền và độ dài tối đa của từng loại, theo bảng params của Zalo.
KIEU_O = (
	{"k": "1", "ten": "Tên khách hàng", "dai": 30, "vd": "Nguyễn Văn A"},
	{"k": "2", "ten": "Số điện thoại", "dai": 15, "vd": "0900000000"},
	{"k": "3", "ten": "Địa chỉ", "dai": 200, "vd": "1 Đường Mẫu, Quận 1"},
	{"k": "4", "ten": "Mã số", "dai": 30, "vd": "DW-0001"},
	{"k": "5", "ten": "Nhãn tuỳ chỉnh", "dai": 30, "vd": "Bánh sinh nhật"},
	{"k": "6", "ten": "Trạng thái giao dịch", "dai": 30, "vd": "Đã xác nhận"},
	{"k": "7", "ten": "Thông tin liên hệ", "dai": 50, "vd": "0900000000"},
	{"k": "8", "ten": "Giới tính, danh xưng", "dai": 5, "vd": "Anh"},
	{"k": "9", "ten": "Tên sản phẩm, thương hiệu", "dai": 200, "vd": "Bánh kem dâu"},
	{"k": "10", "ten": "Số lượng, số điểm", "dai": 20, "vd": "9000"},
	{"k": "11", "ten": "Thời gian", "dai": 20, "vd": "31/12/2026"},
	{"k": "12", "ten": "Mã OTP", "dai": 10, "vd": "123456"},
	{"k": "13", "ten": "Đường dẫn", "dai": 200, "vd": "don-hang"},
	{"k": "14", "ten": "Tiền (đồng)", "dai": 12, "vd": "450000"},
	{"k": "15", "ten": "Nội dung chuyển khoản", "dai": 90, "vd": "THANH TOAN DW0001"},
)
_KIEU = {x["k"]: x for x in KIEU_O}

# Các ô hệ thống đang biết điền (zalo_kich_ban.MAU_THU). Mẫu dùng đúng tên này
# thì gắn vào Tin Zalo tự động là chạy, đặt tên khác là hệ thống không có số để điền.
O_SAN = (
	{"ten": "ten_khach", "nhan": "Tên khách", "kieu": "1", "vd": "Nguyễn Văn A"},
	{"ten": "ma_khach", "nhan": "Mã khách", "kieu": "4", "vd": "KH-0001"},
	{"ten": "ma_don", "nhan": "Mã đơn", "kieu": "4", "vd": "DW-0001"},
	{"ten": "ma_hoa_don", "nhan": "Mã hoá đơn", "kieu": "4", "vd": "HDB-0001"},
	{"ten": "ngay_mua", "nhan": "Ngày mua", "kieu": "11", "vd": "31/12/2026"},
	{"ten": "tong_tien", "nhan": "Tổng tiền", "kieu": "14", "vd": "450000"},
	{"ten": "diem_tich", "nhan": "Điểm vừa tích", "kieu": "10", "vd": "9000"},
	{"ten": "tong_diem", "nhan": "Tổng điểm", "kieu": "10", "vd": "25400"},
	{"ten": "hang", "nhan": "Hạng thành viên", "kieu": "5", "vd": "EXPLORER"},
	{"ten": "ten_uu_dai", "nhan": "Tên ưu đãi", "kieu": "5", "vd": "Giảm 10%"},
	{"ten": "dieu_kien", "nhan": "Điều kiện ưu đãi", "kieu": "5", "vd": "Hoá đơn từ 300.000đ"},
	{"ten": "ma_voucher", "nhan": "Mã voucher", "kieu": "4", "vd": "THUTHU"},
	{"ten": "han_dung", "nhan": "Hạn dùng voucher", "kieu": "11", "vd": "31/12/2026"},
	{"ten": "diem_hoan", "nhan": "Điểm được hoàn", "kieu": "10", "vd": "20000"},
	{"ten": "diem_het_han", "nhan": "Điểm sắp hết hạn", "kieu": "10", "vd": "12000"},
	{"ten": "ngay_het_han", "nhan": "Ngày điểm hết hạn", "kieu": "11", "vd": "31/01/2027"},
	{"ten": "ten_dip", "nhan": "Tên dịp (Sinh nhật, hoặc tên khách đặt)", "kieu": "9", "vd": "Sinh nhật"},
	{"ten": "ngay_sinh_nhat", "nhan": "Ngày sinh nhật", "kieu": "11", "vd": "20/01/2027"},
	{"ten": "so_ngay_con", "nhan": "Còn mấy ngày tới sinh nhật", "kieu": "10", "vd": "14"},
	{"ten": "ngay_nhan", "nhan": "Ngày nhận bánh gợi ý", "kieu": "11", "vd": "20/01/2027"},
	{"ten": "goi_y_banh", "nhan": "Bánh gợi ý còn nhận đặt", "kieu": "9", "vd": "Bánh mẫu A, Bánh mẫu B"},
)

# Không có loại 12 "Xem chi tiết": Zalo chỉ nhận loại đó ở mẫu voucher, mẫu tự
# soạn bị trả lỗi -113 "Button invalid" (gửi thật 23/12/2026).
NUT = (
	{"k": "1", "ten": "Mở web tiệm", "phu": "Bấm vào mở một trang trên web của tiệm: đơn hàng, thành viên, đặt bánh."},
	{"k": "2", "ten": "Gọi điện", "phu": "Bấm vào gọi số điện thoại của tiệm."},
)

RE_O = re.compile(r"<([^<>]*)>")
RE_LINK = re.compile(r"https://[^\s/]+\.[^\s/]+")
RE_ANH = re.compile(r"^/files/[^?#<>\"\'\\]+\.(?:png|jpe?g|webp)$", re.I)
# Hình đầu tin của Zalo: khung 16:9, PNG hoặc JPG, không quá 500 KB.
ANH_RONG, ANH_CAO, ANH_NANG = 1200, 675, 500 * 1024
RE_TEN_O = re.compile(r"^[a-z][a-z0-9_]{0,29}$")
RE_NGAY = re.compile(r"(?<!\d)(\d{2})/(\d{2})/(\d{4})(?!\d)")


# ================================================================ phần thuần

def _chu(v):
	return re.sub(r"[ \t]+", " ", str("" if v is None else v)).strip()


def o_trong(chu):
	"""Tên các ô tự điền trong một câu, theo thứ tự, không trùng. THUẦN."""
	ra = []
	for t in RE_O.findall(str(chu or "")):
		if t not in ra:
			ra.append(t)
	return ra


def chuan_mau(d):
	"""Dữ liệu màn gửi lên -> bản soạn sạch, đúng hình dạng. THUẦN.

	Chỉ giữ các khoá biết; dòng bảng, đoạn, nút trống cả hai ô thì bỏ. Ô tự
	điền lấy theo tên THẬT đang có trong câu chữ: bỏ ô thừa, thêm ô thiếu (loại
	và ví dụ lấy từ O_SAN nếu là ô hệ thống biết), nên không bao giờ gửi Zalo
	một bộ tham số lệch câu chữ.
	"""
	d = d if isinstance(d, dict) else {}

	def ds(k):
		v = d.get(k)
		return v if isinstance(v, list) else []

	ra = {
		"ten_mau": _chu(d.get("ten_mau")), "loai_tin": str(d.get("loai_tin") or ""),
		"tieu_de": _chu(d.get("tieu_de")), "doan": [_chu(x) for x in ds("doan") if _chu(x)],
		"bang": [{"nhan": _chu(x.get("nhan")), "gia_tri": _chu(x.get("gia_tri"))} for x in ds("bang")
			if isinstance(x, dict) and (_chu(x.get("nhan")) or _chu(x.get("gia_tri")))],
		"doan_cuoi": _chu(d.get("doan_cuoi")),
		"nut": [{"loai": str(x.get("loai") or ""), "chu": _chu(x.get("chu")), "den": _chu(x.get("den"))} for x in ds("nut")
			if isinstance(x, dict) and (_chu(x.get("chu")) or _chu(x.get("den")))],
		"ghi_chu": _chu(d.get("ghi_chu")), "anh": _chu(d.get("anh")),
	}
	cu = {str(x.get("ten") or ""): x for x in ds("o") if isinstance(x, dict)}
	san = {x["ten"]: x for x in O_SAN}
	ra["o"] = []
	for ten in o_cua_mau(ra):
		x, s = cu.get(ten) or {}, san.get(ten) or {}
		kieu = str(x.get("kieu") or s.get("kieu") or "")
		vd = x.get("vd")
		if vd is None:
			vd = s.get("vd") or (_KIEU.get(kieu) or {}).get("vd") or ""
		ra["o"].append({"ten": ten, "kieu": kieu, "vd": _chu(vd)})
	return ra


def o_cua_mau(m):
	"""Mọi ô tự điền của mẫu theo thứ tự khách đọc. THUẦN."""
	ra = []
	cac = [m.get("tieu_de")] + list(m.get("doan") or []) + [b.get("gia_tri") for b in m.get("bang") or []]
	cac += [m.get("doan_cuoi")] + [n.get("den") for n in m.get("nut") or []]
	for c in cac:
		for t in o_trong(c):
			if t not in ra:
				ra.append(t)
	return ra


def _dai(ra, nhan, chu, it, nhieu):
	n = len(chu)
	if n < it:
		ra.append("%s cần ít nhất %d ký tự, đang có %d." % (nhan, it, n) if n else "%s đang trống." % nhan)
	elif n > nhieu:
		ra.append("%s tối đa %d ký tự, đang có %d." % (nhan, nhieu, n))


def loi_vi_du(o):
	"""Ví dụ của một ô tự điền sai gì. THUẦN. "" là được."""
	k = _KIEU.get(o.get("kieu"))
	ten = o.get("ten")
	if not k:
		return "Chọn loại cho ô <%s>." % ten
	vd = o.get("vd") or ""
	if not vd:
		return "Điền ví dụ cho ô <%s>." % ten
	if len(vd) > k["dai"]:
		return "Ví dụ của ô <%s> tối đa %d ký tự, đang có %d." % (ten, k["dai"], len(vd))
	if k["k"] == "14" and not vd.isdigit():
		return "Ví dụ của ô <%s> là số tiền: chỉ ghi chữ số, ví dụ 450000." % ten
	if k["k"] == "11":
		m = RE_NGAY.search(vd)
		try:
			dung = bool(m) and bool(datetime(int(m.group(3)), int(m.group(2)), int(m.group(1))))
		except ValueError:
			dung = False
		if not dung:
			return "Ví dụ của ô <%s> là thời gian: ghi ngày dạng 31/12/2026." % ten
	return ""


def loi_mau(m):
	"""Bản soạn (đã qua chuan_mau) còn sai gì so với luật của Zalo. THUẦN.

	Trả danh sách câu, rỗng là gửi được. Kiểm ở đây vì mỗi lần Zalo từ chối là
	mất một lượt chờ duyệt.
	"""
	ra = []
	_dai(ra, "Tên mẫu", m["ten_mau"], 10, 60)
	if m["loai_tin"] not in [x["k"] for x in LOAI_TIN]:
		ra.append("Chọn loại tin.")
	_dai(ra, "Tiêu đề", m["tieu_de"], 9, 65)
	if len(o_trong(m["tieu_de"])) > 4:
		ra.append("Tiêu đề tối đa 4 ô tự điền.")
	doan = [("Đoạn %d" % (i + 1), x) for i, x in enumerate(m["doan"])]
	if m["doan_cuoi"]:
		doan.append(("Đoạn cuối", m["doan_cuoi"]))
	if len(doan) > 4:
		ra.append("Tối đa 4 đoạn, tính cả đoạn cuối.")
	for nhan, x in doan:
		_dai(ra, nhan, x, 9, 400)
		if len(o_trong(x)) > 10:
			ra.append("%s tối đa 10 ô tự điền." % nhan)
	if not doan and not m["bang"]:
		ra.append("Viết ít nhất một đoạn hoặc một bảng thông tin.")
	if m["bang"] and not 2 <= len(m["bang"]) <= 8:
		ra.append("Bảng thông tin có từ 2 tới 8 dòng, đang có %d." % len(m["bang"]))
	for i, b in enumerate(m["bang"]):
		_dai(ra, "Tên dòng %d của bảng" % (i + 1), b["nhan"], 3, 36)
		_dai(ra, "Nội dung dòng %d của bảng" % (i + 1), b["gia_tri"], 3, 90)
		if o_trong(b["nhan"]):
			ra.append("Tên dòng %d của bảng là chữ cố định, không chứa ô tự điền." % (i + 1))
	if not 1 <= len(m["nut"]) <= 2:
		ra.append("Mẫu cần 1 hoặc 2 nút bấm.")
	for i, n in enumerate(m["nut"]):
		ten = "Nút %d" % (i + 1)
		_dai(ra, "Chữ trên " + ten.lower(), n["chu"], 5, 30)
		if o_trong(n["chu"]):
			ra.append("Chữ trên %s là chữ cố định, không chứa ô tự điền." % ten.lower())
		if n["loai"] not in [x["k"] for x in NUT]:
			ra.append("Chọn việc cho %s." % ten.lower())
		elif n["loai"] == "2":
			if not re.match(r"^\+?\d{8,12}$", re.sub(r"[ .-]", "", n["den"])):
				ra.append("%s cần số điện thoại để gọi." % ten)
		else:
			# Ô tự điền chỉ đứng ở CUỐI đường dẫn, sau tên miền: mẫu mời nhân viên
			# đã duyệt đi đúng dạng https://<tên miền>/<link>.
			if not re.match(r"^https://[^\s<>/]+\.[^\s<>/]+(/[^\s<>]*)?$|^https://[^\s<>/]+\.[^\s<>/]+/[^\s<>]*<[^<>]+>$", n["den"]):
				ra.append("%s cần đường dẫn bắt đầu bằng https://, ô tự điền (nếu có) đứng cuối đường dẫn." % ten)
			elif len(n["den"]) > 200:
				ra.append("Đường dẫn của %s tối đa 200 ký tự." % ten.lower())
	if m.get("anh") and not RE_ANH.match(m["anh"]):
		ra.append("Hình đầu tin chưa đúng: bấm Đổi hình, chọn ảnh PNG, JPG hoặc WebP.")
	if len(m["ghi_chu"]) > 400:
		ra.append("Ghi chú cho Zalo tối đa 400 ký tự.")
	# 26/12 rồi 29/12/2026 Zalo từ chối cùng một lý do (NOTE_2): nút mở trang riêng
	# của từng khách, hoặc trang phải đăng nhập, mà ghi chú không có link ảnh demo.
	if not RE_LINK.search(m["ghi_chu"]):
		if any("<" in n["den"] or "/thanh-vien" in n["den"] for n in m["nut"]):
			ra.append("Nút mở trang riêng của từng khách: ghi link ảnh demo trang đó vào Ghi chú cho Zalo, thiếu là Zalo từ chối.")
		if m["loai_tin"] == "3":
			ra.append("Tin khuyến mãi: ghi link chương trình trên web vào Ghi chú cho Zalo, thiếu là Zalo từ chối.")
	link = {t for n in m["nut"] for t in o_trong(n["den"])}
	for o in m["o"]:
		if not RE_TEN_O.match(o["ten"]):
			ra.append("Tên ô <%s> chưa đúng: chữ thường không dấu, số và gạch dưới, ví dụ ten_khach." % o["ten"])
			continue
		if o["ten"] in link and o["kieu"] != "13":
			ra.append("Ô <%s> nằm trong đường dẫn nên phải là loại Đường dẫn." % o["ten"])
			continue
		loi = loi_vi_du(o)
		if loi:
			ra.append(loi)
	for c in [m["tieu_de"]] + m["doan"] + [m["doan_cuoi"]] + [b["gia_tri"] for b in m["bang"]]:
		if "<" in RE_O.sub("", c) or ">" in RE_O.sub("", c):
			ra.append("Có dấu < hoặc > lẻ trong câu. Ô tự điền viết đủ hai dấu, ví dụ <ten_khach>.")
			break
	return ra


def goi_zalo(m, sang, toi, theo_doi, ma_mau="", hinh=""):
	"""Bản soạn -> thân yêu cầu /template/create hoặc /template/edit. THUẦN.

	`sang`, `toi` là media_id logo cho nền sáng và nền tối. `hinh` là media_id hình
	đầu tin: Zalo chỉ nhận một trong hai, có hình thì hình đứng thay logo.
	"""
	anh = lambda x: {"type": "IMAGE", "media_id": x}  # noqa: E731
	than = [{"TITLE": {"value": m["tieu_de"]}}]
	than += [{"PARAGRAPH": {"value": x}} for x in m["doan"]]
	if m["bang"]:
		than.append({"TABLE": {"rows": [{"title": b["nhan"], "value": b["gia_tri"]} for b in m["bang"]]}})
	if m["doan_cuoi"]:
		than.append({"PARAGRAPH": {"value": m["doan_cuoi"]}})
	nut = [{"type": int(n["loai"]), "title": n["chu"],
		"content": re.sub(r"[ .-]", "", n["den"]) if n["loai"] == "2" else n["den"]} for n in m["nut"]]
	ra = {
		"template_name": m["ten_mau"], "template_type": 1, "tag": m["loai_tin"],
		"layout": {
			"header": {"components": [{"IMAGES": {"items": [anh(hinh)]}} if hinh else {"LOGO": {"light": anh(sang), "dark": anh(toi)}}]},
			"body": {"components": than},
			"footer": {"components": [{"BUTTONS": {"items": nut}}]},
		},
		"tracking_id": theo_doi,
	}
	if m["o"]:
		ra["params"] = [{"name": o["ten"], "type": o["kieu"], "sample_value": o["vd"]} for o in m["o"]]
	if m["ghi_chu"]:
		ra["note"] = m["ghi_chu"]
	if ma_mau:
		ra["template_id"] = str(ma_mau)
	return ra


def ngay_tao(v):
	"""createdTime của Zalo (mili giây) -> 'YYYY-MM-DD' giờ Việt Nam. THUẦN."""
	try:
		n = int(v)
	except (TypeError, ValueError):
		m = re.match(r"^(\d{4}-\d{2}-\d{2})", str(v or ""))
		return m.group(1) if m else ""
	if n > 10 ** 11:
		n //= 1000
	if n <= 0:
		return ""
	return (datetime(1970, 1, 1) + timedelta(seconds=n, hours=7)).date().isoformat()


def ten_trang_thai(k):
	return dict(TRANG_THAI).get(k) or "Chưa rõ"


def cau_loi(j):
	"""Phản hồi lỗi của API quản lý mẫu -> một câu kèm nguyên lời Zalo. THUẦN.

	Không đoán nghĩa mã lạ: giữ nguyên câu và mã Zalo trả để còn tra được.
	"""
	j = j if isinstance(j, dict) else {}
	if j.get("error") == -1 and "da_gui" in j:
		return "%s. Thử lại sau ít phút." % str(j.get("message") or "Không gọi được Zalo").rstrip(". ")
	return "Zalo chưa nhận: %s (mã %s)." % (str(j.get("message") or "không nói lý do").rstrip(". ")[:300], j.get("error"))


def ten_cho_dung(nhan):
	"""'Mã mẫu ZNS cho tin xác thực' -> 'Tin xác thực'. THUẦN."""
	t = re.sub(r"^\s*mã mẫu (zns|zalo)\s+(cho\s+)?", "", str(nhan or ""), flags=re.I).strip()
	return t[:1].upper() + t[1:]


def gop_dong(zalo, luu, dung_o):
	"""Mẫu trên Zalo + bản soạn trên app -> dòng của danh sách, mới nhất trước. THUẦN."""
	cua = {str(x["ma_mau"]): x for x in luu if x.get("ma_mau")}
	ra = []
	for x in luu:
		if not x.get("ma_mau"):
			k = "DANG_GUI" if x.get("trang_thai") == DANG_GUI else "NHAP"
			ra.append({"ma": "", "ban": x["name"], "ten": x.get("ten_mau") or "Mẫu chưa đặt tên", "tt": k,
				"ngay": str(x.get("creation") or "")[:10], "dung": []})
	for z in zalo:
		ma = str(z.get("templateId") or "")
		if not ma:
			continue
		ra.append({"ma": ma, "ban": (cua.get(ma) or {}).get("name") or "", "ten": z.get("templateName") or ma,
			"tt": str(z.get("status") or ""), "ngay": ngay_tao(z.get("createdTime")), "dung": dung_o.get(ma) or []})
	co = {r["ma"] for r in ra}
	for ma, x in cua.items():
		# Zalo không đọc được, hoặc mẫu đã bị xoá bên đó: vẫn hiện bản soạn, không im lặng bỏ.
		if ma not in co:
			ra.append({"ma": ma, "ban": x["name"], "ten": x.get("ten_mau") or ma, "tt": "", "ngay": str(x.get("creation") or "")[:10],
				"dung": dung_o.get(ma) or []})
	for r in ra:
		r["trang_thai"] = ten_trang_thai(r["tt"])
	return sorted(ra, key=lambda r: r["ngay"], reverse=True)


def loc_dong(ds, tt="", dung="", tu=None, den=None, tim=""):
	"""Lọc danh sách và đếm từng chip trong phạm vi các bộ lọc CÒN LẠI. THUẦN."""
	from vagabond.bo_loc_thuan import khop_loc
	from vagabond.khung.cong_cu_ds import trong_khoang
	from vagabond.zalo_kich_ban import chu_tim

	t = _bo_dau(chu_tim(tim))
	nen = [r for r in ds if trong_khoang(r["ngay"], tu, den) and (not t or t in _bo_dau(" ".join([r["ten"], r["ma"]] + r["dung"])))]
	nhom = lambda r: "dang" if r["dung"] else "chua"  # noqa: E731
	a = [r for r in nen if not dung or nhom(r) == dung]
	b = [r for r in nen if khop_loc(tt, r["tt"])]
	dem_tt, dem_dung = {"tat_ca": len(a)}, {"tat_ca": len(b)}
	for r in a:
		dem_tt[r["tt"]] = dem_tt.get(r["tt"], 0) + 1
	for r in b:
		dem_dung[nhom(r)] = dem_dung.get(nhom(r), 0) + 1
	return [r for r in a if khop_loc(tt, r["tt"])], dem_tt, dem_dung


def _bo_dau(s):
	import unicodedata

	s = unicodedata.normalize("NFD", str(s or "").lower().replace("đ", "d"))
	return "".join(c for c in s if unicodedata.category(c) != "Mn")


# ================================================================ phần chạm hệ

import frappe  # noqa: E402


def _quyen(xem=True):
	from vagabond import crm

	crm._kiem(crm.CRM_XEM if xem else crm.CRM_LAP, "xem mẫu tin Zalo" if xem else "gửi thử hay tạo mẫu tin Zalo")


def _goi(*a, **k):
	from vagabond import zalo

	return zalo.goi_api(*a, **k)


def _doc_mau(ma):
	from vagabond import zalo

	return zalo.doc_mau(ma)


def _gui_mau(*a):
	from vagabond import zalo

	return zalo.gui_mau(*a)


def tat_ca_mau():
	"""Mọi mẫu của OA, đi hết các trang. Trả (danh sách, đủ chưa, câu lỗi)."""
	ra, thay = [], set()
	for i in range(TRANG_TOI_DA):
		j = _goi("GET", "/template/all", {"offset": i * MOI_TRANG, "limit": MOI_TRANG})
		if j.get("error") != 0:
			return ra, False, cau_loi(j)
		dong = j.get("data") or []
		# Mẫu mới tạo giữa hai lượt đẩy danh sách xuống một dòng: bỏ dòng lặp.
		for x in dong:
			if x.get("templateId") not in thay:
				thay.add(x.get("templateId"))
				ra.append(x)
		if len(dong) < MOI_TRANG:
			return ra, True, ""
	return ra, False, "Zalo có nhiều mẫu hơn số màn này đọc được."


KHOA_NHO = "vgb_mau_zalo_ds"


def _mau_nho(moi):
	"""Danh sách cho màn: mở màn thì hỏi Zalo (`moi`), bấm chip lọc thì dùng lại bản 3 phút, khỏi chờ."""
	if not moi:
		c = frappe.cache().get_value(KHOA_NHO)
		if c:
			return c["ds"], True, ""
	zalo, du, loi = tat_ca_mau()
	if du:
		frappe.cache().set_value(KHOA_NHO, {"ds": zalo}, expires_in_sec=180)
	return zalo, du, loi


def _dung_o():
	"""{mã mẫu: [chỗ đang dùng]}: mọi ô mã mẫu trong Cài đặt và mọi kịch bản tin tự động."""
	from vagabond import zalo_kich_ban as zk

	ra = {}
	for f in frappe.get_meta("Vagabond Settings").fields:
		if f.fieldname.startswith("zns_template_"):
			ma = str(frappe.db.get_single_value("Vagabond Settings", f.fieldname) or "").strip()
			if ma:
				ra.setdefault(ma, []).append(ten_cho_dung(f.label or f.fieldname))
	ten = {k["ma"]: k["ten"] for k in zk.KICH_BAN}
	for r in frappe.get_all(zk.DT_KB, fields=["ma", "ma_mau"], limit_page_length=0):
		if r.get("ma_mau") and r.get("ma") in ten:
			ra.setdefault(str(r["ma_mau"]).strip(), []).append(ten[r["ma"]])
	return ra


@frappe.whitelist()
def ds(tt="", dung="", ky="", tu="", den="", tim="", moi=1):
	"""Danh sách mẫu, trạng thái đọc thẳng từ Zalo lúc mở màn. Không gửi tin, không tốn tiền."""
	from frappe.utils import nowdate
	from vagabond import crm
	from vagabond.khung.cong_cu_ds import khoang_ky

	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("MAUZL", lambda: _quyen())
	zalo, du, loi = _mau_nho(str(moi) != "0")
	luu = frappe.get_all(DT, fields=["name", "ten_mau", "trang_thai", "ma_mau", "creation"], limit_page_length=0)
	dong = gop_dong(zalo, luu, _dung_o())
	a, b = khoang_ky(ky, nowdate(), tu, den)
	hien, dem_tt, dem_dung = loc_dong(dong, tt, dung, a, b, tim)
	return {"ds": hien, "dem_tt": dem_tt, "dem_dung": dem_dung, "tong": len(dong), "du": 1 if du else 0, "loi": loi,
		"trang_thai": [{"k": k, "ten": t} for k, t in TRANG_THAI], "sua": 1 if crm._co(crm.CRM_LAP) else 0}


@frappe.whitelist()
def xem(ma=None):
	"""Một mẫu trên Zalo: trạng thái, lý do, giá, ô tự điền kèm dữ liệu mẫu để gửi thử."""
	from vagabond import crm, zalo_kich_ban as zk

	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("MAUZL", lambda: _quyen())
	ma = _ma(ma)
	d = _doc_mau(ma)
	if not d.get("ok"):
		frappe.throw("Chưa đọc được mẫu %s: %s" % (ma, d.get("loi") or "Zalo không trả lời"))
	j = _goi("GET", "/template/sample-data", {"template_id": ma})
	mau = j.get("data") if j.get("error") == 0 and isinstance(j.get("data"), dict) else {}
	nhan = {x["ten"]: x["nhan"] for x in O_SAN}
	for p in d["tham_so"]:
		v = mau.get(p["name"])
		p["nhan"] = nhan.get(p["name"], "")
		p["vd"] = str(zk.MAU_THU.get(p["name"], "") if v is None else v)
	ban = frappe.db.get_value(DT, {"ma_mau": ma}, "name") or ""
	return {"ma": ma, "ten": d["ten"], "tt": d["trang_thai"], "trang_thai": ten_trang_thai(d["trang_thai"]), "ly_do": d["ly_do"],
		"gia": d["gia_sdt"], "loai": _ten_loai(d["tag"]), "xem_truoc": d["xem_truoc"] if str(d["xem_truoc"]).startswith("https://") else "",
		"tham_so": d["tham_so"], "dung": _dung_o().get(ma) or [], "ban": ban, "sua": 1 if crm._co(crm.CRM_LAP) else 0,
		"sdt": (frappe.db.get_value("User", frappe.session.user, "mobile_no") or "") if crm._co(crm.CRM_LAP) else ""}


def _ten_loai(tag):
	t = str(tag or "").upper().replace("IN_", "")
	return {"1": "Giao dịch", "TRANSACTION": "Giao dịch", "2": "Chăm sóc", "CUSTOMER_CARE": "Chăm sóc",
		"3": "Khuyến mãi", "PROMOTION": "Khuyến mãi"}.get(t, "")


def _ma(v):
	ma = str(v or "").strip()
	if not ma.isdigit():
		frappe.throw("Chưa chọn mẫu tin Zalo.")
	return ma


@frappe.whitelist()
def gui_thu(ma=None, sdt=None, du_lieu=None):
	"""Gửi MỘT tin thật theo mẫu đã duyệt vào số người bấm nhập. Tính phí như tin thật."""
	from vagabond import zalo_kich_ban as zk
	from vagabond.lib import sdt84

	_quyen(False)
	ma = _ma(ma)
	so = sdt84(sdt)
	if not so:
		frappe.throw("Số điện thoại chưa đúng. Nhập số di động 10 số.")
	dl = json.loads(du_lieu) if isinstance(du_lieu, str) else (du_lieu or {})
	if not isinstance(dl, dict):
		dl = {}
	d = _doc_mau(ma)
	if not d.get("ok"):
		frappe.throw("Chưa đọc được mẫu %s: %s" % (ma, d.get("loi") or "Zalo không trả lời"))
	if d["trang_thai"] != "ENABLE":
		frappe.throw("Mẫu này đang ở trạng thái %s nên chưa gửi thử được." % ten_trang_thai(d["trang_thai"]))
	data, thieu = zk.du_lieu_mau(dl, d["tham_so"])
	if thieu:
		frappe.throw("Điền đủ các ô: %s." % ", ".join(thieu))
	j = _gui_mau(_cfg(), so, ma, data, "vgb-thu-%s-%s" % (ma, frappe.generate_hash(length=8)))
	m, cau = zk.y_nghia_loi(j)
	return {"ok": 1 if m == 0 else 0, "loi": cau, "sdt": zk.che_sdt(so)}


def _cfg():
	from vagabond.lib import cfg

	return cfg()


# ------------------------------------------------------------- soạn và gửi duyệt

def _ra_ban(doc):
	return {"name": doc.name, "trang_thai": doc.trang_thai, "ma_mau": doc.ma_mau or "", "ket_qua": doc.ket_qua or "",
		"modified": str(doc.modified), "mau": chuan_mau(json.loads(doc.noi_dung or "{}"))}


def _danh_muc():
	return {"loai_tin": LOAI_TIN, "kieu": KIEU_O, "o_san": O_SAN, "nut": NUT}


@frappe.whitelist()
def mo_ban(name=None):
	"""Mở một bản soạn (hoặc bản trống) kèm các danh mục của màn soạn."""
	_quyen(False)
	ra = {"danh_muc": _danh_muc(), "ban": None}
	if name:
		if not frappe.db.exists(DT, name):
			frappe.throw("Không còn bản soạn này.")
		ra["ban"] = _ra_ban(frappe.get_doc(DT, name))
	return ra


def _khoa_ban(name):
	"""Khoá một bản soạn rồi MỚI đọc: hai người cùng bấm thì người sau thấy bản mới nhất."""
	if not frappe.db.exists(DT, name):
		frappe.throw("Không còn bản soạn này.")
	return frappe.get_doc(DT, name, for_update=True)


def _chan_sua(doc, modified):
	if doc.trang_thai == DANG_GUI:
		frappe.throw("Mẫu này đang gửi dở, chưa rõ Zalo đã nhận chưa. Bấm Hỏi lại Zalo trước.")
	if modified and str(modified) != str(doc.modified):
		frappe.throw("Mẫu vừa được người khác sửa. Mở lại để xem bản mới nhất.")


def _chan_khong_tu_choi(doc):
	"""Bản đã lên Zalo chỉ sửa được khi Zalo từ chối; mẫu đang chờ hay đã duyệt thì câu chữ là cố định."""
	if not doc.ma_mau:
		return
	d = _doc_mau(doc.ma_mau)
	if not d.get("ok"):
		frappe.throw("Chưa hỏi được Zalo: %s" % (d.get("loi") or "Zalo không trả lời"))
	if d["trang_thai"] != "REJECT":
		frappe.throw("Zalo chỉ cho sửa mẫu bị từ chối. Mẫu này đang ở trạng thái %s." % ten_trang_thai(d["trang_thai"]))


@frappe.whitelist()
def luu_ban(name=None, mau=None, modified=None):
	"""Lưu nháp. Chưa gửi gì cho Zalo, câu chữ còn thiếu vẫn lưu được."""
	_quyen(False)
	m = chuan_mau(json.loads(mau) if isinstance(mau, str) else mau)
	if name:
		doc = _khoa_ban(name)
		_chan_sua(doc, modified)
		_chan_khong_tu_choi(doc)
	else:
		doc = frappe.new_doc(DT)
		doc.trang_thai = NHAP
	doc.ten_mau = m["ten_mau"][:140]
	doc.noi_dung = json.dumps(m, ensure_ascii=False)
	doc.save(ignore_permissions=True)
	return dict(_ra_ban(doc), loi=loi_mau(m))


@frappe.whitelist()
def xoa_ban(name=None, modified=None):
	"""Xoá bản nháp chưa từng gửi Zalo."""
	_quyen(False)
	doc = _khoa_ban(name)
	if doc.ma_mau or doc.trang_thai != NHAP:
		frappe.throw("Mẫu đã gửi Zalo thì không xoá được ở đây.")
	_chan_sua(doc, modified)
	doc.delete(ignore_permissions=True)
	return {"ok": 1}


def _logo():
	"""media_id của logo nền sáng và nền tối. Tải lên một lần rồi nhớ một ngày."""
	import hashlib

	ra = []
	for ten in ("logo-zns-sang.png", "logo-zns-toi.png"):
		with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "public", "images", ten), "rb") as f:
			b = f.read()
		khoa = "vgb_zns_logo_" + hashlib.sha256(b).hexdigest()[:16]
		mid = frappe.cache().get_value(khoa)
		if not mid:
			j = _goi("POST", "/upload/image", tep=(ten, b, "image/png"))
			mid = (j.get("data") or {}).get("media_id") if j.get("error") == 0 else None
			if not mid:
				frappe.throw("Chưa tải được logo lên Zalo nên chưa gửi mẫu. " + cau_loi(j))
			frappe.cache().set_value(khoa, mid, expires_in_sec=86400)
		ra.append(mid)
	return ra


def cat_hinh(b):
	"""Ảnh bất kỳ -> JPG đúng khung 16:9, cắt giữa, dưới 500 KB. THUẦN."""
	import io

	from PIL import Image, ImageOps

	a = ImageOps.exif_transpose(Image.open(io.BytesIO(b)))
	if a.mode != "RGB":
		# Nền trong suốt thành trắng, không thành đen.
		a = a.convert("RGBA")
		nen = Image.new("RGB", a.size, "white")
		nen.paste(a, mask=a.getchannel("A"))
		a = nen
	a = ImageOps.fit(a, (ANH_RONG, ANH_CAO), Image.LANCZOS)
	for q in (90, 80, 70, 55, 40):
		ra = io.BytesIO()
		a.save(ra, "JPEG", quality=q, optimize=True)
		if ra.tell() <= ANH_NANG:
			break
	return ra.getvalue()


def _hinh(url):
	"""media_id của hình đầu tin. Chỉ đọc tệp công khai đã tải lên app."""
	ten = frappe.db.get_value("File", {"file_url": url, "is_private": 0}, "name")
	if not ten:
		frappe.throw("Không thấy hình đầu tin trên hệ thống. Bấm Đổi hình, chọn lại ảnh rồi gửi.")
	try:
		# encodings=[]: Frappe tự đổi ảnh nhỏ thành chữ nếu giải mã được, Pillow cần byte gốc.
		b = cat_hinh(frappe.get_doc("File", ten).get_content(encodings=[]))
	except Exception:
		frappe.throw("Không đọc được hình đầu tin. Bấm Đổi hình, chọn ảnh PNG, JPG hoặc WebP khác rồi gửi.")
	j = _goi("POST", "/upload/image", tep=("hinh-dau-tin.jpg", b, "image/jpeg"))
	mid = (j.get("data") or {}).get("media_id") if j.get("error") == 0 else None
	if not mid:
		frappe.throw("Chưa tải được hình đầu tin lên Zalo nên chưa gửi mẫu. " + cau_loi(j))
	return mid


def _xong(doc, tt, ket_qua, ma_mau=None):
	doc.trang_thai = tt
	doc.ket_qua = ket_qua[:500]
	if ma_mau:
		doc.ma_mau = str(ma_mau)
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	return _ra_ban(doc)


def _do_lai(doc):
	"""Lượt gửi trước mất mạng: hỏi Zalo đã nhận chưa. Trả bản đã chốt, hoặc None là Zalo CHƯA nhận."""
	if doc.ma_mau:
		d = _doc_mau(doc.ma_mau)
		if not d.get("ok"):
			frappe.throw("Chưa hỏi được Zalo: %s" % (d.get("loi") or "Zalo không trả lời"))
		return None if d["trang_thai"] == "REJECT" else _xong(doc, DA_GUI, "Zalo đã nhận bản sửa.")
	zalo, du, loi = tat_ca_mau()
	trung = [z for z in zalo if _chu(z.get("templateName")) == doc.ten_mau and z.get("templateId")]
	if trung:
		return _xong(doc, DA_GUI, "Zalo đã nhận mẫu.", trung[0]["templateId"])
	if not du:
		frappe.throw("Chưa hỏi được Zalo: %s" % loi)
	return None


@frappe.whitelist()
def hoi_lai(name=None):
	"""Nút Hỏi lại Zalo của bản gửi dở."""
	_quyen(False)
	doc = _khoa_ban(name)
	if doc.trang_thai != DANG_GUI:
		return _ra_ban(doc)
	from frappe.utils import now_datetime, time_diff_in_seconds

	if doc.luc_gui and time_diff_in_seconds(now_datetime(), doc.luc_gui) < CHO_GUI_GIAY:
		frappe.throw("Lượt gửi vừa bắt đầu. Đợi 2 phút rồi hỏi lại.")
	kq = _do_lai(doc)
	if kq:
		return kq
	return _xong(doc, DA_GUI if doc.ma_mau else NHAP, "Zalo chưa nhận lượt gửi trước. Bấm Gửi Zalo duyệt để gửi lại.")


@frappe.whitelist()
def gui_duyet(name=None, modified=None):
	"""Gửi bản soạn cho Zalo duyệt: mẫu mới thì tạo, mẫu bị từ chối thì sửa và gửi lại."""
	from frappe.utils import now_datetime

	_quyen(False)
	doc = _khoa_ban(name)
	_chan_sua(doc, modified)
	m = chuan_mau(json.loads(doc.noi_dung or "{}"))
	loi = loi_mau(m)
	if loi:
		# Câu có thể chứa <ten_khach>: đổi sang ngoặc vuông để hộp báo không nuốt như thẻ HTML.
		frappe.throw("Mẫu chưa gửi được. " + " ".join(loi).replace("<", "[").replace(">", "]"))
	_chan_khong_tu_choi(doc)
	if not doc.ma_mau:
		zalo, du, loi_ds = tat_ca_mau()
		if not du:
			frappe.throw("Chưa đọc được danh sách mẫu trên Zalo: %s" % loi_ds)
		if any(_chu(z.get("templateName")) == m["ten_mau"] for z in zalo):
			frappe.throw("Trên Zalo đã có mẫu tên này. Đặt tên khác rồi gửi.")
		if frappe.db.exists(DT, {"ten_mau": m["ten_mau"], "trang_thai": DANG_GUI, "name": ["!=", doc.name]}):
			frappe.throw("Một mẫu cùng tên đang gửi dở. Đặt tên khác rồi gửi.")
	hinh = _hinh(m["anh"]) if m["anh"] else ""
	sang, toi = ("", "") if hinh else _logo()
	truoc = doc.trang_thai
	doc.trang_thai = DANG_GUI
	doc.luc_gui = now_datetime()
	doc.nguoi_gui = frappe.session.user
	doc.lan_gui = int(doc.lan_gui or 0) + 1
	doc.save(ignore_permissions=True)
	# Ghi chắc "Đang gửi" TRƯỚC khi gọi ra ngoài: máy chủ chết giữa chừng thì
	# lần sau hỏi lại Zalo chứ không gửi trùng.
	frappe.db.commit()
	j = _goi("POST", "/template/edit" if doc.ma_mau else "/template/create",
		than=goi_zalo(m, sang, toi, "%s-%d" % (doc.name, doc.lan_gui), doc.ma_mau or "", hinh))
	doc = _khoa_ban(name)
	if j.get("error") == 0:
		ma = (j.get("data") or {}).get("template_id") or doc.ma_mau
		if ma:
			return dict(_xong(doc, DA_GUI, "Zalo đã nhận, đang chờ duyệt.", ma), ok=1)
		j = {"error": -1, "da_gui": 1, "message": "Zalo nhận nhưng không trả mã mẫu"}
	if j.get("error") == -1 and j.get("da_gui"):
		doc.ket_qua = "Chưa rõ Zalo đã nhận chưa. Đợi 2 phút rồi bấm Hỏi lại Zalo."
		doc.save(ignore_permissions=True)
		frappe.db.commit()
		return dict(_ra_ban(doc), ok=0, loi_gui=doc.ket_qua)
	kq = _xong(doc, truoc, cau_loi(j))
	return dict(kq, ok=0, loi_gui=kq["ket_qua"])


@frappe.whitelist()
def doc_ban(name=None):
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o('MAUZL', lambda: _quyen(False))
	if not name or not frappe.db.exists(DT, name):
		frappe.throw('Không còn bản soạn này.')
	return {'ban': _ra_ban(frappe.get_doc(DT, name)), 'sua': 0}
