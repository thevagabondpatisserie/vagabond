"""v742: hoá đơn tách một mã hàng thành nhiều dòng mà phiếu nhập chỉ có một dòng.

Ca thật (dữ liệu giả cùng dạng): nhà cung cấp cà phê tách cà phê mix thành
hai dòng 3 Kg và 7 Kg cùng đơn giá, cả hai gắn cùng một mã; phiếu nhập nhận
10 Kg trên MỘT dòng. Máy cũ nối cả hai dòng vào cùng dòng phiếu đó, ERPNext
v16 chặn khi lưu: "Duplicate row 2 with same Purchase Receipt Item"
(TransactionBase.validate_with_previous_doc, Purchase Receipt Item không có
allow_duplicate_prev_row_id). Thu mua kẹt, câu lỗi tiếng Anh.

Ca ở đây chạy chính `_noi` với DB giả ở biên, như thu_doi_chieu_252.py, và
giữ một bất biến: SAU KHI NỐI, KHÔNG BAO GIỜ có hai dòng cùng pr_detail.
"""

from contextlib import ExitStack
from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import patch

from vagabond import doi_chieu_mua as dc
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_mua_hddt_227 import To

GIA = 504761.91


def _dong(sl, gia=GIA, ten="Cà phê hạt rang A", **them):
	d = dict(name="ROW", item_code="CAPHE", item_name="Cà phê hạt", ten_hang_ncc=ten,
		qty=sl, rate=gia, amount=sl * gia, uom="Kg", stock_uom="Gram",
		conversion_factor=1000, description=ten + " (Kg)", purchase_receipt="", pr_detail="")
	d.update(them)
	return To(**d)


def _phieu(*sl):
	"""Mỗi số là một dòng phiếu nhập, phiếu P0, P1... một dòng mỗi phiếu."""
	return {"P%d" % i: [dict(name="R%d" % i, item_code="CAPHE", item_name="Cà phê hạt",
		qty=s, rate=504762, amount=s * 504762, uom="Kg", stock_uom="Gram",
		conversion_factor=1000, stock_qty=s * 1000)] for i, s in enumerate(sl)}


def _gia_lap(phieu, dp=(2, 0, 3)):
	bo = ExitStack()
	bo.enter_context(patch.object(dc, "_dong_pnk", lambda p: deepcopy(phieu[p])))
	bo.enter_context(patch.object(dc, "_vuot_lech_gia_duoc", lambda: True))
	bo.enter_context(patch.object(dc, "_ghi_chu_lech_gia", lambda *a: None))
	bo.enter_context(patch.object(dc, "_khong_qua_kho", lambda *a: False))
	bo.enter_context(patch.object(dc, "_do_chinh_xac_cua", lambda doc: dp))
	bo.enter_context(patch.object(dc, "frappe", SimpleNamespace(get_all=lambda *a, **k: [],
		db=SimpleNamespace(get_single_value=lambda *a: 0))))
	return bo


def _khong_trung(t):
	ds = [d.pr_detail for d in t.items if d.get("pr_detail")]
	return len(ds) == len(set(ds))


def _tien(t):
	return round(sum(d.qty * d.rate for d in t.items))


@ca("v742: hai dòng cà phê 3 Kg + 7 Kg cùng giá gộp làm một rồi nối đúng dòng phiếu 10 Kg")
def _comco():
	t = To(name="PI", items=[_dong(3), _dong(7, ten="Cà phê hạt chưa rang B")])
	t.set("items", t.items)
	tien_truoc = round(3 * GIA) + round(7 * GIA)
	with _gia_lap(_phieu(10)):
		ra = dc._noi(t, ["P0"], True)
	la("còn một dòng", len(t.items), 1)
	la("đủ 10 Kg", t.items[0].qty, 10)
	la("nối đúng dòng phiếu", t.items[0].pr_detail, "R0")
	la("đã nối một dòng", ra["da_noi"], 1)
	la("không báo lỗi", ra["loi"], [])
	la("báo đã gộp một nhóm", len(ra["da_gop"]), 1)
	dung("không hai dòng cùng dòng phiếu", _khong_trung(t))
	la("thành tiền giữ đúng tổng hai dòng gốc", _tien(t), tien_truoc)
	dung("diễn giải ghi đủ hai tên hàng", "rang A 3" in t.items[0].description
		and "chưa rang B 7" in t.items[0].description)
	dung("đuôi (Kg) vẫn ở cuối mô tả cho dvt_tren_hoa_don",
		t.items[0].description.endswith("(Kg)"))
	dung("câu màn hình nói đã gộp", "gộp 1 nhóm" in dc._loi_nhan_noi(ra))
	with _gia_lap(_phieu(10)):
		lai = dc._noi(t, ["P0"], True)
	la("bấm lại không đổi gì", (lai["da_noi"], len(t.items), lai["da_gop"]), (0, 1, []))


@ca("v742: chọn cả hai phiếu 10 Kg thì vẫn gộp vào MỘT dòng phiếu, không chia 3 và 7 ra hai phiếu")
def _hai_phieu():
	t = To(name="PI", items=[_dong(3), _dong(7, ten="B")])
	t.set("items", t.items)
	with _gia_lap(_phieu(10, 10)):
		ra = dc._noi(t, ["P0", "P1"], True)
	la("một dòng, một phiếu", [(d.qty, d.pr_detail) for d in t.items], [(10, "R0")])
	la("không lỗi", ra["loi"], [])


@ca("v742: nhóm gộp cần hai dòng phiếu (6 + 4 vào 5 + 5) thì chia lại, mỗi dòng một dòng phiếu")
def _gop_roi_chia():
	t = To(name="PI", items=[_dong(6), _dong(4, ten="B")])
	t.set("items", t.items)
	tien_truoc = round(6 * GIA) + round(4 * GIA)
	with _gia_lap(_phieu(5, 5)):
		ra = dc._noi(t, ["P0", "P1"], True)
	la("hai dòng phiếu khác nhau", sorted(d.pr_detail for d in t.items), ["R0", "R1"])
	la("mỗi dòng 5 Kg", [d.qty for d in t.items], [5, 5])
	dung("không trùng", _khong_trung(t))
	la("tiền giữ nguyên", _tien(t), tien_truoc)
	la("không lỗi", ra["loi"], [])


@ca("v742: hai dòng cùng mã KHÁC giá thì không gộp, dòng sau báo tiếng Việt chứ không để ERPNext chặn")
def _khac_gia():
	t = To(name="PI", items=[_dong(1000, gia=360, uom="Cái", stock_uom="Cái", conversion_factor=1),
		_dong(1000, gia=620, ten="Ống hút loại khác", uom="Cái", stock_uom="Cái", conversion_factor=1)])
	t.set("items", t.items)
	ph = {"P0": [dict(name="R0", item_code="CAPHE", qty=2000, rate=360, amount=720000, uom="Cái",
		stock_uom="Cái", conversion_factor=1, stock_qty=2000)]}
	with _gia_lap(ph):
		ra = dc._noi(t, ["P0"], True)
	la("giữ hai dòng như hoá đơn", len(t.items), 2)
	la("chỉ nối dòng đầu", [d.get("pr_detail") or "" for d in t.items], ["R0", ""])
	dung("không trùng", _khong_trung(t))
	la("một câu báo", len(ra["loi"]), 1)
	c = ra["loi"][0]
	dung("câu tiếng Việt nêu hai dòng và phiếu", "Dòng 2" in c and "dòng 1" in c and "P0" in c)
	dung("chỉ đường sửa mã", "Sửa mã theo hóa đơn gốc" in c)
	dung("không còn chữ tiếng Anh", "Purchase Receipt Item" not in c and "Duplicate" not in c)
	la("dòng đó vẫn chặn ghi sổ", [x["idx"] for x in ra["chan_ghi_so"]], [2])


@ca("v742: tổng nhóm vượt phiếu thì không gộp, tờ giữ nguyên như hoá đơn")
def _khong_vua():
	t = To(name="PI", items=[_dong(3), _dong(7, ten="B")])
	t.set("items", t.items)
	with _gia_lap(_phieu(8)):
		ra = dc._noi(t, ["P0"], True)
	la("không gộp", (len(t.items), ra["da_gop"]), (2, []))
	dung("không trùng", _khong_trung(t))
	la("dòng 3 Kg nối, dòng 7 Kg báo", [d.get("pr_detail") or "" for d in t.items], ["R0", ""])


@ca("v742: dòng đã nối từ trước giữ chủ dòng phiếu, dòng mới không nối chồng lên")
def _da_noi_truoc():
	t = To(name="PI", items=[_dong(3, purchase_receipt="P0", pr_detail="R0"), _dong(7, ten="B")])
	t.set("items", t.items)
	with _gia_lap(_phieu(10)):
		ra = dc._noi(t, ["P0"], True)
	# Dòng đã nối không gộp (chỉ gộp dòng chưa nối), dòng sau báo rõ.
	dung("không trùng", _khong_trung(t))
	la("dòng 2 chưa nối", t.items[1].get("pr_detail") or "", "")
	dung("có câu tiếng Việt", any("Dòng 2" in c for c in ra["loi"]))


@ca("v742: phép gộp giữ thành tiền tới từng đồng, kể cả đơn giá 9 số lẻ")
def _lam_tron():
	for dp in ((2, 0, 3), (9, 0, 9)):
		a, b = _dong(3), _dong(7)
		nhom = dc.gop_dong_cung_ma([a, b], dp)
		la("một nhóm %r" % (dp,), len(nhom), 1)
		dau, bo, sl, gia, tien = nhom[0]
		la("tổng tiền bằng tổng hai dòng máy ghi %r" % (dp,), tien,
			float(round(3 * GIA) + round(7 * GIA)))
		from vagabond import minvoice_chung_tu as mc
		la("dòng gộp máy ghi ra đúng tiền %r" % (dp,), mc.tien_dong_may_ghi(sl, gia, *dp), tien)
	# Ba dòng 0,333 x 1.000 lệch làm tròn: không ép gộp sai một đồng.
	x = [_dong(1, gia=0.5, uom="Cái", conversion_factor=1) for _ in range(3)]
	for d in dc.gop_dong_cung_ma(x, (2, 0, 3)):
		la("nếu gộp thì vẫn đúng tiền", d[4], 0.0 + sum(round(0.5) for _ in range(3)))
	# Hai dòng 100 và 100,4 đồng: tiền máy ghi vẫn ra 200 nếu gộp, nhưng
	# đơn giá khác là hai món hoặc hai mức giá, không được gộp.
	la("lệch đơn giá dù tiền khớp thì không gộp", dc.gop_dong_cung_ma(
		[_dong(1, gia=100), _dong(1, gia=100.4)], (2, 0, 3)), [])
	dung("khác giá 360 và 620", not dc.gia_gop_duoc([_dong(1, gia=360), _dong(1, gia=620)]))
	# Năm dòng 1 x 10,4 máy ghi 10 đồng mỗi dòng, cộng 50; gộp 5 x 10,4 ra 52
	# mà không nắn được đơn giá về 50. Không gộp, không để lệch hai đồng.
	la("gộp mà lệch tiền thì không gộp", dc.gop_dong_cung_ma(
		[_dong(1, gia=10.4, uom="Cái", conversion_factor=1) for _ in range(5)], (2, 0, 3)), [])
	la("khác kho không gộp", dc.gop_dong_cung_ma([_dong(3, warehouse="K1"), _dong(7, warehouse="K2")], (2, 0, 3)), [])
	la("khác mẫu thuế không gộp", dc.gop_dong_cung_ma(
		[_dong(3, item_tax_template="8%"), _dong(7, item_tax_template="10%")], (2, 0, 3)), [])
	la("dòng chưa có mã không gộp", dc.gop_dong_cung_ma([_dong(3, item_code=""), _dong(7, item_code="")], (2, 0, 3)), [])


@ca("v742: câu lõi Duplicate row ... Purchase Receipt Item được nhận ra, cả bản dịch dở")
def _nhan_loi():
	dung("bản tiếng Anh", dc.la_loi_trung_dong("Duplicate row 2 with same Purchase Receipt Item"))
	dung("bản dịch trên site", dc.la_loi_trung_dong("Dòng trùng 2 với cùng Purchase Receipt Item"))
	dung("đơn đặt hàng thì không", not dc.la_loi_trung_dong("Duplicate row 2 with same Purchase Order"))


@ca("v742 Codex #679 P1: dòng Món máy đoán chưa chốt không bị gộp mất dấu chặn ghi sổ")
def _giu_dau_may_doan():
	from vagabond import dvt_mua
	t = To(name="PI", items=[_dong(3), _dong(7, ten="B", vgb_mon_may_doan="CAPHE")])
	t.set("items", t.items)
	truoc = dvt_mua.dong_may_doan_chua_chot(t.items)
	la("trước khi nối: dòng 2 chờ chốt", [i for i, _ in truoc], [2])
	with _gia_lap(_phieu(10)):
		ra = dc._noi(t, ["P0"], True)
	la("không gộp", ra["da_gop"], [])
	la("dấu chờ chốt còn nguyên sau khi nối", [m for _, m in dvt_mua.dong_may_doan_chua_chot(t.items)], ["CAPHE"])
	dung("không trùng", _khong_trung(t))
	# Lời đoán kiểu cũ nằm trong mô tả, dòng chưa có mã thì đã không vào nhóm;
	# dòng có cờ trên ô riêng là đường chính, chốt ở trên.
	dung("dòng chờ chốt không được gộp", not dc.gop_duoc_dong(_dong(7, vgb_mon_may_doan="CAPHE")))


@ca("v742 Codex #679 P2: dòng nối hai đơn mua khác nhau giữ riêng, không chuyển liên kết PO")
def _giu_lien_ket_po():
	t = To(name="PI", items=[_dong(3, purchase_order="PO-A", po_detail="POI-A"),
		_dong(7, ten="B", purchase_order="PO-B", po_detail="POI-B")])
	t.set("items", t.items)
	with _gia_lap(_phieu(3, 7)):
		ra = dc._noi(t, ["P0", "P1"], True)
	la("không gộp", ra["da_gop"], [])
	la("mỗi dòng giữ đúng đơn mua của mình",
		[(d.purchase_order, d.po_detail, d.qty) for d in t.items],
		[("PO-A", "POI-A", 3), ("PO-B", "POI-B", 7)])
	dung("không trùng", _khong_trung(t))
	for o in ("sales_order", "material_request", "batch_no", "is_fixed_asset"):
		dung("dòng có %s không gộp" % o, not dc.gop_duoc_dong(_dong(3, **{o: "X" if o != "is_fixed_asset" else 1})))
	la("khác đơn vị gốc nhà cung cấp không gộp", dc.gop_dong_cung_ma(
		[_dong(3, vgb_dvt_ncc="Kg"), _dong(7, vgb_dvt_ncc="Bao")], (2, 0, 3)), [])
