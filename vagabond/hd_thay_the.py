# -*- coding: utf-8 -*-
"""Hoá đơn mua đã bị nhà cung cấp thay thế hoặc huỷ: MỘT nơi quyết định tờ nào hết hiệu lực.

Anh Việt 29/12/2026: "Cái này sửa hoài vậy. Đã sửa mấy lần rồi." Ba lần trước chỉ xét trạng
thái LÚC DỰNG chứng từ, hoặc chỉ sửa bảng M-Invoice, nên hoá đơn mua đã dựng từ khi tờ gốc còn
là "Gốc" cứ nằm lại: vẫn báo lệch, vẫn cộng tiền nháp, vẫn ghi sổ được.
Đầy đủ: docs/nghiep-vu/hoa-don-mua-bi-thay-the.md

Luật
----
- Tờ hết hiệu lực khi M-Invoice ghi "Bị thay thế", "Đã huỷ", hoặc có tờ "Thay thế" cùng mã số
  thuế người bán ghi rõ nó thay đúng ký hiệu và số đó. Vế sau không phụ thuộc cửa sổ kéo.
- Hoá đơn mua còn nháp: huỷ nháp bằng cửa chung `chung_tu.danh_dau_huy`. Màn nào cũng đã bỏ
  phiếu huỷ nháp nên không phải dạy từng màn một trạng thái mới. Gỡ dấu huỷ được.
- Đã ghi sổ, hoặc đang làm chứng từ của hồ sơ chi: máy KHÔNG đụng, chỉ báo Kế toán.
- Kế toán gỡ dấu huỷ thì máy không huỷ lại (ô `vgb_to_thay_the` là dấu máy đã xử).
"""

from vagabond import hd_dieu_chinh as _dc

DT_HD, PI = _dc.DT_HD, _dc.PI
TT_THAY = "Thay thế"
TT_BI_THAY = "Bị thay thế"
O_DAU = "vgb_to_thay_the"

TRUONG_MOI = {
	PI: [
		{"fieldname": O_DAU, "label": "Hoá đơn hết hiệu lực", "fieldtype": "Data",
			"insert_after": "vgb_da_bao_lech", "read_only": 1, "no_copy": 1,
			"description": "Máy ghi khi nhà cung cấp đã xuất tờ thay thế hoặc huỷ hoá đơn này."},
	],
}


# ================================================================== THUẦN


def ten_to(r):
	"""Tên gọi một tờ hoá đơn điện tử: ký hiệu/số. THUẦN."""
	return "%s/%s" % (_dc._ds.kh(r.get("ky_hieu")) or "", _dc.so_nguyen(r.get("so_hd")) or "")


def chon_to_goc(to, ung_vien):
	"""Tờ bị `to` thay, trong các ứng viên: cùng mã số thuế, đúng ký hiệu, đúng số, không phải
	chính nó. Đúng MỘT ứng viên mới nhận, không thì None (không đoán). THUẦN."""
	goc = _dc.doc_hd_goc(to.get("hd_goc"))
	mst = _dc.mst_goc(to.get("mst_doi_tac"))
	if not goc or not mst:
		return None
	ra = [u for u in ung_vien or [] if u["name"] != to["name"] and _dc.mst_goc(u.get("mst_doi_tac")) == mst
		and _dc.so_nguyen(u.get("so_hd")) == goc["so"] and _dc.khop_ky_hieu(u.get("ky_hieu"), goc["ky_hieu"])]
	return ra[0] if len(ra) == 1 else None


def cau_dau(trang_thai, to_moi):
	"""Chữ ghi vào dấu của hoá đơn mua hết hiệu lực. THUẦN."""
	if to_moi:
		return "Thay bởi hoá đơn %s" % to_moi
	return "Nhà cung cấp đã huỷ" if trang_thai == "Đã huỷ" else "Đã bị thay thế, hoá đơn mới chưa về máy"


def ly_do_huy(trang_thai, to_moi):
	"""Lý do ghi trên phiếu huỷ nháp. THUẦN."""
	if to_moi:
		return "Nhà cung cấp đã xuất hoá đơn %s thay cho tờ này. Máy tự huỷ bản nháp." % to_moi
	return "Hoá đơn điện tử này %s. Máy tự huỷ bản nháp." % (
		"đã huỷ" if trang_thai == "Đã huỷ" else "đã bị thay thế")


def viec_cua_to(pi):
	"""Hoá đơn mua của tờ hết hiệu lực thì làm gì. THUẦN.

	"" không làm gì; "dau" chỉ ghi dấu (đã huỷ sẵn); "huy" huỷ nháp; "bao" báo Kế toán."""
	if str(pi.get(O_DAU) or "").strip() or int(pi.get("docstatus") or 0) == 2:
		return ""
	if int(pi.get("docstatus") or 0) == 1:
		return "bao"
	return "dau" if int(pi.get("vgb_huy") or 0) else "huy"


# ================================================================== CHẠM HỆ


def _frappe():
	import frappe
	return frappe


def _tim_goc(to, ma=None):
	"""Tờ bị `to` thay. `ma`: chỉ tìm trong các mã này (lượt quét có phạm vi, Codex #1193)."""
	frappe = _frappe()
	goc = _dc.doc_hd_goc(to.get("hd_goc"))
	mst = _dc.mst_goc(to.get("mst_doi_tac"))
	if not goc or not mst:
		return None
	loc = {"loai": "Đầu vào", "mst_doi_tac": ["like", mst + "%"], "so_hd": ["like", "%" + str(goc["so"])]}
	if ma is not None:
		loc["name"] = ["in", list(ma) or [""]]
	return chon_to_goc(to, frappe.get_all(DT_HD, filters=loc,
		fields=["name", "so_hd", "ky_hieu", "trang_thai", "mst_doi_tac"], limit_page_length=0))


def _to_thay_the(ma=None, mst=None):
	"""Mọi tờ đầu vào loại Thay thế, không giới hạn ngày (cả năm khoảng hai chục tờ).

	`mst`: chỉ đọc tờ của người bán có mã số thuế gốc này (màn mở một tờ, Codex #1193)."""
	loc = {"loai": "Đầu vào", "trang_thai": TT_THAY}
	if ma is not None:
		loc["name"] = ["in", list(ma) or [""]]
	if mst is not None:
		loc["mst_doi_tac"] = ["like", mst + "%"]
	return _frappe().get_all(DT_HD, filters=loc, fields=["name", "so_hd", "ky_hieu", "hd_goc", "mst_doi_tac"],
		order_by="ngay_lap asc, name asc", limit_page_length=0)


def _danh_dau_to_goc(ma=None):
	"""{mã tờ gốc: tên tờ thay nó}; ghi "Bị thay thế" cho tờ gốc mà bảng còn ghi khác.

	Đọc hết các cặp TRƯỚC rồi mới ghi: chuỗi thay nhiều lần (A bị B thay, B bị C thay) thì B
	đổi trạng thái giữa chừng vẫn không làm rơi cặp A, B."""
	from vagabond.minvoice_chung_tu import TT_KHOI_DUNG

	frappe = _frappe()
	cap = [(goc, ten_to(to)) for to in _to_thay_the(ma) for goc in [_tim_goc(to, ma)] if goc]
	for goc, _ten in cap:
		if str(goc.get("trang_thai") or "").strip() not in TT_KHOI_DUNG:
			frappe.db.set_value(DT_HD, goc["name"], "trang_thai", TT_BI_THAY)
	return {goc["name"]: ten for goc, ten in cap}


def quet(chi_ma=None):
	"""Xử mọi hoá đơn mua của tờ đã hết hiệu lực. Chạy lại không đổi gì thêm.

	`chi_ma`: chỉ xét các mã M-Invoice này (ca bench truyền bản ghi của chính nó)."""
	from vagabond.minvoice_chung_tu import TT_KHOI_DUNG

	frappe = _frappe()
	ra = {"huy": [], "bao": []}
	if not frappe.db.exists("DocType", DT_HD) or not _dc.co_truong(DT_HD, "hd_goc") or not _dc.co_truong(PI, O_DAU):
		return ra
	thay = _danh_dau_to_goc(chi_ma)
	loc = {"loai": "Đầu vào", "trang_thai": ["in", list(TT_KHOI_DUNG)]}
	if chi_ma is not None:
		loc["name"] = ["in", list(chi_ma) or [""]]
	het = {r["name"]: r["trang_thai"] for r in
		frappe.get_all(DT_HD, filters=loc, fields=["name", "trang_thai"], limit_page_length=0)}
	if not het:
		return ra
	for p in frappe.get_all(PI, filters={"custom_minvoice_id": ["in", sorted(het)], "docstatus": ["<", 2]},
		fields=["name", "docstatus", "vgb_huy", "bill_no", "supplier_name", "grand_total", "custom_minvoice_id", O_DAU],
		order_by="name asc", limit_page_length=0):
		viec = viec_cua_to(p)
		if viec == "huy":
			# Kế toán có thể vừa ghi sổ sau lúc đọc danh sách: khoá tờ, đọc lại rồi mới quyết (Codex #1201).
			p.update(frappe.db.get_value(PI, p["name"], ["docstatus", "vgb_huy", O_DAU], as_dict=True, for_update=True) or {"docstatus": 2})
			viec = viec_cua_to(p)
		if not viec:
			continue
		tt, moi = het[p["custom_minvoice_id"]], thay.get(p["custom_minvoice_id"])
		if viec == "huy" and not _huy_nhap(p["name"], ly_do_huy(tt, moi)):
			# Tờ đang làm chứng từ của hồ sơ chi, hoặc vừa đổi trạng thái: để nguyên, chưa ghi
			# dấu, lượt sau xét lại. Tin có khoá riêng nên Kế toán chỉ nhận một lần.
			_bao_ke_toan(p, tt, moi)
			ra["bao"].append(p["name"])
			continue
		if viec == "bao" and not _bao_ke_toan(p, tt, moi):
			# Kênh tắt hay ghi tin hỏng: chưa đóng dấu để lượt sau báo lại (Codex #1184). Tin và
			# dấu nằm cùng giao dịch nên đã có dấu là chắc chắn tin đã nằm trong sổ.
			continue
		if viec != "dau":
			ra[viec].append(p["name"])
		frappe.db.set_value(PI, p["name"], O_DAU, cau_dau(tt, moi), update_modified=False)
	return ra


def _huy_nhap(ten, ly_do):
	from vagabond import chung_tu

	frappe = _frappe()
	truoc = list(frappe.local.message_log or [])
	try:
		chung_tu.danh_dau_huy(frappe.get_doc(PI, ten), ly_do)
		return True
	except frappe.ValidationError:
		# Lời từ chối của cửa huỷ không được hiện lên màn của người bấm Đồng bộ.
		frappe.local.message_log = truoc
		return False


def _bao_ke_toan(p, trang_thai, to_moi):
	"""Trả tên các tin vừa ghi vào sổ; rỗng là chưa ghi được, hoặc tin cùng khoá đã có."""
	from vagabond import kenh_zalo, tin_kho

	da_ghi = int(p.get("docstatus") or 0) == 1
	return kenh_zalo.bao_hoac_ghi_loi("viec", "hoa_don", "Hoá đơn mua hết hiệu lực, cần Kế toán xem", [
		"%s, hoá đơn %s: %s" % (p.get("supplier_name") or "", p.get("bill_no") or p["name"], tin_kho.tien(p.get("grand_total"))),
		("Tờ thay: hoá đơn %s" % to_moi) if to_moi else "Hoá đơn điện tử: %s" % trang_thai.lower(),
		"Tờ cũ đã ghi sổ: xem lại để không ghi chi phí và công nợ hai lần." if da_ghi
		else "Tờ cũ đang là chứng từ của một hồ sơ chi: đổi sang tờ mới."],
		link=tin_kho._app("/doi-chieu-mua?mo=%s" % p["name"]), khoa="hd-thay-the:%s:%s" % (p["name"], "so" if da_ghi else "nhap"),
		ma_tin="kt_hd_mua_thay_the", nguon=PI)


def thong_tin(ten_pi, cong_ty=None):
	"""Cho màn Đối chiếu mua: {} nếu không dính, hoặc
	{"bi_thay": câu ghi dấu, "to": hoá đơn mua của tờ mới} hoặc {"thay_cho": tên tờ cũ, "to": hoá đơn mua của tờ cũ}."""
	from vagabond.minvoice_chung_tu import TT_KHOI_DUNG

	frappe = _frappe()
	pi = frappe.db.get_value(PI, ten_pi, ["name", "custom_minvoice_id"] + ([O_DAU] if _dc.co_truong(PI, O_DAU) else []), as_dict=True) or {}
	mi = _dc._mi(pi.get("custom_minvoice_id"))
	if not mi:
		return {}
	tt = str(mi.get("trang_thai") or "").strip()
	if tt == TT_THAY:
		goc = _dc.doc_hd_goc(mi.get("hd_goc"))
		if not goc:
			return {}
		g = _tim_goc(mi)
		return {"thay_cho": "%s/%s" % (goc["ky_hieu"], goc["so"]), "to": _pi_cu(g, cong_ty)}
	if tt not in TT_KHOI_DUNG:
		return {}
	mst = _dc.mst_goc(mi.get("mst_doi_tac"))
	for to in (_to_thay_the(mst=mst) if mst else []):
		if _dc.mst_goc(to.get("mst_doi_tac")) != mst:
			continue
		g = _tim_goc(to)
		if g and g["name"] == mi["name"]:
			return {"bi_thay": cau_dau(tt, ten_to(to)), "to": _pi(to, cong_ty)}
	# Tờ thay lại bị thay tiếp thì không còn loại "Thay thế" để tìm: đọc dấu máy đã ghi.
	return {"bi_thay": str(pi.get(O_DAU) or "").strip() or cau_dau(tt, None), "to": None}


def _pi(mi, cong_ty):
	return _dc._goi_pi(_dc._pi_cua_mi(mi["name"], cong_ty=cong_ty)) if mi else None


def _pi_cu(mi, cong_ty):
	"""Hoá đơn mua của tờ CŨ, kể cả tờ đã huỷ: đây là đường mở lại lịch sử, không phải tìm
	chứng từ còn hiệu lực (Codex #1184: máy huỷ nháp xong thì nút mở tờ cũ biến mất)."""
	con = _pi(mi, cong_ty)
	if con or not mi:
		return con
	r = _frappe().get_all(PI, filters={"custom_minvoice_id": mi["name"], **({"company": cong_ty} if cong_ty is not None else {})},
		fields=["name", "docstatus", "vgb_huy", "total", "grand_total", "bill_no", "posting_date", "outstanding_amount"],
		order_by="modified desc", limit_page_length=1)
	return _dc._goi_pi(r[0]) if r else None
