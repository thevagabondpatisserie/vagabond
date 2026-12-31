# -*- coding: utf-8 -*-
"""Một nguồn gửi mã xác thực và tin ưu đãi cho KHÁCH qua Zalo ZNS hoặc WhatsApp.

v767 (anh Việt chốt 09/12/2026, thay luật mã xác thực của 12/11): mã xác thực
đi đúng MỘT kênh do khách chọn ("Nhận mã qua Zalo" hoặc "Nhận mã qua WhatsApp"
đặt cạnh nhau trên mọi màn nhận mã). KHÔNG còn tự rơi sang WhatsApp khi Zalo
hỏng: Zalo hỏng thì màn báo khách thử nút WhatsApp. Tin ưu đãi của kịch bản
Zalo giữ đường phụ cũ (chỉ khách đã đồng ý), vì không có chỗ cho khách chọn.

Luật cũ 12/11/2026 (nay chỉ còn áp cho tin ưu đãi):
  - Với MỌI số điện thoại, kể cả số Việt Nam, luôn gửi Zalo ZNS trước. Chỉ khi
    Zalo gửi THẤT BẠI (số không có Zalo, ZNS từ chối, lỗi gọi ZNS) mới gửi
    WhatsApp. Không phải "số nước ngoài thì gửi WhatsApp": nhiều người ở Việt
    Nam không dùng Zalo.
  - Zalo gửi được thì không gửi thêm WhatsApp (không trùng hai kênh).
  - Cả hai hỏng: mã xác thực báo khách câu dễ hiểu, kỹ thuật đọc Error Log.
  - Ưu đãi chỉ gửi WhatsApp cho khách ĐÃ đồng ý nhận tin.

Mọi cửa gửi mã xác thực (dang_nhap.gui_ma cho trang thành viên, bánh sỉ, gọi
món tại bàn, ưu đãi đơn đầu; diem_otp cho mã trừ điểm) và kịch bản ưu đãi Zalo
đều đi qua đây. Kênh khách chọn đọc bằng chuan_kenh (một nguồn). Ca kiểm chốt "không còn chỗ nào tự gọi ZNS mã xác thực riêng".

Phần THUẦN trước, phần chạm hệ sau. Không nạp thư viện mạng ở đầu tệp.
"""

ZALO = "zalo"
WHATSAPP = "whatsapp"
KHONG = "khong"


# ------------------------------------------------------------------ THUẦN

def chuan_kenh(k):
	"""Kênh nhận mã khách chọn: "whatsapp" hoặc "zalo" (mặc định, kể cả giá trị
	lạ, để màn cũ chưa gửi kênh vẫn chạy như trước). THUẦN."""
	return WHATSAPP if str(k or "").strip().lower() == WHATSAPP else ZALO


def nen_gui_wa(zns_ok, wa_san_sang, dong_y=True):
	"""Có gửi WhatsApp không, theo kết quả Zalo. THUẦN."""
	return (not zns_ok) and bool(wa_san_sang) and bool(dong_y)


def che_so(so84):
	"""84703418349 -> "0703 418 349" để hiện trên màn khách (số của chính họ)."""
	x = "".join(ch for ch in str(so84 or "") if ch.isdigit())
	if x.startswith("84") and len(x) == 11:
		x = "0" + x[2:]
	return (x[:4] + " " + x[4:7] + " " + x[7:]) if len(x) == 10 else x


def noi_dung_uu_dai(ten_uu_dai, ma=None, dieu_kien=None):
	"""Tham số {{2}} của mẫu vgb_uu_dai: tên ưu đãi, kèm mã và điều kiện. THUẦN."""
	ra = str(ten_uu_dai or "").strip()
	if dieu_kien:
		ra += " (" + str(dieu_kien).strip() + ")"
	if ma:
		ra += ", mã " + str(ma).strip()
	return ra[:900]


# v772 (anh Việt chọn 10/12/2026): tin tự động khách không chọn kênh được
# (xác nhận đơn web, tin chăm sóc của kịch bản Zalo) thì Zalo hỏng RIÊNG khách
# đó mới gửi WhatsApp. Mỗi loại một mẫu UTILITY Meta duyệt, tên mẫu cố định ở
# đây; tham số đúng thứ tự {{1}}, {{2}}... trong mẫu.
BASE_BIEN_NHAN = "https://thevagabondpatisserie.com/banh/xong?token="
MAU_WA = {
	"xac_nhan_don": ("vgb_xac_nhan_don", ("ten_khach", "ma_don", "ngay_nhan", "cach_nhan", "so_tien", "trang_thai")),
	# Anh Việt 28/12/2026: "Zalo mà không gửi được thì gửi Whatsapp". Không có giá.
	"hoi_giao": ("vgb_hoi_giao", ("ten_khach", "ma_don", "ngay_giao", "khung_gio")),
	# Anh Việt 30/12/2026: gửi link theo dõi qua Zalo và WhatsApp. Người đặt có khi chuyển tiếp cho người được tặng nên không có giá.
	"dang_giao": ("vgb_dang_giao", ("ten_khach", "ma_don", "khung_gio")),
	"sau_mua": ("vgb_cam_on_don", ("ten_khach", "ma_hoa_don", "ngay_mua", "tong_tien", "diem_tich", "tong_diem", "hang")),
	"hoan_diem": ("vgb_hoan_diem", ("ten_khach", "ma_don", "diem_hoan", "tong_diem", "hang")),
	"bao_diem": ("vgb_bao_diem", ("ten_khach", "ma_khach", "tong_diem", "hang")),
	"nhac_diem": ("vgb_nhac_diem", ("ten_khach", "diem_het_han", "ngay_het_han", "tong_diem", "hang")),
	# Anh Việt 31/12/2026: "Hệ thống mà gửi Zalo không được thì gửi qua WhatsApp". Ba tin cuối còn thiếu, nút web là đường dẫn tĩnh.
	"them_ngay_sinh": ("vgb_them_ngay_sinh", ("ten_khach", "ma_khach", "hang", "tong_diem")),
	"nhac_sinh_nhat": ("vgb_nhac_sinh_nhat", ("ten_khach", "ten_dip", "ngay_sinh_nhat", "ngay_nhan", "goi_y_banh")),
	"dat_som_tet": ("vgb_dat_som_tet", ("ten_khach",)),
}
# Mẫu có nút mở trang riêng của đơn: ô giữ phần đuôi của đường dẫn.
NUT_WA = {"xac_nhan_don": "ma_xem", "hoi_giao": "ma_theo_doi", "dang_giao": "ma_theo_doi"}
# Tin mời mua: chỉ khách đã đồng ý nhận tin, và mẫu có nút trả lời nhanh "Ngừng nhận ưu đãi" ở vị trí 1 (nút 0 là đường dẫn tĩnh).
MOI_MUA_WA = ("nhac_sinh_nhat", "dat_som_tet")


def tien_chu(v):
	"""Số tiền đẹp cho tin WhatsApp (mẫu Zalo nhận số trần): 150000 -> "150.000đ". THUẦN."""
	if isinstance(v, (int, float)):
		return "{:,.0f}".format(v).replace(",", ".") + "đ"
	return str(v or "")


def tham_so_wa(loai, gt):
	"""(tên mẫu, components) của tin WhatsApp dự phòng cho loại tin này, hoặc
	("", "lý do") khi loại không có mẫu hay thiếu giá trị. Meta từ chối tham số
	rỗng nên thiếu ô nào là không gửi. THUẦN."""
	if loai not in MAU_WA:
		return "", "Loại tin này chưa có mẫu WhatsApp."
	ten_mau, o = MAU_WA[loai]
	gt = gt or {}
	thieu = [k for k in o if gt.get(k) is None or str(gt.get(k)).strip() == ""]
	nut = NUT_WA.get(loai)
	if nut and not str(gt.get(nut) or "").strip():
		thieu.append(nut)
	if thieu:
		return "", "Thiếu giá trị cho mẫu WhatsApp: " + ", ".join(thieu)
	ts = [tien_chu(gt[k]) if k == "so_tien" else " ".join(str(gt[k]).split()) for k in o]
	comp = [{"type": "body", "parameters": [{"type": "text", "text": x[:900]} for x in ts]}]
	if nut:
		comp.append({"type": "button", "sub_type": "url", "index": "0",
			"parameters": [{"type": "text", "text": str(gt[nut]).strip()}]})
	if loai in MOI_MUA_WA:
		comp.append(_wa().comp_nut_ngung())
	return ten_mau, comp


# ------------------------------------------------------------- CHẠM HỆ

def _wa():
	from vagabond import whatsapp

	return whatsapp


def wa_san_sang(c, loai):
	"""WhatsApp đủ ô để thử gửi loại tin này (otp / uu_dai)."""
	from vagabond.lib import key

	h = _wa().cau_hinh(c)
	mau = h["mau_otp"] if loai == "otp" else h["mau_uu_dai"]
	return bool(h["phone_id"] and mau and key(c, "wa_token"))


def kenh_mo(c, mau_zalo=None):
	"""Kênh nhận mã đang mở để màn hiện nút: {"zalo": 0/1, "whatsapp": 0/1}.
	`mau_zalo` là mẫu ZNS riêng của cửa đó (mã trừ điểm dùng mẫu khác)."""
	z = (c or {}).get("zns_template_otp") if mau_zalo is None else mau_zalo
	return {ZALO: 1 if str(z or "").strip() else 0, WHATSAPP: 1 if wa_san_sang(c, "otp") else 0}


def gui_otp(c, so84, ma, gui_zns, kenh=None):
	"""Gửi mã xác thực qua ĐÚNG kênh khách chọn, không rơi sang kênh kia.
	`gui_zns()` trả (được, lỗi). Trả (kênh đã gửi hoặc KHONG, lỗi Zalo, lỗi WA)."""
	import frappe

	k = chuan_kenh(kenh)
	if k == ZALO:
		ok, loi_z = gui_zns()
		if ok:
			return ZALO, "", ""
		frappe.log_error(title="Vagabond: không gửi được mã xác thực", message="Kênh khách chọn: Zalo\nZalo: %s" % loi_z)
		return KHONG, loi_z, ""
	if not wa_san_sang(c, "otp"):
		frappe.log_error(title="Vagabond: không gửi được mã xác thực", message="Kênh khách chọn: WhatsApp\nWhatsApp: chưa khai")
		return KHONG, "", "WhatsApp chưa khai"
	w = _wa()
	h = w.cau_hinh(c)
	ok_w, loi_w = w.gui_mau(c, so84, h["mau_otp"], None, h["ngon_ngu"], components=w.comp_otp(ma))
	if ok_w:
		return WHATSAPP, "", ""
	frappe.log_error(title="Vagabond: không gửi được mã xác thực", message="Kênh khách chọn: WhatsApp\nWhatsApp: %s" % loi_w)
	return KHONG, "", loi_w


def gui_uu_dai(c, so84, ten, noi_dung, han, dong_y):
	"""Đường phụ của tin ưu đãi khi Zalo đã hỏng cho riêng khách này. Chỉ gửi khi
	khách đã đồng ý nhận tin. Trả (được, lỗi)."""
	if not nen_gui_wa(False, wa_san_sang(c, "uu_dai"), dong_y):
		return False, ("khách chưa đồng ý nhận tin" if not dong_y else "WhatsApp chưa khai")
	w = _wa()
	h = w.cau_hinh(c)
	return w.gui_mau(c, so84, h["mau_uu_dai"], None, h["ngon_ngu"], components=w.comp_uu_dai(ten, noi_dung, han))


def wa_khai(c):
	"""WhatsApp đã khai số gửi và token chưa."""
	from vagabond.lib import key

	return bool(_wa().cau_hinh(c)["phone_id"] and key(c, "wa_token"))


def gui_du_phong(c, so84, loai, gt):
	"""v772: Zalo đã hỏng riêng khách này với tin tự động `loai` thì gửi mẫu
	WhatsApp tương ứng. Trả (được, lỗi). Không tự đổi kênh cho mã xác thực
	(khách chọn) hay ưu đãi (gui_uu_dai, cần đồng ý)."""
	if not wa_khai(c):
		return False, "WhatsApp chưa khai"
	w = _wa()
	h = w.cau_hinh(c)
	ten_mau, comp = tham_so_wa(loai, gt)
	if not ten_mau:
		return False, comp
	return w.gui_mau(c, so84, ten_mau, None, h["ngon_ngu"], components=comp)
