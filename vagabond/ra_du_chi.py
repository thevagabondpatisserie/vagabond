# -*- coding: utf-8 -*-
"""Rà đợt dự chi công nợ trước khi Kế toán soát, giám đốc duyệt (v1149).

Vì sao có tệp này
-----------------
Anh Việt 28/12/2026, mở đợt dự chi đang chờ duyệt: *"Phần dự chi công nợ này thì
máy có đề xuất được gì cho giám đốc để duyệt không?"*. Màn chỉ có tổng tiền và
danh sách hơn 70 nhà cung cấp, không nói nhà nào nên xem.

Kết quả hiện NGAY trên màn đợt, chỉ nhắc, không chặn nút. Mỗi nhà cung cấp được
chọn trả là một dòng Nên duyệt / Cần xem / Chưa nên duyệt, theo đúng luật của màn
Rà hồ sơ chờ duyệt (`ra_app`, `lo_chi`): dư nợ, giá mua, phiếu nhập, trả trùng,
gấp nhiều lần mức thường trả. Tài khoản nhận, chứng từ và sao kê chưa có ở bước
này nên không rà: hồ sơ thanh toán lập từ đợt còn qua cửa rà của giám đốc.

CỔNG KẾ TOÁN (H10.5): tệp chỉ ĐỌC, không ghi sổ, không duyệt thay.

Phần THUẦN đứng trước vạch, phần chạm hệ đứng sau.
"""

from vagabond import lo_chi as lc
from vagabond import ra_app as ra

DAT, XEM, CHAN = lc.DAT, lc.XEM, lc.CHAN


# ================================================================== THUẦN

def xep_ncc(x, cd):
	"""Xếp phần trả của một nhà cung cấp. THUẦN. Trả {muc, ly, nhac}.

	x: {so_tien, con_tra, hoa_don, nhap, gia, muc_da_tra, trung, dinh_ky, tra_truoc}."""
	so_tien = float(x.get("so_tien") or 0)
	ly, nhac = list(lc.kiem_hoa_don(x.get("hoa_don"))), []
	nguong = float(cd["lo_chi_nguong_xem"] or 0)
	v = ra.vuot_muc_thuong(so_tien, x.get("muc_da_tra"))
	if v:
		ly.append((XEM, v))
	# Tiền đã trả trước cộng phần trả đợt này mà vượt số còn nợ thì là trả dư. Còn
	# trong mức nợ (cọc một nửa, nay trả nửa kia) thì đúng, chỉ nhắc nối phiếu.
	truoc = float(x.get("tra_truoc") or 0)
	if truoc > lc.DUNG_SAI:
		if so_tien + truoc > float(x.get("con_tra") or 0) + lc.DUNG_SAI:
			ly.append((XEM, "Đã trả trước %s đ chưa nối hoá đơn, trả thêm đợt này là vượt số còn nợ. Kế toán nối trước để không trả hai lần." % lc.tien_vn(truoc)))
		else:
			nhac.append("Đã trả trước %s đ chưa nối hoá đơn, cộng đợt này vẫn trong số còn nợ." % lc.tien_vn(truoc))
	if x.get("trung"):
		if x.get("dinh_ky"):
			nhac.append("Cùng số tiền với kỳ trước, khoản đều hằng tháng.")
		else:
			ly.append((XEM, "Cùng số tiền trong %d ngày với hồ sơ %s. Kiểm có trả trùng không." % (lc.SO_NGAY_TRUNG, lc.ke(x["trung"]))))
	a, b = ra.soat_mua(x.get("nhap"), x.get("gia"), cd)
	ly += a
	nhac += b
	if so_tien >= nguong > 0:
		ly.append((XEM, "Khoản từ %s đ trở lên, giám đốc xem trực tiếp." % lc.tien_vn(nguong)))
	return {"muc": lc.gop_muc(ly), "ly": sorted(ly, key=lambda t: -lc.MUC[t[0]]), "nhac": nhac}


def sap(rows):
	"""Nặng trước, rồi tiền lớn trước. THUẦN."""
	return sorted(rows, key=lambda r: (-lc.MUC[r["muc"]], -float(r["tien"]), r["ten"]))


def qua_han_chua_chon(dong, hom_nay):
	"""Nhà cung cấp có hoá đơn đã quá hạn mà đợt này không trả đồng nào. THUẦN.
	Trả [{ten, tien, so}] tiền lớn trước. Nhà đang được trả một phần thì không nêu:
	phần gia hạn của họ là kết quả thương lượng."""
	co_tra = {d["ncc"] for d in dong or [] if float(d.get("so_tra") or 0) > 0 or d.get("app")}
	m = {}
	for d in dong or []:
		if d["ncc"] in co_tra or not d.get("han") or str(d["han"]) >= str(hom_nay) or float(d.get("co_the_tra") or 0) <= 0:
			continue
		o = m.setdefault(d["ncc"], {"ten": d.get("ten_ncc") or d["ncc"], "tien": 0.0, "so": 0})
		o["tien"] += float(d["co_the_tra"])
		o["so"] += 1
	return sorted(m.values(), key=lambda o: (-o["tien"], o["ten"]))


# ================================================================== CHẠM HỆ

import frappe  # noqa: E402
from frappe.utils import add_days, cint, flt, getdate, nowdate  # noqa: E402

from vagabond import du_chi as dc  # noqa: E402


def _no_nay(ds_hd):
	"""{hoá đơn: {docstatus, con}}: phần còn đề nghị được LÚC NÀY = dư nợ trừ phần hồ
	sơ khác đang giữ. MỘT nguồn cho mọi phép so của đợt; số lưu trên dòng là lúc soạn,
	có thể đã cũ (Codex PR #1149)."""
	if not ds_hd:
		return {}
	giu = dc._dang_giu(ds_hd)
	return {r.name: {"docstatus": cint(r.docstatus), "con": max(0.0, flt(r.outstanding_amount) - flt(giu.get(r.name)))}
		for r in frappe.get_all("Purchase Invoice", filters={"name": ["in", ds_hd]}, fields=["name", "docstatus", "outstanding_amount"], limit_page_length=0)}


def _doc_ncc(ncc, dong, nay, tra_truoc, con_tra):
	"""Đọc mọi thứ `xep_ncc` cần cho một nhà cung cấp trong đợt."""
	hom_nay, ds_hd = getdate(nowdate()), [d.hoa_don for d in dong]
	so_tien = sum(flt(d.so_tra) for d in dong)
	hoa_don = []
	for d in dong:
		v = nay.get(d.hoa_don) or {}
		hoa_don.append({"ten": d.hoa_don, "docstatus": v.get("docstatus"), "con_no": v.get("con"), "so_tien": flt(d.so_tra)})
	su = ra._lich_su(frappe._dict(nha_cung_cap=ncc, name=""))
	cung = [h for h in su if ra.cung_tien(h, so_tien, so_tien)]
	moc_trung, moc_thuong = add_days(hom_nay, -lc.SO_NGAY_TRUNG), add_days(hom_nay, -ra.SO_NGAY_THUONG)
	return {
		"so_tien": so_tien, "con_tra": con_tra, "hoa_don": hoa_don, "tra_truoc": tra_truoc,
		"nhap": lc._nhap_cua(ds_hd), "gia": ra._gia_cua(ds_hd),
		"muc_da_tra": [h["tien"] for h in su if h.trang_thai == lc.HS_DA_TRA and h.loai not in lc.LOAI_HOAN_UNG and getdate(h.ngay) >= moc_thuong],
		"trung": sorted(h.name for h in cung if getdate(h.ngay) >= moc_trung),
		"dinh_ky": ra.dinh_ky(hom_nay, [h.ngay for h in cung]),
	}


def _ra_ncc(ncc, *ts, cd):
	"""Rà một nhà cung cấp. Lỗi đọc thì xếp Cần xem, không lặng lẽ bỏ qua."""
	try:
		return xep_ncc(_doc_ncc(ncc, *ts), cd)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ra_du_chi: %s" % ncc)
		return {"muc": XEM, "ly": [(XEM, "Hệ thống chưa rà được nhà cung cấp này. Mở các hoá đơn xem trước khi duyệt.")], "nhac": []}


@frappe.whitelist()
def dot(ma):
	"""Kết quả rà của đợt dự chi đang chờ Kế toán soát hay giám đốc duyệt. Chỉ đọc.

	Đợt ở bước khác thì ket là None."""
	ho = dc._ho_so()
	dc._chan(ho.VAI_FIN | ho.VAI_GD, "duyệt đợt dự chi")
	doc = frappe.get_doc(dc.DT, ma)
	if doc.trang_thai not in (dc.TT_CHO_FIN, dc.TT_CHO_GD):
		return {"ket": None}
	nhom = dc.gop_theo_ncc(doc.dong)
	nay = _no_nay([d.hoa_don for d in doc.dong if d.hoa_don])
	con_nay = lambda d: flt((nay.get(d.hoa_don) or {}).get("con"))  # noqa: E731
	truoc = dc.tra_truoc_chua_noi([k for k, _ds in nhom])
	con, cd, rows = {}, lc.cai_dat(), []
	for d in doc.dong:
		con[d.nha_cung_cap] = con.get(d.nha_cung_cap, 0.0) + con_nay(d)
	for ncc, ds in nhom:
		kq = _ra_ncc(ncc, ds, nay, flt((truoc.get(ncc) or {}).get("tien")), con[ncc], cd=cd)
		rows.append({"ncc": ncc, "ten": ds[0].ten_ncc or ncc, "tien": sum(flt(d.so_tra) for d in ds), "so_hd": len(ds),
			"muc": kq["muc"], "nhan": ra.NHAN[kq["muc"]], "ly": [{"muc": m, "cau": c} for m, c in kq["ly"]], "nhac": kq["nhac"]})
	rows = sap(rows)
	muc = rows[0]["muc"] if rows else DAT
	bo = qua_han_chua_chon([{"ncc": d.nha_cung_cap, "ten_ncc": d.ten_ncc, "han": str(d.han_du_tinh or ""), "so_tra": d.so_tra,
		"co_the_tra": con_nay(d), "app": d.ho_so_app} for d in doc.dong], nowdate())
	return {"ket": {"ma": doc.name, "muc": muc, "nhan": ra.NHAN[muc], "rows": rows, "qua_han": bo}}
