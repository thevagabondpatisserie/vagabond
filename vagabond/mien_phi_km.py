"""v675 (giám đốc chốt 19/11/2026): miễn phí giao chỉ trong bán kính, mặc định
7 km tính đường thẳng từ điểm xuất hàng gần nhất (bếp hoặc cửa hàng).

Một nguồn cho cửa tạo đơn web (don_hang), cấu hình trang khách (don_web.cau_hinh)
và trang khách (kho/thuan.js trongKmMienPhi cùng luật). Phần quyết định là THUẦN.
"""

KM_MIEN_PHI_MAC_DINH = 7.0


def tu_o(v):
	"""Bán kính miễn phí giao (km) từ giá trị ô cài đặt. THUẦN.

	v675 (giám đốc chốt 19/11/2026): miễn phí giao trong bán kính 7 km tính từ
	điểm xuất hàng. Ô chưa từng điền (None, rỗng) là 7; điền 0 là KHÔNG giới
	hạn bán kính (giá trị người dùng chọn, không coi là chưa điền); số âm hay
	chữ lạ về 7."""
	if v is None or str(v).strip() == "":
		return KM_MIEN_PHI_MAC_DINH
	try:
		x = float(v)
	except (TypeError, ValueError):
		return KM_MIEN_PHI_MAC_DINH
	return x if x >= 0 else KM_MIEN_PHI_MAC_DINH


O_CAI_DAT = "mien_phi_giao_km"


def _doc_o():
	"""Giá trị thô của ô trong bảng Singles; chưa từng lưu thì None. Codex #594:
	KHÔNG đọc qua lib.cfg_o, vì cfg_o đổi số 0 (không giới hạn bán kính) thành
	chuỗi rỗng rồi bị hiểu là chưa điền (7 km)."""
	import frappe

	ds = frappe.db.sql("select value from `tabSingles` where doctype=%s and field=%s",
		("Vagabond Settings", O_CAI_DAT))
	return ds[0][0] if ds else None


def doc():
	"""Bán kính đang cài (Vagabond Settings, ô Miễn phí giao trong bán kính). Số 0
	người dùng điền được giữ nguyên là 0 (không giới hạn). Đọc hỏng thì về mặc
	định 7 km, không làm hỏng cửa nhận đơn."""
	try:
		return tu_o(_doc_o())
	except Exception:
		return KM_MIEN_PHI_MAC_DINH


def gieo_mac_dinh():
	"""Bước nâng chạy một lần (bản vá v676): site đã có Cài đặt từ trước thì ô mới
	chưa có dòng nào trong bảng Singles. Ghi sẵn 7 để lần lưu Cài đặt trên Desk
	không biến ô trống thành 0 (không giới hạn). Ô đã có giá trị (kể cả 0) thì
	giữ nguyên. Trả True khi vừa ghi."""
	import frappe

	if _doc_o() is not None:
		return False
	frappe.db.sql("insert into `tabSingles` (doctype, field, value) values (%s, %s, %s)",
		("Vagabond Settings", O_CAI_DAT, str(KM_MIEN_PHI_MAC_DINH)))
	return True


def trong(bao_phi, km_mien):
	"""Địa chỉ giao có nằm trong bán kính miễn phí không. THUẦN. km_mien 0 hay
	None là không giới hạn. Codex #594: có giới hạn mà CHƯA biết khoảng cách
	(không định vị được địa chỉ) thì KHÔNG coi là trong: không hứa miễn phí khi
	thiếu dữ liệu, phí giao do Sales báo khi xác nhận như đơn chưa báo được phí."""
	try:
		gh = float(km_mien or 0)
	except (TypeError, ValueError):
		gh = 0
	if gh <= 0:
		return True
	km = (bao_phi or {}).get("km_thang")
	try:
		return km is not None and float(km) <= gh
	except (TypeError, ValueError):
		return False


def gan_co(bao_phi, km_mien):
	"""Báo phí kèm cờ `ngoai_km_mien_phi` cho don_web.quyet_phi_giao. THUẦN.
	Không có báo phí (đơn tự lấy) thì trả nguyên."""
	if not isinstance(bao_phi, dict):
		return bao_phi
	return dict(bao_phi, ngoai_km_mien_phi=not trong(bao_phi, km_mien))


# ---------------------------------------------------------------- mức riêng của hộp theo mùa
# 28/12/2026 (anh Việt chọn): hộp Tết miễn phí giao nội thành từ 5 hộp, bánh thường giữ mức tiền.
# Đơn có cả hai thì đủ MỘT trong hai mức là miễn phí; tiền hộp không cộng vào mức tiền của bánh
# thường. Khai ở bản ghi Mùa vụ, mục Miễn phí giao theo số hộp. Trang khách (kho/thuan.js
# xetMienPhi) cùng luật. Chỉ xét lúc tạo đơn: đơn đã đặt giữ phí đã lưu.

def hop_cua_mua(mua, km=None):
	"""Mức miễn phí giao theo số hộp của một bản ghi Mùa vụ, hoặc None khi chưa khai đủ."""
	if not mua:
		return None
	ma = str(mua.get("mp_ma_hang") or "").strip()
	ten = " ".join(str(mua.get("mp_ten") or "").split())
	try:
		tu = int(mua.get("mp_tu_so") or 0)
	except (TypeError, ValueError):
		tu = 0
	if not ma or not ten or tu <= 0:
		return None
	return {"ma": ma, "tu": tu, "ten": ten, "km": doc() if km is None else km}


def hop_dang_ap():
	"""Mức theo số hộp của mùa đang bán trên web. Đọc hỏng thì None, cửa cấu hình không được ngã."""
	import frappe

	try:
		from vagabond import mua_vu

		return hop_cua_mua(mua_vu.mua_cho_web())
	except Exception:
		frappe.log_error(title="Miễn phí giao theo số hộp: không đọc được Mùa vụ", message=frappe.get_traceback())
		return None


def loi_khai_hop(ma, so, ten, cac_ma):
	"""THUẦN: câu báo khi khai thiếu mục Miễn phí giao theo số hộp. Rỗng là đủ hoặc để trống cả ba ô."""
	ma, ten = str(ma or "").strip(), str(ten or "").strip()
	try:
		so = int(so or 0)
	except (TypeError, ValueError):
		so = 0
	if not ma and not ten and not so:
		return ""
	if not ma or not ten or so <= 0:
		return "Miễn phí giao theo số hộp: điền đủ Hộp được tính, Từ số hộp và Tên hiện trên web, hoặc để trống cả ba ô."
	if ma not in set(cac_ma or ()):
		return "Miễn phí giao theo số hộp: mã %s chưa có trong bảng sản phẩm của mùa." % ma
	return ""


def xet_hop(tien_banh, giam, dong, gia, hop):
	"""THUẦN: (đủ số hộp chưa, tiền sau ưu đãi đem so với mức của bánh thường).

	dong: [{variation_id, quantity}]; gia: {mã: giá}. Ưu đãi chia đều theo tiền cho hộp và bánh thường.
	Không có hộp trong đơn, hoặc mùa không khai mức: trả đúng số cũ (tiền bánh trừ ưu đãi)."""
	tien_banh, giam = int(tien_banh or 0), int(giam or 0)
	so = tien_hop = 0
	for h in dong or []:
		if hop and h.get("variation_id") == hop["ma"]:
			sl = int(h.get("quantity") or 0)
			so += sl
			tien_hop += sl * int((gia or {}).get(hop["ma"]) or 0)
	if so <= 0:
		return False, tien_banh - giam
	thuong = max(0, tien_banh - tien_hop)
	return so >= hop["tu"], thuong - (giam * thuong // tien_banh if tien_banh > 0 else 0)


def cau_hop(hop, t):
	"""THUẦN: câu khách đọc. t là hàm chữ của sổ nhãn (khoá, mặc định, tham số)."""
	thay = {"ten": hop["ten"], "so": hop["tu"], "km": "%g" % float(hop.get("km") or 0)}
	if float(hop.get("km") or 0) > 0:
		return t("mp_hop_km", "{ten}: miễn phí giao nội thành từ {so} hộp, trong bán kính {km} km.", thay)
	return t("mp_hop", "{ten}: miễn phí giao nội thành từ {so} hộp.", thay)
