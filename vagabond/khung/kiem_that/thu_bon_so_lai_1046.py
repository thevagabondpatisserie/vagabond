"""v1046 bench: Bốn số lãi đọc hoá đơn bán, công thức, hoá đơn lương và sổ cái THẬT trong điểm lưu.

Tầng khung đã kiểm phép tính. Tầng này hỏi điều bản giả không trả lời được: câu đọc dòng bán có đúng
cột và đúng tiền trước thuế trên sổ cái 511 không, công thức thật có ra đúng giá vốn không, lương trả
qua đơn vị thuê ngoài có vào đúng tháng mà không đếm hai lần không, nợ thấu chi theo sổ cái có đúng
chiều Nợ/Có khi Kế toán chuyển phần âm sang 3411 không.

Dữ liệu giả, riêng của ca. Câu đọc cả sổ thì so phần TĂNG THÊM hoặc chỉ đọc hoá đơn của ca."""
import frappe
from frappe.utils import add_days, flt, getdate, today

from vagabond import bon_so_lai as B
from vagabond import bon_so_lai_thuan as T
from vagabond import grab_lai, grab_lai_thuan
from vagabond import hang_tang
from vagabond import tai_chinh as tc
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, cong_ty, khong_nem, la
from vagabond.khung.kiem_that.thu_hach_toan_kho_542 import _hoa_don, _nen, _sach
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _mon_dich_vu
from vagabond.khung.kiem_that.thu_ma_cap_so import _mon_thu
from vagabond.khung.kiem_that.thu_tai_chinh_626 import _but_toan, _tk


def _bom(ma, nl, gia_nl, sl):
	"""Công thức thật một cái `ma` dùng `sl` đơn vị `nl`, giá nguyên liệu khai trên mặt hàng."""
	frappe.db.set_value("Item", nl, "valuation_rate", gia_nl, update_modified=False)
	b = frappe.get_doc({"doctype": "BOM", "item": ma, "company": cong_ty(), "quantity": 1, "is_active": 1, "is_default": 1,
		"rm_cost_as_per": "Valuation Rate", "items": [{"item_code": nl, "qty": sl,
			"uom": frappe.db.get_value("Item", nl, "stock_uom"), "rate": gia_nl}]})
	b.insert(ignore_permissions=True)
	nen._DA_TAO.append(("BOM", b.name))
	b.submit()
	return b.name


@ca("v1046 lãi theo món: dòng bán đọc tiền trước thuế khớp Có 511 trên sổ cái, giá vốn đọc công thức thật; tạm tính, huỷ, hàng tặng không tính")
@_sach
def _mon():
	ct, *_ = _nen("KT1046-")
	tag = nen.chu_thu(6).upper()
	banh, nl = _mon_thu("KT1046B" + tag), _mon_thu("KT1046N" + tag)
	if not khong_nem("dựng công thức", lambda: _bom(banh, nl, 2000, 15)):
		return
	hd = _hoa_don(ct, banh, 2)
	if not khong_nem("ghi sổ hoá đơn bán", lambda: hd.submit() or True):
		return
	tu = den = getdate(hd.posting_date)
	dong = B.dong_ban(tu, den, chi_hd=[hd.name])
	la("một dòng, đúng mã, đúng số lượng", [(d.ma, flt(d.sl)) for d in dong], [(banh, 2.0)])
	co_511 = flt(frappe.db.sql("""select sum(g.credit-g.debit) from `tabGL Entry` g join `tabAccount` a on a.name=g.account
		where g.voucher_no=%s and g.is_cancelled=0 and a.root_type='Income'""", hd.name)[0][0])
	la("tiền dòng bán khớp doanh thu trên sổ cái", (round(flt(dong[0].tien)), round(co_511)), (200000, 200000))
	gia = B.gia_von()
	la("giá vốn công thức thật: 15 x 2.000", gia.get(banh), 30000.0)
	la("lãi 70%, phủ 100%", (round(T.cong(dong, gia)["lai"], 4), T.cong(dong, gia)["do_phu"]), (70.0, 100.0))
	for o, v in (("vgb_tam_tinh", 1), ("vgb_huy", 1), ("vgb_pt_thanh_toan", hang_tang.PT_TANG)):
		cu = frappe.db.get_value("Sales Invoice", hd.name, o)
		frappe.db.set_value("Sales Invoice", hd.name, o, v, update_modified=False)
		la("bỏ tờ có %s" % o, len(B.dong_ban(tu, den, chi_hd=[hd.name])), 0)
		frappe.db.set_value("Sales Invoice", hd.name, o, cu, update_modified=False)
	la("trả lại như cũ thì đọc được", len(B.dong_ban(tu, den, chi_hd=[hd.name])), 1)
	la("ngoài khoảng ngày thì không", len(B.dong_ban(add_days(tu, 1), add_days(tu, 5), chi_hd=[hd.name])), 0)
	# Phí sàn trên doctype thật: đưa tờ của ca về một ngày xa để không dính số khác trên site.
	frappe.db.set_value("Sales Invoice", hd.name, {"custom_nguon": "GrabFood", "posting_date": "2001-03-01"}, update_modified=False)
	bc = frappe.get_doc({"doctype": grab_lai.DT, "ngay": "2001-03-01", "kenh": "GrabFood", "merchant": "5-KT1046" + tag, "khoa": "KT1046-" + tag,
		"trang_thai": grab_lai_thuan.TT_CHUA, "doanh_thu": 226000, "giam_gia": 10000, "phi_san": 43200, "qc_cp": 5000, "qc_cp_thue": 400})
	bc.flags.vgb_grab_lai = True  # bảng chỉ nhận số do máy ghi, như grab_lai.quet
	bc.insert(ignore_permissions=True)
	nen._DA_TAO.append((bc.doctype, bc.name))
	doc = lambda: {k: round(v, 4) for k, v in (B.phi_san("2001-03-01", "2001-03-28").get("GrabFood") or {}).items()}
	la("phí, quảng cáo, thuế, độ phủ", doc(), {"phi": 43200.0, "qc": 5400.0, "khach_tra": 216000.0, "he_so_thue": 1.08, "do_phu": 100.0})
	frappe.db.set_value(grab_lai.DT, bc.name, "ngay", "2001-03-02", update_modified=False)
	la("báo cáo của ngày khác không che được ngày có hoá đơn", doc()["do_phu"], 0.0)
	frappe.db.set_value(grab_lai.DT, bc.name, "trang_thai", grab_lai_thuan.TT_THIEU, update_modified=False)
	la("ngày Thiếu báo cáo không tính", doc(), {})


@ca("v1046 lương thuê ngoài: hoá đơn ghi sổ tháng này cho tháng trước vào đúng tháng trước, đúng tiền trước thuế trên Nợ chi phí; dòng đã vào 6421 không đếm hai lần")
def _luong():
	cty = cong_ty()
	hom = getdate(today())
	nay = "%04d-%02d" % (hom.year, hom.month)
	truoc = tc.thang_truoc(nay)
	mua_ngoai, luong_tt = _tk(cty, "6427", "Expense"), _tk(cty, "6421", "Expense")
	ncc = frappe.get_doc({"doctype": "Supplier", "supplier_name": "Adecco ca kiem " + frappe.generate_hash(length=8),
		"supplier_group": frappe.db.get_value("Supplier Group", {"is_group": 0}, "name")})
	ncc.insert(ignore_permissions=True)
	nen._DA_TAO.append((ncc.doctype, ncc.name))
	k0, n0 = tc.ky_lai_lo(truoc, hom), tc.ky_lai_lo(nay, hom)
	hd = frappe.new_doc("Purchase Invoice")
	hd.update({"company": cty, "supplier": ncc.name, "posting_date": today(), "set_posting_time": 1,
		"bill_no": "KT1046-" + frappe.generate_hash(length=6), "bill_date": today()})
	mo_ta = "Phí dịch vụ nhân sự T%s/%s" % (truoc[5:7], truoc[:4])
	mon = _mon_dich_vu()
	hd.append("items", {"item_code": mon, "qty": 1, "rate": 700000, "expense_account": mua_ngoai, "description": mo_ta})
	hd.append("items", {"item_code": mon, "qty": 1, "rate": 50000, "expense_account": luong_tt, "description": mo_ta})
	hd.flags.ignore_permissions = True

	def ghi():
		hd.insert(ignore_permissions=True)
		nen._DA_TAO.append((hd.doctype, hd.name))
		hd.submit()
		return True
	if not khong_nem("ghi sổ hoá đơn lương", ghi):
		return
	no = {r[0]: flt(r[1]) for r in frappe.db.sql("select account, sum(debit-credit) from `tabGL Entry` where voucher_no=%s and is_cancelled=0 group by account", hd.name)}
	la("sổ cái: Nợ đúng hai tài khoản chi phí", (no.get(mua_ngoai), no.get(luong_tt)), (700000.0, 50000.0))
	la("tháng trước nhận phần dịch vụ mua ngoài", tc._luong_ncc(truoc, chi_hd=[hd.name]), 700000.0)
	la("tháng này không nhận", tc._luong_ncc(nay, chi_hd=[hd.name]), 0)
	k1, n1 = tc.ky_lai_lo(truoc, hom), tc.ky_lai_lo(nay, hom)
	la("chi phí nhân viên tháng trước tăng đúng", round(k1["nhan_vien"] - k0["nhan_vien"], 2), 700000.0)
	la("tháng này chỉ tăng phần sổ cái 6421", round(n1["nhan_vien"] - n0["nhan_vien"], 2), 50000.0)
	la("lãi ròng tháng trước không đổi", round(k1["lai_rong"] - k0["lai_rong"], 2), 0.0)
	hd.reload()
	hd.flags.ignore_permissions = True
	if khong_nem("huỷ hoá đơn lương", lambda: hd.cancel() or True):
		la("huỷ thì hết", tc._luong_ncc(truoc, chi_hd=[hd.name]), 0)


@ca("v1046 nợ thấu chi theo sổ cái: chi từ 11213 thành nợ, chuyển phần âm sang 3411 vẫn là nợ và không đếm thêm khoản chi, trả bằng tài khoản chính thì giảm; vay khác trên 3411 không dính")
def _thau_chi():
	cty = cong_ty()
	hom = getdate(today())
	tc_, vay = _tk(cty, "11213", "Asset", "Bank"), _tk(cty, "3411", "Liability")
	# "_tk" nối số ngẫu nhiên vào đầu số: ghi đủ 11211, kẻo "1121" + "3..." thành tài khoản thấu chi.
	chinh, cp = _tk(cty, "11211", "Asset", "Bank"), _tk(cty, "6427", "Expense")
	doc = lambda: (B.no_rong_thau_chi(), B.chi_thau_chi_ngoai_sao_ke(hom, hom, []))
	dau = doc()[0]
	for nhan, no, co, tien, d_no, d_chi in (
			("chi nhà cung cấp từ thấu chi", cp, tc_, 5000000, 5000000.0, 5000000.0),
			("cuối kỳ chuyển phần âm sang 3411", tc_, vay, 3000000, 0.0, 0.0),
			("đầu kỳ chuyển ngược về 11213", vay, tc_, 3000000, 0.0, 0.0),
			("trả nợ từ tài khoản chính", tc_, chinh, 2000000, -2000000.0, 0.0),
			("nộp dư vào tài khoản thấu chi", tc_, chinh, 9000000, -9000000.0, 0.0),
			("vay khác giải ngân vào tài khoản chính", chinh, vay, 7000000, 0.0, 0.0)):
		a = doc()
		if not _but_toan(cty, no, co, tien, nhan):
			return
		b = doc()
		la(nhan + ": nợ, chi đổi", (round(b[0] - a[0], 2), round(b[1] - a[1], 2)), (d_no, d_chi))
	la("trả hết 5 triệu nợ và nộp dư 6 triệu: số ra là tiền còn, không bị chặn ở 0", round(doc()[0] - dau, 2), -6000000.0)


# Cách ly Cài đặt (#793, Codex #1014): mọi ca của tệp đọc, ghi hai Cài đặt giả, bản thật không bị chạm.
nen.cai_dat_rieng_cho_tep(__name__, "Vagabond Settings", "Stock Settings")


@ca("v1062 lưu bền trên bảng thật: xoá sạch bộ nhớ đệm vẫn đọc được, ghi lại thì đè bản cũ, số tiền không lọt vào defaults của phiên đăng nhập")
def _luu_ben():
	# Khoá và chủ riêng của ca: không đụng kết quả thật đang lưu trên site.
	khoa = "kt1062_" + frappe.generate_hash(length=8)
	goc = (B.KHOA, B.NOI_LUU, B.tinh)
	B.KHOA, B.NOI_LUU = khoa, "__" + khoa
	try:
		la("chưa có số", B._doc(), None)
		for ghi in ("Lãi 12,3% đợt một", "Lãi 45,6% " + "chữ dài " * 700):
			B.tinh = lambda g=ghi: [{"ma": "mon", "ghi": g}]
			B.tinh_va_luu()
			frappe.clear_cache()
			la("đọc lại sau khi xoá đệm", B._doc()["ds"][0]["ghi"], ghi)
		la("còn đúng một dòng", frappe.db.count("DefaultValue", {"parent": B.NOI_LUU}), 1)
		la("không nằm trong defaults của phiên", khoa in frappe.defaults.get_defaults(), False)
	finally:
		frappe.db.delete("DefaultValue", {"parent": "__" + khoa})
		B.KHOA, B.NOI_LUU, B.tinh = goc
