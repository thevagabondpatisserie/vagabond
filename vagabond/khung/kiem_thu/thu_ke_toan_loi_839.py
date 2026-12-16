# -*- coding: utf-8 -*-
"""v839: ba lỗi chị Dung (Kế toán) báo ngày 16/12/2026. Dữ liệu trong ca là dữ liệu GIẢ.

1. Việc cần làm còn 34 phiếu Tặng quà khách VIP của đợt Trung thu (hạn 25/09) vì đợt chưa ai
   bấm đóng. Đợt quá hạn hơn 7 ngày nay chỉ còn một dòng nhắc đóng đợt.
2. Sao kê ghi "VAGABOND1" cho tài khoản ảo mặc định; kế toán không biết của D1 hay Sales. Màn Sao
   kê chưa có chứng từ nay ghi rõ đơn web và tài khoản ảo của khoản tiền.
3. Một tờ HĐĐT mang ô địa chỉ là nguyên dòng ghi chú "[HOÁ ĐƠN] MST ... · mail , Việt Nam". Trang
   đặt bánh thôi ghi địa chỉ, email vào dòng ghi chú; ô địa chỉ lẫn ghi chú bị chặn khi lưu và
   khi xuất.
"""

import json
import os
import subprocess

from vagabond import hoa_don_vat
from vagabond import tien_chua_chung_tu as tcc
from vagabond import viec_tang_qua_thuan as vtq
from vagabond.khung.kiem_thu.nen import ca, dung, la

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# Dòng ghi chú kiểu cũ của trang đặt bánh khi khách bỏ trống email (dữ liệu giả cùng dạng).
DONG_CU = "[HOÁ ĐƠN] MST 0300000001 · CÔNG TY CỔ PHẦN MẪU THỬ · 1 Đường Mẫu, Phường Mẫu, TP Hồ Chí Minh · mail "
DIA_CHI_DUNG = "1 Đường Mẫu, Phường Mẫu, TP Hồ Chí Minh"

# Luật nhận "dòng địa chỉ" của kịch bản nạp hoá đơn trên Desk (chép từ
# du_lieu/minvoice_nap_20260907.txt, dòng 26 và 90-98): dòng không có nhãn, có dấu phẩy,
# không có "@", và mở đầu bằng số hoặc chứa một từ địa danh.
DAU_DC = ['đường', 'duong', 'phường', 'phuong', 'quận', 'quan', 'thành phố', 'thanh pho', 'tp ', 'tp.',
	'tỉnh', 'tinh', 'xã ', 'huyện', 'huyen', 'số ', 'lô ', 'kcn', 'ấp ', 'khu ', 'ngõ', 'hẻm']


def _kich_ban_lay_lam_dia_chi(dong):
	s = dong.strip()
	low = s.lower()
	if not s or "," not in s or "@" in s:
		return False
	return s[0].isdigit() or any(t in low for t in DAU_DC)


@ca("v839 kịch bản nạp hoá đơn: dòng ghi chú cũ (email trống) bị lấy làm địa chỉ, dòng mới thì không")
def _kich_ban():
	dung("bản sao kịch bản trên Desk còn đúng luật đang chép",
		"(',' in s) and ('@' not in s)" in open(os.path.join(GOC, "vagabond", "khung", "kiem_thu", "du_lieu",
			"minvoice_nap_20260907.txt"), encoding="utf-8").read())
	dung("dòng cũ: kịch bản lấy NGUYÊN DÒNG làm địa chỉ (lỗi tờ 30908)", _kich_ban_lay_lam_dia_chi(DONG_CU))
	ma = """import * as T from './vagabond/public/web_vue/kho/thuan.js';
const ds = JSON.parse(process.argv[1]);
console.log(JSON.stringify(ds.map(v => T.dongHoaDonGhiChu(v))));
"""
	vat = [
		{"tax_code": "0300000001", "name": "CÔNG TY CỔ PHẦN MẪU THỬ", "address": DIA_CHI_DUNG, "email": ""},
		{"tax_code": "0300000001", "name": "CÔNG TY TNHH MẪU", "address": "Số 2, Phường Mẫu", "email": "a@mau.vn"},
		{"tax_code": "03-0000-0001", "name": "  CÔNG TY   MẪU  ", "address": "", "email": ""},
		{"tax_code": "", "name": "Không mã", "address": DIA_CHI_DUNG, "email": ""},
		None,
		# Codex #812: tên có chữ khớp dấu địa danh ("QUANG" chứa "quan") hay có dấu phẩy.
		{"tax_code": "0300000001", "name": "CÔNG TY TNHH MẪU QUANG", "address": "", "email": ""},
		{"tax_code": "0300000001", "name": "CÔNG TY CỔ PHẦN MẪU, CHI NHÁNH QUẬN MẪU", "address": "", "email": ""},
	]
	r = subprocess.run(["node", "--input-type=module", "-e", ma, json.dumps(vat)], cwd=GOC,
		capture_output=True, text=True, timeout=60)
	la("node chạy được: " + r.stderr[-600:], r.returncode, 0)
	ra = json.loads(r.stdout.strip().splitlines()[-1])
	for d in ra[:3] + ra[5:]:
		dung("dòng mới không có địa chỉ: %s" % d, "Phường" not in d and "Đường" not in d and "Số 2" not in d)
		dung("dòng mới không có email: %s" % d, "@" not in d and "· mail" not in d)
		dung("kịch bản không lấy dòng mới làm địa chỉ: %s" % d, not _kich_ban_lay_lam_dia_chi(d))
		dung("dòng mới vẫn có MST cho Sales đọc: %s" % d, "MST 0300000001" in d)
		dung("dòng mới không có dấu phẩy nào, tên gì cũng không khớp nhánh địa chỉ: %s" % d, "," not in d)
	la("tên gọn khoảng trắng", ra[2], "[HOÁ ĐƠN] MST 0300000001 · CÔNG TY MẪU (địa chỉ và email ở mục hoá đơn của đơn)")
	la("không MST thì không có dòng", ra[3:5], ["", ""])
	src = open(os.path.join(GOC, "vagabond", "public", "web_vue", "banh", "kho-banh.js"), encoding="utf-8").read()
	dung("trang đặt bánh dùng đúng hàm (một nguồn)", "T.dongHoaDonGhiChu(vat)" in src and "· mail ${vat.email}" not in src)


@ca("v839 ô địa chỉ lẫn dòng ghi chú: nhận ra mọi cách viết, không bắt nhầm địa chỉ thật")
def _dia_chi_lan():
	sai = [DONG_CU + ", Việt Nam", "[HÓA ĐƠN] x", "[HOA DON] MST 0300000001", "MST: 0300000001 - 1 Đường Mẫu",
		"1 Đường Mẫu · mail , Việt Nam", "mail ketoan@mau.vn, Phường Mẫu"]
	dung_ = [DIA_CHI_DUNG + ", Việt Nam", "Tầng 3, Toà Email Tower, Quận 1", "Lô 6-8 KCN Mẫu, Phường Mẫu",
		"Số 12 Đường Mail Mẫu Không Dấu Cách", "", None, "Phòng MST 01, Tầng 2", "Hẻm 5 Đường Hóa Đơn"]
	for x in sai:
		dung("bắt: %r" % x, hoa_don_vat.dia_chi_lan_ghi_chu(x))
	for x in dung_:
		dung("không bắt nhầm: %r" % (x,), not hoa_don_vat.dia_chi_lan_ghi_chu(x))


@ca("v839 cửa xuất HĐĐT (minvoice_an_toan.nguoi_mua) chặn ô địa chỉ lẫn ghi chú, tờ đúng vẫn qua")
def _cua_xuat():
	from vagabond import minvoice_an_toan as m

	si = {"vgb_xhd_ten": "CÔNG TY CỔ PHẦN MẪU THỬ", "vgb_xhd_mst": "0300000001",
		"vgb_xhd_dia_chi": DONG_CU + ", Việt Nam", "vgb_xhd_email": ""}
	try:
		m.nguoi_mua(si)
		loi = ""
	except ValueError as e:
		loi = str(e)
	la("tờ lẫn ghi chú bị chặn bằng câu việc cần làm", loi, hoa_don_vat.LOI_DIA_CHI_LAN)
	ok = m.nguoi_mua(dict(si, vgb_xhd_dia_chi=DIA_CHI_DUNG + ", Việt Nam"))
	la("tờ đúng vẫn ra địa chỉ", ok["inv_buyerAddressLine"], DIA_CHI_DUNG + ", Việt Nam")
	src = open(os.path.join(GOC, "vagabond", "ban_hang.py"), encoding="utf-8").read()
	# Mọi cửa người gõ (luu_xhd, xhd_khach_luu qua _chan_dia_chi_khong_chu; tao_don_tay; pos_sua_don) và
	# đường xuất riêng xuat_hoa_don_dien_tu đều gọi cùng một phép.
	la("số chỗ gọi phép chặn trong ban_hang", src.count("_chan_dia_chi_lan("), 4)
	dung("xuat_hoa_don_dien_tu chặn", "hoa_don_vat.dia_chi_lan_ghi_chu(dc_mua)" in src)


DOT = {
	"TT": {"ten_dot": "Trung thu mẫu", "den_ngay": "2026-09-25"},
	"GS": {"ten_dot": "Giáng sinh mẫu", "den_ngay": "2026-12-24"},
	"MOI": {"ten_dot": "Đợt vừa hết hạn", "den_ngay": "2026-12-12"},
	"KHONG_HAN": {"ten_dot": "Đợt không ngày", "den_ngay": None},
}


def _p(ma, dot, lh="Chua lien he", tang="Chua tang", cua="ql@mau.vn", lam=""):
	return {"name": ma, "dot": dot, "ten_khach": "Khách " + ma, "tt_lien_he": lh, "tt_tang": tang,
		"khach_cua": cua, "nguoi_lam": lam}


@ca("v839 Việc cần làm: đợt tặng quà quên đóng quá 7 ngày chỉ còn MỘT dòng nhắc đóng đợt")
def _dot_qua_han():
	phieu = [_p("TQ%02d" % i, "TT") for i in range(25)] + \
		[_p("TQ-XONG", "TT", "Da lien he", "Da tang"), _p("TQ-DA-GOI", "TT", "Da lien he"),
		_p("GS1", "GS"), _p("GS2", "GS", "Khach xac nhan"), _p("MOI1", "MOI"), _p("KH1", "KHONG_HAN"),
		_p("NGOAI", "DOT_DA_DONG")]
	ra = vtq.gom(phieu, DOT, "2026-12-16", "ql@mau.vn", True)
	dong_tt = [x for x in ra if x.get("ma") == "TT"]
	la("đợt Trung thu: đúng một dòng", len(dong_tt), 1)
	la("dòng nhắc đếm 26 phiếu chưa xong (25 chưa gọi + 1 đã gọi chưa tặng)", dong_tt[0]["phu"],
		"Trung thu mẫu - còn 26 phiếu chưa xong, mở đợt để đóng")
	la("dòng nhắc mang cờ mở màn đợt", dong_tt[0]["la_dot"], 1)
	la("dòng nhắc trễ hẹn", dong_tt[0]["tt"], "tre_hen")
	dung("không còn phiếu TQ nào của đợt quá hạn", not [x for x in ra if str(x["ma"]).startswith("TQ")])
	ma = sorted(x["ma"] for x in ra if not x.get("la_dot"))
	la("đợt đang chạy, đợt mới quá hạn 4 ngày, đợt không ngày vẫn đổ từng phiếu", ma, ["GS1", "GS2", "KH1", "MOI1"])
	la("phiếu đợt quá hạn dưới 7 ngày vẫn trễ hẹn", [x["tt"] for x in ra if x["ma"] == "MOI1"], ["tre_hen"])
	la("phiếu đợt chưa tới hạn giữ trạng thái", {x["ma"]: x["tt"] for x in ra if x["ma"] in ("GS1", "GS2")},
		{"GS1": "chua_lien_he", "GS2": "chua_tang"})
	la("đúng mốc 7 ngày: còn đổ phiếu", vtq.het_han("2026-12-09", "2026-12-16"), False)
	la("ngày thứ 8: hết hạn", vtq.het_han("2026-12-08", "2026-12-16"), True)
	la("cuối tháng 2 qua tháng 3", vtq.het_han("2027-02-28", "2027-03-08"), True)
	la("đợt xong hết thì không có dòng nhắc", vtq.gom([_p("X", "TT", "Da lien he", "Da tang")], DOT, "2026-12-16", "a", True), [])


@ca("v839 Việc cần làm: dòng nhắc đóng đợt theo đúng phạm vi người xem như phiếu")
def _pham_vi():
	phieu = [_p("A", "TT", cua="sales1@mau.vn"), _p("B", "TT", cua=""), _p("C", "TT", cua="sales2@mau.vn")]
	ra = vtq.gom(phieu, DOT, "2026-12-16", "sales1@mau.vn", False)
	la("người thường chỉ đếm phiếu của mình", [x["phu"] for x in ra], ["Trung thu mẫu - còn 1 phiếu chưa xong, mở đợt để đóng"])
	la("người khác không có phiếu thì không thấy gì", vtq.gom(phieu, DOT, "2026-12-16", "kho@mau.vn", False), [])
	ra = vtq.gom(phieu, DOT, "2026-12-16", "ql@mau.vn", True)
	la("quản lý đếm cả phiếu vô chủ", [x["phu"] for x in ra], ["Trung thu mẫu - còn 3 phiếu chưa xong, mở đợt để đóng"])
	la("hơn 200 phiếu (đã bỏ trần đọc) vẫn một dòng", len(vtq.gom([_p("P%d" % i, "TT") for i in range(450)], DOT,
		"2026-12-16", "ql@mau.vn", True)), 1)
	src = open(os.path.join(GOC, "vagabond", "viec_can_lam.py"), encoding="utf-8").read()
	dung("viec_can_lam dùng phép thuần (một nguồn)", "vtq.gom(phieu, dot, nowdate(), nguoi, rong_tam_mat)" in src)


VA = [{"dau": "Q0000MAU01", "khoa": "@diem:A", "nhan": "Điểm Mẫu A"},
	{"dau": "Q0000MAU00", "khoa": "@mac_dinh", "nhan": "Tài khoản ảo chung (đơn web, điểm chưa khai riêng)"}]


@ca("v839 Sao kê chưa có chứng từ: ghi rõ đơn web và tài khoản ảo thay cho chữ ngân hàng tự đặt")
def _nguon_tien():
	mo = "Q0000MAU00  VAGABOND1 1  S11111O100001T DW261200001 FT00000000/000000"
	la("đơn web trên tài khoản chung", tcc.nguon_tien(mo, VA),
		"Đơn web DW-2612-00001 · Tài khoản ảo chung (đơn web, điểm chưa khai riêng)")
	la("điểm có tài khoản riêng", tcc.nguon_tien("Q0000MAU01 VAGABOND A QR 1 Ma GD", VA), "Điểm Mẫu A")
	la("mã DW có gạch", tcc.nguon_tien("chuyen DW-2612-00002", VA), "Đơn web DW-2612-00002")
	la("không nhận ra gì", tcc.nguon_tien("CONG TY MAU TRA NO", VA), "")
	la("không có bảng", tcc.nguon_tien("DW261200003", None), "Đơn web DW-2612-00003")
	la("số dài hơn không nhận nhầm", tcc.nguon_tien("DW2612000039", None), "")
	g = {"ten": "BT-1", "tk": "MB-MAU", "mo_ta": mo, "ngay": "2026-12-14"}
	r = tcc.dong_man(g, "vao", 814000, None, None, VA)
	la("dòng màn mang nguon_tien", r["nguon_tien"], "Đơn web DW-2612-00001 · Tài khoản ảo chung (đơn web, điểm chưa khai riêng)")
	la("tiền ra không gắn", tcc.dong_man(g, "ra", 1, None, None, VA)["nguon_tien"], "")
	la("gọi kiểu cũ vẫn chạy", tcc.dong_man(g, "vao", 1)["nguon_tien"], "Đơn web DW-2612-00001")
	ds = tcc.loc_man([r], tu_khoa="tài khoản ảo chung")
	la("ô tìm tìm được theo nguồn tiền", len(ds["rows"]), 1)
	src = open(os.path.join(GOC, "vagabond", "doi_soat_ck.py"), encoding="utf-8").read()
	dung("nhãn tài khoản mặc định là một hằng", '"nhan": NHAN_MAC_DINH' in src and "Tài khoản ảo mặc định" not in src)


@ca("v839 Codex #812: chạy thật mã màn (bấm dòng nhắc đóng đợt mở màn đợt; Sao kê vẽ dòng nguồn tiền)")
def _hanh_vi_man():
	r = subprocess.run(["node", os.path.join(GOC, "vagabond", "khung", "kiem_thu", "hanh_vi", "viec_dot_tang_839.js")],
		cwd=GOC, capture_output=True, text=True, timeout=60)
	la("ca hành vi node đạt: " + (r.stdout + r.stderr)[-800:], r.returncode, 0)
	dung("đủ 5 ca", "5 ca dat, 0 ca hong" in r.stdout)
