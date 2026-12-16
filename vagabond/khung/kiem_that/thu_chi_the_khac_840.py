"""v866 ca TÍCH HỢP: chứng từ chi cho khoản thẻ tín dụng không thuộc Meta.

Tầng khung chốt định khoản bằng bản giả. Tầng này hỏi điều bản giả không trả lời:
ERPNext có THẬT SỰ nhận Journal Entry máy soạn (Nợ tài khoản chi kế toán chọn / Có
3411, hoàn tiền ghi ngược), ghi sổ ra đúng Nợ, Có, số tiền trên GL Entry; một giao
dịch có ở hai bản sao kê chỉ ra MỘT chứng từ; lập lại cập nhật đúng nháp cũ; đã ghi
sổ thì chặn lập lần hai; đối soát thẻ ghi Đã nối theo chứng từ đó.
Codex #811: mọi nguồn ĐỌC được cách ly về dữ liệu của ca: dòng sao kê thẻ chỉ đọc
hai nguồn giả của ca (_doc_dong_the nguon_trong), không đọc quyết định tháng Meta,
lịch tài khoản đã ghi hay màn Chi phí Meta thật; chứng từ tìm theo khoá băm của
giao dịch giả nên chỉ ra chứng từ của ca. Dòng sao kê thật giữ nguyên trạng thái.
Mọi thứ lùi về điểm lưu, xem nen.py. Không chạm hoá đơn điện tử, không sửa dữ liệu cũ.
"""

from datetime import timedelta
from unittest.mock import patch

import frappe
from frappe.utils import flt, getdate, nowdate

from vagabond import chi_phi_meta as M
from vagabond import chi_the_khac as CK
from vagabond import doi_soat_vendor as V
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.he_so_252 import _luu
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_chi_phi_674 import _nguon, _so_cai, _tk


def _dong(ct, nguon, ngd, nbt, dv, tien, loai="phat_sinh", n=1):
	d = frappe.get_doc(dict(doctype="Vagabond Doi Soat Dong", nguon=nguon, company=ct, nhom="Thẻ tín dụng", vendor="Shinhan",
		khoa="KT840-" + frappe.generate_hash(length=12), ma_su_kien="0000:%s:%s:%s:%d:%d" % (ngd, nbt, dv, tien, n),
		ngay=nbt, loai=loai, ma_don=dv, mo_ta=dv, thuc_nhan=tien, trang_thai_khop="Chưa nối"))
	return _luu(d).name


def _anh_dong_that(cua_ca):
	return {r.name: (r.trang_thai_khop, r.ghi_chu_khop or "", str(r.modified)) for r in frappe.get_all(
		"Vagabond Doi Soat Dong", filters={"nhom": "Thẻ tín dụng"}, fields=["name", "trang_thai_khop", "ghi_chu_khop", "modified"],
		limit_page_length=0) if r.name not in cua_ca}


def _loi(nhan, ham, chua):
	try:
		ham()
		dung("%s phải bị chặn" % nhan, False)
	except Exception as e:
		dung("%s: %s" % (nhan, nen.cau_loi(e)), chua in nen.cau_loi(e))


@ca("v866 thật: chi thẻ không thuộc Meta có ở hai bản sao kê ra MỘT chứng từ Nợ tài khoản chọn / Có 3411; lập lại cập nhật nháp cũ; ghi sổ đúng sổ cái; hoàn tiền ghi ngược; đã ghi sổ thì chặn; dòng thật không đổi")
def _chi_the():
	ct = nen.cong_ty()
	tkcp = _tk(ct, "6427", "Expense", "KT840 Chi phí dịch vụ mua ngoài quản lý")
	tkcp2 = _tk(ct, "6428", "Expense", "KT840 Chi phí bằng tiền khác")
	_tk(ct, "6417", "Expense", "KT840 Chi phí dịch vụ mua ngoài bán hàng")
	tkthe = _tk(ct, "3411", "Liability", "KT840 Các khoản đi vay")
	ngd = getdate(nowdate()) - timedelta(days=3)
	nbt = str(ngd + timedelta(days=1))
	ngd = str(ngd)
	that_truoc = _anh_dong_that(set())
	pdf = _nguon(ct, "the_shinhan", ngd, nbt)
	bang = _nguon(ct, "the_shinhan_bang", ngd, nbt)
	a = _dong(ct, pdf, ngd, nbt, "FRAPPE CLOUD KT840", 1343742)
	b = _dong(ct, bang, ngd, nbt, "FRAPPE CLOUD KT840", 1343742)
	h = _dong(ct, pdf, ngd, nbt, "GRAB*REFUND KT840", -50000, loai="hoan")
	cua_ca = {a, b, h}
	doc_goc = M._doc_dong_the
	with patch.object(M, "_doc_dong_the", lambda cty, nguon_trong=None: doc_goc(cty, nguon_trong=(pdf, bang))), \
			patch.object(CK, "quyet_dinh_thang", lambda cty, cac_ky: {}), patch.object(CK, "_lich_tk", lambda cty: []), \
			patch.object(M, "dong_the_theo_meta", lambda cty, cac_ky: {}):
		_trong_ca(ct, a, b, h, pdf, tkcp, tkcp2, tkthe, ngd)
	la("dòng sao kê thẻ thật không đổi", _anh_dong_that(cua_ca), that_truoc)


def _trong_ca(ct, a, b, h, pdf, tkcp, tkcp2, tkthe, ngd):
	s = khong_nem("soạn sẵn", lambda: CK.soan_chi_the(a)) or {}
	la("bản soạn: tiền, chiều, chưa có chứng từ", (s.get("tien"), s.get("chieu"), s.get("je")), (1343742, "chi", ""))
	kq = khong_nem("lập nháp", lambda: CK.lap_chi_the(a, tkcp2, 0))
	if not kq:
		return
	je = frappe.get_doc("Journal Entry", kq["journal_entry"])
	la("nháp chưa ghi sổ", je.docstatus, 0)
	la("ngày chứng từ là ngày giao dịch", str(je.posting_date), ngd)
	la("nháp: Nợ chi phí / Có thẻ", sorted((r.account, flt(r.debit_in_account_currency), flt(r.credit_in_account_currency)) for r in je.accounts),
		sorted([(tkcp2, 1343742.0, 0.0), (tkthe, 0.0, 1343742.0)]))
	# Bấm từ dòng của bản sao kê kia (cùng giao dịch) và đổi tài khoản: cập nhật đúng nháp cũ.
	kq2 = khong_nem("lập lại từ bản kia, đổi tài khoản", lambda: CK.lap_chi_the(b, tkcp, 0))
	la("cùng một chứng từ", (kq2 or {}).get("journal_entry"), je.name)
	la("chỉ một chứng từ cho giao dịch", frappe.db.count("Journal Entry", {"vgb_tu_lap": je.vgb_tu_lap, "docstatus": ["<", 2]}), 1)
	la("nháp đổi tài khoản", sorted(r.account for r in frappe.get_doc("Journal Entry", je.name).accounts), sorted([tkcp, tkthe]))
	_loi("chọn chính tài khoản thẻ", lambda: CK.lap_chi_the(a, tkthe, 0), "trùng tài khoản thẻ")
	khong_nem("ghi sổ nháp", lambda: CK.ghi_so_chi_the(a))
	la("sổ cái chi", _so_cai(je.name), sorted([(tkcp, 1343742.0, 0.0), (tkthe, 0.0, 1343742.0)]))
	la("hai dòng bằng chứng Đã nối", sorted(frappe.db.get_value("Vagabond Doi Soat Dong", x, "trang_thai_khop") for x in (a, b)),
		["Đã nối", "Đã nối"])
	_loi("lập lần hai sau khi ghi sổ", lambda: CK.lap_chi_the(b, tkcp, 1), "đã có chứng từ chi")

	kh = khong_nem("hoàn tiền ghi sổ ngay", lambda: CK.lap_chi_the(h, tkcp, 1))
	if kh:
		la("sổ cái hoàn: Nợ thẻ / Có chi phí", _so_cai(kh["journal_entry"]), sorted([(tkthe, 50000.0, 0.0), (tkcp, 0.0, 50000.0)]))

	# Đối chiếu lại nguồn (lượt mỗi giờ): đọc chứng từ theo khoá giao dịch, giữ Đã nối.
	frappe.db.set_value("Vagabond Doi Soat Dong", a, "trang_thai_khop", "Chưa nối", update_modified=False)
	dong = frappe.get_all("Vagabond Doi Soat Dong", filters={"nguon": pdf},
		fields=["name", "loai", "ma_su_kien", "mo_ta", "trang_thai_khop", "ghi_chu_khop"])
	khong_nem("nối lại dòng thẻ", lambda: V._noi_the(frappe.get_doc("Vagabond Doi Soat Nguon", pdf), dong))
	la("nối lại theo chứng từ đã ghi sổ", frappe.db.get_value("Vagabond Doi Soat Dong", a, ["trang_thai_khop", "ghi_chu_khop"]),
		("Đã nối", "Chứng từ chi %s." % je.name))
