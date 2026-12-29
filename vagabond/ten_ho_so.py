"""Tên hồ sơ: mọi tệp gắn vào chứng từ đều có tên theo MỘT quy ước (v1056).

Anh Việt 25/12/2026: "Anh muốn phần tải file lên sẽ tự động đổi tên file nữa cơ, để nhìn cho
đẹp, bởi vì file gốc thường đặt tên lung tung lắm. Phải làm cho toàn bộ app", nhìn chuyên
nghiệp và phục vụ sao lưu, như giấy căn cước ở Hồ sơ nhân sự.

	<mã chứng từ>_<loại giấy>_<đối tác>_<số thứ tự>.<đuôi>
	DMH-000001_bao-gia_cong-ty-in-mau_1.pdf

Tên này là tên NGƯỜI nhìn thấy, tên khi tải về, tên trong bộ sao lưu; nằm ở ô riêng trên
File. `file_name` và đường dẫn trên đĩa giữ nguyên: nhiều chỗ đang khớp, chống trùng, dọn rác
theo tên đó, và đổi tên trên đĩa thì không lùi được cùng cơ sở dữ liệu.

Đặt tên ở ba nhịp, cùng một hàm: lúc File được tạo đã có chứng từ (hook), lúc cổng tải tệp
buộc tệp treo vào chứng từ (tep_dinh_kem.gan_vao), và nhịp quét nền cho tệp cũ cùng những chỗ
buộc tệp bằng set_value. Lỗi ở đây không bao giờ làm hỏng lượt tải tệp hay lượt lưu phiếu.
"""

import re

O_TEN, O_LOAI = "vgb_ten_ho_so", "vgb_loai_giay"
BO_QUA = "bo-qua"
DAI_DOI_TAC, DAI_TEN = 40, 120
MOI_LUOT = 400
DUOI_ANH = ("jpg", "jpeg", "png", "webp", "heic", "heif", "gif", "bmp")

# Loại giấy: mã trong tên tệp và chữ trên màn. Một bảng cho cả app.
LOAI = {
	"bao-gia": "Báo giá", "hop-dong": "Hợp đồng", "mau-da-duyet": "Mẫu đã duyệt", "hoa-don": "Hoá đơn",
	"giao-hang": "Biên bản giao hàng", "chung-tu": "Chứng từ khác", "anh": "Ảnh", "anh-nhan-hang": "Ảnh nhận hàng",
	"uy-nhiem-chi": "Uỷ nhiệm chi", "bien-nhan": "Biên nhận", "de-nghi-thanh-toan": "Đề nghị thanh toán",
	"chu-ky": "Chữ ký", "anh-giao-hang": "Ảnh giao hàng", "sao-ke": "Sao kê", "anh-mon": "Ảnh món",
	"so-cong-thuc": "Sổ công thức", "bai-dang": "Ảnh bài đăng", "thiet-ke": "Tệp thiết kế", "anh-viec": "Ảnh công việc",
	"doi-chieu": "Đối chiếu", "giay-phep-kd": "Giấy phép kinh doanh",
}
LOAI_DON_MUA = ("bao-gia", "hop-dong", "mau-da-duyet", "giao-hang", "hoa-don", "chung-tu")

# (doctype, ô) thắng (doctype, ""). Không có trong bảng thì ảnh là "anh", còn lại "chung-tu".
LOAI_THEO_O = {
	("Purchase Receipt", "custom_hinh_nhan_hang_1"): "anh-nhan-hang",
	("Purchase Receipt", "custom_hinh_nhan_hang_2"): "anh-nhan-hang",
	("Purchase Receipt", "custom_scan_bien_ban"): "giao-hang",
	("Purchase Invoice", ""): "hoa-don",
	("MInvoice Invoice", ""): "hoa-don",
	("Sales Invoice", ""): "chung-tu",
	# v1210: chỉ các ô uỷ nhiệm chi mới là uỷ nhiệm chi. Bảng cũ gọi MỌI tệp trên phiếu chi là uỷ
	# nhiệm chi, phiếu xuất kho đính lúc lập phiếu cũng thế, kế toán tưởng đã có UNC.
	("Payment Entry", "vgb_chi_unc"): "uy-nhiem-chi",
	("Payment Entry", "vgb_thu_unc"): "uy-nhiem-chi",
	# Ô đính trên Desk: lúc tệp vừa tải lên thì chưa được gộp vào ô danh sách (thu_tien.gop_unc_desk).
	("Payment Entry", "vgb_thu_unc_tep"): "uy-nhiem-chi",
	("Payment Entry", ""): "chung-tu",
	("Vagabond Ho So TT", ""): "chung-tu",
	("Vagabond De Nghi Chi", ""): "bien-nhan",
	("Vagabond Lo Chi", ""): "chung-tu",
	("Van Don", ""): "anh-giao-hang",
	("Item", ""): "anh-mon",
	("Vagabond De Xuat Cong Thuc", ""): "so-cong-thuc",
	("Vagabond Bai Dang", ""): "bai-dang",
	("Vagabond Brief Thiet Ke", ""): "thiet-ke",
	("Vagabond Viec Ca", ""): "anh-viec",
}

# Hồ sơ nhân sự, chấm công có luật tên riêng (ho_so_nhan_su.ten_tep), ảnh đại diện của khách
# không phải chứng từ; còn lại là hạ tầng.
DOCTYPE_BO = frozenset({
	"Employee", "Vagabond Ho So Nhan Su", "Vagabond Luot Cham", "User", "Customer", "Communication",
	"Email Queue", "Prepared Report", "Data Import", "Data Export", "File", "Print Format", "Letter Head",
	"Vagabond Hoi Thoai", "Website Settings", "Web Page", "Repost Item Valuation", "Bulk Transaction Log", "Vagabond Settings",
})

# Ô nào trên chứng từ là đối tác. Ô đầu tiên có chữ thì lấy.
O_DOI_TAC = ("supplier_name", "ten_ncc", "customer_name", "ten_khach", "party_name", "item_name", "ten_banh", "nguoi_mua_ban")


# ------------------------------------------------------------------ phần thuần

def gon(chu, dai):
	"""Không dấu, chữ thường, nối bằng gạch ngang, cắt ở ranh giới chữ."""
	from vagabond.duong_app import slugify

	s = slugify(str(chu or ""))
	if len(s) <= dai:
		return s
	cat = s[:dai + 1]
	return (cat.rsplit("-", 1)[0] if "-" in cat else s[:dai]).strip("-")


def duoi_cua(ten):
	"""Đuôi tệp viết thường, không dấu chấm; không nhận ra thì rỗng."""
	m = re.search(r"\.([A-Za-z0-9]{1,5})$", str(ten or "").split("?")[0])
	return m.group(1).lower() if m else ""


def ten_tep_chuan(ma, loai, doi_tac="", stt=1, duoi=""):
	"""Tên hồ sơ theo quy ước. Mã giữ hoa thường vì là mã chứng từ thật."""
	ma = re.sub(r"[^A-Za-z0-9.-]+", "-", _bo_dau(ma)).strip("-.") or "CHUNG-TU"
	duoi = ("." + duoi.strip(".").lower()) if duoi else ""
	sau = "_%s_%d%s" % (gon(loai, 30) or "chung-tu", max(1, int(stt or 1)), duoi)
	ma = ma[:DAI_TEN - len(sau)]
	dt = gon(doi_tac, min(DAI_DOI_TAC, max(0, DAI_TEN - len(ma) - len(sau) - 1)))
	if not dt:
		return ma + sau
	loai_, _, con = sau[1:].partition("_")
	return "%s_%s_%s_%s" % (ma, loai_, dt, con)


def _bo_dau(s):
	from vagabond.duong_app import khong_dau

	return khong_dau(str(s or ""))


def loai_giay(doctype, o="", ten="", da_chon=""):
	"""Loại giấy của một tệp: người chọn, rồi bảng theo ô, theo doctype, rồi đoán ảnh hay giấy."""
	if da_chon in LOAI:
		return da_chon
	k = LOAI_THEO_O.get((doctype, o or "")) or LOAI_THEO_O.get((doctype, ""))
	return k or ("anh" if duoi_cua(ten) in DUOI_ANH else "chung-tu")


def ten_la_unc(ten):
	"""Tên gốc của tệp có tự nói là uỷ nhiệm chi không. THUẦN. Dùng cho tệp kế toán đính trên Desk,
	nơi không có ô nào để biết đó là giấy gì."""
	s = re.sub(r"[^a-z0-9]+", " ", _bo_dau(ten).lower())
	return bool(re.search(r"\bunc\b|\buy ?nhiem ?chi\b|\bpayment order\b", s))


def stt_ke(cac_ten, ma, loai):
	"""Số thứ tự kế tiếp trong cùng chứng từ, cùng loại giấy. Lấy số lớn nhất cộng một để gỡ
	tệp ở giữa rồi thêm tệp mới không ra hai tệp trùng tên."""
	lon = 0
	for t in cac_ten or []:
		m = re.match(r"^.+?_([a-z0-9-]+)_(?:[a-z0-9-]+_)?(\d+)(?:\.[a-z0-9]+)?$", str(t or ""))
		if m and m.group(1) == loai:
			lon = max(lon, int(m.group(2)))
	return lon + 1


def ten_hien(f):
	"""Tên cho người đọc của một dòng File: tên hồ sơ, không có thì tên gốc."""
	f = f or {}
	return f.get(O_TEN) or f.get("file_name") or f.get("name") or ""


def khong_trung(cac_ten):
	"""Tên trong một bộ nén: trùng thì thêm số, không tệp nào đè tệp nào."""
	ra, co = [], set()
	for t in cac_ten:
		moi, i = t, 2
		while moi.lower() in co:
			goc, cham, d = t.rpartition(".")
			moi = "%s (%d).%s" % (goc, i, d) if cham else "%s (%d)" % (t, i)
			i += 1
		co.add(moi.lower())
		ra.append(moi)
	return ra


TRUONG_MOI = {"File": [
	{"fieldname": O_TEN, "fieldtype": "Data", "length": 140, "label": "Tên hồ sơ", "insert_after": "file_name", "read_only": 1,
		"no_copy": 1, "description": "Hệ thống tự đặt theo mã chứng từ, loại giấy, đối tác. Tên gốc giữ ở ô Tên tệp."},
	{"fieldname": O_LOAI, "fieldtype": "Data", "length": 40, "label": "Loại giấy", "insert_after": O_TEN, "read_only": 1,
		"hidden": 1, "no_copy": 1},
]}


# --------------------------------------------------------------- phần chạm Frappe

def cot():
	"""Các ô tên hồ sơ để thêm vào danh sách ô đọc; site chưa cập nhật xong cấu trúc thì rỗng."""
	import frappe

	return [O_TEN, O_LOAI] if frappe.db.has_column("File", O_TEN) else []


def _doi_tac(doctype, ten):
	import frappe

	meta = frappe.get_meta(doctype)
	o = [x for x in O_DOI_TAC if meta.has_field(x) and not meta.get_field(x).get("is_virtual")]
	r = frappe.db.get_value(doctype, ten, o, as_dict=True) if o else None
	return next((r[x] for x in o if r and r.get(x)), "")


def la_unc(ds):
	"""Trong các dòng File `ds` (name, file_name, file_url, attached_to_doctype, attached_to_name,
	attached_to_field), tệp nào là uỷ nhiệm chi. Trả tập mã File. Đọc ở nơi tờ UNC được GHI NHẬN, không
	đoán theo chứng từ mẹ: các ô UNC của phiếu (cả tệp tải thẳng vào ô, chưa kịp lưu phiếu), ô UNC của
	hồ sơ thanh toán (phiếu chi của hồ sơ chép cùng đường dẫn), màn hoàn
	tiền, ô UNC cả lô; còn lại thì theo tên gốc."""
	import frappe

	from vagabond.tep_dinh_kem import doc_ds
	from vagabond.tra_tien_app import tach_ma

	PE, HS, LO = "Payment Entry", "Vagabond Ho So TT", "Vagabond Lo Chi"
	ds = [f for f in ds or [] if f.get("attached_to_doctype") in (PE, HS, LO)]
	if not ds:
		return set()
	cua = lambda dt: list({f.get("attached_to_name") for f in ds if f.get("attached_to_doctype") == dt})  # noqa: E731
	url = list({f.get("file_url") for f in ds if f.get("file_url") and f.get("attached_to_doctype") == PE})
	o_phieu = {}
	if cua(PE):
		for p in frappe.get_all(PE, filters={"name": ["in", cua(PE)]}, fields=["name", "vgb_chi_unc", "vgb_thu_unc"], limit_page_length=0):
			o_phieu[p.name] = set(doc_ds(p.get("vgb_chi_unc"))) | set(doc_ds(p.get("vgb_thu_unc")))
	# Tệp của hồ sơ cùng đường dẫn với tệp trên phiếu chi.
	cung = frappe.get_all("File", filters={"attached_to_doctype": HS, "file_url": ["in", url]},
		fields=["name", "file_url", "attached_to_name"], limit_page_length=0) if url else []
	hs = list(set(cua(HS)) | {f.attached_to_name for f in cung})
	ma_hs = set()
	for h in frappe.get_all(HS, filters={"name": ["in", hs]}, pluck="unc_tep", limit_page_length=0) if hs else []:
		ma_hs |= set(tach_ma(h))
	url_hs = {f.file_url for f in cung if f.name in ma_hs}
	# Phiếu chi hoàn tiền khách: máy chép ảnh bằng chứng sang, còn lại là UNC kế toán đính ở màn hoàn tiền.
	hoan = {h.phieu_chi: h.name for h in frappe.get_all("Vagabond Hoan Tien", filters={"phieu_chi": ["in", cua(PE)],
		"nguoi_dinh_unc": ["is", "set"]}, fields=["name", "phieu_chi"], limit_page_length=0)} if cua(PE) else {}
	bang_chung = {(f.attached_to_name, f.file_url) for f in frappe.get_all("File", filters={"attached_to_doctype": "Vagabond Hoan Tien",
		"attached_to_name": ["in", list(hoan.values())]}, fields=["attached_to_name", "file_url"], limit_page_length=0)} if hoan else set()
	ma_lo = set(frappe.get_all(LO, filters={"name": ["in", cua(LO)]}, pluck="unc_lo_tep", limit_page_length=0)) if cua(LO) else set()
	ra = set()
	for f in ds:
		dt, goc = f.get("attached_to_doctype"), f.get("file_name") or f.get("file_url") or ""
		if dt == HS:
			dung = f["name"] in ma_hs
		elif dt == LO:
			dung = f["name"] in ma_lo or duoi_cua(goc) == "zip" or (duoi_cua(goc) != "xlsx" and ten_la_unc(goc))
		else:
			u, pe = f.get("file_url"), f.get("attached_to_name")
			o_unc = LOAI_THEO_O.get((dt, f.get("attached_to_field") or "")) == "uy-nhiem-chi"
			dung = o_unc or u in o_phieu.get(pe, ()) or u in url_hs or ten_la_unc(goc) or (pe in hoan and (hoan[pe], u) not in bang_chung)
		if dung:
			ra.add(f["name"])
	return ra


def dat_ten(tep, loai="", lai=False):
	"""Đặt tên hồ sơ cho một dòng File đã gắn vào chứng từ. Trả tên, hoặc rỗng nếu không thuộc diện."""
	import frappe

	if not cot():
		return ""
	f = frappe.db.get_value("File", tep, ["name", "file_name", "file_url", "attached_to_doctype", "attached_to_name",
		"attached_to_field", "is_folder"] + cot(), as_dict=True)
	if not f or f.is_folder or not f.attached_to_name or f.attached_to_doctype in DOCTYPE_BO:
		return ""
	if f.get(O_TEN) and not lai:
		return f.get(O_TEN)
	dt, ma = f.attached_to_doctype, f.attached_to_name
	if frappe.get_meta(dt).issingle or not frappe.db.exists(dt, ma):
		return ""
	goc = f.file_name or f.file_url
	k = loai_giay(dt, f.attached_to_field, goc, loai or f.get(O_LOAI) or ("uy-nhiem-chi" if la_unc([f]) else ""))
	cung = frappe.get_all("File", filters={"attached_to_doctype": dt, "attached_to_name": ma, "name": ["!=", f.name],
		O_TEN: ["is", "set"]}, pluck=O_TEN, limit_page_length=0)
	ten = ten_tep_chuan(ma, k, _doi_tac(dt, ma), stt_ke(cung, ma, k), duoi_cua(goc) or duoi_cua(f.file_url))
	frappe.db.set_value("File", f.name, {O_TEN: ten, O_LOAI: k}, update_modified=False)
	return ten


def dat_ten_em(tep, loai=""):
	"""Như dat_ten nhưng không bao giờ làm hỏng việc của người gọi."""
	import frappe

	try:
		return dat_ten(tep, loai)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ten_ho_so: đặt tên %s" % tep)
		return ""


def doi_loai(tep, loai):
	"""Tệp vừa được đính vào đúng ô của một loại giấy: tên phải theo loại đó, kể cả khi tệp đã mang
	tên khác từ lúc nằm ở mục Chứng từ. Không bao giờ làm hỏng việc của người gọi."""
	import frappe

	try:
		if cot() and frappe.db.get_value("File", tep, O_LOAI) != loai:
			return dat_ten(tep, loai, lai=True)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ten_ho_so: đổi loại %s" % tep)
	return ""


def bo_ten(dk):
	"""Tệp bị gỡ khỏi chứng từ thì bỏ tên hồ sơ: gắn sang chứng từ khác phải được đặt tên mới, không
	mang theo mã phiếu cũ. dk: mã File hoặc bộ lọc như frappe.db.set_value."""
	import frappe

	try:
		if cot():
			frappe.db.set_value("File", dk, {O_TEN: "", O_LOAI: ""}, update_modified=False)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ten_ho_so: bỏ tên")


def sau_them_tep(doc, method=None):
	"""Hook File.after_insert: tệp sinh ra đã nằm trong chứng từ thì có tên hồ sơ ngay."""
	if doc.get("attached_to_name") and not doc.get("is_folder"):
		ten = dat_ten_em(doc.name)
		if ten:
			doc.set(O_TEN, ten)


def quet(chi=None):
	"""Nhịp nền: tệp đã gắn mà chưa có tên hồ sơ (tệp cũ, tệp gắn bằng set_value). Mới trước.

	Tệp không đặt được tên (chứng từ đã xoá) quá một ngày thì đánh dấu bỏ qua, để không chiếm
	chỗ của những tệp phía sau ở mọi lượt sau. chi: chỉ xét các dòng File này (ca kiểm trên site thật)."""
	import frappe
	from frappe.utils import add_days, get_datetime, now_datetime

	if not cot():
		return 0
	ds = frappe.db.sql("""select name, creation from `tabFile` where is_folder = 0 and ifnull(attached_to_name, '') != ''
		and ifnull({t}, '') = '' and ifnull({l}, '') != %(bo)s and ifnull(attached_to_doctype, '') not in %(dt)s {c}
		order by creation desc limit {n}""".format(t=O_TEN, l=O_LOAI, n=MOI_LUOT, c="and name in %(chi)s" if chi else ""),
		{"bo": BO_QUA, "dt": tuple(DOCTYPE_BO), "chi": tuple(chi or ())}, as_dict=True)
	xong, cu = 0, add_days(now_datetime(), -1)
	for i, f in enumerate(ds, 1):
		if dat_ten_em(f.name):
			xong += 1
		elif get_datetime(f.creation) < get_datetime(cu):
			frappe.db.set_value("File", f.name, O_LOAI, BO_QUA, update_modified=False)
		if i % 50 == 0 and not chi:
			frappe.db.commit()
	if not chi:
		frappe.db.commit()
	return xong


def tep_cua(doctype, ten):
	"""Hồ sơ của một chứng từ cho màn hình: loại giấy, tên hồ sơ, tên gốc, đường mở."""
	import frappe

	ra, thu_tu = [], list(LOAI)
	for f in frappe.get_all("File", filters={"attached_to_doctype": doctype, "attached_to_name": ten, "is_folder": 0},
			fields=["name", "file_name", "file_url", "file_size", "creation", "owner"] + cot(), order_by="creation asc",
			limit_page_length=0):
		k = loai_giay(doctype, "", f.file_name or f.file_url, f.get(O_LOAI) or "")
		ra.append({"tep": f.name, "loai": k, "ten_loai": LOAI[k], "ten": ten_hien(f), "goc": ten_goc(f.file_name),
			"url": "/api/method/vagabond.ten_ho_so.mo?tep=" + f.name, "co": int(f.file_size or 0)})
	return sorted(ra, key=lambda x: thu_tu.index(x["loai"]))


def ten_goc(ten):
	"""Tên lúc người dùng chọn tệp: bỏ dấu nhận mặt cổng tải tệp gắn thêm."""
	return re.sub(r"^vgbtep-", "", str(ten or ""))


def noi_dung(tep):
	"""Ruột tệp, luôn là byte."""
	b = tep.get_content(encodings=[])
	return b.encode("latin-1") if isinstance(b, str) else b


import frappe  # noqa: E402


def _tep_cua_url(url):
	"""Dòng File của một đường dẫn mà người đang đăng nhập được đọc. Một đường dẫn có thể nằm
	ở nhiều chứng từ: chỉ một tên thì dùng, nhiều tên khác nhau thì trả tên gốc, không đoán."""
	ds = [frappe.get_doc("File", n) for n in frappe.get_all("File", filters={"file_url": url}, pluck="name",
		order_by="creation desc", limit_page_length=20)]
	ds = [f for f in ds if f.is_downloadable()]
	if not ds:
		return None, ""
	ten = {f.get(O_TEN) for f in ds if f.get(O_TEN)}
	return ds[0], ten.pop() if len(ten) == 1 else (ds[0].file_name or "")


@frappe.whitelist()
def mo(tep=None, url=None):
	"""Mở hoặc tải một tệp với đúng tên hồ sơ. Quyền đọc theo đúng luật của Frappe cho tệp đó."""
	if tep:
		f = frappe.get_doc("File", tep) if frappe.db.exists("File", tep) else None
		ten = ten_hien(f) if f else ""
		if f and not f.is_downloadable():
			raise frappe.PermissionError("Bạn không có quyền mở tệp này.")
	else:
		f, ten = _tep_cua_url(str(url or "").split("?")[0])
	if not f:
		frappe.throw("Tệp không còn, hoặc bạn không có quyền mở.", frappe.PermissionError)
	frappe.local.response.filename = ten or f.file_name
	frappe.local.response.filecontent = noi_dung(f)
	frappe.local.response.type = "download"
	# Chỉ ảnh và PDF được mở ngay trong trình duyệt; tệp khác (html, svg) phải tải về.
	frappe.local.response.display_content_as = "inline" if duoi_cua(ten or f.file_name) in DUOI_ANH + ("pdf",) else "attachment"
