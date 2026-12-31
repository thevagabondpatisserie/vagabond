"""v1234 máy duyệt đơn nhân sự trên ERPNext THẬT: tăng ca vào bảng công đúng phần quá 8 giờ của cả ngày, đi muộn đúng mức, đổi
điện thoại do máy cũ xác nhận. Cổng kế toán H10.5: chính sách tự duyệt do anh Việt chốt 30/12/2026 (bản 2), giờ tăng ca đọc lại từ
giờ chấm mỗi lần tính nên không vượt số đo được. Luật bench #592: người, ca, thiết bị do ca tự tạo; cài đặt giả qua patch.
"""

import uuid
from unittest.mock import patch

import frappe

from vagabond import cham_cong as cc
from vagabond import doi_may as dm
from vagabond import may_duyet_ns as md
from vagabond import nhac_duyet_ns as nd
from vagabond import tang_ca as tc
from vagabond import yeu_cau_ns as yc
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_cham_hoi_1022 import _dung
from vagabond.khung.kiem_that.thu_tang_ca_957 import _loi


def _giu(nv):
	for d in frappe.get_all(yc.DT, filters={"nhan_vien": nv}, pluck="name"):
		if (yc.DT, d) not in nen._DA_TAO:
			nen._DA_TAO.append((yc.DT, d))


def _tc(h, ma, phut):
	r = tc._gui(h.ho[0], h.cd, cc.dong_lich({"name": ma})[0], phut, "Ca kiểm")
	_giu(h.nv[0])
	return r


def _ca(h, i, vao, ra, **o):
	return h.xep(i, vao_luc="%s %s:00" % (h.ngay[i], vao), ra_luc="%s %s:00" % (h.ngay[i], ra), **o)


@ca("v1234 thật: đủ 8 giờ thì máy duyệt ngay và vào bảng công; vào trễ thì chỉ duyệt phần quá 8 giờ; chưa đủ thì trả lại, gửi lại mới tới người; sửa giờ sau duyệt thì bảng công và mức tháng tự giảm")
def _tang_ca():
	with _dung(may_duyet_don=1) as h:
		h.bg = cc.luc("%s 22:00:00" % h.ngay[2])
		a, b, c = _ca(h, 0, "06:00", "15:30"), _ca(h, 1, "06:40", "15:30"), _ca(h, 2, "07:00", "15:30")
		r = _tc(h, a, 60)
		la("duyệt ngay", (r["viec"], r["cau"], h.don(a, "tang_ca")[0].trang_thai, h.tinh(a)["tc_phut"]), (md.DUYET, "Đã duyệt tăng ca 1 giờ.", yc.DA_DUYET, 60))
		r = _tc(h, b, 60)
		la("vào trễ 40 phút", (r["viec"], r["phut"], h.tinh(b)["tc_phut"]), (md.DUYET, 15, 15))
		la("mức tháng", tc._da_dung(h.nv[0], h.ngay[0])[0], 75)
		r = _tc(h, c, 60)
		la("chưa đủ 8 giờ", (r["viec"], h.don(c, "tang_ca")[0].trang_thai, h.tinh(c).get("tc_phut")), (md.TRA, yc.TU_CHOI, None))
		dung("nói rõ lý do", "chưa quá 8 giờ" in r["cau"])
		r = _tc(h, c, 60)
		la("gửi lại thì tới người", (r["viec"], h.don(c, "tang_ca")[1].trang_thai), (md.NGUOI, yc.CHO_DUYET))
		d = h.don(c, "tang_ca")[1].name
		frappe.db.set_value(yc.DT, d, "nguoi_gui", "Guest")
		dung("người cũng không duyệt vượt giờ thật", "Cả ngày làm thật" in _loi(yc.xu_ly, d, "duyet"))
		frappe.db.set_value(cc.DT_LICH, a, "sua_vao", "%s 06:35:00" % h.ngay[0])
		la("sửa giờ vào: bảng công và mức tháng cùng giảm", (h.tinh(a)["tc_phut"], tc._da_dung(h.nv[0], h.ngay[0], cho=False)[0]), (15, 30))


@ca("v1234 thật: hai ca một ngày dùng chung một quỹ; đọc riêng một ca vẫn đúng; quá 2 giờ một ngày thì về người; người phụ trách từ chối đơn máy duyệt thì hết tăng ca và máy không duyệt lại")
def _quy():
	with _dung(may_duyet_don=1) as h:
		h.bg = cc.luc("%s 22:30:00" % h.ngay[2])
		a = _ca(h, 0, "06:00", "15:00")
		b = _ca(h, 0, "15:30", "21:30", ca=1, gio_vao="15:30", gio_ra="21:00")
		_tc(h, a, 30)
		r = _tc(h, b, 30)
		la("làm 14 giờ 30: quá 12 giờ một ngày", r["viec"], md.NGUOI)
		c = _ca(h, 1, "06:00", "17:00")
		la("quá 2 giờ", (_tc(h, c, 150)["viec"], h.don(c, "tang_ca")[0].trang_thai), (md.NGUOI, yc.CHO_DUYET))
		e = _ca(h, 2, "06:00", "15:30")
		_tc(h, e, 60)
		ma = h.don(e, "tang_ca")[0].name
		frappe.db.set_value(yc.DT, ma, "nguoi_gui", "Guest")
		dong = {x["ma"]: x for x in yc.lam_ds_duyet(chi_ma=[ma])["dong"]}
		la("màn có nút từ chối và lý do máy duyệt", (dong[ma]["bo_duyet"], dong[ma]["tu_duyet"].startswith(md.DAU_DUYET), dong[ma]["duyet"]), (1, True, 0))
		yc.xu_ly(ma, "tu_choi", "Ca kiểm")
		la("hết tăng ca", (h.don(e, "tang_ca")[0].trang_thai, h.tinh(e).get("tc_phut")), (yc.TU_CHOI, None))
		la("gửi lại thì tới người", _tc(h, e, 60)["viec"], md.NGUOI)


@ca("v1234 thật: xin đi muộn trước giờ vào ca thì máy duyệt hai lần đầu trong tháng, lần ba về người; đơn người khác, tin gộp sáng hôm sau đếm đúng")
def _muon():
	with _dung(may_duyet_don=1) as h:
		ds = [h.xep(i) for i in range(3)]
		gui = lambda ma, loai, p: yc._gui(h.ho[0], loai, {"lich_ca": ma, "so_phut": p, "ly_do": "Ca kiểm"}, "%s 05:00:00" % h.ngay[0])
		with patch.object(yc, "kiem_gui", lambda *a, **k: ""):
			mot = gui(ds[0], "di_muon", 15)
			_giu(h.nv[0])
			la("bấm Gửi lần nữa: trả lại đúng đơn đã duyệt", (gui(ds[0], "di_muon", 15)["ma"] == mot["ma"], frappe.db.count(yc.DT, {"nhan_vien": h.nv[0]})), (True, 1))
			tt = [mot["tt"], gui(ds[1], "ve_som", 30)["tt"], gui(ds[2], "di_muon", 15)["tt"]]
		_giu(h.nv[0])
		la("hai lần cộng chung", tt, [yc.DA_DUYET, yc.DA_DUYET, yc.CHO_DUYET])
		don = frappe.get_all(yc.DT, filters={"nhan_vien": h.nv[0]}, pluck="name")
		frappe.db.set_value(yc.DT, {"name": ["in", don]}, "nguoi_gui", "Guest", update_modified=False)
		tin = []
		with patch("vagabond.thong_bao.gui", lambda *a, **k: tin.append(a) or {"gui": 1}):
			mai = frappe.utils.add_days(frappe.utils.nowdate(), 1)
			la("một tin gộp hai đơn", (md.bao_gop(don, "%s 09:00:00" % mai), [x[:2] for x in tin]), (1, [("Administrator", "Hệ thống đã duyệt 2 đơn")]))


@ca("v1234 thật: điện thoại mới gửi đơn, chỉ điện thoại cũ xác nhận được; đúng thì máy mới dùng ngay, máy cũ ngưng; không phải thì vẫn chờ người; đổi lần hai trong 90 ngày thì về người")
def _doi_may():
	with _dung(may_duyet_don=1) as h:
		tag, tb = uuid.uuid4().hex[:6], h.tb
		h.xep(0)
		h.bam(0, "05:58")
		moi, ba = "m" * 20 + tag, "k" * 20 + tag
		tt = lambda x: frappe.db.get_value(cc.DT_TB, {"nhan_vien": h.nv[0], "ma": cc.ma_thiet_bi(x)}, "trang_thai")
		h.tb = moi
		h.bg = None
		r = h.bam(0, "14:31")
		_giu(h.nv[0])
		don = frappe.get_all(yc.DT, filters={"nhan_vien": h.nv[0], "loai": "thiet_bi"}, fields=yc.F)
		la("chưa chấm được, có câu chỉ mở máy cũ", (r.get("cho_tb"), "điện thoại cũ" in r["chu"], len(don), don[0].thong_tin), (1, True, 1, dm.CHO_MAY_CU))
		luc = cc.luc(don[0].creation)
		la("chưa rung người duyệt", nd.quet([don[0].name], str(luc.date()) + " %s" % luc.strftime("%H:%M:%S")), 0)
		tra = lambda dung, may, bg=luc, ma=None: dm._tra_loi(h.ho[0], ma or don[0].name, dung, may, bg)
		dung("máy mới không tự xác nhận", "điện thoại cũ" in _loi(tra, 1, moi))
		dung("quá 30 phút", "quá 30 phút" in _loi(tra, 1, tb, luc + frappe.utils.datetime.timedelta(minutes=31)))
		la("máy cũ có thẻ hỏi, máy mới không", (dm.cho_man(h.ho[0], "dung", h.cd, luc)["ma"], dm.cho_man(h.ho[0], "cho", h.cd, luc)), (don[0].name, None))
		tra(0, tb)
		la("không phải tôi: vẫn chờ người, hết hỏi", (frappe.db.get_value(yc.DT, don[0].name, ["trang_thai", "thong_tin"]), tt(moi), dm.cho_man(h.ho[0], "dung", h.cd, luc)),
			((yc.CHO_DUYET, dm.KHONG_PHAI), "Chờ duyệt", None))
		frappe.db.set_value(yc.DT, don[0].name, "thong_tin", dm.CHO_MAY_CU, update_modified=False)
		la("đúng", (tra(1, tb)["xong"], frappe.db.get_value(yc.DT, don[0].name, "trang_thai"), tt(moi), tt(tb)), (1, yc.DA_DUYET, "Đã duyệt", dm.DA_THAY))
		la("bấm lại", tra(1, moi)["xong"], 0)
		h.tb = ba
		r = h.bam(0, "14:35")
		_giu(h.nv[0])
		la("lần hai trong 90 ngày: không hỏi máy cũ", (r.get("cho_tb"), r["chu"]), (1, cc.CAU_DA_GUI_TB))
		h.tb = tb
		r = h.bam(0, "14:40")
		_giu(h.nv[0])
		la("quay lại máy đã nhường: gửi duyệt, không đẻ thêm bản ghi máy", (r.get("cho_tb"), tt(tb), frappe.db.count(cc.DT_TB, {"nhan_vien": h.nv[0]})), (1, "Chờ duyệt", 3))
