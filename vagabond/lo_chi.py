# -*- coding: utf-8 -*-
"""Lô chi nhà cung cấp trên MB: máy gom, kiểm, xuất tệp, đối chiếu (v780).

v816: lô nhận thêm hồ sơ chi từ TK công ty và hoàn ứng (anh Việt 14/12/2026);
mọi dòng của một lô phải chi từ cùng một tài khoản MB.

Vì sao có tệp này
-----------------
Mỗi đợt chi, kế toán mở từng hồ sơ APP, soát tài khoản nhận, số tiền, hoá đơn,
rồi gõ lại từng dòng vào tệp chuyển tiền theo lô của MB. Ngày 10/12/2026 có 28
hồ sơ một đợt. Anh Việt 10/12/2026: máy làm phần lớn việc đó, con người tham
gia ít nhất. Anh chốt chín quyết định cùng ngày (khảo sát giai đoạn 0):

1. Lô đầu chỉ công nợ nhà cung cấp (hồ sơ loại NCC).
2. THỨ TỰ LINH HOẠT: kế toán có thể chuyển tiền trước, giám đốc duyệt sau
   (anh bận thì duyệt sau, tiền vẫn phải đi kịp). Mọi lần duyệt gắn ĐÚNG MỘT
   BẢN của lô; sửa dữ liệu chi (người nhận, số tài khoản, ngân hàng, số tiền,
   nội dung, danh sách hồ sơ) là sang bản mới và phải duyệt lại.
3. UNC cả lô chỉ lưu nội bộ (để PR sau).
4. Máy đối chiếu sao kê; kế toán bấm "Ghi nhận các dòng đã khớp". KHÔNG mở
   rộng quyền tự ghi sổ (v727 giữ nguyên), không có đường ghi sổ mới.
5. Ngưỡng là Cài đặt: lệch phiếu nhập 2% tối đa 200.000 đ (số lượng và tiền
   tính riêng), tài khoản nhận mới khai hay sửa trong 30 ngày, khoản từ 100
   triệu luôn Cần xem.
7. Doctype nhẹ "Vagabond Lo Chi", mã LC-YYMMDD-NNN, không ghi sổ.

CỔNG KẾ TOÁN (H10.5): tệp này KHÔNG tạo bút toán nào. Nút "Ghi nhận các dòng
đã khớp" gọi đúng thân `ho_so_tt._ghi_nhan_da_tra` mà nút "Ghi nhận đã thanh
toán" của kế toán đang dùng, dưới vai kế toán, sau đúng các điều kiện chặt của
v727 (`tu_ghi_nhan_app._xet`: đã duyệt, có UNC, đúng một dòng sao kê mang mã
hồ sơ, đúng số tiền, đúng tài khoản nguồn). Thao tác duyệt là cú bấm của kế
toán trên lô.

Năm mức kết quả của một dòng, nặng nhất thắng:
  Bị chặn > Chưa kiểm > Cần xem > Đạt.
Cần xem thì kế toán chấp nhận kèm lý do, chấp nhận chỉ đúng cho bản đang xem.
Số dư khả dụng của tài khoản chi luôn "Chưa kiểm" ở mức lô: máy chỉ thấy số dư
SePay báo, không gồm hạn mức thấu chi.

Phần THUẦN đứng trước vạch, phần chạm hệ đứng sau.
"""

import hashlib
import json

DT = "Vagabond Lo Chi"
DT_DONG = "Vagabond Lo Chi Dong"
DT_HS = "Vagabond Ho So TT"

TT_NHAP = "Nhap"
TT_KT_DUYET = "Ke toan duyet"
TT_DA_XUAT = "Da xuat"
TT_XONG = "Xong"
TT_HUY = "Huy"
TT_SONG = (TT_NHAP, TT_KT_DUYET, TT_DA_XUAT)
NHAN_TT = {
	TT_NHAP: "Đang soát",
	TT_KT_DUYET: "Kế toán đã duyệt",
	TT_DA_XUAT: "Đã xuất tệp",
	TT_XONG: "Đã ghi nhận đủ",
	TT_HUY: "Đã huỷ",
}

DAT = "Dat"
XEM = "Can xem"
CHUA = "Chua kiem"
CHAN = "Bi chan"
MUC = {DAT: 0, XEM: 1, CHUA: 2, CHAN: 3}
NHAN_MUC = {DAT: "Đạt", XEM: "Cần xem", CHUA: "Chưa kiểm", CHAN: "Bị chặn"}

# Hồ sơ vào lô được: kế toán đã duyệt cấp một. Chờ giám đốc hay đã duyệt đều
# được, vì anh Việt giữ thứ tự linh hoạt (quyết định 2).
HS_CHO_GD = "Cho giam doc"
HS_DA_DUYET = "Da duyet"
HS_DA_TRA = "Da thanh toan"
HS_VAO_LO = (HS_CHO_GD, HS_DA_DUYET)
LOAI_NCC = "NCC"
# v816 (anh Việt 14/12/2026, chọn trên thẻ rồi nhắn thêm): lô nhận mọi loại
# hồ sơ chuyển khoản. Chi từ TK công ty trả thẳng nhà cung cấp như công nợ NCC.
# Hoàn ứng (có hay không hoá đơn) trả cho NGƯỜI ỨNG: người ứng cũng là một
# Supplier (ho_so_tt.tao_ho_so, tao_hoan_ung đặt nha_cung_cap = người ứng),
# nên tài khoản nhận soát với Bank Account của chính người ứng.
LOAI_TKCT = "TK cong ty"
LOAI_HU_HD = "Hoan ung HD"
LOAI_HU = "Hoan ung"
LOAI_VAO_LO = (LOAI_NCC, LOAI_TKCT, LOAI_HU_HD, LOAI_HU)
LOAI_HOAN_UNG = (LOAI_HU_HD, LOAI_HU)
# Hình thức chi mặc định của thân ghi nhận (ho_so_tt._ghi_nhan_da_tra, _dung_ke_hoach_chi).
PT_MAC_DINH = "Chuyển khoản"
NHAN_LOAI = {LOAI_NCC: "Công nợ nhà cung cấp", LOAI_TKCT: "Chi từ TK công ty",
	LOAI_HU_HD: "Hoàn ứng có HĐ", LOAI_HU: "Hoàn ứng không HĐ"}
# Nhóm cho chip lọc màn Lập lô chi (không đưa mã loại thô lên màn).
NHOM_LOAI = {LOAI_NCC: "ncc", LOAI_TKCT: "tkct", LOAI_HU_HD: "hu", LOAI_HU: "hu"}

# Cài đặt mặc định (quyết định 5). Ô trên Vagabond Settings bỏ trống thì dùng
# số này; người dùng điền 0 là giá trị đã chọn (đọc bằng "is None").
MAC_DINH = {
	"lo_chi_lech_pt": 2.0,
	"lo_chi_lech_tran": 200000.0,
	"lo_chi_tk_moi_ngay": 30,
	"lo_chi_nguong_xem": 100000000.0,
}
DUNG_SAI = 1.0
SO_NGAY_TRUNG = 30
# Mẫu tệp lô MB: dòng 1 tiêu đề, dòng 2 tên cột, dữ liệu từ ô A3 (ghi chép
# 17/08/2026; mẫu eMB_BulkPayment đang dùng chưa có trong repo, chờ chị Dung
# gửi lại để đối chiếu).
DONG_DAU = 3
CAU_SO_DU = ("Số dư khả dụng: chưa kiểm. Máy chỉ thấy số dư SePay báo, không gồm "
	"hạn mức thấu chi. Kế toán xem trên MB Biz trước khi duyệt OTP.")
# v848: câu đầu của lý do "tài khoản chưa khai". Màn dựa vào ĐÚNG chuỗi này để
# hiện nút "Khai tài khoản này cho ..." trên dòng (một nguồn, ca 848 chốt).
CAU_TK_CHUA_KHAI = "Số tài khoản trên hồ sơ không có trong danh sách tài khoản của "
CAU_MOT_LENH = ("MB chỉ nhận tệp lô từ 2 lệnh trở lên. Lô chỉ còn 1 dòng thì chuyển "
	"thẳng trên MB Biz, không cần tệp.")


# ================================================================== THUẦN


def tien_vn(v):
	return "{:,.0f}".format(float(v or 0)).replace(",", ".")


def gop_muc(ds):
	"""Mức nặng nhất của một danh sách (muc, cau). Rỗng là Đạt. THUẦN."""
	m = DAT
	for x, _c in ds or []:
		if MUC.get(x, 3) > MUC[m]:
			m = x
	return m


DUNG_SAI_SL = 1e-6


def lech_vuot(goc, thuc, pt, tran=None, dung_sai=DUNG_SAI / 2):
	"""Lệch giữa hai số có vượt ngưỡng không. THUẦN.

	Ngưỡng = pt% của số gốc, có trần `tran` (None là không trần). Gốc 0 thì
	lệch bất kỳ cũng là vượt. `dung_sai` là phần lệch coi như bằng nhau:
	tiền dùng nửa đồng, số lượng phải truyền DUNG_SAI_SL (số lượng lẻ như
	1 kg với 1,4 kg không được nuốt bởi dung sai tính bằng đồng)."""
	goc, thuc = float(goc or 0), float(thuc or 0)
	lech = abs(thuc - goc)
	if lech <= dung_sai:
		return False
	nguong = abs(goc) * float(pt or 0) / 100.0
	if tran is not None:
		nguong = min(nguong, float(tran))
	return lech > nguong


def kiem_nhap(dong_nhap, cd):
	"""Lệch hoá đơn với phiếu nhập, tính RIÊNG số lượng và tiền. THUẦN.

	dong_nhap: list dict {hoa_don, sl_hd, tien_hd, sl_nhap, tien_nhap, co_nhap}.
	Hoá đơn không qua phiếu nhập (dịch vụ) thì chỉ nhắc, không tính."""
	ra, nhac = [], []
	for d in dong_nhap or []:
		hd = d.get("hoa_don") or "?"
		if not d.get("co_nhap"):
			nhac.append("Hoá đơn %s không nối phiếu nhập (thường là dịch vụ), máy không so số lượng." % hd)
			continue
		if lech_vuot(d.get("sl_nhap"), d.get("sl_hd"), cd["lo_chi_lech_pt"], dung_sai=DUNG_SAI_SL):
			ra.append((XEM, "Hoá đơn %s lệch số lượng với phiếu nhập: nhập %s, hoá đơn %s." % (
				hd, _so(d.get("sl_nhap")), _so(d.get("sl_hd")))))
		if lech_vuot(d.get("tien_nhap"), d.get("tien_hd"), cd["lo_chi_lech_pt"], cd["lo_chi_lech_tran"]):
			ra.append((XEM, "Hoá đơn %s lệch tiền với phiếu nhập: nhập %s đ, hoá đơn %s đ." % (
				hd, tien_vn(d.get("tien_nhap")), tien_vn(d.get("tien_hd")))))
	return ra, nhac


def _so(v):
	f = float(v or 0)
	return ("%d" % f) if f == int(f) else ("%.3f" % f).rstrip("0").rstrip(".")


def kiem_tk(stk, ds_tk_ncc, ncc_khac, ngan_hang_chuan, hom_nay, cd, ai="nhà cung cấp"):
	"""Tài khoản nhận của một dòng. THUẦN.

	ds_tk_ncc: list dict {so (đã làm sạch), sua (date), nh (tên ngân hàng của
	Bank Account đó theo danh mục MB, rỗng là chưa ghi)} các Bank Account của
	chính nhà cung cấp. Số và ngân hàng phải khớp CÙNG một Bank Account. ncc_khac: list tên nhà cung cấp KHÁC khai cùng số.
	ngan_hang_chuan: tên ngân hàng đúng danh mục MB, rỗng là không khớp.
	ai: chữ gọi người nhận trong câu lý do ("người ứng" với hồ sơ hoàn ứng)."""
	ra = []
	if not stk:
		return [(CHAN, "Hồ sơ chưa có số tài khoản nhận.")]
	cua = [t for t in ds_tk_ncc or [] if t.get("so") == stk]
	if not cua:
		ra.append((CHAN, CAU_TK_CHUA_KHAI + "%s. Bấm \"+ Khai tài khoản này\" ngay dưới, hoặc sửa tài khoản trên hồ sơ." % ai))
	else:
		so_ngay = cd["lo_chi_tk_moi_ngay"]
		moi = [t for t in cua if t.get("sua") and (hom_nay - t["sua"]).days < int(so_ngay or 0)]
		if moi:
			ra.append((XEM, "Tài khoản nhận mới khai hay sửa ngày %s (dưới %s ngày). Gọi %s xác nhận trước khi chuyển." % (
				moi[0]["sua"].strftime("%d/%m/%Y"), so_ngay, ai)))
		if ngan_hang_chuan:
			co_nh = [t.get("nh") for t in cua if t.get("nh")]
			if not co_nh:
				ra.append((XEM, "Tài khoản đã khai cho %s chưa ghi ngân hàng, máy không đối chiếu được ngân hàng. "
					"Ghi ngân hàng cho tài khoản, hoặc gọi %s xác nhận." % (ai, ai)))
			elif ngan_hang_chuan not in co_nh:
				ra.append((CHAN, "Ngân hàng trên hồ sơ (%s) khác ngân hàng đã khai cho số tài khoản này (%s). Mở hồ sơ chọn lại ngân hàng." % (
					ngan_hang_chuan, ", ".join(sorted(set(co_nh))))))
	if ncc_khac:
		ra.append((CHAN, "Số tài khoản này cũng đang khai cho người nhận khác: %s. Kiểm lại trước khi chuyển." % ", ".join(sorted(ncc_khac))))
	if not ngan_hang_chuan:
		ra.append((CHAN, "Tên ngân hàng trên hồ sơ không khớp danh mục ngân hàng của MB. Mở hồ sơ chọn lại ngân hàng."))
	return ra


def nhac_chi_nhanh(goc, chuan, cach):
	"""Lưu ý khi máy tự quy tên ngân hàng có chi nhánh về danh mục MB. THUẦN.

	v848 (kế toán 16/12/2026): hồ sơ ghi "VCB TAN BINH-PGD BAU CAT" thì máy
	ghi tên đúng danh mục vào tệp, không bắt kế toán chép tay, nhưng nói rõ đã
	bỏ phần chi nhánh để người duyệt thấy."""
	if not chuan or cach != "bo chi nhanh":
		return []
	return ["Hồ sơ ghi ngân hàng \"%s\". Tệp MB ghi đúng tên danh mục \"%s\"; chuyển nhanh theo số tài khoản "
		"nên không cần chi nhánh." % (str(goc or "").strip(), chuan)]


def can_khai_tk(ly_do):
	"""Dòng có lý do "tài khoản chưa khai cho người nhận" không. THUẦN."""
	return any(m == CHAN and str(c or "").startswith(CAU_TK_CHUA_KHAI) for m, c in ly_do or [])


def la_mb(ten):
	"""Tên ngân hàng (hay tên Bank Account) có phải MB không. THUẦN.

	Nhận mã đứng trước " - " của danh mục ("MB - Ngân hàng TMCP Quân đội"),
	tên gõ tắt "MB Bank", hoặc chữ "Quân đội". Không nhận MBV, CIMB."""
	s = str(ten or "").strip()
	if not s:
		return False
	ma = s.split(" - ")[0].strip().upper().replace(" ", "")
	return ma in ("MB", "MBBANK") or "quân đội" in s.lower() or "quan doi" in s.lower()


def nguon_chung(ds_nguon):
	"""Tài khoản chi chung của lô: tài khoản nhiều dòng nhất, bằng nhau thì
	dòng đứng trước. Bỏ qua dòng chưa xác định nguồn. THUẦN.

	ds_nguon: list dict {tk, ten, mb} hoặc None, theo thứ tự dòng."""
	dem, dau = {}, []
	for n in ds_nguon or []:
		tk = (n or {}).get("tk")
		if not tk:
			continue
		if tk not in dem:
			dau.append(tk)
		dem[tk] = dem.get(tk, 0) + 1
	if not dau:
		return ""
	return max(dau, key=lambda t: (dem[t], -dau.index(t)))


def chon_bank_account(ds_ten, tk_chi):
	"""Bank Account duy nhất của một tài khoản sổ cái. THUẦN.

	Hồ sơ đã chọn tài khoản chi và nó nằm trong danh sách thì lấy nó; không thì
	chỉ kết luận khi sổ cái có đúng một Bank Account. Nhiều mà không chọn được
	là chuỗi rỗng (không đoán, Codex #776)."""
	ds = [t for t in ds_ten or [] if t]
	if tk_chi and tk_chi in ds:
		return tk_chi
	return ds[0] if len(ds) == 1 else ""


def kiem_nguon(x):
	"""Tài khoản chi của một dòng. THUẦN.

	Một tệp lô MB chỉ trừ tiền từ MỘT tài khoản MB. x: nguon ({tk, ten, mb}
	hoặc None là chưa xác định), loi_nguon, nguon_lo (tk chung của lô)."""
	n = x.get("nguon")
	if not n or not n.get("tk"):
		return [(CHUA, "Chưa xác định được tài khoản chi của hồ sơ%s." % (
			(": " + x["loi_nguon"]) if x.get("loi_nguon") else ""))]
	ra = []
	ten = n.get("ten") or n["tk"]
	if not n.get("mb"):
		ra.append((CHAN, "Hồ sơ chi từ tài khoản %s, không phải tài khoản MB. Tệp lô MB chỉ trừ tiền từ MB: "
			"chuyển trên ngân hàng đó và bỏ hồ sơ khỏi lô." % ten))
	lo = x.get("nguon_lo") or ""
	if lo and n["tk"] != lo:
		ra.append((CHAN, "Hồ sơ chi từ tài khoản %s, khác tài khoản chi chung của lô (%s). Một tệp lô MB chỉ trừ "
			"từ một tài khoản: bỏ hồ sơ khỏi lô và lập lô riêng." % (ten, x.get("ten_nguon_lo") or lo)))
	return ra


def kiem_dong(x, cd):
	"""Kiểm một hồ sơ trong lô. THUẦN. Trả {ket_qua, ly_do: [(muc, cau)], nhac}.

	ket_qua là mức cho việc CHUYỂN tiền (xuất tệp); ket_qua_duyet là mức cho việc
	giám đốc DUYỆT hồ sơ, không tính luật "tiền đã ra" (thứ tự linh hoạt).

	x là dict đã đọc sẵn từ hệ thống (xem `_doc_dong`):
	  trang_thai, loai, so_tien, phai_chuyen (None là chưa tính được),
	  hoa_don: [{ten, docstatus, con_no, so_tien}], khoan_khong_hd (số dòng
	  chưa có hoá đơn), nhap (cho kiem_nhap), stk, ds_tk_ncc, ncc_khac,
	  ngan_hang_chuan, da_chi (tổng tiền ra mang mã hồ sơ), so_gd_chi,
	  lo_khac (mã lô khác đang giữ), trung (list mã hồ sơ cùng NCC cùng số
	  tiền trong 30 ngày), nhac_mb (cắt chữ), ma_mat (nội dung mất mã),
	  co_email, hom_nay."""
	ly, nhac = [], []
	if x.get("loai") not in LOAI_VAO_LO:
		ly.append((CHAN, "Loại hồ sơ này không chuyển bằng lô chi."))
	tt = x.get("trang_thai")
	if tt == HS_DA_TRA:
		ly.append((CHAN, "Hồ sơ đã ghi nhận Đã thanh toán. Không chuyển lần hai."))
	elif tt not in HS_VAO_LO:
		ly.append((CHAN, "Hồ sơ chưa qua bước kế toán duyệt (đang %s)." % (tt or "?")))
	so_tien = float(x.get("so_tien") or 0)
	if so_tien <= 0:
		ly.append((CHAN, "Số tiền chuyển phải lớn hơn 0."))
	pc = x.get("phai_chuyen")
	if pc is None:
		ly.append((CHUA, x.get("loi_phai_chuyen") or "Chưa tính được số phải chuyển của hồ sơ."))
	elif abs(float(pc) - so_tien) > DUNG_SAI:
		ly.append((CHAN, "Số trên lô %s đ khác số hồ sơ còn phải chuyển %s đ. Bấm Kiểm lại." % (tien_vn(so_tien), tien_vn(pc))))
	if so_tien >= float(cd["lo_chi_nguong_xem"] or 0) > 0:
		ly.append((XEM, "Khoản từ %s đ trở lên luôn cần kế toán xem lại." % tien_vn(cd["lo_chi_nguong_xem"])))
	for hd in x.get("hoa_don") or []:
		if hd.get("docstatus") != 1:
			ly.append((CHAN, "Hoá đơn mua %s chưa ghi sổ hoặc đã huỷ." % hd.get("ten")))
		elif float(hd.get("so_tien") or 0) > float(hd.get("con_no") or 0) + DUNG_SAI:
			ly.append((CHAN, "Hồ sơ trả hoá đơn %s %s đ, vượt dư nợ còn %s đ." % (
				hd.get("ten"), tien_vn(hd.get("so_tien")), tien_vn(hd.get("con_no")))))
	if int(x.get("khoan_khong_hd") or 0):
		ly.append((XEM, "Có %d khoản chưa có hoá đơn mua (chi trước, hoá đơn về sau)." % int(x["khoan_khong_hd"])))
	nhac += list(x.get("nhac_nh") or [])
	if int(x.get("khoan_chung_tu") or 0):
		nhac.append("Có %d khoản chi không hoá đơn, kèm chứng từ." % int(x["khoan_chung_tu"]))
	if x.get("loai") == LOAI_TKCT and (x.get("nguon") or {}).get("tk"):
		nhac.append("Chi từ TK công ty: tài khoản chi %s." % (x["nguon"].get("ten") or x["nguon"]["tk"]))
	ly += kiem_nguon(x)
	a, b = kiem_nhap(x.get("nhap"), cd)
	ly += a
	nhac += b
	hu = x.get("loai") in LOAI_HOAN_UNG
	ly += kiem_tk(x.get("stk"), x.get("ds_tk_ncc"), x.get("ncc_khac"), x.get("ngan_hang_chuan"), x["hom_nay"], cd,
		ai="người ứng" if hu else "nhà cung cấp")
	da_chi = float(x.get("da_chi") or 0)
	# Tiền đã ra đủ: chặn CHUYỂN lần hai, nhưng không chặn DUYỆT (anh Việt giữ
	# thứ tự linh hoạt: kế toán chuyển trước, giám đốc duyệt sau; Codex #721).
	da_ra = []
	if int(x.get("so_gd_chi") or 0):
		if da_chi + DUNG_SAI >= float(pc if pc is not None else so_tien):
			da_ra = [(CHAN, "Sao kê đã có %s đ tiền ra mang mã hồ sơ này. Không chuyển lần hai." % tien_vn(da_chi))]
		else:
			ly.append((XEM, "Sao kê đã có %s đ tiền ra mang mã hồ sơ này (chưa đủ). Kiểm phần còn lại trước khi chuyển." % tien_vn(da_chi)))
	if x.get("lo_khac"):
		ly.append((CHAN, "Hồ sơ đang nằm trong lô %s. Bỏ khỏi lô đó trước." % x["lo_khac"]))
	if x.get("trung"):
		ly.append((XEM, "Cùng " + ("người ứng" if hu else "nhà cung cấp") + ", cùng số tiền trong %d ngày: %s. Kiểm có trả trùng không." % (SO_NGAY_TRUNG, ", ".join(x["trung"]))))
	if x.get("ma_mat"):
		ly.append((CHAN, "Nội dung chuyển khoản mất mã hồ sơ sau khi làm sạch, máy sẽ không đối chiếu được."))
	for c in x.get("nhac_mb") or []:
		ly.append((XEM, c + "."))
	if not x.get("co_email") and not hu:
		# Hoàn ứng cố ý không mang email nhà cung cấp (ho_so_tt.tao_ho_so).
		nhac.append("Nhà cung cấp chưa có email kế toán: thư báo đã thanh toán sẽ không tự gửi.")
	return {"ket_qua": gop_muc(ly + da_ra), "ket_qua_duyet": gop_muc(ly), "ly_do": ly + da_ra, "nhac": nhac}


def dau_van_tay(dong):
	"""Dấu của DỮ LIỆU CHI một bản lô. THUẦN.

	dong: list dict theo đúng thứ tự trên tệp, mỗi cái có ho_so, so_tk,
	ten_nhan, ngan_hang, so_tien, noi_dung (đã làm sạch như trên tệp). Đổi
	bất cứ ô nào, thêm bớt hay đảo thứ tự hồ sơ là ra dấu khác."""
	goc = [[str(d.get("ho_so") or ""), str(d.get("so_tk") or ""), str(d.get("ten_nhan") or ""),
		str(d.get("ngan_hang") or ""), int(round(float(d.get("so_tien") or 0))), str(d.get("noi_dung") or "")]
		for d in dong or []]
	return hashlib.sha256(json.dumps(goc, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()[:24]


def ban_moi(ban_cu, dau_cu, dau_moi):
	"""Số bản sau khi kiểm lại. THUẦN. Dấu đổi thì sang bản mới."""
	ban_cu = int(ban_cu or 0)
	if not dau_cu or ban_cu < 1:
		return 1
	return ban_cu if dau_cu == dau_moi else ban_cu + 1


def ly_do_chua_duyet(dong, ban):
	"""Vì sao kế toán chưa duyệt được bản này. Rỗng là được. THUẦN.

	dong: list dict {ho_so, ket_qua, chap_nhan_ban}."""
	if not dong:
		return ["Lô chưa có hồ sơ nào."]
	ra = []
	for d in dong:
		kq = d.get("ket_qua")
		if kq == CHAN:
			ra.append("%s đang Bị chặn." % d.get("ho_so"))
		elif kq == CHUA:
			ra.append("%s chưa kiểm xong." % d.get("ho_so"))
		elif kq == XEM and int(d.get("chap_nhan_ban") or 0) != int(ban or 0):
			ra.append("%s Cần xem, kế toán chưa chấp nhận ở bản %s." % (d.get("ho_so"), ban))
	return ra


def ma_lo(ngay, da_co):
	"""Mã LC-YYMMDD-NNN kế tiếp trong ngày. THUẦN. da_co: các mã đã có."""
	dau = "LC-%s-" % ngay.strftime("%y%m%d")
	so = [int(m[len(dau):]) for m in da_co or [] if str(m).startswith(dau) and str(m)[len(dau):].isdigit()]
	return "%s%03d" % (dau, (max(so) if so else 0) + 1)


def sau_chi(tt_ho_so, so_tien, da_chi, so_gd):
	"""Tình trạng sau chi của một dòng. THUẦN. Trả (khoá, câu).

	Khoá: ghi (đã ghi nhận), khop (đã thấy tiền ra đúng một dòng, đúng số,
	hồ sơ đã duyệt), cho_gd (tiền ra rồi, chờ giám đốc duyệt app), lech (cần
	đối chiếu tay), chua (chưa có bằng chứng tiền ra)."""
	if tt_ho_so == HS_DA_TRA:
		return "ghi", "Đã ghi nhận đã thanh toán"
	if not int(so_gd or 0):
		return "chua", "Chưa thấy tiền ra trên sao kê"
	if int(so_gd) == 1 and abs(float(da_chi or 0) - float(so_tien or 0)) <= DUNG_SAI:
		if tt_ho_so == HS_CHO_GD:
			return "cho_gd", "Tiền đã ra, chờ giám đốc duyệt hồ sơ"
		return "khop", "Đã thấy tiền ra đúng số, chờ kế toán ghi nhận"
	return "lech", "Cần đối chiếu: %d dòng sao kê, tổng %s đ" % (int(so_gd), tien_vn(da_chi))


def nhan_dong(ket_qua, kq_duyet, sau):
	"""Chữ trên chip kết quả của một dòng. THUẦN.

	Dòng chỉ Bị chặn vì tiền đã ra (đúng luồng chuyển trước) thì ghi "Tiền đã
	đi", không để đỏ "Bị chặn" làm kế toán tưởng có lỗi."""
	if ket_qua == CHAN and kq_duyet != CHAN and sau in ("khop", "cho_gd", "ghi"):
		return "Tiền đã đi"
	return NHAN_MUC.get(ket_qua, ket_qua)


NHAN_SAU_CHI = {
	"chua": "Chưa thấy tiền ra",
	"khop": "Đã khớp sao kê",
	"cho_gd": "Chờ giám đốc duyệt",
	"lech": "Cần đối chiếu",
	"ghi": "Đã ghi nhận",
}


# ---------------------------------------------------- v784 Gửi BGĐ, UNC (phần 2)
# Anh Việt duyệt ảnh 11/12/2026, chọn A cả hai: tin tổng chi đi thẳng nhóm Zalo
# Ban giám đốc qua kênh tin máy (vẫn có Chép tin); Thu mua bấm Chia sẻ UNC cho
# nhà cung cấp không có email. UNC cả lô chỉ lưu nội bộ (quyết định 3).

MA_TIN_BGD = "bgd_lo_chi"
NHOM_KHAC = "Khác"

UNC_GUI = "gui"
UNC_CHUA = "chua_unc"
UNC_CHO = "cho"
UNC_LOI = "loi"
UNC_CHIA_SE = "chia_se"
UNC_KHONG_EMAIL = "khong_email"
UNC_DANG = "dang"
NHAN_UNC = {
	UNC_GUI: "Đã gửi email",
	UNC_CHO: "Chờ ghi nhận, rồi tự gửi email",
	UNC_LOI: "Chưa gửi được email",
	UNC_DANG: "Thư đang chờ gửi",
	UNC_CHIA_SE: "Đã mở chia sẻ",
	UNC_KHONG_EMAIL: "Không có email",
	UNC_CHUA: "Chưa có UNC từng lệnh",
}


def nhom_tin_bgd(dong):
	"""Cộng tiền theo nhóm nhà cung cấp cho tin BGĐ. THUẦN.

	dong: list dict {nhom, so_tien}. Nhóm rỗng gom vào "Khác". Trả list
	(nhom, tong, so_lenh) xếp tiền giảm dần, "Khác" luôn đứng cuối."""
	gom = {}
	for d in dong or []:
		k = str(d.get("nhom") or "").strip() or NHOM_KHAC
		t, n = gom.get(k, (0.0, 0))
		gom[k] = (t + float(d.get("so_tien") or 0), n + 1)
	ra = sorted(((k, v[0], v[1]) for k, v in gom.items()), key=lambda x: (x[0] == NHOM_KHAC, -x[1], x[0]))
	return ra


def soan_tin_bgd(ma, ban, dong, so_chap_nhan=0, ban_cu=0):
	"""Tin tổng chi của một bản lô gửi Ban giám đốc. THUẦN.

	Bản đã từng gửi bản khác (ban_cu) thì dòng đầu ghi rõ bản mới thay bản cũ,
	để người đọc không cộng hai tin."""
	tong = sum(float(d.get("so_tien") or 0) for d in dong or [])
	dau = "Lô chi %s bản %s%s chờ duyệt lệnh trên MB: %s đ, %d lệnh" % (
		ma, ban, (" (thay bản %s)" % ban_cu) if int(ban_cu or 0) and int(ban_cu) != int(ban) else "",
		tien_vn(tong), len(dong or []))
	ra = [dau]
	for k, t, n in nhom_tin_bgd(dong):
		ra.append("- %s: %s (%d lệnh)" % (k, tien_vn(t), n))
	if int(so_chap_nhan or 0):
		ra.append("Kế toán đã chấp nhận %d lệnh Cần xem." % int(so_chap_nhan))
	ra.append("Xem lô: app Kế toán > Hồ sơ thanh toán > Lô chi MB.")
	return "\n".join(ra)


def ly_do_khong_gui_bgd(trang_thai, ban, ke_toan_ban, bgd_ban):
	"""Vì sao chưa gửi BGĐ được. Rỗng là gửi được. THUẦN.

	Mỗi bản chỉ gửi một lần; lô sang bản mới (sửa dữ liệu chi) thì gửi lại."""
	if trang_thai not in TT_SONG:
		return "Lô đã %s." % NHAN_TT.get(trang_thai, trang_thai).lower()
	if int(ke_toan_ban or 0) != int(ban or 0):
		return "Bản %s chưa được kế toán duyệt. Duyệt bản này trước rồi mới gửi Ban giám đốc." % ban
	if int(bgd_ban or 0) == int(ban or 0):
		return "Bản %s đã gửi Ban giám đốc. Lô sang bản mới thì mới gửi lại." % ban
	return ""


# Ô dòng lô do người bấm ghi, phải giữ qua mọi lần dựng lại dòng (Kiểm lại,
# Bỏ khỏi lô). Codex #727: dựng lại làm mất dấu Chia sẻ UNC.
GIU_DONG = ("chap_nhan_ban", "chap_nhan_boi", "chap_nhan_ly_do", "chia_se_luc", "chia_se_boi")


def giu_dau_dong(cu):
	"""Các ô người bấm đã ghi trên dòng cũ, để chép sang dòng dựng lại. THUẦN."""
	cu = cu or {}
	ra = {k: cu.get(k) for k in GIU_DONG}
	ra["chap_nhan_ban"] = int(ra.get("chap_nhan_ban") or 0)
	return ra


THU_GUI, THU_DANG, THU_LOI = "gui", "dang", "loi"


def tom_tat_thu(trang_thai_hang_doi, co_danh_dau):
	"""Thư UNC gửi nhà cung cấp đã tới đâu, theo Email Queue của đúng thư. THUẦN.

	Cờ email_da_gui bật ngay khi thư vào hàng đợi (delayed), chưa phải đã gửi
	(Codex #727). Có dòng hàng đợi thì tin hàng đợi: một dòng Sent là đã gửi,
	còn dòng chờ là đang gửi, còn lại (Error, Expired, Cancelled) là lỗi. Không
	còn dòng nào (hàng đợi cũ đã dọn) thì mới dựa vào cờ."""
	tt = [str(x or "") for x in (trang_thai_hang_doi or [])]
	if not tt:
		return THU_GUI if co_danh_dau else ""
	if any(x in ("Sent", "Partially Sent") for x in tt):
		return THU_GUI
	if any(x in ("Not Sent", "Sending") for x in tt):
		return THU_DANG
	return THU_LOI


def trang_thai_unc(co_unc, co_email, thu, tt_ho_so, chia_se=False):
	"""Tình trạng gửi UNC cho nhà cung cấp của một dòng. THUẦN. Trả khoá.

	thu là kết quả tom_tat_thu. Thư có email đã tự gửi từ 28/08
	(ho_so_tt.gui_email_ncc) khi hồ sơ Đã thanh toán, có UNC, có email. Nhà
	không có email, hay thư lỗi, thì Thu mua bấm Chia sẻ UNC."""
	if thu == THU_GUI:
		return UNC_GUI
	if not co_unc:
		return UNC_CHUA
	if chia_se:
		return UNC_CHIA_SE
	if thu == THU_DANG:
		return UNC_DANG
	if thu == THU_LOI:
		return UNC_LOI
	if co_email:
		return UNC_LOI if tt_ho_so == HS_DA_TRA else UNC_CHO
	return UNC_KHONG_EMAIL


def an_toan_o(v):
	"""Chặn công thức khi mở tệp bằng Excel: bỏ = + - @ ở đầu chuỗi. THUẦN."""
	if not isinstance(v, str):
		return v
	s = v
	while s and s[0] in "=+-@\t\r":
		s = s[1:]
	return s


def bang_tep(dong):
	"""Các dòng dữ liệu của tệp lô MB, đúng thứ tự cột COT_MB. THUẦN."""
	return [[i, an_toan_o(d["so_tk"]), an_toan_o(d["ten_nhan"]), an_toan_o(d["ngan_hang"]),
		int(round(float(d["so_tien"]))), an_toan_o(d["noi_dung"])] for i, d in enumerate(dong, 1)]


def doc_lai_tep(noi_dung, so_dong, tong, ds_ma):
	"""Mở lại tệp vừa dựng, đếm dòng, cộng tiền, dò mã từng dòng. THUẦN.

	Trả danh sách lỗi; rỗng là khớp."""
	import io

	from openpyxl import load_workbook

	from vagabond.khop_sao_ke import co_ma

	wb = load_workbook(io.BytesIO(noi_dung), read_only=True)
	ws = wb.worksheets[0]
	hang = [r for r in ws.iter_rows(min_row=DONG_DAU, values_only=True) if r and any(c not in (None, "") for c in r)]
	loi = []
	if len(hang) != so_dong:
		loi.append("Tệp có %d dòng, lô có %d dòng." % (len(hang), so_dong))
	t = sum(int(r[4] or 0) for r in hang)
	if t != int(round(float(tong))):
		loi.append("Tổng trên tệp %s đ khác tổng lô %s đ." % (tien_vn(t), tien_vn(tong)))
	for r, ma in zip(hang, ds_ma):
		if not co_ma(str(r[5] or ""), ma):
			loi.append("Dòng %s trên tệp không mang mã %s." % (r[0], ma))
		if not str(r[1] or "").strip():
			loi.append("Dòng %s trên tệp thiếu số tài khoản." % r[0])
	return loi


def dung_tep(ma, ban, dong):
	"""Dựng tệp XLSX lô MB. THUẦN (chỉ openpyxl). Trả bytes."""
	import io

	from openpyxl import Workbook

	from vagabond.ngan_hang import COT_MB

	wb = Workbook()
	ws = wb.active
	ws.title = "Lo chi"
	ws.cell(row=1, column=1, value="Lo chi %s ban %s" % (ma, ban))
	for j, c in enumerate(COT_MB, 1):
		ws.cell(row=2, column=j, value=c)
	for i, r in enumerate(bang_tep(dong)):
		for j, v in enumerate(r, 1):
			o = ws.cell(row=DONG_DAU + i, column=j, value=v)
			if j == 2:
				o.number_format = "@"
	bo = io.BytesIO()
	wb.save(bo)
	return bo.getvalue()


# ================================================================== CHẠM HỆ

import frappe  # noqa: E402
from frappe.utils import cint, flt, getdate, now_datetime, nowdate  # noqa: E402


def _hs():
	from vagabond import ho_so_tt
	return ho_so_tt


def _vai():
	return set(frappe.get_roles(frappe.session.user))


def _chan(nhom, viec):
	if not (set(nhom) & _vai()):
		frappe.throw("Tài khoản của bạn không có quyền %s." % viec, frappe.PermissionError)


def _khoa_chung():
	"""Khoá tên chung khi thêm hồ sơ vào lô: một hồ sơ không lọt vào hai lô."""
	r = frappe.db.sql("select get_lock(%s, 20)", ("vgb_lo_chi_gom",))
	if not (r and r[0] and cint(r[0][0]) == 1):
		frappe.throw("Một lượt khác đang gom lô. Chờ vài giây rồi bấm lại.")


def _nha_khoa_chung():
	try:
		frappe.db.sql("select release_lock(%s)", ("vgb_lo_chi_gom",))
	except Exception:
		pass


def cai_dat():
	"""Ngưỡng lô chi từ Vagabond Settings. Ô trống là mặc định; 0 là 0."""
	ra = dict(MAC_DINH)
	try:
		hang = frappe.db.sql(
			"select field, value from `tabSingles` where doctype='Vagabond Settings' and field in %s",
			(tuple(MAC_DINH),),
		)
	except Exception:
		hang = []
	for f, v in hang or []:
		if v is None or str(v).strip() == "":
			continue
		try:
			ra[f] = int(float(v)) if f == "lo_chi_tk_moi_ngay" else float(v)
		except (TypeError, ValueError):
			continue
	return ra


def _lo_khac(ten_hs, tru_ma=""):
	"""Lô còn sống khác đang giữ hồ sơ này."""
	r = frappe.db.sql(
		"""select l.name from `tabVagabond Lo Chi Dong` d
		join `tabVagabond Lo Chi` l on l.name = d.parent
		where d.ho_so = %s and l.trang_thai in %s and l.name != %s limit 1""",
		(ten_hs, TT_SONG, tru_ma or ""),
	)
	return r[0][0] if r else ""


def _tk_ncc(ncc, danh_muc=None):
	"""Bank Account của nhà cung cấp: số, ngày sửa, ngân hàng quy về danh mục MB."""
	from vagabond import ngan_hang as nh

	ra = []
	for b in frappe.get_all("Bank Account", filters={"party_type": "Supplier", "party": ncc},
			fields=["name", "bank_account_no", "iban", "bank", "modified", "creation"], limit_page_length=0):
		so = nh.sach_so_tk(b.get("bank_account_no") or b.get("iban") or "")
		if so:
			ten = ""
			if b.get("bank"):
				if danh_muc is None:
					danh_muc = nh.doc_danh_muc()
				ten = nh.khop_ten(b.get("bank"), danh_muc).get("ten") or ""
			ra.append({"so": so, "sua": getdate(b.get("modified") or b.get("creation")), "nh": ten})
	return ra


def _ncc_khac(stk, ncc):
	from vagabond.ngan_hang import sach_so_tk

	if not stk:
		return []
	hang = frappe.get_all("Bank Account", filters={"party_type": "Supplier", "party": ["!=", ncc]},
		fields=["party", "bank_account_no", "iban"], limit_page_length=0)
	return sorted({h.party for h in hang if sach_so_tk(h.get("bank_account_no") or h.get("iban") or "") == stk})


def _nhap_cua(ds_hd):
	"""Số lượng, tiền của hoá đơn so với phiếu nhập đã nối, theo từng hoá đơn."""
	ra = []
	for hd in ds_hd:
		dong = frappe.get_all("Purchase Invoice Item", filters={"parent": hd},
			fields=["qty", "amount", "purchase_receipt", "pr_detail"], limit_page_length=0)
		noi = [d for d in dong if d.get("pr_detail")]
		if not noi:
			ra.append({"hoa_don": hd, "co_nhap": 0})
			continue
		pr = frappe.get_all("Purchase Receipt Item", filters={"name": ["in", [d.pr_detail for d in noi]]},
			fields=["qty", "amount"], limit_page_length=0)
		ra.append({
			"hoa_don": hd, "co_nhap": 1,
			"sl_hd": sum(flt(d.qty) for d in noi), "tien_hd": sum(flt(d.amount) for d in noi),
			"sl_nhap": sum(flt(d.qty) for d in pr), "tien_nhap": sum(flt(d.amount) for d in pr),
		})
	return ra


def _trung(doc, so_tien):
	hang = frappe.get_all(DT_HS, filters={
		"nha_cung_cap": doc.nha_cung_cap, "name": ["!=", doc.name],
		"trang_thai": ["not in", ["Huy", "Tu choi"]],
		"ngay": [">=", frappe.utils.add_days(nowdate(), -SO_NGAY_TRUNG)],
	}, fields=["name", "con_lai", "tong_tien"], limit_page_length=0)
	return sorted(h.name for h in hang if abs(flt(h.con_lai if h.con_lai is not None else h.tong_tien) - flt(so_tien)) <= DUNG_SAI)


def _dong_tep(doc):
	"""Một dòng tệp MB của hồ sơ: dữ liệu đã làm sạch đúng như sẽ lên tệp."""
	from vagabond import ngan_hang as nh

	hs = _hs()
	try:
		so = hs._so_phai_chuyen(doc, hs._do_chinh_xac())
		phai, loi = so["con"], ""
	except Exception as e:
		phai, loi = None, str(e)[:200]
	so_tien = phai if phai is not None else flt(doc.con_lai if doc.con_lai is not None else doc.tong_tien)
	kq = nh.khop_ten(doc.ngan_hang_nhan, nh.doc_danh_muc()) if doc.ngan_hang_nhan else {}
	chuan = kq.get("ten") or ""
	r, nhac = nh.dong_mb(1, doc.stk_nhan, doc.ten_nhan or doc.ten_ncc, chuan or doc.ngan_hang_nhan, so_tien, hs._noi_dung_ck(doc))
	return {
		"ho_so": doc.name, "so_tk": r[1], "ten_nhan": r[2], "ngan_hang": r[3], "so_tien": r[4], "noi_dung": r[5],
		"chuan": chuan, "nhac": [c for c in nhac if "cắt" in c], "phai": phai, "loi_phai": loi,
		"nhac_nh": nhac_chi_nhanh(doc.ngan_hang_nhan, chuan, kq.get("cach")),
	}


def _nguon_cua(doc):
	"""Bank Account chi tiền của hồ sơ. Trả ({tk, ten, mb, so_cai}, "") hoặc
	(None, lý do). `tk` là TÊN BANK ACCOUNT: hai Bank Account cùng trỏ một tài
	khoản sổ cái vẫn là hai tài khoản chi khác nhau (Codex #776).

	Sổ cái lấy qua `doi_chieu_app._nguon`, một nguồn với Dò SePay. Hồ sơ hoàn
	ứng không hoá đơn còn chờ giám đốc chưa có hoá đơn (hoá đơn sinh lúc giám
	đốc duyệt) nên chưa dựng được kế hoạch chi: khi đó lấy đúng tài khoản mà
	thân ghi nhận sẽ dùng, `tra_tien_app.tk_tien_chi` (Codex #776).
	Lỗi đọc nguồn không bật hộp thông báo trên màn lô."""
	from vagabond import doi_chieu_app
	from vagabond import tra_tien_app

	so_tb = len(getattr(frappe.local, "message_log", None) or [])
	try:
		cty, so_cai, _con = doi_chieu_app._nguon(doc)
	except frappe.ValidationError as e:
		if getattr(frappe.local, "message_log", None):
			del frappe.local.message_log[so_tb:]
		chua_hd = not any(d.get("hoa_don") for d in doc.get("dong") or [])
		if not ((doc.get("loai") or "") == LOAI_HU and doc.get("trang_thai") == HS_CHO_GD and chua_hd):
			return None, str(e)[:200]
		cty = _hs()._cong_ty_chung_tu()
		# Codex #776 vòng 2: hồ sơ tao_hoan_ung chưa có hình thức; thân ghi nhận
		# (_ghi_nhan_da_tra, _dung_ke_hoach_chi) mặc định "Chuyển khoản", không phải None.
		pt = doc.get("phuong_thuc") or PT_MAC_DINH
		so_cai, _ba = tra_tien_app.tk_tien_chi(cty, pt, doc.get("tk_chi"))
		if not so_cai:
			return None, str(e)[:200]
	bas = frappe.get_all("Bank Account", filters={"company": cty, "account": so_cai, "disabled": 0},
		fields=["name", "bank"], limit_page_length=0)
	ten = chon_bank_account([b.name for b in bas], doc.get("tk_chi"))
	if not ten:
		if not bas:
			return None, "tài khoản %s không gắn Bank Account nào (không phải tài khoản ngân hàng)" % so_cai
		return None, ("tài khoản sổ cái %s có %d Bank Account, hồ sơ chưa chọn tài khoản chi. "
			"Mở hồ sơ chọn tài khoản chi" % (so_cai, len(bas)))
	b = next(x for x in bas if x.name == ten)
	return {"tk": ten, "ten": ten, "mb": la_mb(b.bank) or la_mb(b.name), "so_cai": so_cai}, ""


def _doc_dong(doc, tep, tru_ma, sepay, nguon=None, loi_nguon="", nguon_lo="", ten_nguon_lo=""):
	from vagabond.khop_sao_ke import co_ma

	ds_hd, khong_hd, chung_tu = {}, 0, 0
	tay = (doc.loai or LOAI_NCC) in (LOAI_TKCT,) + LOAI_HOAN_UNG
	for d in doc.get("dong") or []:
		if d.get("hoa_don"):
			ds_hd[d.hoa_don] = ds_hd.get(d.hoa_don, 0) + flt(d.so_tien)
		elif tay and not cint(d.get("cho_hoa_don")):
			# Chi từ TK công ty, hoàn ứng gõ tay không hoá đơn: chứng từ là căn
			# cứ, không phải "chi trước, hoá đơn về sau".
			chung_tu += 1
		else:
			khong_hd += 1
	hoa_don = []
	for ten, so in ds_hd.items():
		v = frappe.db.get_value("Purchase Invoice", ten, ["docstatus", "outstanding_amount"], as_dict=True) or {}
		hoa_don.append({"ten": ten, "docstatus": cint(v.get("docstatus")) if v else None,
			"con_no": flt(v.get("outstanding_amount")) if v else 0, "so_tien": so})
	sp = sepay.get(doc.name) or {}
	return {
		"trang_thai": doc.trang_thai, "loai": doc.loai or LOAI_NCC, "so_tien": tep["so_tien"],
		"phai_chuyen": tep["phai"], "loi_phai_chuyen": tep["loi_phai"],
		"hoa_don": hoa_don, "khoan_khong_hd": khong_hd, "khoan_chung_tu": chung_tu, "nhap": _nhap_cua(list(ds_hd)),
		"nguon": nguon, "loi_nguon": loi_nguon, "nguon_lo": nguon_lo, "ten_nguon_lo": ten_nguon_lo,
		"stk": tep["so_tk"], "ds_tk_ncc": _tk_ncc(doc.nha_cung_cap), "ncc_khac": _ncc_khac(tep["so_tk"], doc.nha_cung_cap),
		"ngan_hang_chuan": tep["chuan"], "nhac_nh": tep.get("nhac_nh") or [], "da_chi": sp.get("chi"), "so_gd_chi": sp.get("so_gd"),
		"lo_khac": _lo_khac(doc.name, tru_ma), "trung": _trung(doc, tep["so_tien"]),
		"nhac_mb": tep["nhac"], "ma_mat": not co_ma(tep["noi_dung"], doc.name),
		"co_email": bool((doc.get("email_ncc") or "").strip()), "hom_nay": getdate(nowdate()),
	}


def _kiem_lai(lo):
	"""Đọc lại từng hồ sơ, dựng dòng tệp, kiểm, đặt bản. Không lưu."""
	hs = _hs()
	cd = cai_dat()
	ds = [d.ho_so for d in lo.dong]
	sepay = hs._sepay_theo_ma_app(ds)
	tep_cu = {d.ho_so: d for d in lo.dong}
	doc_tep = []
	for ten in ds:
		doc = frappe.get_doc(DT_HS, ten)
		nguon, loi = _nguon_cua(doc)
		doc_tep.append((ten, doc, _dong_tep(doc), nguon, loi))
	# Một tệp lô MB trừ từ một tài khoản: chọn tài khoản chung trước, rồi mới
	# kiểm từng dòng (v809).
	chung = nguon_chung([n for _t, _d, _p, n, _l in doc_tep])
	ten_chung = next((n.get("ten") for _t, _d, _p, n, _l in doc_tep if n and n.get("tk") == chung), chung)
	moi = []
	for ten, doc, tep, nguon, loi in doc_tep:
		kq = kiem_dong(_doc_dong(doc, tep, lo.name, sepay, nguon, loi, chung, ten_chung), cd)
		cu = tep_cu[ten]
		moi.append(dict(tep, nha_cung_cap=doc.nha_cung_cap, ten_ncc=doc.ten_ncc, ket_qua=kq["ket_qua"],
			ly_do=json.dumps({"ly_do": kq["ly_do"], "nhac": kq["nhac"], "kq_duyet": kq["ket_qua_duyet"]}, ensure_ascii=False),
			giu=giu_dau_dong(cu)))
	dau = dau_van_tay(moi)
	lo.ban = ban_moi(lo.ban, lo.dau_van_tay, dau)
	lo.dau_van_tay = dau
	lo.set("dong", [])
	for m in moi:
		lo.append("dong", dict({
			"ho_so": m["ho_so"], "nha_cung_cap": m["nha_cung_cap"], "ten_ncc": m["ten_ncc"],
			"ten_nhan": m["ten_nhan"], "stk_nhan": m["so_tk"], "ngan_hang_nhan": m["ngan_hang"],
			"so_tien": m["so_tien"], "noi_dung": m["noi_dung"], "ket_qua": m["ket_qua"], "ly_do": m["ly_do"],
		}, **m["giu"]))
	lo.tong = sum(flt(m["so_tien"]) for m in moi)
	lo.so_dong = len(moi)
	return lo


def _luu(lo):
	lo.flags.vgb_lo_chi = True
	lo.flags.ignore_permissions = True
	if lo.is_new():
		lo.insert(ignore_permissions=True)
	else:
		lo.save(ignore_permissions=True)
	return lo


def _mo(ma):
	"""Khoá lô TRƯỚC khi đọc (H8 loại 1)."""
	if not frappe.db.exists(DT, ma):
		frappe.throw("Không tìm thấy lô %s." % ma)
	return frappe.get_doc(DT, ma, for_update=True)


def _dong_cho_tep(lo):
	return [{"ho_so": d.ho_so, "so_tk": d.stk_nhan, "ten_nhan": d.ten_nhan, "ngan_hang": d.ngan_hang_nhan,
		"so_tien": d.so_tien, "noi_dung": d.noi_dung} for d in lo.dong]


def _vet(lo, cau):
	try:
		lo.add_comment("Info", cau)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "lo_chi: ghi vet")


def _kiem_ban(lo, ban):
	"""Kiểm lại dưới khoá; bản người bấm đã xem phải là bản hiện tại."""
	_kiem_lai(lo)
	_luu(lo)
	if cint(ban) != cint(lo.ban):
		frappe.db.commit()
		frappe.throw("Dữ liệu chi vừa đổi, lô đã sang bản %s. Xem lại bản mới rồi bấm lại." % lo.ban,
			title="Lô đã sang bản mới")


# ------------------------------------------------------------------ cửa màn


def _cho_man(lo):
	hs = _hs()
	tt_hs = {}
	ds = [d.ho_so for d in lo.dong]
	if ds:
		for r in frappe.get_all(DT_HS, filters={"name": ["in", ds]},
				fields=["name", "trang_thai", "email_ncc", "nha_cung_cap", "email_da_gui", "email_gui_luc"], limit_page_length=0):
			tt_hs[r.name] = r
	sp = hs._sepay_theo_ma_app(ds) if ds else {}
	unc = _unc_tung_dong(lo, tt_hs)
	dong = []
	for d in lo.dong:
		try:
			ct = json.loads(d.ly_do or "{}")
		except Exception:
			ct = {}
		h = tt_hs.get(d.ho_so) or {}
		k, cau = sau_chi(h.get("trang_thai"), d.so_tien, (sp.get(d.ho_so) or {}).get("chi"), (sp.get(d.ho_so) or {}).get("so_gd"))
		dong.append(dict({
			"idx": d.idx, "ho_so": d.ho_so, "ncc": d.nha_cung_cap, "ten_ncc": d.ten_ncc, "ten_nhan": d.ten_nhan,
			"stk4": (d.stk_nhan or "")[-4:], "ngan_hang": d.ngan_hang_nhan, "so_tien": flt(d.so_tien), "noi_dung": d.noi_dung,
			"ket_qua": d.ket_qua, "nhan_kq": nhan_dong(d.ket_qua, muc_duyet(d.ly_do, d.ket_qua), k),
			"ly_do": [{"muc": m, "nhan": NHAN_MUC.get(m, m), "cau": c} for m, c in ct.get("ly_do") or []],
			"khai_tk": can_khai_tk(ct.get("ly_do")),
			"nhac": ct.get("nhac") or [],
			"chap_nhan": cint(d.chap_nhan_ban) == cint(lo.ban) and d.ket_qua == XEM,
			"chap_nhan_ly_do": d.chap_nhan_ly_do or "",
			"tt_hs": h.get("trang_thai") or "", "nhan_hs": hs.NHAN.get(h.get("trang_thai"), h.get("trang_thai") or ""),
			"sau_chi": k, "nhan_sau_chi": NHAN_SAU_CHI[k], "cau_sau_chi": cau,
		}, **unc.get(d.ho_so, {})))
	v = _vai()
	ly = ly_do_chua_duyet([{"ho_so": d["ho_so"], "ket_qua": d["ket_qua"], "chap_nhan_ban": lo.ban if d["chap_nhan"] else 0} for d in dong], lo.ban)
	return {
		"ma": lo.name, "ban": cint(lo.ban), "trang_thai": lo.trang_thai, "nhan_tt": NHAN_TT.get(lo.trang_thai, lo.trang_thai),
		"tong": flt(lo.tong), "so_dong": cint(lo.so_dong), "nguoi_lap": lo.nguoi_lap,
		"ke_toan_ban": cint(lo.ke_toan_ban), "ke_toan_boi": lo.ke_toan_boi or "", "ke_toan_luc": str(lo.ke_toan_luc or ""),
		"gd_ban": cint(lo.gd_ban), "gd_boi": lo.gd_boi or "", "gd_luc": str(lo.gd_luc or ""),
		"xuat_ban": cint(lo.xuat_ban), "xuat_luc": str(lo.xuat_luc or ""), "ten_tep": lo.ten_tep or "",
		"tep_cu": bool(cint(lo.xuat_ban) and cint(lo.xuat_ban) != cint(lo.ban)),
		"chua_duyet": ly, "so_du": CAU_SO_DU, "mot_lenh": CAU_MOT_LENH if len(dong) == 1 else "",
		"dong": dong,
		"bgd_ban": cint(lo.get("bgd_ban")), "bgd_luc": str(lo.get("bgd_luc") or ""),
		"bgd_ly_do": ly_do_khong_gui_bgd(lo.trang_thai, lo.ban, lo.ke_toan_ban, lo.get("bgd_ban")),
		"unc_lo": _unc_lo_cho_man(lo, v, hs),
		"quyen": _quyen(v, hs),
	}


def _quyen(v, hs):
	"""lap: Thu mua xem lô để chia sẻ UNC (anh Việt chọn A 11/12/2026), không bấm nút kế toán."""
	return {"fin": bool(hs.VAI_FIN & v), "gd": bool(hs.VAI_GD & v), "lap": bool(hs.VAI_LAP & v)}


def _unc_lo_cho_man(lo, v, hs):
	"""UNC cả lô chỉ cho kế toán, giám đốc xem (có tiền của mọi nhà khác)."""
	if not ((hs.VAI_FIN | hs.VAI_GD) & v) or not lo.get("unc_lo_tep"):
		return {}
	f = frappe.db.get_value("File", lo.unc_lo_tep, ["file_name", "file_url"], as_dict=True) or {}
	if not f:
		return {}
	return {"ten": f.get("file_name") or lo.unc_lo_tep, "url": f.get("file_url") or "",
		"luc": str(lo.get("unc_lo_luc") or ""), "boi": lo.get("unc_lo_boi") or ""}


def _co_email(ncc, email_ncc):
	"""Cùng nguồn địa chỉ với thư UNC tự gửi (ho_so_tt.gui_email_ncc)."""
	from vagabond import thu_ncc
	try:
		return bool(thu_ncc.dia_chi_ncc(ncc, email_ncc))
	except Exception:
		return False


def _hang_doi_thu_ncc(ds_ho_so):
	"""Trạng thái Email Queue của thư UNC gửi nhà cung cấp, theo hồ sơ.

	Cùng khoá với thu_ncc.bang_chung (message_id ma_thu(hồ sơ, "ncc")), đọc một
	lượt cho cả lô."""
	from vagabond import thu_ncc

	ds_ho_so = [x for x in ds_ho_so if x]
	if not ds_ho_so:
		return {}
	ma = {thu_ncc.ma_thu(x, "ncc"): x for x in ds_ho_so}
	ra = {}
	for r in frappe.get_all("Email Queue", filters={"reference_doctype": DT_HS, "reference_name": ["in", ds_ho_so],
			"message_id": ["in", list(ma)]}, fields=["reference_name", "message_id", "status"], limit_page_length=0):
		if ma.get(r.message_id) == r.reference_name:
			ra.setdefault(r.reference_name, []).append(r.status)
	return ra


def _unc_tung_dong(lo, tt_hs):
	"""Tình trạng gửi UNC từng dòng: có UNC, có email, đã gửi thư, đã mở chia sẻ."""
	from vagabond.tra_tien_app import ds_unc_tho

	ra, email = {}, {}
	hang_doi = _hang_doi_thu_ncc([d.ho_so for d in lo.dong])
	for d in lo.dong:
		h = tt_hs.get(d.ho_so) or {}
		ncc = h.get("nha_cung_cap") or d.nha_cung_cap
		if (ncc, h.get("email_ncc")) not in email:
			email[(ncc, h.get("email_ncc"))] = _co_email(ncc, h.get("email_ncc"))
		try:
			co_unc = bool(ds_unc_tho(d.ho_so))
		except Exception:
			co_unc = False
		thu = tom_tat_thu(hang_doi.get(d.ho_so), bool(cint(h.get("email_da_gui"))))
		k = trang_thai_unc(co_unc, email[(ncc, h.get("email_ncc"))], thu, h.get("trang_thai"), bool(d.get("chia_se_luc")))
		luc = h.get("email_gui_luc") if k == UNC_GUI else d.get("chia_se_luc") if k == UNC_CHIA_SE else None
		ra[d.ho_so] = {"unc": k, "nhan_unc": NHAN_UNC[k] + ((" " + str(luc)[11:16]) if luc else ""), "co_unc": co_unc}
	return ra


@frappe.whitelist()
def ds(so_ngay=30):
	hs = _hs()
	_chan(hs.VAI_FIN | hs.VAI_GD | hs.VAI_LAP, "xem lô chi")
	tu = frappe.utils.add_days(nowdate(), -max(1, min(cint(so_ngay) or 30, 366)))
	hang = frappe.get_all(DT, filters={"creation": [">=", tu]},
		fields=["name", "trang_thai", "ban", "tong", "so_dong", "ke_toan_ban", "gd_ban", "xuat_ban", "creation"],
		order_by="creation desc", limit_page_length=0)
	ra = []
	for r in hang:
		dem = {}
		for d in frappe.get_all(DT_DONG, filters={"parent": r.name, "parenttype": DT}, fields=["ket_qua"], limit_page_length=0):
			dem[d.ket_qua] = dem.get(d.ket_qua, 0) + 1
		ra.append(dict(r, tong=flt(r.tong), nhan_tt=NHAN_TT.get(r.trang_thai, r.trang_thai), ngay=str(r.creation)[:10],
			so_chan=dem.get(CHAN, 0), so_xem=dem.get(XEM, 0), so_chua=dem.get(CHUA, 0),
			kt_dung_ban=cint(r.ke_toan_ban) == cint(r.ban), gd_dung_ban=cint(r.gd_ban) == cint(r.ban)))
	return {"rows": ra, "nhan": NHAN_TT, "quyen": _quyen(_vai(), hs)}


@frappe.whitelist()
def ung_vien():
	"""Hồ sơ chuyển khoản (NCC, chi từ TK công ty, hoàn ứng) kế toán đã duyệt
	(chờ giám đốc hoặc đã duyệt), chưa nằm lô nào."""
	hs = _hs()
	_chan(hs.VAI_FIN, "lập lô chi")
	hang = frappe.get_all(DT_HS, filters={"loai": ["in", list(LOAI_VAO_LO)], "trang_thai": ["in", list(HS_VAO_LO)]},
		fields=["name", "ten_ncc", "nha_cung_cap", "trang_thai", "con_lai", "tong_tien", "ngay", "stk_nhan", "email_ncc",
			"loai", "tk_chi"],
		order_by="ngay asc, name asc", limit_page_length=0)
	giu = set()
	if hang:
		giu = {r[0] for r in frappe.db.sql(
			"""select d.ho_so from `tabVagabond Lo Chi Dong` d join `tabVagabond Lo Chi` l on l.name = d.parent
			where l.trang_thai in %s""", (TT_SONG,))}
	ra = []
	for r in hang:
		if r.name in giu:
			continue
		ra.append({"ho_so": r.name, "ten_ncc": r.ten_ncc or r.nha_cung_cap, "ncc": r.nha_cung_cap,
			"trang_thai": r.trang_thai, "nhan": hs.NHAN.get(r.trang_thai, r.trang_thai),
			"so_tien": flt(r.con_lai if r.con_lai is not None else r.tong_tien), "ngay": str(r.ngay or ""),
			"co_tk": bool((r.stk_nhan or "").strip()), "co_email": bool((r.email_ncc or "").strip()),
			"loai": r.loai or LOAI_NCC, "loai_nhan": NHAN_LOAI.get(r.loai or LOAI_NCC, r.loai),
			"nhom": NHOM_LOAI.get(r.loai or LOAI_NCC, ""), "tk_chi": r.tk_chi or ""})
	return {"rows": ra}


def _ds_ten(ds_ho_so):
	if isinstance(ds_ho_so, str):
		try:
			ds_ho_so = json.loads(ds_ho_so)
		except Exception:
			ds_ho_so = [x for x in ds_ho_so.split(",")]
	return list(dict.fromkeys(str(x).strip() for x in ds_ho_so or [] if str(x).strip()))


@frappe.whitelist(methods=["POST"])
def tao(ds_ho_so=None):
	"""Lập lô từ các hồ sơ kế toán chọn, kiểm ngay. Không ghi sổ gì."""
	hs = _hs()
	_chan(hs.VAI_FIN, "lập lô chi")
	ds = _ds_ten(ds_ho_so)
	if not ds:
		frappe.throw("Chọn ít nhất một hồ sơ để lập lô.")
	_khoa_chung()
	try:
		for ten in ds:
			if not frappe.db.exists(DT_HS, ten):
				frappe.throw("Không tìm thấy hồ sơ %s." % ten)
			khac = _lo_khac(ten)
			if khac:
				frappe.throw("Hồ sơ %s đang nằm trong lô %s. Bỏ khỏi lô đó trước." % (ten, khac))
		hom = getdate(nowdate())
		da_co = frappe.get_all(DT, filters={"name": ["like", "LC-%s-%%" % hom.strftime("%y%m%d")]}, pluck="name", limit_page_length=0)
		lo = frappe.new_doc(DT)
		lo.ma = ma_lo(hom, da_co)
		lo.trang_thai = TT_NHAP
		lo.nguoi_lap = frappe.session.user
		for ten in ds:
			lo.append("dong", {"ho_so": ten})
		_kiem_lai(lo)
		_luu(lo)
		_vet(lo, "Lập lô %d hồ sơ, bản %s." % (len(ds), lo.ban))
		frappe.db.commit()
	finally:
		_nha_khoa_chung()
	return _cho_man(lo)


@frappe.whitelist()
def chi_tiet(ma):
	hs = _hs()
	_chan(hs.VAI_FIN | hs.VAI_GD | hs.VAI_LAP, "xem lô chi")
	return _cho_man(frappe.get_doc(DT, ma))


@frappe.whitelist(methods=["POST"])
def kiem_lai(ma):
	"""Đọc lại mọi hồ sơ, kiểm lại. Dữ liệu chi đổi thì lô sang bản mới."""
	hs = _hs()
	_chan(hs.VAI_FIN, "kiểm lại lô chi")
	lo = _mo(ma)
	if lo.trang_thai not in TT_SONG:
		frappe.throw("Lô %s đã %s, không kiểm lại." % (ma, NHAN_TT.get(lo.trang_thai, lo.trang_thai).lower()))
	ban = cint(lo.ban)
	_kiem_lai(lo)
	if cint(lo.ban) != ban:
		_vet(lo, "Dữ liệu chi đổi: sang bản %s, các lần duyệt bản cũ không còn hiệu lực." % lo.ban)
	_luu(lo)
	frappe.db.commit()
	return _cho_man(lo)


@frappe.whitelist(methods=["POST"])
def bo_dong(ma, ho_so):
	"""Bỏ một hồ sơ khỏi lô: danh sách đổi nên lô sang bản mới."""
	hs = _hs()
	_chan(hs.VAI_FIN, "sửa lô chi")
	lo = _mo(ma)
	if lo.trang_thai not in TT_SONG:
		frappe.throw("Lô %s đã đóng, không sửa được." % ma)
	con = [d for d in lo.dong if d.ho_so != ho_so]
	if len(con) == len(lo.dong):
		frappe.throw("Hồ sơ %s không nằm trong lô %s." % (ho_so, ma))
	lo.set("dong", [])
	for d in con:
		lo.append("dong", dict({"ho_so": d.ho_so}, **giu_dau_dong(d)))
	if not con:
		lo.trang_thai = TT_HUY
		lo.tong, lo.so_dong = 0, 0
	else:
		_kiem_lai(lo)
	_luu(lo)
	_vet(lo, "Bỏ %s khỏi lô; lô sang bản %s." % (ho_so, lo.ban))
	frappe.db.commit()
	return _cho_man(lo)


def _khai_tk_cua_ho_so(doc):
	"""Thêm số tài khoản trên hồ sơ vào Bank Account của người nhận.

	Trả tên Bank Account vừa tạo, hoặc "" nếu số đã có sẵn. Không sửa tài
	khoản cũ (ncc.luu_tai_khoan thì sửa đè tài khoản mặc định; ở đây chỉ
	THÊM, nhà cung cấp có thể có nhiều tài khoản). Ngân hàng lấy theo danh mục
	MB, tên có chi nhánh đã được khop_ten quy về (v848)."""
	from vagabond import ncc as mncc
	from vagabond import ngan_hang as nh

	ncc = (doc.nha_cung_cap or "").strip()
	if not ncc or not frappe.db.exists("Supplier", ncc):
		frappe.throw("Hồ sơ %s chưa gắn nhà cung cấp (hay người ứng), máy không biết khai tài khoản cho ai. Mở hồ sơ kiểm lại." % doc.name)
	so, loi = mncc.soat_so_tk(doc.stk_nhan)
	if loi:
		frappe.throw("Số tài khoản trên hồ sơ chưa đúng dạng: %s Mở hồ sơ sửa tài khoản nhận." % loi)
	if any(t.get("so") == so for t in _tk_ncc(ncc)):
		return ""
	khac = _ncc_khac(so, ncc)
	if khac:
		frappe.throw("Số tài khoản ···%s đang khai cho người nhận khác (%s). Máy không khai trùng: gọi nhà cung cấp "
			"xác nhận rồi sửa ở màn Nhà cung cấp." % (so[-4:], ", ".join(khac)))
	chuan = nh.khop_ten(doc.ngan_hang_nhan, nh.doc_danh_muc()).get("ten") or "" if doc.ngan_hang_nhan else ""
	if not chuan:
		frappe.throw("Máy chưa nhận ra ngân hàng \"%s\" trong danh mục MB. Mở hồ sơ, chọn ngân hàng trong ô chọn rồi bấm lại."
			% (doc.ngan_hang_nhan or ""))
	ten_nh = nh.chuan_hoa_hoac_bao(chuan)
	chu = (doc.ten_nhan or doc.ten_ncc or ncc).strip()
	co_mac_dinh = frappe.db.exists("Bank Account", {"party_type": "Supplier", "party": ncc, "is_default": 1, "disabled": 0})
	# Tên Bank Account do ERPNext ghép từ tên chủ tài khoản và ngân hàng: hai tài
	# khoản cùng chủ cùng ngân hàng thì trùng tên, nên lần hai thêm 4 số cuối.
	for i, ten_tk in enumerate((chu[:120], "%s %s" % (chu[:110], so[-4:]))):
		ba = frappe.get_doc({"doctype": "Bank Account", "account_name": ten_tk, "bank": ten_nh,
			"party_type": "Supplier", "party": ncc, "bank_account_no": so, "is_default": 0 if co_mac_dinh else 1})
		ba.flags.ignore_permissions = True
		try:
			ba.insert(ignore_permissions=True)
			return ba.name
		except frappe.DuplicateEntryError:
			if i:
				raise
	return ""


def lech_tk_da_xem(xem, dong):
	"""Tài khoản kế toán đã xem trên hộp hỏi có còn đúng dòng lô không. THUẦN.

	xem: dict {ban, stk4, ngan_hang, ten_nhan} màn gửi lên (đúng chữ trên hộp
	hỏi). dong: dict {ban, stk, ngan_hang, ten_nhan} của lô hiện tại. Trả câu
	lý do khi lệch, chuỗi rỗng khi khớp (Codex #815: hồ sơ đổi tài khoản giữa
	lúc mở hộp và lúc bấm thì không được khai số kế toán chưa thấy)."""
	if int(xem.get("ban") or 0) != int(dong.get("ban") or 0):
		return "Lô đã sang bản %s." % dong.get("ban")
	for k, ten in (("stk4", "số tài khoản"), ("ngan_hang", "ngân hàng"), ("ten_nhan", "tên người nhận")):
		thay = str(xem.get(k) or "").strip()
		that = str(dong.get("stk") or "")[-4:] if k == "stk4" else str(dong.get(k) or "").strip()
		if thay != that:
			return "Tài khoản nhận của lệnh vừa đổi (%s)." % ten
	return ""


@frappe.whitelist(methods=["POST"])
def khai_tk_ncc(ma, ho_so, ban=None, stk4=None, ngan_hang=None, ten_nhan=None):
	"""v848: một bấm khai số tài khoản trên hồ sơ cho người nhận, ngay trên lô.

	Kế toán 16/12/2026: dòng bị chặn "Số tài khoản trên hồ sơ không có trong
	danh sách tài khoản của nhà cung cấp" thì phải rời lô sang màn Nhà cung cấp
	khai rồi quay lại. Nút này khai đúng số, đúng tên người nhận, đúng ngân hàng
	theo danh mục MB, rồi kiểm lại lô. Tài khoản vừa khai vẫn rơi vào luật "mới
	khai dưới N ngày, gọi xác nhận" (Cần xem): nút bớt thao tác, không bớt bước
	gọi nhà cung cấp xác nhận số. Không ghi sổ, không đổi dữ liệu chi của hồ sơ."""
	hs = _hs()
	_chan(hs.VAI_FIN, "khai tài khoản cho nhà cung cấp")
	lo = _mo(ma)
	if lo.trang_thai not in TT_SONG:
		frappe.throw("Lô %s đã %s, không sửa được." % (ma, NHAN_TT.get(lo.trang_thai, lo.trang_thai).lower()))
	if not any(d.ho_so == ho_so for d in lo.dong):
		frappe.throw("Hồ sơ %s không nằm trong lô %s." % (ho_so, ma))
	doc = frappe.get_doc(DT_HS, ho_so)
	if doc.trang_thai == HS_DA_TRA:
		frappe.throw("Hồ sơ %s đã thanh toán, không khai thêm tài khoản từ hồ sơ này." % ho_so)
	# Codex #815: chỉ khai ĐÚNG tài khoản kế toán vừa xem. So ba lớp: chữ trên
	# hộp hỏi với dòng lô (bản, 4 số cuối, ngân hàng, tên), rồi dòng lô với hồ sơ
	# đọc lại dưới khoá (sua_tk_nhan không giữ khoá lô nên hồ sơ có thể vừa đổi).
	dong = next(d for d in lo.dong if d.ho_so == ho_so)
	tep = _dong_tep(doc)
	cua_lo = {"ban": cint(lo.ban), "stk": dong.stk_nhan, "ngan_hang": dong.ngan_hang_nhan, "ten_nhan": dong.ten_nhan}
	lech = lech_tk_da_xem({"ban": ban, "stk4": stk4, "ngan_hang": ngan_hang, "ten_nhan": ten_nhan}, cua_lo)
	if not lech and (tep["so_tk"], tep["ngan_hang"], tep["ten_nhan"]) != (dong.stk_nhan, dong.ngan_hang_nhan, dong.ten_nhan):
		_kiem_lai(lo)
		_luu(lo)
		frappe.db.commit()
		lech = "Tài khoản nhận trên hồ sơ vừa đổi, lô đã kiểm lại sang bản %s." % lo.ban
	if lech:
		frappe.throw(lech + " Mở lại lệnh, đọc tài khoản rồi bấm Khai tài khoản này lần nữa. Máy chưa khai gì.",
			title="Tài khoản vừa đổi")
	ten = _khai_tk_cua_ho_so(doc)
	ban = cint(lo.ban)
	_kiem_lai(lo)
	_luu(lo)
	if ten:
		cau = "Khai tài khoản ···%s (%s) cho %s từ hồ sơ %s, bởi %s." % (
			(doc.stk_nhan or "")[-4:], ten, doc.nha_cung_cap, ho_so, frappe.session.user)
		_vet(lo, cau + ((" Lô sang bản %s." % lo.ban) if cint(lo.ban) != ban else ""))
		hs._ghi_vet(ho_so, cau)
	frappe.db.commit()
	return _cho_man(lo)


@frappe.whitelist(methods=["POST"])
def chap_nhan(ma, ho_so, ban, ly_do=""):
	"""Kế toán chấp nhận một dòng Cần xem cho ĐÚNG bản đang xem, kèm lý do."""
	hs = _hs()
	_chan(hs.VAI_FIN, "chấp nhận dòng cần xem")
	ly_do = (ly_do or "").strip()
	if len(ly_do) < 4:
		frappe.throw("Ghi lý do chấp nhận (ví dụ: đã gọi nhà cung cấp xác nhận tài khoản).")
	lo = _mo(ma)
	if lo.trang_thai not in TT_SONG:
		frappe.throw("Lô %s đã đóng." % ma)
	_kiem_ban(lo, ban)
	d = next((x for x in lo.dong if x.ho_so == ho_so), None)
	if not d:
		frappe.throw("Hồ sơ %s không nằm trong lô." % ho_so)
	if d.ket_qua != XEM:
		frappe.throw("Dòng %s đang %s, chỉ dòng Cần xem mới chấp nhận được." % (ho_so, NHAN_MUC.get(d.ket_qua, d.ket_qua)))
	d.chap_nhan_ban = lo.ban
	d.chap_nhan_boi = frappe.session.user
	d.chap_nhan_ly_do = ly_do[:500]
	_luu(lo)
	_vet(lo, "Chấp nhận %s ở bản %s: %s" % (ho_so, lo.ban, ly_do[:200]))
	frappe.db.commit()
	return _cho_man(lo)


@frappe.whitelist(methods=["POST"])
def ke_toan_duyet(ma, ban):
	"""Kế toán duyệt đúng bản đang xem. Kiểm lại dưới khoá trước khi nhận."""
	hs = _hs()
	_chan(hs.VAI_FIN, "duyệt lô chi")
	lo = _mo(ma)
	if lo.trang_thai not in TT_SONG:
		frappe.throw("Lô %s đã đóng." % ma)
	_kiem_ban(lo, ban)
	ly = ly_do_chua_duyet([{"ho_so": d.ho_so, "ket_qua": d.ket_qua, "chap_nhan_ban": d.chap_nhan_ban} for d in lo.dong], lo.ban)
	if ly:
		frappe.throw("Chưa duyệt được bản %s: %s" % (lo.ban, " ".join(ly)))
	lo.ke_toan_ban = lo.ban
	lo.ke_toan_boi = frappe.session.user
	lo.ke_toan_luc = now_datetime()
	if lo.trang_thai == TT_NHAP or cint(lo.xuat_ban) != cint(lo.ban):
		lo.trang_thai = TT_KT_DUYET
	_luu(lo)
	_vet(lo, "Kế toán duyệt bản %s." % lo.ban)
	frappe.db.commit()
	return _cho_man(lo)


@frappe.whitelist(methods=["POST"])
def xuat_tep(ma, ban):
	"""Xuất tệp lô MB của bản kế toán đã duyệt. Cùng bản thì trả lại đúng tệp cũ."""
	import base64

	hs = _hs()
	_chan(hs.VAI_FIN, "xuất tệp lô chi")
	lo = _mo(ma)
	if lo.trang_thai not in TT_SONG:
		frappe.throw("Lô %s đã đóng." % ma)
	_kiem_ban(lo, ban)
	if cint(lo.ke_toan_ban) != cint(lo.ban):
		frappe.throw("Bản %s chưa được kế toán duyệt. Duyệt bản này trước rồi mới xuất tệp." % lo.ban)
	ly = ly_do_chua_duyet([{"ho_so": d.ho_so, "ket_qua": d.ket_qua, "chap_nhan_ban": d.chap_nhan_ban} for d in lo.dong], lo.ban)
	if ly:
		frappe.throw("Bản %s vừa kiểm lại có dòng chưa đạt: %s" % (lo.ban, " ".join(ly)))
	if len(lo.dong) < 2:
		frappe.throw(CAU_MOT_LENH)
	ten_tep = "lo-chi-%s-ban-%s.xlsx" % (lo.name, lo.ban)
	if cint(lo.xuat_ban) == cint(lo.ban) and lo.tep_xuat:
		f = frappe.get_doc("File", lo.tep_xuat)
		noi_dung = f.get_content()
		if isinstance(noi_dung, str):
			noi_dung = noi_dung.encode("latin-1")
		return {"ten_file": ten_tep, "b64": base64.b64encode(noi_dung).decode(), "lai": 1, "lo": _cho_man(lo)}
	dong = _dong_cho_tep(lo)
	noi_dung = dung_tep(lo.name, lo.ban, dong)
	loi = doc_lai_tep(noi_dung, len(dong), sum(flt(d["so_tien"]) for d in dong), [d["ho_so"] for d in dong])
	if loi:
		frappe.throw("Tệp dựng ra không khớp lô, chưa xuất: %s" % " ".join(loi))
	f = frappe.get_doc({
		"doctype": "File", "file_name": ten_tep, "is_private": 1, "content": noi_dung,
		"attached_to_doctype": DT, "attached_to_name": lo.name,
	})
	f.flags.ignore_permissions = True
	f.insert(ignore_permissions=True)
	cu = cint(lo.xuat_ban)
	lo.tep_xuat = f.name
	lo.ten_tep = ten_tep
	lo.xuat_ban = lo.ban
	lo.xuat_boi = frappe.session.user
	lo.xuat_luc = now_datetime()
	lo.trang_thai = TT_DA_XUAT
	_luu(lo)
	_vet(lo, "Xuất tệp bản %s (%d lệnh, %s đ)%s." % (lo.ban, len(dong), tien_vn(lo.tong),
		("; tệp bản %s cũ không còn đúng" % cu) if cu else ""))
	frappe.db.commit()
	return {"ten_file": ten_tep, "b64": base64.b64encode(noi_dung).decode(), "lai": 0, "lo": _cho_man(lo)}


def muc_duyet(ly_do_json, ket_qua):
	"""Mức dùng cho việc giám đốc duyệt một dòng. THUẦN.

	Dòng lưu trước khi có khoá kq_duyet thì dùng mức chung (chặt hơn)."""
	try:
		v = json.loads(ly_do_json or "{}").get("kq_duyet")
	except Exception:
		v = None
	return v if v in MUC else ket_qua


def gd_xong(kq):
	"""Lô chỉ ghi Giám đốc đã duyệt bản khi MỌI dòng xong. THUẦN (Codex #721)."""
	return bool(kq) and all(x.get("ok") for x in kq)


@frappe.whitelist(methods=["POST"])
def gd_duyet(ma, ban):
	"""Giám đốc duyệt cả lô theo đúng bản đang xem, trước hay sau khi tiền đi.

	Mỗi hồ sơ Chờ giám đốc đi qua đúng cửa `ho_so_tt.duyet(..., "gd")` (kể cả
	tự ghi nhận v727 đã có). Dòng Bị chặn vì dữ liệu chi không duyệt; dòng chỉ
	vướng "tiền đã ra" vẫn duyệt được (chuyển trước, duyệt sau). Lô chỉ ghi
	Giám đốc đã duyệt bản khi mọi dòng xong; còn dòng lỗi thì nút vẫn hiện để
	bấm lại (Codex #721)."""
	hs = _hs()
	_chan(hs.VAI_GD, "duyệt lô chi")
	lo = _mo(ma)
	if lo.trang_thai not in TT_SONG:
		frappe.throw("Lô %s đã đóng." % ma)
	_kiem_ban(lo, ban)
	ban_xem = cint(lo.ban)
	ds = [(d.ho_so, muc_duyet(d.ly_do, d.ket_qua)) for d in lo.dong]
	frappe.db.commit()
	kq = []
	for ten, muc in ds:
		tt = frappe.db.get_value(DT_HS, ten, "trang_thai")
		if tt in (HS_DA_DUYET, HS_DA_TRA):
			kq.append({"ho_so": ten, "ok": 1, "cau": "Hồ sơ đã ở bước %s." % hs.NHAN.get(tt, tt)})
			continue
		if muc == CHAN:
			kq.append({"ho_so": ten, "ok": 0, "cau": "Bị chặn, không duyệt. Mở dòng này xem lý do."})
			continue
		if tt != HS_CHO_GD:
			kq.append({"ho_so": ten, "ok": 0, "cau": "Hồ sơ đang %s, không ở bước giám đốc duyệt." % hs.NHAN.get(tt, tt)})
			continue
		try:
			hs.duyet(ten, "gd")
			kq.append({"ho_so": ten, "ok": 1, "cau": "Đã duyệt."})
		except Exception as e:
			frappe.db.rollback()
			kq.append({"ho_so": ten, "ok": 0, "cau": (str(e) or "Lỗi không rõ")[:200]})
	lo = _mo(ma)
	if gd_xong(kq) and cint(lo.ban) == ban_xem:
		lo.gd_ban = ban_xem
		lo.gd_boi = frappe.session.user
		lo.gd_luc = now_datetime()
		_luu(lo)
		_vet(lo, "Giám đốc duyệt bản %s." % ban_xem)
	else:
		_vet(lo, "Giám đốc duyệt bản %s: %d dòng xong, %d dòng chưa." % (
			ban_xem, sum(1 for x in kq if x["ok"]), sum(1 for x in kq if not x["ok"])))
	frappe.db.commit()
	return {"ket_qua": kq, "lo": _cho_man(lo)}


@frappe.whitelist(methods=["POST"])
def ghi_nhan_khop(ma):
	"""Kế toán ghi nhận Đã thanh toán cho các dòng đã khớp sao kê.

	Mỗi hồ sơ đi qua đúng điều kiện v727 (`tu_ghi_nhan_app._xet`) rồi đúng thân
	`ho_so_tt._ghi_nhan_da_tra`, dưới vai kế toán. Dòng nào thiếu gì thì giữ
	nguyên, báo lý do; một dòng hỏng không chặn dòng khác."""
	from vagabond import tu_ghi_nhan_app as tg

	hs = _hs()
	_chan(hs.VAI_FIN, "ghi nhận đã thanh toán")
	lo = frappe.get_doc(DT, ma)
	ds = [(d.ho_so, flt(d.so_tien)) for d in lo.dong]
	kq = []
	for ten, so_tien in ds:
		tt = frappe.db.get_value(DT_HS, ten, "trang_thai")
		if tt == HS_DA_TRA:
			kq.append({"ho_so": ten, "ok": 1, "cau": "Đã ghi nhận từ trước."})
			continue
		if tt != HS_DA_DUYET:
			kq.append({"ho_so": ten, "ok": 0, "cau": "Hồ sơ chưa được giám đốc duyệt (đang %s)." % hs.NHAN.get(tt, tt)})
			continue
		diem = "vgb_lo_chi_ghi"
		frappe.db.savepoint(diem)
		try:
			doc = frappe.get_doc(DT_HS, ten)
			phai = hs._so_phai_chuyen(doc, hs._do_chinh_xac())["con"]
			if abs(flt(phai) - so_tien) > DUNG_SAI:
				raise frappe.ValidationError("Số trên lô %s đ khác số hồ sơ còn phải chuyển %s đ." % (tien_vn(so_tien), tien_vn(phai)))
			vi_sao = tg._xet(ten)
			if vi_sao:
				frappe.db.rollback(save_point=diem)
				kq.append({"ho_so": ten, "ok": 0, "cau": vi_sao})
				continue
			gd = frappe.flags.get("vgb_tu_ghi_nhan_gd")
			r = hs._ghi_nhan_da_tra(ten, ma_giao_dich=gd, gui_thu=1)
			hs._ghi_vet(ten, "Kế toán ghi nhận đã thanh toán từ lô %s: dòng sao kê %s đúng số tiền." % (ma, gd))
			kq.append({"ho_so": ten, "ok": 1, "cau": "Đã ghi nhận, bút toán %s." % (r.get("but_toan") or "")})
		except Exception as e:
			frappe.db.rollback(save_point=diem)
			if not isinstance(e, frappe.ValidationError):
				frappe.log_error(frappe.get_traceback(), "lo_chi: ghi nhan %s" % ten)
			kq.append({"ho_so": ten, "ok": 0, "cau": (str(e) or "Lỗi không rõ")[:200]})
		finally:
			frappe.flags.pop("vgb_tu_ghi_nhan_gd", None)
	lo = _mo(ma)
	con = frappe.get_all(DT_HS, filters={"name": ["in", [t for t, _s in ds] or [""]], "trang_thai": ["!=", HS_DA_TRA]}, pluck="name")
	if ds and not con and lo.trang_thai in TT_SONG:
		lo.trang_thai = TT_XONG
		_luu(lo)
	_vet(lo, "Ghi nhận các dòng đã khớp: %d dòng xong, %d dòng còn lại." % (
		sum(1 for x in kq if x["ok"]), sum(1 for x in kq if not x["ok"])))
	frappe.db.commit()
	return {"ket_qua": kq, "lo": _cho_man(lo)}


@frappe.whitelist(methods=["POST"])
def huy(ma, ly_do=""):
	hs = _hs()
	_chan(hs.VAI_FIN, "huỷ lô chi")
	lo = _mo(ma)
	if lo.trang_thai not in TT_SONG:
		frappe.throw("Lô %s đã đóng." % ma)
	if len((ly_do or "").strip()) < 4:
		frappe.throw("Ghi lý do huỷ lô.")
	lo.trang_thai = TT_HUY
	_luu(lo)
	_vet(lo, "Huỷ lô: %s%s" % ((ly_do or "").strip()[:200],
		(". Tệp bản %s đã xuất: kiểm trên MB Biz, lệnh nào chưa duyệt OTP thì huỷ trên MB." % lo.xuat_ban) if cint(lo.xuat_ban) else ""))
	frappe.db.commit()
	return _cho_man(lo)


# ---------------------------------------------------- v784 Gửi BGĐ, UNC (phần 2)


def _nhom_ncc(ds_ncc):
	"""Nhóm nhà cung cấp (Supplier Group) cho tin BGĐ."""
	ds_ncc = sorted({x for x in ds_ncc if x})
	if not ds_ncc:
		return {}
	return {r.name: r.supplier_group or "" for r in frappe.get_all("Supplier", filters={"name": ["in", ds_ncc]},
		fields=["name", "supplier_group"], limit_page_length=0)}


def _tin_bgd(lo):
	nhom = _nhom_ncc([d.nha_cung_cap for d in lo.dong])
	dong = [{"nhom": nhom.get(d.nha_cung_cap) or "", "so_tien": d.so_tien} for d in lo.dong]
	cn = sum(1 for d in lo.dong if d.ket_qua == XEM and cint(d.chap_nhan_ban) == cint(lo.ban))
	return soan_tin_bgd(lo.name, lo.ban, dong, cn, cint(lo.get("bgd_ban")))


@frappe.whitelist()
def xem_bgd(ma):
	"""Tin máy soạn để xem trước, kèm lý do nếu chưa gửi được. Không gửi gì."""
	hs = _hs()
	_chan(hs.VAI_FIN | hs.VAI_GD, "xem tin gửi Ban giám đốc")
	lo = frappe.get_doc(DT, ma)
	return {"tin": _tin_bgd(lo), "ban": cint(lo.ban), "bgd_ban": cint(lo.get("bgd_ban")), "bgd_luc": str(lo.get("bgd_luc") or ""),
		"ly_do": ly_do_khong_gui_bgd(lo.trang_thai, lo.ban, lo.ke_toan_ban, lo.get("bgd_ban"))}


@frappe.whitelist(methods=["POST"])
def gui_bgd(ma, ban):
	"""Gửi tin tổng chi của bản kế toán đã duyệt vào nhóm Zalo Ban giám đốc.

	Đọc dưới khoá và kiểm lại (H8 loại 1); mỗi bản một lần, khoá tin theo
	(lô, bản) nên bấm hai lần không ra hai tin. Không nhóm nào tích tin
	"Lô chi chờ duyệt lệnh trên MB" thì báo, không đánh dấu đã gửi."""
	from vagabond import kenh_zalo

	hs = _hs()
	_chan(hs.VAI_FIN, "gửi tin Ban giám đốc")
	lo = _mo(ma)
	if lo.trang_thai not in TT_SONG:
		frappe.throw("Lô %s đã đóng." % ma)
	_kiem_ban(lo, ban)
	ly = ly_do_khong_gui_bgd(lo.trang_thai, lo.ban, lo.ke_toan_ban, lo.get("bgd_ban"))
	if ly:
		frappe.throw(ly)
	if not kenh_zalo.co_nhom_nhan("viec", "cong_no", MA_TIN_BGD):
		frappe.throw("Chưa nhóm Zalo nào nhận tin \"%s\". Vào Cài đặt lõi, phần nhóm Zalo, ô Tin nhận, tích tin này cho nhóm Ban giám đốc, "
			"hoặc bấm Chép tin để dán tay." % kenh_zalo.TIN[MA_TIN_BGD][1])
	tin = _tin_bgd(lo)
	ten = kenh_zalo.bao("viec", "cong_no", "Lô chi %s bản %s chờ duyệt" % (lo.name, lo.ban),
		khoa="lo_chi_bgd:%s:%s" % (lo.name, lo.ban), ma_tin="bgd_lo_chi", noi_dung=tin, nguon=lo.name)
	if not ten:
		frappe.throw("Chưa ghi được tin vào hộp thư Zalo. Bấm lại sau ít phút, hoặc Chép tin để dán tay.")
	lo.bgd_ban = lo.ban
	lo.bgd_boi = frappe.session.user
	lo.bgd_luc = now_datetime()
	_luu(lo)
	_vet(lo, "Gửi Ban giám đốc tin tổng chi bản %s." % lo.ban)
	frappe.db.commit()
	return _cho_man(lo)


@frappe.whitelist(methods=["POST"])
def dinh_unc_lo(ma, tep=None):
	"""Đính UNC cả lô (bảng kê MB của cả lô). Chỉ lưu nội bộ, không gửi NCC.

	Chỉ nhận tệp chính người bấm vừa tải lên và chưa gắn vào chứng từ khác:
	không cho mượn đường này để kéo tệp riêng của chứng từ khác về lô."""
	from vagabond.tra_tien_app import kiem_tep

	hs = _hs()
	_chan(hs.VAI_FIN, "đính UNC cả lô")
	lo = _mo(ma)
	if lo.trang_thai == TT_HUY:
		frappe.throw("Lô %s đã huỷ." % ma)
	if not cint(lo.xuat_ban):
		frappe.throw("Lô chưa xuất tệp MB nên chưa có UNC cả lô. Xuất tệp, chuyển trên MB rồi mới đính.")
	ds = hs._tep_hop_le(tep)
	if len(ds) != 1:
		frappe.throw("Chọn đúng một tệp UNC cả lô.")
	f = frappe.db.get_value("File", ds[0], ["name", "owner", "file_name", "file_size", "attached_to_doctype", "attached_to_name"], as_dict=True)
	if f.owner != frappe.session.user or (f.attached_to_doctype and (f.attached_to_doctype, f.attached_to_name) != (DT, lo.name)):
		frappe.throw("Tệp này không phải tệp bạn vừa tải lên cho lô. Chọn tệp rồi đính lại.")
	loi = kiem_tep(f.file_name or f.name, f.file_size)
	if loi:
		frappe.throw(loi)
	frappe.db.set_value("File", f.name, {"attached_to_doctype": DT, "attached_to_name": lo.name, "is_private": 1}, update_modified=False)
	cu = lo.get("unc_lo_tep")
	lo.unc_lo_tep = f.name
	lo.unc_lo_boi = frappe.session.user
	lo.unc_lo_luc = now_datetime()
	_luu(lo)
	_vet(lo, "Đính UNC cả lô %s%s. Chỉ lưu nội bộ." % (f.file_name or f.name, (" (thay %s)" % cu) if cu and cu != f.name else ""))
	frappe.db.commit()
	return _cho_man(lo)


@frappe.whitelist(methods=["POST"])
def da_chia_se(ma, ho_so):
	"""Ghi người, giờ mở bảng chia sẻ UNC cho nhà cung cấp không có email.

	Máy không đọc được Zalo nên chỉ ghi "đã mở chia sẻ", không ghi "đã gửi"."""
	hs = _hs()
	_chan(hs.VAI_LAP | hs.VAI_FIN, "chia sẻ UNC")
	from vagabond.tra_tien_app import ds_unc_tho

	ten = frappe.db.get_value(DT_DONG, {"parent": ma, "parenttype": DT, "ho_so": ho_so}, "name")
	if not ten:
		frappe.throw("Hồ sơ %s không nằm trong lô %s." % (ho_so, ma))
	if not ds_unc_tho(ho_so):
		frappe.throw("Hồ sơ %s chưa có UNC. Kế toán đính UNC trước." % ho_so)
	luc = now_datetime()
	frappe.db.set_value(DT_DONG, ten, {"chia_se_luc": luc, "chia_se_boi": frappe.session.user}, update_modified=False)
	hs._ghi_vet(ho_so, "Mở bảng chia sẻ UNC cho nhà cung cấp (lô %s). Máy không thấy tin đã tới nhà cung cấp chưa." % ma)
	frappe.db.commit()
	return {"ok": 1, "luc": str(luc)}
