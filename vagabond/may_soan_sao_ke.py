# -*- coding: utf-8 -*-
"""Máy soạn thêm các loại khoản trên màn Sao kê chưa có chứng từ (anh Việt chọn 30/12/2026).

Anh Việt: "Lên kế hoạch cho máy chạy hết mấy cái này đi", rồi chọn "Một lượt này, rồi xem lại": máy
ghi các khoản đang tồn khớp chắc, anh xem kết quả rồi mới quyết có cho chạy hằng ngày không. Nên tệp
này KHÔNG có lịch chạy nào: máy soạn sẵn, người có quyền ghi sổ bấm nút Duyệt sẵn có của màn (một
khoản, hay cả loạt), máy làm trọn phần còn lại.

Các loại, trường `cach` của dòng:
- "lo":    tiền ra mang mã lô chi: chạy lo_chi.ghi_nhan_khop (đủ điều kiện cũ: giám đốc duyệt, UNC).
- "ho_so": tiền ra mang mã đúng một hồ sơ APP đã duyệt: chạy tu_ghi_nhan_app (đủ điều kiện cũ).
- "the":   thẻ Visa MB trừ thẳng tài khoản, ngoài Meta: Nợ tài khoản mà MỌI lần ghi sổ trước của cùng
           đơn vị đều dùng (kể cả lần quẹt thẻ tín dụng ở chi_the_khac) / Có tài khoản ngân hàng. Lần
           trước ghi hai nơi: không soạn. Đơn vị mới: phần mềm ghi 6417, còn lại ghi 3311 chờ hoá đơn.
- "lai":   lãi tiền gửi ngân hàng trả: Nợ tài khoản ngân hàng / Có 515.
- "thu":   tiền vào ghi số hoá đơn, đúng một hoá đơn bán còn nợ đúng số tiền đó: lập phiếu thu NHÁP.
           Không ghi sổ: luật 28/09/2026 đòi uỷ nhiệm chi khách gửi.

- "phi_nh": phí ngân hàng trừ thẳng (MB, số tham chiếu CHG...): Nợ 331 chính ngân hàng đó / Có tài khoản
           ngân hàng. Ngân hàng xuất hoá đơn riêng, chi phí vào sổ theo hoá đơn, nên không ghi chi phí ở
           đây. Phí của lần quẹt thẻ Visa cũng vậy. Nhà cung cấp lấy từ các lần kế toán đã ghi.
- "hd_mua": tiền ra chưa rõ nội dung, đúng số còn nợ của DUY NHẤT một hoá đơn mua: Nợ 331 hoá đơn đó / Có ngân hàng.
- "gan":   đã có đúng một bút toán ghi tay đúng số tiền, chưa gắn sao kê: bấm Duyệt là gắn, không lập thêm.

Không chắc thì không soạn, để người xem. Không sửa chứng từ cũ, không ghi vào kỳ đã khoá sổ.
"""

import re

CACH_RIENG = ("lo", "ho_so")  # hai cách tự quản điểm lưu và lưu từng hồ sơ, không bọc thêm điểm lưu
TY_LE_PHI = 0.1
SO_NGAY_TRUNG = 45
SO_NGAY_GAN = 10
SO_NGAY_HD_GAN, SO_NGAY_HD = 3, 90
TIEN_HD_NHO = 100000
VIEC_DUYET = "Máy đã soạn sẵn. Kế toán kiểm rồi bấm Duyệt và ghi sổ."
TK_PHAN_MEM, TK_CHO_HOA_DON, TK_LAI = "6417", "3311", "515"
# Phần mềm trả bằng thẻ, cùng loại với Anthropic, Frappe Cloud đã ghi 6417.
_RE_PHAN_MEM = re.compile(r"\b(OPENAI|GOOGLE|ANTHROPIC|FRAPPE|CANVA|FIGMA|ADOBE|MICROSOFT|CLOUDFLARE|GITHUB)\b", re.I)
_RE_LAI = re.compile(r"\bINTEREST\s*PAYMENT\b|\bLAI\s*TIEN\s*GUI\b", re.I)
# Chữ đầu là cổng thanh toán hay chữ chung thì không nói lên đơn vị nào.
CHU_DAU_CHUNG = ("CONG", "VNPAY", "PAYOO", "MOMO", "ZALOPAY", "SHOPEEPAY", "NGAN", "SIEU")


# ------------------------------------------------------------ phần thuần


def _f(x):
	try:
		return float(x or 0)
	except (TypeError, ValueError):
		return 0.0


def ten_don_vi(dv):
	"""Tên đơn vị chấp nhận thẻ bỏ mã riêng từng lần (khúc có từ năm chữ số). THUẦN."""
	chu = re.sub(r"\s+", " ", str(dv or "")).strip().upper().split(" ")
	return " ".join(x for x in chu if len(re.sub(r"[^0-9]", "", x)) < 5)


def loai_dong_the(dong):
	"""{tên dòng sao kê: (đơn vị, "chinh" | "phi" | "")} của các dòng thẻ Visa MB. THUẦN.

	dong: [{"name", "tien", "dv", "ma", "so"}]. Ngân hàng trừ phí ngoại tệ thành dòng riêng cùng mã
	giao dịch: dòng lớn nhất là tiền mua, dòng còn lại từ 10% trở xuống là phí. Lớn hơn 10% thì không
	rõ là phí hay lần mua thứ hai: loại rỗng, máy không soạn."""
	theo = {}
	for d in dong or []:
		theo.setdefault((d["ma"], d["so"]), []).append(d)
	ra = {}
	for ds in theo.values():
		ds = sorted(ds, key=lambda d: (-_f(d["tien"]), d["name"]))
		for i, d in enumerate(ds):
			loai = "chinh" if i == 0 else ("phi" if _f(d["tien"]) <= _f(ds[0]["tien"]) * TY_LE_PHI else "")
			ra[d["name"]] = (ten_don_vi(d["dv"]), loai)
	return ra


def tk_theo_lan_truoc(lich, khoa):
	"""Tài khoản mà MỌI lần ghi sổ trước của khoá này đều dùng, "" khi chưa có hay ghi nhiều nơi. THUẦN.

	lich: {(đơn vị, loại): set(tài khoản)}."""
	co = cac_tk_lan_truoc(lich, khoa)
	return next(iter(co)) if khoa[0] and khoa[1] and len(co) == 1 else ""


def cac_tk_lan_truoc(lich, khoa):
	"""Mọi tài khoản đã dùng cho đơn vị này. Không có đúng tên thì lấy đơn vị cùng chữ đầu ("ANTHROPIC" và
	"ANTHROPIC CLAUDE SUB"), như gợi ý của chi_the_khac. THUẦN."""
	lich, (dv, loai) = lich or {}, khoa
	if lich.get(khoa):
		return set(lich[khoa])
	dau = dv.split(" ")[0]
	if len(dau) < 4 or dau in CHU_DAU_CHUNG:
		return set()
	return {tk for (d, l), ds in lich.items() if l == loai and d.split(" ")[0] == dau for tk in ds}


def so_tk_don_vi_moi(dv):
	"""Số tài khoản cho đơn vị chưa từng ghi sổ, theo cách kế toán đã ghi thẻ tín dụng. THUẦN."""
	return TK_PHAN_MEM if _RE_PHAN_MEM.search(str(dv or "")) else TK_CHO_HOA_DON


def la_lai_tien_gui(mo_ta):
	return bool(_RE_LAI.search(str(mo_ta or "")))


def chung_tu_trung(ds, tien, ngay, tk_chi):
	"""Chứng từ ghi tay chưa gắn sao kê có thể đã là khoản này, "" là không có. THUẦN.

	ds: [{"ma", "ngay", "con", "tk_no"}] chứng từ Có đúng tài khoản ngân hàng, con là phần chưa gắn sao
	kê. Nghi khi con đúng bằng số tiền, hoặc bút toán gộp cùng tài khoản chi còn đủ chỗ cho khoản này."""
	from datetime import date

	def so(s):
		y, m, d = str(s)[:10].split("-")
		return date(int(y), int(m), int(d)).toordinal()

	for d in ds or []:
		con = _f(d.get("con"))
		if con < 0.5 or abs(so(d["ngay"]) - so(ngay)) > SO_NGAY_TRUNG:
			continue
		if abs(con - _f(tien)) < 1 or (con > _f(tien) and tk_chi in (d.get("tk_no") or ())):
			return d["ma"]
	return ""


def _lech(a, b):
	"""Số ngày từ a tới b. THUẦN."""
	from datetime import date

	x, y = [date(*map(int, str(s)[:10].split("-"))).toordinal() for s in (a, b)]
	return y - x


def but_toan_gan_duoc(ds, tien, ngay):
	"""Bút toán đã ghi sổ DUY NHẤT đúng bằng khoản này, gần ngày, thì gắn được luôn; "" là không. THUẦN.

	Đếm trên mọi chứng từ cùng số trong SO_NGAY_TRUNG ngày, cả bản nháp và phiếu chi: có hai tờ là không đoán."""
	dat = [d for d in ds or [] if abs(_f(d.get("con")) - _f(tien)) < 0.5 and abs(_lech(d["ngay"], ngay)) <= SO_NGAY_TRUNG]
	if len(dat) != 1 or not dat[0].get("gan_duoc") or abs(_lech(dat[0]["ngay"], ngay)) > SO_NGAY_GAN:
		return ""
	return dat[0]["ma"]


_RE_REF_PHI = re.compile(r"^CHG\d{5}[A-Z0-9]{3,}$", re.I)


def la_phi_ngan_hang(ref):
	"""Số tham chiếu của khoản phí MB trừ thẳng ("CHG26001ABC2D"), tiền phí và thuế là hai dòng cùng số. THUẦN."""
	return bool(_RE_REF_PHI.match(str(ref or "").strip()))


def hoa_don_phi(ds, ngay, tien):
	"""Hoá đơn của ngân hàng mà khoản phí này trả, "" khi chưa về hay có từ hai. THUẦN.

	Ngân hàng xuất hoá đơn trong ngày trừ phí hoặc vài ngày sau, một hoá đơn có thể gộp nhiều khoản phí của
	ngày. ds: [{"name", "ngay", "con_no"}]. Hoá đơn cùng ngày đứng trước."""
	dat = [d for d in ds or [] if 0 <= _lech(ngay, d["ngay"]) <= SO_NGAY_HD_GAN and _f(d["con_no"]) >= _f(tien) - 0.5]
	cung = [d for d in dat if not _lech(ngay, d["ngay"])]
	dat = cung or dat
	return dat[0]["name"] if len(dat) == 1 else ""


CHU_TEN_CHUNG = {"cong", "ty", "tnhh", "cp", "co", "phan", "mtv", "mot", "thanh", "vien", "thuong", "mai", "dich", "vu", "san", "xuat",
	"viet", "nam", "va", "hai", "ho", "kinh", "doanh", "cua", "hang", "chi", "nhanh", "xuat", "nhap", "khau", "dau", "tu", "phat", "trien"}


def _lien(s):
	from vagabond.danh_muc import chuan_ten

	return chuan_ten(s).split()


def hoa_don_mua_khop(ds, mo_ta, tien, ngay):
	"""(hoá đơn mua khoản này trả, chắc hay không), (None, False) khi không có. THUẦN.

	ds: MỌI hoá đơn mua còn nợ đúng số tiền này, không lọc ngày: có từ hai tờ cùng số là không đoán. Chắc khi
	hoá đơn cách khoản chi tối đa SO_NGAY_HD_GAN ngày, hoặc nội dung ghi số hoá đơn hay tên nhà cung cấp. Không
	chắc thì chỉ nhắc tên hoá đơn cho kế toán xem. Khoản nhỏ thì số tiền trùng nhau nhiều, không xét."""
	dat = [d for d in ds or [] if abs(_f(d.get("con_no")) - _f(tien)) < 0.5]
	if _f(tien) < TIEN_HD_NHO or len(dat) != 1:
		return None, False
	d = dat[0]
	n = _lech(d["ngay"], ngay)
	if not -SO_NGAY_HD_GAN <= n <= SO_NGAY_HD:
		return None, False
	chu = _lien(mo_ta)
	so = re.sub(r"\D", "", str(d.get("so") or "")).lstrip("0")
	ten = "".join([x for x in _lien(d.get("ten_ncc")) if x not in CHU_TEN_CHUNG][:2])
	return d, bool(abs(n) <= SO_NGAY_HD_GAN or (len(so) >= 4 and so in {x.lstrip("0") for x in chu})
		or (len(ten) >= 5 and ten in "".join(x for x in chu if x not in CHU_TEN_CHUNG)))


_RE_SO_HD = re.compile(r"\b(?:VAT|HDDT|HD|HOA\s*DON|INVOICE|INV)\s*(?:SO|NO)?[\s.:#\-]*0*(\d{1,8})\b", re.I)


def so_hoa_don_trong(mo_ta):
	"""Các số hoá đơn khách ghi trong nội dung chuyển khoản ("VAT 1234 T09 2026"). THUẦN."""
	return {x for x in _RE_SO_HD.findall(str(mo_ta or "")) if x}


def hoa_don_khop(ds, mo_ta, tien):
	"""Hoá đơn bán duy nhất khách đang trả, "" khi không có hoặc có từ hai. THUẦN.

	ds: [{"name", "so", "con_no"}]. Phải đúng cả số hoá đơn lẫn số còn nợ (lệch dưới 1 đ)."""
	so = so_hoa_don_trong(mo_ta)
	dat = sorted({d["name"] for d in ds or [] if str(d.get("so") or "").strip().lstrip("0") in so
		and abs(_f(d.get("con_no")) - _f(tien)) < 1}) if so else []
	return dat[0] if len(dat) == 1 else ""


def cau_lo(ma, tt):
	"""Câu Việc cần làm của lô chi theo tình trạng từng hồ sơ. THUẦN. tt: {"cho", "duyet", "xong"} là số hồ sơ."""
	phan = []
	if tt.get("duyet"):
		phan.append("%d hồ sơ đã duyệt, máy ghi nhận được khi đủ uỷ nhiệm chi" % tt["duyet"])
	if tt.get("cho"):
		phan.append("%d hồ sơ còn chờ duyệt" % tt["cho"])
	if tt.get("xong"):
		phan.append("%d hồ sơ đã ghi nhận" % tt["xong"])
	return "Lô chi %s: %s." % (ma, "; ".join(phan) or "chưa có hồ sơ nào")


# ------------------------------------------------------------ phần chạm hệ

try:
	import frappe
	from frappe.utils import flt
except ImportError:  # CI tay không: phép thuần vẫn kiểm được
	frappe = None

BT = "Bank Transaction"


def _nho(cho, khoa, ham):
	"""Đọc một lần cho cả danh sách: cho là túi dùng chung của sao_ke_cho.dong_cua."""
	if khoa not in cho:
		cho[khoa] = ham()
	return cho[khoa]


def _dong_the(cty):
	"""Mọi dòng thẻ Visa MB ngoài Meta của công ty, đủ cả dòng đã có chứng từ (để biết lần ghi trước)."""
	from vagabond import chi_phi_meta as M
	from vagabond import sao_ke_cho as skc

	tk = [r["name"] for r in skc.bank_account_cong_ty() if r.get("company") == cty]
	if not tk:
		return []
	ra = []
	for r in frappe.db.sql("""select name, description, withdrawal from `tabBank Transaction`
		where docstatus = 1 and withdrawal > 0 and bank_account in %s and description like '%%RETAIL%%'""", (tuple(tk),), as_dict=True):
		p = M.tach_mb(r.description)
		if p and not M.la_meta(p["dv"]):
			ra.append({"name": r.name, "tien": flt(r.withdrawal), "dv": p["dv"], "ma": p["ma"], "so": p["so"]})
	return ra


def _so_the(cty):
	"""{"loai": loai_dong_the, "lich": {(đơn vị, loại): set(tài khoản)}} của công ty."""
	loai = loai_dong_the(_dong_the(cty))
	lich = {}
	if loai:
		for r in frappe.db.sql("""select distinct p.parent, a.account from `tabBank Transaction Payments` p
			join `tabJournal Entry` j on j.name = p.payment_entry and j.docstatus = 1
			join `tabJournal Entry Account` a on a.parent = j.name and a.debit_in_account_currency > 0
			where p.payment_document = 'Journal Entry' and p.parent in %s""", (tuple(loai),), as_dict=True):
			lich.setdefault(loai[r.parent], set()).add(r.account)
		# Cùng đơn vị quẹt bằng thẻ tín dụng công ty: kế toán đã chọn tài khoản ở Đối soát (chi_the_khac).
		for d in _lich_the_tin_dung(cty):
			lich.setdefault((ten_don_vi(d["dv"]), "chinh"), set()).add(d["tk"])
	return {"loai": loai, "lich": lich}


def _lich_the_tin_dung(cty):
	from vagabond import chi_the_khac as CK

	return CK._lich_tk(cty) if _tk_so(cty, _so_tk_the()) else []


def _so_tk_the():
	from vagabond import chi_phi_meta as M

	return M.TK_THE


def _tk_so(cty, so):
	"""Tài khoản theo số, cùng phép chọn với bút toán Chi phí Meta. Chưa dùng được thì rỗng."""
	from vagabond import chi_phi_meta as M

	try:
		return M._tk(cty, so)
	except frappe.ValidationError:
		frappe.clear_messages()
		return ""


def _tk_phi(cty):
	from vagabond import chi_phi_meta as M

	return _tk_so(cty, M.TK_PHI)


def _chua_gan(tk, chieu="ra"):
	"""Bút toán, phiếu thu chi của tài khoản ngân hàng này mà còn phần chưa gắn sao kê (kể cả bản nháp).

	chieu "ra": chứng từ ghi Có tài khoản; "vao": chứng từ ghi Nợ tài khoản. tk_no là các tài khoản đối ứng."""
	from vagabond.tien_chua_chung_tu import MOC_NHAC

	ra_ = chieu == "ra"
	cot, doi = ("credit_in_account_currency", "debit_in_account_currency")[::1 if ra_ else -1]
	pe_tien, pe_tk, pe_loai = ("paid_amount", "paid_from", "Pay") if ra_ else ("received_amount", "paid_to", "Receive")
	da = """(select ifnull(sum(p.allocated_amount), 0) from `tabBank Transaction Payments` p
		join `tabBank Transaction` b on b.name = p.parent and b.docstatus = 1 and b.%s > 0
		join `tabBank Account` ba on ba.name = b.bank_account and ba.account = %%(tk)s
		where p.payment_document = '{0}' and p.payment_entry = x.name)""" % ("withdrawal" if ra_ else "deposit")
	huy = lambda dt: "ifnull(x.vgb_huy, 0) = 0" if frappe.db.has_column(dt, "vgb_huy") else "1 = 1"  # nháp đã huỷ mềm không tính
	ra = []
	for r in frappe.db.sql("""select x.name ma, x.docstatus, x.posting_date ngay, sum(a.""" + cot + """) co, """ + da.format("Journal Entry") + """ gan
		from `tabJournal Entry` x join `tabJournal Entry Account` a on a.parent = x.name
		where x.docstatus < 2 and """ + huy("Journal Entry") + """ and x.posting_date >= %(moc)s and a.account = %(tk)s
		and a.""" + cot + """ > 0 group by x.name, x.docstatus, x.posting_date""", {"tk": tk, "moc": MOC_NHAC}, as_dict=True):
		if flt(r.co) - flt(r.gan) >= 0.5:
			ra.append({"ma": r.ma, "ngay": str(r.ngay), "con": flt(r.co) - flt(r.gan), "tk_no": set(),
				"gan_duoc": 1 if r.docstatus == 1 else 0})
	if ra:
		theo = {d["ma"]: d for d in ra}
		for r in frappe.get_all("Journal Entry Account", filters={"parent": ["in", list(theo)], "parenttype": "Journal Entry",
				doi: [">", 0]}, fields=["parent", "account"], limit_page_length=0):
			theo[r.parent]["tk_no"].add(r.account)
	for r in frappe.db.sql("""select x.name ma, x.posting_date ngay, x.""" + pe_tien + """ co, """ + da.format("Payment Entry") + """ gan
		from `tabPayment Entry` x where x.docstatus < 2 and """ + huy("Payment Entry") + """ and x.payment_type in (%(loai)s, 'Internal Transfer')
		and x.posting_date >= %(moc)s and x.""" + pe_tk + """ = %(tk)s""", {"tk": tk, "moc": MOC_NHAC, "loai": pe_loai}, as_dict=True):
		if flt(r.co) - flt(r.gan) >= 0.5:
			ra.append({"ma": r.ma, "ngay": str(r.ngay), "con": flt(r.co) - flt(r.gan), "tk_no": set()})
	return ra


def _nghi_trung(r, cho, tk_doi=""):
	"""Có chứng từ ghi tay chưa gắn sao kê có thể đã là khoản này thì ghi việc cần làm, trả True. Một chỗ
	cho mọi cách tự sinh chứng từ (thẻ, lãi, phiếu thu)."""
	ds = _nho(cho, ("chua_gan", r["tk"], r["chieu"]), lambda: _chua_gan(r["tk"], r["chieu"]))
	bt = but_toan_gan_duoc(ds, r["tien"], r["ngay"]) if r["chieu"] == "ra" else ""
	if bt and _gan_duoc(r, bt):
		r.update(cach="gan", may_soan=1, but_toan=bt, soan=[], nghi_trung=bt,
			may_viec="Bút toán %s đã ghi sổ đúng khoản này, chỉ còn thiếu bước gắn sao kê. Máy gắn vào bút toán đó, không lập thêm." % bt)
		r["viec"] = r["may_viec"]
		return True
	ma = chung_tu_trung(ds, r["tien"], r["ngay"], tk_doi)
	if ma:
		r["nghi_trung"] = ma
		r["viec"] = "Chứng từ %s có thể đã ghi khoản này mà chưa gắn sao kê. Mở chứng từ đó, bấm Gắn sao kê." % ma
	return bool(ma)


def _gan_duoc(r, ma):
	"""Gắn dòng này vào bút toán ma có chắc không: không dòng sao kê nào khác cùng tài khoản, cùng số tiền
	đang chờ (hai lần chi giống nhau thì người chọn), và bút toán không do luồng khác giữ."""
	from vagabond import but_toan_sao_ke as bsk
	from vagabond.tien_chua_chung_tu import MOC_NHAC

	khac = frappe.db.sql("""select count(*) from `tabBank Transaction` b join `tabBank Account` a on a.name = b.bank_account
		where a.account = %s and b.docstatus = 1 and b.withdrawal > 0 and b.date >= %s and b.name != %s
		and abs(ifnull(b.unallocated_amount, b.withdrawal) - %s) < 0.5""", (r["tk"], MOC_NHAC, r["name"], flt(r["tien"])))[0][0]
	return not khac and not bsk._giu_bo(frappe.get_doc("Journal Entry", ma))


def ncc_phi(tk):
	"""{"tk", "ncc"}: tài khoản phải trả và nhà cung cấp (chính ngân hàng) của phí trừ trên tài khoản ngân hàng
	này, theo các khoản phí MB kế toán đã ghi. Chưa có lần nào, hay ghi nhiều nơi, thì None.

	MỘT nguồn cho phí ngân hàng, phí thẻ Visa ngoài Meta và phí thẻ trong bút toán Chi phí Meta."""
	ds = frappe.db.sql("""select distinct a.account, a.party from `tabBank Transaction Payments` p
		join `tabBank Transaction` b on b.name = p.parent and b.docstatus = 1 and b.withdrawal > 0
		join `tabBank Account` ba on ba.name = b.bank_account and ba.account = %s
		join `tabJournal Entry` j on j.name = p.payment_entry and j.docstatus = 1
		join `tabJournal Entry Account` a on a.parent = j.name and a.party_type = 'Supplier' and a.debit_in_account_currency > 0
		where p.payment_document = 'Journal Entry' and b.reference_number regexp '^CHG[0-9]{5}'""", (tk,), as_dict=True)
	return {"tk": ds[0].account, "ncc": ds[0].party} if len(ds) == 1 and ds[0].party else None


def _hoa_don_ncc(cty, ncc):
	return [{"name": d.name, "ngay": str(d.bill_date or d.posting_date), "con_no": flt(d.con_no)} for d in frappe.get_all("Purchase Invoice",
		filters={"docstatus": 1, "is_return": 0, "company": cty, "supplier": ncc, "outstanding_amount": [">", 0]},
		fields=["name", "bill_date", "posting_date", "outstanding_amount as con_no"], limit_page_length=0)]


def _dong_ncc(r, tk, ncc, hd):
	from vagabond import but_toan as bt

	a = frappe.db.get_value("Account", tk, ["account_number", "account_name"], as_dict=True) or {}
	t = round(flt(r["tien"]))
	return [{"tk": tk, "no": t, "co": 0, "ncc": ncc, "hoa_don": hd,
			"nhan": "%s · %s" % (bt.nhan_tk(a.get("account_number"), a.get("account_name")) or tk, ncc)},
		{"tk": r["tk"], "no": 0, "co": t, "nhan": r["nhan_ngan_hang"]}]


def _soan_phi(r, cty, cho, cach, ten):
	"""Phí ngân hàng trừ thẳng. Trả False khi chưa biết nhà cung cấp, để nơi gọi đi đường khác."""
	n = _nho(cho, ("ncc_phi", r["tk"]), lambda: ncc_phi(r["tk"])) if r.get("tk") else None
	if not n:
		return False
	if _nghi_trung(r, cho):
		return True
	hd = hoa_don_phi(_hoa_don_ncc(cty, n["ncc"]), r["ngay"], r["tien"])
	r.update(cach=cach, may_soan=1, viec=VIEC_DUYET, soan=_dong_ncc(r, n["tk"], n["ncc"], hd),
		may_viec="%s. %s" % (ten, "Cấn vào hoá đơn %s của ngân hàng." % hd if hd
			else "Chờ hoá đơn của ngân hàng, chi phí vào sổ theo hoá đơn đó."))
	return True


def _hoa_don_mua(cty, tien, trong=None):
	"""Hoá đơn mua còn nợ đúng số tiền này. trong: chỉ xét các tên này (ca kiểm)."""
	loc = {"docstatus": 1, "is_return": 0, "company": cty, "outstanding_amount": ["between", [flt(tien) - 0.5, flt(tien) + 0.5]]}
	if trong is not None:
		loc["name"] = ["in", list(trong) or [""]]
	return [dict(d, ngay=str(d.bill_date or d.posting_date)) for d in frappe.get_all("Purchase Invoice", filters=loc, fields=["name", "supplier as ncc",
		"supplier_name as ten_ncc", "bill_no as so", "bill_date", "posting_date", "credit_to as tk",
		"outstanding_amount as con_no"], limit_page_length=0)]


def _hd_dang_giu(ten):
	"""Hoá đơn đang nằm trong hồ sơ thanh toán hay đợt chi khác: trả ở đường đó, không ghi ở đây."""
	from vagabond import du_chi

	return bool(du_chi._dang_giu([ten])) or bool(du_chi._hd_trong_dot_khac("", [ten]))


def _soan_khac(r, cty, cho, ref):
	"""Tiền ra chưa rõ nội dung: bút toán có sẵn, phí ngân hàng, hoá đơn mua. Không khớp thì giữ nguyên."""
	if not r.get("tk"):
		return
	if la_phi_ngan_hang(ref):
		if not _soan_phi(r, cty, cho, "phi_nh", "Phí ngân hàng, số tham chiếu %s" % ref) and not _nghi_trung(r, cho):
			r["viec"] = ("Phí ngân hàng trừ thẳng. Kế toán lập bút toán Nợ 331 chọn nhà cung cấp là ngân hàng, Có tài khoản "
				"ngân hàng, rồi gắn sao kê. Lần sau máy soạn sẵn.")
		return
	if _nghi_trung(r, cho):
		return
	d, chac = hoa_don_mua_khop(_hoa_don_mua(cty, r["tien"]), r["mo_ta"], r["tien"], r["ngay"])
	if not d or _hd_dang_giu(d["name"]):
		return
	ten = "%s số %s của %s" % (d["name"], d.get("so") or "(chưa có)", d.get("ten_ncc") or d["ncc"])
	if not chac:
		r["viec"] = "Có thể là tiền trả hoá đơn %s, đúng số còn nợ. Kế toán kiểm rồi lập bút toán." % ten
		return
	r.update(cach="hd_mua", may_soan=1, viec=VIEC_DUYET, hoa_don=d["name"], soan=_dong_ncc(r, d["tk"], d["ncc"], d["name"]),
		may_viec="Đúng số còn nợ của duy nhất hoá đơn %s, ngày %s." % (ten, "/".join(reversed(d["ngay"][:10].split("-")))))


def _tk_chi_duoc(cty, tk):
	"""Tài khoản lần trước còn dùng được không, cùng phép kiểm với chứng từ chi thẻ tín dụng."""
	from vagabond import chi_the_khac as CK

	try:
		CK._kiem_tk(cty, tk, "")
		return True
	except frappe.ValidationError:
		frappe.clear_messages()
		return False


def _soan_the(r, cty, cho):
	so = _nho(cho, ("the_mb", cty), lambda: _so_the(cty))
	khoa = so["loai"].get(r["name"])
	if not khoa or not r.get("tk"):
		return
	if khoa[1] == "phi" and _soan_phi(r, cty, cho, "the", "Phí ngân hàng của giao dịch thẻ %s" % khoa[0]):
		return
	tk = tk_theo_lan_truoc(so["lich"], khoa)
	co = cac_tk_lan_truoc(so["lich"], khoa)
	moi = not tk and not co and khoa[1] == "chinh"
	if not tk and khoa[1] == "phi" and not co:
		tk = _nho(cho, ("tk_phi", cty), lambda: _tk_phi(cty))
	if moi:
		so_tk = so_tk_don_vi_moi(khoa[0])
		tk = _nho(cho, ("tk_so", cty, so_tk), lambda: _tk_so(cty, so_tk))
	if not khoa[1]:
		r["viec"] = "Hai dòng cùng mã giao dịch thẻ, chưa rõ dòng này là phí hay lần mua thứ hai. Kế toán lập bút toán."
		return
	if not tk:
		r["viec"] = ("Các lần trước của %s ghi vào nhiều tài khoản. Kế toán chọn tài khoản, lập bút toán." if co
			else "%s chưa có lần ghi sổ nào để máy theo. Kế toán lập bút toán một lần, lần sau máy soạn sẵn.") % (khoa[0] or "Đơn vị này")
		return
	if not _tk_chi_duoc(cty, tk):
		r["viec"] = "Tài khoản %s dùng lần trước không còn dùng được. Kế toán chọn tài khoản, lập bút toán." % tk
		return
	if _nghi_trung(r, cho, tk):
		return
	from vagabond import but_toan as bt

	a = frappe.db.get_value("Account", tk, ["account_number", "account_name"], as_dict=True) or {}
	t = round(flt(r["tien"]))
	r.update(cach="the", may_soan=1, soan=[
		{"tk": tk, "no": t, "co": 0, "nhan": bt.nhan_tk(a.get("account_number"), a.get("account_name")) or tk},
		{"tk": r["tk"], "no": 0, "co": t, "nhan": r["nhan_ngan_hang"]}],
		may_viec="Phí ngân hàng của giao dịch thẻ %s." % khoa[0] if khoa[1] == "phi"
		else ("%s chưa từng ghi sổ: %s." % (khoa[0], "phần mềm, ghi như Anthropic" if so_tk_don_vi_moi(khoa[0]) == TK_PHAN_MEM
			else "ghi chờ hoá đơn; có hoá đơn thì kế toán cấn sau")) if moi
		else "Cùng tài khoản với mọi lần ghi sổ trước của %s." % khoa[0])


def _soan_lo(r, cho):
	from vagabond import lo_chi as lc

	ma = lc.ma_lo_trong(r["mo_ta"])
	if len(ma) != 1:
		return
	ma = next(iter(ma))

	def doc():
		if frappe.db.get_value(lc.DT, ma, "trang_thai") in (None, lc.TT_HUY):
			return None
		tt = {"cho": 0, "duyet": 0, "xong": 0}
		for d in frappe.get_doc(lc.DT, ma).dong:
			x = lc._tt_ho_so(d.ho_so, d.get("loai_ct"))
			tt["xong" if x == lc.HS_DA_TRA else "duyet" if x == lc.HS_DA_DUYET else "cho"] += 1
		return tt

	tt = _nho(cho, ("lo", ma), doc)
	if not tt:
		return
	r["viec"] = cau_lo(ma, tt)
	if tt["duyet"]:
		r.update(cach="lo", may_soan=1, lo=ma, may_viec=r["viec"])


def _ho_so_da_duyet(trong=None):
	"""Tên hồ sơ thanh toán đã duyệt, chưa ghi nhận. trong: chỉ xét các tên này (ca kiểm)."""
	from vagabond import ho_so_tt as hs

	loc = {"trang_thai": hs.TT_DA_DUYET}
	if trong is not None:
		loc["name"] = ["in", list(trong) or [""]]
	return frappe.get_all("Vagabond Ho So TT", filters=loc, pluck="name", limit_page_length=0)


def _soan_ho_so(r, cho):
	from vagabond import tu_ghi_nhan_app as tg
	from vagabond.khop_sao_ke import co_ma

	ds = _nho(cho, "ho_so_duyet", _ho_so_da_duyet)
	khop = [x for x in ds if co_ma(r["mo_ta"], x)]
	if len(khop) != 1:
		return
	try:
		vi_sao = tg._xet(khop[0])
	except frappe.ValidationError as e:
		vi_sao = str(e)
		frappe.clear_messages()
	finally:
		gd = frappe.flags.pop("vgb_tu_ghi_nhan_gd", None)
	if vi_sao or gd != r["name"]:
		r["viec"] = "Hồ sơ %s: %s" % (khop[0], vi_sao or "sao kê khớp ở dòng khác, kế toán kiểm lại.")
		return
	r.update(cach="ho_so", may_soan=1, ho_so=khop[0], may_viec="Hồ sơ %s đã duyệt, có uỷ nhiệm chi, đúng số tiền." % khop[0])


def _soan_lai(r, cty, cho):
	tk = _nho(cho, ("tk_so", cty, TK_LAI), lambda: _tk_so(cty, TK_LAI))
	if not tk or not r.get("tk") or _nghi_trung(r, cho, tk):
		return
	t = round(flt(r["tien"]))
	r.update(cach="lai", may_soan=1, may_viec="Lãi tiền gửi ngân hàng trả.", soan=[
		{"tk": r["tk"], "no": t, "co": 0, "nhan": r["nhan_ngan_hang"]}, {"tk": tk, "no": 0, "co": t, "nhan": tk}])


def _hoa_don_con_no(cty, ngay, tien, trong=None):
	"""Hoá đơn bán đã có số, còn nợ đúng số tiền này. trong: chỉ xét các tên này (ca kiểm)."""
	loc = {"docstatus": 1, "is_return": 0, "company": cty, "posting_date": ["<=", ngay],
		"outstanding_amount": ["between", [flt(tien) - 1, flt(tien) + 1]], "custom_hddt_so": ["is", "set"]}
	if trong is not None:
		loc["name"] = ["in", list(trong) or [""]]
	return frappe.get_all("Sales Invoice", filters=loc, fields=["name", "custom_hddt_so as so", "outstanding_amount as con_no"], limit_page_length=0)


def _soan_thu(r, cty, cho, ref):
	so = so_hoa_don_trong(r["mo_ta"])
	if not so:
		return
	si = hoa_don_khop(_hoa_don_con_no(cty, r["ngay"], r["tien"]), r["mo_ta"], r["tien"])
	if si and ref:
		cu = frappe.get_all("Payment Entry", filters={"docstatus": ["<", 2], "reference_no": ref, "payment_type": "Receive"},
			pluck="name", limit_page_length=1)
		if cu:
			r["viec"] = "Đã có phiếu thu %s cho hoá đơn %s. Đính ảnh chuyển khoản khách gửi rồi ghi sổ ở Công nợ, tab Tiền đã về." % (cu[0], si)
			return
		if r.get("tk") and _nghi_trung(r, cho):
			return
		r.update(cach="thu", may_soan=1, hoa_don=si,
			may_viec="Khách trả đúng số còn nợ của hoá đơn %s. Máy lập phiếu thu nháp; đính ảnh chuyển khoản khách gửi rồi ghi sổ." % si)


def bo_sung(r, cty, cho, ref=""):
	"""Điền thêm phần máy soạn cho một dòng của màn. Gọi từ sao_ke_cho.dong_cua, một chỗ duy nhất, nên
	màn và cửa duyệt đọc cùng một kết quả. Dòng đã có máy soạn, hay kỳ trả nợ thẻ, thì giữ nguyên."""
	if not cty or r.get("may_soan") or r.get("ky_the"):
		return r
	if r["chieu"] == "ra":
		if r["nhom"] == "lo_chi":
			_soan_lo(r, cho)
		elif r["nhom"] == "the":
			_soan_the(r, cty, cho)
		elif r["nhom"] == "ncc":
			_soan_ho_so(r, cho)
		elif r["nhom"] == "khac":
			_soan_khac(r, cty, cho, ref)
	elif r["nhom"] == "khac" and la_lai_tien_gui(r["mo_ta"]):
		_soan_lai(r, cty, cho)
	elif r["nhom"] == "khac":
		_soan_thu(r, cty, cho, ref)
	return r


# ------------------------------------------------------------ ghi, chỉ gọi từ sao_ke_duyet sau cửa quyền


def ghi_lo(g, r):
	"""Ghi nhận các dòng đã khớp của lô chi, đúng cửa và đúng điều kiện của màn Lô chi."""
	from vagabond import lo_chi as lc

	kq = lc.ghi_nhan_khop(r["lo"])["ket_qua"]
	con = [x for x in kq if not x["ok"]]
	if con:
		cau = "Lô %s: %d hồ sơ đã ghi nhận, %d chưa. %s: %s" % (r["lo"], len(kq) - len(con), len(con), con[0]["ho_so"], con[0]["cau"])
		if len(con) == len(kq):
			frappe.throw(cau)
		return {"ok": 1, "ma": r["lo"], "nhan": cau, "loi_nhan": cau}
	cau = "Lô %s đã ghi nhận đủ %d hồ sơ" % (r["lo"], len(kq))
	return {"ok": 1, "ma": r["lo"], "nhan": cau, "loi_nhan": cau + "."}


def ghi_ho_so(g, r):
	from vagabond import tu_ghi_nhan_app as tg

	kq = tg._thu(r["ho_so"], "từ màn Sao kê chưa có chứng từ", "từ màn Sao kê chưa có chứng từ") or {}
	if not kq.get("ok"):
		frappe.throw(kq.get("vi_sao") or "Chưa ghi nhận được hồ sơ %s." % r["ho_so"])
	cau = "Đã ghi nhận hồ sơ %s" % r["ho_so"]
	return {"ok": 1, "ma": r["ho_so"], "nhan": cau, "loi_nhan": cau + "."}


def ghi_thu(g, r):
	"""Phiếu thu NHÁP, chưa vào sổ: ghi sổ ở Công nợ, Tiền đã về, sau khi có ảnh chuyển khoản khách gửi."""
	from vagabond import thu_tien

	kq = thu_tien.lap_phieu_thu_theo_gd([r["hoa_don"]], g, r["tien"], "Máy khớp theo số hoá đơn trong nội dung chuyển khoản.",
		ca_to=True)
	cau = "Đã lập phiếu thu nháp %s, chờ ảnh chuyển khoản khách gửi" % kq["pe"]
	return {"ok": 1, "ma": kq["pe"], "nhan": cau, "loi_nhan": cau + "."}


def ghi_gan(g, r):
	"""Bút toán kế toán đã ghi sổ: chỉ gắn dòng sao kê, không đổi sổ cái. Mọi phép kiểm nằm ở but_toan_sao_ke.gan."""
	import json

	from vagabond import but_toan_sao_ke as bsk

	bsk.gan(r["but_toan"], r["tk"], json.dumps([{"name": g.name, "phan_bo": flt(r["tien"])}]))
	cau = "Đã gắn vào bút toán %s có sẵn, không lập thêm" % r["but_toan"]
	return {"ok": 1, "ma": r["but_toan"], "nhan": cau, "loi_nhan": cau + "."}


def _khoa_hoa_don(soan):
	"""Khoá hoá đơn mua rồi đọc lại số còn nợ: hai khoản cùng trả một hoá đơn thì người sau dừng ở đây."""
	for x in soan:
		if x.get("hoa_don"):
			con = frappe.db.sql("select outstanding_amount from `tabPurchase Invoice` where name = %s and docstatus = 1 for update", (x["hoa_don"],))
			if not con or flt(con[0][0]) < flt(x["no"]) - 0.5:
				frappe.throw("Hoá đơn %s vừa được trả ở chứng từ khác. Tải lại màn Sao kê chưa có chứng từ." % x["hoa_don"])


LOAI_GHI = {"lai": "Lãi tiền gửi", "phi_nh": "Phí ngân hàng trừ thẳng tài khoản", "hd_mua": "Trả hoá đơn mua"}


def ghi_the(g, r):
	"""Bút toán hai dòng máy soạn: thẻ Visa trừ thẳng tài khoản, lãi tiền gửi, phí ngân hàng, trả hoá đơn mua. Gọi sau khoá dòng, trong điểm lưu của lượt."""
	import json

	from vagabond import but_toan_nhap as BN
	from vagabond import but_toan_sao_ke as bsk

	BN.chan_khoa_so(g.date)
	_khoa_hoa_don(r["soan"])
	loai = LOAI_GHI.get(r["cach"]) or "Chi bằng thẻ Visa trừ thẳng tài khoản"
	cty = frappe.db.get_value("Account", r["tk"], "company")
	cc = frappe.db.get_value("Company", cty, "cost_center")
	je = frappe.get_doc({
		"doctype": "Journal Entry", "voucher_type": "Journal Entry", "company": cty, "posting_date": g.date,
		"cheque_no": g.name, "cheque_date": g.date,
		"user_remark": ("%s, sao kê ngày %s. %s %s" % (loai, g.date, r["may_viec"], (g.description or "").strip()))[:500],
		"accounts": [{"account": x["tk"], "debit_in_account_currency": flt(x["no"]), "credit_in_account_currency": flt(x["co"]),
			"cost_center": cc, **({"party_type": "Supplier", "party": x["ncc"]} if x.get("ncc") else {}),
			**({"reference_type": "Purchase Invoice", "reference_name": x["hoa_don"]} if x.get("hoa_don") else {})} for x in r["soan"]],
	})
	je.flags.ignore_permissions = True
	je.insert(ignore_permissions=True)
	je.submit()
	bsk.gan(je.name, r["tk"], json.dumps([{"name": g.name, "phan_bo": flt(r["soan"][0]["no"] or r["soan"][0]["co"])}]))
	je.add_comment("Comment", "Máy soạn từ dòng sao kê %s (%s), kế toán duyệt và ghi sổ. %s" % (g.name, loai.lower(), r["may_viec"]))
	return {"ok": 1, "ma": je.name, "loi_nhan": "Đã ghi sổ bút toán %s và gắn dòng sao kê." % je.name}
