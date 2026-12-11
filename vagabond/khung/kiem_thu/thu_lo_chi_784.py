# -*- coding: utf-8 -*-
"""v784 Lô chi MB phần 2: Gửi BGĐ, UNC cả lô, Chia sẻ UNC.

Anh Việt duyệt ảnh 11/12/2026, chọn A cả hai: tin tổng chi đi thẳng nhóm Zalo
Ban giám đốc qua kênh tin máy (kèm Chép tin); Thu mua bấm Chia sẻ UNC cho nhà
cung cấp không có email. UNC cả lô chỉ lưu nội bộ. Ca chốt:
  - tin cộng tiền theo nhóm nhà cung cấp, bản mới ghi "thay bản cũ";
  - mỗi bản gửi một lần, chỉ bản kế toán đã duyệt, đọc dưới khoá; dữ liệu chi
    đổi giữa lúc xem và lúc bấm thì từ chối; chưa nhóm nào nhận thì báo, không
    đánh dấu đã gửi;
  - tình trạng UNC từng dòng đi đúng thứ tự, cùng nguồn email với thư tự gửi;
  - đính UNC cả lô không kéo được tệp của chứng từ khác;
  - chia sẻ UNC: Thu mua bấm được, hồ sơ ngoài lô hay chưa có UNC thì chặn.
Dữ liệu trong ca là dữ liệu giả.
"""

import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

fr = gia_lap()
# kenh_zalo đọc get_url lúc nạp; bản giả chung chưa có thì thêm (chạy riêng tệp này).
if not hasattr(fr.utils, "get_url"):
	fr.utils.get_url = lambda *a, **k: "https://gia.vn"

from vagabond import lo_chi as lc  # noqa: E402


@ca("v784 lô chi: tin BGĐ cộng tiền theo nhóm nhà cung cấp, nhóm trống vào Khác đứng cuối, bản mới ghi thay bản cũ")
def _tin():
	dong = [{"nhom": "Nguyên vật liệu", "so_tien": 1000000}, {"nhom": "Nguyên vật liệu", "so_tien": 2500000},
		{"nhom": "", "so_tien": 9000000}, {"nhom": "Vận chuyển", "so_tien": 3000000}]
	la("nhóm", lc.nhom_tin_bgd(dong), [("Nguyên vật liệu", 3500000.0, 2), ("Vận chuyển", 3000000.0, 1), ("Khác", 9000000.0, 1)])
	t = lc.soan_tin_bgd("LC-261211-001", 2, dong, so_chap_nhan=1)
	dau = t.split("\n")[0]
	la("dòng đầu", dau, "Lô chi LC-261211-001 bản 2 chờ duyệt lệnh trên MB: 15.500.000 đ, 4 lệnh")
	dung("có dòng nhóm", "- Nguyên vật liệu: 3.500.000 (2 lệnh)" in t)
	dung("có số chấp nhận", "chấp nhận 1 lệnh Cần xem" in t)
	dung("bản thay bản cũ", "(thay bản 1)" in lc.soan_tin_bgd("LC-1", 2, dong, ban_cu=1))
	dung("chưa gửi bản nào thì không ghi thay", "thay" not in lc.soan_tin_bgd("LC-1", 2, dong))
	dung("không có em dash", chr(0x2014) not in t and chr(0x2013) not in t)


@ca("v784 lô chi: Gửi BGĐ chỉ khi kế toán duyệt đúng bản, mỗi bản một lần, lô đóng thì không")
def _ly_do():
	la("gửi được", lc.ly_do_khong_gui_bgd(lc.TT_KT_DUYET, 2, 2, 0), "")
	la("đã xuất tệp vẫn gửi được", lc.ly_do_khong_gui_bgd(lc.TT_DA_XUAT, 2, 2, 1), "")
	dung("kế toán duyệt bản cũ", "chưa được kế toán duyệt" in lc.ly_do_khong_gui_bgd(lc.TT_KT_DUYET, 3, 2, 0))
	dung("bản này đã gửi", "đã gửi" in lc.ly_do_khong_gui_bgd(lc.TT_DA_XUAT, 2, 2, 2))
	dung("lô huỷ", lc.ly_do_khong_gui_bgd(lc.TT_HUY, 2, 2, 0) != "")


@ca("v784 lô chi: tình trạng UNC từng dòng (đã gửi > chưa có UNC > có email chờ hay lỗi > chia sẻ)")
def _unc():
	t = lc.trang_thai_unc
	la("đã gửi thư", t(True, True, True, lc.HS_DA_TRA), lc.UNC_GUI)
	la("đã gửi thư dù nay hồ sơ không còn UNC", t(False, True, True, lc.HS_DA_TRA), lc.UNC_GUI)
	la("chưa có UNC", t(False, True, False, lc.HS_DA_DUYET), lc.UNC_CHUA)
	la("có email, chờ ghi nhận", t(True, True, False, lc.HS_DA_DUYET), lc.UNC_CHO)
	la("có email, đã thanh toán mà chưa gửi", t(True, True, False, lc.HS_DA_TRA), lc.UNC_LOI)
	la("không email", t(True, False, False, lc.HS_DA_TRA), lc.UNC_KHONG_EMAIL)
	la("không email, đã mở chia sẻ", t(True, False, False, lc.HS_DA_TRA, chia_se=True), lc.UNC_CHIA_SE)
	dung("mọi khoá có nhãn", all(k in lc.NHAN_UNC for k in (lc.UNC_GUI, lc.UNC_CHUA, lc.UNC_CHO, lc.UNC_LOI, lc.UNC_CHIA_SE, lc.UNC_KHONG_EMAIL)))


@ca("v784 lô chi: có email dùng CÙNG nguồn địa chỉ với thư UNC tự gửi (thu_ncc.dia_chi_ncc); địa chỉ hỏng là không có")
def _email():
	from vagabond import thu_ncc
	goi = []
	with um.patch.object(thu_ncc, "dia_chi_ncc", lambda ma, *t: (goi.append((ma,) + t), ["ncc@gia.vn"])[1]):
		dung("có", lc._co_email("NCC-GIA", "") is True)
	la("đúng tham số", goi, [("NCC-GIA", "")])

	def hong(*a):
		raise ValueError("email sai")
	with um.patch.object(thu_ncc, "dia_chi_ncc", hong):
		dung("hỏng là không", lc._co_email("NCC-GIA", "x") is False)


class _Lo(types.SimpleNamespace):
	def is_new(self):
		return False

	def get(self, k, d=None):
		return getattr(self, k, d)

	def save(self, **k):
		_LUU.append(dict(bgd_ban=getattr(self, "bgd_ban", 0), unc_lo_tep=getattr(self, "unc_lo_tep", "")))

	def add_comment(self, *a, **k):
		pass


_LUU = []


def _lo(**doi):
	g = dict(name="LC-261211-001", ban=2, dau_van_tay="x", trang_thai=lc.TT_KT_DUYET, ke_toan_ban=2, xuat_ban=0, bgd_ban=0,
		dong=[fr._dict(ho_so="APP-GIA-1", nha_cung_cap="NCC-GIA-1", so_tien=100, ket_qua=lc.DAT, chap_nhan_ban=0)], flags=fr._dict())
	g.update(doi)
	return _Lo(**g)


def _gui(lo, nhom=True, ten=("ZL-1",), vai=("Accounts User",), kiem=None):
	from vagabond import kenh_zalo
	bao = []
	with um.patch.object(lc, "_mo", lambda ma: lo), um.patch.object(lc, "_kiem_lai", kiem or (lambda l: l)), \
			um.patch.object(lc, "_vai", lambda: set(vai)), um.patch.object(lc, "_cho_man", lambda l: {"ok": 1}), \
			um.patch.object(lc, "_nhom_ncc", lambda ds: {"NCC-GIA-1": "Nguyên vật liệu"}), \
			um.patch.object(kenh_zalo, "co_nhom_nhan", lambda *a: nhom), \
			um.patch.object(kenh_zalo, "bao", lambda *a, **k: (bao.append(k), list(ten))[1]):
		r = lc.gui_bgd(lo.name, 2)
	return r, bao


@ca("v784 lô chi: Gửi BGĐ đọc dưới khoá, khoá tin theo (lô, bản), ghi bản đã gửi; bấm lần hai bị từ chối")
def _gui_bgd():
	lo = _lo()
	r, bao = _gui(lo)
	la("một tin", len(bao), 1)
	la("khoá theo lô và bản", bao[0]["khoa"], "lo_chi_bgd:LC-261211-001:2")
	la("đúng mã tin", bao[0]["ma_tin"], lc.MA_TIN_BGD)
	dung("tin có nhóm", "Nguyên vật liệu" in bao[0]["noi_dung"])
	la("ghi bản đã gửi", lo.bgd_ban, 2)
	nem("bấm lần hai", lambda: _gui(lo))
	nem("không phải kế toán", lambda: _gui(_lo(), vai=("Purchase User",)))
	nem("giám đốc không bấm thay kế toán", lambda: _gui(_lo(), vai=("AP Giám đốc",)))


@ca("v784 lô chi: Gửi BGĐ chưa nhóm nào nhận hay hộp thư không ghi được thì báo, KHÔNG đánh dấu đã gửi")
def _gui_khong_nhom():
	lo = _lo()
	nem("chưa nhóm nhận", lambda: _gui(lo, nhom=False))
	la("chưa đánh dấu", lo.bgd_ban, 0)
	nem("hộp thư trả rỗng", lambda: _gui(lo, ten=()))
	la("vẫn chưa đánh dấu", lo.bgd_ban, 0)


@ca("v784 lô chi: dữ liệu chi đổi giữa lúc xem và lúc bấm Gửi BGĐ thì từ chối, không gửi tin bản cũ")
def _gui_ban_cu():
	lo = _lo()

	def kiem(l):
		l.dau_van_tay = "moi"
		l.ban = 3
		return l
	bao_cho = []
	try:
		_r, bao_cho = _gui(lo, kiem=kiem)
	except Exception as e:
		dung("câu nói bản mới", "bản 3" in str(e))
	la("không tin nào", bao_cho, [])
	la("không đánh dấu", lo.bgd_ban, 0)


def _dinh(lo, f, user="ketoan@gia.vn", vai=("Accounts User",)):
	from vagabond import ho_so_tt as hs
	from vagabond import tra_tien_app as tt
	dat = []
	with um.patch.object(lc, "_mo", lambda ma: lo), um.patch.object(lc, "_vai", lambda: set(vai)), \
			um.patch.object(lc, "_cho_man", lambda l: {"ok": 1}), um.patch.object(hs, "_tep_hop_le", lambda t: [f["name"]] if f else []), \
			um.patch.object(tt, "kiem_tep", lambda ten, n: ""), \
			um.patch.object(fr.db, "get_value", lambda *a, **k: fr._dict(f)), \
			um.patch.object(fr.db, "set_value", lambda *a, **k: dat.append(a)), \
			um.patch.object(fr, "session", fr._dict(user=user)):
		lc.dinh_unc_lo(lo.name, "[]")
	return dat


@ca("v784 lô chi: đính UNC cả lô chỉ nhận tệp chính người bấm vừa tải, chưa gắn chứng từ khác; lô chưa xuất tệp thì chặn")
def _unc_lo():
	moi = {"name": "F-GIA-1", "owner": "ketoan@gia.vn", "file_name": "unc-lo.pdf", "file_size": 1000, "attached_to_doctype": "", "attached_to_name": ""}
	lo = _lo(trang_thai=lc.TT_DA_XUAT, xuat_ban=2)
	dat = _dinh(lo, moi)
	la("gắn tệp về lô", dat[0][2]["attached_to_doctype"], lc.DT)
	la("riêng tư", dat[0][2]["is_private"], 1)
	la("ghi tệp", lo.unc_lo_tep, "F-GIA-1")
	lo2 = _lo(trang_thai=lc.TT_DA_XUAT, xuat_ban=2)
	nem("tệp của hồ sơ khác", lambda: _dinh(lo2, dict(moi, attached_to_doctype="Vagabond Ho So TT", attached_to_name="APP-GIA-9")))
	nem("tệp người khác tải", lambda: _dinh(lo2, dict(moi, owner="khac@gia.vn")))
	la("không ghi gì", getattr(lo2, "unc_lo_tep", ""), "")
	nem("lô chưa xuất tệp", lambda: _dinh(_lo(xuat_ban=0), moi))
	nem("lô huỷ", lambda: _dinh(_lo(trang_thai=lc.TT_HUY, xuat_ban=2), moi))
	nem("không chọn tệp", lambda: _dinh(_lo(trang_thai=lc.TT_DA_XUAT, xuat_ban=2), None))
	nem("Thu mua không đính", lambda: _dinh(_lo(trang_thai=lc.TT_DA_XUAT, xuat_ban=2), moi, vai=("Purchase User",)))
	dung("đính lại tệp đã gắn đúng lô này được", bool(_dinh(_lo(trang_thai=lc.TT_DA_XUAT, xuat_ban=2),
		dict(moi, attached_to_doctype=lc.DT, attached_to_name="LC-261211-001"))))


def _chia(ho_so_trong_lo=True, co_unc=True, vai=("Purchase User",)):
	from vagabond import ho_so_tt as hs
	from vagabond import tra_tien_app as tt
	dat, vet = [], []
	with um.patch.object(lc, "_vai", lambda: set(vai)), \
			um.patch.object(fr.db, "get_value", lambda *a, **k: "dong-1" if ho_so_trong_lo else None), \
			um.patch.object(fr.db, "set_value", lambda *a, **k: dat.append(a)), \
			um.patch.object(tt, "ds_unc_tho", lambda ten: ["F"] if co_unc else []), \
			um.patch.object(hs, "_ghi_vet", lambda *a: vet.append(a)):
		lc.da_chia_se("LC-261211-001", "APP-GIA-1")
	return dat, vet


@ca("v784 lô chi: Thu mua bấm Chia sẻ UNC được (anh chọn A); hồ sơ ngoài lô, chưa có UNC, vai khác thì chặn; ghi vết lên hồ sơ")
def _chia_se():
	dat, vet = _chia()
	la("ghi đúng dòng", dat[0][1], "dong-1")
	dung("ghi giờ và người", set(dat[0][2]) == {"chia_se_luc", "chia_se_boi"})
	dung("vết nói rõ máy không thấy Zalo", "không thấy" in vet[0][1])
	dung("kế toán cũng bấm được", bool(_chia(vai=("Accounts User",))[0]))
	nem("hồ sơ ngoài lô", lambda: _chia(ho_so_trong_lo=False))
	nem("chưa có UNC", lambda: _chia(co_unc=False))
	nem("Sales không bấm được", lambda: _chia(vai=("Sales User",)))


@ca("v784 lô chi: Thu mua xem được lô nhưng không có nút kế toán (quyền lap tách khỏi fin, gd)")
def _quyen():
	from vagabond import ho_so_tt as hs
	q = lc._quyen({"Purchase User"}, hs)
	la("Thu mua", q, {"fin": False, "gd": False, "lap": True})
	la("kế toán", lc._quyen({"Accounts User"}, hs)["fin"], True)
	with um.patch.object(lc, "_vai", lambda: {"Purchase User"}), um.patch.object(fr, "get_doc", lambda *a, **k: "LO"), \
			um.patch.object(lc, "_cho_man", lambda l: {"lo": l}):
		la("chi_tiet mở cho Thu mua", lc.chi_tiet("LC-1"), {"lo": "LO"})
	with um.patch.object(lc, "_vai", lambda: {"Sales User"}):
		nem("Sales không xem lô", lambda: lc.chi_tiet("LC-1"))
	with um.patch.object(lc, "_vai", lambda: {"Purchase User"}):
		nem("Thu mua không xem tin BGĐ", lambda: lc.xem_bgd("LC-1"))


@ca("v784 lô chi: UNC cả lô chỉ trả cho kế toán, giám đốc (Thu mua không thấy đường tệp)")
def _unc_lo_an():
	from vagabond import ho_so_tt as hs
	lo = _lo(unc_lo_tep="F-GIA-1", unc_lo_luc="2026-12-11 16:05:00", unc_lo_boi="kt")
	with um.patch.object(fr.db, "get_value", lambda *a, **k: fr._dict(file_name="unc.pdf", file_url="/private/files/unc.pdf")):
		la("Thu mua", lc._unc_lo_cho_man(lo, {"Purchase User"}, hs), {})
		la("kế toán thấy", lc._unc_lo_cho_man(lo, {"Accounts User"}, hs)["url"], "/private/files/unc.pdf")
		la("giám đốc thấy", lc._unc_lo_cho_man(lo, {"AP Giám đốc"}, hs)["ten"], "unc.pdf")


@ca("v784 lô chi: mã tin bgd_lo_chi có trong danh mục Python VÀ bản JS Cài đặt trùng từng chữ")
def _ma_tin():
	import os
	import re

	from vagabond import kenh_zalo as kz
	dung("có trong TIN", lc.MA_TIN_BGD in kz.TIN)
	la("bộ phận Ban giám đốc (được hiện số tiền)", kz.TIN[lc.MA_TIN_BGD][0], "Ban giám đốc")
	dung("không bị lọc số tiền", not kz.khong_duoc_tien(lc.MA_TIN_BGD))
	js = open(os.path.join(os.path.dirname(kz.__file__), "public", "js", "cai_dat_loi_chung.js"), encoding="utf-8").read()
	m = re.search(r"bgd_lo_chi: \['([^']*)', '([^']*)', '([^']*)'\]", js)
	dung("có trong JS", bool(m))
	if m:
		la("trùng chữ", m.groups(), kz.TIN[lc.MA_TIN_BGD][:3])
