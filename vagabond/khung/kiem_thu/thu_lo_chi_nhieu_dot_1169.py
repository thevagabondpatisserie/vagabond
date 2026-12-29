# -*- coding: utf-8 -*-
"""v1169 Lô chi chuyển trên MB làm nhiều đợt (28/12/2026: lô 20 lệnh ra hai dòng sao
kê, 18 lệnh rồi 2 lệnh, cộng đúng tổng mà mọi hồ sơ bị báo Cần xem) và bảng kết quả
MB tải nhầm của lô khác. Dữ liệu trong ca là dữ liệu giả."""

import json
from types import SimpleNamespace
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

fr = gia_lap()

from vagabond import lo_chi as lc  # noqa: E402
from vagabond import ra_app as ra  # noqa: E402

TIEN = [8000000, 460000, 204000000, 1900000, 222000000, 2560000, 17000000, 10300000]
DONG = [{"ho_so": "APP-260101-%06d" % (i + 1), "so_tien": t, "so_gd_rieng": 0} for i, t in enumerate(TIEN)]
LON = [DONG[2]["ho_so"], DONG[4]["ho_so"]]
D1 = {"name": "BT-1", "tien": sum(TIEN) - 426000000, "so_lenh": 6}
D2 = {"name": "BT-2", "tien": 426000000, "so_lenh": 2}


@ca("v1169 lô chi: đọc số lệnh trong nội dung dòng gộp, không lẫn mã lô, chữ ĐỢT và số tham chiếu")
def _so_lenh():
	la("một đợt", lc.so_lenh_trong("VAGABOND TT Lo LC-260101-001 18 GD 202601010000000000"), 18)
	la("đợt hai", lc.so_lenh_trong("VAGABOND TT Lo LC-260101-001 DOT 2 2 GD 202601010000000000"), 2)
	la("dính chữ", lc.so_lenh_trong("TT LO LC260101001 16GD"), 16)
	la("không có", lc.so_lenh_trong("TT Lo LC-260101-001"), None)
	la("hai số khác nhau thì không đoán", lc.so_lenh_trong("3 GD, 4 GD"), None)


@ca("v1169 lô chi: hai dòng gộp cộng đúng tổng lô, xếp được duy nhất thì khớp, mỗi hồ sơ đúng dòng của nó; màn rà hết báo oan")
def _hai_dot():
	g = lc.chia_gop(DONG, [D1, D2])
	la("khớp, đủ mọi hồ sơ", (g["ket_qua"], sorted(g["ho_so"])), ("khop", [d["ho_so"] for d in DONG]))
	la("hai lệnh lớn ở đợt hai", sorted(k for k, v in g["bt_cua"].items() if v == "BT-2"), sorted(LON))
	sp = lc.gop_vao_sepay({}, DONG, g)
	for d in DONG:
		la("rà %s" % d["ho_so"], ra.tien_ra(d["so_tien"], sp[d["ho_so"]])[0], ra.TIEN_ROI)
		la("sau chi", lc.sau_chi("Da duyet", d["so_tien"], sp[d["ho_so"]]["chi"], sp[d["ho_so"]]["so_gd"])[0], "khop")
	la("ba đợt", lc.chia_gop(DONG[:4], [{"name": "A", "tien": 8000000, "so_lenh": 1}, {"name": "B", "tien": 460000, "so_lenh": 1},
		{"name": "C", "tien": 205900000, "so_lenh": 2}])["bt_cua"], dict(zip([d["ho_so"] for d in DONG[:4]], ["A", "B", "C", "C"])))
	rieng = [dict(DONG[0], so_gd_rieng=1)] + DONG[1:]
	la("hồ sơ có dòng riêng không tính vào dòng gộp", lc.chia_gop(rieng, [dict(D1, tien=D1["tien"] - 8000000, so_lenh=5), D2])["ket_qua"], "khop")


@ca("v1169 lô chi: đủ tổng mà không xếp được duy nhất thì KHÔNG gán dòng, chỉ thôi báo lệch ở màn rà; sai tổng thì vẫn lệch")
def _khong_doan():
	doi = [dict(DONG[0], so_tien=1000000), dict(DONG[1], so_tien=1000000), dict(DONG[2], so_tien=2000000)]
	mo_ho = lc.chia_gop(doi, [{"name": "A", "tien": 1000000, "so_lenh": 1}, {"name": "B", "tien": 3000000, "so_lenh": 2}])
	la("hai hồ sơ cùng số tiền ở hai đợt", (mo_ho["ket_qua"], mo_ho["ho_so"], mo_ho["bt_cua"]), ("lech", [], {}))
	sp = lc.gop_vao_sepay({}, doi, mo_ho)
	la("rà: tiền đã ra đủ, không cần xem", (ra.tien_ra(1000000, sp[doi[0]["ho_so"]])[0], ra.tien_ra(1000000, sp[doi[0]["ho_so"]])[2]), (ra.TIEN_ROI, []))
	khoa, _c, ly = ra.tien_ra(1500000, sp[doi[0]["ho_so"]])
	la("hồ sơ sửa tiền sau khi chuyển (Codex #1165): vẫn Cần xem, nêu hai số", (khoa, ly), (ra.TIEN_LECH,
		[(lc.XEM, "Lô chi đã chuyển 1.000.000 đ, khác số phải trả hiện tại 1.500.000 đ.")]))
	sp2 = lc.gop_vao_sepay({}, DONG, lc.chia_gop(DONG, [D1, D2]))
	la("lô xếp được duy nhất mà hồ sơ sửa tiền: cũng Cần xem", ra.tien_ra(470000, sp2[DONG[1]["ho_so"]])[2][0][0], lc.XEM)
	la("ghi nhận: vẫn phải đối chiếu tay", lc.sau_chi("Da duyet", 1000000, sp[doi[0]["ho_so"]]["chi"], 1)[0], "lech")
	la("thiếu số lệnh", lc.chia_gop(DONG, [dict(D1, so_lenh=None), D2])["ket_qua"], "lech")
	la("số lệnh sai", lc.chia_gop(DONG, [dict(D1, so_lenh=5), D2])["ket_qua"], "lech")
	thieu = lc.chia_gop(DONG, [dict(D1, tien=D1["tien"] - 1000), D2])
	la("lệch tổng", (thieu["ket_qua"], thieu["du_tong"]), ("lech", []))
	la("lệch tổng: rà vẫn Cần xem", ra.tien_ra(460000, lc.gop_vao_sepay({}, DONG, thieu)[DONG[1]["ho_so"]])[2][0][0], lc.XEM)
	nhieu = [{"ho_so": "H%d" % i, "so_tien": 1000} for i in range(60)]
	la("quá nhiều tổ hợp thì thôi, không treo", lc.xep_nhieu_dong(nhieu, [{"name": "A", "tien": 30500, "so_lenh": 30}, {"name": "B", "tien": 29500, "so_lenh": 30}]), {})


@ca("v1169 lô chi: lệnh MB báo hỏng không được gán tiền ở lô nhiều đợt")
def _hong():
	g = lc.chia_gop(DONG, [dict(D1, tien=D1["tien"] - 460000, so_lenh=5), D2], hong=[DONG[1]["ho_so"]])
	la("các lệnh còn lại khớp", (g["ket_qua"], DONG[1]["ho_so"] in g["bt_cua"]), ("khop", False))
	dung("hồ sơ hỏng chưa thấy tiền ra", DONG[1]["ho_so"] not in lc.gop_vao_sepay({}, DONG, g))


def _bang(ds):
	return {"ref": "202601010000000001", "ngay_tao": "2026-01-01", "tong": sum(d["so_tien"] for d in ds), "so_gd": len(ds),
		"dong": [{"app": d["ho_so"], "tien": d["so_tien"], "ok": True, "trang_thai": "Thành công", "ft": "FT0"} for d in ds]}


def _lo(kq):
	lo = SimpleNamespace(name="LC-260101-001", dong=[SimpleNamespace(ho_so=d["ho_so"], so_tien=d["so_tien"]) for d in DONG])
	lo.get = lambda k, m=None: json.dumps(kq) if k == "ket_qua_mb" else getattr(lo, k, m)
	return lo


@ca("v1169 lô chi: bảng kết quả MB của lô khác đã lưu thì coi như chưa có: không dùng số tham chiếu, ngày chi của nó; bảng của một đợt không làm lệch đợt kia")
def _bang_nham():
	khac = _bang([{"ho_so": "APP-250909-000001", "so_tien": 5000}])
	la("nhận ra bảng của lô khác", (lc.bang_cua_lo_khac([d["ho_so"] for d in DONG], khac), lc.bang_cua_lo_khac([DONG[0]["ho_so"]], _bang(DONG))), (True, False))
	la("bảng không đọc được mã nào thì không kết luận", lc.bang_cua_lo_khac(["A"], {"dong": [{"app": ""}]}), False)
	la("bảng nhầm bị bỏ qua", lc._kq_mb(_lo(khac)), {})
	ds = [{"ho_so": d["ho_so"], "so_tien": d["so_tien"]} for d in DONG]
	for ten, kq in (("bảng nhầm", khac), ("bảng của đợt một", _bang([d for d in DONG if d["ho_so"] not in LON])), ("bảng của đợt hai", _bang([DONG[2], DONG[4]]))):
		refs = []
		with patch.object(lc, "_hs", lambda: SimpleNamespace(_sepay_theo_ma_app=lambda d: {})), \
				patch.object(lc, "_dong_gop", lambda ma, ref="": refs.append(ref) or [D1, D2]):
			_sp, g = lc._sepay_lo(_lo(kq), ds)
		la(ten, (g["ket_qua"], len(g["bt_cua"])), ("khop", 8))
		la(ten + ": số tham chiếu", refs, ["" if kq is khac else kq["ref"]])
	la("lô nhiều đợt không lấy ngày của một bảng", (lc.ngay_chi_lo(_bang(DONG), 2), lc.ngay_chi_lo(_bang(DONG))), (None, "2026-01-01"))


KHAC = [{"ho_so": "APP-250909-000001", "so_tien": 5000}]


def _man(lo):
	mb = lc.mb_hien([{"ho_so": d.ho_so, "so_tien": d.so_tien} for d in lo.dong], lc._kq_mb(lo))
	return {"mb": dict(mb, thanh_cong=len(mb["thanh_cong"]), loi=mb["loi"] + ([mb["tong_loi"]] if mb["tong_loi"] else []))} if mb else {"mb": None}


def _nap(cac_bang, uncs=(), cu=None, zip_co=(), lo_cua=None):
	"""Chạy nap_ket_qua_mb với các bảng đọc được; trả (nap, kết quả đã lưu, tệp gắn vào lô, lỗi)."""
	luu, gan = [], []
	cot = {"ket_qua_mb": json.dumps(cu or {})}
	lo = type("Lo", (), {"get": lambda s, k, m=None: getattr(s, k, m)})()
	lo.__dict__.update(cot, name="LC-260101-001", trang_thai="Da xuat", xuat_ban=1,
		dong=[SimpleNamespace(ho_so=d["ho_so"], so_tien=d["so_tien"]) for d in DONG])
	hs = SimpleNamespace(VAI_FIN={"F"}, _tep_hop_le=lambda t: [b["tep"] for b in cac_bang] or ["U"])
	doc = lambda dt, n=None, o=None, **k: "LC-250909-001" if dt == lc.DT_DONG else n
	with patch.object(lc, "_hs", lambda: hs), patch.object(lc, "_chan", lambda *a: None), patch.object(lc, "_mo", lambda m: lo), \
			patch.object(lc, "_gom_pdf_mb", lambda x: []), patch.object(lc, "_tep_cua_lo", lambda *a: []), patch.object(lc, "_luu", luu.append), \
			patch.object(lc, "_vet", lambda *a: None), patch.object(lc, "_cho_man", _man), patch.object(lc, "_lo_cua_ref", lambda r: lo_cua or {x: {"LC-260101-001"} for x in lc.bang_theo_dot(cu) if x}), patch.object(lc, "_dinh_unc_mb", lambda *a: True), \
			patch.object(lc, "_uncs_cua_unc_lo", lambda l: list(zip_co)), patch.object(fr.db, "commit", lambda: None), \
			patch.object(lc, "_thieu_unc", lambda l: 0), patch.object(fr, "get_doc", lambda *a, **k: lo), patch.object(fr.db, "get_value", doc), patch.object(fr.db, "set_value", lambda dt, n, *a, **k: gan.append(n)), \
			patch.object(lc, "_doc_pdf_mb", lambda p: (list(cac_bang), list(uncs), 0)):
		try:
			ra = lc.nap_ket_qua_mb("LC-260101-001", "F1")
		except fr.ValidationError as e:
			return None, luu, gan, str(e)
	return ra["nap"], json.loads(lo.ket_qua_mb or "{}"), gan, ""


def _tep(ds, ten, ref, **k):
	return dict(_bang(ds), tep=ten, ref=ref, **k)


@ca("v1169 lô chi: tải bảng kết quả của lô khác thì từ chối, nói tên tệp, lô, ngày của bảng, không lưu gì")
def _tu_choi():
	_n, luu, gan, loi = _nap([_tep(KHAC, "nham.pdf", "R9")])
	dung("nói tệp, lô, ngày", "Tệp nham.pdf là bảng kết quả của lô khác (LC-250909-001), MB tạo ngày 01/01/2026." in loi)
	la("không lưu, không gắn tệp", (luu, gan), ([], []))


@ca("v1179 lô chi: chọn hai bảng, một đúng một nhầm: thứ tự nào cũng giữ bảng đúng và cảnh báo tệp nhầm")
def _mot_dung_mot_nham():
	dot2 = [d for d in DONG if d["ho_so"] in LON]
	hai = [_tep(dot2, "dung.pdf", "R2"), _tep(KHAC, "nham.pdf", "R9")]
	for ten, ds in (("nhầm đọc sau", hai), ("nhầm đọc trước", hai[::-1])):
		nap, kq, gan, loi = _nap(ds)
		la(ten, (loi, kq["ref"], sorted(kq["thanh_cong"]), gan), ("", "R2", sorted(LON), ["dung.pdf"]))
		la(ten + ": cảnh báo đúng một tệp", (len(nap["bo_tep"]), "nham.pdf" in nap["bo_tep"][0]), (1, True))
	la("không nhầm thì không cảnh báo", _nap(hai[:1])[0]["bo_tep"], [])


@ca("v1179 lô chi: hai bảng của hai đợt gộp thành một, không bỏ bảng nào; UNC của cả hai đợt đều nhận, UNC lô khác thì không")
def _gop_hai_bang():
	d1, d2 = [d for d in DONG if d["ho_so"] not in LON], [d for d in DONG if d["ho_so"] in LON]
	b1, b2 = _tep(d1, "a.pdf", "R1"), _tep(d2, "b.pdf", "R2")
	to = lambda d, ref: (dict(app=d["ho_so"], tien=d["so_tien"], ft="FT1", ref=ref, idx=0), "u.pdf", b"")
	nap, kq, _g, loi = _nap([b1, b2], [to(d1[0], "R1"), (dict(to(d2[0], "R2")[0], idx=1), "v.pdf", b"")])
	la("đủ lệnh, đủ UNC, không lỗi", (loi, nap["thanh_cong"], nap["loi"], nap["unc_moi"], kq["refs"]), ("", len(DONG), [], 2, ["R1", "R2"]))
	la_ref = _nap([b1, b2], [to(d1[0], "R9")])[0]
	la("UNC số tham chiếu lạ: không đính, nói rõ, bảng đúng vẫn lưu", (la_ref["unc_moi"], "···R9 chưa có tiền ra trên sao kê" in la_ref["bo_tep"][0], la_ref["thanh_cong"]), (0, True, len(DONG)))
	la("bảng gộp đã lưu, tải thêm UNC đợt một vẫn nhận", _nap([], [to(d1[0], "R1")], cu=kq)[3], "")
	la("chọn trùng một bảng", lc.gop_bang([b1, b1]), b1)
	la("không có bảng", lc.gop_bang([]), None)
	hong = dict(b1, dong=[dict(b1["dong"][0], ok=False)] + b1["dong"][1:])
	lai = _tep(d1[:1], "c.pdf", "R3")
	g = lc.gop_bang([hong, lai])
	m = lc.doi_chieu_mb(d1, g, [])
	la("đợt trước hỏng, chuyển lại được", (len(m["thanh_cong"]), m["loi"], m["tong_loi"]), (len(d1), [], ""))
	m = lc.doi_chieu_mb(d1, lc.gop_bang([b1, lai]), [])
	dung("chuyển thành công hai lần thì báo", "2 lệnh mang mã này" in m["loi"][0]["cau"])
	la("khác ngày thì để trống", lc.gop_bang([b1, dict(b2, ngay_tao="2026-01-02")])["ngay_tao"], "")


@ca("v1179 lô chi: đọc từng tệp giữ đủ mọi bảng kèm tên tệp; zip UNC toàn tờ của lô khác thì từ chối khi lô chưa có bảng")
def _doc_du():
	with patch.object(lc, "_chu_pdf", lambda b: "Detailed Statement of Bulk Transaction"), patch.object(lc, "doc_bang_lo", lambda c: {"dong": []}):
		la("hai bảng", [b["tep"] for b in lc._doc_pdf_mb([("a", b""), ("b", b"")])[0]], ["a", "b"])
	f = SimpleNamespace(name="Z", file_name="z.zip")
	for ten, app, mong in (("lô khác", "APP-250909-000001", True), ("đúng lô", DONG[0]["ho_so"], False), ("không đọc được mã", "", False)):
		with patch.object(lc, "_pdf_trong", lambda *a: []), patch.object(lc, "_byte_tep", lambda f: b""), \
				patch.object(lc, "_doc_pdf_mb", lambda p: ([], [({"app": app}, "u", b"")], 0)):
			try:
				loi = "" if lc._unc_lo_tu_zip(_lo({}), f) else "?"
			except fr.ValidationError as e:
				loi = str(e)
		la(ten, "UNC của lô khác" in loi, mong)


@ca("v1179 lô chi: sao kê mang số tham chiếu của bất kỳ đợt nào cũng nhận là dòng gộp của lô")
def _nhieu_ref():
	hang = [fr._dict(name="BT-%s" % x, description="CHUYEN TIEN THEO LO " + x, reference_number="", withdrawal=1) for x in ("7001", "7002", "7003")]
	with patch.object(fr.db, "sql", lambda *a, **k: hang):
		for ref, mong in ((["7001", "7002"], ["BT-7001", "BT-7002"]), ("7002", ["BT-7002"]), ("", [])):
			la(str(ref), [x["name"] for x in lc._dong_gop("LC-260101-001", ref)], mong)
	hoi = []
	kq = lc.gop_bang([_tep(DONG[:1], "a", "7001"), _tep(DONG[1:], "b", "7002")])
	with patch.object(lc, "_hs", lambda: SimpleNamespace(_sepay_theo_ma_app=lambda d: {})), patch.object(lc, "_dong_gop", lambda ma, ref="": hoi.append(ref) or []):
		lc._sepay_lo(_lo(kq), DONG)
	la("lô hỏi đủ hai số", hoi, [["7001", "7002"]])


@ca("v1179 lô chi (kế toán báo 29/12/2026): tải bảng đợt một rồi mới tải bảng đợt hai thì giữ đủ lệnh cả hai đợt; tải lại một đợt chỉ thay đợt đó")
def _tai_lan_luot():
	d1, d2 = [d for d in DONG if d["ho_so"] not in LON], [d for d in DONG if d["ho_so"] in LON]
	b1, b2 = _tep(d1, "a.pdf", "R1"), _tep(d2, "b.pdf", "R2")
	n1, k1, _g, _l = _nap([b1])
	la("đợt một", (n1["thanh_cong"], k1["refs"]), (len(d1), ["R1"]))
	ban_cu = {k: v for k, v in k1.items() if k != "bang_theo"}
	for ten, cu in (("bản lưu mới", k1), ("bản đang lưu trên site, chưa chia theo đợt", ban_cu)):
		n2, k2, _g, loi = _nap([b2], cu=cu)
		la(ten + ": đủ cả hai đợt", (loi, n2["thanh_cong"], n2["loi"], k2["refs"]), ("", len(DONG), [], ["R1", "R2"]))
	hong = dict(b1, dong=[dict(b1["dong"][0], ok=False)] + b1["dong"][1:])
	n3, k3, _g, _l = _nap([hong], cu=k2)
	la("tải lại đợt một: thay đúng đợt đó, không cộng đôi", (n3["thanh_cong"], len(k3["dong"]), sorted(k3["refs"])), (len(DONG) - 1, len(DONG), ["R1", "R2"]))
	to = (dict(app=d1[1]["ho_so"], tien=d1[1]["so_tien"], ft="FT1", ref="R1", idx=0), "u.pdf", b"")
	la("UNC đợt một tải sau cùng vẫn nhận", (_nap([], [to], cu=k2)[3], _nap([b2], [to], cu=k1)[0]["unc_moi"]), ("", 1))
	la("bảng lô khác đang lưu nhầm thì không giữ lại", _nap([b1], cu=_tep(KHAC, "x.pdf", "R9"))[1]["refs"], ["R1"])


@ca("v1179 lô chi: đính zip UNC đợt hai không làm mất zip đợt một: thẻ hiện đủ, tải bảng sau đó đọc tờ của mọi zip, chỉ đính tờ đúng số tham chiếu")
def _hai_zip():
	tep = [fr._dict(name=n, file_name=t, file_url="/" + n) for n, t in (("F3", "unc-dot2.zip"), ("F2", "bang.pdf"), ("F1", "unc-dot1.zip"))]
	lo = _lo({})
	lo.unc_lo_tep = "F3"
	doc = lambda p: ([], [(dict(idx=0, ref="R" + p[0][-1], ft=p[0]), p[0], b"")], 0)
	with patch.object(lc.ths, "cot", lambda: []), patch.object(fr, "get_all", lambda *a, **k: tep), patch.object(fr, "get_doc", lambda dt, n: n), patch.object(lc, "_byte_tep", lambda f: b""), \
			patch.object(lc, "_pdf_trong", lambda ten, b: [ten[:-4]]), patch.object(lc, "_doc_pdf_mb", doc), \
			patch.object(fr.db, "get_value", lambda *a, **k: tep[0]):
		la("tờ của cả hai zip, đánh số lại", [(u["idx"], u["ref"]) for u, _t, _b in lc._uncs_cua_unc_lo(lo)], [(0, "R2"), (1, "R1")])
		m = lc._unc_lo_cho_man(lo, {"F"}, SimpleNamespace(VAI_FIN={"F"}, VAI_GD=set()))
		la("thẻ hiện tệp mới và tệp trước, không lẫn bảng kết quả", (m["url"], [x["url"] for x in m["cu"]]), ("/F3", ["/F1"]))
	d1 = [d for d in DONG if d["ho_so"] not in LON]
	to = lambda ref, i: (dict(app=d1[i]["ho_so"], tien=d1[i]["so_tien"], ft="FT%d" % i, ref=ref, idx=7), "u.pdf", b"")
	for ten, co, mong in (("zip hai đợt, mới có bảng đợt một", [to("R2", 0), to("R1", 1)], (1, 0)), ("không zip nào đúng", [to("R9", 0)], (0, 1))):
		n = _nap([_tep(d1, "a.pdf", "R1")], cu=None, zip_co=co)[0]
		la(ten, (n["unc_moi"], len(n["unc_bo"])), mong)
