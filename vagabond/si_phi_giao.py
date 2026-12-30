# -*- coding: utf-8 -*-
"""Phí giao của đơn sỉ web: đơn từ 3 triệu miễn phí, đơn dưới thu theo quãng đường.

Anh Việt 30/12/2026: "phải thu thêm tiền ship cho đơn hàng sỉ mà tổng giá trị dưới 3 triệu. Còn
trên 3 triệu thì sẽ miễn phí ship". Anh chọn cách thu "Theo quãng đường, như web bán lẻ".

Luật:
1. So trên tổng tiền hàng đã gồm VAT, là số quán thấy trên đơn. Đúng 3 triệu là miễn phí. Không xét
   bán kính 7 km của khách lẻ.
2. Phí là MỘT dòng món dịch vụ phi_giao.MA_PHI_GIAO trên phiếu đặt, nên QR, công nợ, VAT, hoá đơn tự
   theo. banh_si.tom_tat tách dòng này ra ô phi_giao: danh sách món, số cái, vận đơn, Bếp chỉ có bánh.
3. Quán thấy số phí trước khi gửi. Phí tính lại lúc gửi khác số quán đã thấy thì trả số mới cho quán
   xem lại, không âm thầm thu số khác.
4. Hãng giao chưa báo được phí thì vẫn nhận đơn, Sales điền phí trong đơn. Không chặn quán đặt hàng.
5. Đơn đặt trước bản này không có khoá phi_giao trong dữ liệu đơn: giữ nguyên, không thu thêm.
"""

import json

O_CAI_DAT = "si_mien_phi_giao_tu"
NGUONG_MAC_DINH = 3000000
PHI_TOI_DA = 5000000
GIO_BAO_PHI = "09:00:00"  # quán chỉ chọn ngày; hãng tính giá theo giờ nên hỏi một giờ cố định


# ---------------------------------------------------------------- phép thuần

def nguong_tu_o(v):
	"""Mức miễn phí từ ô cài đặt: chưa điền là 3.000.000, số 0 là mọi đơn sỉ miễn phí giao. THUẦN."""
	if v is None or str(v).strip() == "":
		return NGUONG_MAC_DINH
	try:
		x = int(float(v))
	except (TypeError, ValueError):
		return NGUONG_MAC_DINH
	return x if x >= 0 else NGUONG_MAC_DINH


def quyet(tien_hang, nguong, bao_phi):
	"""{trang_thai: mien_phi | chinh_xac | chua_ro, phi: số hoặc None, nguong}. THUẦN.
	Cùng một hàm quyết với web bán lẻ; ở đó mức 0 là tắt miễn phí nên mức 0 của đơn sỉ xét riêng."""
	from vagabond.don_web import quyet_phi_giao

	if nguong == 0:
		return {"trang_thai": "mien_phi", "phi": 0, "nguong": 0}
	# Bỏ cờ bán kính của khách lẻ nếu có: đơn sỉ đủ mức là miễn phí, xa gần như nhau.
	bao = {k: v for k, v in (bao_phi or {}).items() if k != "ngoai_km_mien_phi"}
	q = quyet_phi_giao(tien_hang, nguong, False, bao)
	return {"trang_thai": q["trang_thai"], "phi": q["phi_khach"], "nguong": nguong}


def quan_da_thay(raw, q):
	"""Số phí quán đang thấy có đúng số sắp thu không. raw là đơn quán gửi. THUẦN.
	Miễn phí thì không cần xem lại. Trang cũ còn mở không gửi ô phi_giao: chỉ nhận khi không thu đồng nào."""
	if q["trang_thai"] == "mien_phi":
		return True
	thay = (raw or {}).get("phi_giao")
	if q["trang_thai"] == "chua_ro":
		return thay is None
	try:
		return thay is not None and not isinstance(thay, bool) and int(thay) == q["phi"]
	except (TypeError, ValueError):
		return False


def tach_dong(dong):
	"""Dòng của phiếu đặt -> (các dòng bánh, tổng phí giao). THUẦN."""
	from vagabond.phi_giao import la_phi_giao

	return [d for d in dong if not la_phi_giao(d["ma"])], sum(d["tien"] for d in dong if la_phi_giao(d["ma"]))


def trang_thai_phi(luu, phi):
	"""Ô phi_tt của đơn cho màn hình: "" (đơn trước luật này), mien_phi, co_phi, chua_ro. THUẦN.
	luu: khoá phi_giao trong dữ liệu đơn."""
	if phi > 0:
		return "co_phi"
	if not isinstance(luu, dict):
		return ""
	return "chua_ro" if luu.get("trang_thai") == "chua_ro" else "mien_phi"


def cau_nhac(tien_hang, phi, mien_phi, nguong):
	"""Câu nhắc trên thẻ Tạo đơn khi Sales lên đơn hộ quán sỉ. Rỗng là đã đúng luật. THUẦN."""
	muc = "{:,}".format(int(nguong)).replace(",", ".")
	thu = not mien_phi and phi > 0
	if tien_hang >= nguong:
		return "Đơn sỉ từ %s đ được miễn phí giao. Bật Miễn phí giao hàng." % muc if thu else ""
	return "" if thu else "Đơn sỉ dưới %s đ có thu phí giao. Bấm Tra phí%s." % (muc, " và tắt Miễn phí giao hàng" if mien_phi else "")


def chuan_phi(v):
	"""Số phí Sales gõ. THUẦN."""
	s = str(int(v)) if isinstance(v, (int, float)) else str(v or "").strip().replace(".", "")
	if not s.isdigit() or int(s) > PHI_TOI_DA:
		raise ValueError("Phí giao là số tiền từ 0 tới 5.000.000 đ.")
	return int(s)


# ---------------------------------------------------------------- chạm hệ

import frappe  # noqa: E402
from frappe.rate_limiter import rate_limit  # noqa: E402
from frappe.utils import flt  # noqa: E402


def _bs():
	from vagabond import banh_si

	return banh_si


def _doc_o():
	"""Giá trị thô của ô, chưa từng lưu thì None. Không qua lib.cfg_o vì hàm đó đổi số 0 thành rỗng."""
	ds = frappe.db.sql("select value from `tabSingles` where doctype=%s and field=%s", ("Vagabond Settings", O_CAI_DAT))
	return ds[0][0] if ds else None


def nguong():
	return nguong_tu_o(_doc_o())


def nhac_the(p):
	"""Thẻ Tạo đơn có món tính giá sỉ, giao tận nơi: nhắc theo cùng mức miễn phí của đơn web."""
	from vagabond.hop_thu_thuan import tinh_tong

	if p.get("tai_quay") or not any(x.get("gia_si") for x in p.get("mon") or []):
		return ""
	t = tinh_tong(p["mon"], p.get("phi_giao"), p.get("mien_phi"), p.get("giam"), 0)
	return cau_nhac(t["tien_mon"] - t["giam"], t["phi_khach"], int(p.get("mien_phi") or 0), nguong())


def gieo_mac_dinh():
	"""Ghi sẵn 3.000.000 vào Cài đặt có từ trước, để lần lưu trên Desk không biến ô trống thành 0."""
	if _doc_o() is not None:
		return False
	frappe.db.sql("insert into `tabSingles` (doctype, field, value) values (%s, %s, %s)",
		("Vagabond Settings", O_CAI_DAT, str(NGUONG_MAC_DINH)))
	return True


def bao(khach, giao, ngay):
	"""Hỏi phí tới nơi giao của đơn, cùng cửa báo phí với web bán lẻ. Hỏng thì {ok: 0}, không ném lỗi.
	Địa chỉ đã có trong sổ của quán thì dùng toạ độ đã lưu."""
	from vagabond import giao_hang, si_van_don

	noi = si_van_don.noi_bao_phi(khach, giao)
	if not noi.get("dia_chi"):
		return {"ok": 0, "ly_do": "chua_co_dia_chi"}
	try:
		return giao_hang.phi_giao(addr=noi["dia_chi"], lat=noi.get("lat") or None, lng=noi.get("lng") or None,
			luc_giao="%sT%s" % (ngay, GIO_BAO_PHI)) or {"ok": 0}
	except Exception as e:
		from vagabond.loi_csdl import chet_giao_dich

		if chet_giao_dich(e):
			raise
		frappe.log_error(title="Đơn sỉ: chưa báo được phí giao", message=frappe.get_traceback())
		return {"ok": 0, "ly_do": "loi"}


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=120, seconds=600)  # phi_giao bên trong cũng đếm vào cùng khoá: mỗi lần hỏi là hai lượt
def bao_phi(giao, ngay):
	"""Trang khách sỉ hỏi phí giao trước khi gửi đơn. Mức miễn phí trang tự so với tổng tiền hàng,
	máy chủ quyết lại lúc gửi. phi rỗng là hãng chưa báo được, Sales báo phí sau."""
	from vagabond import si_van_don

	bs = _bs()
	bs._khong_cache()
	kh, _ly = bs._khach_phien()
	if not kh:
		frappe.throw("Phiên đăng nhập đã hết. Đăng nhập lại bằng số Zalo.")
	d = bs.ngay_iso(ngay)
	try:
		g = si_van_don.chuan_giao(json.loads(giao) if isinstance(giao, str) else giao)
	except (TypeError, ValueError):
		g = {}
	if not g or not d:
		return {"ok": 1, "phi": None}
	# Mức 1 đồng, tiền hàng 0: luôn dưới mức, chỉ lấy số phí hãng báo.
	return {"ok": 1, "phi": quyet(0, 1, bao(kh.name, g, d.isoformat()))["phi"]}


def dong_phieu(phi):
	"""Dòng phí giao của phiếu đặt: số lượng 1, đơn giá bằng số tiền (Loan Anh 18/09/2026)."""
	from vagabond import ban_hang

	return {"item_code": ban_hang._item_phi_giao(), "qty": 1, "rate": phi, "price_list_rate": phi}


def _don_sua_duoc(name):
	"""Khoá và đọc đơn cho hai cửa điền phí. Trả (tóm tắt, dữ liệu đơn)."""
	bs = _bs()
	bs._kiem_quyen_sales()
	bs._khoa_don(name)
	t = bs.tom_tat(name, khoa=True)
	if t["trang_thai"] not in ("cho_tt", "cho_giao") or bs._phieu_giao_cua(name, khoa=True):
		frappe.throw("Đơn %s đã giao hoặc đã huỷ, không đổi phí giao." % t["ma"])
	dl = json.loads(frappe.db.get_value(bs.SO, name, "vgb_si_du_lieu", for_update=True) or "{}")
	if not t["phi_tt"]:
		frappe.throw("Đơn %s đặt trước khi có phí giao đơn sỉ, giữ nguyên như đã báo quán." % t["ma"])
	return t, dl


@frappe.whitelist()
def goi_y(name):
	"""Sales mở ô Phí giao: phí hãng báo cho địa chỉ đang có của đơn, và luật miễn phí của đơn."""
	from vagabond import si_van_don

	bs = _bs()
	bs._kiem_quyen_sales()
	t = bs.tom_tat(name)
	giao = si_van_don.giao_cua_don(t["ma_khach"], si_van_don._du_lieu(name))
	return quyet(t["tien_hang"], nguong(), bao(t["ma_khach"], giao, t["ngay_hen"] or t["ngay"]))


@frappe.whitelist(methods=["POST"])
def dat_phi(name, phi):
	"""Sales điền hoặc đổi phí giao của đơn chưa giao. Đổi trên phiếu đặt qua cửa Update Items của
	ERPNext nên mã QR, tổng đơn, hoá đơn về sau đều theo số mới. Không ghi sổ kế toán."""
	from erpnext.controllers.accounts_controller import update_child_qty_rate

	from vagabond import si_van_don
	from vagabond.sua_don_thuan import dong_cap_nhat
	from vagabond.thu_tien import nang_quyen_lap_phieu

	bs = _bs()
	try:
		moi = chuan_phi(phi)
	except ValueError as e:
		frappe.throw(str(e))
	t, dl = _don_sua_duoc(name)
	tong = t["tien_hang"] + moi
	da_thu = sum(p["so_tien"] for p in t["phieu"])
	if tong < da_thu:
		frappe.throw("Quán đã chuyển %s, nhiều hơn tổng đơn sau khi đổi phí. Giữ phí cũ, phần dư xử ở màn Hoàn tiền." % bs.vnd(da_thu))
	if moi != t["phi_giao"]:
		so = frappe.get_doc(bs.SO, name)
		dong = [{"item_code": d.item_code, "qty": d.qty, "rate": d.rate, "delivery_date": str(d.delivery_date)}
			for d in so.items if not _la_phi(d.item_code)]
		if moi:
			dong.append(dict(dong_phieu(moi), delivery_date=str(so.delivery_date)))
		with nang_quyen_lap_phieu():
			update_child_qty_rate(bs.SO, json.dumps(dong_cap_nhat(dong, [{"name": d.name, "item_code": d.item_code} for d in so.items])), name)
		so.reload()
		co = flt(so.rounded_total) or flt(so.grand_total)
		if abs(co - tong) > bs.LECH:
			frappe.throw("Tổng đơn sau khi đổi phí là %s, cần %s. Chưa lưu, báo quản trị hệ thống." % (bs.vnd(co), bs.vnd(tong)))
	frappe.db.set_value(bs.SO, name, "vgb_si_du_lieu", json.dumps(dict(dl, phi_giao={"trang_thai": "sales", "phi": moi,
		"nguong": (dl.get("phi_giao") or {}).get("nguong")}), ensure_ascii=False), update_modified=False)
	frappe.get_doc(bs.SO, name).add_comment("Comment", "Phí giao: %s thành %s." % (
		"chưa báo" if t["phi_tt"] == "chua_ro" else bs.vnd(t["phi_giao"]), bs.vnd(moi)))
	nhac = si_van_don.dong_bo_kem(name)
	frappe.db.commit()
	don = bs.tom_tat(name)
	if don["tra_truoc"] and don["con_lai"] > 0:
		nhac = (nhac + " " if nhac else "") + "Quán còn phải chuyển %s, gửi lại mã QR của đơn." % bs.vnd(don["con_lai"])
	return {"ok": 1, "nhac": nhac, "don": don}


def _la_phi(ma):
	from vagabond.phi_giao import la_phi_giao

	return la_phi_giao(ma)
