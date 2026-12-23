# -*- coding: utf-8 -*-
"""v976 Bấm Ghi nhận ngay trong hồ sơ khi MB trừ gộp cả lô một dòng.

Kế toán báo 23/12/2026: lô đã chuyển, UNC đã đính, giám đốc duyệt sau, nhưng
nút trong từng hồ sơ báo "Chưa thấy giao dịch ngân hàng nào mang mã phiếu này".
Dòng sao kê gộp chỉ mang mã lô, còn đường của hồ sơ chỉ dò mã hồ sơ.

Dữ liệu trong ca là dữ liệu giả.
"""
import json
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

fr = gia_lap()

from vagabond import bo_sao_ke_db as bs  # noqa: E402
from vagabond import doi_chieu_app as dc  # noqa: E402
from vagabond import ho_so_tt as hs  # noqa: E402
from vagabond import lo_chi as lc  # noqa: E402
from vagabond import tu_ghi_nhan_app as tg  # noqa: E402

A, B = "APP-261215-000901", "APP-261216-000902"
MA = "LC-261216-901"
TIEN = {A: 1330000.0, B: 1969920.0}


class _Lo(dict):
	def __init__(self, ma=MA, dong=None, **k):
		super().__init__(**k)
		self.name = ma
		self.dong = [fr._dict(ho_so=t, so_tien=s) for t, s in (dong or TIEN).items()]


def _phan(ho_so, phai, lo=None, gop=None, rieng=None):
	cac = lo or [_Lo()]
	gop = [{"name": "BT-GOP", "tien": sum(TIEN.values())}] if gop is None else gop
	with um.patch.object(fr.db, "sql", lambda *a, **k: [(x.name,) for x in cac], create=True), \
			um.patch.object(fr, "get_doc", lambda dt, ten: next(x for x in cac if x.name == ten)), \
			um.patch.object(hs, "_sepay_theo_ma_app", lambda ds: rieng or {}), \
			um.patch.object(lc, "_dong_gop", lambda ma, ref="": gop):
		return lc.phan_cua_ho_so(ho_so, phai)


@ca("v976 phần của hồ sơ trên dòng gộp: đúng tổng thì ra dòng gộp; lệch tổng, lệch số hồ sơ, hai lô, chưa có dòng gộp thì không đoán")
def _():
	la("đúng tổng lô", _phan(A, TIEN[A]), {"lo": MA, "bt": "BT-GOP", "ngay": None, "cau": ""})
	r = _phan(A, TIEN[A], gop=[{"name": "BT-GOP", "tien": sum(TIEN.values()) + 11000}])
	la("MB trừ kèm phí: không gán", r["bt"], "")
	dung("nói dòng gộp khác tổng", "khác tổng lô" in r["cau"])
	r = _phan(A, TIEN[A] - 50000)
	la("số trên lô khác số còn phải chuyển: không gán", r["bt"], "")
	dung("nói hai số", "1.330.000" in r["cau"] and "1.280.000" in r["cau"])
	la("chưa có dòng gộp", _phan(A, TIEN[A], gop=[]), None)
	r = _phan(A, TIEN[A], lo=[_Lo(), _Lo("LC-261217-902")])
	la("hai lô cùng nhận: không gán", r["bt"], "")
	dung("kể tên cả hai lô", MA in r["cau"] and "LC-261217-902" in r["cau"])


@ca("v976 bảng kết quả MB báo lệnh hỏng thì hồ sơ đó không được gán tiền; lệnh thành công được, ngày chi theo ngày tạo lệnh MB")
def _():
	kq = {"ref": "", "ngay_tao": "2026-12-16", "tong": sum(TIEN.values()), "so_gd": 2, "dong": [
		{"app": A, "tien": TIEN[A], "ok": True, "trang_thai": "Thành công"},
		{"app": B, "tien": TIEN[B], "ok": False, "trang_thai": "Không thành công"}]}
	lo = [_Lo(ket_qua_mb=json.dumps(kq))]
	gop = [{"name": "BT-GOP", "tien": TIEN[A]}]
	la("lệnh thành công", _phan(A, TIEN[A], lo=lo, gop=gop), {"lo": MA, "bt": "BT-GOP", "ngay": "2026-12-16", "cau": ""})
	r = _phan(B, TIEN[B], lo=lo, gop=gop)
	la("lệnh hỏng không gán", r["bt"], "")
	dung("nói MB không báo thành công", "không báo lệnh" in r["cau"])


def _chon(phan, loi_nguon="", con=3299920.0, khoa=False):
	"""Chạy THẬT doi_chieu_app.chon; sao kê không dòng nào mang mã hồ sơ."""
	d = fr._dict(doctype="Vagabond Ho So TT", name=A, vgb_bo_sao_ke=None, ma_giao_dich=None)
	bt = fr._dict(name="BT-GOP", bank_account="MB-GIA", withdrawal=3299920.0, date="2026-12-17",
		description="VAGABOND TT Lo %s 2 GD" % MA, reference_number="")
	goi = []

	def chon(doc, dong, can, chieu, kiem, ghi=False):
		goi.append((dong, can, ghi))
		return fr._dict(name=dong[0]["name"], withdrawal=can, date="2026-12-17", flags=fr._dict())
	with um.patch.object(dc, "_nguon", return_value=("CTY", "112", TIEN[A])), \
			um.patch.object(fr, "get_all", side_effect=lambda dt, **k: ["MB-GIA"] if dt == "Bank Account" else [bt]), \
			um.patch.object(fr, "get_doc", return_value=bt), um.patch.object(dc, "_kiem", return_value=loi_nguon), \
			um.patch.object(dc, "_theo_mau", return_value=[]), um.patch.object(bs, "con_lai", return_value=con), \
			um.patch.object(lc, "phan_cua_ho_so", return_value=phan), um.patch.object(bs, "chon", side_effect=chon):
		return dc.chon(d, khoa=khoa), goi


@ca("v976 Dò SePay và Ghi nhận trong hồ sơ: dòng gộp mang mã lô được nhận, chỉ lấy ĐÚNG phần của hồ sơ")
def _():
	co = {"lo": MA, "bt": "BT-GOP", "ngay": "2026-12-16", "cau": ""}
	g, goi = _chon(co, khoa=True)
	la("giữ đúng phần của hồ sơ, dưới khoá", goi, [([{"name": "BT-GOP", "phan_bo": TIEN[A]}], TIEN[A], True)])
	la("mang mã lô và ngày chi theo lệnh MB", (g.flags["theo_lo"], g.date, g.flags["theo_mau"]), (MA, "2026-12-16", False))
	la("chưa có bảng MB: ngày dòng sao kê", _chon(dict(co, ngay=None))[0].date, "2026-12-17")
	la("lô lệch: không chọn", _chon({"lo": MA, "bt": "", "ngay": None, "cau": "lệch"}), (None, []))
	la("không thuộc lô: như cũ", _chon(None), (None, []))
	la("dòng gộp sai tài khoản chi: không chọn, không ném lỗi", _chon(co, loi_nguon="sai nguồn"), (None, []))
	la("dòng gộp không còn đủ phần: không chọn", _chon(co, con=TIEN[A] - 1), (None, []))


@ca("v976 giám đốc duyệt sau khi lô đã chuyển: máy KHÔNG tự ghi sổ, chỉ kế toán đúng nút")
def _():
	def ly(**k):
		return tg.ly_do_chua_tu_ghi(**dict(dict(da_duyet=True, phai_chuyen=TIEN[A], tam_ung=0, co_can_ung=False, so_unc=1,
			co_gd=True, theo_mau=False, so_dong=1, tien_gd=TIEN[A], tien_con_lai=TIEN[A]), **k))
	la("dòng riêng đúng số: vẫn tự ghi như v727", ly(), "")
	dung("dòng gộp của lô: không tự ghi, kể tên lô", MA in ly(theo_lo=MA))
	dung("lô chỉ một hồ sơ, tiền trùng nhau: vẫn không tự ghi", ly(theo_lo=MA) != "")
	dung("thiếu UNC báo thiếu UNC trước", "uỷ nhiệm chi" in ly(theo_lo=MA, so_unc=0))


@ca("v976 hồ sơ cuối của lô ghi nhận xong thì lô thành Đã ghi nhận đủ; còn hồ sơ thì giữ nguyên; lô đã huỷ không đổi")
def _():
	def chay(tt, con):
		lo = fr._dict(name=MA, trang_thai=tt, dong=[fr._dict(ho_so=A), fr._dict(ho_so=B)])
		luu = []
		with um.patch.object(lc, "_mo", lambda ma: lo), um.patch.object(lc, "_luu", luu.append), \
				um.patch.object(fr, "get_all", lambda *a, **k: con), um.patch.object(fr.db, "commit", lambda: None, create=True):
			lc.dong_lo_xong(MA)
		return lo.trang_thai, len(luu)
	la("đủ hết", chay(lc.TT_DA_XUAT, []), (lc.TT_XONG, 1))
	la("còn một hồ sơ", chay(lc.TT_DA_XUAT, [B]), (lc.TT_DA_XUAT, 0))
	la("lô đã huỷ", chay(lc.TT_HUY, []), (lc.TT_HUY, 0))
