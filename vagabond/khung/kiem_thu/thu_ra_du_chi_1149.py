# -*- coding: utf-8 -*-
"""v1149 Rà đợt dự chi trước khi giám đốc duyệt (anh Việt 28/12/2026) và số dư 0 đ
hiện oan khi một tài khoản chưa chốt số dư đầu. Dữ liệu trong ca là dữ liệu giả."""

import os
import subprocess
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

fr = gia_lap()

from vagabond import du_chi as dc  # noqa: E402
from vagabond import lich_du_chi as l  # noqa: E402
from vagabond import lo_chi as lc  # noqa: E402
from vagabond import ra_du_chi as r  # noqa: E402

GOI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CD = dict(lc.MAC_DINH, lo_chi_nguong_xem=0)


def _xep(cd=None, **doi):
	x = {"so_tien": 5000000, "con_tra": 5000000, "hoa_don": [{"ten": "PI-GIA", "docstatus": 1, "con_no": 5000000, "so_tien": 5000000}]}
	x.update(doi)
	kq = r.xep_ncc(x, cd or CD)
	return kq["muc"], " ".join(c for _m, c in kq["ly"]), " ".join(kq["nhac"])


@ca("v1149 rà đợt dự chi: nhà sạch là Nên duyệt; gấp ba mức thường trả, vượt ngưỡng, trùng tiền là Cần xem; vượt dư nợ là Chưa nên duyệt")
def _muc():
	la("sạch", _xep(), (r.DAT, "", ""))
	m, c, _n = _xep(so_tien=15000000, muc_da_tra=[5000000, 5000000, 4000000])
	dung("gấp ba: %s" % c, m == r.XEM and "gấp 3,0 lần" in c)
	la("ngưỡng giám đốc xem trực tiếp", _xep(cd=dict(CD, lo_chi_nguong_xem=5000000))[0], r.XEM)
	la("ngưỡng 0 là tắt", _xep(cd=dict(CD, lo_chi_nguong_xem=0))[0], r.DAT)
	la("cùng số tiền hồ sơ gần đây", _xep(trung=["APP-GIA"])[0], r.XEM)
	la("khoản đều hằng tháng không phải trùng", _xep(trung=["APP-GIA"], dinh_ky=True)[0], r.DAT)
	la("vượt dư nợ", _xep(hoa_don=[{"ten": "PI-GIA", "docstatus": 1, "con_no": 1000000, "so_tien": 5000000}])[0], r.CHAN)


@ca("v1149 rà đợt dự chi: đã trả trước một nửa, nay trả nửa kia thì đúng, chỉ nhắc; trả trước cộng đợt này vượt số còn nợ mới Cần xem")
def _tra_truoc():
	m, c, n = _xep(so_tien=2500000, tra_truoc=2500000)
	dung("nửa kia: %s" % n, m == r.DAT and "vẫn trong số còn nợ" in n)
	m, c, n = _xep(tra_truoc=2500000)
	dung("trả dư: %s" % c, m == r.XEM and "trả hai lần" in c)


@ca("v1149 rà đợt dự chi: hoá đơn chưa nối phiếu nhập được nhắc; giá tăng mạnh so lần trước là Cần xem")
def _mua():
	m, _c, n = _xep(nhap=[{"hoa_don": "PI-GIA", "co_nhap": 0}])
	dung("nhắc: %s" % n, m == r.DAT and "chưa nối phiếu nhập" in n)
	m, c, _n = _xep(gia=[{"dong": "d1", "mon": "Món giả", "gia": 90000, "gia_truoc": 30000, "sl": 100, "ngay_truoc": "2026-12-01"}])
	dung("tăng giá: %s" % c, m == r.XEM and "Món giả tăng giá 200%" in c)


@ca("v1149 rà đợt dự chi: nhà quá hạn chưa trả đồng nào được nêu; nhà trả một phần, tới hạn đúng hôm nay, đã lập APP thì không")
def _bo_sot():
	d = lambda ncc, han, tra=0, tien=100, app="": {"ncc": ncc, "ten_ncc": ncc, "han": han, "so_tra": tra, "co_the_tra": tien, "app": app}  # noqa: E731
	kq = r.qua_han_chua_chon([d("A", "2026-12-01"), d("A", "2026-12-02", tien=50), d("B", "2026-12-01", tra=10), d("B", "2026-12-01"),
		d("C", "2026-12-28"), d("D", "2026-12-01", app="APP"), d("E", ""), d("F", "2026-12-01", tien=900)], "2026-12-28")
	la("đúng hai nhà, lớn trước", [(x["ten"], x["tien"], x["so"]) for x in kq], [("F", 900.0, 1), ("A", 150.0, 2)])
	la("sắp nặng trước rồi tiền lớn", [x["ten"] for x in r.sap([{"muc": r.DAT, "tien": 9, "ten": "a"}, {"muc": r.XEM, "tien": 1, "ten": "b"},
		{"muc": r.XEM, "tien": 5, "ten": "c"}, {"muc": r.CHAN, "tien": 0, "ten": "d"}])], ["d", "c", "b", "a"])


@ca("v1149 số dư: một tài khoản chưa chốt thì tổng vẫn là không biết, phần cộng được trả riêng kèm tên tài khoản thiếu")
def _da_biet():
	dong = [{"loai": "Ngân hàng", "ten": "NH GIẢ 1", "so_du": 700}, {"loai": "Ngân hàng", "ten": "NH GIẢ 2", "so_du": None},
		{"loai": "Ngân hàng", "ten": "Tạm ứng", "so_du": 99, "tam_ung": 1}]
	kq = l.kha_dung_tai_chinh(dong, {})
	la("một thiếu", (kq["so_tien"], kq["da_biet"], kq["chua_chot"]), (None, Decimal(700), ["NH GIẢ 2"]))
	kq = l.kha_dung_tai_chinh(dong[:1], {})
	la("đủ", (kq["so_tien"], kq["da_biet"]), (Decimal(700), Decimal(700)))
	la("không tài khoản nào", l.kha_dung_tai_chinh([], {})["da_biet"], None)


@ca("v1149 số dư trên màn đợt: đợt chờ duyệt đọc số hiện tại, không lấy số 0 lưu lúc soạn; đợt đã chốt mà lưu 0 thì là chưa đọc được")
def _so_du_man():
	cho = SimpleNamespace(trang_thai=dc.TT_CHO_GD, so_du_mb=0)
	with patch.object(l, "so_du_kha_dung", lambda: {"so_tien": None, "da_biet": Decimal(700), "thieu": ["NH GIẢ 2"]}):
		la("đợt chờ", dc._so_du_man(cho), {"so_du": 700.0, "so_du_thieu": ["NH GIẢ 2"]})
		la("đợt đã chốt, lưu 0", dc._so_du_man(SimpleNamespace(trang_thai=dc.TT_DA_CHOT, so_du_mb=0))["so_du"], None)
		la("đợt đã chốt giữ số lúc soạn", dc._so_du_man(SimpleNamespace(trang_thai=dc.TT_DA_CHOT, so_du_mb=5))["so_du"], 5.0)
	with patch.object(l, "so_du_kha_dung", lambda: {"so_tien": Decimal(0), "da_biet": Decimal(0), "thieu": []}):
		la("số dư thật bằng 0 vẫn là 0", dc._so_du_man(cho)["so_du"], 0.0)


@ca("v1149 rà đợt dự chi (Codex #1149): so theo dư nợ HIỆN TẠI trừ phần hồ sơ khác giữ, không theo số lưu lúc soạn")
def _no_hien_tai():
	D = lambda **k: fr._dict(dict({"ho_so_app": "", "han_du_tinh": "2020-01-01", "so_tra": 0, "co_the_tra": 10000000}, **k))  # noqa: E731
	doc = SimpleNamespace(name="DC-GIA", trang_thai=dc.TT_CHO_GD, dong=[
		D(nha_cung_cap="A", ten_ncc="A", hoa_don="PI-A", so_tra=5000000), D(nha_cung_cap="B", ten_ncc="B", hoa_don="PI-B"),
		D(nha_cung_cap="C", ten_ncc="C", hoa_don="PI-C")])
	# A còn 5 triệu (lúc soạn 10), đã trả trước 5; B đã trả hết; C còn 10 mà hồ sơ khác giữ 4.
	pi = [fr._dict(name="PI-A", docstatus=1, outstanding_amount=5000000), fr._dict(name="PI-B", docstatus=1, outstanding_amount=0),
		fr._dict(name="PI-C", docstatus=1, outstanding_amount=10000000)]
	with patch.object(fr, "get_doc", lambda *a, **k: doc), patch.object(fr, "get_all", lambda *a, **k: pi), \
			patch.object(dc, "_ho_so", lambda: SimpleNamespace(VAI_FIN={"F"}, VAI_GD={"G"})), patch.object(dc, "_chan", lambda *a: None), \
			patch.object(dc, "_dang_giu", lambda ds, khoa=False: {"PI-C": Decimal(4000000)}), \
			patch.object(dc, "tra_truoc_chua_noi", lambda ds: {"A": {"tien": 5000000, "phieu": []}}), patch.object(lc, "cai_dat", lambda: CD), \
			patch.object(r.ra, "_lich_su", lambda d: []), patch.object(lc, "_nhap_cua", lambda ds: []), patch.object(r.ra, "_gia_cua", lambda ds: []):
		k = r.dot("DC-GIA")["ket"]
	la("trả trước đã đủ bù nợ hiện tại thì Cần xem", (k["rows"][0]["muc"], "trả hai lần" in k["rows"][0]["ly"][0]["cau"]), (r.XEM, True))
	la("quá hạn: bỏ hoá đơn đã trả hết, trừ phần đang giữ", [(x["ten"], x["tien"]) for x in k["qua_han"]], [("C", 6000000.0)])


@ca("v1149 màn đợt dự chi: bấm thật trong node")
def _man():
	kq = subprocess.run(["node", os.path.join(GOI, "khung", "kiem_thu", "hanh_vi", "ra_du_chi_1149.js")], capture_output=True, text=True, timeout=120)
	dung("node: %s" % (kq.stdout + kq.stderr)[-1500:], kq.returncode == 0)
