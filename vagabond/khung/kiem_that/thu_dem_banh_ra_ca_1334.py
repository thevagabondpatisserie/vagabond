# -*- coding: utf-8 -*-
"""v1334 trên ERPNext THẬT: chưa đếm hết bánh trong tủ thì người về sau cùng ở quầy chưa Ra ca được; đếm xong, tắt công tắc hay
báo kẹt thì ra được. Đọc lúc Ra ca không dựng bảng, không ghi số đếm.

Người, lịch, quầy, món, bảng kiểm đều do ca tạo; danh sách điểm bán, cài đặt thay bằng bản của ca nên không chạm bảng thật.
"""
import json
from unittest.mock import patch

import frappe
from frappe.utils import add_days

from vagabond import cham_cong as cc, cong_viec as cv, diem_ban, ho_so_nhan_su as hs_m, kiem_cuoi_ngay as K, kiem_kho, viec_he_thong as ht
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, chu_thu, dung, la
from vagabond.khung.kiem_that.thu_bao_bi_sx_1015 import _mon
from vagabond.khung.kiem_that.thu_cong_thuc_hop_1073 import _nhom
from vagabond.khung.kiem_that.thu_cong_viec_752 import _viec
from vagabond.khung.kiem_that.thu_viec_he_thong_1163 import _nay, _nguoi_lam, _tu
from vagabond import nhan_banh as nb


def _dat(x, q):
	"""Bảng kiểm quầy của ca: hai món có bánh, một món không có số nào."""
	mon = [_mon("Bánh 1334 %s %s" % (i, chu_thu()), _nhom(nb.GOC_HANG)) for i in "abc"]
	doc = kiem_kho._lay_hoac_tao(q["ma"], x.nay)
	nen._DA_TAO.append((kiem_kho.DT, doc.name))
	for m, n in zip(mon, (4, 2, 0)):
		doc.append("dong", {"ma_hang": m, "ten_banh": m, "nhap_1": n, "theo_doi": 1})
	doc.save(ignore_permissions=True)
	return mon, doc.name


def _bi_giu(x, ten, so):
	try:
		x.cham("14:35")
		dung(ten + ": phải bị chặn", False)
	except frappe.ValidationError as e:
		frappe.clear_messages()
		dung("%s: %s" % (ten, e), "Đếm bánh cuối ngày (còn %d món)" % so in str(e))
	la(ten + ": chưa ghi Ra ca", frappe.db.get_value(cc.DT_LICH, x.lich, "ra_luc"), None)


def _chay(lam):
	with _nguoi_lam(ht.NHAC, "kho-khong-co") as x:
		q = {"ma": "K" + chu_thu(6).upper(), "ten": "Quầy thử 1334", "ten_ngan": "Quầy thử 1334", "co_quay": 1, "quay": 1, "bat": 1, "nhan_vien": [frappe.session.user]}
		frappe.db.set_value(hs_m.DT, x.hs, "nguoi_dung", frappe.session.user, update_modified=False)
		x.cvc["he_thong"] = dict(ht.lay({}), dem_banh={"che_do": ht.KHOA, "tu": _tu()})
		with patch.object(diem_ban, "ds", lambda chi_bat=False: [q]), patch.object(kiem_kho, "da_ban", lambda d, n: {}):
			lam(x, q)


@ca("v1334 thật: còn món chưa đếm thì chưa Ra ca, chốt ngày sớm cũng không thoát; mở lại, đếm đủ kể cả ghi 0 thì ra được, 10 điểm")
def _giu():
	def lam(x, q):
		mon, ten = _dat(x, q)
		truoc = frappe.db.get_value(kiem_kho.DT, ten, "modified")
		_bi_giu(x, "chưa đếm", 2)
		la("đọc lúc Ra ca không ghi vào bảng", frappe.db.get_value(kiem_kho.DT, ten, "modified"), truoc)
		the = x.the()
		la("thẻ: bấm vào là mở đúng tấm, đúng ngày", (the["con_chan"], the["chan_bat"], the["ds"][0]["mo"]), (1, 1, {"loai": "dem_banh", "ma": "%s|%s" % (q["ma"], x.nay)}))
		K.luu_dem(q["ma"], x.nay, json.dumps([{"ma": mon[0], "so": {"kiem_tay": 4}}]))
		_bi_giu(x, "đếm một món", 1)
		nen._DA_TAO.append((kiem_kho.DT, kiem_kho.ten_phieu(q["ma"], add_days(x.nay, 1))))
		kiem_kho.chot(q["ma"], x.nay, dong_y_som=1)
		_bi_giu(x, "chốt ngày khi chưa đếm", 1)
		kiem_kho.mo_lai(q["ma"], x.nay)
		K.luu_dem(q["ma"], x.nay, json.dumps([{"ma": mon[1], "so": {"kiem_tay": 0}}]))
		kiem_kho.chot(q["ma"], x.nay, dong_y_som=1)
		la("đếm đủ thì Ra ca được", x.cham("14:35")["loai"], "Ra ca")
		la("máy ghi Xong", {k: v.trang_thai for k, v in _viec([x.lich]).items()}, {"dem_banh": cv.XONG})
	_chay(lam)


@ca("v1334 thật: tắt công tắc là thôi giữ; báo kẹt thì ra được, còn sót đọc ra tên nơi, tên món; hôm sau đếm bù thành Xong muộn")
def _loi_ra():
	def lam(x, q):
		mon, _ten = _dat(x, q)
		x.cvc["he_thong"]["dem_banh"]["che_do"] = ht.TAT
		la("tắt thì không còn việc", x.the(), None)
		x.cvc["he_thong"]["dem_banh"]["che_do"] = ht.KHOA
		_bi_giu(x, "bật lại", 2)
		la("báo kẹt", cv.danh_dau("ht:dem_banh", "khong", "Tủ khoá chưa mở được")["viec"]["k"], "khong")
		la("Ra ca được", x.cham("14:35")["loai"], "Ra ca")
		v = _viec([x.lich])["dem_banh"]
		sot = ht.doc_ma(frappe.db.get_value(cv.DT, v.name, "gia_tri"))
		la("còn sót hai món", (v.trang_thai, len(sot), ht.con_treo("dem_banh", sot)), (cv.KHONG, 2, sot))
		la("quản lý đọc tên, không đọc mã", ht.ten_sot("dem_banh", sot[:1]), ["Quầy thử 1334 %s/%s: %s" % (x.nay[8:10], x.nay[5:7], frappe.db.get_value("Item", mon[0], "item_name"))])
		K.luu_dem(q["ma"], x.nay, json.dumps([{"ma": m, "so": {"kiem_tay": 1}} for m in mon[:2]]))
		la("đếm bù thì hết sót", ht.con_treo("dem_banh", sot), [])
	_chay(lam)


@ca("v1334 thật: bản vá bật khoá đếm bánh trên cài đặt đang có, giữ việc khác; quản lý đã tắt thì chạy lại không bật lên")
def _ban_va():
	from vagabond.patches import v1334_dem_banh_giu_ra_ca as bv

	with nen.singles_rieng(cc.DT_CD):
		cu = {"chot_ket": {"che_do": 2, "tu": _tu()}, "nhan_hang": {"che_do": 0, "tu": _tu()}}
		frappe.db.set_single_value(cc.DT_CD, {"cong_viec": json.dumps({"cai_dat": {"chan_ra": 0}, "he_thong": cu}), "ban_cong_viec": 4})
		bv.execute()
		x = cv.cai_dat()["he_thong"]
		la("bật khoá, việc khác giữ nguyên", ([x[m]["che_do"] for m in ("dem_banh", "chot_ket", "nhan_hang")], x["dem_banh"]["tu"][:10], cv._ban()), ([2, 2, 0], _nay(), 5))
		la("tắt qua màn Cài đặt", cv.cai_dat_luu({"he_thong": {"dem_banh": 0}}, 5)["cv"]["he_thong"]["dem_banh"]["che_do"], 0)
		bv.execute()
		la("chạy lại không bật", (cv.cai_dat()["he_thong"]["dem_banh"]["che_do"], cv._ban()), (0, 6))
