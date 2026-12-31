# -*- coding: utf-8 -*-
"""v1262 Bảng thông báo và thưởng bếp nộp giấy (anh Việt 30/12/2026). Ca khẳng định việc KHÔNG được xảy ra: báo đủ giấy sai, thưởng vượt trần,
người khác thấy tin riêng, nhắc trùng. Dữ liệu giả."""

import json
import os
import shutil
import subprocess
from datetime import date, datetime, timedelta

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

gia_lap()

from vagabond import bang_tin as B, giay_bep_bo as BO, giay_bep_so_banh_thuan as G, giay_nop_thuan as T  # noqa: E402

NAY = date(2027, 1, 5)
P, K = "Bếp Pastry", "Bếp Baker"


def _luc(gio, d=NAY):
	return datetime(d.year, d.month, d.day, gio, 0)


def _to(ten, ma=("BTPM00001",), ngay=NAY, bep=P, loai="can_me", **k):
	return dict({"name": ten, "ngay": ngay, "ngay_nhan": ngay + timedelta(days=1), "bep": bep, "loai": loai, "mon": [{"ma": m, "ten": "Món " + m} for m in ma],
		"nop_luc": None, "bo_luc": None}, **k)


def _g(**k):
	return dict({"loai": "can_me", "ngay": "05/01", "can_cho": None, "ten": "", "ma_btp": "", "bep": "", "viet": True, "dong": []}, **k)


@ca("v1262 ngày làm của tờ in: trước ngày nhận một ngày, không lùi về hôm qua; không có ngày nhận thì sau 17 giờ là cho ngày mai")
def _ngay():
	la("nhận mốt", T.ngay_lam(NAY + timedelta(days=2), _luc(9)), NAY + timedelta(days=1))
	la("nhận hôm nay, in trễ", T.ngay_lam(NAY, _luc(9)), NAY)
	la("giữa ngày và chiều tối", [T.ngay_lam(None, _luc(16)), T.ngay_lam(None, _luc(17))], [NAY, NAY + timedelta(days=1)])
	la("giao thừa", T.ngay_lam(date(2027, 1, 1), datetime(2026, 12, 31, 20)), date(2026, 12, 31))


@ca("v1262 in lại, in theo cách khác thì không thêm tờ: mọi món đã nằm trên tờ phải nộp của ngày")
def _in_lai():
	dang = [_to("1", ("A", "B")), _to("2", ("C",))]
	la("đã có, thiếu một, rỗng", [T.da_co([{"ma": "A"}, {"ma": "C"}], dang), T.da_co([{"ma": "A"}, {"ma": "D"}], dang), T.da_co([], dang)], [True, False, False])
	dung("khoá theo tập món, không theo thứ tự; khác bếp thì khác khoá", T.khoa_to(NAY, P, "can_me", ["B", "A"]) == T.khoa_to(NAY, P, "can_me", ["A", "B"]) != T.khoa_to(NAY, K, "can_me", ["A", "B"]))
	la("tên bếp", [T.ghep_bep(x, [P, K]) for x in ("Pastry", "bếp baker", "Lab", "", "Bếp")], [P, K, "", "", ""])


@ca("v1262 khớp ảnh với tờ: theo mã, lệch ngày một hôm vẫn nhận; tờ còn trống, mã lạ, sai bếp, tên hợp nhiều tờ thì KHÔNG báo đã nộp")
def _khop():
	a, b = _to("a", ("BTPM00001", "BTPM00002")), _to("b", ("BTPM00003",))
	k = lambda *g, to=(a, b), luc=_luc(18): T.khop(list(g), luc, list(to))  # noqa: E731
	la("hai mục cùng tờ chỉ tính một tờ", k(_g(ma_btp="BTPM00001"), _g(ma_btp="btpm00002")), ["a"])
	la("chụp hai lần chỉ tính một tờ", k(_g(ma_btp="BTPM00001"), _g(ma_btp="BTPM00001")), ["a"])
	for ten in ("0", "z"):  # tên bản ghi đứng trước hay sau đều không được phân xử
		ac = _to(ten, ("BTPM00001", "BTPM00009"))
		la("ảnh tờ A+B, tờ A+C VẪN thiếu", k(_g(ma_btp="BTPM00001"), _g(ma_btp="BTPM00002"), to=(a, ac)), ["a"])
		la("so lại sau khi A+B đã nộp", k(_g(ma_btp="BTPM00001"), _g(ma_btp="BTPM00002"), to=(dict(a, nop_luc=_luc(18)), ac)), [])
		la("chỉ thấy món chung thì không tính tờ nào", k(_g(ma_btp="BTPM00001"), to=(a, ac)), [])
		la("chụp cả hai tờ trong một ảnh", sorted(k(*[_g(ma_btp="BTPM0000%d" % i, anh=1) for i in (1, 2, 1, 9)], to=(a, ac))), sorted(["a", ten]))
	hq, mai = _to("hq", ngay=NAY - timedelta(days=1)), _to("mai", ngay=NAY + timedelta(days=1))
	sang = lambda *to, luc=_luc(8): k(_g(ma_btp="BTPM00001", ngay=None), to=to, luc=luc)  # noqa: E731
	la("sáng nay gửi giấy không ghi ngày: hai ngày cùng món thì không đoán; hôm qua đã nộp trước đó, hay đã quá trưa, thì là của hôm nay", [sang(hq, a), sang(dict(hq, nop_luc=_luc(7)), a), sang(hq, a, luc=_luc(13)), sang(hq)], [[], ["a"], ["a"], ["hq"]])
	la("chính ảnh đã nộp cho hôm qua so lại thì không ăn sang hôm nay", sang(dict(hq, nop_luc=_luc(8)), a), [])
	la("ghi lệch ngày mà hôm trước hôm sau đều có thì không đoán", k(_g(ma_btp="BTPM00001"), to=(hq, mai)), [])
	la("mã khác hẳn thì không ghép theo tên", k(_g(ma_btp="BTPM00077", ten="Món BTPM00001")), [])
	la("lệch một ngày", k(_g(ma_btp="BTPM00003", ngay="04/01")), ["b"])
	la("lệch hai ngày thì không", k(_g(ma_btp="BTPM00003", ngay="03/01")), [])
	la("tờ còn trống", k(_g(ma_btp="BTPM00003", viet=False)), [])
	la("sai bếp", k(_g(ma_btp="BTPM00003", bep="Baker")), [])
	la("đúng bếp", k(_g(ma_btp="BTPM00003", bep="Pastry")), ["b"])
	la("tên trùng hai tờ thì không đoán", k(_g(ten="Kem trứng"), to=(_to("x", mon=[{"ma": "1", "ten": "Kem trứng dâu"}]), _to("y", mon=[{"ma": "2", "ten": "Kem trứng cam"}]))), [])
	la("một chữ chung thì không đoán", k(_g(ten="Kem"), to=(_to("x", mon=[{"ma": "1", "ten": "Kem trứng"}]),)), [])
	la("tên đúng một tờ", k(_g(ten="kem TRỨNG"), to=(_to("x", mon=[{"ma": "1", "ten": "Kem trứng"}]), _to("y", mon=[{"ma": "2", "ten": "Kem trứng cam"}]))), ["x"])
	la("gửi quá nửa đêm, giấy không ghi ngày", k(_g(ten="Món BTPM00003", ngay=None), luc=_luc(1, NAY + timedelta(days=1))), ["b"])
	qua = _to("q", ("BTPM00003",), ngay=NAY - timedelta(days=1), nop_luc=_luc(15, NAY - timedelta(days=1)))
	la("ảnh hôm qua so lại không ăn sang tờ cùng món hôm nay", k(_g(ma_btp="BTPM00003", ngay="04/01"), to=(qua, b), luc=_luc(15, NAY - timedelta(days=1))), [])
	la("ảnh hôm nay vẫn vào tờ hôm nay", k(_g(ma_btp="BTPM00003"), to=(qua, b)), ["b"])
	la("rác", k(None, "x", {"loai": "khac"}), [])


@ca("v1262 Sổ lệnh khớp theo ngày nhận in trên tờ trước, ngày bếp viết sau; hai bếp mà giấy không rõ bếp thì không đoán")
def _so_lenh():
	p, b = _to("p", ("so_lenh",), loai="so_lenh"), _to("b", ("so_lenh",), loai="so_lenh", bep=K)
	g = lambda **k: _g(**dict({"loai": "so_lenh", "ngay": None}, **k))  # noqa: E731
	la("theo ngày nhận", T.khop([g(can_cho="06/01", bep="Pastry")], _luc(18), [p, b]), ["p"])
	la("hai bếp hai tờ", T.khop([g(can_cho="06/01", bep="Pastry"), g(can_cho="06/01", bep="Baker")], _luc(18), [p, b]), ["p", "b"])
	la("không rõ bếp", T.khop([g(can_cho="06/01")], _luc(18), [p, b]), [])
	la("ngày nhận khác", T.khop([g(can_cho="09/01", bep="Pastry")], _luc(18), [p, b]), [])


@ca("v1262 Sổ lệnh 15 món in hai trang là hai tờ phải nộp: ảnh một trang KHÔNG tính trang kia, ảnh gộp hai trang tính đủ, in lại nhận ra trang cũ")
def _nhieu_trang():
	from vagabond.giay_bep_thuan import chia_so_lenh

	nhan = NAY + timedelta(days=1)
	mon = [{"ma": "TP%03d" % i, "ten": "Bánh %02d" % i, "can": 1, "bep": "Pastry"} for i in range(15)]
	trang = T.trang_so_lenh([ds for _b, ds in chia_so_lenh(mon)], nhan)
	la("hai tờ, tên", [x["ten"] for x in trang], ["Sổ lệnh sản xuất cho ngày 06/01, tờ 1", "Sổ lệnh sản xuất cho ngày 06/01, tờ 2"])
	to = [_to(str(i), loai="so_lenh", mon=x["mon"]) for i, x in enumerate(trang, 1)]
	g = lambda *ma, **k: _g(**dict({"loai": "so_lenh", "ngay": None, "can_cho": "06/01", "bep": "Pastry", "dong": [{"ma": m, "ten": "", "so": 1} for m in ma]}, **k))  # noqa: E731
	k = lambda *gs, to=to: T.khop(list(gs), _luc(18), to)  # noqa: E731
	la("trang một, chụp hai lần", k(g("TP000", "TP003"), g("TP000")), ["1"])
	la("trang hai", k(g("TP014")), ["2"])
	la("máy đọc gộp hai trang", k(g("TP001", "TP014")), ["1", "2"])
	la("không đọc được món nào thì không đoán", k(g()), [])
	la("chỉ có tên", k(g(dong=[{"ma": "", "ten": "bánh 14", "so": 2}])), ["2"])
	la("trang một nộp rồi, gửi lại ảnh trang một", k(g("TP000"), to=[dict(to[0], nop_luc=_luc(15)), to[1]]), [])
	la("in lại cùng ngày nhận, ngày nhận khác, tờ trống", [(T.so_lenh_cu(trang[1], d, to) or {}).get("name") for d in (nhan, nhan + timedelta(days=1), None)], ["2", None, "2"])
	# Phiếu thêm hai món đứng đầu rồi in lại: món 12, 13 trôi từ trang một sang trang hai.
	them = [{"ma": "TPX%d" % i, "ten": "Bánh 0%s" % c, "can": 1, "bep": "Pastry"} for i, c in enumerate("ab")]
	moi = T.trang_so_lenh([ds for _b, ds in chia_so_lenh(them + mon)], nhan)
	dung("món 13 trôi trang", "TP013" in [m["ma"] for m in moi[1]["mon"]])
	sau = [dict(t, mon=T.gop_mon(t["mon"], x["mon"])) for t, x in zip(to, moi)]
	cu1 = g(*["TP%03d" % i for i in range(14)])
	la("ảnh trang một bản in trước: trang hai VẪN thiếu", k(cu1, to=sau), ["1"])
	la("trang một đã nộp, ảnh cũ so lại: trang hai VẪN thiếu", k(cu1, to=[dict(sau[0], nop_luc=_luc(15)), sau[1]]), [])
	la("chỉ thấy món đã trôi thì không đoán", k(g("TP013"), to=sau), [])
	la("trang hai bản mới", k(g("TP013", "TP014"), to=sau), ["2"])
	la("không đọc được ngày nhận, hai ngày nhận cùng món thì không đoán", k(g("TP000", can_cho=None), to=to + [dict(to[0], name="3", ngay_nhan=nhan + timedelta(days=1))]), [])
	muon = [dict(t, creation=_luc(19)) for t in to]
	la("ảnh gửi trước lúc in", (k(g("TP014"), to=muon), T.khop([_g(ma_btp="BTPM00001")], _luc(18), [_to("a", creation=_luc(19))])), ([], []))
	la("một bếp hai cách ghi", T.goc_bep("Bếp Pastry"), T.goc_bep("Pastry"))


@ca("v1262 ngày đủ giấy: nộp hết trước 12 giờ trưa hôm sau; nộp trễ, ngày không in tờ nào thì KHÔNG đủ; tờ quản lý đã bỏ thì không tính")
def _du():
	mai = NAY + timedelta(days=1)
	dem = lambda to, bay: T.dem_ngay(to, NAY, bay)["du"]  # noqa: E731
	la("đúng hạn", dem([_to("1", nop_luc=_luc(12, mai))], _luc(20)), 1)
	la("trễ một phút", dem([_to("1", nop_luc=_luc(12, mai) + timedelta(minutes=1))], _luc(13, mai)), 0)
	la("còn hạn", dem([_to("1")], _luc(12, mai)), None)
	la("không in", dem([], _luc(13, mai)), 0)
	la("bỏ một tờ", dem([_to("1", nop_luc=_luc(15)), _to("2", bo_luc=_luc(15))], _luc(20)), 1)
	la("bỏ hết thì không thành ngày đủ", dem([_to("1", bo_luc=_luc(15))], _luc(13, mai)), 0)


@ca("v1262 tuần đạt từ số ngày đã đặt, Chủ Nhật không tính; chốt được từ sau trưa Chủ Nhật")
def _tuan():
	t2 = date(2027, 1, 4)
	to = lambda n: [_to(str(i), ngay=t2 + timedelta(days=i), nop_luc=_luc(15, t2 + timedelta(days=i))) for i in n]  # noqa: E731
	cn = t2 + timedelta(days=6)
	la("năm ngày đạt", (T.tuan(to(range(5)), t2, _luc(13, cn), 5)["so"], T.tuan(to(range(5)), t2, _luc(13, cn), 5)["dat"]), (5, 1))
	ba = T.tuan(to((0,)) + [_to("thiếu", ngay=t2 + timedelta(days=2))], t2, _luc(13, t2 + timedelta(days=3)), 5)["ngay"]
	la("đủ, không in, thiếu, còn hạn", [(x["du"], x["in"]) for x in ba[:4]], [(1, 1), (0, 0), (0, 1), (None, 0)])
	la("bốn ngày cộng Chủ Nhật không đạt", T.tuan(to((0, 1, 2, 3, 6)), t2, _luc(13, cn), 5)["dat"], 0)
	la("mốc chốt", [T.tuan_chot_duoc(t2, _luc(12, cn)), T.tuan_chot_duoc(t2, _luc(12, cn) + timedelta(seconds=1))], [False, True])
	la("câu", [T.cau_tuan(3, 0), T.cau_tuan(3, 5), T.cau_tuan(5, 5)], ["Tuần này đủ giấy 3 ngày", "Đủ giấy 3 ngày, còn cần 2 ngày", "Đủ giấy 5 ngày, tuần này đạt"])


CD = {"bat": 1, "tu_tuan": date(2027, 1, 4), "so_tuan": 2, "muc": 50000, "tran": 2200000, "so_ngay_dat": 5}


@ca("v1262 thưởng: dự trù 22 người 2 tuần là 2.200.000 đ; KHÔNG soạn khi tắt, ngoài chương trình, chưa hết hạn, không ai đạt, hay vượt trần dù một đồng")
def _tran():
	la("dự trù", T.du_tru(22, 50000, 2), 2200000)
	t, sau = CD["tu_tuan"], datetime(2027, 1, 10, 13)
	loi = lambda t=t, cd=CD, bay=sau, n=22, da=0: T.loi_soan(t, cd, bay, n, da)  # noqa: E731
	la("đúng trần thì được", [loi(), loi(da=1100000)], ["", ""])
	dung("vượt một đồng", "vượt" in loi(da=1100001))
	dung("tắt", "tắt" in loi(cd=dict(CD, bat=0)))
	dung("ngoài chương trình", all("không nằm" in loi(t=x) for x in (date(2027, 1, 18), date(2027, 1, 5), date(2026, 12, 28), None)))
	dung("chưa hết hạn", "chưa hết hạn" in loi(bay=datetime(2027, 1, 10, 12)))
	dung("không ai đạt", "không có thưởng" in loi(n=0))
	la("cài đặt đúng", T.loi_cai_dat(CD, 22), "")
	dung("cài đặt sai", all(T.loi_cai_dat(dict(CD, **x), 22) for x in ({"tu_tuan": date(2027, 1, 5)}, {"tu_tuan": None}, {"so_tuan": 0}, {"so_ngay_dat": 7}, {"muc": 0}, {"tran": 1099999})))


@ca("v1262 nhắc hai lần mỗi ca: qua nửa ca và 30 phút cuối; đã nhắc thì thôi, ngoài ca không nhắc, lỡ mốc giữa thì chỉ nhắc mốc cuối; lời nhắc không nêu tên ai")
def _nhac():
	c = {"u": "a@example.com", "bep": P, "bd": _luc(6), "kt": _luc(14)}
	n = lambda bay, da=(): [k.split("|")[2] for k, _u in T.moc_nhac([c], bay, da)]  # noqa: E731
	la("theo giờ", [n(_luc(5)), n(_luc(9)), n(_luc(10)), n(_luc(13) + timedelta(minutes=30)), n(_luc(14))], [[], [], ["giua"], ["cuoi"], []])
	k = T.moc_nhac([c], _luc(10), ())[0][0]
	la("đã nhắc", n(_luc(11), {k: 1}), [])
	la("một người hai dòng lịch trùng", len(T.moc_nhac([c, c], _luc(10), ())), 1)
	la("câu", T.cau_nhac(5, ["A", "B", "C", "D", "E"]), ("Còn thiếu 5 tờ giấy", "A, B, C và 2 tờ khác. Mở Bảng thông báo ở Nhân sự, xung phong nhận một tờ."))


@ca("v1262 giấy in theo bộ: mỗi tờ giấy một tờ phải nộp kèm mọi mã trên tờ; tờ chỉ có phần ráp bánh thì không đòi nộp")
def _bo():
	kh = lambda ma, to: {"ma": ma, "ten": "Món " + ma, "to": to}  # noqa: E731
	bo = [{"bep": P, "ten": "Mẫu Dâu", "rap": [{"to": 1}], "khoi": [kh("A", 2), kh("B", 2), kh("C", 3)]}, {"bep": K, "ten": "Dùng chung", "rap": [], "khoi": [kh("D", 1)]}]
	la("tờ", [(x["bep"], x["ten"], [m["ma"] for m in x["mon"]]) for x in BO.to_phai_nop(bo)], [(P, "Mẫu Dâu, tờ 2/3", ["A", "B"]), (P, "Mẫu Dâu, tờ 3/3", ["C"]), (K, "Dùng chung", ["D"])])
	la("một bếp", [x["ten"] for x in BO.to_phai_nop(bo, K)], ["Dùng chung"])
	la("máy đọc giữ ô mới, không cắt ở 20 mục", len(G.to_giay_bep({"to": [_g(ma_btp="M%d" % i) for i in range(25)]}, 1)), 25)
	dung("lời dặn máy đọc có mã, bếp, đã viết hay chưa", all('"%s"' % x in G.HOI for x in ("ma_btp", "bep", "viet")))


def _tin(**k):
	return dict({"loai": "chung", "pham_vi": "cong_ty", "bo_phan": None, "nguoi": None, "thu": "", "tu_ngay": NAY, "den_ngay": NAY, "ghim_boi": "gd@example.com"}, **k)


@ca("v1262 ai thấy tin ghim: tin riêng chỉ đúng người và người ghim, tin bộ phận không lọt sang bộ phận khác, hết hạn là tự gỡ, nhắc theo thứ")
def _thay():
	t = lambda tin, u="a@example.com", bp="P": B.thay_tin(tin, u, bp, NAY)  # noqa: E731
	la("cả công ty", [t(_tin()), t(_tin(den_ngay=NAY - timedelta(days=1))), t(_tin(tu_ngay=NAY + timedelta(days=1)))], [True, False, False])
	la("riêng", [t(_tin(pham_vi="nguoi", nguoi=x)) for x in ("a@example.com", "b@example.com")], [True, False])
	la("bộ phận", [t(_tin(pham_vi="bo_phan", bo_phan=x), bp=y) for x, y in (("P", "P"), ("K", "P"), ("", ""), (None, None))], [True, False, False, False])
	la("người ghim thấy tin mình", t(_tin(pham_vi="nguoi", nguoi="b@example.com"), u="gd@example.com"), True)
	la("theo thứ, 05/01/2027 là thứ Ba", [t(_tin(loai="nhac", thu=x)) for x in ("1", "0,2", "")], [True, False, True])


@ca("v1262 kiểm tin ghim: thiếu tiêu đề, quá dài, quá hạn, quá 60 ngày, thứ không rơi vào ngày nào thì chặn")
def _kiem():
	d = {"loai": "chung", "pham_vi": "cong_ty", "tieu_de": " Họp  chung ", "noi_dung": "", "den_ngay": NAY}
	la("gọn chữ", B.kiem_tin(d, NAY)["tieu_de"], "Họp chung")
	for nhan, x in (("tiêu đề", {"tieu_de": " "}), ("dài", {"tieu_de": "a" * 81}), ("nội dung", {"noi_dung": "a" * 501}), ("quá hạn", {"den_ngay": NAY - timedelta(days=1)}), ("không ngày", {"den_ngay": None}),
			("60 ngày", {"den_ngay": NAY + timedelta(days=61)}), ("loại", {"loai": "x"}), ("phạm vi", {"pham_vi": "x"}), ("thứ", {"loai": "nhac", "thu": "4"})):
		nem(nhan, lambda x=x: B.kiem_tin(dict(d, **x), NAY), ValueError)
	la("thứ lạ bị bỏ", B.kiem_tin(dict(d, loai="nhac", thu="1,9,x"), NAY)["thu"], "1")


@ca("v1262 ngày lễ trên bảng: gần nhất trong 7 ngày, qua năm mới, ngày đã bỏ thì không hiện")
def _le():
	co = [{"ngay": "2027-01-01", "ten": "Tết Dương lịch"}]
	la("trước 7 ngày", [B.le_sap_toi(d, co, [], []) for d in (date(2026, 12, 25), date(2026, 12, 24), date(2027, 1, 2))], [(date(2027, 1, 1), "Tết Dương lịch"), None, None])
	la("đã bỏ", B.le_sap_toi(date(2026, 12, 31), co, [], ["2027-01-01"]), None)
	la("thêm tay", B.le_sap_toi(NAY, [], ["2027-01-06"], []), (date(2027, 1, 6), "Ngày lễ"))


@ca("v1262 màn: tối đa 5 tờ rồi Xem tất cả, chữ người nhập được thoát, tờ đã có người nhận thì không còn nút xung phong, nút ⋯ chỉ cho quản lý")
def _man():
	if not shutil.which("node"):
		return
	goc = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
	s = open(os.path.join(goc, "public/js/bep/02-trang-chu.js"), encoding="utf-8").read()
	ma = s[s.index("var BTB_MAU ="):s.index("var btbS =")]
	js = """function h(s){return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;')} var CC_CUA={hinh:function(){return '<path/>'}};
%s
function G(sua){return {bep:'B',xong:1,tong:7,doc:1,sua:sua,cau:'c',tuan:[{t:'T2',du:0,in:0},{t:'T3',du:0,in:1}],thieu:[{ma:'1',ten:'<b>x</b>',nhan:''},{ma:'2',ten:'y',nhan:'N',cua_toi:0},{ma:'3',ten:'z',nhan:'T',cua_toi:1},{ma:'4',ten:'a'},{ma:'5',ten:'b'},{ma:'6',ten:'c'}]}}
function T(n){var r=[];for(var i=0;i<n;i++)r.push({ma:'t'+i,nhan:'n',ten:'<i>',phu:'',mau:'trang',dinh:'#000'});return r}
function D(s,k){return s.split(k).length-1}
var M={het:0,giay:{}},a=btbBang({giay:[G(0)],to:T(7)},M),b=btbBang({giay:[G(1)],to:T(7)},{het:1,giay:{B:1}}),c=btbBang({giay:[],to:[]},M);
console.log(JSON.stringify([D(a,'data-btbto='),D(a,'còn 3 tờ'),D(a,'data-btblam='),D(a,'data-btbthoi='),D(a,'data-btbsua='),D(a,'Xem cả 6 tờ'),D(b,'data-btbto='),D(b,'data-btblam='),D(b,'data-btbsua='),D(a+b,'<b>x')+D(a+b,'<i>'),D(c,'chưa có tin nào'),D(c,'data-btbghim'),D(a,'không in tờ nào'),D(a,'"chưa đủ giấy"')]));""" % ma
	r = subprocess.run(["node", "-e", js], capture_output=True, text=True)
	dung("chạy được: %s" % r.stderr[-300:], r.returncode == 0)
	la("đếm", json.loads(r.stdout), [4, 1, 2, 1, 0, 1, 7, 4, 6, 0, 1, 0, 1, 1])
