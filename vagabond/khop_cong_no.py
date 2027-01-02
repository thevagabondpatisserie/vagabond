# -*- coding: utf-8 -*-
"""Tiền khách chuyển khoản khớp vào hoá đơn bán còn nợ, trên màn Sao kê chưa có chứng từ.

Kế toán trưởng 02/01/2027: "Nếu sao kê có tên hay nội dung có tên thì mình gắn với công nợ và hóa đơn để
clear công nợ cho hết k?" Trước bản này máy chỉ nhận khi nội dung có số hoá đơn VÀ số tiền đúng bằng dư
sổ cái của một tờ. Khách trả phần còn lại của tờ đã trả ngay một phần, trả nhiều tờ, hay chỉ ghi tên công
ty thì kế toán phải tự lập bút toán 131, không trỏ hoá đơn, nên Công nợ phải thu vẫn treo.

Hai mức:
- CHẮC: máy soạn sẵn, kế toán bấm một nút. Xem `de_xuat`.
- GỢI Ý: máy bày các tờ có dấu hiệu, kế toán tự tick rồi bấm.
Cả hai chỉ lập phiếu thu NHÁP trỏ đúng hoá đơn, đứng đúng khách trên hoá đơn. Ghi sổ vẫn ở Công nợ phải
thu, thẻ Tiền đã về, sau khi có ảnh chuyển khoản khách gửi (luật 28/09/2026). Khoản khách trả dư thì không
lập: người quyết phần dư. Chứng từ đã ghi sổ không đụng tới.

Số còn nợ lấy ở cong_no.tinh_con_doi (cùng số màn Công nợ phải thu bày) và dư sổ cái trừ phiếu thu nháp
(thu_tien.con_chua_phu), không tự tính ở đây.
"""

import re
from itertools import combinations

LECH = 1
TOI_DA_GOI_Y = 30
TOI_DA_TO_HOP = 12  # chỉ dò tổ hợp khi khách có chừng này tờ nợ trở xuống
TEN_NGAN, TEN_DU = 8, 10  # ngắn hơn thì "nguyen" cũng khớp cả trăm người
_RE_SO_HD = re.compile(r"\b(?:VAT|HDDT|HD|HOA\s*DON|INVOICE|INV)\s*(?:SO|NO)?[\s.:#\-]*0*(\d{1,8})\b", re.I)
# Chữ chung của tên công ty, bỏ ra khi so tên: ngân hàng và hoá đơn hay viết tắt khác nhau đúng ở đây.
CHU_CHUNG = {"cong", "ty", "cty", "tnhh", "cp", "co", "phan", "mtv", "mot", "thanh", "vien", "thuong", "mai", "dich", "vu", "san", "xuat",
	"viet", "nam", "vietnam", "va", "hai", "ho", "kinh", "doanh", "cua", "hang", "chi", "nhanh", "nhap", "khau", "dau", "tu", "phat",
	"trien", "ltd", "company", "limited", "joint", "stock", "tm", "dv", "sx", "vn"}
LOAI_CTY = {"cty", "ty", "tnhh", "cp", "company"}
# Chữ được đứng ngay sau tên công ty mà vẫn là chính công ty đó. "Phát", "Thành", "Mai" thì có thể là tên công ty khác.
SAU_TEN_CTY = LOAI_CTY | {"cong", "co", "mtv", "chi", "ltd", "limited", "joint", "tm", "dv", "sx", "vn", "viet", "vietnam", "thuong", "dich", "san", "nhap"}
# Chữ của câu chuyển tiền, không lẫn với tên người. Không thêm "tien", "tra", "dat", "tu": đều là tên hay họ thật.
CHU_CHUYEN = {"ck", "ckhoan", "chuyen", "tt", "ttoan", "thanhtoan", "gui", "mua", "coc", "hd", "hddt", "vat", "invoice", "inv", "hoa", "mst", "payment", "transfer",
	"ibft", "ft", "mbvcb", "vcb", "mb"}


# ------------------------------------------------------------ phần thuần


def _f(x):
	try:
		return float(x or 0)
	except (TypeError, ValueError):
		return 0.0


def _bang(a, b):
	return abs(_f(a) - _f(b)) < LECH


def _vn(x):
	return "{:,.0f}".format(_f(x)).replace(",", ".")


def so_hoa_don_trong(mo_ta):
	"""Các số hoá đơn khách ghi trong nội dung chuyển khoản ("VAT 1234 T09 2026"). THUẦN."""
	return {x for x in _RE_SO_HD.findall(str(mo_ta or "")) if x}


def _chu(s):
	from vagabond.tim_kiem import chuan

	return re.sub(r"[^a-z0-9]+", " ", chuan(s)).split()


def la_cong_ty(ten):
	chu = _chu(ten)
	return bool({"cty", "tnhh", "ltd", "company"} & set(chu)) or " cong ty " in " %s " % " ".join(chu)


def _doan(muc, nd):
	"""Các đoạn (đầu, cuối) chữ liền nhau của nd ghép lại đúng bằng muc. Không bao giờ cắt giữa một chữ. THUẦN."""
	ra = []
	for i in range(len(nd)):
		ghep = ""
		for j in range(i, len(nd)):
			ghep += nd[j]
			if len(ghep) >= len(muc):
				if ghep == muc:
					ra.append((i, j + 1))
				break
	return ra


def _het_ten(nd, j, them=()):
	"""Sau vị trí j là hết tên: hết nội dung, số, hay chữ của câu chuyển tiền. THUẦN."""
	return j >= len(nd) or bool(re.search(r"\d", nd[j])) or nd[j] in CHU_CHUYEN or nd[j] in them or nd[j:j + 2] == ["thanh", "toan"]


def _dau_ten(nd, i, cty=False):
	"""Trước vị trí i không còn chữ nào của tên: đầu nội dung, số, chữ của câu chuyển tiền, hay "công ty". THUẦN."""
	while cty and i > 0 and nd[i - 1] in CHU_CHUNG:
		if nd[i - 1] in LOAI_CTY:
			return True
		i -= 1
	return i == 0 or bool(re.search(r"\d", nd[i - 1])) or nd[i - 1] in CHU_CHUYEN or nd[max(0, i - 2):i] == ["thanh", "toan"]


def muc_ten(ten, mo_ta):
	"""Tên người mua trong nội dung chuyển khoản: 2 đúng trọn tên, 1 giống một phần (chỉ để gợi ý), 0 không có. THUẦN.

	Chỉ mức 2 đủ cho máy tự soạn: "NGUYEN VAN ANH", "LE NGUYEN VAN AN" không phải Nguyễn Văn An, "PHONG TRA MAU HONG" không
	phải Phòng Trà Mẫu Đơn (Codex #1482). Tên công ty bị ngân hàng cắt đuôi ở cuối nội dung, còn từ ba chữ riêng, vẫn là mức 2."""
	chu, nd = _chu(ten), _chu(mo_ta)
	du = "".join(chu)
	if not la_cong_ty(ten):
		if len(chu) < 2 or len(du) < TEN_NGAN:
			return 0
		return max([2 if _dau_ten(nd, i) and _het_ten(nd, j) else 1 for i, j in _doan(du, nd)] or [0])
	muc = [2 if _het_ten(nd, j, SAU_TEN_CTY) else 1 for _i, j in _doan(du, nd)] if len(du) >= TEN_DU else []
	rieng, vt = [x for x in chu if x not in CHU_CHUNG], [k for k, x in enumerate(nd) if x not in CHU_CHUNG]
	nd_rieng = [nd[k] for k in vt]
	for n in range(len(rieng), min(3, len(rieng)) - 1, -1):
		muc_n = "".join(rieng[:n])
		if len(muc_n) < TEN_NGAN:
			break
		for i, j in _doan(muc_n, nd_rieng):
			cuoi = vt[j - 1] + 1
			if n == len(rieng):
				het = _het_ten(nd, cuoi, SAU_TEN_CTY)
			else:
				het = cuoi >= len(nd) or (cuoi == len(nd) - 1 and rieng[n].startswith(nd[cuoi]))
			muc.append(2 if het and _dau_ten(nd, vt[i], True) else 1)
	return max(muc or [0])


def co_ten(ten, mo_ta):
	"""Nội dung có tên giống tên này, đủ để bày ra cho kế toán xem. THUẦN."""
	return muc_ten(ten, mo_ta) > 0


def dau_hieu(h, mo_ta):
	"""{"so", "mst", "ten", "ten_chac"}: hoá đơn này có dấu hiệu nào trong nội dung chuyển khoản. THUẦN."""
	nd = str(mo_ta or "")
	so = str(h.get("so") or "").strip().lstrip("0")
	mst = re.sub(r"\D", "", str(h.get("mst") or ""))[:10]
	ten = max(muc_ten(h.get("ten_xhd"), nd), muc_ten(h.get("ten_khach"), nd))
	return {"so": bool(so and so in so_hoa_don_trong(nd)),
		"mst": bool(len(mst) == 10 and re.search(r"(?<!\d)%s(?!\d)|(?<!\d)%s\d{3}(?!\d)" % (mst, mst), nd)),
		"ten": ten > 0, "ten_chac": ten > 1}


def nguoi_mua(h):
	"""Khoá một người mua: mã số thuế nếu có, không thì mã khách chịu nợ. THUẦN."""
	return re.sub(r"\D", "", str(h.get("mst") or ""))[:10] or str(h.get("khach") or "")


def dung_tien(h, tien):
	"""Khoản này đúng bằng phần còn nợ nào của tờ: dư sổ cái, phần công nợ, hay phần trả ngay chưa có phiếu thu. THUẦN."""
	return any(x > 0 and _bang(x, tien) for x in (_f(h.get("con")), _f(h.get("no")), _f(h.get("tra_ngay"))))


def to_hop(ds, tien):
	"""Tên các tờ cộng lại đúng số tiền, chỉ khi có DUY NHẤT một cách. THUẦN."""
	ds = [h for h in ds if _f(h.get("no")) > 0]
	if not 2 <= len(ds) <= TOI_DA_TO_HOP:
		return []
	ra = []
	for n in range(2, len(ds) + 1):
		for to in combinations(ds, n):
			if _bang(sum(_f(h["no"]) for h in to), tien):
				ra.append([h["name"] for h in to])
				if len(ra) > 1:
					return []
	return ra[0] if ra else []


def phan_thu(to, tien, chon=""):
	"""Khoản này là tiền gì của các tờ: "no" trả công nợ, "ngay" phần khách trả ngay chưa có phiếu thu, "ca_to" cả hai,
	"" là chưa đủ căn cứ, phải để kế toán nói (`chon`). THUẦN, một chỗ quyết cho máy soạn lẫn kế toán chọn.

	Ghi nhầm phần trả ngay thành trả nợ thì màn Công nợ bớt nợ hai lần, ghi nhầm chiều kia thì đòi lại khoản khách
	vừa trả (Codex #1482). Nên chỉ tự nhận khi tờ chỉ còn một phần, hoặc tiền đúng bằng đúng một phần; kế toán
	nói khác thì theo kế toán."""
	no, ngay = hai_phan(to)
	if ngay < LECH:
		return "no"
	if no < LECH or _bang(no + ngay, tien):
		return "ca_to"
	if (chon == "no" and _f(tien) <= no + LECH) or (chon == "ngay" and _f(tien) <= ngay + LECH):
		return chon
	la_no, la_ngay = _bang(no, tien), _bang(ngay, tien)
	if la_no != la_ngay:
		return "no" if la_no else "ngay"
	return ""


def hai_phan(to):
	"""(tổng công nợ, tổng phần trả ngay chưa có phiếu thu) của các tờ. THUẦN."""
	ngay = sum(_f(h.get("tra_ngay")) for h in to)
	return sum(_f(h.get("con")) for h in to) - ngay, ngay


def cau_hoi_phan(to, tien):
	"""Câu báo khi phan_thu chưa quyết được. THUẦN."""
	no, ngay = hai_phan(to)
	cau = "Hoá đơn đã chọn còn công nợ %s đ và phần trả ngay %s đ chưa có phiếu thu. " % (_vn(no), _vn(ngay))
	if _f(tien) > max(no, ngay) + LECH:
		return cau + "Khoản %s đ lớn hơn từng phần mà chưa đủ cả hai: kiểm lại với khách rồi chọn lại hoá đơn." % _vn(tien)
	return cau + "Chọn khách đang trả phần nào."


def de_xuat(ds, mo_ta, tien, ngay=""):
	"""Khoản tiền vào này trả hoá đơn nào. THUẦN.

	ds: hoá đơn còn nợ [{"name","so","mst","ten_xhd","khach","ten_khach","ngay","con","no","tra_ngay"}], `con` là dư sổ cái chưa
	có phiếu thu, `no` là số màn Công nợ phải thu bày trừ phiếu thu nháp (0 khi tờ không phải công nợ).
	Trả {"chac": [tên], "phan": phan_thu, "cau": câu cho người đọc, "cho_chon": [tên, đúng tờ mà chưa rõ trả phần nào], "goi_y": [dòng kèm "dau", "dung_tien", "chon"]}.

	Chắc khi:
	1. nội dung ghi số hoá đơn, và đúng MỘT tờ mang số đó khớp số tiền;
	2. nội dung ghi số hoá đơn kèm tên hay mã số thuế người mua của đúng các tờ đó, tiền bằng tổng, hoặc một tờ
	   và tiền nhỏ hơn (trả một phần). Thiếu tên thì không nhận: "HD 1484" có thể là số hoá đơn của chính khách;
	3. không ghi số hoá đơn nào, nhưng có tên hay mã số thuế của đúng MỘT người mua đang nợ, và tiền đúng bằng đúng
	   một tờ, hoặc bằng tổng mọi tờ họ đang nợ tới ngày chuyển."""
	tien, ngay = _f(tien), str(ngay or "")[:10]
	co = [(h, dau_hieu(h, mo_ta)) for h in ds or []]
	# Số hoá đơn đếm lại từ đầu mỗi năm: máy chỉ tự nhận tờ phát hành tới ngày chuyển, tờ sau thì người chọn.
	toi_ngay = [(h, d) for h, d in co if not ngay or str(h.get("ngay") or "")[:10] <= ngay]
	ra = {"chac": [], "phan": "", "cau": "", "goi_y": [], "cho_chon": []}

	def chac(to, cau):
		phan = phan_thu(to, tien)
		if phan:
			ra.update(chac=[h["name"] for h in to], phan=phan, cau=cau)
		else:
			ra["cho_chon"] = [h["name"] for h in to]

	khop = [h for h, d in toi_ngay if d["so"] and dung_tien(h, tien)]
	if len(khop) == 1:
		chac(khop, "Khách trả đúng %s của hoá đơn %s (số %s)." % (
			"phần trả ngay chưa có phiếu thu" if phan_thu(khop, tien) == "ngay" else "số còn nợ", khop[0]["name"], khop[0].get("so")))
	elif not khop:
		du = [h for h, d in toi_ngay if d["so"] and (d["mst"] or d["ten_chac"]) and _f(h.get("con")) > 0]
		tong = sum(_f(h["con"]) for h in du)
		if len(du) > 1 and _bang(tong, tien):
			chac(du, "Khách trả đủ %d hoá đơn ghi trong nội dung: %s." % (len(du), ", ".join(h["name"] for h in du)))
		elif len(du) == 1 and tien < tong:
			chac(du, "Khách trả một phần hoá đơn %s (số %s)." % (du[0]["name"], du[0].get("so")))
	cua = [h for h, d in co if (d["mst"] or d["ten"]) and _f(h.get("no")) > 0]
	toi = [h for h, d in toi_ngay if (d["mst"] or d["ten"]) and _f(h.get("no")) > 0]
	# Đếm người mua theo cả tên gần giống: còn người khác giống tên thì không đoán. Nhưng phải có một dấu hiệu chắc mới tự nhận.
	ro = any(d["mst"] or d["ten_chac"] for h, d in co if _f(h.get("no")) > 0)
	if not so_hoa_don_trong(mo_ta) and ro and len({nguoi_mua(h) for h in cua}) == 1:
		dung = [h for h in toi if _bang(h["no"], tien)]
		ten = cua[0].get("ten_xhd") or cua[0].get("ten_khach") or ""
		if len(dung) == 1:
			chac(dung, "Nội dung có tên hay mã số thuế của %s, đúng số còn nợ của hoá đơn %s." % (ten, dung[0]["name"]))
		elif not dung and len(toi) > 1 and _bang(sum(_f(h["no"]) for h in toi), tien):
			chac(toi, "Khách %s trả đủ %d hoá đơn đang nợ." % (ten, len(toi)))
	san = set(ra["chac"] or ra["cho_chon"]) or set(to_hop(toi, tien) if len({nguoi_mua(h) for h in cua}) == 1 else [])
	for h, d in co:
		dt = dung_tien(h, tien)
		if d["so"] or d["mst"] or d["ten"] or dt:
			ra["goi_y"].append(dict(h, dau=[k for k in ("so", "mst", "ten") if d[k]], dung_tien=1 if dt else 0, chon=1 if h["name"] in san else 0))
	ra["goi_y"].sort(key=lambda h: (-h["chon"], -(4 * ("so" in h["dau"]) + 3 * ("mst" in h["dau"]) + 2 * ("ten" in h["dau"]) + h["dung_tien"]),
		str(h.get("ngay") or ""), h["name"]))
	return ra


def cau_du(tien, no):
	"""Câu báo khi khách chuyển nhiều hơn các tờ đã chọn. THUẦN."""
	return ("Khách chuyển %s đ, các hoá đơn đã chọn còn nợ %s đ, dư %s đ. Chọn thêm hoá đơn khách trả cùng lần này. Khách trả dư "
		"thật thì chưa lập ở đây được: kế toán quyết phần dư trước." % (_vn(tien), _vn(no), _vn(_f(tien) - _f(no))))


def loc_tim(ds, tim):
	"""Các tờ còn nợ khớp chữ kế toán gõ: tên, mã số thuế, số hoá đơn, mã tờ. THUẦN."""
	from vagabond import tim_kiem

	return [h for h in ds or [] if any(tim_kiem.khop(o, tim) for o in (
		[h.get("ten_xhd"), h.get("ten_khach"), h.get("mst")], h.get("name"), h.get("so")))]


# ------------------------------------------------------------ phần chạm hệ

_O_HD = ["name", "custom_hddt_so as so", "vgb_xhd_mst as mst", "vgb_xhd_ten as ten_xhd", "customer", "customer_name as ten_khach",
	"vgb_khach_no", "posting_date as ngay", "outstanding_amount as du_no", "grand_total", "vgb_pt_thanh_toan"]


def _gan_o(rows, no=None):
	"""Dòng hoá đơn đọc từ hệ thành dòng của de_xuat."""
	import frappe

	from vagabond import cong_no
	from vagabond import thu_tien as tt

	nhap = tt.phan_bo_nhap_theo_hd([r["name"] for r in rows]) if rows else {}
	# Phần công nợ còn lập phiếu thu được: cùng phép với lúc lập phiếu, đã trừ phiếu thu nháp.
	cn = cong_no.con_lap_phieu([frappe._dict(r, outstanding_amount=r.get("du_no"), posting_date=r.get("ngay")) for r in rows], nhap) if rows else {}
	# Tờ Khách lẻ được kế toán gán lại khách chịu nợ thì dò theo tên khách chịu nợ, như màn Công nợ (Codex #1494).
	lai = sorted({r["vgb_khach_no"] for r in rows if r.get("vgb_khach_no") and r["vgb_khach_no"] != r.get("customer")})
	ten_no = {k.name: k.customer_name for k in frappe.get_all("Customer", filters={"name": ["in", lai]}, fields=["name", "customer_name"],
		limit_page_length=0)} if lai else {}
	ra = []
	for r in rows:
		con = tt.con_chua_phu(r.get("du_no"), nhap.get(r["name"]))
		if con <= 0:
			continue
		ra.append({"name": r["name"], "so": r.get("so") or "", "mst": r.get("mst") or "", "ten_xhd": r.get("ten_xhd") or "",
			"khach": r.get("vgb_khach_no") or r.get("customer") or "", "ten_khach": ten_no.get(r.get("vgb_khach_no")) or r.get("ten_khach") or "", "ngay": str(r.get("ngay") or "")[:10],
			"con": con, "no": min(_f((no or {}).get(r["name"])), _f(cn.get(r["name"]))), "tra_ngay": max(0.0, con - _f(cn.get(r["name"])))})
	return ra


def dang_no(cty, trong=None):
	"""Mọi hoá đơn đang nợ của công ty, cùng tập và cùng số với màn Công nợ phải thu. trong: chỉ các tên này (ca kiểm)."""
	import frappe

	from vagabond import cong_no

	if trong is None:
		tho = cong_no._hd_no_tho(cong_ty=cty)
	else:
		tho = frappe.get_all("Sales Invoice", filters={"name": ["in", list(trong) or [""]], "docstatus": 1}, fields=cong_no.TRUONG_NO, limit_page_length=0)
	no = {r["name"]: _f(r["con_doi"]) for r in cong_no.tinh_con_doi(tho, cty)[0]}
	ten, rows = sorted(no), []
	for i in range(0, len(ten), 200):
		rows += frappe.get_all("Sales Invoice", filters={"name": ["in", ten[i:i + 200]]}, fields=_O_HD, limit_page_length=0)
	return _gan_o(rows, no)


def theo_so(cty, cac_so, trong=None):
	"""Hoá đơn còn dư trên sổ cái mang một trong các số này, kể cả tờ không phải công nợ. trong: như dang_no."""
	import frappe

	so = sorted({str(x).zfill(n) for x in cac_so or () for n in range(len(str(x)), 9)})
	if not so:
		return []
	loc = {"docstatus": 1, "is_return": 0, "company": cty, "outstanding_amount": [">", 0], "custom_hddt_so": ["in", so]}
	if trong is not None:
		loc["name"] = ["in", list(trong) or [""]]
	return _gan_o(frappe.get_all("Sales Invoice", filters=loc, fields=_O_HD, limit_page_length=0))


def ung_vien(cty, mo_ta, cho=None):
	"""Các tờ để xét cho một dòng sao kê: mọi tờ đang nợ, cộng tờ mang số ghi trong nội dung. cho: túi đọc một lần của màn."""
	cho = {} if cho is None else cho
	k = ("dang_no", cty)
	if k not in cho:
		cho[k] = dang_no(cty)
	co = {h["name"] for h in cho[k]}
	return cho[k] + [h for h in theo_so(cty, so_hoa_don_trong(mo_ta)) if h["name"] not in co]


def lap_phieu(g, ten, ghi_chu, phan):
	"""Phiếu thu NHÁP trỏ đúng các hoá đơn. Mọi phép kiểm sau khoá (dư nợ, phiếu nháp, tài khoản, số dư của dòng sao kê)
	nằm ở thu_tien.lap_phieu_thu_theo_gd; hoá đơn của nhiều mã khách thì mỗi khách một phiếu."""
	from vagabond import thu_tien

	return thu_tien.lap_phieu_thu_theo_gd(ten, g, _f(g.unallocated_amount), ghi_chu, tach_khach=True, phan=phan)
