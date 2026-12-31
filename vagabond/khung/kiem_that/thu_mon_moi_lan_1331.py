# -*- coding: utf-8 -*-
"""Bench v1331: món mới tự lan chạy THẬT: duyệt mã là có thẻ và bảy việc; ba câu hỏi; quyền từng việc; app tự kiểm; nhắc theo bậc, mỗi ngày một lần.
Món, người, bộ phận đều do ca tạo; không gửi gì ra ngoài."""

import datetime
import json
import uuid
from contextlib import contextmanager
from unittest.mock import patch

import frappe
from frappe.utils import getdate

from vagabond import bang_tin as B, cham_cong as cc, de_xuat_mon as dx, mon_moi as M, mon_moi_thuan as T
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_bang_tin_1262 import _chan, _don, _la_ai
from vagabond.khung.kiem_that.thu_de_xuat_mon_732 import _the_gioi
from vagabond.khung.kiem_that.thu_nhan_su_them_712 import _nguoi
from vagabond.khung.kiem_that.thu_quyen_bep_lam_764 import _nguoi as _tk


@contextmanager
def _ca(bp, ql, bao, gui, gd="gd-gia"):
	"""Bộ phận của ca đứng thay bốn bộ phận thật; tin gửi đi ghi vào sổ của ca."""
	frappe.flags.vgb_ca_mon_moi = 1
	cd = dict(cc._cd(), bo_phan={bp: {"phu_trach": [ql]}}, diem=[], quyen={})
	try:
		with patch.object(M, "_phong", lambda: {T.BEP: [], T.THU_MUA: [], T.MARKETING: [], T.SALES: [bp]}), patch.object(cc, "_cd", lambda: cd), patch.object(B, "nguoi_nhan", lambda t: ({}, 0)), \
				patch.object(B, "_bao", lambda ds, t: bao.append(t.name)), patch.object(M, "_gui", lambda tin, the_: gui.append(tin)), patch.object(M, "_giam_doc", lambda: [gd]), \
				patch.object(M, "_tp_khac", lambda: []), patch("vagabond.kenh_zalo.bao_hoac_ghi_loi", lambda *a, **k: None):
			yield
	finally:
		frappe.flags.vgb_ca_mon_moi = None


def _duyet(w, ngay, ten=None, k="cm:12"):
	r = _la_ai(w["nguoi"], lambda: dx.gui(json.dumps({"ten_mon": ten or w["du_lieu"]["ten_mon"], "nhom": w["nhom"], "thanh_phan": "Bột giả; Bơ giả; Kem giả; Mứt giả", "anh": w["du_lieu"]["anh"], "ngay_ban": str(ngay) if ngay else "",
		"cac_size": [{"k": k, "gia_ban": 420000}]})))
	r = _la_ai(w["ke_toan"], lambda: dx.duyet(r["name"], tien_to=w["tien_to"]))
	for x in r["cac_size"]:
		nen._DA_TAO.append(("Item", x["ma_mon"]))
	tin = r["the_mon"]
	_don(B.DT, {"name": tin})
	_don(M.DT, {"tin": tin})
	return r, tin


def _dung_het(d):
	m = d["mon"]
	return {"ten": m["ten"], "tp": m["thanh_phan"].split("; ")[:3], "gia": {"k": m["sizes"][0]["k"], "gia": str(m["sizes"][0]["gia"])}}


@ca("v1331 thật: duyệt mã là thẻ món lên bảng kèm bảy việc đúng hạn; hai phiếu cùng món một thẻ; trả lời đúng cả ba mới thuộc, sai thì mai mới hỏi lại; người đề xuất không phải trả lời")
def _lan():
	w, ngay, bao, gui = _the_gioi(), getdate() + datetime.timedelta(days=10), [], []
	hs, _nv, bp, _ho = _nguoi("MM" + uuid.uuid4().hex[:5], 1)
	with _ca(bp, "x", bao, gui):
		_la_ai(w["nguoi"], lambda: _chan("ngày mở bán đã qua", lambda: dx.gui(json.dumps(dict(w["du_lieu"], ngay_ban=str(getdate() - datetime.timedelta(days=1))))), "đã qua"))
		r, tin = _duyet(w, ngay)
		dung("có thẻ", bool(tin))
		la("báo một lần", bao, [tin])
		t = frappe.db.get_value(B.DT, tin, B.O, as_dict=True)
		la("thẻ đứng tên người đề xuất, hạn là ngày mở bán", (t.ghim_boi, getdate(t.han), t.pham_vi, t.mon), (w["nguoi"], ngay, B.CONG_TY, r["name"]))
		la("bảy việc đếm lùi", [(v.viec, (getdate(v.han) - ngay).days) for v in M._viec(tin)], [(v[0], -v[3]) for v in T.VIEC])
		moc = lambda ma_: next(v for v in M._viec(tin) if v.viec == ma_)  # noqa: E731
		dung("size đầu có ảnh, hệ thống tự đánh dấu", bool(moc("anh").xong_luc and moc("anh").may))
		for x in ("hop_tem", "nem"):
			frappe.db.set_value(M.DT, moc(x).name, {"xong_luc": frappe.utils.now_datetime(), "xong_boi": w["khac"]})
		anh_that = M.da_xong_theo_app
		with patch.object(M, "da_xong_theo_app", lambda v, mon: False if v == "anh" and len(mon["sizes"]) > 1 else anh_that(v, mon)):
			r2, tin2 = _duyet(w, None, k="cm:16")
		la("thêm size: việc theo từng mã mở lại, người đã làm giữ tiếp; việc của cả món giữ nguyên", (bool(moc("anh").xong_luc), bool(moc("hop_tem").xong_luc), moc("hop_tem").nguoi, bool(moc("nem").xong_luc)), (False, False, w["khac"], True))
		frappe.db.set_value(M.DT, moc("nem").name, {"xong_luc": None, "xong_boi": None})
		la("phiếu thứ hai của món không ra thẻ thứ hai, không báo lại", (tin2, bao, frappe.db.count(M.DT, {"tin": tin})), (tin, [tin], 7))
		nv = _tk("nv1331", ["Employee"])
		d = _la_ai(nv, lambda: M.the(tin))
		la("thẻ gom hai size", [(s["ma"], s["gia"]) for s in d["mon"]["sizes"]], [(x["cac_size"][0]["ma_mon"], 420000) for x in (r, r2)])
		la("ảnh có sẵn thì hệ thống tự đánh dấu", [(x["ten"], x["ai"]) for x in d["viec"] if x["xong"]], [("Chụp ảnh món", "Hệ thống tự kiểm")])
		to = lambda u: next(x for x in _la_ai(u, B.lay)["to"] if x.get("tin") == tin)  # noqa: E731
		_la_ai(nv, lambda: B.xem(tin))
		_don(B.DT_XEM, {"tin": tin})
		la("mở đọc mà chưa trả lời thì còn lắc", (to(nv)["lac"], to(nv)["mon"], to(nv)["sua"]), (1, 1, None))
		cau = _la_ai(nv, lambda: M.hoi(tin))["cau"]
		dung("câu hỏi có thành phần và giá, không kèm đáp án", {"tp", "gia"} <= {c["cau"] for c in cau} and "dung" not in json.dumps(cau))
		_la_ai(nv, lambda: _chan("khai là xong mà không trả lời", lambda: B.tra(tin, "xong"), "ba câu hỏi"))
		sai = _la_ai(nv, lambda: M.tra_loi(tin, json.dumps(dict(_dung_het(d), gia={"k": "cm:12", "gia": "1"}))))
		la("sai một câu", (sai["dung"], sai["cau"]["gia"]["dung"], sai["cau"]["tp"]["dung"], to(nv)["lac"], to(nv)["xong"]), (0, 0, 1, 0, 0))
		_la_ai(nv, lambda: _chan("trả lời lại trong ngày", lambda: M.tra_loi(tin, json.dumps(_dung_het(d))), "ngày mai"))
		frappe.db.sql("update `tab%s` set sai_ngay=%%s where tin=%%s" % B.DT_XEM, (getdate() - datetime.timedelta(days=1), tin))
		la("hôm sau lại lắc", to(nv)["lac"], 1)
		dung_ = _la_ai(nv, lambda: M.tra_loi(tin, json.dumps(_dung_het(d))))
		la("đúng cả ba", (dung_["dung"], to(nv)["lac"], to(nv)["chip"]), (1, 0, "Đã thuộc món"))
		la("người đề xuất: không lắc", to(w["nguoi"])["lac"], 0)
		_la_ai(w["nguoi"], lambda: _chan("người đề xuất trả lời", lambda: M.tra_loi(tin, "{}"), "bạn đề xuất"))
		_la_ai(nv, lambda: _chan("người khác dời ngày", lambda: M.doi_ngay(tin, str(ngay)), "dời"))
		moi = ngay + datetime.timedelta(days=5)
		_la_ai(w["ke_toan"], lambda: M.doi_ngay(tin, str(moi)))
		la("dời ngày: hạn việc chưa xong đi theo, việc đã xong giữ nguyên", [(getdate(v.han) - (ngay if v.xong_luc else moi)).days for v in M._viec(tin)], [-v[3] for v in T.VIEC])
		with patch.object(B, "khung_ghim", lambda: {"cong_ty": 1, "bo_phan": [], "nguoi": []}):
			_la_ai(w["nguoi"], lambda: _chan("sửa thẻ như tin thường", lambda: B.ghim("chung", "cong_ty", tieu_de="x", den_ngay=str(ngay), ma=tin), "không sửa ở đây"))


@ca("v1331 thật: lỗi khi ghim thẻ KHÔNG làm hỏng việc Kế toán tạo mã, không để lại thẻ dở")
def _loi():
	w = _the_gioi()
	_hs, _nv, bp, _ho = _nguoi("ML" + uuid.uuid4().hex[:5], 1)
	with _ca(bp, "x", [], []), patch.object(M, "_tu_kiem", side_effect=RuntimeError("giả")), patch.object(frappe, "log_error", lambda *a, **k: None):
		r, tin = _duyet(w, None)
	la("mã vẫn có, thẻ không có", (bool(frappe.db.exists("Item", r["ma_mon"])), r["trang_thai"], tin, frappe.db.count(B.DT, {"mon": r["name"]})), (True, dx.TT_XONG, "", 0))
	with _ca(bp, "x", [], []):
		la("bấm báo cả công ty thì ghim lại được", bool(_la_ai(w["nguoi"], lambda: M.bao_ca_cong_ty(r["name"]))["tin"]), True)
		_don(B.DT, {"mon": r["name"]})
		_don(M.DT, {"tin": frappe.db.get_value(B.DT, {"mon": r["name"]})})
		_la_ai(w["khac"], lambda: _chan("người khác báo thay", lambda: M.bao_ca_cong_ty(r["name"]), "người khác"))


@ca("v1331 thật: việc của bộ phận nào bộ phận đó bấm; quản lý giao; việc app tự kiểm thì không tự khai được; nhắc sáng theo bậc, mỗi ngày một lần, xong rồi thì KHÔNG nhắc")
def _viec():
	from vagabond import ho_so_nhan_su as hs_m

	w, bao, gui = _the_gioi(), [], []
	hs, _nv, bp, _ho = _nguoi("MV" + uuid.uuid4().hex[:5], 2)
	tk = [_tk("mv%d-1331" % i, ["Employee"]) for i in range(2)]
	for h, u in zip(hs, tk):
		frappe.db.set_value(hs_m.DT, h, "nguoi_dung", u)
	ql, ngoai = _tk("qlmv1331", ["Employee"]), _tk("ngoaimv1331", ["Employee"])
	with _ca(bp, ql, bao, gui):
		_r, tin = _duyet(w, getdate())
		ma = {v.viec: v.name for v in M._viec(tin)}
		cua = lambda u: [v.viec for t, v, _t in _la_ai(u, lambda: M.viec_cua(u)) if t.name == tin]  # noqa: E731
		la("chưa ai nhận thì quản lý giữ", (cua(ql), cua(tk[0])), (["nem", "app_giao"], []))
		_la_ai(ngoai, lambda: _chan("bộ phận khác bấm xong", lambda: M.lam(ma["nem"], "xong"), "Sales"))
		_la_ai(tk[0], lambda: _chan("nhân viên giao việc", lambda: M.giao(ma["nem"], tk[1]), "quản lý"))
		_la_ai(ql, lambda: _chan("giao cho người ngoài bộ phận", lambda: M.giao(ma["nem"], ngoai), "trong bộ phận"))
		_la_ai(ql, lambda: M.giao(ma["nem"], tk[1]))
		la("giao đúng một người, báo người đó", (cua(tk[1]), cua(ql), list(gui[-1])), (["nem"], ["app_giao"], [tk[1]]))
		_la_ai(tk[0], lambda: M.lam(ma["app_giao"], "nhan"))
		la("tự nhận", cua(tk[0]), ["app_giao"])
		_la_ai(tk[0], lambda: _chan("bỏ việc không ghi lý do", lambda: M.lam(ma["app_giao"], "bo", " "), "lý do"))
		with patch.object(M, "_phong", lambda: {T.BEP: [], T.THU_MUA: [], T.MARKETING: [bp], T.SALES: [bp]}):
			_la_ai(ql, lambda: _chan("tự khai việc app tự kiểm", lambda: M.lam(ma["bai_dang"], "xong"), "tự đánh dấu"))
		frappe.db.sql("update `tab%s` set han=%%s where name=%%s" % M.DT, (getdate() - datetime.timedelta(days=1), ma["nem"]))
		frappe.db.sql("update `tab%s` set han=%%s where name=%%s" % M.DT, (getdate() - datetime.timedelta(days=3), ma["app_giao"]))
		frappe.db.sql("update `tab%s` set han=%%s where tin=%%s and bo_phan<>'sales'" % M.DT, (getdate() + datetime.timedelta(days=9), tin))
		tinh = M.nhac_sang([tin])
		la("trễ một ngày: người làm và quản lý; trễ ba ngày: thêm giám đốc", sorted(tinh), sorted([tk[0], tk[1], ql, "gd-gia"]))
		dung("giám đốc chỉ nhận việc trễ ba ngày", tinh["gd-gia"][0].startswith("1 việc") and "trễ 3 ngày" in tinh["gd-gia"][1])
		la("chạy lại trong ngày không nhắc nữa", M.nhac_sang([tin]), {})
		_la_ai(tk[1], lambda: M.lam(ma["nem"], "xong"))
		_la_ai(tk[0], lambda: M.lam(ma["app_giao"], "bo", "Chỉ bán tại quầy"))
		frappe.db.sql("update `tab%s` set nhac_ngay=null where tin=%%s" % M.DT, (tin,))
		la("xong hoặc không cần thì không nhắc", M.nhac_sang([tin]), {})
		_la_ai(tk[0], lambda: _chan("bấm xong lần nữa", lambda: M.lam(ma["nem"], "xong"), "vừa có người"))
		_la_ai(tk[1], lambda: M.lam(ma["nem"], "lai"))
		la("bấm nhầm thì mở lại", cua(tk[1]), ["nem"])
		_la_ai(tk[1], lambda: M.lam(ma["nem"], "xong"))
		w2 = _the_gioi()
		_r2, tin2 = _duyet(w2, getdate())
		la("món sau: người lần trước đã làm giữ việc đó", M._Nguoi().lo(next(v for v in M._viec(tin2) if v.viec == "nem")), [tk[1]])
		_la_ai(w["nguoi"], lambda: B.go(tin))
		la("gỡ thẻ thì thôi nhắc", M.nhac_sang([tin]), {})
	la("lịch tự chạy trong ca thì dừng", M.nhac_sang(), {})
	_chan("tạo việc thẳng", lambda: frappe.get_doc({"doctype": M.DT, "khoa": uuid.uuid4().hex, "tin": "x"}).insert(ignore_permissions=True))
