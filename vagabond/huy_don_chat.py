"""Pancake báo đơn đã huỷ: đơn lên từ Chat tư vấn khách và mã QR chưa thu của
đúng đơn phải biết, kể cả đơn tự lấy chưa có vận đơn (kiểm thử Sales 11/12/2026,
BL-13 và BL-14).

Vì sao cần mô đun riêng
-----------------------
Trước bản này, huỷ trên Pancake chỉ đi tới Van Don (van_don._theo_don_huy) và
bảng đơn huỷ (don_huy). Đơn chat (Vagabond Don Hop Thu) không có trạng thái huỷ,
Quản lý đơn hàng đặt trước chỉ biết huỷ qua Van Don, và mã QR (Vagabond Yeu Cau TT)
vẫn "Cho thanh toan". Đơn tự lấy huỷ trước lượt kéo vận đơn thì không bao giờ có
Van Don: Chat ghi Chờ khách trả, Cần chuẩn bị vẫn đếm bánh, trang QR vẫn mời
chuyển tiền.

Một nguồn: ap_huy_pancake(o) là chỗ DUY NHẤT ghi dấu huỷ cho đơn chat và huỷ mã
QR chưa thu. Hai nhịp đọc Pancake gọi nó: don_huy.dong_bo (quét theo ngày cập
nhật, 30 phút) và van_don._theo_don_huy (nhịp vận đơn). Màn đọc dấu ở ô huy_luc.

Không làm:
- Không huỷ, không sửa mã QR đã thu (Da thanh toan). Tiền về muộn vào đơn đã huỷ
  đi đường bảng Đơn huỷ (Chờ hoàn), không tự đảo sổ.
- Không tự huỷ vì thiếu vận đơn. Chỉ Pancake báo trạng thái huỷ (6, 7) mới ghi.
- Không trả tồn, không đụng chứng từ đã ghi sổ.
"""

import frappe
from frappe.utils import now_datetime

DT_DON = "Vagabond Don Hop Thu"
DT_YC = "Vagabond Yeu Cau TT"
LY_DO = "Sổ đơn báo đơn đã huỷ"


def ma_cua_don(o):
	"""THUẦN: (mã nội bộ Pancake, {các mã hiển thị}) của một đơn Pancake. Đơn chat lưu
	mã nội bộ ở don_pancake, mã QR lưu mã hiển thị ở ma_don (hop_thu_thuan.tim_don_cua_nhap,
	thanh_toan._don_pancake khớp id hoặc system_id)."""
	o = o or {}
	pid = str(o.get("id") or o.get("system_id") or "").strip()
	hien = {str(o.get(k) or "").strip() for k in ("display_id", "system_id")}
	hien.discard("")
	return pid, hien


def la_huy(o):
	"""THUẦN: Pancake báo huỷ (6) hoặc xoá (7)."""
	from vagabond.lib import PANCAKE_BO_QUA

	try:
		return int((o or {}).get("status") or 0) in PANCAKE_BO_QUA
	except (TypeError, ValueError):
		return False


def ap_huy_pancake(o, nhip="huy_don_chat", ly_do=None):
	"""Ghi dấu huỷ cho đơn chat cùng mã Pancake và huỷ mã QR CHƯA THU của đúng đơn.
	Chạy lại bao nhiêu lần cũng như một (đơn đã có dấu, mã đã huỷ thì bỏ qua). Đọc và
	ghi dưới khoá hàng. ly_do: lý do Sales chọn khi huỷ trong app (v1149), trống là Pancake báo. Trả {"don": [tên đơn chat vừa ghi], "qr": [tên mã QR vừa huỷ]}."""
	from vagabond import nhat_ky_dong_bo as nhat_ky

	ra = {"don": [], "qr": []}
	if not la_huy(o):
		return ra
	pid, hien = ma_cua_don(o)
	if not pid:
		return ra
	luc = now_datetime()
	vi_sao = "Đơn đã huỷ: %s" % str(ly_do).strip()[:90] if ly_do else LY_DO
	ma_hien = next(iter(sorted(hien)), pid)
	# Đơn ERP (phiếu đặt) huỷ theo phiếu đặt, không theo Pancake.
	for d in frappe.db.sql("""select name, ma_don, huy_luc from `tab%s` where don_pancake = %%(pid)s
			and trang_thai = 'Đã lên đơn' and ifnull(phieu_dat, '') = '' for update""" % DT_DON,
			{"pid": pid}, as_dict=True):
		if d.ma_don:
			hien.add(str(d.ma_don))
		if d.huy_luc:
			continue
		frappe.db.set_value(DT_DON, d.name, {"huy_luc": luc, "huy_ly_do": vi_sao}, update_modified=False)
		ra["don"].append(d.name)
		nhat_ky.ghi(nhip, ma_hien, DT_DON, d.name, "ghi huỷ đơn chat theo sổ đơn", "huy_luc", "", str(luc),
			ghi_chu="Đơn chat thôi đếm trong Cần chuẩn bị, Chat báo Đã huỷ.")
	if hien:
		from vagabond import hop_thu_don

		for y in frappe.db.sql("""select name, ma_don, so_tien, noi_dung_ck, creation from `tab%s` where ma_don in %%(ma)s
				and tinh_trang = 'Cho thanh toan' for update""" % DT_YC, {"ma": tuple(sorted(hien))}, as_dict=True):
			# Codex #734: khách đã chuyển (sao kê đã ghi, nhịp kiểm tiền Chat chưa kịp chạy) thì mã đó ĐÃ THU,
			# không huỷ: cùng cách sua_don._don_ma_cho. Tiền này về đơn đã huỷ nên đi bảng Đơn huỷ (Chờ hoàn).
			if hop_thu_don._sao_ke_khop(y):
				frappe.db.set_value(DT_YC, y.name, {"tinh_trang": "Da thanh toan", "tra_luc": luc})
				ra.setdefault("qr_da_thu", []).append(y.name)
				nhat_ky.ghi(nhip, y.ma_don, DT_YC, y.name, "mã QR đã thu trước lúc huỷ", "tinh_trang",
					"Cho thanh toan", "Da thanh toan", ghi_chu="Sao kê đã khớp: không huỷ mã, tiền đi bảng Đơn huỷ (Chờ hoàn).")
				continue
			frappe.db.set_value(DT_YC, y.name, {"tinh_trang": "Da huy",
				"ghi_chu": "%s lúc %s. Máy huỷ mã QR chưa thu." % (vi_sao, luc.strftime("%d/%m/%Y %H:%M"))})
			ra["qr"].append(y.name)
			nhat_ky.ghi(nhip, y.ma_don, DT_YC, y.name, "huỷ mã QR chưa thu theo sổ đơn", "tinh_trang",
				"Cho thanh toan", "Da huy", ghi_chu="Tiền về muộn vào đơn này đi bảng Đơn huỷ (Chờ hoàn).")
	return ra


def ap_huy_an_toan(o, nhip):
	"""Gọi từ nhịp đồng bộ: lỗi một đơn ghi Error Log rồi đi tiếp, không kéo đổ cả nhịp."""
	frappe.db.savepoint("huy_don_chat")
	try:
		return ap_huy_pancake(o, nhip)
	except Exception:
		frappe.db.rollback(save_point="huy_don_chat")
		frappe.log_error(frappe.get_traceback(), "huy_don_chat: ghi huỷ đơn %s" % (o or {}).get("id"))
		return {"don": [], "qr": []}


@frappe.whitelist(methods=["POST"])
def doi_soat_mot_don(ma_don=None, ap=0):
	"""Đối soát huỷ của MỘT đơn Pancake theo mã hiển thị (vd. đơn thử còn treo).
	ap=0 (mặc định) chỉ xem: đọc Pancake, trả trạng thái và những gì sẽ đổi, không ghi.
	ap=1 ghi đúng như ap_huy_pancake, có nhật ký đồng bộ. Chỉ quản lý Sales, quản trị."""
	from frappe.utils import cint

	from vagabond import cua_don, thanh_toan
	from vagabond.lib import cfg, key

	vai = set(frappe.get_roles())
	if not vai & {"System Manager", "Sales Manager"}:
		frappe.throw("Chỉ quản lý Sales hoặc quản trị đối soát huỷ đơn.", frappe.PermissionError)
	ma_don = str(ma_don or "").strip()
	if not (ma_don.isdigit() or cua_don.la_ma(ma_don)):
		frappe.throw("Nhập đúng mã đơn: đơn chỉ có chữ số, đơn ERP dạng VGB2701E0001.")
	c = cfg()
	k = key(c, "pancake_api_key")
	if not (k and c.pancake_shop_id):
		frappe.throw("Chưa đọc được sổ đơn cũ vì thiếu khoá trong Cài đặt. Báo quản trị hệ thống.")
	o = thanh_toan._don_pancake(c, k, ma_don)
	if not o:
		frappe.throw("Không tìm thấy đơn %s trong sổ đơn." % ma_don)
	pid, hien = ma_cua_don(o)
	hien.add(ma_don)
	don = frappe.get_all(DT_DON, filters={"don_pancake": pid, "trang_thai": "Đã lên đơn"},
		fields=["name", "ma_don", "huy_luc", "phieu_dat"], limit_page_length=0)
	qr = frappe.get_all(DT_YC, filters={"ma_don": ["in", sorted(hien)]},
		fields=["name", "tinh_trang", "so_tien"], limit_page_length=0)
	kq = {"ma_don": ma_don, "pancake_huy": 1 if la_huy(o) else 0, "don_chat": don, "ma_qr": qr, "da_ghi": None}
	if cint(ap):
		if not la_huy(o):
			frappe.throw("Sổ đơn chưa báo đơn %s huỷ. Máy không ghi gì." % ma_don)
		kq["da_ghi"] = ap_huy_pancake(o, nhip="doi_soat_mot_don")
		frappe.db.commit()
	return kq
