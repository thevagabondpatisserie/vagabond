"""Bộ hồ sơ theo tháng: giấy tờ mua hàng, thanh toán của một kỳ trong tệp nén, để sao lưu (v1066).

Anh Việt 25/12/2026: tệp tải lên phải có tên theo quy ước, "nhìn cho thật chuyên nghiệp và phục vụ
cho công tác sao lưu". Tên do ten_ho_so.py đặt; ở đây gom các tệp đó theo cây thư mục:

	<năm>/<tháng>/<loại chứng từ>/<mã chứng từ>/<tên hồ sơ>

kèm bảng danh mục. Không có màn riêng: là báo cáo BC20 trong phân hệ Báo cáo, dùng chung thanh
chọn kỳ và nút Xuất Excel. Chỉ đọc, không đổi tệp nào, không giữ bản nén trên máy chủ.

Kỳ tính theo NGÀY CHỨNG TỪ, không theo ngày tải tệp: giấy của đơn tháng 11 đính muộn sang tháng
12 vẫn nằm ở tháng 11, đúng thư mục người ta sẽ tìm.
"""

import hashlib
import re

from vagabond import ten_ho_so

# Mỗi tệp nén tối đa chừng này, để máy chủ và điện thoại đều tải nổi.
PHAN_TOI_DA = 60 * 1024 * 1024

# Chứng từ, chữ trên màn, thư mục, ô ngày. Ô ngày trống thì lấy ngày lập phiếu.
NHOM = (
	("mua-hang", "Mua hàng", (
		("Purchase Order", "Đơn mua hàng", "transaction_date"),
		("Purchase Receipt", "Phiếu nhập kho", "posting_date"),
		("Purchase Invoice", "Hoá đơn mua", "posting_date"),
		("MInvoice Invoice", "Hoá đơn điện tử đầu vào", "ngay_lap"),
	)),
	("thanh-toan", "Thanh toán", (
		("Vagabond Ho So TT", "Hồ sơ thanh toán", "ngay"),
		("Vagabond De Nghi Chi", "Đề nghị chi", ""),
		("Vagabond Lo Chi", "Lô chi", ""),
		("Payment Entry", "Phiếu thu, phiếu chi", "posting_date"),
		("Journal Entry", "Bút toán", "posting_date"),
		("Vagabond Hoan Tien", "Hoàn tiền khách", ""),
		("Vagabond Nop Quy", "Nộp quỹ", "ngay"),
		("Vagabond Phieu Quy", "Phiếu quỹ", "ngay"),
	)),
)
# Bảng hoá đơn điện tử chứa cả tờ bán ra; bộ này chỉ lấy tờ nhà cung cấp xuất cho tiệm.
LOC_THEM = {"MInvoice Invoice": " and ifnull(d.loai, '') != 'Đầu ra'"}

# Hẹp hơn quyền xem Báo cáo: quản lý bán hàng không xem uỷ nhiệm chi, hoá đơn nhà cung cấp.
QUYEN = frozenset({"System Manager", "Accounts Manager"})


# ------------------------------------------------------------------ phần thuần

def thu_muc(ngay, ten_loai, ma):
	"""Thư mục của một chứng từ trong tệp nén. Mã có dấu gạch chéo không được mở thêm thư mục."""
	from vagabond.duong_app import khong_dau

	nam, thang = str(ngay)[:4], str(ngay)[5:7]
	loai = re.sub(r"[^A-Za-z0-9]+", "-", khong_dau(ten_loai)).strip("-")
	ma = re.sub(r"[^A-Za-z0-9.-]+", "-", khong_dau(str(ma or ""))).strip("-.") or "CHUNG-TU"
	return "%s/%s/%s/%s" % (nam, thang, loai, ma)


def ten_an_toan(ten):
	"""Tên tệp trong bộ nén: tệp cũ chưa có tên hồ sơ còn mang tên gốc, có thể có gạch chéo."""
	return re.sub(r'[\\/:*?"<>|\x00-\x1f]+', "-", str(ten or "")).strip(" .") or "tep"


def xep(dong):
	"""Đặt đường dẫn trong bộ nén cho từng tệp; cùng thư mục trùng tên thì thêm số."""
	theo = {}
	for d in dong:
		theo.setdefault(thu_muc(d["ngay"], d["ten_loai"], d["ma"]), []).append(d)
	for tm, ds in theo.items():
		for d, ten in zip(ds, ten_ho_so.khong_trung([ten_an_toan(d["ten"]) for d in ds])):
			d["duong"] = tm + "/" + ten
	return dong


def chia_phan(dong, toi_da=PHAN_TOI_DA):
	"""Chia từng nhóm thành các phần không quá toi_da. Giấy của một chứng từ nằm chung một phần;
	chứng từ nặng hơn cả một phần thì mới bị cắt. Gắn d["phan"] và trả danh sách phần."""
	ra = []
	for nhom, ten, _loai in NHOM:
		cum, thu_tu = {}, []
		for d in dong:
			if d["nhom"] == nhom:
				k = (d["loai"], d["ma"])
				if k not in cum:
					thu_tu.append(k)
				cum.setdefault(k, []).append(d)
		phan = []
		for k in thu_tu:
			ds, nang = cum[k], sum(x["co"] for x in cum[k])
			for goi in ([ds] if nang <= toi_da else [[x] for x in ds]):
				co = sum(x["co"] for x in goi)
				if not phan or phan[-1]["co"] + co > toi_da:
					phan.append({"nhom": nhom, "so": len(phan) + 1, "co": 0, "so_tep": 0})
				phan[-1]["co"] += co
				phan[-1]["so_tep"] += len(goi)
				for x in goi:
					x["phan"] = "%s %d" % (ten, phan[-1]["so"])
					x["so_phan"] = phan[-1]["so"]
		for p in phan:
			p["ten"] = ten + (", phần %d/%d" % (p["so"], len(phan)) if len(phan) > 1 else "")
		ra += phan
	return ra


def dau_van(dong):
	"""Dấu của danh sách đang xem. Có tệp thêm hay bớt giữa lúc xem và lúc tải thì các phần chia lại
	khác đi, tải tiếp sẽ sót mà không ai biết: dấu lệch thì mời mở lại. Đổi tên thì không kể, vì nhịp
	đặt tên tệp cũ chạy suốt ngày mà không làm phần nào thiếu tệp."""
	return hashlib.sha256("\n".join("%s|%s|%s" % (d["tep"], d["ma"], d["phan"]) for d in dong).encode()).hexdigest()[:16]


def mb(byte):
	return round((byte or 0) / 1048576.0, 1)


# --------------------------------------------------------------- phần chạm Frappe

import frappe  # noqa: E402

from vagabond import luong_kin  # noqa: E402


def duoc_xem():
	return bool(QUYEN & set(frappe.get_roles()))


def _chan():
	if not duoc_xem():
		frappe.throw("Bộ hồ sơ chứng từ chỉ mở cho Kế toán và giám đốc. Cần xem thì báo quản trị hệ thống cấp quyền.",
			frappe.PermissionError)


def _doc_loai(dt, o_ngay, tu, den):
	"""Mọi tệp gắn vào chứng từ loại dt có ngày trong kỳ, kể cả chứng từ nháp và đã huỷ."""
	from frappe.utils import add_days

	meta = frappe.get_meta(dt)
	dt_o = [x for x in ten_ho_so.O_DOI_TAC if meta.has_field(x) and not meta.get_field(x).get("is_virtual")]
	ngay = "ifnull(d.`%s`, d.creation)" % o_ngay if o_ngay else "d.creation"
	return frappe.db.sql("""select f.name tep, f.file_name, f.file_url, f.file_size, f.attached_to_field, d.name ma, d.docstatus,
			date({ngay}) ngay {ten} {doi_tac}
		from `tabFile` f join `tab{dt}` d on d.name = f.attached_to_name
		where f.attached_to_doctype = %(dt)s and f.is_folder = 0 and {ngay} >= %(tu)s and {ngay} < %(den)s{loc}
		order by ngay, d.name, f.creation, f.name""".format(dt=dt, ngay=ngay, loc=LOC_THEM.get(dt, ""),
			ten="".join(", f.`%s`" % c for c in ten_ho_so.cot()), doi_tac="".join(", d.`%s`" % c for c in dt_o)),
		{"dt": dt, "tu": str(tu), "den": str(add_days(den, 1))}, as_dict=True), dt_o


def danh_sach(tu, den):
	"""Danh mục hồ sơ của kỳ, đã đặt đường dẫn và chia phần."""
	dong = []
	for nhom, _ten, loai in NHOM:
		for dt, ten_loai, o_ngay in loai:
			if not frappe.db.exists("DocType", dt):
				continue
			ds, dt_o = _doc_loai(dt, o_ngay, tu, den)
			if dt == luong_kin.DT:
				an = set(luong_kin.ma_an())
				ds = [r for r in ds if r.ma not in an]
			nhap = "Nháp" if frappe.get_meta(dt).is_submittable else ""
			for r in ds:
				k = ten_ho_so.loai_giay(dt, r.attached_to_field, r.file_name or r.file_url, r.get(ten_ho_so.O_LOAI) or "")
				dong.append({"tep": r.tep, "nhom": nhom, "loai": dt, "ten_loai": ten_loai, "ma": r.ma, "ngay": str(r.ngay),
					"trang_thai": {0: nhap, 2: "Đã huỷ"}.get(r.docstatus, ""), "giay": ten_ho_so.LOAI[k],
					"doi_tac": next((r[x] for x in dt_o if r.get(x)), ""), "ten": ten_ho_so.ten_hien({ten_ho_so.O_TEN: r.get(ten_ho_so.O_TEN),
						"file_name": ten_ho_so.ten_goc(r.file_name), "name": r.tep}),
					"goc": ten_ho_so.ten_goc(r.file_name), "co": int(r.file_size or 0), "co_ten": bool(r.get(ten_ho_so.O_TEN))})
	return xep(dong)


COT = (("ngay", "Ngày chứng từ", "ngay"), ("ma", "Mã chứng từ", "chu"), ("ten_loai", "Loại chứng từ", "chu"),
	("giay", "Loại giấy", "chu"), ("doi_tac", "Đối tác", "chu"), ("ten", "Tên hồ sơ", "chu"), ("goc", "Tên gốc", "chu"),
	("mb", "MB", "so"), ("phan", "Tệp nén", "chu"), ("trang_thai", "Trạng thái", "chu"))


def bao_cao(tu, den, cot):
	"""BC20. Bảng là danh mục hồ sơ; bo_tep là các tệp nén để tải."""
	_chan()
	dong = danh_sach(tu, den)
	phan = chia_phan(dong)
	dau = dau_van(dong)
	for d in dong:
		d["mb"] = round(d["co"] / 1048576.0, 2)
	chua = sum(1 for d in dong if not d["co_ten"])
	return {"cot": cot(*COT), "dong": dong,
		"ghi_chu": "%d tệp cũ chưa tới lượt đặt tên, đang mang tên gốc. Hệ thống đặt tên dần, vài ngày nữa tải lại sẽ đẹp hơn." % chua if chua else "",
		"bo_tep": [{"nhom": p["nhom"], "so": p["so"], "ten": p["ten"], "so_tep": p["so_tep"], "mb": mb(p["co"]), "dau": dau} for p in phan]}


@frappe.whitelist()
def tai(tu, den, nhom, so, dau):
	"""Một tệp nén của kỳ, kèm bảng danh mục của đúng phần đó."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("BCHUB", lambda: None)
	_chan()
	import io
	import zipfile

	from frappe.utils import cint, getdate
	from frappe.utils.xlsxutils import make_xlsx

	tu, den, so = getdate(tu), getdate(den), cint(so)
	dong = danh_sach(tu, den)
	chia_phan(dong)
	if dau_van(dong) != str(dau or ""):
		frappe.throw("Hồ sơ của kỳ này vừa có thay đổi. Mở lại báo cáo rồi tải lại từ phần đầu để không sót tệp.")
	ds = [d for d in dong if d["nhom"] == nhom and d["so_phan"] == so]
	if not ds:
		frappe.throw("Không có phần hồ sơ này. Mở lại báo cáo rồi chọn lại.")
	bo, bang = io.BytesIO(), [["Đường dẫn trong bộ"] + [c[1] for c in COT if c[0] not in ("mb", "phan")] + ["Ghi chú"]]
	with zipfile.ZipFile(bo, "w", zipfile.ZIP_STORED) as z:
		for d in ds:
			loi = _ghi_tep(z, d)
			bang.append([d["duong"]] + [d[c[0]] for c in COT if c[0] not in ("mb", "phan")] + [loi])
		z.writestr("danh-muc_%s_%d.xlsx" % (nhom, so), make_xlsx(bang, "Danh mục").getvalue())
	frappe.local.response.filename = "ho-so_%s_%s_%s_%d.zip" % (tu, den, nhom, so)
	frappe.local.response.filecontent = bo.getvalue()
	frappe.local.response.type = "download"


def _ghi_tep(z, d):
	"""Chép một tệp vào bộ. Tệp hỏng hay không có quyền thì ghi vào danh mục, không bỏ cả bộ."""
	try:
		f = frappe.get_doc("File", d["tep"])
		if not f.is_downloadable():
			return "KHÔNG CÓ TRONG BỘ: tài khoản này không có quyền mở tệp"
		ruot = ten_ho_so.noi_dung(f)
	except Exception:
		return "KHÔNG CÓ TRONG BỘ: không đọc được tệp trên máy chủ"
	z.writestr(d["duong"], ruot)
	return ""
