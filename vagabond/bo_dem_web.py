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

import json
import os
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
# v950 (Request Logs 22/12/2026 07:00-14:05 VN, sau v913): tab In store vẫn tính trong
# request 135 lượt, tổng 2.176 giây, có lượt 63 giây. Bản trên Redis mất khoảng 8 phút
# một lần (dù hạn 3 giờ), lượt kế tiếp lại tính 15 giây, các lượt sau chờ 12 giây rồi
# tính chồng. Hàm có việc nền nay ghi thêm một bản ra tệp của site: Redis mất bản thì
# đọc tệp (cùng ngày, theo tên khoá) và đi đường bản cũ như thường.
THU_MUC_TEP = "vgb_bo_dem"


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
	if ten in NEN:
		_ghi_tep(khoa, {"luc": luc, "gt": gt}, ten)


def ten_tep(khoa):
	"""THUẦN. Tên tệp bản dự phòng của một khoá (khoá có ngày nên tệp cũng theo ngày)."""
	return "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in khoa) + ".json"


def _duong_tep(khoa):
	return frappe.get_site_path("private", THU_MUC_TEP, ten_tep(khoa))


def _doc_tep(khoa):
	"""Bản dự phòng trên tệp, hoặc None (chưa có, hỏng, đọc lỗi)."""
	try:
		with open(_duong_tep(khoa), encoding="utf-8") as f:
			goi = json.load(f)
	except Exception:
		return None
	if isinstance(goi, dict) and isinstance(goi.get("luc"), (int, float)) and "gt" in goi:
		return goi
	return None


def _ghi_tep(khoa, goi, ten):
	"""Ghi bản dự phòng (ghi tệp tạm rồi đổi tên, người đọc không gặp tệp viết dở) và
	xoá tệp ngày cũ của cùng hàm. Lỗi thì bỏ qua: tệp chỉ là lớp dự phòng."""
	try:
		duong = _duong_tep(khoa)
		thu_muc = os.path.dirname(duong)
		os.makedirs(thu_muc, exist_ok=True)
		tam = "%s.%s.tam" % (duong, os.getpid())
		# Cùng bộ đổi kiểu như lúc Frappe trả JSON cho khách (Decimal ra số, ngày ra
		# chuỗi), để bản đọc từ tệp giống hệt bản khách nhận từ Redis.
		try:
			from frappe.utils.response import json_handler as doi
		except Exception:
			doi = str
		with open(tam, "w", encoding="utf-8") as f:
			json.dump(goi, f, ensure_ascii=False, default=doi)
		os.replace(tam, duong)
		# Codex #934: việc nền xếp trước nửa đêm có thể ghi bản ngày cũ SAU bản ngày mới;
		# chỉ dọn tệp của ngày CŨ HƠN khoá đang ghi (ngày dạng YYYY-MM-DD so được bằng chuỗi).
		dau = ten_tep(khoa_dem(ten, ""))[: -len(".json")]
		ngay_ghi = khoa.rsplit(":", 1)[-1]
		for tep in os.listdir(thu_muc):
			ngay_tep = tep[len(dau): -len(".json")]
			if tep.startswith(dau) and tep.endswith(".json") and ngay_tep < ngay_ghi:
				try:
					os.remove(os.path.join(thu_muc, tep))
				except Exception:
					pass
	except Exception:
		pass


def _doc_ca_hai(c, khoa, co_nen):
	"""Redis trước; hàm có việc nền mà Redis mất bản thì đọc tệp dự phòng."""
	goi, redis_song = _doc(c, khoa)
	if goi is None and co_nen:
		goi = _doc_tep(khoa)
	return goi, redis_song


def _giu_khoa(c, khoa, ex=GIAY_KHOA):
	"""True khi request này được quyền tính lại, False khi request khác đang giữ,
	None khi Redis lỗi (người gọi chọn: có bản dự phòng thì trả, không thì tính)."""
	try:
		return bool(c.set(c.make_key(khoa + ":dang_tinh"), 1, nx=True, ex=ex))
	except Exception:
		return None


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
	co_nen = ten in NEN
	try:
		c = frappe.cache()
	except Exception:
		# Codex #934: Redis hỏng hẳn thì hàm có việc nền trả bản dự phòng cùng ngày.
		goi = _doc_tep(khoa) if co_nen else None
		return goi["gt"] if goi else tinh()
	goi, redis_song = _doc_ca_hai(c, khoa, co_nen)
	if not redis_song:
		# Redis lỗi: hàm có việc nền trả bản dự phòng cùng ngày nếu có, không tính.
		return goi["gt"] if goi else tinh()
	if goi and bay() - goi["luc"] < giay:
		return goi["gt"]
	nen = bool(goi) and co_nen
	giu = _giu_khoa(c, khoa, GIAY_KHOA_NEN if co_nen else GIAY_KHOA)
	if giu is None:
		# Codex #934: Redis mất kết nối (đọc nuốt lỗi trả None, đặt khoá ném lỗi): không
		# khoá được thì mọi request sẽ cùng tính. Có bản dự phòng thì trả nó; hàng đợi
		# cũng nằm trên Redis nên không xếp việc nền. Không có bản thì tính như trước.
		if goi:
			return goi["gt"]
		giu = True
	if giu:
		giao_nen = False
		try:
			# Codex #622: giữa lúc đọc bản cũ và lúc giành khoá, request khác có thể
			# vừa tính xong, ghi bản mới và nhả khoá. Đọc lại SAU khoá; còn tươi thì
			# dùng luôn, không tính lần nữa.
			moi, _ = _doc_ca_hai(c, khoa, co_nen)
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
		goi, _ = _doc_ca_hai(c, khoa, co_nen)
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
