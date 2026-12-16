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
import subprocess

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


@ca("v848 lô chi (Codex #815): màn thật lcXemDong, hộp hỏi thật: Thôi không gửi, Khai gửi đúng lô, hồ sơ, bản, tài khoản đã xem; lệnh mở lại hết nút (hanh_vi/khai_tk_848.js)")
def _man():
	r = subprocess.run(["node", os.path.join(GOI, "khung", "kiem_thu", "hanh_vi", "khai_tk_848.js")],
		capture_output=True, text=True, timeout=120)
	dung("bộ hành vi chạy đạt:\n" + (r.stdout + r.stderr)[-1500:], r.returncode == 0)
	dung("đủ 4 ca", "4 ca dat, 0 ca hong" in r.stdout)


@ca("v848 lô chi (Codex #815): chỉ khai đúng tài khoản kế toán vừa xem; lệch bản, số, ngân hàng, tên thì từ chối")
def _da_xem():
	lo = {"ban": 3, "stk": "0009990011", "ngan_hang": VCB, "ten_nhan": "CONG TY GIA"}
	xem = {"ban": 3, "stk4": "0011", "ngan_hang": VCB, "ten_nhan": "CONG TY GIA"}
	la("khớp", lc.lech_tk_da_xem(xem, lo), "")
	dung("lô sang bản mới", "bản 4" in lc.lech_tk_da_xem(xem, dict(lo, ban=4)))
	dung("số tài khoản đổi", "số tài khoản" in lc.lech_tk_da_xem(xem, dict(lo, stk="0009990022")))
	dung("ngân hàng đổi", "ngân hàng" in lc.lech_tk_da_xem(xem, dict(lo, ngan_hang="ACB - Ngân hàng TMCP Á Châu")))
	dung("tên đổi", "tên người nhận" in lc.lech_tk_da_xem(xem, dict(lo, ten_nhan="CONG TY KHAC")))
	dung("màn cũ không gửi gì thì từ chối", lc.lech_tk_da_xem({}, lo) != "")


# ---- v848 dòng tiền ra gộp cả lô (anh Việt 16/12/2026: MB trừ một dòng
# "VAGABOND TT Lo LC-261216-001 16 GD ...", không mang mã APP từng hồ sơ).

@ca("v848 lô chi: nhận mã lô trong dòng sao kê dù có gạch, cách, chấm hay bị bỏ ngăn cách; không nhận khúc của số dài hơn")
def _ma_lo():
	la("nội dung MB lô", lc.ma_lo_trong("VAGABOND TT Lo LC-261216-001 16 GD 2026121600000000"), {"LC-261216-001"})
	la("bỏ ngăn cách", lc.ma_lo_trong("VAGABOND TT LO LC261216001 16GD"), {"LC-261216-001"})
	la("chữ thường, dấu chấm", lc.ma_lo_trong("tt lo lc.261216.002"), {"LC-261216-002"})
	la("dính chữ số phía sau thì không nhận", lc.ma_lo_trong("LC-261216-0019"), set())
	la("không có mã lô", lc.ma_lo_trong("CK APP-261216-000362 NCC"), set())
	la("rỗng", lc.ma_lo_trong(None), set())


def _dong3():
	return [{"ho_so": "APP-A", "so_tien": 1000000, "so_gd_rieng": 0},
		{"ho_so": "APP-B", "so_tien": 2500000, "so_gd_rieng": 0},
		{"ho_so": "APP-C", "so_tien": 750000, "so_gd_rieng": 1}]


@ca("v848 lô chi: một dòng gộp đúng tổng lô thì gán cho các hồ sơ chưa có dòng riêng, mỗi hồ sơ đúng số của nó")
def _gop_khop():
	g = lc.chia_gop(_dong3(), [{"name": "BT-GIA-1", "tien": 4250000}])
	la("khớp", (g["ket_qua"], g["bt"], g["ho_so"]), ("khop", "BT-GIA-1", ["APP-A", "APP-B"]))
	sp = lc.gop_vao_sepay({"APP-C": {"chi": 750000, "so_gd": 1}}, _dong3(), g)
	la("mỗi hồ sơ đúng số", {k: (v["chi"], v["so_gd"]) for k, v in sp.items()},
		{"APP-A": (1000000, 1), "APP-B": (2500000, 1), "APP-C": (750000, 1)})
	la("dòng riêng giữ nguyên, không mang dấu gộp", sp["APP-C"].get("gop"), None)
	la("màn: đã khớp, chờ ghi nhận", lc.sau_chi("Da duyet", 1000000, sp["APP-A"]["chi"], sp["APP-A"]["so_gd"])[0], "khop")
	la("không dòng gộp thì không đổi gì", lc.gop_vao_sepay({}, _dong3(), lc.chia_gop(_dong3(), []))
		, {})


@ca("v848 lô chi: dòng gộp lệch tổng (phí, thiếu dòng) hay nhiều dòng mang mã lô thì máy không tự tách")
def _gop_lech():
	g = lc.chia_gop(_dong3(), [{"name": "BT-GIA-1", "tien": 4261000}])
	la("lệch tổng", (g["ket_qua"], g["ho_so"]), ("lech", []))
	dung("câu nói hai số", "4.261.000" in g["cau"] and "4.250.000" in g["cau"])
	sp = lc.gop_vao_sepay({}, _dong3(), g)
	la("màn: cần đối chiếu", lc.sau_chi("Da duyet", 1000000, sp["APP-A"]["chi"], sp["APP-A"]["so_gd"])[0], "lech")
	g2 = lc.chia_gop(_dong3(), [{"name": "BT-1", "tien": 1000000}, {"name": "BT-2", "tien": 3250000}])
	la("hai dòng mang mã lô", (g2["ket_qua"], g2["bt"], g2["ho_so"]), ("lech", "", []))


@ca("v848 lô chi: đã có dòng gộp của lô thì mọi lệnh bị chặn chuyển lần hai, giám đốc vẫn duyệt được")
def _gop_chan():
	kq = lc.kiem_dong(_x(da_chi=4860000, so_gd_chi=1, gop_lo=9000000), CD)
	la("chặn chuyển", kq["ket_qua"], lc.CHAN)
	dung("nói dòng gộp", any("gộp của lô" in c for m, c in kq["ly_do"] if m == lc.CHAN))
	dung("không chặn duyệt vì tiền đã ra", kq["ket_qua_duyet"] != lc.CHAN)
	la("chip ghi Tiền đã đi", lc.nhan_dong(kq["ket_qua"], kq["ket_qua_duyet"], "cho_gd"), "Tiền đã đi")
	kq2 = lc.kiem_dong(_x(da_chi=9000000, so_gd_chi=1, gop_lo=9000000), CD)
	la("dòng gộp lệch vẫn chặn chuyển", kq2["ket_qua"], lc.CHAN)


# ---- bảng kết quả lô và UNC lẻ tải từ BIZ MBBank (anh Việt 16/12/2026). Chữ
# dưới đây dựng theo đúng dạng pypdf đọc ra từ tệp MB, số liệu GIẢ.

BANG_GIA = """THÔNG TIN CHI TIẾT GIAO DỊCH LÔ
Detailed Statement of Bulk Transaction
 (Applicant) CONG TY GIA  Số tham chiếu (Ref No.) 202612169990000001
 Số Tài khoản (A/C No.) 99990001  Loại tiền
 (Currency) VND  Tổng số tiền
 (Total amount of bulk in number) 7,255,920.00
 User khởi tạo
 (Corporate Maker user) NGUOI GIA Ngày khởi tạo (Date of creating
transaction) 15-12-2026 13:51:11  Tổng số tiền bằng chữ
 User phê duyệt
 (Corp releaser User) NGUOI GIA HAI Ngày phê duyệt (Date of approving
transaction) 16-12-2026 14:05:31  Số giao dịch trong lô
 (The number of transactions in bulk) 3
 GHI CHÚ
 (Note)
 BÚT TOÁN
 (FT number)
1 9990000011 NGUYEN VAN GIA NGÂN HÀNG TMCP QUÂN ĐỘI 1,330,000.00 VAGABOND APP 261215 000901 HOAN UNG
HD1 MB QUY 9990000011 0.00 Trong MB Thành công Đã trừ tiền FT26350000000001
2 9990000022 CT CP GIA HAI NGÂN HÀNG TMCP NGOẠI
THƯƠNG VIỆT NAM 1,969,920.00
VAGABOND APP 261216 000902 THANH TOAN
HD2 HD3 CT CP GIA HAI
0.00 Nhanh 247 Thành công Đã trừ tiền FT26350000000002
3 9990000033 CONG TY GIA BA NGÂN HÀNG TMCP Á CHÂU 3,956,000.00
VAGABOND APP 261216 000903 THANH TOAN
HD4 CONG TY GIA BA
0.00 Nhanh 247 Không thành công Chưa trừ tiền FT26350000000003
"""

UNC_GIA = """ỦY NHIỆM CHI
(Payment Order)
Mã bút toán (FT number): Phí chuyển tiền
202612169990000001
Một triệu chín trăm sáu mươi chín nghìn chín trăm hai mươi đồng
1,969,920
0 VND
CT CP GIA HAI
9990000022
VAGABOND APP 261216 000902 THANH TOAN HD2 HD3 CT CP
GIA HAI
1,969,920 VND
VND
16/12/2026 14:05:31
FT26350000000002
"""

LO3 = [{"ho_so": "APP-261215-000901", "so_tien": 1330000}, {"ho_so": "APP-261216-000902", "so_tien": 1969920},
	{"ho_so": "APP-261216-000903", "so_tien": 3956000}]


@ca("v848 bảng kết quả lô MB: đọc đủ lệnh, số tiền, trạng thái, mã bút toán; không giữ số tài khoản, tên người nhận")
def _bang_mb():
	b = lc.doc_bang_lo(BANG_GIA)
	la("đầu bảng", (b["ref"], b["tong"], b["so_gd"]), ("202612169990000001", 7255920.0, 3))
	la("từng lệnh", [(r["stt"], r["app"], r["tien"], r["ok"], r["ft"]) for r in b["dong"]], [
		(1, "APP-261215-000901", 1330000.0, True, "FT26350000000001"),
		(2, "APP-261216-000902", 1969920.0, True, "FT26350000000002"),
		(3, "APP-261216-000903", 3956000.0, False, "FT26350000000003")])
	la("trạng thái lệnh hỏng", b["dong"][2]["trang_thai"], "Không thành công, chưa trừ tiền")
	dung("không giữ số tài khoản, tên người nhận", "9990000011" not in json.dumps(b) and "GIA HAI" not in json.dumps(b))
	la("tệp lạ không ra lệnh nào", lc.doc_bang_lo("tệp khác")["dong"], [])
	b2 = lc.doc_bang_lo(BANG_GIA.replace("Nhanh 247 Thành công Đã trừ tiền FT26350000000002", "Nhanh 247 Thành công Chưa trừ tiền FT26350000000002"))
	la("thành công mà MB chưa trừ tiền thì chưa tính", b2["dong"][1]["ok"], False)


@ca("v848 UNC lẻ MB: đọc mã APP, số tiền (không lấy phí 0), mã bút toán, số tham chiếu lô")
def _unc_mb():
	la("tờ UNC", lc.doc_unc_mb(UNC_GIA), {"app": "APP-261216-000902", "tien": 1969920.0, "ft": "FT26350000000002",
		"ref": "202612169990000001"})
	la("hai mã APP thì không đoán", lc.doc_unc_mb(UNC_GIA + " APP 261216 000999")["app"], "")


@ca("v848 đối chiếu kết quả MB với lô: lệnh thành công, lệnh hỏng, lệnh lệch tiền, lệnh ngoài lô, UNC lạc lô")
def _doi_chieu_mb():
	b = lc.doc_bang_lo(BANG_GIA)
	u = dict(lc.doc_unc_mb(UNC_GIA), idx=0)
	kq = lc.doi_chieu_mb(LO3, b, [u, {"app": "APP-261216-000777", "tien": 5, "ft": "FT9", "idx": 1},
		dict(u, tien=1, idx=2)])
	la("thành công", kq["thanh_cong"], ["APP-261215-000901", "APP-261216-000902"])
	la("lệnh hỏng báo kế toán", [(x["ho_so"], x["cau"]) for x in kq["loi"]],
		[("APP-261216-000903", "MB báo lệnh không thành công, chưa trừ tiền.")])
	la("UNC đúng hồ sơ đúng tiền thì đính", kq["unc"], [{"ho_so": "APP-261216-000902", "idx": 0, "ft": "FT26350000000002"}])
	la("UNC lạc lô hay lệch tiền thì không đính", len(kq["unc_bo"]), 2)
	la("tổng khớp", kq["tong_loi"], "")
	kq2 = lc.doi_chieu_mb(LO3[:2] + [{"ho_so": "APP-261216-000903", "so_tien": 3956001.5}], b, [])
	dung("lệch tiền", any("lô ghi" in x["cau"] for x in kq2["loi"]))
	kq3 = lc.doi_chieu_mb(LO3[:2], b, [])
	la("lệnh MB ngoài lô", len(kq3["ngoai_lo"]), 1)
	b2 = dict(b, dong=b["dong"][:2])
	dung("đọc thiếu dòng thì báo", "đọc thiếu" in lc.doi_chieu_mb(LO3, b2, [])["tong_loi"])


@ca("v848 dòng gộp + bảng MB: chỉ lệnh MB báo thành công được gán phần dòng gộp; tổng theo các lệnh thành công")
def _gop_theo_mb():
	dong = [dict(d, so_gd_rieng=0) for d in LO3]
	g = lc.chia_gop(dong, [{"name": "BT-GIA", "tien": 3299920}], thanh_cong=["APP-261215-000901", "APP-261216-000902"])
	la("khớp tổng các lệnh thành công", (g["ket_qua"], g["ho_so"]), ("khop", ["APP-261215-000901", "APP-261216-000902"]))
	sp = lc.gop_vao_sepay({}, dong, g)
	dung("lệnh hỏng không được gán tiền", "APP-261216-000903" not in sp)
	g2 = lc.chia_gop(dong, [{"name": "BT-GIA", "tien": 7255920}], thanh_cong=["APP-261215-000901", "APP-261216-000902"])
	la("dòng gộp gồm cả lệnh MB báo hỏng thì lệch", g2["ket_qua"], "lech")


@ca("v861 (Codex #815): hồ sơ sửa tiền sau khi tải bảng MB thì kết quả lưu sẵn bị đối chiếu lại theo tiền hiện tại, dòng gộp không còn chia theo số cũ")
def _mb_doi_tien():
	b = lc.doc_bang_lo(BANG_GIA)
	kq = {"ref": b["ref"], "tong": b["tong"], "so_gd": b["so_gd"], "dong": b["dong"],
		"thanh_cong": ["APP-261215-000901", "APP-261216-000902"]}
	la("chưa có bảng thì không đối chiếu", (lc.mb_theo_lo(LO3, {}), lc.mb_theo_lo(LO3, {"ref": "x"})), (None, None))
	la("tiền giữ nguyên: như lúc tải", lc.mb_theo_lo(LO3, kq)["thanh_cong"], ["APP-261215-000901", "APP-261216-000902"])
	doi = [dict(LO3[0], so_tien=1649960), dict(LO3[1], so_tien=1649960), LO3[2]]
	mb = lc.mb_theo_lo(doi, kq)
	la("sửa tiền thì hai lệnh không còn thành công", mb["thanh_cong"], [])
	dung("báo lệch tiền MB", all("MB ghi" in x["cau"] for x in mb["loi"] if x["ho_so"] != "APP-261216-000903"))
	dong = [dict(d, so_gd_rieng=0) for d in doi]
	g = lc.chia_gop(dong, [{"name": "BT-GIA", "tien": 3299920}], thanh_cong=mb["thanh_cong"])
	la("dòng gộp cùng tổng không được chia theo số mới", g["ket_qua"], "lech")
	sp = lc.gop_vao_sepay({}, dong, g)
	la("mọi hồ sơ thấy cả dòng gộp (Cần đối chiếu), không ai nhận phần riêng", sorted(v["chi"] for v in sp.values()), [3299920.0] * 3)
	# Codex #815 vòng 2: chạy THẬT đường dùng kết quả MB (_sepay_lo, chung cho
	# kiểm lô, màn, ghi nhận) trên một lô có bảng MB đã lưu, không dò mã nguồn.
	import unittest.mock as um

	from vagabond import ho_so_tt as hs

	class _LoGia(dict):
		name = "LC-261216-901"

	lo = _LoGia(ket_qua_mb=json.dumps(kq))
	gop = [{"name": "BT-GIA", "tien": 3299920}]
	with um.patch.object(hs, "_sepay_theo_ma_app", lambda ds: {}), um.patch.object(lc, "_dong_gop", lambda ma, ref="": gop):
		sp0, g0 = lc._sepay_lo(lo, LO3)
		sp1, g1 = lc._sepay_lo(lo, doi)
	la("tiền giữ nguyên: dòng gộp chia đúng hai lệnh MB thành công", (g0["ket_qua"], sorted(g0["ho_so"]), sp0["APP-261215-000901"]["chi"]),
		("khop", ["APP-261215-000901", "APP-261216-000902"], 1330000.0))
	la("sửa tiền cùng tổng: _sepay_lo không chia theo kết quả cũ", (g1["ket_qua"], g1["ho_so"]), ("lech", []))
	dung("không hồ sơ nào nhận đúng phần riêng theo số mới", all(v["chi"] == 3299920 for v in sp1.values()))


@ca("v861 (anh Việt 16/12): ngày chi của lô lấy theo ngày tạo lệnh trên MB, không theo ngày tải tệp; chưa có bảng thì thân ghi nhận lấy ngày sao kê")
def _ngay_tao_lenh():
	b = lc.doc_bang_lo(BANG_GIA)
	la("đọc ngày khởi tạo, không lấy ngày phê duyệt", b["ngay_tao"], "2026-12-15")
	la("không có dòng ngày thì rỗng", lc.doc_bang_lo(BANG_GIA.replace("Date of creating", "Date of x"))["ngay_tao"], "")
	la("có bảng: ngày tạo lệnh", lc.ngay_chi_lo({"ngay_tao": "2026-12-15"}), "2026-12-15")
	la("chưa có bảng: để thân ghi nhận lấy ngày sao kê (v858)", (lc.ngay_chi_lo({}), lc.ngay_chi_lo(None)), (None, None))


@ca("v861 lô chi (Codex #815): thẻ Kết quả chuyển từ MB vẽ thật, tóm tắt hai dòng, danh sách đủ bấm mới mở, nằm dưới nút (hanh_vi/the_mb_861.js)")
def _the_mb():
	r = subprocess.run(["node", os.path.join(GOI, "khung", "kiem_thu", "hanh_vi", "the_mb_861.js")],
		capture_output=True, text=True, timeout=120)
	dung("bộ hành vi chạy đạt:\n" + (r.stdout + r.stderr)[-1500:], r.returncode == 0)
	dung("đủ 3 ca", "3 ca đạt, 0 ca hỏng" in r.stdout)
