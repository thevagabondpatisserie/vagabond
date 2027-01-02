# -*- coding: utf-8 -*-
"""Gom tin "tiền vào / tiền ra chưa có chứng từ" theo nhóm việc (anh Việt 19/11/2026).

Hai tin 08:00 của nhóm Kế toán (kt_tien_chua_gan, kt_tien_ra_chua_gan) trước đây
liệt kê 10 khoản lớn nhất rồi "+106 khoản khác": kế toán không biết bắt đầu từ
đâu, và cùng một loại việc (tiền Grab về, trừ thẻ Visa) hiện lại mỗi sáng. Anh
Việt chốt 19/11/2026:
- chỉ nhắc khoản từ MOC_NHAC (01/11/2026) trở đi, khoản cũ hơn kế toán bỏ qua;
- tin tiền vào chỉ đếm tài khoản chính của công ty (không đếm quỹ tạm ứng);
- tin gom theo nhóm việc: mỗi nhóm một dòng (bao nhiêu khoản, bao nhiêu tiền,
  làm gì), chỉ nhóm "chưa rõ nguồn" mới liệt kê từng khoản.

Mọi hàm ở đây THUẦN (không chạm Frappe) để kiểm thử không cần site.
"""

import re

MOC_NHAC = "2026-11-01"

# (khoá, tên nhóm, việc cần làm, mẫu nhận diện trên nội dung sao kê). Thứ tự là
# thứ tự xét: mẫu đứng trước thắng.
NHOM_VAO = (
	("noi_bo", "Chuyển nội bộ giữa tài khoản công ty",
		# v718 (chị Dung lập đúng bút toán mà tin vẫn nhắc): nói rõ bước gắn sao kê.
		"Kế toán lập bút toán chuyển tiền ở Bút toán rồi bấm Gắn sao kê.",
		re.compile(r"NOI\s*BO|CHUYEN\s*TIEN\s*TU\s*SHINHAN", re.I)),
	# v728 (chị Dung 07/12/2026): thêm tiền máy quẹt thẻ Shinhan về ("Shinhan thanh toan cho MID ...").
	# Trước bản này dòng đó rơi vào Chưa rõ nguồn. Việc cần làm đổi theo nút máy soạn bút toán.
	("doi_tac", "Tiền đối tác về (Grab, ShopeeFood, OnePay, Xanh SM, beFood, Payoo, thẻ Shinhan)",
		"Máy soạn sẵn bút toán: kế toán mở Sao kê chưa có chứng từ, kiểm rồi bấm Duyệt và ghi sổ.",
		re.compile(r"GRAB|SHOPEE|AIRPAY|ONEPAY|\bGSM\b|XANH\s*SM|GREEN\s*SM|BEFOOD|BE\s*GROUP|PAYOO|"
			r"SHINHAN\s*THANH\s*TOAN\s*CHO\s*MID", re.I)),
	("pancake", "Khách chuyển cho đơn chưa có hoá đơn",
		"Đơn đặt trước: chờ tới ngày giao. Đơn đã giao: Sales bấm Đã giao, máy tự lập hoá đơn trong 30 phút.",
		re.compile(r"S\d+O\d+T", re.I)),
)
NHOM_RA = (
	# v1230: MB trừ cả lô chi một dòng, nội dung chỉ mang mã lô (cùng khuôn mã với lo_chi.ma_lo_trong).
	("lo_chi", "Lô chi MB đã trừ tiền",
		"Kế toán mở Sao kê chưa có chứng từ, bấm Duyệt: máy ghi nhận các hồ sơ của lô đã đủ duyệt và uỷ nhiệm chi.",
		re.compile(r"LC[\s.\-_/]{0,2}\d{6}[\s.\-_/]{0,2}\d{3}(?!\d)", re.I)),
	("meta_the", "Quảng cáo Meta trừ thẻ Visa MB",
		"Máy soạn sẵn bút toán cả tháng; kế toán mở Đối soát chi phí Meta, kiểm rồi bấm Ghi sổ bút toán.",
		re.compile(r"RETAIL.*(FACEBK|FACEBOOK)", re.I)),
	("the", "Trừ thẻ Visa (Meta, phần mềm, phí ngoại tệ)",
		"Kế toán mở Sao kê chưa có chứng từ: khoản máy soạn sẵn thì bấm Duyệt, khoản còn lại lập bút toán rồi bấm Gắn sao kê.",
		re.compile(r"RETAIL\s*VISA|VISADN|MASTERCARD|\bPOS\b|POS\s*RETAIL", re.I)),
	("thue", "Nộp thuế, phí nhà nước",
		"Kế toán lập phiếu chi nộp thuế.",
		re.compile(r"\bMTC\s*:|\bCQT\s*:|NOP\s*THUE|THUE\s*CO\s*SO|NSNN", re.I)),
	("ncc", "Trả nhà cung cấp chưa nối phiếu chi",
		"Kế toán mở phiếu chi tương ứng, chọn đúng dòng sao kê.",
		# v680: mã chuẩn chung APP-261201-000099 (ma_chung_tu), có gạch, khoảng trắng hay viết liền.
		re.compile(r"TT\s*HD\s*NCC|\bAPP[\s.\-]*(?:\d{6}[\s.\-]*\d{6}|\d{2}[\s.\-]*\d{2}[\s.\-]*\d{3})", re.I)),
)
# v925 (anh Việt chọn 21/12/2026, "Bỏ APP, máy soát hồ sơ và ghi sổ"): thẻ tín dụng Shinhan tự trừ nợ
# từ tài khoản ngân hàng vào ngày đến hạn, không lập hồ sơ thanh toán. Khoản tiền ra đúng số
# "Đến hạn thanh toán" của MỘT kỳ sao kê thẻ, trong khoảng từ ngày sao kê tới SO_NGAY_SAU_HAN ngày
# sau ngày đến hạn, là ngân hàng tự trừ: máy soạn Nợ phải trả thẻ (3411) / Có tài khoản ngân hàng.
# Nhận theo số liệu sao kê thẻ chứ không theo chữ trên sao kê ngân hàng (chưa có mẫu chữ thật).
NHOM_TRA_NO_THE = ("tra_no_the", "Ngân hàng tự trừ nợ thẻ tín dụng",
	"Máy soạn sẵn bút toán trả nợ thẻ theo sao kê thẻ: kế toán mở Sao kê chưa có chứng từ, kiểm rồi bấm Duyệt và ghi sổ.")
SO_NGAY_SAU_HAN = 5
KHAC_VAO = ("khac", "Chưa rõ nguồn", "Kế toán xác định từng khoản; đã lập bút toán thì mở bút toán, bấm Gắn sao kê:")
KHAC_RA = ("khac", "Chưa rõ nội dung", "Kế toán xác định từng khoản; đã lập bút toán thì mở bút toán, bấm Gắn sao kê:")


# v728: đối tác của một dòng tiền vào, theo nội dung sao kê. Khoá trùng `can_tru_phi.DOI_TAC`
# (một nguồn cho hình thức thanh toán của đối tác). Dòng nhóm đối tác mà không khớp mẫu nào
# thì máy không soạn bút toán. Mẫu đứng trước thắng. v765: thêm beFood (hình thức BeFood).
DOI_TAC_SAO_KE = (
	("shinhan", re.compile(r"SHINHAN\s*THANH\s*TOAN\s*CHO\s*MID", re.I)),
	("onepay", re.compile(r"ONEPAY", re.I)),
	("payoo", re.compile(r"PAYOO", re.I)),
	("grab", re.compile(r"GRAB", re.I)),
	("shopee", re.compile(r"SHOPEE|AIRPAY", re.I)),
	("greensm", re.compile(r"\bGSM\b|XANH\s*SM|GREEN\s*SM", re.I)),
	("befood", re.compile(r"BE\s*FOOD", re.I)),
)


def doi_tac_cua(mo_ta):
	"""Khoá đối tác của một dòng tiền vào nhóm đối tác, hoặc None. THUẦN."""
	if nhom_cua(mo_ta, NHOM_VAO) != "doi_tac":
		return None
	s = str(mo_ta or "")
	for k, mau in DOI_TAC_SAO_KE:
		if mau.search(s):
			return k
	return None


def but_toan_doi_tac(tk_ngan_hang, tk_cho, tien):
	"""Hai dòng bút toán máy soạn cho tiền đối tác về. THUẦN.

	Nợ tài khoản ngân hàng nhận tiền, Có tài khoản chờ tiền về của hình thức thanh toán đối tác,
	đúng số tiền còn chưa có chứng từ của dòng sao kê. Phí đối tác giữ lại không nằm ở đây: phần
	đó ở lại tài khoản chờ tiền về tới khi cấn hoá đơn phí (Phí đối tác đã giữ lại)."""
	tien = round(_f(tien))
	if not tk_ngan_hang or not tk_cho or tien <= 0 or tk_ngan_hang == tk_cho:
		return []
	return [{"tk": tk_ngan_hang, "no": tien, "co": 0}, {"tk": tk_cho, "no": 0, "co": tien}]


def ky_tra_no_khop(ngay, tien, cac_ky):
	"""Kỳ sao kê thẻ mà khoản tiền ra này trả đúng số Đến hạn thanh toán, hoặc None. THUẦN.

	cac_ky: [{"ma", "den_han", "tu", "den", ...}], tu = ngày sao kê, den = ngày đến hạn cộng
	SO_NGAY_SAU_HAN (cua_so_tra_no). Một kỳ đọc ở hai bản (thư và tải tay) cùng ngày, cùng số là
	một kỳ. Khớp hai kỳ khác nhau thì không đoán: trả None, kế toán tự lập."""
	ngay = str(ngay or "")[:10]
	t = round(_f(tien))
	if t <= 0 or len(ngay) < 10:
		return None
	ung, da = [], set()
	for k in cac_ky or []:
		dh = round(_f(k.get("den_han")))
		tu, den = str(k.get("tu") or "")[:10], str(k.get("den") or "")[:10]
		if dh <= 0 or dh != t or len(tu) < 10 or len(den) < 10 or not (tu <= ngay <= den):
			continue
		khoa = (tu, den, dh)
		if khoa in da:
			continue
		da.add(khoa)
		ung.append(k)
	return ung[0] if len(ung) == 1 else None


def cua_so_tra_no(ngay_sao_ke, ngay_den_han, so_ngay=SO_NGAY_SAU_HAN):
	"""(từ, đến) của khoản ngân hàng tự trừ nợ một kỳ sao kê thẻ. THUẦN. Thiếu ngày thì (None, None)."""
	from datetime import date, timedelta

	try:
		y, m, d = str(ngay_den_han or "")[:10].split("-")
		den = str(date(int(y), int(m), int(d)) + timedelta(days=int(so_ngay)))
	except (TypeError, ValueError):
		return None, None
	tu = str(ngay_sao_ke or "")[:10]
	return (tu, den) if len(tu) == 10 and tu <= den else (None, None)


def but_toan_tra_no_the(tk_the, tk_ngan_hang, tien):
	"""Hai dòng bút toán ngân hàng tự trừ nợ thẻ: Nợ phải trả thẻ / Có tài khoản ngân hàng. THUẦN."""
	tien = round(_f(tien))
	if not tk_the or not tk_ngan_hang or tien <= 0 or tk_the == tk_ngan_hang:
		return []
	return [{"tk": tk_the, "no": tien, "co": 0}, {"tk": tk_ngan_hang, "no": 0, "co": tien}]


def _f(x):
	try:
		return float(x or 0)
	except (TypeError, ValueError):
		return 0.0


def tien(x):
	return "{:,.0f}".format(round(_f(x))).replace(",", ".") + " đ"


def ngay_dm(ngay):
	s = str(ngay or "")[:10]
	return "%s/%s" % (s[8:10], s[5:7]) if len(s) == 10 else s


def rut(s, n=60):
	s = re.sub(r"\s+", " ", str(s or "")).strip()
	return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def tu_moc(ngay, moc=MOC_NHAC):
	"""Khoản có thuộc phạm vi nhắc không: ngày từ mốc trở đi. Ngày rỗng thì không."""
	s = str(ngay or "")[:10]
	return bool(s) and s >= moc


def nhom_cua(mo_ta, bang):
	"""Khoá nhóm của một dòng sao kê theo bảng mẫu; không mẫu nào khớp thì "khac"."""
	s = str(mo_ta or "")
	for khoa, _ten, _viec, mau in bang:
		if mau.search(s):
			return khoa
	return "khac"


# Chữ của TIN (anh Việt 02/01/2027: tin "rối như canh hẹ"): mỗi nhóm một dòng "mấy khoản gì, bao nhiêu tiền: bấm gì".
# Câu việc đầy đủ trên màn vẫn ở NHOM_VAO, NHOM_RA. Nhóm thiếu chữ ngắn thì ca kiểm báo đỏ.
CHU_TIN = {
	"noi_bo": ("chuyển giữa tài khoản công ty", "lập bút toán chuyển tiền rồi Gắn sao kê"),
	"doi_tac": ("đối tác trả tiền (Grab, thẻ, OnePay...)", "kiểm rồi bấm Duyệt"),
	"pancake": ("khách trả cho đơn chưa có hoá đơn", "xem đơn đã giao chưa"),
	"lo_chi": ("lô chi MB đã trừ tiền", "bấm Duyệt"),
	"meta_the": ("quảng cáo Meta trừ thẻ", "mở Đối soát chi phí Meta, bấm Ghi sổ bút toán"),
	"the": ("trừ thẻ Visa", "lập bút toán rồi Gắn sao kê"),
	"thue": ("nộp thuế, phí nhà nước", "lập phiếu chi nộp thuế"),
	"ncc": ("trả nhà cung cấp", "mở phiếu chi, chọn đúng dòng sao kê"),
}
TOI_DA_KHOAN_LE = 3
_MA_DAI = re.compile(r"\S*\d{7,}\S*")
_TU_MAY = re.compile(r"\b(?:MBVCB|MBCT|BankAPINotify|CT\s+tu|Trace|Ma\s+giao\s+dich)\b[\s./\-:]*", re.I)


def gon_noi_dung(mo_ta, n=40):
	"""THUẦN. Nội dung sao kê cho người đọc: bỏ mã giao dịch, số tài khoản; còn người chuyển thì lấy đúng tên.
	Ngân hàng không ghi gì ngoài mã thì nói thẳng như vậy."""
	s = re.sub(r"\s+", " ", str(mo_ta or "")).strip()
	ten = re.search(r"CT\s+tu\s+\d+\s+(.+?)\s+toi\b", s, re.I)
	if ten:
		return rut(ten.group(1), n)
	s = _TU_MAY.sub(" ", re.sub(r"MBVCB[.\d]*", " ", s, flags=re.I))
	s = re.sub(r"\s+", " ", _MA_DAI.sub(" ", s)).strip(" .,-/:+")
	return rut(s, n) if re.search(r"[^\W\d_]{2}", s) else "ngân hàng không ghi nội dung"


def gom(ds, bang, khac, toi_da_le=TOI_DA_KHOAN_LE):
	"""Các dòng nhóm của tin, mỗi nhóm một dòng. ds: [{"tien","ngay","mo_ta"}]. THUẦN.

	Nhóm xếp theo tiền giảm dần; nhóm chưa rõ luôn đứng cuối, kèm vài khoản lớn nhất."""
	nhom = {}
	for g in ds or []:
		nhom.setdefault(nhom_cua(g.get("mo_ta"), bang), []).append(g)
	ra = []
	for k in sorted([k for k in nhom if k != khac[0]], key=lambda k: -sum(_f(g.get("tien")) for g in nhom[k])):
		ra.append("%d khoản %s, %s: %s" % (len(nhom[k]), CHU_TIN[k][0], tien(sum(_f(g.get("tien")) for g in nhom[k])), CHU_TIN[k][1]))
	if khac[0] in nhom:
		gs = sorted(nhom[khac[0]], key=lambda g: (-_f(g.get("tien")), str(g.get("ngay"))))
		ra.append("%d khoản %s, %s: xem từng khoản là tiền gì" % (len(gs), khac[1][0].lower() + khac[1][1:], tien(sum(_f(g.get("tien")) for g in gs))))
		ra += ["   %s: %s, %s" % (ngay_dm(g.get("ngay")), tien(g.get("tien")), gon_noi_dung(g.get("mo_ta"))) for g in gs[:toi_da_le]]
		if len(gs) > toi_da_le:
			ra.append("   và %d khoản nữa" % (len(gs) - toi_da_le))
	return ra


# v1230 (anh Việt 30/12/2026): khoản chưa tới lúc làm thì tin không bắt kế toán làm.
SO_NGAY_DON_DAT = 14


def chua_toi_luc(nhom, ngay, hom_nay):
	"""Khoản này đến nay chưa ai làm được gì. THUẦN.

	Meta trừ thẻ: bút toán cả tháng chỉ lập sau khi hết tháng của khoản đó. Đơn Pancake: bill tự tạo
	vào ngày giao, khách hay chuyển trước, nên chỉ nhắc khi quá SO_NGAY_DON_DAT ngày."""
	from datetime import date

	n, h = str(ngay or "")[:10], str(hom_nay or "")[:10]
	if len(n) < 10 or len(h) < 10:
		return False
	if nhom == "meta_the":
		return n[:7] >= h[:7]
	if nhom == "pancake":
		return (date(*map(int, h.split("-"))) - date(*map(int, n.split("-")))).days <= SO_NGAY_DON_DAT
	return False


def can_lam(ds, bang, hom_nay=""):
	"""Các khoản hôm nay làm được: bỏ khoản không tiền và khoản chưa tới lúc. THUẦN."""
	return [g for g in ds or [] if _f(g.get("tien")) > 0 and not chua_toi_luc(nhom_cua(g.get("mo_ta"), bang), g.get("ngay"), hom_nay)]


def _tieu(chu, ds, moi):
	return "%s: %d khoản, %s%s" % (chu, len(ds), tien(sum(_f(g.get("tien")) for g in ds)),
		(" (%d khoản mới)" % moi) if moi and moi < len(ds) else "")


def soan_vao(ds, hom_nay="", moi=0):
	"""(tiêu đề, các dòng) tin tiền vào chưa có chứng từ; rỗng thì None. THUẦN. moi: số khoản chưa từng nhắc."""
	ds = can_lam(ds, NHOM_VAO, hom_nay)
	return (_tieu("Tiền vào chưa có chứng từ", ds, moi), gom(ds, NHOM_VAO, KHAC_VAO)) if ds else None


def soan_ra(ds, hom_nay="", moi=0):
	"""(tiêu đề, các dòng) tin tiền ra chưa có chứng từ; rỗng thì None. THUẦN."""
	ds = can_lam(ds, NHOM_RA, hom_nay)
	if not ds:
		return None
	# Khoản máy đã soạn thì chỉ còn một lần bấm: gom một dòng, không liệt kê lại từng nhóm.
	san = [g for g in ds if g.get("may_soan")]
	dong = ["%d khoản máy đã soạn sẵn, %s: bấm Duyệt một lần" % (len(san), tien(sum(_f(g.get("tien")) for g in san)))] if san else []
	return _tieu("Tiền ra chưa có chứng từ", ds, moi), dong + gom([g for g in ds if not g.get("may_soan")], NHOM_RA, KHAC_RA)


# ------------------------------------------------------------ màn "Sao kê chưa có chứng từ" (v718)

# Nhóm nào thì bút toán là chứng từ đúng. Nhóm còn lại có luồng riêng (phiếu thu đối tác,
# hoá đơn bán của Sales, bút toán Meta hệ thống lập, phiếu chi nhà cung cấp): màn chỉ chỉ đường.
NHOM_BUT_TOAN = ("noi_bo", "the", "thue", "khac")
SO_NGAY_MAN = (0, 7, 30)


# v839: mã đơn web trên nội dung chuyển khoản, dạng "DW261209639" hay "DW-2612-09639".
_RE_DW = re.compile(r"\bDW[\s\-]?(\d{4})[\s\-]?(\d{5})\b", re.I)


def nguon_tien(mo_ta, bang_va=None):
	"""Tiền này của ai, đọc từ nội dung sao kê. THUẦN.

	bang_va: bảng dấu tài khoản ảo (doi_soat_ck.bang_dau): [{"dau", "nhan"}]. Trả chuỗi như
	"Đơn web DW-2612-09639 · Tài khoản ảo chung (...)", rỗng khi không nhận ra gì.
	"""
	chu = str(mo_ta or "").upper()
	phan = []
	m = _RE_DW.search(chu)
	if m:
		phan.append("Đơn web DW-%s-%s" % (m.group(1), m.group(2)))
	for b in bang_va or []:
		if b.get("dau") and str(b["dau"]).upper() in chu:
			phan.append(b.get("nhan") or "")
			break
	return " · ".join(p for p in phan if p)


def _ten_nhom(chieu):
	bang, khac = (NHOM_VAO, KHAC_VAO) if chieu == "vao" else (NHOM_RA, KHAC_RA)
	ten = {k: (t, v) for k, t, v, _m in bang}
	ten[khac[0]] = (khac[1], khac[2].split(";")[0].rstrip(":") + ".")
	if chieu != "vao":
		ten[NHOM_TRA_NO_THE[0]] = NHOM_TRA_NO_THE[1:]
	return bang, ten


def dong_man(g, chieu, tien_con, nhan_tk=None, tk_cho=None, bang_va=None, no_the=None):
	"""Một dòng của màn, từ một khoản do sao_ke_cho đọc. THUẦN.

	nhan_tk: {Bank Account: (nhãn gọn, tài khoản sổ cái)}.
	tk_cho (v728): {khoá đối tác: (tài khoản chờ tiền về, nhãn tài khoản, tên hình thức)}; đối tác
	chưa khai tài khoản thì không có khoá. Dòng tiền vào của đối tác có tài khoản chờ thì
	may_soan = 1 và mang sẵn hai dòng bút toán máy soạn."""
	bang, ten = _ten_nhom(chieu)
	k = nhom_cua(g.get("mo_ta"), bang)
	nh = (nhan_tk or {}).get(g.get("tk")) or ("Tài khoản công ty", "")
	ra = {"name": g.get("ten"), "chieu": chieu, "tien": _f(tien_con), "ngay": str(g.get("ngay") or "")[:10],
		"mo_ta": re.sub(r"\s+", " ", str(g.get("mo_ta") or "")).strip(), "nhom": k, "ten_nhom": ten[k][0], "viec": ten[k][1],
		"nhan_ngan_hang": nh[0], "tk": nh[1], "bank_account": g.get("tk") or "",
		"but_toan_duoc": 1 if k in NHOM_BUT_TOAN and nh[1] else 0,
		"doi_tac": "", "hinh_thuc": "", "may_soan": 0, "soan": [], "cach": "", "may_viec": "",
		"nguon_tien": nguon_tien(g.get("mo_ta"), bang_va) if chieu == "vao" else ""}
	# v925: khoản tiền ra đúng số Đến hạn của một kỳ sao kê thẻ là ngân hàng tự trừ nợ thẻ.
	# no_the: {"ky": [...] (ky_tra_no_khop), "tk_the", "nhan_the", "je": [{"ma","tien","ngay"}]
	# bút toán đã ghi Nợ phải trả thẻ}. Đã có bút toán cùng số trong cửa sổ kỳ thì không soạn
	# thêm (kế toán đã ghi tay): chỉ nhắc gắn sao kê, khỏi ghi sổ hai lần.
	kn = ky_tra_no_khop(g.get("ngay"), tien_con, (no_the or {}).get("ky")) if chieu == "ra" else None
	if kn:
		ra.update({"nhom": NHOM_TRA_NO_THE[0], "ten_nhom": NHOM_TRA_NO_THE[1], "viec": NHOM_TRA_NO_THE[2],
			"ky_the": kn.get("ma") or "", "nhan_ky_the": kn.get("nhan") or ""})
		t = round(_f(tien_con))
		cu = [j for j in (no_the or {}).get("je") or [] if round(_f(j.get("tien"))) == t
			and str(kn.get("tu") or "")[:10] <= str(j.get("ngay") or "")[:10] <= str(kn.get("den") or "")[:10]]
		if cu:
			ra["but_toan_co_san"] = cu[0].get("ma") or ""
			ra["viec"] = "Đã có bút toán %s trả nợ thẻ cùng số tiền: mở bút toán đó, bấm Gắn sao kê." % ra["but_toan_co_san"]
		else:
			soan = but_toan_tra_no_the((no_the or {}).get("tk_the"), nh[1], tien_con)
			if soan:
				soan[0]["nhan"], soan[1]["nhan"] = (no_the or {}).get("nhan_the") or "Phải trả thẻ tín dụng", nh[0]
				ra["may_soan"], ra["soan"] = 1, soan
		return ra
	dt = doi_tac_cua(g.get("mo_ta")) if chieu == "vao" else None
	if dt:
		ra["doi_tac"] = dt
		cho = (tk_cho or {}).get(dt)
		ra["hinh_thuc"] = cho[2] if cho else ""
		soan = but_toan_doi_tac(nh[1], cho[0], tien_con) if cho else []
		if soan:
			soan[0]["nhan"], soan[1]["nhan"] = nh[0], cho[1]
			ra["may_soan"], ra["soan"] = 1, soan
	return ra


def _khop_tim(d, tu_khoa):
	tk = re.sub(r"\s+", " ", str(tu_khoa or "")).strip().lower()
	if not tk:
		return True
	so = re.sub(r"[^0-9]", "", tk)
	if so and len(so) >= 3 and so in str(int(round(_f(d.get("tien"))))):
		return True
	return tk in ("%s %s %s %s %s" % (d.get("mo_ta"), d.get("name"), d.get("ten_nhom"), d.get("nhan_ngan_hang"),
		d.get("nguon_tien") or "")).lower()


def loc_man(ds, chieu="", nhom="", so_ngay=0, tu_khoa="", hom_nay=""):
	"""Lọc và đếm cho màn. THUẦN.

	Đếm chip chiều tính trên khoảng ngày và ô tìm (không theo chip chiều, nhóm); đếm chip
	nhóm tính thêm theo chiều đang chọn: bấm một chip không làm số trên chính hàng đó nhảy.
	Trả {"rows","dem_chieu","dem_nhom","tong","so_dong","so_ngay"}; dòng lớn trước."""
	try:
		n = int(so_ngay or 0)
	except (TypeError, ValueError):
		n = 0
	n = n if n in SO_NGAY_MAN else 0
	nen = [d for d in ds or [] if _khop_tim(d, tu_khoa)]
	if n and len(str(hom_nay)) >= 10:
		from datetime import date, timedelta

		y, m, dd = str(hom_nay)[:10].split("-")
		moc = str(date(int(y), int(m), int(dd)) - timedelta(days=n))
		nen = [d for d in nen if d.get("ngay") >= moc]
	dem_chieu = {"": len(nen), "vao": sum(d["chieu"] == "vao" for d in nen), "ra": sum(d["chieu"] == "ra" for d in nen)}
	theo_chieu = [d for d in nen if chieu not in ("vao", "ra") or d["chieu"] == chieu]
	dem_nhom, thu_tu = {}, []
	for d in theo_chieu:
		k = d["nhom"]
		if k not in dem_nhom:
			dem_nhom[k] = {"ma": k, "ten": d["ten_nhom"], "so": 0}
			thu_tu.append(k)
		dem_nhom[k]["so"] += 1
	from vagabond.bo_loc_luu import khop_loc

	rows = [d for d in theo_chieu if khop_loc(nhom, d["nhom"])]
	rows.sort(key=lambda d: (-_f(d.get("tien")), str(d.get("name"))))
	return {"rows": rows, "dem_chieu": dem_chieu,
		"dem_nhom": sorted((dem_nhom[k] for k in thu_tu), key=lambda x: (x["ma"] == "khac", -x["so"], x["ten"])),
		"tong": {"vao": sum(_f(d["tien"]) for d in rows if d["chieu"] == "vao"),
			"ra": sum(_f(d["tien"]) for d in rows if d["chieu"] == "ra")},
		"so_dong": len(rows), "so_ngay": n,
		# v728: các khoản máy soạn sẵn trong ĐÚNG bộ lọc đang xem, cho nút duyệt cả loạt.
		"may_soan": {"so": sum(1 for d in rows if d.get("may_soan")),
			"tien": sum(_f(d["tien"]) for d in rows if d.get("may_soan"))}}


def goi_y_phieu_hd(phieu, tien, mo_ta):
	"""Phiếu thanh toán hợp đồng còn chờ thu có thể là chủ của khoản tiền cọc này (v728). THUẦN.

	phieu: [{"name","ma_sach","con"}], ma_sach là mã hợp đồng đã rút gọn (thu_hop_dong.sach_ma_hd),
	con là số còn phải thu của phiếu. Khớp khi nội dung sao kê mang mã hợp đồng, hoặc số còn phải
	thu bằng đúng số tiền (lệch dưới 1 đ). Mã trong nội dung đứng trước; chỉ gợi ý, kế toán chọn."""
	nd = re.sub(r"[^A-Z0-9]", "", str(mo_ta or "").upper())
	t = _f(tien)
	ra = []
	for p in phieu or []:
		co_ma = bool(p.get("ma_sach")) and len(p["ma_sach"]) >= 4 and p["ma_sach"] in nd
		dung_tien = abs(_f(p.get("con")) - t) < 1
		if co_ma or dung_tien:
			ra.append(dict(p, co_ma=1 if co_ma else 0, dung_tien=1 if dung_tien else 0))
	ra.sort(key=lambda p: (-p["co_ma"], -p["dung_tien"], str(p.get("name"))))
	return ra
