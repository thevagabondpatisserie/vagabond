# -*- coding: utf-8 -*-
"""v1020 Lô chi MB nhận phiếu trả trước nhà cung cấp; một khoản không chi hai lần.

Kế toán 24/12/2026: khoản trả trước (phiếu chi gắn đơn mua) không vào được lô,
phải chuyển lẻ. Ca chốt: luật kiểm riêng của khoản trả trước, so trùng chéo với
hồ sơ, bằng chứng tiền ra (mã riêng trước, dòng gộp của lô sau), màn thật.
Dữ liệu trong ca là dữ liệu giả.
"""
import os
import subprocess
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

fr = gia_lap()

import vagabond  # noqa: E402
from vagabond import duyet_chi as dc  # noqa: E402
from vagabond import ho_so_tt as hs  # noqa: E402
from vagabond import lo_chi as lc  # noqa: E402
from vagabond import lo_chi_tra_truoc as tt  # noqa: E402
from vagabond.khung.kiem_thu.thu_lo_chi_816 import CD, _x  # noqa: E402

GOI = os.path.dirname(os.path.abspath(vagabond.__file__))
PO = "DMH-GIA-0001"


def _don(**doi):
	return dict({"ten": PO, "docstatus": 1, "status": "To Receive and Bill", "tong": 10000000, "da_tra_truoc": 0,
		"da_lap_hd": 0, "tien_te": "VND", "phieu_khac": []}, **doi)


def _muc(ds, tien=3000000):
	return [m for m, _c in tt.kiem_don_mua(ds, tien)[0]]


@ca("v1020 trả trước: đơn mua đã đóng, huỷ, nháp hay trả vượt giá trị đơn thì Bị chặn; có hoá đơn, còn phiếu khác, ngoại tệ là Cần xem")
def _don_mua():
	la("đơn sạch", _muc([_don()]), [])
	la("không có đơn", _muc([]), [lc.CHAN])
	for d in ({"status": "Closed"}, {"docstatus": 2}, {"docstatus": 0}, {"docstatus": None}):
		la("đơn hỏng %s" % d, _muc([_don(**d)]), [lc.CHAN])
	la("vừa đủ giá trị đơn", _muc([_don(da_tra_truoc=7000000)]), [])
	la("vượt giá trị đơn", _muc([_don(da_tra_truoc=7000100)]), [lc.CHAN])
	la("đã có hoá đơn", _muc([_don(da_lap_hd=30)]), [lc.XEM])
	la("còn phiếu trả trước khác chưa ghi sổ", _muc([_don(phieu_khac=[("APP-GIA-2", 3000000)])]), [lc.XEM])
	la("ngoại tệ không so tổng", _muc([_don(tien_te="USD", tong=100)]), [lc.XEM])
	dung("nhắc hoá đơn về sau", any(PO in c and "hoá đơn về sau" in c for c in tt.kiem_don_mua([_don()], 1)[1]))


@ca("v1020 trả trước: tài khoản trên phiếu khác tài khoản đang dùng là Cần xem; trạng thái theo ghi sổ trước, chữ workflow sau")
def _tk_va_trang_thai():
	la("cùng số", tt.kiem_tk_phieu("0001112223", "0001112223"), [])
	la("thiếu một bên thì luật tài khoản chung lo", tt.kiem_tk_phieu("", "0001112223"), [])
	kq = tt.kiem_tk_phieu("0001112223", "0009998887")
	la("đổi số", [m for m, _c in kq], [lc.XEM])
	dung("chỉ lộ bốn số cuối", "0001112223" not in kq[0][1] and "2223" in kq[0][1] and "8887" in kq[0][1])
	la("chờ giám đốc", tt.trang_thai(0, dc.TT_CHO_GD), lc.HS_CHO_GD)
	la("đã duyệt chi", tt.trang_thai(0, dc.TT_DA_DUYET_CHI), lc.HS_DA_DUYET)
	la("đã ghi sổ dù ô bước cũ", tt.trang_thai(1, dc.TT_CHO_GD), lc.HS_DA_TRA)
	la("đã huỷ", (tt.trang_thai(2, dc.TT_DA_DUYET_CHI), tt.trang_thai(0, dc.TT_DA_DUYET_CHI, 1)), ("Huy", "Huy"))
	dung("chưa ghi sổ mà bước ghi đã ghi sổ thì không coi là đã trả", tt.trang_thai(0, dc.TT_DA_GHI_SO) != lc.HS_DA_TRA)


@ca("v1020 trả trước: kiểm dòng dùng chung luật lô chi, cộng luật riêng; không nhắc email, nhắc Chia sẻ UNC")
def _kiem_dong():
	kq = lambda **k: lc.kiem_dong(_x(**dict({"loai": lc.LOAI_TRA_TRUOC, "hoa_don": [], "co_email": False}, **k)), CD)
	la("sạch là Đạt", kq()["ket_qua"], lc.DAT)
	la("luật riêng kéo xuống Cần xem", kq(ly_them=[(lc.XEM, "gia")])["ket_qua"], lc.XEM)
	la("luật riêng chặn cả lúc duyệt", kq(ly_them=[(lc.CHAN, "gia")])["ket_qua_duyet"], lc.CHAN)
	la("sao kê đã có tiền ra (chuyển lẻ) thì chặn", kq(da_chi=2500000, so_gd_chi=1)["ket_qua"], lc.CHAN)
	la("đang nằm lô khác thì chặn", kq(lo_khac="LC-GIA-9")["ket_qua"], lc.CHAN)
	la("trùng khoản khác là Cần xem", kq(trung=["APP-GIA-9"])["ket_qua"], lc.XEM)
	nhac = " ".join(kq()["nhac"])
	dung("nhắc chia sẻ UNC", "Chia sẻ UNC" in nhac)
	dung("có nhóm chip riêng, không lẫn vào loại hồ sơ", lc.NHOM_LOAI[lc.LOAI_TRA_TRUOC] == "tt" and lc.LOAI_TRA_TRUOC not in lc.LOAI_VAO_LO)
	nd = hs._noi_dung_ck(fr._dict(name="APP-GIA-1", loai=lc.LOAI_TRA_TRUOC, dong=[], ten_nhan="Công ty Giả"))
	dung("nội dung: mã phiếu đứng đầu, ghi TRA TRUOC, nhận %s" % nd, nd.startswith("VAGABOND APP") and "TRA TRUOC" in nd)


@ca("v1020 lô chi: so trùng chéo hai chiều giữa hồ sơ thanh toán và phiếu trả trước")
def _trung():
	with um.patch.object(fr, "get_all", lambda *a, **k: [fr._dict(name="APP-GIA-HS", con_lai=9000000, tong_tien=9000000)]), \
			um.patch.object(tt, "trung", lambda ncc, tru, so: ["APP-GIA-PC"] if (ncc, tru, so) == ("NCC-GIA", "APP-GIA-1", 9000000) else []):
		ra = lc._trung(fr._dict(name="APP-GIA-1", nha_cung_cap="NCC-GIA"), 9000000)
	la("thấy cả hai loại", ra, ["APP-GIA-HS", "APP-GIA-PC"])


def _tien(rieng=None, phan=None, ly=""):
	pe = fr._dict(name="APP-GIA-1", paid_amount=9000000.0, paid_from="112-GIA")
	with um.patch.object(hs, "_sepay_theo_ma_app", lambda ds: {"APP-GIA-1": rieng} if rieng else {}), \
			um.patch.object(lc, "phan_cua_ho_so", lambda t, so: phan), um.patch.object(dc, "_ly_do_dong_gop", lambda p, bt: ly), \
			um.patch.object(fr.db, "get_value", lambda *a, **k: pe):
		return dc.tien_ra("APP-GIA-1")


@ca("v1020 bằng chứng tiền ra: mã riêng của phiếu thắng; không có thì phần trên dòng gộp của lô; dòng gộp không dùng được thì không tính tiền")
def _tien_ra():
	gop = {"lo": "LC-GIA-1", "bt": "BT-GOP", "ngay": None, "cau": ""}
	r = _tien({"chi": 9000000, "so_gd": 1, "ma_gd": "BT-RIENG"}, gop)
	la("mã riêng", (r["ma_gd"], r["lo"]), ("BT-RIENG", ""))
	r = _tien(None, gop)
	la("dòng gộp", (r["chi"], r["so_gd"], r["ma_gd"], r["lo"]), (9000000.0, 1, "BT-GOP", "LC-GIA-1"))
	r = _tien(None, gop, "khác tài khoản")
	la("dòng gộp sai tài khoản hay hết tiền", (r["chi"], r["so_gd"], r["lo"], r["vi_sao"]), (0.0, 0, "", "khác tài khoản"))
	r = _tien(None, dict(gop, bt="", cau="khác tổng lô"))
	la("dòng gộp lệch tổng", (r["chi"], r["vi_sao"]), (0.0, "khác tổng lô"))
	la("chưa có tiền", _tien()["chi"], 0.0)


@ca("v1020 dòng gộp: đúng tài khoản và còn đủ phần chưa ai giữ mới dùng được")
def _dong_gop():
	pe = fr._dict(name="APP-GIA-1", paid_amount=9000000.0, paid_from="112-GIA")
	def chay(tk="112-GIA", con=9000000.0, noi=()):
		g = fr._dict(name="BT-GOP", bank_account="MB-GIA", withdrawal=20000000, payment_entries=[
			fr._dict(payment_document="Payment Entry", payment_entry=t) for t in noi])
		with um.patch.object(fr, "get_doc", lambda *a, **k: g), um.patch.object(fr.db, "get_value", lambda *a, **k: tk), \
				um.patch.object(dc, "_con_cho_phieu", lambda g, khoa=False: con):
			return dc._ly_do_dong_gop(pe, "BT-GOP")
	la("đủ", chay(), "")
	dung("sai tài khoản", "tài khoản khác" in chay(tk="112-KHAC"))
	dung("hết tiền", "không còn đủ" in chay(con=8000000.0))
	la("đã nối chính phiếu này", chay(con=0.0, noi=["APP-GIA-1"]), "")


@ca("v1020 ghi nhận từ lô: phiếu đã ghi sổ thì thôi; số lệch, chưa duyệt, thiếu UNC, chưa có tiền thì không ghi sổ")
def _ghi_nhan():
	goi = []
	def chay(docstatus=0, buoc=dc.TT_DA_DUYET_CHI, unc=1, so=9000000, bc=None, ly_rieng=""):
		pe = fr._dict(name="APP-GIA-1", docstatus=docstatus, paid_amount=9000000.0, workflow_state=buoc)
		bc = bc or {"chi": 9000000.0, "so_gd": 1, "ma_gd": "BT-GOP", "lo": "LC-GIA-1", "vi_sao": ""}
		goi.clear()
		with um.patch.object(fr, "get_doc", lambda *a, **k: goi.append("khoa" if k.get("for_update") else "doc") or pe), \
				um.patch.object(dc, "tien_ra", lambda t: bc), um.patch.object(dc, "_so_unc", lambda d: unc), \
				um.patch.object(dc, "ly_do_dong_rieng", lambda p, bt: ly_rieng), \
				um.patch.object(fr, "get_roles", lambda *a: list(dc.VAI_FIN)), \
				um.patch.object(dc, "ghi_so_da_chuyen", lambda d: goi.append("ghi")), \
				um.patch.object(dc, "noi_va_ghi_vet", lambda t: goi.append("noi")):
			return tt.ghi_nhan("APP-GIA-1", so), list(goi)
	la("đủ điều kiện: khoá, ghi, nối", chay(), ("", ["khoa", "ghi", "noi"]))
	la("đã ghi sổ: không ghi lần hai", chay(docstatus=1), ("", ["khoa"]))
	rieng = {"chi": 9000000.0, "so_gd": 1, "ma_gd": "BT-R", "lo": "", "vi_sao": ""}
	for ten, k in (("số lệch", {"so": 8000000}), ("giám đốc chưa duyệt", {"buoc": dc.TT_CHO_GD}), ("thiếu UNC", {"unc": 0}),
			("chưa có tiền", {"bc": {"chi": 0.0, "so_gd": 0, "ma_gd": "", "lo": "", "vi_sao": ""}}),
			("hai dòng tiền ra", {"bc": dict(rieng, so_gd=2, chi=18000000.0)}),
			("dòng gộp không dùng được", {"bc": {"chi": 0.0, "so_gd": 0, "ma_gd": "", "lo": "", "vi_sao": "hết tiền"}}),
			("dòng riêng sai tài khoản", {"bc": rieng, "ly_rieng": "khác tài khoản"})):
		ly, g = chay(**k)
		dung("%s: có lý do, không ghi sổ, nhận %r" % (ten, ly), bool(ly) and "ghi" not in g)
		if ten == "dòng gộp không dùng được":
			la("nói đúng vì sao dòng gộp không dùng được", ly, "hết tiền")


@ca("v1020 lô chi: chỉ phiếu trả trước nhà cung cấp mới vào lô; mã trùng thì hồ sơ thanh toán thắng")
def _vao_lo():
	co = {}
	with um.patch.object(fr.db, "exists", lambda dt, t: t if (dt, t) in co else None):
		co = {("Payment Entry", "A")}
		la("phiếu chi", (tt.la_phieu("A"), lc._loai_ct("A")), (True, "Payment Entry"))
		co = {("Payment Entry", "A"), (lc.DT_HS, "A")}
		la("trùng mã", lc._loai_ct("A"), lc.DT_HS)
	from vagabond import tra_truoc
	for ten, neo, app, vao in (("trả trước", {"don": [PO]}, 1, True), ("trả công nợ", None, 1, False), ("đã nối hoá đơn", {"don": [PO]}, 0, False)):
		with um.patch.object(fr, "get_doc", lambda *a, **k: fr._dict(name="A")), um.patch.object(tra_truoc, "neo_phieu", lambda p: neo), \
				um.patch.object(dc, "la_phieu_chi_app", lambda d: app):
			try:
				tt.chan_vao_lo("A")
				kq = True
			except Exception:
				kq = False
		la(ten, kq, vao)


@ca("v1020 Chia sẻ UNC: phiếu trả trước đã cấn hết vào hoá đơn (mất dòng đơn mua) vẫn đọc được UNC; phiếu trả công nợ thì không")
def _unc_da_can():
	from vagabond import tra_tien_app, tra_truoc
	def chay(*dong):
		pe = fr._dict(name="APP-GIA-1", payment_type="Pay", party_type="Supplier", party="NCC-GIA", company="CTY-GIA", docstatus=1,
			remarks="", references=[fr._dict(d) for d in dong])
		with um.patch.object(tt, "la_phieu", lambda t: True), um.patch.object(fr, "get_doc", lambda *a, **k: pe), \
				um.patch.object(hs, "_kiem", lambda *a, **k: None), um.patch.object(tra_truoc, "don_hop_le", lambda ds: {}), \
				um.patch.object(tt, "unc_tho", lambda t: [fr._dict(name="F-GIA", file_name="unc.pdf", file_url="/private/files/unc.pdf", file_size=9)]):
			try:
				return len(tra_tien_app.ds_unc("APP-GIA-1")["tep"])
			except Exception as e:
				return str(e)
	hd = {"reference_doctype": "Purchase Invoice", "reference_name": "HD-GIA-1"}
	la("còn dòng đơn mua", chay({"reference_doctype": "Purchase Order", "reference_name": PO}), 1)
	la("đã cấn hết vào hoá đơn", chay(dict(hd, advance_voucher_type="Purchase Order", advance_voucher_no=PO)), 1)
	dung("phiếu trả công nợ không đọc được ở đây", "không phải phiếu trả trước" in str(chay(hd)))


@ca("v1020 màn thật: chip lọc Trả trước, mở đúng phiếu chi, dòng nhắc không chuyển lẻ (hanh_vi/lo_chi_tra_truoc_1020.js)")
def _man():
	r = subprocess.run(["node", os.path.join(GOI, "khung", "kiem_thu", "hanh_vi", "lo_chi_tra_truoc_1020.js")],
		capture_output=True, text=True, timeout=120)
	dung("bộ hành vi chạy đạt:\n" + (r.stdout + r.stderr)[-1500:], r.returncode == 0)
	dung("đủ 4 ca", "4 ca dat, 0 ca hong" in r.stdout)
