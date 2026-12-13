"""Ca kiểm v800 (issue #749, phần 1): công ca phát sinh theo giây thực làm và chế độ Giờ linh hoạt theo từng người.

Anh Việt chốt 13/12/2026. Bẫy đã làm hỏng: ca phát sinh ghi giờ ra tạm 23:59, khi được duyệt thì tinh_ca lấy 23:59 làm
giờ ra chuẩn, nên ca 08:00 đến 16:00 đủ 8 giờ chỉ ra 0,501 công và về sớm 479 phút. Dữ liệu trong ca là dữ liệu giả.
"""

import datetime
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import cham_cong as cc
from vagabond import cong_linh_hoat as lh
import frappe

GOC = Path(__file__).resolve().parents[3]
D = "2026-12-14"


def _cd(**k):
	cd = cc.lay_cai_dat({})
	cd.update(k)
	return cd


def _t(h, m=0, s=0, ngay=D):
	return "%s %02d:%02d:%02d" % (ngay, h, m, s)


_dem = [0]


def _lh(vao, ra, **k):
	"""Một dòng ca phát sinh của người giờ linh hoạt (chuẩn 8 giờ)."""
	_dem[0] += 1
	r = {"name": "LC-%03d" % _dem[0], "ngay": D, "nhan_vien": "HR-EMP-TEST1", "gio_vao": (vao or ra)[11:16], "gio_ra": "00:00", "nghi_giua": 0,
		"cho_muon": 0, "cho_som": 0, "can_ra": 1, "he_so": 1, "loai_nv": "Toàn thời gian", "trang_thai": cc.DA_GUI, "phat_sinh": 1,
		"linh_hoat": 1, "chuan_giay": 28800, "vao_luc": vao, "ra_luc": ra, "diem": "d1", "cho_xac_nhan": 0}
	r.update(k)
	return frappe._dict(r)


def _cu(vao, ra, **k):
	"""Dòng ca phát sinh cũ do lượt chấm tạo: giờ ra tạm 23:59, đã được duyệt."""
	r = _lh(vao, ra, gio_ra="23:59", linh_hoat=0, chuan_giay=0)
	r.update(k)
	return r


def _tinh(dong, bay_gio=_t(20), cd=None):
	cd = cd or _cd()
	goc = cc._nghi_va_xin
	cc._nghi_va_xin = lambda ds: {}
	try:
		return cc.tinh_nhieu(dong, cd, bay_gio)
	finally:
		cc._nghi_va_xin = goc


@ca("v800 #749 lỗi gốc: ca phát sinh đã duyệt 08:00 đến 16:00 đủ 8 giờ là 1 công, không về sớm, không lấy 23:59 làm giờ ra")
def _loi_goc():
	for ten, cd in (("giờ chấm", _cd()), ("theo giờ ca", _cd(theo_ca={k: 1 for k in _cd()["theo_ca"]}))):
		t = cc.tinh_ca(_cu(_t(8), _t(16)), cd, _t(20))
		la(ten + ": công", t["cong"], 1.0)
		la(ten + ": giờ", t["gio"], 8.0)
		la(ten + ": không về sớm", (t["som"], t["muon"]), (0, 0))
		la(ten + ": nhãn", t["k"], "du_gio")
	t = cc.tinh_ca(_cu(_t(8), _t(15)), _cd(), _t(20))
	la("thiếu 1 giờ thì công theo tỉ lệ, không phải 0,5", (t["k"], t["cong"], t["som"]), ("thieu_gio", 0.875, 0))
	la("chờ duyệt vẫn chưa tính công", cc.tinh_ca(_cu(_t(8), _t(16), trang_thai=cc.CHO_DUYET), _cd(), _t(20))["cong"], 0)


@ca("v800 #749 chuẩn công của từng nhóm: toàn thời gian 8 giờ, chuẩn riêng được tôn trọng, nhóm chưa có chuẩn không bị đoán là 8 giờ")
def _chuan_nhom():
	la("toàn thời gian mặc định", cc.chuan_giay_cua({"loai_nv": "Toàn thời gian"}), 28800)
	la("bán thời gian 5 giờ (anh Việt chốt 13/12)", cc.chuan_giay_cua({"loai_nv": "Bán thời gian"}), 18000)
	la("loại chưa có chuẩn", cc.chuan_giay_cua({"loai_nv": "Thời vụ"}), None)
	la("chuẩn riêng thắng", cc.chuan_giay_cua({"loai_nv": "Bán thời gian", "chuan_giay": 14400}), 14400)
	bt = cc.tinh_ca(_cu(_t(8), _t(13), loai_nv="Bán thời gian"), _cd(), _t(20))
	la("bán thời gian làm 5 giờ đủ 1 công", (bt["cong"], bt.get("thieu_chuan")), (1.0, None))
	bt4 = cc.tinh_ca(_cu(_t(8), _t(12), loai_nv="Bán thời gian"), _cd(), _t(20))
	la("bán thời gian làm 4 giờ được 0,8 công", bt4["cong"], 0.8)
	tv = cc.tinh_ca(_cu(_t(8), _t(16), loai_nv="Thời vụ"), _cd(), _t(20))
	la("loại chưa có chuẩn: công 0, báo thiếu chuẩn", (tv["cong"], tv.get("thieu_chuan"), tv["gio"]), (0, 1, 8.0))
	nua = cc.tinh_ca(_cu(_t(8), _t(12), loai_nv="Bán thời gian", chuan_giay=14400), _cd(), _t(20))
	la("bán thời gian chuẩn 4 giờ làm 4 giờ", nua["cong"], 1.0)
	la("hệ số của nhóm được giữ", cc.tinh_ca(_cu(_t(8), _t(16), he_so=1.5), _cd(), _t(20))["cong"], 1.5)
	cu = cc.tinh_ca(_cu(_t(8), _t(16), nghi_giua=60), _cd(), _t(20))
	la("nghỉ giữa ca trừ một lần", (cu["gio"], cu["cong"]), (7.0, 0.875))


@ca("v800 #749 không hồi tố: ca phát sinh cũ trước ngày tính mới giữ nguyên kết quả cũ, chỉ rà đọc được")
def _khong_hoi_to():
	cu = _cu(_t(8, ngay="2026-12-13"), _t(16, ngay="2026-12-13"), ngay="2026-12-13")
	t = cc.tinh_ca(cu, _cd(), _t(20, ngay="2026-12-13"))
	la("dòng cũ giữ đúng kết quả cũ (bẫy 0,501 vẫn còn, không tự sửa)", (t["cong"], t["som"], t["k"]), (0.501, 479, "ve_som"))
	x = lh.so_sanh_ca_cu(cu, _cd(), _t(20, ngay="2026-12-13"))
	la("rà đọc báo lệch, không đổi dòng", (x["cong_dang_hien"], x["cong_theo_gio_thuc"], x["giay"], x["ve_som_phut"]), (0.501, 1.0, 28800, 479))
	la("dòng từ ngày tính mới không thuộc diện rà", lh.so_sanh_ca_cu(_cu(_t(8), _t(16)), _cd(), _t(20)), None)
	la("dòng cũ không lệch thì không báo", lh.so_sanh_ca_cu(_cu(_t(8, ngay="2026-12-13"), _t(23, 59, ngay="2026-12-13"), ngay="2026-12-13"), _cd(), _t(23, ngay="2026-12-14")), None)
	la("dòng cũ chờ duyệt, thiếu giờ ra, của người linh hoạt: không thuộc diện", [lh.so_sanh_ca_cu(_cu(_t(8, ngay="2026-12-13"), ra, ngay="2026-12-13", **k), _cd(), _t(20)) for ra, k in ((_t(16, ngay="2026-12-13"), {"trang_thai": cc.CHO_DUYET}), (None, {}), (_t(16, ngay="2026-12-13"), {"linh_hoat": 1}))], [None, None, None])
	la("ngày tính mới là 14/12/2026", str(cc.NGAY_TINH_MOI), "2026-12-14")


@ca("v800 #749 7 giờ 59 phút 59 giây khác đúng 8 giờ: không làm tròn lên")
def _giay():
	t1 = cc.tinh_ca(_lh(_t(8), _t(15, 59, 59)), _cd(), _t(20))
	t2 = cc.tinh_ca(_lh(_t(8), _t(16)), _cd(), _t(20))
	la("7:59:59 giây", (t1["giay"], t1["k"], t1["cong"]), (28799, "thieu_gio", 0.999))
	la("8:00:00 giây", (t2["giay"], t2["k"], t2["cong"]), (28800, "du_gio", 1.0))
	dung("giờ hiển thị làm tròn nhưng công thì không", t1["gio"] == 8.0 and t1["cong"] < 1)
	la("hàm công", (cc.cong_theo_giay(28799, 28800, 1), cc.cong_theo_giay(28800, 28800, 1), cc.cong_theo_giay(0, 28800, 1)), (0.999, 1.0, 0.0))


@ca("v800 #749 giờ linh hoạt 08:00 đến 16:00: 8 giờ, 1 công, không về sớm, không đơn chờ duyệt")
def _linh_hoat_dong():
	ra = _tinh([_lh(_t(8), _t(16))])
	r, t = ra[0]
	la("công, giờ", (t["cong"], t["gio"]), (1.0, 8.0))
	la("không đi muộn, về sớm", (t["muon"], t["som"], t["k"]), (0, 0, "du_gio"))
	la("không dư", t["du_giay"], 0)
	la("không bị đếm là ca phát sinh chờ xử lý", cc.tong_hop([x[1] for x in ra])["phat_sinh"], 0)
	la("tổng hợp", cc.tong_hop([x[1] for x in ra])["cong"], 1.0)
	dung("không ngoại lệ", t["ngoai_le"] == [])


@ca("v800 #749 hai lượt 08:00 đến 12:00 và 12:02 đến 16:19: 497 phút, 1 công thường, dư 17 phút, không tính 2 phút trống")
def _hai_luot():
	a, b = _lh(_t(8), _t(12)), _lh(_t(12, 2), _t(16, 19))
	ra = _tinh([a, b])
	t = ra[0][1]
	la("tổng giây", t["giay"], 497 * 60)
	la("dư 17 phút", t["du_giay"], 17 * 60)
	la("1 công, ghi một lần", sum(x[1]["cong"] for x in ra), 1.0)
	la("giờ từng lượt cộng lại bằng tổng", round(sum(x[1]["gio"] for x in ra), 2), round(497 * 60 / 3600.0, 2))
	la("không tính khoảng trống", t["giay"] - (4 * 3600 + 4 * 3600 + 17 * 60), 0)
	la("lượt chưa đủ riêng lẻ cũng ra đủ ngày: nhãn", t["k"], "du_gio")
	la("không dùng phép nghỉ hai lần", lh.gop_khoang([("a", datetime.datetime(2026, 12, 14, 8), datetime.datetime(2026, 12, 14, 12))])[0], 14400)
	la("chạy lại cuối ngày cho cùng kết quả", [(x[1]["cong"], x[1]["gio"]) for x in _tinh([a, b], _t(23))], [(x[1]["cong"], x[1]["gio"]) for x in ra])
	la("thứ tự dòng không đổi kết quả", sum(x[1]["cong"] for x in _tinh([b, a])), 1.0)
	la("hai ngày khác nhau không cộng chung", sorted(x[1]["cong"] for x in _tinh([_lh(_t(8), _t(12)), _lh(_t(8, ngay="2026-12-15"), _t(12, ngay="2026-12-15"), ngay="2026-12-15")], _t(20, ngay="2026-12-16"))), [0.5, 0.5])
	la("hai người cùng ngày không cộng chung", sorted(x[1]["cong"] for x in _tinh([_lh(_t(8), _t(12)), _lh(_t(8), _t(12), nhan_vien="HR-EMP-TEST2")])), [0.5, 0.5])


@ca("v800 #749 hai lượt giao nhau (hai máy): không cộng phần giao hai lần, chờ quản lý")
def _giao_nhau():
	a, b = _lh(_t(8), _t(12)), _lh(_t(11), _t(16))
	ra = _tinh([a, b])
	t = ra[0][1]
	la("hợp hai khoảng là 8 giờ", t["giay"], 28800)
	dung("không cộng 9 giờ", t["giay"] < 9 * 3600)
	la("chặn tự ghi công vì lịch chồng", (t["k"], t["cong"], t["ngoai_le"]), ("can_xem", 0.0, ["lich_chong"]))
	la("giờ riêng từng dòng cộng lại không vượt hợp", round(sum(x[1]["gio"] for x in ra), 2), 8.0)
	tong, rieng = lh.gop_khoang([("a", datetime.datetime(2026, 12, 14, 8), datetime.datetime(2026, 12, 14, 16)),
		("b", datetime.datetime(2026, 12, 14, 9), datetime.datetime(2026, 12, 14, 10))])
	la("khoảng nằm trọn trong khoảng khác", (tong, rieng["a"], rieng["b"]), (28800, 28800, 0))


@ca("v800 #749 ngoại lệ chặn tự ghi công: thiếu lượt ra, xác minh chưa đạt, nghỉ nửa ngày; chỉ ghi chú: đổi điểm, giờ sửa, qua đêm")
def _ngoai_le():
	mo = _tinh([_lh(_t(8), _t(12)), _lh(_t(13), None)], _t(15))[0][1]
	la("đang làm", (mo["k"], mo["dang_lam"], mo["cong"]), ("dang_lam", 1, 0.0))
	qua = _tinh([_lh(_t(8), _t(12)), _lh(_t(13), None)], _t(23, 30, ngay="2026-12-15"))[0][1]
	la("quá hạn ra là quên chấm ra", (qua["k"], qua["cong"], qua["ngoai_le"]), ("quen_ra", 0.0, ["thieu_luot_ra"]))
	la("quên vào", _tinh([_lh(None, _t(16))])[0][1]["k"], "quen_vao")
	xm = _tinh([_lh(_t(8), _t(16), cho_xac_nhan=1)])[0][1]
	la("xác minh chưa đạt", (xm["k"], xm["cong"], xm["ngoai_le"]), ("can_xem", 0.0, ["xac_minh_chua_dat"]))
	ng = [(_lh(_t(8), _t(16)), {"k": "dung_gio"}), (frappe._dict(name="X", nhan_vien="HR-EMP-TEST1", ngay=D, phat_sinh=0, trang_thai=cc.DA_GUI), {"k": "nghi_phep"})]
	ra = lh.gop_ngay([(ng[0][0], cc.tinh_ca(ng[0][0], _cd(), _t(20))), (ng[1][0], {"k": "nghi_phep", "chu": "Phép", "mau": "x", "muon": 0, "som": 0, "gio": 0, "cong": 0})], _cd(), _t(20))
	la("nghỉ nửa ngày", (ra[0][1]["k"], ra[0][1]["cong"], ra[0][1]["ngoai_le"]), ("can_xem", 0.0, ["nghi_nua_ngay"]))
	dd = _tinh([_lh(_t(8), _t(12), diem="d1"), _lh(_t(12, 30), _t(16, 30), diem="d2")])[0][1]
	la("đổi điểm chỉ ghi chú, vẫn tự ghi công", (dd["k"], dd["cong"], dd["ghi_chu"]), ("du_gio", 1.0, ["doi_diem"]))
	gs = _tinh([_lh(_t(8), _t(16), sua_ra=_t(16, 30))])[0][1]
	la("giờ sửa dùng để tính, chỉ ghi chú", (gs["giay"], gs["cong"], gs["ghi_chu"], gs["du_giay"]), (30600, 1.0, ["gio_sua"], 1800))
	gs2 = _tinh([_lh(_t(8), _t(16), sua_ra=_t(16, 30))], cd=_cd(dung_gio_sua=0))[0][1]
	la("tắt dùng giờ sửa thì tính giờ chấm", gs2["giay"], 28800)


@ca("v800 #749 ca qua đêm 22:00 đến 06:00 là 8 giờ, 1 công, tính vào ngày vào")
def _qua_dem():
	r = _lh(_t(22), _t(6, ngay="2026-12-15"))
	t = _tinh([r], _t(9, ngay="2026-12-15"))[0][1]
	la("công, giờ", (t["cong"], t["giay"]), (1.0, 28800))
	la("ghi chú qua đêm, không chặn", (t["ngoai_le"], t["ghi_chu"]), ([], ["ca_qua_dem"]))
	dang = _tinh([_lh(_t(22), None)], _t(2, ngay="2026-12-15"))[0][1]
	la("đang làm qua nửa đêm chưa bị coi là quên ra", dang["k"], "dang_lam")
	la("giờ ra ghi trên dòng là hạn quên chấm ra", (lh.gio_ra_han(_t(22)), lh.gio_ra_han(_t(8))), ("14:00", "00:00"))
	dung("hạn ra nằm sau giờ vào trên dòng lịch", cc.khung_ca(D, "22:00", lh.gio_ra_han(_t(22)))[1] > cc.khung_ca(D, "22:00", "22:00")[0])


@ca("v800 #749 chế độ theo từng người: không có dòng là Theo lịch; hiệu lực theo ngày; dòng ghi sau thắng; không hồi tố")
def _che_do():
	ls = [{"tu_ngay": "2026-12-15", "che_do": lh.LINH_HOAT, "chuan_giay": 28800, "thu_tu": 0}]
	la("chưa có dòng nào", lh.che_do_tai([], D), (lh.THEO_LICH, None))
	la("trước ngày hiệu lực", lh.che_do_tai(ls, "2026-12-14"), (lh.THEO_LICH, None))
	la("đúng ngày hiệu lực", lh.che_do_tai(ls, "2026-12-15"), (lh.LINH_HOAT, 28800))
	la("sau ngày hiệu lực", lh.che_do_tai(ls, "2027-01-01"), (lh.LINH_HOAT, 28800))
	ls.append({"tu_ngay": "2026-12-20", "che_do": lh.THEO_LICH, "chuan_giay": 0, "thu_tu": 1})
	la("thu hồi từ ngày sau", (lh.che_do_tai(ls, "2026-12-19")[0], lh.che_do_tai(ls, "2026-12-20")[0]), (lh.LINH_HOAT, lh.THEO_LICH))
	ls.append({"tu_ngay": "2026-12-20", "che_do": lh.LINH_HOAT, "chuan_giay": 21600, "thu_tu": 2})
	la("cùng ngày hiệu lực thì dòng ghi sau thắng", lh.che_do_tai(ls, "2026-12-21"), (lh.LINH_HOAT, 21600))
	la("ngày cũ giữ chế độ cũ", lh.che_do_tai(ls, "2026-12-16"), (lh.LINH_HOAT, 28800))
	la("dòng linh hoạt thiếu chuẩn lấy 8 giờ", lh.che_do_tai([{"tu_ngay": D, "che_do": lh.LINH_HOAT, "chuan_giay": 0, "thu_tu": 0}], D), (lh.LINH_HOAT, 28800))
	la("mỗi người một chế độ", lh.che_do_tai([], D)[0], lh.THEO_LICH)


@ca("v800 #749 chỉ áp dụng khi ngày công không có lịch: có lịch, ca qua đêm hôm qua, bấm ngoài khung ca đều theo lịch")
def _ap_dung():
	lc = (lh.LINH_HOAT, 28800)
	ca_n = {"ngay": D, "gio_vao": "14:00", "gio_ra": "22:00", "trang_thai": cc.DA_GUI, "phat_sinh": 0}
	la("không có lịch", lh.ap_dung(lc, [], _t(8)), 28800)
	la("chưa cấp quyền", lh.ap_dung((lh.THEO_LICH, None), [], _t(8)), None)
	la("có lịch hôm nay, bấm ngoài khung ca", lh.ap_dung(lc, [ca_n], _t(8)), None)
	la("ca qua đêm hôm qua còn chạy", lh.ap_dung(lc, [dict(ca_n, ngay="2026-12-13", gio_vao="22:00", gio_ra="06:00")], _t(2)), None)
	la("ca qua đêm hôm qua đã hết", lh.ap_dung(lc, [dict(ca_n, ngay="2026-12-13", gio_vao="22:00", gio_ra="06:00")], _t(7)), 28800)
	la("lịch hôm qua thường đã hết", lh.ap_dung(lc, [dict(ca_n, ngay="2026-12-13")], _t(8)), 28800)
	la("lịch đã huỷ không tính", lh.ap_dung(lc, [dict(ca_n, trang_thai=cc.HUY)], _t(8)), 28800)
	la("ca phát sinh không phải lịch", lh.ap_dung(lc, [dict(ca_n, phat_sinh=1)], _t(8)), 28800)
	moi = lh.gia_tri_dong_moi(28800, _t(9, 30))
	la("dòng mới: Đã gửi ngay, không chờ duyệt", (moi["trang_thai"], moi["linh_hoat"], moi["chuan_giay"], moi["gio_ra"]), (cc.DA_GUI, 1, 28800, "01:30"))
	la("chưa bật tự duyệt cho cả tiệm", cc.lay_cai_dat({})["tu_duyet_phat_sinh"], 0)


@ca("v800 #749 nhiều lượt trong ngày: lượt ra rồi bấm lại ra dòng mới; lượt đang mở thì Ra; chuẩn giữ theo lúc chấm")
def _nhieu_luot():
	cd = _cd()
	a = _lh(_t(8), _t(12))
	b = _lh(_t(12, 2), None)
	d = lambda *x: [dict(r) for r in x]
	la("lượt đầu đã ra, bấm tiếp là Ca phát sinh mới", cc.chon_ca_cham(d(a), _t(12, 1), cd)[0], "phat_sinh")
	la("lượt đang mở thì Ra", cc.chon_ca_cham(d(a, b), _t(14), cd)[0], "ra")
	la("lượt đang mở qua nửa đêm vẫn Ra được", cc.chon_ca_cham(d(_lh(_t(22), None, gio_ra=lh.gio_ra_han(_t(22)))), _t(2, ngay="2026-12-15"), cd)[0], "ra")
	cu = _lh(_t(8), _t(16), chuan_giay=21600)
	la("đổi chế độ về sau không đổi công đã tính", _tinh([cu])[0][1]["chuan"], 21600)
	la("chuẩn 6 giờ làm 6 giờ", _tinh([_lh(_t(8), _t(14), chuan_giay=21600)])[0][1]["cong"], 1.0)


@ca("v800 #749 tóm tắt màn Chấm công: đang làm, giờ vào, đã làm, còn thiếu, dự kiến đủ 8 giờ")
def _tom_tat():
	cd = _cd()
	la("chưa có dòng", lh.tom_tat([], cd, _t(9)), None)
	t = lh.tom_tat([_lh(_t(8), _t(12)), _lh(_t(13), None)], cd, _t(15))
	la("đã làm 4 giờ + 2 giờ", t["da_lam_giay"], 6 * 3600)
	la("còn thiếu, dự kiến", (t["con_thieu_giay"], t["du_kien"]), (2 * 3600, "17:00"))
	la("đang làm, giờ vào đầu ngày", (t["dang_lam"], t["vao_dau"]), (1, "08:00"))
	x = lh.tom_tat([_lh(_t(8), _t(16, 30))], cd, _t(17))
	la("đủ rồi không còn thiếu, không dự kiến", (x["con_thieu_giay"], x["du_kien"], x["dang_lam"], x["k"]), (0, "", 0, "du_gio"))


@ca("v800 #749 quyền đặt chế độ trên máy chủ: Kế toán, giám đốc; người thường không; không tự đặt cho mình")
def _quyen():
	hs = {"nguoi_dung": "a@x.test"}
	la("kế toán đặt được", lh.kiem_nguoi_dat({"Accounts Manager"}, hs, "b@x.test"), "")
	la("giám đốc đặt được", lh.kiem_nguoi_dat({"Giám đốc"}, hs, "b@x.test"), "")
	dung("nhân viên thường không", lh.kiem_nguoi_dat({"Employee"}, hs, "b@x.test"))
	dung("quản lý bộ phận chưa được gán quyền này", lh.kiem_nguoi_dat({"Employee", "Sales User"}, hs, "b@x.test"))
	dung("không tự cấp cho chính mình", "chính mình" in lh.kiem_nguoi_dat({"Accounts Manager"}, hs, "a@x.test"))
	hom_nay = datetime.date(2026, 12, 13)
	la("hợp lệ", lh.kiem_dat(lh.LINH_HOAT, "2026-12-14", "8", hom_nay)[1:], (28800, datetime.date(2026, 12, 14)))
	la("trống là 8 giờ", lh.kiem_dat(lh.LINH_HOAT, "2026-12-14", "", hom_nay)[1], 28800)
	la("trống, bán thời gian là 5 giờ", lh.kiem_dat(lh.LINH_HOAT, "2026-12-14", "", hom_nay, "Bán thời gian")[1], 18000)
	la("bán thời gian ghi giờ riêng thì giữ", lh.kiem_dat(lh.LINH_HOAT, "2026-12-14", "6", hom_nay, "Bán thời gian")[1], 21600)
	la("từ hôm nay được", lh.kiem_dat(lh.LINH_HOAT, "2026-12-13", 8, hom_nay)[0], "")
	dung("ngày đã qua bị chặn, không hồi tố", "hôm nay trở đi" in lh.kiem_dat(lh.LINH_HOAT, "2026-12-12", 8, hom_nay)[0])
	dung("chế độ lạ", lh.kiem_dat("Tự do", "2026-12-14", 8, hom_nay)[0])
	dung("thiếu ngày", lh.kiem_dat(lh.LINH_HOAT, "", 8, hom_nay)[0])
	dung("giờ chuẩn 0", lh.kiem_dat(lh.LINH_HOAT, "2026-12-14", 0, hom_nay)[0])
	dung("giờ chuẩn 13", lh.kiem_dat(lh.LINH_HOAT, "2026-12-14", 13, hom_nay)[0])
	dung("giờ chuẩn chữ", lh.kiem_dat(lh.LINH_HOAT, "2026-12-14", "tám", hom_nay)[0])
	la("giờ chuẩn 7,5 giờ", lh.kiem_dat(lh.LINH_HOAT, "2026-12-14", "7.5", hom_nay)[1], 27000)


class _Doc:
	"""Dòng lịch giả: chỉ giữ giá trị được ghi."""
	ghi = []

	def __init__(self, gt):
		self.gt = dict(gt)
		self.flags = frappe._dict()
		self.name = "LC-GIA"

	def insert(self, **k):
		_Doc.ghi.append(dict(self.gt))

	def as_dict(self):
		return dict(self.gt, name=self.name)


@ca("v800 #749 nối dây: ghi dòng lịch của người linh hoạt Đã gửi ngay và không tạo đơn duyệt; người thường vẫn chờ duyệt như cũ")
def _noi_day():
	from vagabond import yeu_cau_ns as yc
	goc_doc, goc_yc = frappe.get_doc, yc.tao_phat_sinh
	don = []
	frappe.get_doc = lambda gt: _Doc(gt)
	yc.tao_phat_sinh = lambda doc, hs: don.append(doc)
	hs = frappe._dict(nhan_vien="HR-EMP-TEST1", ho_ten="Nhân viên thử", bo_phan="BP", loai_nv="Toàn thời gian")
	bg = cc.luc(_t(9, 30))
	try:
		_Doc.ghi.clear()
		r = cc._tao_phat_sinh(hs, bg, "d1", _cd(), 28800)
		la("người linh hoạt: Đã gửi, cờ, chuẩn, hạn ra", (r["trang_thai"], r["linh_hoat"], r["chuan_giay"], r["gio_ra"]), (cc.DA_GUI, 1, 28800, "01:30"))
		la("không tạo đơn chờ duyệt, không gửi quản lý", don, [])
		r2 = cc._tao_phat_sinh(hs, bg, "d1", _cd())
		la("người thường: chờ duyệt như cũ, giờ ra tạm", (r2["trang_thai"], r2.get("linh_hoat"), r2["gio_ra"]), (cc.CHO_DUYET, None, "23:59"))
		la("người thường vẫn tạo đơn duyệt", len(don), 1)
		r3 = cc._tao_phat_sinh(hs, bg, "d1", _cd(tu_duyet_phat_sinh=1))
		la("tự duyệt toàn tiệm vẫn là công tắc riêng", (r3["trang_thai"], len(don)), (cc.DA_GUI, 1))
		r4 = cc._tao_phat_sinh(hs, bg, "d1", _cd(), None)
		la("chưa cấp quyền (chuẩn None) vẫn chờ duyệt", r4["trang_thai"], cc.CHO_DUYET)
	finally:
		frappe.get_doc, yc.tao_phat_sinh = goc_doc, goc_yc
	la("chuỗi đầy đủ: dòng vừa ghi tính ra 1 công khi đủ 8 giờ", _tinh([frappe._dict(dict(_Doc.ghi[0], name="LC-A", vao_luc=_t(9, 30), ra_luc=_t(17, 30), nghi_giua=0, he_so=1, can_ra=1, cho_xac_nhan=0, diem="d1"))])[0][1]["cong"], 1.0)
