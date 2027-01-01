# -*- coding: utf-8 -*-
"""v1351 trên ERPNext THẬT: bấm Khoá Ra ca, Chỉ nhắc, Tắt ở Giao việc tự động là có tác dụng ngay với việc đã giao, không cần cập
nhật app; việc Gửi giấy bếp tự biết xong. Người, lịch, việc, món phải ghi giấy đều do ca tạo.
"""
import json
from unittest.mock import patch

import frappe

from vagabond import cham_cong as cc, cong_viec as cv, giay_nop, viec_he_thong as ht
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, chu_thu, dung, la
from vagabond.khung.kiem_that.thu_cong_viec_752 import _cv_ca, _viec
from vagabond.khung.kiem_that.thu_viec_he_thong_1163 import _nay, _nguoi_lam, _tu


def _bi_giu(x, ten, chua):
	try:
		x.cham("14:35")
		dung(ten + ": phải bị chặn", False)
	except frappe.ValidationError as e:
		frappe.clear_messages()
		dung("%s: %s" % (ten, e), chua in str(e))
	la(ten + ": chưa ghi Ra ca", frappe.db.get_value(cc.DT_LICH, x.lich, "ra_luc"), None)


@ca("v1351 thật: việc tự thêm đã giao lúc Chỉ nhắc, bấm Khoá thì chưa Ra ca được, bấm Chỉ nhắc lại thì ra được ngay")
def _tu_them():
	with _nguoi_lam(ht.TAT, "kho-khong-co") as x:
		x.cvc["quy_tac"] = [dict(_cv_ca()["quy_tac"][0], chan_ra=0)]
		t = x.the()
		la("chỉ nhắc: việc hiện mà không giữ", (t["tong"], t["con_chan"], t["chan_bat"], [d["chan_ra"] for d in t["ds"]]), (2, 0, 0, [0, 0]))
		la("việc đã giao hai dòng", len(_viec([x.lich])), 2)
		x.cvc["quy_tac"] = cv.doi_che_do(x.cvc["quy_tac"], {"q-kt": cv.NAC_KHOA}, x.nay, "%s 14:30:00" % x.nay)[1]
		_bi_giu(x, "đã khoá", "Còn 2 việc")
		la("màn hiện đang khoá", [d["chan_ra"] for d in x.the()["ds"]], [1, 1])
		x.cvc["quy_tac"] = cv.doi_che_do(x.cvc["quy_tac"], {"q-kt": cv.NAC_NHAC}, x.nay, "%s 14:31:00" % x.nay)[1]
		la("chỉ nhắc lại thì Ra ca được", x.cham("14:35")["loai"], "Ra ca")


@ca("v1351 thật: lưu nút qua màn Cài đặt trên khối cũ có công tắc chung đang tắt: đúng việc bấm thành Khoá, việc kia Chỉ nhắc; tắt rồi đọc lại đúng")
def _luu():
	with nen.singles_rieng(cc.DT_CD):
		q = dict(_cv_ca()["quy_tac"][0], ma="q-" + chu_thu(8), gia_tri=["ca-khong-co"])
		q2 = dict(q, ma="q-" + chu_thu(8))
		frappe.db.set_single_value(cc.DT_CD, {"cong_viec": json.dumps({"cai_dat": {"chan_ra": 0}, "quy_tac": [q, q2]}), "ban_cong_viec": 4})
		nac = lambda: [cv.che_do(z) for z in cv.cai_dat()["quy_tac"]]  # noqa: E731
		la("lên bản mới không tự khoá ai", nac(), [1, 1])
		cv.cai_dat_luu({"che_do": {q["ma"]: 2}}, 4)
		la("khoá một việc", (nac(), cv._ban()), ([2, 1], 5))
		cv.cai_dat_luu(json.dumps({"che_do": {q["ma"]: 0}}), 5)
		la("tắt việc đó", (nac(), cv._ban()), ([0, 1], 6))


def _to(bep, ten, **k):
	d = frappe.get_doc(dict({"doctype": giay_nop.DT, "ngay": _nay(), "ngay_nhan": _nay(), "bep": bep, "loai": "", "ma": "KT1340-" + chu_thu(6), "ten": ten, "mon": "[]"}, **k))
	d.flags.vgb_to_nop = 1
	d.insert(ignore_permissions=True)
	nen._DA_TAO.append((giay_nop.DT, d.name))
	return d.name


@ca("v1351 thật, giấy bếp: Khoá thì còn món chưa có giấy là chưa Ra ca; gửi giấy đủ thì ra được; Chỉ nhắc và Tắt không giữ")
def _giay_bep():
	from vagabond import giay_nop_thuan as T

	bep = "Bếp thử " + chu_thu(6)
	with _nguoi_lam(ht.TAT, "kho-khong-co") as x, patch.object(giay_nop, "_ten_bep", lambda b: bep if b == x.bp else ""), \
			patch.object(giay_nop, "dang_doc_anh", lambda: 1):
		a, b = _to(bep, "Bánh thử A", loai=T.MON), _to(bep, "Bánh thử B", loai=T.MON, nop_luc="%s 10:00:00" % x.nay)
		_to("Bếp khác " + chu_thu(6), "Bánh bếp khác", loai=T.MON)
		la("đang tắt thì không có việc", x.the(), None)
		x.cvc["he_thong"]["giay_bep"] = {"che_do": ht.NHAC, "tu": _tu()}
		t = x.the()
		la("chỉ nhắc", (t["con_chan"], t["ds"][0]["ma"], t["ds"][0]["con"]), (0, "ht:giay_bep", 1))
		x.cvc["he_thong"]["giay_bep"]["che_do"] = ht.KHOA
		_bi_giu(x, "khoá", "Gửi giấy bếp (còn 1 món)")
		la("còn sót đọc ra tên món", ("Bánh thử A" in ht.ten_sot("giay_bep", [a])[0], ht.con_treo("giay_bep", [a, b])), (True, [a]))
		frappe.db.set_value(giay_nop.DT, a, "nop_luc", "%s 14:30:00" % x.nay, update_modified=False)
		la("đủ giấy thì Ra ca được", x.cham("14:35")["loai"], "Ra ca")
		la("hệ thống ghi Xong", {k: v.trang_thai for k, v in _viec([x.lich]).items()}, {"giay_bep": cv.XONG})


@ca("v1351 thật: quầy bán món chưa có số trong bảng thì lúc Ra ca vẫn tính là phải đếm, mà không ghi gì vào bảng (Codex #1420)")
def _ban_them():
	from vagabond import kiem_cuoi_ngay as K, kiem_kho
	from vagabond.khung.kiem_that.thu_dem_banh_ra_ca_1334 import _chay, _dat

	def lam(x, q):
		mon, ten = _dat(x, q)
		doc = lambda: (frappe.db.get_value(kiem_kho.DT, ten, "modified"), frappe.get_all(frappe.get_meta(kiem_kho.DT).get_field("dong").options, filters={"parent": ten}, fields=["ma_hang", "da_ban"], order_by="idx", as_list=True))  # noqa: E731
		truoc = doc()
		la("chưa bán", K.con_phai_dem(q["ma"], x.nay)[0], mon[:2])
		with patch.object(kiem_kho, "da_ban", lambda d, n: {mon[2]: 1}):
			la("bán thêm món thứ ba", K.con_phai_dem(q["ma"], x.nay)[0], mon)
			_bi_giu(x, "bán thêm", "Đếm bánh cuối ngày (còn 3 món)")
		la("bảng giữ nguyên", doc(), truoc)
	_chay(lam)
