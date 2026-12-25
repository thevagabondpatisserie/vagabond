# -*- coding: utf-8 -*-
"""v930: đơn event, tea break có chi tiết gói (anh Việt chọn hướng A 21/12/2026).

Phần thuần của vagabond/don_event_thuan.py và hành vi màn app (nạp nguyên app_bep.js vào node,
hanh_vi/don_event_930.js). Dữ liệu giả. Phần chạm ERPNext thật ở kiem_that/thu_don_event_930.py.
"""
import datetime
import io
import json
import os
import subprocess

from vagabond.khung.kiem_thu.nen import ca, dung, la

from vagabond import don_event_thuan as t

DT = datetime.datetime
GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _ban(**k):
	b = {"ten": "Tea break giả", "ngay": "2026-12-23", "gio": "08:00", "dia_diem": "Q.1", "so_khach": 80,
		"gia_tri": 18500000, "ghi_chu_bep": "", "mon": [
			{"ma": "BANH-GIA-1", "ten": "Croissant giả", "sl": 160.0, "dvt": "Cái", "ghi_chu": "", "lam_rieng": 0},
			{"ma": "", "ten": "Trà đào giả", "sl": 4.0, "dvt": "bình", "ghi_chu": "", "lam_rieng": 1}]}
	b.update(k)
	return b


@ca("v930 mã đơn EVyymm- và giờ giao gõ tay chuẩn về 08:00, sai dạng thì báo")
def _ma_gio():
	la("tiền tố tháng 12/2026", t.tien_to_ma("2026-12-21"), "EV2612-")
	la("tiền tố tháng 1/2027", t.tien_to_ma(datetime.date(2027, 1, 31)), "EV2701-")
	la("giờ", [t.chuan_gio(x) for x in ("8h", "8:5", "08:00", "23:59", "", "24:00", "8h70", "abc")],
		["08:00", "08:05", "08:00", "23:59", "", None, None, None])


@ca("v930 dòng món: bỏ dòng trống, số lượng 0 hay âm là lỗi (không nuốt), món không mã là làm riêng")
def _dong():
	ra, loi = t.chuan_dong([
		{"ma": "BANH-GIA-1", "ten": "Croissant giả", "sl": "160"},
		{"ten": "  Bánh mặn   giả ", "sl": "1,5", "dvt": "phần"},
		{"ten": "", "ma": "", "sl": 3},
		{"ten": "Su giả", "ma": "BANH-GIA-2", "sl": 0},
		{"ten": "Tart giả", "sl": -2},
	])
	la("hai dòng sạch", [(x["ma"], x["ten"], x["sl"], x["lam_rieng"]) for x in ra],
		[("BANH-GIA-1", "Croissant giả", 160.0, 0), ("", "Bánh mặn giả", 1.5, 1)])
	la("hai lỗi số lượng", len(loi), 2)
	dung("lỗi nói đúng dòng", "Dòng 4" in loi[0] and "Dòng 5" in loi[1])


@ca("v930 khách đổi gì: thêm, bớt, đổi số, ghi chú, ngày giờ, giá; đơn mới không có dòng đổi")
def _so_sanh():
	cu = _ban()
	la("đơn mới", t.so_sanh({}, cu), [])
	la("y nguyên", t.so_sanh(cu, _ban()), [])
	moi = _ban(gio="08:30", gia_tri=19000000, ngay="2026-12-24", mon=[
		{"ma": "BANH-GIA-1", "ten": "Croissant giả", "sl": 180.0, "dvt": "Cái", "ghi_chu": "nướng giòn", "lam_rieng": 0},
		{"ma": "BANH-GIA-3", "ten": "Su kem giả", "sl": 100.0, "dvt": "Cái", "ghi_chu": "", "lam_rieng": 0}])
	la("các dòng đổi", t.so_sanh(cu, moi), [
		"+20 Croissant giả (160 → 180)", "Ghi chú Croissant giả: nướng giòn", "Thêm Su kem giả: 100 Cái",
		"Bỏ Trà đào giả (4 bình)", "Ngày giao 23/12 → 24/12", "Giờ giao 08:00 → 08:30", "Giá gói 18.500.000 → 19.000.000"])
	# Món làm riêng khớp theo tên không phân biệt hoa thường: gõ lại "trà đào giả" không thành bỏ rồi thêm.
	la("món làm riêng đổi chữ hoa", t.so_sanh(cu, _ban(mon=[cu["mon"][0], dict(cu["mon"][1], ten="TRÀ ĐÀO GIẢ")])), [])
	la("giá 0 là giá đã chọn (không phải trống)", t.so_sanh(cu, _ban(gia_tri=0)), ["Giá gói 18.500.000 → 0"])
	# Codex #913: chỉ đổi đơn vị món làm riêng (4 bình thành 4 lít) cũng là đổi.
	la("đổi đơn vị", t.so_sanh(cu, _ban(mon=[cu["mon"][0], dict(cu["mon"][1], dvt="lít")])),
		["Đơn vị Trà đào giả: bình → lít"])
	# Codex #913: hai dòng làm riêng trùng tên không đè nhau; đổi dòng đầu vẫn thấy.
	hai = lambda sl1: _ban(mon=[cu["mon"][0], dict(cu["mon"][1], sl=sl1, ghi_chu="ít đường"), dict(cu["mon"][1], dvt="ly")])
	la("trùng tên: đổi dòng đầu", t.so_sanh(hai(4.0), hai(10.0)), ["+6 Trà đào giả (4 → 10)"])
	la("trùng tên: thêm dòng thứ hai", t.so_sanh(cu, hai(4.0)), ["Ghi chú Trà đào giả: ít đường", "Thêm Trà đào giả: 4 ly"])
	la("trùng tên: y nguyên", t.so_sanh(hai(4.0), hai(4.0)), [])
	# Codex #913 vòng 2: ô nghiệp vụ đơn event chỉ đổi qua cửa don_event; khoá tin xin đổi theo mã yêu cầu.
	g = {"ma_event": "EV2612-001", "trang_thai": "Đang thực hiện", "so_khach": 80, "gio_giao": "08:00",
		"mon_event": [{"item_code": "BANH-GIA-1", "ten": "Croissant giả", "sl": 4.0, "dvt": "Cái"}]}
	la("y nguyên (số 80 và 80.0 là một)", t.truong_bi_doi(g, dict(g, so_khach=80.0)), [])
	la("đổi số lượng món, giữ trạng thái", t.truong_bi_doi(g, dict(g, mon_event=[dict(g["mon_event"][0], sl=100)])), ["mon_event"])
	la("đổi giờ giao và số khách", t.truong_bi_doi(g, dict(g, gio_giao="05:00", so_khach=0)), ["gio_giao", "so_khach"])
	la("ô khác (tệp, chữ ký) không tính", t.truong_bi_doi(g, dict(g, tep_hop_dong_chot="/x.pdf")), [])
	la("khoá tin", [t.khoa_tin_bep("H1", "xin_doi", 3, "a1"), t.khoa_tin_bep("H1", "xin_doi", 3, "b2"),
		t.khoa_tin_bep("H1", "doi", 3, "a1")], ["event:H1:xin_doi:3:a1", "event:H1:xin_doi:3:b2", "event:H1:doi:3"])
	dung("mã yêu cầu bắt buộc", (t.dung_yeu_cau({"ma_yc": "a1"}, "a1"), t.dung_yeu_cau({"ma_yc": "a1"}, "b2"),
		t.dung_yeu_cau({"ma_yc": "a1"}, None), t.dung_yeu_cau({"luc": "x"}, "x")) == (True, False, False, False))


@ca("v930 khoá sửa 24 giờ trước giờ giao: mốc đúng phút, thiếu giờ tính đầu ngày, đã qua giờ vẫn khoá")
def _khoa():
	la("còn 24 giờ 1 phút", t.da_khoa_sua("2026-12-23", "08:00", DT(2026, 12, 22, 7, 59)), False)
	la("đúng 24 giờ", t.da_khoa_sua("2026-12-23", "08:00", DT(2026, 12, 22, 8, 0)), True)
	la("thiếu giờ: khoá từ 00:00 hôm trước", t.da_khoa_sua("2026-12-23", "", DT(2026, 12, 22, 0, 0)), True)
	la("thiếu giờ, trước đó 1 phút", t.da_khoa_sua("2026-12-23", "", DT(2026, 12, 21, 23, 59)), False)
	la("qua nửa đêm 31/12", t.da_khoa_sua("2027-01-01", "07:00", DT(2026, 12, 31, 7, 0)), True)
	la("đã qua giờ giao", t.da_khoa_sua("2026-12-23", "08:00", DT(2026, 12, 25)), True)
	la("không ngày", t.da_khoa_sua("", "08:00", DT(2026, 12, 25)), False)


@ca("v930 chip dòng: huỷ, xin đổi, đã qua, bếp chưa xem, sắp tới; đếm đủ mọi khoá kể cả 0")
def _tt():
	h = "2026-12-21"
	rows = [
		{"trang_thai": "Huỷ", "cho_bep": 1, "ngay": "2026-12-23"},
		{"trang_thai": "Đang thực hiện", "cho_bep": 1, "ngay": "2026-12-22", "ban_so": 2, "bep_xem_ban": 2},
		{"trang_thai": "Đang thực hiện", "ngay": "2026-12-20", "ban_so": 3, "bep_xem_ban": 1},
		{"trang_thai": "Đang thực hiện", "ngay": "2026-12-21", "ban_so": 3, "bep_xem_ban": 2},
		{"trang_thai": "Đang thực hiện", "ngay": "2026-12-28", "ban_so": 1, "bep_xem_ban": 1},
	]
	for r in rows:
		r["tt"] = t.tt_dong(r, h)
	la("khoá từng dòng", [r["tt"] for r in rows], ["huy", "xin_doi", "da_qua", "bep_chua_xem", "sap_toi"])
	la("đếm", t.dem_tt(rows[2:]), {"xin_doi": 0, "bep_chua_xem": 1, "sap_toi": 1, "da_qua": 1, "huy": 0})
	dung("mỗi trạng thái có màu kèm chữ", all(m in ("do", "vang", "xanh", "xam") and n for _k, n, m in t.TT_DONG))


@ca("v930 phần bếp chưa xem: chỉ bản mới (Lưu bản), bỏ lên đơn, sửa thông tin khách, không đồng ý, huỷ")
def _chua_xem():
	ls = [
		{"ban": 1, "viec": "Lên đơn", "thay_doi": []},
		{"ban": 2, "viec": "Lưu bản 2", "thay_doi": ["+20 Su giả (80 → 100)"]},
		{"ban": 2, "viec": t.VIEC_SUA_KHACH, "thay_doi": ["Thông tin người liên hệ"]},
		{"ban": 3, "viec": "Lưu bản 3 (bếp trưởng đồng ý đổi sát giờ)", "thay_doi": ["Giờ giao 08:00 → 07:30"]},
		{"ban": 3, "viec": "Bếp trưởng không đồng ý đổi sát giờ", "thay_doi": ["Bỏ Tart giả (40)"]},
		{"ban": 3, "viec": "Huỷ đơn", "thay_doi": ["khách huỷ"]},
	]
	la("bếp xem bản 1", t.doi_chua_xem(ls, 1), [{"ban": 3, "thay_doi": ["Giờ giao 08:00 → 07:30"]},
		{"ban": 2, "thay_doi": ["+20 Su giả (80 → 100)"]}])
	la("bếp xem bản 2", [x["ban"] for x in t.doi_chua_xem(ls, 2)], [3])
	la("bếp xem hết", t.doi_chua_xem(ls, 3), [])
	la("chưa xem lần nào: bản 1 không tính là đổi", [x["ban"] for x in t.doi_chua_xem(ls[:2], 0)], [2])


@ca("v930 tin Bếp: không có tiền, đơn mới có món, đổi có từng dòng đổi (tối đa 8)")
def _tin():
	don = dict(_ban(), ma="EV2612-015", ban_so=3, ghi_chu_bep="ít ngọt")
	td, dong = t.tin_bep(don, "moi")
	la("tiêu đề", td, "Đơn event mới EV2612-015")
	dung("có món", any("Croissant giả 160" in x for x in dong))
	dung("không lộ tiền", not any("18.500.000" in x or "18500000" in x for x in dong))
	td, dong = t.tin_bep(don, "doi", ["d%d" % i for i in range(11)])
	la("tiêu đề đổi", td, "Khách đổi đơn event EV2612-015 (bản 3)")
	la("8 dòng đổi rồi gộp", dong[-1], "và 3 thay đổi nữa")
	# Codex #913 vòng 5: tin đổi, xin đổi không mang giá gói (bộ lọc tiền của Zalo không nhận "18.500.000" trơn).
	cu = dict(_ban())
	moi = dict(cu, gia_tri=19000000, so_khach=90)
	td_doi = t.so_sanh(cu, moi)
	dung("so_sanh có dòng giá cho lịch sử Sales", any(x.startswith("Giá gói ") for x in td_doi))
	for kieu in ("doi", "xin_doi"):
		_td, dong = t.tin_bep(don, kieu, td_doi)
		dung("tin %s không lộ giá cũ, mới" % kieu, not any("18.500.000" in x or "19.000.000" in x or "Giá gói" in x for x in dong))
		dung("tin %s vẫn báo số khách" % kieu, any("Số khách" in x for x in dong))
	la("chỉ đổi giá: không có gì cho Bếp", t.cho_bep(t.so_sanh(cu, dict(cu, gia_tri=19000000))), [])
	la("tóm tắt món dài", t.tom_tat_mon([{"ten": "M%d" % i, "sl": 1} for i in range(7)], 2), "M0 1, M1 1 và 5 món nữa")


@ca("v930 nối đủ: màn có địa chỉ, hàm whitelist ghi ở cửa ngõ, tin Zalo đăng ký, bản vá trong patches.txt")
def _noi():
	from vagabond import duong_app, kenh_zalo

	man = {k: ten for k, ten, _g in duong_app.MAN}
	# v1019 đổi tên ô thành "Đơn event, bánh công ty", giữ slug cũ cho link đã gửi.
	la("khoá EVT", man.get("EVT"), "Đơn event, bánh công ty")
	la("khoá EVSAP", man.get("EVSAP"), "Event sắp tới")
	la("slug EVT giữ don-event", {k: g for k, _t, g in duong_app.MAN}.get("EVT"), "don-event")
	la("slug", duong_app.slugify("Event sắp tới"), "event-sap-toi")
	dung("tin bep_event đăng ký cho Bếp", kenh_zalo.TIN.get("bep_event", ("",))[0] == "Bếp")
	p = io.open(os.path.join(GOC, "patches.txt"), encoding="utf-8").read().split()
	dung("bản vá v930 đăng ký", "vagabond.patches.v930_tin_don_event" in p)
	s = io.open(os.path.join(GOC, "don_event.py"), encoding="utf-8").read()
	dung("link tin mở thẳng đơn", '"/event-sap-toi?mo=%s"' in s)
	dung("mã tin ghi bằng chữ ở nơi gửi", 'ma_tin="bep_event"' in s)


@ca("v930 màn app: lọc chip, xếp gần nhất, form gửi món làm riêng không mã, bếp tô vàng phần đổi, link Zalo mở đúng đơn, trả lời muộn không đè, nháp mở lại")
def _hanh_vi():
	goi = os.path.normpath(os.path.join(os.path.dirname(__file__), "hanh_vi", "don_event_930.js"))
	r = subprocess.run(["node", goi], capture_output=True)
	la("node chạy được: " + r.stderr.decode("utf-8")[:300], r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8") or "{}")
	la("không nổ ngầm", k.get("no_nen"), [])
	la("?mo= chỉ nhận ở đúng đường, mã sạch", k.get("mo"), ["HDBH-2026-0001", "", "", "", "HDBH-2026-0002"])
	la("thứ trong tuần", k.get("thu"), ["Thứ Tư 23/12", "Thứ Hai 28/12", ""])
	la("đếm chip trên các hàng khác", k.get("dem"), {"tat_ca": 4, "bep": 1, "qua": 0, "ngay_khi_chon": [1, 1, 0]})
	la("xếp: sắp tới gần nhất trước, đã qua sau", k.get("xep"), ["3", "1", "4", "5", "2"])
	la("danh sách Sales mặc định Từ hôm nay", k.get("ds"), {"dong": ["3", "1", "4", "5"], "fab": True, "chip_dong": 4,
		"xin_doi": True, "ba_hang": 3})
	la("thiếu tên, ngày, món thì không gửi", k.get("thieu"), {"goi": 0, "bao": True})
	la("chưa có hồ sơ khách, chưa có số điện thoại: chặn, báo đúng chỗ thiếu", k.get("can_khach"), {"goi": 0, "bao": True})
	la("khách công ty mới: chỉ mã số thuế vẫn đủ, gửi mã số thuế và tên công ty; đã chọn hồ sơ thì không gửi", k.get("mst"),
		{"thieu": [], "gui": '[["0100000930","Công ty giả"],["",""]]', "o": True})
	la("Phiếu yêu cầu sản xuất: đơn event chưa qua, chưa huỷ, gần nhất trước; dòng chip Event mở đúng đơn", k.get("ycsx"),
		{"con": ["HDBH-2026-0003", "HDBH-2026-0001", "HDBH-2026-0005"], "dong": [True, True, True]})
	la("đổi mã số thuế: tên máy điền đổi theo mã mới, tra không được thì xoá tên cũ, tên Sales gõ thì giữ (Codex #918)",
		k.get("doi_mst"), ["Công ty giả A", "Công ty giả B", "", "Tên Sales tự gõ"])
	la("đơn mới: món làm riêng gửi không mã, mở chi tiết đơn vừa lên", k.get("luu"),
		{"ten": None, "mon": [["BANH-GIA-1", 0], ["", 1]], "dinh_xem": "EV2612-001"})
	la("bếp: chip Đổi bản 3, tô vàng đúng món, nút Xuất cho event trừ đơn huỷ, không nút +", k.get("bep"),
		{"doi_ban": True, "vang": 1, "xuat": 3, "fab": False})
	la("thẻ bếp gọn: 4 món (món đổi lên trước), 3 dòng đổi, còn lại ghi số; hai nút vẫn có", k.get("gon"),
		{"mon": 4, "con_mon": True, "doi": True, "dau": True, "nut": 2})
	la("Bếp đã xem chỉ bếp bấm; Sales có nút sửa", k.get("da_xem"), {"bep": True, "sales": False, "sales_sua": True})
	la("link Zalo mở thẳng đơn, bếp trưởng có Đồng ý đổi", k.get("zalo"), {"goi": ["HDBH-2026-0003"], "dong_y": True})
	la("mạng chậm: lùi rồi trả lời về không vẽ đè", k.get("cham"), {"ve_them": 0})
	la("nháp đơn event mở lại đúng chữ", k.get("nhap"), {"so": 1, "loai": "don_event", "ten": "Tiệc giả nháp"})


@ca("v930 Codex vòng 4: thực đơn ở ô Mô tả giữ đơn vị; tin Zalo lỗi làm chết giao dịch thì để lỗi đi lên, lỗi khác không chặn lưu")
def _vong4():
	a = t.mo_ta_thuc_don([{"ten": "Trà giả", "sl": 4, "dvt": "bình", "ghi_chu": ""}])
	b = t.mo_ta_thuc_don([{"ten": "Trà giả", "sl": 4, "dvt": "lít", "ghi_chu": "ít ngọt"}])
	la("4 bình", a, "- Trà giả x 4 bình")
	la("4 lít kèm ghi chú", b, "- Trà giả x 4 lít (ít ngọt)")
	la("tóm tắt món trên danh sách, tin Zalo cũng giữ đơn vị", t.tom_tat_mon([{"ten": "Trà giả", "sl": 4, "dvt": "bình"}]), "Trà giả 4 bình")
	la("không đơn vị vẫn như cũ", t.mo_ta_thuc_don([{"ten": "Su", "sl": 2.5, "dvt": "", "ghi_chu": ""}]), "- Su x 2,5")

	import sys
	import types
	from unittest import mock

	from vagabond.khung.kiem_thu import nen

	nen.gia_lap()
	import vagabond
	from vagabond import don_event as de

	class Deadlock(Exception):
		pass

	Deadlock.__name__ = "QueryDeadlockError"
	nhat = []

	def _goi_tin(loi):
		kz = types.ModuleType("vagabond.kenh_zalo")

		def bao(*a, **k):
			raise loi
		kz.bao_hoac_ghi_loi = bao
		vt = types.ModuleType("vagabond.viec_tu_dong")
		vt._url = lambda u: u
		doc = types.SimpleNamespace(name="HDBH-GIA-1", ma_event="EV2612-001", ban_so=1)
		with mock.patch.dict(sys.modules, {"vagabond.kenh_zalo": kz, "vagabond.viec_tu_dong": vt}), \
			mock.patch.object(vagabond, "kenh_zalo", kz, create=True), \
			mock.patch.object(vagabond, "viec_tu_dong", vt, create=True), \
			mock.patch.object(de, "_cho_tin", lambda d: {}), \
			mock.patch.object(de.t, "tin_bep", lambda *a: ("td", [])), \
			mock.patch.object(de.frappe, "flags", types.SimpleNamespace(), create=True), \
			mock.patch.object(de.frappe, "log_error", lambda *a, **k: nhat.append(1), create=True):
			try:
				de._bao_bep(doc, "moi")
				return "nuot"
			except Deadlock:
				return "di_len"

	la("deadlock khi ghi tin: lỗi đi lên", _goi_tin(Deadlock("deadlock")), "di_len")
	la("lỗi gửi tin thường: ghi Error Log, không chặn", _goi_tin(RuntimeError("mạng")), "nuot")
	la("ghi Error Log đúng một lần", len(nhat), 1)


@ca("v931 mã số thuế khách mới: 10, 12, 13 số; bỏ dấu cách, gạch; sai dạng thì chặn; rỗng là không có mã")
def _mst():
	la("10 số", t.chuan_mst("0100 000 930"), "0100000930")
	la("13 số có gạch", t.chuan_mst("0100000930-001"), "0100000930001")
	la("12 số hộ kinh doanh", t.chuan_mst("001234567890"), "001234567890")
	la("rỗng", t.chuan_mst("  "), "")
	la("9 số sai dạng", t.chuan_mst("123456789"), None)
	la("chữ sai dạng", t.chuan_mst("abc"), None)
