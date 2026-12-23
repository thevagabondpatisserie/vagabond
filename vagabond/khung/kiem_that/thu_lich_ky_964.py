"""v964 Lịch marketing tháng, quý: ca tích hợp THẬT trên ERPNext.

Hỏi điều bản giả không trả lời được: bài hẹn giờ, việc của kế hoạch và bài đã huỷ hiện đúng ngày trên
lịch khi đọc bằng SQL thật, lọc đúng thương hiệu, đúng quyền. Mọi lần
đọc lịch truyền danh sách mã của ca (chi_bai, chi_kh) nên truy vấn không đọc bản ghi có sẵn trên site. Bài của ca chèn thẳng,
không qua bai_dang.tao, vì hàm đó dò trùng giờ với mọi bài đang có."""

import json
import unittest.mock as um

import frappe

from vagabond import bai_dang as bd
from vagabond import ke_hoach_marketing as K
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, la
from vagabond.khung.kiem_that.thu_brief_thiet_ke_949 import _the_gioi
from vagabond.khung.kiem_that.thu_de_xuat_mon_732 import _Doi, _nem


GIO_VANG = ["07:30", "11:30", "19:30"]


def _bai(luc):
	doc = frappe.get_doc({"doctype": bd.DT, "trang_thai": bd.TT_NHAP, "kieu": bd.KIEU_BAI, "hen_luc": luc + ":00",
		"kenh_chon": ",".join(bd.chuan_kenh(bd.KENH_MAC_DINH, bd.KIEU_BAI)), "ban_luu": 1})
	doc.flags.vgb_bai_dang = True
	doc.insert(ignore_permissions=True)
	nen._DA_TAO.append((bd.DT, doc.name))
	return doc.name


def _cam(*a, **k):
	raise AssertionError("ca lịch không được đọc bài ngoài danh sách của ca")


@ca("v964 lịch tháng, quý: bài hẹn giờ lấp ngày trống, bài huỷ trả lại ngày trống, việc và Ngày chính đúng ngày, đúng quyền")
def _lich():
	w = _the_gioi()
	D = "2041-05-16"
	cb, ck = [], []  # mã bài, mã kế hoạch của ca

	def o(xem="thang", moc="2041-05-01", ngay_o=D, hieu=None):
		k = K._lich_ky(xem, moc, hieu, chi_bai=cb, chi_kh=ck)
		return k, [x for x in k["ngay"] if x["ngay"] == ngay_o][0]
	with _Doi(w["ds"]):
		_nem("người không soạn bài không xem được", K.lich_ky, frappe.PermissionError)
	with um.patch("vagabond.kenh_zalo.bao", lambda *a, **k: None), um.patch.object(bd, "gio_vang", lambda: list(GIO_VANG)), \
		um.patch.object(bd, "_bai_khac", _cam), _Doi(w["mkt"]):
		k0, n0 = o()
		la("tháng 5 đủ 31 ngày, ngày của ca đang trống, có giờ điền sẵn", (len(k0["ngay"]), n0["muc"], n0["gio"]), (31, "trong", GIO_VANG[0]))
		bai = _bai("%s 07:30" % D)
		la("bài chưa thuộc danh sách của ca thì truy vấn không đọc tới", (o()[1]["bai"], o()[0]["so_trong"]), ([], k0["so_trong"]))
		cb.append(bai)
		k1, n1 = o()
		la("bài nháp có giờ: ngày thành đang soạn, bớt đúng một ngày trống", (n1["muc"], [b["name"] for b in n1["bai"]], k0["so_trong"] - k1["so_trong"]), ("dang_soan", [bai], 1))
		la("quý hai cũng thấy đúng bài đó", ([b["name"] for b in o("quy", "2041-06-30")[1]["bai"]], len(o("quy")[0]["ngay"])), ([bai], 91))
		la("bài The Vagabond không lấp ngày của Sonneto", (o(hieu="sonneto")[1]["muc"], o(hieu="vagabond")[1]["muc"]), ("trong", "dang_soan"))
		# Codex #947: kín giờ vàng thì không điền lại giờ đã có bài, kể cả khi đang lọc Sonneto.
		for g in GIO_VANG:
			cb.append(_bai("2041-05-17 %s" % g))
		for hieu in (None, "sonneto"):
			g = o(ngay_o="2041-05-17", hieu=hieu)[1]["gio"]
			la("giờ điền sẵn còn trống thật", bd.khung_trong("2041-05-17", GIO_VANG, [g], None), [g])
		k0 = {"so_trong": k0["so_trong"] - 1}
		frappe.db.set_value(bd.DT, bai, "trang_thai", bd.TT_HEN)
		la("đã hẹn giờ thì chắc", o()[1]["muc"], "chac")
		frappe.db.set_value(bd.DT, bai, "trang_thai", bd.TT_HUY)
		la("bài huỷ thì ngày trống lại", (o()[1]["muc"], o()[0]["so_trong"]), ("trong", k0["so_trong"]))
		d = K.tao(json.dumps({"mau": "trong", "ten": "Kế hoạch giả %s" % w["tag"], "ngay": "2041-05-20", "ngan_sach": 0}), w["mkt"], "khoa-lich-964")
		ma = d["name"]
		nen._DA_TAO.append((K.DT, ma))
		K.luu_viec(ma, "", "Việc giả %s" % w["tag"], D, w["mkt"])
		k2, n2 = o()
		la("kế hoạch chưa thuộc danh sách của ca thì không đọc tới", (n2["viec"], o(ngay_o="2041-05-20")[1]["ke_hoach"], k2["ke_hoach_mo"]), ([], [], []))
		ck.append(ma)
		k2, n2 = o()
		la("việc đúng ngày, việc không lấp ngày trống", ([(v["ma"], v["xong"]) for v in n2["viec"]], n2["muc"]), ([(ma, 0)], "trong"))
		la("Ngày chính đúng ô", [x["name"] for x in o(ngay_o="2041-05-20")[1]["ke_hoach"]], [ma])
		la("chọn được để thêm việc", [x["name"] for x in k2["ke_hoach_mo"]], [ma])
		K.huy(ma, "Bỏ kế hoạch giả")
		k3, n3 = o()
		la("kế hoạch huỷ thì việc rời lịch", (n3["viec"], k3["ke_hoach_mo"]), ([], []))
