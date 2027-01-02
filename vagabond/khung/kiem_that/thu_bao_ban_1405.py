"""v1405 ca TÍCH HỢP: cột nhac_lai_luc có thật, lọc và khoá chạy trên MariaDB, người nhận theo vai thật, sổ tin chỉ có dòng trong app.

Đơn, lời gọi, điểm bán, người dùng đều của riêng ca; quét chỉ trong danh sách của ca; không gửi thông báo, không gửi Zalo."""

import json
from unittest.mock import patch

import frappe
from frappe.utils import add_to_date, now_datetime

from vagabond import bao_ban as b, chuong_chat, diem_ban, kenh_zalo, thong_bao
from vagabond import goi_mon_ban as g
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, la

DIEM = "KT1405"
SO = "Vagabond Tin Kenh"


def _tao(dt, **k):
	d = frappe.get_doc(dict({"doctype": dt, "diem": DIEM, "ban": "5", "nonce": "KT1405" + frappe.generate_hash(length=24)}, **k))
	d.flags.ignore_mandatory = True
	d.insert(ignore_permissions=True)
	_DA_TAO.append((dt, d.name))
	return d.name


def _nguoi(*vai):
	u = frappe.get_doc({"doctype": "User", "email": "ban-%s@vi-du.test" % frappe.generate_hash(length=10), "first_name": "Kiểm 1405",
		"send_welcome_email": 0, "roles": [{"role": v} for v in vai]}).insert(ignore_permissions=True)
	_DA_TAO.append(("User", u.name))
	return u.name


@ca("v1405 thật: bàn gọi món, xin tính tiền báo đúng người qua được cửa Tính tiền; quá 3 phút báo lại cả ca một lần; nhóm Zalo đã tích cũng không có dòng nào; đơn không đổi trạng thái")
def _luong():
	bay = now_datetime()
	don = _tao(g.DT, trang_thai=g.TT_CHO, luc=bay, mon=json.dumps([{"ma": "A", "ten": "Trà", "sl": 2, "gia": 1}]))
	nhan = _tao(g.DT, trang_thai=g.TT_NHAN, luc=bay, mon="[]")
	goi = _tao(g.DT_TG, trang_thai=g.TG_CHO, luc=bay, ly_do="Xin tính tiền")
	quan_ly, phu = _nguoi("System Manager"), _nguoi()
	cua_ca, may = [don, nhan, goi], []
	diem = {"ma": DIEM, "quay": DIEM, "ten": "Điểm kiểm", "ten_ngan": "Điểm kiểm", "nhan_vien": [quan_ly, phu]}
	nhom = [{"ten_nhom": "Nhóm giả", "chat_id": "nhom-gia-1405", "bat": 1, "tin_nhan": "bh_goi_mon_tai_ban,bh_khach_can_tro_giup"}]
	co = []

	def bao(loai, chu_de, tieu_de, dong=None, **k):
		"""Cờ kiểm thật giữ BẬT suốt ca, mà cờ này làm kenh_zalo.bao thôi ngay. Kiểm chi_app ở biên gọi rồi chạy thẳng bước ghi
		sổ tin thật với nhóm giả; bước đó không gửi gì ra ngoài."""
		co.append((bool(frappe.flags.vagabond_kiem_that), k["chi_app"]))
		return kenh_zalo._ghi_hop_thu(dict(k, loai=loai, chu_de=chu_de, tieu_de=tieu_de, dong=dong))

	def so():
		ds = frappe.get_all(SO, filters={"nguon": ["in", cua_ca]}, fields=["name", "nguon", "ma_tin", "trang_thai", "chat_id"], order_by="ma_tin")
		_DA_TAO.extend((SO, x.name) for x in ds if (SO, x.name) not in _DA_TAO)
		return [(x.nguon, x.ma_tin, x.trang_thai, x.chat_id or "") for x in ds]

	dung_so = [(don, "bh_goi_mon_tai_ban", kenh_zalo.TRONG_APP, ""), (goi, "bh_khach_can_tro_giup", kenh_zalo.TRONG_APP, "")]
	with patch.object(diem_ban, "theo_ma", lambda m: diem if m == DIEM else None), patch.object(chuong_chat, "_dang_lam", lambda *a: {quan_ly, phu}), \
			patch.object(frappe.db, "commit", lambda *a, **k: None), patch.object(kenh_zalo, "_cac_nhom", lambda: nhom), \
			patch.object(thong_bao, "gui", lambda u, td, than, duong, *a, **k: may.append((u, td, duong)) or {"gui": 1}), patch.object(kenh_zalo, "bao", bao):
		la("báo ngay", (b.rung(b.MON, don), b.rung(b.GIUP, goi), b.rung(b.MON, nhan), may),
			(1, 1, 0, [(quan_ly, "Bàn 5 gọi 2 món", b.DUONG), (quan_ly, "Bàn 5 xin tính tiền", b.DUONG)]))
		la("sổ tin chỉ có dòng trong app", so(), dung_so)
		la("chưa tới 3 phút", b.quet(cua_ca), 0)
		for dt, ten in ((g.DT, don), (g.DT, nhan), (g.DT_TG, goi)):
			frappe.db.set_value(dt, ten, "luc", add_to_date(bay, minutes=-4), update_modified=False)
		may.clear()
		la("quá 3 phút báo lại một lần", (b.quet(cua_ca), b.quet(cua_ca)), (2, 0))
		la("cả ca", sorted(may), sorted((u, t, d) for t in ("Bàn 5 gọi 2 món", "Bàn 5 xin tính tiền") for u, d in ((quan_ly, b.DUONG), (phu, b.DUONG_APP))))
		la("sổ tin không thêm dòng", so(), dung_so)
		la("mọi lời gọi: cờ kiểm còn bật, chỉ vào app", co, [(True, 1)] * 4)
	la("không đổi trạng thái", [frappe.db.get_value(dt, t, "trang_thai") for dt, t in ((g.DT, don), (g.DT, nhan), (g.DT_TG, goi))], [g.TT_CHO, g.TT_NHAN, g.TG_CHO])
