"""v877 chạy thật trong điểm lưu: bán món không theo dõi tồn có công thức thì trừ nguyên liệu.

Khải báo 16/12/2026: món nước District 1 đã có công thức (BOM) nhưng tắt theo
dõi tồn, bấm Bill bán ERP không trừ nguyên liệu. Anh Việt chốt: D1 pha nước thì
trừ thẳng, không lệnh sản xuất; bán thành phẩm pha tại D1 bung công thức.

Dựng đúng chuỗi người dùng: kế toán có công thức món (kho nguồn là kho điểm
bán) và ngày bật trong Cài đặt, thu ngân lập hoá đơn bán rồi ghi sổ. Mọi mã,
kho, công thức là của ca (hậu tố ngẫu nhiên), không đọc hay ghi bản ghi thật.
Cổng kế toán H10.5: phiếu xuất dùng gắn hoá đơn, sổ kho trừ đúng nguyên liệu,
Nợ 632 bằng đúng giá trị kho giảm.
"""
import frappe

from vagabond import hach_toan_kho as hk
from vagabond import tru_kho_bu as tb
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_hach_toan_kho_542 import _bat, _gl, _hoa_don, _nen, _sach, _so
from vagabond.khung.kiem_that.thu_ma_cap_so import _mon_thu, _nhom_hang, _uom
from vagabond.khung.kiem_that.thu_tru_kho_bu_550 import _bu, _nhap, _sle_bu, _ton


def _tat_ct():
	frappe.db.sql("delete from `tabSingles` where doctype=%s and field=%s", ("Vagabond Settings", hk.O_CT_TU))
	frappe.clear_document_cache("Vagabond Settings")
	frappe.clear_cache(doctype="Vagabond Settings")
	la("đã tắt ngày trừ nguyên liệu theo công thức", hk._moc(hk.O_CT_TU), None)
	frappe.local.vgb_bom_ct = {}


def _sach_ct(ham):
	import functools

	@functools.wraps(ham)
	def boc():
		frappe.local.vgb_bom_ct = {}
		try:
			return ham()
		finally:
			_tat_ct()
	return _sach(boc)


def _khong_ton(ma, ten):
	"""Món không theo dõi tồn kho của ca (như món nước, foam pha tại quầy, nước lọc)."""
	it = frappe.new_doc("Item")
	it.item_code = ma
	it.item_name = "Ca kiem tich hop %s %s" % (ten, ma)
	it.item_group = _nhom_hang()
	it.stock_uom = _uom()
	it.is_stock_item = 0
	it.include_item_in_manufacturing = 1
	it.flags.ignore_permissions = True
	it.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Item", it.name))
	return it.name


def _cong_thuc(ct, mon, ra, dong, kho_nguon):
	bom = frappe.new_doc("BOM")
	bom.item = mon
	bom.company = ct
	bom.quantity = ra
	bom.is_active = 1
	bom.is_default = 1
	bom.rm_cost_as_per = "Valuation Rate"
	if kho_nguon:
		bom.default_source_warehouse = kho_nguon
		bom.default_target_warehouse = kho_nguon
	for ma, sl in dong:
		bom.append("items", {"item_code": ma, "qty": sl, "uom": _uom(), "rate": 1})
	bom.flags.ignore_permissions = True
	bom.insert(ignore_permissions=True)
	bom.submit()
	nen._DA_TAO.append(("BOM", bom.name))
	frappe.clear_document_cache("Item", mon)
	la("công thức là mặc định của món " + mon, frappe.db.get_value("Item", mon, "default_bom"), bom.name)
	return bom


def _dung_mon(ct, kho, kho_nguon=None):
	"""Ly nước: 10 cacao + 30 nước lọc + 6 foam; foam mẻ 10 ra từ 5 kem."""
	h = frappe.generate_hash(length=8)
	cacao = _mon_thu("KT877-CACAO-" + h)
	kem = _mon_thu("KT877-KEM-" + h)
	nuoc = _khong_ton("KT877-NUOC-" + h, "nuoc loc")
	foam = _khong_ton("KT877-FOAM-" + h, "foam pha tai quay")
	ly = _khong_ton("KT877-LY-" + h, "mon nuoc")
	nguon = kho if kho_nguon is None else kho_nguon
	_cong_thuc(ct, foam, 10, [(kem, 5)], nguon)
	_cong_thuc(ct, ly, 1, [(cacao, 10), (nuoc, 30), (foam, 6)], nguon)
	return ly, cacao, kem, nuoc, foam


def _ghi_so(hd):
	# Không vá frappe.enqueue (Codex #833): logic xếp việc của Frappe chạy thật, tác vụ nền
	# bị chặn ở rq.Queue.enqueue_call của khung bench.
	hd.submit()
	hd.reload()
	return hd


@ca("v877 bán 2 ly món nước không theo dõi tồn: phiếu xuất dùng gắn hoá đơn trừ cacao 20, kem 6 (bung foam), không trừ nước lọc, Nợ 632")
@_sach_ct
def _ban_tru_nvl():
	ct, kho, tk621, tk154, tk632 = _nen("KT877-")
	_bat(hk.O_CT_TU)
	ly, cacao, kem, nuoc, foam = _dung_mon(ct, kho)
	_nhap(ct, kho, cacao, 100)
	_nhap(ct, kho, kem, 50)
	hd = _ghi_so(_hoa_don(ct, ly, 2))
	la("vẫn ghi sổ doanh thu", hd.docstatus, 1)
	la("hoá đơn tự nó không trừ kho (món không theo dõi tồn)", hd.update_stock, 0)
	bu = _bu(hd.name)
	la("một phiếu xuất dùng gắn hoá đơn", [b.purpose for b in bu], ["Material Issue"])
	sle = _sle_bu(bu[0].name)
	la("sổ kho trừ đúng nguyên liệu tại kho điểm bán",
		sorted((d.item_code, d.warehouse, d.actual_qty) for d in sle), sorted([(cacao, kho, -20), (kem, kho, -6)]))
	gia = -sum(d.stock_value_difference for d in sle)
	dung("giá vốn dương", gia > 0)
	gl = _gl("Stock Entry", bu[0].name)
	la("Nợ 632 đúng giá trị kho giảm", _so(gl, tk632), round(gia, 2))
	la("sổ cái cân", round(sum(d.debit - d.credit for d in gl), 2), 0)
	la("hết Chưa trừ kho", (hd.vgb_chua_tru_kho, hd.vgb_tru_bu), (0, "Đủ"))
	la("tồn cacao 80, kem 44", (_ton(cacao, kho), _ton(kem, kho)), (80, 44))
	la("số cần của nút Trừ bù trùng phiếu", tb.can_cua(hd, kho), {(cacao, kho): 20.0, (kem, kho): 6.0})
	# Huỷ hoá đơn: phiếu huỷ theo, nguyên liệu trở lại kho.
	hd.flags.ignore_permissions = True
	hd.cancel()
	la("phiếu xuất dùng huỷ theo hoá đơn", _bu(hd.name), [])
	la("nguyên liệu trở lại kho", (_ton(cacao, kho), _ton(kem, kho)), (100, 50))


@ca("v877 thiếu nguyên liệu: vẫn bán, hoá đơn Chưa trừ kho; nguyên liệu về thì trừ bù đủ, không trừ hai lần")
@_sach_ct
def _thieu_roi_ve():
	ct, kho, tk621, tk154, tk632 = _nen("KT877-")
	_bat(hk.O_CT_TU)
	ly, cacao, kem, nuoc, foam = _dung_mon(ct, kho)
	_nhap(ct, kho, cacao, 100)
	hd = _ghi_so(_hoa_don(ct, ly, 1))
	la("vẫn ghi sổ", hd.docstatus, 1)
	la("Chưa trừ kho, đã trừ một phần", (hd.vgb_chua_tru_kho, hd.vgb_tru_bu), (1, "Một phần"))
	dung("lý do nêu nguyên liệu còn chờ", kem in (hd.vgb_ly_do_chua_tru_kho or ""))
	la("cacao đã trừ 10", _ton(cacao, kho), 90)
	# Công thức đổi trong lúc chờ hàng về (Codex #833 P1): hoá đơn vẫn theo số đã chốt lúc bán.
	_cong_thuc(ct, ly, 1, [(cacao, 20), (nuoc, 30), (foam, 12)], kho)
	frappe.local.vgb_bom_ct = {}
	_nhap(ct, kho, kem, 10)
	tb.tru_bu_kho(kho=kho, nguon="máy: hàng về kho")
	hd.reload()
	la("đủ", (hd.vgb_chua_tru_kho, hd.vgb_tru_bu), (0, "Đủ"))
	la("kem trừ 3 theo công thức cũ, cacao không trừ thêm", (_ton(kem, kho), _ton(cacao, kho)), (7, 90))
	la("hai phiếu xuất dùng", len(_bu(hd.name)), 2)
	la("số cần của hoá đơn vẫn là số đã chốt", tb.can_cua(hd, kho), {(cacao, kho): 10.0, (kem, kho): 3.0})
	# Màn Hoá đơn chưa trừ kho đọc theo lô: cũng phải theo số đã chốt.
	dong = tb._dung(frappe.get_all("Sales Invoice", filters={"name": hd.name}, fields=tb._O_DS))[0]["dong"]
	la("màn danh sách theo số đã chốt", {(d["ma"], kho): d["can"] for d in dong}, {(cacao, kho): 10.0, (kem, kho): 3.0})
	hd2 = _ghi_so(_hoa_don(ct, ly, 1))
	la("hoá đơn lập sau khi đổi dùng công thức mới", tb.can_cua(hd2, kho), {(cacao, kho): 20.0, (kem, kho): 6.0})


@ca("v877 Codex #833 P2: hoá đơn chờ hàng khi món nước chưa đủ điều kiện công thức; thêm công thức sau thì lần trừ bù không xuất thêm nguyên liệu")
@_sach_ct
def _chot_rong():
	ct, kho, tk621, tk154, tk632 = _nen("KT877-")
	_bat(hk.O_CT_TU)
	ly, cacao, kem, nuoc, foam = _dung_mon(ct, kho, kho_nguon="")
	banh = _mon_thu("KT877-BANH-" + frappe.generate_hash(length=8))
	_nhap(ct, kho, cacao, 100)
	hd = _ghi_so(_hoa_don(ct, banh, 1, dong=[(ly, 1), (banh, 1)]))
	la("chờ hàng vì món tồn kho chưa có tồn", (hd.vgb_chua_tru_kho, hd.vgb_tru_bu), (1, ""))
	la("đã chốt rỗng lúc ghi sổ", hd.vgb_nvl_ct, "[]")
	_cong_thuc(ct, ly, 1, [(cacao, 10), (nuoc, 30)], kho)
	frappe.local.vgb_bom_ct = {}
	_nhap(ct, kho, banh, 5)
	tb.tru_bu_kho(kho=kho, nguon="máy: hàng về kho")
	hd.reload()
	la("trừ nốt món tồn kho, đủ", (hd.vgb_chua_tru_kho, hd.vgb_tru_bu), (0, "Đủ"))
	la("không xuất nguyên liệu theo công thức mới cho hoá đơn cũ", (_ton(cacao, kho), _ton(banh, kho)), (100, 4))
	la("số cần của hoá đơn chỉ có món tồn kho", tb.can_cua(hd, kho), {(banh, kho): 1.0})


@ca("v877 không bung khi: hoá đơn trước ngày bật, ngày bật trống, hoặc công thức không ghi kho nguồn là kho điểm bán")
@_sach_ct
def _khong_bung():
	ct, kho, tk621, tk154, tk632 = _nen("KT877-")
	ly, cacao, kem, nuoc, foam = _dung_mon(ct, kho)
	_nhap(ct, kho, cacao, 100)
	_nhap(ct, kho, kem, 50)
	hd = _ghi_so(_hoa_don(ct, ly, 1))
	la("ngày bật trống: không phiếu, không chờ trừ", (_bu(hd.name), hd.vgb_chua_tru_kho), ([], 0))
	_bat(hk.O_CT_TU, frappe.utils.add_days(frappe.utils.today(), 1))
	hd = _ghi_so(_hoa_don(ct, ly, 1))
	la("hoá đơn trước ngày bật: không phiếu", (_bu(hd.name), hd.vgb_chua_tru_kho), ([], 0))
	_bat(hk.O_CT_TU)
	ly2, cacao2, kem2, nuoc2, foam2 = _dung_mon(ct, kho, kho_nguon="")
	_nhap(ct, kho, cacao2, 100)
	hd = _ghi_so(_hoa_don(ct, ly2, 1))
	la("công thức không ghi kho nguồn (bánh làm ở bếp): không phiếu", (_bu(hd.name), hd.vgb_chua_tru_kho), ([], 0))
	la("tồn giữ nguyên", (_ton(cacao, kho), _ton(cacao2, kho)), (100, 100))


@ca("v975 bình phin pha tại quầy CÓ theo dõi tồn: bán 2 ly trừ thẳng hạt cà phê theo công thức bình, không trừ tồn bình; sốt Lab vẫn trừ tồn, Nợ 632")
@_sach_ct
def _binh_quay_975():
	ct, kho, tk621, tk154, tk632 = _nen("KT975-")
	_bat(hk.O_CT_TU)
	h = frappe.generate_hash(length=8)
	hat = _mon_thu("KT975-HAT-" + h)
	binh = _mon_thu("KT975-BINH-" + h)
	sot = _mon_thu("KT975-SOT-" + h)
	nuoc = _khong_ton("KT975-NUOC-" + h, "nuoc loc")
	ly = _khong_ton("KT975-LY-" + h, "mon nuoc")
	# Bình 250 ra từ 50 hạt + 200 nước, kho nguồn là kho điểm bán: pha tại quầy.
	_cong_thuc(ct, binh, 250, [(hat, 50), (nuoc, 200)], kho)
	_cong_thuc(ct, ly, 1, [(binh, 90), (sot, 30)], kho)
	_nhap(ct, kho, hat, 100)
	_nhap(ct, kho, sot, 100)
	hd = _ghi_so(_hoa_don(ct, ly, 2))
	bu = _bu(hd.name)
	la("một phiếu xuất dùng gắn hoá đơn", [b.purpose for b in bu], ["Material Issue"])
	sle = _sle_bu(bu[0].name)
	la("sổ kho trừ hạt 36 và sốt 60, không có dòng bình",
		sorted((d.item_code, d.warehouse, d.actual_qty) for d in sle), sorted([(hat, kho, -36), (sot, kho, -60)]))
	gl = _gl("Stock Entry", bu[0].name)
	la("Nợ 632 đúng giá trị kho giảm", _so(gl, tk632), round(-sum(d.stock_value_difference for d in sle), 2))
	la("hết Chưa trừ kho dù bình không có tồn", (hd.vgb_chua_tru_kho, hd.vgb_tru_bu), (0, "Đủ"))
	la("tồn bình vẫn 0", _ton(binh, kho), 0)


@ca("v976 bill 2 ly latte có 1 dòng Thay Sữa Yến Mạch: phiếu xuất dùng trừ sữa tươi 100 và sữa yến mạch 100, Nợ 632")
@_sach_ct
def _doi_sua_976():
	from unittest.mock import patch
	from vagabond import tru_nvl_cong_thuc as tnc
	ct, kho, tk621, tk154, tk632 = _nen("KT976-")
	_bat(hk.O_CT_TU)
	h = frappe.generate_hash(length=8)
	sua = _mon_thu("KT976-SUA-" + h)
	ym = _mon_thu("KT976-YM-" + h)
	duong = _mon_thu("KT976-DUONG-" + h)
	ly = _khong_ton("KT976-LY-" + h, "latte")
	doi = _khong_ton("KT976-DOI-" + h, "thay sua yen mach")
	_cong_thuc(ct, ly, 1, [(sua, 100), (duong, 5)], kho)
	for m in (sua, ym, duong):
		_nhap(ct, kho, m, 500)
	# Bảng đổi của ca (mã giả của ca), cùng hàm thật đọc tnc.DOI_SUA.
	with patch.object(tnc, "DOI_SUA", {doi: (sua, ym)}):
		hd = _ghi_so(_hoa_don(ct, ly, 2, dong=[(ly, 2), (doi, 1)]))
	bu = _bu(hd.name)
	la("một phiếu xuất dùng gắn hoá đơn", [b.purpose for b in bu], ["Material Issue"])
	sle = _sle_bu(bu[0].name)
	la("sổ kho: sữa tươi 100 (một ly), yến mạch 100 (ly đổi), đường 10",
		sorted((d.item_code, d.warehouse, d.actual_qty) for d in sle),
		sorted([(sua, kho, -100), (ym, kho, -100), (duong, kho, -10)]))
	gl = _gl("Stock Entry", bu[0].name)
	la("Nợ 632 đúng giá trị kho giảm", _so(gl, tk632), round(-sum(d.stock_value_difference for d in sle), 2))
	la("hoá đơn chốt số đã đổi vào ô nguyên liệu công thức",
		tnc.doc_luu(frappe.db.get_value("Sales Invoice", hd.name, "vgb_nvl_ct")),
		{(sua, kho): 100.0, (ym, kho): 100.0, (duong, kho): 10.0})


@ca("v993 lưu công thức món của điểm bán: máy đặt Không triển khai cho BTP Lab, phân rã BTP pha tại quầy; bản vá sửa công thức đã duyệt và dựng lại bảng nổ")
@_sach_ct
def _co_dong_993():
	from unittest.mock import patch
	from vagabond import tru_nvl_cong_thuc as tnc
	from vagabond.patches import v993_co_dong_diem_ban as bv
	ct, kho, tk621, tk154, tk632 = _nen("KT993-")
	h = frappe.generate_hash(length=8)
	hat = _mon_thu("KT993-HAT-" + h)
	binh = _mon_thu("KT993-BINH-" + h)
	sot = _mon_thu("KT993-SOT-" + h)
	ly = _khong_ton("KT993-LY-" + h, "mon nuoc")
	with patch.object(tnc, "kho_diem", lambda: {kho}):
		b_binh = _cong_thuc(ct, binh, 250, [(hat, 50)], kho)
		# Sốt làm ở bếp khác: công thức không ghi kho điểm bán.
		_cong_thuc(ct, sot, 100, [(hat, 10)], None)
		b_ly = _cong_thuc(ct, ly, 1, [(binh, 90), (sot, 30)], kho)
		cot = {d.item_code: (d.do_not_explode, d.bom_no or "") for d in b_ly.items}
		la("lưu mới: bình pha tại quầy phân rã, sốt bếp khác Không triển khai", cot,
			{binh: (0, b_binh.name), sot: (1, "")})
		la("bảng nổ: hạt của bình và chính mã sốt",
			sorted((d.item_code, d.stock_qty) for d in frappe.get_doc("BOM", b_ly.name).exploded_items),
			sorted([(hat, 18.0), (sot, 30.0)]))
		# Công thức đã duyệt kiểu cũ (dòng sốt chưa tích): bản vá đặt lại.
		ds = frappe.get_all("BOM Item", filters={"parent": b_ly.name, "item_code": sot}, pluck="name")
		frappe.db.set_value("BOM Item", ds[0], {"do_not_explode": 0, "bom_no": frappe.db.get_value("Item", sot, "default_bom")})
		goc = tnc.sua_cong_thuc_da_duyet
		with patch.object(tnc, "sua_cong_thuc_da_duyet", lambda ten_ds=None: goc([b_ly.name])):
			bv.execute()
		la("bản vá tích lại dòng sốt",
			[(x or "") if i else x for i, x in enumerate(frappe.db.get_value("BOM Item", ds[0], ["do_not_explode", "bom_no"]))],
			[1, ""])
		la("bản vá dựng lại bảng nổ",
			sorted((d.item_code, d.stock_qty) for d in frappe.get_doc("BOM", b_ly.name).exploded_items),
			sorted([(hat, 18.0), (sot, 30.0)]))
		la("chạy lại: không còn dòng lệch", goc([b_ly.name]), {})


# Cách ly Cài đặt (Codex #833, #793): ca chỉ đọc, ghi Vagabond Settings và Stock Settings giả.
nen.cai_dat_rieng_cho_tep(__name__, "Vagabond Settings", "Stock Settings")
