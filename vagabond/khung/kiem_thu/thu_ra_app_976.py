# -*- coding: utf-8 -*-
"""v976 Rà hồ sơ chờ giám đốc duyệt (anh Việt 22/12/2026).

Phép thuần xếp ba nhóm, chốt duyệt cả nhóm, và chuỗi bấm thật trên màn
(hanh_vi/ra_ho_so_976.js). Dữ liệu trong ca là dữ liệu giả.
"""

import datetime as dt
import os
import subprocess
import sys
from types import SimpleNamespace
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

fr = gia_lap()

from vagabond import lo_chi as lc  # noqa: E402
from vagabond import ra_app as ra  # noqa: E402

GOI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D = dt.date
CD = dict(lc.MAC_DINH)
HOM = D(2026, 12, 22)
NH = "NGAN HANG GIA - Chi nhanh gia"


def _x(**doi):
	x = {
		"ma": "APP-GIA-976", "loai": "NCC", "so_tien": 2500000,
		"hoa_don": [{"ten": "PI-GIA-1", "docstatus": 1, "con_no": 2500000, "so_tien": 2500000}],
		"stk": "0009998887", "ds_tk_ncc": [{"so": "0009998887", "sua": D(2026, 5, 1), "nh": NH}], "ncc_khac": [],
		"ngan_hang_chuan": NH, "ngan_hang": NH, "hom_nay": HOM, "sepay": {},
		"ruot": [{"ten": "PI-GIA-1", "so_tien": 2500000}],
	}
	x.update(doi)
	return x


def _xep(**doi):
	return ra.xep(_x(**doi), CD)


def _cau(kq):
	return " ".join(c for _m, c in kq["ly"])


@ca("v976 rà hồ sơ: hồ sơ sạch là Nên duyệt dù tiền đã ra hay chưa; tiền ra dư là Chưa nên duyệt")
def _tien():
	la("sạch, chưa chuyển", (_xep()["muc"], _xep()["tien_ra"]), (ra.DAT, ra.TIEN_CHUA))
	kq = _xep(sepay={"chi": 2500000, "so_gd": 1})
	la("đã chuyển đúng số vẫn Nên duyệt", (kq["muc"], kq["tien_ra"]), (ra.DAT, ra.TIEN_ROI))
	kq = _xep(sepay={"chi": 2500000, "so_gd": 1, "gop": 90000000})
	la("chuyển trong lô, dòng gộp đúng tổng", (kq["muc"], kq["tien_ra"]), (ra.DAT, ra.TIEN_ROI))
	dung("nói trong lô chi", "lô chi" in kq["tien_ra_cau"])
	la("dòng gộp lệch tổng", _xep(sepay={"chi": 90000000, "so_gd": 1, "gop": 90000000})["muc"], ra.XEM)
	la("chuyển hai lần", _xep(sepay={"chi": 5000000, "so_gd": 2})["muc"], ra.CHAN)
	la("chuyển một phần", _xep(sepay={"chi": 1000000, "so_gd": 1})["tien_ra"], ra.TIEN_MOT_PHAN)
	kq = _xep(goi_y=[{"date": "2026-12-21"}])
	la("dòng đúng tiền không mang mã", (kq["muc"], kq["tien_ra"]), (ra.DAT, ra.TIEN_CO_THE))


@ca("v976 rà hồ sơ: hoá đơn huỷ, vượt dư nợ, hồ sơ khác giữ, số tiền không dương là Chưa nên duyệt")
def _hoa_don():
	la("hoá đơn huỷ", _xep(hoa_don=[{"ten": "PI-1", "docstatus": 2, "con_no": 0, "so_tien": 1}])["muc"], ra.CHAN)
	la("vượt dư nợ", _xep(hoa_don=[{"ten": "PI-1", "docstatus": 1, "con_no": 100, "so_tien": 2500000}])["muc"], ra.CHAN)
	la("hồ sơ khác giữ", _xep(loi_giu="APP khác đang giữ")["muc"], ra.CHAN)
	la("0 đồng", _xep(so_tien=0)["muc"], ra.CHAN)
	la("chưa tính được số", _xep(loi_so_tien="thiếu bút toán")["muc"], ra.XEM)


@ca("v976 rà hồ sơ: một phiếu nhập chia hai hoá đơn không báo lệch; hoá đơn cao hơn mới Cần xem, thấp hơn chỉ nhắc")
def _nhap():
	def n(**k):
		o = {"hoa_don": "PI-1", "mon": "Bột giả", "sl_hd": 1, "tien_hd": 400000, "sl_nhap": 4, "tien_nhap": 1600000, "sl_moi_hd": 4}
		o.update(k)
		return o
	kq = _xep(nhap=[n(), n(hoa_don="PI-2", sl_hd=3, tien_hd=1200000)])
	la("chia hai hoá đơn", (kq["muc"], kq["nhac"]), (ra.DAT, []))
	kq = _xep(nhap=[n(sl_moi_hd=5)])
	la("mọi hoá đơn cộng lại quá phiếu nhập", kq["muc"], ra.XEM)
	dung("câu nói 5 và 4", "tính 5" in _cau(kq) and "có 4" in _cau(kq))
	kq = _xep(nhap=[n(tien_hd=450000)])
	la("đơn giá cao hơn 12%", kq["muc"], ra.XEM)
	dung("nói chênh 50.000", "Cao hơn phiếu nhập 50.000 đ: Bột giả 50.000 đ. Hoá đơn PI-1: 450.000 đ, phiếu nhập 400.000 đ." in _cau(kq))
	kq = _xep(nhap=[n(tien_hd=350000)])
	la("thấp hơn chỉ nhắc", (kq["muc"], len(kq["nhac"])), (ra.DAT, 1))
	la("cao hơn 1% trong ngưỡng", _xep(nhap=[n(tien_hd=404000)])["muc"], ra.DAT)
	la("hoá đơn có số lượng, phiếu nhập không có", _xep(nhap=[n(sl_nhap=0, tien_nhap=0)])["muc"], ra.XEM)


@ca("v1025 phiếu nhập ghi 0 đ: không báo cao hơn phiếu nhập, so với lần mua trước; tăng bất thường, chưa từng mua hay hàng hứa tặng mà vẫn tính tiền thì Cần xem")
def _nhap_0d():
	def n(**k):
		o = {"hoa_don": "PI-1", "mon": "Nấm giả", "sl_hd": 3, "tien_hd": 210000, "sl_nhap": 3, "tien_nhap": 0, "sl_moi_hd": 3,
			"gia_truoc": 70000, "ngay_truoc": D(2026, 11, 20)}
		o.update(k)
		return o
	thuong = {"hoa_don": "PI-1", "mon": "Tỏi giả", "sl_hd": 5, "tien_hd": 700000, "sl_nhap": 5, "tien_nhap": 700000, "sl_moi_hd": 5}
	kq = _xep(nhap=[thuong, n()])
	la("bằng giá lần trước", (kq["muc"], kq["nhac"]), (ra.DAT, ["Nấm giả: phiếu nhập chưa ghi giá (0 đ), hoá đơn 210.000 đ, bằng giá lần mua 20/11/2026."]))
	kq = _xep(nhap=[n(tien_hd=231000)])
	la("tăng 10% nhưng chênh 21.000", (kq["muc"], "tăng 10% so với lần mua" in kq["nhac"][0]), (ra.DAT, True))
	la("giảm", "giảm 50% so với" in _xep(nhap=[n(tien_hd=105000)])["nhac"][0], True)
	kq = _xep(nhap=[n(dong="D1", tien_hd=410000)], gia=[{"dong": "D1", "mon": "Nấm giả", "gia": 410000 / 3, "gia_truoc": 70000, "ngay_truoc": "2026-11-20", "sl": 3}])
	la("tăng bất thường báo đúng một lần", (kq["muc"], len(kq["ly"])), (ra.XEM, 1))
	dung("nói chênh", "tăng 95% so với lần mua 20/11/2026, chênh 200.000 đ" in _cau(kq))
	# Codex PR 1003: hai dòng cùng tên món, chỉ một dòng phiếu nhập 0 đ; dòng kia vẫn phải so giá.
	kq = _xep(nhap=[n(dong="D1", sl_hd=1, tien_hd=70000), dict(thuong, dong="D2", mon="Nấm giả")],
		gia=[{"dong": "D1", "mon": "Nấm giả", "gia": 70000, "gia_truoc": 70000, "ngay_truoc": "2026-11-20", "sl": 1},
			{"dong": "D2", "mon": "Nấm giả", "gia": 140000, "gia_truoc": 90000, "ngay_truoc": "2026-11-20", "sl": 5}])
	la("dòng cùng tên món vẫn so giá", (kq["muc"], "tăng giá 56%" in _cau(kq)), (ra.XEM, True))
	dung("nhà khác", "ở nhà cung cấp khác" in _xep(nhap=[n(ncc_khac_truoc=1)])["nhac"][0])
	kq = _xep(nhap=[n(gia_truoc=0)])
	la("chưa từng mua", (kq["muc"], "chưa có lần mua trước" in _cau(kq)), (ra.XEM, True))
	kq = _xep(nhap=[n(hang_tang=1)])
	la("hứa tặng mà vẫn tính tiền", (kq["muc"], "Cao hơn phiếu nhập 210.000 đ" in _cau(kq)), (ra.XEM, True))
	la("hàng tặng, hoá đơn 0 đ", (_xep(nhap=[n(tien_hd=0)])["muc"], _xep(nhap=[n(tien_hd=0)])["nhac"]), (ra.DAT, []))
	la("số lượng vẫn kiểm", _xep(nhap=[n(sl_moi_hd=4)])["muc"], ra.XEM)
	kq = _xep(nhap=[dict(thuong, tien_hd=800000), n()])
	la("món khác vẫn cao hơn", (kq["muc"], len(kq["ly"])), (ra.XEM, 1))
	dung("chỉ tính món có giá, nêu tên món", "Cao hơn phiếu nhập 100.000 đ: Tỏi giả 100.000 đ. Hoá đơn PI-1: 800.000 đ, phiếu nhập 700.000 đ (chưa tính 1 món phiếu nhập chưa ghi giá)." in _cau(kq))


@ca("v1025 câu lệch phiếu nhập nêu hai món chênh nhiều nhất cùng chiều; hoá đơn dịch vụ không nhắc giám đốc")
def _neu_mon():
	def m(ten, hd, nhap):
		return {"hoa_don": "PI-1", "mon": ten, "sl_hd": 1, "tien_hd": hd, "sl_nhap": 1, "tien_nhap": nhap, "sl_moi_hd": 1}
	kq = _xep(nhap=[m("A", 110000, 100000), m("B", 190000, 100000), m("C", 150000, 100000), m("D", 90000, 100000)])
	dung(_cau(kq), ": B 90.000 đ, C 50.000 đ và 1 món nữa. Hoá đơn" in _cau(kq))
	la("dịch vụ", _xep(nhap=[{"hoa_don": "PI-2", "co_nhap": 0}])["nhac"], [])


@ca("v1025 trả trùng hoàn ứng: hồ sơ cũ đã cấn hết hay một phần vào tiền ứng vẫn bị nhận ra")
def _trung_can_ung():
	dung("cấn hết", ra.cung_tien({"tien": 8405010, "tong_tien": 8405010}, 8405010, 8405010))
	dung("cấn một phần", ra.cung_tien({"tien": 3000000, "tong_tien": 8000000}, 8000000, 8000000))
	dung("khác tiền", not ra.cung_tien({"tien": 3000000, "tong_tien": 8000000}, 5000000, 5000000))
	dung("không so 0 với 0", not ra.cung_tien({"tien": 1, "tong_tien": 0}, 5, 0))
	from vagabond import ngan_hang
	hs = [fr._dict(name="APP-1", con_lai=0, tong_tien=8000000, stk_nhan=""), fr._dict(name="APP-2", con_lai=None, tong_tien=7, stk_nhan=""),
		fr._dict(name="APP-3", con_lai=5, tong_tien=9, stk_nhan="")]
	with patch.object(fr, "get_all", lambda *a, **k: hs), patch.object(ngan_hang, "sach_so_tk", lambda v: v):
		la("số so sánh", [h["tien"] for h in ra._lich_su(SimpleNamespace(name="APP-9", nha_cung_cap="NCC GIA"))], [8000000, 7, 5])


@ca("v976 rà hồ sơ: giá mua tăng từ 10% và chênh đủ tiền mới Cần xem; chênh nhỏ chỉ nhắc; giảm hay tăng 9% im")
def _gia():
	def g(gia, sl=10):
		return [{"mon": "Bơ giả", "gia": gia, "gia_truoc": 200000, "ngay_truoc": "2026-11-20", "sl": sl}]
	la("tăng 10%, chênh 200.000", _xep(gia=g(220000))["muc"], ra.XEM)
	dung("câu", "tăng giá 10% so lần mua 20/11/2026, dòng này chênh 200.000 đ" in _cau(_xep(gia=g(220000))))
	kq = _xep(gia=g(420000, 0.5))
	la("tăng 110% chênh 110.000", (kq["muc"], len(kq["nhac"])), (ra.DAT, 1))
	la("tăng 9%", (_xep(gia=g(218000))["muc"], _xep(gia=g(218000))["nhac"]), (ra.DAT, []))
	la("giảm", _xep(gia=g(100000))["nhac"], [])
	la("giá trước 0", _xep(gia=[{"gia": 5, "gia_truoc": 0, "sl": 1}])["muc"], ra.DAT)


@ca("v976 rà hồ sơ: gấp đôi mức thường trả, chỉ khi đã trả từ ba lần và vượt cả lần cao nhất")
def _thuong():
	la("gấp 2,5", _xep(muc_da_tra=[1000000, 1000000, 900000])["muc"], ra.XEM)
	la("mới trả hai lần", ra.vuot_muc_thuong(9000000, [1000000, 1000000]), "")
	la("đã có lần trả cao hơn", ra.vuot_muc_thuong(2500000, [1000000, 1000000, 3000000]), "")
	la("đúng gấp đôi chưa báo", ra.vuot_muc_thuong(2000000, [1000000] * 3), "")


@ca("v976 rà hồ sơ: trùng số tiền 30 ngày là Cần xem, khoản đều hằng tháng thì không; qua cuối tháng, tháng hai")
def _trung():
	la("trùng", _xep(trung=["APP-GIA-1"])["muc"], ra.XEM)
	la("định kỳ", _xep(trung=["APP-GIA-1"], dinh_ky=True)["muc"], ra.DAT)
	dung("ba kỳ tháng", ra.dinh_ky("2026-12-15", ["2026-11-15", D(2026, 10, 16)]))
	dung("31/01, 28/02, 31/03", ra.dinh_ky("2026-03-31", ["2026-02-28", "2026-01-31"]))
	dung("hai kỳ chưa đủ", not ra.dinh_ky("2026-12-15", ["2026-11-15"]))
	dung("trả lại sau 5 ngày không phải định kỳ", not ra.dinh_ky("2026-12-15", ["2026-12-10", "2026-11-10", "2026-10-10"]))
	# Codex PR 959: đã trả 22/10, 22/11, 22/12 mà lập thêm hồ sơ nữa ngày 22/12 thì phải báo trả trùng.
	dung("một kỳ hai hồ sơ là trả trùng", not ra.dinh_ky("2026-12-22", ["2026-12-22", "2026-11-22", "2026-10-22"]))
	dung("cùng ngày không tính hai kỳ", not ra.dinh_ky("2026-12-15", ["2026-12-15", "2026-11-15"]))


@ca("v976 rà hồ sơ: tài khoản mới khai hay dùng chung là đáng xem, trừ khi đã trả vào đó từ 30 ngày trước")
def _tk():
	moi = [{"so": "0009998887", "sua": D(2026, 12, 21), "nh": NH}]
	la("mới khai", _xep(ds_tk_ncc=moi)["muc"], ra.XEM)
	quen = [{"stk": "0009998887", "ngay": "2026-11-20"}]
	la("mới sửa danh mục nhưng đã trả 32 ngày trước", _xep(ds_tk_ncc=moi, tk_da_tra=quen)["muc"], ra.DAT)
	la("mới trả 1 ngày trước chưa tính", _xep(ds_tk_ncc=moi, tk_da_tra=[{"stk": "0009998887", "ngay": "2026-12-21"}])["muc"], ra.XEM)
	la("đã trả nhưng vào số khác", _xep(ds_tk_ncc=moi, tk_da_tra=[{"stk": "111", "ngay": "2026-01-01"}])["muc"], ra.XEM)
	la("nhà khác khai cùng số, chưa từng trả", _xep(ncc_khac=["NCC GIA B"])["muc"], ra.CHAN)
	kq = _xep(ncc_khac=["NCC GIA B"], tk_da_tra=quen)
	la("tài khoản thu hộ chung đã quen", (kq["muc"], len(kq["nhac"])), (ra.DAT, 1))
	la("chưa có số", _xep(stk="")["muc"], ra.CHAN)
	kq = _xep(stk="123", tk_da_tra=[{"stk": "123", "ngay": "2026-01-01"}])
	la("số không có trong danh mục, kể cả từng trả", kq["muc"], ra.CHAN)
	dung("không nhắc nút của màn Lô chi", "Khai tài khoản này" not in _cau(kq))
	la("tên ngân hàng lạ chỉ Cần xem", _xep(ngan_hang_chuan="")["muc"], ra.XEM)


@ca("v976 rà hồ sơ: không có hoá đơn, ghi thẳng chi phí, người lập là người ký chỉ nhắc; hoá đơn chưa về, thiếu tệp, từ 100 triệu, không ký được là Cần xem")
def _khac():
	kq = _xep(khong_hd=2, tien_khong_hd=5539000, lap_la_ky=True)
	la("chỉ nhắc", (kq["muc"], len(kq["nhac"])), (ra.DAT, 2))
	dung("nêu tổng", "5.539.000 đ" in kq["nhac"][0])
	la("hoá đơn chưa về", _xep(cho_hoa_don=1)["muc"], ra.XEM)
	la("thiếu tệp", _xep(thieu_ct=[{"noi_dung": "Khoản giả", "so_tien": 300000, "vi_sao": "chưa đính"}])["muc"], ra.XEM)
	la("100 triệu", _xep(so_tien=100000000, hoa_don=[])["muc"], ra.XEM)
	la("không ký được", _xep(khong_ky="Bạn là người lập")["muc"], ra.XEM)
	kq = _xep(cho_hoa_don=1, loi_giu="giữ")
	la("nặng nhất thắng và đứng đầu", (kq["muc"], kq["ly"][0][0]), (ra.CHAN, ra.CHAN))


@ca("v976 rà hồ sơ: nút cả nhóm chỉ duyệt mức Nên duyệt, đúng bản đã xem; từng hồ sơ nhận thêm Cần xem; Chưa nên duyệt không qua")
def _chot():
	x, dat = _x(), _xep()
	d = ra.dau(x, dat)
	la("đúng bản", ra.duoc_duyet(dat, d, d, 1), "")
	dung("bản khác", ra.duoc_duyet(dat, "cu", d, 1) != "")
	dung("thiếu dấu", ra.duoc_duyet(dat, "", "", 0) != "")
	xem = _xep(cho_hoa_don=1)
	dung("cả nhóm không nhận Cần xem", ra.duoc_duyet(xem, "a", "a", 1) != "")
	la("từng hồ sơ nhận Cần xem", ra.duoc_duyet(xem, "a", "a", 0), "")
	dung("Chưa nên duyệt không qua", ra.duoc_duyet(_xep(loi_giu="x"), "a", "a", 0) != "")
	for k, v in (("so_tien", 2500001), ("stk", "1"), ("ten_nhan", "B"), ("ngan_hang", "C"), ("ruot", [{"ten": "PI-2", "so_tien": 2500000}])):
		dung("đổi %s thì đổi dấu" % k, ra.dau(_x(**{k: v}), dat) != d)
	dung("đổi kết quả rà thì đổi dấu", ra.dau(x, xem) != d)


@ca("v976 rà hồ sơ: duyệt khoá rồi rà lại từng hồ sơ, đi đúng cửa ho_so_tt.duyet cấp giám đốc; hồ sơ đổi hay hỏng không chặn hồ sơ sau; quá số một lượt bị từ chối")
def _duyet():
	goi, khoa = [], []
	hs = SimpleNamespace(VAI_GD={"GD"}, NHAN={}, duyet=lambda ma, buoc: _cua(ma, buoc))

	def _cua(ma, buoc):
		goi.append((ma, buoc))
		if ma == "HONG":
			raise fr.ValidationError("cửa duyệt từ chối")
		return {"tu_ghi_nhan": {"ok": 1} if ma == "A" else {"ok": 0}}

	def tt(dt_, ma, o, **k):
		khoa.append((ma, k.get("for_update")))
		return "Da duyet" if ma == "XONG" else lc.HS_CHO_GD
	dat = _xep()
	dau = {m: ra.dau(_x(ma=m), dat) for m in ("A", "B", "HONG", "DOI", "XONG")}
	gui = [{"ma": m, "dau": "khac" if m == "DOI" else dau[m]} for m in ("XONG", "HONG", "DOI", "A", "B")]
	db = SimpleNamespace(commit=lambda: None, rollback=lambda: None, get_value=tt)
	with patch.object(lc, "_hs", lambda: hs), patch.object(lc, "_chan", lambda *a: None), patch.object(lc, "cai_dat", lambda: CD), \
			patch.object(fr, "db", db), patch.object(fr, "get_doc", lambda dt_, ma: SimpleNamespace(name=ma)), \
			patch.object(ra, "_ra", lambda doc, cd, nho: (_x(ma=doc.name), dat)):
		kq = {r["ma"]: r for r in ra.duyet(gui, 1)["ket_qua"]}
		la("cửa duyệt gọi đúng", goi, [("HONG", "gd"), ("A", "gd"), ("B", "gd")])
		la("khoá mọi hồ sơ", [k for _m, k in khoa], [True] * 5)
		la("kết quả", {m: r["ok"] for m, r in kq.items()}, {"XONG": 0, "HONG": 0, "DOI": 0, "A": 1, "B": 1})
		la("tự ghi nhận", (kq["A"]["da_tra"], kq["B"]["da_tra"]), (1, 0))
		for sai in ([], None, ["A"], [{"ma": "A"}] * (ra.MOI_LUOT + 1)):
			try:
				ra.duyet(sai, 1)
				dung("phải từ chối %r" % (sai,), False)
			except fr.ValidationError:
				pass


@ca("v976 mốc so giá: hoá đơn trước nằm chung hồ sơ vẫn được so, tờ sau và chính nó thì không; danh sách dài chỉ kể vài mục")
def _lan_truoc():
	def d(ten, ngay, gio, mon="MON-GIA", ncc="NCC-GIA"):
		return {"parent": ten, "posting_date": D(2026, 12, ngay), "creation": "2026-12-%02d %02d:00:00" % (ngay, gio), "item_code": mon, "supplier": ncc}
	a, b, c = d("HD-1", 5, 8), d("HD-2", 5, 9), d("HD-3", 9, 8)
	cu = [c, b, a, d("HD-4", 5, 7, mon="MON-KHAC"), d("HD-5", 5, 7, ncc="NCC-KHAC")]
	la("mốc của từng tờ", [(ra.lan_truoc(x, cu) or {}).get("parent") for x in (a, b, c)], [None, "HD-1", "HD-2"])
	la("kể gọn", (lc.ke(["b", "a"]), lc.ke("edcba"), lc.ke([])), ("a, b", "a, b, c và 2 nữa", ""))


@ca("v976 màn Rà hồ sơ chờ duyệt: bấm thật thẻ, chip, nút cả nhóm, Duyệt, Trả lại (hanh_vi/ra_ho_so_976.js)")
def _man():
	r = subprocess.run(["node", os.path.join(GOI, "khung", "kiem_thu", "hanh_vi", "ra_ho_so_976.js")],
		capture_output=True, text=True, timeout=120)
	dung("bộ hành vi chạy đạt:\n" + (r.stdout + r.stderr)[-2500:], r.returncode == 0)
	dung("đủ 10 ca", "10 ca dat, 0 ca hong" in r.stdout)


@ca("v1133 kết quả rà trong từng hồ sơ: cùng một phép rà với màn Rà; hồ sơ không còn chờ thì không rà; người không phải giám đốc bị chặn")
def _mot():
	xem, da_ra = _xep(cho_hoa_don=2), []
	docs = {m: SimpleNamespace(name=m, trang_thai=tt, ten_ncc="CTY GIA", ten_nguoi_ung="", nha_cung_cap="", ngay=HOM, get=lambda k, d=None: d)
		for m, tt in (("A", lc.HS_CHO_GD), ("B", "Da duyet"))}

	def ra_gia(doc, cd, nho):
		da_ra.append(doc.name)
		return _x(ma=doc.name), xem
	hs = SimpleNamespace(VAI_GD={"GD"}, _sepay_theo_ma_app=lambda ds: {})
	with patch.object(lc, "_hs", lambda: hs), patch.object(lc, "_chan", lambda *a: None), patch.object(lc, "cai_dat", lambda: CD), \
			patch.object(fr, "get_doc", lambda dt_, ma: docs[ma]), patch.object(fr, "get_all", lambda *a, **k: ["A"]), \
			patch.object(ra, "_ra", ra_gia):
		la("cùng kết quả với danh sách", ra.mot("A")["row"], ra.ds()["rows"][0])
		la("mức và nhãn", (ra.mot("A")["row"]["muc"], ra.mot("A")["row"]["nhan"]), (ra.XEM, "Cần xem"))
		da_ra.clear()
		la("đã duyệt thì không rà", (ra.mot("B"), da_ra), ({"row": None}, []))

	def chan(vai, viec):
		raise fr.ValidationError(viec)
	with patch.object(lc, "_hs", lambda: hs), patch.object(lc, "_chan", chan), patch.object(fr, "get_doc", lambda *a: da_ra.append("đọc")):
		try:
			ra.mot("A")
			dung("phải chặn", False)
		except fr.ValidationError:
			la("chặn trước khi đọc hồ sơ", da_ra, [])


@ca("v1133 màn từng hồ sơ: thẻ kết quả rà, câu hỏi lại khi duyệt, rà lỗi vẫn duyệt được, lời đáp muộn không đè (hanh_vi/ra_trong_ho_so_1133.js)")
def _man_mot():
	r = subprocess.run(["node", os.path.join(GOI, "khung", "kiem_thu", "hanh_vi", "ra_trong_ho_so_1133.js")],
		capture_output=True, text=True, timeout=120)
	dung("bộ hành vi chạy đạt:\n" + (r.stdout + r.stderr)[-2500:], r.returncode == 0)
	dung("đủ 7 ca", "7 ca dat, 0 ca hong" in r.stdout)


@ca("v1322 màn Rà: lệch giá đã duyệt lúc nối phiếu nhập thì nói rõ ai duyệt, ngày nào; vẫn Cần xem; giá đổi sau đó thì lần duyệt hết hiệu lực")
def _lech_gia_da_duyet():
	from vagabond import doi_chieu_mua as dc
	tm = "thu.mua.gia@vi-du.test"

	class To(dict):
		__getattr__, __setattr__ = dict.get, dict.__setitem__
	to = To(remarks="m-invoice K26GIA so 1")
	with patch.object(dc.frappe, "session", SimpleNamespace(user=tm)), patch.object(dc, "nowdate", lambda: "2026-12-30"):
		dc._ghi_chu_lech_gia(to, To(idx=1, item_name="Dầu giả: chai 1L", rate=64000), {"rate": 60416.67})
		dc._ghi_chu_lech_gia(to, To(idx=2, item_name="Bắp giả", rate=39000), {"rate": 37000})
	doc = lambda *a: dc.lech_gia_da_duyet(to.remarks, *a)  # noqa: E731
	la("đọc lại đúng câu đã ghi, tên món có dấu hai chấm", doc(1, 64000.0, 60416.67), {"ai": tm, "ngay": "2026-12-30"})
	la("dòng khác", doc(3, 64000, 60416.67), None)
	la("giá hoá đơn đổi sau khi duyệt", doc(1, 65000, 60416.67), None)
	la("giá phiếu nhập đổi sau khi duyệt", doc(1, 64000, 60000), None)
	la("chưa có ghi chú", dc.lech_gia_da_duyet(None, 1, 1, 1), None)

	class D(dict):
		__getattr__ = dict.get
	bp = {}
	# nguoi_dung kéo theo frappe.core, bản giả không có: thay cả mô đun trong ca.
	gia = SimpleNamespace(_bo_phan_cua=lambda e: {tm: "Thu mua - TV"}.get(e, ""))
	with patch.dict(sys.modules, {"vagabond.nguoi_dung": gia}):
		la("đọc bộ phận, không hiện tài khoản", lc._duyet_gia(to.remarks, D(idx=2, rate=39000), {"rate": 37000}, bp), {"bo_phan": "Thu mua", "ngay": "2026-12-30"})
		la("không có ghi chú", lc._duyet_gia(None, D(idx=2, rate=39000), {"rate": 37000}, bp), None)

	def dong(mon, hd, nhap, duyet=None, to="HD-GIA"):
		return {"dong": mon, "hoa_don": to, "co_nhap": 1, "mon": mon, "sl_hd": 10, "tien_hd": hd, "sl_nhap": 10, "tien_nhap": nhap, "sl_moi_hd": 10, "duyet": duyet}
	d1, d2 = {"bo_phan": "Thu mua", "ngay": "2026-12-30"}, {"bo_phan": "Kế toán", "ngay": "2026-12-31"}
	cau = lambda *ds: lc.kiem_nhap(list(ds), CD)  # noqa: E731
	ly, nhac = cau(dong("Dầu giả", 640000, 604000, d1), dong("Bắp giả", 390000, 370000, d1), dong("Cà giả", 44000, 50000))
	la("duyệt đủ các món cao hơn, vẫn Cần xem", ([m for m, _c in ly], nhac), ([ra.XEM], []))
	dung("câu duyệt đứng đầu: %s" % ly[0][1], ly[0][1].startswith("Thu mua đã duyệt lệch giá ngày 30/12/2026. Cao hơn phiếu nhập 50.000 đ: "))
	ly, _n = cau(dong("Dầu giả", 640000, 604000, d1), dong("Bắp giả", 390000, 370000))
	dung("duyệt một phần: %s" % ly[0][1], ly[0][1].startswith("Thu mua đã duyệt lệch giá ngày 30/12/2026 (1 trong 2 món). Cao hơn"))
	ly, _n = cau(dong("Dầu giả", 640000, 604000, d1), dong("Bắp giả", 390000, 370000, d2))
	dung("hai bộ phận: %s" % ly[0][1], ly[0][1].startswith("Kế toán, Thu mua đã duyệt lệch giá ngày 31/12/2026. Cao hơn"))
	ly, _n = cau(dong("Dầu giả", 640000, 604000, dict(d1, bo_phan="")))
	dung("chưa rõ bộ phận: %s" % ly[0][1], ly[0][1].startswith("Đã duyệt lệch giá ngày 30/12/2026. Cao hơn"))
	ly, _n = cau(dong("Dầu giả", 640000, 604000), dong("Cà giả", 44000, 50000, d1))
	dung("chưa duyệt món cao hơn: %s" % ly[0][1], ly[0][1].startswith("Cao hơn"))
	ly, nhac = cau(dong("Hồng giả", 1040000, 1110000, d1))
	la("thấp hơn vẫn chỉ nhắc, cũng nói đã duyệt", (ly, nhac[0].startswith("Thu mua đã duyệt lệch giá ngày 30/12/2026. Thấp hơn")), ([], True))
