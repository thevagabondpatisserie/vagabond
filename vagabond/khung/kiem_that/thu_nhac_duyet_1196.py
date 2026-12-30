"""v1196 nhắc duyệt đơn nhân sự và nhận lại máy sau khi ghim app, trên ERPNext THẬT.

Luật bench #592: người, bộ phận, đơn, thiết bị do ca tự tạo; hàm lịch nhận đúng danh sách đơn của ca; vai giám đốc, Kế toán
thay bằng tài khoản giả; không tin nào ra ngoài (thong_bao.gui là bản giả)."""

import datetime
from unittest.mock import patch

import frappe

from vagabond import cham_cong as cc
from vagabond import nhac_duyet_ns as nd
from vagabond import thong_bao as tb
from vagabond import yeu_cau_ns as yc
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_bao_cham_cong_1079 import _tk
from vagabond.khung.kiem_that.thu_cham_hoi_1022 import _dung

_that = cc.quan_ly_cua     # bản thật, vì _dung thay hàm này bằng bản giả


def _don(h, tao, loai="bo_sung", ngay=None, **o):
	d = yc._tao(dict({"loai": loai, "nhan_vien": h.nv[0], "ho_ten": h.ho[0].ho_ten, "bo_phan": h.bp, "ngay": ngay or h.ngay[0], "gio_ra": "21:00",
		"ly_do": "Ca kiểm", "nguoi_gui": "Guest", "cap_can": 1, "trang_thai": yc.CHO_DUYET}, **o))
	nen._DA_TAO.append((yc.DT, d.name))
	frappe.db.set_value(yc.DT, d.name, "creation", tao, update_modified=False)
	return d.name


@ca("v1196 thật: đơn mới báo phụ trách ngay, chạy lại không báo lần hai, 3 giờ nhắc lại, quá 24 giờ mỗi giờ, đêm không rung; gửi hỏng thì lượt sau thử lại; duyệt xong thôi nhắc; đơn của người khác không bị đụng")
def _nhac():
	goi, ket = [], [1]
	gui = lambda u, td, than, duong="/bep", tag=None, nut=None, giu_phut=None: goi.append((u, td, duong)) or {"gui": ket[0]}
	with _dung() as h, patch.object(tb, "gui", gui):
		ql, gd = _tk("Quản lý thử"), _tk("Giám đốc thử")
		h.cd["bo_phan"][h.bp]["phu_trach"] = [ql]
		with patch.object(nd, "_bo_nguoi", lambda: ({gd}, set())):
			ngoai = frappe.db.sql("select count(*), sum(ifnull(nhac_so, 0)) from `tab%s`" % yc.DT)[0]
			a, b = _don(h, "2030-01-07 08:00:00"), _don(h, "2030-01-07 08:01:00", "nghi", tu_ngay=h.ngay[0], den_ngay=h.ngay[0])
			quet = lambda gio, ngay="2030-01-07": (goi.clear(), nd.quet([a, b], "%s %s:00" % (ngay, gio)), len(goi))[1:]
			la("hai đơn một tin", (quet("08:05"), [x[0] for x in goi], goi[0][1]), ((1, 1), [ql], "2 đơn chờ duyệt"))
			dung("mở đúng đơn", goi[0][2] == "/duyet-nhan-su?don=%s" % a)
			la("lượt chạy thứ hai, chưa tới ba giờ, đủ ba giờ", (quet("08:05"), quet("11:04"), quet("11:05")), ((0, 0), (0, 0), (1, 1)))
			la("đêm", quet("23:00"), (0, 0))
			la("quá hạn, rồi mỗi giờ", (quet("08:05", "2030-01-08"), quet("09:00", "2030-01-08"), quet("09:05", "2030-01-08")), ((1, 1), (0, 0), (1, 1)))
			la("ghi số lần", frappe.db.get_value(yc.DT, a, "nhac_so"), 4)
			ket[0] = 0
			with patch.object(nd, "_zalo", lambda *x: "loi"), patch.object(frappe.db, "exists", lambda *x, **k: True):
				la("gửi hỏng", quet("10:05", "2030-01-08"), (0, 1))
			ket[0] = 1
			la("nhớ người gửi hỏng", frappe.db.get_value(yc.DT, a, "nhac_hong"), ql)
			la("lượt sau thử lại, xong thì thôi", (quet("10:15", "2030-01-08"), quet("10:25", "2030-01-08"), frappe.db.get_value(yc.DT, a, "nhac_hong") or ""), ((1, 1), (0, 0), ""))
			la("tin tổng của giám đốc", ((goi.clear(), nd.bao_giam_doc([a, b], "2030-01-08 08:30:00"))[1], [x[:2] for x in goi]), (1, [(gd, "2 đơn quá 24 giờ")]))
			la("chưa quá hạn thì không có tin tổng", nd.bao_giam_doc([a, b], "2030-01-07 08:30:00"), 0)
			frappe.db.set_value(yc.DT, a, "trang_thai", yc.DA_DUYET)
			frappe.db.set_value(yc.DT, b, "trang_thai", yc.TU_CHOI)
			la("đã xử lý", quet("18:00", "2030-01-08"), (0, 0))
			sau = frappe.db.sql("select count(*), sum(ifnull(nhac_so, 0)) from `tab%s` where name not in %%s" % yc.DT, ((a, b),))[0]
			la("đơn khác giữ nguyên", tuple(int(x or 0) for x in sau), tuple(int(x or 0) for x in ngoai))


@ca("v1196 thật: hộp nhắc chỉ có đơn chính mình phải duyệt; giám đốc không bị nhắc đơn đã có người phụ trách; người thường không đọc được đơn của ai; đơn cũ hơn 62 ngày vẫn hiện để duyệt; duyệt cấp 1 xong thì báo ngay cấp 2")
def _hop():
	truoc = frappe.session.user
	with _dung() as h:
		h.bg = cc.luc("%s 08:00:00" % h.ngay[0])
		ql, gd, nv, kt = _tk("Quản lý thử"), _tk("Giám đốc thử"), _tk("Nhân viên thử"), _tk("Kế toán thử")
		h.cd["bo_phan"][h.bp]["phu_trach"] = [ql]
		xua = h.ngay[0] - datetime.timedelta(days=400)
		a = _don(h, h.bg - datetime.timedelta(hours=30), ngay=xua, cap_can=2)
		cua_ql = _don(h, h.bg, nguoi_gui=ql)
		vai = {ql: {"Employee"}, gd: {"Giám đốc"}, nv: {"Employee"}}
		with patch.object(cc, "quan_ly_cua", _that), patch.object(cc, "_vai", lambda u=None: vai.get(u or frappe.session.user, {"Employee"})), \
				patch.object(cc, "_hom_nay", lambda: h.ngay[0]), patch.object(nd, "_bo_nguoi", lambda: ({gd}, set())):
			def cua(u):
				frappe.set_user(u)
				r = nd.cua_toi(chi_ma=[a, cua_ql])
				return r["nhan"], [(x["ma"], x["duyet"], x["han"]["tre"]) for x in r["dong"]]
			try:
				la("quản lý: đơn cũ, đã quá hạn, không có đơn của mình", cua(ql), (1, [(a, 1, 1)]))
				la("giám đốc: chỉ đơn của quản lý gửi", cua(gd), (1, [(cua_ql, 1, 0)]))
				la("người thường", cua(nv), (0, []))
				vai[kt] = {"Accounts Manager"}
				frappe.set_user(kt)
				la("Kế toán: xem và duyệt thay được, nhưng không phải phần mình", sorted((x["ma"] == a, x["duyet"], x["phan_minh"]) for x in yc.lam_ds_duyet(chi_ma=[a, cua_ql])["dong"]), [(False, 1, 0), (True, 1, 0)])
				that = nd._dang_cho
				with patch.object(nd, "_dang_cho", lambda *x, **k: that([a, cua_ql])):
					dem = [yc.dem_cho_duyet()]
					for u in (ql, gd):
						frappe.set_user(u)
						dem.append(yc.dem_cho_duyet())
				la("số đếm: Kế toán, quản lý, giám đốc", dem, [0, 1, 1])
				frappe.set_user(ql)
				la("màn duyệt của quản lý", [(x["ma"], x["phan_minh"]) for x in yc.lam_ds_duyet(chi_ma=[a])["dong"]], [(a, 1)])
				frappe.db.set_value(yc.DT, a, {"nhac_luc": h.bg, "nhac_hong": ql}, update_modified=False)
				frappe.set_user(ql)
				la("duyệt cấp 1", yc.xu_ly(a, "duyet")["tt"], yc.CHO_CAP_2)
				la("chưa nhắc ai ở cấp 2", frappe.db.get_value(yc.DT, a, ["nhac_luc", "nhac_so", "nhac_hong"]), (None, 0, None))
				frappe.set_user(ql)
				la("màn duyệt của quản lý sau cấp 1", [(x["ma"], x["phan_minh"]) for x in yc.lam_ds_duyet(chi_ma=[a])["dong"]], [(a, 0)])
				la("chuyển sang giám đốc", (cua(ql)[1], [x[0] for x in cua(gd)[1]]), ([], [a, cua_ql]))
			finally:
				frappe.set_user(truoc)


@ca("v1196 thật: ghim app ra màn hình chính (mã app mới, cookie máy đã duyệt) thì chấm được ngay, không đẻ thiết bị hay đơn duyệt; không có cookie thì vẫn phải duyệt; cookie của người khác không dùng được")
def _ghim():
	from types import SimpleNamespace as N
	dat = []
	with _dung(so=2) as h:
		cu, moi = h.tb, "g" * 40
		dem = lambda i=0: (frappe.db.count(cc.DT_TB, {"nhan_vien": h.nv[i]}), frappe.db.count(yc.DT, {"nhan_vien": h.nv[i], "loai": "thiet_bi"}))
		a = h.xep(0)
		with patch.object(cc, "_dat_ck_tb", dat.append):
			h.bam(0, "06:00")
			la("máy đầu tự đăng ký, nhớ vào cookie", (dem(), dat), ((1, 0), [cu]))
			h.tb = moi
			with patch.object(cc, "_ck_tb", lambda: cu):
				r = h.bam(0, "14:31")
				la("ghim app: ra ca được", (r["ok"], r.get("lich_ca"), dem()), (1, a, (1, 0)))
				# người thứ hai đã có máy riêng, cầm máy của người thứ nhất
				t2 = frappe.get_doc({"doctype": cc.DT_TB, "nhan_vien": h.nv[1], "ho_ten": "Người hai", "ma": cc.ma_thiet_bi("h" * 40), "trang_thai": "Đã duyệt"})
				t2.flags.vgb_cc_tb = True
				t2.insert(ignore_permissions=True)
				nen._DA_TAO.append((cc.DT_TB, t2.name))
				la("cookie của người khác", cc.chon_ma_tb(moi, cu, frappe.get_all(cc.DT_TB, filters={"nhan_vien": h.nv[1]}, fields=["ma", "trang_thai"]))[2], "moi")
			h.xep(1)
			la("không có cookie: chờ duyệt như cũ", (h.bam(1, "06:00").get("cho_tb"), dem()), (1, (2, 1)))
		for t in (cc.DT_TB, yc.DT):
			nen._DA_TAO.extend((t, x) for x in frappe.get_all(t, filters={"nhan_vien": ["in", h.nv]}, pluck="name"))
		la("không có lượt gọi web thì không vỡ", (cc._ck_tb() if not getattr(frappe.local, "request", None) else "", cc._dat_ck_tb("")), ("", None))
		ghi = []
		with patch.object(frappe.local, "cookie_manager", N(set_cookie=lambda *x, **k: ghi.append((x, k))), create=True):
			cc._dat_ck_tb(cu)
			cc._dat_ck_tb("hỏng")
		la("cookie kín", (len(ghi), ghi[0][0], ghi[0][1]["httponly"], ghi[0][1]["secure"]), (1, (cc.COOKIE_TB, cu), True, True))
