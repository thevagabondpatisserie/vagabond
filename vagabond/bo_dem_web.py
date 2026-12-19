"""Bộ đệm ngắn cho hàm trang khách gọi theo nhịp (v693, 26/11/2026).

Sự cố 25/11/2026: site chạm trần thời gian máy chủ của gói Frappe Cloud
(14.400 giây mỗi ngày) và trả trang "Daily usage limit reached" tới 07:00
sáng 26/11. Hai hàm khách gọi mỗi phút trên MỌI trang đặt bánh đang mở chiếm
gần 8.600 giây trong ngày: kiem_kho.con_tren_quay_web (12.205 lượt, 6.024 giây)
và kiem_banh.co_the_ban_hom_nay (12.202 lượt, 2.521 giây).

Hai hàm không nhận tham số, không đọc phiên, khách hay trình duyệt nào cũng
nhận cùng một kết quả (mọi điểm bán nằm chung trong một kết quả). Nên mỗi
nhịp chỉ cần tính một lần cho cả site. Bộ đệm CHỈ dùng cho số hiển thị; tạo
đơn kiểm tồn, giá bằng hàm riêng (ton_don_web, giu_ton_web, don_hang) không
đi qua đây.

Cách đệm:
- bản còn tươi (dưới GIAY_DEM) thì trả ngay;
- bản đã cũ: request nào giữ được khoá thì tính lại, các request khác trả
  bản cũ trong lúc chờ, không để cả loạt cùng tính một lúc;
- chưa có bản nào (đầu ngày) mà khoá đang bị giữ: chờ tối đa CHO_LANH giây
  đọc bản vừa tính, hết giờ thì tự tính;
- Redis lỗi: tính trực tiếp như khi chưa có bộ đệm;
- gọi trong việc nền, ca bench, hàm nội bộ không có request: luôn tính lại.
"""

import time

import frappe

GIAY_DEM = 30      # tuổi tối đa của bản trả ngay
GIAY_GIU = 300     # Redis giữ bản cũ để phục vụ trong lúc một request tính lại
GIAY_KHOA = 15     # khoá tính lại tự nhả nếu request giữ khoá chết giữa chừng
# v912 (nhân viên 18/12 "bấm nút, thêm món 15-20 giây"): Frappe Cloud ghi tab In store
# (con_tren_quay_web) tính lại mất 2-20 giây NGAY TRONG request khách (17:00-22:30 ngày
# 18/12: 94 lượt, 1.041 giây). Mỗi lượt giữ chỗ một luồng web của máy chủ, nên thao tác
# của nhân viên trên app phải xếp hàng chờ. Nay bản đã cũ thì request trả bản cũ ngay và
# xếp VIỆC NỀN tính lại; khoá giữ tới khi việc nền xong (tối đa GIAY_KHOA_NEN).
GIAY_KHOA_NEN = 120
NEN = {
	"con_tren_quay_web": "vagabond.kiem_kho._con_tren_quay_web_tinh",
	"co_the_ban_hom_nay": "vagabond.kiem_banh._co_the_ban_hom_nay_tinh",
}
CHO_LANH = 2.0     # chờ tối đa khi chưa có bản nào và request khác đang tính
# v913 (đo site sau deploy v912, 19/12 07:31-07:40): trang mở thưa hơn 5 phút thì bản cũ
# hết hạn GIAY_GIU, request kế tiếp lại tính 10-11 giây ngay trong request; hai request sát
# nhau thì request sau chờ CHO_LANH 2 giây rồi tự tính thêm lần nữa. Hàm có việc nền giữ
# bản cũ lâu hơn (lượt đọc bản cũ đã xếp việc nền tính lại ngay, nên khách chỉ thấy bản cũ
# một lượt), và request sau chờ request đang tính thay vì tính chồng.
GIAY_GIU_NEN = 3 * 3600
CHO_LANH_NEN = 12.0
BUOC_CHO = 0.1


def khoa_dem(ten, ngay):
	"""THUẦN. Khoá Redis của một hàm trong một ngày (đổi ngày là khoá mới)."""
	return "vgb_bo_dem_web:%s:%s" % (ten, ngay)


def _doc(c, khoa):
	try:
		# expires=True: đọc thẳng Redis, không dùng bản nhớ tạm trong request
		# (bản nhớ tạm giữ cả None, vòng chờ sẽ không bao giờ thấy bản mới).
		goi = c.get_value(khoa, expires=True)
	except Exception:
		return None, False
	if isinstance(goi, dict) and "luc" in goi and "gt" in goi:
		return goi, True
	return None, True


def giay_giu(ten):
	"""THUẦN. Redis giữ bản cũ của hàm này bao lâu."""
	return GIAY_GIU_NEN if ten in NEN else GIAY_GIU


def _ghi(c, khoa, gt, luc, ten=None):
	try:
		c.set_value(khoa, {"luc": luc, "gt": gt}, expires_in_sec=giay_giu(ten))
	except Exception:
		pass


def _giu_khoa(c, khoa, ex=GIAY_KHOA):
	"""True khi request này được quyền tính lại. Redis lỗi thì cho tính."""
	try:
		return bool(c.set(c.make_key(khoa + ":dang_tinh"), 1, nx=True, ex=ex))
	except Exception:
		return True


def _tha_khoa(c, khoa):
	try:
		c.delete(c.make_key(khoa + ":dang_tinh"))
	except Exception:
		pass


def qua_bo_dem(ten, tinh, giay=GIAY_DEM, bay=None, ngu=None):
	"""Trả kết quả tinh() đã đệm cho request web. bay, ngu: đồng hồ và hàm
	ngủ, chỉ ca kiểm truyền vào."""
	if getattr(frappe.local, "request", None) is None:
		return tinh()
	bay = bay or time.time
	ngu = ngu or time.sleep
	from frappe.utils import nowdate

	khoa = khoa_dem(ten, nowdate())
	try:
		c = frappe.cache()
	except Exception:
		return tinh()
	goi, redis_song = _doc(c, khoa)
	if not redis_song:
		return tinh()
	if goi and bay() - goi["luc"] < giay:
		return goi["gt"]
	co_nen = ten in NEN
	nen = bool(goi) and co_nen
	if _giu_khoa(c, khoa, GIAY_KHOA_NEN if co_nen else GIAY_KHOA):
		giao_nen = False
		try:
			# Codex #622: giữa lúc đọc bản cũ và lúc giành khoá, request khác có thể
			# vừa tính xong, ghi bản mới và nhả khoá. Đọc lại SAU khoá; còn tươi thì
			# dùng luôn, không tính lần nữa.
			moi, _ = _doc(c, khoa)
			if moi and bay() - moi["luc"] < giay:
				return moi["gt"]
			# v912: có bản cũ thì trả ngay, việc nền tính lại và nhả khoá.
			if nen and _xep_nen(ten, khoa):
				giao_nen = True
				return goi["gt"]
			ra = tinh()
			_ghi(c, khoa, ra, bay(), ten)
			return ra
		finally:
			if not giao_nen:
				_tha_khoa(c, khoa)
	if goi:
		return goi["gt"]
	tran_cho = CHO_LANH_NEN if co_nen else CHO_LANH
	# Đếm bước nguyên: cộng dồn 0,1 bằng số thực có thể lố thêm một bước.
	for _ in range(int(round(tran_cho / BUOC_CHO))):
		ngu(BUOC_CHO)
		goi, _ = _doc(c, khoa)
		if goi:
			return goi["gt"]
	return tinh()


def _xep_nen(ten, khoa):
	"""Xếp việc nền tính lại. True khi đã xếp; lỗi thì False để request tự tính như cũ."""
	try:
		frappe.enqueue("vagabond.bo_dem_web.tinh_nen", queue="short", timeout=GIAY_KHOA_NEN,
			ten=ten, khoa=khoa)
		return True
	except Exception:
		return False


def tinh_nen(ten, khoa, bay=None):
	"""Việc nền: tính lại một hàm trang khách, ghi bản mới vào bộ đệm rồi nhả khoá.
	Lỗi thì bỏ qua lượt này (bản cũ còn dùng tới GIAY_GIU; hết hạn thì request tự tính
	và lỗi hiện ra ở đó), không ghi Error Log mỗi 30 giây."""
	bay = bay or time.time
	try:
		c = frappe.cache()
	except Exception:
		return
	try:
		duong = NEN.get(ten)
		if not duong:
			return
		ra = frappe.get_attr(duong)()
		_ghi(c, khoa, ra, bay(), ten)
	except Exception:
		pass
	finally:
		_tha_khoa(c, khoa)
