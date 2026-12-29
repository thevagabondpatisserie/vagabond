# -*- coding: utf-8 -*-
"""v1181 Lô chi MB: thả tệp một chỗ, máy tự xếp về đúng lô theo số tham chiếu MB; zip UNC
là đủ, không cần bảng kết quả; nhắc khi tiền đã ra mà thiếu UNC (anh Việt 29/12/2026 chọn
"Làm trọn, chia hai đợt"). Dữ liệu trong ca là dữ liệu giả."""

import json
from datetime import datetime
from types import SimpleNamespace
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

fr = gia_lap()

from vagabond import lo_chi as lc  # noqa: E402
from vagabond import viec_can_lam as vc  # noqa: E402

R1, R2, R3 = "202601010000000001", "202601010000000002", "202601010000000003"
A, B, C = ("APP-260101-00000%d" % i for i in (1, 2, 3))
DONG = [{"ho_so": A, "so_tien": 1000000, "so_gd_rieng": 0}, {"ho_so": B, "so_tien": 1000000, "so_gd_rieng": 0}, {"ho_so": C, "so_tien": 2000000, "so_gd_rieng": 0}]


def _to(app, tien, ref, ft):
	return {"app": app, "tien": tien, "ref": ref, "ft": ft, "idx": 0}


def _g(ten, tien, ref, n=None):
	return {"name": ten, "tien": tien, "refs": [ref] if ref else [], "so_lenh": n}


def _kq(*bang):
	return {"bang_theo": {b["ref"]: b for b in bang}, "dong": []}


@ca("v1181 lô chi: đọc số tham chiếu 18 chữ số trên sao kê, không lẫn số dài hơn, mã bút toán hay mã lô")
def _ref():
	la("nội dung và tham chiếu", lc.ref_trong("VAGABOND TT Lo LC-260101-001 DOT 2 2 GD " + R1, "FT26012345678901"), {R1})
	la("không có hoặc sai độ dài", lc.ref_trong(R1 + "9", R1[:-1], None, "FT" + "1" * 14), set())


@ca("v1181 lô chi: chỉ có UNC của từng lần chuyển: xếp đúng hồ sơ vào đúng dòng, kể cả hai hồ sơ CÙNG số tiền; lần nào đủ UNC thì ghi được lần đó")
def _theo_unc():
	u1 = lc.bang_tu_unc([_to(A, 1000000, R1, "FT1")])
	u2 = lc.bang_tu_unc([_to(B, 1000000, R2, "FT2"), _to(C, 2000000, R2, "FT3")])
	gop = [_g("BT-1", 1000000, R1, 1), _g("BT-2", 3000000, R2, 2)]
	la("không có UNC thì không đoán", lc.chia_gop_dot(DONG, gop, {})["ho_so"], [])
	g = lc.chia_gop_dot(DONG, gop, _kq(u1, u2))
	la("đủ UNC", (g["ket_qua"], g["bt_cua"]), ("khop", {A: "BT-1", B: "BT-2", C: "BT-2"}))
	nua = lc.chia_gop_dot(DONG, gop, _kq(u2))
	la("mới có UNC đợt hai: đợt hai rõ, một dòng còn lại đúng tổng phần còn lại nên cũng rõ", nua["bt_cua"], g["bt_cua"])
	thieu = lc.chia_gop_dot(DONG, gop, _kq(lc.bang_tu_unc([_to(C, 2000000, R2, "FT3")])))
	la("thiếu một tờ của đợt hai: tổng không khớp nên không gán", (thieu["ket_qua"], thieu["bt_cua"]), ("lech", {}))
	mot = lc.chia_gop_dot(DONG, gop[:1], _kq(u1))
	la("mới ra một đợt: hồ sơ đợt một khớp, đợt sau chưa thấy tiền ra", (mot["ket_qua"], mot["bt_cua"]), ("khop", {A: "BT-1"}))
	sp = lc.gop_vao_sepay({}, DONG, mot)
	la("sau chi", [lc.sau_chi("Da duyet", d["so_tien"], (sp.get(d["ho_so"]) or {}).get("chi"), (sp.get(d["ho_so"]) or {}).get("so_gd"))[0] for d in DONG], ["khop", "chua", "chua"])


@ca("v1181 lô chi: không gán khi không chắc: một lệnh ở hai lần chuyển, hai dòng cùng số tham chiếu, số trên lô đã sửa; hồ sơ ấy vẫn bị báo tiền đã ra để không chuyển lần hai")
def _khong_doan():
	u1 = lc.bang_tu_unc([_to(A, 1000000, R1, "FT1")])
	u2 = lc.bang_tu_unc([_to(A, 1000000, R2, "FT9")])
	gop = [_g("BT-1", 1000000, R1), _g("BT-2", 1000000, R2)]
	g = lc.chia_gop_dot(DONG, gop, _kq(u1, u2))
	la("trả hai lần", (g["ket_qua"], g["bt_cua"], g["nghi"]), ("lech", {}, [A]))
	la("vẫn tính là tiền đã ra", lc.gop_vao_sepay({}, DONG, g)[A]["so_gd"], 1)
	dung("hồ sơ khác không bị vạ lây", B not in lc.gop_vao_sepay({}, DONG, g))
	la("hai dòng cùng số tham chiếu", lc.xep_theo_ref(DONG, [_g("X", 1000000, R1), _g("Y", 1000000, R1)], _kq(u1)), ({}, [], []))
	sua = [dict(DONG[0], so_tien=900000)] + DONG[1:]
	la("số trên lô đã sửa", lc.xep_theo_ref(sua, gop[:1], _kq(u1)), ({}, ["BT-1"], [A]))
	la("đã có dòng riêng mang mã hồ sơ", lc.xep_theo_ref([dict(DONG[0], so_gd_rieng=1)], gop[:1], _kq(u1))[0], {})
	la("lệnh hỏng không cộng vào", lc.xep_theo_ref(DONG, gop[:1], _kq({"ref": R1, "dong": [{"app": A, "tien": 1000000, "ok": True}, {"app": B, "tien": 1000000, "ok": False}]}))[0], {A: "BT-1"})
	mot_ro = lc.chia_gop_dot(DONG, [_g("BT-1", 1000000, R1), _g("BT-3", 5555, R3)], _kq(u1))
	la("một đợt rõ, một đợt không: giữ đợt đã rõ", (mot_ro["ket_qua"], mot_ro["ho_so"]), ("lech", [A]))
	sp = lc.gop_vao_sepay({}, DONG, mot_ro)
	la("hồ sơ chưa rõ vẫn phải đối chiếu", (sp[A]["chi"], [lc.sau_chi("Da duyet", 1000000, sp[x]["chi"], 1)[0] for x in (A, B)]), (1000000, ["khop", "lech"]))


@ca("v1181 lô chi: bảng dựng từ UNC: thêm tờ sau thì cộng dồn, không cộng đôi tờ trùng; đã có bảng thật thì giữ bảng thật")
def _bang_unc():
	b = lc.bang_tu_unc([_to(A, 1000000, R1, "FT1")])
	b = lc.bang_tu_unc([_to(A, 1000000, R1, "FT1"), _to(B, 1000000, R1, "FT2")], b)
	la("hai lệnh", ([x["app"] for x in b["dong"]], b["ref"]), ([A, B], R1))
	that = {"ref": R1, "dong": [], "tong": 5}
	dung("giữ bảng thật", lc.bang_tu_unc([_to(A, 1, R1, "FT1")], that) is that)
	kq = dict(_kq(b, {"ref": R2, "ngay_tao": "2026-01-02", "dong": [{"app": C, "ok": True}]}), tu_unc=1)
	la("ngày chi theo đúng lần chuyển, UNC thì theo sao kê", [lc.ngay_chi_ho_so(kq, x, 2) for x in (A, C)], [None, "2026-01-02"])
	la("bản lưu cũ một bảng", lc.ngay_chi_ho_so({"ngay_tao": "2026-01-01"}, A), "2026-01-01")
	la("màn không báo lỗi lệnh chưa có UNC", lc.mb_hien(DONG, {"dong": b["dong"], "tu_unc": 1})["loi"], [])


@ca("v1181 lô chi: xếp tệp theo số tham chiếu trên sao kê: UNC cũ của lô đã huỷ không vào lô mới dù trùng mã hồ sơ; chưa có trên sao kê thì không đoán")
def _xep():
	bang = {"ref": R1, "tep": "a.pdf", "dong": [{"app": A}]}
	unc = lambda ref: (_to(A, 1000000, ref, "FT1"), "u.pdf", b"")
	lo_cua = {R1: {"LC-260101-001"}, R2: {"LC-260101-002"}, R3: set()}
	th, bb, ub, nh = lc.chia_tep_theo_lo([bang], [unc(R1), unc(R2), unc(R3), unc("")], lo_cua)
	la("hai lô", {k: sorted(v) for k, v in th.items()}, {"LC-260101-001": [R1], "LC-260101-002": [R2]})
	la("chưa xếp", (bb, ub, nh), ([], {R3: 1, "": 1}, []))
	la("đứng trong lô mới, tệp của lô cũ: vẫn về lô cũ", list(lc.chia_tep_theo_lo([bang], [unc(R1)], lo_cua, "LC-260101-009", [A])[0]), ["LC-260101-001"])
	la("đứng trong lô, sao kê chưa về, chỉ có UNC: không đoán", lc.chia_tep_theo_lo([], [unc(R3)], lo_cua, "LC-260101-009", [A])[0], {})
	th = lc.chia_tep_theo_lo([dict(bang, ref=R3)], [unc(R3)], lo_cua, "LC-260101-009", [A])[0]
	la("có bảng mang mã hồ sơ của lô: UNC cùng số đi theo", len(th["LC-260101-009"][R3]["uncs"]), 1)
	la("bảng lô khác thì không", lc.chia_tep_theo_lo([dict(bang, ref=R3)], [], lo_cua, "LC-260101-009", [B])[0], {})
	la("một số ở hai lô", lc.chia_tep_theo_lo([bang], [unc(R1)], {R1: {"X", "Y"}})[1:], ([], {}, [R1]))


def _lo_cua(hang, co, luu=()):
	with patch.object(fr.db, "sql", lambda q, ts, **k: [fr._dict(h) for h in hang if ts[0].strip("%") in h["description"]]), \
			patch.object(fr.db, "exists", lambda dt, n: n in co), patch.object(fr, "get_all", lambda *a, **k: [x[0] for x in luu]), \
			patch.object(fr, "get_doc", lambda dt, n: n), patch.object(lc, "_kq_mb", lambda n: dict(luu)[n]):
		return lc._lo_cua_ref([R1, ""])


@ca("v1181 lô chi: tìm lô theo dòng sao kê có cả mã lô và số tham chiếu; số nằm trong số dài hơn không tính; sao kê chưa về thì theo số đã lưu trên lô")
def _tim_lo():
	moi = [{"description": "TT Lo LC-260101-001 1 GD " + R1, "reference_number": ""}]
	la("theo sao kê", _lo_cua(moi, ["LC-260101-001"], [("LC-CU", _kq({"ref": R1, "dong": []}))]), {R1: {"LC-260101-001"}})
	la("số dài hơn", _lo_cua([{"description": "TT Lo LC-260101-001 " + R1 + "7", "reference_number": ""}], ["LC-260101-001"]), {R1: set()})
	la("mã lô không có thật", _lo_cua(moi, []), {R1: set()})
	la("đã lưu trên lô", _lo_cua([], [], [("LC-A", _kq({"ref": R1, "dong": []})), ("LC-B", _kq({"ref": R2, "dong": []}))]), {R1: {"LC-A"}})


def _nap(cac_bang, uncs, lo_cua, ma="", hong=()):
	"""Chạy _nap_tep thật tới chỗ lưu từng lô. Trả (kết quả, câu, tệp gắn lô nào, thứ tự khoá)."""
	gan, khoa, ds = {}, [], sorted({b["tep"] for b in cac_bang} | {t for _u, t, _b in uncs})

	def vao(lo, nhom, la=0, bo=()):
		if lo.name in hong:
			raise fr.ValidationError("Lô %s đã huỷ." % lo.name)
		return {"nap": {"thanh_cong": 1, "so_dong": 1, "unc_moi": sum(len(n["uncs"]) for n in nhom.values()), "thieu_unc": 0, "loi": [], "unc_bo": [], "bo_tep": list(bo)}}

	with patch.object(lc, "_gom_pdf_mb", lambda x: []), patch.object(lc, "_tep_cua_lo", lambda *a: []), patch.object(lc, "_doc_pdf_mb", lambda p: (cac_bang, uncs, 0)), \
			patch.object(lc, "_lo_cua_ref", lambda r: lo_cua), patch.object(lc, "_mo", lambda m: khoa.append(m) or SimpleNamespace(name=m)), \
			patch.object(lc, "_nap_vao_lo", vao), patch.object(fr.db, "savepoint", lambda d: None), patch.object(fr.db, "rollback", lambda **k: None), \
			patch.object(fr, "clear_messages", lambda: None, create=True), patch.object(fr, "get_doc", lambda *a: SimpleNamespace(dong=[SimpleNamespace(ho_so=A)])), \
			patch.object(fr.db, "get_value", lambda dt, n, *a, **k: n), patch.object(fr.db, "set_value", lambda dt, n, o, **k: gan.update({n: o["attached_to_name"]})):
		try:
			kq, bo, _la = lc._nap_tep(ds, ma)
		except fr.ValidationError as e:
			return None, str(e), gan, khoa
	return kq, bo, gan, khoa


@ca("v1181 lô chi: một lượt thả tệp của nhiều lô: mỗi tệp vào đúng lô, khoá theo thứ tự mã lô; một lô hỏng không chặn lô khác; không xếp được tệp nào thì không lưu gì")
def _nhieu_lo():
	u = lambda ref, t: (_to(A, 1000000, ref, "FT1"), t, b"")
	lo_cua = {R1: {"LC-B"}, R2: {"LC-A"}}
	kq, bo, gan, khoa = _nap([], [u(R1, "b.pdf"), u(R2, "a.pdf"), u(R3, "la.pdf")], lo_cua)
	la("đúng lô, đúng thứ tự khoá", (gan, khoa), ({"a.pdf": "LC-A", "b.pdf": "LC-B"}, ["LC-A", "LC-B"]))
	dung("nói rõ tờ chưa xếp được", "···0003 chưa có tiền ra trên sao kê" in bo[0])
	kq, _bo, gan, _k = _nap([], [u(R1, "b.pdf"), u(R2, "a.pdf")], lo_cua, hong=["LC-A"])
	la("lô hỏng báo riêng, lô kia vẫn lưu", (lc._cau_lo("LC-A", kq["LC-A"]), gan), ("LC-A: Lô LC-A đã huỷ.", {"b.pdf": "LC-B"}))
	la("câu của lô xong", lc._cau_lo("LC-B", kq["LC-B"]), "LC-B: 1/1 lệnh thành công, đính mới 1 tờ UNC, đủ UNC.")
	kq, cau, gan, khoa = _nap([], [u(R3, "la.pdf")], lo_cua)
	la("không xếp được gì", (kq, "Máy chưa lưu gì" in cau, gan, khoa), (None, True, {}, []))
	kq, _bo, gan, _k = _nap([], [u(R1, "b.pdf")], lo_cua, ma="LC-A")
	la("đứng trong lô A thả tệp của lô B: về lô B", (sorted(kq), gan), (["LC-B"], {"b.pdf": "LC-B"}))


@ca("v1181 lô chi: đếm UNC còn thiếu theo số lệnh đã chuyển, không đòi đợt chưa chuyển hay lệnh hỏng")
def _thieu():
	ds = [A, B, C]
	la("chưa ra tiền", lc.so_unc_thieu(ds, [], []), 0)
	la("mới chuyển hai lệnh, có một tờ", lc.so_unc_thieu(ds, [{"so_lenh": 2}], [A]), 1)
	la("đủ hai đợt", lc.so_unc_thieu(ds, [{"so_lenh": 2}, {"so_lenh": 1}], ds), 0)
	la("không ghi số lệnh thì tính cả lô", lc.so_unc_thieu(ds, [{"so_lenh": None}], [A]), 2)
	la("lệnh hỏng không đòi", lc.so_unc_thieu(ds, [{"so_lenh": 3}], [A, B], [C]), 0)


@ca("v1181 việc cần làm: lô đã ra tiền mà thiếu UNC hiện cho Kế toán, mở thẳng lô; đủ UNC, chưa ra tiền thì không hiện; vai khác không thấy")
def _viec():
	los = [fr._dict(name=n, creation=datetime(2026, 1, 1), tong=4000000, ket_qua_mb="") for n in ("LC-260101-001", "LC-260101-002", "LC-260101-003")]
	bt = [fr._dict(name="B%d" % i, description="TT Lo LC-260101-00%d 3 GD" % i, reference_number="", withdrawal=4000000, date="2026-01-02") for i in (1, 2)]
	dong = lambda ma: [fr._dict(ho_so=ma[-1] + x, loai_ct="") for x in "abc"]
	co = {"1a", "2a", "2b", "2c"}
	with patch.object(fr, "get_all", lambda dt, filters=None, **k: los if dt == lc.DT else dong(filters["parent"])), patch.object(fr.db, "sql", lambda *a, **k: bt), \
			patch.object(lc, "_unc_cua", lambda h, l=None: [1] if h in co else []):
		la("chỉ lô thiếu", [(x["ma"], x["thieu"], x["so_dong"], x["ngay"]) for x in lc.viec_thieu_unc()], [("LC-260101-001", 2, 3, "2026-01-02")])
		v = vc._viec_lo_thieu_unc()[0]
	la("dòng việc", (v["loai"], v["lo_chi"], v["ma"], v["phu"]), ("ho_so_tt", 1, "LC-260101-001", "Thiếu 2/3 tờ UNC, tải tệp zip từ BIZ MBBank"))
	for vai, mong in ((vc.VAI_KE_TOAN, 1), (vc.VAI_THU_MUA, 0), (vc.VAI_GIAM_DOC - vc.VAI_KE_TOAN, 0)):
		with patch.object(fr, "get_all", lambda *a, **k: []), patch.object(vc, "_viec_tra_truoc", lambda v: []), patch.object(vc, "_viec_lo_thieu_unc", lambda: [1]):
			la("theo vai", len(vc._viec_ho_so_tt(vai)), mong)


@ca("v1181 việc cần làm: sao kê chỉ ghi số tham chiếu MB vẫn nhắc đúng lô đã lưu số đó, cùng một phép với màn lô; bảng tải nhầm thì không tính")
def _viec_ref():
	bang = lambda ref, app: json.dumps({"ref": ref, "refs": [ref], "dong": [{"app": app, "ok": True}]})
	los = [fr._dict(name="LC-260101-00%d" % i, creation=datetime(2026, 1, 1), tong=1000000, ket_qua_mb=k) for i, k in ((1, bang(R1, A)), (2, bang(R2, C)), (3, ""))]
	dong = {"LC-260101-001": A, "LC-260101-002": B, "LC-260101-003": C}
	bt = [fr._dict(name="BT%d" % i, description="THANH TOAN THEO LO " + r, reference_number="FT", withdrawal=1000000, date="2026-01-02") for i, r in ((1, R1), (2, R2), (3, R1 + "7"))]
	cau = []

	def sql(c, ts, **k):
		cau.append((c.count("%s"), len(ts), c, ts))
		return bt

	with patch.object(fr, "get_all", lambda dt, filters=None, **k: [x for x in los if "name" not in filters or x.name in filters["name"][1]] if dt == lc.DT else [fr._dict(ho_so=dong[filters["parent"]], loai_ct="")]), \
			patch.object(fr.db, "sql", sql), patch.object(lc, "_unc_cua", lambda h, l=None: []):
		la("chỉ lô đã lưu đúng số; bảng nhầm của lô khác không tính", [(x["ma"], x["thieu"]) for x in lc.viec_thieu_unc()], [("LC-260101-001", 1)])
		la("cùng phép với màn lô", [x["name"] for x in lc._dong_gop("LC-260101-001", R1)], ["BT1"])
		cau.clear()
		la("hỏi một lô, một dòng", [x["ma"] for x in lc.viec_thieu_unc(["LC-260101-001"], ["BT1"])], ["LC-260101-001"])
		la("giới hạn nằm ngay trong câu hỏi", ("name in %s" in cau[0][2], cau[0][3][-1], cau[0][0] == cau[0][1]), (True, ("BT1",), True))
		cau.clear()
		la("hỏi rỗng thì không đọc sao kê", (lc.viec_thieu_unc([]), lc.viec_thieu_unc(None, []), cau), ([], [], []))


@ca("v1181 việc cần làm trên máy: dòng thiếu UNC mở thẳng lô, dòng hồ sơ vẫn mở hồ sơ")
def _mo_dung():
	import os
	import re
	import subprocess

	goc = os.path.join(os.path.dirname(os.path.abspath(lc.__file__)), "public", "js", "bep", "02-trang-chu.js")
	with open(goc, encoding="utf-8") as f:
		js = f.read()
	ham = "".join(re.search(r"\nfunction %s\(x\) \{.*?\n\}\n" % t, js, re.S).group(0) for t in ("vclLaPhieuChi", "vclMo"))
	r = subprocess.run(["node", "-e", ham + """
var ra=[];function go(f){f();}function scrLoChiXem(m){ra.push('lo '+m);}function scrHoSoTTView(m){ra.push('hs '+m);}function scrPayView(m){ra.push('pc '+m);}
vclMo({loai:'ho_so_tt',lo_chi:1,phieu_chi:0,ma:'L'});vclMo({loai:'ho_so_tt',phieu_chi:0,ma:'H'});vclMo({loai:'ho_so_tt',phieu_chi:1,ma:'P'});console.log(ra.join());"""],
		capture_output=True, text=True, timeout=30)
	la("đúng màn", r.stdout.strip() or r.stderr[-300:], "lo L,hs H,pc P")


@ca("v1181 lô chi: lưu nhiều lần chuyển: thả zip đợt một rồi đợt hai, không mất đợt nào")
def _luu_dan():
	lo = SimpleNamespace(name="LC-260101-001", ket_qua_mb="", dong=[SimpleNamespace(ho_so=d["ho_so"], so_tien=d["so_tien"]) for d in DONG])
	lo.get = lambda k, m=None: getattr(lo, k, m)
	lc._luu_kq_mb(lo, DONG, {R1: {"bang": None, "uncs": [(_to(A, 1000000, R1, "FT1"), "a", b"")]}})
	lc._luu_kq_mb(lo, DONG, {R2: {"bang": None, "uncs": [(_to(B, 1000000, R2, "FT2"), "b", b"")]}})
	kq = json.loads(lo.ket_qua_mb)
	la("đủ hai lần", (kq["refs"], sorted(kq["thanh_cong"]), kq["tu_unc"]), ([R1, R2], [A, B], 1))
	lc._luu_kq_mb(lo, DONG, {R1: {"bang": {"ref": R1, "tong": 1000000, "so_gd": 1, "ngay_tao": "2026-01-01", "dong": [{"app": A, "tien": 1000000, "ok": True, "trang_thai": "", "ft": "FT1"}]}, "uncs": []}})
	la("bảng thật thay bảng dựng từ UNC", (lc.ngay_chi_ho_so(json.loads(lo.ket_qua_mb), A, 2), sorted(json.loads(lo.ket_qua_mb)["thanh_cong"])), ("2026-01-01", [A, B]))
