"""v780 Lô chi MB trên ERPNext thật.

Cổng kế toán H10.5: lô chi không lập bút toán riêng. Nút "Ghi nhận các dòng đã
khớp" gọi đúng điều kiện v727 và đúng thân ghi nhận của kế toán; ca này chứng
minh trên ERPNext thật:
  - hồ sơ Đã duyệt có UNC, đúng một dòng sao kê: Nợ 331 đúng hoá đơn, Có đúng
    tài khoản ngân hàng của dòng sao kê, đủ tiền, sao kê đối chiếu lõi;
  - hồ sơ còn Chờ giám đốc (tiền đã đi trước) thì KHÔNG ghi sổ;
  - lập lô và kiểm đọc đúng cột thật của Purchase Invoice Item, Bank Account,
    Bank Transaction (sổ mẫu lỗi loại 10), hồ sơ thiếu tài khoản bị chặn;
  - lô sang bản mới khi sửa tài khoản nhận, kế toán duyệt bản cũ bị từ chối.

Cách ly: dựng hồ sơ, nhà cung cấp, ngân hàng, sao kê GIẢ của ca theo đúng cách
ca v727; thư báo nhà cung cấp và dòng thời gian lô bị chặn trong ca.
"""
import frappe
from unittest.mock import patch

from vagabond import ho_so_tt as hs
from vagabond import lo_chi as lc
from vagabond.khung.kiem_that.nen import ca, la, dung, _DA_TAO, cong_ty
from vagabond.khung.kiem_that.thu_tu_ghi_nhan_727 import _cho_giam_doc, _dem_that, _ngan_hang_gia

DT = "Vagabond Ho So TT"


def _tao_lo(ds):
	with patch.object(lc, "_vet", lambda *a, **k: None):
		lo = lc.tao(frappe.as_json(ds))
	_DA_TAO.append((lc.DT, lo["ma"]))
	return lo


@ca("v780 lô chi: Ghi nhận các dòng đã khớp ghi sổ đúng hồ sơ đã duyệt (Nợ 331 đúng hoá đơn, Có đúng ngân hàng, sao kê đối chiếu lõi); hồ sơ chờ giám đốc không ghi")
def _ghi_nhan_khop():
	tien = 3170000
	truoc = _dem_that()
	chung = _ngan_hang_gia(cong_ty())
	hd, h, g = _cho_giam_doc(tien, tk_ba=chung)
	frappe.db.set_value(DT, h.name, {"trang_thai": hs.TT_DA_DUYET, "gd_boi": "gd-thu@example.com"}, update_modified=False)
	hd2, h2, g2 = _cho_giam_doc(1850000, tk_ba=chung)
	lo = _tao_lo([h.name, h2.name])
	la("lô hai dòng", lo["so_dong"], 2)
	dong = {d["ho_so"]: d for d in lo["dong"]}
	la("hồ sơ chưa khai tài khoản nhận của nhà cung cấp thì Bị chặn", dong[h.name]["ket_qua"], lc.CHAN)
	dung("lý do nói tài khoản nhận", any("tài khoản" in x["cau"] for x in dong[h.name]["ly_do"] if x["muc"] == lc.CHAN))
	la("đã thấy tiền ra đúng số, hồ sơ đã duyệt: khớp", dong[h.name]["sau_chi"], "khop")
	la("tiền đã ra, hồ sơ chờ giám đốc", dong[h2.name]["sau_chi"], "cho_gd")
	with patch.object(hs, "_tu_gui_thu_bao", return_value={"gui": 0, "vi_sao": "Chặn thư trong ca kiểm"}), \
			patch.object(lc, "_vet", lambda *a, **k: None):
		kq = lc.ghi_nhan_khop(lo["ma"])
	bo = hs._but_toan_cua_ho_so(h.name)
	_DA_TAO.extend((b["doctype"], b["name"]) for b in bo)
	bo2 = hs._but_toan_cua_ho_so(h2.name)
	_DA_TAO.extend((b["doctype"], b["name"]) for b in bo2)
	la("kết quả từng dòng", sorted((x["ho_so"], x["ok"]) for x in kq["ket_qua"]), sorted([(h.name, 1), (h2.name, 0)]))
	la("hồ sơ đã duyệt thành Đã thanh toán", frappe.db.get_value(DT, h.name, "trang_thai"), hs.TT_DA_TRA)
	la("hồ sơ chờ giám đốc giữ nguyên", frappe.db.get_value(DT, h2.name, "trang_thai"), hs.TT_CHO_GD)
	la("hồ sơ chờ giám đốc không có bút toán", bo2, [])
	la("một bút toán", len(bo), 1)
	pe = frappe.get_doc(bo[0]["doctype"], bo[0]["name"])
	tk_nh = frappe.db.get_value("Bank Account", g.bank_account, "account")
	gl = frappe.get_all("GL Entry", filters={"voucher_type": pe.doctype, "voucher_no": pe.name, "is_cancelled": 0},
		fields=["account", "debit", "credit", "party"])
	la("Nợ đúng tài khoản phải trả của hoá đơn", [(r.account, float(r.debit), r.party) for r in gl if float(r.debit) > 0],
		[(hd.credit_to, float(tien), hd.supplier)])
	la("Có đúng tài khoản ngân hàng của dòng sao kê", [(r.account, float(r.credit)) for r in gl if float(r.credit) > 0], [(tk_nh, float(tien))])
	la("trả vào đúng hoá đơn", [(r.reference_name, float(r.allocated_amount)) for r in pe.references], [(hd.name, float(tien))])
	g.reload()
	la("sao kê đã đối chiếu lõi", g.status, "Reconciled")
	g2.reload()
	dung("sao kê của hồ sơ chờ giám đốc chưa đối chiếu", g2.status != "Reconciled")
	la("bản ghi thật giữ nguyên", _dem_that(), truoc)


@ca("v780 lô chi: sửa tài khoản nhận trên hồ sơ thì lô sang bản mới, kế toán duyệt bản cũ bị từ chối")
def _ban_moi():
	chung = _ngan_hang_gia(cong_ty())
	hd, h, g = _cho_giam_doc(2210000, tk_ba=chung)
	hd2, h2, g2 = _cho_giam_doc(1430000, tk_ba=chung)
	lo = _tao_lo([h.name, h2.name])
	la("bản đầu", lo["ban"], 1)
	frappe.db.set_value(DT, h.name, "stk_nhan", "0007770001", update_modified=False)
	loi = ""
	with patch.object(lc, "_vet", lambda *a, **k: None):
		try:
			lc.ke_toan_duyet(lo["ma"], 1)
		except Exception as e:
			loi = str(e)
	dung("từ chối bản cũ, nhận '%s'" % loi, "bản 2" in loi)
	la("lô đã sang bản 2", frappe.db.get_value(lc.DT, lo["ma"], "ban"), 2)
	la("chưa có lần duyệt kế toán", frappe.db.get_value(lc.DT, lo["ma"], "ke_toan_ban") or 0, 0)


# ------------------------------------------------ v784 Gửi BGĐ, UNC cả lô, Chia sẻ UNC


def _lo_da_duyet(ds):
	lo = _tao_lo(ds)
	frappe.db.set_value(lc.DT, lo["ma"], {"ke_toan_ban": lo["ban"], "trang_thai": lc.TT_KT_DUYET}, update_modified=False)
	return lo


@ca("v784 lô chi: Gửi BGĐ đọc nhóm nhà cung cấp thật, ghi bản đã gửi vào cột thật, khoá tin (lô, bản), bấm lần hai bị từ chối")
def _gui_bgd_that():
	from vagabond import kenh_zalo

	chung = _ngan_hang_gia(cong_ty())
	hd, h, g = _cho_giam_doc(2640000, tk_ba=chung)
	hd2, h2, g2 = _cho_giam_doc(1170000, tk_ba=chung)
	lo = _lo_da_duyet([h.name, h2.name])
	nhom = frappe.db.get_value("Supplier", hd.supplier, "supplier_group") or lc.NHOM_KHAC
	bao = []
	with patch.object(kenh_zalo, "co_nhom_nhan", lambda *a: True), \
			patch.object(kenh_zalo, "bao", lambda *a, **k: (bao.append(k), ["ZL-THU"])[1]), \
			patch.object(lc, "_vet", lambda *a, **k: None):
		xem = lc.xem_bgd(lo["ma"])
		la("xem trước gửi được", xem["ly_do"], "")
		r = lc.gui_bgd(lo["ma"], lo["ban"])
		loi = ""
		try:
			lc.gui_bgd(lo["ma"], lo["ban"])
		except Exception as e:
			loi = str(e)
	la("một tin", len(bao), 1)
	la("khoá tin", bao[0]["khoa"], "lo_chi_bgd:%s:%s" % (lo["ma"], lo["ban"]))
	dung("tin mang nhóm nhà cung cấp thật '%s'" % nhom, ("- %s:" % nhom) in bao[0]["noi_dung"])
	dung("tin mang tổng lô", lc.tien_vn(2640000 + 1170000) in bao[0]["noi_dung"])
	la("cột bgd_ban", frappe.db.get_value(lc.DT, lo["ma"], "bgd_ban"), lo["ban"])
	la("màn trả bản đã gửi", r["bgd_ban"], lo["ban"])
	dung("bấm lần hai bị từ chối: '%s'" % loi, "đã gửi" in loi)


@ca("v784 lô chi: màn lô đọc tình trạng UNC từng dòng từ cột thật; Chia sẻ UNC ghi cột dòng lô; đính UNC cả lô gắn File thật, không kéo tệp của chứng từ khác")
def _unc_that():
	chung = _ngan_hang_gia(cong_ty())
	hd, h, g = _cho_giam_doc(1980000, tk_ba=chung)
	hd2, h2, g2 = _cho_giam_doc(1210000, tk_ba=chung)
	lo = _lo_da_duyet([h.name, h2.name])
	frappe.db.set_value(lc.DT, lo["ma"], {"trang_thai": lc.TT_DA_XUAT, "xuat_ban": lo["ban"]}, update_modified=False)
	ct = lc.chi_tiet(lo["ma"])
	dong = {d["ho_so"]: d for d in ct["dong"]}
	dung("mỗi dòng có tình trạng UNC", all(d.get("unc") in lc.NHAN_UNC for d in ct["dong"]))
	co_unc = dong[h.name]["co_unc"]
	if co_unc:
		lc.da_chia_se(lo["ma"], h.name)
		ten = frappe.db.get_value(lc.DT_DONG, {"parent": lo["ma"], "ho_so": h.name}, ["chia_se_luc", "chia_se_boi"], as_dict=True)
		dung("ghi giờ mở chia sẻ", bool(ten.chia_se_luc))
		la("ghi người", ten.chia_se_boi, frappe.session.user)
	# Codex #727: Kiểm lại dựng lại dòng trên doctype thật vẫn giữ dấu chia sẻ.
	frappe.db.set_value(lc.DT_DONG, {"parent": lo["ma"], "ho_so": h2.name}, {"chia_se_luc": "2026-12-11 10:05:00",
		"chia_se_boi": frappe.session.user}, update_modified=False)
	doc = frappe.get_doc(lc.DT, lo["ma"])
	lc._kiem_lai(doc)
	lc._luu(doc)
	giu = frappe.db.get_value(lc.DT_DONG, {"parent": lo["ma"], "ho_so": h2.name}, ["chia_se_luc", "chia_se_boi"], as_dict=True)
	la("Kiểm lại giữ giờ chia sẻ", str(giu.chia_se_luc)[:16], "2026-12-11 10:05")
	la("Kiểm lại giữ người chia sẻ", giu.chia_se_boi, frappe.session.user)
	loi = ""
	try:
		lc.da_chia_se(lo["ma"], "APP-KHONG-CO")
	except Exception as e:
		loi = str(e)
	dung("hồ sơ ngoài lô bị chặn", "không nằm trong lô" in loi)
	# Frappe đọc thử tệp .pdf lúc lưu, nội dung giả hỏng thì nổ: dùng .txt như các ca UNC khác.
	ten_lo = "kt784-unc-lo-%s.txt" % frappe.generate_hash(length=6)
	f = frappe.get_doc({"doctype": "File", "file_name": ten_lo, "content": "UNC ca lo thu", "is_private": 1})
	f.insert(ignore_permissions=True)
	_DA_TAO.append(("File", f.name))
	with patch.object(lc, "_vet", lambda *a, **k: None):
		r = lc.dinh_unc_lo(lo["ma"], frappe.as_json([f.name]))
	la("cột UNC cả lô", frappe.db.get_value(lc.DT, lo["ma"], "unc_lo_tep"), f.name)
	la("File gắn về lô", frappe.db.get_value("File", f.name, ["attached_to_doctype", "attached_to_name"]), (lc.DT, lo["ma"]))
	# v1211: tờ UNC mang tên hồ sơ ngay lúc đính (trước đây chờ nhịp quét); tên gốc vẫn giữ ở File.
	from vagabond import ten_ho_so as ths
	la("màn trả tên hồ sơ", r["unc_lo"]["ten"], ths.ten_tep_chuan(lo["ma"], "uy-nhiem-chi", "", 1, "txt"))
	la("tên gốc giữ nguyên", frappe.db.get_value("File", f.name, "file_name"), ten_lo)
	f2 = frappe.get_doc({"doctype": "File", "file_name": "kt784-unc-hs-%s.txt" % frappe.generate_hash(length=6), "content": "UNC ho so thu", "is_private": 1,
		"attached_to_doctype": DT, "attached_to_name": h2.name})
	f2.insert(ignore_permissions=True)
	_DA_TAO.append(("File", f2.name))
	loi = ""
	with patch.object(lc, "_vet", lambda *a, **k: None):
		try:
			lc.dinh_unc_lo(lo["ma"], frappe.as_json([f2.name]))
		except Exception as e:
			loi = str(e)
	dung("tệp của hồ sơ khác bị từ chối", "không phải tệp" in loi)
	la("File hồ sơ giữ nguyên chỗ gắn", frappe.db.get_value("File", f2.name, "attached_to_name"), h2.name)
