from vagabond.danh_ba_o import bo_cuc
# -*- coding: utf-8 -*-
"""Kiem thu hai viec anh Viet chot ngay 03/09/2026 (dot hai).

1. CAI DAT TRANG DAT BANH WEB, NUT DONG BO TU PANCAKE
   *"Minh Vu da import hinh anh moi len tren pancake nhung ben web khong tu
   map hinh do ve. Em co the cho anh 1 nut cai dat web ben trong phan he
   cai dat va co nut nhan dong bo de ban ay tu nhan sau khi cai cac thu ben
   pancake de dong bo ve duoc khong?"*

   Nguyen nhan do ra: tab In season doc anh tu DONG bang mua vu, ma dong do
   chi duoc ghi luc keo DON ve. Khong co don moi cho ma do thi anh cu nam
   mai. Hai tab kia hoi Pancake nhung nho ket qua nua tieng.

   Ba hang rao cua nut dong bo:
     a. Khong ghi de anh mon ben Next da co. Danh muc Next la bo chuan, doi
        phai doi co chu dich o man Danh muc.
     b. Pancake khong co anh thi KHONG xoa anh dang giu. Mat anh ben Pancake
        khong duoc keo theo mat anh tren web.
     c. Ghi lai anh dong khong dung vao dau thoi gian cua phieu.

2. TAB IN STORE TREN TRANG DAT BANH
   *"em cho them 1 tab In Store ke ben tab In Season de dong bo nhung mon co
   the ban va so luong banh len tab do lay tu man kiem banh nhe de khach nao
   hoi thi gui cai link do de khach lua."*

   Bon hang rao:
     a. Chi bay dong DANG THEO DOI va con > 0. Dong chua ai khai ma bay ra
        so am hay so may la noi sai voi khach.
     b. Banh si (BAWS) va ma bi cong tac tay tat thi khong len, giong hai
        tab kia.
     c. Cua cho khach vang lai CHI DOC va chi tra ten, anh, gia, so con.
        Ton dau, da ban, hong, ghi chu la so noi bo cua quay.
     d. Khong co nut them vao gio. Gio la don online giao tu bep; banh tren
        tu quay thi khach toi lay. Tron hai thu la bep lam mot cai banh
        dang nam san o quay.
"""

import io
import os

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import kiem_kho

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
	os.path.abspath(__file__)))))


def _doc(duong):
	with io.open(os.path.join(GOC, duong), encoding="utf-8") as f:
		return f.read()


def _than(m, dau, cuoi=None):
	i = m.find(dau)
	dung("tim thay %s" % dau, i >= 0)
	j = m.find(cuoi, i + 1) if cuoi else -1
	return m[i:j] if j > 0 else m[i:]


# ------------------------------------------------- 1. anh tab In season

@ca("dong bo web: tab In season lay anh ho so mon qua ham chung, don khong ghi de")
def _():
	# #367 (25/09/2026) DOI thu tu anh: ho so mon ERP truoc de marketing tu
	# tai anh, roi danh muc Pancake, roi anh luu trong dong. Thu tu nay nam o
	# MOT ham `anh_web.chon_anh`, ca kiem hanh vi o thu_don_web_367.py.
	m = _doc("vagabond/mua_vu.py")
	web = _than(m, "def hang_theo_mua(", None)
	dung("anh qua ham chung, ERP truoc Pancake",
		'chon_anh(x.get("image"), [anh_kem.get(d.ma_hang)], d.hinh,' in web
		and 'ma_hang=d.ma_hang)' in web)
	dung("khong con thu tu cu Pancake truoc", 'anh_pancake.get(d.ma_hang) or d.hinh or x.get("image")' not in web)
	dung("anh dinh kem ho so mon trong ERP", "kiem_banh.ho_so_mon(" in _than(m, "def _anh_ho_so_mon(", "def hang_theo_mua("))
	dung("van la cua khach vang lai", "@frappe.whitelist(allow_guest=True)\ndef hang_theo_mua(" in m)
	# Don ve chi BU cho dong trong, khong ghi de: neu ghi de thi nut dong bo
	# bam xong, lan keo don ke tiep lai tra ve anh cu.
	keo = _than(m, "def _keo_that(", "@frappe.whitelist()")
	dung("don chi bu cho dong trong", 'if hinh.get(ma) and not str(d.hinh or "").strip():' in keo)
	dung("khong con dong ghi de cu", "hinh[ma] != d.hinh" not in keo)


# ------------------------------------------------- 2. in store: phep thuan

def _dong(ma, ton_dau=0, nhap_1=0, hong=0, dieu_chinh=0, theo_doi=0):
	d = {"ma_hang": ma, "ton_dau": ton_dau, "hong": hong, "dieu_chinh": dieu_chinh, "theo_doi": theo_doi}
	for k in kiem_kho.O_NHAP:
		d[k] = 0
	d["nhap_1"] = nhap_1
	return d


@ca("in store: chi bay dong dang theo doi va con > 0")
def _():
	dong = [
		_dong("BAWC00001", ton_dau=5),                 # co khai, con 5
		_dong("BAWC00002"),                            # may tu them, chua ai khai
		_dong("BAWC00003", ton_dau=2),                 # ban het -> 0
		_dong("BAWC00004", nhap_1=3),                  # nhap dot 1, ban 1 -> 2
		_dong("BAWC00005", theo_doi=1),                # theo doi nhung 0
	]
	ban = {"BAWC00002": 4, "BAWC00003": 2, "BAWC00004": 1}
	la("dung hai ma", kiem_kho.dong_len_web(dong, ban), [("BAWC00001", 5), ("BAWC00004", 2)])
	# Hang rao "dang theo doi" phai nam trong code du phep con > 0 hien nay
	# da che duoc no: mai mot co them cot lam con > 0 ma chua ai khai (vi du
	# ton may tu dem) thi hang rao nay la cai chan cuoi.
	m = _doc("vagabond/kiem_kho.py")
	dung("hang rao theo doi nam trong phep", "if not dang_theo_doi(r):" in _than(m, "def dong_len_web(", "# Giờ sớm nhất"))


@ca("in store: banh si va ma bi tat khong len, du con hang")
def _():
	dong = [_dong("BAWS00001", ton_dau=9), _dong("BAWC00009", ton_dau=9), _dong("BAWC00010", ton_dau=9)]
	tat = {"BAWC00010": {"tat": True}}
	la("con dung mot", kiem_kho.dong_len_web(dong, {}, tat), [("BAWC00009", 9)])


@ca("in store: so am khong bao gio len web")
def _():
	dong = [_dong("BAWC00011", ton_dau=1)]
	la("ban lo thi khong bay", kiem_kho.dong_len_web(dong, {"BAWC00011": 3}), [])
	la("khong dong thi rong", kiem_kho.dong_len_web([], {}), [])
	la("None cung rong", kiem_kho.dong_len_web(None, None), [])


@ca("#463: D1 va NVHTN tinh ton rieng tu dung bang kiem cua tung quay")
def _():
	"""Giữ chuỗi a-f của #463 ở tầng thuần, không cần đọc dữ liệu site thật.

	Cùng một mã bánh có thể còn khác nhau tại hai quầy. Nếu vô tình gộp hai
	bảng hoặc dùng số Sales online, ca này phải đỏ thay vì cho web báo một số
	chung cho cả D1 và NVHTN.
	"""
	d1 = [_dong("BAWC00463", ton_dau=8, nhap_1=2, hong=1, dieu_chinh=-1)]
	nvhtn = [_dong("BAWC00463", ton_dau=3, nhap_1=4, dieu_chinh=1)]
	la("D1: 8 + 2 - 3 - 1 - 1", dict(kiem_kho.dong_len_web(d1, {"BAWC00463": 3})),
		{"BAWC00463": 5})
	la("NVHTN: 3 + 4 - 2 + 1", dict(kiem_kho.dong_len_web(nvhtn, {"BAWC00463": 2})),
		{"BAWC00463": 6})
	la("hai nguồn không bị cộng chung", [
		dict(kiem_kho.dong_len_web(d1, {"BAWC00463": 3}))["BAWC00463"],
		dict(kiem_kho.dong_len_web(nvhtn, {"BAWC00463": 2}))["BAWC00463"],
	], [5, 6])


# ------------------------------------------------- 2. in store: cham he

@ca("in store: cua khach vang lai chi DOC, chi tra ten-anh-gia-so con")
def _():
	from vagabond.khung.kiem_thu import thu_cua_ngo

	dung("da khai cua ngo", "con_tren_quay_web" in thu_cua_ngo.CUA_NGO.get("kiem_kho.py", []))
	m = _doc("vagabond/kiem_kho.py")
	dung("mo cho khach", "@frappe.whitelist(allow_guest=True)\ndef con_tren_quay_web(" in m)
	# v638: phần đọc bảng kiểm kho tách ra `banh_tren_quay` (một phép cho tab
	# Tại quầy và cửa gọi món tại bàn), đứng ngay trên con_tren_quay_web; soi
	# cả hai hàm.
	than = _than(m, "def banh_tren_quay(", None)
	for cam in ("set_value", ".save(", ".insert(", "_luu_may(", "_lay_hoac_tao("):
		dung("khong %s" % cam, cam not in than)
	tra = _than(than, 'q["mon"].append({', "})")
	for cam in ('"ton_dau"', '"da_ban"', '"hong"', '"ghi_chu"', '"kiem_tay"', '"lech"'):
		dung("khong lo %s" % cam, cam not in tra)
	dung("qua phep thuan dong_len_web", "dong_len_web(dong, ban, tat)" in than)
	dung("co cong tac tay", "tat_ban_web.bang(" in than)
	# #367: anh rieng tu bi loc trong anh_web.chon_anh (ca kiem hanh vi o
	# thu_don_web_367.py), tab nay chi can di qua ham do.
	dung("anh qua ham chung (loc anh rieng tu)", "chon_anh(" in than)
	dung("mon da tat ben Next khong len", 'cint(x.get("disabled"))' in than)


@ca("in store: trang web co tab, co duong dan, KHONG co gio hang")
def _():
	w = _doc("vagabond/trang/banh.html")
	dung("co nut tab", 'data-tab="store" id="tabStore" hidden' in w)
	dung("co khoi", '<main id="store" hidden>' in w)
	dung("goi dung cua", '"/api/method/vagabond.kiem_kho.con_tren_quay_web"' in w)
	dung("co duong #/in-store", "'#/in-store'" in w and "isStore=/^\\/in-store/" in w)
	dung("setTab biet tab store", "mQ.hidden=t!=='store'" in w)
	khoi = _than(w, "var STORE={quay:[]};", "function suaDongGio(")
	for cam in ("themHangMua", "CART.push", "moSheetMua", "Thêm vào giỏ"):
		dung("khong co %s" % cam, cam not in khoi)
	dung("het banh thi noi ro, khong an tab", "đã bán hết bánh trong tủ" in khoi)
	dung("co cach giu banh", "m.me/thevagabond.saigon" in _than(w, '<main id="store" hidden>', "</main>"))
	dung("tab cuon ngang khi bon tab", ".tabs{overflow-x:auto" in w)
	dung("nhip 60 giay", "setInterval(napTonQuay,60000)" in w)


@ca("v642 (anh Việt 06/11/2026): bánh còn đúng 1 cái không bày lên web Tại quầy hay gọi món tại bàn; còn 2 bày bình thường")
def _():
	dong = [dict(ma_hang="BAWC00101", theo_doi=1, ton_dau=1), dict(ma_hang="BAWC00102", theo_doi=1, ton_dau=2),
		dict(ma_hang="BAWC00103", theo_doi=1, ton_dau=3)]
	la("ngưỡng ẩn", kiem_kho.TON_AN_WEB, 1)
	la("còn 1 ẩn, còn 2 và 3 bày đúng số", kiem_kho.dong_len_web(dong, {}), [("BAWC00102", 2), ("BAWC00103", 3)])
	la("bán bớt về còn 1 thì ẩn luôn", kiem_kho.dong_len_web(dong, {"BAWC00103": 2}), [("BAWC00102", 2)])
