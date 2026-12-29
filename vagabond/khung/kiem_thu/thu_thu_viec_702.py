"""Ca kiểm v702: đánh giá thử việc, báo Phòng Nhân sự ký hợp đồng, ô Nhân viên (nhân sự đợt 1c).

Anh Việt chốt 30/11/2026: trưởng bộ phận chấm, Kế toán hoặc giám đốc duyệt (một người là đủ),
duyệt xong xem trước email rồi Gửi Phòng Nhân sự; Phòng Nhân sự bấm Đã ký hợp đồng (chưa có
tài khoản thì Kế toán, giám đốc ghi nhận thay). Kết quả chỉ Đạt hoặc Không đạt (luật cho thử
việc một lần, không gia hạn). Dữ liệu trong ca là dữ liệu giả.
"""

import ast
import json
import re
import subprocess
import sys
import types
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, la, nem
from vagabond import thu_viec as tv
from vagabond import onboard as ob

GOC = Path(__file__).resolve().parents[3]
TC = list(tv.TIEU_CHI_MAC_DINH)


def _diem(*so):
	return [{"ten": t, "diem": d} for t, d in zip(TC, so)]


@ca("v702 cài đặt Thử việc: trống là mặc định (7 ngày, 5 tiêu chí), 0 ngày là 0, tiêu chí bỏ dòng trống và trùng, quá 8 bị chặn")
def _cai_dat():
	la("mặc định", tv.lay_cai_dat({}), {"nhac_danh_gia_tv": 7, "tieu_chi": TC})
	la("0 ngày giữ nguyên", tv.lay_cai_dat({"nhac_danh_gia_tv": 0})["nhac_danh_gia_tv"], 0)
	la("tiêu chí riêng", tv.lay_cai_dat({"tieu_chi_tv": "Tay nghề\n\n  Đúng giờ \ntay nghề"})["tieu_chi"], ["Tay nghề", "Đúng giờ"])
	la("ô không gửi thì giữ", tv.kiem_cai_dat({}), ("", {}))
	la("gửi rỗng là về mặc định", tv.kiem_cai_dat({"nhac_danh_gia_tv": "", "tieu_chi_tv": " \n "}), ("", {"nhac_danh_gia_tv": None, "tieu_chi_tv": None}))
	la("0 là 0", tv.kiem_cai_dat({"nhac_danh_gia_tv": "0"})[1], {"nhac_danh_gia_tv": 0})
	for v in ("31", "-1", "2.5", "abc"):
		dung("chặn %s ngày" % v, bool(tv.kiem_cai_dat({"nhac_danh_gia_tv": v})[0]))
	dung("chặn 9 tiêu chí", "Tối đa 8" in tv.kiem_cai_dat({"tieu_chi_tv": "\n".join("TC %d" % i for i in range(9))})[0])
	la("8 tiêu chí được", len(tv.kiem_cai_dat({"tieu_chi_tv": "\n".join("TC %d" % i for i in range(8))})[1]["tieu_chi_tv"].split("\n")), 8)
	# Ô số của nhóm Thử việc đi cùng luật da_cai với hai nhóm kia (Frappe ghi sẵn 0 lúc migrate).
	la("ô số cùng luật da_cai", set(ob.SO_CAI_DAT_TV), set(tv.MAC_DINH))
	tho = ob.doc_cai_dat([("nhac_danh_gia_tv", "0"), ("tieu_chi_tv", ""), ("da_cai", "[]")])
	la("0 chưa lưu qua màn là chưa điền", (tho["nhac_danh_gia_tv"], tho["tieu_chi_tv"]), (None, None))
	tho = ob.doc_cai_dat([("nhac_danh_gia_tv", "0"), ("da_cai", json.dumps(["nhac_danh_gia_tv"]))])
	la("0 đã lưu qua màn là 0", tv.lay_cai_dat(tho)["nhac_danh_gia_tv"], 0)


@ca("v702 mốc ngày: tạo phiếu khi còn đúng số ngày nhắc (hoặc đã qua); quá ngày hết thử việc là quá hạn; còn tới 3 ngày là sắp hạn")
def _moc():
	het = "2027-01-31"
	la("trước 8 ngày chưa tạo, trước 7 ngày tạo", [tv.den_han_tao(het, 7, d) for d in ("2027-01-23", "2027-01-24")], [False, True])
	la("0 ngày: tạo đúng ngày hết", [tv.den_han_tao(het, 0, d) for d in ("2027-01-30", "2027-01-31")], [False, True])
	la("quá ngày vẫn tạo (phiếu cũ sót)", tv.den_han_tao(het, 7, "2027-03-01"), True)
	la("không ngày hết thì không tạo", tv.den_han_tao(None, 7, "2027-01-31"), False)
	la("cuối tháng 2 năm thường", tv.den_han_tao("2027-03-01", 1, "2027-02-28"), True)
	la("hạn", [tv.han_danh_gia(het, d)[0] for d in ("2027-01-20", "2027-01-28", "2027-01-31", "2027-02-01")],
		["cho_lam", "sap_han", "sap_han", "qua_han"])
	dung("câu quá hạn có số ngày", "quá 2 ngày" in tv.han_danh_gia(het, "2027-02-02")[1])
	la("ngày sau hết thử việc qua năm", tv.ngay_sau("2026-12-31"), "2027-01-01")


@ca("v702 phiếu: lưu nháp cho thiếu; gửi duyệt phải chấm đủ, chọn kết quả, có ngày và lương; nhận xét bắt buộc khi Không đạt hoặc có tiêu chí dưới 3")
def _phieu():
	loi, gt = tv.chuan_phieu({"diem": _diem(4)}, TC)
	la("nháp được", loi, "")
	la("điểm thiếu để trống", [x["diem"] for x in gt["diem"]], [4, None, None, None, None])
	dung("gửi khi thiếu điểm bị chặn", "Còn thiếu" in tv.chuan_phieu({"diem": _diem(4)}, TC, gui=True)[0])
	du = {"diem": _diem(4, 4, 3, 5, 4)}
	dung("chưa chọn kết quả", "Đạt hoặc Không đạt" in tv.chuan_phieu(du, TC, gui=True)[0])
	du["ket_qua"] = "Đạt"
	dung("Đạt cần ngày hợp đồng", "ngày bắt đầu hợp đồng" in tv.chuan_phieu(du, TC, gui=True)[0])
	du["ngay_chinh_thuc"] = "2027-02-01"
	dung("Đạt cần lương", "lương chính thức" in tv.chuan_phieu(du, TC, gui=True)[0])
	du["luong_chinh_thuc"] = "7500000"
	loi, gt = tv.chuan_phieu(du, TC, "2026-12-01", gui=True)
	la("đủ thì gửi được", loi, "")
	la("thời hạn mặc định", gt["thoi_han_hd"], "Theo Phòng Nhân sự")
	dung("ngày hợp đồng không trước ngày vào", bool(tv.chuan_phieu(dict(du, ngay_chinh_thuc="2026-12-01"), TC, "2026-12-01", gui=True)[0]))
	thap = dict(du, diem=_diem(4, 2, 3, 5, 4))
	dung("có tiêu chí 2 điểm cần nhận xét", "nhận xét" in tv.chuan_phieu(thap, TC, gui=True)[0])
	la("ghi nhận xét thì được", tv.chuan_phieu(dict(thap, nhan_xet="Hay đi trễ đầu ca"), TC, gui=True)[0], "")
	kd = {"diem": _diem(2, 2, 3, 3, 2), "ket_qua": "Không đạt", "ngay_chinh_thuc": "2027-02-01", "luong_chinh_thuc": 7500000}
	dung("Không đạt cần nhận xét", "nhận xét" in tv.chuan_phieu(kd, TC, gui=True)[0])
	kd["nhan_xet"] = "Chưa theo kịp quy trình bếp"
	dung("Không đạt cần ngày làm cuối", "ngày làm việc cuối" in tv.chuan_phieu(kd, TC, gui=True)[0])
	kd["ngay_lam_cuoi"] = "2027-01-31"
	loi, gt = tv.chuan_phieu(kd, TC, "2026-12-01", gui=True)
	la("Không đạt đủ thì được", loi, "")
	la("Không đạt không giữ ngày hợp đồng chính thức", gt["ngay_chinh_thuc"], None)
	la("Đạt không giữ ngày làm cuối", tv.chuan_phieu(dict(du, ngay_lam_cuoi="2027-01-31"), TC)[1]["ngay_lam_cuoi"], None)
	for sai in ({"diem": [{"ten": TC[0], "diem": 6}]}, {"diem": [{"ten": TC[0], "diem": "x"}]}, {"ket_qua": "Kéo dài"},
			{"thoi_han_hd": "60 tháng"}, {"luong_chinh_thuc": "-1"}, {"ngay_chinh_thuc": "31/01/2027"}, {"phu_cap": 500000}):
		dung("chặn %s" % sai, bool(tv.chuan_phieu(sai, TC)[0]))
	la("không có kéo dài thử việc", tv.KET_QUA, ("Đạt", "Không đạt"))
	la("điểm trung bình", (tv.diem_tb(_diem(4, 4, 3, 5, 4)), tv.diem_tb(_diem(5)), tv.diem_tb([])), (4.0, 5.0, None))
	la("điểm theo tên, đổi thứ tự không lệch", tv.chuan_diem([{"ten": TC[1], "diem": 2}, {"ten": TC[0], "diem": 5}], TC[:2])[1],
		[{"ten": TC[0], "diem": 5}, {"ten": TC[1], "diem": 2}])
	la("so đổi ô vào email: 7500000 và 7500000.0 là một", tv.doi_khoa({"luong_chinh_thuc": 7500000, "ket_qua": "Đạt"},
		{"luong_chinh_thuc": "7500000.0", "ket_qua": "Đạt"}), [])
	la("đổi lương thì biết", tv.doi_khoa({"luong_chinh_thuc": 7500000}, {"luong_chinh_thuc": 8000000}), ["luong_chinh_thuc"])


@ca("v702 bước và quyền: người chấm lưu và gửi; Kế toán, giám đốc duyệt và gửi Phòng Nhân sự; có tài khoản Phòng Nhân sự thì chỉ họ xác nhận, chưa có thì Kế toán, giám đốc ghi nhận thay")
def _buoc():
	KT, PNS, BEP = {"Accounts Manager"}, {tv.VAI_PNS}, {"Bếp trưởng"}
	k = tv.kiem_viec
	la("người chấm lưu nháp", k(tv.CHO_DG, "luu", BEP, True, False), ("", tv.CHO_DG))
	la("người chấm gửi duyệt", k(tv.CHO_DG, "gui_duyet", BEP, True, False), ("", tv.CHO_DUYET))
	dung("người ngoài không chấm", bool(k(tv.CHO_DG, "luu", BEP, False, False)[0]))
	dung("đã gửi duyệt thì không lưu nháp", bool(k(tv.CHO_DUYET, "luu", BEP, True, False)[0]))
	la("đã gửi duyệt thì gửi duyệt lại được", k(tv.DA_DUYET, "gui_duyet", BEP, True, False), ("", tv.CHO_DUYET))
	dung("đã gửi Phòng Nhân sự thì khoá", bool(k(tv.DA_GUI, "gui_duyet", KT, True, False)[0]))
	dung("bếp không duyệt", bool(k(tv.CHO_DUYET, "duyet", BEP, True, False)[0]))
	la("Kế toán duyệt", k(tv.CHO_DUYET, "duyet", KT, True, False), ("", tv.DA_DUYET))
	la("Kế toán trả lại", k(tv.CHO_DUYET, "tra_lai", KT, True, False), ("", tv.TRA_LAI))
	dung("chưa duyệt thì không gửi", bool(k(tv.CHO_DUYET, "gui", KT, True, False)[0]))
	dung("người chấm không gửi Phòng Nhân sự", bool(k(tv.DA_DUYET, "gui", BEP, True, False)[0]))
	la("Kế toán gửi", k(tv.DA_DUYET, "gui", KT, True, False), ("", tv.DA_GUI))
	la("chưa có tài khoản: Kế toán ghi nhận thay", k(tv.DA_GUI, "pns_xong", KT, True, False), ("", tv.HOAN_TAT))
	dung("có tài khoản: Kế toán không bấm thay", bool(k(tv.DA_GUI, "pns_xong", KT, True, True)[0]))
	la("có tài khoản: Phòng Nhân sự xác nhận", k(tv.DA_GUI, "pns_xong", PNS, False, True), ("", tv.HOAN_TAT))
	la("Phòng Nhân sự trả lại về người chấm", k(tv.DA_GUI, "pns_tra_lai", PNS, False, True), ("", tv.TRA_LAI))
	dung("Phòng Nhân sự không xác nhận khi chưa gửi", bool(k(tv.DA_DUYET, "pns_xong", PNS, False, True)[0]))
	la("bấm hai lần: lần sau thấy màn mới", [tv.da_xu_ly_truoc("duyet", tv.DA_GUI), tv.da_xu_ly_truoc("gui", tv.DA_GUI),
		tv.da_xu_ly_truoc("pns_xong", tv.HOAN_TAT), tv.da_xu_ly_truoc("gui", tv.DA_DUYET)], [True, True, True, False])
	for t in tv.TRANG_THAI:
		for kq in tv.KET_QUA:
			chu, mau = tv.nhan(t, kq)
			dung("nhãn %s gọn (%s)" % (t, chu), 0 < len(chu) <= 17 and mau in "rybgx")
	la("chờ đánh giá quá ngày là đỏ", tv.nhan(tv.CHO_DG, "", "2027-01-31", "2027-02-01"), ("Quá hạn đánh giá", "r"))


@ca("v702 email Phòng Nhân sự: Đạt ghi ngày hợp đồng, lương, thời hạn; Không đạt ghi ngày làm cuối; không gửi điểm và nhận xét")
def _email():
	p = {"ho_ten": "Lê Văn Mẫu", "ten_bo_phan": "Bếp bánh", "truong_bo_phan": "Bếp trưởng", "ngay_bat_dau": "2026-12-01",
		"het_thu_viec": "2027-01-31", "ket_qua": "Đạt", "ngay_chinh_thuc": "2027-02-01", "luong_chinh_thuc": 7500000,
		"ten_phu_cap": "Xe máy cá nhân", "phu_cap": 300000, "thoi_han_hd": "12 tháng", "nhan_xet": "BÍ MẬT NỘI BỘ",
		"diem": _diem(4, 4, 3, 5, 4)}
	td, than = tv.van_ban(p)
	la("tiêu đề Đạt", td, "Ký hợp đồng chính thức: Lê Văn Mẫu, từ 01/02/2027")
	for c in ("Kết quả thử việc: Đạt", "Ngày bắt đầu hợp đồng chính thức: 01/02/2027", "7.500.000 đ/tháng", "phụ cấp xe máy cá nhân 300.000 đ/tháng",
			"Thời hạn hợp đồng: 12 tháng", "từ 01/12/2026 tới 31/01/2027"):
		dung("có %s" % c, c in than)
	dung("không có nhận xét", "BÍ MẬT" not in than)
	dung("không có điểm", "Chuyên môn" not in than and "điểm" not in than.lower())
	p.update(ket_qua="Không đạt", ngay_lam_cuoi="2027-01-31")
	td, than = tv.van_ban(p)
	la("tiêu đề Không đạt", td, "Kết thúc thử việc: Lê Văn Mẫu, làm việc tới 31/01/2027")
	dung("Không đạt không có lương", "Lương" not in than and "Ngày làm việc cuối: 31/01/2027" in than)


@ca("v702 ô Nhân viên: nghỉ việc, chính thức, thử việc và quá hạn đánh giá xếp đúng nhóm, chip có chữ")
def _nv():
	hn = "2027-02-05"
	la("nghỉ", tv.trang_thai_nv("Left", "2027-01-31", None, "", "", hn)[:3], ("nghi", "Đã nghỉ", "x"))
	la("không đạt đã xong là nghỉ", tv.trang_thai_nv("Active", "2027-01-31", None, tv.HOAN_TAT, tv.KHONG_DAT, hn)[0], "nghi")
	la("có ngày chính thức", tv.trang_thai_nv("Active", "2027-01-31", "2027-02-01", "", "", hn)[:3], ("chinh_thuc", "Chính thức", "g"))
	la("đạt đã ký mà chưa có hồ sơ Nhân viên", tv.trang_thai_nv("", "2027-01-31", None, tv.HOAN_TAT, tv.DAT, hn)[0], "chinh_thuc")
	la("thử việc còn hạn", tv.trang_thai_nv("", "2027-03-01", None, "", "", hn)[:3], ("thu_viec", "Thử việc", "y"))
	la("quá hạn chưa có phiếu", tv.trang_thai_nv("", "2027-01-31", None, "", "", hn)[:3], ("thu_viec", "Quá hạn đánh giá", "r"))
	la("quá hạn mà đã gửi duyệt thì theo phiếu", tv.trang_thai_nv("", "2027-01-31", None, tv.CHO_DUYET, tv.DAT, hn)[1], "Chờ duyệt")
	la("không thử việc là chính thức", tv.trang_thai_nv("Active", None, None, "", "", hn)[0], "chinh_thuc")


def _vcl_nen(vai, co_phieu):
	from vagabond import viec_can_lam as vcl
	bh = types.ModuleType("vagabond.ban_hang")
	bh.QUYEN_BAN_HANG = {"System Manager", "Sales User"}

	class ChanBH(Exception):
		pass

	def _kq():
		raise ChanBH("chưa được cấp quyền")
	bh._kiem_quyen = _kq
	goi = []

	def gom(ten, ra):
		def f(*a, **k):
			goi.append(ten)
			return ra
		return f

	def exists(dt, loc):
		return co_phieu and dt == tv.DT and loc.get("nguoi_dung") is None and loc.get("nguoi_danh_gia") == "bep@example.com"
	fr = NS(session=NS(user="bep@example.com"), get_roles=lambda *a: list(vai), log_error=lambda *a, **k: None, get_traceback=lambda: "",
		get_all=lambda *a, **k: [], db=NS(get_value=lambda *a, **k: None, exists=exists))
	return vcl, bh, ChanBH, goi, gom, fr


@ca("v702 Việc cần làm: trưởng bộ phận không vai bán hàng vẫn thấy phiếu thử việc của mình; nhãn có chữ; ai cũng thấy loại theo người")
def _vcl():
	import vagabond
	from vagabond import ho_so_nhan_su as hs
	vcl, bh, ChanBH, goi, gom, fr = _vcl_nen(["Bếp trưởng"], True)
	dong = [{"loai": "thu_viec", "ma": "DGTV-1", "nhom": "Đánh giá thử việc", "phu": "", "ngay": "2027-01-31", "tt": "qua_han"}]
	with patch.dict(sys.modules, {"vagabond.ban_hang": bh}), patch.object(vagabond, "ban_hang", bh, create=True), \
			patch.object(vcl, "frappe", fr), patch.object(hs, "frappe", fr), patch.object(tv, "frappe", fr), \
			patch.object(vcl, "_viec_goi_y", gom("goi_y", [])), patch.object(vcl, "_viec_ho_so_nv", gom("ho_so_nv", [])), \
			patch.object(vcl, "_viec_thu_viec", gom("thu_viec", dong)), patch.object(vcl, "_viec_onboard", gom("onboard", [])), \
			patch.object(vcl, "_viec_kiem_ke", gom("kiem_ke", [])):
		kq = vcl.danh_sach()
		la("thấy phiếu thử việc", [x["ma"] for x in kq["ds"]], ["DGTV-1"])
		la("nhãn quá hạn có chữ", kq["ds"][0]["nhan_tt"], "quá hẹn")
		dung("không chạy nguồn khác", "kiem_ke" not in goi)
	vcl, bh, ChanBH, goi, gom, fr = _vcl_nen(["Bếp trưởng"], False)
	with patch.dict(sys.modules, {"vagabond.ban_hang": bh}), patch.object(vagabond, "ban_hang", bh, create=True), \
			patch.object(vcl, "frappe", fr), patch.object(hs, "frappe", fr), patch.object(tv, "frappe", fr), \
			patch.object(vcl, "_viec_goi_y", gom("goi_y", [])):
		nem("không phiếu, không vai: vẫn chặn", lambda: vcl.danh_sach(), ChanBH)
	ma = set(re.findall(r'"(cho_[a-z]+|tra_lai|sap_han|qua_han)"', (GOC / "vagabond" / "thu_viec.py").read_text(encoding="utf-8"))) | {"cho_lam"}
	la("mọi mã trạng thái có chữ và màu", sorted(m for m in ma if m not in vcl.NHAN_TT or m not in vcl.MAU_TT), [])
	dung("có loại đánh giá thử việc", any(k == "thu_viec" for k, _t, _i in vcl.LOAI_PHIEU))
	dung("ai cũng thấy loại theo người", vcl.thay_duoc("thu_viec", set()) and vcl.thay_duoc("thu_viec", {"Giám đốc"}))


@ca("v702 doctype: chỉ quản trị đọc trên Desk, không lưu lịch sử sửa (có lương), mỗi onboard một phiếu, mọi đường ghi ngoài app bị chặn")
def _doctype():
	d = json.loads((GOC / "vagabond" / "vagabond" / "doctype" / "vagabond_danh_gia_thu_viec" / "vagabond_danh_gia_thu_viec.json").read_text(encoding="utf-8"))
	la("tên", d["name"], tv.DT)
	la("chỉ System Manager", [p["role"] for p in d["permissions"]], ["System Manager"])
	la("không lưu Version", d["track_changes"], 0)
	o = {f["fieldname"]: f for f in d["fields"]}
	dung("mỗi onboard một phiếu", o["onboard"].get("unique") == 1)
	la("thứ tự trường khớp", d["field_order"], [f["fieldname"] for f in d["fields"]])
	la("trạng thái khớp mô đun", o["trang_thai"]["options"].split("\n"), list(tv.TRANG_THAI))
	mn = (GOC / "vagabond" / "thu_viec.py").read_text(encoding="utf-8")
	dung_o = set(re.findall(r'"([a-z_]+)":', mn[mn.find("def tao("):mn.find("def tao_phieu_den_han(")]))
	for k in ("onboard", "ho_ten", "het_thu_viec", "nguoi_danh_gia", "diem", "ngay_chinh_thuc", "luong_chinh_thuc", "thoi_han_hd", "ban_luu"):
		dung("tạo phiếu ghi ô %s có thật" % k, k in dung_o and k in o)
	for k in ("nguoi_gui_duyet", "luc_gui_duyet", "nguoi_duyet", "luc_duyet", "email_queue", "noi_dung_gui", "nguoi_pns", "luc_pns",
			"pns_ghi_nhan_thay", "gui_lan", "email_gui", "nhat_ky", "nhan_xet", "ket_qua", "ngay_lam_cuoi", "tra_lai_boi", "ly_do_tra_lai"):
		dung("có ô %s" % k, k in o)
	py = (GOC / "vagabond" / "vagabond" / "doctype" / "vagabond_danh_gia_thu_viec" / "vagabond_danh_gia_thu_viec.py").read_text(encoding="utf-8")
	dung("chặn ghi ngoài app", 'flags.get("vgb_thu_viec")' in py)
	cd = json.loads((GOC / "vagabond" / "vagabond" / "doctype" / "vagabond_cai_dat_nhan_su" / "vagabond_cai_dat_nhan_su.json").read_text(encoding="utf-8"))
	co = {f["fieldname"] for f in cd["fields"]}
	dung("Cài đặt nhân sự có ô nhóm Thử việc", {"nhac_danh_gia_tv", "tieu_chi_tv"} <= co)
	dung("đẩy mốc modified", cd["modified"] >= "2026-11-30")
	hk = (GOC / "vagabond" / "hooks.py").read_text(encoding="utf-8")
	dung("lịch tạo phiếu có đăng ký", "vagabond.thu_viec.tao_phieu_den_han" in hk)


@ca("v702 mọi cửa phiếu thử việc kiểm quyền xem (có lương) trước mọi lần trả màn; Employee chỉ ghi ngày chính thức hoặc nghỉ việc")
def _cua():
	mn = (GOC / "vagabond" / "thu_viec.py").read_text(encoding="utf-8")
	cay = ast.parse(mn)
	ham = {n.name: n for n in cay.body if isinstance(n, ast.FunctionDef)}
	for t in ("xem", "luu", "duyet", "tra_lai", "gui", "pns_xong", "pns_tra_lai"):
		src = ast.get_source_segment(mn, ham[t])
		goi = [m.start() for m in re.finditer(r"_kiem_xem\(|_chuyen\(", src)]
		tra = [m.start() for m in re.finditer(r"_cho_man\(|return ra\b", src)]
		dung("%s kiểm quyền" % t, bool(goi))
		dung("%s kiểm trước mọi lần trả màn" % t, not tra or min(goi) < min(tra))
	src = ast.get_source_segment(mn, ham["_chuyen"])
	dung("_chuyen kiểm xem trước xung đột và trước đã xử lý", src.find("_kiem_xem(") < src.find("_xung_dot(") < src.find("da_xu_ly_truoc("))
	src = ast.get_source_segment(mn, ham["nhan_vien"])
	dung("ô Nhân viên chặn quyền trước khi đọc", 0 <= src.find("_kiem_nv(") < src.find("_doc_nhan_vien("))
	src = ast.get_source_segment(mn, ham["danh_sach_nv"])
	for o in ("luong", "so_cccd", "so_tai_khoan", "tep", "diem", "nhan_xet"):
		dung("ô Nhân viên không đọc %s" % o, '"%s"' % o not in src)
	src = ast.get_source_segment(mn, ham["ap_cho_nhan_vien"])
	la("Employee chỉ nhận ba ô", sorted(set(re.findall(r"e\.([a-z_]+) =", src))), ["final_confirmation_date", "relieving_date", "status"])
	src = ast.get_source_segment(mn, ham["van_ban"])
	dung("email không đọc điểm, nhận xét", "diem" not in src and "nhan_xet" not in src)
	hs = (GOC / "vagabond" / "ho_so_nhan_su.py").read_text(encoding="utf-8")
	i = hs.find("def _tao_nhan_vien(")
	dung("hồ sơ Nhân viên tạo muộn vẫn nhận kết quả thử việc", "thu_viec.ap_khi_tao_nhan_vien(doc.onboard, e.name)" in hs[i:hs.find("\ndef ", i + 10)])
	src = ast.get_source_segment(mn, ham["tao_phieu_den_han"])
	dung("lịch tạo phiếu đọc đủ, không trần số dòng", "limit_page_length=0" in src and "limit_page_length=20" not in src)
	dung("một phiếu lỗi không chặn phiếu khác", "except Exception" in src)
	src = ast.get_source_segment(mn, ham["tao"])
	dung("tạo phiếu khoá dòng onboard trước khi đọc đã có chưa", src.find("for update") < src.find("get_value(DT"))


@ca("v702 điểm trung bình trên app trùng máy chủ; màn đánh giá thử việc và ô Nhân viên chạy thật trong DOM giả (hanh_vi/thu_viec_702.js)")
def _app():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/thu_viec_702.js"], cwd=GOC, capture_output=True, text=True, timeout=120)
	for dong in r.stdout.splitlines():
		print("      " + dong)
	la("node xanh", (r.returncode, r.stderr[-400:]), (0, ""))
	# Codex #636: đối chiếu MỌI dòng app in ra với máy chủ (gồm 3,25 và 8 tiêu chí), không riêng vài dòng.
	dong_tb = re.findall(r"tb ([0-9,]+) = ([0-9.]+)", r.stdout)
	dung("bảng đủ dòng (%d)" % len(dong_tb), len(dong_tb) >= 80)
	tc8 = TC + ["Tiêu chí 6", "Tiêu chí 7", "Tiêu chí 8"]
	lech = []
	for so, tb in dong_tb:
		d = [int(x) for x in so.split(",")]
		may = tv.diem_tb([{"ten": t, "diem": v} for t, v in zip(tc8, d)])
		if "%.1f" % may != tb:
			lech.append((so, tb, may))
	la("app và máy chủ cùng một điểm trung bình", lech, [])
	la("3,25 làm tròn lên 3,3 (không 3,2)", tv.diem_tb(_diem(3, 3, 3, 4)), 3.3)
