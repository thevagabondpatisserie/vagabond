# -*- coding: utf-8 -*-
"""Loại Thưởng nhân viên của Thanh toán nội bộ, trả bằng cách cộng vào kỳ lương (v1041).

Anh Việt chọn 25/12/2026: thêm loại vào màn đang có, không chuyển lẻ từng khoản. Trước đó thưởng sự kiện phải
tách thành nhiều phiếu chi 500.000 đ, mượn ảnh tin nhắn làm chứng từ, đi qua Mua hàng.

- Giám đốc gửi là đã duyệt. Người khác lập thì chờ giám đốc. Không qua Mua hàng, không cần ảnh.
- Duyệt xong phiếu ở trạng thái Cộng vào lương và mang tháng lương. Không có tiền ra riêng, nên không vào
  đối soát sao kê, không nối hồ sơ thanh toán, không ghi sổ. Tiền thưởng nằm ở cột Tiền thưởng của tệp tính lương.
- Tháng lương là tháng của sự kiện; tháng đó đã khoá kỳ công thì sang tháng kế. Chọn tháng dưới khoá của
  dòng kỳ công, cùng khoá mà luong_ky.dat_khoa giữ lúc chốt, nên không khoản nào rơi giữa hai bản.
"""

import datetime

COT = ("Mã nhân viên", "Họ tên", "Bộ phận", "Sự kiện", "Ngày sự kiện", "Tiền thưởng", "Mã phiếu")
PHAN_LOAI = "Tiền thưởng-phúc lợi nhân viên"


# ------------------------------------------------------------- thuần

def thieu(p):
	"""THUẦN: phiếu thưởng còn thiếu gì trước khi gửi. p: ngay_su_kien, dien_giai, cac_khoan."""
	ra = []
	if not (p.get("dien_giai") or "").strip():
		ra.append("Thưởng cho việc gì")
	if not p.get("ngay_su_kien"):
		ra.append("Ngày sự kiện")
	ds = p.get("cac_khoan") or []
	if not ds:
		ra.append("Người được thưởng")
	co = set()
	for i, d in enumerate(ds, 1):
		ten = (d.get("noi_dung") or "").strip() or "Người %d" % i
		nv = (d.get("nhan_vien") or "").strip()
		if not nv:
			ra.append("%s: chưa chọn nhân viên" % ten)
		elif nv in co:
			ra.append("%s có hai dòng, gộp lại một dòng" % ten)
		co.add(nv)
		if float(d.get("so_tien") or 0) <= 0:
			ra.append("%s: chưa có số tiền" % ten)
	return ra


def thang_sau(thang):
	"""THUẦN: "2026-12" thành "2027-01"."""
	n, t = int(thang[:4]), int(thang[5:7])
	return "%04d-%02d" % (n + t // 12, t % 12 + 1)


def thang_dau(ngay_su_kien, hom_nay):
	"""THUẦN: tháng lương xét đầu tiên. Sự kiện cũ hơn tháng trước thì bắt đầu từ tháng trước, vì tệp tính
	lương của các tháng xa hơn không gửi lại nữa."""
	truoc = (datetime.date.fromisoformat(str(hom_nay)[:10]).replace(day=1) - datetime.timedelta(days=1)).strftime("%Y-%m")
	return max(str(ngay_su_kien)[:7], truoc)


def trang(ds):
	"""THUẦN: trang Thưởng của tệp tính lương."""
	return [list(COT)] + [[d["ma"], d["ho_ten"], d["bo_phan"], d["su_kien"], d["ngay"], d["tien"], d["phieu"]] for d in ds]


def cong_nguoi(ds):
	"""THUẦN: {nhân viên: tổng thưởng}."""
	ra = {}
	for d in ds:
		ra[d["nhan_vien"]] = ra.get(d["nhan_vien"], 0) + float(d["tien"] or 0)
	return ra


def nhan_thang(thang):
	return "%s/%s" % (thang[5:7], thang[:4]) if thang else ""


# ------------------------------------------------------------- phần chạm Frappe

import frappe  # noqa: E402
from frappe.utils import flt, now_datetime, nowdate  # noqa: E402


def _dc():
	from vagabond import de_nghi_chi
	return de_nghi_chi


def vai_lap():
	"""Ai lập và xem phiếu thưởng: kế toán trưởng và giám đốc (anh Việt 02/01/2027), không còn mua hàng."""
	from vagabond import luong_kin
	return luong_kin.VAI_XEM


CAU_LAP = "Phiếu thưởng do giám đốc hoặc kế toán trưởng lập ở Biến động nhân sự."


def dong_man(vai, tu=None, den=None):
	"""Dòng phiếu thưởng trên màn Biến động nhân sự, cùng khuôn bien_dong_ns._dong. Người không được xem nhận danh sách rỗng."""
	dc = _dc()
	if not set(vai) & vai_lap():
		return []
	loc = {"loai_nghiep_vu": dc.NV_THUONG}
	if tu or den:
		loc["ngay_su_kien"] = ["between", [str(tu or "2000-01-01")[:10], str(den or "2100-01-01")[:10]]]
	ds = frappe.get_all(dc.DT, filters=loc, fields=["name", "trang_thai", "dien_giai", "ngay_su_kien", "thang_luong", "tong_tien",
		"so_tien", "nguoi_tao", "creation", "gd_boi"], order_by="ngay_su_kien desc, creation desc", limit_page_length=0)
	so = {}
	for d in frappe.get_all("Vagabond De Nghi Chi Dong", filters={"parent": ["in", [r.name for r in ds] or [""]]}, fields=["parent"],
			limit_page_length=0):
		so[d.parent] = so.get(d.parent, 0) + 1
	from vagabond import ten_nguoi
	ra = []
	for r in ds:
		tt = "Cộng lương " + nhan_thang(r.thang_luong) if r.thang_luong and r.trang_thai == dc.TT_VAO_LUONG else (
			dc.NHAN_TRANG_THAI.get(r.trang_thai) or r.trang_thai)
		ra.append({"ma": r.name, "loai": "Phiếu thưởng", "tt": NHOM_MAN.get(r.trang_thai, "Chờ duyệt"), "nhan_tt": tt,
			"mau": {"Vao luong": "g", "Da huy": "x", "Bi tra lai": "r"}.get(r.trang_thai, "y"),
			"ho_ten": "%d người" % so.get(r.name, 0), "ten_bo_phan": "", "bo_phan": "", "ngay": str(r.ngay_su_kien or "")[:10],
			"noi_dung": r.dien_giai or "", "tien": dc.tien_phieu(r), "nguoi_de_xuat": ten_nguoi.ten(r.nguoi_tao) if r.nguoi_tao else "",
			"luc": str(r.creation)[:16], "den_han": 0})
	return ra


# Trạng thái phiếu thưởng gom về chip trạng thái của màn Biến động nhân sự; nháp, bị trả lại nằm chung Chờ duyệt.
NHOM_MAN = {"Vao luong": "Đã duyệt", "Da huy": "Đã huỷ"}


O_GIU = ("loai_nghiep_vu", "dien_giai", "ngay_su_kien", "thang_luong", "trang_thai")


def _dau_van(doc):
	return ([str(doc.get(o) or "")[:200] for o in O_GIU],
		sorted((d.get("nhan_vien") or "", flt(d.get("so_tien"))) for d in doc.get("cac_khoan") or []))


def truoc_khi_luu(doc):
	"""Điền các ô phiếu thưởng không hỏi người lập, và giữ phiếu đã gửi khỏi bị sửa ngoài luồng duyệt.

	Doctype cho người lập tự ghi phiếu của mình (cả qua API), mà phiếu này đổ thẳng vào bảng lương: đổi trạng
	thái, tháng lương, người hay số tiền chỉ được đi từ các hàm trong app."""
	dc = _dc()
	# Trạng thái, dấu duyệt, tháng lương và phần người lập tự sửa: de_nghi_chi.ly_do_chan_sua_thang đã chặn cho
	# mọi loại phiếu. Riêng thưởng thì người duyệt cũng không sửa nội dung, vì số này vào thẳng bảng lương.
	if not doc.flags.vgb_buoc_ttnb and not doc.is_new():
		cu = frappe.get_doc(dc.DT, doc.name)
		if cu.trang_thai not in (dc.TT_NHAP, dc.TT_TRA_LAI) and _dau_van(doc) != _dau_van(cu):
			frappe.throw("Phiếu thưởng đã gửi, không sửa thẳng được. Giám đốc huỷ phiếu rồi lập lại.", frappe.PermissionError)
	if not dc._vai() & vai_lap():
		frappe.throw(CAU_LAP, frappe.PermissionError)
	doc.hinh_thuc = dc.HT_NHAN_VIEN
	doc.phuong_thuc = None
	doc.nha_cung_cap = doc.ten_tk = doc.so_tk = doc.ngan_hang = None
	doc.ngay_can_tt = doc.get("ngay_can_tt") or nowdate()
	doc.ten_khoan_chi = ("Thưởng: " + (doc.get("dien_giai") or "").strip())[:130]
	nv = [d.get("nhan_vien") for d in doc.get("cac_khoan") or [] if d.get("nhan_vien")]
	ten = {e.name: e.employee_name for e in frappe.get_all("Employee", filters={"name": ["in", nv or [""]]},
		fields=["name", "employee_name"], limit_page_length=0)}
	for d in doc.get("cac_khoan") or []:
		if d.get("nhan_vien") and d.nhan_vien not in ten:
			frappe.throw("Không thấy nhân viên %s. Chọn lại người." % d.nhan_vien)
		d.noi_dung = ten.get(d.get("nhan_vien")) or d.get("noi_dung")
		d.phan_loai = PHAN_LOAI
		d.loai_chung_tu = dc.CT_DUYET_TRUOC


def thang_mo(ngay):
	"""Tháng lương chưa chốt đầu tiên cho một khoản phát sinh ngày này, giữ khoá dòng kỳ công của tháng đó."""
	from vagabond import luong_ky
	thang = thang_dau(ngay, nowdate())
	while int(luong_ky._ky_khoa_dong(thang).khoa or 0):
		thang = thang_sau(thang)
	return thang


def vao_luong(doc):
	"""Giám đốc đã duyệt: xếp phiếu vào tháng lương. Người gọi lưu phiếu trong cùng giao dịch."""
	dc = _dc()
	doc.thang_luong = thang_mo(doc.ngay_su_kien)
	doc.gd_boi, doc.gd_luc = frappe.session.user, now_datetime()
	doc.trang_thai = dc.TT_VAO_LUONG
	doc.flags.vgb_buoc_ttnb = True


def cua_thang(thang, chi_nv=None, khoa=False):
	"""Các khoản thưởng và hoa hồng KPI cộng vào tháng lương này. khoa: đọc bản mới nhất và giữ dòng (lúc chốt kỳ), vì giao
	dịch chốt có thể đã mở từ trước khi phiếu vừa duyệt được ghi."""
	dc = _dc()
	loc, gt = "", [dc.NV_THUONG, dc.TT_VAO_LUONG, thang]
	if chi_nv is not None:
		loc = " and k.nhan_vien in (%s)" % ", ".join(["%s"] * (len(chi_nv) or 1))
		gt += list(chi_nv) or [""]
	ds = frappe.db.sql("""select p.name as phieu, p.dien_giai as su_kien, p.ngay_su_kien as ngay, k.nhan_vien, k.so_tien as tien,
			k.noi_dung as ho_ten
		from `tabVagabond De Nghi Chi` p join `tabVagabond De Nghi Chi Dong` k on k.parent=p.name and k.parenttype='Vagabond De Nghi Chi'
		where p.loai_nghiep_vu=%s and p.trang_thai=%s and p.thang_luong=%s""" + loc + """
		order by p.ngay_su_kien, p.name, k.idx""" + (" for update" if khoa else ""), tuple(gt), as_dict=True)
	from vagabond import kpi
	ds = list(ds) + kpi.khoan_luong(thang, chi_nv, khoa)
	nv = {e.name: e for e in frappe.get_all("Employee", filters={"name": ["in", sorted({d.nhan_vien for d in ds}) or [""]]},
		fields=["name", "employee_number", "employee_name", "department"], limit_page_length=0)}
	from vagabond.onboard import _ten_bp
	for d in ds:
		e = nv.get(d.nhan_vien) or frappe._dict()
		d.update(ma=e.employee_number or d.nhan_vien, ho_ten=e.employee_name or d.ho_ten or "", ngay=str(d.ngay or "")[:10],
			bo_phan=_ten_bp(e.department) if e.department else "", tien=flt(d.tien))
	return ds


def them_vao_tep(du, ds):
	"""Đưa thưởng vào số liệu tệp tính lương: cột Tiền thưởng của từng người và trang Thưởng.
	ds: kết quả cua_thang; bang_ns.du_lieu phải nhận những người này ở them_nv."""
	from vagabond import bang_ns
	an = bang_ns.an({d["nhan_vien"] for d in ds})
	ds = [d for d in ds if d["nhan_vien"] not in an]
	tong = cong_nguoi(ds)
	for n in du["ns"]["nguoi"]:
		n["thuong"] = tong.get(n["nhan_vien"])
	du["thuong"] = trang(ds)
	return du


def _da_thuong(ngay, ds_nv, tru=None):
	"""{nhân viên: [mã phiếu]} đã có phiếu thưởng khác cho cùng ngày sự kiện."""
	dc = _dc()
	if not ngay or not ds_nv:
		return {}
	ma = frappe.get_all(dc.DT, filters={"loai_nghiep_vu": dc.NV_THUONG, "ngay_su_kien": ngay, "trang_thai": ["not in",
		[dc.TT_HUY, dc.TT_TRA_LAI]], "name": ["!=", tru or ""]}, pluck="name", limit_page_length=0)
	ra = {}
	for d in frappe.get_all("Vagabond De Nghi Chi Dong", filters={"parent": ["in", ma or [""]], "nhan_vien": ["in", list(ds_nv)]},
			fields=["parent", "nhan_vien"], limit_page_length=0):
		ra.setdefault(d.nhan_vien, []).append(d.parent)
	return ra


def nhac(doc):
	"""Các điều nên xem lại trên phiếu thưởng. Chỉ nhắc, không chặn."""
	from vagabond import bang_ns
	dong = {d.nhan_vien: d.noi_dung for d in doc.get("cac_khoan") or [] if d.nhan_vien}
	ra = []
	for nv, ds in sorted(_da_thuong(doc.get("ngay_su_kien"), dong, doc.name).items()):
		ra.append("%s đã có thưởng cùng ngày sự kiện ở %s" % (dong[nv], ", ".join(sorted(set(ds)))))
	for nv in sorted(bang_ns.an(set(dong))):
		ra.append("%s đang chọn không gửi Phòng Nhân sự, nên khoản này không có trong tệp tính lương" % dong[nv])
	from vagabond.ho_so_nhan_su import nv_cua_tk
	if set(nv_cua_tk(doc.nguoi_tao)) & set(dong):
		ra.append("Người lập phiếu có tên trong danh sách thưởng")
	return ra


@frappe.whitelist()
def nguoi_lam(ngay=None):
	"""Nhân viên đang làm, kèm ai có chấm công ngày sự kiện và ai đã có phiếu thưởng ngày đó."""
	dc = _dc()
	if not dc._vai() & vai_lap():
		frappe.throw(CAU_LAP, frappe.PermissionError)
	from vagabond import cham_cong as cc
	from vagabond.onboard import _ten_bp
	d = cc.ngay(ngay)
	if not d:
		frappe.throw("Chọn ngày sự kiện trước.")
	vao = {r.nhan_vien for r in frappe.get_all(cc.DT_LICH, filters={"ngay": d}, fields=["nhan_vien", "vao_luc", "sua_vao"],
		limit_page_length=0) if r.vao_luc or r.sua_vao}
	ds = [e for e in frappe.get_all("Employee", fields=["name", "employee_name", "department", "status"],
		order_by="employee_name asc", limit_page_length=0) if e.status == "Active" or e.name in vao]
	da = _da_thuong(d, [e.name for e in ds])
	return {"ds": [{"nv": e.name, "ten": e.employee_name or e.name, "bo_phan": _ten_bp(e.department) if e.department else "",
		"co_cong": 1 if e.name in vao else 0, "da_thuong": sorted(set(da.get(e.name) or []))} for e in ds]}
