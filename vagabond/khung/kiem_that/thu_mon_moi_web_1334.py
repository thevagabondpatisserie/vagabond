# -*- coding: utf-8 -*-
"""Bench v1334: món mới tự lên web, Bếp xác nhận dị ứng, giữ Ra ca khi chưa gửi công thức, chạy THẬT. Món, người, bộ phận, thẻ web đều do ca tạo."""

import datetime
import json
import uuid
from unittest.mock import patch

import frappe
from frappe.utils import getdate, now_datetime

from vagabond import an_toan_mon as at, bang_tin as B, banh_web as W, cham_cong as cc, cong_viec as cv, de_xuat_cong_thuc as D, de_xuat_mon as dx, mon_moi as M, mon_moi_buoc as U, mon_moi_thuan as T, mon_moi_web as MW, viec_he_thong as ht
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_bang_tin_1262 import _chan, _don, _la_ai
from vagabond.khung.kiem_that.thu_de_xuat_mon_732 import _the_gioi
from vagabond.khung.kiem_that.thu_mon_moi_lan_1331 import _ca
from vagabond.khung.kiem_that.thu_nhan_su_them_712 import _nguoi
from vagabond.khung.kiem_that.thu_quyen_bep_lam_764 import _nguoi as _tk

DU = {"cau_vi": "Kem giả nhẹ, bơ giả thơm.", "di_ung": "sua,trung", "moc_han": "hoan_thien", "han_gio": 48, "bao_quan": "mat"}


def _gui(w, ngay, **them):
	r = _la_ai(w["nguoi"], lambda: dx.gui(json.dumps(dict({"ten_mon": w["du_lieu"]["ten_mon"], "nhom": w["nhom"], "thanh_phan": "Bột giả; Kem giả", "anh": w["du_lieu"]["anh"], "ngay_ban": str(ngay),
		"cac_size": [{"k": "cm:12", "gia_ban": 420000}, {"k": "cm:16", "gia_ban": 620000}]}, **them))))
	r = _la_ai(w["ke_toan"], lambda: dx.duyet(r["name"], tien_to=w["tien_to"]))
	for x in r["cac_size"]:
		nen._DA_TAO.append(("Item", x["ma_mon"]))
	_don(B.DT, {"name": r["the_mon"]})
	_don(M.DT, {"tin": r["the_mon"]})
	_don(W.DT, {"khoa": W.khoa_banh(w["du_lieu"]["ten_mon"])})
	return r, r["the_mon"]


def _moi_phong(bp):
	return patch.object(M, "_phong", lambda: {k: [bp] for k in (T.BEP, T.THU_MUA, T.MARKETING, T.SALES)})


def _web(w):
	return frappe.db.get_value(W.DT, {"khoa": W.khoa_banh(w["du_lieu"]["ten_mon"])}, "*", as_dict=True)


def _den_ngay(tin):
	frappe.db.set_value(B.DT, tin, "han", getdate())


@ca("v1334 thật: có mã là có thẻ web điền sẵn mà khách CHƯA thấy; thiếu dị ứng hay chưa tới ngày thì KHÔNG bật; Bếp xác nhận đủ, tới ngày thì bật đúng một lần; Marketing ẩn rồi thì KHÔNG bật lại")
def _tu_bat():
	w, bao, gui, doi = _the_gioi(), [], [], []
	hs, _nv, bp, _ho = _nguoi("MW" + uuid.uuid4().hex[:5], 1)
	ql, mk, la_ = _tk("qlmw1334", ["Employee"]), _tk("mkmw1334", ["Marketing", "Sales Manager"]), _tk("lamw1334", ["Employee"])
	with _ca(bp, ql, bao, gui), _moi_phong(bp), patch("vagabond.indexnow.bao_doi", lambda *a: doi.append(a)):
		r, tin = _gui(w, getdate() + datetime.timedelta(days=3), anh_web=1, **DU)
		ma = {v.viec: v for v in M._viec(tin)}
		bg, mon = _web(w), M.du_lieu(r["name"])
		la("thẻ web có đủ hai mã, vị, thành phần, ảnh, hẹn ngày", (W.tach_dong(bg.ma_hang), bg.mo_ta, W.tach_dong(bg.tang), len(W.doc_anh(bg.anh)), getdate(bg.tu_bat_ngay)),
			([x["ma_mon"] for x in r["cac_size"]], DU["cau_vi"], ["Bột giả", "Kem giả"], 1, getdate() + datetime.timedelta(days=3)))
		la("khách chưa thấy", (W.hien_duoc(bg), doi), (False, []))
		la("Marketing hết nợ, Bếp còn phải xác nhận", (bool(ma["web"].xong_luc), bool(ma["an_toan"].xong_luc)), (True, False))
		viec = lambda k: next(v for v in M._viec(tin) if v.viec == k)  # noqa: E731
		anh = bg.anh
		frappe.db.set_value(W.DT, bg.name, "anh", "")
		MW.quet([tin])
		la("Marketing xoá ảnh trước ngày bán: việc web mở lại, còn bị nhắc", (bool(viec("web").xong_luc), viec("web").may, bool(_web(w).tu_bat_ngay)), (False, 0, True))
		frappe.db.set_value(W.DT, bg.name, "anh", anh)
		MW.quet([tin])
		la("thêm lại ảnh thì tự xong", bool(viec("web").xong_luc), True)
		the_web = lambda: next(v for v in _la_ai("Administrator", lambda: M.the(tin))["viec"] if v["ma"] == ma["web"].name)  # noqa: E731
		la("xong mà chờ ngày bật: vẫn có nút Không cần và lời hẹn", (the_web()["xong"], the_web()["hen"], any("tự bật ngày" in b["chu"] for b in the_web()["buoc"])), (1, 1, True))
		_la_ai(la_, lambda: _chan("người ngoài bộ phận huỷ hẹn", lambda: M.lam(ma["web"].name, "bo", "x"), "Marketing"))
		_la_ai("Administrator", lambda: M.lam(ma["web"].name, "bo", "Chưa muốn đưa lên web"))
		MW.quet([tin])
		la("huỷ hẹn: lịch chạy lại KHÔNG hẹn lại", (_web(w).tu_bat_ngay, viec("web").bo, the_web()["hen"]), (None, "Chưa muốn đưa lên web", 0))
		_la_ai("Administrator", lambda: M.lam(ma["web"].name, "lai"))
		la("đổi ý thì hẹn lại", (bool(_web(w).tu_bat_ngay), bool(viec("web").xong_luc)), (True, True))
		la("người ngoài Bếp khai thì chưa ghi vào món", [at.doc_mon(x)["tt"]["moc"] for x in M_ma(mon)], [None, None])
		_den_ngay(tin)
		la("tới ngày mà Bếp chưa xác nhận thì không bật", (MW.quet([tin]), W.hien_duoc(_web(w))), ([], False))

		gui_ = lambda **k: U.luu_an_toan(ma["an_toan"].name, json.dumps(dict(DU, **k)))  # noqa: E731
		_la_ai(la_, lambda: _chan("người ngoài bộ phận xác nhận", gui_, "Bếp"))
		_la_ai(ql, lambda: _chan("thiếu hạn", lambda: gui_(han_gio=0), "Chọn đủ"))
		_la_ai(ql, lambda: _chan("sai việc", lambda: U.luu_an_toan(ma["web"].name, "{}"), "không có bước"))
		with patch.object(at, "di_ung_mon", lambda m: {"co": ["gluten"], "chua_gan": []}):
			_la_ai(ql, lambda: _chan("bỏ nhóm công thức đang có", gui_, "Gluten"))
		d = _la_ai(ql, gui_)
		dung("việc của Bếp tự xong", next(v for v in d["viec"] if v["ma"] == ma["an_toan"].name)["xong"] == 1)
		chu = [at.chu_cho_khach(x) for x in M_ma(mon)]
		dung("khách đọc được dị ứng, bảo quản ở mọi size", all("Sữa" in json.dumps(c, ensure_ascii=False) and c["bao_quan"] for c in chu))
		x = M_ma(mon)[0]
		cu = at.doc_mon(x)["tt"]
		at.ghi_mon(x, {"moc": cu["moc"], "bao_quan": cu["bao_quan"], "chang": {"chinh": 48}})
		la("màn khác lưu không làm mất phần Bếp đã xác nhận", at.doc_mon(x)["tt"]["co_xn"], ["trung", "sua"])

		frappe.db.set_value(B.DT, tin, "han", getdate() + datetime.timedelta(days=1))
		la("đủ mà chưa tới ngày thì không bật", MW.quet([tin]), [])
		_den_ngay(tin)
		gia = frappe.db.get_value("Item", x, "standard_rate")
		frappe.db.set_value("Item", x, "standard_rate", 0)
		la("một size mất giá thì không bật", MW.quet([tin]), [])
		frappe.db.set_value("Item", x, "standard_rate", gia)
		la("đủ và tới ngày thì bật", (MW.quet([tin]), W.hien_duoc(_web(w)), len(doi)), ([mon["ten"]], True, 1))
		la("chạy lại không bật lần hai", (MW.quet([tin]), len(doi)), ([], 1))
		bg = _web(w)
		_la_ai(mk, lambda: W.luu(khoa=bg.khoa, anh=json.dumps(W.doc_anh(bg.anh)), mo_ta=bg.mo_ta, tang=bg.tang, trang_thai=W.DA_AN))
		la("Marketing ẩn thì để ẩn", (MW.quet([tin]), _web(w).trang_thai), ([], W.DA_AN))
	la("lịch tự chạy trong ca thì dừng", MW.quet(), [])


def M_ma(mon):
	return [s["ma"] for s in mon["sizes"]]


@ca("v1334 thật: người đề xuất là Bếp thì dị ứng, hạn, bảo quản ghi thẳng; kênh không bán thì việc đó không cần, KHÔNG có thẻ web; thẻ món cũ thiếu việc thì bù đủ; gỡ thẻ thì bỏ hẹn")
def _bep_khai():
	w, ngay = _the_gioi(), getdate() + datetime.timedelta(days=4)
	hs, _nv, bp, _ho = _nguoi("MX" + uuid.uuid4().hex[:5], 1)
	with _ca(bp, "x", [], []), _moi_phong(bp), patch("vagabond.ho_so_nhan_su.bo_phan_cua_tk", lambda u: bp):
		r, tin = _gui(w, ngay, kenh_ban="quay", **DU)
		v = {x.viec: x for x in M._viec(tin)}
		la("Bếp đã khai là xong", (bool(v["an_toan"].xong_luc), v["an_toan"].may), (True, 1))
		la("chỉ bán tại quầy", (v["web"].bo, v["app_giao"].bo, _web(w)), (MW.KHONG_BAN["web"], MW.KHONG_BAN["app_giao"], None))
		frappe.db.delete(M.DT, {"name": v["an_toan"].name})
		MW.quet([tin])
		la("bù đúng việc còn thiếu", sorted(x.viec for x in M._viec(tin)), sorted(x[0] for x in T.VIEC))
		_la_ai("Administrator", lambda: M.lam(v["web"].name, "lai"))
		dung("đổi ý bán trên web thì hẹn lại", bool(_web(w) and _web(w).tu_bat_ngay))
		la("chưa có ảnh đăng web thì khách không thấy, Marketing còn việc", (W.hien_duoc(_web(w)), bool(next(x for x in M._viec(tin) if x.viec == "web").xong_luc)), (False, False))
		MW.bo_hen(set(), [_web(w).khoa])
		la("bỏ hẹn", _web(w).tu_bat_ngay, None)


@ca("v1334 thật: bánh cũ Marketing đã ẩn mà thêm size mới thì KHÔNG tự bật, không đổi mô tả cũ")
def _banh_cu():
	w = _the_gioi()
	ten = w["du_lieu"]["ten_mon"]
	cu = frappe.get_doc({"doctype": W.DT, "khoa": W.khoa_banh(ten), "ten": ten, "trang_thai": W.DA_AN, "ma_hang": "KT-CU", "mo_ta": "Mô tả cũ", "dua_luc": now_datetime() - datetime.timedelta(days=90)})
	cu.insert(ignore_permissions=True)
	_don(W.DT, {"khoa": cu.khoa})
	with _ca("x", "x", [], []):
		_r, tin = _gui(w, getdate(), anh_web=1, **DU)
		MW.quet([tin])
		bg = _web(w)
		la("giữ nguyên", (bg.trang_thai, bg.mo_ta, bg.tu_bat_ngay, len(W.tach_dong(bg.ma_hang))), (W.DA_AN, "Mô tả cũ", None, 3))


@ca("v1334 thật: tới hạn mà chưa gửi phiếu công thức thì giữ Ra ca ĐÚNG người phụ trách, không giữ người khác; gửi đủ size là thôi; Kế toán chỉ bị giữ bởi phiếu gửi từ hôm trước")
def _giu():
	w = _the_gioi()
	hs, _nv, bp, _ho = _nguoi("MC" + uuid.uuid4().hex[:5], 1)
	ql, nv = _tk("qlmc1334", ["Employee"]), _tk("nvmc1334", ["Employee"])
	frappe.db.set_value("Vagabond Ho So Nhan Su", hs[0], "nguoi_dung", nv)
	nay, tu = str(getdate()), str(now_datetime() - datetime.timedelta(minutes=5))[:19]
	with _ca(bp, ql, [], []), _moi_phong(bp):
		r, tin = _gui(w, getdate() + datetime.timedelta(days=5))
		v = next(x for x in M._viec(tin) if x.viec == "cong_thuc")
		doc = lambda u, vai=(), bo_phan="Bếp", ngay=nay, moc=tu: (ht._cong_thuc_moi(frappe._dict(user=u, nay=ngay, vai=set(vai), bo_phan=bo_phan, the=[tin]), moc) or {}).get("con")  # noqa: E731
		la("tới hạn: chỉ quản lý Bếp", (doc(ql), doc(nv), doc(w["khac"])), ([v.name], None, None))
		la("mở đúng thẻ món", ht._cong_thuc_moi(frappe._dict(user=ql, nay=nay, vai=set(), bo_phan="Bếp", the=[tin]), tu)["mo"], {"loai": "mon_moi", "ma": tin})
		la("chưa tới hạn, hay việc có từ trước lúc bật", (doc(ql, ngay=str(getdate() - datetime.timedelta(days=1))), doc(ql, moc=str(now_datetime() + datetime.timedelta(hours=1))[:19])), (None, None))
		_la_ai(nv, lambda: M.lam(v.name, "nhan"))
		la("đã có người nhận thì giữ người nhận", (doc(nv), doc(ql)), ([v.name], None))
		la("còn treo", ht.con_treo("cong_thuc_moi", [v.name]), [v.name])
		phieu = "KT1334-" + uuid.uuid4().hex[:8]
		frappe.get_doc({"doctype": D.DT, "name": phieu, "ten_banh": w["du_lieu"]["ten_mon"], "trang_thai": D.TT_CHO, "du_lieu": json.dumps({"sizes": ["12"], "dong": []})}).db_insert()
		_don(D.DT, {"name": phieu})
		dat = lambda **k: frappe.db.set_value(D.DT, phieu, k, update_modified=False)  # noqa: E731
		la("phiếu thiếu một size thì vẫn giữ", doc(nv), [v.name])
		for tt in (D.TT_CHO, D.TT_XONG):
			dat(loai=D.LOAI_DIEU_CHINH, du_lieu=json.dumps({"sizes": [], "dong": []}), trang_thai=tt)
			la("phiếu điều chỉnh công thức cũ không thay cho phiếu của size còn thiếu", (doc(nv), ht.con_treo("cong_thuc_moi", [v.name])), ([v.name], [v.name]))
		dat(loai=D.LOAI_MOI)
		dat(du_lieu=json.dumps({"sizes": ["12", "16"], "dong": []}), trang_thai=D.TT_NHAP)
		la("phiếu còn nháp thì vẫn giữ", doc(nv), [v.name])
		dat(trang_thai=D.TT_CHO)
		la("gửi đủ thì thôi", (doc(nv), ht.con_treo("cong_thuc_moi", [v.name])), (None, []))
		kt = lambda **k: doc(w["ke_toan"], ["VGB - Quản lý công thức"], **dict({"bo_phan": "Kế toán - KT"}, **k))  # noqa: E731
		la("phiếu gửi trong ngày không giữ Kế toán", kt(), None)
		dat(modified=now_datetime() - datetime.timedelta(days=1))
		la("phiếu từ hôm trước giữ Kế toán giá thành, không giữ người cùng vai ở bộ phận khác hay kế toán khác", (kt(), kt(bo_phan="Bếp"), doc(w["khac"], bo_phan="Kế toán - KT")), ([phieu], None, None))
		la("còn treo", ht.con_treo("cong_thuc_moi", [phieu]), [phieu])
		dat(trang_thai=D.TT_TRA)
		la("trả lại thì Kế toán xong, Bếp lại phải làm", (kt(), ht.con_treo("cong_thuc_moi", [phieu]), doc(nv)), (None, [], [v.name]))
		_la_ai(nv, lambda: M.lam(v.name, "bo", "Món mua ngoài"))
		la("bấm không cần thì thôi giữ", (doc(nv), ht.con_treo("cong_thuc_moi", [v.name])), (None, []))


@ca("v1334 thật: bản vá chỉ bật khoá cho việc Công thức món mới, việc khác giữ nguyên; quản lý đã tắt thì chạy lại KHÔNG bật lại")
def _ban_va():
	from vagabond.patches import v1334_giu_ra_ca_cong_thuc as bv

	with nen.singles_rieng(cc.DT_CD):
		cu = {"cai_dat": {"chan_ra": 0}, "he_thong": {"chot_ket": {"che_do": 0, "tu": "2026-12-28 10:00:00"}, "nhan_hang": {"che_do": 2, "tu": "2026-12-28 10:00:00"}}}
		frappe.db.set_single_value(cc.DT_CD, {"cong_viec": json.dumps(cu), "ban_cong_viec": 4})
		bv.execute()
		x = cv.cai_dat()["he_thong"]
		la("bật một việc", ([x[m]["che_do"] for m in ("cong_thuc_moi", "chot_ket", "nhan_hang", "thu_mua")], x["cong_thuc_moi"]["tu"][:10], cv._ban()), ([2, 0, 2, 0], str(getdate()), 5))
		cv.cai_dat_luu({"he_thong": {"cong_thuc_moi": 0}}, 5)
		bv.execute()
		la("đã tắt thì để tắt", (cv.cai_dat()["he_thong"]["cong_thuc_moi"]["che_do"], cv._ban()), (0, 6))


# ---- NHÁNH THỬ TẠM, KHÔNG MERGE: cố tình làm hỏng từng chỗ, ca phải đỏ.
def _bang_hong():
	N = M._Nguoi
	return [
		("giu", ht, "_cong_thuc_moi", '"creation": [">=", tu], ', ""),
		("giu", ht, "_cong_thuc_moi", '"bo": ["is", "not set"]}', "}"),
		("giu", ht, "_cong_thuc_moi", "if str(v.han) <= b.nay:", "if True:"),
		("giu", ht, "_cong_thuc_moi", "if b.user in ng.lo(v, phu_trach=1):", "if True:"),
		("giu", ht, "_cong_thuc_moi", " and not U.da_gui_cong_thuc(mon)", ""),
		("giu", ht, "_cong_thuc_moi", ' and _la_bp(b, "Kế toán")', ""),
		("giu", ht, "_cong_thuc_moi", "VAI_QLCT in b.vai and ", ""),
		("giu", ht, "_cong_thuc_moi", " and str(p.modified)[:10] < b.nay", ""),
		("giu", ht, "_cong_thuc_moi", "if p.trang_thai in (D.TT_CHO, D.TT_DA_TAO) and", "if"),
		("giu", ht, "_cong_thuc_con", '"bo": ["is", "not set"]}', "}"),
		("giu", ht, "_cong_thuc_con", " and not U.da_gui_cong_thuc(M.du_lieu(t.mon))", ""),
		("giu", ht, "_cong_thuc_con", ', "trang_thai": ["in", [D.TT_CHO, D.TT_DA_TAO]]', ""),
		("giu", U, "da_gui_cong_thuc", "if p.trang_thai in (D.TT_CHO, D.TT_DA_TAO, D.TT_XONG)", ""),
		("giu", U, "da_gui_cong_thuc", "and all(", "and any("),
		("giu", U, "phieu_cong_thuc", ', "loai": ["!=", D.LOAI_DIEU_CHINH]', ""),
		("giu", N, "lo", "return [v.nguoi]", "pass"),
		("bat", MW, "bat", "getdate(t.han) > getdate() or ", ""),
		("bat", MW, "bat", " or thieu(mon, bg)", ""),
		("bat", MW, "bat", '"may_thoi_luc": now_datetime()', '"may_thoi_luc": None'),
		("bat", MW, "thieu", "if an:", "if False:"),
		("bat", MW, "thieu", "if chua or", "if"),
		("bat", MW, "lo_mot", "thoi(mon)\n\t\treturn None", "pass"),
		("cu", MW, "_tu_lo", ' or bg.get("trang_thai") == W.CHO_ANH or bool(bg.get("dua_luc") and str(bg["dua_luc"])[:19] >= str(tu_luc)[:19])', " or True"),
	]


@ca("THỬ TẠM: làm hỏng từng chỗ")
def _lam_hong():
	import inspect
	import textwrap

	ham = {"giu": _giu, "bat": _tu_bat, "cu": _banh_cu}

	def chay(k):
		n = len(nen._LOI)
		frappe.db.savepoint("thu_hong")
		try:
			ham[k]()
		except Exception as e:
			nen._LOI.append("nổ %s: %s" % (type(e).__name__, str(e)[:150]))
		frappe.db.rollback(save_point="thu_hong")
		frappe.clear_cache()
		ra = nen._LOI[n:]
		del nen._LOI[n:]
		return ra

	kq = []
	for k in ham:
		kq.append("NGUYÊN BẢN %s: %s" % (k, chay(k) or "đạt"))
	for i, (k, noi, ten, cu, moi) in enumerate(_bang_hong(), 1):
		goc = getattr(noi, ten)
		nguon = textwrap.dedent(inspect.getsource(goc))
		if nguon.count(cu) != 1:
			kq.append("%d KHÔNG KHỚP %s %s" % (i, ten, nguon.count(cu)))
			continue
		cho = vars(inspect.getmodule(goc))
		giu = cho.get(ten)
		exec(compile(nguon.replace(cu, moi), "hong", "exec"), cho)
		ham_hong = cho[ten]
		if giu is None:
			del cho[ten]
		else:
			cho[ten] = giu
		setattr(noi, ten, ham_hong)
		try:
			r = chay(k)
		finally:
			setattr(noi, ten, goc)
		kq.append("%d %s %s [%s] %s" % (i, "BẮT ĐƯỢC" if r else "LỌT", ten, cu[:60].replace("\n", " "), str(r[:1])[:220]))
	for k in ham:
		kq.append("NGUYÊN BẢN SAU %s: %s" % (k, chay(k) or "đạt"))
	for x in kq:
		print("THUHONG " + x, flush=True)
	nen._LOI.append("thử tạm xong, cố ý đỏ để dừng sớm")
