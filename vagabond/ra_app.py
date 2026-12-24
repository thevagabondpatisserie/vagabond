# -*- coding: utf-8 -*-
"""Rà hồ sơ thanh toán trước khi giám đốc duyệt (v976).

Vì sao có tệp này
-----------------
Anh Việt 22/12/2026: ở bước giám đốc, anh mở từng hồ sơ mà không có thời gian
soát cái nào đúng cái nào sai. Hệ thống rà trước, nêu điểm bất thường, xếp ba
nhóm; anh chọn trên thẻ cùng ngày: MỘT nút duyệt cả nhóm Nên duyệt, hai nhóm
kia xử từng hồ sơ.

  Nên duyệt       không thấy điểm nào phải xem
  Cần xem         có điểm giám đốc nên biết trước khi ký, hoặc chưa kiểm được
  Chưa nên duyệt  sai dữ liệu chi: hoá đơn, tài khoản nhận, tiền ra dư

CỔNG KẾ TOÁN (H10.5): tệp này KHÔNG có đường ghi sổ mới và KHÔNG tự duyệt. Mỗi
hồ sơ đi qua đúng cửa `ho_so_tt.duyet(name, "gd")` mà nút trên từng hồ sơ đang
dùng (kể cả lập hoá đơn mua cho hoàn ứng và tự ghi nhận v727), dưới tài khoản
giám đốc đang bấm. Ngay trước khi duyệt, máy chủ khoá hồ sơ và rà lại: dữ liệu
khác với bản giám đốc đã xem thì hồ sơ đó bị bỏ qua, không duyệt.

Luật soát dùng chung với Lô chi (`lo_chi`: hoá đơn, tài khoản nhận, ngưỡng Cài
đặt, tiền ra theo mã và theo dòng gộp cả lô). Bốn chỗ cố ý khác Lô chi, rút từ
lần rà thử 13 hồ sơ thật ngày 22/12/2026:

  - tiền đã ra KHÔNG phải lỗi (kế toán chuyển trước, giám đốc duyệt sau), chỉ
    ghi rõ trên từng hồ sơ;
  - so phiếu nhập theo ĐƠN GIÁ của dòng phiếu nhập, và số lượng cộng mọi hoá
    đơn cùng nối dòng đó: một phiếu nhập chia hai hoá đơn không phải là lệch.
    Hoá đơn thấp hơn phiếu nhập chỉ nhắc, cao hơn mới Cần xem;
  - tài khoản đã trả êm từ lâu cho đúng người nhận thì ngày sửa danh mục hay
    việc nhiều nhà cùng dùng một tài khoản thu hộ chỉ là nhắc;
  - khoản không có hoá đơn (người bán không xuất được: cá nhân, từ thiện) và
    hàng ghi thẳng chi phí (tiếp khách) là bình thường, chỉ nhắc (anh Việt
    22/12/2026).

Phần THUẦN đứng trước vạch, phần chạm hệ đứng sau.
"""

import datetime
import hashlib
import json

from vagabond import lo_chi as lc

DAT, XEM, CHAN = lc.DAT, lc.XEM, lc.CHAN
NHAN = {DAT: "Nên duyệt", XEM: "Cần xem", CHAN: "Chưa nên duyệt"}

# Giá mua tăng: vừa đủ phần trăm, vừa đủ tiền chênh mới đáng làm phiền giám đốc
# (trái cây lên giá 110% nhưng cả dòng chỉ chênh vài chục nghìn thì chỉ nhắc).
GIA_TANG_PT = 10.0
SO_NGAY_GIA = 365
# Mức thường trả: tối thiểu mấy lần đã trả thì mới có cái gọi là "thường".
SO_LAN_THUONG = 3
SO_NGAY_THUONG = 180
MOI_LUOT = 5

TIEN_ROI = "roi"
TIEN_CO_THE = "co_the"
TIEN_MOT_PHAN = "mot_phan"
TIEN_LECH = "lech"
TIEN_CHUA = "chua"


# ================================================================== THUẦN


def _ngay(v):
	if isinstance(v, datetime.datetime):
		return v.date()
	if isinstance(v, datetime.date):
		return v
	try:
		return datetime.date.fromisoformat(str(v or "")[:10])
	except ValueError:
		return None


def _ngay_vn(v):
	d = _ngay(v)
	return d.strftime("%d/%m/%Y") if d else ""


def so_phieu_nhap(ds, cd):
	"""Hoá đơn so với phiếu nhập. THUẦN. Trả (ly, nhac).

	ds: mỗi dòng hoá đơn có nối phiếu nhập {hoa_don, mon, sl_hd, tien_hd,
	sl_nhap, tien_nhap, sl_moi_hd}. Số lượng theo đơn vị kho. sl_moi_hd là tổng
	số lượng MỌI hoá đơn đã ghi sổ nối cùng dòng phiếu nhập đó."""
	ly, nhac, theo = [], [], {}
	for d in ds or []:
		sl_nhap, sl_hd = float(d.get("sl_nhap") or 0), float(d.get("sl_hd") or 0)
		o = theo.setdefault(d.get("hoa_don") or "?", {"hd": 0.0, "nhap": 0.0})
		o["hd"] += float(d.get("tien_hd") or 0)
		if sl_nhap > 0:
			o["nhap"] += float(d.get("tien_nhap") or 0) / sl_nhap * sl_hd
		moi = max(float(d.get("sl_moi_hd") or 0), sl_hd)
		if moi > sl_nhap and lc.lech_vuot(sl_nhap, moi, cd["lo_chi_lech_pt"], dung_sai=lc.DUNG_SAI_SL):
			ly.append((XEM, "%s: hoá đơn tính %s, phiếu nhập chỉ có %s." % (
				d.get("mon") or "Hoá đơn %s" % d.get("hoa_don"), lc._so(moi), lc._so(sl_nhap))))
	for hd, o in theo.items():
		if not lc.lech_vuot(o["nhap"], o["hd"], cd["lo_chi_lech_pt"], cd["lo_chi_lech_tran"]):
			continue
		cau = "Hoá đơn %s %s phiếu nhập %s đ (hoá đơn %s đ, phiếu nhập %s đ)." % (
			hd, "cao hơn" if o["hd"] > o["nhap"] else "thấp hơn", lc.tien_vn(abs(o["hd"] - o["nhap"])),
			lc.tien_vn(o["hd"]), lc.tien_vn(o["nhap"]))
		if o["hd"] > o["nhap"]:
			ly.append((XEM, cau))
		else:
			nhac.append(cau)
	return ly, nhac


def lan_truoc(r, cu):
	"""Dòng mua gần nhất TRƯỚC dòng r: cùng món, cùng nhà cung cấp. THUẦN.

	Chỉ bỏ chính hoá đơn của r. Hoá đơn trước nằm chung một hồ sơ vẫn là mốc so
	giá, không thì hồ sơ gom hai tờ giá nhảy vọt sẽ lọt vào Nên duyệt."""
	moc = (str(r["posting_date"]), str(r["creation"]))
	truoc = [c for c in cu or [] if c["item_code"] == r["item_code"] and c["supplier"] == r["supplier"]
		and c["parent"] != r["parent"] and (str(c["posting_date"]), str(c["creation"])) < moc]
	return max(truoc, key=lambda c: (str(c["posting_date"]), str(c["creation"])), default=None)


def ke(ds, n=3):
	"""Vài mục đầu rồi "và N nữa". THUẦN."""
	ds = sorted(ds or [])
	return ", ".join(ds[:n]) + (" và %d nữa" % (len(ds) - n) if len(ds) > n else "")


def so_gia_mua(ds, nguong_tien):
	"""Đơn giá so lần mua trước của cùng nhà cung cấp. THUẦN. Trả (ly, nhac).

	ds: [{mon, dvt, gia, gia_truoc, ngay_truoc, sl}] theo đơn vị kho."""
	ly, nhac = [], []
	for d in ds or []:
		gia, cu = float(d.get("gia") or 0), float(d.get("gia_truoc") or 0)
		if gia <= 0 or cu <= 0:
			continue
		pt = (gia - cu) / cu * 100.0
		if pt < GIA_TANG_PT - 1e-6:
			continue
		chenh = (gia - cu) * float(d.get("sl") or 0)
		cau = "%s tăng giá %d%% so lần mua %s, dòng này chênh %s đ." % (
			d.get("mon") or "Một món", int(round(pt)), _ngay_vn(d.get("ngay_truoc")), lc.tien_vn(chenh))
		if chenh >= float(nguong_tien or 0):
			ly.append((XEM, cau))
		else:
			nhac.append(cau)
	return ly, nhac


def vuot_muc_thuong(so_tien, da_tra):
	"""Câu cảnh báo khi số tiền hơn gấp đôi mức thường trả. THUẦN.

	da_tra: các số tiền đã trả cho cùng nhà cung cấp. Phải vượt cả lần cao
	nhất, để nhà cung cấp vốn trả lớn nhỏ thất thường không bị báo mãi."""
	ds = sorted(float(v) for v in da_tra or [] if float(v or 0) > 0)
	if len(ds) < SO_LAN_THUONG:
		return ""
	n = len(ds)
	giua = ds[n // 2] if n % 2 else (ds[n // 2 - 1] + ds[n // 2]) / 2.0
	so_tien = float(so_tien or 0)
	if so_tien > 2 * giua and so_tien > ds[-1]:
		return "Số tiền gấp %s lần mức thường trả (%s đ)." % (
			("%.1f" % (so_tien / giua)).replace(".", ","), lc.tien_vn(giua))
	return ""


def dinh_ky(ngay, ngay_cung_tien):
	"""Khoản đều hằng tháng cùng số tiền (bảo trì, diệt côn trùng). THUẦN.

	Từ ba kỳ, kỳ nào cũng cách kỳ trước 20 tới 45 ngày. Giữ đủ mọi lần, kể cả
	hai hồ sơ cùng ngày: một kỳ có hai hồ sơ là dấu trả trùng, không được miễn."""
	ds = sorted(d for d in [_ngay(ngay)] + [_ngay(x) for x in ngay_cung_tien or []] if d)
	return len(ds) >= 3 and all(20 <= (b - a).days <= 45 for a, b in zip(ds, ds[1:]))


def tk_da_quen(stk, da_tra, hom_nay, so_ngay):
	"""Đã trả êm cho đúng người nhận vào đúng số tài khoản này từ lâu chưa. THUẦN.

	da_tra: [{stk, ngay}] hồ sơ Đã thanh toán của chính người nhận. Phải có lần
	trả cách đây ít nhất `so_ngay` ngày (ô Cài đặt tài khoản mới): một lần trả
	hôm qua không chứng minh được số tài khoản vừa sửa là đúng."""
	if not stk:
		return False
	return any(d.get("stk") == stk and _ngay(d.get("ngay")) and (hom_nay - _ngay(d["ngay"])).days >= int(so_ngay or 0)
		for d in da_tra or [])


def soat_tk(x, cd):
	"""Tài khoản nhận. THUẦN. Trả (ly, nhac). Luật gốc ở `lo_chi.kiem_tk`."""
	ai = "người ứng" if x.get("loai") in lc.LOAI_HOAN_UNG else "nhà cung cấp"
	hom_nay, stk = x["hom_nay"], x.get("stk")
	quen = tk_da_quen(stk, x.get("tk_da_tra"), hom_nay, cd["lo_chi_tk_moi_ngay"])
	nhac, ds_tk, khac = [], list(x.get("ds_tk_ncc") or []), list(x.get("ncc_khac") or [])
	if quen:
		ds_tk = [dict(t, sua=None) for t in ds_tk]
		if khac:
			nhac.append("Tài khoản nhận dùng chung với %s; đã trả vào đây nhiều lần." % ke(khac))
			khac = []
	ly = []
	for muc, cau in lc.kiem_tk(stk, ds_tk, khac, x.get("ngan_hang_chuan"), hom_nay, cd, ai=ai):
		if muc == CHAN and stk and not x.get("ngan_hang_chuan") and cau.startswith("Tên ngân hàng"):
			# Danh mục MB chỉ cần cho tệp lô; với việc ký duyệt thì là chỗ cần xem.
			muc, cau = XEM, "Tên ngân hàng nhận ghi chưa rõ, hệ thống không đối chiếu được ngân hàng."
		elif lc.can_khai_tk([(muc, cau)]):
			cau = "Số tài khoản nhận không có trong danh sách tài khoản của %s này." % ai
		ly.append((muc, cau))
	return ly, nhac


def tien_ra(phai, sp, goi_y=None):
	"""Tiền của hồ sơ đã ra khỏi ngân hàng chưa. THUẦN. Trả (khoá, câu, ly).

	sp: {chi, so_gd, gop} như `lo_chi._sepay_lo` trả. goi_y: các dòng sao kê
	đúng số tiền, đúng tài khoản nhưng không mang mã hồ sơ."""
	sp = sp or {}
	so_gd, chi, phai = int(sp.get("so_gd") or 0), float(sp.get("chi") or 0), float(phai or 0)
	if not so_gd:
		if goi_y:
			return TIEN_CO_THE, "Sao kê có dòng đúng số tiền ngày %s, không mang mã hồ sơ." % _ngay_vn(goi_y[0].get("date")), []
		return TIEN_CHUA, "Chưa thấy tiền ra trên sao kê.", []
	if abs(chi - phai) <= lc.DUNG_SAI:
		return TIEN_ROI, "Tiền đã ra đúng %s đ%s." % (lc.tien_vn(chi), " trong lô chi" if sp.get("gop") else ""), []
	if sp.get("gop"):
		return TIEN_LECH, "Lô chi đã trừ tiền nhưng tổng chưa khớp, Kế toán đang phải đối chiếu.", [
			(XEM, "Lô chi chứa hồ sơ này đã trừ tiền nhưng tổng không khớp các lệnh.")]
	if chi > phai:
		return TIEN_LECH, "Sao kê đã chi %s đ." % lc.tien_vn(chi), [
			(CHAN, "Sao kê đã chi %s đ mang mã hồ sơ này, nhiều hơn số phải trả %s đ. Kiểm có chuyển hai lần không." % (
				lc.tien_vn(chi), lc.tien_vn(phai)))]
	return TIEN_MOT_PHAN, "Mới ra %s đ." % lc.tien_vn(chi), []


def xep(x, cd):
	"""Xếp một hồ sơ. THUẦN. x: xem `_doc`. Trả {muc, ly, nhac, tien_ra, tien_ra_cau}."""
	ly, nhac = [], []
	so_tien = float(x.get("so_tien") or 0)
	if so_tien <= 0:
		ly.append((CHAN, "Số tiền phải trả không lớn hơn 0."))
	if x.get("loi_so_tien"):
		ly.append((XEM, "Hệ thống chưa tính được số phải trả: %s" % x["loi_so_tien"]))
	ly += lc.kiem_hoa_don(x.get("hoa_don"))
	if x.get("loi_giu"):
		ly.append((CHAN, x["loi_giu"]))
	a, b = soat_tk(x, cd)
	ly += a
	nhac += b
	khoa, cau_tien, c = tien_ra(so_tien, x.get("sepay"), x.get("goi_y"))
	ly += c
	if x.get("khong_ky"):
		ly.append((XEM, x["khong_ky"]))
	if so_tien >= float(cd["lo_chi_nguong_xem"] or 0) > 0:
		ly.append((XEM, "Khoản từ %s đ trở lên, giám đốc xem trực tiếp." % lc.tien_vn(cd["lo_chi_nguong_xem"])))
	if x.get("trung"):
		if x.get("dinh_ky"):
			nhac.append("Cùng số tiền với kỳ trước, khoản đều hằng tháng.")
		else:
			ly.append((XEM, "Cùng người nhận, cùng số tiền trong %d ngày: %s. Kiểm có trả trùng không." % (
				lc.SO_NGAY_TRUNG, ke(x["trung"]))))
	v = vuot_muc_thuong(so_tien, x.get("muc_da_tra"))
	if v:
		ly.append((XEM, v))
	for a, b in (so_phieu_nhap(x.get("nhap"), cd), so_gia_mua(x.get("gia"), cd["lo_chi_lech_tran"])):
		ly += a
		nhac += b
	if int(x.get("cho_hoa_don") or 0):
		ly.append((XEM, "%d khoản chưa có hoá đơn mua, hoá đơn về sau." % int(x["cho_hoa_don"])))
	for t in x.get("thieu_ct") or []:
		ly.append((XEM, "%s (%s đ): %s." % (t.get("noi_dung"), lc.tien_vn(t.get("so_tien")), t.get("vi_sao"))))
	if int(x.get("khong_hd") or 0):
		nhac.append("%d khoản không có hoá đơn, tổng %s đ, kèm chứng từ khác." % (int(x["khong_hd"]), lc.tien_vn(x.get("tien_khong_hd"))))
	if x.get("lap_la_ky"):
		nhac.append("Người lập và người ký cấp kế toán là một người.")
	return {"muc": lc.gop_muc(ly), "ly": sorted(ly, key=lambda t: -lc.MUC[t[0]]), "nhac": nhac,
		"tien_ra": khoa, "tien_ra_cau": cau_tien}


def dau(x, kq):
	"""Dấu của đúng bản giám đốc đang xem: dữ liệu chi và kết quả rà. THUẦN."""
	goc = [x.get("ma"), x.get("stk") or "", x.get("ten_nhan") or "", x.get("ngan_hang") or "", int(round(float(x.get("so_tien") or 0))),
		[[str(d.get("ten") or ""), int(round(float(d.get("so_tien") or 0)))] for d in x.get("ruot") or []],
		kq["muc"], [list(t) for t in kq["ly"]]]
	return hashlib.sha256(json.dumps(goc, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()[:24]


def duoc_duyet(kq, dau_xem, dau_nay, ca_nhom):
	"""Vì sao không duyệt hồ sơ này. Rỗng là được. THUẦN.

	ca_nhom: bấm nút cả nhóm thì chỉ nhận mức Nên duyệt."""
	if not dau_xem or dau_xem != dau_nay:
		return "Hồ sơ vừa thay đổi sau khi rà, chưa duyệt. Xem lại kết quả mới."
	if kq["muc"] == CHAN:
		return "Chưa nên duyệt, mở hồ sơ để xử lý."
	if ca_nhom and kq["muc"] != DAT:
		return "Hồ sơ cần xem, duyệt riêng từng hồ sơ."
	return ""


# =============================================================== CHẠM HỆ

import frappe  # noqa: E402
from frappe.utils import add_days, cint, flt, getdate, nowdate  # noqa: E402


def _nhap_cua(ds_hd):
	"""Từng dòng hoá đơn có nối phiếu nhập, kèm tổng mọi hoá đơn cùng dòng."""
	if not ds_hd:
		return []
	dong = frappe.get_all("Purchase Invoice Item", filters={"parent": ["in", ds_hd], "pr_detail": ["is", "set"]},
		fields=["parent", "item_name", "stock_qty", "net_amount", "pr_detail"], limit_page_length=0)
	if not dong:
		return []
	ma = sorted({d.pr_detail for d in dong})
	pr = {p.name: p for p in frappe.get_all("Purchase Receipt Item", filters={"name": ["in", ma]},
		fields=["name", "stock_qty", "net_amount"], limit_page_length=0)}
	moi = {}
	for r in frappe.get_all("Purchase Invoice Item", filters={"pr_detail": ["in", ma], "docstatus": 1},
			fields=["pr_detail", "stock_qty"], limit_page_length=0):
		moi[r.pr_detail] = moi.get(r.pr_detail, 0) + flt(r.stock_qty)
	return [{"hoa_don": d.parent, "mon": d.item_name, "sl_hd": flt(d.stock_qty), "tien_hd": flt(d.net_amount),
		"sl_nhap": flt((pr.get(d.pr_detail) or {}).get("stock_qty")), "tien_nhap": flt((pr.get(d.pr_detail) or {}).get("net_amount")),
		"sl_moi_hd": moi.get(d.pr_detail, 0)} for d in dong]


def _gia_cua(ds_hd):
	"""Đơn giá theo đơn vị kho của từng món, và lần mua trước cùng nhà cung cấp."""
	if not ds_hd:
		return []
	nay = frappe.db.sql(
		"""select i.item_code, i.item_name, i.stock_uom, i.stock_qty, i.base_net_amount, i.parent, p.supplier, p.posting_date, p.creation
		from `tabPurchase Invoice Item` i join `tabPurchase Invoice` p on p.name = i.parent
		where p.name in %s and ifnull(i.item_code, '') != '' and i.stock_qty > 0 and p.is_return = 0""",
		(tuple(ds_hd),), as_dict=True)
	if not nay:
		return []
	cu = frappe.db.sql(
		"""select i.item_code, i.stock_qty, i.base_net_amount, i.parent, p.supplier, p.posting_date, p.creation
		from `tabPurchase Invoice Item` i join `tabPurchase Invoice` p on p.name = i.parent
		where p.docstatus = 1 and p.is_return = 0 and i.stock_qty > 0 and i.base_net_amount > 0
		and i.item_code in %s and p.supplier in %s and p.posting_date >= %s
		order by p.posting_date desc, p.creation desc""",
		(tuple({r.item_code for r in nay}), tuple({r.supplier for r in nay}), add_days(nowdate(), -SO_NGAY_GIA)),
		as_dict=True)
	ra = []
	for r in nay:
		t = lan_truoc(r, cu)
		if t:
			ra.append({"mon": r.item_name, "dvt": r.stock_uom, "sl": flt(r.stock_qty), "gia": flt(r.base_net_amount) / flt(r.stock_qty),
				"gia_truoc": flt(t.base_net_amount) / flt(t.stock_qty), "ngay_truoc": t.posting_date})
	return ra


def _lich_su(doc):
	"""Các hồ sơ còn hiệu lực khác của cùng người nhận trong SO_NGAY_GIA ngày."""
	from vagabond.ngan_hang import sach_so_tk

	if not doc.nha_cung_cap:
		return []
	ds = frappe.get_all(lc.DT_HS, filters={"nha_cung_cap": doc.nha_cung_cap, "name": ["!=", doc.name],
		"trang_thai": ["not in", ["Huy", "Tu choi"]], "ngay": [">=", add_days(nowdate(), -SO_NGAY_GIA)]},
		fields=["name", "loai", "ngay", "ngay_thanh_toan", "trang_thai", "con_lai", "tong_tien", "stk_nhan"], limit_page_length=0)
	for h in ds:
		h["tien"] = flt(h.con_lai if h.con_lai is not None else h.tong_tien)
		h["so_tk"] = sach_so_tk(h.stk_nhan or "")
	return ds


def _loi_giu(doc):
	"""Hoá đơn đang bị hồ sơ khác giữ quá dư nợ: đúng cửa kiểm lúc lập hồ sơ."""
	from vagabond.phan_bo_app import kiem

	dong = [d for d in doc.get("dong") or [] if d.get("hoa_don")]
	if not dong or doc.get("vgb_can_ung"):
		return ""
	try:
		kiem(dong, doc.name, khoa=False)
	except frappe.ValidationError as e:
		return str(e)[:300]
	return ""


def _sepay(doc, tep, nho):
	"""Tiền ra của hồ sơ: theo mã hồ sơ, theo dòng gộp của lô đang giữ nó."""
	ma_lo = lc._lo_khac(doc.name)
	if not ma_lo:
		theo_ma = nho["ma_app"] if "ma_app" in nho else lc._hs()._sepay_theo_ma_app([doc.name])
		return theo_ma.get(doc.name) or {}
	if ma_lo not in nho:
		lo = frappe.get_doc(lc.DT, ma_lo)
		nho[ma_lo] = lc._sepay_lo(lo, [{"ho_so": d.ho_so, "so_tien": flt(d.so_tien)} for d in lo.dong])[0]
	return nho[ma_lo].get(doc.name) or {}


def _goi_y(doc):
	from vagabond import doi_chieu_app

	try:
		return doi_chieu_app.goi_y_khong_ma(doc, 1)
	except frappe.ValidationError:
		# Hồ sơ chưa xác định được tài khoản chi (hoàn ứng chờ duyệt chưa có hoá
		# đơn): chỉ mất dòng gợi ý, không phải điểm bất thường.
		return []


def _dm_chung_tu():
	from vagabond.de_nghi_chi import _dm_chung_tu as doc_dm

	return doc_dm()


def _khong_ky(doc):
	"""Vì sao người đang xem không ký được: cùng hai chốt trong `ho_so_tt.duyet`."""
	toi = frappe.session.user
	if "System Manager" in lc._vai():
		return ""
	if doc.nguoi_tao == toi:
		return "Bạn là người lập hồ sơ này, cần người khác duyệt."
	if (doc.fin_boi or "") == toi:
		return "Bạn đã ký cấp kế toán cho hồ sơ này, cần người khác duyệt."
	return ""


def _doc(doc, nho):
	"""Đọc mọi thứ `xep` cần cho một hồ sơ."""
	hs = lc._hs()
	tep = lc._dong_tep(doc)
	hom_nay, so_tien = getdate(nowdate()), flt(tep["so_tien"])
	ds_hd, cho_hd, khong_hd, tien_khong_hd, khong = {}, 0, 0, 0.0, []
	tay = (doc.loai or lc.LOAI_NCC) in (lc.LOAI_TKCT,) + lc.LOAI_HOAN_UNG
	for d in doc.get("dong") or []:
		if d.get("hoa_don"):
			ds_hd[d.hoa_don] = ds_hd.get(d.hoa_don, 0) + flt(d.so_tien)
		elif tay and not cint(d.get("cho_hoa_don")):
			khong_hd += 1
			tien_khong_hd += flt(d.so_tien)
			khong.append({"noi_dung": d.noi_dung, "so_tien": flt(d.so_tien), "loai_chung_tu": d.get("loai_chung_tu"), "tep": d.get("tep")})
		else:
			cho_hd += 1
	hoa_don = []
	for ten, so in ds_hd.items():
		v = frappe.db.get_value("Purchase Invoice", ten, ["docstatus", "outstanding_amount"], as_dict=True) or {}
		hoa_don.append({"ten": ten, "docstatus": cint(v.get("docstatus")) if v else None, "con_no": flt(v.get("outstanding_amount")), "so_tien": so})
	su = _lich_su(doc)
	da_tra = [h for h in su if h.trang_thai == lc.HS_DA_TRA]
	cung = [h for h in su if abs(h["tien"] - so_tien) <= lc.DUNG_SAI]
	moc_trung, moc_thuong = add_days(hom_nay, -lc.SO_NGAY_TRUNG), add_days(hom_nay, -SO_NGAY_THUONG)
	hu = (doc.loai or "") in lc.LOAI_HOAN_UNG
	sp = _sepay(doc, tep, nho)
	return {
		"ma": doc.name, "loai": doc.loai or lc.LOAI_NCC, "so_tien": so_tien, "loi_so_tien": tep["loi_phai"],
		"hoa_don": hoa_don, "loi_giu": "" if lc.kiem_hoa_don(hoa_don) else _loi_giu(doc),
		"cho_hoa_don": cho_hd, "khong_hd": khong_hd, "tien_khong_hd": tien_khong_hd,
		"thieu_ct": hs.thieu_chung_tu(khong, _dm_chung_tu()) if khong else [],
		"stk": tep["so_tk"], "ten_nhan": tep["ten_nhan"], "ngan_hang": tep["ngan_hang"], "ngan_hang_chuan": tep["chuan"],
		"ds_tk_ncc": lc._tk_ncc(doc.nha_cung_cap), "ncc_khac": lc._ncc_khac(tep["so_tk"], doc.nha_cung_cap),
		"tk_da_tra": [{"stk": h["so_tk"], "ngay": h.ngay_thanh_toan or h.ngay} for h in da_tra],
		"sepay": sp, "goi_y": [] if sp.get("so_gd") else _goi_y(doc),
		"trung": sorted(h.name for h in cung if getdate(h.ngay) >= moc_trung),
		"dinh_ky": dinh_ky(doc.ngay, [h.ngay for h in cung]),
		# Hoàn ứng mỗi đợt một khác, không có "mức thường trả".
		"muc_da_tra": [] if hu else [h["tien"] for h in da_tra if h.loai not in lc.LOAI_HOAN_UNG and getdate(h.ngay) >= moc_thuong],
		"nhap": _nhap_cua(list(ds_hd)), "gia": _gia_cua(list(ds_hd)),
		"khong_ky": _khong_ky(doc), "lap_la_ky": bool(doc.nguoi_tao and doc.nguoi_tao == doc.fin_boi),
		"ruot": [{"ten": d.get("hoa_don") or d.get("noi_dung"), "so_tien": flt(d.so_tien)} for d in doc.get("dong") or []],
		"hom_nay": hom_nay,
	}


def _ra(doc, cd, nho):
	"""Rà một hồ sơ. Lỗi đọc thì xếp Cần xem, không lặng lẽ bỏ qua."""
	so_tb = len(getattr(frappe.local, "message_log", None) or [])
	try:
		x = _doc(doc, nho)
		kq = xep(x, cd)
	except Exception as e:
		if not isinstance(e, frappe.ValidationError):
			frappe.log_error(frappe.get_traceback(), "ra_app: %s" % doc.name)
		x = {"ma": doc.name, "loai": doc.loai or lc.LOAI_NCC, "stk": doc.stk_nhan,
			"so_tien": flt(doc.con_lai if doc.con_lai is not None else doc.tong_tien)}
		kq = {"muc": XEM, "ly": [(XEM, "Hệ thống chưa rà được hồ sơ này. Mở hồ sơ xem trước khi duyệt.")], "nhac": [],
			"tien_ra": TIEN_CHUA, "tien_ra_cau": "Chưa kiểm được sao kê."}
	finally:
		# Câu lỗi của các phép đọc đã vào kết quả rà, không bật thêm hộp trên màn.
		if getattr(frappe.local, "message_log", None):
			del frappe.local.message_log[so_tb:]
	return x, kq


def _hang(doc, x, kq):
	return {
		"ma": doc.name, "ten": doc.ten_ncc or doc.ten_nguoi_ung or doc.nha_cung_cap or "",
		"loai": x["loai"], "loai_nhan": lc.NHAN_LOAI.get(x["loai"], ""), "tien": x["so_tien"],
		"so_khoan": len(doc.get("dong") or []), "ngay": str(doc.ngay or ""),
		"muc": kq["muc"], "nhan": NHAN[kq["muc"]], "ly": [{"muc": m, "cau": c} for m, c in kq["ly"]], "nhac": kq["nhac"],
		"tien_ra": kq["tien_ra"], "tien_ra_cau": kq["tien_ra_cau"],
		"ky_duoc": 0 if x.get("khong_ky") else 1, "sinh_hd": 1 if x["loai"] == lc.LOAI_HU else 0,
		"dau": dau(x, kq),
	}


@frappe.whitelist()
def ds():
	"""Mọi hồ sơ chờ giám đốc duyệt, đã rà. Chỉ đọc."""
	lc._chan(lc._hs().VAI_GD, "duyệt hồ sơ ở cấp giám đốc")
	rows = ra_het()
	return {"rows": rows, "tong": sum(flt(r["tien"]) for r in rows), "moi_luot": MOI_LUOT}


def ra_het():
	"""Rà mọi hồ sơ chờ giám đốc, không kiểm vai: gọi từ `ds` và từ tin gộp
	mỗi ngày (`tin_ho_so_tt.tin_gop_giam_doc`) để hai nơi nói cùng một kết quả."""
	ds_ten = frappe.get_all(lc.DT_HS, filters={"trang_thai": lc.HS_CHO_GD}, order_by="ngay asc, name asc", pluck="name", limit_page_length=0)
	# Sổ sao kê chỉ quét một lần cho cả danh sách.
	cd, nho, rows = lc.cai_dat(), {"ma_app": lc._hs()._sepay_theo_ma_app(ds_ten)}, []
	for ten in ds_ten:
		doc = frappe.get_doc(lc.DT_HS, ten)
		rows.append(_hang(doc, *_ra(doc, cd, nho)))
	rows.sort(key=lambda r: -lc.MUC[r["muc"]])
	return rows


def _duyet_mot(ma, dau_xem, ca_nhom, cd):
	"""Khoá, rà lại, rồi đi đúng cửa duyệt của từng hồ sơ."""
	hs = lc._hs()
	# Mỗi hồ sơ một giao dịch: khoá trước, rồi mọi phép đọc sau thấy dữ liệu mới nhất.
	frappe.db.commit()
	tt = frappe.db.get_value(lc.DT_HS, ma, "trang_thai", for_update=True)
	if not tt:
		return {"ma": ma, "ok": 0, "cau": "Không tìm thấy hồ sơ."}
	if tt != lc.HS_CHO_GD:
		return {"ma": ma, "ok": 0, "cau": "Hồ sơ đang %s, không còn chờ giám đốc." % hs.NHAN.get(tt, tt)}
	doc = frappe.get_doc(lc.DT_HS, ma)
	x, kq = _ra(doc, cd, {})
	vi_sao = x.get("khong_ky") or duoc_duyet(kq, dau_xem, dau(x, kq), ca_nhom)
	if vi_sao:
		return {"ma": ma, "ok": 0, "cau": vi_sao}
	r = hs.duyet(ma, "gd")
	tu = r.get("tu_ghi_nhan") or {}
	return {"ma": ma, "ok": 1, "da_tra": 1 if tu.get("ok") else 0,
		"cau": "Đã duyệt, ghi nhận Đã thanh toán." if tu.get("ok") else "Đã duyệt."}


@frappe.whitelist(methods=["POST"])
def duyet(ds=None, ca_nhom=0):
	"""Giám đốc bấm duyệt. ds: [{ma, dau}] đúng những hồ sơ đang hiện trên màn.

	Một hồ sơ hỏng không chặn hồ sơ khác. Tối đa MOI_LUOT hồ sơ một lượt, màn
	gọi nối tiếp, để lượt duyệt dài không quá hạn chờ của máy chủ."""
	hs = lc._hs()
	lc._chan(hs.VAI_GD, "duyệt hồ sơ ở cấp giám đốc")
	ds = frappe.parse_json(ds) if isinstance(ds, str) else ds
	if not isinstance(ds, list) or not ds or not all(isinstance(d, dict) and d.get("ma") for d in ds):
		frappe.throw("Chưa chọn hồ sơ nào để duyệt.")
	if len(ds) > MOI_LUOT:
		frappe.throw("Mỗi lượt duyệt tối đa %d hồ sơ. Tải lại màn rồi bấm lại." % MOI_LUOT)
	cd, kq = lc.cai_dat(), []
	for d in ds:
		ma = str(d["ma"])
		try:
			kq.append(_duyet_mot(ma, str(d.get("dau") or ""), cint(ca_nhom), cd))
		except Exception as e:
			frappe.db.rollback()
			if not isinstance(e, frappe.ValidationError):
				frappe.log_error(frappe.get_traceback(), "ra_app: duyet %s" % ma)
			if getattr(frappe.local, "message_log", None):
				frappe.local.message_log = []
			kq.append({"ma": ma, "ok": 0, "cau": (str(e) or "Lỗi không rõ")[:300]})
	frappe.db.commit()
	return {"ket_qua": kq}
