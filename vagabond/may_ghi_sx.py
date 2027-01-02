# -*- coding: utf-8 -*-
"""v1134: máy tự ghi sản xuất bánh mỗi đêm (anh Việt chọn 28/12/2026).

VÌ SAO CÓ TỆP NÀY
-----------------
Bếp làm bánh, quầy bán, nhưng lệnh sản xuất không ai hoàn tất: bánh bán ra không có
phiếu làm, hoá đơn treo "Chưa trừ kho", kho bếp không trừ nguyên liệu. Anh Việt chọn
"Từ nay máy tự ghi, không ai bấm": đêm nào máy cũng ghi sổ kho theo số bán và Kiểm
bánh, bếp chỉ báo khi lệch. Đây là chính sách tự động đã duyệt (cổng kế toán H10.5).

CÁCH LÀM
--------
Mỗi đêm, sau chuỗi ghi sổ hoá đơn cuối ngày:
  1. Đọc hoá đơn ĐÃ ghi sổ từ ngày bật còn chờ trừ kho. Số thiếu của từng bánh ở từng
     kho điểm bán, bớt tồn ở kho đó, bớt tồn còn ở kho khác không phải điểm bán (bánh đã
     làm, đã ghi, chỉ thiếu phiếu chuyển thì không được làm thêm).
  2. Cộng phần bếp làm dư chưa bán theo Kiểm bánh: (Bếp làm - Huỷ) cộng dồn 7 ngày, trừ số
     đã vào kho trong 7 ngày đó và số vừa tính ở bước 1.
  3. Mỗi bánh một lệnh sản xuất, tự làm phần bán thành phẩm cấp dưới còn thiếu, hoàn tất
     qua ĐÚNG cửa của nút Hoàn tất trên app (kho_san_xuat.hoan_tat_phieu), nên kho,
     bao bì, lô, mã thay thế, tài khoản 621/154 theo cùng một luật.
  4. Món pha tại quầy: chuyển nguyên liệu quầy còn thiếu từ Kho tổng, Lab, bếp về kho quầy
     (tu_chuyen_nvl.chuyen_ve_quay, v1230), sau khi các bếp lấy xong phần của mình.
  5. Trừ kho cho chính các hoá đơn đó bằng đường trừ bù có sẵn (tru_kho_bu.tru_bu).
Kho bếp thiếu nguyên liệu mà Kho tổng, Lab hay bếp kia còn thì máy chuyển về trước, Kho tổng
đi nguyên chai, nguyên bao (tu_chuyen_nvl.py, v1170). Bếp đếm kho sau khi làm bánh thì cả chuỗi
phiếu ghi ngay trước lần đếm đó (_lam_mot_banh), để không trừ nguyên liệu hai lần. Vẫn thiếu thì ghi phần làm được, phần còn lại
ghi lý do vào nhật ký, bản tin thứ Hai và báo cáo Dữ liệu hao hụt (BC18) đọc ra.

CHỖ DỪNG
--------
- Ô "Máy tự ghi sản xuất từ ngày" (Vagabond Settings) trống là TẮT. Hoá đơn trước ngày đó
  không bao giờ được máy làm bánh bù, và bánh máy ghi cũng không bị chúng lấy mất
  (tru_kho_bu._hd_cho đọc cùng mốc; nút Trừ bù bấm tay vẫn dùng được cho mọi tờ).
- Chỉ bánh thành phẩm giữ tồn, có công thức mặc định đã duyệt. Món có lệnh đang mở thì
  để bếp hoàn tất lệnh đó.
- Không bao giờ ghi lùi ngày. Qua nửa đêm thì dừng, đêm sau làm tiếp.

Ghi theo công thức nên KHÔNG đo được hao hụt; hao hụt chỉ thấy khi kiểm kê kho bếp.
"""

import math

O_TU = "vgb_may_ghi_sx_tu"
O_MAY = "vgb_may_ghi_sx"
O_DUNG_QUAY = "vgb_dung_chuyen_quay"
NHIP = "may_ghi_sx"
KHOA = "vgb_may_ghi_sx"
CO = "vgb_dang_may_ghi_sx"
O_GIAY_TU = "vgb_sx_theo_giay_tu"
O_GIAY_NGAY = "vgb_so_lenh_ngay"  # phiếu kho ghi theo Sổ lệnh bếp của ngày nào (sx_theo_giay.py, v1416)
CO_GIAY = "vgb_so_lenh_dang_ghi"
DAU_GIAY = "So lenh da ghi"  # dòng nhật ký: bánh này, ngày này đã ghi kho theo Sổ lệnh
SO_NGAY_DEM = 7
CAP_TOI_DA = 3
LI = 0.0005

LD_KHONG_CT = "chưa có công thức đang dùng"
LD_LENH_MO = "đang có lệnh sản xuất mở, hoàn tất lệnh đó"
LD_KHO_NGUON = "chưa khai bếp phụ trách hoặc kho nguyên liệu"
LD_CHUYEN = "bánh còn tồn ở kho khác, thiếu phiếu chuyển kho"
LD_DEM_BANH = "điểm bán đã kiểm kê bánh này sau khi bếp đếm nguyên liệu, kế toán xem lại"
LD_CHUA_RO = "chưa rõ bánh làm trước hay sau lần đếm kho %s, hoàn tất lệnh rồi đếm lại kho bếp"
LD_TRUOC_DEM = "ghi trước lần đếm kho ngày %s: "
LD_HET_GIO = "chưa kịp ghi trong đêm, đêm sau ghi tiếp"


# ------------------------------------------------------------ phần thuần

def _so(x):
	try:
		return float(x or 0)
	except (TypeError, ValueError):
		return 0.0


def tinh_can_lam(thieu, ton, kho_diem, dem=None, da_vao=None, kho_dem=None):
	"""THUẦN: đêm nay mỗi bánh ở mỗi kho điểm bán phải ghi làm bao nhiêu.

	thieu: {(mã, kho): số hoá đơn còn phải trừ}. ton: {(mã, kho): tồn hiện tại} ở MỌI kho.
	kho_diem: tập kho điểm bán; tồn ở điểm bán khác là bánh của điểm đó, không bớt sang.
	dem: {mã: Bếp làm - Huỷ cộng dồn theo Kiểm bánh}; da_vao: {mã: số đã vào kho cùng khoảng
	ngày}; kho_dem: kho nhận phần dư. Trả (làm, chờ chuyển):
	  làm {(mã, kho): số}; chờ chuyển {(mã, kho): số thiếu mà kho khác đang còn}.
	"""
	con_khac = {}
	for (ma, k), sl in (ton or {}).items():
		# v1255: đơn sỉ xuất thẳng từ kho này thì phần nó cần không còn để chuyển sang điểm bán.
		sl = _so(sl) - max(0.0, _so((thieu or {}).get((ma, k))))
		if k not in kho_diem and sl > 0:
			con_khac[ma] = con_khac.get(ma, 0) + sl
	lam, cho, tong = {}, {}, {}
	for (ma, k) in sorted(thieu or {}):
		t = _so(thieu[(ma, k)]) - max(0.0, _so((ton or {}).get((ma, k))))
		if t <= LI:
			continue
		lay = min(t, con_khac.get(ma, 0))
		if lay > LI:
			con_khac[ma] -= lay
			cho[(ma, k)] = round(lay, 6)
			tong[ma] = tong.get(ma, 0) + lay  # đã có bánh ở kho khác: phần dư cũng không đếm lại
			t -= lay
		if t > LI:
			lam[(ma, k)] = round(t, 6)
			tong[ma] = tong.get(ma, 0) + t
	if kho_dem:
		for ma in sorted(dem or {}):
			du = _so(dem[ma]) - max(0.0, _so((da_vao or {}).get(ma))) - tong.get(ma, 0)
			if du > LI:
				lam[(ma, kho_dem)] = round(lam.get((ma, kho_dem), 0) + du, 6)
	return lam, cho


def bo_ngay_to(theo_ngay, to):
	"""THUẦN: {mã: {ngày: số}} bỏ các ngày của bánh đó đã ghi theo Sổ lệnh bếp.

	Áp cho CẢ số Kiểm bánh lẫn số đã vào kho: ngày có tờ thì tờ quyết, Kiểm bánh hay lớn hơn vì gồm bánh hỏng.
	Chỉ bỏ một vế thì phần của ngày đó lấn sang ngày không có tờ."""
	return {ma: {n: v for n, v in cac.items() if n not in (to.get(ma) or ())} for ma, cac in theo_ngay.items()}


def chia_ngay(so, theo_luc, mac_dinh):
	"""THUẦN: số phải làm thuộc hoá đơn nào, ngày Kiểm bánh nào. Trả [(khoá, số)] cũ trước.

	theo_luc: {(thời điểm bán, tên hoá đơn): số chờ}. Bánh đã có trong kho phục vụ hoá đơn cũ trước,
	nên phần còn phải làm tính từ hoá đơn mới nhất ngược lại."""
	con, ra = _so(so), []
	for k in sorted(theo_luc or {}, reverse=True):
		lay = min(con, _so(theo_luc[k]))
		if lay > LI:
			ra.append([k, lay])
			con -= lay
	if con > LI:
		if ra:
			ra[-1][1] += con
		else:
			ra = [[mac_dinh, con]]
	return [(k, round(v, 6)) for k, v in reversed(ra)]


def gom_theo_dem(phan, cac_dem, tu_cua):
	"""THUẦN: gom các phần cùng vị trí so với những lần đếm kho. Trả [{"sau", "ngo", "phan", "so"}] cũ trước.

	phan: [((thời điểm bán, hoá đơn), số)]; cac_dem: các thời điểm đếm, tăng dần. "sau": lần đếm đầu tiên
	SAU lúc bán: bánh bán rồi thì chắc chắn đã làm trước lần đếm đó. "ngo": các lần đếm trước lúc bán, từ
	mốc tu_cua(thời điểm bán): chưa biết bánh làm trước hay sau, phải xem số đếm."""
	ra = []
	for k, so in phan:
		luc = k[0]
		sau = next((c for c in cac_dem if c > luc), None)
		ngo = tuple(c for c in cac_dem if tu_cua(luc) <= c <= luc)
		if ra and (ra[-1]["sau"], ra[-1]["ngo"]) == (sau, ngo):
			ra[-1]["phan"].append((k, so))
			ra[-1]["so"] = round(ra[-1]["so"] + so, 6)
		else:
			ra.append({"sau": sau, "ngo": ngo, "phan": [(k, so)], "so": so})
	return ra


RO = 0.3


def _so_khop(dung, dich, tran):
	"""THUẦN: số bánh (tới 0,001) có lượng dùng khớp `dich`; dung(n) không giảm theo n nhưng không tỉ lệ thẳng."""
	thap, cao = 0.0, float(tran)
	while cao - thap > 0.0005:
		giua = (thap + cao) / 2
		if dung(giua) < dich:
			thap = giua
		else:
			cao = giua
	return round(cao, 3)


def truoc_dem(so, hut, gia, can, nguyen):
	"""THUẦN: trong `so` bánh, bao nhiêu cái đã làm TRƯỚC một lần đếm kho. Trả (số chắc làm trước, số chưa rõ);
	phần còn lại chắc làm sau.

	hut: {khoá: số đếm hụt so với sổ} của nguyên liệu được đếm; gia: {khoá: giá}; can(n): {khoá: số n bánh
	lấy ở kho}, đã bớt bán thành phẩm có sẵn nên không tỉ lệ thẳng với n. Làm trước lúc đếm thì số đếm hụt
	phần đã dùng; làm sau thì chưa hụt. Chọn số bánh khiến phần hụt không giải thích được là ít nhất, rồi so
	với MỌI số bánh khác: cách nào giải thích gần ngang (chênh dưới RO giá trị nguyên liệu của số bánh lệch
	nhau) thì những bánh nằm giữa hai cách là chưa rõ, để chờ đối chiếu."""
	nho = {}

	def tri(n):
		if n not in nho:
			dung = can(n) if n > LI else {}
			nho[n] = {k: _so(dung.get(k)) for k in hut}
		return nho[n]

	def lech(n):
		return sum(gia[k] * abs(hut[k] - tri(n)[k]) for k in hut)

	def gia_tri(n):
		return sum(gia[k] * tri(n)[k] for k in hut)
	so = float(so)
	if gia_tri(so) <= 0:
		return 0.0, 0.0
	if nguyen:
		# Thử từng bánh, không nhảy bước: lệch một bánh là trừ dư nguyên liệu của bánh đó (Codex #1167).
		thu = {float(i) for i in range(int(so) + 1)} | {so}
	else:
		thu = {round(so * i / 20.0, 3) for i in range(21)} | {so}
		thu |= {_so_khop(lambda n, k=k: tri(n)[k], hut[k], so) for k in hut if tri(so)[k] > 0}
	n = min(sorted(thu), key=lech)
	ngang = [m for m in thu if m == n or lech(m) - lech(n) < RO * abs(gia_tri(m) - gia_tri(n))]
	return min(ngang), round(max(ngang) - min(ngang), 6)


def chia_da_lam(phan, dat):
	"""THUẦN: số đã làm được chia về từng hoá đơn, cũ trước. Trả {hoá đơn: số}."""
	ra = {}
	for (_, hd), so in phan:
		lay = min(_so(so), max(0.0, dat))
		if lay > LI:
			ra[hd] = round(ra.get(hd, 0) + lay, 6)
			dat -= lay
	return ra


def phan_cua_me(phan, bo, so):
	"""THUẦN: `so` bánh sắp ghi thuộc lần bán nào, sau khi bỏ `bo` bánh cũ nhất đã ghi. Trả [(lúc bán, số)]."""
	ra, bo, con = [], _so(bo), _so(so)
	for k, sl in phan:
		qua = min(bo, _so(sl))
		bo -= qua
		lay = min(con, _so(sl) - qua)
		if lay > LI:
			ra.append((k[0], round(lay, 6)))
			con -= lay
	return ra


def tran_hoa_don(cho, phan, ton, da_lam):
	"""THUẦN: mỗi hoá đơn được trừ tối đa bao nhiêu của một bánh ở một kho đêm nay. Trả {hoá đơn: số}.

	Bánh làm cho hoá đơn hôm nay không được đem trừ cho hoá đơn hôm qua còn chờ: đêm sau máy sẽ làm
	thêm một bánh nữa cho hôm nay (Codex #1167). cho: [(khoá, số chờ)] cũ trước; phan: phần phải làm
	(chia_ngay); ton: bánh có sẵn trước khi làm, dành cho phần không phải làm; da_lam: {hoá đơn: số}."""
	lam, ra = {}, {}
	for (_, hd), so in phan or []:
		lam[hd] = lam.get(hd, 0) + so
	con = max(0.0, _so(ton))
	for (_, hd), so in cho:
		san = min(con, max(0.0, so - lam.get(hd, 0)))
		con -= san
		ra[hd] = round(ra.get(hd, 0) + san + (da_lam or {}).get(hd, 0), 6)
	return ra


def dem_nguyen(dvt, phai_nguyen=0):
	"""THUẦN: món đếm theo đơn vị này có phải làm nguyên số không. Cái, Món, Hũ đều là một bánh trọn, kể cả khi
	đơn vị chưa bật "Phải là số nguyên" (đêm 01/01/2027: 18 bánh kẹt vì máy thử ghi 1,5 cái). Gram, ML thì lẻ được."""
	from vagabond.ten_hang_ncc import _DON_VI_DO, khoa
	return bool(dvt) and (bool(phai_nguyen) or khoa(dvt) not in _DON_VI_DO)


def lam_tron(so, so_nguyen):
	"""THUẦN: đơn vị đếm cái thì tròn LÊN số nguyên, đơn vị khác giữ 3 số lẻ."""
	so = round(_so(so), 6)
	return float(math.ceil(so - LI)) if so_nguyen else round(so, 3)


def cac_lan_thu(so, so_nguyen, toi_da=30):
	"""THUẦN: các số thử lần lượt khi kho bếp thiếu nguyên liệu: cả số, một nửa, một phần tư...

	Phải xuống tới số nhỏ nhất ghi được (1 cái, 0,001 đơn vị khác): dừng sớm thì nhu cầu lớn mà
	kho chỉ đủ vài cái sẽ không ghi được gì, đêm nào cũng vậy (Codex #1117)."""
	ra, s = [], _so(so)
	while s > LI and len(ra) < toi_da:
		v = float(math.floor(s + LI)) if so_nguyen else round(s, 3)
		if v <= LI:
			break
		if v not in ra:
			ra.append(v)
		s = v / 2.0
	return ra


def giu_cua_lenh(vat_tu, ti_le, giu):
	"""THUẦN: tồn giữ cho lệnh cấp trên cộng nhu cầu của lệnh này (như mfgGiuCuaLenh)."""
	ra = dict(giu or {})
	for m in vat_tu:
		ra[m["ma"]] = round(ra.get(m["ma"], 0) + _so(m["can"]) * ti_le, 3)
	return ra


def ke_hoach_con(vat_tu, ti_le, ton, tu_lam, giu=None):
	"""THUẦN: bán thành phẩm máy phải làm thêm cho một lệnh (như mfgFreshPlan trên app).

	vat_tu: [{"ma","can"}] nguyên liệu của cả lệnh; ti_le: phần của lệnh làm lúc này;
	ton: {mã: tồn ở kho nguồn}; tu_lam: tập mã máy được tự làm; giu: tồn đã giữ cho lệnh cấp trên.
	"""
	ra = []
	for m in vat_tu:
		ma = m["ma"]
		if ma not in tu_lam:
			continue
		co = max(0.0, _so((ton or {}).get(ma)) - _so((giu or {}).get(ma)))
		thieu = round(_so(m["can"]) * ti_le - co, 3)
		if thieu > 0.0001:
			ra.append((ma, thieu))
	return ra


def gon_ly_do(loi, toi_da=300):
	"""THUẦN: câu lỗi thành lý do ngắn cho bản tin, bỏ thẻ HTML và câu hướng dẫn bấm nút của bếp."""
	import re
	t = re.sub(r"<[^>]+>", " ", str(loi or ""))
	t = re.sub(r"\s+", " ", t).strip()
	t = re.sub(r"^Chưa hoàn tất được lệnh \S*\s*:\s*", "", t)
	return t.split(" Lệnh này chưa ghi sổ.")[0].strip()[:toi_da] or "lỗi chưa rõ"


import frappe
from frappe.utils import cint, flt, getdate, now_datetime, nowdate

TRUONG_MOI = {
	"Vagabond Settings": [
		dict(fieldname=O_TU, label="Máy tự ghi sản xuất từ ngày", fieldtype="Date", insert_after="vgb_tru_nvl_ct_tu",
			description=("Mỗi đêm máy ghi lệnh sản xuất cho bánh đã bán từ ngày này theo số bán và Kiểm bánh, trừ nguyên "
				"liệu ở kho bếp theo công thức rồi trừ kho cho hoá đơn. Hoá đơn trước ngày này chỉ trừ bù khi bấm tay. "
				"Để trống là tắt.")),
		dict(fieldname=O_DUNG_QUAY, label="Dừng tự chuyển nguyên liệu về quầy", fieldtype="Check", insert_after=O_TU,
			description=("Tích để dừng riêng phần máy chuyển nguyên liệu món pha về kho quầy District 1 mỗi đêm. "
				"Máy vẫn ghi sản xuất cho bếp như thường.")),
		dict(fieldname=O_GIAY_TU, label="Bếp Pastry ghi kho theo Sổ lệnh từ ngày", fieldtype="Date", insert_after=O_DUNG_QUAY,
			description=("Từ ngày này, mỗi đêm máy nhập số bánh bếp Pastry ghi trên Sổ lệnh sản xuất vào kho thành phẩm của bếp, rồi "
				"lập phiếu chuyển theo số giao. Để trống hoặc ngày chưa tới thì máy chỉ chạy thử: báo số sẽ ghi, không ghi kho, bánh vẫn ghi "
				"theo số bán. Chỉ điền ngày khi đã so bản chạy thử với ảnh tờ giấy và khớp.")),
	],
	"Stock Entry": [
		dict(fieldname=O_MAY, label="Máy tự ghi mỗi đêm", fieldtype="Check", read_only=1, no_copy=1,
			in_standard_filter=1, insert_after="vgb_hd_tru_bu",
			description="Phiếu sản xuất, phiếu chuyển nguyên liệu máy lập theo số bán và Kiểm bánh, không phải số bếp cân."),
		dict(fieldname=O_GIAY_NGAY, label="Theo Sổ lệnh bếp ngày", fieldtype="Date", read_only=1, no_copy=1, insert_after=O_MAY,
			description="Máy ghi phiếu này theo số bếp viết trên Sổ lệnh sản xuất của ngày ở đây."),
	],
}

# Ai được xem trước số máy sẽ ghi.
QUYEN_XEM = frozenset({"System Manager", "Giám đốc", "Accounts Manager", "Manufacturing Manager"})


def moc():
	"""Ngày bật, None là tắt. Đọc thẳng Singles: xoá ô là tắt ngay."""
	from vagabond import hach_toan_kho as hk
	return hk._ngay(hk._moc(O_TU))


def moc_hieu_luc():
	"""Ngày bật nếu đã tới, để tru_kho_bu lọc hoá đơn cũ. None là chưa bật."""
	m = moc()
	return m if m and m <= getdate(nowdate()) else None


# ------------------------------------------------------------ đọc số

def _hoa_don(tu, chi_hd=None):
	"""Hoá đơn còn chờ trừ kho từ ngày `tu`, cũ trước. chi_hd: ca kiểm giới hạn đúng tờ của ca."""
	from vagabond import tru_kho_bu as tb
	loc = {"docstatus": 1, "vgb_tru_kho_ban": 1, "vgb_chua_tru_kho": 1, "posting_date": [">=", tu]}
	if chi_hd is not None:
		loc["name"] = ["in", list(chi_hd) or [""]]
	ds = frappe.get_all("Sales Invoice", filters=loc, fields=tb._O_DS,
		order_by="posting_date asc, posting_time asc, name asc", limit_page_length=0)
	return tb._dung([r for r in ds if (r.vgb_tru_bu or "") != tb.BU_GO_TAY])


def _la_banh(cac_ma):
	"""Tập mã là thành phẩm giữ tồn (không nguyên liệu, bán thành phẩm, bao bì)."""
	from vagabond.de_xuat_cong_thuc import ngoai_nhom
	cac_ma = sorted({m for m in cac_ma if m})
	if not cac_ma:
		return set()
	ngoai = {m for m, _ in ngoai_nhom(cac_ma, bao_bi=True)}
	return {m for m in frappe.get_all("Item", filters={"name": ["in", cac_ma], "is_stock_item": 1}, pluck="name",
		limit_page_length=0) if m in ngoai}


def _ton_moi_kho(cac_ma):
	if not cac_ma:
		return {}
	return {(r.item_code, r.warehouse): flt(r.actual_qty) for r in frappe.get_all("Bin",
		filters={"item_code": ["in", sorted(cac_ma)], "actual_qty": ["!=", 0]},
		fields=["item_code", "warehouse", "actual_qty"], limit_page_length=0)}


def _dem_kiem_banh(tu, den):
	"""{mã: Bếp làm - Huỷ} cộng dồn các phiếu Kiểm bánh trong khoảng ngày."""
	return {r[0]: flt(r[1]) for r in frappe.db.sql("""select d.ma_hang, sum(ifnull(d.sx, 0) - ifnull(d.huy, 0))
		from `tabKiem Banh Dong` d join `tabKiem Banh Ngay` k on k.name = d.parent
		where k.ngay between %s and %s and ifnull(d.ma_hang, '') != '' group by d.ma_hang""", (tu, den))}


def _luc(ngay, gio):
	from frappe.utils import get_datetime
	return get_datetime("%s %s" % (ngay, str(gio or "00:00:00").split(".")[0]))


def _dem_theo_ngay(cac_ma, tu, den):
	"""{mã: {ngày: Bếp làm - Huỷ}} của các phiếu Kiểm bánh."""
	ra = {}
	for ma, ngay, sl in frappe.db.sql("""select d.ma_hang, k.ngay, sum(ifnull(d.sx, 0) - ifnull(d.huy, 0))
			from `tabKiem Banh Dong` d join `tabKiem Banh Ngay` k on k.name = d.parent
			where k.ngay between %s and %s and d.ma_hang in %s group by d.ma_hang, k.ngay""",
			(tu, den, tuple(sorted(cac_ma)))) if cac_ma else []:
		if flt(sl) > 0:
			ra.setdefault(ma, {})[str(ngay)] = flt(sl)
	return ra


def _da_vao(cac_ma, tu, den):
	"""{mã: {ngày: số đã vào kho}} trong khoảng ngày, cả công ty: phiếu sản xuất, nhập kho, kiểm kê.
	Phiếu ghi theo Sổ lệnh tính vào ngày của tờ, không theo ngày ghi sổ (tờ gửi muộn, ghi trước lần đếm).

	Kiểm kê thêm bánh vào sổ cũng là bánh bếp đã làm: không tính thì máy ghi lần hai. Kiểm kê
	GIẢM thì không trừ bớt (không thì máy làm bù đúng số vừa đếm thiếu), nên cộng theo từng
	phiếu và chỉ lấy phiếu làm tăng. Phiếu máy ghi mà kế toán đã huỷ vẫn tính là đã vào: huỷ
	là có người thấy lệch, máy không ghi lại."""
	if not cac_ma:
		return {}
	from frappe.utils import add_days
	ts = {"ma": tuple(sorted(cac_ma)), "tu": add_days(tu, -1), "den": den}
	ra = {}
	for ma, sl, ngay in list(frappe.db.sql("""select s.item_code, sum(s.actual_qty), max(ifnull(e.vgb_so_lenh_ngay, s.posting_date))
		from `tabStock Ledger Entry` s left join `tabStock Entry` e
			on s.voucher_type = 'Stock Entry' and e.name = s.voucher_no
		where s.is_cancelled = 0 and s.item_code in %(ma)s and s.posting_date between %(tu)s and %(den)s
			and (s.voucher_type in ('Stock Reconciliation', 'Purchase Receipt', 'Purchase Invoice')
				or (s.voucher_type = 'Stock Entry' and s.actual_qty > 0
					and e.purpose in ('Manufacture', 'Repack', 'Material Receipt')))
		group by s.item_code, s.voucher_type, s.voucher_no""", ts)) + list(frappe.db.sql("""select d.item_code, sum(d.transfer_qty),
			ifnull(e.vgb_so_lenh_ngay, e.posting_date) ngay_lam from `tabStock Entry Detail` d join `tabStock Entry` e on e.name = d.parent
		where e.docstatus = 2 and e.vgb_may_ghi_sx = 1 and d.is_finished_item = 1 and d.item_code in %(ma)s
			and e.posting_date between %(tu)s and %(den)s group by d.item_code, ngay_lam""", ts)):
		if getdate(tu) <= getdate(ngay) <= getdate(den):
			o = ra.setdefault(ma, {})
			o[str(ngay)] = o.get(str(ngay), 0) + max(0.0, flt(sl))
	return ra


def _da_ghi_theo_to(cac_ma, tu):
	"""{mã: {ngày}} đã ghi kho theo Sổ lệnh từ ngày tu. Đọc dấu ở nhật ký: đêm sau tờ hết hạn đọc thì ngày đó vẫn là của tờ."""
	from vagabond.nhat_ky_dong_bo import DT
	ra = {}
	for r in frappe.get_all(DT, filters={"nhip": NHIP, "doi_tuong": DAU_GIAY, "ma_don": [">=", str(tu)], "ten_doi_tuong": ["in", sorted(cac_ma)]},
			fields=["ten_doi_tuong", "ma_don"], limit_page_length=0) if cac_ma else []:
		ra.setdefault(r.ten_doi_tuong, set()).add(r.ma_don)
	return ra


def _kho_kiem_banh():
	"""Kho của điểm bán Sales Online: màn Kiểm bánh đếm bánh ổ của điểm này."""
	from vagabond import diem_ban
	return (diem_ban.theo_ma("SALES") or {}).get("kho_tang") or ""


def ke_hoach(tu, chi_hd=None, dem=None, theo_giay=None):
	"""Số máy sẽ ghi đêm nay. CHỈ ĐỌC. Trả {"lam","cho","hd": {(mã, kho): [hoá đơn]}, "tat_ca_hd",
	"san": các (mã, kho) còn tồn sẵn ở điểm bán để trừ cho hoá đơn mà không phải làm thêm,
	"phan": {(mã, kho): [((thời điểm bán, hoá đơn), số)]} của phần phải làm; "cho_hd": cùng dạng, mọi phần
	hoá đơn đang chờ; "ton": bánh có sẵn ở điểm bán}.

	dem: ca kiểm truyền số Kiểm bánh của ca, {mã: số hôm nay} hoặc {mã: {ngày: số}}; None là đọc phiếu thật.
	theo_giay: {mã: {ngày}} đêm nay vừa ghi theo Sổ lệnh bếp, cộng với các đêm trước (_da_ghi_theo_to)."""
	from frappe.utils import add_days
	from vagabond import tru_kho_bu as tb
	hd = _hoa_don(tu, chi_hd)
	thieu, cua, ngay_so = {}, {}, {}
	for o in hd:
		for d in o["dong"]:
			c = flt(d["can"]) - flt(d["da_tru"])
			if c > LI:
				k = (d["ma"], d.get("kho") or o["kho"])
				thieu[k] = thieu.get(k, 0) + c
				cua.setdefault(k, []).append(o["name"])
				n = ngay_so.setdefault(k, {})
				luc = (_luc(o["posting_date"], o["posting_time"]), o["name"])
				n[luc] = n.get(luc, 0) + c
	den = nowdate()
	tu_dem = max(getdate(tu), getdate(add_days(den, -(SO_NGAY_DEM - 1))))
	that = dem is None and chi_hd is None
	if dem is None:
		dem = _dem_kiem_banh(tu_dem, den) if chi_hd is None else {}
	if that:
		theo = _dem_theo_ngay(set(dem), tu_dem, den)
	else:
		theo = {m: {n: x for n, x in (v if isinstance(v, dict) else {str(den): v}).items() if n >= str(tu_dem)} for m, v in dem.items()}
		dem = {m: sum(v.values()) for m, v in theo.items()}
	to = _da_ghi_theo_to(set(dem), tu_dem)
	for m, cac in (theo_giay or {}).items():
		to.setdefault(m, set()).update(cac)
	con = bo_ngay_to(theo, to)
	dem = {m: v - sum((theo.get(m) or {}).values()) + sum((con.get(m) or {}).values()) for m, v in dem.items()}
	dem = {m: v for m, v in dem.items() if v > 0}
	banh = _la_banh({m for m, _ in thieu} | set(dem))
	thieu = {k: v for k, v in thieu.items() if k[0] in banh}
	dem = {m: v for m, v in dem.items() if m in banh}
	ton = _ton_moi_kho(banh)
	kho_dem = _kho_kiem_banh()
	lam, cho = tinh_can_lam(thieu, ton, tb.tat_ca_kho_diem(), dem,
		{m: sum(v.values()) for m, v in bo_ngay_to(_da_vao(set(dem), tu_dem, den), to).items()}, kho_dem)
	# Phần dư của Kiểm bánh chưa bán: tính là làm trong ngày đếm, trước cuối ngày.
	du = con if that else {}
	phan, cuoi = {}, (_luc(den, "23:59:59"), "")
	for k, so in lam.items():
		cua_hd = min(so, max(0.0, thieu.get(k, 0) - max(0.0, _so(ton.get(k))) - cho.get(k, 0)))
		phan[k] = chia_ngay(cua_hd, ngay_so.get(k), cuoi)
		if so - cua_hd > LI:
			theo = {}
			for ngay, sl in (du.get(k[0]) or {}).items():
				ban = sum(v for x, v in ngay_so.get(k, {}).items() if str(x[0])[:10] == ngay)
				theo[(_luc(ngay, "23:59:59"), "")] = sl - ban
			phan[k] = sorted(phan[k] + chia_ngay(so - cua_hd, theo, cuoi))
	return {"lam": lam, "cho": cho, "hd": {k: v for k, v in cua.items() if k[0] in banh}, "tat_ca_hd": [o["name"] for o in hd],
		"san": {k for k in thieu if _so(ton.get(k)) > LI},
		"phan": phan, "cho_hd": {k: sorted(v.items()) for k, v in ngay_so.items() if k[0] in banh},
		"ton": {k: _so(ton.get(k)) for k in thieu}}


def _cong_thuc(ma):
	"""Công thức mặc định đã duyệt, đang dùng của một mã."""
	return frappe.db.get_value("BOM", {"item": ma, "is_active": 1, "is_default": 1, "docstatus": 1}, "name")


def _kho_nguon(ma, bom, cong_ty):
	"""Kho nguyên liệu của bánh: kho khai trên món, kho nguồn của công thức, rồi kho bếp phụ trách."""
	from vagabond import kho_san_xuat as ksx
	from vagabond.san_xuat_desktop import kho_tren_mon
	hau_to = " - " + (frappe.get_cached_value("Company", cong_ty, "abbr") or "")
	# Đọc lần lượt, thấy kho dùng được là dừng: ô Bếp phụ trách của món chỉ có trên site.
	for doc in (lambda: kho_tren_mon(ma), lambda: frappe.db.get_value("BOM", bom, "default_source_warehouse"),
			lambda: ksx.ten_kho_cua(ksx._bep_cua_mon(ma), ksx.NGUYEN_LIEU, hau_to)):
		k = doc()
		if k and frappe.db.exists("Warehouse", {"name": k, "company": cong_ty, "is_group": 0, "disabled": 0}):
			return k
	return None


def _con_lai(w):
	return flt(w.qty) - flt(w.produced_qty) - flt(w.process_loss_qty)


def _lenh_mo(ma, them=None):
	"""Lệnh đã nộp, chưa xong của một mã, cũ trước."""
	loc = {"production_item": ma, "docstatus": 1, "status": ["in", ["Not Started", "In Process"]]}
	loc.update(them or {})
	return [w for w in frappe.get_all("Work Order", filters=loc, fields=["name", "qty", "produced_qty", "process_loss_qty"],
		order_by="creation asc", limit_page_length=0) if _con_lai(w) > LI]


def _ma_trong_cay(bom, da=None, cap=0):
	"""Mọi mã nguyên liệu, bán thành phẩm trong cây công thức, kèm mã thay thế đã khai."""
	from vagabond import lo_hang
	da = set() if da is None else da
	for ma, con in frappe.db.sql("select item_code, bom_no from `tabBOM Item` where parent = %s", (bom,)):
		if ma in da:
			continue
		da.add(ma)
		da.update(lo_hang._cac_ma_thay_the(ma))
		con = con or _cong_thuc(ma)
		if con and cap <= CAP_TOI_DA:
			_ma_trong_cay(con, da, cap + 1)
	return da


def _cac_lan_dem(cac_ma, cac_kho, tu):
	"""Các lần kiểm kê đặt lại tồn của những mã này từ thời điểm `tu`: {thời điểm: {(mã, kho): số đếm}}."""
	ra = {}
	for luc, ma, kho, sl in frappe.db.sql("""select posting_datetime, item_code, warehouse, qty_after_transaction
			from `tabStock Ledger Entry` where voucher_type = 'Stock Reconciliation' and is_cancelled = 0
				and item_code in %s and warehouse in %s and posting_datetime >= %s order by posting_datetime, creation""",
			(tuple(sorted(cac_ma)), tuple(cac_kho), tu)) if cac_ma else []:
		ra.setdefault(luc, {})[(ma, kho)] = flt(sl)
	return ra


def _kho_tieu_hao(ma_banh, vat_tu, nguon, dich, luc=None):
	"""{mã: kho phiếu hoàn tất ghi lúc `luc` sẽ trừ}: nguyên liệu ở kho bếp, bánh trong hộp ở kho nhận
	bánh, bao bì theo tồn hai kho đó (bao_bi_sx.chon_kho_bao_bi, v1183). vat_tu: [{"ma", "can"}]."""
	from vagabond.bao_bi_sx import _dat_kho_lenh
	dong = [frappe._dict(item_code=m["ma"], required_qty=m["can"], source_warehouse=nguon) for m in vat_tu]
	_dat_kho_lenh(frappe._dict(skip_transfer=1, source_warehouse=nguon, fg_warehouse=dich, production_item=ma_banh,
		required_items=dong), luc)
	return {d.item_code: d.source_warehouse for d in dong}


def _kho_dem_lien_quan(ma_banh, cac_ma, nguon, dich):
	"""{mã: các kho mà lần đếm có thể đổi phiếu này}. Bao bì xét cả hai kho vì kho trừ tuỳ tồn lúc ghi;
	`_xet_dem` mới quyết lần đếm nào đúng kho thật sự trừ."""
	from vagabond.bao_bi_sx import _bo_loc_bao_bi, kho_bao_bi
	kho = _kho_tieu_hao(ma_banh, [{"ma": m, "can": 0} for m in cac_ma], nguon, dich)
	la_bb = _bo_loc_bao_bi(cac_ma) if kho_bao_bi(dich) else (lambda m: False)
	return {m: {nguon, dich} if la_bb(m) else {k} for m, k in kho.items()}


def _dinh_muc(ma_banh, bom, sl, nguon, dich, cong_ty, luc, giu=None, cap=1):
	"""{(mã, kho): số lấy ở kho} để làm `sl` bánh tại thời điểm `luc`, cùng phép tính với lượt ghi thật
	(_lam): bán thành phẩm sổ có sẵn thì lấy, chỉ làm thêm phần thiếu, phần giữ cho lệnh cấp trên để lại."""
	import json
	from erpnext.manufacturing.doctype.bom.bom import get_bom_items_as_dict
	from vagabond.kho_san_xuat import mon_tu_lam
	from vagabond.lo_hang import _ton_khong_lo
	vat_tu = [{"ma": m, "can": flt(d.qty)} for m, d in get_bom_items_as_dict(bom, cong_ty, qty=sl, fetch_exploded=1).items()]
	kho = _kho_tieu_hao(ma_banh, vat_tu, nguon, dich, luc)
	ra = {(m["ma"], kho[m["ma"]]): m["can"] for m in vat_tu}
	if cap > CAP_TOI_DA:
		return ra
	tu_lam = set(mon_tu_lam(json.dumps([m["ma"] for m in vat_tu])))
	giu_con = giu_cua_lenh(vat_tu, 1, giu)
	for con, so in ke_hoach_con(vat_tu, 1, {m: _ton_khong_lo(m, nguon, luc) for m in tu_lam}, tu_lam, giu):
		ct = _cong_thuc(con)
		if not ct:
			continue
		k = (con, kho[con])
		ra[k] = round(ra[k] - so, 6)
		for x, v in _dinh_muc(con, ct, so, nguon, nguon, cong_ty, luc, giu_con, cap + 1).items():
			ra[x] = ra.get(x, 0) + v
	return {k: v for k, v in ra.items() if v > 0}


def _so_mot_giay_truoc(luc):
	from datetime import timedelta
	luc = luc - timedelta(seconds=1)
	return {"posting_date": luc.strftime("%Y-%m-%d"), "posting_time": luc.strftime("%H:%M:%S")}


def _xet_dem(ma, bom, so, nguyen, nguon, dich, cong_ty, luc, dem):
	"""Trong `so` bánh, bao nhiêu cái làm trước lần đếm `luc`. Trả (số, số chưa rõ), None khi
	lần đếm đó không đếm nguyên liệu nào của bánh ở đúng kho tiêu hao."""
	from erpnext.stock.utils import get_stock_balance
	from vagabond import lo_hang
	truoc = _so_mot_giay_truoc(luc)

	def can(n):
		return _dinh_muc(ma, bom, n, nguon, dich, cong_ty, truoc)
	hut, gia = {}, {}
	for m, kho in can(so):
		cap = [k for k in dem if k[1] == kho and (k[0] == m or k[0] in lo_hang._cac_ma_thay_the(m))]
		if cap:
			hut[(m, kho)] = sum(flt(get_stock_balance(k[0], kho, truoc["posting_date"], truoc["posting_time"])) - dem[k] for k in cap)
			gia[(m, kho)] = max(flt(frappe.db.get_value("Bin", {"item_code": k[0], "warehouse": kho}, "valuation_rate")) for k in cap) or 1.0
	return truoc_dem(so, hut, gia, can, nguyen) if hut else None


def _da_dem_banh(ma, kho, moc):
	"""Điểm bán đã kiểm kê chính bánh này sau mốc ghi: nhập bánh trước lần kiểm đó thì bánh mất khỏi sổ."""
	return bool(_cac_lan_dem({ma}, (kho,), _luc(moc["posting_date"], moc["posting_time"])))


# ------------------------------------------------------------ ghi sổ

def _tao_lenh(ma, bom, sl, nguon, dich, cong_ty):
	"""Lệnh sản xuất đúng các ô app gửi (05-san-xuat.js mfgCreateWO)."""
	wo = frappe.get_doc({"doctype": "Work Order", "company": cong_ty, "production_item": ma, "bom_no": bom, "qty": sl,
		"fg_warehouse": dich, "source_warehouse": nguon, "skip_transfer": 1, "use_multi_level_bom": 1,
		"planned_start_date": now_datetime(),
		# Bỏ trống thì ERPNext lấy đơn vị mặc định Nos, số lẻ gram bị chặn.
		"stock_uom": frappe.get_cached_value("Item", ma, "stock_uom")})
	wo.insert()
	wo.submit()
	wo.reload()
	return wo


def _tao_me(ma, sl, ten_lenh):
	"""Mẻ của thành phẩm theo lô, cùng các ô app ghi (mfgMakeBatch). Món không theo lô trả None."""
	from frappe.utils import add_days, add_to_date, get_datetime
	from vagabond.kho_san_xuat import CO_LUI
	it = frappe.get_cached_doc("Item", ma)
	if not cint(it.has_batch_no):
		return None
	lui = frappe.flags.get(CO_LUI)
	luc = get_datetime("%(posting_date)s %(posting_time)s" % lui) if lui else now_datetime()
	d = {"doctype": "Batch", "item": ma, "manufacturing_date": str(luc.date()), "custom_gio_san_xuat": luc.strftime("%H:%M"),
		"custom_dieu_kien_bao_quan": it.get("custom_dieu_kien_bao_quan") or None, "custom_trang_thai_qc": "Chờ kiểm",
		"custom_so_tem": max(1, int(math.ceil(sl or 1))), "custom_lenh_san_xuat": ten_lenh}
	gio = flt(it.get("custom_han_dung_gio"))
	if gio > 0:
		het = add_to_date(luc, hours=gio)
		d.update(expiry_date=str(het.date()), custom_gio_het_han=het.strftime("%H:%M"))
	elif cint(it.shelf_life_in_days) > 0:
		d.update(expiry_date=str(add_days(luc.date(), cint(it.shelf_life_in_days))), custom_gio_het_han=luc.strftime("%H:%M"))
	b = frappe.get_doc(d)
	b.insert()
	return b.name


def _hoan_tat(wo, sl, ghi_chu):
	"""Hoàn tất một lệnh qua đúng cửa của nút Hoàn tất trên app."""
	from vagabond.bao_bi_sx import phieu_tu_lenh
	from vagabond.kho_san_xuat import hoan_tat_phieu
	from vagabond.tu_chuyen_nvl import bu
	se = phieu_tu_lenh(wo.name, sl)
	# v1170: kho bếp còn thiếu mà Kho tổng, Lab, bếp kia có thì chuyển về trước, rồi dựng lại phiếu theo giá kho mới.
	if bu(se, ghi_chu.split(",")[0] + "."):
		se = phieu_tu_lenh(wo.name, sl)
	me = _tao_me(wo.production_item, sl, wo.name)
	for d in se.get("items") or []:
		if me and cint(d.get("is_finished_item")):
			d["use_serial_batch_fields"] = 1
			d["batch_no"] = me
	se["remarks"] = ghi_chu
	se[O_MAY] = 1
	if frappe.flags.get(CO_GIAY):
		se[O_GIAY_NGAY] = frappe.flags[CO_GIAY]
	return hoan_tat_phieu(se, q=sl, can=sl)["name"]


def _lam(ma, bom, sl, nguon, dich, cong_ty, ghi_chu, giu=None, cap=1, dung_lenh_mo=False):
	"""Lệnh của một món: làm bán thành phẩm còn thiếu trước, rồi hoàn tất. Trả [tên phiếu]."""
	import json
	from vagabond.kho_san_xuat import mon_tu_lam, ton_luc_ghi
	wo = None
	if dung_lenh_mo:
		# v649: bán thành phẩm đang có lệnh mở đủ số thì dùng lệnh đó, không đẻ lệnh trùng.
		for w in _lenh_mo(ma, {"fg_warehouse": dich, "source_warehouse": nguon, "bom_no": bom}):
			if _con_lai(w) + 0.0001 >= sl:
				wo = frappe.get_doc("Work Order", w.name)
				break
	wo = wo or _tao_lenh(ma, bom, sl, nguon, dich, cong_ty)
	phieu = []
	if cap <= CAP_TOI_DA:
		ti_le = sl / flt(wo.qty) if flt(wo.qty) > sl else 1
		vat_tu = [{"ma": d.item_code, "can": d.required_qty} for d in wo.required_items]
		tu_lam = set(mon_tu_lam(json.dumps([m["ma"] for m in vat_tu])))
		ton = {m: ton_luc_ghi(m, nguon) for m in tu_lam}
		giu_con = giu_cua_lenh(vat_tu, ti_le, giu)
		for con, so in ke_hoach_con(vat_tu, ti_le, ton, tu_lam, giu):
			ct = _cong_thuc(con)
			if ct:
				phieu += _lam(con, ct, so, nguon, nguon, cong_ty, ghi_chu, giu_con, cap + 1, True)
	return phieu + [_hoan_tat(wo, sl, ghi_chu)]


def _lam_mot_banh(ma, kho, so, ngay, commit, phan=None):
	"""Ghi một bánh vào một kho điểm bán. Trả (số đã ghi, lý do phần chưa ghi, {hoá đơn: số đã ghi}). Không ném.

	phan: [((thời điểm bán, hoá đơn), số)]. Bếp đếm kho SAU khi làm bánh thì số đếm đã trừ nguyên liệu
	rồi; ghi sản xuất sau lần đếm là trừ hai lần, nên ghi ngay trước lần đếm: ERPNext giữ nguyên số đếm,
	chênh lệch kiểm kê tự co lại. Đếm TRƯỚC khi làm thì phải ghi sau lần đếm."""
	from datetime import timedelta
	bom = _cong_thuc(ma)
	if not bom:
		return 0, LD_KHONG_CT, {}
	if _lenh_mo(ma):
		return 0, LD_LENH_MO, {}
	cong_ty = frappe.db.get_value("Warehouse", kho, "company")
	nguon = _kho_nguon(ma, bom, cong_ty)
	if not nguon:
		return 0, LD_KHO_NGUON, {}
	dvt = frappe.get_cached_value("Item", ma, "stock_uom")
	nguyen = dem_nguyen(dvt, dvt and cint(frappe.get_cached_value("UOM", dvt, "must_be_whole_number")))
	giay = frappe.flags.get(CO_GIAY)
	ghi_chu = "Máy tự ghi đêm %s theo %s, trừ nguyên liệu theo công thức." % (ngay,
		"Sổ lệnh bếp ngày %s" % giay if giay else "số bán và Kiểm bánh")
	phan = phan or [((now_datetime(), ""), so)]
	bat = _luc(moc() or phan[0][0][0].date(), "00:00:00")

	def tu_cua(luc):
		# Bánh bán hôm nay có thể làm từ hôm trước; không lùi quá ngày bật máy.
		return max(bat, _luc(luc.date() - timedelta(days=1), "00:00:00"))
	# Chỉ lần đếm đúng kho tiêu hao mới liên quan: điểm bán đếm hụt bột không nói gì về kho bếp.
	cho_dung = _kho_dem_lien_quan(ma, _ma_trong_cay(bom), nguon, kho)
	dem = {}
	for luc, dong in _cac_lan_dem(set(cho_dung), (nguon, kho), tu_cua(phan[0][0][0])).items():
		dong = {k: v for k, v in dong.items() if k[1] in cho_dung[k[0]]}
		if dong:
			dem[luc] = dong
	dat, ly_do, da_lam = 0, [], {}

	def lam(sl, luc, cua, bo):
		"""Ghi `sl` bánh trước lần đếm `luc` (None là giờ hiện tại), của phần bán `cua` bỏ `bo` cái đầu. Trả số đã ghi."""
		if sl <= LI:
			return 0
		moc_ghi = _so_mot_giay_truoc(luc) if luc else None
		if moc_ghi and _da_dem_banh(ma, kho, moc_ghi):
			d, l = 0, LD_DEM_BANH
		else:
			d, l = _lam_mot_moc(ma, bom, lam_tron(sl, nguyen), nguyen, nguon, kho, cong_ty, ghi_chu, commit, moc_ghi,
				lambda n: phan_cua_me(cua, bo, n))
		if l and l not in ly_do:
			ly_do.append(l)
		return d

	for nhom in gom_theo_dem(phan, sorted(dem), tu_cua):
		con, d, qua = lam_tron(nhom["so"], nguyen), 0, 0  # qua: số bánh cũ đã xét, ghi được hay không
		for luc in nhom["ngo"]:
			xet = _xet_dem(ma, bom, con, nguyen, nguon, kho, cong_ty, luc, dem[luc]) if con > LI else None
			if not xet:
				continue
			n, chua_ro = xet
			d += lam(n, luc, nhom["phan"], qua)
			qua += n + chua_ro
			con = round(con - n, 6)
			if chua_ro > LI:
				ly_do.append(LD_CHUA_RO % luc.strftime("%H:%M ngày %d/%m"))
				# Còn lần đếm sau nữa thì phần chưa rõ làm nhiễu luôn số hụt của lần đó: chờ hết.
				con = 0 if luc != nhom["ngo"][-1] else round(con - chua_ro, 6)
		d += lam(con, nhom["sau"], nhom["phan"], qua)
		dat += d
		for hd, sl in chia_da_lam(nhom["phan"], d).items():
			da_lam[hd] = round(da_lam.get(hd, 0) + sl, 6)
	return dat, "; ".join(ly_do), da_lam


def _lam_mot_moc(ma, bom, so, nguyen, nguon, kho, cong_ty, ghi_chu, commit, luc, cua=None):
	"""Ghi `so` bánh vào một mốc sổ (luc rỗng là giờ hiện tại). Trả (số đã ghi, lý do phần chưa ghi)."""
	from vagabond.kho_san_xuat import CO_LUI
	frappe.flags[CO_LUI] = luc or None
	try:
		dat, ly_do = _thu_lam(ma, bom, so, nguyen, nguon, kho, cong_ty, ghi_chu, commit, cua)
	finally:
		frappe.flags[CO_LUI] = None
	return dat, "%s%s" % (LD_TRUOC_DEM % getdate(luc["posting_date"]).strftime("%d/%m"), ly_do) if ly_do and luc else ly_do


def _thu_lam(ma, bom, so, nguyen, nguon, kho, cong_ty, ghi_chu, commit, cua=None):
	"""cua(n) -> [(lúc bán, số)] của n bánh cũ nhất: tu_chuyen_nvl biết hàng rời kho xuất trước lần đếm nào."""
	from vagabond.tu_chuyen_nvl import CO_PHAN
	from vagabond.lo_hang import lui_diem_luu
	from vagabond.loi_csdl import chet_giao_dich
	loi = ""
	for sl in cac_lan_thu(so, nguyen):
		diem = "vgb_mgsx_" + frappe.generate_hash(length=10)
		frappe.db.savepoint(diem)
		try:
			frappe.flags[CO_PHAN] = cua(sl) if cua else None
			try:
				_lam(ma, bom, sl, nguon, kho, cong_ty, ghi_chu)
			finally:
				frappe.flags[CO_PHAN] = None
			if commit:
				frappe.db.commit()
			return sl, (loi if sl + LI < so else "")
		except Exception as e:
			if chet_giao_dich(e):
				# Giao dịch đã mất, điểm lưu cũng mất: lùi hẳn, món này để đêm sau.
				if not commit:
					raise
				lui_diem_luu()
				return 0, "cơ sở dữ liệu bận, đêm sau ghi lại"
			tb = frappe.get_traceback()
			lui_diem_luu(diem)
			frappe.local.message_log = []
			loi = loi or gon_ly_do(e)
			if not _la_thieu(e):
				if not isinstance(e, frappe.ValidationError):
					frappe.log_error(tb, "may_ghi_sx: %s" % ma)
				# Lần thử trước thiếu nguyên liệu: giữ lý do đó, người đọc cần biết thiếu món gì.
				sau = gon_ly_do(e)
				return 0, loi if sau == loi else "%s; %s" % (loi, sau)
	return 0, loi


def _la_thieu(e):
	"""Lỗi vì kho không đủ nguyên liệu: thử số nhỏ hơn. Lỗi khác thì thử lại cũng hỏng như vậy."""
	from vagabond import tin_kho
	return bool(tin_kho.la_loi_ton_loi(e)) or "chưa đủ nguyên liệu" in str(e)


def _ghi_nhat_ky(ngay, ket_qua):
	"""Mỗi lượt một mã riêng (ngày giờ), dòng lỗi và dòng tổng cùng mã: chạy lại trong ngày thì báo cáo
	chỉ đọc lượt cuối, không cộng lỗi của lượt trước (Codex #1117)."""
	from vagabond import nhat_ky_dong_bo as nk
	luot = "%s %s" % (ngay, now_datetime().strftime("%H:%M:%S.%f"))
	for (ma, kho), r in sorted(ket_qua["chua"].items()):
		nk.ghi(NHIP, luot, "Item", ma, "Máy chưa ghi được sản xuất", kho, "", r["so"], 0, r["ly_do"])
	quay = ket_qua.get("quay") or {}
	for (ma, kho), (so, ly_do) in sorted((quay.get("chua") or {}).items()):
		nk.ghi(NHIP, luot, "Nguyen lieu", ma, "Quầy còn thiếu nguyên liệu, máy chưa chuyển được", kho, "", so, 0, ly_do)
	for (ma, noi), (so, cau) in sorted(((ket_qua.get("giay") or {}).get("lech") or {}).items()):
		nk.ghi(NHIP, luot, "So lenh", ma, "Sổ lệnh bếp lệch", noi, "", so, 0, cau)
	# Dòng tổng mỗi đêm: đêm nào ghi đủ thì bản tin không đọc nhầm lỗi của đêm trước.
	nk.ghi(NHIP, luot, "Luot", ngay, "Xong lượt máy tự ghi sản xuất", "", "", len(ket_qua["da"]), 0,
		"%d món đã ghi, %d món chưa ghi đủ, %d hoá đơn trừ kho, %d phiếu chuyển về quầy" % (
			len(ket_qua["da"]), len(ket_qua["chua"]), ket_qua["hd"], len(quay.get("phieu") or [])))


def chay(chi_hd=None, dem=None, commit=True, giay=None):
	"""Một lượt ghi. chi_hd, dem, commit=False, giay: ca kiểm chạy đúng dữ liệu của ca, không commit."""
	from vagabond import tru_kho_bu as tb
	tu = moc_hieu_luc()
	if not tu:
		return {"tat": 1}
	r = frappe.db.sql("select get_lock(%s, 0)", (KHOA,))
	if not r or r[0][0] != 1:
		return {"dang_chay": 1}
	ngay = nowdate()
	da, chua, da_lam = {}, {}, {}
	try:
		frappe.flags[CO] = True
		# Sổ lệnh bếp trước: bánh đã chuyển tới điểm bán thì phần theo số bán bên dưới tự bớt ra.
		from vagabond import sx_theo_giay
		theo_giay = sx_theo_giay.chay_an_toan(ngay, commit, giay) if giay is not None or chi_hd is None else {}
		kh = ke_hoach(tu, chi_hd, dem, theo_giay.get("ro"))
		for k, so in kh["cho"].items():
			chua[k] = {"so": so, "ly_do": LD_CHUYEN}
		for k, so in sorted(kh["lam"].items(), key=lambda x: (-x[1], x[0])):
			if nowdate() != ngay:
				dat, ly_do = 0, LD_HET_GIO
			else:
				dat, ly_do, da_lam[k] = _lam_mot_banh(k[0], k[1], so, ngay, commit, kh["phan"].get(k))
			if dat:
				da[k] = dat
			if ly_do:
				cu = chua.get(k)
				chua[k] = {"so": round(so - dat, 3) + (cu["so"] if cu else 0),
					"ly_do": "; ".join(x for x in (ly_do, cu and cu["ly_do"]) if x)}
		from vagabond.tu_chuyen_nvl import chuyen_ve_quay
		quay = chuyen_ve_quay(lambda: _hoa_don(tu, chi_hd), "Máy tự ghi đêm %s." % ngay, commit) if nowdate() == ngay else {}
		# Trừ kho cho các hoá đơn có bánh vừa ghi, còn tồn sẵn ở điểm bán hoặc vừa có nguyên liệu về quầy, cũ trước.
		can = {h for k in set(da) | kh["san"] for h in kh["hd"].get(k, [])} | set(quay.get("hd") or ())
		tran = {}
		for k, cho in kh["cho_hd"].items():
			for ten, sl in tran_hoa_don(cho, kh["phan"].get(k), kh["ton"].get(k), da_lam.get(k)).items():
				tran.setdefault(ten, {})[k] = sl
		so_hd = 0
		for ten in kh["tat_ca_hd"]:
			if ten in can:
				if tb.tru_bu(ten, nguon="máy: ghi sản xuất mỗi đêm", tran=tran.get(ten), vua_lam=set(da)).get("phieu"):
					so_hd += 1
				if commit:
					frappe.db.commit()
		sx_theo_giay.them_lech_ban(theo_giay, da_lam, kh["phan"])
		kq = {"da": da, "chua": chua, "hd": so_hd, "giay": theo_giay, "quay": {"phieu": quay.get("phieu") or [], "chua": quay.get("chua") or {}}}
		_ghi_nhat_ky(ngay, kq)
		if commit:
			frappe.db.commit()
		return kq
	finally:
		frappe.flags[CO] = False
		frappe.db.sql("select release_lock(%s)", (KHOA,))


def xep():
	"""Lịch 23:35: chỉ xếp vào hàng đợi dài, sau chuỗi ghi sổ hoá đơn cuối ngày (23:00)."""
	if moc_hieu_luc():
		frappe.enqueue("vagabond.may_ghi_sx.chay_nen", queue="long", timeout=5400, job_id=KHOA, deduplicate=True)


def chay_nen():
	try:
		chay()
	except Exception:
		frappe.db.rollback()
		frappe.log_error(frappe.get_traceback(), "may_ghi_sx: lượt đêm hỏng")
		frappe.db.commit()


# ------------------------------------------------------------ đọc cho báo cáo

def cho_bao_cao(tu, den):
	"""Phần máy đã ghi và chưa ghi được cho bản tin hao hụt, BC18. None khi chưa bật trong kỳ."""
	from vagabond import sx_theo_giay, tru_kho_bu as tb
	m = moc()
	if not m or m > getdate(den):
		return None
	kho = sorted(tb.tat_ca_kho_diem()) or [""]
	da = frappe.db.sql("""select d.item_code ma, max(d.item_name) ten, sum(d.transfer_qty) sl, max(d.stock_uom) dvt
		from `tabStock Entry Detail` d join `tabStock Entry` s on s.name = d.parent
		where s.docstatus = 1 and s.vgb_may_ghi_sx = 1 and d.is_finished_item = 1
			and (d.t_warehouse in %(kho)s or (s.vgb_so_lenh_ngay is not null and d.t_warehouse = %(bep)s) or exists (select 1 from `tabSales Invoice` h join `tabSales Invoice Item` m on m.parent = h.name
				where ifnull(h.vgb_kho_xuat, '') != '' and m.warehouse = d.t_warehouse and h.docstatus = 1 and m.item_code = d.item_code))
			and s.posting_date between %(tu)s and %(den)s group by d.item_code""",
		{"kho": tuple(kho), "bep": sx_theo_giay._kho_bep() or "", "tu": tu, "den": den}, as_dict=True)
	from vagabond.nhat_ky_dong_bo import DT
	cuoi = frappe.get_all(DT, filters={"nhip": NHIP, "doi_tuong": "Luot", "ten_doi_tuong": ["between", [str(tu), str(den)]]},
		fields=["ma_don"], order_by="ma_don desc", limit_page_length=1)
	chua = {}
	if cuoi:
		for r in frappe.get_all(DT, filters={"nhip": NHIP, "doi_tuong": "Item", "ma_don": cuoi[0].ma_don},
				fields=["ten_doi_tuong", "gia_tri_moi", "ghi_chu"], order_by="creation asc", limit_page_length=0):
			# Một mã thiếu ở hai điểm bán: cộng số, giữ mọi lý do.
			o = chua.setdefault(r.ten_doi_tuong, {"ma": r.ten_doi_tuong, "sl": 0.0, "ly_do": [],
				"ten": frappe.get_cached_value("Item", r.ten_doi_tuong, "item_name") or r.ten_doi_tuong,
				"dvt": frappe.get_cached_value("Item", r.ten_doi_tuong, "stock_uom") or ""})
			o["sl"] += _so(r.gia_tri_moi)
			if r.ghi_chu and r.ghi_chu not in o["ly_do"]:
				o["ly_do"].append(r.ghi_chu)
	chuyen = frappe.db.sql("""select d.item_code ma, max(d.item_name) ten, sum(d.transfer_qty) sl, max(d.stock_uom) dvt,
			d.s_warehouse tu, d.t_warehouse den, count(distinct s.name) phieu, max(s.vgb_so_lenh_ngay is not null) banh
		from `tabStock Entry Detail` d join `tabStock Entry` s on s.name = d.parent
		where s.docstatus = 1 and s.vgb_may_ghi_sx = 1 and s.purpose = 'Material Transfer'
			and s.posting_date between %(tu)s and %(den)s
		group by d.item_code, d.s_warehouse, d.t_warehouse, s.vgb_so_lenh_ngay is not null order by d.s_warehouse, max(d.item_name)""",
		{"tu": tu, "den": den}, as_dict=True)
	giay = []
	if cuoi:
		for r in frappe.get_all(DT, filters={"nhip": NHIP, "doi_tuong": "So lenh", "ma_don": cuoi[0].ma_don},
				fields=["ten_doi_tuong", "gia_tri_moi", "ghi_chu"], order_by="creation asc", limit_page_length=0):
			giay.append({"ma": r.ten_doi_tuong, "sl": _so(r.gia_tri_moi), "ly_do": r.ghi_chu or "",
				"ten": frappe.get_cached_value("Item", r.ten_doi_tuong, "item_name") or r.ten_doi_tuong,
				"dvt": frappe.get_cached_value("Item", r.ten_doi_tuong, "stock_uom") or ""})
		giay += sx_theo_giay.nhan_lech(tu, den)
	return {"giay": giay, "da": [dict(x) for x in da], "chuyen": [dict(x) for x in chuyen], "chua": [dict(v, ly_do="; ".join(v["ly_do"])) for v in chua.values()]}


@frappe.whitelist()
def xem_truoc(tu=None):
	"""Số máy sẽ ghi nếu bật từ ngày `tu` (trống là ngày đang đặt, chưa đặt thì hôm nay). CHỈ ĐỌC."""
	if not set(frappe.get_roles()) & QUYEN_XEM:
		frappe.throw("Chỉ giám đốc, kế toán trưởng hoặc quản lý sản xuất xem được.", frappe.PermissionError)
	tu = getdate(tu) if tu else (moc() or getdate(nowdate()))
	kh = ke_hoach(tu)
	ra = []
	for (ma, kho), so in sorted(kh["lam"].items(), key=lambda x: (-x[1], x[0])):
		bom = _cong_thuc(ma)
		vuong = (LD_KHONG_CT if not bom else LD_LENH_MO if _lenh_mo(ma)
			else "" if _kho_nguon(ma, bom, frappe.db.get_value("Warehouse", kho, "company")) else LD_KHO_NGUON)
		ra.append({"ma": ma, "ten": frappe.get_cached_value("Item", ma, "item_name") or ma, "kho": kho, "so": so, "vuong": vuong})
	return {"tu": str(tu), "lam": ra, "cho_chuyen": [{"ma": m, "kho": k, "so": s} for (m, k), s in sorted(kh["cho"].items())],
		"so_hd": len(kh["tat_ca_hd"])}
