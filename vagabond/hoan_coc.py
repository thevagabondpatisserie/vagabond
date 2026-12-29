# -*- coding: utf-8 -*-
"""Hoàn cọc khách đã chuyển vào tài khoản cá nhân Giám đốc (v851).

Ca thật 16/12/2026: khách chuyển cọc vào tài khoản cá nhân Giám đốc, ghi ở
app là một lần Nạp số dư trả trước nguồn "Tài khoản cá nhân Giám đốc"
(`tra_truoc_khach`, bút toán Nợ phải thu Giám đốc / Có 131 khách ứng trước).
Sau đó công ty của khách trả đủ hợp đồng thẳng vào tài khoản công ty, nên
khoản cọc thành tiền dư. Sales phải nhắn Zalo nhờ kế toán hoàn vì app chưa
có nút nào hoàn một khoản số dư trả trước không gắn đơn (bốn loại của
`hoan_tien.py` đều gắn hoá đơn hay đơn Pancake).

Anh Việt chọn trên thẻ 16/12: cọc vào tài khoản cá nhân Giám đốc thì chuyển
trả từ CHÍNH tài khoản đó, công ty không chi. Anh duyệt hai ảnh
duyet-1.jpg, duyet-2.jpg ("Ok duyệt. Em làm đi nhé."), gồm cả bước máy thấy
tiền ra thì tự ghi sổ và báo Sales.

LUỒNG
=====
1. Sales mở Sổ trả trước của khách, bấm "Hoàn cọc cho khách", điền số tiền
   (không quá phần cọc còn lại), lý do, tài khoản nhận. Máy khoá phần tiền
   này: đơn mới không trừ vào được nữa (`tra_truoc_khach.tong_so` trừ phần
   đang chờ hoàn). Tin Zalo "Yêu cầu hoàn tiền chờ chi" tới nhóm kế toán.
2. Người giữ tài khoản cá nhân Giám đốc chuyển trả, nội dung chuyển khoản
   có mã phiếu.
3. Máy thấy tiền ra: mỗi giờ dò sao kê (Bank Transaction) một dòng tiền ra
   đúng số tiền, mô tả có mã phiếu, trên TK cá nhân Giám đốc (Bank Account
   cá nhân có tài khoản sổ cái là Tài khoản phải thu Giám đốc thu hộ). Thấy
   thì ghi sổ ngay (chính sách anh duyệt). Thấy trên tài khoản khác (công ty,
   cá nhân người khác) thì KHÔNG ghi, để cảnh báo cho kế toán.
   Tài khoản cá nhân chưa nối sao kê thì kế toán đính ảnh chuyển khoản rồi
   bấm "Đã chuyển, ghi sổ": đó là thao tác duyệt của kế toán.
4. Ghi sổ: bút toán Nợ 131 khách / Có phải thu Giám đốc thu hộ (tài khoản
   chọn sẵn ở Cài đặt cho nguồn nạp này), rồi cấn bút toán đó vào đúng dòng
   Có của các phiếu nạp cọc (cũ trước) bằng chính
   `erpnext.accounts.utils.reconcile_against_document` như công cụ Payment
   Reconciliation. Dòng cọc được tách, phần đã hoàn mang tham chiếu bút toán
   hoàn, nên hoá đơn sau không cấn lại được phần đó. Báo nhóm Sales, không
   kèm số tiền, số tài khoản.

5. Nối sao kê (v1023, kế toán báo 24/12/2026: đã hoàn cọc mà màn Sao kê quỹ
   tạm ứng vẫn bày hai lệnh chuyển trả): kế toán chọn một hay nhiều dòng tiền
   ra trên TK cá nhân Giám đốc cho phiếu (`noi_sao_ke`), trước hoặc sau khi
   ghi sổ. Phiếu giữ các dòng đó bằng bộ sao kê chung (`bo_sao_ke_db`), nên
   hồ sơ hoàn ứng không thấy và không nhận lại chúng: công ty không trả Giám
   đốc hai lần cho một khoản. Dòng máy tự thấy cũng được giữ như vậy.

Không đụng chứng từ đã ghi sổ nào khác ngoài phép cấn chuẩn của ERPNext.
Ca kiểm: khung/kiem_thu/thu_hoan_coc_851.py, khung/kiem_that/thu_hoan_coc_851.py.
"""

# ------------------------------------------------------------ phần thuần

import re

DT = "Vagabond Hoan Coc"
NGUON_COC = "gd_thu_ho"

TT_CHO = "Cho chuyen"
TT_DA_CHUYEN = "Da chuyen"
TT_GHI_SO = "Da ghi so"
TT_HUY = "Da huy"
TT_MO = (TT_CHO, TT_DA_CHUYEN)
NHAN_TT = {
	TT_CHO: "Chờ chuyển",
	TT_DA_CHUYEN: "Đã thấy tiền ra",
	TT_GHI_SO: "Đã ghi sổ",
	TT_HUY: "Đã huỷ",
}

# (mã, nhãn, giải thích)
LY_DO = (
	("tra_du", "Đã trả đủ bằng đường khác",
		"Khách hoặc công ty khách đã trả đủ đơn, hợp đồng vào tài khoản công ty, cọc thành tiền dư."),
	("khach_huy", "Khách huỷ", "Khách huỷ đặt, tiệm trả lại cọc."),
	("khac", "Khác", "Ghi rõ vì sao hoàn ở ô Diễn giải."),
)
MA_LY_DO = tuple(x[0] for x in LY_DO)

TIEN_DAU = "THE VAGABOND HOAN COC "


def chuoi(x):
	return ("%s" % x).strip() if x is not None else ""


def tron(x):
	try:
		return round(float(x or 0), 0)
	except (TypeError, ValueError):
		return 0.0


def vnd(x):
	return "{:,.0f}".format(tron(x)).replace(",", ".")


def nhan_ly_do(ma):
	for m, nhan, _ in LY_DO:
		if m == ma:
			return nhan
	return chuoi(ma)


def toi_da_hoan(con_coc, dang_cho_khac, kha_dung):
	"""Số hoàn được tối đa. THUẦN.

	`con_coc`: phần cọc vào tài khoản cá nhân Giám đốc còn chưa cấn.
	`dang_cho_khac`: các yêu cầu hoàn khác của khách còn chưa ghi sổ.
	`kha_dung`: số dư dùng được của khách, đã trừ đơn giữ chỗ và mọi yêu cầu
	hoàn đang chờ KHÁC (không tính chính yêu cầu đang xét).
	"""
	return max(0.0, min(tron(con_coc) - tron(dang_cho_khac), tron(kha_dung)))


def so_tk_gon(so_tk):
	return re.sub(r"[^0-9]", "", chuoi(so_tk))


def kiem_yeu_cau(so_tien, toi_da, ly_do, dien_giai, ngan_hang, so_tk, ten_tk):
	"""Câu lỗi cho người dùng, rỗng là hợp lệ. THUẦN."""
	try:
		tien = float(so_tien)
	except (TypeError, ValueError):
		tien = 0.0
	if tien <= 0 or tien != int(tien):
		return "Nhập số tiền hoàn, số nguyên đồng lớn hơn 0."
	if tron(toi_da) <= 0:
		return ("Khách không còn phần cọc nào vào tài khoản cá nhân Giám đốc để hoàn. "
			"Khoản cọc chưa ghi vào app thì bấm Nạp thêm, chọn Tài khoản cá nhân Giám đốc, "
			"đính ảnh khách chuyển cọc, chờ kế toán ghi sổ rồi mới hoàn.")
	if tien > tron(toi_da):
		return "Chỉ hoàn được tối đa %s đ (phần cọc còn lại, đã trừ đơn đang giữ chỗ và yêu cầu hoàn khác)." % vnd(toi_da)
	if chuoi(ly_do) not in MA_LY_DO:
		return "Chọn lý do hoàn."
	if chuoi(ly_do) == "khac" and not chuoi(dien_giai):
		return 'Lý do "Khác" thì ghi rõ vì sao hoàn ở ô Diễn giải.'
	if not chuoi(ngan_hang):
		return "Chọn ngân hàng nhận của khách."
	n = len(so_tk_gon(so_tk))
	if n < 6 or n > 20:
		return "Số tài khoản nhận phải là 6 tới 20 chữ số."
	if not chuoi(ten_tk):
		return "Nhập tên chủ tài khoản nhận."
	return ""


def ma_gon(ten):
	"""HC-2026-00042 thành HC202600042: mã không dấu cách để ngân hàng không cắt. THUẦN."""
	return re.sub(r"[^0-9A-Z]", "", chuoi(ten).upper())


def noi_dung_ck(ten):
	return TIEN_DAU + ma_gon(ten)


def khop_mo_ta(mo_ta, ten):
	"""Mô tả sao kê có mã phiếu không (bỏ dấu cách, gạch, chữ hoa thường). THUẦN."""
	ma = ma_gon(ten)
	return bool(ma) and ma in re.sub(r"[^0-9A-Z]", "", chuoi(mo_ta).upper())


def dong_khop(ds_gd, so_tien, ten, da_dung=()):
	"""Dòng sao kê đúng số tiền, mô tả có mã phiếu, chưa phiếu khác dùng, xếp theo
	ngày. Một chỗ cho cả dò tự ghi lẫn chặn huỷ. THUẦN."""
	da_dung = set(da_dung or ())
	hop = [g for g in (ds_gd or [])
		if chuoi(g.get("name")) not in da_dung
		and tron(g.get("withdrawal")) == tron(so_tien)
		and khop_mo_ta(g.get("description"), ten)]
	hop.sort(key=lambda g: (chuoi(g.get("date")), chuoi(g.get("name"))))
	return hop


def chon_gd_ra(ds_gd, so_tien, ten, tk_gd, da_dung=()):
	"""Chọn dòng sao kê tiền ra của một phiếu hoàn cọc. THUẦN.

	`ds_gd`: list {name, withdrawal, description, bank_account, date}.
	`tk_gd`: tập Bank Account được xác nhận là TK cá nhân Giám đốc (ô Tài
	khoản ngân hàng cá nhân Giám đốc trong Cài đặt, không phải TK công ty).
	Trả (dòng hoặc None, cảnh báo). Chỉ nhận dòng đúng số tiền, mô tả có mã
	phiếu, chưa phiếu nào khác dùng, VÀ đi từ TK cá nhân Giám đốc. Đúng số,
	đúng mã mà đi từ tài khoản khác (công ty, hay tài khoản cá nhân của người
	khác) thì KHÔNG nhận, chỉ cảnh báo kế toán (Codex #819 P1).
	"""
	tk_gd = set(tk_gd or ())
	hop = dong_khop(ds_gd, so_tien, ten, da_dung)
	dung_tk = [g for g in hop if chuoi(g.get("bank_account")) in tk_gd]
	if dung_tk:
		return dung_tk[0], ""
	if hop:
		return None, ("Sao kê có dòng tiền ra %s đ mang mã %s nhưng đi từ tài khoản %s, không phải TK cá nhân "
			"Giám đốc đã khai. Máy KHÔNG ghi sổ. Kế toán xem lại: đúng là tiền Giám đốc chuyển thì đính ảnh "
			"và bấm Đã chuyển, ghi sổ; công ty đã chi thì báo Giám đốc để xử lý khoản phải thu Giám đốc."
			% (vnd(so_tien), ma_gon(ten), chuoi(hop[0].get("bank_account"))))
	return None, ""


def tk_gd_hop_le(b):
	"""Bank Account khai làm TK cá nhân Giám đốc có dùng được không. THUẦN."""
	return bool(b) and not int(b.get("is_company_account") or 0) and not int(b.get("disabled") or 0)


def dong_mang_ma(ds_gd, so_tien, ten, da_dung=()):
	"""Mọi lệnh tiền ra mang mã phiếu, không lớn hơn số hoàn, chưa phiếu khác dùng. THUẦN.
	Khác `dong_khop`: khoản hoàn chuyển làm nhiều lệnh thì mỗi lệnh chỉ là một phần."""
	da_dung = set(da_dung or ())
	hop = [g for g in (ds_gd or [])
		if chuoi(g.get("name")) not in da_dung
		and 0 < tron(g.get("withdrawal")) <= tron(so_tien)
		and khop_mo_ta(g.get("description"), ten)]
	hop.sort(key=lambda g: (chuoi(g.get("date")), chuoi(g.get("name"))))
	return hop


def gd_chan_huy(ds_gd, so_tien, ten, da_dung=()):
	"""Dòng sao kê tiền ra mang mã phiếu, chưa phiếu khác dùng, từ BẤT KỲ tài khoản
	nào: có thì không cho huỷ yêu cầu (Codex #819 vòng 2 P1). Kể cả mới chuyển một
	phần (v1023): khách đã nhận tiền mà huỷ thì phần cọc đó lại trừ vào đơn sau. THUẦN."""
	hop = dong_mang_ma(ds_gd, so_tien, ten, da_dung)
	return hop[0] if hop else None


def loi_dong_noi(g, so_tien, tk_gd):
	"""Vì sao một dòng sao kê không nối được vào phiếu hoàn cọc. Rỗng là được. THUẦN.

	Chỉ nhận cả dòng: phần lẻ của một lệnh chuyển bị phiếu giữ thì hồ sơ hoàn
	ứng cũng không lấy được phần còn lại, tiền đó sẽ khuất khỏi mọi màn.
	"""
	if chuoi(g.get("bank_account")) not in set(tk_gd or ()):
		return "Không phải tiền ra từ TK cá nhân Giám đốc đã chọn trong Cài đặt."
	if tron(g.get("withdrawal")) <= 0:
		return "Đây không phải dòng tiền ra."
	if tron(g.get("withdrawal")) > tron(so_tien):
		return "Dòng này lớn hơn số tiền hoàn cọc của phiếu."
	return ""


def loi_phan_le(dong, tien):
	"""Các dòng đã chọn phải dùng trọn số tiền từng dòng. THUẦN. `tien`: {tên dòng: tiền ra}."""
	for d in dong or []:
		if abs(float(d["phan_bo"]) - float(tien.get(d["name"]) or 0)) > 0.001:
			return ("Các dòng đã chọn cộng lại lớn hơn số tiền hoàn cọc. "
				"Chọn đúng những lệnh chuyển trả của phiếu này, tổng bằng số tiền hoàn.")
	return ""


def coc_du(con_coc, hop_dong):
	"""Hợp đồng của khách đã thu đủ trong khi cọc còn: cọc thành tiền dư. THUẦN.

	`hop_dong`: list {name, ten, gia_tri, da_thu}. Trả dict hợp đồng đầu tiên
	đã thu đủ, hoặc None.
	"""
	if tron(con_coc) <= 0:
		return None
	for h in hop_dong or []:
		if tron(h.get("gia_tri")) > 0 and tron(h.get("da_thu")) >= tron(h.get("gia_tri")):
			return h
	return None


def soan_tin_ke_toan(ten, ten_khach, so_tien, ly_do, dien_giai, can_cu, nguoi_gui):
	"""Tin nhóm kế toán. Không đưa số tài khoản khách vào nhóm chat. THUẦN."""
	ly = nhan_ly_do(ly_do) + ((": " + chuoi(dien_giai)) if chuoi(dien_giai) else "")
	dong = ["Khách: %s, cọc vào TK cá nhân Giám đốc" % chuoi(ten_khach),
		"Lý do: %s" % ly]
	if chuoi(can_cu):
		dong.append("Căn cứ: %s" % chuoi(can_cu))
	dong += ["Kế toán chuyển trả từ TK cá nhân Giám đốc (công ty không chi)",
		"Nội dung CK: %s" % noi_dung_ck(ten),
		"Người gửi: %s" % chuoi(nguoi_gui),
		"Mở app, Số dư trả trước của khách, sổ của khách để xem tài khoản nhận. "
		"Máy thấy tiền ra trên sao kê thì tự ghi sổ; chưa nối sao kê thì kế toán đính ảnh chuyển khoản và bấm Đã chuyển, ghi sổ."]
	return "Yêu cầu hoàn cọc %s đ chờ chuyển: %s" % (vnd(so_tien), chuoi(ten)), dong


def soan_tin_ke_toan_xong(ten, ten_khach, so_tien, phieu, cach):
	"""Tin nhóm kế toán khi đã hoàn xong và ghi sổ. THUẦN (18/12/2026)."""
	return ("Đã hoàn cọc %s đ cho khách: %s" % (vnd(so_tien), chuoi(ten)),
		["Khách: %s" % chuoi(ten_khach),
			"Bút toán: %s (Nợ 131 khách / Có Tài khoản phải thu Giám đốc thu hộ)" % chuoi(phieu),
			"Cách ghi sổ: %s" % chuoi(cach),
			"Không cần làm gì thêm. Xem lại ở Số dư trả trước của khách, sổ của khách."])


def soan_tin_sales(ten, ten_khach):
	"""Tin nhóm Sales khi đã hoàn xong. Không có số tiền, số tài khoản. THUẦN."""
	return ("Đã hoàn cọc cho khách: %s" % chuoi(ten),
		["Khách: %s" % chuoi(ten_khach),
			"Tiền đã chuyển trả từ TK cá nhân Giám đốc, kế toán đã ghi sổ.",
			"Sales báo khách và gửi ảnh chuyển khoản nếu khách cần."])


# ------------------------------------------------------------ phần chạm hệ

import frappe  # noqa: E402
from frappe.utils import flt, now_datetime, nowdate  # noqa: E402

JE = "Journal Entry"
BT = "Bank Transaction"
KHOA = "vgb_hoan_coc:"


def _ttk():
	from vagabond import tra_truoc_khach

	return tra_truoc_khach


def _quyen_ban():
	from vagabond.ban_hang import _kiem_quyen_ban

	_kiem_quyen_ban()


def _la_ke_toan():
	from vagabond.thu_tien import la_ke_toan

	return la_ke_toan()


def dong_coc(khach, cty=None):
	"""Dòng Có của các phiếu nạp cọc nguồn TK cá nhân Giám đốc ĐÃ GHI SỔ, còn chưa cấn.

	Trả list {loai, ten (tên dòng), je, account, con, ngay}, cũ trước.
	"""
	t = _ttk()
	cty = cty or t._cong_ty()
	ds = frappe.get_all(
		JE, filters={t.CO: 1, t.O_NGUON: NGUON_COC, "docstatus": 1, "company": cty},
		fields=["name", "posting_date", "creation"], order_by="posting_date asc, creation asc",
		limit_page_length=0)
	if not ds:
		return []
	ngay = {d.name: "%s %s" % (d.posting_date, d.creation) for d in ds}
	ra = []
	for x in frappe.get_all(
		"Journal Entry Account",
		filters={"parent": ["in", list(ngay)], "party_type": "Customer", "party": khach},
		fields=["name", "parent", "account", "credit_in_account_currency",
			"debit_in_account_currency", "reference_type", "reference_name"],
		limit_page_length=0,
	):
		if chuoi(x.reference_name) or chuoi(x.reference_type) not in ("", "Sales Order"):
			continue
		con = flt(x.credit_in_account_currency) - flt(x.debit_in_account_currency)
		if con <= 0:
			continue
		ra.append({"loai": JE, "ten": x.name, "je": x.parent, "account": x.account,
			"con": con, "ngay": ngay[x.parent]})
	ra.sort(key=lambda r: (r["ngay"], r["ten"]))
	return ra


def tong_cho(khach=None, tru=None, cty=None):
	"""Tổng các yêu cầu hoàn còn mở (chưa ghi sổ, chưa huỷ), theo khách."""
	t = _ttk()
	loc = {"trang_thai": ["in", list(TT_MO)], "cong_ty": cty or t._cong_ty()}
	if khach:
		loc["khach"] = khach
	ra = {}
	for r in frappe.get_all(DT, filters=loc, fields=["name", "khach", "so_tien"], limit_page_length=0):
		if tru and r.name == tru:
			continue
		ra[r.khach] = ra.get(r.khach, 0.0) + flt(r.so_tien)
	return ra


def tong_da_hoan(khach=None, cty=None):
	t = _ttk()
	loc = {"trang_thai": TT_GHI_SO, "cong_ty": cty or t._cong_ty()}
	if khach:
		loc["khach"] = khach
	ra = {}
	for r in frappe.get_all(DT, filters=loc, fields=["khach", "so_tien"], limit_page_length=0):
		ra[r.khach] = ra.get(r.khach, 0.0) + flt(r.so_tien)
	return ra


def _toi_da(khach, tru=None):
	t = _ttk()
	cty = t._cong_ty()
	con = sum(r["con"] for r in dong_coc(khach, cty))
	cho = tong_cho(khach, tru=tru, cty=cty).get(khach, 0.0)
	s = t.so_du_khach(khach, cty=cty, tru_hoan=tru)
	return toi_da_hoan(con, cho, s["kha_dung"]), con, s


def _hop_dong_du(khach, con):
	if tron(con) <= 0 or not frappe.db.exists("DocType", "Hop Dong Ban Hang"):
		return None
	from vagabond.hop_dong import _tong

	hd = []
	for r in frappe.get_all(
		"Hop Dong Ban Hang", filters={"khach_hang": khach, "trang_thai": ["not in", ["Nháp", "Huỷ"]]},
		fields=["name", "so_hop_dong", "gia_tri"], order_by="modified desc", limit_page_length=20,
	):
		hd.append({"name": r.name, "ten": r.so_hop_dong or r.name, "gia_tri": r.gia_tri,
			"da_thu": _tong(r.name)["da_thu"]})
	return coc_du(con, hd)


def _ban_ghi(r):
	return {
		"name": r.name, "khach": r.khach, "ten_khach": r.ten_khach, "so_tien": tron(r.so_tien),
		"ly_do": r.ly_do, "nhan_ly_do": nhan_ly_do(r.ly_do), "dien_giai": r.dien_giai or "",
		"trang_thai": r.trang_thai, "nhan_tt": NHAN_TT.get(r.trang_thai, r.trang_thai),
		"ngan_hang": r.ngan_hang or "", "so_tk": r.so_tk or "", "ten_tk": r.ten_tk or "",
		"noi_dung_ck": r.noi_dung_ck or "", "can_cu": r.can_cu or "", "canh_bao": r.canh_bao or "",
		"phieu_ghi_so": r.phieu_ghi_so or "", "gd_ra": r.gd_ra or "", "so_sao_ke": len(_dong_giu(r)),
		"ngay": str(r.creation or "")[:10], "ngay_ghi_so": str(r.ngay_ghi_so or "")[:16],
		"nguoi_gui": r.nguoi_gui or "", "ly_do_huy": r.ly_do_huy or "",
	}


O_DOC = ["name", "khach", "ten_khach", "so_tien", "ly_do", "dien_giai", "trang_thai", "ngan_hang",
	"so_tk", "ten_tk", "noi_dung_ck", "can_cu", "canh_bao", "phieu_ghi_so", "gd_ra", "creation",
	"ngay_ghi_so", "nguoi_gui", "ly_do_huy", "vgb_bo_sao_ke"]


# Hồ sơ của ô Số dư không đọc thông tin chuyển tiền hay mã sao kê.
O_DOC_SO = ["name", "khach", "ten_khach", "so_tien", "ly_do", "trang_thai",
	"creation", "ngay_ghi_so", "phieu_ghi_so", "nguoi_gui"]


def cua_khach(khach, chi_doc=False):
	"""Các phiếu hoàn cọc của một khách, mới trước (cho sổ khách)."""
	t = _ttk()
	return [_ban_ghi(r) for r in frappe.get_all(
		DT, filters={"khach": khach, "cong_ty": t._cong_ty()}, fields=O_DOC_SO if chi_doc else O_DOC,
		order_by="creation desc", limit_page_length=0)]


@frappe.whitelist()
def mo_form(khach):
	"""Số liệu cho form Hoàn cọc: tối đa, căn cứ hợp đồng, tài khoản nhận lần trước."""
	_quyen_ban()
	khach = chuoi(khach)
	if not frappe.db.exists("Customer", khach):
		frappe.throw("Không có khách %s." % khach)
	toi_da, con, s = _toi_da(khach)
	hd = _hop_dong_du(khach, con)
	cu = frappe.get_all(DT, filters={"khach": khach, "trang_thai": ["!=", TT_HUY]},
		fields=["ngan_hang", "so_tk", "ten_tk"], order_by="creation desc", limit_page_length=1)
	return {
		"khach": khach, "ten": frappe.db.get_value("Customer", khach, "customer_name") or khach,
		"toi_da": toi_da, "con_coc": tron(con), "kha_dung": tron(s["kha_dung"]),
		"giu_cho": tron(s["giu_cho"]), "hoan_cho": tron(s.get("hoan_cho")),
		"hop_dong_du": hd,
		"tk_cu": cu[0] if cu else None,
		"ly_do": [{"ma": m, "nhan": n, "giai_thich": g} for m, n, g in LY_DO],
	}


@frappe.whitelist()
def cac_ngan_hang():
	"""Cả danh mục ngân hàng cho ô chọn có tìm trên form (tìm ở máy, không cắt 60 dòng)."""
	_quyen_ban()
	return [r.name for r in frappe.get_all("Bank", fields=["name"], order_by="name asc", limit_page_length=0)]


def _phieu_theo_ma_lan(ma_lan):
	return frappe.db.get_value(DT, {"ma_lan": ma_lan}, ["name", "khach", "so_tien"], as_dict=True)


@frappe.whitelist()
def tao(khach, so_tien, ly_do, ngan_hang, so_tk, ten_tk, dien_giai="", can_cu="", ma_lan=""):
	"""Sales gửi yêu cầu hoàn cọc. Khoá phần tiền, báo nhóm kế toán."""
	_quyen_ban()
	t = _ttk()
	khach = chuoi(khach)
	ma_lan = chuoi(ma_lan).lower()
	if not t.ma_lan_hop_le(ma_lan):
		frappe.throw("Tải lại app rồi gửi lại: màn đang mở là bản cũ.", title="Chưa gửi yêu cầu")
	if not khach or not frappe.db.exists("Customer", khach):
		frappe.throw("Chọn khách cần hoàn cọc.")
	khoa = KHOA + khach
	r = frappe.db.sql("select get_lock(%s, %s)", (khoa, 15))
	if not r or r[0][0] != 1:
		frappe.throw("Đang có thao tác hoàn cọc khác của khách này. Đợi vài giây rồi mở lại sổ khách.",
			title="Đang xử lý")
	try:
		# Đọc lại sau khi có khoá: hai người gửi cùng lúc không cùng thấy một số dư cũ.
		frappe.db.commit()
		cu = _phieu_theo_ma_lan(ma_lan)
		if cu:
			if cu.khach != khach or tron(cu.so_tien) != tron(so_tien):
				frappe.throw("Form này đã gửi yêu cầu %s rồi. Mở lại sổ khách để gửi yêu cầu mới." % cu.name,
					title="Đã gửi yêu cầu")
			return {"ok": 1, "name": cu.name, "trung": 1}
		toi_da, _con, _s = _toi_da(khach)
		ngan_hang = chuoi(ngan_hang)
		loi = kiem_yeu_cau(so_tien, toi_da, ly_do, dien_giai, ngan_hang, so_tk, ten_tk)
		if not loi and not frappe.db.exists("Bank", ngan_hang):
			loi = "Chọn ngân hàng trong danh sách."
		if loi:
			frappe.throw(loi, title="Chưa gửi yêu cầu")
		d = frappe.new_doc(DT)
		d.update({
			"khach": khach, "so_tien": tron(so_tien), "ly_do": chuoi(ly_do),
			"dien_giai": chuoi(dien_giai)[:500], "can_cu": chuoi(can_cu)[:200],
			"ngan_hang": ngan_hang, "so_tk": so_tk_gon(so_tk), "ten_tk": chuoi(ten_tk).upper()[:140],
			"trang_thai": TT_CHO, "cong_ty": t._cong_ty(), "nguoi_gui": frappe.session.user,
			"ma_lan": ma_lan,
		})
		d.flags.ignore_permissions = True
		d.insert(ignore_permissions=True)
		d.db_set("noi_dung_ck", noi_dung_ck(d.name), update_modified=False)
		frappe.db.commit()
	finally:
		frappe.db.sql("select release_lock(%s)", (khoa,))
	_bao_ke_toan(d)
	return {"ok": 1, "name": d.name}


def _bao_ke_toan(d):
	"""Không bao giờ ném lỗi: yêu cầu đã lập, kênh báo hỏng thì vẫn thấy trên app."""
	try:
		from vagabond import kenh_zalo

		tieu, dong = soan_tin_ke_toan(d.name, d.ten_khach or d.khach, d.so_tien, d.ly_do,
			d.dien_giai, d.can_cu, d.nguoi_gui)
		kenh_zalo.bao_hoac_ghi_loi("viec", "cong_no", tieu, dong, link=frappe.utils.get_url("/bep"),
			khoa="hoan-coc:" + d.name, nguoi="Kế toán", nguon=d.name, ma_tin="kt_hoan_tien")
	except Exception as e:
		from vagabond.loi_csdl import chet_giao_dich

		if chet_giao_dich(e):
			raise
		frappe.log_error(frappe.get_traceback(), "hoan_coc: bao ke toan loi")


def _bao_ke_toan_xong(d):
	"""Báo nhóm kế toán phiếu đã hoàn xong, đã ghi sổ. Không bao giờ ném lỗi."""
	try:
		from vagabond import kenh_zalo

		tieu, dong = soan_tin_ke_toan_xong(d.name, d.ten_khach or d.khach, d.so_tien,
			d.phieu_ghi_so, d.cach_ghi_so)
		kenh_zalo.bao_hoac_ghi_loi("thong_bao", "cong_no", tieu, dong, link=frappe.utils.get_url("/bep"),
			khoa="hoan-coc-xong-kt:" + d.name, nguon=d.name, ma_tin="kt_hoan_coc_xong")
	except Exception as e:
		from vagabond.loi_csdl import chet_giao_dich

		if chet_giao_dich(e):
			raise
		frappe.log_error(frappe.get_traceback(), "hoan_coc: bao ke toan xong loi")


def _bao_sales(ten, ten_khach):
	try:
		from vagabond import kenh_zalo

		tieu, dong = soan_tin_sales(ten, ten_khach)
		kenh_zalo.bao_hoac_ghi_loi("thong_bao", "ban_hang", tieu, dong, link=frappe.utils.get_url("/bep"),
			khoa="hoan-coc-xong:" + ten, nguon=ten, ma_tin="bh_hoan_tien_xong")
	except Exception as e:
		from vagabond.loi_csdl import chet_giao_dich

		if chet_giao_dich(e):
			raise
		frappe.log_error(frappe.get_traceback(), "hoan_coc: bao sales loi")


@frappe.whitelist()
def huy(ten, ly_do_huy=""):
	"""Huỷ yêu cầu còn chờ chuyển. Tiền đã ra thì không huỷ ở đây."""
	_quyen_ban()
	ten = chuoi(ten)
	if not chuoi(ly_do_huy):
		frappe.throw("Ghi lý do huỷ yêu cầu hoàn cọc.")
	r = frappe.db.sql("select trang_thai from `tab%s` where name=%%s for update" % DT, ten)
	if not r:
		frappe.throw("Không có phiếu hoàn cọc %s." % ten)
	if r[0][0] != TT_CHO:
		frappe.throw("Phiếu %s đang ở trạng thái %s, chỉ huỷ được khi còn Chờ chuyển."
			% (ten, NHAN_TT.get(r[0][0], r[0][0])))
	# Tiền có thể đã ra mà nhịp quét mỗi giờ chưa tới: dò sao kê ngay, thấy dòng
	# khớp thì chặn huỷ, để không giải phóng phần cọc khách đã nhận lại.
	d = frappe.get_doc(DT, ten)
	gd = gd_chan_huy(_gd_ung_vien(d, mot_phan=True), d.so_tien, ten, _gd_da_dung(ten))
	if gd:
		frappe.throw("Sao kê đã có dòng tiền ra %s đ mang mã %s (%s). Tiền đã chuyển cho khách nên "
			"không huỷ được. Kế toán mở phiếu, bấm Nối sao kê." % (vnd(gd["withdrawal"]), ma_gon(ten), gd["name"]),
			title="Không huỷ được")
	frappe.db.set_value(DT, ten, {"trang_thai": TT_HUY, "ly_do_huy": chuoi(ly_do_huy)[:300],
		"nguoi_huy": frappe.session.user})
	frappe.db.commit()
	return {"ok": 1}


@frappe.whitelist()
def chi_tiet(ten):
	_quyen_ban()
	r = frappe.get_all(DT, filters={"name": chuoi(ten)}, fields=O_DOC, limit_page_length=1)
	if not r:
		frappe.throw("Không có phiếu hoàn cọc %s." % ten)
	ra = _ban_ghi(r[0])
	ra["sao_ke"] = _sao_ke_cua(r[0])
	ra["so_anh"] = frappe.db.count("File", {"attached_to_doctype": DT, "attached_to_name": ra["name"]})
	ra["la_ke_toan"] = 1 if _la_ke_toan() else 0
	ra["tk_gd"] = _tk_gd_hien() if ra["la_ke_toan"] else None
	return ra


# ------------------------------------------------------ dò tiền ra, ghi sổ


def _tk_gd():
	"""Bank Account là TK cá nhân Giám đốc: ô Tài khoản ngân hàng cá nhân Giám đốc
	trong Cài đặt (không phải tài khoản công ty, còn dùng). Chưa khai thì rỗng: máy
	không tự ghi, kế toán đính ảnh ghi sổ (Codex #819 P1, P2 vòng 2: SePay buộc TK
	cá nhân trỏ sổ cái 141 nên không nhận theo sổ cái phải thu Giám đốc)."""
	from vagabond.lib import cfg

	ten = chuoi((cfg() or {}).get("tk_nh_ca_nhan_gd"))
	if not ten:
		return set()
	b = frappe.db.get_value("Bank Account", ten, ["is_company_account", "disabled"], as_dict=True)
	return {ten} if tk_gd_hop_le(b) else set()


def _gd_ung_vien(d, mot_phan=False):
	"""Dòng tiền ra đúng số tiền (`mot_phan`: cả lệnh nhỏ hơn) từ ngày gửi yêu cầu. Lọc mã phiếu bằng khop_mo_ta
	(bỏ dấu cách, gạch), không bằng LIKE chuỗi liền (Codex #819 P2)."""
	tu = frappe.utils.add_days(str(d.creation)[:10], -1)
	return frappe.get_all(
		BT, filters={"docstatus": ["<", 2], "date": [">=", tu],
			"withdrawal": ["between", [1, flt(d.so_tien)]] if mot_phan else flt(d.so_tien)},
		fields=["name", "withdrawal", "description", "bank_account", "date"],
		order_by="date asc, name asc", limit_page_length=0)


def _dong_giu(r):
	"""Tên các dòng sao kê một phiếu đang giữ: bộ đã nối, phiếu trước v1023 chỉ có gd_ra."""
	from vagabond.bo_sao_ke import doc_bo

	ds = [d["name"] for d in doc_bo(r.get("vgb_bo_sao_ke"))["dong"]]
	if chuoi(r.get("gd_ra")) and chuoi(r.get("gd_ra")) not in ds:
		ds.append(chuoi(r.get("gd_ra")))
	return ds


def gd_da_giu(tru=None):
	"""{dòng sao kê: phiếu hoàn cọc đang giữ}. MỘT nguồn cho phiếu khác và màn hoàn ứng."""
	ra = {}
	for r in frappe.get_all(DT, filters={"gd_ra": ["is", "set"], "trang_thai": ["!=", TT_HUY]},
			fields=["name", "gd_ra", "vgb_bo_sao_ke"], limit_page_length=0):
		if r.name == tru:
			continue
		for ma in _dong_giu(r):
			ra.setdefault(ma, r.name)
	return ra


def _gd_da_dung(ten):
	"""Dòng sao kê đã có phiếu hoàn cọc khác dùng."""
	return set(gd_da_giu(tru=ten))


def phieu_giu(gd):
	"""Phiếu hoàn cọc đang giữ dòng sao kê `gd`, rỗng là không. Người gọi đã khoá dòng sao kê."""
	from vagabond import bo_sao_ke_db as bs

	for b in bs._cac_bo(gd, khoa=True):
		dt, ten = b["chu"].split("/", 1) if "/" in b["chu"] else ("", b["chu"])
		if dt == DT:
			return ten
	return frappe.db.get_value(DT, {"gd_ra": gd, "trang_thai": ["!=", TT_HUY]}, "name") or ""


def _sao_ke_cua(r):
	"""Các dòng sao kê đã nối của phiếu, cho màn Phiếu hoàn cọc."""
	ds = _dong_giu(r)
	if not ds:
		return []
	return [{"name": g.name, "ngay": str(g.date or ""), "tien": tron(g.withdrawal),
		"mo_ta": g.description or "", "tham_chieu": g.reference_number or ""}
		for g in frappe.get_all(BT, filters={"name": ["in", ds]},
			fields=["name", "date", "withdrawal", "description", "reference_number"],
			order_by="date asc, name asc", limit_page_length=0)]


def _loi_sao_ke(d, g, tk_gd):
	"""Dòng sao kê có nối được vào phiếu không: đúng TK, đúng chiều, chưa chứng từ nào dùng."""
	from vagabond import doi_chieu_app, doi_soat_sepay

	loi = loi_dong_noi(g, d.so_tien, tk_gd) or doi_soat_sepay.ly_do_tai_khoan_sepay(g.get("bank_account"))
	if loi:
		return loi
	chu = doi_chieu_app._chu_khac(g, d, bo=True) or gd_da_giu(tru=d.name).get(g.name)
	return "Giao dịch đã được %s sử dụng." % chu if chu else ""


def _giu_sao_ke(d, dong, tk_gd):
	"""Khoá dòng sao kê rồi khoá phiếu, kiểm lại, giữ cả bộ cho phiếu. Trả trạng thái đọc sau khoá.

	Người gọi giữ khoá theo khách và commit sau khi ghi trạng thái."""
	from vagabond import bo_sao_ke_db as bs

	bo = bs.chon(d, dong, tron(d.so_tien), "ra", lambda g: _loi_sao_ke(d, g, tk_gd), ghi=True)
	loi = loi_phan_le(bo.flags.dong, {g.name: flt(g.withdrawal) for g in bo.flags.bo_sao_ke})
	if loi:
		frappe.throw(loi)
	return frappe.db.sql("select trang_thai from `tab%s` where name=%%s for update" % DT, d.name)[0][0]


def _ghi_so_sau_thay_tien(ten, cach):
	"""Ghi sổ sau khi đã đánh dấu tiền ra. Lỗi thì lưu cảnh báo, dấu tiền ra vẫn còn. Trả câu lỗi."""
	try:
		ghi_so_mot(ten, cach=cach)
		return ""
	except Exception as e:
		frappe.db.rollback()
		from vagabond.loi_csdl import chet_giao_dich

		if chet_giao_dich(e):
			raise
		loi = ("Đã thấy tiền ra nhưng máy chưa ghi sổ được: %s" % chuoi(getattr(e, "message", None) or e))[:500]
		frappe.db.set_value(DT, ten, "canh_bao", loi, update_modified=False)
		frappe.db.commit()
		return loi


def do_mot(ten, tk_gd=None):
	"""Dò tiền ra cho một phiếu Chờ chuyển. Thấy thì ghi sổ (chính sách anh duyệt 16/12).

	Đọc trạng thái, chọn dòng sao kê và đánh dấu Đã chuyển đều làm SAU khoá theo
	khách (chung khoá với tạo, ghi sổ) và khoá dòng phiếu: lịch quét và nút Dò lại
	chạy cùng lúc thì lượt sau thấy trạng thái mới, không kéo Đã ghi sổ về Đã
	chuyển rồi lập thêm bút toán (Codex #819 vòng 3 P1)."""
	khach = frappe.db.get_value(DT, ten, "khach")
	if not khach:
		return None
	khoa = KHOA + khach
	r = frappe.db.sql("select get_lock(%s, %s)", (khoa, 15))
	if not r or r[0][0] != 1:
		frappe.throw("Đang có thao tác hoàn cọc khác của khách này. Thử lại sau vài giây.")
	try:
		frappe.db.commit()
		frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT, ten)
		d = frappe.get_doc(DT, ten)
		if d.trang_thai != TT_CHO:
			return d.trang_thai
		da_dung = _gd_da_dung(ten)
		tk = _tk_gd() if tk_gd is None else tk_gd
		gd, canh_bao = chon_gd_ra(_gd_ung_vien(d), d.so_tien, d.name, tk, da_dung)
		if not gd:
			if chuoi(canh_bao) != chuoi(d.canh_bao):
				frappe.db.set_value(DT, ten, "canh_bao", canh_bao, update_modified=False)
				frappe.db.commit()
			return d.trang_thai
		# Nhả khoá dòng phiếu trước: thứ tự khoá chung là dòng sao kê rồi mới tới phiếu.
		frappe.db.commit()
		try:
			tt = _giu_sao_ke(d, [{"name": gd["name"], "phan_bo": tron(gd["withdrawal"])}], tk)
		except frappe.ValidationError as e:
			# Dòng đã nằm ở hồ sơ hoàn ứng hay chứng từ khác: ghi sổ nữa là hai lần cho một khoản.
			frappe.db.rollback()
			frappe.clear_last_message()
			canh_bao = ("Sao kê %s có tiền ra mang mã phiếu nhưng máy chưa nhận được: %s"
				% (gd["name"], chuoi(e)))[:500]
			if canh_bao != chuoi(d.canh_bao):
				frappe.db.set_value(DT, ten, "canh_bao", canh_bao, update_modified=False)
				frappe.db.commit()
			return d.trang_thai
		if tt != TT_CHO:
			frappe.db.rollback()
			return tt
		frappe.db.set_value(DT, ten, {"trang_thai": TT_DA_CHUYEN, "gd_ra": gd["name"],
			"ngay_thay_tien": now_datetime(), "canh_bao": ""})
		frappe.db.commit()
	finally:
		frappe.db.sql("select release_lock(%s)", (khoa,))
	_ghi_so_sau_thay_tien(ten, "Máy thấy tiền ra trên sao kê %s" % gd["name"])
	return frappe.db.get_value(DT, ten, "trang_thai")


def chua_noi(tk):
	"""Phiếu hoàn cọc còn hiệu lực mà chưa giữ lệnh nào, để nhắc ngay ở Sao kê quỹ tạm ứng.

	Chỉ nhắc ở TK cá nhân Giám đốc. Chưa khai TK đó ở Cài đặt thì nhắc ở mọi TK: chưa
	khai cũng là lúc chưa phiếu nào nối được. Tên khách chỉ trả cho kế toán, người nối."""
	gd = _tk_gd()
	if gd and tk not in gd:
		return {"so": 0, "phieu": []}
	ds = [{"name": r.name, "ten_khach": r.ten_khach or r.khach, "so_tien": tron(r.so_tien),
		"nhan_tt": NHAN_TT.get(r.trang_thai, r.trang_thai)}
		for r in frappe.get_all(DT, filters={"trang_thai": ["!=", TT_HUY], "gd_ra": ["is", "not set"]},
			fields=["name", "khach", "ten_khach", "so_tien", "trang_thai"],
			order_by="creation asc", limit_page_length=0)]
	return {"so": len(ds), "phieu": ds if _la_ke_toan() else []}


def noi_sau_ghi_so(ten, tk_gd):
	"""Phiếu đã ghi sổ bằng ảnh, sao kê về sau: các lệnh mang mã phiếu cộng đúng số hoàn thì
	máy tự giữ. Không lập bút toán. Trả True khi đã giữ."""
	khoa = _khoa_khach(ten)
	try:
		frappe.db.commit()
		d = frappe.get_doc(DT, ten)
		if d.trang_thai != TT_GHI_SO or _dong_giu(d):
			return False
		hop = [g for g in dong_mang_ma(_gd_ung_vien(d, mot_phan=True), d.so_tien, ten, _gd_da_dung(ten))
			if chuoi(g["bank_account"]) in set(tk_gd or ())]
		if not hop or sum(tron(g["withdrawal"]) for g in hop) != tron(d.so_tien):
			return False
		try:
			tt = _giu_sao_ke(d, [{"name": g["name"], "phan_bo": tron(g["withdrawal"])} for g in hop], tk_gd)
		except frappe.ValidationError:
			# Lệnh đã ở chứng từ khác: để kế toán xem, phiếu vẫn được nhắc là chưa nối.
			frappe.db.rollback()
			frappe.clear_last_message()
			return False
		if tt != TT_GHI_SO:
			frappe.db.rollback()
			return False
		frappe.db.set_value(DT, ten, {"gd_ra": hop[0]["name"], "ngay_thay_tien": now_datetime()})
		d.add_comment("Comment", "Máy nối sao kê %s, nội dung có mã phiếu." % ", ".join(g["name"] for g in hop))
		frappe.db.commit()
		return True
	finally:
		frappe.db.sql("select release_lock(%s)", (khoa,))


def quet():
	"""Nhịp mỗi giờ: dò tiền ra cho mọi phiếu Chờ chuyển, và nối sao kê về sau cho phiếu
	đã ghi sổ bằng ảnh (không giới hạn số phiếu)."""
	tk = _tk_gd()
	if tk:
		for r in frappe.get_all(DT, filters={"trang_thai": TT_GHI_SO, "gd_ra": ["is", "not set"]}, fields=["name"],
			order_by="creation asc", limit_page_length=0):
			try:
				noi_sau_ghi_so(r.name, tk)
			except Exception:
				frappe.db.rollback()
				frappe.log_error(frappe.get_traceback(), "hoan_coc: noi sau %s" % r.name)
	for r in frappe.get_all(DT, filters={"trang_thai": TT_CHO}, fields=["name"],
		order_by="creation asc", limit_page_length=0):
		try:
			do_mot(r.name, tk)
		except Exception:
			frappe.db.rollback()
			frappe.log_error(frappe.get_traceback(), "hoan_coc: quet %s" % r.name)


@frappe.whitelist()
def do_tien_ra(ten):
	"""Nút Dò lại sao kê trên phiếu."""
	_quyen_ban()
	return {"trang_thai": do_mot(chuoi(ten))}


def _chi_ke_toan():
	if not _la_ke_toan():
		frappe.throw("Chỉ kế toán nối sao kê cho phiếu hoàn cọc.")


def _tk_gd_bat_buoc():
	tk = _tk_gd()
	if not tk:
		frappe.throw("Chưa chọn Tài khoản ngân hàng cá nhân Giám đốc. Tải lại app, mở lại Phiếu hoàn cọc, bấm "
			"Nối sao kê rồi chọn tài khoản ngay tại đó.", title="Chưa nối được sao kê")
	return tk


# v1045 (kế toán báo 25/12/2026): ô này chỉ nằm ở Cài đặt lõi, màn chỉ quản trị mở được, nên kế
# toán bị chỉ tới chỗ không thấy. Cho kế toán chọn ngay trên phiếu, như ô phải thu Giám đốc (v615).
def tk_gd_chon_duoc(ds, chip):
	"""TK cá nhân, còn dùng, đã nối SePay (có trong `chip`), kèm nhãn ngân hàng và 4 số cuối. THUẦN."""
	nhan = {c["ma"]: c["nhan"] for c in chip or ()}
	return [{"ma": b["name"], "nhan": nhan[b["name"]], "ten": chuoi(b.get("account_name"))}
		for b in ds or () if tk_gd_hop_le(b) and b["name"] in nhan]


def _ds_tk_gd():
	from vagabond import doi_soat_sepay

	ds = frappe.get_all("Bank Account", filters={"is_company_account": 0, "disabled": 0},
		fields=["name", "account_name", "is_company_account", "disabled"], order_by="name asc", limit_page_length=0)
	return tk_gd_chon_duoc(ds, doi_soat_sepay.nhan_tai_khoan()[1])


def _tk_gd_hien():
	"""TK đang chọn, để phiếu ghi rõ tiền ra từ đâu; None là chưa chọn hoặc không còn dùng được."""
	dang = _tk_gd()
	return next((t for t in _ds_tk_gd() if t["ma"] in dang), None)


@frappe.whitelist()
def cac_tk_gd():
	"""Các TK cá nhân kế toán chọn được làm TK ngân hàng cá nhân Giám đốc. Chỉ đọc."""
	_chi_ke_toan()
	return _ds_tk_gd()


@frappe.whitelist(methods=["POST"])
def luu_tk_gd(tk=""):
	"""Kế toán chọn TK ngân hàng cá nhân Giám đốc ngay trên phiếu. Chỉ ghi đúng một ô Cài đặt."""
	_chi_ke_toan()
	chon = next((t for t in _ds_tk_gd() if t["ma"] == chuoi(tk)), None)
	if not chon:
		frappe.throw("Chỉ chọn được tài khoản cá nhân còn dùng và đã nối SePay.", title="Chưa lưu được tài khoản")
	doc = frappe.get_doc("Vagabond Settings")
	doc.set("tk_nh_ca_nhan_gd", chon["ma"])
	doc.flags.ignore_permissions = True
	doc.save()
	frappe.db.commit()
	return chon


@frappe.whitelist()
def ung_vien_sao_ke(ten, so_ngay=45, tu_khoa="", tai_khoan="", thu_tu="goi_y", bat_dau=0):
	"""Các dòng tiền ra của TK cá nhân Giám đốc để kế toán chọn cho phiếu. Chỉ đọc."""
	from vagabond import bo_sao_ke_db as bs, doi_soat_sepay as dss

	_chi_ke_toan()
	tk = _tk_gd_bat_buoc()
	d = frappe.get_doc(DT, chuoi(ten))
	ma_tk = next(iter(tk))
	kq = dss.danh_sach_chon(dss.RA, d.name, tron(d.so_tien), so_ngay, tu_khoa, ma_tk, thu_tu, bat_dau)
	for r in kq["rows"]:
		g = frappe.get_doc(BT, r["name"])
		r["con_lai"] = bs.con_lai(g, d)
		loi = _loi_sao_ke(d, g, tk)
		if not loi and flt(r["con_lai"]) < flt(g.withdrawal):
			loi = "Một phần giao dịch đã được chứng từ khác dùng."
		if loi:
			r.update(dung_duoc=0, vi_sao_khong=loi)
	kq["chon_bo"] = 1
	kq["tai_khoan_sepay"] = [x for x in kq["tai_khoan_sepay"] if x["ma"] == ma_tk]
	return kq


def _khoa_khach(ten):
	khach = frappe.db.get_value(DT, ten, "khach")
	if not khach:
		frappe.throw("Không có phiếu hoàn cọc %s." % ten)
	r = frappe.db.sql("select get_lock(%s, %s)", (KHOA + khach, 15))
	if not r or r[0][0] != 1:
		frappe.throw("Đang có thao tác hoàn cọc khác của khách này. Thử lại sau vài giây.")
	return KHOA + khach


@frappe.whitelist(methods=["POST"])
def noi_sao_ke(ten, dong):
	"""Kế toán chọn các lệnh chuyển trả trên sao kê cho phiếu.

	Phiếu chưa ghi sổ thì đây là thao tác duyệt của kế toán (thay ảnh chuyển
	khoản): ghi sổ luôn. Phiếu đã ghi sổ thì chỉ giữ dòng sao kê, không lập
	thêm bút toán nào."""
	from vagabond.bo_sao_ke import doc_bo

	_chi_ke_toan()
	ten = chuoi(ten)
	dong = doc_bo({"dong": frappe.parse_json(dong) if isinstance(dong, str) else dong, "chung_tu": []})["dong"]
	tk = _tk_gd_bat_buoc()
	khoa = _khoa_khach(ten)
	try:
		frappe.db.commit()
		d = frappe.get_doc(DT, ten)
		if d.trang_thai == TT_HUY:
			frappe.throw("Phiếu %s đã huỷ." % ten)
		tt, trung, cac = d.trang_thai, bool(_dong_giu(d)), ", ".join(x["name"] for x in dong)
		if trung:
			cu = doc_bo(d.get("vgb_bo_sao_ke"))["dong"]
			if sorted(cu, key=lambda x: x["name"]) != sorted(dong, key=lambda x: x["name"]):
				frappe.throw("Phiếu %s đã nối sao kê. Bấm Bỏ nối sao kê rồi chọn lại." % ten)
		else:
			tt = _giu_sao_ke(d, dong, tk)
			if tt == TT_HUY:
				frappe.throw("Phiếu %s vừa bị huỷ, không nối sao kê được." % ten)
			ghi = {"gd_ra": dong[0]["name"], "ngay_thay_tien": now_datetime(), "canh_bao": ""}
			if tt == TT_CHO:
				ghi["trang_thai"] = TT_DA_CHUYEN
			frappe.db.set_value(DT, ten, ghi)
			d.add_comment("Comment", "Nối sao kê %s. Người làm: %s." % (cac, frappe.session.user))
			frappe.db.commit()
	finally:
		frappe.db.sql("select release_lock(%s)", (khoa,))
	# Gửi lại sau khi lần trước ghi sổ hỏng thì ghi tiếp, `ghi_so_mot` tự bỏ qua nếu đã ghi (Codex #991).
	loi = ""
	if tt != TT_GHI_SO:
		loi = _ghi_so_sau_thay_tien(ten, "Kế toán %s nối sao kê %s" % (frappe.session.user, cac))
	return {"ok": 1, "trung": int(trung), "loi": loi, "trang_thai": frappe.db.get_value(DT, ten, "trang_thai")}


@frappe.whitelist(methods=["POST"])
def bo_noi_sao_ke(ten):
	"""Kế toán nối nhầm dòng: trả các dòng về sao kê. Không đụng bút toán đã ghi."""
	from vagabond import bo_sao_ke_db as bs

	_chi_ke_toan()
	ten = chuoi(ten)
	khoa = _khoa_khach(ten)
	try:
		frappe.db.commit()
		d = frappe.get_doc(DT, ten)
		cu = _dong_giu(d)
		if not cu:
			return {"ok": 1, "trung": 1}
		bs.luu(d, [])
		ghi = {"gd_ra": None, "ngay_thay_tien": None}
		if d.trang_thai == TT_DA_CHUYEN:
			ghi.update(trang_thai=TT_CHO, canh_bao="")
		frappe.db.set_value(DT, ten, ghi)
		d.add_comment("Comment", "Bỏ nối sao kê %s. Người làm: %s." % (", ".join(cu), frappe.session.user))
		frappe.db.commit()
	finally:
		frappe.db.sql("select release_lock(%s)", (khoa,))
	return {"ok": 1}


@frappe.whitelist()
def ghi_so(ten, anh=None):
	"""Kế toán ghi sổ khi tài khoản cá nhân chưa nối sao kê: đính ảnh chuyển khoản rồi bấm."""
	if not _la_ke_toan():
		frappe.throw("Chỉ kế toán ghi sổ hoàn cọc, sau khi thấy ảnh chuyển khoản từ TK cá nhân Giám đốc.")
	ten = chuoi(ten)
	tt = frappe.db.get_value(DT, ten, "trang_thai")
	if not tt:
		frappe.throw("Không có phiếu hoàn cọc %s." % ten)
	if tt == TT_GHI_SO:
		return {"ok": 1, "trung": 1}
	if tt == TT_HUY:
		frappe.throw("Phiếu %s đã huỷ." % ten)
	if isinstance(anh, str):
		anh = frappe.parse_json(anh or "[]") or []
	if tt == TT_CHO:
		t = _ttk()
		if t._so_anh(anh) <= 0 and not frappe.db.count("File", {"attached_to_doctype": DT, "attached_to_name": ten}):
			frappe.throw("Đính ảnh chuyển khoản từ TK cá nhân Giám đốc trước khi ghi sổ.", title="Thiếu ảnh")
		if anh and t._dinh_tep(DT, ten, anh) <= 0:
			frappe.throw("Không đính được ảnh. Chụp lại ảnh JPG hoặc PNG rồi bấm lại.", title="Thiếu ảnh")
	ghi_so_mot(ten, cach="Kế toán %s đính ảnh chuyển khoản và bấm ghi sổ" % frappe.session.user)
	return {"ok": 1}


def ghi_so_mot(ten, cach=""):
	"""Lập bút toán hoàn cọc rồi cấn vào dòng cọc. Một giao dịch, lỗi thì lùi cả."""
	d0 = frappe.db.get_value(DT, ten, ["khach"], as_dict=True)
	if not d0:
		frappe.throw("Không có phiếu hoàn cọc %s." % ten)
	khoa = KHOA + d0.khach
	r = frappe.db.sql("select get_lock(%s, %s)", (khoa, 15))
	if not r or r[0][0] != 1:
		frappe.throw("Đang có thao tác hoàn cọc khác của khách này. Thử lại sau vài giây.")
	try:
		frappe.db.commit()
		frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT, ten)
		d = frappe.get_doc(DT, ten)
		if d.trang_thai == TT_GHI_SO:
			return d.phieu_ghi_so
		if d.trang_thai not in TT_MO:
			frappe.throw("Phiếu %s đang ở trạng thái %s, không ghi sổ được." % (ten, NHAN_TT.get(d.trang_thai)))
		je = _lap_but_toan(d, cach)
		d.db_set({"trang_thai": TT_GHI_SO, "phieu_ghi_so": je, "ngay_ghi_so": now_datetime(),
			"nguoi_ghi_so": frappe.session.user, "cach_ghi_so": chuoi(cach)[:300], "canh_bao": ""})
		frappe.db.commit()
	finally:
		frappe.db.sql("select release_lock(%s)", (khoa,))
	_bao_sales(d.name, d.ten_khach or d.khach)
	_bao_ke_toan_xong(d)
	return je


def _lap_but_toan(d, cach):
	from vagabond.lib import cfg
	from vagabond.thu_tien import nang_quyen_lap_phieu

	t = _ttk()
	cty = d.cong_ty or t._cong_ty()
	tk_gd = chuoi((cfg() or {}).get("tk_gd_thu_ho"))
	if not tk_gd:
		frappe.throw("Chưa chọn Tài khoản phải thu Giám đốc thu hộ (màn Nạp tiền trả trước).")
	toi_da, _con, _s = _toi_da(d.khach, tru=d.name)
	if tron(d.so_tien) > tron(toi_da):
		frappe.throw("Phần cọc của khách chỉ còn hoàn được %s đ, phiếu ghi %s đ. Có đơn đã trừ vào cọc "
			"sau khi gửi yêu cầu. Kế toán xem lại sổ khách." % (vnd(toi_da), vnd(d.so_tien)))
	nguon = dong_coc(d.khach, cty)
	phan, thieu = t.phan_bo(d.so_tien, nguon)
	if thieu > 0:
		frappe.throw("Phần cọc chưa cấn của khách thiếu %s đ so với số hoàn." % vnd(thieu))
	theo_ten = {n["ten"]: n for n in nguon}
	theo_tk = {}
	for p in phan:
		tk = theo_ten[p["ten"]]["account"]
		theo_tk[tk] = theo_tk.get(tk, 0.0) + p["so"]
	with nang_quyen_lap_phieu():
		je = frappe.new_doc(JE)
		je.voucher_type = "Journal Entry"
		je.company = cty
		je.posting_date = nowdate()
		je.user_remark = ("Hoàn cọc %s cho khách %s, %s đ, chuyển trả từ TK cá nhân Giám đốc. %s"
			% (d.name, d.khach, vnd(d.so_tien), chuoi(cach)))[:1000]
		je.cheque_no = d.noi_dung_ck or noi_dung_ck(d.name)
		je.cheque_date = nowdate()
		for tk, so in theo_tk.items():
			je.append("accounts", {"account": tk, "party_type": "Customer", "party": d.khach,
				"debit_in_account_currency": so})
		je.append("accounts", {"account": tk_gd, "credit_in_account_currency": tron(d.so_tien)})
		je.flags.ignore_permissions = True
		je.insert(ignore_permissions=True)
		je.submit()
		_can_vao_coc(je.name, d.khach, phan, theo_ten)
	return je.name


def _can_vao_coc(je_hoan, khach, phan, theo_ten):
	"""Cấn bút toán hoàn vào dòng Có của phiếu nạp cọc, đúng đường lõi ERPNext."""
	from erpnext.accounts.utils import reconcile_against_document

	args = []
	for p in phan:
		n = theo_ten[p["ten"]]
		args.append(frappe._dict({
			"voucher_type": JE, "voucher_no": n["je"], "voucher_detail_no": n["ten"],
			"against_voucher_type": JE, "against_voucher": je_hoan,
			"account": n["account"], "party_type": "Customer", "party": khach,
			"is_advance": "Yes", "dr_or_cr": "credit_in_account_currency",
			"unreconciled_amount": flt(n["con"]), "unadjusted_amount": flt(n["con"]),
			"allocated_amount": flt(p["so"]), "difference_amount": 0, "exchange_rate": 1,
		}))
	reconcile_against_document(args)
