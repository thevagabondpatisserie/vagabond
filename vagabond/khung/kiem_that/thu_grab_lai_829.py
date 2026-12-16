"""v829 bench (#760 M06a): lãi GrabFood theo ngày trên ERPNext thật trong điểm lưu.

Tầng khung đã kiểm phép thuần. Tầng này hỏi điều bản giả không trả lời được: giá vốn đọc
từ Stock Ledger Entry thật của hoá đơn đã trừ kho và của phiếu trừ bù, thuế đầu ra của
hoá đơn thật, doctype Vagabond Grab Lai Ngay thật (khoá duy nhất), dòng đã bị bản sửa
thay và nguồn bị từ chối không được tính, ngày thiếu báo cáo, lượt sau không ghi lại.

Dữ liệu giả, riêng của ca: mã cửa hàng Grab bịa, kho, món, hoá đơn, nguồn và dòng đối
soát do ca tạo. Lượt tính chỉ nhận danh sách nguồn của ca (gh), màn chỉ đọc số của ca.
"""

from unittest.mock import patch

import frappe
from frappe.utils import add_days, getdate, today

from vagabond import grab_lai as G
from vagabond import grab_lai_thuan as T
from vagabond import tru_kho_bu as tb
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_hach_toan_kho_542 import _hoa_don, _luu, _nen, _tat
from vagabond.khung.kiem_that.thu_ma_cap_so import _mon_thu
from vagabond.khung.kiem_that.thu_tru_kho_bu_550 import _nhap


CAU_HINH = ("Stock Settings", "Vagabond Settings")
SO_TK = ("621", "154", "632")


def _anh_cau_hinh():
	"""Ảnh cấu hình thật mà nền kho (_nen) có thể đổi: Singles của hai Cài đặt và loại tài khoản 621/154/632."""
	sg = frappe.db.sql("select doctype, field, value from `tabSingles` where doctype in %s order by doctype, field", (CAU_HINH,))
	tk = frappe.db.sql("select name, account_type, disabled from `tabAccount` where account_number in %s order by name", (SO_TK,))
	return [tuple(r) for r in sg], [tuple(r) for r in tk]


def _tra_cau_hinh(anh):
	sg, tk = anh
	frappe.db.sql("delete from `tabSingles` where doctype in %s", (CAU_HINH,))
	for r in sg:
		frappe.db.sql("insert into `tabSingles` (doctype, field, value) values (%s, %s, %s)", r)
	for ten, loai, tat in tk:
		frappe.db.sql("update `tabAccount` set account_type=%s, disabled=%s where name=%s", (loai, tat, ten))
	for dt in CAU_HINH:
		frappe.clear_document_cache(dt)
		frappe.clear_cache(doctype=dt)


def _giu(ham):
	"""Ca dùng nền kho của v542 (đổi Cài đặt kho, ngày bật hạch toán, cấu hình điểm bán) phải trả
	nguyên cấu hình thật sau ca và chứng minh đã trả: Codex #792 P1."""
	import functools

	@functools.wraps(ham)
	def boc():
		anh = _anh_cau_hinh()
		try:
			return ham()
		finally:
			_tat()
			_tra_cau_hinh(anh)
			sg, tk = _anh_cau_hinh()
			cu = {r[0] for r in anh[1]}
			# Tài khoản ca tự tạo (chưa có trên site) là dữ liệu của ca, lùi theo điểm lưu.
			la("cấu hình thật trả nguyên sau ca", (sg, [r for r in tk if r[0] in cu]), anh)
	return boc


def _mc():
	return "5-KIEM829" + frappe.generate_hash(length=8).upper()


def _nguon(ct, mc, ngay, duong_vao="Từ thư"):
	return _luu(frappe.get_doc(dict(doctype="Vagabond Doi Soat Nguon", company=ct, nhom="Tiền bán", vendor="GrabFood",
		mau=G.MAU, tai_khoan="GRABFOOD:" + mc, tu_ngay=ngay, den_ngay=ngay, trang_thai="Đã nhận", kenh_nhan="Hộp thư đối soát",
		duong_vao=duong_vao))).name


def _dong(ct, n, mc, ngay, loai, si=None, **k):
	d = dict(doctype="Vagabond Doi Soat Dong", nguon=n, company=ct, nhom="Tiền bán", vendor="GrabFood",
		tai_khoan="GRABFOOD:" + mc, khoa="KT829-" + frappe.generate_hash(length=12), ngay=ngay, loai=loai, merchant=mc,
		diem_ban="TCV", ma_don="GF-" + frappe.generate_hash(length=4).upper(), sales_invoice=si,
		trang_thai_khop="Đã nối" if si else "Chưa nối")
	d.update(k)
	return _luu(frappe.get_doc(d))


def _so(mc):
	return {getdate(r.ngay): r for r in frappe.get_all(G.DT, filters={"merchant": mc}, fields=["*"])}


@ca("829 giá vốn thật: hoá đơn trừ kho đủ và trừ bù đọc từ sổ kho; trừ thiếu thì Chưa đủ, hàng về thì tự Đủ; lượt sau không ghi lại")
@_giu
def _gia_von():
	ct, kho, *_ = _nen("KT829-")
	a = _mon_thu("KT829-A-" + frappe.generate_hash(length=8))
	b = _mon_thu("KT829-B-" + frappe.generate_hash(length=8))
	_nhap(ct, kho, a, 10)
	hd1 = _hoa_don(ct, a, 2)
	hd1.submit()
	hd2 = _hoa_don(ct, a, 1, dong=[(a, 1), (b, 1)])
	with patch.object(frappe, "enqueue", lambda *x, **y: None):
		hd2.submit()
	hd1.reload()
	hd2.reload()
	la("tờ 1 tự trừ kho, tờ 2 thiếu một món", (hd1.update_stock, hd2.vgb_tru_bu), (1, "Một phần"))
	mc, ngay = _mc(), add_days(today(), -2)
	n = _nguon(ct, mc, ngay)
	_dong(ct, n, mc, ngay, "ban", hd1.name, tien_hang=216000, giam_gia=0, phi=43200, thuc_nhan=172800)
	_dong(ct, n, mc, ngay, "ban", hd2.name, tien_hang=216000, giam_gia=0, phi=43200, thuc_nhan=172800)
	_dong(ct, n, mc, ngay, "phi_ky", phi=54000, thue=4000, thuc_nhan=-54000, ma_don="",
		mo_ta="Quảng cáo: Tự động tìm từ khoá - " + str(getdate(ngay)))
	gh = {"nguon": [n]}
	ngoai = frappe.db.sql("select count(*), ifnull(max(modified), '') from `tab%s` where merchant!=%%s" % G.DT, mc)[0]
	G.quet(gh)
	r = _so(mc)[getdate(ngay)]
	la("tờ trừ thiếu: Chưa đủ dữ liệu, chỉ tính đơn đủ căn cứ", (r.trang_thai, r.so_don, r.so_don_du), (T.TT_CHUA, 2, 1))
	sle = -sum(x.stock_value_difference for x in frappe.get_all("Stock Ledger Entry", filters={"voucher_type": "Sales Invoice",
		"voucher_no": hd1.name, "is_cancelled": 0}, fields=["stock_value_difference"]))
	la("giá vốn = sổ kho của hoá đơn", r.gia_von, sle)
	dung("giá vốn thật khác 0", sle > 0)
	la("thuế đầu ra lấy từ hoá đơn", r.thue_dau_ra, frappe.db.get_value("Sales Invoice", hd1.name, "total_taxes_and_charges"))
	la("quảng cáo trước thuế theo ngày chạy", (r.qc_cp, r.qc_cp_thue), (50000, 4000))
	with patch.object(frappe, "enqueue", lambda *x, **y: None):
		_nhap(ct, kho, b, 1)
	tb.tru_bu_kho(kho=kho)
	hd2.reload()
	la("hàng về, trừ bù đủ", hd2.vgb_tru_bu, "Đủ")
	k = G.quet(gh)
	r = _so(mc)[getdate(ngay)]
	bu = [x.name for x in frappe.get_all("Stock Entry", filters={"vgb_hd_tru_bu": hd2.name, "docstatus": 1}, fields=["name"])]
	gv2 = -sum(x.stock_value_difference for x in frappe.get_all("Stock Ledger Entry", filters={"voucher_type": "Stock Entry",
		"voucher_no": ["in", bu], "is_cancelled": 0}, fields=["stock_value_difference"]))
	la("tự Đủ dữ liệu, không ai bấm", (r.trang_thai, r.so_don_du, r.gia_von), (T.TT_DU, 2, sle + gv2))
	la("lượt tính lại ghi một lần", k.get("doi"), 1)
	dung("có lịch sử tính lại", "Chưa đủ dữ liệu thành Đủ dữ liệu" in (r.nhat_ky or ""))
	la("lượt sau số không đổi thì không ghi", G.quet(gh).get("doi"), 0)
	la("số thật ngoài ca giữ nguyên", frappe.db.sql("select count(*), ifnull(max(modified), '') from `tab%s` where merchant!=%%s" % G.DT, mc)[0], ngoai)


@ca("829 bản sửa và nguồn từ chối không tính; ngày giữa hai báo cáo thiếu thư là Thiếu báo cáo; màn chỉ đọc số của ca")
@_giu
def _nguon_sua():
	ct, kho, *_ = _nen("KT829-")
	mc = _mc()
	d1, d3 = add_days(today(), -4), add_days(today(), -2)
	n1, n3 = _nguon(ct, mc, d1), _nguon(ct, mc, d3)
	cu = _dong(ct, n1, mc, d1, "ban", tien_hang=100000, giam_gia=0, phi=20000, thuc_nhan=80000)
	moi = _dong(ct, n1, mc, d1, "ban", tien_hang=120000, giam_gia=0, phi=24000, thuc_nhan=96000)
	# Bản sửa: dòng cũ thôi hiệu lực như dung_ban_sua làm (bỏ nguồn, gắn thay_bang).
	frappe.db.set_value("Vagabond Doi Soat Dong", cu.name, {"thay_bang": moi.name, "nguon_cu": n1, "nguon": None,
		"trang_thai_khop": "Đã thay"}, update_modified=False)
	_dong(ct, n3, mc, d3, "ban", tien_hang=50000, giam_gia=0, phi=10000, thuc_nhan=40000)
	tc = _nguon(ct, mc, d3, duong_vao="Từ chối")
	_dong(ct, tc, mc, d3, "ban", tien_hang=999000, giam_gia=0, phi=0, thuc_nhan=999000)
	G.quet({"nguon": [n1, n3, tc]})
	so = _so(mc)
	la("chỉ dòng bản sửa", (so[getdate(d1)].so_don, so[getdate(d1)].thuc_nhan_don), (1, 96000))
	la("nguồn từ chối không cộng", (so[getdate(d3)].so_don, so[getdate(d3)].thuc_nhan_don), (1, 40000))
	giua = getdate(add_days(today(), -3))
	la("ngày thiếu thư", (so[giua].trang_thai, so[giua].so_don), (T.TT_THIEU, 0))
	chi = [r.name for r in so.values()]
	with patch.object(G, "_ngay_le", lambda: set()):
		kq = G._lai_grab(mc, 30, chi=chi)
	la("màn đọc đúng ba ngày của ca", sorted(r["ngay"] for r in kq["dong"]), sorted(x.isoformat() for x in so))
	# Hai ngày có báo cáo đều có đơn chưa nối hoá đơn nên Chưa đủ; ngày giữa Thiếu báo cáo.
	la("đếm trạng thái", [x["so"] for x in kq["dem_tt"]], [0, 2, 1])
	nen = [r["name"] for r in kq["dong"]]
	dung("màn không đọc số ngoài ca", set(nen) <= set(chi))
	# Codex #792 P2: nguồn đã tính rồi mới bị từ chối thì ngày đó thôi giữ số cũ.
	frappe.db.set_value("Vagabond Doi Soat Nguon", n3, "duong_vao", "Từ chối", update_modified=False)
	G.quet({"nguon": [n1, n3, tc]})
	r3 = _so(mc)[getdate(d3)]
	la("ngày của nguồn bị từ chối thành Thiếu báo cáo", (r3.trang_thai, r3.so_don, r3.thuc_nhan_don), (T.TT_THIEU, 0, 0))
	dung("có lý do hết hiệu lực", T.LY_HET_HIEU_LUC in (r3.ly_do or ""))


@ca("834 ShopeeFood: một báo cáo chung cho mọi cửa hàng, lượt tính tách theo cửa hàng, ghi kênh ShopeeFood; ngày 0 đơn không phải Thiếu báo cáo; màn chọn sàn chỉ thấy số của ca")
@_giu
def _shopee_chung():
	ct, kho, *_ = _nen("KT834-")
	a = "9" + frappe.generate_hash(length=7).upper()
	b = "9" + frappe.generate_hash(length=7).upper()
	d1, d2 = add_days(today(), -3), add_days(today(), -2)

	def nguon(ngay):
		return _luu(frappe.get_doc(dict(doctype="Vagabond Doi Soat Nguon", company=ct, nhom="Tiền bán", vendor="ShopeeFood",
			mau="shopeefood", tai_khoan="SHOPEEFOOD", tu_ngay=ngay, den_ngay=ngay, trang_thai="Đã nhận",
			kenh_nhan="Hộp thư đối soát", duong_vao="Từ thư"))).name

	def don(n, mc, ngay, tn):
		return _luu(frappe.get_doc(dict(doctype="Vagabond Doi Soat Dong", nguon=n, company=ct, nhom="Tiền bán", vendor="ShopeeFood",
			tai_khoan="SHOPEEFOOD", khoa="KT834-" + frappe.generate_hash(length=12), ngay=ngay, loai="ban", merchant=mc,
			diem_ban="", ma_don="SPF-" + frappe.generate_hash(length=4).upper(), trang_thai_khop="Chưa nối",
			tien_hang=tn + 25000, giam_gia=0, phi=25000, thuc_nhan=tn)))

	n1, n2 = nguon(d1), nguon(d2)
	don(n1, a, d1, 100000)
	don(n1, b, d1, 80000)
	don(n2, a, d2, 60000)
	ngoai = frappe.db.sql("select count(*), ifnull(max(modified), '') from `tab%s` where merchant not in (%%s, %%s)" % G.DT, (a, b))[0]
	with patch.object(G, "_ngay_le", lambda: set()):
		G.quet({"nguon": [n1, n2]})
	sa, sb = _so(a), _so(b)
	la("hai cửa hàng tách từ một báo cáo", (sorted(sa), sorted(sb)), (sorted([getdate(d1), getdate(d2)]), sorted([getdate(d1), getdate(d2)])))
	la("kênh ShopeeFood", {r.kenh for r in list(sa.values()) + list(sb.values())}, {G.KENH_SHOPEE})
	la("cửa hàng A ngày 1", (sa[getdate(d1)].so_don, sa[getdate(d1)].thuc_nhan_don), (1, 100000))
	rb = sb[getdate(d2)]
	dung("cửa hàng B ngày 0 đơn vẫn có báo cáo, không phải Thiếu báo cáo", rb.trang_thai != T.TT_THIEU and rb.so_don == 0)
	chi = [r.name for r in list(sa.values()) + list(sb.values())]
	with patch.object(G, "_ngay_le", lambda: set()):
		kq = G._lai_grab("", 30, chi=chi, kenh=G.KENH_SHOPEE)
	la("màn chọn ShopeeFood, không đánh giá quảng cáo", (kq["kenh"], kq["co_qc"], kq["danh_gia"]), (G.KENH_SHOPEE, False, None))
	la("cửa hàng của sàn", sorted(c["ma"] for c in kq["cua_hang"]), sorted([a, b]))
	dung("màn không đọc số ngoài ca", {r["name"] for r in kq["dong"]} <= set(chi))
	# Codex #801 P2: nguồn ShopeeFood cuối của cửa hàng B bị từ chối thì các ngày của B thành
	# Thiếu báo cáo nhưng vẫn thuộc sàn ShopeeFood, không lẫn sang GrabFood.
	frappe.db.set_value("Vagabond Doi Soat Nguon", n1, "duong_vao", "Từ chối", update_modified=False)
	with patch.object(G, "_ngay_le", lambda: set()):
		G.quet({"nguon": [n1, n2]})
	sb = _so(b)
	la("ngày của B mất căn cứ: Thiếu báo cáo, giữ sàn ShopeeFood", {(r.trang_thai, r.kenh) for r in sb.values()}, {(T.TT_THIEU, G.KENH_SHOPEE)})
	la("số thật ngoài ca giữ nguyên", frappe.db.sql("select count(*), ifnull(max(modified), '') from `tab%s` where merchant not in (%%s, %%s)" % G.DT, (a, b))[0], ngoai)
