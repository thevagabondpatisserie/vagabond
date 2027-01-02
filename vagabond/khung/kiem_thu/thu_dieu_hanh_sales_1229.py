# -*- coding: utf-8 -*-
"""v1229 Trưởng phòng Sales ảo: báo bánh mùa, nhắc trước khi xin làm gấp, Marketing nên đăng gì, ai nhận việc, báo cáo tối.

Bẫy: số đếm chưa chắc mà báo thừa thì Marketing đăng bài cho bánh không còn; phần đọc hỏng mà ghi 0 thì giám đốc tưởng yên;
quét lại mỗi nửa giờ mà không nhớ đã giao thì một người nhận mười việc giống nhau. Dữ liệu giả."""

import datetime
import json
import os
import re
import subprocess
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

import frappe as _fr  # noqa: E402
import vagabond  # noqa: E402

from vagabond import dieu_hanh_sales as S, dieu_hanh_sales_thuan as T, mua_vu_dem_thuan as D, phan_tich as pt  # noqa: E402

NAY = datetime.date(2026, 12, 20)


def _t(gio):
	return datetime.datetime.fromisoformat("2026-12-20 %s:00" % gio)


def _so_don(an):
	m = types.ModuleType("vagabond.so_don")
	m.danh_sach = lambda tu, den: {"rows": [{"o": ["gan"]}, {"o": ["huy", "tra"]}], "nguon": [{"k": "web", "ten": "Web"}], "an": an}
	return m


def _mon(ten, con, **k):
	return dict({"mua": "MUA", "ten_mua": "Mùa thử", "ma": "MA-" + ten, "ten": ten, "hinh": "", "con": con, "nhip": 5.0, "thua": 0, "ngay_con": 5,
		"den_ngay": "2026-12-24", "dem_cu": "", "lech_han": 0, "tren_web": 1}, **k)


@ca("v1229 bốn luật bánh mùa: số chưa chắc thì chỉ báo đếm lại, không báo thừa; lệch hẳn và đếm cũ gom một việc cho cả mùa")
def _luat():
	nd = pt.nhan_dinh_mua([_mon("A", 80, thua=55), _mon("B", 80, thua=55, dem_cu="đã 3 ngày chưa đếm lại"), _mon("C", 80, lech_han=1),
		_mon("D", 30, tren_web=0), _mon("E", 9, tren_web=0), _mon("F", 20), _mon("G", 7, dem_cu="chưa đếm lần nào")])
	la("đúng các luật", sorted((x["luat"], x["doi"]["ma"]) for x in nd), [("mua_dem_cu", "MUA"), ("mua_lech", "MUA"), ("mua_thua", "MA-A"), ("mua_web_dong", "MA-D")])
	cu = [x for x in nd if x["luat"] == "mua_dem_cu"][0]
	la("đếm cũ gom hai món", cu["so_lieu"]["mon"], ["MA-B", "MA-G"])
	dung("câu có vì sao: " + cu["cau"], "đã 3 ngày chưa đếm lại" in cu["cau"])
	la("không có mùa thì không có gì", pt.nhan_dinh_mua([]), [])
	for x in nd:
		dung("có nút mở chỗ làm " + x["luat"], pt._gan_cho([x])[0]["mo"]["duong"].startswith("/"))


@ca("v1229 nhắc trước khi xin làm gấp: chỉ món đang xin; món đếm mới, khớp, không thừa thì im")
def _xin():
	ds = [_mon("A", 40, thua=30), _mon("B", 3), _mon("C", 9, dem_cu="chưa đếm lần nào"), _mon("D", 9, lech_han=1), _mon("E", 90, thua=80)]
	kq = D.cau_truoc_xin(ds, ["MA-A", "MA-B", "MA-C", "MA-D", "LA"])
	la("hai câu", [k.split(":")[0] for k in kq], ["A", "C"])
	dung(kq[0], "còn 40 cái" in kq[0] and "thừa 30" in kq[0])
	la("không xin món mùa nào", D.cau_truoc_xin(ds, []), [])


@ca("v1229 Marketing: hết hay web tắt thì ngưng, số chưa chắc thì chờ, đang thừa thì đẩy, sắp hết trong ngày thì ngưng")
def _dang():
	for ten, d, mong in (("hết", _mon("A", 0), "ngung"), ("web tắt dù thừa", _mon("A", 50, thua=40, tren_web=0), "ngung"), ("đếm cũ dù thừa", _mon("A", 50, thua=40, dem_cu="x"), "dem"),
			("thừa", _mon("A", 50, thua=40), "day"), ("còn ít hơn một ngày bán", _mon("A", 4), "ngung"),
			("bán đều", _mon("A", 20), "ban"), ("chưa đủ ngày để biết nhịp", _mon("A", 4, nhip=None), "ban")):
		la(ten, D.nen_dang(d), mong)


@ca("v1229 chia việc: người trong ca ít việc nhất, tối đa ba việc một người, hết người thì quản lý, số lệch luôn là của quản lý")
def _chia():
	v = lambda n, luat="mua_thua": [{"khoa": "K%d" % i, "luat": luat} for i in range(n)]
	la("chia đều", [x["nguoi"] for x in T.chia(v(4), ["a", "b"], ["q"], {})], ["a", "b", "a", "b"])
	la("tính cả việc máy đã giao sáng nay", [x["nguoi"] for x in T.chia(v(3), ["a", "b"], ["q"], {"a": 2})], ["b", "b", "a"])
	la("đủ ba việc thì sang quản lý", [x["nguoi"] for x in T.chia(v(2), ["a"], ["q"], {"a": 2})], ["a", "q"])
	la("số lệch", [(x["nguoi"], x["vi"]) for x in T.chia(v(1, "mua_lech"), ["a"], ["q"], {})], [("q", "việc của quản lý")])
	la("không ai cả", [x["nguoi"] for x in T.chia(v(1), [], [], {})], [""])


@ca("v1330 quản lý Sales là người quản phòng Sales, không phải ai có vai quản lý Sales trên app")
def _quan_ly():
	bp = {"an": "Marketing - X", "ke": "Kế toán - X", "ban": "Sales - X", "truong": "Sales - X", "khong": ""}
	vai = sorted(bp)
	la("người của phòng Sales đang quản phòng này", T.quan_ly_that(vai, bp, {"ke", "truong"}), ["truong"])
	la("chưa khai ai quản thì người có vai trong phòng", T.quan_ly_that(vai, bp, set()), ["ban", "truong"])
	la("phòng chưa có ai thì người quản từ bộ phận khác", T.quan_ly_that(["an", "ke"], bp, {"ke"}), ["ke"])
	la("không ai thì để trống, không giao đại", T.quan_ly_that(["an", "khong"], bp, {"la"}), [])
	from vagabond import cham_cong as cc, ho_so_nhan_su as hs
	cd = {"bo_phan": {"Sales - X": {"phu_trach": ["ke"]}}, "diem": [], "quyen": {"truong": {"bang_cong": 1, "bo_phan": ["Sales - X"]}}}
	vai_that = {"Sales Manager": set(vai) | {"gd"}, "Sales User": {"ban", "truong", "nv"}}
	with um.patch.object(S, "_theo_vai", lambda v: set().union(*[vai_that.get(x, {"gd"} if x != "Sales User" else set()) for x in v])), um.patch.object(cc, "_cd", lambda: cd), \
			um.patch.object(hs, "bo_phan_cua_tk", lambda u: bp.get(u, "")), um.patch.object(S, "_dang_ca", lambda b: ["nv", "ban", "truong"]):
		la("Sales có vai mà không quản phòng vẫn nhận việc như thường", S.nguoi(_t("11:00")), (["nv", "ban"], ["truong"]))
		cd = {"bo_phan": {}, "diem": [], "quyen": {"an": {"bang_cong": 1, "bo_phan": ["Sales - X"]}}}
		bp = {"an": "Marketing - X", "ke": "Kế toán - X"}
		la("chỉ khai ở Quyền nhân sự, người quản ở bộ phận khác, phòng Sales chưa ai có vai", S._quan_ly_sales({"gd"}), ["an"])


@ca("v1229 nhắc một lần rồi chuyển quản lý một lần; người đã ra ca thì chuyển luôn; ngoài giờ không nhắn")
def _buoc():
	g = {"giao_luc": _t("09:00"), "dang_lam": False, "nhac": None, "len": None, "nguoi": ["a"]}
	for ten, them, gio, trong, mong in (("chưa tới giờ", {}, "10:59", {"a"}, ""), ("quá hai giờ", {}, "11:00", {"a"}, "nhac"), ("đang làm thì thôi", {"dang_lam": True}, "15:00", {"a"}, ""),
			("nhắc rồi, chưa đủ một giờ", {"nhac": _t("11:00")}, "11:59", {"a"}, ""), ("nhắc rồi vẫn vậy", {"nhac": _t("11:00")}, "12:00", {"a"}, "len"),
			("đã ra ca", {}, "09:10", set(), "len"), ("đang làm mà ra ca", {"dang_lam": True}, "14:00", set(), "len"),
			("đã chuyển rồi", {"len": _t("12:00")}, "18:00", set(), ""), ("21 giờ", {}, "21:00", {"a"}, "")):
		la(ten, T.buoc_tiep(dict(g, **them), trong, _t(gio)), mong)


@ca("v1229 năm dòng: phần đọc hỏng nói thẳng là chưa đọc được, không ghi 0; thừa chỉ kể món số đã chắc")
def _dong():
	mua = [_mon("A", 80, thua=55), _mon("B", 50, thua=40, dem_cu="x"), _mon("C", 9)]
	d = T.nam_dong({"mua": mua, "don": {"tong": 12, "gan": 2, "tra": 0}, "khach": 0, "viec": {"giao": 0, "xong": 0, "mo": 0, "dinh": 3}, "che_do": T.HIEN})
	la("đủ năm, đúng màu", [x["mau"] for x in d], ["y", "r", "y", "g", "b"])
	dung(d[1]["chu"], "A thừa 55" in d[1]["chu"] and "B" not in d[1]["chu"])
	la("hỏng hết", {x["chu"] for x in T.nam_dong({"che_do": T.HIEN})}, {"Chưa đọc được"})
	la("hết mùa khác với hỏng", T.nam_dong({"mua": [], "che_do": T.HIEN})[0]["chu"], "Không có mùa nào đang bán")
	thieu = T.nam_dong({"don": {"tong": 0, "gan": 0, "tra": 0, "thieu": ["Web", "Sỉ"]}})[2]
	la("nguồn đơn đọc hỏng thì nói thiếu, không ghi số 0 như số đủ", (thieu["chu"], thieu["mau"]), ("Chưa đọc đủ, thiếu đơn Web, Sỉ. Mới thấy 0 đơn, 0 chưa phân công, 0 chưa trả tiền", "x"))
	with um.patch.object(vagabond, "so_don", _so_don(an=[{"nguon": "web", "ly_do": "chưa đọc được"}]), create=True), um.patch.object(S, "nowdate", lambda: str(NAY)):
		la("đọc đúng nguồn thiếu từ màn Đơn hàng Madeleine", S.don_hom_nay(), {"thieu": ["Web"], "tong": 1, "gan": 1, "tra": 0})
	with um.patch.object(vagabond, "so_don", _so_don(an=[]), create=True), um.patch.object(S, "nowdate", lambda: str(NAY)):
		la("đủ nguồn", S.don_hom_nay()["thieu"], [])
	la("số âm không kéo tổng xuống", "còn bán 9 cái" in T.nam_dong({"mua": [_mon("A", -5), _mon("C", 9)]})[0]["chu"], True)


@ca("v1229 màn Phòng Sales: ô số, thanh bánh mùa, bảng cột; số chưa chắc không nói thừa, đọc hỏng không ghi 0, việc nào cũng có một cột")
def _bang_man():
	mua = [_mon("On", 20, da_ban=80), _mon("Thua", 50, thua=40, da_ban=50), _mon("Cu", 30, thua=20, da_ban=10, dem_cu="x"), _mon("Cho", 5, da_ban=5, dem_cu="lần đếm 01/01 chưa được tính"),
		_mon("Am", -3, da_ban=9), _mon("Tat", 12, da_ban=0, tren_web=0), _mon("Het", 0, da_ban=0, tren_web=0)]
	o = T.o_so({"mua": mua, "don": {"tong": 12, "gan": 0, "tra": 4}, "khach": 0})
	la("bốn ô", [(x["so"], x["phu"], x["mau"]) for x in o], [(117, "2 món cần đếm lại", "y"), (40, "1 món", "r"), (12, "4 chưa trả tiền", "y"), (0, "Không ai chờ lâu", "g")])
	la("hỏng hết thì không ô nào ghi 0", {(x["so"], x["phu"]) for x in T.o_so({})}, {("?", "Chưa đọc được")})
	la("hết mùa khác với hỏng", T.o_so({"mua": []})[0]["phu"], "Không có mùa nào")
	la("thiếu nguồn đơn thì nói thiếu", T.o_so({"don": {"tong": 0, "gan": 0, "tra": 0, "thieu": ["Web"]}})[2]["phu"], "Thiếu đơn Web")
	th = T.thanh_banh(mua)
	la("món cần xử đứng trước", [(x["ten"], x["chip"]) for x in th], [("Am", "Bán quá 3"), ("Thua", "Có thể thừa 40"), ("Cu", "Cần đếm lại"), ("Cho", "Cần đếm lại"), ("Tat", "Web đang tắt"), ("On", "Ổn"), ("Het", "Đã hết")])
	la("ba đoạn của món thừa", [th[1][k] for k in ("p_ban", "p_con", "p_thua")], [50.0, 10.0, 40.0])
	la("số chưa chắc không có đoạn thừa", (th[2]["thua"], th[2]["p_thua"], th[2]["ngo"]), (0, 0, 1))
	la("chưa bán chưa còn thì không chia cho 0", (th[6]["p_ban"], th[6]["p_con"]), (0, 0))
	la("âm không vẽ thanh còn", (th[0]["p_ban"], th[0]["p_con"]), (100.0, 0.0))
	viec = [dict({"name": "T%d" % i, "tieu_de": "v", "nguoi": "a", "luc": "09:00", "nhac": None, "len": None, "status": s}, **k) for i, (s, k) in enumerate(
		(("Open", {}), ("Overdue", {"nhac": 1}), ("Open", {"nhac": 1, "len": 1}), ("Working", {}), ("Pending Review", {}), ("Completed", {})))]
	cot = {c["k"]: c["the"] for c in T.cot_viec([{"tieu_de": "x", "nguoi": "", "ten": "", "vi": "chưa có ai nhận được"}], viec)}
	la("mỗi việc đúng một cột", {k: [x["ma"] for x in v] for k, v in cot.items()}, {"cho": [""], "giao": ["T0", "T1", "T2"], "lam": ["T3", "T4"], "xong": ["T5"]})
	la("trạng thái mở nào của Việc hôm nay cũng có cột", [s for s in pt.TASK_MO if T.O_COT.get(s, "giao") == "xong"], [])
	la("chữ trên thẻ", [cot["giao"][i]["phu"] for i in range(3)] + [cot["xong"][0]["phu"]], ["Giao 09:00", "Đã nhắc, giao 09:00", "Đã chuyển quản lý, giao 09:00", "Xong 09:00"])


@ca("v1393 trưởng phòng Sales ảo tên Éclair Tôm Tươi: tên trên màn là tên trong mã máy chủ, thông báo mở đầu bằng Éclair, người giao tay thì không")
def _ten():
	import unittest.mock as um
	from vagabond import thong_bao

	html = _ve({"che_do": T.GIAO, "o": [], "quyet": [], "chon": [], "thanh": [], "cot": T.cot_viec([], [])})
	dung("đầu khối", '<div class="ten">%s</div>' % T.TEN in html and "Trưởng phòng Sales" in html)
	la("tối có việc", T.tin_toi([], [1, 2])[0], "Éclair: 2 việc cần anh")
	la("tối yên", T.tin_toi([], [])[0], "Éclair: Sales hôm nay")
	x = {"khoa": "k", "luat": "mua_dem", "tieu_de": "Đếm bánh", "goi_y": "g", "muc": "cao", "cau": "", "doi": {}}
	for may, dau in ((1, "Éclair: Đếm bánh"), (0, "Việc mới: Đếm bánh")):
		gui = []
		with um.patch.multiple(pt, _khoa_ten=lambda k: k, ly_do_an=lambda *a: ("", None), _viec_cua_khoa=lambda k: [], _hom_nay=lambda: None, mo_ta_viec=lambda x: "", _doc_bang=lambda: {}, _gan_nguoi=lambda *a: 1, _nha_khoa=lambda k: None), \
				um.patch.object(pt, "frappe", um.MagicMock()), um.patch.object(thong_bao, "gui", lambda u, dau, *a: gui.append(dau)):
			pt._tao_viec(x, ["a"], "2027-01-02", may=may, ghi_xuong=False)
		la("thông báo giao việc, may=%d" % may, gui, [dau])


@ca("v1412 Éclair báo một việc gấp nhất: đỏ trước vàng, số chưa đọc được không thành việc gấp, số nào cũng còn mặt; món hết gom một dòng, hàng ảnh luôn kín")
def _viec_gap():
	o = T.o_so({"mua": [_mon("A", 9)], "don": {"tong": 20, "gan": 12, "tra": 0}, "khach": 43})
	goi = lambda o, thanh=(), che=T.GIAO: _ve({"che_do": che, "o": o, "quyet": [], "chon": [], "thanh": list(thanh), "cot": T.cot_viec([], [])})
	dau = lambda s: s.split('class="cac"')[0]
	s = goi(o)
	dung("khách chờ lên đầu, các số khác là dòng", "<b>43</b><span>khách chờ trả lời<br>quá 2 giờ" in dau(s) and "<b>20</b>" in s.split('class="cac"')[1] and "<b>9</b>" in s.split('class="cac"')[1])
	la("không nói hai lần", s.count("<b>43</b>"), 1)
	s = goi(T.o_so({"mua": [_mon("A", 9)], "don": {"tong": 20, "gan": 12, "tra": 0}}))
	dung("hết khách chờ số: đơn lên đầu, khách chờ ghi chưa đọc được", "<b>20</b><span>đơn giao hôm nay<br>12 chưa phân công" in dau(s) and "<b>?</b>" in s and "chưa đọc được" in s)
	dung("đọc hỏng hết thì không bịa việc gấp", "Hôm nay chưa có gì gấp" not in dau(goi(T.o_so({}))) and "Chưa đủ số để báo" in dau(goi(T.o_so({}))))
	dung("mọi thứ ổn", "Hôm nay chưa có gì gấp" in goi(T.o_so({"mua": [_mon("A", 9)], "don": {"tong": 2, "gan": 0, "tra": 0}, "khach": 0})))
	dung("tắt thì nói đang nghỉ, không khay bánh", "Đang nghỉ" in goi([], che=T.TAT) and 'class="khay"' not in goi([], che=T.TAT))
	for n, lop in ((3, None), (4, "mb dai"), (5, "mb to")):
		s = goi(o, T.thanh_banh([_mon("Bánh Mon%d, hộp 9" % i, 5 + i, da_ban=5) for i in range(n)] + [_mon("Bánh Xong", 0, da_ban=4, tren_web=0)]))
		la("%d món: ô ảnh, ô lớn" % n, (s.count('class="anh"'), s.count("mb dai") + s.count('mb to"')), (n, 1 if lop else 0))
		dung("%d món: ô lớn là món còn nhiều nhất, tên gọn, món hết gom dòng" % n, (not lop or 'class="%s"' % lop in s) and ">Mon%d</div>" % (n - 1) in s and "Đã hết: Xong" in s)


@ca("v1412 Codex #1492: món còn bánh mà web tắt vẫn thấy nhãn; mùa 60 món thì ảnh và dòng đã hết đều gấp phần sau, không mất món nào")
def _nhieu_mon():
	goi = lambda mua: _ve({"che_do": T.GIAO, "o": [], "quyet": [], "chon": [], "thanh": T.thanh_banh(mua), "cot": T.cot_viec([], [])})
	nhan = lambda s: re.findall(r'class="nhac"[^>]*>([^<]*)<', s)
	la("web tắt có nhãn, món ổn không nhãn", nhan(goi([_mon("Tat", 30, da_ban=4, tren_web=0), _mon("On", 30, da_ban=4)])), ["Web tắt"])
	ngoai = lambda s: re.sub(r"<details.*?</details>", "", s, flags=re.S)
	for so in (4, 5, 60):
		s = goi([_mon("Het%02d" % i, 0, da_ban=4) for i in range(so)])
		la("%d món hết: số tên nằm ngoài, tổng số tên" % so, (len(re.findall(r"Het\d\d", ngoai(s))), len(re.findall(r"Het\d\d", s))), (4, so))
		dung("%d món hết: nói đúng số" % so, ("Đã hết %d món" % so in s and "Xem %d món còn lại" % (so - 4) in s) if so > 4 else "món còn lại" not in s)
	for so in (9, 10, 60):
		s = goi([_mon("Con%02d" % i, 5 + i, da_ban=4) for i in range(so)])
		la("%d món còn: số ảnh nằm ngoài, tổng số ảnh" % so, (ngoai(s).count('class="anh"'), s.count('class="anh"')), (9, so))


def _ve(d, them=""):
	"""Chạy đúng đoạn vẽ khối Phòng Sales của app bằng node, trả HTML."""
	with open(os.path.join(os.path.dirname(vagabond.__file__), "public/js/bep/58-crm.js"), encoding="utf-8") as f:
		s = f.read()
	ma = s[s.index("var hngdSl = null;"):s.index("function hslVe() {")]
	gia = "var h=String,money=String,anhMon=function(){return ''},ccChip=function(c){return c},hngdTieuDe=function(t){return t},CC_MAU={g:['',''],y:['',''],r:['',''],x:['',''],b:['','']};"
	kq = subprocess.run(["node", "-e", gia + ma + "hngdSl=" + json.dumps(d) + ";" + them + "console.log(hslKhoi())"], capture_output=True, text=True, timeout=30)
	return kq.stdout if kq.returncode == 0 else kq.stderr


@ca("v1229 màn Phòng Sales: cột quá năm việc thì phần còn lại mở ngay tại chỗ, món mùa nào cũng có mặt, không dẫn sang danh sách khác")
def _mo_tai_cho():
	viec = [{"name": "T%d" % i, "tieu_de": "Viec so %d." % i, "nguoi": "a", "luc": "09:00", "nhac": None, "len": None, "status": "Working"} for i in range(8)]
	html = _ve({"che_do": T.GIAO, "o": [], "quyet": [], "chon": [], "thanh": T.thanh_banh([_mon("Mon so %d." % i, 5, da_ban=5) for i in range(9)]), "cot": T.cot_viec([], viec)})
	la("đủ mọi việc", [i for i in range(8) if "Viec so %d." % i not in html], [])
	la("đủ mọi món", [i for i in range(9) if "Mon so %d." % i not in html], [])
	dung("nút nói đúng số còn lại", "Xem 3 việc còn lại" in html)
	la("không nút nào dẫn sang Việc hôm nay", "/viec-hom-nay" in html, False)


@ca("v1270 bánh mùa trước còn bán mà chưa ghi số làm: phải đếm, hiện là chưa rõ còn bao nhiêu, không báo xanh, không ghi số âm")
def _chua_so():
	d = lambda **k: dict({"san_xuat": 0, "nha_in_giao": 0, "da_dat": 0, "cho_chot": 0, "don_khac": 0, "khong_tran": 0}, **k)
	la("món nào phải đếm", [D.phai_dem(x) for x in (d(), d(san_xuat=5), d(nha_in_giao=5), d(da_dat=1), d(cho_chot=1), d(don_khac=1), d(don_khac=9, khong_tran=1), d(san_xuat=1, khong_tran=1))],
		[False, True, True, True, True, True, False, True])
	pan = _mon("Pan", 0, da_ban=34, chua_so=1, dem_cu="chưa đếm lần nào", nhip=None)
	o = T.o_so({"mua": [pan]})
	la("ô số không báo xanh", [(x["so"], x["phu"], x["mau"]) for x in o[:2]], [(0, "1 món cần đếm lại", "y"), ("?", "Còn 1 món chưa đếm", "y")])
	la("có món chắc rồi thì nói thêm món chưa đếm", [(x["so"], x["phu"], x["mau"]) for x in T.o_so({"mua": [pan, _mon("A", 9)]})[1:2]], [(0, "Còn 1 món chưa đếm", "y")])
	la("tin tối cũng vậy", (T.nam_dong({"mua": [pan]})[1]["chu"], T.nam_dong({"mua": [pan]})[1]["mau"]), ("Chưa chắc, còn 1 món cần đếm", "y"))
	th = T.thanh_banh([pan, dict(pan, ten="Cho", dem_cu="lần đếm 01/01 chưa được tính")])
	la("thanh sọc xám, không nói bán quá", [(x["ten"], x["chip"], x["p_ban"], x["p_con"], x["ngo"], x["chua_so"]) for x in th], [("Pan", "Cần đếm", 0, 100, 1, 1), ("Cho", "Cần đếm", 0, 100, 1, 1)])
	html = _ve({"che_do": T.HIEN, "o": o, "quyet": [], "chon": [], "thanh": th, "cot": T.cot_viec([], [])})
	dung("màn ghi dấu hỏi và số đã bán", html.count("<b>?</b>") == 5 and "còn, bán 34" in html and "còn chưa rõ" in html)
	la("Marketing khoan đăng, không phải hết bánh", D.nen_dang(pan), "dem")
	la("xin bếp làm thêm thì nhắc", D.cau_truoc_xin([pan], ["MA-Pan"]), ["Pan: chưa đếm lần nào, chưa biết còn bao nhiêu"])
	la("gom vào việc đếm lại", [x["luat"] for x in pt.nhan_dinh_mua([pan])], ["mua_dem_cu"])


@ca("v1229 việc cần quyết: thừa khi sắp hết mùa, việc không ai nhận, chạy thử đủ 14 ngày; mới lên thì không giục bật")
def _quyet():
	q = lambda **k: [x["chu"] for x in T.can_quyet(dict({"che_do": T.HIEN}, **k), NAY)]
	la("còn nhiều ngày thì chưa hỏi", q(mua=[_mon("A", 80, thua=55, ngay_con=4)]), [])
	dung("còn ba ngày", "có thể thừa 55" in q(mua=[_mon("A", 80, thua=55, ngay_con=3)])[0])
	la("số chưa chắc thì không hỏi", q(mua=[_mon("A", 80, thua=55, ngay_con=3, dem_cu="x")]), [])
	la("việc không người nhận", len(q(dinh=[{"nguoi": ""}, {"nguoi": "a"}])), 1)
	la("13 ngày, 14 ngày", (q(tu="2026-12-07 09:00:00"), len(q(tu="2026-12-06 23:00:00"))), ([], 1))
	la("đang tự giao thì không giục", T.can_quyet({"che_do": T.GIAO, "tu": "2026-01-01"}, NAY), [])


@ca("v1229 cài đặt: chưa lưu gì hay giá trị lạ thì Chỉ hiện; lưu phần khác của Cài đặt công việc không làm mất công tắc")
def _cd():
	la("mặc định", [T.lay(x)["che_do"] for x in (None, {}, "x", {"che_do": "la"}, {"che_do": "tat"})], ["hien"] * 4 + ["tat"])
	from vagabond import cong_viec as cv
	cu = {"dieu_hanh_sales": {"che_do": "giao", "tu": "2026-12-01 08:00:00"}}
	loi, kq = cv.kiem_khoi({"cai_dat": {"chan_dem": 1}}, cu, {}, "2026-12-20")
	la("còn nguyên công tắc", (loi, kq and kq.get("dieu_hanh_sales")), ("", cu["dieu_hanh_sales"]))


def _quet(che_do, gio="11:00", viec=None, ca=("a",), ql=("q",), da=()):
	"""Chạy thật S._quet, thay phần đọc hệ. Trả danh sách (khoá, người) máy đã giao."""
	giao, nd = [], pt.nhan_dinh_mua(viec if viec is not None else [_mon("A", 80, thua=55), _mon("D", 30, tren_web=0)])
	tao = lambda x, ds, han, may=0, ghi_xuong=True, **k: giao.append((x["luat"], ds[0], may)) or {"so_nguoi": 1}
	may = [_fr._dict(name=k, vgb_goi_y_khoa=k, nguoi=[], tung_nhan={"a"}, status="Completed") for k in da]
	with um.patch.object(S, "cai_dat", lambda: {"che_do": che_do, "tu": "2026-12-01 08:00:00"}), um.patch.object(S, "now_datetime", lambda: _t(gio)), \
			um.patch.object(pt, "lam_moi_mua", lambda: {"nhan_dinh": nd}), um.patch.object(pt, "_viec_bang_sang", lambda: []), um.patch.object(pt, "_hom_nay", lambda: NAY), \
			um.patch.object(S, "_viec_may", lambda **k: list(may)), um.patch.object(S, "_tu_xong", lambda: 0), um.patch.object(S, "_nhac_va_len", lambda b: 0), \
			um.patch.object(S, "nguoi", lambda b=None: (list(ca), list(ql))), um.patch.object(pt, "_tao_viec", tao), um.patch.object(S, "nowdate", lambda: str(NAY)):
		S._quet(ghi_xuong=False)
	return giao, nd


@ca("v1229 quét: Chỉ hiện và Tắt không giao gì; Tự giao mới giao; việc máy giao hôm nay rồi thì không giao lại dù số chưa đổi")
def _may():
	la("Chỉ hiện", _quet(T.HIEN)[0], [])
	la("Tắt", _quet(T.TAT)[0], [])
	giao, nd = _quet(T.GIAO)
	la("Tự giao, đánh dấu máy giao", sorted(giao), [("mua_thua", "a", 1), ("mua_web_dong", "a", 1)])
	la("quét lại trong ngày", _quet(T.GIAO, da=[x["khoa"] for x in nd])[0], [])
	la("ngoài giờ bán", _quet(T.GIAO, gio="21:10")[0], [])
	la("9 giờ chưa Sales nào vào ca: chờ, không dồn cho quản lý", _quet(T.GIAO, gio="09:00", ca=())[0], [])
	la("10 giờ vẫn không ai: quản lý nhận", {x[1] for x in _quet(T.GIAO, gio="10:00", ca=())[0]}, {"q"})
	la("lệch hẳn đã xác nhận thì báo quản lý ngay từ sáng", _quet(T.GIAO, gio="09:00", viec=[_mon("C", 5, lech_han=1)])[0], [("mua_lech", "q", 1)])


@ca("v1423 bảng Việc hôm nay mất khỏi bộ nhớ đệm giữa ngày: Éclair vẫn đóng, nhắc, giao và xếp dựng lại bảng; lượt quét hỏng thì có dấu trong nhật ký lỗi")
def _mat_bang():
	giao, goi, loi, lui = [], [], [], []
	tao = lambda x, ds, han, may=0, **k: giao.append((x["luat"], ds[0])) or {"so_nguoi": 1}
	mon = [_mon("D", 30, tren_web=0)]
	with um.patch.object(S, "cai_dat", lambda: {"che_do": T.GIAO, "tu": "2026-12-01 08:00:00"}), um.patch.object(S, "now_datetime", lambda: _t("11:00")), um.patch.object(S, "nowdate", lambda: str(NAY)), \
			um.patch.object(pt, "_doc_bang", lambda: None), um.patch.object(pt, "_xep_dung", lambda: goi.append("dung")), um.patch.object(pt, "_nhan_dinh_mua", lambda: pt.nhan_dinh_mua(mon)), \
			um.patch.object(pt, "_viec_bang_sang", lambda: []), um.patch.object(pt, "_hom_nay", lambda: NAY), um.patch.object(S, "_viec_may", lambda **k: []), um.patch.object(S, "nguoi", lambda b=None: (["a"], ["q"])), \
			um.patch.object(S, "_tu_xong", lambda: goi.append("dong") or 1), um.patch.object(S, "_nhac_va_len", lambda b: goi.append("nhac") or 0), um.patch.object(pt, "_tao_viec", tao), \
			um.patch.object(_fr.db, "commit", lambda: goi.append("ghi"), create=True), um.patch.object(_fr.db, "rollback", lambda *a, **k: lui.append(1), create=True), \
			um.patch.object(_fr, "log_error", lambda *a, **k: loi.append(a[1]), create=True), um.patch.object(_fr, "get_traceback", lambda *a: "x", create=True):
		kq = S.quet()
		la("vẫn làm đủ ba bước, xếp dựng lại bảng, ghi sau từng bước", (goi, giao, kq), (["dung", "dong", "ghi", "nhac", "ghi"], [("mua_web_dong", "a")], {"giao": 1, "tu_xong": 1, "tiep": 0}))

		def hong(b):
			raise RuntimeError("thử")
		with um.patch.object(S, "_nhac_va_len", hong):
			goi.clear()
			la("bước nhắc hỏng: việc vừa đóng đã ghi, có dấu lỗi, không ném ra bộ lập lịch", (S.quet(), goi, len(lui), loi), ({"giao": 0}, ["dung", "dong", "ghi"], 1, ["dieu_hanh_sales: lượt quét hỏng"]))


@ca("v1229 trần ba việc là trần cả ngày: xong ba việc rồi thì người đó không nhận việc thứ tư")
def _tran_ngay():
	la("xong hai thì nhận thêm một, việc còn lại sang quản lý", sorted(_quet(T.GIAO, da=("x1", "x2"))[0]), [("mua_thua", "a", 1), ("mua_web_dong", "q", 1)])
	la("xong ba thì thôi", {x[1] for x in _quet(T.GIAO, da=("x1", "x2", "x3"))[0]}, {"q"})
	la("người kia chưa nhận gì thì nhận", {x[1] for x in _quet(T.GIAO, da=("x1", "x2", "x3"), ca=("a", "b"))[0]}, {"b"})


@ca("v1229 việc chỉ tự đóng khi điều kiện thật sự hết, không phải khi nhận định bị một nhận định khác che")
def _tu_dong():
	khoa = {x["luat"]: x["khoa"] for x in pt.nhan_dinh_mua([_mon("D", 50, tren_web=0), _mon("E", 5, dem_cu="x"), _mon("F", 5, lech_han=1)])}
	xong = lambda luat, *mon: T.vi_sao_xong(khoa[luat], list(mon), pt.CON_NHIEU)
	la("web tắt, còn 50, số đếm vừa cũ: chưa xong", xong("mua_web_dong", _mon("D", 50, tren_web=0, dem_cu="đã 2 ngày")), "")
	la("còn ít nhưng số chưa chắc: chưa xong", xong("mua_web_dong", _mon("D", 2, tren_web=0, dem_cu="x")), "")
	la("mở lại web", xong("mua_web_dong", _mon("D", 50, dem_cu="x")), "web đã mở lại")
	la("gần hết, số chắc", xong("mua_web_dong", _mon("D", 2, tren_web=0)), "bánh gần hết")
	la("món khác mở web không tính", xong("mua_web_dong", _mon("D", 50, tren_web=0), _mon("G", 50)), "")
	la("đếm cũ bị số lệch che: chưa xong", xong("mua_dem_cu", _mon("E", 5, dem_cu="x", lech_han=1)), "")
	la("đếm lại hết", xong("mua_dem_cu", _mon("E", 5), _mon("F", 5)), "đã đếm lại")
	la("còn một món lệch", xong("mua_lech", _mon("E", 5), _mon("F", 5, lech_han=1)), "")
	la("đếm lại hết lệch", bool(xong("mua_lech", _mon("F", 5, dem_cu="x"))), True)
	la("mùa hết bán", [xong(x) for x in T.LUAT_TU_XONG], ["mùa đã hết bán", "mùa đã hết bán", "món không còn trong mùa đang bán"])


@ca("v1229 việc theo ca của Sales: chỉ bộ phận Sales, chỉ người về sau cùng, không giữ ai lại")
def _ca_sales():
	from vagabond import viec_he_thong as ht
	don = [{"con_phut": 30, "con_phut_tra": None, "vdo": {"name": "V1"}}, {"con_phut": 300, "con_phut_tra": -5, "vdo": {"name": "V2"}}, {"con_phut": None, "con_phut_tra": 9999, "vdo": {"name": "V3"}}, {"con_phut": 5, "vdo": None}]
	b = _fr._dict(nay=str(NAY), don=don)
	with um.patch.object(ht, "_la_bp", lambda b, x: x == "Sales"), um.patch.object(ht, "_con_nguoi", lambda b, moi_diem=False: False):
		la("phân công", ht._phan_cong(b, "")["con"], ["V1"])
		la("chờ trả", ht._cho_tra(b, "")["con"], ["V2"])
		with um.patch("vagabond.mua_vu_dem.con_phai_dem", lambda n: (["A"], ["B"])):
			la("đếm mùa", ht._dem_mua(b, "")["con"], ["A"])
		with um.patch("vagabond.mua_vu_dem.con_phai_dem", lambda n: ([], [])):
			la("không có mùa thì không hiện", ht._dem_mua(b, ""), None)
	for ten, bp, con in (("bộ phận khác", False, False), ("còn đồng nghiệp ở lại", True, True)):
		with um.patch.object(ht, "_la_bp", lambda b, x: bp), um.patch.object(ht, "_con_nguoi", lambda b, moi_diem=False: con):
			la(ten, [ht.NGUON[m](b, "") for m in ht.MA_SALES], [None] * 3)
	dung("cài mới không khoá việc nào", not set(ht.MA_SALES) & set(ht.MAC_KHOA))


@ca("v1229 chuyển việc và công tắc: chỉ quản lý chuyển được, chỉ Giám đốc đổi được chế độ")
def _quyen():
	def loi(ham, *a):
		try:
			with um.patch.object(_fr, "PermissionError", type("PermissionError", (Exception,), {}), create=True):
				ham(*a)
		except Exception as e:
			return str(e)
		return ""
	with um.patch.object(pt, "_lay_viec", lambda n, ghi=False: (_fr._dict(subject="x"), "nguoi_nhan")), um.patch.object(pt, "_chuyen") as c:
		dung("người nhận không tự chuyển", "Chỉ quản lý" in loi(pt.chuyen, "T1", "b"))
		la("chưa đụng gì", c.call_count, 0)
	with um.patch.object(S, "la_giam_doc", lambda: False), um.patch.object(S, "_luu") as g:
		dung("Sales không đổi được", "Giám đốc" in loi(S.dat_che_do, "giao"))
		la("chưa ghi", g.call_count, 0)
	with um.patch.object(S, "la_giam_doc", lambda: True), um.patch.object(S, "_luu") as g:
		dung("chế độ lạ", "ba" in loi(S.dat_che_do, "x"))
		la("chưa ghi gì", g.call_count, 0)
	from vagabond import hooks
	cron = hooks.scheduler_events["cron"]
	dung("có hai lịch", "vagabond.dieu_hanh_sales.quet" in cron["9,39 8-20 * * *"] and "vagabond.dieu_hanh_sales.gui_toi" in cron["5 21 * * *"])
