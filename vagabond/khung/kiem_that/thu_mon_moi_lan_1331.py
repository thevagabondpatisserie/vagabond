# -*- coding: utf-8 -*-
"""Bench v1331: món mới tự lan chạy THẬT: duyệt mã là có thẻ và tám việc; ba câu hỏi; quyền từng việc; app tự kiểm; nhắc theo bậc, mỗi ngày một lần.
Món, người, bộ phận đều do ca tạo; không gửi gì ra ngoài."""

import datetime
import json
import uuid
from contextlib import contextmanager
from unittest.mock import patch

import frappe
from frappe.utils import getdate

from vagabond import bang_tin as B, cham_cong as cc, de_xuat_mon as dx, mon_moi as M, mon_moi_thuan as T, size_mon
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
	_don("Vagabond Banh Web", {"ten": size_mon.tach_ten(r["ten_mon"])[0]})
	return r, tin


def _dung_het(d):
	m = d["mon"]
	return {"ten": m["ten"], "tp": m["thanh_phan"].split("; ")[:3], "gia": {"k": m["sizes"][0]["k"], "gia": str(m["sizes"][0]["gia"])}}


@ca("v1331 thật: duyệt mã là thẻ món lên bảng kèm tám việc đúng hạn; hai phiếu cùng món một thẻ; trả lời đúng cả ba mới thuộc, sai thì mai mới hỏi lại; người đề xuất không phải trả lời")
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
		la("tám việc đếm lùi", [(v.viec, (getdate(v.han) - ngay).days) for v in M._viec(tin)], [(v[0], -v[3]) for v in T.VIEC])
		moc = lambda ma_: next(v for v in M._viec(tin) if v.viec == ma_)  # noqa: E731
		dung("size đầu có ảnh, hệ thống tự đánh dấu", bool(moc("anh").xong_luc and moc("anh").may))
		for x in ("hop_tem", "nem"):
			frappe.db.set_value(M.DT, moc(x).name, {"xong_luc": frappe.utils.now_datetime(), "xong_boi": w["khac"]})
		anh_that = M.da_xong_theo_app
		with patch.object(M, "da_xong_theo_app", lambda v, mon: False if v == "anh" and len(mon["sizes"]) > 1 else anh_that(v, mon)):
			r2, tin2 = _duyet(w, None, k="cm:16")
		la("thêm size: việc theo từng mã mở lại, người đã làm giữ tiếp; việc của cả món giữ nguyên", (bool(moc("anh").xong_luc), bool(moc("hop_tem").xong_luc), moc("hop_tem").nguoi, bool(moc("nem").xong_luc)), (False, False, w["khac"], True))
		frappe.db.set_value(M.DT, moc("nem").name, {"xong_luc": None, "xong_boi": None})
		la("phiếu thứ hai của món không ra thẻ thứ hai, không báo lại", (tin2, bao, frappe.db.count(M.DT, {"tin": tin})), (tin, [tin], 8))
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


@ca("v1331 thật: từng việc chỉ đúng bước và phiếu phải mở; Thu mua thấy hộp cùng size đang dùng, tồn, số cần đặt; đưa vào web, soạn bài ghi đúng một lần và đúng quyền; xem bước KHÔNG tạo phiếu nào")
def _buoc():
	from vagabond import bai_dang as D, banh_web as W, mon_moi_buoc as U
	from vagabond.khung.kiem_that import thu_bao_bi_1013 as BB

	w, bao, gui, x = _the_gioi(), [], [], BB._the_gioi()
	hs, _nv, bp, _ho = _nguoi("MB" + uuid.uuid4().hex[:5], 1)
	mk, nv = _tk("mk1331", ["Marketing", "Sales Manager"]), _tk("nvbuoc1331", ["Employee"])
	for h in hs[:1]:
		frappe.db.set_value("Vagabond Ho So Nhan Su", h, "nguoi_dung", nv)
	anh_em = frappe.get_doc({"doctype": "Item", "item_code": "KT1331-" + uuid.uuid4().hex[:8], "item_name": "Bánh Cùng Cỡ %s size 12cm" % w["tag"], "item_group": w["nhom"], "stock_uom": "Cái", "is_stock_item": 1, "is_sales_item": 1})
	anh_em.insert(ignore_permissions=True)
	nen._DA_TAO.append(("Item", anh_em.name))
	hop = BB._mon(x, "Hộp mẫu %s" % w["tag"], **{BB.bb.O_PHAN: "Hộp lớn", BB.bb.O_BANH: anh_em.name, BB.bb.O_IT: 50, "lead_time_days": 4})
	with _ca(bp, mk, bao, gui), patch.object(M, "_phong", lambda: {k: [bp] for k in (T.BEP, T.THU_MUA, T.MARKETING, T.SALES)}), patch.object(W, "_nhac_mot", lambda bg: None):
		_r, tin = _duyet(w, getdate() + datetime.timedelta(days=10))
		ten = w["du_lieu"]["ten_mon"]
		dem = lambda: [frappe.db.count(dt) for dt in ("Material Request", "Vagabond De Xuat Cong Thuc", D.DT, W.DT)]  # noqa: E731
		truoc = dem()
		ma = {v.viec: v.name for v in M._viec(tin)}
		viec = lambda u: {v["ma"]: v for v in _la_ai(u, lambda: M.the(tin))["viec"]}  # noqa: E731
		thay = viec(mk)
		dung("việc nào còn mở cũng có bước", all(v["buoc"] for v in thay.values() if not v["xong"]))
		la("xem bước không tạo phiếu nào", dem(), truoc)
		la("người ngoài bộ phận không thấy bước", [v["buoc"] for v in viec(_tk("la1331", ["Employee"])).values()], [[]] * 8)
		mo = lambda viec_, k: next((b for b in viec(mk)[ma[viec_]]["buoc"] if b["mo"] and b["mo"]["k"] == k), None)  # noqa: E731
		ct = mo("cong_thuc", "dxct_moi")
		la("lập công thức điền sẵn tên và size", (ct["tt"], ct["mo"]["ten"], ct["mo"]["sizes"]), ("thieu", ten, ["12"]))
		b = next(b for b in viec(mk)[ma["hop_tem"]]["buoc"] if b["chu"] == "Hộp mẫu %s" % w["tag"])
		la("hộp của món cùng size, hết hàng", (b["tt"], b["nut"], b["mo"]["mon"][0]["ma"], b["mo"]["mon"][0]["sl"] >= 50), ("thieu", "Yêu cầu mua", hop, True))
		dung("nói rõ hết hàng, nhà cung cấp, hạn đặt", all(c in b["phu"] for c in ("Hết hàng", "giao mất 4 ngày", "Còn 0")) or "Nên đặt thêm" in b["phu"])
		dung("xin bánh nếm đúng món", mo("nem", "xin_banh")["mo"]["mon"] == [_r["cac_size"][0]["ma_mon"]])
		dung("chép cho app giao hàng có tên và giá", ten in mo("app_giao", "chep")["mo"]["chu"] and "420.000" in mo("app_giao", "chep")["mo"]["chu"])

		_la_ai(nv, lambda: _chan("nhân viên không có quyền web", lambda: U.dua_web(ma["web"]), "Marketing"))
		_la_ai(nv, lambda: _chan("nhân viên không có quyền bài đăng", lambda: U.soan_bai(ma["bai_dang"]), "Marketing"))
		_la_ai(mk, lambda: _chan("soạn bài từ việc khác", lambda: U.soan_bai(ma["web"]), "không có bước"))
		for _i in range(2):
			_la_ai(mk, lambda: U.dua_web(ma["web"]))
		khoa = W.khoa_banh(ten)
		_don(W.DT, {"khoa": khoa})
		the_web = frappe.db.get_value(W.DT, {"khoa": khoa}, ["trang_thai", "ma_hang"], as_dict=True)
		la("một thẻ web, khách chưa thấy", (frappe.db.count(W.DT, {"khoa": khoa}), W.hien_duoc(dict(the_web, anh="")), W.tach_dong(the_web.ma_hang)), (1, False, [_r["cac_size"][0]["ma_mon"]]))
		la("đưa rồi thì bước đó xong, mở đúng bánh", (viec(mk)[ma["web"]]["buoc"][0]["tt"], mo("web", "web")["mo"]["khoa"]), ("xong", khoa))
		bai = _la_ai(mk, lambda: U.soan_bai(ma["bai_dang"]))["ma"]
		_don(D.DT, {"name": bai})
		la("bấm lần nữa vẫn bài đó", _la_ai(mk, lambda: U.soan_bai(ma["bai_dang"]))["ma"], bai)
		d = frappe.get_doc(D.DT, bai)
		la("bài nháp có tên món", (d.trang_thai, d.tieu_de, ten in d.y_chinh), (D.TT_NHAP, "Món mới: %s" % ten, True))
		la("nháp thì chưa xong", bool(next(v for v in M._viec(tin) if v.viec == "bai_dang").xong_luc), False)
		frappe.db.set_value(D.DT, bai, "trang_thai", D.TT_HEN)
		la("bài đã duyệt thì hệ thống tự đánh dấu", viec(mk)[ma["bai_dang"]]["xong"], 1)
		hoc = lambda u: [m["xong"] for m in _la_ai(u, M.can_hoc)["mon"] if m["tin"] == tin]  # noqa: E731
		la("Pâtisserie University có bài món mới, người đề xuất thì không", (hoc(nv), hoc(w["nguoi"])), ([0], []))


@ca("v1331 thật: size đầu đã có công thức, thêm size sau: phiếu đã ghi sổ không chặn lối lập phiếu cho size còn thiếu; phiếu còn sửa được thì thêm size vào chính phiếu đó")
def _them_size():
	from vagabond import de_xuat_cong_thuc as D, mon_moi_buoc as U

	w, tag = _the_gioi(), uuid.uuid4().hex[:8]
	ten, ma = "Bánh Hai Cỡ %s" % tag, ["KT1331A-" + tag, "KT1331B-" + tag]
	for m, c in zip(ma, (12, 16)):
		frappe.get_doc({"doctype": "Item", "item_code": m, "item_name": "%s, size %dcm" % (ten, c), "item_group": w["nhom"], "stock_uom": "Cái", "is_stock_item": 1}).insert(ignore_permissions=True)
		nen._DA_TAO.append(("Item", m))
	mon = {"ten": ten, "nhom": w["nhom"], "thanh_phan": "", "anh": "", "sizes": [{"k": "cm:%d" % c, "ngan": "Size %dcm" % c, "ma": m, "gia": 1} for m, c in zip(ma, (12, 16))]}
	# Chỉ dựng dòng dữ liệu để đọc, không ghi sổ công thức nào.
	frappe.get_doc({"doctype": "BOM", "name": "BOM-" + ma[0], "item": ma[0], "docstatus": 1, "is_active": 1}).db_insert()
	p = frappe.get_doc({"doctype": D.DT, "name": "KT1331-" + tag, "ten_banh": ten, "trang_thai": D.TT_XONG, "du_lieu": json.dumps({"sizes": ["12"], "dong": []})})
	p.db_insert()
	_don("BOM", {"item": ["in", ma]})
	_don(D.DT, {"ten_banh": ten})
	nut = lambda: [(b["mo"]["k"], b["mo"].get("sizes")) for b in U._cong_thuc(None, mon, None) if b["mo"]]  # noqa: E731
	la("đã ghi sổ size 12: lập phiếu cho size 16", nut(), [("dxct_moi", ["16"])])
	doi = lambda tt, sizes: frappe.db.set_value(D.DT, p.name, {"trang_thai": tt, "du_lieu": json.dumps({"sizes": sizes, "dong": []})})  # noqa: E731
	doi(D.TT_NHAP, ["12"])
	la("phiếu còn nháp: thêm size vào phiếu đó", nut(), [("dxct", None)])
	doi(D.TT_CHO, ["12"])
	la("phiếu đã gửi chưa có size 16: thêm một phiếu", nut(), [("dxct", None), ("dxct_moi", ["16"])])
	doi(D.TT_CHO, ["12", "16cm"])
	la("phiếu đã gửi đủ size: chỉ chờ duyệt", nut(), [("dxct", None)])
	# Hai người Bếp: một người giữ nháp, người kia nhận việc. Phiếu của người khác thì không mở được nên không đưa nút.
	lap, nhan = _tk("lap1331", ["Employee", "Manufacturing User"]), _tk("nhan1331", ["Employee", "Manufacturing User"])
	frappe.db.set_value(D.DT, p.name, "nguoi_de_xuat", lap)
	_la_ai(nhan, lambda: _chan("phiếu của người khác không mở được", lambda: D.chi_tiet(p.name), "của người khác"))
	la("người khác đã gửi đủ size: chỉ chờ, không nút nào", _la_ai(nhan, nut), [])
	for tt in D.TT_SUA_DUOC:
		doi(tt, ["12", "16"])
		la("nháp của người khác: lập được phiếu của mình", _la_ai(nhan, nut), [("dxct_moi", ["16"])])
		la("người lập thì mở tiếp phiếu đó", _la_ai(lap, nut), [("dxct", None)])
	dung("nói rõ phiếu đang ở ai", any("có phiếu Đề xuất công thức đang" in b["chu"] for b in _la_ai(nhan, lambda: U._cong_thuc(None, mon, None))))
