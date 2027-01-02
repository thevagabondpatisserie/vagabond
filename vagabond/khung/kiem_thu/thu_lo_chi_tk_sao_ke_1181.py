# -*- coding: utf-8 -*-
"""v1181 Lô chi MB, đợt hai của "Làm trọn, chia hai đợt" (anh Việt 29/12/2026): tiền đi từ
tài khoản khác tài khoản khai trên hồ sơ thì máy điền theo sao kê, kế toán đồng ý mới đổi;
lập lô chọn lẫn hai tài khoản thì máy tách thành hai lô. Dữ liệu trong ca là dữ liệu giả."""

import json
import os
import subprocess
from contextlib import ExitStack
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

fr = gia_lap()

from vagabond import ho_so_tt as hs  # noqa: E402
from vagabond import lo_chi as lc  # noqa: E402
from vagabond import tu_ghi_nhan_app as tg  # noqa: E402

GOI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
A, B, C = ("APP-260101-00000%d" % i for i in (1, 2, 3))


@ca("v1181 lập lô: chia theo tài khoản chi, lô đông đứng đầu, giữ thứ tự chọn, hồ sơ chưa rõ tài khoản nằm lô đầu")
def _chia():
	la("một tài khoản: một lô", lc.chia_theo_nguon([(A, "X"), (B, "X")]), [[A, B]])
	la("hai tài khoản", lc.chia_theo_nguon([(A, "TC"), (B, "X"), (C, "X")]), [[B, C], [A]])
	la("chưa rõ", lc.chia_theo_nguon([(A, ""), (B, "TC"), (C, "X"), ("D", "X")]), [[A, C, "D"], [B]])
	la("toàn chưa rõ", lc.chia_theo_nguon([(A, ""), (B, "")]), [[A, B]])


def _can(loai="NCC", khai="CHINH", bt="THAUCHI", gop=None):
	gop = {"ho_so": {A: 1}, "bt_cua": {A: "BT-1"}} if gop is None else gop
	with patch.object(fr.db, "get_value", return_value=bt), patch.object(fr, "get_doc", return_value=fr._dict(name=A, loai=loai)), \
			patch.object(lc, "_nguon_cua", return_value=({"tk": khai} if khai else None, "")):
		return lc._tk_can_doi(A, gop)


@ca("v1181 máy chỉ đề nghị đổi khi sao kê đã chia chắc, tài khoản khác, đúng loại hồ sơ đổi được")
def _can_doi():
	la("khác tài khoản", _can(), {"tu": "CHINH", "sang": "THAUCHI"})
	la("hoàn ứng có hoá đơn", _can(loai="Hoan ung HD"), {"tu": "CHINH", "sang": "THAUCHI"})
	la("chưa rõ tài khoản khai", _can(khai=""), {"tu": "", "sang": "THAUCHI"})
	la("đã khai đúng", _can(khai="THAUCHI"), None)
	la("chưa chia được vào dòng nào", _can(gop={"ho_so": {}, "bt_cua": {}}), None)
	la("có dòng nhưng hồ sơ đang nghi, không được gán", _can(gop={"ho_so": {}, "bt_cua": {A: "BT-1"}}), None)
	la("dòng sao kê không có tài khoản", _can(bt=""), None)
	for loai in ("TK cong ty", "Hoan ung"):
		la("%s ghi tài khoản theo từng khoản" % loai, _can(loai=loai), None)


def _ghi(doi_tk, xet="", ghi_hong=False, ho_so=None, da_tra=(), ra=None):
	"""Lô hai hồ sơ: A đi từ thấu chi mà khai MB chính, B khai đúng."""
	khai, ghi, doi, lui = {A: "CHINH", B: "CHINH"}, [], [], []
	da_tra, ra = set(da_tra), {} if ra is None else ra
	lo = fr._dict(name="LC-1", trang_thai=lc.TT_DA_XUAT, dong=[fr._dict(ho_so=A, so_tien=100), fr._dict(ho_so=B, so_tien=200)])
	gop = {"ho_so": {A: 1, B: 1}, "bt_cua": {A: "BT-TC", B: "BT-CH"}}

	def ghi_nhan(ten, **k):
		if ghi_hong:
			raise fr.ValidationError("ERPNext từ chối")
		ghi.append((ten, khai[ten]))
		da_tra.add(ten)
		return {"but_toan": "PE-GIA"}

	def doi_tk_chi(ten, tk, dong=(), vi_sao="", kiem=None):
		doi.append((ten, tk, [d["name"] for d in dong], vi_sao))
		khai[ten] = tk
	with ExitStack() as s:
		for vao, ten, ham in (
				(fr, "get_doc", lambda dt, ten=None, **k: lo if dt == lc.DT else fr._dict(name=ten, loai="NCC")),
				(fr.db, "get_value", lambda dt, ten, o, **k: {"BT-TC": "THAUCHI", "BT-CH": "CHINH"}[ten] if dt == "Bank Transaction" else None),
				(fr.db, "rollback", lambda **k: lui.append(1)),
				(lc, "_chan", lambda *a: None), (lc, "_sepay_lo", lambda l, d: ra.update(chia=[x["ho_so"] for x in d]) or ({}, gop)), (lc, "_kq_mb", lambda l: {}),
				(lc, "_tt_ho_so", lambda ten, *a: lc.HS_DA_TRA if ten in da_tra else lc.HS_DA_DUYET), (lc, "_nguon_cua", lambda d: ({"tk": khai[d.name]}, "")),
				(lc, "_co_bo_giu", lambda d: False), (lc, "_xet_gop", lambda d, p: xet), (lc, "ngay_chi_ho_so", lambda *a: None),
				(lc, "_mo", lambda ma: lo), (lc, "_luu", lambda l: None), (lc, "_vet", lambda l, cau: ra.update(vet=cau)), (lc, "_cho_man", lambda l: {}),
				(lc, "_con_chua_ghi", lambda d: [x for x in d if x not in da_tra]), (lc, "_tk_ngan", lambda m: "MB ···" + m),
				(hs, "_so_phai_chuyen", lambda d, do=2: {"con": {A: 100, B: 200}[d.name]}), (hs, "_do_chinh_xac", lambda *a: 2),
				(hs, "_doi_tk_chi", doi_tk_chi), (hs, "_ghi_nhan_da_tra", ghi_nhan), (hs, "_ghi_vet", lambda *a: None),
				(tg, "_xet", lambda ten: "chưa thấy dòng riêng")):
			s.enter_context(patch.object(vao, ten, ham))
		r = lc.ghi_nhan_khop("LC-1", doi_tk, **({} if ho_so is None else {"ho_so": ho_so}))
		ra.update(co_lo="lo" in r, trang_thai=lo.trang_thai)
		kq = {x["ho_so"]: x for x in r["ket_qua"]}
	return kq, ghi, doi, lui


@ca("v1181 Ghi nhận: kế toán đồng ý thì đổi theo sao kê TRƯỚC khi ghi; chưa đồng ý hay đồng ý sang tài khoản khác thì không ghi dòng đó")
def _dong_y():
	kq, ghi, doi, _l = _ghi(json.dumps({A: "THAUCHI"}))
	la("ghi đủ, hồ sơ A ghi từ thấu chi", ghi, [(A, "THAUCHI"), (B, "CHINH")])
	la("chỉ đổi A, khoá đúng dòng sao kê, vết nêu lô", doi, [(A, "THAUCHI", ["BT-TC"], ", theo sao kê của lô LC-1")])
	for ten, gui in (("bản app cũ không gửi gì", None), ("chuỗi trống", ""), ("đồng ý sang tài khoản khác", {A: "KHAC"}), ("chỉ đồng ý hồ sơ khác", {B: "THAUCHI"})):
		kq, ghi, doi, lui = _ghi(gui)
		la("%s: chỉ ghi B" % ten, (ghi, doi), ([(B, "CHINH")], []))
		dung("%s: A báo tiền đi từ đâu" % ten, not kq[A]["ok"] and "MB ···THAUCHI" in kq[A]["cau"])
		la("%s: lùi điểm lưu" % ten, len(lui), 1)


@ca("v1181 Ghi nhận: đổi rồi mà thiếu UNC hay ERPNext từ chối thì lùi cả lần đổi")
def _lui():
	kq, ghi, _d, lui = _ghi({A: "THAUCHI"}, xet="Chưa đính uỷ nhiệm chi.")
	la("thiếu UNC: không ghi, lùi cả hai", (ghi, [kq[x]["ok"] for x in (A, B)], len(lui)), ([], [0, 0], 2))
	kq, ghi, _d, lui = _ghi({A: "THAUCHI"}, ghi_hong=True)
	la("ghi hỏng: lùi", (ghi, len(lui)), ([], 2))


@ca("v1244 Ghi nhận từng hồ sơ: chỉ ghi hồ sơ được gửi, dòng gộp vẫn chia trên cả lô, không dựng lại màn; hồ sơ cuối đóng lô; bấm lại không ghi lần hai; mã ngoài lô không ghi")
def _tung_ho_so():
	ra = {}
	kq, ghi, _d, _l = _ghi(None, ho_so=json.dumps([B]), ra=ra)
	la("chỉ ghi và chỉ báo B", (ghi, list(kq)), ([(B, "CHINH")], [B]))
	la("dòng gộp chia trên cả lô", ra["chia"], [A, B])
	la("không trả màn lô, lô chưa đóng", (ra["co_lo"], ra["trang_thai"]), (False, lc.TT_DA_XUAT))
	dung("vết nêu đúng hồ sơ: %s" % ra["vet"], B in ra["vet"] and "PE-GIA" in ra["vet"])
	kq, ghi, _d, _l = _ghi({A: "THAUCHI"}, ho_so=json.dumps([A]), da_tra=[B], ra=ra)
	la("hồ sơ cuối: ghi từ tài khoản đã đồng ý, đóng lô", (ghi, ra["trang_thai"]), ([(A, "THAUCHI")], lc.TT_XONG))
	kq, ghi, _d, _l = _ghi(None, ho_so=json.dumps([B]), da_tra=[B])
	la("bấm lại: không ghi, báo đã ghi từ trước", (ghi, kq[B]["ok"], kq[B]["cau"]), ([], 1, "Đã ghi nhận từ trước."))
	kq, ghi, _d, _l = _ghi(None, ho_so=json.dumps([C, B]))
	la("mã ngoài lô bị từ chối, mã trong lô vẫn ghi", (ghi, kq[C]["ok"], kq[B]["ok"]), ([(B, "CHINH")], 0, 1))
	for ten, gui in (("rỗng", "[]"), ("không phải danh sách", json.dumps(B))):
		ra.clear()
		try:
			_ghi(None, ho_so=gui, ra=ra)
			dung("%s: phải từ chối" % ten, False)
		except Exception as e:
			dung("%s: từ chối, không ghi cả lô: %s" % (ten, e), "không hợp lệ" in str(e) and "co_lo" not in ra)
	_k, ghi, _d, _l = _ghi({A: "THAUCHI"}, ra=ra)
	la("app cũ không gửi ho_so: ghi cả lô, có trả màn", ([x[0] for x in ghi], ra["co_lo"]), ([A, B], True))


@ca("v1181 màn Lô chi: hộp xác nhận nêu rõ tiền đi từ đâu, gửi đúng cái vừa xem; lập lô bị tách thì báo từng lô (hanh_vi/lo_chi_tk_1181.js)")
def _man():
	r = subprocess.run(["node", os.path.join(GOI, "khung", "kiem_thu", "hanh_vi", "lo_chi_tk_1181.js")],
		capture_output=True, text=True, timeout=120)
	dung("bộ hành vi chạy đạt:\n" + (r.stdout + r.stderr)[-2500:], r.returncode == 0)
