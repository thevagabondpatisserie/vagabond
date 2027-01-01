"""v1364 ca TÍCH HỢP: cột bao_nhom_luc có thật, lọc và khoá chạy trên MariaDB, nhóm Zalo nhận đúng một tin khi quá số phút của điểm.

Đơn, lời gọi, điểm bán đều của riêng ca; quét chỉ trong danh sách của ca; không gửi thông báo, không ghi tin Zalo thật."""

import json
from unittest.mock import patch

import frappe
from frappe.utils import add_to_date, now_datetime

from vagabond import bao_ban as b, bao_tien_quay, diem_ban, kenh_zalo, thong_bao
from vagabond import goi_mon_ban as g
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, la

DIEM = "KT1364"


def _tao(dt, **k):
	d = frappe.get_doc(dict({"doctype": dt, "diem": DIEM, "ban": "5", "nonce": "KT1364" + frappe.generate_hash(length=24)}, **k))
	d.flags.ignore_mandatory = True
	d.insert(ignore_permissions=True)
	_DA_TAO.append((dt, d.name))
	return d.name


@ca("v1364 thật: bàn gọi món và xin tính tiền thì điện thoại báo ngay, chưa nhắn nhóm; quá 3 phút thì mỗi việc một tin; quầy đã nhận thì không tin; đơn không đổi trạng thái")
def _luong():
	bay = now_datetime()
	don = _tao(g.DT, trang_thai=g.TT_CHO, luc=bay, mon=json.dumps([{"ma": "A", "ten": "Trà", "sl": 2, "gia": 1}]))
	nhan = _tao(g.DT, trang_thai=g.TT_NHAN, luc=bay, mon="[]")
	goi = _tao(g.DT_TG, trang_thai=g.TG_CHO, luc=bay, ly_do="Xin tính tiền")
	cua_ca, may, zalo = [don, nhan, goi], [], []
	diem = [{"ma": DIEM, "ten": "Điểm kiểm", "ten_ngan": "Điểm kiểm", "phut_bao_nhom": 3}]
	hong = [1]

	def bao(*a, **k):
		"""Cờ kiểm thật tắt kenh_zalo.bao, nên ghi thẳng dòng sổ thật (Trong app, không gửi đi). Lần đầu giả ghi hỏng."""
		if hong:
			hong.pop()
			return None
		t = kenh_zalo._them_dong(dict(k, loai=a[0], chu_de=a[1]), a[2], {"ten_nhom": "Chuông trong app"}, kenh_zalo.khoa_tin(k["khoa"], "app"), kenh_zalo.TRONG_APP)
		_DA_TAO.append(("Vagabond Tin Kenh", t))
		zalo.append((a[2], k["nguon"]))

	with patch.object(diem_ban, "ds", lambda *a, **k: diem), patch.object(diem_ban, "theo_ma", lambda m: diem[0] if m == DIEM else None), \
			patch.object(bao_tien_quay, "_nguoi", lambda d: ["quay-1364@vi-du.test"]), patch.object(frappe.db, "commit", lambda *a, **k: None), \
			patch.object(thong_bao, "gui", lambda *a, **k: may.append(a[1]) or {"gui": 1}), patch.object(kenh_zalo, "bao", bao):
		la("điện thoại", (b.rung(b.MON, don), b.rung(b.GIUP, goi), b.rung(b.MON, nhan), may), (1, 1, 0, ["Bàn 5 gọi 2 món", "Bàn 5 xin tính tiền"]))
		la("chưa tới 3 phút", (b.quet(cua_ca), zalo), (0, []))
		for dt, ten in ((g.DT, don), (g.DT, nhan), (g.DT_TG, goi)):
			frappe.db.set_value(dt, ten, "luc", add_to_date(bay, minutes=-4), update_modified=False)
		la("quá 3 phút: một tin ghi hỏng thì lượt sau báo lại, rồi thôi", (b.quet(cua_ca), b.quet(cua_ca), b.quet(cua_ca)), (1, 1, 0))
		la("nhóm", sorted(zalo, key=lambda x: x[1] != don), [("Bàn 5 gọi 2 món · Điểm kiểm, chờ 4 phút, chưa ai nhận", don), ("Bàn 5 xin tính tiền · Điểm kiểm, chờ 4 phút, chưa ai tới bàn", goi)])
	la("không đổi trạng thái", [frappe.db.get_value(dt, t, "trang_thai") for dt, t in ((g.DT, don), (g.DT, nhan), (g.DT_TG, goi))], [g.TT_CHO, g.TT_NHAN, g.TG_CHO])
