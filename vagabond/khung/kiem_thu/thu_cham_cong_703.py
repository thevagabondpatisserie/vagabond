"""Ca kiểm v703: chấm công, lịch, yêu cầu, duyệt, bảng công (nhân sự đợt 2).

Anh Việt chốt 30/11/2026: tự dựng gọn trong app, giữ cách iPOS HRM của tiệm (hai ca nối tiếp tự
vào ca sau, chấm khi chưa có lịch thành Ca phát sinh, giờ quản lý sửa dùng để tính công), Xin đi
muộn, Xin về sớm tối đa 3 lần mỗi tháng, 0 khác để trống. Dữ liệu trong ca là dữ liệu giả.
"""

import ast
import json
import subprocess
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import cham_cong as cc
from vagabond import yeu_cau_ns as yc

GOC = Path(__file__).resolve().parents[3]


def _cd(**k):
	cd = cc.lay_cai_dat({})
	cd.update(k)
	return cd


def _r(**k):
	r = {"ngay": "2026-12-01", "gio_vao": "06:00", "gio_ra": "14:30", "nghi_giua": 30, "cho_muon": 5, "cho_som": 0, "can_ra": 1,
		"he_so": 1, "loai_nv": "Toàn thời gian", "trang_thai": cc.DA_GUI, "phat_sinh": 0}
	r.update(k)
	return r


@ca("v703 cài đặt: mặc định đúng giá trị iPOS (60 phút, 3 lần, 2 cấp cho đổi ca); 0 là 0, để trống là không giới hạn; ô sai bị chặn")
def _cai_dat():
	cd = cc.lay_cai_dat({})
	la("mặc định", (cd["vao_som_phut"], cd["ra_muon_phut"], cd["kiem"], cd["chup_anh"], cd["chi_thiet_bi"], cd["dung_gio_sua"], cd["noi_tiep"]),
		(60, 60, "wifi_dinh_vi", 1, 1, 1, 1))
	la("hạn mức đi muộn", (cd["yeu_cau"]["di_muon"]["toi_da"], cd["yeu_cau"]["ve_som"]["toi_da"], cd["yeu_cau"]["nghi"]["toi_da"]), (3, 3, None))
	la("cấp duyệt", (cd["yeu_cau"]["doi_ca"]["cap"], cd["yeu_cau"]["lam_thay"]["cap"], cd["yeu_cau"]["nghi"]["cap"]), (2, 2, 1))
	la("8 công tắc tắt", set(cd["theo_ca"].values()), {0})
	loi, moi = cc.kiem_cai_dat({"vao_som_phut": "0", "yeu_cau": {"di_muon": {"bat": 1, "toi_da": "0", "cap": 1}, "nghi": {"bat": 1, "toi_da": ""}}}, {})
	la("không lỗi", loi, "")
	cd2 = cc.lay_cai_dat(moi)
	la("0 phút giữ 0", cd2["vao_som_phut"], 0)
	la("0 lần giữ 0 (không cho gửi)", cd2["yeu_cau"]["di_muon"]["toi_da"], 0)
	la("trống là không giới hạn", cd2["yeu_cau"]["nghi"]["toi_da"], None)
	dung("ngoài khoảng", "khoảng" in cc.kiem_cai_dat({"giu_anh_thang": "99"}, {})[0])
	dung("chữ", cc.kiem_cai_dat({"ra_muon_phut": "abc"}, {})[0])
	dung("cách kiểm lạ", cc.kiem_cai_dat({"kiem": "vo_tuyen"}, {})[0])
	dung("ca giờ sai", "06:00" in cc.kiem_cai_dat({"ca": [{"ma": "a", "ten": "A", "vao": "6h", "ra": "14:00"}]}, {})[0])
	dung("ca trùng mã", "Trùng" in cc.kiem_cai_dat({"ca": [{"ma": "a", "ten": "A", "vao": "06:00", "ra": "14:00"}] * 2}, {})[0])
	dung("phụ trách quá tối đa", "quá mức" in cc.kiem_cai_dat({"bo_phan": {"BP": {"phu_trach": ["a@x", "b@x"], "toi_da": 1}}}, {})[0])


@ca("v703 địa chỉ mạng điểm làm: màn không gửi thì giữ địa chỉ cũ (v706: màn Kế toán, giám đốc thấy địa chỉ, anh Việt 01/12)")
def _ip():
	cu = {"diem": [{"ma": "d1", "ten": "Điểm Một", "ip": ["203.0.113.5"]}]}
	loi, moi = cc.kiem_cai_dat({"diem": [{"ma": "d1", "ten": "Điểm Một Mới", "ban_kinh": 150}]}, cu)
	la("giữ ip", (loi, moi["diem"][0]["ip"], moi["diem"][0]["ten"]), ("", ["203.0.113.5"], "Điểm Một Mới"))
	src = (GOC / "vagabond" / "cham_cong.py").read_text(encoding="utf-8")
	xem = src.split("def cai_dat_xem")[1].split("def cai_dat_luu")[0]
	dung("màn có cờ đã khai và danh sách địa chỉ", 'd.pop("ip", None)' not in xem and '"co_ip"' in xem)


@ca("v703 tính một ca: đúng giờ, đi muộn quá mức cho phép, về sớm, quên chấm ra, chưa chấm, nghỉ không phép, nghỉ phép, ca qua đêm")
def _tinh():
	cd = _cd()
	la("đúng giờ", cc.tinh_ca(_r(vao_luc="2026-12-01 06:04:00", ra_luc="2026-12-01 14:31:00"), cd, "2026-12-01 20:00")["k"], "dung_gio")
	t = cc.tinh_ca(_r(vao_luc="2026-12-01 06:12:00", ra_luc="2026-12-01 14:31:00"), cd, "2026-12-01 20:00")
	la("đi muộn 12 phút", (t["k"], t["muon"], t["chu"]), ("di_muon", 12, "Đi muộn 12 phút"))
	la("giờ công trừ muộn và nghỉ giữa", t["gio"], round(8.5 - 0.2 - 0.5, 2))
	la("về sớm", cc.tinh_ca(_r(vao_luc="2026-12-01 06:00:00", ra_luc="2026-12-01 14:00:00"), cd, "2026-12-01 20:00")["k"], "ve_som")
	la("quên chấm ra sau cửa sổ 60 phút", cc.tinh_ca(_r(vao_luc="2026-12-01 06:00:00"), cd, "2026-12-01 15:31")["k"], "quen_ra")
	la("còn trong cửa sổ là đang làm", cc.tinh_ca(_r(vao_luc="2026-12-01 06:00:00"), cd, "2026-12-01 15:29")["k"], "dang_lam")
	la("chưa chấm trong giờ ca", cc.tinh_ca(_r(), cd, "2026-12-01 07:00")["k"], "chua_cham")
	la("sắp tới", cc.tinh_ca(_r(), cd, "2026-12-01 05:00")["k"], "sap_toi")
	la("nghỉ không phép", cc.tinh_ca(_r(), cd, "2026-12-01 15:00")["k"], "nghi_khong_phep")
	la("nghỉ phép đè", cc.tinh_ca(_r(), cd, "2026-12-01 15:00", "Phép năm")["chu"], "Phép năm")
	la("quên chấm vào", cc.tinh_ca(_r(ra_luc="2026-12-01 14:30:00"), cd, "2026-12-01 20:00")["k"], "quen_vao")
	qd = cc.tinh_ca(_r(gio_vao="22:00", gio_ra="06:00", nghi_giua=0, vao_luc="2026-12-01 22:00:00", ra_luc="2026-12-02 06:00:00"), cd, "2026-12-02 09:00")
	la("ca qua đêm 8 giờ", (qd["k"], qd["gio"], qd["cong"]), ("dung_gio", 8.0, 1.0))
	la("không cần chấm ra thì tính tới giờ ra", cc.tinh_ca(_r(can_ra=0, vao_luc="2026-12-01 06:00:00"), cd, "2026-12-01 20:00")["k"], "dung_gio")


@ca("v703 giờ quản lý sửa dùng để tính công khi bật, tắt thì dùng giờ chấm; xin đi muộn đã duyệt không tính muộn; công tắc theo giờ ca")
def _sua_va_xin():
	r = _r(vao_luc="2026-12-01 06:40:00", ra_luc="2026-12-01 14:30:00", sua_vao="2026-12-01 06:00:00")
	la("bật: giờ sửa", cc.tinh_ca(r, _cd(), "2026-12-01 20:00")["k"], "dung_gio")
	la("tắt: giờ chấm", cc.tinh_ca(r, _cd(dung_gio_sua=0), "2026-12-01 20:00")["k"], "di_muon")
	r2 = _r(vao_luc="2026-12-01 06:30:00", ra_luc="2026-12-01 14:30:00")
	la("xin muộn 30 phút đã duyệt", cc.tinh_ca(r2, _cd(), "2026-12-01 20:00", None, {"di_muon": 30})["k"], "dung_gio")
	la("xin 15 phút vẫn muộn", cc.tinh_ca(r2, _cd(), "2026-12-01 20:00", None, {"di_muon": 15})["k"], "di_muon")
	cd = _cd()
	cd["theo_ca"] = dict(cd["theo_ca"], muon_qua_tt=1)
	la("theo giờ ca: không trừ phút muộn", cc.tinh_ca(r2, cd, "2026-12-01 20:00")["gio"], 8.0)
	la("bán thời gian không áp công tắc toàn thời gian", cc.tinh_ca(dict(r2, loai_nv="Bán thời gian"), cd, "2026-12-01 20:00")["gio"], 7.5)


@ca("v703 chọn ca khi bấm: vào ca trong cửa sổ 60 phút; đang làm thì ra ca; hai ca nối tiếp tới giờ ca sau thì tự vào ca sau; ngoài lịch là Ca phát sinh")
def _chon():
	cd = _cd()
	a = dict(_r(gio_vao="06:00", gio_ra="12:00"), name="A")
	b = dict(_r(gio_vao="12:00", gio_ra="18:00"), name="B")
	la("sớm 61 phút là phát sinh", cc.chon_ca_cham([a, b], "2026-12-01 04:59", cd)[0], "phat_sinh")
	v, r, _ = cc.chon_ca_cham([a, b], "2026-12-01 05:00", cd)
	la("sớm 60 phút vào ca A", (v, r["name"]), ("vao", "A"))
	a2 = dict(a, vao_luc="2026-12-01 05:55:00")
	v, r, r2 = cc.chon_ca_cham([a2, b], "2026-12-01 11:50", cd)
	la("trước giờ ca sau: ra ca A", (v, r["name"], r2), ("ra", "A", None))
	v, r, r2 = cc.chon_ca_cham([a2, b], "2026-12-01 18:02", cd)
	la("nối tiếp: ra ở B", (v, r["name"], r2["name"]), ("ra", "A", "B"))
	v, r, r2 = cc.chon_ca_cham([a2, b], "2026-12-01 18:02", _cd(noi_tiep=0))
	la("tắt nối tiếp: lượt 18:02 không vào ca A đã quá cửa sổ ra", (v, r, r2), ("phat_sinh", None, None))
	v, r, r2 = cc.chon_ca_cham([a2, b], "2026-12-01 12:30", cd)
	la("đã sang giờ ca sau: ra ở B", (v, r["name"], r2["name"]), ("ra", "A", "B"))
	la("nháp không chấm được", cc.chon_ca_cham([dict(a, trang_thai=cc.NHAP)], "2026-12-01 06:00", cd)[0], "phat_sinh")
	la("chữ nút", cc.nut_cham([a2, b], "2026-12-01 10:00", cd)["chu"], "Ra ca")


@ca("v703 điều kiện: Wifi công ty hoặc đúng vị trí là đủ; ngoài cả hai thì chặn (hoặc chờ duyệt khi bật); không đồng ý ghi vị trí thì chờ quản lý xác nhận; thiết bị mới bị chặn")
def _dieu_kien():
	cd = _cd()
	d = [{"ma": "d1", "ten": "Điểm Một", "ip": ["203.0.113.5"], "vi_do": 10.77, "kinh_do": 106.69, "ban_kinh": 100}]
	dy = {"anh": 1, "vi_tri": 1, "thiet_bi": 1}
	k = cc.kiem_dieu_kien(cd, d, "203.0.113.5", None, None, "dung", dy)
	la("wifi đúng, chưa vị trí", (k["chan"], k["diem"], k["cho_duyet"]), ("", "d1", 0))
	k = cc.kiem_dieu_kien(cd, d, "198.51.100.1", 10.7701, 106.6901, "dung", dy)
	la("vị trí đúng, mạng khác", (k["chan"], k["diem"]), ("", "d1"))
	k = cc.kiem_dieu_kien(cd, d, "198.51.100.1", 10.80, 106.69, "dung", dy)
	dung("ngoài cả hai bị chặn", "Wifi" in k["chan"])
	k = cc.kiem_dieu_kien(_cd(ngoai_vi_tri_cho_duyet=1), d, "198.51.100.1", 10.80, 106.69, "dung", dy)
	la("bật chờ duyệt", (k["chan"], k["cho_duyet"]), ("", 1))
	k = cc.kiem_dieu_kien(cd, d, "", None, None, "dung", dict(dy, vi_tri=0))
	la("không đồng ý ghi vị trí", (k["chan"], k["cho_duyet"]), ("", 1))
	k = cc.kiem_dieu_kien(cd, d, "203.0.113.5", None, None, "moi", dy)
	dung("thiết bị mới chặn", "Thiết bị mới" in k["chan"])
	k = cc.kiem_dieu_kien(_cd(kiem="wifi"), d, "198.51.100.1", 10.7701, 106.6901, "dung", dy)
	dung("chỉ wifi: đúng vị trí vẫn chặn", "Wifi" in k["chan"])
	la("khoảng cách 1 độ vĩ khoảng 111 km", round(cc.khoang_cach(10, 106, 11, 106) / 1000), 111)


@ca("v703 thiết bị: máy đầu tiên tự đăng ký; máy thứ hai chờ duyệt; mã thiết bị chỉ lưu bản băm")
def _thiet_bi():
	ma = cc.ma_thiet_bi("a" * 32)
	dung("băm 32 ký tự, không lộ mã gốc", len(ma) == 32 and "a" * 16 not in ma)
	la("mã ngắn bị bỏ", cc.ma_thiet_bi("abc"), "")
	la("máy đầu", cc.tinh_trang_tb(ma, []), "dau")
	la("máy đã duyệt", cc.tinh_trang_tb(ma, [{"ma": ma, "trang_thai": "Đã duyệt"}]), "dung")
	la("máy khác", cc.tinh_trang_tb(ma, [{"ma": "x", "trang_thai": "Đã duyệt"}]), "moi")
	la("máy từ chối", cc.tinh_trang_tb(ma, [{"ma": ma, "trang_thai": "Từ chối"}]), "tu_choi")


@ca("v703 gửi yêu cầu: tối đa 3 lần đi muộn mỗi tháng, 0 là không cho gửi, phải có lý do, chọn phút trong danh sách, ca đã qua dùng Bổ sung công, phép còn đủ")
def _gui():
	cd = _cd()
	lich = _r(name="L1", nhan_vien="NV1")
	ok = {"ly_do": "Đưa con đi khám", "so_phut": 30}
	la("gửi được", yc.kiem_gui("di_muon", ok, lich, cd, 2, "2026-11-30 20:00"), "")
	dung("lần thứ 4", "tối đa 3" in yc.kiem_gui("di_muon", ok, lich, cd, 3, "2026-11-30 20:00"))
	cd0 = _cd()
	cd0["yeu_cau"]["di_muon"]["toi_da"] = 0
	dung("0 lần", "không được gửi" in yc.kiem_gui("di_muon", ok, lich, cd0, 0, "2026-11-30 20:00"))
	dung("thiếu lý do", "lý do" in yc.kiem_gui("di_muon", {"so_phut": 30}, lich, cd, 0, "2026-11-30 20:00"))
	dung("phút lạ", yc.kiem_gui("di_muon", dict(ok, so_phut=17), lich, cd, 0, "2026-11-30 20:00"))
	dung("ca đã qua", "Bổ sung công" in yc.kiem_gui("di_muon", ok, lich, cd, 0, "2026-12-01 15:00"))
	dung("ca nháp", yc.kiem_gui("di_muon", ok, dict(lich, trang_thai=cc.NHAP), cd, 0, "2026-11-30 20:00"))
	phep = yc.con_phep({"ngay_nam": 12, "toi_da_thang": 3}, 11, 2)
	la("còn phép", (phep["con_nam"], phep["con_thang"]), (1, 1))
	# v712 (anh Việt chốt 03/12/2026 chiều): mặc định chặn; công tắc trong Cài đặt tắt được (ca v712).
	dung("xin 2 ngày khi còn 1", "còn 1 ngày" in yc.kiem_gui("nghi", {"ly_do": "x", "loai_nghi": "pn", "tu_ngay": "2026-12-02", "den_ngay": "2026-12-03"}, None, cd, 0, "2026-11-30 20:00", phep))
	dung("người duyệt thấy câu vượt mức", "chỉ còn 1 ngày trong năm" in yc.canh_bao_phep(phep, 2))
	la("bổ sung công ngày đã qua", yc.kiem_gui("bo_sung", {"ly_do": "x", "gio_ra": "14:30"}, lich, cd, 0, "2026-12-02 08:00"), "")
	dung("bổ sung ngày chưa tới", yc.kiem_gui("bo_sung", {"ly_do": "x", "gio_ra": "14:30", "tu_ngay": "2026-12-09"}, None, cd, 0, "2026-12-02 08:00"))
	dung("đổi ca chọn chính mình", "chính mình" in yc.kiem_gui("doi_ca", {"ly_do": "x", "nguoi_nhan": "NV1", "lich_ca_doi": "L2"}, lich, cd, 0, "2026-11-30 20:00"))
	dung("đổi ca khi đã chấm", yc.kiem_gui("lam_thay", {"ly_do": "x", "nguoi_nhan": "NV2"}, dict(lich, vao_luc="2026-12-01 06:00:00"), cd, 0, "2026-11-30 05:00"))


@ca("v703 bước duyệt: 1 cấp xong là Đã duyệt; 2 cấp qua Chờ duyệt cấp 2; đổi ca phải người nhận đồng ý trước; không tự duyệt; cấp 2 chỉ Kế toán, giám đốc; đã xử lý không huỷ")
def _buoc():
	la("1 cấp", yc.buoc_sau(yc.CHO_DUYET, 1, "duyet"), (yc.DA_DUYET, ""))
	la("2 cấp", yc.buoc_sau(yc.CHO_DUYET, 2, "duyet"), (yc.CHO_CAP_2, ""))
	la("cấp 2 xong", yc.buoc_sau(yc.CHO_CAP_2, 2, "duyet"), (yc.DA_DUYET, ""))
	dung("chờ người nhận chưa duyệt được", yc.buoc_sau(yc.CHO_NHAN, 2, "duyet")[1])
	la("người nhận đồng ý", yc.buoc_sau(yc.CHO_NHAN, 2, "dong_y_nhan"), (yc.CHO_DUYET, ""))
	dung("duyệt hai lần", yc.buoc_sau(yc.DA_DUYET, 1, "duyet")[1])
	dung("huỷ khi đã duyệt", yc.buoc_sau(yc.DA_DUYET, 1, "huy")[1])
	la("không tự duyệt", yc.duyet_duoc(yc.CHO_DUYET, "a@x", "a@x", True, True), False)
	la("phụ trách duyệt cấp 1", yc.duyet_duoc(yc.CHO_DUYET, "b@x", "a@x", False, True), True)
	la("phụ trách không duyệt cấp 2", yc.duyet_duoc(yc.CHO_CAP_2, "b@x", "a@x", False, True), False)
	la("Kế toán duyệt cấp 2", yc.duyet_duoc(yc.CHO_CAP_2, "c@x", "a@x", True, False), True)


@ca("v703 bảng công: cộng công, giờ, lần muộn; người cần sửa đứng đầu; hạn sửa giờ sau tuần và sau khoá kỳ; tệp xuất không có ảnh, vị trí, lương")
def _bang():
	t = cc.tong_hop([{"k": "dung_gio", "muon": 0, "som": 0, "gio": 8, "cong": 1}, {"k": "di_muon", "muon": 12, "som": 0, "gio": 7.8, "cong": 0.975},
		{"k": "quen_ra", "muon": 0, "som": 0, "gio": 0, "cong": 0}, {"k": "sap_toi", "gio": 0, "cong": 0}])
	la("tổng", (t["so_ca"], t["cong"], t["gio"], t["di_muon"], t["phut_muon"], t["quen_ra"]), (3, 1.975, 15.8, 1, 12, 1))
	la("cần sửa", cc.can_xem(t), ("Cần sửa", "r"))
	la("đủ công", cc.can_xem(cc.tong_hop([{"k": "dung_gio", "gio": 8, "cong": 1}])), ("Đủ công", "g"))
	cd = _cd()
	# 01/12 là thứ Ba, tuần hết Chủ Nhật 06/12; cho thêm 1 ngày là tới hết 07/12.
	la("trong tuần sau 1 ngày", [cc.sua_duoc("2026-12-01", d, None, cd) for d in ("2026-12-06", "2026-12-07", "2026-12-08")], [True, True, False])
	la("đã khoá, 0 ngày", cc.sua_duoc("2026-12-01", "2026-12-02", "2026-12-02", cd), False)
	cd2 = _cd(sua_sau_khoa_ngay=2)
	la("đã khoá, 2 ngày", [cc.sua_duoc("2026-11-01", d, "2026-12-01", cd2) for d in ("2026-12-02", "2026-12-03")], [True, False])
	bx = cc.bang_xuat([{"nhan_vien": "E1", "ho_ten": "Nhân Viên Mẫu", "bo_phan": "BP", "tong": t}], {"E1": "NV01"})
	la("dòng tiêu đề", bx[0][:3], ["Mã nhân viên", "Họ tên", "Bộ phận"])
	la("mã iPOS", bx[1][0], "NV01")
	dung("không có cột ảnh, vị trí, lương", not any(x in " ".join(bx[0]).lower() for x in ("ảnh", "vị trí", "lương")))


@ca("v703 Codex #637: sửa giờ dựng từ ngày bắt đầu ca; ca qua đêm ra 23:00 cùng ngày, 06:00 hôm sau; vào sớm 07:30 ca 08:00 cùng ngày; Bảng công và Bổ sung công dùng chung")
def _gio_sua():
	import datetime as dt
	bd, kt = cc.khung_ca("2026-11-10", "22:00", "06:00")
	la("ra 23:00", cc.gio_sua(bd, "23:00", True), dt.datetime(2026, 11, 10, 23, 0))
	la("ra 06:00", cc.gio_sua(bd, "06:00", True), dt.datetime(2026, 11, 11, 6, 0))
	la("vào 21:45", cc.gio_sua(bd, "21:45"), dt.datetime(2026, 11, 10, 21, 45))
	la("vào 00:30", cc.gio_sua(bd, "00:30"), dt.datetime(2026, 11, 11, 0, 30))
	bd2, _k = cc.khung_ca("2026-11-10", "08:00", "16:00")
	la("vào sớm", cc.gio_sua(bd2, "07:30"), dt.datetime(2026, 11, 10, 7, 30))
	la("ra 16:20", cc.gio_sua(bd2, "16:20", True), dt.datetime(2026, 11, 10, 16, 20))
	la("sai dạng", cc.gio_sua(bd2, "25:00"), None)
	for tep, ham in (("cham_cong.py", "def sua_gio("), ("yeu_cau_ns.py", "def _ap_bo_sung(")):
		n = (GOC / "vagabond" / tep).read_text()
		t = n[n.index(ham):]
		t = t[:t.index("\ndef ", 5)]
		dung(tep + " dùng gio_sua", "gio_sua(" in t and "timedelta(minutes=" not in t)


@ca("v703 Codex #637: Bảng công chọn được tháng trước để xem, khoá, xuất; tháng sai dạng hoặc sau tháng này bị chặn")
def _thang():
	import datetime as dt
	hn = dt.date(2026, 12, 1)
	la("trống là tháng này", cc.thang_xem("", hn), dt.date(2026, 12, 1))
	la("tháng trước", cc.thang_xem("2026-11", hn), dt.date(2026, 11, 1))
	la("năm trước", cc.thang_xem("2025-12", hn), dt.date(2025, 12, 1))
	la("sau tháng này", cc.thang_xem("2027-01", hn), None)
	la("sai dạng", [cc.thang_xem(x, hn) for x in ("2026-13", "11/2026", "2026-1")], [None, None, None])


@ca("v703 Codex #637: duyệt làm thay, đổi ca không tạo hai ca chồng giờ cho người nhận; ca không chồng thì được")
def _doi_trung():
	l = [
		{"ma": "L1", "nhan_vien": "NV-A", "ngay": "2026-12-02", "gio_vao": "06:00", "gio_ra": "14:00", "trang_thai": cc.DA_GUI},
		{"ma": "L2", "nhan_vien": "NV-B", "ngay": "2026-12-02", "gio_vao": "10:00", "gio_ra": "18:00", "trang_thai": cc.DA_GUI},
		{"ma": "L3", "nhan_vien": "NV-C", "ngay": "2026-12-02", "gio_vao": "15:00", "gio_ra": "22:00", "trang_thai": cc.DA_GUI},
		{"ma": "L4", "nhan_vien": "NV-B", "ngay": "2026-12-02", "gio_vao": "06:00", "gio_ra": "09:00", "trang_thai": cc.HUY},
	]
	t = yc.trung_khi_doi([("L1", "NV-B")], l, ["L1"])
	dung("làm thay chồng giờ bị chặn", t is not None and t[0] == "NV-B" and t[1]["ma"] == "L2")
	la("làm thay không chồng giờ", yc.trung_khi_doi([("L1", "NV-C")], l, ["L1"]), None)
	la("đổi chéo hai ca của nhau là được", yc.trung_khi_doi([("L1", "NV-B"), ("L2", "NV-A")], l, ["L1", "L2"]), None)
	n = (GOC / "vagabond" / "yeu_cau_ns.py").read_text()
	ap = n[n.index("def _ap_dung("):]
	ap = ap[:ap.index("\ndef ", 5)]
	dung("bước duyệt kiểm trước khi đổi người", ap.count("_kiem_trung_khi_doi(") == 2 and ap.index("_kiem_trung_khi_doi(") < ap.index("_doi_nguoi("))
	g = n[n.index("def _gui("):]
	g = g[:g.index("\ndef ", 5)]
	dung("lúc gửi cũng kiểm", "_kiem_trung_khi_doi(" in g)
	k = n[n.index("def _kiem_trung_khi_doi("):]
	k = k[:k.index("\ndef ", 5)]
	dung("khoá người rồi mới đọc lịch", k.index("for update") < k.index("dong_lich("))


@ca("v703 xếp lịch: trùng giờ cùng người bị chặn, khác người hoặc không chồng giờ thì được; ca qua đêm chồng sang ngày sau")
def _trung():
	cu = [{"ma": "x", "nhan_vien": "N1", "ngay": "2026-12-01", "gio_vao": "06:00", "gio_ra": "14:30", "trang_thai": cc.DA_GUI}]
	dung("trùng", cc.trung_gio({"nhan_vien": "N1", "ngay": "2026-12-01", "gio_vao": "12:30", "gio_ra": "21:00"}, cu))
	la("nối tiếp không trùng", cc.trung_gio({"nhan_vien": "N1", "ngay": "2026-12-01", "gio_vao": "14:30", "gio_ra": "21:00"}, cu), None)
	la("người khác", cc.trung_gio({"nhan_vien": "N2", "ngay": "2026-12-01", "gio_vao": "06:00", "gio_ra": "14:30"}, cu), None)
	dem = [{"ma": "y", "nhan_vien": "N1", "ngay": "2026-11-30", "gio_vao": "22:00", "gio_ra": "07:00", "trang_thai": cc.DA_GUI}]
	dung("ca đêm hôm trước chồng sáng nay", cc.trung_gio({"nhan_vien": "N1", "ngay": "2026-12-01", "gio_vao": "06:00", "gio_ra": "14:30"}, dem))
	la("ca đã huỷ không tính", cc.trung_gio({"nhan_vien": "N1", "ngay": "2026-12-01", "gio_vao": "06:00", "gio_ra": "14:30"}, [dict(cu[0], trang_thai=cc.HUY)]), None)


@ca("v703 cửa máy chủ: mọi hàm whitelist kiểm quyền hoặc chỉ đọc của chính người đăng nhập; chấm công khoá theo người rồi mới đọc lịch; duyệt khoá dòng rồi đọc trạng thái")
def _cua():
	for tep, mien in (("cham_cong.py", {"cua_toi", "lich_toi", "dong_y", "dong_y_them", "cham", "anh_dang_ky", "dong_nghiep", "xem_anh", "dang_ky_xem", "dang_ky_gui"}), ("yeu_cau_ns.py", {"gui", "xu_ly"})):
		cay = ast.parse((GOC / "vagabond" / tep).read_text(encoding="utf-8"))
		for f in cay.body:
			if not isinstance(f, ast.FunctionDef) or not any("whitelist" in ast.unparse(d) for d in f.decorator_list):
				continue
			than = ast.unparse(f)
			ten = f.name
			loi = {"ds_nguoi_nsq": "ds_nguoi", "ds_nguoi_nscdc": "ds_nguoi", "xem_anh_nsdy": "xem_anh"}.get(ten)
			if loi:
				dung("cửa cố định gọi lõi bảo vệ", "kiem_doc_o(" in than and ("return " + loi + "(") in than)
				than = ast.unparse(next(n for n in cay.body if isinstance(n, ast.FunctionDef) and n.name == loi))
				ten = loi
			if ten in mien:
				dung("%s đọc theo người đăng nhập" % f.name, "toi()" in than or "_hs_toi()" in than or "_doc_khoa" in than)
			else:
				dung("%s kiểm quyền" % f.name, any(x in than for x in ("_kiem_quan_ly(", "la_ke_toan_gd()", "la_cai_dat_ns()", "_vai()")))
			dung("%s không nhận chi_ma" % f.name, "chi_ma" not in [a.arg for a in f.args.args])
	src = (GOC / "vagabond" / "cham_cong.py").read_text(encoding="utf-8")
	cham = src.split("def cham(")[1].split("def _tao_phat_sinh")[0]
	dung("khoá trước khi đọc lịch", cham.index("get_lock") < cham.index("dong_lich("))
	dung("bấm lặp trong 60 giây không ghi thêm", "seconds=60" in cham and '"lap": 1' in cham)
	luu = src.split("def cai_dat_luu(")[1].split("def _ghi_nk_cd")[0]
	dung("lưu cài đặt khoá rồi mới so số phiên bản", luu.index("get_lock") < luu.index("_ban_cd()"))
	y = (GOC / "vagabond" / "yeu_cau_ns.py").read_text(encoding="utf-8").split("def xu_ly(")[1].split("def _cho_man")[0]
	dung("duyệt khoá dòng trước", y.index("_doc_khoa(ma)") < y.index("buoc_sau("))


@ca("v703 doctype mới: chỉ quản trị đọc trên Desk, mọi đường ghi ngoài app bị chặn bằng cờ, có chỉ mục cột lọc")
def _doctype():
	for ten, co in (("vagabond_lich_ca", "vgb_cc"), ("vagabond_luot_cham", "vgb_cc_luot"), ("vagabond_thiet_bi_cham", "vgb_cc_tb"),
			("vagabond_ky_cong", "vgb_cc_ky"), ("vagabond_yeu_cau_nhan_su", "vgb_yc")):
		d = GOC / "vagabond/vagabond/doctype" / ten
		js = json.loads((d / (ten + ".json")).read_text(encoding="utf-8"))
		la("%s quyền" % ten, [p["role"] for p in js["permissions"]], ["System Manager"])
		dung("%s field_order đủ" % ten, [f["fieldname"] for f in js["fields"]] == js["field_order"])
		dung("%s chặn ghi ngoài app" % ten, 'flags.get("%s")' % co in (d / (ten + ".py")).read_text(encoding="utf-8"))
	src = "\n".join((GOC / "vagabond" / t).read_text(encoding="utf-8") for t in ("cham_cong.py", "yeu_cau_ns.py", "luong_ky.py"))
	for co in ("vgb_cc", "vgb_cc_luot", "vgb_cc_tb", "vgb_cc_ky", "vgb_yc"):
		dung("mã app đặt cờ %s" % co, "flags.%s = True" % co in src)


@ca("v703 màn Chấm công, Lịch, gửi yêu cầu, Duyệt, Xếp lịch, Bảng công, Cài đặt chạy thật trong DOM giả (hanh_vi/cham_cong_703.js)")
def _app():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/cham_cong_703.js"], cwd=GOC, capture_output=True, text=True, timeout=180)
	la("node xanh", (r.returncode, r.stderr[-600:], r.stdout[-1500:] if r.returncode else ""), (0, "", ""))


@ca("v720 (Codex #658 HRQA04): bấm lại trong 60 giây trả đủ biên nhận lượt vừa ghi và số giây phải đợi; lượt lưu chờ xác nhận thì giữ cờ")
def _bien_nhan_lap_720():
	import datetime as dt
	bg = dt.datetime(2026, 12, 1, 15, 10, 40)
	v = {"loai": "Vào ca", "lich_ca": "L1", "luc": dt.datetime(2026, 12, 1, 15, 10, 0), "cho_xac_nhan": 0}
	la("vừa vào 40 giây trước", cc.bien_nhan_lap(v, bg),
		{"ok": 1, "lap": 1, "loai": "Vào ca", "lich_ca": "L1", "luc": "15:10", "cho_xac_nhan": 0, "cho_giay": 20})
	la("giờ dạng chuỗi, chờ xác nhận", (cc.bien_nhan_lap(dict(v, luc="2026-12-01 15:10:39", cho_xac_nhan=1), bg)["luc"],
		cc.bien_nhan_lap(dict(v, luc="2026-12-01 15:10:39", cho_xac_nhan=1), bg)["cho_xac_nhan"],
		cc.bien_nhan_lap(dict(v, luc="2026-12-01 15:10:39"), bg)["cho_giay"]), ("15:10", 1, 59))
	la("đúng mốc 60 giây vẫn đợi ít nhất 1 giây", cc.bien_nhan_lap(dict(v, luc=dt.datetime(2026, 12, 1, 15, 9, 40)), bg)["cho_giay"], 1)
	src = Path(cc.__file__).read_text(encoding="utf-8")
	dung("nhánh lặp trả qua bien_nhan_lap, đọc giờ và cờ của lượt", "return bien_nhan_lap(vua[0], bg)" in src and '"luc", "cho_xac_nhan"]' in src)


@ca("v720 giờ ca (Codex #658 mục cấu hình 3): máy chủ lưu đúng giờ đã chọn, 12:00 trưa vẫn là 12:00, 00:30 vẫn là 00:30; không tự đổi")
def _gio_ca_720():
	for vao, ra in (("12:00", "20:30"), ("15:10", "00:30"), ("00:00", "08:00"), ("6:05", "12:30")):
		loi, c = cc.chuan_ca({"ma": "kt", "ten": "Ca Mẫu", "vao": vao, "ra": ra})
		la("lưu %s - %s" % (vao, ra), (loi, c["vao"], c["ra"]), ("", "%05s" % vao if len(vao) == 5 else "0" + vao, ra))


@ca("v787 Câu cho hôm nay, lời chào theo tên, Thở 3 nhịp trên màn Chấm công chạy thật trong DOM giả (hanh_vi/cau_hom_nay_787.js)")
def _cau_hom_nay_787():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/cau_hom_nay_787.js"], cwd=GOC, capture_output=True, text=True, timeout=180)
	la("node xanh", (r.returncode, r.stderr[-600:], r.stdout[-1500:] if r.returncode else ""), (0, "", ""))
	import re
	so = re.search(r"(\d+) ca dat, 0 ca hong", r.stdout)
	dung("đủ số ca", so and int(so.group(1)) >= 16)
