# -*- coding: utf-8 -*-
"""v848 Lô chi MB: tên ngân hàng có chi nhánh và khai tài khoản ngay trên lô.

Kế toán báo 16/12/2026 (lô có 4 lệnh bị chặn): hồ sơ ghi ngân hàng kèm chi
nhánh ("VCB - CN ...", "VCB TAN BINH-PGD BAU CAT") thì Lô chi chặn "Tên ngân
hàng trên hồ sơ không khớp danh mục ngân hàng của MB", kế toán phải mở tệp MB
chép tay tên chuẩn. Lệnh có số tài khoản chưa khai cho nhà cung cấp thì phải
rời lô sang màn Nhà cung cấp khai rồi quay lại.

Ca chốt:
  - khop_ten trên chính danh mục 581 dòng: tên kèm chi nhánh, PGD, viết tắt,
    tên thương mại ra đúng một ngân hàng; mã nhiều chi nhánh (KBNN, VDB) và
    tên mơ hồ không tự chọn; bí danh mới trỏ mã có thật, đúng một dòng;
  - lệnh có ngân hàng kèm chi nhánh không còn bị chặn vì tên, chỉ có lưu ý;
  - lý do "tài khoản chưa khai" bật đúng cờ khai_tk cho màn; màn có nút gọi
    khai_tk_ncc.
Dữ liệu trong ca là dữ liệu giả.
"""

import datetime as dt
import io
import json
import os

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la
from vagabond.khung.kiem_thu.thu_dinh_tuyen_ngan_hang import _danh_muc, _khop

fr = gia_lap()

from vagabond import lo_chi as lc  # noqa: E402

GOI = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D = dt.date
CD = dict(lc.MAC_DINH)
VCB = "VCB - Ngân hàng TMCP Ngoại thương Việt Nam"


@ca("v848 khớp tên ngân hàng: tên kèm chi nhánh, PGD, viết tắt ra đúng một ngân hàng trong danh mục MB")
def _chi_nhanh():
	k, ds = _khop(), _danh_muc()
	for t in ("VCB TAN BINH-PGD BAU CAT", "VCB - CN Tân Bình", "Vietcombank Tân Bình", "Vietcombank - CN Tân Bình",
			"Ngân hàng TMCP Ngoại thương Việt Nam - CN Tân Bình", "vcb, pgd bau cat"):
		r = k(t, ds)
		la("%r ra VCB" % t, r["ten"], VCB)
		la("%r nói rõ đã bỏ chi nhánh" % t, r.get("chi_nhanh"), t)
	for t, ma in (("ACB - PGD Phú Mỹ Hưng", "ACB"), ("Techcombank CN Thăng Long", "TCB"), ("MB Bank - CN Hoàng Quốc Việt", "MB"),
			("Sacombank, CN Sài Gòn", "STB"), ("Agribank chi nhánh 6", "VBA"), ("Ngân hàng Quân đội - CN Bắc Sài Gòn", "MB"),
			("Shinhan Bank Việt Nam", "SHBVN"), ("China Construction Bank CN HCM", "CCB"), ("Co-opBank CN Quận 3", "CO-OPBANK"),
			("TPBank - CN Bến Thành", "TPB"), ("OCB Phương Đông", "OCB")):
		la("%r ra %s" % (t, ma), k(t, ds)["ten"].split(" - ")[0], ma)
	# Bốn bước cũ giữ nguyên đường khớp (không bị bước 5 nuốt).
	la("mã trơn vẫn là mã", k("VCB", ds)["cach"], "ma ngan hang")
	la("tên thương mại trơn vẫn là tên thương mại", k("Vietcombank", ds)["cach"], "ten thuong mai")


@ca("v848 khớp tên ngân hàng: mã nhiều chi nhánh, tên mơ hồ, tên lạ KHÔNG tự chọn")
def _khong_doan():
	k, ds = _khop(), _danh_muc()
	for t in ("KBNN Quận 1", "KBNN - CN Quận 1", "VDB CN HCM", "Sài Gòn CN Quận 1", "Kho bạc", "abc xyz - CN 1", "Ngân hàng - CN 1", "CN Tân Bình"):
		la("%r không tự chọn" % t, k(t, ds)["ten"], "")


@ca("v848 bí danh mới: mỗi tên thương mại trỏ mã có thật, đúng MỘT dòng danh mục")
def _bi_danh():
	src = io.open(os.path.join(GOI, "ngan_hang.py"), encoding="utf-8").read()
	ns = {}
	import re
	exec(re.search(r"^BI_DANH = \{.*?^\}", src, re.S | re.M).group(0), ns)
	ma = {}
	for ten, _ in _danh_muc():
		m = ten.split(" - ")[0].strip().upper()
		ma[m] = ma.get(m, 0) + 1
	for bd, m in ns["BI_DANH"].items():
		la("bí danh %s -> %s có đúng một dòng" % (bd, m), ma.get(m), 1)
		la("khoá bí danh %s viết thường liền" % bd, bd, bd.lower().replace(" ", ""))


def _x(**doi):
	x = {
		"trang_thai": "Cho giam doc", "loai": "NCC", "so_tien": 4860000, "phai_chuyen": 4860000,
		"hoa_don": [{"ten": "PI-GIA-848", "docstatus": 1, "con_no": 4860000, "so_tien": 4860000}],
		"khoan_khong_hd": 0, "khoan_chung_tu": 0, "nhap": [],
		"stk": "0009990001", "ds_tk_ncc": [{"so": "0009990001", "sua": D(2026, 5, 1), "nh": VCB}],
		"ncc_khac": [], "ngan_hang_chuan": VCB, "da_chi": 0, "so_gd_chi": 0,
		"lo_khac": "", "trung": [], "nhac_mb": [], "ma_mat": False, "co_email": True, "hom_nay": D(2026, 12, 16),
		"nguon": {"tk": "112-GIA-MB", "ten": "MB-GIA", "mb": True}, "nguon_lo": "112-GIA-MB", "ten_nguon_lo": "MB-GIA",
	}
	x.update(doi)
	return x


@ca("v848 lô chi: lệnh có ngân hàng kèm chi nhánh không bị chặn vì tên, chỉ có lưu ý tên máy đã dùng")
def _dong_chi_nhanh():
	k, ds = _khop(), _danh_muc()
	goc = "VCB TAN BINH-PGD BAU CAT"
	r = k(goc, ds)
	nh = lc.nhac_chi_nhanh(goc, r["ten"], r["cach"])
	la("một lưu ý", len(nh), 1)
	dung("lưu ý nêu tên gốc và tên danh mục", goc in nh[0] and VCB in nh[0])
	kq = lc.kiem_dong(_x(nhac_nh=nh), CD)
	la("lệnh Đạt", kq["ket_qua"], lc.DAT)
	dung("lưu ý nằm ở phần nhắc", nh[0] in kq["nhac"])
	dung("không câu nào chê tên ngân hàng", not any("danh mục ngân hàng của MB" in c for _m, c in kq["ly_do"]))
	la("khớp thẳng thì không nhắc", lc.nhac_chi_nhanh("VCB", VCB, "ma ngan hang"), [])
	la("không khớp thì không nhắc", lc.nhac_chi_nhanh("abc", "", "khong co"), [])
	# Không khớp được thì vẫn chặn như cũ.
	kq = lc.kiem_dong(_x(ngan_hang_chuan=""), CD)
	la("tên lạ vẫn bị chặn", kq["ket_qua"], lc.CHAN)


@ca("v848 lô chi: lý do tài khoản chưa khai bật cờ khai_tk, lý do khác thì không")
def _co_khai():
	kq = lc.kiem_dong(_x(ds_tk_ncc=[]), CD)
	la("bị chặn", kq["ket_qua"], lc.CHAN)
	dung("có cờ khai", lc.can_khai_tk(kq["ly_do"]))
	dung("câu chỉ nút", any("Khai tài khoản này" in c for _m, c in kq["ly_do"]))
	kq = lc.kiem_dong(_x(loai="Hoan ung HD", ds_tk_ncc=[]), CD)
	dung("hoàn ứng cũng có cờ, câu gọi người ứng", lc.can_khai_tk(kq["ly_do"]) and any("người ứng" in c for _m, c in kq["ly_do"]))
	dung("lệnh sạch không có cờ", not lc.can_khai_tk(lc.kiem_dong(_x(), CD)["ly_do"]))
	dung("trùng người nhận khác không có cờ", not lc.can_khai_tk(lc.kiem_dong(_x(ncc_khac=["NCC GIA KHAC"]), CD)["ly_do"]))
	dung("không có số tài khoản không có cờ", not lc.can_khai_tk(lc.kiem_dong(_x(stk=""), CD)["ly_do"]))
	# ly_do lưu dạng JSON trên dòng lô (tuple thành list): vẫn đọc được.
	ly = lc.kiem_dong(_x(ds_tk_ncc=[]), CD)["ly_do"]
	dung("đọc từ JSON đã lưu", lc.can_khai_tk(json.loads(json.dumps(ly))))


@ca("v848 lô chi: màn có nút Khai tài khoản này gọi khai_tk_ncc, máy chủ trả cờ khai_tk và mở cửa đúng vai kế toán")
def _man():
	js = io.open(os.path.join(GOI, "public", "js", "bep", "19-ho-so-tt.js"), encoding="utf-8").read()
	i = js.find("function lcXemDong(")
	than = js[i:i + 6000]
	dung("nút chỉ hiện khi sửa được và có cờ", "if (sua && d.khai_tk)" in than)
	dung("nút gọi khai_tk_ncc", "lcGoi('khai_tk_ncc', { ma: lo.ma, ho_so: d.ho_so }" in than)
	dung("hỏi lại trước khi khai", "hoiCo('Khai tài khoản'" in than)
	py = io.open(os.path.join(GOI, "lo_chi.py"), encoding="utf-8").read()
	dung("_cho_man trả cờ", '"khai_tk": can_khai_tk(ct.get("ly_do"))' in py)
	j = py.find("def khai_tk_ncc(")
	than = py[j:j + 2500]
	dung("chỉ vai kế toán", '_chan(hs.VAI_FIN, "khai tài khoản' in than)
	dung("khoá lô trước khi đọc", 0 < than.find("_mo(ma)") < than.find("_khai_tk_cua_ho_so("))
	dung("kiểm lại lô sau khi khai", than.find("_khai_tk_cua_ho_so(") < than.find("_kiem_lai(lo)"))
