# -*- coding: utf-8 -*-
"""Lô chi nhà cung cấp trên MB: máy gom, kiểm, xuất tệp, đối chiếu (v780).

v816: lô nhận thêm hồ sơ chi từ TK công ty và hoàn ứng (anh Việt 14/12/2026);
mọi dòng của một lô phải chi từ cùng một tài khoản MB.
v1026: lô nhận thêm phiếu trả trước nhà cung cấp (Payment Entry gắn đơn mua),
đọc qua `lo_chi_tra_truoc.doc` thành dạng hồ sơ; ô `loai_ct` của dòng nói dòng
đó là hồ sơ hay phiếu chi.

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
   tính riêng; từ v1025 hoá đơn thấp hơn phiếu nhập chỉ nhắc), tài khoản nhận mới khai hay sửa trong 30 ngày, khoản từ 100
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
# v1026 (kế toán 24/12/2026): phiếu trả trước nhà cung cấp. Không phải loại của
# Vagabond Ho So TT mà là Payment Entry, nên đứng ngoài LOAI_VAO_LO (dùng để lọc
# hồ sơ) và chỉ thêm vào các loại được chuyển bằng lô.
DT_PE = "Payment Entry"
LOAI_TRA_TRUOC = "Tra truoc"
# v1303 (kế toán hỏi 31/12/2026, anh Việt: "Lô cũng được"): phiếu hoàn tiền khách, xem lo_chi_hoan_tien.
DT_HT = "Vagabond Hoan Tien"
LOAI_HOAN_TIEN = "Hoan tien"
LOAI_CHUYEN_LO = LOAI_VAO_LO + (LOAI_TRA_TRUOC, LOAI_HOAN_TIEN)
# Hình thức chi mặc định của thân ghi nhận (ho_so_tt._ghi_nhan_da_tra, _dung_ke_hoach_chi).
PT_MAC_DINH = "Chuyển khoản"
NHAN_LOAI = {LOAI_NCC: "Công nợ nhà cung cấp", LOAI_TKCT: "Chi từ TK công ty",
	LOAI_HU_HD: "Hoàn ứng có HĐ", LOAI_HU: "Hoàn ứng không HĐ", LOAI_TRA_TRUOC: "Trả trước", LOAI_HOAN_TIEN: "Hoàn tiền khách"}
# Nhóm cho chip lọc màn Lập lô chi (không đưa mã loại thô lên màn).
NHOM_LOAI = {LOAI_NCC: "ncc", LOAI_TKCT: "tkct", LOAI_HU_HD: "hu", LOAI_HU: "hu", LOAI_TRA_TRUOC: "tt", LOAI_HOAN_TIEN: "ht"}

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
# Giá mua tăng: vừa đủ phần trăm, vừa đủ tiền chênh mới đáng làm phiền giám đốc
# (trái cây lên giá 110% nhưng cả dòng chỉ chênh vài chục nghìn thì chỉ nhắc).
GIA_TANG_PT = 10.0
SO_NGAY_GIA = 365
# Mẫu tệp lô MB: dòng 1 tiêu đề, dòng 2 tên cột, dữ liệu từ ô A3 (ghi chép
# 17/08/2026; mẫu eMB_BulkPayment đang dùng chưa có trong repo, chờ chị Dung
# gửi lại để đối chiếu).
DONG_DAU = 3
CAU_SO_DU = ("Số dư khả dụng: chưa kiểm. Máy chỉ thấy số dư SePay báo, không gồm "
	"hạn mức thấu chi. Kế toán xem trên MB Biz trước khi duyệt OTP.")
# v861: câu đầu của lý do "tài khoản chưa khai". Màn dựa vào ĐÚNG chuỗi này để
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


def ke(ds, n=3):
	"""Vài mục đầu rồi "và N nữa". THUẦN."""
	ds = sorted(ds or [])
	return ", ".join(ds[:n]) + (" và %d nữa" % (len(ds) - n) if len(ds) > n else "")


def tang_gia(gia, gia_truoc, sl, nguong_tien):
	"""Đơn giá so với mốc trước. THUẦN. Trả (phần trăm, tiền chênh, có bất thường).

	Bất thường khi tăng từ GIA_TANG_PT% và cả dòng chênh từ `nguong_tien`."""
	gia, cu = float(gia or 0), float(gia_truoc or 0)
	pt = (gia - cu) / cu * 100.0
	chenh = (gia - cu) * float(sl or 0)
	return pt, chenh, pt >= GIA_TANG_PT - 1e-6 and chenh >= float(nguong_tien or 0) - DUNG_SAI / 2


def nhap_chua_gia(d):
	"""Dòng phiếu nhập ghi 0 đ mà hoá đơn có tiền: chưa có gì để so. THUẦN.

	Đơn mua lập khi chưa biết giá thì phiếu nhập mang giá 0 theo. Dòng nhà cung
	cấp hứa tặng (ô Hàng tặng) mà hoá đơn vẫn tính tiền thì KHÔNG thuộc loại
	này: đó là hoá đơn cao hơn phiếu nhập thật."""
	return (float(d.get("sl_nhap") or 0) > 0 and not float(d.get("tien_nhap") or 0)
		and float(d.get("tien_hd") or 0) > 0 and not d.get("hang_tang"))


def _so_gia_truoc(d, cd):
	"""(mức hoặc rỗng, câu) cho dòng phiếu nhập chưa có giá. THUẦN."""
	mon, tien, sl = d.get("mon") or "Một món", float(d.get("tien_hd") or 0), float(d.get("sl_hd") or 0)
	dau = "%s: phiếu nhập chưa ghi giá (0 đ), hoá đơn %s đ" % (mon, tien_vn(tien))
	if float(d.get("gia_truoc") or 0) <= 0 or sl <= 0:
		return XEM, dau + ", chưa có lần mua trước để so. Xem giá có đúng không."
	pt, chenh, bat_thuong = tang_gia(tien / sl, d["gia_truoc"], sl, cd["lo_chi_lech_tran"])
	n = int(round(abs(pt)))
	so = "bằng giá" if n == 0 else "%s %d%% so với" % ("tăng" if pt > 0 else "giảm", n)
	cau = "%s, %s lần mua %s%s" % (dau, so, d["ngay_truoc"].strftime("%d/%m/%Y"),
		" ở nhà cung cấp khác" if d.get("ncc_khac_truoc") else "")
	if bat_thuong:
		return XEM, "%s, chênh %s đ." % (cau, tien_vn(chenh))
	return "", cau + "."


def cau_da_duyet_gia(chenh):
	"""Câu "Thu mua đã duyệt lệch giá ..." đứng đầu câu lệch. THUẦN.

	chenh: các dòng hoá đơn đang chênh, mỗi dòng {mon, duyet: {bo_phan, ngay} hoặc None}.
	Chưa ai duyệt dòng nào thì rỗng; duyệt một phần thì nói rõ mấy món."""
	co = [d["duyet"] for d in chenh if d.get("duyet")]
	if not co:
		return ""
	ai = ", ".join(sorted({x.get("bo_phan") or "" for x in co} - {""}))
	ngay = "/".join(reversed(max(x["ngay"] for x in co).split("-")))
	phan = " (%d trong %d món)" % (len(co), len(chenh)) if len(co) < len(chenh) else ""
	return "%s lệch giá ngày %s%s. " % (ai + " đã duyệt" if ai else "Đã duyệt", ngay, phan)


def kiem_nhap(dong_nhap, cd):
	"""Hoá đơn so với phiếu nhập. THUẦN. Trả (ly, nhac). Một nguồn cho Lô chi
	và màn Rà hồ sơ của giám đốc.

	dong_nhap: mỗi DÒNG hoá đơn có nối phiếu nhập {dong, hoa_don, mon, sl_hd, tien_hd,
	sl_nhap, tien_nhap, sl_moi_hd, hang_tang, gia_truoc, ngay_truoc,
	ncc_khac_truoc, duyet}; hoá đơn có hàng nhập kho mà
	chưa nối phiếu nhập là {hoa_don, co_nhap: 0}, chỉ nhắc. Số lượng theo đơn vị kho. sl_moi_hd là tổng số lượng MỌI hoá đơn đã ghi
	sổ nối cùng dòng phiếu nhập đó: một phiếu nhập chia nhiều hoá đơn không phải
	là lệch.

	v1025 (anh Việt 24/12/2026): món phiếu nhập ghi 0 đ thì không cộng vào phép
	so, mà so với giá lần mua trước; câu lệch nêu tên món chênh. Hoá đơn thấp hơn
	phiếu nhập chỉ nhắc, cao hơn mới Cần xem.

	v1325 (anh Việt 31/12/2026): chỗ lệch đã có người duyệt giá lúc nối phiếu nhập
	thì nói rõ ở đầu câu. Chỉ thêm chữ, KHÔNG đổi mức: giám đốc vẫn xem và bấm."""
	ra, nhac, theo = [], [], {}
	for d in dong_nhap or []:
		hd = d.get("hoa_don") or "?"
		if not d.get("co_nhap", 1):
			nhac.append("Hoá đơn %s có hàng nhập kho nhưng chưa nối phiếu nhập, chưa so được số lượng." % hd)
			continue
		sl_nhap, sl_hd, tien = float(d.get("sl_nhap") or 0), float(d.get("sl_hd") or 0), float(d.get("tien_hd") or 0)
		moi = max(float(d.get("sl_moi_hd") or 0), sl_hd)
		if moi > sl_nhap and lech_vuot(sl_nhap, moi, cd["lo_chi_lech_pt"], dung_sai=DUNG_SAI_SL):
			ra.append((XEM, "%s: hoá đơn tính %s, phiếu nhập chỉ có %s." % (d.get("mon") or "Hoá đơn %s" % hd, _so(moi), _so(sl_nhap))))
		o = theo.setdefault(hd, {"hd": 0.0, "nhap": 0.0, "bo": 0, "mon": {}, "dong": []})
		if nhap_chua_gia(d):
			o["bo"] += 1
			muc, cau = _so_gia_truoc(d, cd)
			if muc:
				ra.append((muc, cau))
			else:
				nhac.append(cau)
			continue
		nhap = float(d.get("tien_nhap") or 0) / sl_nhap * sl_hd if sl_nhap > 0 else 0.0
		o["hd"] += tien
		o["nhap"] += nhap
		if d.get("mon"):
			o["mon"][d["mon"]] = o["mon"].get(d["mon"], 0.0) + tien - nhap
		o["dong"].append({"lech": tien - nhap, "duyet": d.get("duyet")})
	for hd, o in theo.items():
		if not lech_vuot(o["nhap"], o["hd"], cd["lo_chi_lech_pt"], cd["lo_chi_lech_tran"]):
			continue
		cao = o["hd"] > o["nhap"]
		chenh = sorted(((abs(v), m) for m, v in o["mon"].items() if (v > 0) == cao and abs(v) > DUNG_SAI), key=lambda t: (-t[0], t[1]))
		# Tên món đứng trước: thẻ trên màn chỉ hiện hai dòng đầu của câu.
		mon = ": %s%s" % (", ".join("%s %s đ" % (m, tien_vn(v)) for v, m in chenh[:2]),
			" và %d món nữa" % (len(chenh) - 2) if len(chenh) > 2 else "") if chenh else ""
		cau = cau_da_duyet_gia([x for x in o["dong"] if (x["lech"] > 0) == cao and abs(x["lech"]) > DUNG_SAI])
		cau += "%s phiếu nhập %s đ%s. Hoá đơn %s: %s đ, phiếu nhập %s đ%s." % (
			"Cao hơn" if cao else "Thấp hơn", tien_vn(abs(o["hd"] - o["nhap"])), mon, hd, tien_vn(o["hd"]), tien_vn(o["nhap"]),
			" (chưa tính %d món phiếu nhập chưa ghi giá)" % o["bo"] if o["bo"] else "")
		if cao:
			ra.append((XEM, cau))
		else:
			nhac.append(cau)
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

	v861 (kế toán 16/12/2026): hồ sơ ghi "VCB TAN BINH-PGD BAU CAT" thì máy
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


def chia_theo_nguon(cap):
	"""Chia hồ sơ được chọn thành từng lô, mỗi lô một tài khoản chi. THUẦN.

	cap: list (hồ sơ, tk) theo thứ tự chọn. Lô đông nhất đứng đầu; hồ sơ chưa rõ
	tài khoản chi nằm lô đầu để màn kiểm nêu lý do. Trả list list hồ sơ."""
	cap = list(cap)
	chung = nguon_chung([{"tk": tk} for _t, tk in cap])
	nhom = {chung: []}
	for ten, tk in cap:
		nhom.setdefault(tk or chung, []).append(ten)
	return [ds for ds in nhom.values() if ds]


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


def kiem_hoa_don(ds):
	"""Hoá đơn mua trên hồ sơ còn hiệu lực và còn đủ nợ. THUẦN.

	Một nguồn cho Lô chi và màn Rà hồ sơ chờ duyệt (v976, `ra_app`)."""
	ly = []
	for hd in ds or []:
		if hd.get("docstatus") != 1:
			ly.append((CHAN, "Hoá đơn mua %s chưa ghi sổ hoặc đã huỷ." % hd.get("ten")))
		elif float(hd.get("so_tien") or 0) > float(hd.get("con_no") or 0) + DUNG_SAI:
			ly.append((CHAN, "Hồ sơ trả hoá đơn %s %s đ, vượt dư nợ còn %s đ." % (
				hd.get("ten"), tien_vn(hd.get("so_tien")), tien_vn(hd.get("con_no")))))
	return ly


def kiem_tk_khach(stk, ngan_hang_chuan, trung):
	"""Tài khoản nhận trên phiếu hoàn tiền. THUẦN. Khách không có danh mục tài khoản để so,
	nên chỉ chặn khi thiếu; trung: nhà cung cấp, nhân viên đang khai cùng số."""
	if not stk:
		return [(CHAN, "Phiếu hoàn chưa có số tài khoản của khách.")]
	ra = []
	if not ngan_hang_chuan:
		ra.append((CHAN, "Tên ngân hàng trên phiếu hoàn không khớp danh mục ngân hàng của MB. Lô không chuyển được phiếu này."))
	if trung:
		ra.append((XEM, "Số tài khoản của khách trùng tài khoản đang khai cho %s. Kiểm lại trước khi chuyển." % ", ".join(sorted(trung))))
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
	  co_email, hom_nay, ly_them và nhac_them (luật riêng của phiếu trả trước)."""
	ly, nhac = [], []
	if x.get("loai") not in LOAI_CHUYEN_LO:
		ly.append((CHAN, "Loại hồ sơ này không chuyển bằng lô chi."))
	ht = x.get("loai") == LOAI_HOAN_TIEN
	tt = x.get("trang_thai")
	if ht and tt == "Huy":
		ly.append((CHAN, "Phiếu hoàn đã bị từ chối. Bỏ khỏi lô."))
	elif tt == HS_DA_TRA:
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
	ly += kiem_hoa_don(x.get("hoa_don"))
	ly += list(x.get("ly_them") or [])
	nhac += list(x.get("nhac_them") or [])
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
	if ht:
		ly += kiem_tk_khach(x.get("stk"), x.get("ngan_hang_chuan"), x.get("ncc_khac"))
	else:
		ly += kiem_tk(x.get("stk"), x.get("ds_tk_ncc"), x.get("ncc_khac"), x.get("ngan_hang_chuan"), x["hom_nay"], cd,
			ai="người ứng" if hu else "nhà cung cấp")
	da_chi = float(x.get("da_chi") or 0)
	# Tiền đã ra đủ: chặn CHUYỂN lần hai, nhưng không chặn DUYỆT (anh Việt giữ
	# thứ tự linh hoạt: kế toán chuyển trước, giám đốc duyệt sau; Codex #721).
	da_ra = []
	if x.get("gop_lo"):
		# Anh Việt 16/12/2026: MB trừ cả lô một dòng. Tiền của lô đã ra thì
		# chặn chuyển lần hai bất kể dòng gộp có đúng tổng hay không.
		da_ra = [(CHAN, "Sao kê đã có dòng tiền ra gộp của lô (%s đ). Không chuyển lần hai." % tien_vn(x["gop_lo"]))]
	elif int(x.get("so_gd_chi") or 0):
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
	if x.get("loai") == LOAI_TRA_TRUOC:
		nhac.append("Khoản trả trước không có thư báo tự gửi: chuyển xong bấm Chia sẻ UNC.")
	elif ht:
		nhac.append("Ghi nhận xong, Sales nhận tin và lấy uỷ nhiệm chi trên phiếu hoàn để gửi khách.")
	elif not x.get("co_email") and not hu:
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


_MA_LO_RE = None


def ma_lo_trong(mo_ta):
	"""Các mã lô LC-YYMMDD-NNN có trong một dòng sao kê. THUẦN.

	Anh Việt 16/12/2026: MB trừ cả lô MỘT dòng, nội dung "VAGABOND TT Lo
	LC-261216-001 16 GD ...", không mang mã APP từng hồ sơ. Ngăn cách giữa các
	khúc mã có thể là gạch, cách, chấm hoặc bị ngân hàng bỏ hẳn; sau ba số cuối
	không được là chữ số (khúc của một số dài hơn)."""
	import re

	global _MA_LO_RE
	if _MA_LO_RE is None:
		_MA_LO_RE = re.compile(r"LC[\s.\-_/]{0,2}(\d{6})[\s.\-_/]{0,2}(\d{3})(?!\d)", re.I)
	return {"LC-%s-%s" % (a, b) for a, b in _MA_LO_RE.findall(str(mo_ta or ""))}


def ref_trong(*chu):
	"""Các số tham chiếu lô của MB (đúng 18 chữ số) có trong nội dung, tham chiếu. THUẦN.
	Số này in trên cả dòng sao kê, bảng kết quả lô và từng tờ uỷ nhiệm chi của lô."""
	import re

	return {x for c in chu for x in re.findall(r"(?<!\d)\d{18}(?!\d)", str(c or ""))}


def so_lenh_trong(mo_ta):
	"""Số lệnh MB ghi trong nội dung dòng gộp: "... Lo LC-261216-001 DOT 2 2 GD ..." ra 2.
	THUẦN. Không có, hay có hơn một số khác nhau, thì None."""
	import re

	ds = {int(x) for x in re.findall(r"(?<!\d)(\d{1,3})\s*GD\b", str(mo_ta or ""), re.I)}
	return ds.pop() if len(ds) == 1 else None


CACH_CHIA_TOI_DA = 200000


def xep_nhieu_dong(dong, gop):
	"""Lô chuyển trên MB làm nhiều đợt, mỗi đợt một dòng tiền ra. THUẦN.

	dong: [{ho_so, so_tien}]; gop: [{name, tien, so_lenh}]. Trả {ho_so: tên dòng}
	khi có ĐÚNG MỘT cách xếp mọi hồ sơ vào các dòng mà dòng nào cũng khớp cả số
	lệnh lẫn số tiền. Không cách nào, nhiều cách (hai hồ sơ cùng số tiền ở hai
	đợt), thiếu số lệnh, hay quá nhiều tổ hợp thì trả {}: máy không đoán."""
	from itertools import combinations
	from math import comb

	if any(not g.get("so_lenh") for g in gop) or sum(g["so_lenh"] for g in gop) != len(dong):
		return {}
	gop = sorted(gop, key=lambda g: g["so_lenh"])
	dem, con = 1, len(dong)
	for g in gop[:-1]:
		dem *= comb(con, g["so_lenh"])
		con -= g["so_lenh"]
	if dem > CACH_CHIA_TOI_DA:
		return {}
	cach = []

	def xep(i, con_lai, da):
		if i == len(gop):
			cach.append(da)
			return
		g = gop[i]
		for bo in combinations(con_lai, g["so_lenh"]):
			if len(cach) > 1:
				return
			if abs(sum(float(dong[j].get("so_tien") or 0) for j in bo) - float(g["tien"])) <= DUNG_SAI:
				xep(i + 1, [j for j in con_lai if j not in bo], dict(da, **{dong[j]["ho_so"]: g["name"] for j in bo}))

	xep(0, list(range(len(dong))), {})
	return cach[0] if len(cach) == 1 else {}


def _chia_nhieu_dong(dong, gop, hong=None):
	"""`chia_gop` khi sao kê có nhiều dòng tiền ra mang mã lô. THUẦN.

	28/12/2026: lô 20 lệnh chuyển làm hai đợt, 18 rồi 2, máy báo lệch oan cho cả lô.
	Cộng các dòng đúng tổng các lệnh thì tiền đã ra đủ (`du_tong`). Xếp được duy nhất
	từng hồ sơ vào từng dòng thì "khop"; không thì vẫn "lech", kế toán chọn dòng tay."""
	tien = sum(float(g.get("tien") or 0) for g in gop)
	cho = [d for d in dong or [] if not int(d.get("so_gd_rieng") or 0) and d["ho_so"] not in set(hong or [])]
	du = abs(tien - sum(float(d.get("so_tien") or 0) for d in cho)) <= DUNG_SAI
	bt_cua = xep_nhieu_dong(cho, gop) if du else {}
	dau = "Lô chuyển làm %d đợt, tổng %s đ, đúng tổng các lệnh. " % (len(gop), tien_vn(tien))
	if bt_cua:
		cau = dau + "Bấm Ghi nhận các dòng đã khớp để máy tách đúng số từng hồ sơ."
	elif du:
		cau = dau + "Chưa xác định được hồ sơ nào thuộc đợt nào, kế toán chọn dòng sao kê trong từng hồ sơ."
	else:
		cau = "Sao kê có %d dòng tiền ra mang mã lô, tổng %s đ. Máy không tự tách, kế toán đối chiếu tay từng hồ sơ." % (len(gop), tien_vn(tien))
	return {"bt": "", "tien": tien, "ket_qua": "khop" if bt_cua else "lech", "ho_so": list(bt_cua), "bt_cua": bt_cua,
		"so_dong": len(gop), "du_tong": [d["ho_so"] for d in cho] if du else [], "cau": cau}


def chia_gop(dong, gop, thanh_cong=None, hong=None):
	"""Gán dòng tiền ra GỘP của lô cho các hồ sơ. THUẦN.

	dong: list dict {ho_so, so_tien, so_gd_rieng} theo thứ tự lô; so_gd_rieng
	là số dòng sao kê mang mã APP riêng của hồ sơ. gop: list dict {name, tien}
	các dòng sao kê tiền ra mang mã lô.
	Trả {bt, tien, ket_qua, cau, ho_so}:
	  ket_qua "" (không có dòng gộp), "khop" (đúng một dòng, đúng tổng lô: gán
	  cho mọi hồ sơ chưa có dòng riêng, mỗi hồ sơ đúng số của nó), "lech" (máy
	  không tự tách, kế toán đối chiếu tay). Tổng lệch (MB trừ kèm phí, lô
	  chuyển thiếu dòng) thì không đoán.
	bt_cua: {hồ sơ: dòng sao kê của nó}, nơi ghi nhận đọc dòng từ đây. Nhiều dòng
	gộp thì theo `_chia_nhieu_dong`; hong: hồ sơ có lệnh MB báo hỏng."""
	gop = list(gop or [])
	if not gop:
		return {"bt": "", "tien": 0.0, "ket_qua": "", "cau": "", "ho_so": [], "bt_cua": {}}
	tien = sum(float(g.get("tien") or 0) for g in gop)
	if len(gop) > 1:
		return _chia_nhieu_dong(dong, gop, hong)
	if thanh_cong is not None:
		# Có bảng kết quả MB: chỉ các lệnh MB báo thành công, đã trừ tiền mới
		# nằm trong dòng gộp; lệnh hỏng không được gán tiền.
		dong = [d for d in dong or [] if d["ho_so"] in set(thanh_cong)]
	tong = sum(float(d.get("so_tien") or 0) for d in dong or [])
	if abs(tien - tong) > DUNG_SAI:
		return {"bt": gop[0].get("name") or "", "tien": tien, "ket_qua": "lech", "ho_so": [], "bt_cua": {},
			"cau": "Dòng tiền ra gộp của lô %s đ khác tổng %s %s đ. Máy không tự tách, kế toán đối chiếu tay từng hồ sơ." % (
				tien_vn(tien), "lô" if thanh_cong is None else "các lệnh MB báo thành công", tien_vn(tong))}
	bt = gop[0].get("name") or ""
	khop = [d["ho_so"] for d in dong or [] if not int(d.get("so_gd_rieng") or 0)]
	return {"bt": bt, "tien": tien, "ket_qua": "khop", "ho_so": khop, "bt_cua": dict.fromkeys(khop, bt),
		"cau": "Sao kê có một dòng tiền ra gộp cả lô %s đ, đúng tổng %s. Bấm Ghi nhận các dòng đã khớp để máy tách đúng số từng hồ sơ." % (
			tien_vn(tien), "lô" if thanh_cong is None else "các lệnh MB báo thành công")}


def xep_theo_ref(dong, gop, kq):
	"""Xếp hồ sơ vào dòng tiền ra theo số tham chiếu MB. THUẦN.

	kq: kết quả MB đang lưu của lô (bảng kết quả hay các tờ UNC, chia theo số tham chiếu).
	Một dòng sao kê chỉ được tách khi các lệnh MB đã trả mang đúng số tham chiếu của nó
	cộng lại đúng số tiền của dòng. Trả (bt_cua {ho_so: dòng}, tên các dòng đã rõ, nghi):
	nghi là hồ sơ có trong dòng đã rõ mà số trên lô khác số MB chuyển, hay nằm ở hai lần
	chuyển: tiền đã ra nhưng máy không gán."""
	theo = bang_theo_dot(kq)
	lo = {d["ho_so"]: float(d.get("so_tien") or 0) for d in dong or [] if not int(d.get("so_gd_rieng") or 0)}
	xong = {ref: [x for x in b.get("dong") or [] if x.get("ok")] for ref, b in theo.items() if ref}
	lan = {}
	for ds in xong.values():
		for x in ds:
			lan[x.get("app")] = lan.get(x.get("app"), 0) + 1
	bt_cua, ro, nghi = {}, [], []
	for g in gop or []:
		chung = [x for x in g.get("refs") or [] if x in xong]
		if len(chung) != 1 or sum(1 for k in gop if chung[0] in (k.get("refs") or [])) != 1:
			continue
		ds = xong[chung[0]]
		if not ds or any(x.get("tien") is None for x in ds) or abs(sum(float(x["tien"]) for x in ds) - float(g.get("tien") or 0)) > DUNG_SAI:
			continue
		ro.append(g["name"])
		for x in ds:
			if x.get("app") not in lo:
				continue
			if lan[x["app"]] == 1 and abs(float(x["tien"]) - lo[x["app"]]) <= DUNG_SAI:
				bt_cua[x["app"]] = g["name"]
			else:
				nghi.append(x["app"])
	return bt_cua, ro, [x for x in dict.fromkeys(nghi) if x not in bt_cua]


def chia_gop_dot(dong, gop, kq, thanh_cong=None, hong=None):
	"""`chia_gop`, xếp theo số tham chiếu MB trước. THUẦN.

	Đợt nào đã rõ thì gán đợt đó, không đợi đợt khác; phần còn lại mới chia theo tổng
	tiền. Thêm hai khoá: nghi (tiền đã ra mà máy không gán, xem `xep_theo_ref`) và
	tien_con (tổng các dòng chưa biết của hồ sơ nào)."""
	gop = list(gop or [])
	bt_cua, ro, nghi = xep_theo_ref(dong, gop, kq)
	if not ro:
		return chia_gop(dong, gop, thanh_cong, hong)
	bo = set(bt_cua) | set(nghi) | set(hong or [])
	con = [g for g in gop if g["name"] not in ro]
	r = chia_gop([d for d in dong if d["ho_so"] not in bo and not int(d.get("so_gd_rieng") or 0)], con)
	tien = sum(float(g.get("tien") or 0) for g in gop)
	bt_cua = dict(bt_cua, **r["bt_cua"])
	xong = r["ket_qua"] != "lech" and not nghi
	cau = "Sao kê có %d dòng tiền ra của lô, tổng %s đ. " % (len(gop), tien_vn(tien))
	if bt_cua:
		cau += "Máy đã xếp đúng %d hồ sơ, bấm Ghi nhận các dòng đã khớp. " % len(bt_cua)
	if r["ket_qua"] == "lech":
		cau += "Còn %d dòng, %s đ chưa biết của hồ sơ nào: tải tệp zip UNC của lần chuyển đó. " % (len(con), tien_vn(r["tien"]))
	if nghi:
		cau += "%d hồ sơ có số trên lô khác số MB đã chuyển, kế toán đối chiếu tay." % len(nghi)
	return {"bt": gop[0]["name"] if len(gop) == 1 else "", "tien": tien, "ket_qua": "khop" if xong else "lech", "ho_so": list(bt_cua),
		"bt_cua": bt_cua, "so_dong": len(gop) if len(gop) > 1 else 0, "du_tong": r.get("du_tong") or [], "nghi": nghi,
		"tien_con": r["tien"], "cau": cau.strip()}


def bang_tu_unc(uncs, cu=None):
	"""Dựng bảng kết quả của một lần chuyển từ các tờ UNC cùng số tham chiếu. THUẦN.

	MB chỉ ra uỷ nhiệm chi cho lệnh đã trừ tiền, nên zip UNC thay được bảng kết quả.
	cu: bảng đang lưu của lần đó; là bảng thật thì giữ nguyên, là bảng dựng từ UNC thì
	thêm tờ mới. Không có tổng, ngày tạo lệnh: thiếu tờ thì tổng không khớp dòng sao kê
	nên máy không gán, và ngày chi theo sao kê."""
	if cu and not cu.get("tu_unc"):
		return cu
	theo = {x.get("ft") or x.get("app"): x for x in (cu or {}).get("dong") or []}
	for u in uncs or []:
		if u.get("app") or u.get("ft"):
			theo[u.get("ft") or u["app"]] = {"app": u.get("app") or "", "tien": u.get("tien"), "ok": True,
				"trang_thai": "Thành công, đã trừ tiền", "ft": u.get("ft") or ""}
	return {"ref": (uncs[0].get("ref") if uncs else (cu or {}).get("ref")) or "", "tong": None, "so_gd": None, "ngay_tao": "",
		"dong": list(theo.values()), "tu_unc": 1}


def so_unc_thieu(ds_ho_so, gop, co_unc, hong=()):
	"""Lô đã có tiền ra mà còn thiếu bao nhiêu tờ UNC. THUẦN.

	Đếm theo số lệnh ngân hàng ghi ở các dòng tiền ra (đợt chưa chuyển thì chưa đòi);
	dòng không ghi số lệnh thì tính cả lô. Lệnh MB báo hỏng không đòi UNC."""
	if not gop:
		return 0
	can = [x for x in ds_ho_so if x not in set(hong)]
	da_chuyen = sum(g["so_lenh"] for g in gop) if all(g.get("so_lenh") for g in gop) else len(can)
	return max(0, min(da_chuyen, len(can)) - sum(1 for x in can if x in set(co_unc)))


def _gon(chu):
	"""Chữ thường, bỏ dấu, gộp khoảng trắng: để so chữ trên tệp MB. THUẦN."""
	import re
	import unicodedata

	t = unicodedata.normalize("NFD", str(chu or ""))
	t = "".join(c for c in t if unicodedata.category(c) != "Mn").replace("đ", "d").replace("Đ", "D")
	return re.sub(r"\s+", " ", t).strip().lower()


def _so_mb(chu):
	"""Số tiền MB in "1,969,920.00" hoặc "5,832,000". THUẦN."""
	try:
		return float(str(chu or "").replace(",", ""))
	except ValueError:
		return None


def _ma_app_mb(chu):
	"""Mã hồ sơ trong nội dung MB: "VAGABOND APP 261216 000358" ra
	APP-261216-000358. THUẦN. Trả "" khi không có hoặc có hơn một mã."""
	import re

	ds = {"APP-%s-%s" % (a, b) for a, b in re.findall(r"APP[\s.\-_]*(\d{6})[\s.\-_]*(\d{6})(?!\d)", str(chu or ""), re.I)}
	# Phiếu hoàn tiền khách mang mã HT. Có mã APP thì theo APP: chữ HT khi đó chỉ là tên người nhận.
	ds = ds or ma_hoan(chu)
	return ds.pop() if len(ds) == 1 else ""


def ma_hoan(chu):
	"""Các mã phiếu hoàn tiền HT-YYMMDD-NNNNNN trong một dòng chữ. THUẦN. Ngân hàng có thể bỏ hay đổi gạch."""
	import re

	return {"HT-%s-%s" % x for x in re.findall(r"(?<![A-Za-z])HT[\s.\-_]*(\d{6})[\s.\-_]*(\d{6})(?!\d)", str(chu or ""), re.I)}


def doc_bang_lo(chu):
	"""Đọc chữ của tệp "Thông tin chi tiết giao dịch lô" BIZ MBBank. THUẦN.

	Anh Việt 16/12/2026: MB không gửi bảng này qua email, kế toán tải tay.
	Mỗi lệnh kết thúc bằng mã bút toán FT; trong đoạn của lệnh: số tiền là số
	có hai số lẻ đứng đầu, mã APP trong chi tiết thanh toán, trạng thái giao
	dịch và trạng thái hạch toán. KHÔNG giữ số tài khoản, tên người nhận.
	Trả {ref, tong, so_gd, ngay_tao (YYYY-MM-DD hoặc ""), dong: [{stt, app, tien, ok, trang_thai, ft}]}."""
	import re

	t = str(chu or "")
	m = re.search(r"Ref\s*No\.?\)?\s*(\d{12,})", t)
	ref = m.group(1) if m else ""
	m = re.search(r"Total amount of bulk in number\)\s*([\d,]+(?:\.\d+)?)", t, re.I)
	tong = _so_mb(m.group(1)) if m else None
	m = re.search(r"number of transactions in bulk\)\s*(\d+)", t, re.I)
	so_gd = int(m.group(1)) if m else None
	# Ngày khởi tạo lệnh lô trên MB: ngày ghi sổ chi (anh Việt 16/12/2026: kế
	# toán thường tải tệp hôm sau, ngày chi vẫn là ngày tạo lệnh).
	m = re.search(r"Date of creating\s*transaction\)\s*(\d{1,2})[-/.](\d{1,2})[-/.](\d{4})", t, re.I)
	ngay_tao = "%s-%02d-%02d" % (m.group(3), int(m.group(2)), int(m.group(1))) if m else ""
	i = t.find("FT number)")
	than = t[i + len("FT number)"):] if i >= 0 else t
	dong, dau = [], 0
	for f in re.finditer(r"FT\d{8,}", than):
		doan = than[dau:f.start()]
		dau = f.end()
		tien = re.findall(r"(?<![\d,.])(\d{1,3}(?:,\d{3})+\.\d{2}|\d+\.\d{2})(?![\d,])", doan)
		g = _gon(doan)
		if "khong thanh cong" in g or "that bai" in g:
			tt = "Không thành công"
		elif "thanh cong" in g:
			tt = "Thành công"
		else:
			tt = "Chưa rõ"
		da_tru = "da tru tien" in g
		m = re.match(r"\s*(\d{1,3})\s", doan)
		dong.append({"stt": int(m.group(1)) if m else len(dong) + 1, "app": _ma_app_mb(doan),
			"tien": _so_mb(tien[0]) if tien else None, "ok": tt == "Thành công" and da_tru,
			"trang_thai": tt + (", đã trừ tiền" if da_tru else ", chưa trừ tiền"), "ft": f.group(0)})
	return {"ref": ref, "tong": tong, "so_gd": so_gd, "ngay_tao": ngay_tao, "dong": dong}


def doc_unc_mb(chu):
	"""Đọc chữ một tờ uỷ nhiệm chi lẻ BIZ MBBank (tệp zip của lô). THUẦN.
	Trả {app, tien, ft, ref}."""
	import re

	t = str(chu or "")
	ft = re.findall(r"FT\d{8,}", t)
	tien = [v for v in (_so_mb(x) for x in re.findall(r"(\d{1,3}(?:,\d{3})+|\d+)\s*VND", t)) if v]
	ref = re.findall(r"(?<!\d)(\d{18})(?!\d)", t)
	return {"app": _ma_app_mb(t), "tien": max(tien) if tien else None, "ft": ft[0] if len(set(ft)) == 1 else "",
		"ref": ref[0] if len(set(ref)) == 1 else ""}


ZIP_UNC_LO_TOI_DA_MB = 30


def la_zip(ten):
	"""Tên tệp là zip (BIZ MBBank tải UNC cả lô thành .zip). THUẦN."""
	return str(ten or "").strip().lower().endswith(".zip")


def kiem_zip_unc_lo(ten, so_byte):
	"""Tệp zip UNC cả lô có nhận được không. THUẦN. Trả câu lỗi hoặc rỗng.
	Zip nhận tới ZIP_UNC_LO_TOI_DA_MB (PDF, ảnh vẫn 12 MB như UNC từng hồ sơ)."""
	try:
		n = int(so_byte or 0)
	except Exception:
		n = 0
	if not la_zip(ten):
		return "Tệp %s không phải tệp zip." % (ten or "")
	if n <= 0:
		return "Tệp zip rỗng. Tải lại tệp zip UNC của lô từ BIZ MBBank."
	if n > ZIP_UNC_LO_TOI_DA_MB * 1024 * 1024:
		return "Tệp zip nặng %s MB, quá %d MB nên máy không nhận. Tải UNC của lô thành nhiều phần từ BIZ MBBank." % (
			"{:.1f}".format(n / 1024.0 / 1024.0), ZIP_UNC_LO_TOI_DA_MB)
	return ""


def doi_chieu_mb(dong, bang, uncs):
	"""Đối chiếu kết quả MB với các lệnh của lô. THUẦN.

	dong: [{ho_so, so_tien}] của lô. bang: kết quả doc_bang_lo hoặc None.
	uncs: [doc_unc_mb + {idx}] các tờ UNC lẻ.
	Trả {thanh_cong: [ho_so], loi: [{ho_so, cau}], ngoai_lo: [cau], tong_loi:
	cau, unc: [{ho_so, idx, ft}], unc_bo: [cau]}. Lệnh chỉ "thành công" khi MB
	ghi Thành công VÀ Đã trừ tiền VÀ đúng số tiền của lô."""
	lo = {d["ho_so"]: float(d.get("so_tien") or 0) for d in dong or []}
	ra = {"thanh_cong": [], "loi": [], "ngoai_lo": [], "tong_loi": "", "unc": [], "unc_bo": []}
	if bang:
		theo = {}
		for r in bang.get("dong") or []:
			theo.setdefault(r.get("app") or "", []).append(r)
		for ten, tien in lo.items():
			ds = theo.get(ten) or []
			if len(ds) != 1:
				ra["loi"].append({"ho_so": ten, "cau": "Bảng kết quả MB không có lệnh này." if not ds else
					"Bảng kết quả MB có %d lệnh mang mã này." % len(ds)})
			elif ds[0].get("tien") is None or abs(ds[0]["tien"] - tien) > DUNG_SAI:
				ra["loi"].append({"ho_so": ten, "cau": "MB ghi %s đ, lô ghi %s đ." % (tien_vn(ds[0].get("tien") or 0), tien_vn(tien))})
			elif not ds[0].get("ok"):
				ra["loi"].append({"ho_so": ten, "cau": "MB báo lệnh %s." % ds[0].get("trang_thai", "").lower()})
			else:
				ra["thanh_cong"].append(ten)
		for app, ds in theo.items():
			if app not in lo:
				ra["ngoai_lo"].append("Bảng MB có %d lệnh không thuộc lô này%s." % (len(ds), (" (" + app + ")") if app else ""))
		tong = sum(float(r.get("tien") or 0) for r in bang.get("dong") or [])
		if bang.get("tong") is not None and abs(float(bang["tong"]) - tong) > DUNG_SAI:
			ra["tong_loi"] = "Máy đọc được %s đ trên các dòng, đầu bảng MB ghi %s đ: tệp đọc thiếu, kế toán xem lại tệp." % (
				tien_vn(tong), tien_vn(bang["tong"]))
		elif bang.get("so_gd") is not None and int(bang["so_gd"]) != len(bang.get("dong") or []):
			ra["tong_loi"] = "Máy đọc được %d lệnh, đầu bảng MB ghi %d lệnh: kế toán xem lại tệp." % (
				len(bang.get("dong") or []), int(bang["so_gd"]))
	for u in uncs or []:
		ten = u.get("app") or ""
		if ten not in lo:
			ra["unc_bo"].append("Tờ UNC %s không thuộc lô này." % (u.get("ft") or ten or "?"))
		elif u.get("tien") is None or abs(float(u["tien"]) - lo[ten]) > DUNG_SAI:
			ra["unc_bo"].append("Tờ UNC của %s ghi %s đ, lô ghi %s đ: không đính." % (ten, tien_vn(u.get("tien") or 0), tien_vn(lo[ten])))
		else:
			ra["unc"].append({"ho_so": ten, "idx": u.get("idx"), "ft": u.get("ft") or ""})
	return ra


def bang_cua_lo_khac(ds_ho_so, bang):
	"""Bảng kết quả MB đọc được mã hồ sơ mà KHÔNG mã nào thuộc lô: tải nhầm bảng của
	lô khác (28/12/2026). THUẦN. Trùng ít nhất một mã thì vẫn là bảng của lô."""
	ma = {r.get("app") for r in (bang or {}).get("dong") or [] if r.get("app")}
	return bool(ma) and not ma & set(ds_ho_so or [])


def tach_bang_nham(ds_ho_so, ds_bang):
	"""(bảng của lô, bảng tải nhầm). THUẦN. Xét TỪNG bảng của lượt tải: 28/12/2026 kế
	toán chọn hai bảng, bảng nhầm đọc sau đè mất bảng đúng mà máy không báo."""
	nham = [b for b in ds_bang if bang_cua_lo_khac(ds_ho_so, b)]
	return [b for b in ds_bang if b not in nham], nham


def gop_bang(ds_bang):
	"""Gộp các bảng kết quả MB của MỘT lô chuyển nhiều đợt thành một bảng. THUẦN.

	Chọn trùng một bảng (cùng số tham chiếu) chỉ tính một lần. Lệnh hỏng ở đợt trước,
	chuyển lại thành công ở đợt sau thì lấy lần thành công; thành công hai lần thì giữ
	cả hai để `doi_chieu_mb` báo. Các đợt khác ngày thì để trống ngày."""
	ds, co = [], set()
	for b in ds_bang or []:
		if not b.get("ref") or b["ref"] not in co:
			ds.append(b)
			co.add(b.get("ref"))
	if len(ds) < 2:
		return ds[0] if ds else None
	dong = [r for b in ds for r in b.get("dong") or []]
	xong = {r["app"] for r in dong if r.get("app") and r.get("ok")}
	bo = [r for r in dong if r.get("app") in xong and not r.get("ok")]
	tong, so_gd = [b.get("tong") for b in ds], [b.get("so_gd") for b in ds]
	ngay = {b.get("ngay_tao") or "" for b in ds}
	return {"ref": ds[-1].get("ref") or "", "refs": [b["ref"] for b in ds if b.get("ref")],
		"tong": None if None in tong else sum(tong) - sum(float(r.get("tien") or 0) for r in bo),
		"so_gd": None if None in so_gd else sum(so_gd) - len(bo),
		"ngay_tao": ngay.pop() if len(ngay) == 1 else "", "dong": [r for r in dong if r not in bo]}


COT_BANG_LUU = ("ref", "tong", "so_gd", "ngay_tao", "dong", "tu_unc")


def bang_theo_dot(kq, moi=()):
	"""Các bảng kết quả MB của lô, mỗi số tham chiếu (mỗi đợt chuyển) một bảng. THUẦN.

	29/12/2026: tải bảng 18 lệnh rồi tải tiếp bảng 2 lệnh của đợt hai thì máy ghi đè,
	mất 18 lệnh trước. kq: kết quả đang lưu, bản lưu cũ chỉ giữ một bảng; moi: các bảng
	vừa tải. Tải lại đúng một đợt thì thay bảng của đợt đó, đợt khác giữ nguyên."""
	kq = kq or {}
	ra = dict(kq.get("bang_theo") or ({kq.get("ref") or "": kq} if isinstance(kq.get("dong"), list) else {}))
	for b in moi:
		ra.pop(b.get("ref") or "", None)
		ra[b.get("ref") or ""] = b
	return {k: {c: b.get(c) for c in COT_BANG_LUU} for k, b in ra.items()}


def mb_theo_lo(dong, kq):
	"""Đối chiếu LẠI bảng kết quả MB đã lưu với số tiền HIỆN TẠI của lô. THUẦN.

	Kết quả lưu lúc tải bảng có thể cũ: hồ sơ bị trả lại, sửa tiền rồi duyệt
	lại thì danh sách "thành công" lưu sẵn không còn đúng (Codex #815). Mọi chỗ
	dùng kết quả MB (chia dòng gộp, màn, ghi nhận) đi qua hàm này, không đọc
	thẳng thanh_cong, loi đã lưu. Chưa có bảng thì None."""
	if not kq or not isinstance(kq.get("dong"), list):
		return None
	return doi_chieu_mb(dong, {"dong": kq["dong"], "tong": kq.get("tong"), "so_gd": kq.get("so_gd")}, [])


def mb_hien(dong, kq, nhieu_dot=False):
	"""`mb_theo_lo` để hiện trên màn. THUẦN. Lô chuyển nhiều đợt, hay mới có UNC của một
	phần: lệnh chưa có trong kết quả đang lưu không phải là lỗi."""
	mb = mb_theo_lo(dong, kq) or {}
	if mb and (nhieu_dot or kq.get("tu_unc") or len(kq.get("refs") or []) > 1):
		co_lenh = {r.get("app") for r in kq.get("dong") or []}
		mb["loi"] = [x for x in mb["loi"] if x["ho_so"] in co_lenh]
	return mb


def ngay_chi_lo(kq_mb, nhieu_dot=False):
	"""Ngày ghi sổ chi cho hồ sơ của lô khi có bảng kết quả MB. THUẦN.

	Anh Việt 16/12/2026: tệp kết quả MB thường tải hôm sau, nên ngày chi lấy
	theo ngày tạo lệnh trên MB, không theo ngày bấm. Chưa có bảng thì None:
	thân ghi nhận tự lấy ngày dòng sao kê đã đối chiếu (v858
	tu_ghi_nhan_app.ngay_chi_that), không tính ngày lần hai ở đây."""
	if nhieu_dot:
		# Mỗi đợt một ngày, bảng đang lưu chỉ là của một đợt.
		return None
	n = str((kq_mb or {}).get("ngay_tao") or "").strip()[:10]
	return n or None


def ngay_chi_ho_so(kq_mb, ho_so, nhieu_dot=False):
	"""Ngày chi của MỘT hồ sơ: ngày tạo lệnh của đúng lần chuyển có hồ sơ đó. THUẦN.
	Lần chuyển chỉ có UNC, chưa có bảng, hay hồ sơ ở hai lần thì None (theo sao kê)."""
	ds = [b for b in ((kq_mb or {}).get("bang_theo") or {}).values()
		if any(x.get("ok") and x.get("app") == ho_so for x in b.get("dong") or [])]
	return ngay_chi_lo(ds[0]) if len(ds) == 1 else ngay_chi_lo(kq_mb, nhieu_dot or len(ds) > 1)


def gop_vao_sepay(sp, dong, g):
	"""Gộp kết quả dòng gộp vào bảng tiền ra theo hồ sơ. THUẦN.

	sp: {ho_so: {chi, so_gd}} từ dòng mang mã APP. Hồ sơ được gán dòng gộp
	(khop) nhận đúng số của nó; dòng gộp lệch thì hồ sơ chưa có dòng riêng
	nhận cả dòng gộp để màn hiện "Cần đối chiếu". Mọi hồ sơ được chạm mang
	"gop" để luật chặn chuyển lần hai nói đúng lý do. Nhiều dòng gộp cộng đúng
	tổng mà chưa tách được thì mang thêm "du" (số đợt) và "tren_lo" (số của hồ sơ
	lúc lập lô): tiền đã ra đủ theo số đó."""
	ra = {k: dict(v) for k, v in (sp or {}).items()}
	if not g or not g.get("ket_qua"):
		return ra
	for d in dong or []:
		ten = d["ho_so"]
		if ra.get(ten, {}).get("so_gd"):
			continue
		if ten in g["ho_so"]:
			ra[ten] = {"chi": float(d.get("so_tien") or 0), "so_gd": 1, "gop": g["tien"]}
		elif ten in (g.get("nghi") or []):
			ra[ten] = {"chi": g["tien"], "so_gd": 1, "gop": g["tien"]}
		elif g["ket_qua"] == "lech" and g.get("tien_con", 1):
			if g.get("du_tong") and ten not in g["du_tong"]:
				continue
			ra[ten] = {"chi": g["tien"], "so_gd": 1, "gop": g["tien"]}
			if g.get("du_tong"):
				ra[ten].update(du=g["so_dong"], tren_lo=float(d.get("so_tien") or 0))
	return ra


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

from vagabond import ten_ho_so as ths  # noqa: E402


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


LOAI_TK_CHO_NHAP = "Stock Received But Not Billed"


def _duyet_gia(ghi_chu, d, p, bp):
	"""{bo_phan, ngay} người đã duyệt lệch giá của dòng d, hoặc None. bp: bộ phận đã đọc trong lượt này."""
	if not ghi_chu:
		return None
	from vagabond.chuong import ten_phong_ban
	from vagabond.doi_chieu_mua import lech_gia_da_duyet
	from vagabond.nguoi_dung import _bo_phan_cua
	x = lech_gia_da_duyet(ghi_chu, d.idx, d.rate, p.get("rate"))
	if not x:
		return None
	if x["ai"] not in bp:
		bp[x["ai"]] = ten_phong_ban(_bo_phan_cua(x["ai"]))
	return {"bo_phan": bp[x["ai"]], "ngay": x["ngay"]}


def _nhap_cua(ds_hd):
	"""Từng dòng hoá đơn có nối phiếu nhập, kèm tổng mọi hoá đơn cùng dòng; hoá
	đơn có hàng nhập kho mà chưa nối phiếu nhập thì một mục co_nhap = 0.

	Đồ ăn, sửa chữa, in ấn, dịch vụ ghi thẳng chi phí không bao giờ có phiếu nhập
	(anh Việt 28/12/2026) nên không có mục nào: chỉ dòng treo ở tài khoản chờ phiếu
	nhập mới là hàng phải nhập kho."""
	if not ds_hd:
		return []
	dong = frappe.get_all("Purchase Invoice Item", filters={"parent": ["in", list(ds_hd)], "pr_detail": ["is", "set"]},
		fields=["name", "parent", "idx", "item_code", "item_name", "rate", "stock_qty", "net_amount", "base_net_amount", "pr_detail"],
		order_by="parent asc, idx asc", limit_page_length=0)
	co = {d.parent for d in dong}
	con = [hd for hd in ds_hd if hd not in co]
	cho = set(frappe.get_all("Purchase Invoice Item", filters={"parent": ["in", con], "expense_account": ["in", frappe.get_all(
		"Account", filters={"account_type": LOAI_TK_CHO_NHAP}, pluck="name", limit_page_length=0)]}, pluck="parent", limit_page_length=0)) if con else set()
	ra = [{"hoa_don": hd, "co_nhap": 0} for hd in con if hd in cho]
	if not dong:
		return ra
	ma = sorted({d.pr_detail for d in dong})
	pr = {p.name: p for p in frappe.get_all("Purchase Receipt Item", filters={"name": ["in", ma]},
		fields=["name", "rate", "stock_qty", "net_amount", "is_free_item"], limit_page_length=0)}
	ghi_chu = {p.name: p.remarks for p in frappe.get_all("Purchase Invoice", filters={"name": ["in", sorted(co)], "remarks": ["like", "%Lệch giá dòng%"]},
		fields=["name", "remarks"], limit_page_length=0)}
	bp = {}
	moi = {}
	for r in frappe.get_all("Purchase Invoice Item", filters={"pr_detail": ["in", ma], "docstatus": 1},
			fields=["pr_detail", "stock_qty"], limit_page_length=0):
		moi[r.pr_detail] = moi.get(r.pr_detail, 0) + flt(r.stock_qty)
	for d in dong:
		p = pr.get(d.pr_detail) or {}
		o = {"dong": d.name, "hoa_don": d.parent, "co_nhap": 1, "mon": d.item_name, "sl_hd": flt(d.stock_qty), "tien_hd": flt(d.net_amount),
			"sl_nhap": flt(p.get("stock_qty")), "tien_nhap": flt(p.get("net_amount")), "sl_moi_hd": moi.get(d.pr_detail, 0),
			"hang_tang": cint(p.get("is_free_item")), "duyet": _duyet_gia(ghi_chu.get(d.parent), d, p, bp)}
		if nhap_chua_gia(o):
			o.update(_gia_truoc(d))
		ra.append(o)
	return ra


def _tt():
	from vagabond import lo_chi_tra_truoc
	return lo_chi_tra_truoc


def _ht():
	from vagabond import lo_chi_hoan_tien
	return lo_chi_hoan_tien


def _loai_ct(ten):
	if _ht().la_phieu(ten):
		return DT_HT
	return DT_PE if _tt().la_phieu(ten) else DT_HS


def _doc_ho_so(ten, loai_ct=None):
	"""Hồ sơ thanh toán, hoặc phiếu trả trước, phiếu hoàn tiền dựng thành dạng hồ sơ."""
	loai_ct = loai_ct or _loai_ct(ten)
	if loai_ct in (DT_PE, DT_HT):
		return (_tt() if loai_ct == DT_PE else _ht()).doc(ten)
	return frappe.get_doc(DT_HS, ten)


def _tt_ho_so(ten, loai_ct=None):
	"""Trạng thái hiện tại kiểu hồ sơ của một dòng."""
	loai_ct = loai_ct or _loai_ct(ten)
	if loai_ct in (DT_PE, DT_HT):
		return ((_tt() if loai_ct == DT_PE else _ht()).cho_man([ten]).get(ten) or {}).get("trang_thai")
	return frappe.db.get_value(DT_HS, ten, "trang_thai")


def _unc_cua(ten, loai_ct=None):
	"""Các tờ uỷ nhiệm chi đang đính trên hồ sơ, phiếu trả trước hay phiếu hoàn tiền."""
	loai_ct = loai_ct or _loai_ct(ten)
	if loai_ct in (DT_PE, DT_HT):
		return (_tt() if loai_ct == DT_PE else _ht()).unc_tho(ten)
	from vagabond.tra_tien_app import ds_unc_tho

	return ds_unc_tho(ten)


def _vet_ho_so(ten, cau, loai_ct=None):
	loai_ct = loai_ct or _loai_ct(ten)
	if loai_ct in (DT_PE, DT_HT):
		(_tt() if loai_ct == DT_PE else _ht()).vet(ten, cau)
	else:
		_hs()._ghi_vet(ten, cau)


def _gia_truoc(d):
	"""Giá lần mua gần nhất TRƯỚC hoá đơn của dòng d, theo đơn vị kho; ưu tiên cùng nhà cung cấp."""
	hd = frappe.db.get_value("Purchase Invoice", d.parent, ["supplier", "posting_date", "creation"], as_dict=True)
	r = frappe.db.sql(
		"""select i.stock_qty, i.base_net_amount, p.supplier, p.posting_date
		from `tabPurchase Invoice Item` i join `tabPurchase Invoice` p on p.name = i.parent
		where p.docstatus = 1 and p.is_return = 0 and i.stock_qty > 0 and i.base_net_amount > 0
		and i.item_code = %(mon)s and p.name != %(hd)s and p.posting_date >= %(tu)s
		and (p.posting_date < %(ngay)s or (p.posting_date = %(ngay)s and p.creation < %(luc)s))
		order by (p.supplier = %(ncc)s) desc, p.posting_date desc, p.creation desc limit 1""",
		{"mon": d.item_code, "hd": d.parent, "ncc": hd.supplier, "ngay": hd.posting_date, "luc": hd.creation,
			"tu": frappe.utils.add_days(hd.posting_date, -SO_NGAY_GIA)}, as_dict=True)
	if not r:
		return {}
	return {"gia_truoc": flt(r[0].base_net_amount) / flt(r[0].stock_qty), "ngay_truoc": getdate(r[0].posting_date),
		"ncc_khac_truoc": 1 if r[0].supplier != hd.supplier else 0}


def _trung(doc, so_tien):
	if doc.get("loai") == LOAI_HOAN_TIEN:
		# Hoàn trùng do máy soát phiếu xét (soat_hoan_tien), theo khách và hoá đơn.
		return []
	hang = frappe.get_all(DT_HS, filters={
		"nha_cung_cap": doc.nha_cung_cap, "name": ["!=", doc.name],
		"trang_thai": ["not in", ["Huy", "Tu choi"]],
		"ngay": [">=", frappe.utils.add_days(nowdate(), -SO_NGAY_TRUNG)],
	}, fields=["name", "con_lai", "tong_tien"], limit_page_length=0)
	ra = {h.name for h in hang if abs(flt(h.con_lai if h.con_lai is not None else h.tong_tien) - flt(so_tien)) <= DUNG_SAI}
	# v1026: so chéo với phiếu chi (trả trước), để một khoản không đi hai đường.
	return sorted(ra | set(_tt().trung(doc.nha_cung_cap, doc.name, so_tien)))


def _dong_tep(doc):
	"""Một dòng tệp MB của hồ sơ: dữ liệu đã làm sạch đúng như sẽ lên tệp."""
	from vagabond import ngan_hang as nh

	hs = _hs()
	if doc.get("loai") in (LOAI_TRA_TRUOC, LOAI_HOAN_TIEN):
		phai, loi = flt(doc.con_lai), ""
	else:
		try:
			so = hs._so_phai_chuyen(doc, hs._do_chinh_xac())
			phai, loi = so["con"], ""
		except Exception as e:
			phai, loi = None, str(e)[:200]
	so_tien = phai if phai is not None else flt(doc.con_lai if doc.con_lai is not None else doc.tong_tien)
	kq = nh.khop_ten(doc.ngan_hang_nhan, nh.doc_danh_muc()) if doc.ngan_hang_nhan else {}
	chuan = kq.get("ten") or ""
	r, nhac = nh.dong_mb(1, doc.stk_nhan, doc.ten_nhan or doc.ten_ncc, chuan or doc.ngan_hang_nhan, so_tien,
		doc.noi_dung if doc.get("loai") == LOAI_HOAN_TIEN else hs._noi_dung_ck(doc))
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
		if doc.get("loai") in (LOAI_TRA_TRUOC, LOAI_HOAN_TIEN):
			cty, so_cai = doc.company, doc.paid_from
		else:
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
	ly_them, nhac_them = _ht().soat(doc.name) if doc.loai == LOAI_HOAN_TIEN else (doc.get("ly_them") or [], doc.get("nhac_them") or [])
	return {
		"trang_thai": doc.trang_thai, "loai": doc.loai or LOAI_NCC, "so_tien": tep["so_tien"],
		"phai_chuyen": tep["phai"], "loi_phai_chuyen": tep["loi_phai"],
		"hoa_don": hoa_don, "khoan_khong_hd": khong_hd, "khoan_chung_tu": chung_tu, "nhap": _nhap_cua(list(ds_hd)),
		"nguon": nguon, "loi_nguon": loi_nguon, "nguon_lo": nguon_lo, "ten_nguon_lo": ten_nguon_lo,
		"stk": tep["so_tk"], "ds_tk_ncc": _tk_ncc(doc.nha_cung_cap) if doc.nha_cung_cap else [], "ncc_khac": _ncc_khac(tep["so_tk"], doc.nha_cung_cap or ""),
		"ngan_hang_chuan": tep["chuan"], "nhac_nh": tep.get("nhac_nh") or [], "da_chi": sp.get("chi"), "so_gd_chi": sp.get("so_gd"),
		"gop_lo": sp.get("gop"),
		"lo_khac": _lo_khac(doc.name, tru_ma), "trung": _trung(doc, tep["so_tien"]),
		"nhac_mb": tep["nhac"], "ma_mat": not co_ma(tep["noi_dung"], doc.name),
		"co_email": bool((doc.get("email_ncc") or "").strip()), "hom_nay": getdate(nowdate()),
		"ly_them": ly_them, "nhac_them": nhac_them,
	}


def _refs(ref):
	"""Danh sách số tham chiếu từ một số, danh sách số, hoặc kết quả MB đã lưu. THUẦN."""
	if isinstance(ref, dict):
		ref = ref.get("refs") or ref.get("ref")
	return [str(x) for x in ([ref] if isinstance(ref, str) else ref or []) if x]


def cua_lo(h, ma, refs):
	"""Dòng tiền ra h có phải của lô ma: mang mã lô, hay mang một số tham chiếu đã
	lưu của lô (dòng có khi chỉ ghi số tham chiếu). THUẦN. Mọi nơi hỏi qua đây."""
	import re

	chu = [str(h.get("description") or ""), str(h.get("reference_number") or "")]
	return any(ma in ma_lo_trong(c) for c in chu) or any(
		re.search(r"(?<!\d)%s(?!\d)" % re.escape(x), c) for x in refs for c in chu)


def _sao_ke_gop(refs, tu_ngay=None, ds_bt=None):
	"""Dòng tiền ra đã ghi sổ có thể của lô chi: có chữ LC hay một số tham chiếu trong
	refs. Người gọi lọc đúng lô bằng cua_lo. ds_bt: chỉ đọc trong các dòng này."""
	dk, ts = ["description like %s", "reference_number like %s"], ["%LC%", "%LC%"]
	for x in refs:
		dk += ["description like %s", "reference_number like %s"]
		ts += ["%" + x + "%", "%" + x + "%"]
	them = ""
	if tu_ngay:
		them += " and date >= %s"
		ts.append(tu_ngay)
	if ds_bt is not None:
		if not ds_bt:
			return []
		them += " and name in %s"
		ts.append(tuple(ds_bt))
	return frappe.db.sql(
		"""select name, description, reference_number, withdrawal, date, bank_account
		from `tabBank Transaction`
		where docstatus = 1 and withdrawal > 0 and ifnull(deposit, 0) = 0
		and (""" + " or ".join(dk) + ")" + them,
		tuple(ts), as_dict=True,
	)


def _dong_gop(ma, ref=""):
	"""Dòng sao kê tiền ra (đã ghi sổ) mang mã lô, hay mang số tham chiếu lô
	của MB (bảng kết quả lô), trong nội dung hay tham chiếu. ref: một số, hoặc
	danh sách số khi lô chuyển nhiều đợt."""
	refs = _refs(ref)
	if not ma:
		return []
	return [{"name": h.name, "tien": flt(h.withdrawal), "so_lenh": so_lenh_trong(h.get("description")),
		"refs": sorted(ref_trong(h.get("description"), h.get("reference_number"))), "ngay": str(h.get("date") or ""), "tk": h.get("bank_account") or ""}
		for h in _sao_ke_gop(refs) if cua_lo(h, ma, refs)]


def _kq_mb(lo):
	"""Kết quả MB đã lưu trên lô (bảng kết quả lô kế toán tải), hoặc {}.

	Bảng tải nhầm từ lô khác coi như chưa có: không dùng số tham chiếu, ngày chi
	hay danh sách lệnh của nó."""
	try:
		kq = json.loads(lo.get("ket_qua_mb") or "{}") or {}
	except Exception:
		return {}
	ds = [d.ho_so for d in getattr(lo, "dong", None) or []]
	return {} if ds and bang_cua_lo_khac(ds, kq) else kq


def _sepay_lo(lo, ds_dong):
	"""Tiền ra theo hồ sơ: dòng mang mã APP riêng, cộng dòng gộp mang mã lô.

	ds_dong: list dict {ho_so, so_tien}. Có bảng kết quả MB thì chỉ lệnh MB
	báo thành công mới được gán phần dòng gộp. Trả (sp, g)."""
	hs = _hs()
	ds = [d["ho_so"] for d in ds_dong]
	hoan = [t for t in ds if _ht().la_ma(t)]
	con = [t for t in ds if t not in hoan]
	sp = hs._sepay_theo_ma_app(con) if con else {}
	kq = _kq_mb(lo) if hasattr(lo, "get") else {}
	# Lô mới chưa có tên (mã cấp lúc lưu) thì chưa thể có dòng gộp.
	cac_gop = _dong_gop(getattr(lo, "name", None), kq["refs"] if len(kq.get("refs") or []) > 1 else kq.get("ref") or "")
	if hoan:
		sp.update(_ht().sepay(hoan, [x["name"] for x in cac_gop]))
	dong = [dict(d, so_gd_rieng=(sp.get(d["ho_so"]) or {}).get("so_gd") or 0) for d in ds_dong]
	mb = mb_theo_lo(ds_dong, kq)
	co_lenh = {r.get("app") for r in kq.get("dong") or []}
	g = chia_gop_dot(dong, cac_gop, kq,
		thanh_cong=mb["thanh_cong"] if mb is not None and not kq.get("tu_unc") else None,
		hong=[x["ho_so"] for x in (mb or {}).get("loi") or [] if x["ho_so"] in co_lenh])
	return gop_vao_sepay(sp, dong, g), g


def phan_cua_ho_so(ho_so, phai):
	"""Phần của MỘT hồ sơ trên dòng tiền ra gộp của lô chứa nó.

	Cùng phép chia với màn Lô chi (`_sepay_lo`, `chia_gop`). Trả None khi hồ sơ
	không nằm trong lô nào có dòng gộp; {lo, bt, ngay, cau} với bt rỗng khi máy
	không tách được (cau nói vì sao). Số trên lô khác số còn phải chuyển, hay
	hai lô cùng nhận hồ sơ, thì không đoán."""
	ds_lo = frappe.db.sql(
		"""select distinct l.name from `tabVagabond Lo Chi Dong` d
		join `tabVagabond Lo Chi` l on l.name = d.parent
		where d.ho_so = %s and l.trang_thai != %s order by l.name""",
		(ho_so, TT_HUY),
	)
	ra = []
	for (ma,) in ds_lo:
		lo = frappe.get_doc(DT, ma)
		ds = [{"ho_so": d.ho_so, "so_tien": flt(d.so_tien)} for d in lo.dong]
		_sp, g = _sepay_lo(lo, ds)
		if not g["ket_qua"]:
			continue
		so_lo = next(d["so_tien"] for d in ds if d["ho_so"] == ho_so)
		o = {"lo": ma, "bt": "", "ngay": None, "cau": g["cau"]}
		if ho_so in (g.get("nghi") or []):
			o["cau"] = "Số trên lô %s khác số MB đã chuyển, hay MB có hai lệnh cho hồ sơ này." % ma
		elif ho_so in g["ho_so"] or g["ket_qua"] == "khop":
			if ho_so not in g["ho_so"]:
				o["cau"] = "Bảng kết quả MB của lô %s không báo lệnh của hồ sơ này thành công." % ma
			elif abs(so_lo - flt(phai)) > DUNG_SAI:
				o["cau"] = "Số trên lô %s là %s đ, khác số hồ sơ còn phải chuyển %s đ." % (ma, tien_vn(so_lo), tien_vn(phai))
			else:
				o.update(bt=g["bt_cua"][ho_so], ngay=ngay_chi_ho_so(_kq_mb(lo), ho_so, g.get("so_dong")), cau="")
		ra.append(o)
	co = [o for o in ra if o["bt"]]
	if len(co) > 1:
		return {"lo": co[0]["lo"], "bt": "", "ngay": None,
			"cau": "Hồ sơ nằm trong nhiều lô đã trừ tiền: %s. Kế toán đối chiếu tay." % ", ".join(o["lo"] for o in co)}
	return co[0] if co else (ra[0] if ra else None)


def tk_da_ra(ho_so, phai):
	"""Bank Account mà tiền của hồ sơ ĐÃ đi ra, theo dòng sao kê gộp của lô; "" khi
	sao kê chưa cho biết chắc (chưa có dòng, hay lô chưa tách được)."""
	p = phan_cua_ho_so(ho_so, phai)
	return (frappe.db.get_value("Bank Transaction", p["bt"], "bank_account") or "") if p and p["bt"] else ""


def _tk_ngan(ma):
	"""Tài khoản công ty cho người đọc: ngân hàng và bốn số cuối."""
	b = frappe.db.get_value("Bank Account", ma, ["bank", "bank_account_no"], as_dict=True) if ma else None
	return ("%s ···%s" % (b.get("bank") or "", str(b.get("bank_account_no") or "")[-4:])).strip() if b else ""


def _chi_tu(lo):
	"""Tài khoản MB phải chọn khi tải tệp lô lên. Tiền đã ra thì thẻ Kết quả chuyển
	từ MB nói đúng tài khoản từng lần, không cần câu này."""
	for d in lo.dong:
		nguon, _loi = _nguon_cua(_doc_ho_so(d.ho_so, d.get("loai_ct")))
		if nguon:
			return _tk_ngan(nguon["tk"])
	return ""


def _tk_can_doi(ten, gop):
	"""v1181 (anh Việt chọn 29/12/2026 "Làm trọn, chia hai đợt"): tài khoản chi máy
	phải điền theo sao kê, hoặc None khi hồ sơ đã khai đúng.

	Chỉ xét hồ sơ đã được chia vào một dòng gộp của lô và loại hồ sơ đổi được tài
	khoản chi (nhà cung cấp, hoàn ứng có hoá đơn). Trả {tu, sang}."""
	bt = (gop.get("bt_cua") or {}).get(ten) if ten in gop["ho_so"] else ""
	sang = frappe.db.get_value("Bank Transaction", bt, "bank_account") if bt else ""
	if not sang:
		return None
	doc = frappe.get_doc(DT_HS, ten)
	if (doc.get("loai") or LOAI_NCC) not in (LOAI_NCC, LOAI_HU_HD):
		return None
	nguon, _loi = _nguon_cua(doc)
	tu = (nguon or {}).get("tk") or ""
	return None if tu == sang else {"tu": tu, "sang": sang}


def _con_chua_ghi(ds_ho_so):
	ds = list(ds_ho_so)
	con = frappe.get_all(DT_HS, filters={"name": ["in", ds or [""]], "trang_thai": ["!=", HS_DA_TRA]},
		pluck="name", limit_page_length=0)
	loai = {t: _loai_ct(t) for t in ds}
	khac = dict(_tt().cho_man([t for t in ds if loai[t] == DT_PE]), **_ht().cho_man([t for t in ds if loai[t] == DT_HT]))
	return list(con) + [t for t, r in khac.items() if r["trang_thai"] != HS_DA_TRA]


def dong_lo_xong(ma):
	"""Ghi nhận ngay trong hồ sơ cuối cùng của lô thì lô cũng thành Đã ghi nhận đủ.

	Gọi SAU khi lượt ghi nhận đã commit, trong lượt riêng: không giữ khoá hồ sơ
	lúc xin khoá lô, và hai người ghi hai hồ sơ cuối cùng lúc thì người sau
	thấy đủ. Hỏng ở đây không ảnh hưởng bút toán đã ghi."""
	try:
		lo = _mo(ma)
		if lo.trang_thai in TT_SONG and lo.dong and not _con_chua_ghi(d.ho_so for d in lo.dong):
			lo.trang_thai = TT_XONG
			_luu(lo)
		frappe.db.commit()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "lo_chi: dong lo %s" % ma)


def _kiem_lai(lo):
	"""Đọc lại từng hồ sơ, dựng dòng tệp, kiểm, đặt bản. Không lưu."""
	cd = cai_dat()
	ds = [d.ho_so for d in lo.dong]
	tep_cu = {d.ho_so: d for d in lo.dong}
	doc_tep = []
	for ten in ds:
		doc = _doc_ho_so(ten, tep_cu[ten].get("loai_ct"))
		nguon, loi = _nguon_cua(doc)
		doc_tep.append((ten, doc, _dong_tep(doc), nguon, loi))
	sepay, g = _sepay_lo(lo, [{"ho_so": t, "so_tien": p["so_tien"]} for t, _d, p, _n, _l in doc_tep])
	# Một tệp lô MB trừ từ một tài khoản: chọn tài khoản chung trước, rồi mới
	# kiểm từng dòng (v809).
	chung = nguon_chung([n for _t, _d, _p, n, _l in doc_tep])
	ten_chung = next((n.get("ten") for _t, _d, _p, n, _l in doc_tep if n and n.get("tk") == chung), chung)
	moi = []
	for ten, doc, tep, nguon, loi in doc_tep:
		# v1180: tiền đã ra đúng từ tài khoản chi của hồ sơ thì luật "một tệp một tài
		# khoản" không còn gì để chặn (lô chuyển hai đợt từ hai tài khoản).
		bt = (g.get("bt_cua") or {}).get(ten)
		da_ra = bool(bt and nguon and frappe.db.get_value("Bank Transaction", bt, "bank_account") == nguon["tk"])
		kq = kiem_dong(_doc_dong(doc, tep, lo.name, sepay, nguon, loi, "" if da_ra else chung, ten_chung), cd)
		cu = tep_cu[ten]
		moi.append(dict(tep, loai_ct={LOAI_TRA_TRUOC: DT_PE, LOAI_HOAN_TIEN: DT_HT}.get(doc.get("loai"), DT_HS), nha_cung_cap=doc.nha_cung_cap, ten_ncc=doc.ten_ncc, ket_qua=kq["ket_qua"],
			ly_do=json.dumps({"ly_do": kq["ly_do"], "nhac": kq["nhac"], "kq_duyet": kq["ket_qua_duyet"]}, ensure_ascii=False),
			giu=giu_dau_dong(cu)))
	dau = dau_van_tay(moi)
	lo.ban = ban_moi(lo.ban, lo.dau_van_tay, dau)
	lo.dau_van_tay = dau
	lo.set("dong", [])
	for m in moi:
		lo.append("dong", dict({
			"loai_ct": m["loai_ct"], "ho_so": m["ho_so"], "nha_cung_cap": m["nha_cung_cap"], "ten_ncc": m["ten_ncc"],
			"ten_nhan": m["ten_nhan"], "stk_nhan": m["so_tk"], "ngan_hang_nhan": m["ngan_hang"],
			"so_tien": m["so_tien"], "noi_dung": m["noi_dung"], "ket_qua": m["ket_qua"], "ly_do": m["ly_do"],
		}, **m["giu"]))
	lo.tong = sum(flt(m["so_tien"]) for m in moi)
	lo.so_dong = len(moi)
	return lo


def _luu(lo):
	for d in lo.dong:
		# Dòng lập trước v1026 chưa có loại chứng từ: chỉ có thể là hồ sơ.
		if not d.get("loai_ct"):
			d.loai_ct = DT_HS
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
		tt_hs.update(_tt().cho_man([d.ho_so for d in lo.dong if d.get("loai_ct") == DT_PE]))
		tt_hs.update(_ht().cho_man([d.ho_so for d in lo.dong if d.get("loai_ct") == DT_HT]))
	sp, gop = _sepay_lo(lo, [{"ho_so": d.ho_so, "so_tien": flt(d.so_tien)} for d in lo.dong])
	unc = _unc_tung_dong(lo, tt_hs)
	kq_mb = _kq_mb(lo)
	mb = mb_hien([{"ho_so": d.ho_so, "so_tien": flt(d.so_tien)} for d in lo.dong], kq_mb, gop.get("so_dong"))
	mb_loi = {x["ho_so"]: x["cau"] for x in mb.get("loi") or []}
	dong = []
	for d in lo.dong:
		try:
			ct = json.loads(d.ly_do or "{}")
		except Exception:
			ct = {}
		h = tt_hs.get(d.ho_so) or {}
		k, cau = sau_chi(h.get("trang_thai"), d.so_tien, (sp.get(d.ho_so) or {}).get("chi"), (sp.get(d.ho_so) or {}).get("so_gd"))
		if d.ho_so in mb_loi and k != "ghi":
			cau = mb_loi[d.ho_so] + " " + cau
		doi = _tk_can_doi(d.ho_so, gop) if k == "khop" and d.get("loai_ct") not in (DT_PE, DT_HT) else None
		dong.append(dict({
			"idx": d.idx, "ho_so": d.ho_so, "ncc": d.nha_cung_cap, "ten_ncc": d.ten_ncc, "ten_nhan": d.ten_nhan,
			"stk4": (d.stk_nhan or "")[-4:], "ngan_hang": d.ngan_hang_nhan, "so_tien": flt(d.so_tien), "noi_dung": d.noi_dung,
			"ket_qua": d.ket_qua, "nhan_kq": nhan_dong(d.ket_qua, muc_duyet(d.ly_do, d.ket_qua), k),
			"ly_do": [{"muc": m, "nhan": NHAN_MUC.get(m, m), "cau": c} for m, c in ct.get("ly_do") or []],
			"khai_tk": can_khai_tk(ct.get("ly_do")),
			"nhac": ct.get("nhac") or [],
			"chap_nhan": cint(d.chap_nhan_ban) == cint(lo.ban) and d.ket_qua == XEM,
			"chap_nhan_ly_do": d.chap_nhan_ly_do or "",
			"tt_hs": h.get("trang_thai") or "", "nhan_hs": h.get("nhan_hoan") or hs.NHAN.get(h.get("trang_thai"), h.get("trang_thai") or ""),
			"la_phieu_chi": 1 if d.get("loai_ct") == DT_PE else 0, "la_hoan_tien": 1 if d.get("loai_ct") == DT_HT else 0,
			"sau_chi": k, "nhan_sau_chi": NHAN_SAU_CHI[k], "cau_sau_chi": cau,
			"tk_doi": {"sang": doi["sang"], "tu_nhan": _tk_ngan(doi["tu"]) or "chưa rõ", "sang_nhan": _tk_ngan(doi["sang"]) or doi["sang"]} if doi else None,
		}, **unc.get(d.ho_so, {})))
	v = _vai()
	ly = ly_do_chua_duyet([{"ho_so": d["ho_so"], "ket_qua": d["ket_qua"], "chap_nhan_ban": lo.ban if d["chap_nhan"] else 0} for d in dong], lo.ban)
	return {
		"ma": lo.name, "ban": cint(lo.ban), "trang_thai": lo.trang_thai, "nhan_tt": NHAN_TT.get(lo.trang_thai, lo.trang_thai),
		"tong": flt(lo.tong), "so_dong": cint(lo.so_dong), "nguoi_lap": lo.nguoi_lap,
		"chi_tu": "" if gop["ket_qua"] else _chi_tu(lo),
		"ke_toan_ban": cint(lo.ke_toan_ban), "ke_toan_boi": lo.ke_toan_boi or "", "ke_toan_luc": str(lo.ke_toan_luc or ""),
		"gd_ban": cint(lo.gd_ban), "gd_boi": lo.gd_boi or "", "gd_luc": str(lo.gd_luc or ""),
		"xuat_ban": cint(lo.xuat_ban), "xuat_luc": str(lo.xuat_luc or ""), "ten_tep": lo.ten_tep or "",
		"tep_cu": bool(cint(lo.xuat_ban) and cint(lo.xuat_ban) != cint(lo.ban)),
		"chua_duyet": ly, "so_du": CAU_SO_DU, "mot_lenh": CAU_MOT_LENH if len(dong) == 1 else "",
		"dong": dong,
		"bgd_ban": cint(lo.get("bgd_ban")), "bgd_luc": str(lo.get("bgd_luc") or ""),
		"bgd_ly_do": ly_do_khong_gui_bgd(lo.trang_thai, lo.ban, lo.ke_toan_ban, lo.get("bgd_ban")),
		"unc_lo": _unc_lo_cho_man(lo, v, hs),
		"gop": {"ket_qua": gop["ket_qua"], "cau": gop["cau"], "du": 1 if gop["ket_qua"] == "khop" or gop.get("du_tong") else 0} if gop["ket_qua"] else None,
		"dot": _dot_cho_man(lo, gop, kq_mb, unc) if gop["ket_qua"] else [],
		"mb": {"ref4": (kq_mb.get("ref") or "")[-4:], "ngay_tao": kq_mb.get("ngay_tao") or "", "thanh_cong": len(mb.get("thanh_cong") or []), "so_dong": len(dong),
			"loi": [("%s: %s" % (x["ho_so"], x["cau"])) for x in mb.get("loi") or []] + list(mb.get("ngoai_lo") or [])
			+ ([mb["tong_loi"]] if mb.get("tong_loi") else []),
			"luc": str(lo.get("ket_qua_mb_luc") or "")} if mb else None,
		"quyen": _quyen(v, hs),
	}


def _dot_cho_man(lo, gop, kq_mb, unc):
	"""Mỗi lần chuyển của lô một dòng trên thẻ Kết quả chuyển từ MB: bốn số cuối tham chiếu,
	ngày, tài khoản tiền đi ra, số tiền, số tờ UNC đã có."""
	theo, ra = bang_theo_dot(kq_mb), []
	for g in sorted(_dong_gop(lo.name, kq_mb.get("refs") or kq_mb.get("ref") or ""), key=lambda x: (x["ngay"], x["name"])):
		ref = next((x for x in g["refs"] if x in theo), g["refs"][0] if len(g["refs"]) == 1 else "")
		cua = [k for k, v in gop["bt_cua"].items() if v == g["name"]]
		ra.append({"ref4": ref[-4:], "ngay": g["ngay"], "tien": g["tien"], "so_lenh": g["so_lenh"] or len(cua), "ro": 1 if cua else 0,
			"tk": _tk_ngan(g["tk"]),
			"unc": sum(1 for k in cua if (unc.get(k) or {}).get("co_unc")), "co_bang": 1 if ref in theo and not theo[ref].get("tu_unc") else 0})
	return ra


def _quyen(v, hs):
	"""lap: Thu mua xem lô để chia sẻ UNC (anh Việt chọn A 11/12/2026), không bấm nút kế toán."""
	return {"fin": bool(hs.VAI_FIN & v), "gd": bool(hs.VAI_GD & v), "lap": bool(hs.VAI_LAP & v)}


def _unc_lo_cho_man(lo, v, hs):
	"""UNC cả lô chỉ cho kế toán, giám đốc xem (có tiền của mọi nhà khác)."""
	if not ((hs.VAI_FIN | hs.VAI_GD) & v) or not lo.get("unc_lo_tep"):
		return {}
	f = frappe.db.get_value("File", lo.unc_lo_tep, ["file_name", "file_url"] + ths.cot(), as_dict=True) or {}
	if not f:
		return {}
	return {"ten": ths.ten_hien(f) or lo.unc_lo_tep, "url": f.get("file_url") or "",
		"luc": str(lo.get("unc_lo_luc") or ""), "boi": lo.get("unc_lo_boi") or "",
		"cu": [{"ten": ths.ten_hien(x) or x.name, "url": x.file_url or ""} for x in _tep_unc_lo(lo) if x.name != lo.unc_lo_tep]}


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
	for r in frappe.get_all("Email Queue", filters={"reference_doctype": ["in", [DT_HS, DT_PE]], "reference_name": ["in", ds_ho_so],
			"message_id": ["in", list(ma)]}, fields=["reference_name", "message_id", "status"], limit_page_length=0):
		if ma.get(r.message_id) == r.reference_name:
			ra.setdefault(r.reference_name, []).append(r.status)
	return ra


def _unc_tung_dong(lo, tt_hs):
	"""Tình trạng gửi UNC từng dòng: có UNC, có email, đã gửi thư, đã mở chia sẻ."""
	ra, email = {}, {}
	hang_doi = _hang_doi_thu_ncc([d.ho_so for d in lo.dong])
	for d in lo.dong:
		h = tt_hs.get(d.ho_so) or {}
		ncc = h.get("nha_cung_cap") or d.nha_cung_cap
		phieu = d.get("loai_ct") == DT_PE
		if (ncc, h.get("email_ncc")) not in email:
			email[(ncc, h.get("email_ncc"))] = bool(ncc) and _co_email(ncc, h.get("email_ncc"))
		try:
			co_unc = bool(_unc_cua(d.ho_so, d.get("loai_ct") or DT_HS))
		except Exception:
			co_unc = False
		thu = tom_tat_thu(hang_doi.get(d.ho_so), bool(cint(h.get("email_da_gui"))))
		# Phiếu trả trước ghi sổ trước v1198 chưa từng có thư tự gửi: nhắc chia sẻ UNC, không báo thư lỗi.
		co_email = email[(ncc, h.get("email_ncc"))] and not (phieu and not thu and h.get("trang_thai") == HS_DA_TRA)
		k = trang_thai_unc(co_unc, co_email, thu, h.get("trang_thai"), bool(d.get("chia_se_luc")))
		luc = h.get("email_gui_luc") if k == UNC_GUI else d.get("chia_se_luc") if k == UNC_CHIA_SE else None
		nhan = "Cần chia sẻ UNC" if phieu and k == UNC_KHONG_EMAIL else NHAN_UNC[k]
		if d.get("loai_ct") == DT_HT and k == UNC_KHONG_EMAIL:
			nhan = "Đã có UNC"
		ra[d.ho_so] = {"unc": k, "nhan_unc": nhan + ((" " + str(luc)[11:16]) if luc else ""), "co_unc": co_unc}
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
	(chờ giám đốc hoặc đã duyệt), chưa nằm lô nào. v1026: thêm phiếu trả trước."""
	hs = _hs()
	_chan(hs.VAI_FIN, "lập lô chi")
	hang = frappe.get_all(DT_HS, filters={"loai": ["in", list(LOAI_VAO_LO)], "trang_thai": ["in", list(HS_VAO_LO)]},
		fields=["name", "ten_ncc", "nha_cung_cap", "trang_thai", "con_lai", "tong_tien", "ngay", "stk_nhan", "email_ncc",
			"loai", "tk_chi"],
		order_by="ngay asc, name asc", limit_page_length=0)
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
	for r in _tt().ung_vien():
		if r["ho_so"] not in giu:
			ra.append(dict(r, nhan=hs.NHAN.get(r["trang_thai"], r["trang_thai"]), loai_nhan=NHAN_LOAI[r["loai"]],
				nhom=NHOM_LOAI[r["loai"]]))
	for r in _ht().ung_vien():
		if r["ho_so"] not in giu:
			ra.append(dict(r, loai_nhan=NHAN_LOAI[r["loai"]], nhom=NHOM_LOAI[r["loai"]]))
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
	"""Lập lô từ các hồ sơ kế toán chọn, kiểm ngay. Không ghi sổ gì.

	v1181: một tệp lô MB chỉ trừ từ một tài khoản, nên hồ sơ chi từ hai tài khoản
	(MB chính, thấu chi) được máy tách thành hai lô ngay. Trả lô đầu, kèm `tach`
	liệt kê mọi lô vừa lập khi có từ hai lô."""
	hs = _hs()
	_chan(hs.VAI_FIN, "lập lô chi")
	ds = _ds_ten(ds_ho_so)
	if not ds:
		frappe.throw("Chọn ít nhất một hồ sơ để lập lô.")
	_khoa_chung()
	loai = {}
	try:
		for ten in ds:
			loai[ten] = _loai_ct(ten)
			if loai[ten] == DT_PE:
				_tt().chan_vao_lo(ten)
			elif loai[ten] == DT_HT:
				_ht().chan_vao_lo(ten)
			elif not frappe.db.exists(DT_HS, ten):
				frappe.throw("Không tìm thấy hồ sơ %s." % ten)
			khac = _lo_khac(ten)
			if khac:
				frappe.throw("Hồ sơ %s đang nằm trong lô %s. Bỏ khỏi lô đó trước." % (ten, khac))
		hom = getdate(nowdate())
		da_co = frappe.get_all(DT, filters={"name": ["like", "LC-%s-%%" % hom.strftime("%y%m%d")]}, pluck="name", limit_page_length=0)
		nguon = {ten: ((_nguon_cua(_doc_ho_so(ten, loai[ten]))[0] or {}).get("tk") or "") for ten in ds}
		cac_lo = []
		for nhom in chia_theo_nguon((ten, nguon[ten]) for ten in ds):
			lo = frappe.new_doc(DT)
			lo.ma = ma_lo(hom, da_co + [x.name for x in cac_lo])
			lo.trang_thai = TT_NHAP
			lo.nguoi_lap = frappe.session.user
			for ten in nhom:
				lo.append("dong", {"loai_ct": loai[ten], "ho_so": ten})
			_kiem_lai(lo)
			_luu(lo)
			_vet(lo, "Lập lô %d hồ sơ, bản %s." % (len(nhom), lo.ban))
			cac_lo.append(lo)
		frappe.db.commit()
	finally:
		_nha_khoa_chung()
	ra = _cho_man(cac_lo[0])
	if len(cac_lo) > 1:
		ra["tach"] = [{"ma": x.name, "so_dong": cint(x.so_dong), "tong": flt(x.tong),
			"tk": _tk_ngan(next((nguon[d.ho_so] for d in x.dong if nguon[d.ho_so]), "")) or "chưa rõ tài khoản"} for x in cac_lo]
	return ra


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
		lo.append("dong", dict({"loai_ct": d.get("loai_ct"), "ho_so": d.ho_so}, **giu_dau_dong(d)))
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
	MB, tên có chi nhánh đã được khop_ten quy về (v861)."""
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
	"""v861: một bấm khai số tài khoản trên hồ sơ cho người nhận, ngay trên lô.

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
	doc = _doc_ho_so(ho_so)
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
		_vet_ho_so(ho_so, cau)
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
	tự ghi nhận v727 đã có); phiếu trả trước đi qua đúng nút "Duyệt chi" của
	đường duyệt phiếu chi, ký xong thử tự ghi như khi duyệt trên phiếu (v1199). Dòng Bị chặn vì dữ liệu chi
	không duyệt; dòng chỉ vướng "tiền đã ra" vẫn duyệt được (chuyển trước, duyệt sau). Lô chỉ ghi
	Giám đốc đã duyệt bản khi mọi dòng xong; còn dòng lỗi thì nút vẫn hiện để
	bấm lại (Codex #721)."""
	from vagabond import tu_ghi_nhan_app

	hs = _hs()
	_chan(hs.VAI_GD, "duyệt lô chi")
	lo = _mo(ma)
	if lo.trang_thai not in TT_SONG:
		frappe.throw("Lô %s đã đóng." % ma)
	_kiem_ban(lo, ban)
	ban_xem = cint(lo.ban)
	ds = [(d.ho_so, muc_duyet(d.ly_do, d.ket_qua), d.loai_ct) for d in lo.dong]
	frappe.db.commit()
	kq = []
	for ten, muc, loai_ct in ds:
		tt = _tt_ho_so(ten, loai_ct)
		if tt in (HS_DA_DUYET, HS_DA_TRA):
			kq.append({"ho_so": ten, "ok": 1, "cau": "Phiếu hoàn tiền khách, Kế toán duyệt chi." if loai_ct == DT_HT
				else "Hồ sơ đã ở bước %s." % hs.NHAN.get(tt, tt)})
			continue
		if muc == CHAN:
			kq.append({"ho_so": ten, "ok": 0, "cau": "Bị chặn, không duyệt. Mở dòng này xem lý do."})
			continue
		if tt != HS_CHO_GD:
			kq.append({"ho_so": ten, "ok": 0, "cau": "Hồ sơ đang %s, không ở bước giám đốc duyệt." % hs.NHAN.get(tt, tt)})
			continue
		try:
			if loai_ct == DT_PE:
				_tt().gd_duyet(ten)
				frappe.db.commit()
				# v1199: cùng bước thử tự ghi với cú duyệt trên phiếu (Codex #1218). Không ném lỗi, chữ ký đã lưu ở trên.
				tu_ghi_nhan_app.thu_sau_duyet(ten)
				frappe.db.commit()
			else:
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
def ghi_nhan_khop(ma, doi_tk=None, ho_so=None):
	"""Kế toán ghi nhận Đã thanh toán cho các dòng đã khớp sao kê.

	Mỗi hồ sơ đi qua đúng điều kiện v727 (`tu_ghi_nhan_app._xet`) rồi đúng thân
	`ho_so_tt._ghi_nhan_da_tra`, dưới vai kế toán. Dòng nào thiếu gì thì giữ
	nguyên, báo lý do; một dòng hỏng không chặn dòng khác.

	v1181: doi_tk là {hồ sơ: tài khoản} kế toán VỪA XEM và đồng ý trên hộp xác
	nhận. Sao kê cho thấy tiền đi từ tài khoản khác tài khoản khai trên hồ sơ thì
	máy điền lại theo sao kê rồi mới ghi. Chưa đồng ý, hay sao kê đã khác lúc xem,
	thì không ghi dòng đó.

	v1244: ho_so là danh sách mã (JSON) màn gửi để ghi TỪNG hồ sơ và hiện tiến độ
	(lô 20 hồ sơ từng bắt kế toán chờ 47 giây trong một lượt bấm). Dòng gộp vẫn
	chia trên CẢ lô, chỉ vòng ghi thu hẹp; lượt này không dựng lại màn lô (chậm 1
	tới 5 giây), màn tự đọc lại một lần ở cuối. Không gửi ho_so thì ghi cả lô như
	trước (app cũ còn mở)."""
	_chan(_hs().VAI_FIN, "ghi nhận đã thanh toán")
	dong_y = json.loads(doi_tk) if isinstance(doi_tk, str) and doi_tk.strip() else (doi_tk or {})
	chon = json.loads(ho_so) if isinstance(ho_so, str) else ho_so
	kq, lo = _ghi_khop(ma, dong_y, chon)
	return {"ket_qua": kq} if chon is not None else {"ket_qua": kq, "lo": _cho_man(lo)}


def may_ghi_khop(ma, chon, dong_duoc):
	"""v1398: lượt 07:50 (may_ghi_khoan_duyet) ghi phần của các hồ sơ `chon` trên dòng sao kê GỘP cả lô.

	Cùng thân và cùng điều kiện với nút Ghi nhận các dòng đã khớp. Khác ở chỗ chặt hơn: dong_duoc(mã dòng sao kê,
	ngày tạo lệnh MB) phải đúng (ngày lệnh là ngày ghi sổ của hồ sơ, None thì theo sao kê), dòng đi từ tài khoản
	khác tài khoản khai thì bỏ qua (cần người xem và đồng ý), phiếu trả trước không nối được sao kê thì lùi cả bút
	toán. Dòng chưa tới lúc thì im, không ghi vết. Trả danh sách dòng đã thử, không gồm dòng người khác vừa ghi."""
	return _ghi_khop(ma, {}, list(chon), may=dong_duoc)[0]


def _ghi_khop(ma, dong_y, chon, may=None):
	"""Thân chung của nút Ghi nhận các dòng đã khớp và lượt máy mỗi sáng. Nơi gọi đã kiểm quyền. Trả (kq, lô)."""
	from vagabond import tu_ghi_nhan_app as tg

	hs = _hs()
	ai = "Financier Kiểm Kế tự" if may else "Kế toán"
	lo = frappe.get_doc(DT, ma)
	ds = [(d.ho_so, flt(d.so_tien)) for d in lo.dong]
	phieu = {d.ho_so for d in lo.dong if d.get("loai_ct") == DT_PE}
	hoan = {d.ho_so for d in lo.dong if d.get("loai_ct") == DT_HT}
	_sp, gop = _sepay_lo(lo, [{"ho_so": t, "so_tien": s} for t, s in ds])
	kq_mb = _kq_mb(lo)
	kq = []
	if chon is not None:
		if not isinstance(chon, list) or not chon:
			frappe.throw("Danh sách hồ sơ cần ghi nhận không hợp lệ. Mở lại lô rồi bấm lại.")
		kq = [{"ho_so": t, "ok": 0, "cau": "Hồ sơ không còn trong lô này."} for t in chon if t not in dict(ds)]
	for ten, so_tien in ds:
		if chon is not None and ten not in chon:
			continue
		if may and (ten in hoan or ten not in gop["ho_so"] or not may(
				gop["bt_cua"].get(ten), None if ten in phieu else ngay_chi_ho_so(kq_mb, ten, gop.get("so_dong")))):
			continue
		tt = _tt_ho_so(ten, DT_PE if ten in phieu else DT_HT if ten in hoan else DT_HS)
		if tt == HS_DA_TRA:
			if not may:
				kq.append({"ho_so": ten, "ok": 1, "cau": "Đã ghi nhận từ trước."})
			continue
		if tt != HS_DA_DUYET:
			kq.append({"ho_so": ten, "ok": 0, "cau": "Hồ sơ chưa được giám đốc duyệt (đang %s)." % hs.NHAN.get(tt, tt)})
			continue
		if ten in hoan:
			kq.append(_ghi_hoan(ma, ten, so_tien, gop["bt_cua"].get(ten) if ten in gop["ho_so"] else ""))
			continue
		diem = "vgb_lo_chi_ghi"
		frappe.db.savepoint(diem)
		try:
			if ten in phieu:
				if may and cint(frappe.db.get_value(DT_PE, ten, "docstatus", for_update=True)) == 1:
					continue  # Kế toán vừa ghi xong trong lúc máy chờ khoá: không phải công của máy.
				vi_sao = _tt().ghi_nhan(ten, so_tien, may_lo=bool(may))
				if vi_sao:
					frappe.db.rollback(save_point=diem)
					kq.append({"ho_so": ten, "ok": 0, "cau": vi_sao})
					continue
				frappe.db.commit()
				from vagabond.thu_tra_truoc import tu_gui

				tu_gui(ten)
				kq.append({"ho_so": ten, "ok": 1, "cau": "Đã ghi sổ phiếu trả trước."})
				continue
			doc = frappe.get_doc(DT_HS, ten)
			phai = hs._so_phai_chuyen(doc, hs._do_chinh_xac())["con"]
			if abs(flt(phai) - so_tien) > DUNG_SAI:
				raise frappe.ValidationError("Số trên lô %s đ khác số hồ sơ còn phải chuyển %s đ." % (tien_vn(so_tien), tien_vn(phai)))
			doi = _tk_can_doi(ten, gop)
			if doi:
				if dong_y.get(ten) != doi["sang"]:
					raise frappe.ValidationError("Sao kê cho thấy tiền đi từ tài khoản %s, khác tài khoản chi trên hồ sơ. "
						"Mở lại lô, bấm Ghi nhận và đồng ý để máy đổi theo sao kê." % (_tk_ngan(doi["sang"]) or doi["sang"]))
				hs._doi_tk_chi(ten, doi["sang"], dong=[{"name": gop["bt_cua"][ten]}], vi_sao=", theo sao kê của lô %s" % ma)
				doc = frappe.get_doc(DT_HS, ten)
			vi_sao = tg._xet(ten)
			theo_gop = bool(vi_sao) and ten in gop["ho_so"] and not _co_bo_giu(doc)
			if theo_gop:
				vi_sao = _xet_gop(doc, phai)
			if vi_sao:
				frappe.db.rollback(save_point=diem)
				kq.append({"ho_so": ten, "ok": 0, "cau": vi_sao})
				continue
			if theo_gop:
				# Dòng gộp cả lô: hồ sơ chỉ giữ ĐÚNG phần của nó trên dòng đó, qua
				# cùng cửa chọn bộ sao kê của Đối chiếu tay (bo_sao_ke_db.chon kiểm
				# nguồn chi, phần còn lại, chủ giữ khác).
				gd = gop["bt_cua"][ten]
				ngay = ngay_chi_ho_so(kq_mb, ten, gop.get("so_dong"))
				r = hs._ghi_nhan_da_tra(ten, ngay=ngay, ma_giao_dich=json.dumps([{"name": gd, "phan_bo": phai}]), gui_thu=1)
				if not r.get("da_lam_roi"):
					hs._ghi_vet(ten, "%s ghi nhận đã thanh toán từ lô %s: %s đ trên dòng sao kê gộp cả lô %s, ngày chi %s." % (
						ai, ma, tien_vn(phai), gd, ngay or "theo sao kê"))
			else:
				gd = frappe.flags.get("vgb_tu_ghi_nhan_gd")
				ngay = ngay_chi_ho_so(kq_mb, ten, gop.get("so_dong"))
				if may and not may(gd, ngay):
					continue
				r = hs._ghi_nhan_da_tra(ten, ngay=ngay, ma_giao_dich=gd, gui_thu=1)
				if not r.get("da_lam_roi"):
					hs._ghi_vet(ten, "%s ghi nhận đã thanh toán từ lô %s: dòng sao kê %s đúng số tiền, ngày chi %s." % (ai, ma, gd, ngay or "theo sao kê"))
			if may and r.get("da_lam_roi"):
				continue
			kq.append({"ho_so": ten, "ok": 1, "cau": "Đã ghi nhận, bút toán %s." % (r.get("but_toan") or "")})
		except Exception as e:
			frappe.db.rollback(save_point=diem)
			if not isinstance(e, frappe.ValidationError):
				frappe.log_error(frappe.get_traceback(), "lo_chi: ghi nhan %s" % ten)
			kq.append({"ho_so": ten, "ok": 0, "cau": (str(e) or "Lỗi không rõ")[:200]})
			if may:
				frappe.clear_messages()
				tg._vet_loi(_tt().vet if ten in phieu else hs._ghi_vet, ten, "Chưa tự ghi nhận đã thanh toán ở lượt buổi sáng: %s" % kq[-1]["cau"],
					True, ten in phieu)
		finally:
			frappe.flags.pop("vgb_tu_ghi_nhan_gd", None)
	lo = _mo(ma)
	con = _con_chua_ghi(t for t, _s in ds)
	if ds and not con and lo.trang_thai in TT_SONG:
		lo.trang_thai = TT_XONG
		_luu(lo)
	if may:
		if any(x["ok"] for x in kq):
			_vet(lo, "Financier Kiểm Kế tự ghi nhận %d dòng đã khớp sao kê." % sum(1 for x in kq if x["ok"]))
	elif chon is not None and len(chon) == 1:
		_vet(lo, "Ghi nhận %s: %s" % (chon[0], kq[0]["cau"]))
	else:
		_vet(lo, "Ghi nhận các dòng đã khớp: %d dòng xong, %d dòng còn lại." % (
			sum(1 for x in kq if x["ok"]), sum(1 for x in kq if not x["ok"])))
	frappe.db.commit()
	return kq, lo


def _ghi_hoan(ma, ten, so_tien, dong_gop):
	"""Ghi nhận một phiếu hoàn tiền trong lô, trả dòng kết quả.

	Đi đúng hai nút kế toán bấm trên phiếu (Khớp lệnh chi, Hoàn thành). Hai nút tự commit nên
	không dùng điểm lưu của vòng ghi nhận: chốt phần trước, hỏng thì lùi về đúng chỗ đã chốt."""
	frappe.db.commit()
	try:
		vi_sao = _ht().ghi_nhan(ten, so_tien, dong_gop)
		if vi_sao:
			frappe.db.rollback()
			return {"ho_so": ten, "ok": 0, "cau": vi_sao[:300]}
		_ht().vet(ten, "Kế toán ghi nhận đã chuyển tiền từ lô %s." % ma)
		frappe.db.commit()
		return {"ho_so": ten, "ok": 1, "cau": "Đã ghi sổ phiếu chi hoàn tiền, báo Sales gửi khách."}
	except Exception as e:
		frappe.db.rollback()
		if not isinstance(e, frappe.ValidationError):
			frappe.log_error(frappe.get_traceback(), "lo_chi: ghi nhan %s" % ten)
		return {"ho_so": ten, "ok": 0, "cau": (str(e) or "Lỗi không rõ")[:200]}


def _co_bo_giu(doc):
	"""Hồ sơ đã giữ một bộ sao kê (kế toán đối chiếu tay) thì theo bộ đó."""
	from vagabond import bo_sao_ke_db as bs

	return bool(bs.doc_hien_tai(doc)["dong"])


def _xet_gop(doc, phai):
	"""Điều kiện v727 cho hồ sơ trả bằng phần của dòng gộp cả lô.

	Cùng hàm thuần `ly_do_chua_tu_ghi`: đã duyệt, quyền kế toán, số phải chuyển,
	không trừ tạm ứng, có UNC. Dòng sao kê là phần đúng số của hồ sơ trên dòng
	gộp (chia_gop đã kiểm đúng tổng lô); phần còn lại, nguồn chi, chủ giữ khác
	do bo_sao_ke_db.chon kiểm lại dưới khoá lúc ghi."""
	from vagabond import tu_ghi_nhan_app as tg
	from vagabond.tra_tien_app import dem_unc

	hs = _hs()
	so = hs._so_phai_chuyen(doc, hs._do_chinh_xac())
	return tg.ly_do_chua_tu_ghi(
		da_duyet=doc.trang_thai == hs.TT_DA_DUYET, phai_chuyen=so["con"], tam_ung=so["tam_ung"],
		co_can_ung=bool(doc.get("vgb_can_ung")), so_unc=dem_unc(doc.name), co_gd=True, theo_mau=False,
		so_dong=1, tien_gd=phai, co_vai_ke_toan=bool(hs.VAI_FIN & set(frappe.get_roles())))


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
	dong = [{"nhom": NHAN_LOAI[LOAI_HOAN_TIEN] if d.get("loai_ct") == DT_HT else nhom.get(d.nha_cung_cap) or "", "so_tien": d.so_tien} for d in lo.dong]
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
def dinh_unc_lo(ma, tep=None, zip_ten=None):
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
	if zip_ten:
		# v889 (anh Việt 17/12/2026): máy chủ chặn mọi tệp tải lên quá mức Cài
		# đặt hệ thống (mã 413) trước khi tới mã này, nên zip 12 MB không lên
		# được. Trình duyệt giải nén, tải từng tờ PDF; ở đây gộp lại thành zip.
		gop, to_tam = _zip_tu_to(lo, ds, zip_ten)
		ds = [gop]
	else:
		to_tam = []
	if len(ds) != 1:
		frappe.throw("Chọn đúng một tệp UNC cả lô.")
	f = frappe.db.get_value("File", ds[0], ["name", "owner", "file_name", "file_size", "attached_to_doctype", "attached_to_name"], as_dict=True)
	if f.owner != frappe.session.user or (f.attached_to_doctype and (f.attached_to_doctype, f.attached_to_name) != (DT, lo.name)):
		frappe.throw("Tệp này không phải tệp bạn vừa tải lên cho lô. Chọn tệp rồi đính lại.")
	nap = None
	if la_zip(f.file_name):
		# v886 (anh Việt 17/12/2026): BIZ MBBank tải UNC cả lô thành một tệp
		# zip, mỗi lệnh một tờ, thường quá 12 MB. Zip nhận tới 30 MB; máy đọc
		# từng tờ và đính luôn vào từng hồ sơ như nút Tải kết quả từ MB.
		loi = kiem_zip_unc_lo(f.file_name, f.file_size)
		if loi:
			frappe.throw(loi)
		nap = _unc_lo_tu_zip(lo, frappe.get_doc("File", f.name))
	else:
		loi = kiem_tep(f.file_name or f.name, f.file_size)
		if loi:
			frappe.throw(loi)
	frappe.db.set_value("File", f.name, {"attached_to_doctype": DT, "attached_to_name": lo.name, "is_private": 1}, update_modified=False)
	ths.doi_loai(f.name, "uy-nhiem-chi")
	# Tờ lẻ tạm chỉ xoá khi đã đọc, đính xong: lỗi giữa chừng thì còn nguyên để thử lại.
	for n in to_tam:
		frappe.delete_doc("File", n, ignore_permissions=True)
	cu = lo.get("unc_lo_tep")
	lo.unc_lo_tep = f.name
	lo.unc_lo_boi = frappe.session.user
	lo.unc_lo_luc = now_datetime()
	_luu(lo)
	_vet(lo, "Đính UNC cả lô %s%s. Chỉ lưu nội bộ.%s" % (f.file_name or f.name, (" (thay %s)" % cu) if cu and cu != f.name else "",
		(" Đính mới %d tờ UNC vào hồ sơ." % nap["unc_moi"]) if nap else ""))
	frappe.db.commit()
	ra = _cho_man(lo)
	if nap:
		ra["nap"] = nap
	return ra


TEP_MB_TOI_DA = 5


def kiem_to_unc_lo(so_to, ten, so_byte, tong_truoc):
	"""Một tờ PDF (giải nén từ zip MB) có nhận được không. THUẦN. Trả câu lỗi
	hoặc rỗng. Cùng giới hạn với đường đọc zip trên máy chủ (_pdf_trong): mỗi
	tờ tới PDF_TOI_DA_BYTE, tổng giải nén tới ZIP_TOI_DA_BYTE, tối đa
	ZIP_TOI_DA_TEP tờ (Codex #847: không áp trần tệp zip lên dữ liệu chưa nén)."""
	if so_to > ZIP_TOI_DA_TEP:
		return "Tệp zip có %d tờ, quá %d. Tải từng phần từ MB." % (so_to, ZIP_TOI_DA_TEP)
	if so_byte > PDF_TOI_DA_BYTE:
		return "Tờ %s nặng quá %d MB. Tải lại tệp zip từ MB." % (ten, PDF_TOI_DA_BYTE // 1024 // 1024)
	if tong_truoc + so_byte > ZIP_TOI_DA_BYTE:
		return "Các tờ trong zip giải nén ra quá %d MB. Tải UNC của lô thành nhiều phần từ BIZ MBBank." % (ZIP_TOI_DA_BYTE // 1024 // 1024)
	return ""


def kiem_to_mb(so_to, ten, so_byte, tong_truoc):
	"""Một PDF (bảng kết quả hay tờ UNC) trong lượt "Tải kết quả từ MB" có nhận
	được không. THUẦN. Như kiem_to_unc_lo, chừa thêm chỗ cho bảng kết quả."""
	if so_to > ZIP_TOI_DA_TEP + TEP_MB_TOI_DA:
		return "Lượt tải có hơn %d tờ PDF. Tải UNC của lô thành nhiều phần từ BIZ MBBank." % (ZIP_TOI_DA_TEP + TEP_MB_TOI_DA)
	return kiem_to_unc_lo(0, ten, so_byte, tong_truoc)


def ten_zip_unc_lo(ten, ma):
	"""Tên tệp zip UNC cả lô gộp lại từ các tờ trình duyệt đã giải nén. THUẦN.
	Chỉ giữ phần tên (bỏ đường dẫn), luôn đuôi .zip; tên rỗng thì theo mã lô."""
	t = str(ten or "").replace("\\", "/").split("/")[-1].strip()
	if not t:
		t = "UNC-lo-%s.zip" % (ma or "")
	return t if la_zip(t) else t + ".zip"


def _zip_tu_to(lo, ds, zip_ten):
	"""Gộp các tờ PDF (trình duyệt giải nén từ zip MB, tải lên từng tờ) thành
	MỘT tệp zip gắn vào lô. Chỉ nhận tờ chính người bấm vừa tải, chưa gắn chứng
	từ khác, đúng PDF; tổng không quá ZIP_UNC_LO_TOI_DA_MB. Tệp gộp do chính máy
	chủ ghi nên bỏ qua trần tải lên của site (trần đó chặn người dùng gửi lên,
	không đổi Cài đặt hệ thống). Trả (tên File zip, [tên các tờ lẻ tạm])."""
	import io
	import zipfile

	if not ds:
		frappe.throw("Tệp zip không có tờ uỷ nhiệm chi nào. Chọn đúng tệp zip UNC của lô.")
	to, tong = [], 0
	for ten in ds:
		f = frappe.get_doc("File", ten)
		if f.owner != frappe.session.user or f.attached_to_doctype:
			frappe.throw("Tờ %s không phải tờ bạn vừa tải lên cho lô. Chọn tệp zip rồi đính lại." % (f.file_name or ten))
		b = _byte_tep(f)
		if b[:4] != b"%PDF":
			frappe.throw("Tờ %s không phải PDF. Chọn đúng tệp zip UNC tải từ BIZ MBBank." % (f.file_name or ten))
		loi = kiem_to_unc_lo(len(ds), f.file_name or ten, len(b), tong)
		if loi:
			frappe.throw(loi)
		tong += len(b)
		to.append((f.name, (f.file_name or ten).replace("\\", "/").split("/")[-1], b))
	z = io.BytesIO()
	dung = set()
	with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zz:
		for _n, ten, b in to:
			t, i = ten, 1
			while t in dung:
				i += 1
				t = "%d-%s" % (i, ten)
			dung.add(t)
			zz.writestr(t, b)
	loi = kiem_zip_unc_lo("gop.zip", len(z.getvalue()))
	if loi:
		frappe.throw(loi)
	g = frappe.get_doc({"doctype": "File", "file_name": ten_zip_unc_lo(zip_ten, lo.name), "content": z.getvalue(),
		"is_private": 1, "attached_to_doctype": DT, "attached_to_name": lo.name})
	_bo_tran_tai_len(g, len(z.getvalue()))
	g.insert(ignore_permissions=True)
	return g.name, [n for n, _t, _b in to]


def _bo_tran_tai_len(g, so_byte):
	"""Tệp do chính máy chủ ghi (đã kiểm giới hạn riêng) thì không chịu trần
	tải lên của site. Frappe nhánh mới có cờ skip_file_size_check, bản v16 đang
	phát hành (bench, site) CHƯA có nên che luôn hàm kiểm của đúng tệp này
	(bench #847 đỏ khi chỉ đặt cờ). Không đổi Cài đặt hệ thống."""
	g.flags.skip_file_size_check = True
	g.check_max_file_size = lambda: so_byte
ZIP_TOI_DA_TEP = 200
ZIP_TOI_DA_BYTE = 80 * 1024 * 1024
PDF_TOI_DA_BYTE = 8 * 1024 * 1024


def _chu_pdf(b):
	"""Chữ của mọi trang một tệp PDF. Tệp hỏng thì chuỗi rỗng."""
	import io

	try:
		from pypdf import PdfReader

		return "\n".join((p.extract_text() or "") for p in PdfReader(io.BytesIO(b)).pages[:20])
	except Exception:
		return ""


def _byte_tep(f):
	"""Byte gốc của tệp đã tải lên. Đọc thẳng tệp trên đĩa ở chế độ nhị phân;
	File.get_content của Frappe có bản trả chuỗi đã giải mã cho tệp không phải
	ảnh, mã hoá ngược làm hỏng zip (bench 17/12/2026: zip UNC MB bị báo "không
	phải PDF hay zip"). Tệp không nằm trên đĩa thì mới dùng get_content."""
	try:
		with open(f.get_full_path(), "rb") as fh:
			return fh.read()
	except Exception:
		b = f.get_content()
		if isinstance(b, str):
			b = b.encode("utf-8", "surrogateescape")
		return b or b""


def _pdf_trong(ten, b):
	"""Các PDF của một tệp tải lên: chính nó, hoặc các PDF trong tệp zip MB
	(BIZ MBBank tải UNC cả lô thành một zip, mỗi lệnh một tờ). Giới hạn số tệp
	và dung lượng giải nén; bỏ đường dẫn lạ. Trả [(tên, byte)]."""
	import io
	import zipfile

	ten = str(ten or "")
	if b[:4] == b"%PDF":
		return [(ten, b)]
	if not zipfile.is_zipfile(io.BytesIO(b)):
		frappe.throw("Tệp %s không phải PDF hay zip tải từ BIZ MBBank." % ten)
	ra, tong = [], 0
	with zipfile.ZipFile(io.BytesIO(b)) as z:
		ds = [i for i in z.infolist() if not i.is_dir()]
		if len(ds) > ZIP_TOI_DA_TEP:
			frappe.throw("Tệp zip có %d tệp, quá %d. Tải từng phần từ MB." % (len(ds), ZIP_TOI_DA_TEP))
		for i in ds:
			ten_i = i.filename.replace("\\", "/")
			if ten_i.startswith("/") or ".." in ten_i.split("/") or not ten_i.lower().endswith(".pdf"):
				continue
			if i.file_size > PDF_TOI_DA_BYTE:
				continue
			tong += i.file_size
			if tong > ZIP_TOI_DA_BYTE:
				frappe.throw("Tệp zip giải nén quá %d MB. Tải từng phần từ MB." % (ZIP_TOI_DA_BYTE // 1024 // 1024))
			d = z.read(i)
			if d[:4] == b"%PDF":
				ra.append((ten_i.rsplit("/", 1)[-1], d))
	return ra


def _tep_cua_lo(ds, lo):
	"""Bộ sinh (tên, byte) của các tệp người bấm vừa tải cho lô, đọc từng tệp
	một ngay trước khi kiểm cộng dồn (Codex #847): vượt trần thì dừng, không
	giữ byte của mọi tệp trong bộ nhớ trước."""
	for ten in ds:
		f = frappe.get_doc("File", ten)
		if f.owner != frappe.session.user or (f.attached_to_doctype and (f.attached_to_doctype, f.attached_to_name) != (DT, lo.name if lo else "")):
			frappe.throw("Tệp %s không phải tệp bạn vừa tải lên cho lô. Chọn tệp rồi tải lại." % (f.file_name or ten))
		yield f.file_name or ten, _byte_tep(f)


def _gom_pdf_mb(tep_lo):
	"""Mọi PDF của một lượt "Tải kết quả từ MB": dãy (tên tệp, byte), có thể
	là bộ sinh đọc dần từng tệp, -> [(tên, byte)]. Dừng ở tệp đầu tiên vượt
	trần, không đọc các tệp sau.
	Codex #847: trình duyệt giải nén zip rồi gửi từng tờ, nên tờ tới đây là PDF
	lẻ; mỗi tờ, tổng và số tờ chịu cùng giới hạn như zip đọc trên máy chủ, cộng
	dồn qua MỌI tệp của lượt tải."""
	pdfs, tong = [], 0
	for ten, b in tep_lo:
		for t, d in _pdf_trong(ten, b):
			loi = kiem_to_mb(len(pdfs) + 1, t, len(d), tong)
			if loi:
				frappe.throw(loi)
			tong += len(d)
			pdfs.append((t, d))
	return pdfs


def _dinh_unc_mb(ho_so, ten_tep, b, ft, ma):
	"""Đính một tờ UNC lẻ của MB vào hồ sơ (cùng ô unc_tep của nút Đính UNC).
	Tờ cùng mã bút toán đã có thì không đính lần hai. Trả True khi vừa đính."""
	from vagabond import tra_tien_app as tt

	loai_ct = _loai_ct(ho_so)
	if loai_ct == DT_PE:
		# Khoá phiếu: hai người tải kết quả cùng lúc thì ô uỷ nhiệm chi không mất tờ.
		frappe.db.get_value(DT_PE, ho_so, "name", for_update=True)
	elif loai_ct == DT_HT:
		# Khoá phiếu: lượt sinh phiếu chi cùng lúc không bỏ sót tờ vừa đính.
		frappe.db.get_value(DT_HT, ho_so, "name", for_update=True)
	if _tt_ho_so(ho_so, loai_ct) in ("Huy", "Tu choi"):
		return False
	# Tên "UNC-MB-<FT>-<mã lô>.pdf". Frappe có thể dán đuôi mã băm ngay trước
	# ".pdf" lúc lưu, nên nhận tờ đã đính theo phần đầu "UNC-MB-<FT>-" (có gạch
	# chặn sau FT), không theo tên đầy đủ.
	goc = "UNC-MB-%s-" % (ft or frappe.generate_hash(length=8))
	ten = goc + "%s.pdf" % ma
	cu = _unc_cua(ho_so, loai_ct)
	if ft and any((f.file_name or "").startswith(goc) for f in cu):
		return False
	noi = _ht().noi_dinh(ho_so) if loai_ct == DT_HT else (loai_ct, ho_so)
	f = frappe.get_doc({"doctype": "File", "file_name": ten, "content": b, "is_private": 1,
		"attached_to_doctype": noi[0], "attached_to_name": noi[1], ths.O_LOAI: "uy-nhiem-chi"})
	f.flags.ignore_permissions = True
	# Tờ tách từ zip MB đã qua giới hạn riêng (mỗi tờ tới PDF_TOI_DA_BYTE):
	# không chịu trần tải lên của site, như tệp zip gộp (bench #847).
	_bo_tran_tai_len(f, len(b))
	f.insert(ignore_permissions=True)
	if loai_ct == DT_PE:
		_tt().dinh_unc(ho_so, f, [x.file_url for x in cu])
	elif loai_ct == DT_HT:
		_ht().ghi_vet_unc(ho_so)
	else:
		frappe.db.set_value(DT_HS, ho_so, {"unc_tep": tt.gop_ma([x.name for x in cu] + [f.name]),
			"unc_nguoi": frappe.session.user, "unc_luc": now_datetime()}, update_modified=False)
	_vet_ho_so(ho_so, "Máy đính UNC %s từ tệp kết quả MB của lô %s." % (ten, ma), loai_ct)
	return True


def _doc_pdf_mb(pdfs):
	"""Phân loại các PDF tải từ BIZ MBBank: bảng kết quả lô, tờ UNC lẻ, tệp lạ.
	Trả ([doc_bang_lo + tep], [(doc_unc_mb + idx, tên, byte)], số tệp không đọc được)."""
	bang, uncs, la = [], [], 0
	for ten, b in pdfs:
		chu = _chu_pdf(b)
		g = _gon(chu)
		if "bulk transaction" in g or "giao dich lo" in g:
			bang.append(dict(doc_bang_lo(chu), tep=ten))
		elif "payment order" in g or "uy nhiem chi" in g:
			u = doc_unc_mb(chu)
			u["idx"] = len(uncs)
			uncs.append((u, ten, b))
		else:
			la += 1
	return bang, uncs, la


def _cau_bang_nham(b):
	"""Câu nói đúng tệp nào nhầm, của lô nào, ngày nào."""
	ma = sorted({r["app"] for r in b.get("dong") or [] if r.get("app")})
	lo = frappe.db.get_value(DT_DONG, {"parenttype": DT, "ho_so": ["in", ma]}, "parent", order_by="creation desc")
	return "Tệp %s là bảng kết quả của lô khác%s%s." % (b.get("tep") or "vừa tải", (" (" + lo + ")") if lo else "",
		(", MB tạo ngày %s" % getdate(b["ngay_tao"]).strftime("%d/%m/%Y")) if b.get("ngay_tao") else "")


def _lo_cua_ref(refs):
	"""{số tham chiếu MB: {mã lô}} theo dòng tiền ra trên sao kê, thiếu thì theo số đã lưu
	trên lô. Sao kê là nguồn thật: mã lô và số tham chiếu nằm trên CÙNG một dòng, nên UNC cũ
	của lô đã huỷ không thể vào lô mới dù trùng mã hồ sơ."""
	ra = {x: set() for x in refs if x}
	for ref in ra:
		for h in frappe.db.sql(
			"""select description, reference_number from `tabBank Transaction`
			where docstatus = 1 and withdrawal > 0 and ifnull(deposit, 0) = 0
			and (description like %s or reference_number like %s)""", ("%" + ref + "%",) * 2, as_dict=True):
			if ref in ref_trong(h.get("description"), h.get("reference_number")):
				ra[ref] |= ma_lo_trong(h.get("description")) | ma_lo_trong(h.get("reference_number"))
		ra[ref] = {x for x in ra[ref] if frappe.db.exists(DT, x)}
		if not ra[ref]:
			for ten in frappe.get_all(DT, filters={"ket_qua_mb": ["like", "%" + ref + "%"]}, pluck="name", limit_page_length=0):
				if ref in bang_theo_dot(_kq_mb(frappe.get_doc(DT, ten))):
					ra[ref].add(ten)
	return ra


def chia_tep_theo_lo(cac_bang, uncs, lo_cua, ma="", ds_ho_so=()):
	"""Xếp các bảng kết quả và tờ UNC của một lượt tải về đúng lô. THUẦN.

	lo_cua: `_lo_cua_ref`. ma, ds_ho_so: lô đang mở và hồ sơ của nó, "" khi thả ở danh sách.
	Sao kê chưa có số tham chiếu thì chỉ nhận bảng có mã hồ sơ của lô đang mở (như trước);
	tờ UNC lẻ thì không đoán. Trả ({lô: {ref: {"bang", "uncs"}}}, [bảng chưa xếp được],
	{ref: số tờ UNC chưa xếp được}, [ref nằm ở nhiều lô])."""
	theo, bang_bo, unc_bo, nhieu, cho = {}, [], {}, [], {}
	for b in cac_bang:
		ref = b.get("ref") or ""
		lo = lo_cua.get(ref) or set()
		if len(lo) > 1:
			nhieu.append(ref)
			continue
		co_ma = {x.get("app") for x in b.get("dong") or []} & set(ds_ho_so)
		ten = next(iter(lo), "") or (ma if ma and (co_ma or not any(x.get("app") for x in b.get("dong") or [])) else "")
		if not ten:
			bang_bo.append(b)
			continue
		cho.setdefault(ref, ten)
		theo.setdefault(ten, {}).setdefault(ref, {"bang": None, "uncs": []})["bang"] = b
	for x in uncs:
		ref = x[0].get("ref") or ""
		lo = lo_cua.get(ref) or set()
		ten = next(iter(lo)) if len(lo) == 1 else (cho.get(ref) if ref else "")
		if len(lo) > 1:
			nhieu.append(ref)
		elif ten:
			theo.setdefault(ten, {}).setdefault(ref, {"bang": None, "uncs": []})["uncs"].append(x)
		else:
			unc_bo[ref] = unc_bo.get(ref, 0) + 1
	return theo, bang_bo, unc_bo, sorted(set(nhieu))


def _cau_chua_xep(bang_bo, unc_bo, nhieu, trong_lo):
	"""Câu nói rõ tệp nào chưa vào lô nào và làm gì tiếp."""
	ra = [_cau_bang_nham(b) if trong_lo else "Tệp %s: số tham chiếu ···%s chưa có tiền ra trên sao kê nên máy chưa biết của lô nào. Đợi sao kê về rồi tải lại." % (
		b.get("tep") or "vừa tải", (b.get("ref") or "")[-4:]) for b in bang_bo]
	for ref, n in unc_bo.items():
		ra.append("%d tờ UNC %s." % (n, ("mang số tham chiếu ···%s chưa có tiền ra trên sao kê nên chưa đính. Đợi sao kê về rồi tải lại%s" % (ref[-4:], ", hoặc tải kèm bảng kết quả lô" if trong_lo else ""))
			if ref else "máy không đọc được số tham chiếu lô nên chưa đính"))
	return ra + ["Số tham chiếu ···%s nằm ở nhiều lô trên sao kê, máy không tự xếp." % x[-4:] for x in nhieu]


def _dinh_uncs_lo(lo, dong, uncs):
	"""Đính các tờ UNC đã xếp đúng lô vào đúng hồ sơ. Trả (tờ không đính, số tờ vừa đính)."""
	uncs = [(dict(u, idx=i), t, b) for i, (u, t, b) in enumerate(uncs)]
	kq = doi_chieu_mb(dong, None, [u for u, _t, _b in uncs])
	da_dinh = 0
	for x in kq["unc"]:
		_u, ten, b = uncs[x["idx"]]
		if _dinh_unc_mb(x["ho_so"], ten, b, x["ft"], lo.name):
			da_dinh += 1
	return kq["unc_bo"], da_dinh


def _luu_kq_mb(lo, dong, moi):
	"""Lưu kết quả các lần chuyển vừa đọc, giữ nguyên lần khác đã lưu. moi: {ref: {"bang", "uncs"}}."""
	theo = bang_theo_dot(_kq_mb(lo), [n["bang"] for n in moi.values() if n["bang"]])
	for ref, n in moi.items():
		if n["uncs"] and ref:
			theo[ref] = bang_tu_unc([u for u, _t, _b in n["uncs"]], theo.get(ref))
	bang = gop_bang(list(theo.values()))
	kq = doi_chieu_mb(dong, bang, [])
	lo.ket_qua_mb = json.dumps({
		"ref": bang["ref"], "refs": bang.get("refs") or [bang["ref"]], "tong": bang["tong"], "so_gd": bang["so_gd"], "ngay_tao": bang.get("ngay_tao") or "",
		"dong": [{"app": r["app"], "tien": r["tien"], "ok": r["ok"], "trang_thai": r["trang_thai"], "ft": r["ft"]} for r in bang["dong"]],
		"thanh_cong": kq["thanh_cong"], "loi": kq["loi"], "ngoai_lo": kq["ngoai_lo"], "tong_loi": kq["tong_loi"],
		"bang_theo": theo, "tu_unc": 1 if any(b.get("tu_unc") for b in theo.values()) else 0,
	}, ensure_ascii=False)
	lo.ket_qua_mb_luc = now_datetime()
	lo.ket_qua_mb_boi = frappe.session.user


def _unc_lo_tu_zip(lo, f):
	"""v886: zip UNC đính ở ô UNC cả lô. Phải có ít nhất một tờ UNC MB. Biết số tham chiếu
	của lô (theo sao kê, hay bảng kết quả đã tải) thì đính luôn từng tờ vào hồ sơ; chưa biết
	thì chỉ lưu, máy đính từ zip đã lưu khi tải bảng kết quả lô."""
	_bang, uncs, la = _doc_pdf_mb(_pdf_trong(f.file_name or f.name, _byte_tep(f)))
	if not uncs:
		frappe.throw("Tệp zip không có tờ uỷ nhiệm chi nào của BIZ MBBank. Chọn đúng tệp zip UNC của lô (không giải nén, không đổi tên tệp bên trong).")
	ds_ho_so = [d.ho_so for d in lo.dong]
	lo_cua = _lo_cua_ref({u.get("ref") for u, _t, _b in uncs})
	theo, _bb, unc_bo, nhieu = chia_tep_theo_lo([], uncs, lo_cua, lo.name, ds_ho_so)
	khac = sorted(set(theo) - {lo.name})
	if khac:
		frappe.throw("Tệp zip này có UNC của lô %s, không phải lô %s: số tham chiếu trên sao kê là của lô đó. Chọn lại đúng tệp zip của lô." % (", ".join(khac), lo.name))
	if nhieu:
		frappe.throw(" ".join(_cau_chua_xep([], {}, nhieu, True)))
	if bang_cua_lo_khac(ds_ho_so, {"dong": [u for u, _t, _b in uncs]}):
		frappe.throw("Tệp zip này là UNC của lô khác: không tờ nào thuộc lô %s. Chọn lại đúng tệp zip của lô." % lo.name)
	refs = [x for x in bang_theo_dot(_kq_mb(lo)) if x]
	if unc_bo and (refs or theo):
		frappe.throw("Có %d tờ UNC không mang số tham chiếu của lô này (···%s): thuộc lô MB khác, hoặc lần chuyển mới chưa lên sao kê. "
			"Chọn đúng tệp của lô, hoặc đợi sao kê về rồi đính lại." % (sum(unc_bo.values()), ", ···".join(x[-4:] for x in refs or theo[lo.name])))
	dong = [{"ho_so": d.ho_so, "so_tien": flt(d.so_tien)} for d in lo.dong]
	ra = {"co_bang": False, "thanh_cong": 0, "so_dong": len(dong), "loi": [], "unc_moi": 0, "unc_bo": [],
		"khong_doc": la, "so_to": len(uncs), "chua_ref": 0 if theo else 1}
	if theo:
		ra["unc_bo"], ra["unc_moi"] = _dinh_uncs_lo(lo, dong, uncs)
		_luu_kq_mb(lo, dong, theo[lo.name])
	return ra


def _tep_unc_lo(lo):
	"""Tên các tệp UNC cả lô đã đính ở chính lô này, mới trước cũ sau. Lô chuyển nhiều
	đợt thì mỗi đợt một tệp zip, đính tệp sau không làm mất tệp trước (29/12/2026)."""
	ten = lo.get("unc_lo_tep")
	if not ten:
		return []
	ds = [f for f in frappe.get_all("File", filters={"attached_to_doctype": DT, "attached_to_name": lo.name},
		fields=["name", "file_name", "file_url"] + ths.cot(), order_by="creation desc", limit_page_length=0)
		if f.name == ten or la_zip(f.file_name)]
	return sorted(ds, key=lambda f: f.name != ten)


def _uncs_cua_unc_lo(lo):
	"""Các tờ UNC trong MỌI zip đã đính ở ô UNC cả lô của chính lô này, hoặc []."""
	ra = []
	for f in _tep_unc_lo(lo):
		if la_zip(f.file_name):
			for u, ten, b in _doc_pdf_mb(_pdf_trong(f.file_name, _byte_tep(frappe.get_doc("File", f.name))))[1]:
				ra.append((dict(u, idx=len(ra)), ten, b))
	return ra


def _nap_vao_lo(lo, nhom, la=0, bo_tep=()):
	"""Lưu kết quả và đính UNC đã xếp đúng cho MỘT lô (đã khoá). Không ghi sổ."""
	if lo.trang_thai == TT_HUY:
		frappe.throw("Lô %s đã huỷ." % lo.name)
	if not cint(lo.xuat_ban):
		frappe.throw("Lô %s chưa xuất tệp MB nên chưa có kết quả chuyển. Xuất tệp, chuyển trên MB rồi mới tải kết quả." % lo.name)
	dong = [{"ho_so": d.ho_so, "so_tien": flt(d.so_tien)} for d in lo.dong]
	uncs = [x for n in nhom.values() for x in n["uncs"]]
	co_bang = any(n["bang"] for n in nhom.values())
	bo_zip = ""
	if co_bang and not uncs:
		# v886: zip UNC đã đính ở ô UNC cả lô trước khi có bảng thì giờ đính từng tờ, kế
		# toán không phải chọn lại zip. Zip lệch số tham chiếu thì báo, không chặn lưu bảng.
		refs = set(nhom) | set(bang_theo_dot(_kq_mb(lo)))
		da_co = _uncs_cua_unc_lo(lo)
		uncs = [x for x in da_co if x[0].get("ref") and x[0]["ref"] in refs]
		for x in uncs:
			nhom.setdefault(x[0]["ref"], {"bang": None, "uncs": []})["uncs"].append(x)
		if da_co and not uncs:
			bo_zip = "Zip UNC cả lô đã đính không mang số tham chiếu ···%s của lô: máy chưa đính tờ nào, đính lại đúng zip của lô." % ", ···".join(x[-4:] for x in refs)
	unc_bo, da_dinh = _dinh_uncs_lo(lo, dong, uncs)
	_luu_kq_mb(lo, dong, nhom)
	_luu(lo)
	man = _cho_man(lo)
	mb = man["mb"] or {}
	_vet(lo, "Tải kết quả MB (tham chiếu %s): %d/%d lệnh thành công, %d tờ UNC đính mới%s%s." % (
		", ".join("···" + x[-4:] for x in nhom if x) or "không đọc được", mb.get("thanh_cong") or 0, len(dong), da_dinh,
		(", %d tệp không đọc được" % la) if la else "", (". Chưa dùng: " + " ".join(bo_tep)) if bo_tep else ""))
	man["nap"] = {"co_bang": True, "thanh_cong": mb.get("thanh_cong") or 0, "so_dong": len(dong), "loi": mb.get("loi") or [],
		"unc_moi": da_dinh, "unc_bo": unc_bo + ([bo_zip] if bo_zip else []), "khong_doc": la, "bo_tep": list(bo_tep), "xep": [],
		"thieu_unc": _thieu_unc(lo)}
	return man


def _thieu_unc(lo):
	"""Lô đã có tiền ra còn thiếu bao nhiêu tờ UNC, đọc theo dữ liệu hiện tại."""
	kq = _kq_mb(lo)
	ds = [d.ho_so for d in lo.dong]
	co = [d.ho_so for d in lo.dong if _unc_cua(d.ho_so, d.get("loai_ct") or DT_HS)]
	return so_unc_thieu(ds, _dong_gop(lo.name, kq.get("refs") or kq.get("ref") or ""), co, _lenh_hong(kq))


def _lenh_hong(kq):
	return [x["app"] for x in kq.get("dong") or [] if x.get("app") and not x.get("ok")]


def _nap_tep(ds, ma=""):
	"""Đọc các tệp tải từ BIZ MBBank, xếp từng bảng, từng tờ UNC về đúng lô theo số tham
	chiếu rồi lưu. ma: lô đang mở, "" khi thả ở danh sách. Lô nào hỏng thì lùi riêng lô đó.
	Trả ({lô: màn hoặc {"hong": câu}}, [câu về tệp chưa xếp được], số tệp không đọc được)."""
	# v889: trình duyệt giải nén zip UNC và gửi từng tờ, nên số tệp tới đây có
	# thể là bảng kết quả cộng mọi tờ UNC của lô.
	if not ds or len(ds) > TEP_MB_TOI_DA + ZIP_TOI_DA_TEP:
		frappe.throw("Chọn từ 1 tới %d tệp tải từ BIZ MBBank (tệp zip UNC, bảng kết quả lô)." % TEP_MB_TOI_DA)
	mo = frappe.get_doc(DT, ma) if ma else None
	cac_bang, uncs, la = _doc_pdf_mb(_gom_pdf_mb(_tep_cua_lo(ds, mo)))
	if not cac_bang and not uncs:
		frappe.throw("Máy không đọc được bảng kết quả lô hay tờ UNC nào trong tệp. Tải đúng tệp zip UNC hay PDF từ BIZ MBBank (không chụp ảnh).")
	lo_cua = _lo_cua_ref({x.get("ref") for x in cac_bang} | {u.get("ref") for u, _t, _b in uncs})
	theo, bang_bo, unc_bo, nhieu = chia_tep_theo_lo(cac_bang, uncs, lo_cua, ma, [d.ho_so for d in mo.dong] if mo else ())
	bo = _cau_chua_xep(bang_bo, unc_bo, nhieu, bool(ma))
	if not theo:
		frappe.throw(" ".join(bo) + " Máy chưa lưu gì.")
	cua_tep = {}
	for ten_lo, nhom in theo.items():
		for n in nhom.values():
			for t in ([n["bang"].get("tep")] if n["bang"] else []) + [t for _u, t, _b in n["uncs"]]:
				cua_tep.setdefault(t, set()).add(ten_lo)
	ra = {}
	# Khoá theo thứ tự mã lô: hai người thả cùng lúc không khoá chéo nhau.
	for ten_lo in sorted(theo):
		diem = "vgb_nap_mb"
		frappe.db.savepoint(diem)
		try:
			ra[ten_lo] = _nap_vao_lo(_mo(ten_lo), theo[ten_lo], la if ten_lo == ma else 0, bo if ten_lo == ma else ())
		except frappe.ValidationError as e:
			if ten_lo == ma:
				raise
			frappe.db.rollback(save_point=diem)
			frappe.clear_messages()
			ra[ten_lo] = {"hong": str(e) or "Chưa lưu được."}
	for ten in ds:
		cua = cua_tep.get(frappe.db.get_value("File", ten, "file_name") or ten) or (set(theo) if len(theo) == 1 and not bo else set())
		if len(cua) == 1 and "hong" not in ra[min(cua)]:
			frappe.db.set_value("File", ten, {"attached_to_doctype": DT, "attached_to_name": min(cua), "is_private": 1}, update_modified=False)
	return ra, bo, la


def _cau_lo(ma, m):
	"""Một dòng kết quả của một lô cho hộp thông báo."""
	if "hong" in m:
		return "%s: %s" % (ma, m["hong"])
	n = m["nap"]
	return "%s: %d/%d lệnh thành công, đính mới %d tờ UNC%s." % (ma, n["thanh_cong"], n["so_dong"], n["unc_moi"],
		(", còn thiếu %d tờ" % n["thieu_unc"]) if n["thieu_unc"] else ", đủ UNC")


@frappe.whitelist(methods=["POST"])
def nap_ket_qua_mb(ma, tep=None):
	"""v861: kế toán tải tệp kết quả lô từ BIZ MBBank (anh Việt 16/12/2026), từ trong lô.

	Nhận tệp zip UNC lẻ (mỗi lệnh một tờ) và/hoặc bảng "Thông tin chi tiết giao dịch lô"
	(PDF). Máy đối chiếu số tham chiếu với sao kê, mã APP và số tiền với lô, lưu kết quả
	lên lô (không lưu số tài khoản), đính đúng tờ UNC vào từng hồ sơ. Tệp của lô khác thì
	xếp về đúng lô đó và báo. Không ghi sổ: kết quả chỉ là căn cứ để "Ghi nhận các dòng đã
	khớp" tách dòng sao kê gộp."""
	hs = _hs()
	_chan(hs.VAI_FIN, "tải kết quả lô từ MB")
	lo = _mo(ma)
	if lo.trang_thai == TT_HUY:
		frappe.throw("Lô %s đã huỷ." % ma)
	kq, bo, la = _nap_tep(hs._tep_hop_le(tep), ma)
	frappe.db.commit()
	ra = kq.pop(ma, None)
	if not ra:
		lo = frappe.get_doc(DT, ma)
		ra = _cho_man(lo)
		ra["nap"] = {"co_bang": False, "thanh_cong": 0, "so_dong": len(lo.dong), "loi": [], "unc_moi": 0, "unc_bo": [], "khong_doc": la,
			"bo_tep": bo, "xep": [], "thieu_unc": _thieu_unc(lo)}
	ra["nap"]["xep"] = [_cau_lo(k, m) for k, m in kq.items()]
	return ra


@frappe.whitelist(methods=["POST"])
def nap_tep_mb(tep=None):
	"""Thả tệp kết quả MB ở danh sách lô, máy tự xếp về đúng lô theo số tham chiếu trên sao
	kê (anh Việt 29/12/2026 chọn "Làm trọn, chia hai đợt"). Một lượt được nhiều lô."""
	hs = _hs()
	_chan(hs.VAI_FIN, "tải kết quả lô từ MB")
	kq, bo, la = _nap_tep(hs._tep_hop_le(tep))
	frappe.db.commit()
	return {"lo": [{"ma": k, "cau": _cau_lo(k, m), "ok": 0 if "hong" in m else 1,
		"loi": [] if "hong" in m else m["nap"]["loi"] + m["nap"]["unc_bo"]} for k, m in kq.items()], "bo": bo, "khong_doc": la}


def viec_thieu_unc(ds_lo=None, ds_bt=None):
	"""Các lô đã xuất tệp, tiền đã ra mà còn thiếu UNC, cho Việc cần làm của Kế toán.
	Đủ UNC thì dòng tự mất. Trả [{ma, thieu, so_dong, tien, ngay}].

	ds_lo, ds_bt: chỉ đọc các lô, các dòng sao kê này (ca kiểm); None là tất cả."""
	loc = {"trang_thai": TT_DA_XUAT}
	if ds_lo is not None:
		loc["name"] = ["in", list(ds_lo)]
	los = [] if ds_lo is not None and not ds_lo else frappe.get_all(DT, filters=loc, fields=["name", "creation", "tong", "ket_qua_mb"], limit_page_length=0)
	if not los:
		return []
	tho = {x.name: _refs(_kq_mb(frappe._dict(ket_qua_mb=x.ket_qua_mb))) for x in los}
	hang = _sao_ke_gop(sorted({r for ds in tho.values() for r in ds}), getdate(min(x.creation for x in los)), ds_bt)
	ra = []
	for lo in los:
		if not any(cua_lo(h, lo.name, tho[lo.name]) for h in hang):
			continue
		ds = frappe.get_all(DT_DONG, filters={"parent": lo.name, "parenttype": DT}, fields=["ho_so", "loai_ct"], limit_page_length=0)
		# Đọc lại kèm dòng của lô: bảng tải nhầm từ lô khác không được tính số tham chiếu.
		kq = _kq_mb(frappe._dict(ket_qua_mb=lo.ket_qua_mb, dong=ds))
		gop = [{"so_lenh": so_lenh_trong(h.get("description")), "ngay": str(h.get("date") or "")} for h in hang if cua_lo(h, lo.name, _refs(kq))]
		n = so_unc_thieu([d.ho_so for d in ds], gop, [d.ho_so for d in ds if _unc_cua(d.ho_so, d.loai_ct or DT_HS)], _lenh_hong(kq))
		if n:
			ra.append({"ma": lo.name, "thieu": n, "so_dong": len(ds), "tien": flt(lo.tong), "ngay": min(g["ngay"] for g in gop)})
	return ra


@frappe.whitelist(methods=["POST"])
def da_chia_se(ma, ho_so):
	"""Ghi người, giờ mở bảng chia sẻ UNC cho nhà cung cấp không có email.

	Máy không đọc được Zalo nên chỉ ghi "đã mở chia sẻ", không ghi "đã gửi"."""
	hs = _hs()
	_chan(hs.VAI_LAP | hs.VAI_FIN, "chia sẻ UNC")
	ten = frappe.db.get_value(DT_DONG, {"parent": ma, "parenttype": DT, "ho_so": ho_so}, "name")
	if not ten:
		frappe.throw("Hồ sơ %s không nằm trong lô %s." % (ho_so, ma))
	if not _unc_cua(ho_so):
		frappe.throw("Hồ sơ %s chưa có UNC. Kế toán đính UNC trước." % ho_so)
	luc = now_datetime()
	frappe.db.set_value(DT_DONG, ten, {"chia_se_luc": luc, "chia_se_boi": frappe.session.user}, update_modified=False)
	_vet_ho_so(ho_so, "Mở bảng chia sẻ UNC cho nhà cung cấp (lô %s). Máy không thấy tin đã tới nhà cung cấp chưa." % ma)
	frappe.db.commit()
	return {"ok": 1, "luc": str(luc)}
