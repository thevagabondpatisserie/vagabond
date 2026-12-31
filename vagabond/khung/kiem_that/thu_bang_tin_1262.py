# -*- coding: utf-8 -*-
"""Bench v1262: Bảng thông báo và thưởng bếp nộp giấy, chạy THẬT: ghi tờ đã in một lần, khớp ảnh, hai người giành một tờ, soạn phiếu thưởng nháp
đúng người, đúng tiền, một lần, không vượt trần, không ghi sổ. Người, bộ phận, tờ giấy đều do ca tạo; cài đặt thưởng ở bản riêng."""

import datetime
import json
import uuid
from unittest.mock import patch

import frappe
from frappe.utils import flt, getdate, now_datetime

from vagabond import bang_tin as B, cham_cong as cc, de_nghi_chi as dc, giay_nop as N, giay_nop_thuan as T, ttnb_thuong
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import _DA_TAO, ca, dung, la
from vagabond.khung.kiem_that.thu_nhan_su_them_712 import _nguoi
from vagabond.khung.kiem_that.thu_quyen_bep_lam_764 import _nguoi as _tk


def _chan(nhan, ham, chu=""):
	try:
		ham()
	except (frappe.ValidationError, frappe.PermissionError) as e:
		dung("%s: %s" % (nhan, e), chu in str(e))
	else:
		dung(nhan + ": phải chặn", False)


def _la_ai(u, ham):
	cu = frappe.session.user
	frappe.set_user(u)
	try:
		return ham()
	finally:
		frappe.set_user(cu)


def _don(dt, loc):
	for ten in frappe.get_all(dt, filters=loc, pluck="name", limit_page_length=0):
		if (dt, ten) not in _DA_TAO:
			_DA_TAO.append((dt, ten))


@ca("v1262 thật: in hai lần chỉ một tờ; ảnh khớp thì đã nộp; hai người giành một tờ thì người sau bị chặn; tờ và tin không tạo thẳng qua Desk được")
def _giay():
	bep = "Bếp Giả " + uuid.uuid4().hex[:6]
	a, b = _tk("a1262", ["Employee"]), _tk("b1262", ["Employee"])
	nay = getdate()
	mon = [{"ma": "BTPM-GIA-1", "ten": "Kem giả"}]
	with patch.object(N, "cac_bep", lambda: [bep]), patch.object(N, "bep_cua_toi", lambda: [bep]), patch.object(N, "la_giam_doc", lambda: False), \
			patch.object(T, "ngay_lam", lambda *x: nay):
		for _i in range(2):
			N.ghi_in([{"loai": T.CAN_ME, "ten": "Kem giả", "bep": bep, "mon": mon}, {"loai": T.SO_LENH, "ten": T.TEN_SO_LENH, "bep": bep, "mon": [{"ma": "so_lenh", "ten": "x"}]}], nay)
		_don(N.DT, {"bep": bep})
		to = {t.loai: t.name for t in N.cac_to(nay, nay, [bep])}
		la("hai tờ, in lại không thêm", len(N.cac_to(nay, nay, [bep])), 2)
		la("trên bảng", [(g["bep"], g["xong"], g["tong"]) for g in _la_ai(a, N.cho_bang)], [(bep, 0, 2)])
		_la_ai(a, lambda: N.danh_dau(to[T.CAN_ME], "nhan"))
		_la_ai(b, lambda: _chan("người sau", lambda: N.danh_dau(to[T.CAN_ME], "nhan"), "vừa nhận"))
		_la_ai(b, lambda: _chan("thôi thay người khác", lambda: N.danh_dau(to[T.CAN_ME], "thoi"), "không phải bạn"))
		_la_ai(b, lambda: _chan("nhân viên tự ghi đã nộp", lambda: N.danh_dau(to[T.SO_LENH], "nop"), "quản lý bếp"))
		g = frappe.get_doc({"doctype": N.DT_GIAY, "luc": now_datetime(), "trang_thai": "Đã đọc", "so_anh": 1,
			"kq": json.dumps([{"loai": "can_me", "ngay": nay.strftime("%d/%m"), "ma_btp": "BTPM-GIA-1", "viet": True}])})
		g.flags.vgb_giay_bep = True
		g.insert(ignore_permissions=True)
		_DA_TAO.append((N.DT_GIAY, g.name))
		goc = N.cac_to
		with patch.object(N, "cac_to", lambda tu, den, bep_=None: goc(tu, den, [bep])):
			la("khớp một tờ, chạy lại không khớp nữa", (N.khop_gan_day([g.name]), N.khop_gan_day([g.name])), (1, 0))
		la("lúc nộp là lúc gửi ảnh, có dấu lượt ảnh", frappe.db.get_value(N.DT, to[T.CAN_ME], "giay"), g.name)
		mon = [{"ma": "TP-GIA-%02d" % i, "ten": "Bánh giả %02d" % i} for i in range(15)]
		mot = nay + datetime.timedelta(days=5)
		for _i in range(2):
			N.ghi_so_lenh([(bep, mon[:14]), (bep, mon[14:])], mot)
		_don(N.DT, {"bep": bep})
		trang = [t for t in N.cac_to(nay, nay, [bep]) if t.ngay_nhan == mot]
		la("Sổ lệnh hai trang, in lại vẫn hai tờ", sorted(len(t.mon) for t in trang), [2, 15])
		N.ghi_so_lenh([(bep, [{"ma": "TP-GIA-X", "ten": "Bánh giả mới"}] + mon[:13]), (bep, mon[13:])], mot)
		sau = {t.name: t for t in N.cac_to(nay, nay, [bep]) if t.ngay_nhan == mot}
		t1, t2 = sorted(sau.values(), key=lambda t: -len(t.mon))
		la("phiếu đổi, in lại: vẫn hai tờ, giữ món cả hai bản in", (len(t1.mon), len(t2.mon)), (16, 3))
		luc = now_datetime() + datetime.timedelta(minutes=5)
		anh = [{"loai": "so_lenh", "can_cho": mot.strftime("%d/%m"), "viet": True, "dong": [{"ma": m["ma"], "so": 1} for m in mon[:14]]}]
		la("ảnh trang một bản cũ: chỉ trang một, trang hai vẫn thiếu", T.khop(anh, luc, list(sau.values())), [t1.name])
		la("ảnh gửi trước lúc in thì không tính", T.khop(anh, min(t1.creation, t2.creation) - datetime.timedelta(minutes=1), list(sau.values())), [])
	with patch.object(N, "bep_cua_toi", lambda: []):
		_la_ai(a, lambda: _chan("bếp khác", lambda: N.danh_dau(to[T.SO_LENH], "nhan"), "Không thấy"))
	_chan("tạo tờ thẳng", lambda: frappe.get_doc({"doctype": N.DT, "ngay": nay, "bep": bep}).insert(ignore_permissions=True))
	_chan("tạo tin thẳng", lambda: frappe.get_doc({"doctype": B.DT, "tieu_de": "x"}).insert(ignore_permissions=True))


@ca("v1262 thật: phiếu thưởng nháp đúng người có công, đúng tiền, bấm hai lần một phiếu, huỷ rồi soạn lại được, vượt trần bị chặn, người thường bị chặn, không ghi sổ cái")
def _thuong():
	_hs, nv, bp, _ho = _nguoi("BT" + uuid.uuid4().hex[:5], 3)
	bep = "Bếp Giả " + uuid.uuid4().hex[:6]
	t2 = datetime.date(2001, 3, 5)
	for i in range(5):
		d = frappe.get_doc({"doctype": N.DT, "ngay": t2 + datetime.timedelta(days=i), "bep": bep, "loai": T.CAN_ME, "ten": "Kem giả", "mon": "[]",
			"khoa": "%s-%d" % (bep, i), "nop_luc": datetime.datetime(2001, 3, 5 + i, 18)})
		d.flags.vgb_to_nop = True
		d.insert(ignore_permissions=True)
		_DA_TAO.append((N.DT, d.name))
	goc = frappe.get_all
	so_gl = frappe.db.count("GL Entry")

	def ds(dt, *a, **k):
		# Hai người đầu có công trong tuần, người thứ ba chỉ có lịch.
		if dt == cc.DT_LICH:
			return [frappe._dict(nhan_vien=nv[0], vao_luc="2001-03-05 06:00:00", sua_vao=None), frappe._dict(nhan_vien=nv[1], vao_luc=None, sua_vao="06:00"), frappe._dict(nhan_vien=nv[2], vao_luc=None, sua_vao=None)]
		return goc(dt, *a, **k)

	gd = _tk("gd1262", ["AP Giám đốc"])
	with nen.singles_rieng(N.DT_TH), patch.object(N, "cac_bep", lambda: [bep]), patch.object(N, "_ten_bep", lambda x: bep if x == bp else ""), patch.object(N.frappe, "get_all", ds), \
			patch.object(N, "now_datetime", lambda: datetime.datetime(2001, 3, 12, 9)), patch.object(ttnb_thuong, "nowdate", lambda: "2001-03-12"):
		la("ba người trong bếp", len(N.nguoi_bep([bep])), 3)
		la("bật", _la_ai(gd, lambda: N.luu_thuong(1, str(t2), 2, 50000, 150000, 5))["du_tru"], 300000)
		_la_ai(_tk("nv1262", ["Employee"]), lambda: _chan("người thường xem", N.thuong, "giám đốc"))
		_la_ai(gd, lambda: _chan("tuần sau chưa hết hạn", lambda: N.soan_phieu("2001-03-12"), "chưa hết hạn"))
		luot, that = [], frappe.db.commit
		dem = lambda: (frappe.db.count(dc.DT, {"nguoi_tao": gd}), len(N.cai_dat()["da_soan"]))  # noqa: E731
		with patch.object(frappe.db, "commit", lambda *a, **k: (luot.append(dem()), that(*a, **k))):
			p = _la_ai(gd, lambda: N.soan_phieu(str(t2)))
		la("mỗi lượt ghi: có phiếu thì có dấu tuần, không lúc nào phiếu nằm lại một mình", sorted(set(luot)), [(0, 0), (1, 1)])
		_DA_TAO.append((dc.DT, p["phieu"]))
		doc = frappe.get_doc(dc.DT, p["phieu"])
		la("nháp, đúng loại, chưa vào lương", (doc.trang_thai, doc.loai_nghiep_vu, doc.thang_luong or ""), (dc.TT_NHAP, dc.NV_THUONG, ""))
		la("đúng hai người có công, đúng tiền", sorted((x.nhan_vien, flt(x.so_tien)) for x in doc.cac_khoan), sorted((x, 50000.0) for x in nv[:2]))
		la("bấm lần hai ra đúng phiếu cũ", _la_ai(gd, lambda: N.soan_phieu(str(t2))), {"phieu": p["phieu"], "cu": 1})
		la("màn giám đốc", [(x["dat"] if isinstance(x, dict) and "dat" in x else x["bep"][0]["dat"], x["so_nguoi"], x["da_chi"]) for x in _la_ai(gd, N.thuong)["tuan"]][0], (1, 2, 100000.0))
		frappe.db.set_value(dc.DT, p["phieu"], "trang_thai", dc.TT_HUY)
		p2 = _la_ai(gd, lambda: N.soan_phieu(str(t2)))
		_DA_TAO.append((dc.DT, p2["phieu"]))
		dung("huỷ rồi soạn lại được", p2["cu"] == 0 and p2["phieu"] != p["phieu"])
		frappe.db.set_value(dc.DT, p2["phieu"], "trang_thai", dc.TT_HUY)
		frappe.db.set_single_value(N.DT_TH, "tran", 99999)
		_la_ai(gd, lambda: _chan("vượt trần", lambda: N.soan_phieu(str(t2)), "vượt"))
	la("không ghi sổ cái", frappe.db.count("GL Entry"), so_gl)


@ca("v1262 thật: tin riêng chỉ người nhận và người ghim thấy; quản lý không ghim cho cả công ty hay bộ phận khác, không gỡ tin của giám đốc; gỡ thì mất khỏi bảng mà còn lưu")
def _tin():
	gd, ql, nhan, khac = _tk("gd2-1262", ["Giám đốc"]), _tk("ql1262", ["Employee"]), _tk("nhan1262", ["Employee"]), _tk("khac1262", ["Employee"])
	mai = str(getdate() + datetime.timedelta(days=1))
	khung = {"cong_ty": 1, "bo_phan": [{"ma": "BP-GIA", "ten": "x"}], "nguoi": [{"ma": nhan, "ten": "x", "bo_phan": "x"}]}
	tin = lambda u: sorted(x["ten"] for x in _la_ai(u, B.lay)["to"] if x.get("tin") and x["ten"].startswith("Kiểm 1262"))  # noqa: E731
	with patch.object(B, "khung_ghim", lambda: khung):
		_la_ai(gd, lambda: B.ghim("chung", "nguoi", None, nhan, "Kiểm 1262 riêng", "", mai))
		_la_ai(gd, lambda: B.ghim("chung", "cong_ty", None, None, "Kiểm 1262 chung", "", mai))
	_don(B.DT, {"tieu_de": ["like", "Kiểm 1262%"]})
	la("ai thấy gì", [tin(x) for x in (gd, nhan, khac)], [["Kiểm 1262 chung", "Kiểm 1262 riêng"]] * 2 + [["Kiểm 1262 chung"]])
	_la_ai(khac, lambda: _chan("nhân viên ghim", lambda: B.ghim("chung", "cong_ty", None, None, "x", "", mai), "giám đốc và quản lý"))
	ma = frappe.db.get_value(B.DT, {"tieu_de": "Kiểm 1262 chung"})
	with patch.object(B, "khung_ghim", lambda: dict(khung, cong_ty=0)), patch.object(cc, "quan_ly_cua", lambda *a, **k: (False, {"BP-GIA"}, set())):
		_la_ai(ql, lambda: _chan("quản lý ghim cả công ty", lambda: B.ghim("chung", "cong_ty", None, None, "x", "", mai), "giám đốc ghim"))
		_la_ai(ql, lambda: _chan("quản lý ghim bộ phận khác", lambda: B.ghim("chung", "bo_phan", "BP-KHAC", None, "x", "", mai), "phụ trách"))
		_la_ai(ql, lambda: _chan("quản lý gỡ tin công ty", lambda: B.go(ma), "Không gỡ"))
	_la_ai(gd, lambda: B.go(ma))
	la("đã gỡ", (tin(khac), frappe.db.get_value(B.DT, ma, "go_boi")), ([], gd))
