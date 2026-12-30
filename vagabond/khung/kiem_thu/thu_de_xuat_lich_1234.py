"""Ca kiểm v1234: Máy đề xuất lịch và báo ngày không làm được.

Phần thuần và phần đọc với bản giả; màn chạy trong hanh_vi/xep_lich_ca_tuan_950.js, cham_cong_703.js; ghi thật, bấm
lại, bản vá trên ERPNext ở kiem_that/thu_de_xuat_lich_1234.py. Dữ liệu giả.
"""

import datetime
from unittest.mock import patch

from vagabond import cham_cong as cc
from vagabond import de_xuat_lich as dx
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_lich_tu_chay_955 import T, _cd


def _cho(can=1, toi_da=2, ngay=7):
	return [{"ngay": T + datetime.timedelta(days=i), "ca": c, "gio_vao": a, "gio_ra": b, "nghi_giua": 30, "can": can, "toi_da": toi_da, "co": 0}
		for i in range(ngay) for c, a, b in (("fs", "06:00", "14:30"), ("ft", "14:30", "23:00"))]


def _ng(ma, cho, ban=(), tg=1, toi_da=6, co=(), chi=None):
	return {"ma": ma, "tg": tg, "toi_da": toi_da, "nhan": {i for i, x in enumerate(cho) if (x["ngay"] - T).days not in ban and (not chi or x["ca"] in chi)}, "co": list(co), "cuoi_tuan": 0}


def _dem(cho, kq):
	return [sum(1 for _m, i in kq if i == j) for j in range(len(cho))]


def _toi_sang(cho, kq):
	return sum(len(dx.toi_roi_sang([cho[i] for m, i in kq if m == nguoi])) for nguoi in {m for m, _i in kq})


@ca("v1234 chia ca: đủ người mỗi ca, không quá tối đa, mỗi người một ca một ngày, không xếp vào ngày bận, sáng tối đều, cùng đầu vào cùng kết quả")
def _chia():
	cho = _cho()
	nguoi = [_ng("E1", cho, (0,)), _ng("E2", cho, (3, 4)), _ng("E3", cho)]
	kq = dx.giai(nguoi, cho, 48, "a")
	dem = _dem(cho, kq)
	dung("đủ và không dư", min(dem) >= 1 and max(dem) <= 2)
	la("chạy lại y hệt", dx.giai(nguoi, cho, 48, "a"), kq)
	for n in nguoi:
		cua = [cho[i] for m, i in kq if m == n["ma"]]
		la("mỗi ngày một ca, không quá sáu " + n["ma"], (len({x["ngay"] for x in cua}) == len(cua), len(cua) <= 6), (True, True))
		dung("chỉ chỗ nhận được", all(i in n["nhan"] for m, i in kq if m == n["ma"]))
		dung("xoay sáng tối", abs(sum(1 if x["ca"] == "fs" else -1 for x in cua)) <= 2)
	la("tránh được thì không làm tối rồi sáng", _toi_sang(cho, kq), 0)
	la("ngoài giờ chuẩn tuần thì thôi", max(sum(1 for m, _i in dx.giai(nguoi, cho, 16, "a") if m == n["ma"]) for n in nguoi), 2)
	hep = _cho(1, 1)
	la("năm người mà mỗi ca tối đa một thì không ca nào hai người", set(_dem(hep, dx.giai([_ng("E%d" % i, hep) for i in range(5)], hep, 48))), {1})
	la("không có chỗ, không có người", (dx.giai(nguoi, [], 48), dx.giai([], cho, 48)), ([], []))


@ca("v1234 tối rồi sáng hôm sau: tránh khi còn cách khác, vẫn xếp khi không còn ai để ca không bỏ trống, và kể ra đúng ngày")
def _toi():
	cho = [x for x in _cho(ngay=2) if (x["ngay"], x["ca"]) in ((T, "ft"), (T + datetime.timedelta(days=1), "fs"))]
	kq = dx.giai([_ng("E1", cho)], cho, 48)
	la("một người thì làm cả hai", len(kq), 2)
	la("kể ngày", dx.toi_roi_sang([cho[i] for _m, i in kq]), ["2026-12-29"])
	la("hai người thì mỗi người một ca", _toi_sang(cho, dx.giai([_ng("E1", cho, tg=0), _ng("E2", cho, tg=0)], cho, 48)), 0)
	la("sáng rồi tối hôm sau thì không tính", dx.toi_roi_sang([_cho()[0], _cho()[3]]), [])


@ca("v1234 Thu ngân không đủ người: bật MOD mở ca thì chừa đúng ca mở đầu ngày, mọi ca đóng đều có người; tắt thì không ưu tiên bên nào")
def _mod():
	cho = _cho()
	dx.danh_dau_mod(cho)
	la("ca vào sớm nhất của ngày", [x["mod"] for x in cho[:4]], [1, 0, 1, 0])
	for hat in ("a", "b", "c"):
		dem = _dem(cho, dx.giai([_ng("E1", cho), _ng("E2", cho)], cho, 48, hat))
		la("hai người, mười hai ca", sum(dem), 12)
		la("ca đóng đủ, ca mở thiếu hai", ([n for x, n in zip(cho, dem) if x["ca"] == "ft"], sum(1 for x, n in zip(cho, dem) if x["ca"] == "fs" and not n)), ([1] * 7, 2))
	loi, r = cc.kiem_cai_dat({"bo_phan": {"BP1": {"phu_trach": ["a@example.com"]}}}, {"bo_phan": {"BP1": {"mod_mo": 1}}})
	la("màn cũ không gửi ô mới thì giữ", (loi, r["bo_phan"]["BP1"]["mod_mo"]), ("", 1))
	la("tắt được", cc.kiem_cai_dat({"bo_phan": {"BP1": {"mod_mo": 0}}}, {"bo_phan": {"BP1": {"mod_mo": 1}}})[1]["bo_phan"]["BP1"]["mod_mo"], 0)


@ca("v1234 người bán thời gian chỉ lấp chỗ thiếu, không lấy chỗ dư của người toàn thời gian; ca đã có người thì không xếp thêm quá tối đa")
def _ban_tg():
	cho = _cho()
	kq = dx.giai([_ng("E1", cho), _ng("E2", cho), _ng("E3", cho), _ng("P1", cho, tg=0, toi_da=3)], cho, 48)
	la("ba người toàn thời gian đủ rồi", [m for m, _i in kq if m == "P1"], [])
	kq = dx.giai([_ng("E1", cho), _ng("E2", cho), _ng("P1", cho, tg=0, toi_da=3)], cho, 48)
	la("thiếu hai chỗ thì lấp hai", (len([m for m, _i in kq if m == "P1"]), min(_dem(cho, kq))), (2, 1))
	for x in cho:
		x["co"] = 2
	la("đủ người rồi", dx.giai([_ng("E1", cho)], cho, 48), [])


@ca("v1234 (Codex 1265) đề xuất giữa tuần: ca đã làm đầu tuần vẫn tính vào sáu ca, toàn thời gian luôn còn một ngày nghỉ; không đòi nhiều hơn số ngày còn lại; bán thời gian theo mức quen làm")
def _giua_tuan():
	den = T + datetime.timedelta(days=6)

	def con(so_co, tu, tg=1, muc=3):
		return dx.con_xep(tg, [{"ngay": T + datetime.timedelta(days=i)} for i in so_co], T + datetime.timedelta(days=tu), den, muc)
	la("làm Hai tới Tư, xếp từ Thứ Năm", con((0, 1, 2), 3), 3)
	la("cả tuần trống", con((), 0), 6)
	la("đầu tuần chưa làm, còn ba ngày", con((), 4), 3)
	la("đã có ca trong các ngày còn lại", con((0, 4, 5), 4), 1)
	la("đủ sáu", con(range(6), 6), 0)
	la("bán thời gian", (con((0, 1), 3, 0), con((0, 1, 2, 3), 4, 0)), (1, 0))


@ca("v1234 báo bận: hạn hết Thứ Sáu tuần trước, qua năm mới vẫn đúng; ngày ngoài tuần, ngày đã có ca, đang đăng ký ca thì nói cách gỡ; báo rỗng là làm được cả tuần")
def _bao():
	la("hạn", [str(dx.han_ban(d)) for d in (T, T + datetime.timedelta(days=6), datetime.date(2027, 1, 4))], ["2026-12-25", "2026-12-25", "2027-01-01"])
	la("đọc danh sách", [dx.doc_ngay(x) for x in ('["2026-12-29","2026-12-28","2026-12-29"]', "[]", None, "", "{", '{"a":1}', "[1]", '["x"]')],
		[["2026-12-28", "2026-12-29"], [], [], None, None, None, None, None])

	def kiem(moi, cu=(), gui=(), dk=()):
		return dx.kiem_ban(moi, list(cu), T, set(gui), set(dk))
	la("rỗng", kiem([]), ("", []))
	la("bỏ hết ngày cũ", kiem([], ["2026-12-29"]), ("", []))
	la("lưu", kiem(["2026-12-29"]), ("", ["2026-12-29"]))
	dung("hỏng", "không đúng" in kiem(None)[0])
	dung("ngoài tuần", "trong tuần" in kiem(["2027-01-04"])[0])
	dung("đã có ca", "Nhường ca" in kiem(["2026-12-29"], gui=["2026-12-29"])[0])
	dung("đang đăng ký", "đang đăng ký" in kiem(["2026-12-29"], dk=["2026-12-29"])[0])
	la("đã báo trước đó thì giữ được", kiem(["2026-12-29"], cu=["2026-12-29"], gui=["2026-12-29"]), ("", ["2026-12-29"]))


@ca("v1234 báo bận quá hạn thì máy chủ chặn, đúng ngày hạn thì vẫn được")
def _han():
	goi = []

	def lich(*a):
		goi.append(a)
		raise RuntimeError("đã đọc lịch")
	with patch.object(cc, "toi", lambda: cc.frappe._dict(nhan_vien="E1")), patch.object(cc, "_cd", _cd), patch.object(dx.tl, "_lich_khoa", lich):
		for hn, loi in (("2026-12-26", "Hạn báo ngày bận"), ("2026-12-25", "đã đọc lịch")):
			with patch.object(cc, "_hom_nay", lambda: cc.ngay(hn)):
				try:
					dx.bao_ban(str(T), "[]")
				except Exception as e:
					dung(hn, loi in str(e))
	la("chỉ ngày trong hạn mới đọc tới lịch", len(goi), 1)


@ca("v1234 câu nói vì sao ca còn trống: gọn, có số người, không ai thì nói rõ")
def _vi_sao():
	la("nhiều lý do", dx.vi_sao_trong({"ban": 2, "du": 1, "khac": 0}), "2 người báo bận hoặc nghỉ, 1 người đã đủ ca trong tuần")
	la("không ai", dx.vi_sao_trong({}), "Bộ phận chưa có người nhận được ca này")
	cho = _cho(ngay=1)
	nguoi = [dict(_ng("E1", cho, (0,)), nghi={"2026-12-28"}, chua_bao=False), dict(_ng("E2", cho), nghi=set(), chua_bao=False), dict(_ng("P1", cho, (0,), tg=0), nghi=set(), chua_bao=True)]
	la("đếm", dx._dem_ly_do(cho[0], 0, nguoi, [("E2", 1)], 48, cho), {"ban": 1, "co_ca": 1, "chua_bao": 1})
