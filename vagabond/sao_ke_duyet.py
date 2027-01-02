# -*- coding: utf-8 -*-
"""Duyệt bằng một nút các khoản tiền vào chưa có chứng từ (v728, anh Việt duyệt 07/12/2026).

Chị Dung hỏi tiền quẹt thẻ Shinhan về ("Shinhan thanh toan cho MID ..."), tiền OnePay tạm ứng
và tiền cọc khách doanh nghiệp chuyển vào tài khoản công ty thì làm chứng từ ở đâu. Trước bản
này kế toán phải sang màn Bút toán tự gõ hai dòng Nợ, Có, tự nhớ tài khoản chờ tiền về, ghi sổ
rồi quay lại gắn sao kê; tiền cọc thì sang màn Số dư trả trước nạp tay, gõ lại mã giao dịch.
Anh Việt: "Sao nghe nó thủ công dữ vậy ta, rồi phải nhớ nhiều bước." Anh duyệt hai hướng:

1. Tiền đối tác về: máy soạn sẵn bút toán Nợ tài khoản ngân hàng / Có tài khoản chờ tiền về của
   hình thức thanh toán đối tác, đúng số tiền dòng sao kê (sao_ke_cho.dong_cua, cùng nguồn với
   màn). Kế toán bấm Duyệt và ghi sổ: máy ghi sổ và gắn dòng sao kê (but_toan_sao_ke.gan). Có
   nút duyệt cả loạt các khoản máy soạn sẵn trong bộ lọc đang xem.
2. Tiền khách trả trước (cọc): trên dòng Chưa rõ nguồn, kế toán chọn khách, đính ảnh chuyển
   khoản khách gửi, bấm Duyệt và ghi sổ: máy lập phiếu nạp số dư trả trước (Payment Entry mang cờ
   nạp của tra_truoc_khach, để hoá đơn ngày giao trừ vào số dư như cũ), ghi sổ, gắn sao kê. Chọn
   kèm phiếu thanh toán hợp đồng thì đợt đó chuyển Đã thu.

Cổng kế toán: mọi chứng từ ở đây chỉ ghi sổ khi người có quyền ghi sổ bút toán (but_toan.QUYEN_GHI)
bấm Duyệt. Máy không tự ghi sổ trong việc nền nào. Mọi phép kiểm đọc SAU khoá dòng sao kê.
"""

import json

import frappe
from frappe.utils import flt

from vagabond import tien_chua_chung_tu as tcc

BT = "Bank Transaction"
JE = "Journal Entry"
PE = "Payment Entry"
TOI_DA_LOAT = 50

# Phiếu nạp lập từ sao kê nhớ phiếu thanh toán hợp đồng nó đã cộng tiền vào (Codex #670 vòng 3):
# huỷ phiếu nạp thì máy trừ đúng số đó ra khỏi phiếu, đưa về Chờ thu để ghi lại cho đúng.
O_PHIEU_HD = "vgb_phieu_thu_hd"
TRUONG_MOI = {
	PE: [
		{
			"fieldname": O_PHIEU_HD,
			"label": "Phiếu thanh toán hợp đồng",
			"fieldtype": "Link",
			"options": "Vagabond Thu Hop Dong",
			"insert_after": "vgb_ma_lan_nap",
			"read_only": 1,
			"no_copy": 1,
			"description": "Máy ghi. Phiếu nạp này đã cộng tiền vào phiếu thanh toán hợp đồng nào; huỷ phiếu nạp thì máy trừ lại.",
		},
	],
}


def _tien_vn(x):
	return "{:,.0f}".format(flt(x)).replace(",", ".")


def _kiem_ghi():
	from vagabond import but_toan as bt

	bt._kiem(bt.QUYEN_GHI, "duyệt và ghi sổ chứng từ cho sao kê")


def _cau_loi(e):
	return str(getattr(e, "message", None) or e or "Lỗi không rõ").strip()


def _mot_luot(ham):
	"""Chạy ham trong một điểm lưu riêng: lỗi thì lùi trọn phần của lượt này rồi ném tiếp."""
	sp = "skd_" + frappe.generate_hash(length=8)
	frappe.db.savepoint(sp)
	try:
		return ham()
	except Exception:
		frappe.db.rollback(save_point=sp)
		raise


def _khoa_dong(giao_dich):
	"""Khoá dòng sao kê rồi mới đọc. Hai người bấm cùng lúc thì người sau đợi và đọc phần còn lại mới."""
	if not giao_dich or not frappe.db.get_value(BT, giao_dich, "name", for_update=True):
		frappe.throw("Không còn dòng sao kê %s. Tải lại màn Sao kê chưa có chứng từ." % (giao_dich or ""))
	return frappe.get_doc(BT, giao_dich)


def _con_lai(g):
	if g.unallocated_amount is not None:
		return flt(g.unallocated_amount)
	return flt(g.withdrawal) if flt(g.withdrawal) > 0 else flt(g.deposit)


def _gan_cua(g, doctype):
	return [r.payment_entry for r in g.payment_entries if r.payment_document == doctype]


def _ma_lan_sk(g):
	"""Mã lần của phiếu nạp trả trước lập từ dòng sao kê: cố định theo dòng, để bấm lại hay bỏ gắn rồi
	ghi lại vẫn tìm thấy phiếu cũ (Codex #670)."""
	return "sk-" + g.name.lower()


def _chung_tu_cu(g, doctype):
	"""Chứng từ còn hiệu lực đã lập từ dòng sao kê này, KHÔNG phụ thuộc dòng còn gắn hay đã bỏ gắn.

	Bút toán mang mã dòng ở cheque_no; phiếu nạp mang mã lần cố định. Trả (tên, đang gắn với dòng)."""
	from vagabond import tra_truoc_khach as tt

	if doctype == JE:
		ds = frappe.get_all(JE, filters={"cheque_no": g.name, "docstatus": 1}, pluck="name", order_by="name asc")
	else:
		ds = frappe.get_all(PE, filters={tt.O_MA_LAN: _ma_lan_sk(g), tt.CO: 1, "docstatus": 1}, pluck="name", order_by="name asc")
	if not ds:
		return None, False
	gan = set(_gan_cua(g, doctype))
	for x in ds:
		if x in gan:
			return x, True
	return ds[0], False


def _bao_da_co(g, ma, loai):
	"""Đã có chứng từ còn hiệu lực từ lần duyệt trước nhưng dòng sao kê đã bị bỏ gắn: không ghi sổ lần hai."""
	frappe.throw(("Khoản này đã có %s %s ghi sổ từ lần duyệt trước, dòng sao kê đã bị bỏ gắn. Không lập thêm để khỏi "
		"ghi sổ hai lần. Mở %s %s để gắn lại sao kê; nếu %s đó sai thì huỷ nó rồi duyệt lại.") % (loai, ma, loai, ma, loai))


def _kiem_dong_vao(g):
	"""Dòng tiền vào tài khoản chính công ty, đã xác nhận, VND, còn tiền, chưa thuộc chứng từ nào."""
	from vagabond import but_toan_sao_ke as bsk
	from vagabond import sao_ke_cho as skc

	if g.docstatus != 1:
		frappe.throw("Dòng sao kê %s chưa xác nhận nên chưa ghi sổ được." % g.name)
	if flt(g.deposit) <= 0 or flt(g.withdrawal) > 0:
		frappe.throw("Dòng sao kê %s không phải khoản tiền vào." % g.name)
	if (g.currency or "VND") != "VND":
		frappe.throw("Dòng sao kê %s không phải tiền đồng, lập bút toán tay ở màn Bút toán." % g.name)
	if g.bank_account not in (skc.tk_cong_ty() or ()):
		frappe.throw("Dòng sao kê %s không thuộc tài khoản chính của công ty." % g.name)
	if _con_lai(g) <= 0.5:
		frappe.throw("Dòng sao kê %s đã có chứng từ. Tải lại màn." % g.name)
	chu = bsk._chu_toan_he([{"name": g.name, "description": g.description, "reference_number": g.reference_number}]).get(g.name)
	if chu:
		frappe.throw("Khoản này đã thuộc về %s. Một khoản tiền chỉ thuộc về một chứng từ." % chu)


def _dong_man(g):
	"""Đọc lại dòng của màn cho dòng sao kê này, cùng một hàm với màn (không tự tính lần hai)."""
	from vagabond import sao_ke_cho as skc

	return skc.dong_cua({"ten": g.name, "tk": g.bank_account, "mo_ta": g.description or "", "ngay": str(g.date),
		"con": _con_lai(g), "tham_chieu": (g.reference_number or "").strip()}, skc.RA if flt(g.withdrawal) > 0 else skc.VAO)


def _kiem_dong_ra(g):
	"""Dòng tiền ra khỏi tài khoản chính công ty, đã xác nhận, VND, còn tiền, chưa thuộc chứng từ nào (v925)."""
	from vagabond import but_toan_sao_ke as bsk
	from vagabond import sao_ke_cho as skc

	if g.docstatus != 1:
		frappe.throw("Dòng sao kê %s chưa xác nhận nên chưa ghi sổ được." % g.name)
	if flt(g.withdrawal) <= 0 or flt(g.deposit) > 0:
		frappe.throw("Dòng sao kê %s không phải khoản tiền ra." % g.name)
	if (g.currency or "VND") != "VND":
		frappe.throw("Dòng sao kê %s không phải tiền đồng, lập bút toán tay ở màn Bút toán." % g.name)
	if g.bank_account not in (skc.tk_cong_ty() or ()):
		frappe.throw("Dòng sao kê %s không thuộc tài khoản chính của công ty." % g.name)
	if _con_lai(g) <= 0.5:
		frappe.throw("Dòng sao kê %s đã có chứng từ. Tải lại màn." % g.name)
	chu = bsk._chu_toan_he([{"name": g.name, "description": g.description, "reference_number": g.reference_number}]).get(g.name)
	if chu:
		frappe.throw("Khoản này đã thuộc về %s. Một khoản tiền chỉ thuộc về một chứng từ." % chu)


def _duyet_tra_no_the(g):
	"""v925: ngân hàng tự trừ nợ thẻ tín dụng. Bút toán Nợ phải trả thẻ / Có tài khoản ngân hàng,
	đúng số dòng sao kê, chỉ khi dòng khớp đúng một kỳ sao kê thẻ (sao_ke_cho.dong_cua, cùng hàm với màn).
	Gọi sau khoá dòng và sau _kiem_dong_ra."""
	from vagabond import but_toan_sao_ke as bsk

	r = _dong_man(g)
	if r.get("ky_the"):
		# Hai dòng sao kê cùng số của cùng một kỳ duyệt cùng lúc: khoá kỳ sao kê thẻ rồi đọc lại, người
		# sau thấy bút toán người trước vừa ghi (but_toan_co_san) và dừng, không trả nợ một kỳ hai lần.
		frappe.db.sql("select name from `tabVagabond Doi Soat Nguon` where name = %s for update", (r["ky_the"],))
		r = _dong_man(g)
	if r.get("nhom") != "tra_no_the":
		frappe.throw("Khoản tiền ra này không khớp số Đến hạn thanh toán của kỳ sao kê thẻ nào nên máy không soạn bút toán. "
			"Lập bút toán tay ở màn Bút toán.")
	if r.get("but_toan_co_san"):
		frappe.throw("Đã có bút toán %s trả nợ thẻ cùng số tiền. Mở bút toán đó, bấm Gắn sao kê; không lập thêm để khỏi ghi sổ hai lần."
			% r["but_toan_co_san"])
	if not r.get("may_soan"):
		if not r.get("tk"):
			frappe.throw("Tài khoản ngân hàng của khoản này chưa nối tài khoản kế toán. Báo quản trị hệ thống.")
		frappe.throw("Công ty chưa có tài khoản phải trả thẻ tín dụng 3411 dùng được nên máy chưa soạn bút toán. Kế toán kiểm bảng tài khoản.")
	tien = flt(r["soan"][0]["no"])
	cty = frappe.db.get_value("Account", r["tk"], "company")
	je = frappe.get_doc({
		"doctype": JE, "voucher_type": "Journal Entry", "company": cty, "posting_date": g.date,
		"cheque_no": g.name, "cheque_date": g.date,
		"user_remark": ("Ngân hàng tự trừ nợ thẻ tín dụng theo %s (%s), sao kê ngân hàng %s ngày %s. %s" % (
			r.get("nhan_ky_the") or "sao kê thẻ", r.get("ky_the") or "", (g.reference_number or g.name), str(g.date),
			(g.description or "").strip()))[:500],
		"accounts": [{"account": x["tk"], "debit_in_account_currency": flt(x["no"]),
			"credit_in_account_currency": flt(x["co"])} for x in r["soan"]],
	})
	je.flags.ignore_permissions = True
	je.insert(ignore_permissions=True)
	je.submit()
	bsk.gan(je.name, r["tk"], json.dumps([{"name": g.name, "phan_bo": tien}]))
	je.add_comment("Comment", "Máy soạn từ dòng sao kê %s (ngân hàng tự trừ nợ thẻ, %s), kế toán duyệt và ghi sổ, gắn sao kê %s đ." % (
		g.name, r.get("ky_the") or "", _tien_vn(tien)))
	return {"ok": 1, "ma": je.name,
		"loi_nhan": "Đã ghi sổ bút toán trả nợ thẻ %s và gắn dòng sao kê, %s đ." % (je.name, _tien_vn(tien))}


# ------------------------------------------------------------ tiền đối tác về


def _ten_doi_tac(k):
	from vagabond import can_tru_phi as ctp

	v = ctp.DOI_TAC.get(k) or ("", "", "", "")
	return v[0], v[3]


def _duyet_mot(giao_dich):
	"""Một khoản máy soạn, chọn đúng đường ghi. Lô chi và hồ sơ APP tự quản điểm lưu và tự lưu từng hồ
	sơ (lo_chi.ghi_nhan_khop, tu_ghi_nhan_app._thu), nên không bọc thêm điểm lưu của lượt."""
	from vagabond import may_soan_sao_ke

	if not frappe.db.exists(BT, giao_dich):
		return _mot_luot(lambda: _duyet_doi_tac(giao_dich))
	g = frappe.get_doc(BT, giao_dich)
	if flt(g.withdrawal) > 0:
		if _con_lai(g) <= 0.5:
			# Một lô có thể có hai dòng tiền ra: duyệt dòng đầu đã ghi nhận cả lô, dòng sau không phải lỗi.
			from vagabond.lo_chi import ma_lo_trong

			lo = sorted(ma_lo_trong(g.description))
			if len(lo) == 1 and _gan_cua(g, PE):
				cau = "Dòng này đã gắn đủ khi ghi nhận lô %s" % lo[0]
				return {"ok": 1, "ma": lo[0], "da_lam_roi": 1, "nhan": cau, "loi_nhan": cau + "."}
			return _mot_luot(lambda: _duyet_doi_tac(giao_dich))
		r = _dong_man(g)
		if r.get("cach") in may_soan_sao_ke.CACH_RIENG:
			return (may_soan_sao_ke.ghi_lo if r["cach"] == "lo" else may_soan_sao_ke.ghi_ho_so)(g, r)
		if r["nhom"] == "lo_chi":
			frappe.throw(r["viec"])
	return _mot_luot(lambda: _duyet_doi_tac(giao_dich))


def _duyet_doi_tac(giao_dich):
	from vagabond import but_toan_sao_ke as bsk
	from vagabond import may_soan_sao_ke

	g = _khoa_dong(giao_dich)
	cu, dang_gan = _chung_tu_cu(g, JE)
	if cu and dang_gan:
		return {"ok": 1, "da_lam_roi": 1, "ma": cu,
			"loi_nhan": "Khoản này đã ghi sổ ở bút toán %s rồi, không lập thêm." % cu}
	if cu:
		_bao_da_co(g, cu, "bút toán")
	if flt(g.withdrawal) > 0:
		_kiem_dong_ra(g)
		r = _dong_man(g)
		if r.get("cach") in ("the", "phi_nh", "hd_mua"):
			return may_soan_sao_ke.ghi_the(g, r)
		if r.get("cach") == "gan":
			return may_soan_sao_ke.ghi_gan(g, r)
		if (r["nhom"] in ("the", "ncc") or r.get("nghi_trung")) and not r.get("may_soan"):
			frappe.throw(r["viec"])
		return _duyet_tra_no_the(g)
	_kiem_dong_vao(g)
	r = _dong_man(g)
	if r.get("cach") == "thu":
		return may_soan_sao_ke.ghi_thu(g, r)
	if r.get("cach") == "lai":
		return may_soan_sao_ke.ghi_the(g, r)
	if r.get("nghi_trung"):
		frappe.throw(r["viec"])
	if not r.get("doi_tac"):
		frappe.throw("Máy không nhận ra đối tác của khoản này nên không soạn bút toán. Lập bút toán tay ở màn Bút toán.")
	ten, ht = _ten_doi_tac(r["doi_tac"])
	if not r.get("may_soan"):
		if not r.get("tk"):
			frappe.throw("Tài khoản ngân hàng của khoản này chưa nối tài khoản kế toán. Báo quản trị hệ thống.")
		frappe.throw("Hình thức %s chưa khai tài khoản chờ tiền về nên máy chưa soạn bút toán. Quản trị hệ thống khai ở "
			"Desk, Mode of Payment %s, bảng Accounts, rồi tải lại màn." % (ht, ht))
	tien = flt(r["soan"][0]["no"])
	cty = frappe.db.get_value("Account", r["tk"], "company")
	je = frappe.get_doc({
		"doctype": JE, "voucher_type": "Journal Entry", "company": cty, "posting_date": g.date,
		# Mã dòng sao kê làm số tham chiếu: bấm lại thấy đúng bút toán này, không lập thêm.
		"cheque_no": g.name, "cheque_date": g.date,
		"user_remark": ("Tiền %s về theo sao kê %s ngày %s. %s" % (
			ten, (g.reference_number or g.name), str(g.date), (g.description or "").strip()))[:500],
		"accounts": [{"account": x["tk"], "debit_in_account_currency": flt(x["no"]),
			"credit_in_account_currency": flt(x["co"])} for x in r["soan"]],
	})
	je.flags.ignore_permissions = True
	je.insert(ignore_permissions=True)
	je.submit()
	bsk.gan(je.name, r["tk"], json.dumps([{"name": g.name, "phan_bo": tien}]))
	je.add_comment("Comment", "Máy soạn từ dòng sao kê %s (tiền %s về), kế toán duyệt và ghi sổ, gắn sao kê %s đ." % (
		g.name, ten, _tien_vn(tien)))
	return {"ok": 1, "ma": je.name,
		"loi_nhan": "Đã ghi sổ bút toán %s và gắn dòng sao kê, %s đ." % (je.name, _tien_vn(tien))}


@frappe.whitelist(methods=["POST"])
def duyet_doi_tac(giao_dich):
	"""Duyệt và ghi sổ bút toán máy soạn cho MỘT khoản tiền đối tác về, gắn luôn dòng sao kê."""
	_kiem_ghi()
	return _duyet_mot(giao_dich)


def doc_ds(ds):
	"""Danh sách tên dòng sao kê gửi lên: bỏ trùng, bỏ rỗng, sắp theo tên. THUẦN.

	Sắp theo tên để hai lượt duyệt cả loạt chạy song song luôn khoá dòng sao kê cùng một thứ tự."""
	if isinstance(ds, str):
		try:
			ds = json.loads(ds or "[]")
		except ValueError:
			ds = []
	return sorted({str(x).strip() for x in (ds or []) if str(x or "").strip()})


@frappe.whitelist(methods=["POST"])
def duyet_loat(ds):
	"""Duyệt cả loạt các khoản máy soạn sẵn. Mỗi khoản một điểm lưu: khoản lỗi lùi riêng, khoản khác vẫn ghi.

	Trả từng khoản: đã ghi sổ (mã bút toán) hay lý do chưa ghi."""
	_kiem_ghi()
	ds = doc_ds(ds)
	if not ds:
		frappe.throw("Chưa chọn khoản nào để duyệt.")
	if len(ds) > TOI_DA_LOAT:
		frappe.throw("Mỗi lượt duyệt tối đa %d khoản. Lọc bớt rồi duyệt tiếp." % TOI_DA_LOAT)
	rows = []
	for ten in ds:
		try:
			r = _duyet_mot(ten)
			rows.append({"name": ten, "ok": 1, "ma": r.get("ma"), "da_lam_roi": r.get("da_lam_roi") or 0,
				"nhan": r.get("nhan") or ""})
		except Exception as e:
			frappe.clear_messages()
			if not isinstance(e, frappe.ValidationError):
				frappe.log_error(frappe.get_traceback(), "sao_ke_duyet: duyệt cả loạt")
			rows.append({"name": ten, "ok": 0, "loi": _cau_loi(e)})
	so_ok = sum(1 for r in rows if r["ok"])
	return {"rows": rows, "so_ok": so_ok, "so_loi": len(rows) - so_ok,
		"loi_nhan": "Đã ghi sổ %d khoản%s." % (so_ok, (", %d khoản chưa ghi" % (len(rows) - so_ok)) if len(rows) > so_ok else "")}


# ------------------------------------------------------------ khách trả hoá đơn còn nợ, kế toán tự chọn tờ


def _dong_khach_tra(giao_dich, khoa=False):
	"""(dòng sao kê, dòng của màn, công ty) của một khoản tiền vào chưa rõ nguồn, còn lập phiếu thu được."""
	from vagabond import may_soan_sao_ke as S

	g = _khoa_dong(giao_dich) if khoa else frappe.get_doc(BT, giao_dich)
	_kiem_dong_vao(g)
	r = _dong_man(g)
	if r["nhom"] != "khac":
		frappe.throw("Khoản này thuộc nhóm %s, không phải khách trả hoá đơn. %s" % (r["ten_nhom"], r["viec"]))
	if not (g.reference_number or "").strip():
		frappe.throw("Dòng sao kê này không có số tham chiếu ngân hàng nên chưa lập được phiếu thu.")
	cu = S.phieu_thu_cua(g.reference_number.strip())
	if cu:
		frappe.throw("Khoản này đã có phiếu thu %s. Mở Công nợ phải thu, thẻ Tiền đã về để ghi sổ." % cu)
	if r.get("tk") and not r.get("may_soan"):
		S._nghi_trung(r, {})
	if r.get("nghi_trung"):
		frappe.throw(r["viec"])
	return g, r, frappe.db.get_value("Bank Account", g.bank_account, "company")


@frappe.whitelist()
def hoa_don_cho(giao_dich, tim=""):
	"""Hoá đơn còn nợ để kế toán chọn cho một khoản tiền vào. Không gõ tìm thì trả các tờ có dấu hiệu, máy tick
	sẵn khi chỉ có một cách cộng ra đúng số tiền."""
	from vagabond import khop_cong_no as K

	_kiem_ghi()
	g, r, cty = _dong_khach_tra(giao_dich)
	ds = K.con_nhan_duoc(K.ung_vien(cty, g.description or ""))
	dx = K.de_xuat(ds, g.description or "", r["tien"], r["ngay"])
	dau = {h["name"]: h for h in dx["goi_y"]}
	rows = [dau.get(h["name"]) or dict(h, dau=[], dung_tien=0, chon=0) for h in K.loc_tim(ds, tim)] if str(tim or "").strip() else dx["goi_y"]
	return {"rows": rows[:K.TOI_DA_GOI_Y], "con_nua": max(0, len(rows) - K.TOI_DA_GOI_Y), "tien": r["tien"], "tong_no": len(ds)}


@frappe.whitelist(methods=["POST"])
def lap_thu_hoa_don(giao_dich, ds, phan=""):
	"""Lập phiếu thu NHÁP trỏ đúng các hoá đơn kế toán đã chọn. Không ghi sổ. phan: kế toán nói khách trả phần
	công nợ ("no") hay phần trả ngay ("ngay"), để trống thì máy tự nhận (khop_cong_no.phan_thu)."""
	_kiem_ghi()
	ds = doc_ds(ds)
	if not ds:
		frappe.throw("Chưa chọn hoá đơn nào.")
	return _mot_luot(lambda: _lap_thu(giao_dich, ds, phan))


def _lap_thu(giao_dich, ds, phan):
	from vagabond import khop_cong_no as K

	g, r, cty = _dong_khach_tra(giao_dich, khoa=True)
	co = {h["name"]: h for h in K.con_nhan_duoc(K.ung_vien(cty, g.description or ""))}
	la_ = [x for x in ds if x not in co]
	if la_:
		frappe.throw("Hoá đơn %s không còn nợ. Tải lại danh sách rồi chọn lại." % ", ".join(la_))
	to = [co[x] for x in ds]
	con = sum(flt(h["con"]) for h in to)
	if flt(r["tien"]) > con + K.LECH:
		frappe.throw(K.cau_du(r["tien"], con))
	phan = K.phan_thu(to, r["tien"], phan)
	if not phan:
		frappe.throw(K.cau_hoi_phan(to, r["tien"]))
	kq = K.lap_phieu(g, ds, "Kế toán chọn hoá đơn trên màn Sao kê chưa có chứng từ.", phan)
	cau = "Đã lập phiếu thu nháp %s, chờ ảnh chuyển khoản khách gửi" % kq["pe"]
	return {"ok": 1, "ma": kq["pe"], "nhan": cau, "loi_nhan": cau + "."}


# ------------------------------------------------------------ tiền khách trả trước


def _phieu_cho_thu():
	from vagabond import thu_hop_dong as thd

	ra = []
	for p in frappe.get_all(thd.DT, filters={"trang_thai": thd.TT_CHO},
			fields=["name", "so_hop_dong", "hop_dong", "khach_hang", "ten_khach", "so_tien", "da_thu", "muc_pt"],
			order_by="creation desc", limit_page_length=0):
		ra.append(dict(p, ma_sach=thd.sach_ma_hd(p.get("so_hop_dong") or ""),
			con=max(0.0, flt(p.get("so_tien")) - flt(p.get("da_thu")))))
	return ra


@frappe.whitelist()
def goi_y_tra_truoc(giao_dich):
	"""Phiếu thanh toán hợp đồng còn chờ thu có thể là của khoản cọc này (mã hợp đồng trong nội dung
	hoặc đúng số tiền). Chỉ gợi ý, kế toán chọn."""
	_kiem_ghi()
	g = frappe.get_doc(BT, giao_dich)
	ds = tcc.goi_y_phieu_hd(_phieu_cho_thu(), _con_lai(g), g.description)
	return {"rows": [{"name": p["name"], "so_hop_dong": p.get("so_hop_dong") or "", "khach": p.get("khach_hang") or "",
		"ten_khach": p.get("ten_khach") or p.get("khach_hang") or "", "con": p["con"], "co_ma": p["co_ma"],
		"dung_tien": p["dung_tien"]} for p in ds[:10]], "con": _con_lai(g)}


def _pt_ck(ba):
	"""Phương thức chuyển khoản ứng với tài khoản tiền về (Chuyển khoản, hoặc Chuyển khoản - Shinhan)."""
	from vagabond import pt_ck, pt_thanh_toan

	pt = pt_ck.ck_cua_tk(ba, pt_thanh_toan.ba_shinhan())
	return pt if pt and frappe.db.exists("Mode of Payment", pt) else None


def _ghi_tra_truoc(giao_dich, khach, anh, phieu_hd):
	from vagabond import thu_hop_dong as thd
	from vagabond import tra_truoc_khach as tt
	from vagabond.khach_hang import la_khach_gop

	khach = (khach or "").strip()
	g = _khoa_dong(giao_dich)
	cu, dang_gan = _chung_tu_cu(g, PE)
	if cu and dang_gan:
		ai = frappe.db.get_value(PE, cu, "party")
		if ai != khach:
			frappe.throw("Khoản này đã ghi là tiền trả trước của khách %s ở phiếu nạp %s. Ghi nhầm khách thì huỷ phiếu nạp đó rồi ghi lại." % (ai, cu))
		return {"ok": 1, "da_lam_roi": 1, "ma": cu,
			"loi_nhan": "Khoản này đã ghi sổ ở phiếu nạp %s rồi, không lập thêm." % cu}
	if cu:
		_bao_da_co(g, cu, "phiếu nạp")
	_kiem_dong_vao(g)
	nhom = tcc.nhom_cua(g.description, tcc.NHOM_VAO)
	if nhom != "khac":
		frappe.throw("Khoản này thuộc nhóm %s, không ghi là tiền khách trả trước. Làm theo dòng Việc cần làm." % (
			tcc._ten_nhom("vao")[1][nhom][0]))
	if not khach or not frappe.db.exists("Customer", khach):
		frappe.throw("Chọn khách trả trước.")
	if la_khach_gop(khach):
		frappe.throw("Không ghi trả trước cho khách lẻ dùng chung. Chọn đúng hồ sơ khách.")
	if isinstance(anh, str):
		anh = frappe.parse_json(anh or "[]") or []
	if not tt._so_anh(anh):
		frappe.throw("Đính ảnh chuyển khoản khách gửi rồi mới ghi sổ.")
	tien = _con_lai(g)

	p = None
	if phieu_hd:
		if not frappe.db.get_value(thd.DT, phieu_hd, "name", for_update=True):
			frappe.throw("Không còn phiếu thanh toán %s. Tải lại rồi chọn lại." % phieu_hd)
		p = frappe.get_doc(thd.DT, phieu_hd)
		if p.trang_thai != thd.TT_CHO:
			frappe.throw("Phiếu thanh toán %s không còn ở Chờ thu. Tải lại rồi chọn lại." % phieu_hd)
		if (p.khach_hang or "") != khach:
			frappe.throw("Phiếu thanh toán %s của khách khác. Chọn đúng khách của hợp đồng." % phieu_hd)
		con = flt(p.so_tien) - flt(p.da_thu)
		if tien > con + 1:
			frappe.throw("Khoản %s đ lớn hơn số còn phải thu của phiếu %s (%s đ). Bỏ chọn phiếu, hoặc chọn phiếu khác." % (
				_tien_vn(tien), phieu_hd, _tien_vn(con)))

	tk = frappe.db.get_value("Bank Account", g.bank_account, "account")
	if not tk:
		frappe.throw("Tài khoản ngân hàng của khoản này chưa nối tài khoản kế toán. Báo quản trị hệ thống.")
	cty = frappe.db.get_value("Account", tk, "company")
	ng = tt.nguon_theo_ma("ck_cty")
	pe = frappe.new_doc(PE)
	pe.payment_type = "Receive"
	pe.company = cty
	pe.posting_date = g.date
	pe.party_type = "Customer"
	pe.party = khach
	pe.paid_amount = tien
	pe.received_amount = tien
	pe.reference_no = (g.reference_number or "").strip() or g.name
	pe.reference_date = g.date
	pt = _pt_ck(g.bank_account)
	if pt:
		pe.mode_of_payment = pt
	pe.paid_to = tk
	pe.bank_account = g.bank_account
	pe.set(tt.CO, 1)
	pe.set(tt.O_NGUON, ng["ma"])
	pe.set(tt.O_MA_LAN, _ma_lan_sk(g))
	if p:
		pe.set(O_PHIEU_HD, p.name)
	pe.remarks = ("Khách %s trả trước %s đ, chuyển khoản vào tài khoản công ty, sao kê %s.%s" % (
		khach, _tien_vn(tien), g.reference_number or g.name,
		(" Phiếu thanh toán hợp đồng %s." % phieu_hd) if p else ""))[:1000]
	pe.setup_party_account_field()
	pe.set_missing_values()
	pe.flags.ignore_permissions = True
	pe.insert(ignore_permissions=True)
	tt._chan_thieu_anh(ng, tt._dinh_tep(PE, pe.name, anh))
	pe.submit()

	g = frappe.get_doc(BT, g.name)
	g.flags.ignore_permissions = True
	g.add_payment_entries([{"payment_doctype": PE, "payment_name": pe.name}])
	g.allocate_payment_entries()
	g.save(ignore_permissions=True)
	that = sum(flt(r.allocated_amount) for r in frappe.get_doc(BT, g.name).payment_entries
		if r.payment_document == PE and r.payment_entry == pe.name)
	if abs(that - tien) >= 0.5:
		frappe.throw("Đối chiếu chỉ nhận %s trên %s đ của dòng %s. Đã dừng, chưa ghi phiếu nào." % (
			_tien_vn(that), _tien_vn(tien), g.name))

	if p:
		# v1019: phiếu thanh toán đã được cộng tiền lúc ghi sổ phiếu nạp (khi_ghi_so_phieu_nap, một nguồn
		# cho cả phiếu nạp từ sao kê lẫn phiếu nạp đơn event kế toán ghi sổ sau). Đọc lại bản đã cộng.
		p = frappe.get_doc(thd.DT, p.name)
		if p.hop_dong and frappe.db.exists("Hop Dong Ban Hang", p.hop_dong):
			frappe.get_doc("Hop Dong Ban Hang", p.hop_dong).add_comment("Comment", "Kế toán ghi nhận %s đ của phiếu %s, phiếu nạp %s." % (
				_tien_vn(tien), p.name, pe.name))
	pe.add_comment("Comment", "Lập từ dòng sao kê %s ở màn Sao kê chưa có chứng từ, kế toán duyệt và ghi sổ." % g.name)
	return {"ok": 1, "ma": pe.name,
		"loi_nhan": "Đã ghi sổ phiếu nạp trả trước %s cho khách %s, %s đ, và gắn dòng sao kê.%s" % (
			pe.name, khach, _tien_vn(tien), (" Phiếu %s chuyển %s." % (p.name, thd.NHAN_TT.get(p.trang_thai, p.trang_thai))) if p else "")}


def da_thu_sau_ghi(da_thu, tien, so_tien, tt_cu, tt_cho, tt_da_thu):
	"""Phép thuần: số đã thu và trạng thái phiếu thanh toán hợp đồng sau khi ghi sổ phiếu nạp `tien`.
	Phiếu đã huỷ giữ trạng thái huỷ (tiền vẫn cộng để kế toán thấy khoản lệch)."""
	moi = flt(da_thu) + flt(tien)
	if tt_cu not in (tt_cho, tt_da_thu):
		return moi, tt_cu
	return moi, (tt_da_thu if moi >= flt(so_tien) - 1 else tt_cho)


def khi_ghi_so_phieu_nap(doc, method=None):
	"""Payment Entry on_submit: phiếu nạp gắn phiếu thanh toán hợp đồng (từ sao kê, hoặc phiếu nạp đơn
	event kế toán ghi sổ) thì cộng đúng số tiền vào phiếu đó, dưới khoá phiếu. Bản sửa (Amend) trên Desk
	không cộng, cùng luật với khi_huy_phieu_nap để huỷ và ghi luôn đối xứng."""
	ma = doc.get(O_PHIEU_HD)
	if not ma or doc.get("amended_from"):
		return
	from vagabond import thu_hop_dong as thd
	if not frappe.db.get_value(thd.DT, ma, "name", for_update=True):
		return
	p = frappe.get_doc(thd.DT, ma)
	tien = flt(doc.paid_amount)
	p.da_thu, p.trang_thai = da_thu_sau_ghi(p.da_thu, tien, p.so_tien, p.trang_thai, thd.TT_CHO, thd.TT_DA_THU)
	p.ma_giao_dich = (doc.reference_no or "").strip() or doc.name
	p.ngay_thu = doc.posting_date
	p.flags.ignore_permissions = True
	p.save(ignore_permissions=True)
	p.add_comment("Comment", "Ghi sổ phiếu nạp %s: cộng %s đ, phiếu đã thu %s đ, %s." % (
		doc.name, _tien_vn(tien), _tien_vn(p.da_thu), thd.NHAN_TT.get(p.trang_thai, p.trang_thai)))


def da_thu_sau_huy(da_thu, tien, so_tien, tt_cu, tt_cho, tt_da_thu):
	"""Phép thuần: số đã thu và trạng thái phiếu thanh toán hợp đồng sau khi huỷ phiếu nạp `tien`.
	Không xuống dưới 0. Phiếu đã huỷ giữ trạng thái huỷ."""
	con = max(0.0, flt(da_thu) - flt(tien))
	if tt_cu not in (tt_cho, tt_da_thu):
		return con, tt_cu
	return con, (tt_da_thu if con >= flt(so_tien) - 1 and con > 0 else tt_cho)


def khi_huy_phieu_nap(doc, method=None):
	"""Payment Entry on_cancel: phiếu nạp lập từ sao kê có kèm phiếu thanh toán hợp đồng thì trừ lại
	đúng số tiền đã cộng vào phiếu đó, dưới khoá phiếu."""
	ma = doc.get(O_PHIEU_HD)
	# Bản sửa (Amend) trên Desk chép cả ô no_copy; nó không cộng tiền vào phiếu hợp đồng nên huỷ
	# nó cũng không được trừ. Chỉ phiếu máy lập từ sao kê (không có amended_from) mới trừ lại.
	if not ma or doc.get("amended_from"):
		return
	from vagabond import thu_hop_dong as thd
	if not frappe.db.get_value(thd.DT, ma, "name", for_update=True):
		return
	p = frappe.get_doc(thd.DT, ma)
	tien = flt(doc.paid_amount)
	moi, tt_moi = da_thu_sau_huy(p.da_thu, tien, p.so_tien, p.trang_thai, thd.TT_CHO, thd.TT_DA_THU)
	p.da_thu = moi
	p.trang_thai = tt_moi
	if moi <= 0:
		p.ma_giao_dich = ""
		p.ngay_thu = None
	p.flags.ignore_permissions = True
	p.save(ignore_permissions=True)
	p.add_comment("Comment", "Huỷ phiếu nạp %s: trừ lại %s đ, phiếu còn ghi đã thu %s đ, %s." % (
		doc.name, _tien_vn(tien), _tien_vn(moi), thd.NHAN_TT.get(tt_moi, tt_moi)))


@frappe.whitelist(methods=["POST"])
def ghi_tra_truoc(giao_dich, khach, anh=None, phieu_hd=""):
	"""Ghi một khoản tiền vào Chưa rõ nguồn là tiền khách trả trước: lập phiếu nạp số dư trả trước,
	ghi sổ, gắn dòng sao kê; chọn kèm phiếu thanh toán hợp đồng thì đợt đó chuyển Đã thu."""
	_kiem_ghi()
	return _mot_luot(lambda: _ghi_tra_truoc(giao_dich, khach, anh, (phieu_hd or "").strip()))
