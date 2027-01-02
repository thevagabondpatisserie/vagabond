# -*- coding: utf-8 -*-
"""Soát đơn sót hoá đơn, đi từ ĐƠN và từ TIỀN chứ không đi từ tờ hoá đơn (v1401, anh Việt 02/01/2027).

Anh Việt: "soát mấy lần rồi mà vẫn sót". Mọi chuông cũ (đơn còn treo 23:55, hoá đơn điện tử sót, bill quầy
hôm trước) đều bắt đầu từ bảng hoá đơn bán, trong 14 ngày, theo quầy đang bật. Đơn chưa từng sinh tờ nào, đơn đã
thu tiền mà quên bấm Đã giao, tờ nháp quá 14 ngày, khoản tiền mang mã bill đã mất thì không chuông nào thấy.

Sáu nguồn, KHÔNG có cửa sổ ngày trượt (chỉ có mốc bắt đầu, xem MOC):
  1. sổ đơn ERP (gồm đơn cũ chép từ Pancake): qua ngày giao mà chưa có tờ nào;
  2. đơn sỉ web, đơn thiết kế riêng, đơn chat (Sales Order có mã riêng), và hợp đồng đã qua ngày sự kiện;
  3. hoá đơn nháp, tạm tính mà danh sách Đơn còn treo không tính tới;
  4. hoá đơn đã ghi sổ, qua ngày mà chưa có số hoá đơn điện tử;
  5. tiền vào ngân hàng mang mã đơn, mã bill mà không còn đơn hay bill nào giữ;
  6. hoá đơn máy đã xuất lúc hết ngày dù còn thiếu thông tin (xuat_khong_chan), tới khi được bổ sung.

Phần soát chỉ ĐỌC và NHẮC, không chặn ai. Dấu "đã soát" kèm lý do là của kế toán; số tiền hoặc tình trạng đổi thì
đơn tự hiện lại.
Mỗi tối 21:35 máy tự xử đơn đã chắc là bán (tu_xu; anh Việt 02/01/2027: "Máy xử luôn được không? Cho luồng automation
vào đây"): đơn đã giao thì lập hoá đơn, tờ nháp cũ thì chuyển sang hôm nay, rồi đi đúng đường ghi sổ có sẵn. Không thấy
tiền, lệch tiền vẫn xuất: tiền thiếu nằm ở phải thu. Đơn máy để lại cho người đều kèm câu vì sao (may_cho).
Tiền của đơn đã HUỶ thuộc màn hoàn tiền (don_huy.py), không lặp ở đây.
"""

import re

import frappe
from frappe.utils import cint, flt

from vagabond import ghi_so_dieu_kien, ma_bill, so_don_erp_thuan as sdt, xuat_khong_chan

DT = "Vagabond Don Da Soat"
KHOA_NHO = "vgb_don_sot_cho_viec"
# Trước 01/08/2026 tiệm xuất hoá đơn bằng Fabi, hệ không có đủ đơn để đối chiếu.
MOC = "2026-08-01"
# Hoá đơn nháp: tháng 08/2026 là bản chép từ Fabi; NVHTN chạy thử song song với Fabi tới hết 09/2026. Ghi sổ các tờ
# đó là nhân đôi doanh thu, nên không được đưa vào danh sách.
MOC_NHAP = "2026-09-01"
MOC_NHAP_QUAY = {"NVHTN": "2026-10-01"}

# Trạng thái đơn đã tính doanh số, cùng nghĩa với ban_hang.TT_DOANH_SO (ca kiểm giữ hai nơi bằng nhau).
DA_GIAO = (3, 16)

LY_DO = {
	"giao_chua_hd": "Đã giao, chưa có hoá đơn",
	"thu_chua_giao": "Đã thu tiền, qua ngày giao, chưa bấm Đã giao",
	"qua_ngay": "Qua ngày giao, chưa giao và chưa thu",
	"hop_dong": "Hợp đồng qua ngày, chưa có hoá đơn",
	"nhap": "Hoá đơn còn nháp",
	"chua_hddt": "Đã ghi sổ, chưa có hoá đơn điện tử",
	"tien_mat_bill": "Tiền đã về, không thấy bill",
	"thieu_sau": "Đã xuất hoá đơn, còn thiếu thông tin",
}
VIEC = {
	"giao_chua_hd": "Kế toán lập hoá đơn cho đơn",
	"thu_chua_giao": "Sales xác nhận: đã giao thì bấm Đã giao, không giao thì huỷ đơn và hoàn tiền",
	"qua_ngay": "Sales xác nhận: đã giao thì bấm Đã giao, không giao thì huỷ đơn",
	"hop_dong": "Kế toán gắn hoá đơn vào hợp đồng, hoặc lập hoá đơn",
	"nhap": "Kế toán mở hoá đơn, kiểm ngày và tiền rồi ghi sổ hoặc huỷ",
	"chua_hddt": "Kế toán mở hoá đơn, bấm Xuất hoá đơn điện tử",
	"tien_mat_bill": "Quầy tìm lại bill của khoản này",
	"thieu_sau": "Kế toán bổ sung, hoá đơn sai thì huỷ hoặc xuất bù",
}

RE_BILL = re.compile(r"(?<![0-9A-Z])%s(?![0-9A-Z])" % ma_bill.mau_do())
RE_DON = re.compile(r"(?<![0-9A-Z])%s(?![0-9A-Z])" % sdt.RE_MA.pattern)


# ------------------------------------------------------------- phép thuần


def _ngay(v):
	return str(v or "")[:10]


def ma_trong(mo_ta):
	"""THUẦN: mọi mã đơn, mã bill trong nội dung chuyển khoản."""
	s = str(mo_ta or "").upper()
	return set(RE_BILL.findall(s)) | set(RE_DON.findall(s)) | sdt.ma_so_trong(s)


def _dong(nhom, ma, loai, ngay, tien, nguon, **them):
	return dict({"khoa": "%s:%s" % (nhom, ma), "nhom": nhom, "ma": str(ma), "loai": loai, "ngay": _ngay(ngay), "tien": flt(tien),
		"nguon": nguon, "ten": "", "sdt": "", "mo": str(ma)}, **them)


def tu_so_don(don, co_hd, tien_ve, hom_nay):
	"""THUẦN: đơn của sổ đơn ERP đã qua ngày giao mà chưa có tờ hoá đơn nào còn sống.

	co_hd: tập mã đã có hoá đơn (nháp còn sống hoặc đã ghi sổ; nháp do nguồn hoá đơn lo). tien_ve: {mã: tiền} đọc từ sao kê,
	vì ô đã trả trên đơn có thể chưa được ghi."""
	ra = []
	for d in don:
		ma, ngay = str(d.get("name")), _ngay(d.get("giao_luc") or d.get("creation"))
		if d.get("trang_thai") in sdt.DA_HUY or flt(d.get("phai_tra")) <= 0 or ma in co_hd or not MOC <= ngay < hom_nay:
			continue
		thu = max(flt(d.get("da_tra")), flt((tien_ve or {}).get(ma)))
		loai = "giao_chua_hd" if d.get("trang_thai") == sdt.TT_DA_NHAN else "thu_chua_giao" if thu >= 1 else "qua_ngay"
		ra.append(_dong("don", ma, loai, ngay, d.get("phai_tra"), "Đơn đặt trước", tt_don=d.get("trang_thai"), ten=d.get("ten_khach") or "", sdt=d.get("sdt") or "", da_thu=thu))
	return ra


def tu_phieu_dat(ds, co_hd, hom_nay):
	"""THUẦN: đơn sỉ web, thiết kế riêng, đơn chat (Sales Order có mã riêng) đã qua ngày giao, chưa có hoá đơn."""
	return [_dong("dat", d["ma"], "hop_dong", d.get("delivery_date"), d.get("grand_total"), "Đơn sỉ, thiết kế riêng", ten=d.get("customer_name") or "", mo=d["name"], kieu=d.get("kieu") or "")
		for d in ds if d.get("ma") and d["ma"] not in co_hd and d.get("status") != "Closed" and flt(d.get("grand_total")) > 0
		and MOC <= _ngay(d.get("delivery_date")) < hom_nay]


def tu_hop_dong(ds, co_hd, hom_nay):
	"""THUẦN: hợp đồng chưa huỷ, đã qua ngày sự kiện, không có hoá đơn nào gắn vào."""
	return [_dong("hop_dong", d["name"], "hop_dong", d.get("ngay_su_kien"), d.get("gia_tri"), "Hợp đồng", ten=d.get("ten_khach") or d.get("ten") or "")
		for d in ds if d["name"] not in co_hd and d.get("trang_thai") != "Huỷ" and flt(d.get("gia_tri")) > 0 and MOC <= _ngay(d.get("ngay_su_kien")) < hom_nay]


def da_co_o_don_treo(r, tu_14, quay_bat):
	"""THUẦN: tờ nháp này đã nằm trong danh sách Đơn còn treo 14 ngày (ban_hang._loc_nhap) chưa."""
	if cint(r.get("vgb_tam_tinh")) or _ngay(r.get("posting_date")) < tu_14:
		return False
	quay = (r.get("vgb_quay") or "").strip()
	return quay in quay_bat if quay else bool(r.get("custom_pancake_id"))


def tu_hoa_don(ds, hom_nay, tu_14, quay_bat):
	"""THUẦN: tờ nháp ngoài tầm danh sách cũ, và tờ đã ghi sổ qua ngày mà chưa có hoá đơn điện tử."""
	ra = []
	for r in ds:
		ngay, quay = _ngay(r.get("posting_date")), (r.get("vgb_quay") or "").strip()
		if cint(r.get("vgb_huy")) or cint(r.get("is_return")) or flt(r.get("grand_total")) <= 0 or ngay >= hom_nay:
			continue
		if r.get("docstatus") == 1:
			if (r.get("custom_hddt_so") or "").strip() or ngay < MOC:
				continue
			loai = "chua_hddt"
		elif ngay < MOC_NHAP_QUAY.get(quay, MOC_NHAP) or da_co_o_don_treo(r, tu_14, quay_bat):
			continue
		else:
			loai = "nhap"
		ra.append(_dong("hd", r["name"], loai, ngay, r.get("grand_total"), "Quầy " + quay if quay else "Hoá đơn Sales",
			ten=r.get("customer_name") or "", hien=r.get("custom_pancake_display_id") or r["name"], quay=quay, tam_tinh=cint(r.get("vgb_tam_tinh")),
			don="" if quay else str(r.get("custom_pancake_id") or ""),
			tang_cho=1 if (r.get("vgb_pt_thanh_toan") or "") == ghi_so_dieu_kien.HANG_TANG and (r.get("vgb_tang_duyet") or "") != ghi_so_dieu_kien.TANG_DA_DUYET else 0))
	return ra


def tu_thieu(ds, khach_le, tien_ve, ma_dung=None, mua_dung=None):
	"""THUẦN: tờ máy xuất lúc hết ngày còn thiếu gì, tính theo tình trạng BÂY GIỜ. Tờ hôm nay cũng kê: đã xuất rồi."""
	ra = []
	for r in ds:
		ve = max([flt(tien_ve.get(str(r.get(o) or "").strip().upper())) for o in ("name", "vgb_ma_tham_chieu", "custom_pancake_display_id")])
		con = xuat_khong_chan.con_thieu(r, khach_le, ve, ma_dung, mua_dung)
		if con and not cint(r.get("is_return")):
			quay = (r.get("vgb_quay") or "").strip()
			ra.append(_dong("thieu", r["name"], "thieu_sau", r.get("posting_date"), r.get("grand_total"), "Quầy " + quay if quay else "Hoá đơn Sales",
				ten=r.get("customer_name") or "", hien=r.get("custom_pancake_display_id") or r["name"], thieu=xuat_khong_chan.cau(con)))
	return ra


def tu_tien(gd, da_biet, hom_nay):
	"""THUẦN: khoản tiền vào mang mã mà KHÔNG mã nào trong nội dung còn đơn hay bill giữ. da_biet: tập mã còn chủ."""
	ra = []
	for g in gd:
		ma = sorted(g["ma"])
		if ma and not (g["ma"] & da_biet) and _ngay(g.get("date")) < hom_nay:
			ra.append(_dong("tien", g["name"], "tien_mat_bill", g.get("date"), g.get("deposit"), "Tiền về", hien=", ".join(ma), mo=""))
	return ra


def tach_da_soat(rows, dau):
	"""THUẦN: (còn phải xử, đã soát). Dấu chỉ còn giá trị khi tình trạng và số tiền y như lúc soát."""
	con, xong = [], []
	for r in rows:
		d = (dau or {}).get(r["khoa"])
		if d and d.get("loai") == r["loai"] and abs(flt(d.get("tien")) - r["tien"]) < 1:
			xong.append(dict(r, ly_do_soat=d.get("ly_do") or "", nguoi_soat=d.get("nguoi") or ""))
		else:
			con.append(r)
	return con, xong


def gan_goi_y(rows, hd):
	"""THUẦN: đơn không có tờ nào nhưng có bill đã ghi sổ cùng số tiền, cùng số điện thoại: có thể quầy đã nhập tay.

	Chỉ GỢI Ý để người kiểm, không tự bỏ khỏi danh sách: hai lần mua cùng tiền của một khách là chuyện có thật."""
	theo = {}
	for r in hd:
		theo.setdefault(round(flt(r.get("grand_total"))), []).append(r)
	for d in rows:
		so = re.sub(r"\D", "", d.get("sdt") or "")[-9:]
		if len(so) == 9 and d["nhom"] == "don":
			co = [r["name"] for r in theo.get(round(d["tien"]), []) if so in re.sub(r"[^0-9A-Za-z]", "", str(r.get("remarks") or ""))]
			if co:
				d["goi_y"] = co[0]
	return rows


LOAI_DON = ("giao_chua_hd", "thu_chua_giao", "qua_ngay")


def viec_may(r, quay_bat):
	"""THUẦN: (việc máy tự làm, câu vì sao để lại cho người). Việc: "lap" lập hoá đơn cho đơn, "ghi" ghi sổ tờ nháp, "" là để lại.

	Chỉ làm khi CHẮC là đã bán: đơn có dấu Đã giao (ở đơn hoặc ở vận đơn), bill của quầy đang bật tự ghi sổ. Tiền chưa thấy
	hay lệch không phải lý do để lại (QT-34). Để lại khi có dấu hiệu không bán hoặc đã có hoá đơn khác."""
	if r["loai"] not in LOAI_DON + ("nhap",):
		return "", ""
	if r.get("goi_y"):
		return "", "Có thể đã có hoá đơn %s, Kế toán so món rồi đánh dấu đã soát." % r["goi_y"]
	if cint(r.get("tam_tinh")):
		return "", "Phiếu tạm tính, quầy xác nhận khách đã trả tiền chưa."
	if r.get("tang_cho"):
		return "", "Đơn hàng tặng chưa duyệt."
	if r.get("to_huy"):
		return "", "Hoá đơn %s của đơn này đã huỷ, máy không lập lại. Kế toán xem có phải xuất lại không." % r["to_huy"]
	la_don = r["nhom"] == "don" or r.get("don")
	if not la_don:
		if r.get("quay") in quay_bat:
			return "ghi", ""
		return "", "Quầy này không bật tự ghi sổ, Kế toán ghi sổ tay." if r.get("quay") else "Tờ không gắn đơn nào, Kế toán mở xem."
	if r.get("tt_don") in sdt.DA_HUY:
		return "", "Đơn đã huỷ, Kế toán huỷ tờ nháp và xem có phải hoàn tiền không."
	vd = r.get("van_don") or ()
	if "Đã giao" not in vd and "Không giao được" in vd:
		return "", "Vận đơn ghi Không giao được. Sales xác nhận hoàn tiền hay đã giao lại."
	if "Đã giao" in vd or r.get("tt_don") in DA_GIAO:
		return ("lap" if r["nhom"] == "don" else "ghi"), ""
	return "", "Chưa có dấu Đã giao ở đơn lẫn vận đơn."


def soan_tin(con, tien_vn, toi_da=5):
	"""THUẦN: các dòng nối vào tin 23:55. Rỗng khi không sót gì."""
	if not con:
		return []
	dem = {}
	for r in con:
		dem.setdefault(r["loai"], []).append(r)
	ra = ["Ngoài danh sách trên còn %d đơn sót hoá đơn, %s đ:" % (len(con), tien_vn(sum(r["tien"] for r in con)))]
	ra += ["%d đơn: %s (%s đ)" % (len(dem[k]), LY_DO[k], tien_vn(sum(r["tien"] for r in dem[k]))) for k in LY_DO if k in dem]
	moi = sorted(con, key=lambda r: r["ngay"], reverse=True)[:toi_da]
	ra.append("Mới nhất: " + ", ".join("#" + str(r.get("hien") or r["ma"]) for r in moi))
	return ra


# ------------------------------------------------------------- chạm hệ


def _hom_nay():
	from frappe.utils import nowdate

	return str(nowdate())


def _lo(ds, n=500):
	ds = sorted(ds)
	return [ds[i:i + n] for i in range(0, len(ds), n)]


def _pham_vi(loc, chi, nhom):
	"""Ca kiểm truyền chi={nhóm: [tên]}: chỉ đọc bản ghi của ca (#592)."""
	return loc if chi is None else loc + [["name", "in", list(chi.get(nhom) or []) or [""]]]


def _doc(dt, loc, cot):
	return frappe.get_all(dt, filters=loc, fields=cot, limit_page_length=0)


def _chu_hoa_don(ma):
	"""Tập mã đang có hoá đơn còn sống (nháp chưa huỷ hoặc đã ghi sổ), tra ở cả ba ô mã.

	Đơn cũ có mã nội bộ khác mã khách cầm: sổ đơn giữ mã nội bộ, tờ giữ nó ở custom_pancake_id (Codex #1489)."""
	co = set()
	for lo in _lo(ma):
		for o in ("custom_pancake_id", "custom_pancake_display_id", "vgb_ma_tham_chieu"):
			co |= {str(r[o]).strip().upper() for r in _doc("Sales Invoice", [[o, "in", lo], ["docstatus", "<", 2], ["vgb_huy", "=", 0], ["is_return", "=", 0]], [o])}
	return co


def _sao_ke(hom_nay, chi):
	ds = _doc("Bank Transaction", _pham_vi([["docstatus", "<", 2], ["deposit", ">", 0], ["date", ">=", MOC]], chi, "tien"),
		["name", "date", "deposit", "description", "reference_number", "vgb_ma_sepay", "vgb_don_noi", "allocated_amount"])
	for g in ds:
		g["ma"] = ma_trong(" ".join(str(g.get(o) or "") for o in ("description", "reference_number", "vgb_ma_sepay", "vgb_don_noi")))
	return [g for g in ds if g["ma"]]


def _da_co_chu(rows):
	"""Khoản đã gắn vào một chứng từ bất kỳ (bill lập lại, phiếu công nợ, bút toán) thì không phải sót."""
	from vagabond import doi_soat_sepay

	chu = doi_soat_sepay.chu_cua_giao_dich([r["ma"] for r in rows]) if rows else {}
	return [r for r in rows if r["ma"] not in chu]


def quet(chi=None):
	"""Mọi đơn sót của sáu nguồn, chưa trừ dấu đã soát. Lỗi đọc thì NÉM: im lặng trả thiếu là lại sót."""
	from vagabond import ban_hang, minvoice_an_toan

	nay = _hom_nay()
	don = _doc("Vagabond So Don", _pham_vi([["trang_thai", "not in", list(sdt.DA_HUY)]], chi, "don"),
		["name", "trang_thai", "giao_luc", "creation", "ten_khach", "sdt", "phai_tra", "da_tra"])
	gd = _sao_ke(nay, chi)
	o_ma = [o for o in ("vgb_si_ma", "vgb_tkr_ma", "vgb_cht_ma") if frappe.db.has_column("Sales Order", o)]
	dat = []
	for o in o_ma:
		dat += [dict(r, ma=str(r[o]).strip().upper(), kieu=o[4:-3]) for r in _doc("Sales Order", _pham_vi([["docstatus", "=", 1], [o, "is", "set"]], chi, "dat"),
			["name", "customer_name", "delivery_date", "grand_total", "status", o])]
	hdg = _doc("Hop Dong Ban Hang", _pham_vi([["ngay_su_kien", ">=", MOC]], chi, "hop_dong"), ["name", "ten", "ten_khach", "trang_thai", "ngay_su_kien", "gia_tri"])

	tien_ve = {}
	for g in gd:
		if len(g["ma"]) == 1:  # dòng ghi hai mã: không biết chia cho đơn nào
			m = next(iter(g["ma"]))
			tien_ve[m] = tien_ve.get(m, 0) + flt(g.deposit)
	co_hd = _chu_hoa_don({str(d.name).upper() for d in don} | {d["ma"] for d in dat} | {m for g in gd for m in g["ma"]})
	gan_hd = set()
	for lo in _lo([d.name for d in hdg]):
		gan_hd |= {r.custom_hop_dong for r in _doc("Sales Invoice", [["custom_hop_dong", "in", lo], ["docstatus", "<", 2], ["vgb_huy", "=", 0]], ["custom_hop_dong"])}

	hd = _doc("Sales Invoice", _pham_vi([["docstatus", "=", 0], ["posting_date", ">=", MOC_NHAP], ["vgb_huy", "=", 0]], chi, "hd"), COT_HD)
	hd += _doc("Sales Invoice", _pham_vi([["docstatus", "=", 1], ["posting_date", ">=", MOC], ["is_return", "=", 0], ["custom_hddt_so", "in", ["", None]]], chi, "hd"), COT_HD)

	thieu = _doc("Sales Invoice", _pham_vi([["docstatus", "=", 1], [xuat_khong_chan.O, "is", "set"]], chi, "hd"), COT_HD + COT_THIEU)

	# Đơn đã huỷ: tiền của đơn đó do màn hoàn tiền lo, không phải bill mất.
	ma_gd = {m for g in gd for m in g["ma"]}
	moi_don = set()
	for lo in _lo(ma_gd):
		moi_don |= {str(r.name).upper() for r in _doc("Vagabond So Don", [["name", "in", lo]], ["name"])}
	tien = _da_co_chu(tu_tien([g for g in gd if flt(g.allocated_amount) <= 0], co_hd | moi_don | {d["ma"] for d in dat}, nay))
	from frappe.utils import add_days

	return (tu_so_don(don, co_hd, tien_ve, nay) + tu_phieu_dat(dat, co_hd, nay) + tu_hop_dong(hdg, gan_hd, nay)
		+ tu_hoa_don(hd, nay, str(add_days(nay, -14)), ban_hang._quay_tu_ghi_so()) + tien
		+ tu_thieu(thieu, ban_hang.KHACH_LE, tien_ve, ban_hang._ma_dung_dang, minvoice_an_toan.nguoi_mua_dung))


COT_HD = ["name", "docstatus", "posting_date", "grand_total", "customer_name", "vgb_quay", "vgb_huy", "vgb_tam_tinh", "is_return",
	"custom_hddt_so", "custom_pancake_id", "custom_pancake_display_id", "vgb_pt_thanh_toan", "vgb_tang_duyet"]
COT_THIEU = [xuat_khong_chan.O, "customer", "outstanding_amount", "vgb_ma_tham_chieu", "vgb_khach_no", "vgb_gd_sepay", "custom_nguon",
	"vgb_xhd_ten", "vgb_xhd_mst", "vgb_xhd_dia_chi", "vgb_xhd_email"]


def ket_qua(chi=None):
	"""(còn phải xử, đã soát). MỘT nguồn cho màn, tin 23:55 và dòng Việc cần làm."""
	rows = quet(chi)
	dau = {}
	for lo in _lo([r["khoa"] for r in rows]):
		dau.update({d.khoa: d for d in _doc(DT, [["khoa", "in", lo]], ["khoa", "loai", "tien", "ly_do", "nguoi"])})
	return tach_da_soat(rows, dau)


def gan_viec_may(con):
	"""Gắn may (máy tự làm gì) và may_cho (vì sao để lại) cho từng dòng. MỘT nguồn cho màn và lượt tự xử."""
	from vagabond import ban_hang

	xet = [r for r in con if r["loai"] in LOAI_DON + ("nhap",)]
	tien = sorted({r["tien"] for r in xet if r["nhom"] == "don"})
	if tien:
		gan_goi_y(xet, _doc("Sales Invoice", [["docstatus", "=", 1], ["is_return", "=", 0], ["posting_date", ">=", MOC], ["grand_total", "in", tien]], ["name", "grand_total", "remarks"]))
	don = {r["ma"] if r["nhom"] == "don" else r.get("don") for r in xet} - {"", None}
	vd, tt, huy = {}, {}, {}
	for lo in _lo(don):
		huy.update({str(h.custom_pancake_id): h.name for h in _doc("Sales Invoice", [["custom_pancake_id", "in", lo], ["docstatus", "=", 2]], ["name", "custom_pancake_id"])})
		for v in _doc("Van Don", [["pancake_id", "in", lo]], ["pancake_id", "trang_thai"]):
			vd.setdefault(str(v.pancake_id), []).append(v.trang_thai)
		tt.update({str(d.name): d.trang_thai for d in _doc("Vagabond So Don", [["name", "in", lo]], ["name", "trang_thai"])})
	quay = ban_hang._quay_tu_ghi_so()
	for r in xet:
		ma = r["ma"] if r["nhom"] == "don" else r.get("don")
		r["van_don"] = vd.get(str(ma), [])
		if ma in tt:
			r["tt_don"] = tt[ma]
		if r["nhom"] == "don":
			r["to_huy"] = huy.get(str(ma)) or ban_hang.to_nhap_da_huy_cua_don(ma, r["ngay"])
		r["may"], r["may_cho"] = viec_may(r, quay)
	return con


def tu_xu(toi_da=40, chi=None):
	"""Đơn sót máy tự xử được tối nay: {tên hoá đơn nháp: dòng}. Nơi gọi (ban_hang.tu_keo_don_hom_truoc) chuyển ngày, ghi sổ.

	Ở đây chỉ LẬP tờ nháp cho đơn chưa có tờ. Đơn kế toán đã đánh dấu đã soát thì không đụng. Hỏng thì ghi nhật ký và trả
	rỗng: đơn vẫn nằm trong tin 23:55, lượt chuyển đơn hôm trước vẫn chạy."""
	from vagabond import ban_hang, cua_don

	try:
		con = [r for r in gan_viec_may(ket_qua(chi)[0]) if r.get("may")]
		con.sort(key=lambda r: (r["ngay"], r["ma"]))
		ra = {r["ma"]: frappe._dict(grand_total=r["tien"], custom_pancake_display_id=r.get("hien")) for r in con if r["may"] == "ghi"}
		lap = {r["ma"]: r for r in con if r["may"] == "lap"}
		# Trần đếm tờ LẬP ĐƯỢC, không đếm đơn đã thử: đơn cũ không lập được không chắn đơn sau (Codex #1489). Tờ nháp cũ
		# thì nơi gọi có trần riêng, cũng đếm tờ chuyển được.
		loi, moi, cho = [], 0, list(lap)
		while cho and moi < toi_da:
			# Mỗi lô không quá số tờ còn được lập, nên lô hỏng một phần cũng không lập dư.
			lo, cho = cho[:toi_da - moi], cho[toi_da - moi:]
			don = [(cua_don.doc(m), frappe.utils.getdate(lap[m]["ngay"])) for m in lo]
			kq = ban_hang._dong_bo_doanh_so(im_lang=True, don_san=[x for x in don if x[0]])
			if kq.get("bo_qua"):
				break
			loi += kq.get("loi") or []
			for h in _doc("Sales Invoice", [["custom_pancake_id", "in", lo], ["docstatus", "=", 0], ["vgb_huy", "=", 0]], ["name", "grand_total", "custom_pancake_display_id"]):
				ra[h.name] = h
				moi += 1
		if loi:
			frappe.log_error("\n".join(loi), "soat_tu_don: chua lap duoc hoa don")
		frappe.cache().delete_value(KHOA_NHO)
		return ra
	except Exception:
		frappe.db.rollback()
		frappe.log_error(frappe.get_traceback(), "soat_tu_don: tu xu don sot")
		return {}


def cho_viec():
	"""Đơn còn phải xử cho dòng Việc cần làm. Nhớ 10 phút: màn đó mở liên tục mà lượt soát đọc mọi đơn, mọi khoản tiền từ MOC."""
	nho = frappe.cache().get_value(KHOA_NHO)
	if nho is None:
		nho = [{"khoa": r["khoa"], "tien": r["tien"]} for r in ket_qua()[0]]
		frappe.cache().set_value(KHOA_NHO, nho, expires_in_sec=600)
	return nho


def dong_tin():
	"""Các dòng nối vào tin 23:55. Soát hỏng thì NÓI là chưa soát được, không im."""
	from vagabond.hddt_bu import _tien_vn

	try:
		return soan_tin(ket_qua()[0], _tien_vn)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "soat_tu_don: soat don sot")
		return ["Máy chưa soát được đơn sót hoá đơn đêm nay. Báo kỹ thuật xem Nhật ký lỗi."]


def _quyen_soat():
	"""Chỉ kế toán đánh dấu đã soát: dấu làm đơn rời khỏi danh sách."""
	from vagabond.cua_tinh_tien import VAI_KE_TOAN

	return bool((VAI_KE_TOAN | {"System Manager"}) & set(frappe.get_roles()))


@frappe.whitelist()
def danh_sach():
	"""Màn Đơn còn treo, phần Đơn sót hoá đơn."""
	from vagabond import ban_hang, ten_nguoi

	ban_hang._kiem_quyen_doc_luu_don()
	con, xong = ket_qua()
	gan_viec_may(con)
	for r in xong:
		r["nguoi_soat"] = ten_nguoi.ten(r["nguoi_soat"])
	for r in con + xong:
		r.pop("sdt", None)
	con.sort(key=lambda r: (r["ngay"], r["ma"]))  # đơn nằm lâu nhất lên đầu
	xong.sort(key=lambda r: (r["ngay"], r["ma"]), reverse=True)
	return {"rows": con, "da_soat": xong, "ly_do": LY_DO, "viec": VIEC, "duoc_soat": 1 if _quyen_soat() else 0, "moc": MOC}


@frappe.whitelist()
def danh_dau(khoa, ly_do="", bo=0):
	"""Kế toán ghi đã soát một đơn (bo=1: gỡ dấu). Số tiền, tình trạng lấy ở máy chủ, không tin trình duyệt."""
	if not _quyen_soat():
		frappe.throw("Chỉ Kế toán đánh dấu đã soát được.", frappe.PermissionError)
	kq = _ghi_dau(str(khoa or "").strip(), str(ly_do or "").strip(), cint(bo))
	frappe.cache().delete_value(KHOA_NHO)
	return kq


def _ghi_dau(khoa, ly_do, bo=0, chi=None):
	if bo:
		if frappe.db.exists(DT, khoa):
			frappe.delete_doc(DT, khoa, ignore_permissions=True)
		return {"ok": 1}
	if len(ly_do) < 5:
		frappe.throw("Ghi rõ vì sao đơn này không cần xử nữa, ví dụ số hoá đơn đã xuất.")
	r = next((x for x in quet(chi) if x["khoa"] == khoa), None)
	if not r:
		frappe.throw("Đơn này không còn trong danh sách. Tải lại màn để xem.")
	moi = {"loai": r["loai"], "ma": r["ma"], "tien": r["tien"], "ly_do": ly_do[:500], "nguoi": frappe.session.user, "luc": frappe.utils.now()}
	if not frappe.db.exists(DT, khoa):
		try:
			frappe.get_doc(dict(moi, doctype=DT, khoa=khoa)).insert(ignore_permissions=True)
			return {"ok": 1}
		except frappe.DuplicateEntryError:
			frappe.clear_last_message()  # người khác vừa đánh dấu cùng đơn: ghi tiếp lên dấu đó
	d = frappe.get_doc(DT, khoa, for_update=True)
	d.update(moi)
	d.save(ignore_permissions=True)
	return {"ok": 1}
