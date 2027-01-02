# -*- coding: utf-8 -*-
"""v1255: đơn sỉ dưới 3 triệu thu phí giao theo quãng đường, từ 3 triệu miễn phí.

Anh Việt 30/12/2026: "phải thu thêm tiền ship cho đơn hàng sỉ mà tổng giá trị dưới 3 triệu". Ca chốt:
  1. mốc đúng 3 triệu là miễn phí; ô cài đặt trống là 3 triệu, số 0 là mọi đơn miễn phí;
  2. chỉ thu số quán đã thấy; hãng không báo được thì vẫn nhận đơn;
  3. dòng phí không lẫn vào bánh; đơn trước luật này giữ nguyên;
  4. hỏi hãng trước khoá, đơn đủ mức hay đã gửi thì không hỏi.
Tổng phiếu đặt, thuế, hoá đơn, sổ cái đối chiếu ở kiem_that/thu_si_phi_giao_1255.py. Dữ liệu giả hết.
"""

import json
import sys
import types
from unittest import mock

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()
_fr = sys.modules["frappe"]
if "frappe.rate_limiter" not in sys.modules:
	sys.modules["frappe.rate_limiter"] = types.ModuleType("frappe.rate_limiter")
	sys.modules["frappe.rate_limiter"].rate_limit = lambda **k: (lambda f: f)

from vagabond import banh_si as bs, si_phi_giao as sp, si_van_don as sv  # noqa: E402

BAO = {"ok": 1, "total_fee": 45000, "km_thang": 9}
BANG = {"M1": {"ten": "Bánh thử", "gia": 30000, "muc": [[1, 30000]]}}
KH = _fr._dict(name="KH-GIA", customer_name="Quán thử", vgb_si_cuoi_ky=1)


@ca("v1255 mức miễn phí: ô chưa điền là 3.000.000, số 0 giữ là 0, chữ lạ và số âm về mặc định")
def _o():
	la("đọc ô", [sp.nguong_tu_o(v) for v in (None, "", "0", 0, "0.0", "2500000.0", "abc", -5)],
		[3000000, 3000000, 0, 0, 0, 2500000, 3000000, 3000000])


@ca("v1255 mốc 3 triệu: 2.999.999 thu phí, đúng 3.000.000 miễn phí dù xa hơn 7 km; hãng không báo được thì chưa rõ, không coi là 0")
def _moc():
	xa = dict(BAO, ngoai_km_mien_phi=True)
	la("dưới mức", sp.quyet(2999999, 3000000, xa), {"trang_thai": "chinh_xac", "phi": 45000, "nguong": 3000000})
	la("đúng mức", sp.quyet(3000000, 3000000, xa), {"trang_thai": "mien_phi", "phi": 0, "nguong": 3000000})
	la("hãng hỏng", [sp.quyet(100000, 3000000, b)["trang_thai"] for b in (None, {"ok": 0}, {"ok": 1, "total_fee": 0})], ["chua_ro"] * 3)
	la("mức 0: mọi đơn miễn phí", sp.quyet(1, 0, BAO)["trang_thai"], "mien_phi")


@ca("v1255 chỉ thu số quán đã thấy: khác số, trang cũ không gửi số, số giả đều phải xem lại; miễn phí hoặc cùng chưa rõ thì qua")
def _thay():
	cp, mp, cr = ({"trang_thai": t, "phi": p} for t, p in (("chinh_xac", 45000), ("mien_phi", 0), ("chua_ro", None)))
	la("có phí", [sp.quan_da_thay(r, cp) for r in ({"phi_giao": 45000}, {"phi_giao": 40000}, {"phi_giao": None}, {}, {"phi_giao": True}, {"phi_giao": "x"})],
		[True, False, False, False, False, False])
	la("miễn phí luôn qua", [sp.quan_da_thay(r, mp) for r in ({}, {"phi_giao": 45000})], [True, True])
	la("chưa rõ", [sp.quan_da_thay(r, cr) for r in ({}, {"phi_giao": None}, {"phi_giao": 45000})], [True, True, False])


@ca("v1255 dòng phí tách khỏi bánh; tình trạng phí: đơn trước luật rỗng, Sales cho 0 đồng là miễn phí")
def _tach():
	dong = [{"ma": "M1", "tien": 60000.0, "sl": 2}, {"ma": "DVBH00001", "tien": 45000.0, "sl": 1}]
	la("tách", sp.tach_dong(dong), ([dong[0]], 45000.0))
	la("đơn cũ", sp.tach_dong(dong[:1]), (dong[:1], 0))
	la("tình trạng", [sp.trang_thai_phi(l, p) for l, p in ((None, 0), ({"trang_thai": "chua_ro"}, 0), ({"trang_thai": "mien_phi"}, 0),
		({"trang_thai": "sales", "phi": 0}, 0), ({"trang_thai": "chinh_xac"}, 45000))], ["", "chua_ro", "mien_phi", "mien_phi", "co_phi"])


@ca("v1255 Sales gõ phí: 45.000, 45000, 0 nhận; trống, âm, chữ, quá 5 triệu từ chối")
def _go():
	la("nhận", [sp.chuan_phi(v) for v in ("45.000", 45000, 45000.0, "0", 0)], [45000, 45000, 45000, 0, 0])
	for v in (None, "", "-1", -1, "abc", 5000001):
		try:
			sp.chuan_phi(v)
			dung("phải từ chối %r" % (v,), False)
		except ValueError:
			pass


@ca("v1255 thẻ Tạo đơn nhắc đúng chiều: dưới mức mà chưa thu, đủ mức mà còn thu; đơn lẻ và tự lấy không nhắc")
def _nhac():
	la("đúng luật thì im", [sp.cau_nhac(2000000, 45000, 0, 3000000), sp.cau_nhac(3000000, 0, 1, 3000000), sp.cau_nhac(3000000, 0, 0, 3000000)], ["", "", ""])
	dung("chưa có phí", "Bấm Tra phí." in sp.cau_nhac(2999999, 0, 0, 3000000))
	dung("đang bật miễn phí", "tắt Miễn phí" in sp.cau_nhac(2000000, 0, 1, 3000000))
	dung("đủ mức còn thu", "được miễn phí giao" in sp.cau_nhac(3000000, 45000, 0, 3000000))
	with mock.patch.object(sp, "nguong", lambda: 3000000):
		mon = [{"ma": "M1", "gia": 30000, "sl": 10, "gia_si": 1}]
		dung("đơn sỉ giao tận nơi", sp.nhac_the({"mon": mon}) != "")
		la("tự lấy, khách lẻ", [sp.nhac_the({"mon": mon, "tai_quay": 1}), sp.nhac_the({"mon": [dict(mon[0], gia_si=0)]})], ["", ""])


def _dat(raw, bao, da_co=False):
	"""Chạy thật banh_si.dat, chỉ giả lớp chạm cơ sở dữ liệu. Trả (kết quả, đơn đã lập, vết)."""
	vet, lap = [], []

	class _DB:
		def sql(self, q, *a, **k):
			vet.append("khoa")

		def exists(self, *a, **k):
			return da_co

		def commit(self):
			pass

	def _lap(kh, don, lan):
		lap.append(don)
		return _fr._dict(name="SO-1", vgb_si_ma="BSI26120001", vgb_si_tt="Công nợ")

	def _hoi(khach, giao, ngay):
		vet.append(("hoi", giao.get("dia_chi"), ngay))
		return bao

	with mock.patch.object(_fr, "db", _DB(), create=True), mock.patch.multiple(bs, _khach_phien=lambda: (KH, ""), gia_cua_khach=lambda *a: BANG,
			_hom_nay=lambda: "2026-12-30", _da_gui=lambda *a, **k: {"ok": 1, "cu": 1} if da_co else None, _lap_don=_lap,
			_bao_don_moi=lambda *a: None, _ket_qua=lambda *a, **k: {"ok": 1, "ma": "BSI26120001"}), \
			mock.patch.multiple(sp, nguong=lambda: 3000000, bao=_hoi), \
			mock.patch.multiple(sv, nho_dia_chi=lambda k, g: g, giao_cua_don=lambda k, d: (d.get("giao") or {"dia_chi": "Địa chỉ trong sổ"})):
		kq = bs.dat(json.dumps(raw), "123e4567-e89b-42d3-a456-426614174000")
	return kq, lap, vet


def _raw(sl, **them):
	return dict({"ngay": "2027-01-05", "giao": {"dia_chi": "12 Đường Thử, Phường Mẫu"}, "dong": [{"ma": "M1", "sl": sl}]}, **them)


@ca("v1255 gửi đơn dưới mức: hỏi hãng TRƯỚC khoá, đúng số đã thấy thì lập đơn kèm phí; khác số thì chưa lập đơn, trả số mới")
def _dat_duoi():
	kq, lap, vet = _dat(_raw(10, phi_giao=45000), BAO)
	la("thứ tự", vet, [("hoi", "12 Đường Thử, Phường Mẫu", "2027-01-05"), "khoa"])
	la("đơn", (kq["ok"], lap[0]["tong"], lap[0]["phi_giao"]), (1, 300000, {"trang_thai": "chinh_xac", "phi": 45000, "nguong": 3000000}))
	bam = lap[0]["bam"]
	kq, lap, _v = _dat(_raw(10, phi_giao=30000), BAO)
	la("số cũ", (kq, lap), ({"ok": 0, "ly_do": "phi_doi", "phi": 45000, "nguong": 3000000}, []))
	_k, lap, _v = _dat(_raw(10, phi_giao=None), {"ok": 0})
	la("hãng hỏng vẫn nhận đơn", lap[0]["phi_giao"]["trang_thai"], "chua_ro")
	la("số phí không đổi mã băm của đơn", lap[0]["bam"], bam)


@ca("v1255 đủ 3 triệu, đơn sai hoặc đã gửi: không hỏi hãng; trang cũ không gửi số phí thì mời tải lại, đủ mức vẫn đặt được")
def _dat_du():
	_k, lap, vet = _dat(_raw(100), BAO)
	la("đủ mức", (vet, lap[0]["phi_giao"]["trang_thai"], lap[0]["tong"]), (["khoa"], "mien_phi", 3000000))
	kq, lap, vet = _dat(_raw(10, phi_giao=45000), BAO, da_co=True)
	la("gửi lại", (kq, lap, vet), ({"ok": 1, "cu": 1}, [], ["khoa"]))
	try:
		_dat(_raw(10), BAO)
		dung("trang cũ phải bị mời tải lại", False)
	except Exception as e:
		dung("câu mời tải lại", "tải lại trang" in str(e))


@ca("v1255 Bếp không thấy tiền phí; tin Zalo đơn mới nhắc điền phí, không ghi số tiền")
def _kin():
	t = bs._an_tien({"tong": 1, "tien_hang": 1, "phi_giao": 45000.0, "phi_tt": "co_phi", "chua_vat": 1, "vat": 1, "con_lai": 1, "phieu": [], "dong": []})
	la("giấu", [t[k] for k in ("tong", "tien_hang", "phi_giao", "phi_tt")], [None] * 4)
	don = {"ma": "BSI1", "khach": "Quán", "ngay": "2027-01-05", "dong": [], "phi_giao": {"trang_thai": "chua_ro", "phi": None}}
	dung("nhắc Sales", "Điền phí giao" in bs.tin_don(don, "moi_no"))
	dung("tin Bếp không nhắc", "phí" not in bs.tin_don(don, "bep"))
	dung("có phí thì tin không ghi số", "45" not in bs.tin_don(dict(don, phi_giao={"trang_thai": "chinh_xac", "phi": 45000}), "moi_no"))


@ca("v1255 màn Đơn hàng Madeleine: chỉ đơn chưa giao, chưa có phí mới mang cờ nhắc điền phí")
def _co():
	from vagabond import so_don

	def d(ma, tt, phi):
		return {"name": "SO-" + ma, "ma": ma, "ngay_hen": "2026-12-31", "khach": "Quán Giả", "trang_thai": tt, "lich": "da_chot", "lich_nhan": "",
			"nhan": "", "tra_truoc": 0, "tong": 81000, "phi_tt": phi, "dong": [{"ma": "M1", "ten": "Bánh", "sl": 1}]}
	ds = [d("A", "cho_giao", "chua_ro"), d("B", "cho_tt", "chua_ro"), d("C", "cho_giao", "co_phi"), d("D", "da_giao", "chua_ro"), d("E", "cho_giao", "")]
	with mock.patch.object(bs, "ds_don", lambda: {"rows": ds}), mock.patch.object(sv, "chua_toi", lambda m: set()):
		r = {x["ma"]: x["cho_phi"] for x in so_don._doc_si("2026-12-23", "2027-01-30")}
	la("cờ", r, {"A": 1, "B": 1, "C": 0, "D": 0, "E": 0})
