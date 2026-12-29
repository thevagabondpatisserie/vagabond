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


@ca("v1169 lô chi: tải bảng kết quả của lô khác thì từ chối, nói ngày của bảng, không lưu gì")
def _tu_choi():
	luu = []
	lo = _lo({})
	lo.trang_thai, lo.xuat_ban, lo.ket_qua_mb = "Da xuat", 1, ""
	hs = SimpleNamespace(VAI_FIN={"F"}, _tep_hop_le=lambda t: ["F1"])
	with patch.object(lc, "_hs", lambda: hs), patch.object(lc, "_chan", lambda *a: None), patch.object(lc, "_mo", lambda m: lo), \
			patch.object(lc, "_gom_pdf_mb", lambda x: []), patch.object(lc, "_tep_cua_lo", lambda *a: []), patch.object(lc, "_luu", luu.append), \
			patch.object(fr.db, "set_value", lambda *a, **k: None), \
			patch.object(lc, "_doc_pdf_mb", lambda p: (_bang([{"ho_so": "APP-250909-000001", "so_tien": 5000}]), [], 0)):
		loi = ""
		try:
			lc.nap_ket_qua_mb("LC-260101-001", "F1")
		except fr.ValidationError as e:
			loi = str(e)
	dung("từ chối, nói ngày của bảng", "của lô khác (MB tạo ngày 01/01/2026)" in loi)
	la("không lưu", luu, [])
