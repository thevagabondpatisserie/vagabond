"""v1287 ca TÍCH HỢP: khách sỉ tách khỏi điểm, hạng; mã KS; đổi mã SI sang KS giữ nguyên chứng từ và sổ cái.

Khách, món, hoá đơn đều GIẢ của ca, lùi về điểm lưu. Không chạy xet_lai(ap=1) vì hàm đó đụng khách thật trên site.
"""
import frappe
from frappe.utils import add_days, flt, getdate, today

from vagabond import banh_si as bs
from vagabond import diem_otp, gia_si_don, khach_hang, khuyen_mai, ma_khach, thanh_vien
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, cai_dat_rieng_cho_tep, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_cua_thue_243 import _nen
from vagabond.khung.kiem_that.thu_goi_mon_ban_638 import _tra


def _khach(ten, nhom):
	c = frappe.get_doc({"doctype": "Customer", "customer_name": ten, "customer_group": nhom, "customer_type": "Individual"})
	c.insert(ignore_permissions=True)
	_DA_TAO.append(("Customer", c.name))
	return c.name


def _hang():
	h = frappe.get_doc({"doctype": "Vagabond Hang Khach", "ten_hang": "KT1287" + frappe.generate_hash(length=6).upper(), "loai": "Gan tay",
		"bat": 1, "tich_diem": 5, "giam_gia": 10, "thu_tu": 99})
	h.insert(ignore_permissions=True)
	_DA_TAO.append((h.doctype, h.name))
	return h.name


def _hd(kh, cty, ma):
	si = frappe.get_doc({"doctype": "Sales Invoice", "company": cty, "customer": kh, "posting_date": today(), "set_posting_time": 1, "due_date": today(),
		"update_stock": 0, "currency": "VND", "conversion_rate": 1, "items": [{"item_code": ma, "qty": 2, "rate": 500000}]})
	si.flags.ignore_permissions = True
	si.insert()
	_DA_TAO.append(("Sales Invoice", si.name))
	si.submit()
	return si


def _diem(kh):
	return flt(frappe.db.sql("select sum(diem) from `tabVagabond So Diem` where khach = %s", (kh,))[0][0])


def _so_cai(hd):
	return sorted((r.account, r.party or "", flt(r.debit), flt(r.credit)) for r in frappe.get_all("GL Entry",
		filters={"voucher_no": hd, "is_cancelled": 0}, fields=["account", "party", "debit", "credit"], limit_page_length=0))


@ca("v1287 ghi sổ hai hoá đơn như nhau: khách lẻ được cộng điểm, khách sỉ cùng hạng thì không; điểm cũ của khách sỉ giữ nguyên và không dùng được")
def _tach():
	cty, _tk, _mau = _nen()
	bs.dam_bao()
	le_nhom = frappe.db.get_value("Customer Group", {"is_group": 0, "name": ["like", "%lẻ%"]}, "name")
	if not le_nhom:
		g = frappe.get_doc({"doctype": "Customer Group", "customer_group_name": "KT1287 khách lẻ", "is_group": 0,
			"parent_customer_group": frappe.db.get_value("Customer Group", {"is_group": 1}, "name")}).insert(ignore_permissions=True)
		_DA_TAO.append((g.doctype, g.name))
		le_nhom = g.name
	si, le = _khach("Quán Mẫu KT1287", bs.NHOM_KHACH), _khach("Khách Mẫu KT1287", le_nhom)
	la("mã theo nhóm", (si[:2], le[:2], len(si)), ("KS", "KL", 8))
	la("ai là khách sỉ", (gia_si_don.khach_si(si), gia_si_don.khach_si(le)), (True, False))
	hang, ma = _hang(), _tra(500000)
	for k in (si, le):
		frappe.db.set_value("Customer", k, "vgb_hang", hang)  # hạng máy đã xếp từ trước bản này
	khach_hang._ghi_so_diem(si, 700, "So du dau ky", ghi_chu="Ca kiểm v1287")
	for k in (si, le):
		khong_nem("ghi sổ hoá đơn của %s" % k, lambda k=k: _hd(k, cty, ma))
	la("điểm cũ của khách sỉ giữ nguyên", _diem(si), 700.0)
	dung("khách lẻ được cộng", _diem(le) > 0)
	tt = diem_otp.tinh_trang_quay(si, 1000000)
	la("khách sỉ không dùng được điểm", (tt["dung_duoc"], tt["vi_sao"]), (0, gia_si_don.LY_SI))
	la("thẻ trên đơn không hiện", khach_hang.the_tren_don(si, 1000000), {"co": 0})


@ca("v1287 mã Ví quà đã cấp từ trước: khách sỉ dán mã ở quầy không được giảm, ví không bày; khuyến mãi chung một mã cùng mức vẫn giảm; khách lẻ dùng được cả hai")
def _ma_cu():
	_nen()
	bs.dam_bao()
	le_nhom = frappe.db.get_value("Customer Group", {"is_group": 0, "name": ["!=", bs.NHOM_KHACH]}, "name")
	si, le, ma_mon = _khach("Quán Mẫu mã cũ KT1287", bs.NHOM_KHACH), _khach("Khách Mẫu mã cũ KT1287", le_nhom), _tra(500000)
	gio = [{"item_code": ma_mon, "qty": 1, "rate": 500000}]
	for vi, mong_si in ((1, 0), (0, 50000)):
		ct = frappe.get_doc({"doctype": "Vagabond CTKM", "ten": "Kiểm 1287 ví %d" % vi, "cach_thuc": "Giam tong hoa don", "kieu_giam": "Phan tram", "gia_tri": 10,
			"pham_vi": "Ca hoa don", "doi_tuong": "Moi khach", "cach_ma": "Ma dung mot lan", "bat": 1, "vi_phat": vi}).insert(ignore_permissions=True)
		_DA_TAO.append((ct.doctype, ct.name))
		for k, mong in ((si, mong_si), (le, 50000)):
			v = frappe.get_doc({"doctype": "Vagabond Voucher", "ma": "KT1287" + frappe.generate_hash(length=8).upper(), "ctkm": ct.name, "ten_ctkm": ct.ten,
				"trang_thai": "Chua dung", "han_dung": add_days(today(), 30), "danh_cho": k, "chi_nguoi_nhan": vi}).insert(ignore_permissions=True)
			_DA_TAO.append((v.doctype, v.name))
			r = khuyen_mai.tinh(gio, ma=v.ma, khach=k)
			la("giảm khi ví %d, khách %s" % (vi, k[:2]), sum(flt(x.get("giam")) for x in r["ap"] if x.get("loai") == "ctkm"), float(mong))
			la("bày trong ví %d, khách %s" % (vi, k[:2]), v.ma in [x["ma"] for x in thanh_vien._vi(k, getdate())], bool(mong))
			if not vi:
				continue
			# Marketing tắt "Phát vào Ví quà": chương trình mất dấu, dấu trên mã vẫn giữ. Mã đền bù cùng chương trình thì quán dùng được.
			db = frappe.get_doc({"doctype": "Vagabond Voucher", "ma": "KT1287" + frappe.generate_hash(length=8).upper(), "ctkm": ct.name, "ten_ctkm": ct.ten,
				"trang_thai": "Chua dung", "han_dung": add_days(today(), 30), "danh_cho": k, "chi_nguoi_nhan": 1, "gui_cho": khuyen_mai.DAU_DEN_BU + "Nhẹ"}).insert(ignore_permissions=True)
			_DA_TAO.append((db.doctype, db.name))
			frappe.db.set_value(ct.doctype, ct.name, "vi_phat", 0)
			for m, so in ((v.ma, mong), (db.ma, 50000)):
				r = khuyen_mai.tinh(gio, ma=m, khach=k)
				la("sau khi tắt phát, khách %s" % k[:2], sum(flt(x.get("giam")) for x in r["ap"] if x.get("loai") == "ctkm"), float(so))
				la("ví sau khi tắt phát, khách %s" % k[:2], m in [x["ma"] for x in thanh_vien._vi(k, getdate())], bool(so))
			frappe.db.set_value(ct.doctype, ct.name, "vi_phat", 1)


@ca("v1287 đổi mã SI sang KS cho quán đã có hoá đơn ghi sổ: hoá đơn, sổ cái, công nợ trỏ mã mới, số tiền và tài khoản y nguyên; khách kế tiếp không trùng số")
def _doi_ma():
	cty, _tk, _mau = _nen()
	bs.dam_bao()
	moi = _khach("Quán Mẫu đổi mã KT1287", bs.NHOM_KHACH)
	cu = "SI9" + moi[3:]
	if frappe.db.exists("Customer", cu):
		return
	frappe.rename_doc("Customer", moi, cu, force=True, show_alert=False)
	_DA_TAO.append(("Customer", cu))
	hd = khong_nem("ghi sổ", lambda: _hd(cu, cty, _tra(500000)))
	if not hd:
		return
	truoc, no = _so_cai(hd.name), flt(hd.outstanding_amount)
	dung("có dòng phải thu đứng tên quán", any(r[1] == cu for r in truoc))
	# Frappe nhớ "bảng nào trỏ tới Customer" theo lượt gọi và trong redis 12 giờ. Bench trống chưa có sổ cái của khách nào lúc đổi mã lần đầu,
	# nên phải đọc lại. Site thật mỗi lượt đổi mã là một lượt gọi riêng và sổ cái đã có khách từ lâu.
	frappe.local.dynamic_link_map = None
	frappe.cache.delete_keys("dynamic_link_map::")
	khong_nem("đổi mã", lambda: frappe.rename_doc("Customer", cu, moi, force=True, show_alert=False))
	_DA_TAO.append(("Customer", moi))
	x = frappe.db.get_value("Sales Invoice", hd.name, ["customer", "outstanding_amount", "docstatus"], as_dict=True)
	la("hoá đơn", (x.customer, flt(x.outstanding_amount), x.docstatus), (moi, no, 1))
	la("sổ cái chỉ đổi mã khách", _so_cai(hd.name), sorted((a, moi if p == cu else p, d, c) for a, p, d, c in truoc))
	la("sổ thanh toán", frappe.get_all("Payment Ledger Entry", filters={"voucher_no": hd.name, "delinked": 0}, pluck="party"), [moi])
	# Bộ đếm lùi về trước số vừa đổi: mã kế tiếp phải nhảy qua, không trùng.
	frappe.db.sql("update `tabSeries` set current = %s where name = 'KS'", (int(moi[2:]) - 1,))
	dung("mã kế tiếp không trùng", ma_khach.ma_moi(bs.NHOM_KHACH) != moi)


# _nen() của ca thuế ghi hai ô Accounts Settings: chạy trên Cài đặt riêng, Cài đặt thật không bị chạm.
cai_dat_rieng_cho_tep(__name__, "Accounts Settings")
