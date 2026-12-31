# -*- coding: utf-8 -*-
"""v1303 Lô chi MB nhận phiếu hoàn tiền khách.

Kế toán 31/12/2026 hỏi phiếu hoàn tiền có chuyển qua lô được không, anh Việt: "Lô cũng được".
Ca chốt: nội dung mang mã phiếu để hai phiếu cùng hoá đơn không lẫn; luật kiểm riêng của phiếu
hoàn; dòng tiền ra của phiếu này không tính cho phiếu khác; ghi nhận đủ điều kiện mới ghi, không
ghi lần hai. Dữ liệu trong ca là dữ liệu giả.
"""
import os
import subprocess
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

fr = gia_lap()

import vagabond  # noqa: E402
from vagabond import bo_sao_ke_luong as bl  # noqa: E402
from vagabond import hoan_tien as ht  # noqa: E402
from vagabond import lo_chi as lc  # noqa: E402
from vagabond import lo_chi_hoan_tien as lh  # noqa: E402
from vagabond.khung.kiem_thu.thu_lo_chi_816 import CD, _x  # noqa: E402

GOI = os.path.dirname(os.path.abspath(vagabond.__file__))
A, B, HD = "HT-990101-000001", "HT-990101-000002", "HDB-99-01-00077"
ND = "THE VAGABOND HOAN TIEN " + HD


@ca("v1303 mã phiếu hoàn: đọc được dù ngân hàng bỏ gạch; mã kiểu cũ, chuỗi số dài hơn, chữ dính trước thì không nhận")
def _ma():
	la("đủ kiểu gạch", [lc.ma_hoan(x) for x in ("X " + A, "x ht990101000001 y", "HT 990101 000001")], [{A}] * 3)
	la("không nhận", [lc.ma_hoan(x) for x in ("HT-2099-00001", "HT9901010000012", "KHT990101000001", "", None)], [set()] * 5)
	la("đúng dạng để vào lô", [lh.la_ma(x) for x in (A, "HT-2099-00001", "APP-990101-000001", None)], [True, False, False, False])
	la("bảng kết quả MB: mã HT đọc được, có mã APP thì theo APP", (lc._ma_app_mb(ND + " " + A), lc._ma_app_mb("VAGABOND APP 990101 000009 HT990101000001")), (A, "APP-990101-000009"))


@ca("v1303 nội dung chuyển khoản: giữ cú pháp cũ, thêm mã phiếu ở cuối, không thêm hai lần")
def _noi_dung():
	nd = lh.noi_dung(ND, A)
	la("thêm mã", nd, ND + " " + A)
	la("không thêm lần hai", lh.noi_dung(nd, A), nd)
	la("nội dung trống", lh.noi_dung("", A), A)


@ca("v1303 dòng tiền ra của phiếu: đúng mã phiếu thắng; mã hoá đơn trần chỉ nhận khi dòng không mang mã phiếu khác")
def _dong():
	d = lambda t, chu: {"name": t, "description": chu, "reference_number": ""}  # noqa: E731
	ten = lambda ma, ds: [g["name"] for g in lh.dong_cua_phieu(ma, HD, ds)]  # noqa: E731
	ds = [d("G1", ND + " " + A), d("G2", ND + " " + B), d("G3", ND), d("G4", "TIEN KHAC")]
	la("hai phiếu cùng hoá đơn không lẫn", (ten(A, ds), ten(B, ds)), (["G1"], ["G2"]))
	la("chuyển lẻ theo cú pháp cũ", ten(A, ds[1:]), ["G3"])
	la("không có mã hoá đơn thì không đoán", lh.dong_cua_phieu(A, "", ds[1:]), [])


@ca("v1303 kiểm dòng: phiếu hoàn sạch là Đạt, không đòi danh mục tài khoản; thiếu tài khoản, đã từ chối, đã chuyển lẻ, đang lô khác thì Bị chặn")
def _kiem():
	kq = lambda **k: lc.kiem_dong(_x(**dict({"loai": lc.LOAI_HOAN_TIEN, "trang_thai": lc.HS_DA_DUYET, "hoa_don": [], "ds_tk_ncc": [], "co_email": False}, **k)), CD)  # noqa: E731
	la("sạch: %s" % kq(), kq()["ket_qua"], lc.DAT)
	for ten, k in (("thiếu tài khoản", {"stk": ""}), ("ngân hàng MB không nhận", {"ngan_hang_chuan": ""}), ("đã từ chối", {"trang_thai": "Huy"}),
			("đã chuyển lẻ", {"da_chi": 2500000, "so_gd_chi": 1}), ("đang lô khác", {"lo_khac": "LC-GIA-9"}), ("đã hoàn thành", {"trang_thai": lc.HS_DA_TRA})):
		la(ten, kq(**k)["ket_qua"], lc.CHAN)
	dung("nói đúng việc phải làm khi đã từ chối", any("đã bị từ chối. Bỏ khỏi lô" in str(c) for c in kq(trang_thai="Huy")["ly_do"]))
	la("trùng tài khoản nhà cung cấp", kq(ncc_khac=["NCC-GIA"])["ket_qua"], lc.XEM)
	la("máy soát báo Cần xem", kq(ly_them=[(lc.XEM, "Hoàn trùng")])["ket_qua"], lc.XEM)
	la("chip riêng", (lc.NHOM_LOAI[lc.LOAI_HOAN_TIEN], lc.LOAI_HOAN_TIEN in lc.LOAI_CHUYEN_LO), ("ht", True))


@ca("v1303 đọc máy soát phiếu: Cần xem thành lý do, Nhắc thành lời nhắc, Đạt thì im; trạng thái phiếu đổi đúng")
def _soat():
	kq = {"dong": [{"ten": "Loại phiếu", "muc": "Can xem", "cau": "chọn nhầm nút"}, {"ten": "Chat", "muc": "Nhac", "cau": "chưa có"}, {"ten": "Tiền", "muc": "Dat", "cau": "đủ"}]}
	la("đọc", lh.doc_soat(kq), ([(lc.XEM, "Loại phiếu: chọn nhầm nút")], ["Chat: chưa có"]))
	la("không có gì", lh.doc_soat(None), ([], []))
	la("trạng thái", [lh.trang_thai(x) for x in ("Cho chi", "Da chi", "Da doi soat", "Hoan thanh", "Da huy")],
		[lc.HS_DA_DUYET] * 3 + [lc.HS_DA_TRA, "Huy"])
	def hong(ten):
		raise ValueError("gia")
	from vagabond import soat_hoan_tien as s
	with um.patch.object(s, "_cho_chi", hong), um.patch.object(fr, "log_error", lambda *a, **k: None):
		la("soát hỏng thì Cần xem, không im lặng cho qua", [m for m, _c in lh.soat(A)[0]], [lc.XEM])


@ca("v1303 chỉ phiếu còn Chờ chi, tiền chưa ra mới vào lô")
def _vao():
	def chay(tt, ds):
		with um.patch.object(fr.db, "get_value", lambda *a, **k: fr._dict(trang_thai=tt, da_doi_soat=ds)):
			try:
				lh.chan_vao_lo(A)
				return True
			except Exception:
				return False
	la("vào", [chay(*x) for x in (("Cho chi", 0), ("Cho chi", 1), ("Da doi soat", 1), ("Hoan thanh", 1), ("Da huy", 0))], [True, False, False, False, False])


@ca("v1303 ghi nhận: đủ UNC, đúng số, đúng một dòng tiền mới khớp và hoàn thành; dòng gộp giữ đúng phần của phiếu; dừng giữa chừng thì làm tiếp, không khớp lần hai")
def _ghi():
	goi = []
	def chay(tt="Cho chi", ds=0, pc="PC-GIA", so=90000, unc=1, gop="BT-GOP", rieng=None, loi="", ket=False):
		goi.clear()
		d = fr._dict(name=A, trang_thai=tt, da_doi_soat=ds, so_tien=90000.0, phieu_chi=pc, loi_sinh_ct="chưa sinh được")
		with um.patch.object(fr, "get_doc", lambda *a, **k: d), um.patch.object(lh, "unc_tho", lambda t: [1] * unc), \
				um.patch.object(lh, "sepay", lambda t: {A: rieng} if rieng else {}), \
				um.patch.object(bl, "khop", lambda loai, ma, dong: goi.append((loai, ma, dong[0]["name"], dong[0]["phan_bo"])) or {"loi": loi}), \
				um.patch.object(ht, "ket_chung_tu", lambda d: ket), um.patch.object(ht, "_sinh_va_ghi_loi", lambda t: goi.append("sinh")), \
				um.patch.object(ht, "hoan_thanh", lambda t: goi.append("xong")):
			return lh.ghi_nhan(A, so, gop), list(goi)
	la("dòng gộp", chay(), ("", [("hoan_tien", A, "BT-GOP", 90000.0), "xong"]))
	la("dòng riêng", chay(gop="", rieng={"so_gd": 1, "chi": 90000, "ma_gd": "BT-R"}), ("", [("hoan_tien", A, "BT-R", 90000.0), "xong"]))
	la("đã hoàn thành: không làm gì", chay(tt="Hoan thanh", ds=1), ("", []))
	la("khớp rồi mới dừng: chỉ hoàn thành", chay(ds=1), ("", ["xong"]))
	la("khớp rồi mà kẹt chứng từ: sinh lại rồi hoàn thành", chay(ds=1, ket=True), ("", ["sinh", "xong"]))
	for ten, k in (("đã từ chối", {"tt": "Da huy"}), ("thiếu UNC", {"unc": 0}), ("lệch số", {"so": 80000}), ("chưa thấy tiền", {"gop": ""}),
			("hai dòng tiền ra", {"gop": "", "rieng": {"so_gd": 2, "chi": 90000, "ma_gd": "X"}}), ("dòng riêng lệch tiền", {"gop": "", "rieng": {"so_gd": 1, "chi": 80000, "ma_gd": "X"}})):
		ly, g = chay(**k)
		dung("%s: có lý do, không khớp, không ghi, nhận %r %r" % (ten, ly, g), bool(ly) and not g)
	for ten, k in (("khớp lỗi", {"loi": "giả"}), ("chưa có phiếu chi", {"pc": ""})):
		ly, g = chay(**k)
		dung("%s: không hoàn thành" % ten, bool(ly) and "xong" not in g)


@ca("v1303 tự khớp sao kê: dòng của lô mang mã phiếu khác thì không khớp vào phiếu này dù cùng hoá đơn; UNC của lô không hiện là ảnh bằng chứng")
def _tu_khop():
	la("bỏ UNC", [f["name"] for f in ht._bo_unc([{"name": "ANH"}, {"name": "UNC", ht.ths.O_LOAI: "uy-nhiem-chi"}])], ["ANH"])
	from vagabond import bo_sao_ke as bk
	from vagabond import doi_soat_sepay as dss

	thay = []
	b = {"doctype": lh.DT, "ma_do": lambda d: HD, "so_tien": lambda d: 90000, "chieu": "ra"}
	g = lambda dt, t: fr._dict(name=t, description="", reference_number="", withdrawal=90000, deposit=0, bank_account="MB-GIA")  # noqa: E731
	def chay(*dong):
		thay.clear()
		with um.patch.object(dss, "_ban", lambda loai: b), um.patch.object(fr, "get_doc", g), um.patch.object(bl, "kiem", lambda *a: ""), \
				um.patch.object(bl.bs, "con_lai", lambda *a: 90000), \
				um.patch.object(bk, "de_xuat_bo", lambda rows, *a: thay.extend(r["name"] for r in rows) or {"ket_qua": "du", "dong": []}), \
				um.patch.object(bl, "_khop", lambda *a: {"ok": 1}):
			kq = bl.tu_dong_mot("hoan_tien", A, [{"name": t, "description": c} for t, c in dong])
		return kq, list(thay)
	la("chỉ lấy dòng của mình", chay(("G1", ND + " " + A), ("G2", ND + " " + B)), ({"ok": 1}, ["G1"]))
	la("chỉ có dòng của phiếu khác thì không khớp", chay(("G2", ND + " " + B)), (None, []))
	la("dòng cú pháp cũ vẫn khớp", chay(("G3", ND)), ({"ok": 1}, ["G3"]))


@ca("v1303 SePay báo thẳng một dòng: hai phiếu cùng hoá đơn thì chọn theo mã phiếu trong nội dung, không lấy phiếu đứng trước")
def _webhook():
	import sys
	import types

	from vagabond import doi_soat_sepay as dss

	# ban_hang nạp requests ở đầu tệp, tầng khung không được kéo theo: thay bằng cửa giả.
	ban_hang = types.SimpleNamespace(_kiem_quyen_ban=lambda *a, **k: None)

	def chay(chu):
		goi = []
		gd = fr._dict(name="BT", bank_account="MB-GIA", description=chu, reference_number="", withdrawal=90000, docstatus=1)
		cho = [fr._dict(name=t, hoa_don=HD, so_tien=90000, trang_thai="Cho chi", loai_hoan="") for t in (A, B)]
		with um.patch.dict(sys.modules, {"vagabond.ban_hang": ban_hang}), um.patch.object(fr.db, "get_value", lambda *a, **k: gd), \
				um.patch.object(fr, "get_all", lambda *a, **k: list(cho)), um.patch.object(dss, "ly_do_tai_khoan_sepay", lambda ba: ""), \
				um.patch.object(dss, "dong_sao_ke", lambda *a: []), um.patch.object(bl, "tu_dong_mot", lambda loai, ma, ds: goi.append(ma) or {"ok": 1}):
			kq = ht.sepay_tien_ra("", 0, "BT")
		return kq["khop"], goi
	la("theo mã phiếu", chay(ND + " " + B), (1, [B]))
	la("cú pháp cũ như trước", chay(ND), (1, [A]))
	la("mã phiếu không còn chờ thì không khớp nhầm", chay(ND + " HT-990101-000009"), (0, []))


@ca("v1303 màn thật: chip Hoàn tiền, mở đúng phiếu hoàn, dòng nhắc không chuyển lẻ (hanh_vi/lo_chi_hoan_tien_1303.js)")
def _man():
	r = subprocess.run(["node", os.path.join(GOI, "khung", "kiem_thu", "hanh_vi", "lo_chi_hoan_tien_1303.js")], capture_output=True, text=True, timeout=120)
	dung("bộ hành vi chạy đạt:\n" + (r.stdout + r.stderr)[-1500:], r.returncode == 0)
	dung("đủ 4 ca", "4 ca dat, 0 ca hong" in r.stdout)
