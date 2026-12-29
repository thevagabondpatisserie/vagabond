"""v956 Tìm khách sỉ: ca tích hợp THẬT trên ERPNext. Hỏi điều bản giả không trả lời được: quyền theo vai thật,
cột số điện thoại duy nhất, để trống nhiều quán vẫn được, câu lọc và đếm chạy trên MariaDB, nhắc hẹn, bản vá.

Dữ liệu giả của riêng ca; hàm lịch nhận danh sách quán của ca; tin Zalo thay bằng hàm ghi lại."""

import json
import random
import unittest.mock as um

import frappe

from vagabond import tim_khach_si as T
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_brief_thiet_ke_949 import _nguoi, _the_gioi
from vagabond.khung.kiem_that.thu_de_xuat_mon_732 import _Doi, _nem


def _so_gia():
	"""Số di động giả, chưa quán nào hay khách nào mang."""
	while True:
		so = "0900%06d" % random.randrange(10 ** 6)
		if not frappe.db.exists(T.DT, {"sdt": so}) and not frappe.db.exists("Customer", {"vgb_si_sdt": so}):
			return so


def _o(w, **x):
	return json.dumps(dict({"ten": "Quán giả %s" % w["tag"], "kieu": T.KIEU[0], "khu_vuc": "Khu giả", "ngay_hen": frappe.utils.add_days(frappe.utils.nowdate(), 1), "phu_trach": w["sale"]}, **x))


def _tao(w, khoa, **x):
	with _Doi(w["mkt"]):
		d = T.tao(_o(w, **x), khoa)
	if not d.get("da_co"):
		nen._DA_TAO.append((T.DT, d["name"]))
	return d


def _dem_that(tag):
	return frappe.db.sql("select count(*), coalesce(sum(ban_luu), 0) from `tab%s` where ten not like %%s" % T.DT, ("%" + tag + "%",))[0]


@ca("v956 tìm khách sỉ: thêm quán, số trùng bị chặn, ghi lần liên hệ, nhắc hẹn, lọc và đếm, đúng quyền")
def _luong():
	w, tin = _the_gioi(), []
	w["sale"] = _nguoi(w["tag"], "sales", ["Sales User"])
	that, hn, so = _dem_that(w["tag"]), frappe.utils.nowdate(), _so_gia()
	with um.patch("vagabond.kenh_zalo.bao", lambda *a, **k: tin.append((k.get("ma_tin"), k.get("nguoi_giu")))):
		with _Doi(w["khac"]):
			_nem("người ngoài không mở được", T.danh_sach, frappe.PermissionError)
			_nem("người ngoài không thêm được", lambda: T.tao(_o(w), "khoa-956-0"), frappe.PermissionError)
		_nem("không giao cho người không mở được màn", lambda: _tao(w, "khoa-956-1", phu_trach=w["khac"]), frappe.ValidationError)
		d = _tao(w, "khoa-956-2", sdt=so, uoc_mua="5.000.000")
		ma = d["name"]
		la("mới thêm", (d["trang_thai"], d["sdt"], d["uoc_mua"], d["si"]), (T.TT_CHUA, so, 5000000, {}))
		la("báo người được giao", tin, [("mkt_khach_si_hen", [[w["sale"]]])])
		la("bấm hai lần vẫn một quán", _tao(w, "khoa-956-2", sdt=so)["name"], ma)
		_nem("cùng số, viết kiểu khác vẫn chặn", lambda: _tao(w, "khoa-956-3", sdt="+84 " + so[1:]), frappe.ValidationError)
		hai = _tao(w, "khoa-956-4")["name"]
		_tao(w, "khoa-956-5")
		with um.patch.object(T, "_chan_trung", side_effect=[None, frappe.ValidationError("trùng")]):
			_nem("hai người thêm cùng lúc: cột duy nhất chặn", lambda: _tao(w, "khoa-956-6", sdt=so), frappe.ValidationError)
		_nem("ghi thẳng bị chặn", lambda: frappe.get_doc(T.DT, ma).save(ignore_permissions=True), Exception)
		with _Doi(w["sale"]):
			_nem("còn theo phải có ngày hẹn", lambda: T.lien_he(ma, T.TT_LH, "đang nghĩ", "", "khoa-lan-1"), frappe.ValidationError)
			d = T.lien_he(ma, T.TT_THU, "xin bánh thử", hn, "khoa-lan-1")
			la("ghi xong", (d["trang_thai"], d["ngay_hen"], len(d["nhat_ky"]), d["nhat_ky"][0]["kq"]), (T.TT_THU, hn, 2, T.TT_THU))
			la("bấm hai lần vẫn một lần liên hệ", len(T.lien_he(ma, T.TT_THU, "xin bánh thử", hn, "khoa-lan-1")["nhat_ky"]), 2)
			la("bản cũ không ghi đè", T.sua(ma, 1, _o(w, ten="Đè %s" % w["tag"])).get("xung_dot"), 1)
			d = T.sua(ma, d["ban_luu"], _o(w, sdt=so, khu_vuc="Khu khác", ngay_hen=hn, uoc_mua=5000000))
			la("sửa được", (d["khu_vuc"], d["trang_thai"]), ("Khu khác", T.TT_THU))
			_nem("đổi sang số của quán khác bị chặn", lambda: T.sua(hai, T.chi_tiet(hai)["ban_luu"], _o(w, sdt=so)), frappe.ValidationError)
			k = T.danh_sach("mo", "toi", tim=w["tag"])
			la("quán tới hẹn đứng đầu", (len(k["ds"]), k["ds"][0]["name"], k["ds"][0]["con_ngay"]), (3, ma, 0))
			la("đếm và ước mua", (k["dem_tt"]["mo"], k["dem_tt"][T.TT_THU], k["dem_hen"]["toi_hen"], k["dem_hen"]["7_ngay"], k["dem_ai"]["toi"], k["uoc"]), (3, 1, 1, 2, 3, 5000000))
			la("lọc tới hẹn", [r["name"] for r in T.danh_sach("mo", hen="toi_hen", tim=w["tag"])["ds"]], [ma])
			la("tìm theo số có khoảng trắng", [r["name"] for r in T.danh_sach("mo", tim="%s %s" % (so[:4], so[4:]))["ds"]], [ma])
			dem = lambda tt: len(T.danh_sach(tt, tim=w["tag"])["ds"])
			la("chọn nhiều, loại trừ, nhóm Đang theo ghép với trạng thái khác, mã lạ bị bỏ", [dem(T.TT_THU + "|" + T.TT_CHUA), dem("!" + T.TT_THU), dem("!mo"),
				dem("mo|" + T.TT_DAT), dem("!mo|" + T.TT_DAT), dem("la' or 1=1")], [3, 2, 0, 3, 0, 3])
			la("chữ có dấu phần trăm tìm đúng nghĩa đen", T.danh_sach("", tim="%")["ds"], [])
		la("Việc cần làm của người giữ", [x["ma"] for x in T.viec(w["sale"], ["Sales User"])], [ma])
		la("người khác không có", T.viec(w["mkt"], ["Marketing"]), [])
		tin.clear()
		la("nhắc một người một tin", (T.nhac_hen([ma, hai]), tin), (1, [("mkt_khach_si_hen", [[w["sale"]]])]))
		dung("còn hẹn thì tin còn gửi", T.con_mo("hen:" + w["sale"]) and T.con_mo("%s|%s" % (ma, w["sale"])))
		with _Doi(w["sale"]):
			d = T.lien_he(ma, T.TT_DAT, "chốt mua", "", "khoa-lan-2")
			la("đã đặt thì thôi hẹn", (d["trang_thai"], d["ngay_hen"]), (T.TT_DAT, ""))
		la("đã đặt thì thôi nhắc", (T.nhac_hen([ma]), T.con_mo("hen:" + w["sale"]), T.con_mo("%s|%s" % (ma, w["sale"]))), (0, False, False))
		with _Doi(w["sale"]):
			la("liên hệ lại thì mở lại", T.lien_he(ma, T.TT_LH, "hỏi đặt thêm", hn, "khoa-lan-3")["trang_thai"], T.TT_LH)
	kh = frappe.get_doc({"doctype": "Customer", "customer_name": "Khách giả %s" % w["tag"], "customer_type": "Individual", "customer_group": frappe.db.get_value("Customer Group", {"is_group": 0}, "name")})
	kh.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Customer", kh.name))
	frappe.db.set_value("Customer", kh.name, {"vgb_si_web": 1, "vgb_si_sdt": so})
	with _Doi(w["mkt"]):
		la("báo số đã là khách sỉ", T.chi_tiet(ma)["si"], {"khach": kh.customer_name})
	la("quán thật giữ nguyên", _dem_that(w["tag"]), that)


@ca("v956 bản vá execute() tích tin khách sỉ tới hẹn cho nhóm giả có mốc, chạy lại không đổi, nhóm thật không bị đụng")
def _ban_va():
	from vagabond import kenh_zalo
	from vagabond.patches import v956_tin_khach_si as v
	loc = {"parenttype": "Vagabond Settings", "parentfield": "zalo_nhom"}
	that = {r.name: r.tin_nhan for r in frappe.get_all("Vagabond Kenh Zalo", filters=loc, fields=["name", "tin_nhan"], limit_page_length=0)}
	moc = kenh_zalo.TIN_MOC[v.TIN_MOI[0]]
	ten = []
	for i, tn in enumerate((moc, "kt_kiem_ke_lech")):
		d = frappe.get_doc(dict(doctype="Vagabond Kenh Zalo", parent="Vagabond Settings", idx=900 + i, ten_nhom="Nhóm kiểm 956 số %d" % i, tin_nhan=tn, bat=0, **loc))
		d.name = "KIEM956-" + frappe.generate_hash(length=8)
		d.db_insert()
		ten.append(d.name)
	goc = frappe.get_all

	def chi_nhom_ca(dt, *a, **k):
		if dt == "Vagabond Kenh Zalo":
			k = dict(k, filters=dict(k.get("filters") or {}, name=["in", ten]))
		return goc(dt, *a, **k)

	with um.patch.object(frappe, "get_all", side_effect=chi_nhom_ca):
		la("nhóm có mốc được tích", v.execute(), 1)
		la("chạy lại không đổi", v.execute(), 0)
	la("tích đúng tin", [frappe.db.get_value("Vagabond Kenh Zalo", n, "tin_nhan") for n in ten],
		["%s, mkt_khach_si_hen" % moc, "kt_kiem_ke_lech"])
	sau = {r.name: r.tin_nhan for r in frappe.get_all("Vagabond Kenh Zalo", filters=dict(loc, name=["not in", ten]), fields=["name", "tin_nhan"], limit_page_length=0)}
	dung("nhóm thật giữ nguyên", sau == that)
