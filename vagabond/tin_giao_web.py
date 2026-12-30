# -*- coding: utf-8 -*-
"""Tin Zalo "đơn hàng đang được giao" kèm link theo dõi cho đơn đặt bánh trên web (v1141).

Anh Việt 28/12/2026 chọn "Chỉ làm cho đơn web": đơn lên từ Chat tư vấn khách nhận link ngay trong khung chat
(tin_tu_dong.quet_giao), đơn web chỉ có số điện thoại nên đi tin Zalo theo mẫu đã duyệt, cùng đường với tin xác
nhận đơn (tin_xac_nhan_don).

Luật:
  - Chưa khai mã mẫu ở Cài đặt (`zns_template_giao_web`) là không gửi.
  - Lúc nào gửi: đúng phép của khung chat (tin_tu_dong_thuan.tin_giao_can_gui), đọc trạng thái Vận đơn, không chờ ai
    bấm nút. Zalo không nhận tin mẫu từ 22h tới 6h.
  - Đơn khách lên từ form mà Sales chưa bấm Xác nhận đơn (`vgb_cho_xn`) thì chưa gửi.
  - Chỉ gửi số NGƯỜI ĐẶT. Bánh tặng thì người nhận không biết trước.
  - Một đơn một tin, trạng thái ghi trên Vagabond Don Web (`vgb_zgh`). "Đang gửi" ghi trước khi gọi Zalo; lượt chết
    giữa chừng thì KHÔNG gửi lại vì không biết Zalo đã gửi chưa.
  - Zalo từ chối riêng số đó (không dùng Zalo, chặn tin) thì gửi mẫu WhatsApp `vgb_dang_giao` (anh Việt 30/12/2026).
  - Đơn web lên từ form trong khung chat thì tin trong chat đi trước, khỏi tốn phí. Chỉ bỏ Zalo khi tin chat ĐÃ tới khách
    (hay không rõ đã tới chưa); tin chat đang chờ thì đợi nhịp sau; tin chat tắt, bị chặn hay hỏng thì đi Zalo (Codex
    #1134). Hai đường cùng khoá Vận đơn rồi nhìn dấu của nhau nên không gửi trùng.
"""

import json

from vagabond import tin_tu_dong_thuan as T
from vagabond.thanh_toan_web_thuan import CHO_XN
from vagabond.tin_xac_nhan_don import DT, TT, TT_BO, TT_DANG, TT_GUI, TT_LOI, cat, nen_du_phong, treo, trong_gio

O_MAU = "zns_template_giao_web"
TT_CHUA_RO = "Chua ro"  # đã gọi Zalo mà không biết tin tới khách chưa: không đường nào được gửi thêm
O_TT, O_LUC, O_LOI = "vgb_zgh", "vgb_zgh_luc", "vgb_zgh_loi"
DON_CON = ("Da nhan", "Da ghi so")  # Pancake đã nhận, chưa huỷ
O_VD = ["name", "ma_don", "pancake_id", "ngay_giao", "trang_thai", "kenh", "shipper", "diem_pickup", "la_dieu_chuyen",
	"tag_gio", "ma_theo_doi"]

TRUONG_MOI = {
	DT: [
		{"fieldname": "vgb_sec_zgh", "label": "Tin Zalo đang giao hàng", "fieldtype": "Section Break",
			# Sau ô cuối của nhóm thu_ho_quay.
			"insert_after": "vgb_thq_nhat_ky", "collapsible": 1},
		{"fieldname": O_TT, "label": "Tin đang giao", "fieldtype": "Select", "options": "\n" + "\n".join(list(TT) + [TT_CHUA_RO]),
			"insert_after": "vgb_sec_zgh", "read_only": 1, "no_copy": 1, "in_standard_filter": 1,
			"description": "Tin Zalo kèm link theo dõi, tự gửi người đặt khi đơn đã phân công giao. Trống: chưa tới lượt gửi."},
		{"fieldname": O_LUC, "label": "Gửi tin đang giao lúc", "fieldtype": "Datetime", "insert_after": O_TT,
			"read_only": 1, "no_copy": 1},
		{"fieldname": O_LOI, "label": "Lý do chưa gửi tin đang giao", "fieldtype": "Small Text", "insert_after": O_LUC,
			"read_only": 1, "no_copy": 1},
	],
	"Vagabond Settings": [
		{"fieldname": O_MAU, "label": "Mã mẫu ZNS đang giao hàng cho đơn web", "fieldtype": "Data",
			"insert_after": "zns_template_xac_nhan_don",
			"description": "Mã mẫu Zalo đã duyệt cho tin báo đơn web đang được giao, có nút Theo dõi đơn hàng. "
				"Để trống là không gửi."},
	],
}


# ---------------------------------------------------------------- phần thuần

def can_gui(vd, bay_gio):
	"""Vận đơn này đáng gửi tin đang giao lúc này không: cùng phép với tin trong khung chat. THUẦN."""
	return trong_gio(bay_gio) and T.tin_giao_can_gui(vd, vd.get("tag_gio"), bay_gio) in ("goi_xe", "dang_giao")


def gia_tri(don, vd, link):
	"""Ô điền vào mẫu. THUẦN. Nút của mẫu đã có sẵn tên miền, ô ma_theo_doi chỉ là đuôi của link."""
	try:
		snap = json.loads(don.get("snapshot") or "{}")
	except ValueError:
		snap = {}
	ngay = str(vd.get("ngay_giao") or "")[:10].split("-")
	khung = " ".join(str(vd.get("tag_gio") or "").split())
	return {
		"ten_khach": cat((snap.get("nguoi_dat") or {}).get("ho_ten") or don.get("ho_ten") or "thân mến", 30),
		"ma_don": str(don.get("pancake_display_id") or don.get("name") or ""),
		"khung_gio": ", ".join(x for x in (khung, "/".join(reversed(ngay))) if x),
		"ma_theo_doi": str(link or "").rstrip("/").rsplit("/", 1)[-1],
	}


# ---------------------------------------------------------------- chạm hệ

def _bay_gio():
	from frappe.utils import now_datetime

	return now_datetime()


def _mau():
	from vagabond.lib import cfg

	return str(cfg().get(O_MAU) or "").strip()


def tin_chat(vd, bay_gio):
	"""Tin giao hàng trong khung chat của Vận đơn này: "" không có hoặc không tới được khách, "cho" còn sẽ gửi,
	"huy" đơn chat đã huỷ hay còn Tạm, "da_gui" đã tới khách, "chua_ro" không biết. Gọi SAU khi khoá Vận đơn."""
	import frappe

	from vagabond import chat_rieng, hop_thu_don, hop_thu_khach as hop_thu, tin_tu_dong

	d = tin_tu_dong.don_cua_van_don(vd)
	if not d:
		return ""
	co = frappe.get_all(hop_thu.DT_TIN, filters={"hoi_thoai": d.hoi_thoai, "khoa_gui": ["like", "td:gx:%s:%%" % vd.name]},
		fields=["chieu", "trang_thai", "luc"], limit_page_length=0)
	co += frappe.get_all(hop_thu.DT_TIN, filters={"hoi_thoai": d.hoi_thoai, "khoa_gui": "td:dg:%s" % vd.name},
		fields=["chieu", "trang_thai", "luc"], limit_page_length=0)
	ra = [x for x in co if x.chieu == "Ra"]
	if any(x.trang_thai == "Đã gửi" for x in ra):
		return "da_gui"
	if any(x.trang_thai == "Đang gửi" and not treo(x.luc, bay_gio) for x in ra):
		return "cho"
	if any(x.trang_thai in ("Chưa rõ", "Đang gửi") for x in ra):
		return "chua_ro"
	x = frappe.db.get_value(tin_tu_dong.DT_DON, d.name, ["tam", "huy_luc", "phieu_dat", "ma_don"], as_dict=True) or {}
	if x.get("tam") or hop_thu_don.da_huy(x):
		return "huy"  # đơn chat đã huỷ hay còn Tạm: không đường nào gửi, xét TRƯỚC mọi nhánh chuyển sang Zalo
	ma = T.tin_giao_can_gui(vd, vd.get("tag_gio"), bay_gio)
	if not ma or not tin_tu_dong.cai()["tin"][ma]["bat"]:
		return ""
	if co:
		return ""  # kênh từ chối (Lỗi) hay bị chặn trước lúc gửi (dòng Nội bộ): lưới chat không tự gửi lại
	kenh = frappe.db.get_value(hop_thu.DT_HT, d.hoi_thoai, "ma_khach_kenh")
	if kenh is None or hop_thu.P.la_nhom(kenh) or chat_rieng.chu_cua(d.hoi_thoai) is not None:
		return ""  # hội thoại không còn, nhóm chat, hay Zalo riêng (v1144): máy không tự gửi vào đó
	return "cho"


def zalo_da_bao(pancake_id, khoa=False):
	"""Đơn web này đã có (hay đang gửi, chưa rõ) tin Zalo đang giao chưa. Đường chat gọi SAU khi khoá Vận đơn, khoa=True."""
	import frappe

	ten = frappe.db.get_value(DT, {"pancake_id": pancake_id}, "name") if pancake_id else None
	return bool(ten) and frappe.db.get_value(DT, ten, O_TT, for_update=bool(khoa)) in (TT_DANG, TT_GUI, TT_CHUA_RO)


def _xong(ten, tt, loi=""):
	import frappe

	gt = {O_TT: tt, O_LOI: cat(loi, 500)}
	if tt == TT_GUI:
		gt[O_LUC] = _bay_gio()
	frappe.db.set_value(DT, ten, gt, update_modified=False)
	frappe.db.commit()


def gui(ten, ten_vd, mau, tham_so):
	"""Gửi tin cho MỘT đơn. Khoá Vận đơn rồi đơn web (cùng thứ tự với tin_tu_dong._con_giao), đọc lại, ghi Đang gửi,
	commit rồi mới gọi Zalo: hai lượt cùng lúc không gửi hai tin, Sales vừa huỷ hay rút phân công thì không gửi."""
	import frappe

	from vagabond import kenh_khach, theo_doi_giao, whatsapp, zalo, zalo_kich_ban
	from vagabond.lib import cfg, sdt84

	frappe.db.commit()  # đọc sau khoá không dùng ảnh chụp cũ của giao dịch
	v = frappe.db.get_value("Van Don", ten_vd, O_VD, as_dict=True, for_update=True)
	d = frappe.db.get_value(DT, ten, ["name", "trang_thai", "tu_lay", "ho_ten", "dien_thoai", "snapshot", "pancake_id",
		"pancake_display_id", "vgb_cho_xn", O_TT], as_dict=True, for_update=True)
	if not d or d.get(O_TT) or d.trang_thai not in DON_CON or d.tu_lay:
		frappe.db.rollback()
		return "khong_cho"
	if d.get("vgb_cho_xn") == CHO_XN:
		frappe.db.rollback()  # Sales chưa xác nhận: để trống cho nhịp sau. Không dựa vào đơn chat vì có lúc chưa ghi được (Codex #1141)
		return "khong_cho"
	if not v or v.pancake_id != d.pancake_id or not can_gui(v, _bay_gio()):
		frappe.db.rollback()
		return "khong_cho"
	chat = tin_chat(v, _bay_gio())
	if chat in ("cho", "huy"):
		frappe.db.rollback()
		return "khong_cho"
	if chat:
		_xong(ten, TT_BO, "Khách đã nhận tin trong khung chat." if chat == "da_gui"
			else "Tin trong khung chat chưa rõ đã tới khách chưa nên không gửi thêm. Mở khung chat để xem.")
		return "bo"
	so = sdt84(d.dien_thoai or "")
	if not so:
		_xong(ten, TT_BO, "Đơn không có số điện thoại hợp lệ.")
		return "bo"
	gt = gia_tri(d, v, theo_doi_giao.link_cua(v))
	data, thieu = zalo_kich_ban.du_lieu_mau(gt, tham_so)
	if thieu:
		_xong(ten, TT_LOI, "Mẫu Zalo đòi ô hệ thống không có: %s. Kiểm lại mã mẫu ở Cài đặt." % ", ".join(thieu))
		return "loi"
	frappe.db.set_value(DT, ten, {O_TT: TT_DANG, O_LUC: _bay_gio(), O_LOI: ""}, update_modified=False)
	frappe.db.commit()
	try:
		j = zalo.gui_mau(cfg(), so, mau, data, "vgb-gh-%s" % ten)
	except Exception:
		frappe.db.rollback()
		frappe.log_error(title="Tin Zalo đang giao: gửi %s" % ten, message=frappe.get_traceback())
		_xong(ten, TT_CHUA_RO, "Hệ thống lỗi khi gửi, không biết Zalo đã nhận chưa nên không gửi lại.")
		return "loi"
	ma, cau = zalo_kich_ban.y_nghia_loi(j)
	if ma == 0:
		_xong(ten, TT_GUI)
		return "da_gui"
	if nen_du_phong(ma, zalo_kich_ban.LOI_DUNG_LUOT):
		# Zalo từ chối RIÊNG số này (không dùng Zalo, chặn tin): chắc chắn khách chưa nhận, gửi mẫu WhatsApp.
		try:
			ok, loi_wa = kenh_khach.gui_du_phong(cfg(), so, "dang_giao", gt)
		except Exception:
			frappe.db.rollback()
			frappe.log_error(title="Tin WhatsApp đang giao: gửi %s" % ten, message=frappe.get_traceback())
			ok, loi_wa = False, whatsapp.LOI_MANG
		if ok:
			_xong(ten, TT_GUI, "Zalo không gửi được (%s), đã gửi qua WhatsApp." % cat(cau, 200))
			return "da_gui"
		_xong(ten, TT_CHUA_RO if loi_wa == whatsapp.LOI_MANG else TT_LOI, "%s. WhatsApp: %s" % (cau, loi_wa))
		return "loi"
	ca_luot = ma in zalo_kich_ban.LOI_DUNG_LUOT
	# Zalo TRẢ LỜI là chưa gửi vì lỗi chung (hết hạn mức, hết ví, mẫu lệch): để trống cho nhịp sau gửi lại, vẫn ghi lý do.
	# Mã -1 (mất mạng, phản hồi không đọc được) thì không biết đã gửi chưa nên ghi Chưa rõ.
	_xong(ten, TT_CHUA_RO if ma == -1 else "" if ca_luot else TT_LOI, cau)
	return "dung_luot" if ca_luot else "loi"


def quet(chi=None):
	"""Nhịp 5 phút: đơn web giao hôm nay đã phân công, chưa có tin thì gửi. `chi`: chỉ soát các Vận đơn này (ca kiểm)."""
	import frappe

	from vagabond import don_quay, zalo

	mau, bay_gio = _mau(), _bay_gio()
	if not mau:
		return 0
	if chi is None:
		for r in frappe.get_all(DT, filters={O_TT: TT_DANG}, fields=["name", O_LUC], limit_page_length=500):
			if treo(r.get(O_LUC), bay_gio):
				_xong(r.name, TT_CHUA_RO, "Lượt gửi trước dừng giữa chừng, không biết Zalo đã nhận chưa nên không gửi lại.")
	if not trong_gio(bay_gio):
		return 0
	loc = {"ngay_giao": bay_gio.strftime("%Y-%m-%d"), "trang_thai": "Đang giao", "la_dieu_chuyen": 0, "pancake_id": ["is", "set"]}
	if chi is not None:
		loc["name"] = ["in", list(chi)]
	vds = {v.pancake_id: v for v in frappe.get_all("Van Don", filters=loc, fields=O_VD, limit_page_length=0) if can_gui(v, bay_gio)}
	if not vds:
		return 0
	dons = [d for d in frappe.get_all(DT, filters={"pancake_id": ["in", list(vds)], "tu_lay": 0, "trang_thai": ["in", list(DON_CON)]},
		fields=["name", "pancake_id", "vgb_kenh", O_TT], limit_page_length=0) if not d.get(O_TT) and (d.vgb_kenh or "") != don_quay.KENH]
	if not dons:
		return 0
	info = zalo.doc_mau(mau)
	if not info.get("ok") or info.get("trang_thai") != "ENABLE":
		return 0  # mất mạng hay Zalo chưa duyệt mẫu: chưa ghi gì, nhịp sau thử lại
	n = 0
	for d in dons:
		try:
			kq = gui(d.name, vds[d.pancake_id].name, mau, info.get("tham_so"))
			n += 1 if kq == "da_gui" else 0
			if kq == "dung_luot":
				break  # hết hạn mức, mất mạng, mẫu lệch: gửi tiếp cũng hỏng, để đơn sau cho nhịp sau
		except Exception:
			frappe.db.rollback()
			frappe.log_error(title="Tin Zalo đang giao: soát %s" % d.name, message=frappe.get_traceback())
	return n
