"""v780 Sửa đơn đã lên từ Chat tư vấn khách (anh Việt chọn 1A, 10/12/2026). Phần chạm hệ.

Ba cửa cho màn hình:
  - mo_sua_don(ma): dữ liệu thẻ Tạo đơn của ĐÚNG đơn đã lên (giá lúc lên đơn), hay câu khoá;
  - xem_sua(ma, du_lieu): các thay đổi và tổng trước/sau để Sales xem trước khi bấm;
  - cap_nhat_don(ma, du_lieu, phien_ban): sửa đơn gốc cùng mã. Mọi điều kiện (quyền, trạng
    thái, vận đơn, giá, cách trả) kiểm lại dưới khoá ở đây, không tin lúc mở thẻ.

Nguồn lấy theo đơn GỐC (sua_don_thuan.nguon), không theo công tắc Lên đơn chat vào ERP hiện tại.
Phần thuần: sua_don_thuan.
"""

import json

import frappe
from frappe.utils import flt, get_datetime, now_datetime

from vagabond import cua_don
from vagabond import diem_don
from vagabond import hop_thu_don as D
from vagabond import hop_thu_khach as hop_thu
from vagabond import hop_thu_thuan as t
from vagabond import sua_don_thuan as S

DT = D.DT
O_CONG_TAC = "sua_don_pancake"


def _phien_ban(modified):
	"""Phiên bản đơn = mốc sửa cuối, chuẩn một dạng để so (hai Sales cùng sửa một đơn)."""
	return str(get_datetime(modified)) if modified else ""


def _cong_tac_pancake():
	v = frappe.db.sql("select value from `tabSingles` where doctype=%s and field=%s", (hop_thu.DT_CD, O_CONG_TAC))
	return bool(v and str(v[0][0] or "0") not in ("0", ""))


def _doc(ma, khoa=False):
	if khoa:
		frappe.db.sql("select name from `tab%s` where name = %%s for update" % DT, (ma,))
	if not ma or not frappe.db.exists(DT, ma):
		frappe.throw("Không tìm thấy đơn.")
	d = frappe.get_doc(DT, ma)
	try:
		p = json.loads(d.du_lieu or "{}") or {}
	except ValueError:
		p = {}
	return d, p


def _van_don(d, khoa=False):
	"""Trạng thái vận đơn còn sống của đơn (đã gọi xe, đang giao, đã giao...), rỗng nếu không có."""
	dk, gt = ["ma_don = %(ma)s"], {"ma": str(d.ma_don or "")}
	if d.get("don_pancake"):
		dk.append("pancake_id = %(pid)s")
		gt["pid"] = str(d.don_pancake)
	r = frappe.db.sql("select trang_thai from `tabVan Don` where (%s) and ifnull(trang_thai, '') != 'Huỷ' limit 1%s"
		% (" or ".join(dk), " for update" if khoa else ""), gt)
	return str(r[0][0] or "có vận đơn") if r else ""


def _pancake():
	from vagabond.lib import cfg, key

	c = cfg()
	k = key(c, "pancake_api_key")
	if not k or not c.pancake_shop_id:
		frappe.throw("Chưa điền khoá Pancake trong Cài đặt nên chưa sửa được đơn. Báo quản trị hệ thống.")
	return c, k


def _tinh_trang(d, p, khoa=False, don_pc=None):
	"""Dữ liệu cho sua_don_thuan.ly_do_khoa. don_pc: đơn Pancake đã đọc (nếu có)."""
	n = S.nguon(d.as_dict())
	tt = {"trang_thai": d.trang_thai, "don_web": p.get("don_web"), "van_don": _van_don(d, khoa)}
	if n == "ERP":
		so = frappe.db.get_value("Sales Order", d.phieu_dat, ["docstatus", "status", "per_delivered", "per_billed"],
			as_dict=True, for_update=khoa) or {}
		tt.update({"huy": int(so.get("docstatus") or 0) == 2, "so_status": so.get("status"),
			"per_delivered": flt(so.get("per_delivered")), "per_billed": flt(so.get("per_billed")),
			"co_san_xuat": bool(frappe.db.exists("Work Order", {"sales_order": d.phieu_dat, "docstatus": ["<", 2]}))})
	else:
		tt["pancake_tt"] = (don_pc or {}).get("status") if don_pc else None
		from vagabond.tang_qua_don import la_don_huy

		tt["huy"] = bool(don_pc and la_don_huy(don_pc))
	return n, tt


def _doc_pancake(d):
	from vagabond.tang_qua_don import _doc_don_pancake

	c, k = _pancake()
	return _doc_don_pancake(c, k, d.don_pancake) if d.don_pancake else None


def _don_goc(ma):
	"""v975: màn Quản lý đơn hàng đặt trước mở sửa bằng mã đơn trong sổ đơn ERP. Đơn lên từ thẻ Tạo đơn
	(có hay không có chat) thì sửa trên chính bản ghi thẻ đó; đơn web, đơn tặng không có bản ghi thẻ thì
	don_erp lo. Trả (mã bản ghi thẻ, mã đơn ERP), đúng một ô có giá trị."""
	if not cua_don.la_ma(ma):
		return ma, ""
	ma = str(ma).strip().upper()
	the = frappe.db.get_value(DT, {"don_pancake": ma, "trang_thai": "Đã lên đơn"}, "name")
	return (the, "") if the else ("", ma)


def _kiem_mo(d, p, khoa=False):
	"""(nguồn, đơn Pancake đọc về) hoặc ném câu khoá."""
	n = S.nguon(d.as_dict())
	# v965: đơn nằm ở sổ đơn ERP đi chung đường sửa này nhưng không cần công tắc của Pancake.
	if n == "Pancake" and not cua_don.la_ma(d.don_pancake) and not _cong_tac_pancake():
		frappe.throw("Sửa đơn Pancake từ Madeleine đang tắt. Sửa đơn %s trên Pancake POS, hoặc nhờ quản trị bật "
			"Cập nhật đơn Pancake ở Cài đặt trợ lý, mục Kết nối kênh." % (d.ma_don or ""), title="Chưa sửa được")
	don_pc = _doc_pancake(d) if n == "Pancake" and d.trang_thai == "Đã lên đơn" and not p.get("don_web") else None
	n, tt = _tinh_trang(d, p, khoa, don_pc)
	if don_pc and cua_don.la_ma(d.don_pancake):
		# Đơn ERP vào Vận đơn ngay lúc lên, nên có vận đơn không phải là khoá: chỉ khoá khi xe đã đi,
		# đã giao, đã huỷ hoặc hoá đơn đã ghi sổ. Cùng một phép với nút Huỷ, Ghi đã trả của đơn.
		from vagabond import don_erp

		loi = don_erp._ly_do_khoa(don_pc)
		if loi:
			frappe.throw(loi, title="Chưa sửa được đơn %s" % (d.ma_don or ""))
		tt["van_don"] = ""
	loi = S.ly_do_khoa(n, tt)
	if loi:
		frappe.throw(cua_don.chu(loi, d.don_pancake) if d.don_pancake else loi, title="Chưa sửa được đơn %s" % (d.ma_don or ""))
	return n, don_pc


def _p_cu(p):
	"""Dữ liệu đơn lúc lên đơn, giá đã lưu (không theo bảng giá hiện hành)."""
	return D._du_lieu({"du_lieu": json.dumps(p, ensure_ascii=False)})


def _p_moi(du_lieu, p_cu, khach=None):
	"""khach: hồ sơ khách của đơn đang sửa (v1083): món thêm mới tính giá sỉ của quán như lúc lên đơn."""
	p, loi = D._sach(du_lieu, khach)
	p["mon"] = S.giu_gia_cu(p.get("mon"), p_cu.get("mon"))
	for o in S.O_GIU:
		if o in p_cu:
			p.setdefault(o, p_cu[o])
	return p, loi


def _don_ma_cho(d):
	"""Pancake: Gửi QR dùng lại mã đang chờ bất kể số tiền, nên sau khi sửa dọn mã chưa trả để
	lần sau xin mã theo tổng mới. Mã mà sao kê đã khớp (khách đã chuyển, nhịp 5 phút chưa kịp
	ghi) thành Đã thanh toán, không huỷ, để tiền đã trả vẫn được tính. Đơn ERP thì yeu_cau_qr
	tự so số còn lại và xin mã mới khi số đổi, không cần dọn."""
	yc = frappe.get_all("Vagabond Yeu Cau TT", filters={"ma_don": str(d.ma_don or ""), "tinh_trang": "Cho thanh toan"},
		fields=["name", "so_tien", "noi_dung_ck", "tinh_trang", "creation"], limit_page_length=0)
	for y in yc:
		if D._sao_ke_khop(y):
			frappe.db.set_value("Vagabond Yeu Cau TT", y.name, {"tinh_trang": "Da thanh toan", "tra_luc": now_datetime()})
		else:
			frappe.db.set_value("Vagabond Yeu Cau TT", y.name, "tinh_trang", "Da huy")


def _ten_sales():
	"""Tên hiện của Sales (không hiện email trên dòng thay đổi)."""
	return {x["ma"]: x.get("ten") or x["ma"] for x in hop_thu.ds_sales()}


def _tam(d):
	"""v1082: đơn Tạm (khách chưa chốt) chưa đòi tiền, sửa đơn không mời gửi mã QR."""
	return int(d.get("tam") or 0)


def _cau_tien(d, c, p, n):
	if _tam(d):
		return "Đơn đang Tạm, khách chưa chốt nên chưa gửi mã QR."
	return S.cau_tien(c, p.get("thanh_toan"), _noi_tien(d, n))


def _noi_tien(d, n):
	"""Đơn trong sổ đơn ERP biết đủ số đã trả như phiếu đặt ERP, nên mã QR phần còn thiếu gửi được ngay."""
	return "ERP" if cua_don.la_ma(d.don_pancake) else n


def _da_tra(d, p, n):
	if n == "ERP":
		from vagabond import don_chat_erp

		return int(flt((don_chat_erp.tom_tat(d.phieu_dat) or {}).get("da_chuyen")))
	if cua_don.la_ma(d.don_pancake):
		return int(flt((cua_don.doc(d.don_pancake) or {}).get("prepaid")))
	yc = frappe.get_all("Vagabond Yeu Cau TT", filters={"ma_don": str(d.ma_don or ""), "tinh_trang": ["!=", "Da huy"]},
		fields=["name", "so_tien", "noi_dung_ck", "tinh_trang", "creation"], limit_page_length=0)
	khop = [y.name for y in yc if y.tinh_trang != "Da thanh toan" and D._sao_ke_khop(y)]
	return S.da_tra_pancake(yc, khop)


def p_sua(ma, du_lieu):
	"""Bản sửa đã làm sạch, giữ giá lúc lên đơn: MỘT nơi cho xem_tong, xem_sua, cap_nhat_don."""
	d, p = _doc(ma)
	return _p_moi(du_lieu, _p_cu(p), d.get("khach"))


@frappe.whitelist()
def mo_sua_don(ma=None):
	"""Thẻ Tạo đơn ở chế độ Sửa đơn: dữ liệu của đúng đơn đã lên, phiên bản để chống hai người sửa đè."""
	hop_thu._kiem()
	ma, ma_erp = _don_goc(ma)
	if ma_erp:
		from vagabond import don_erp

		return don_erp.mo_the(ma_erp)
	d, p = _doc(ma)
	n, _pc = _kiem_mo(d, p)
	kq = D._the_tao_don(d.hoi_thoai)
	kq["p"] = _p_cu(p)
	kq["tong"] = diem_don.tong_sua(d.don_pancake, kq["p"])
	kq["ma"] = ""
	kq["trang_thai"] = "Nháp"
	kq["sua"] = {"ma": d.name, "ma_don": d.ma_don, "nguon": n, "tong_cu": int(d.tong or 0), "phien_ban": _phien_ban(d.modified),
		"giu_giam": 1 if n == "ERP" else 0, "trong_erp": 1 if n == "ERP" or cua_don.la_ma(d.don_pancake) else 0,
		"tam": _tam(d), "tt_cu": str(kq["p"].get("thanh_toan") or "")}
	return kq


@frappe.whitelist(methods=["POST"])
def xem_sua(ma=None, du_lieu=None):
	"""Xem trước: các thay đổi, tổng cũ và mới, tiền đã trả, chênh lệch. Không ghi gì."""
	hop_thu._kiem()
	ma, ma_erp = _don_goc(ma)
	if ma_erp:
		from vagabond import don_erp

		return don_erp.xem_the(ma_erp, du_lieu)
	d, p = _doc(ma)
	n = S.nguon(d.as_dict())
	p_cu = _p_cu(p)
	p_moi, loi = _p_moi(du_lieu, p_cu, d.get("khach"))
	tong = diem_don.tong_sua(d.don_pancake, p_moi)["tong"]
	da = _da_tra(d, p, n)
	c = S.chenh_lech(tong, da)
	return {"thay_doi": S.thay_doi(p_cu, p_moi, D._ten_cua_hang(), _ten_sales()), "tong_cu": int(d.tong or 0), "tong_moi": tong,
		"da_tra": da, "chenh": c, "cau": _cau_tien(d, c, p_moi, n),
		"loi": loi + S.doi_khong_duoc(p_cu, p_moi, n, _tam(d), cua_don.la_ma(d.don_pancake)) + [c for _o, c in D._thieu_nhap(p_moi, ma, tam=_tam(d))]}


@frappe.whitelist(methods=["POST"])
def cap_nhat_don(ma=None, du_lieu=None, phien_ban=None):
	"""Sửa đơn gốc cùng mã. Khoá dòng đơn, kiểm lại mọi điều kiện, so phiên bản: Sales khác vừa
	sửa đơn này thì dừng, mở lại để thấy bản mới."""
	hop_thu._kiem()
	ma, ma_erp = _don_goc(ma)
	if ma_erp:
		from vagabond import don_erp

		return don_erp.luu_the(ma_erp, du_lieu, phien_ban)
	d, p = _doc(ma, khoa=True)
	if phien_ban and _phien_ban(d.modified) != _phien_ban(phien_ban):
		frappe.throw("Đơn %s vừa được sửa ở máy khác. Đóng thẻ rồi bấm Sửa đơn lại để thấy bản mới." % (d.ma_don or ""),
			title="Đơn đã đổi")
	n, don_pc = _kiem_mo(d, p, khoa=True)
	p_cu = _p_cu(p)
	p_moi, loi = _p_moi(du_lieu, p_cu, d.get("khach"))
	loi = loi + S.doi_khong_duoc(p_cu, p_moi, n, _tam(d), cua_don.la_ma(d.don_pancake)) + [c for _o, c in D._thieu_nhap(p_moi, ma, tam=_tam(d))]
	if loi:
		frappe.throw("<br>".join("- " + x for x in loi), title="Chưa cập nhật được đơn")
	thay = S.thay_doi(p_cu, p_moi, D._ten_cua_hang(), _ten_sales())
	if not thay:
		return {"ok": 1, "khong_doi": 1, "loi_nhan": "Đơn không có gì thay đổi."}
	tong_cu = int(d.tong or 0)
	if n == "ERP":
		tong = _cap_nhat_erp(d, p_moi)
	else:
		tong = _cap_nhat_pancake(d, p_moi, don_pc)
	p_luu = S.ghi_lich_su(p_moi, p_cu, now_datetime(), frappe.session.user, tong_cu, tong)
	d.update({"tong": tong, "du_lieu": json.dumps(p_luu, ensure_ascii=False), "sales": p_moi.get("sales") or None})
	d.save(ignore_permissions=True)
	if n != "ERP":
		_don_ma_cho(d)
	da = _da_tra(d, p_luu, n)
	c = S.chenh_lech(tong, da)
	cau = _cau_tien(d, c, p_moi, n)
	D._ghi_noi_bo(d.hoi_thoai, "Đã cập nhật đơn %s: %s. Tổng %s thành %s. %s" % (d.ma_don, "; ".join(thay),
		S._vnd(tong_cu), S._vnd(tong), cau))
	if cua_don.la_ma(d.don_pancake):
		from vagabond import don_erp

		don_erp._vet(d.don_pancake, "Sửa đơn: %s. Tổng %s thành %s. %s" % ("; ".join(thay), S._vnd(tong_cu), S._vnd(tong), cau))
	if c["loai"] == "tra_du" and n == "ERP":
		frappe.get_doc("Sales Order", d.phieu_dat).add_comment("Comment", "Sửa đơn từ Chat tư vấn: khách đã trả %s, tổng mới %s, "
			"khách trả dư %s. Kế toán hoàn tiền cho khách." % (S._vnd(da), S._vnd(tong), S._vnd(c["so"])))
	frappe.db.commit()
	return {"ok": 1, "ma_don": d.ma_don, "tong": tong, "tong_cu": tong_cu, "chenh": c,
		"gui_qr": 1 if not _tam(d) and S.goi_qr_ngay(c, p_moi.get("thanh_toan"), _noi_tien(d, n)) else 0, "phien_ban": _phien_ban(d.modified),
		"loi_nhan": "Đã cập nhật đơn %s, tổng mới %s. %s" % (d.ma_don, S._vnd(tong), cau)}


@frappe.whitelist(methods=["POST"])
def doi_tu_lay(ma=None, diem=None, xem=1, phien_ban=None):
	"""Bước phân công giao hàng gắn điểm lấy cho đơn đang hẹn giao tận nơi hoặc hẹn lấy ở cửa hàng khác: khách đổi ý. Đổi cách nhận,
	cửa hàng, bỏ phí giao, đúng một đường với thẻ Sửa đơn. xem=1 chỉ tính tiền, không ghi gì."""
	from vagabond import pickup

	if not cua_don.la_ma(ma):
		frappe.throw("Đơn này không nằm trong sổ đơn ERP.")
	if not pickup.hop_le(diem, pickup.ds()):
		frappe.throw(pickup.loi_ma_la(diem, pickup.ds()))
	kq = mo_sua_don(ma)
	p = dict(kq["p"])
	# Đang tự lấy đúng cửa hàng này thì không có gì để đổi; tự lấy ở cửa hàng khác thì đổi cửa hàng, tiền giữ nguyên.
	if int(p.get("tai_quay") or 0) and pickup.chuan_ma(p.get("cua_hang")) == pickup.chuan_ma(diem):
		return {"doi": 0}
	p.update({"tai_quay": 1, "cua_hang": pickup.chuan_ma(diem), "phi_giao": 0, "mien_phi": 0})
	dl = json.dumps(p, ensure_ascii=False, default=str)
	if int(xem or 0):
		return dict(xem_sua(ma, dl), doi=1, phien_ban=kq["sua"]["phien_ban"])
	return dict(cap_nhat_don(ma, dl, phien_ban or kq["sua"]["phien_ban"]), doi=1)


def _cap_nhat_erp(d, p):
	"""Đổi dòng phiếu đặt đã ghi sổ qua cửa Update Items của ERPNext (ERPNext tự kiểm dòng đã
	giao, đã xuất hoá đơn), rồi đổi ô đầu phiếu. Tổng phiếu phải bằng tổng thẻ, lệch thì lùi."""
	from erpnext.controllers.accounts_controller import update_child_qty_rate

	from vagabond import ban_hang, don_chat_erp
	from vagabond.thu_tien import nang_quyen_lap_phieu

	so = frappe.get_doc("Sales Order", d.phieu_dat)
	dl = don_chat_erp.dong_phieu_dat(p, ban_hang._item_phi_giao() if don_chat_erp._co_phi(p) else "")
	dong = S.dong_cap_nhat(dl["dong"], [{"name": x.name, "item_code": x.item_code} for x in so.items])
	ngay = str(p["ngay"])[:10]
	with nang_quyen_lap_phieu():
		update_child_qty_rate("Sales Order", json.dumps(dong), so.name)
		frappe.db.set_value("Sales Order", so.name, {"delivery_date": ngay,
			"vgb_cht_diem": str(p.get("cua_hang") or "").strip().upper(), "vgb_cht_tai_quay": 1 if p.get("tai_quay") else 0,
			"vgb_cht_khung": str(p.get("khung_gio") or "")[:40], "vgb_cht_loi_chuc": don_chat_erp.loi_chuc(p)},
			update_modified=False)
	so.reload()
	tong = flt(so.rounded_total) or flt(so.grand_total)
	if abs(tong - dl["tong"]) > don_chat_erp.LECH:
		frappe.throw("Tổng phiếu đặt sau khi sửa là %s, khác tổng trên thẻ %s. Chưa cập nhật; báo quản trị hệ thống."
			% (S._vnd(tong), S._vnd(dl["tong"])))
	so.add_comment("Comment", "Sửa đơn từ Chat tư vấn:<br>" + don_chat_erp.ghi_chu(p, d.name, "", "").replace("\n", "<br>"))
	return int(round(tong))


def _cap_nhat_pancake(d, p, don_pc):
	"""Sửa đơn Pancake cùng mã (PUT), rồi ĐỌC LẠI: món và số lượng trên Pancake phải đúng như gửi,
	không thì báo Sales kiểm đơn trên Pancake, dữ liệu ở đây giữ bản cũ."""
	import requests

	from vagabond import don_hang, pickup
	from vagabond.lib import PANCAKE, TIMEOUT
	from vagabond.tang_qua_don import _doc_don_pancake

	c, k = _pancake()
	hang_goc, hang = [], []
	for x in p["mon"]:
		vid = don_hang._uuid_tu_ma(c, k, x["ma"], d.don_pancake)
		if not vid:
			frappe.throw("Món %s chưa có trên Pancake nên chưa sửa được đơn. Báo quản trị hệ thống đẩy món sang Pancake." % x["ten"])
		hang_goc.append({"variation_id": x["ma"], "quantity": x["sl"]})
		hang.append({"variation_id": vid, "quantity": x["sl"]})
	tong = t.tinh_tong(p["mon"], p["phi_giao"], p["mien_phi"], p["giam"], 0)
	ten_sales = frappe.db.get_value("User", p["sales"], "full_name") or p["sales"]
	h = D._ht(d.hoi_thoai, ["kenh", "nguon_qc"])
	ch = {x["ma"]: x for x in pickup.ds()}.get(p["cua_hang"]) or {}
	body = t.than_don_pancake(p, hang, c.pancake_shop_id, d.name, ten_sales, D.nguon_chu(h),
		don_hang._ngay_pancake(t.moc_giao(p["ngay"], p["khung_gio"])), c.get("pancake_order_source_id"), cua_hang=ch)
	if tong["giam"]:
		body["items"] = don_hang._gan_giam_pancake(hang, hang_goc, {x["ma"]: x["gia"] for x in p["mon"]}, tong["giam"])
	body = S.than_sua_pancake(body)
	if cua_don.la_ma(d.don_pancake):
		body["invoice_info_list"] = D._hoa_don(p, True)
		if p.get("thanh_toan") == t.TANG:
			body.setdefault("hang_tang", None)  # đơn Tạm bỏ lý do cũ để chọn lại: sổ đơn không giữ lý do đã bỏ
	from vagabond import gia_si_don

	try:
		# v1083 Codex #1067: món thêm khi sửa đơn của quán sỉ ghi đúng giá sỉ như thẻ đang hiện.
		with gia_si_don.co_khach_si(d.get("khach"), p):
			r = cua_don.qua(requests).put("%s/shops/%s/orders/%s" % (PANCAKE, c.pancake_shop_id, d.don_pancake), params={"api_key": k},
				json=body, timeout=TIMEOUT)
		ma_http = r.status_code
	except Exception:
		ma_http = 0
		frappe.log_error(title="Chat tư vấn: sửa đơn Pancake", message=frappe.get_traceback())
	moi = _doc_don_pancake(c, k, d.don_pancake) if 200 <= ma_http < 300 else None
	lech = S.lech_pancake(ma_http, moi, body, hang)
	if lech:
		frappe.log_error(title="Chat tư vấn: sửa đơn Pancake chưa khớp", message="Đơn %s, ô lệch: %s" % (d.ma_don, ", ".join(lech)))
		if cua_don.la_ma(d.don_pancake):
			frappe.throw("Chưa lưu được bản sửa đơn %s. Dữ liệu ở đây giữ bản cũ. Kiểm lại món, ngày giao rồi bấm lại." % (d.ma_don or ""),
				title="Chưa cập nhật được đơn")
		frappe.throw("Chưa chắc Pancake đã nhận bản sửa đơn %s (%s). Mở đơn trên Pancake POS để kiểm; dữ liệu ở đây "
			"giữ bản cũ." % (d.ma_don or "", "Pancake trả lỗi" if ma_http and not 200 <= ma_http < 300 else "đọc lại chưa khớp"),
			title="Chưa cập nhật được đơn")
	# Đơn trong sổ đơn ERP có thể đang trừ điểm khách tự dùng trên link: lấy đúng tổng sổ đơn vừa ghi.
	return int(moi["total_price_after_sub_discount"]) if cua_don.la_ma(d.don_pancake) else tong["tong"]
