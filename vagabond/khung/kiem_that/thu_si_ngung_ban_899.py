"""v899 tách Bỏ giá hợp đồng khỏi Ngừng bán: ca tích hợp trên ERPNext thật.

Khách thử do ca tạo; món là món bán có sẵn, chỉ đọc. Bảng quán mới của ca là bảng
tên ngẫu nhiên gắn bằng patch gia_si.bang_quan_moi, bảng gieo trên site không bị
đọc hay sửa. Bản vá v899 chạy với ds_khach = khách của ca nên không đụng dòng giá
thật. Chốt:
  - món có dòng giá riêng đã khoá hạn trước lúc v890 chạy thì bản vá ghi đúng
    một dòng Ngừng bán; chạy lại không thêm; quán không còn thấy món dù bảng quán
    mới có giá;
  - dòng khoá hạn SAU lúc v890 chạy (nút Bỏ giá hợp đồng) không bị chuyển;
  - Ngừng bán bấm hai lần một dòng; Bán lại thì món về giá bảng;
  - gửi giá hợp đồng cho món đang ngừng bị chặn, không ghi phiếu.
Savepoint của nen.py, không commit, không gửi tin (cờ vagabond_kiem_that).
"""
from datetime import timedelta
from unittest.mock import patch

import frappe
from frappe.utils import getdate, today

from vagabond import banh_si as bs
from vagabond import gia_si as gs
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la
from vagabond.khung.kiem_that.thu_banh_si_630 import _khach, _mon_ban_co_ton
from vagabond.khung.kiem_that.thu_gia_si_890 import _bang
from vagabond.patches import v899_ngung_ban_si as va


def _ip(kh, ma, het, sua):
	"""Dòng giá riêng đã khoá hạn tới `het`, mốc sửa `sua` (như nút Thôi bán cũ để lại)."""
	ip = frappe.get_doc({"doctype": "Item Price", "price_list": bs.BANG_GIA, "item_code": ma, "customer": kh, "selling": 1,
		"currency": "VND", "uom": frappe.db.get_value("Item", ma, "stock_uom"), "price_list_rate": 27000,
		"valid_from": str(getdate(het) - timedelta(days=20)), "valid_upto": het})
	ip.insert(ignore_permissions=True)
	_DA_TAO.append((ip.doctype, ip.name))
	frappe.db.set_value("Item Price", ip.name, "modified", sua, update_modified=False)
	return ip.name


def _ngung(kh):
	return frappe.get_all(bs.DT_NGUNG, filters={"khach": kh}, fields=["mon", "dang_ngung", "nguon"])


@ca("v899 bench: bản vá chuyển món Thôi bán cũ (trước v890) sang Ngừng bán, chạy lại không thêm; dòng Bỏ giá hợp đồng sau v890 giữ bán")
def _():
	ma = _mon_ban_co_ton()
	if not ma:
		frappe.throw("Site chưa có món bán để dựng ca Ngừng bán.")
	moi = _bang(gs.KIEU_BA, [{"mon": ma, "gia_1": 33000}])
	hom_qua = str(getdate(today()) - timedelta(days=1))
	moc = str(getdate(today()) - timedelta(days=3)) + " 12:00:00"
	cu = _khach("Khách sỉ kiểm 899 cũ", 0).name
	moi_bo = _khach("Khách sỉ kiểm 899 bỏ giá", 0).name
	_ip(cu, ma, str(getdate(today()) - timedelta(days=5)), str(getdate(today()) - timedelta(days=4)) + " 09:00:00")
	_ip(moi_bo, ma, hom_qua, frappe.utils.now())
	so_dong_that = frappe.db.count(bs.DT_NGUNG, {"khach": ["not in", [cu, moi_bo]]})
	with patch.object(gs, "bang_quan_moi", lambda: moi), patch.object(gs, "bang_muc_san", lambda: None), \
			patch.object(va, "moc_v890", lambda: moc):
		la("trước bản vá quán cũ thấy lại món qua bảng chung", bs.gia_cua_khach(cu).get(ma, {}).get("nguon"), gs.NGUON_CHUNG)
		la("bản vá ghi một dòng", va.nang([cu, moi_bo]), 1)
		la("dòng đúng", [(r.mon, r.dang_ngung) for r in _ngung(cu)], [(ma, 1)])
		la("quán Bỏ giá hợp đồng không bị chuyển", _ngung(moi_bo), [])
		la("chạy lại không thêm", va.nang([cu, moi_bo]), 0)
		la("quán cũ không còn thấy món", ma in bs.gia_cua_khach(cu), False)
		la("quán bỏ giá vẫn trả giá bảng", bs.gia_cua_khach(moi_bo).get(ma, {}).get("nguon"), gs.NGUON_CHUNG)
		dung("màn Giá khách sỉ liệt kê món đã ngừng", [r["ma"] for r in bs.bang_gia(cu)["ngung"]] == [ma])
		# Gửi giá hợp đồng cho món đang ngừng: bị chặn, không ghi phiếu.
		truoc = frappe.db.count(gs.DT_HD, {"khach": cu})
		bi_chan = False
		try:
			bs.luu_gia(cu, ma, 40000)
		except frappe.ValidationError:
			bi_chan = True
		dung("chặn giá hợp đồng món đang ngừng", bi_chan)
		la("không ghi phiếu hợp đồng", frappe.db.count(gs.DT_HD, {"khach": cu}), truoc)
		# Bán lại thì về giá bảng; bản vá chạy lại không ngừng lại món đã Bán lại.
		bs.ban_lai(cu, ma)
		la("bán lại về giá bảng", bs.gia_cua_khach(cu).get(ma, {}).get("nguon"), gs.NGUON_CHUNG)
		la("bản vá không ngừng lại món đã bán lại", va.nang([cu]), 0)
		# Ngừng bán từ màn: bấm hai lần một dòng đang ngừng.
		bs.ngung_ban(moi_bo, ma, "thử")
		bs.ngung_ban(moi_bo, ma, "thử")
		la("hai lần bấm một dòng", [(r.mon, r.dang_ngung) for r in _ngung(moi_bo)], [(ma, 1)])
		la("quán không còn thấy món", ma in bs.gia_cua_khach(moi_bo), False)
	la("dòng Ngừng bán thật giữ nguyên", frappe.db.count(bs.DT_NGUNG, {"khach": ["not in", [cu, moi_bo]]}), so_dong_that)


@ca("v899 bench: execute() của bản vá chạy thật không ngã, kể cả khi chạy hai lần")
def _():
	# Giới hạn vào danh sách rỗng để không đọc hay ghi dòng giá thật.
	goc = va.nang
	with patch.object(va, "nang", lambda ds_khach=None: goc([])):
		la("execute lần 1", va.execute(), 0)
		la("execute lần 2", va.execute(), 0)
	dung("moc_v890 đọc Patch Log không lỗi", va.moc_v890() is None or len(va.moc_v890()) >= 10)
