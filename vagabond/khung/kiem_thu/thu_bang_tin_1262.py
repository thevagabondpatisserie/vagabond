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

from vagabond import bang_tin as B, giay_bep_so_banh_thuan as G, giay_nop_thuan as T  # noqa: E402

NAY = date(2027, 1, 5)
P, K = "Bếp Pastry", "Bếp Baker"


def _luc(gio, d=NAY):
	return datetime(d.year, d.month, d.day, gio, 0)


def _to(ten, ma="BTPB00001", ngay=NAY, bep=P, **k):
	return dict({"name": ten, "ngay": ngay, "bep": bep, "loai": T.MON, "mon": [{"ma": ma}], "nop_luc": None, "bo_luc": None}, **k)


def _g(**k):
	return dict({"loai": "can_me", "ngay": "05/01", "ten": "", "ma_btp": "", "bep": "", "viet": True, "dong": []}, **k)


@ca("v1271 ngày bếp làm một phiếu: trước ngày nhận một ngày; lập tối hôm trước cho ngày mai là việc của ngày mai, KHÔNG phải của hôm đã qua")
def _ngay():
	la("nhận mốt, nhận mai", [T.ngay_lam(NAY + timedelta(days=i), _luc(9)) for i in (2, 1)], [NAY + timedelta(days=1), NAY])
	la("nhận hôm nay, lập sáng nay", T.ngay_lam(NAY, _luc(9)), NAY)
	la("16 giờ và 17 giờ, nhận mai", [T.ngay_lam(NAY + timedelta(days=1), _luc(x)) for x in (16, 17)], [NAY, NAY + timedelta(days=1)])
	la("giao thừa", T.ngay_lam(date(2027, 1, 1), datetime(2026, 12, 31, 20)), date(2027, 1, 1))
	la("tên bếp", [T.ghep_bep(x, [P, K]) for x in ("Pastry", "bếp baker", "Lab", "", "Bếp")], [P, K, "", "", ""])


@ca("v1271 chia món cả tuần: mỗi món ghi một lần, chia đều sáu ngày, tối đa 15 món; món chưa có công thức trước; soạn lại KHÔNG thêm quá số, không giao lại món đã ghi hay vừa giao hôm qua")
def _giao():
	t2 = date(2027, 1, 4)
	can = [{"ma": "M%02d" % i, "ten": "Món %02d" % i, "moi": 1 if i == 50 else 0, "me": i} for i in range(60)]
	giao = lambda to, d=t2, can=can, lan={}: [x["ma"] for x in T.giao_mon(can, to, d, lan)]  # noqa: B006, E731
	ng = giao([])
	la("60 món, 6 ngày; chưa có công thức trước, rồi nhiều mẻ nhất", (len(ng), ng[:3]), (10, ["M50", "M59", "M58"]))
	la("lâu chưa ghi nhất trước", giao([], can=can[:12], lan={m: date(2026, 12, 1) for m in ("M11", "M10")})[:2], ["M09", "M08"])
	nay = [_to(m, m, t2) for m in ng]
	la("soạn lại", giao(nay), [])
	la("phiếu tới thêm 12 món thì bù 2", len(giao(nay, can=can + [{"ma": "X%d" % i, "ten": "x", "me": 1} for i in range(12)])), 2)
	la("món đã bỏ thì không giao món thay", giao([dict(nay[0], bo_luc=_luc(9))] + nay[1:]), [])
	la("ghi thêm món ngoài danh sách thì tính vào số của ngày", len(giao([_to("t", "M01", t2, nop_luc=_luc(9, t2))])), 9)
	mai = giao([dict(x, nop_luc=_luc(15, t2)) for x in nay], t2 + timedelta(days=1))
	la("ngày thứ hai: 50 món, 5 ngày, không trùng", (len(mai), set(mai) & set(ng)), (10, set()))
	thieu = giao(nay, t2 + timedelta(days=1))
	dung("hôm qua chưa ghi thì hôm nay không giao lại", not set(thieu) & set(ng))
	dung("tới thứ Tư thì xếp sau món chưa giao lần nào", not set(giao(nay, t2 + timedelta(days=2))) & set(ng))
	la("thứ Năm, tối đa 15; thứ Bảy ít món thì giao hết; Chủ Nhật không giao", [len(giao([], t2 + timedelta(days=i), c)) for i, c in ((3, can), (5, can[:7]), (6, can))], [15, 7, 0])
	het, to = set(), []
	for i in range(6):
		d = t2 + timedelta(days=i)
		moi = giao(to, d)
		dung("không món nào giao hai lần", not het & set(moi))
		het |= set(moi)
		to += [_to(m, m, d, nop_luc=_luc(15, d)) for m in moi]
	la("hết tuần đủ 60 món", len(het), 60)
	la("bếp tự ghi món khác thì số món giao không đổi, soạn lại cũng không thêm", [len(giao([_to(m, m, t2, nop_luc=_luc(9, t2), them=1) for m in ("LA1", "LA2", "LA3")] + [_to(m, m, t2) for m in co], t2)) for co in ((), giao([], t2))], [10, 0])


DM = T.danh_muc([{"ma": m, "ten": t} for m, t in (("BTPB00001", "BTP Vanilla Chantilly, kem tươi vani"), ("BTPB00002", "Mango Compote, mứt xoài (Cát Chu)"),
	("BTPB00003", "Plain Dough, bột croissant"), ("BTPB00004", "Matcha Dough, bột croissant matcha"), ("BTPB00005", "Dark Mousse, mousse sô cô la"), ("BTPB00006", "Milk Mousse, mousse sô cô la"))])


@ca("v1271 tên viết tay trên sổ, giấy trắng ra đúng món: đủ tên, nửa tiếng Anh, nửa tiếng Việt, không dấu; hợp hai món, một chữ chung, mã lạ thì KHÔNG đoán")
def _ten():
	t = lambda ten, ma="": (T.tim_mon(ma, ten, DM) or {}).get("ma")  # noqa: E731
	la("ra món", [t(x) for x in ("Vanilla Chantilly, kem tươi vani", "VANILLA chantilly", "kem tuoi vani", "Mứt xoài", "mứt xoài (Cát Chu)", "bột croissant", "bột matcha")],
		["BTPB00001"] * 3 + ["BTPB00002"] * 2 + ["BTPB00003", "BTPB00004"])
	la("không đoán", [t(x) for x in ("mousse sô cô la", "mousse", "kem", "Kem trứng", "", None, "kem tươi vani dâu")], [None] * 7)
	la("theo mã, mã thắng tên, mã lạ", [t("Mứt xoài", x) for x in ("btpb00001", "BTPB00099")], ["BTPB00001", None])


@ca("v1271 khớp ảnh với món phải ghi: lệch ngày một hôm vẫn nhận; tờ còn trống, Sổ lệnh, hợp hai ngày thì KHÔNG báo đã ghi; món ghi ngoài danh sách giao thì ghi thêm một lần một tuần")
def _khop():
	a, b = _to("a"), _to("b", "BTPB00002")
	k = lambda *g, to=(a, b), luc=_luc(18): T.khop(list(g), luc, list(to), DM)  # noqa: E731
	x = lambda *g, **q: k(*g, **q)[0]  # noqa: E731
	la("theo mã, theo tên viết tay, chụp hai lần", [x(_g(ma_btp="BTPB00001")), x(_g(ten="kem tươi vani")), x(_g(ma_btp="BTPB00001"), _g(ten="Vanilla Chantilly"))], [["a"]] * 3)
	la("lệch một ngày", x(_g(ma_btp="BTPB00002", ngay="04/01")), ["b"])
	la("còn trống, sổ lệnh, rác", k(_g(ma_btp="BTPB00001", viet=False), _g(loai="so_lenh", ma_btp="BTPB00001"), None, "x"), ([], []))
	la("rỗng", k(*[]), ([], []))
	la("món đã bỏ", k(_g(ma_btp="BTPB00001"), to=(dict(a, bo_luc=_luc(9)),)), ([], []))
	hq, mai = _to("hq", ngay=NAY - timedelta(days=1)), _to("mai", ngay=NAY + timedelta(days=1))
	sang = lambda *to, luc=_luc(8): x(_g(ma_btp="BTPB00001", ngay=None), to=to, luc=luc)  # noqa: E731
	la("sáng nay gửi giấy không ghi ngày: hai ngày cùng món thì không đoán; hôm qua đã ghi trước đó, hay đã quá trưa, thì là của hôm nay",
		[sang(hq, a), sang(dict(hq, nop_luc=_luc(7)), a), sang(hq, a, luc=_luc(13)), sang(hq)], [[], ["a"], ["a"], ["hq"]])
	la("chính ảnh đã tính cho hôm qua so lại thì không ăn sang hôm nay", sang(dict(hq, nop_luc=_luc(8)), a), [])
	la("ghi lệch ngày mà hôm trước hôm sau đều có thì không đoán", k(_g(ma_btp="BTPB00001"), to=(hq, mai)), ([], []))
	la("gửi quá nửa đêm, giấy không ghi ngày", x(_g(ten="mứt xoài", ngay=None), luc=_luc(1, NAY + timedelta(days=1))), ["b"])
	them = lambda *g, **q: [(y["ma"], y["ngay"].day) for y in k(*g, **q)[1]]  # noqa: E731
	la("ngoài danh sách giao, chụp hai lần", them(_g(ten="Plain Dough"), _g(ten="bột croissant")), [("BTPB00003", 5)])
	la("đã ghi hôm trước trong tuần thì thôi", them(_g(ma_btp="BTPB00003"), to=(_to("c", "BTPB00003", NAY - timedelta(days=1), nop_luc=_luc(15, NAY - timedelta(days=1))),)), [])
	la("đã ghi tuần trước thì thêm", them(_g(ma_btp="BTPB00003"), to=(_to("c", "BTPB00003", date(2027, 1, 2), nop_luc=_luc(15, date(2027, 1, 2))),)), [("BTPB00003", 5)])
	la("giấy cũ gửi quá trưa hôm sau, hay đề ngày chưa tới: tính cho ngày gửi", [them(_g(ma_btp="BTPB00003", ngay=d)) for d in ("03/01", "08/01")], [[("BTPB00003", 5)]] * 2)
	la("giấy hôm qua gửi sáng nay vẫn là hôm qua", them(_g(ma_btp="BTPB00003", ngay="04/01"), luc=_luc(9)), [("BTPB00003", 4)])
	la("mã lạ", k(_g(ma_btp="BTPB00099", ten="mứt xoài")), ([], []))
	dung("lời dặn máy đọc có mã, đã viết hay chưa, sổ tay và giấy trắng", all(y in G.HOI for y in ('"ma_btp"', '"viet"', "sổ tay hay giấy trắng")))


@ca("v1262 ngày đủ giấy: nộp hết trước 12 giờ trưa hôm sau; nộp trễ, ngày không giao món nào thì KHÔNG đủ; món quản lý đã bỏ thì không tính")
def _du():
	mai = NAY + timedelta(days=1)
	dem = lambda to, bay: T.dem_ngay(to, NAY, bay)["du"]  # noqa: E731
	la("đúng hạn", dem([_to("1", nop_luc=_luc(12, mai))], _luc(20)), 1)
	la("trễ một phút", dem([_to("1", nop_luc=_luc(12, mai) + timedelta(minutes=1))], _luc(13, mai)), 0)
	la("còn hạn", dem([_to("1")], _luc(12, mai)), None)
	la("không in", dem([], _luc(13, mai)), 0)
	la("bỏ một tờ", dem([_to("1", nop_luc=_luc(15)), _to("2", bo_luc=_luc(15))], _luc(20)), 1)
	a, b, x, y = _to("1"), _to("2"), _to("3", nop_luc=_luc(15), them=1), _to("4", nop_luc=_luc(13, mai), them=1)
	d = T.dem_ngay([a, b, x], NAY, _luc(20))
	la("giao hai món, bếp ghi một món khác: còn thiếu một, chưa đủ", (d["can"], d["con"], d["du"], len(d["thieu"])), (2, 1, None, 2))
	d = T.dem_ngay([a, dict(b, nop_luc=_luc(16)), x], NAY, _luc(20))
	la("thêm một món được giao: đủ, không đòi món còn lại", (d["can"], d["con"], d["du"], d["thieu"]), (2, 0, 1, []))
	la("món khác nộp trễ thì không cứu được ngày", dem([a, y], _luc(13, mai)), 0)
	la("không giao món nào mà bếp vẫn ghi", (dem([x], _luc(20)), dem([y], _luc(13, mai))), (1, 0))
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
	la("câu", T.cau_nhac(5, ["A", "B", "C", "D", "E"]), ("Còn 5 món chưa ghi giấy", "A; B; C và 2 món khác. Ghi vào phiếu, sổ tay hay giấy trắng đều được, rồi chụp gửi nhóm Zalo bếp."))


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
	for nhan, x in (("tiêu đề", {"tieu_de": " "}), ("dài", {"tieu_de": "a" * 81}), ("nội dung", {"noi_dung": "a" * 5001}), ("quá hạn", {"den_ngay": NAY - timedelta(days=1)}), ("không ngày", {"den_ngay": None}),
			("60 ngày", {"den_ngay": NAY + timedelta(days=61)}), ("loại", {"loai": "x"}), ("phạm vi", {"pham_vi": "x"}), ("thứ", {"loai": "nhac", "thu": "4"})):
		nem(nhan, lambda x=x: B.kiem_tin(dict(d, **x), NAY), ValueError)
	la("thứ lạ bị bỏ", B.kiem_tin(dict(d, loai="nhac", thu="1,9,x"), NAY)["thu"], "1")


@ca("v1262 ngày lễ trên bảng: gần nhất trong 7 ngày, qua năm mới, ngày đã bỏ thì không hiện")
def _le():
	co = [{"ngay": "2027-01-01", "ten": "Tết Dương lịch"}]
	la("trước 7 ngày", [B.le_sap_toi(d, co, [], []) for d in (date(2026, 12, 25), date(2026, 12, 24), date(2027, 1, 2))], [(date(2027, 1, 1), "Tết Dương lịch"), None, None])
	la("đã bỏ", B.le_sap_toi(date(2026, 12, 31), co, [], ["2027-01-01"]), None)
	la("thêm tay", B.le_sap_toi(NAY, [], ["2027-01-06"], []), (date(2027, 1, 6), "Ngày lễ"))


@ca("v1271 màn: 5 món đầu rồi Xem thêm, chữ người nhập được thoát, món đã ghi hay đã có người nhận thì KHÔNG còn nút xung phong, nút ⋯ chỉ cho quản lý, danh sách chưa soạn thì không báo là không có món")
def _man():
	if not shutil.which("node"):
		return
	goc = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
	s = open(os.path.join(goc, "public/js/bep/02-trang-chu.js"), encoding="utf-8").read()
	ma = s[s.index("var BTB_MAU ="):s.index("var btbS =")]
	js = """function h(s){return String(s==null?'':s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;')} var CC_CUA={hinh:function(){return '<path/>'}};
%s
function G(sua,k){return Object.assign({bep:'B',sua:sua,cau:'c',can:6,con:5,tre_con:1,tuan:[{t:'T2',du:0,in:0},{t:'T3',du:0,in:1}],phai:[{ma:'1',ten:'<b>x</b>',nhan:''},{ma:'2',ten:'y',nhan:'N',cua_toi:0},{ma:'3',ten:'z',nhan:'T',cua_toi:1},{ma:'4',ten:'a'},{ma:'5',ten:'b'},{ma:'6',ten:'c',xong:1}],
 tre:[{ma:'7',ten:'q'}],banh:['<b>x','b2','b3','bánh bốn'],khong:['k1','k2']},k)}
function T(n){var r=[];for(var i=0;i<n;i++)r.push({ma:'t'+i,nhan:'n',ten:'<i>',phu:'',mau:'trang',dinh:'#000'});return r}
function D(s,k){return s.split(k).length-1}
var M={het:0,giay:{}},a=btbBang({giay:[G(0)],to:T(7)},M),b=btbBang({giay:[G(1)],to:T(7)},{het:1,giay:{'p|B':1,'b|B':1}}),c=btbBang({giay:[],to:[]},M),e=btbGiayBep(G(0,{can:5,con:0,phai:[{ma:'6',ten:'c',xong:1},{ma:'8',ten:'d',xong:1}]}),{}),d=btbBang({giay:[G(0,{can:0,con:0,phai:[],tre:[],banh:[],khong:[],chua:1})],to:[]},M);
console.log(JSON.stringify({a:[D(a,'data-btbto='),D(a,'còn 3 tờ'),D(a,'data-btblam='),D(a,'data-btbthoi='),D(a,'data-btbsua='),D(a,'Xem thêm 1 món'),D(a,'Phải ghi 6 món'),D(a,'Đã ghi 1, còn 5'),D(a,'Hôm qua còn thiếu'),D(a,'bánh bốn')],
 b:[D(b,'data-btbto='),D(b,'data-btblam='),D(b,'data-btbsua='),D(b,'✓ Đã ghi'),D(b,'Thu gọn'),D(b,'bánh bốn')], thoat:D(a+b,'<b>x')+D(a+b,'<i>'), c:[D(c,'chưa có tin nào'),D(c,'data-btbghim')], dau:[D(a,'"không tính"'),D(a,'"chưa đủ giấy"')],
 d:[D(d,'Đang soạn danh sách'),D(d,'không có món nào'),D(d,'Không cần ghi'),D(d,'Hôm qua')], e:[D(e,'Phải ghi 5 món'),D(e,'Đủ rồi, cảm ơn cả bếp'),D(e,', còn ')]}));""" % ma
	r = subprocess.run(["node", "-e", js], capture_output=True, text=True)
	dung("chạy được: %s" % r.stderr[-300:], r.returncode == 0)
	la("đếm", json.loads(r.stdout), {"a": [4, 1, 4, 1, 0, 2, 1, 1, 1, 0], "b": [7, 4, 6, 1, 2, 1], "thoat": 0, "c": [1, 0], "dau": [1, 1], "d": [1, 0, 0, 0], "e": [1, 1, 0]})
