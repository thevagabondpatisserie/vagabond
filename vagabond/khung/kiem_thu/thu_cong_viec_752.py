"""Ca kiểm v752: Công việc của ca (giao việc tự động, xong việc mới được Ra ca, điểm tháng).

Anh Việt duyệt 08/12/2026 (ảnh duyệt 1 tới 5): chốt 1A (Không làm được kèm lý do vẫn Ra ca, quản lý
xét sau), 2A (vi phạm ghi số lần, số tiền để trừ vào thưởng hay KPI, không trừ lương). Góp ý thêm:
tên người bấm Đã xong, thang 10 điểm, điểm tháng dưới mức đưa vào đánh giá, video bằng chứng.
Dữ liệu trong ca là dữ liệu giả.
"""

import base64
import datetime
import re
import subprocess
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import cong_viec as cv

GOC = Path(__file__).resolve().parents[3]
DM = {"ca": {"FT", "FS"}, "diem": {"d1", "d2"}, "bo_phan": {"BP Quầy", "BP Bếp"}, "chuc_vu": {"nhan_vien", "ql_diem"},
	"nhan_vien": {"NV-A", "NV-B", "NV-C"}}


def _q(**k):
	q = {"ten": "Đóng cửa ca tối", "viec": [{"ten": "Tắt đèn bảng hiệu", "bang_chung": "anh"}, {"ten": "Đóng lò nướng"}],
		"doi_tuong": "ca", "gia_tri": ["FT"], "lap": "ngay"}
	q.update(k)
	loi, g = cv.chuan_quy_tac(q, DM, "2026-12-08")
	assert not loi, loi
	g["tu_ngay"], g["tu_luc"] = "2026-12-01", ""
	return g


def _r(name, nv, **k):
	r = {"name": name, "ngay": "2026-12-08", "nhan_vien": nv, "ho_ten": "Người " + nv, "bo_phan": "BP Quầy", "diem": "d1", "ca": "FT",
		"ten_ca": "Full Tối", "gio_vao": "14:00", "gio_ra": "22:30", "trang_thai": "Đã gửi", "phat_sinh": 0, "vao_luc": None}
	r.update(k)
	return r


def _v(**k):
	v = {"name": "VC-1", "trang_thai": cv.CHUA, "han_den": "2026-12-08 22:30:00", "chan_ra": 1, "cho_muon": 1, "phat_muon": 1, "tien_muon": 20000,
		"phat_khong": 1, "tien_khong": 50000, "nhan_vien": "", "nv_xong": "", "cach": "chung", "ten_viec": "Tắt đèn", "cau_hinh": "q1"}
	v.update(k)
	return v


@ca("v752 cài đặt: mức đạt 8, giữ video 30 ngày; 0 là 0, ô ngoài khoảng về mặc định")
def _cai_dat():
	cd = cv.lay_cai_dat({})["cai_dat"]
	la("mặc định", (cd["chan_dem"], cd["muc_dat"], cd["giu_video_ngay"], cd["bao_khong"]), (1, 8, 30, 1))
	cd = cv.lay_cai_dat({"cai_dat": {"chan_dem": 0, "muc_dat": 0, "giu_video_ngay": 999}})["cai_dat"]
	la("0 giữ là 0", (cd["chan_dem"], cd["muc_dat"]), (0, 0))
	la("999 ngày về mặc định", cd["giu_video_ngay"], 30)
	loi, _x = cv.kiem_khoi({"cai_dat": {"muc_dat": 11}}, {}, DM, "2026-12-08")
	dung("mức 11 bị chặn: " + loi, "từ 0 tới 10" in loi)
	loi, x = cv.kiem_khoi({"cai_dat": {"muc_dat": 0, "chan_dem": False}}, {}, DM, "2026-12-08")
	la("lưu 0 và False", (loi, x["cai_dat"]["muc_dat"], x["cai_dat"]["chan_dem"]), ("", 0, 0))


@ca("v752 cấu hình: mã danh mục kiểm lại ở đường ghi, giao theo nhân viên luôn là việc riêng, khung giờ đủ hai đầu, tiền trong trần")
def _quy_tac():
	loi, _g = cv.chuan_quy_tac({"ten": "X", "viec": ["A"], "doi_tuong": "ca", "gia_tri": ["CA-LA"]}, DM, "2026-12-08")
	dung("ca lạ bị chặn: " + loi, "không còn trong danh mục" in loi)
	loi, _g = cv.chuan_quy_tac({"ten": "X", "viec": ["A"], "doi_tuong": "ca", "gia_tri": ["FT"], "diem": ["d9"]}, DM, "2026-12-08")
	dung("điểm lạ bị chặn: " + loi, "Điểm làm d9" in loi)
	loi, g = cv.chuan_quy_tac({"ten": "X", "viec": ["A"], "doi_tuong": "nhan_vien", "gia_tri": ["NV-A"], "cach": "chung"}, DM, "2026-12-08")
	la("nhân viên thì riêng", (loi, g["cach"]), ("", "rieng"))
	loi, _g = cv.chuan_quy_tac({"ten": "X", "viec": ["A"], "doi_tuong": "ca", "gia_tri": ["FT"], "tu": "21:45"}, DM, "2026-12-08")
	dung("thiếu giờ kết thúc: " + loi, "đủ giờ bắt đầu và giờ kết thúc" in loi)
	loi, g = cv.chuan_quy_tac({"ten": "X", "viec": ["A"], "doi_tuong": "ca", "gia_tri": ["FT"], "tu": "9:05", "den": "10:00"}, DM, "2026-12-08")
	la("giờ đệm số 0", (g["tu"], g["den"]), ("09:05", "10:00"))
	loi, _g = cv.chuan_quy_tac({"ten": "X", "viec": ["A"], "doi_tuong": "ca", "gia_tri": ["FT"], "tien_khong": 10000001}, DM, "2026-12-08")
	dung("quá trần tiền: " + loi, "Số tiền vi phạm" in loi)
	loi, g = cv.chuan_quy_tac({"ten": "X", "viec": ["A"], "doi_tuong": "ca", "gia_tri": ["FT"], "tien_khong": "50.000", "phat_khong": 1}, DM, "2026-12-08")
	la("tiền có dấu chấm", g["tien_khong"], 50000)
	loi, _g = cv.chuan_quy_tac({"ten": "X", "viec": ["A"], "doi_tuong": "ca", "gia_tri": ["FT"], "lap": "thu"}, DM, "2026-12-08")
	dung("chọn thứ mà chưa chọn: " + loi, "ít nhất một thứ" in loi)
	loi, _g = cv.chuan_quy_tac({"ten": "X", "viec": [], "doi_tuong": "ca", "gia_tri": ["FT"]}, DM, "2026-12-08")
	dung("không có việc: " + loi, "ít nhất một việc" in loi)
	loi, _g = cv.chuan_quy_tac({"ten": "X", "viec": [{"ten": "A", "bang_chung": "ghi_am"}], "doi_tuong": "ca", "gia_tri": ["FT"]}, DM, "2026-12-08")
	dung("bằng chứng lạ: " + loi, "không hợp lệ" in loi)


@ca("v752 mốc áp: cấu hình mới hay vừa sửa áp từ lúc lưu (không dựng việc cho ca đã qua); không đổi thì giữ mốc cũ; mốc người gửi lên không tin")
def _moc_ap():
	du = {"quy_tac": [{"ten": "A", "viec": ["Lau bàn"], "doi_tuong": "ca", "gia_tri": ["FT"], "tu_ngay": "2026-01-01", "tu_luc": "2026-01-01 00:00:00"}]}
	loi, k1 = cv.kiem_khoi(du, {}, DM, "2026-12-08", "2026-12-08 21:00:00")
	q1 = k1["quy_tac"][0]
	la("mới: mốc là lúc lưu", (loi, q1["tu_ngay"], q1["tu_luc"]), ("", "2026-12-08", "2026-12-08 21:00:00"))
	loi, k2 = cv.kiem_khoi({"quy_tac": [dict(q1, tu_ngay="2020-01-01", tu_luc="")]}, k1, DM, "2026-12-10", "2026-12-10 08:00:00")
	la("không đổi: giữ mốc cũ", (k2["quy_tac"][0]["tu_ngay"], k2["quy_tac"][0]["tu_luc"]), ("2026-12-08", "2026-12-08 21:00:00"))
	sua = dict(q1, viec=q1["viec"] + [{"ten": "Đổ rác"}])
	loi, k3 = cv.kiem_khoi({"quy_tac": [sua]}, k1, DM, "2026-12-10", "2026-12-10 08:00:00")
	la("sửa: mốc mới", (k3["quy_tac"][0]["tu_ngay"], k3["quy_tac"][0]["tu_luc"]), ("2026-12-10", "2026-12-10 08:00:00"))
	la("việc cũ giữ mã", k3["quy_tac"][0]["viec"][0]["ma"], q1["viec"][0]["ma"])
	# Ca kết thúc trước mốc áp thì không dựng việc (không thành Quá hạn oan).
	g = dict(q1)
	la("ca 14:00 tới 18:00 đã qua lúc lưu", cv.viec_can_tao([_r("LC-1", "NV-A", gio_ra="18:00")], [g], {}), [])
	la("ca tới 22:30 vẫn có việc", len(cv.viec_can_tao([_r("LC-1", "NV-A")], [g], {})), 1)


@ca("v752 dựng việc: việc chung một nhóm ca chỉ một dòng, việc riêng mỗi người một dòng; ca phát sinh, chưa vào ca (khi bật) không có việc")
def _dung_viec():
	ds = [_r("LC-1", "NV-A"), _r("LC-2", "NV-B"), _r("LC-3", "NV-C", diem="d2")]
	chung = cv.viec_can_tao(ds, [_q()], {})
	la("2 việc x 2 điểm", len(chung), 4)
	la("không trùng khoá", len({x["khoa"] for x in chung}), 4)
	dung("việc chung không gắn người", all(x["cach"] == "chung" and not x["nhan_vien"] for x in chung))
	rieng = cv.viec_can_tao(ds, [_q(cach="rieng")], {})
	la("riêng: 2 việc x 3 người", len(rieng), 6)
	dung("riêng gắn đúng người", {x["nhan_vien"] for x in rieng} == {"NV-A", "NV-B", "NV-C"})
	la("phát sinh không có việc", cv.viec_can_tao([_r("LC-9", "NV-A", phat_sinh=1)], [_q()], {}), [])
	la("ca khác không có việc", cv.viec_can_tao([_r("LC-9", "NV-A", ca="FS")], [_q()], {}), [])
	la("chưa vào ca", cv.viec_can_tao([_r("LC-1", "NV-A")], [_q(chi_khi_vao=1)], {}), [])
	la("đã vào ca", len(cv.viec_can_tao([_r("LC-1", "NV-A", vao_luc="2026-12-08 14:01:00")], [_q(chi_khi_vao=1)], {})), 2)
	la("tắt cấu hình", cv.viec_can_tao(ds, [_q(hoat_dong=0)], {}), [])
	la("theo chức vụ", len(cv.viec_can_tao(ds, [_q(doi_tuong="chuc_vu", gia_tri=["ql_diem"])], {"NV-B": "ql_diem"})), 2)
	la("chọn thứ: 08/12/2026 là thứ Ba", (len(cv.viec_can_tao([ds[0]], [_q(lap="thu", thu=[1])], {})), len(cv.viec_can_tao([ds[0]], [_q(lap="thu", thu=[0])], {}))), (2, 0))
	la("một lần đúng ngày", len(cv.viec_can_tao([ds[0]], [_q(lap="mot_lan", ngay="2026-12-08")], {})), 2)
	# Thành viên: người cùng ca, cùng điểm thuộc nhóm việc chung; người khác điểm thì không.
	v = chung[0]
	dung("cùng nhóm", cv.la_thanh_vien(v, ds[1], ""))
	dung("khác điểm", not cv.la_thanh_vien(v, ds[2], ""))


@ca("v752 khung giờ: bỏ trống là giờ ca; ca qua đêm, khung sau nửa đêm tính sang ngày hôm sau")
def _han():
	t1, t2 = cv.han_viec({}, _r("LC-1", "NV-A"))
	la("trong giờ ca", (str(t1), str(t2)), ("2026-12-08 14:00:00", "2026-12-08 22:30:00"))
	t1, t2 = cv.han_viec({"tu": "21:45", "den": "22:30"}, _r("LC-1", "NV-A"))
	la("khung riêng", (str(t1), str(t2)), ("2026-12-08 21:45:00", "2026-12-08 22:30:00"))
	dem = _r("LC-1", "NV-A", gio_vao="22:00", gio_ra="06:00")
	t1, t2 = cv.han_viec({"tu": "05:00", "den": "05:45"}, dem)
	la("qua đêm", (str(t1), str(t2)), ("2026-12-09 05:00:00", "2026-12-09 05:45:00"))
	t1, t2 = cv.han_viec({"tu": "23:30", "den": "00:30"}, dem)
	la("vắt nửa đêm", (str(t1), str(t2)), ("2026-12-08 23:30:00", "2026-12-09 00:30:00"))


@ca("v752 trạng thái và điểm: 10 đúng hạn, 5 muộn, 0 quá hạn; quản lý chấm lại thắng; Không làm được chờ xét không tính điểm")
def _tinh():
	bg = "2026-12-08 22:00:00"
	la("chưa làm", cv.tinh_viec(_v(), bg)["k"], "chua")
	t = cv.tinh_viec(_v(), "2026-12-08 22:31:00")
	la("quá hạn", (t["k"], t["diem"], t["vi_pham"], t["tien"]), ("qua_han", 0, 1, 50000))
	t = cv.tinh_viec(_v(trang_thai=cv.XONG, luc_xong="2026-12-08 21:50:00"), bg)
	la("xong", (t["k"], t["chu"], t["diem"], t["vi_pham"]), ("xong", "Xong 21:50", 10, 0))
	t = cv.tinh_viec(_v(trang_thai=cv.XONG_MUON, luc_xong="2026-12-08 22:41:00"), bg)
	la("xong muộn", (t["k"], t["diem"], t["vi_pham"], t["tien"]), ("xong_muon", 5, 1, 20000))
	t = cv.tinh_viec(_v(trang_thai=cv.XONG_MUON, phat_muon=0), bg)
	la("muộn không bật vi phạm", (t["vi_pham"], t["tien"]), (0, 0))
	la("quản lý chấm 8", cv.tinh_viec(_v(trang_thai=cv.XONG, diem_qly="8"), bg)["diem"], 8)
	la("quản lý chấm 0 là 0", cv.tinh_viec(_v(trang_thai=cv.XONG, diem_qly=0), bg)["diem"], 0)
	la("ô điểm trống là máy tự cho", cv.tinh_viec(_v(trang_thai=cv.XONG, diem_qly=""), bg)["diem"], 10)
	t = cv.tinh_viec(_v(trang_thai=cv.KHONG), "2026-12-09 08:00:00")
	la("chờ xét", (t["k"], t["diem"], t["vi_pham"]), ("khong", None, 0))
	t = cv.tinh_viec(_v(trang_thai=cv.KHONG, xet=cv.CHAP_NHAN), bg)
	la("chấp nhận", (t["k"], t["diem"], t["vi_pham"]), ("chap_nhan", None, 0))
	t = cv.tinh_viec(_v(trang_thai=cv.KHONG, xet=cv.KHONG_CHAP_NHAN), bg)
	la("không chấp nhận", (t["k"], t["diem"], t["vi_pham"], t["tien"]), ("khong_nhan", 0, 1, 50000))


@ca("v752 chặn Ra ca (1A): Chưa làm chặn; Đã xong, Xong muộn, Không làm được đều mở; việc Chỉ nhắc thì thôi")
def _chan():
	ds = [_v(name="a", ten_viec="Tắt đèn"), _v(name="b", trang_thai=cv.XONG), _v(name="c", trang_thai=cv.KHONG), _v(name="d", cau_hinh="q2", ten_viec="Lau kính")]
	qt = [{"ma": "q1", "chan_ra": 1}, {"ma": "q2", "chan_ra": 0}]
	la("chỉ việc chưa làm có chặn", [v["name"] for v in cv.con_chan(ds, qt)], ["a"])
	la("đổi sang Chỉ nhắc, Tắt hay việc đã xoá thì thôi giữ ngay, dù dòng việc đã giao lúc còn khoá", [cv.con_chan(ds, x) for x in ([{"ma": "q1", "chan_ra": 0}], [{"ma": "q1", "chan_ra": 1, "hoat_dong": 0}], [])], [[], [], []])
	cau = cv.cau_chan(cv.con_chan(ds, qt))
	dung("câu nói số việc, tên việc và cách gỡ: " + cau, "Còn 1 việc" in cau and "Tắt đèn" in cau and "Không làm được" in cau)
	nhieu = [_v(name=str(i), ten_viec="Việc %d" % i) for i in range(5)]
	dung("năm việc rút gọn", "và 2 việc nữa" in cv.cau_chan(nhieu))
	la("đúng hạn", cv.xong_hay_muon(_v(), "2026-12-08 22:30:00"), cv.XONG)
	la("quá hạn cho muộn", cv.xong_hay_muon(_v(), "2026-12-08 22:30:01"), cv.XONG_MUON)
	la("quá hạn không cho muộn", cv.xong_hay_muon(_v(cho_muon=0), "2026-12-08 22:30:01"), None)


@ca("v752 kiem_ra_ca: còn việc chặn thì ném lỗi trước khi ghi Ra ca; công tắc tắt, Không làm được, không có dòng lịch thì cho ra")
def _kiem_ra_ca():
	class Chan(Exception):
		pass

	def nem(msg, *a, **k):
		raise Chan(msg)

	goc = (cv.cai_dat, cv.dam_bao, cv.viec_cua_dong, cv.frappe.throw)
	da_dung = []
	viec = {"r1": [_v(name="a", ten_viec="Tắt đèn")], "r2": [_v(name="b", trang_thai=cv.KHONG)]}
	try:
		cv.dam_bao = lambda ds, c: da_dung.extend(ds)
		cv.viec_cua_dong = lambda r: viec.get(r, [])
		cv.frappe.throw = nem
		cv.cai_dat = lambda: cv.lay_cai_dat({"cai_dat": {"chan_dem": 0}, "quy_tac": [{"ma": "q1", "ten": "Q", "hoat_dong": 1, "chan_ra": 1}]})
		try:
			cv.kiem_ra_ca(["r1", "r2"])
			dung("còn việc chặn phải ném lỗi", False)
		except Chan as e:
			dung("câu chặn nói tên việc: " + str(e), "Tắt đèn" in str(e))
		la("dựng việc còn thiếu trước khi đọc", da_dung, ["r1", "r2"])
		cv.kiem_ra_ca(["r2"])
		cv.kiem_ra_ca([])
		cv.cai_dat = lambda: cv.lay_cai_dat({"cai_dat": {"chan_dem": 0}, "quy_tac": [{"ma": "q1", "ten": "Q", "hoat_dong": 1, "chan_ra": 0}]})
		cv.kiem_ra_ca(["r1"])
		dung("Không làm được, rỗng, công tắc tắt đều cho ra", True)
	finally:
		cv.cai_dat, cv.dam_bao, cv.viec_cua_dong, cv.frappe.throw = goc


@ca("v752 Codex #690: chưa tới đầu khung giờ thì chưa bấm Đã xong được; tới giờ thì được")
def _chua_toi():
	v = _v(han_tu="2026-12-08 21:45:00", han_den="2026-12-08 22:00:00")
	la("14:00 chưa tới giờ", cv.chua_toi_gio(v, "2026-12-08 14:00:00"), "21:45")
	la("21:45 tới giờ", cv.chua_toi_gio(v, "2026-12-08 21:45:00"), "")
	la("không có khung", cv.chua_toi_gio(_v(han_tu=None), "2026-12-08 14:00:00"), "")
	from vagabond.khung.kiem_thu.nen import Doi
	m = cv.cho_man_nv(Doi(dict(v, ten_viec="Tắt đèn", bang_chung="", ho_ten_xong="", ly_do="", cach="chung")), "2026-12-08 14:00:00")
	la("màn nhân viên: chưa cho xong, nói giờ bắt đầu", (m["duoc_xong"], m["chua_toi"]), (0, "21:45"))
	m = cv.cho_man_nv(Doi(dict(v, ten_viec="Tắt đèn", bang_chung="", ho_ten_xong="", ly_do="", cach="chung")), "2026-12-08 21:50:00")
	la("trong khung thì cho xong", (m["duoc_xong"], m["chua_toi"]), (1, ""))
	src = (GOC / "vagabond" / "cong_viec.py").read_text()
	i = src.index("def _danh_dau(")
	dung("đường ghi kiểm đầu khung trước khi ghi Xong", src.index("chua_toi_gio(v, bg)", i) < src.index('gt["trang_thai"] = tt', i))


@ca("v752 Codex #690: người chịu việc theo lịch hiện tại: đổi người, ca huỷ, nghỉ đã duyệt; quản lý bộ phận chỉ thấy người trong phạm vi")
def _nguoi_chiu():
	a = _r("L1", "NV-A", bo_phan="BP Quầy")
	b = _r("L2", "NV-B", bo_phan="BP Bếp")
	chung = _v(name="c1", nhom="ca:FT", ngay="2026-12-08", diem="d1", cach="chung", bo_phan="BP Quầy")
	rieng = _v(name="r1", nhom="lc:L1", ngay="2026-12-08", diem="d1", cach="rieng", nhan_vien="NV-A", bo_phan="BP Quầy")
	la("việc chung: cả hai bộ phận", cv.nguoi_cua_viec(chung, [a, b], {}, set()), ["NV-A", "NV-B"])
	la("việc riêng: người trên dòng", cv.nguoi_cua_viec(rieng, [a, b], {}, set()), ["NV-A"])
	doi = dict(a, nhan_vien="NV-C")
	la("dòng đổi người (Làm thay): người mới", cv.nguoi_cua_viec(rieng, [doi, b], {}, set()), ["NV-C"])
	la("ca đã huỷ (không còn trong lịch Đã gửi): không ai", cv.nguoi_cua_viec(rieng, [b], {}, set()), [])
	la("nghỉ đã duyệt: không ai", cv.nguoi_cua_viec(rieng, [a, b], {}, {"L1"}), [])
	la("việc chung bỏ người nghỉ", cv.nguoi_cua_viec(chung, [a, b], {}, {"L2"}), ["NV-A"])
	bg = "2026-12-09 01:00:00"
	tv = {"r1": cv.nguoi_cua_viec(rieng, [doi, b], {}, set())}
	kq = cv.diem_thang([rieng], tv, bg, 8)
	la("quá hạn: người mới chịu, người cũ không", sorted(kq), ["NV-C"])
	la("ca huỷ: không ai chịu điểm", cv.diem_thang([rieng], {"r1": []}, bg, 8), {})
	tv = {"c1": ["NV-A", "NV-B"]}
	trong = {("NV-A", "2026-12-08", "d1")}
	la("quản lý Quầy: chỉ người Quầy", sorted(cv.diem_thang([chung], tv, bg, 8, trong)), ["NV-A"])
	la("xem mọi nơi: cả hai", sorted(cv.diem_thang([chung], tv, bg, 8)), ["NV-A", "NV-B"])
	xong = _v(name="x1", nhom="ca:FT", ngay="2026-12-08", diem="d1", cach="chung", trang_thai=cv.XONG, nv_xong="NV-B",
		luc_xong="2026-12-08 22:00:00")
	la("việc người Bếp bấm xong: quản lý Quầy không thấy", cv.diem_thang([xong], {"x1": ["NV-A", "NV-B"]}, bg, 8, trong), {})
	# Codex #690 vòng 4: việc chung chép bộ phận của dòng đầu (Quầy); quản lý Bếp vẫn thấy việc vì có
	# thành viên Bếp, và điểm người Bếp bấm xong vẫn vào báo cáo của quản lý Bếp.
	bep = lambda r: r.get("bo_phan") == "BP Bếp"
	quay = lambda r: r.get("bo_phan") == "BP Quầy"
	dung("quản lý Bếp thấy việc chung có thành viên Bếp", cv.trong_pham_vi_viec(chung, None, [a, b], {}, bep))
	dung("quản lý Quầy thấy (bộ phận trên việc)", cv.trong_pham_vi_viec(chung, None, [a, b], {}, quay))
	dung("không có thành viên Bếp thì quản lý Bếp không thấy", not cv.trong_pham_vi_viec(chung, None, [a], {}, bep))
	dung("việc riêng của người Quầy: quản lý Bếp không thấy", not cv.trong_pham_vi_viec(rieng, None, [a, b], {}, bep))
	la("điểm người Bếp bấm xong vào báo cáo quản lý Bếp", sorted(cv.diem_thang([xong], {"x1": ["NV-A", "NV-B"]}, bg, 8,
		{("NV-B", "2026-12-08", "d1")})), ["NV-B"])


@ca("v752 Codex #690: hai ca nối tiếp: nút Ra ca nói cả ca sau, thẻ việc hiện đủ việc của cả hai ca")
def _noi_tiep():
	from vagabond import cham_cong as cc
	from vagabond.khung.kiem_thu.nen import Doi
	cd = {"vao_som_phut": 30, "ra_muon_phut": 60, "noi_tiep": 1}
	a = _r("L1", "NV-A", gio_vao="06:00", gio_ra="14:00", vao_luc="2026-12-08 06:00:00", ra_luc=None)
	b = _r("L2", "NV-A", gio_vao="14:00", gio_ra="22:00", vao_luc=None, ra_luc=None)
	n = cc.nut_cham([a, b], "2026-12-08 21:00:00", cd)
	la("Ra ca ghi cho cả hai ca", (n["viec"], n["ca"]["name"], (n.get("ca2") or {}).get("name")), ("ra", "L1", "L2"))
	# Codex #690 vòng 2: ca sau chưa có giờ vào (lượt Ra ca mới ghi); cấu hình "Chỉ giao khi đã Vào ca"
	# vẫn phải giao việc ca sau trước khi cho Ra ca, theo giờ vào tự động là giờ bắt đầu ca sau.
	la("ca sau coi như vào lúc bắt đầu ca", str(n["ca2"]["vao_luc"])[:16], "2026-12-08 14:00")
	la("dòng gốc không bị sửa", b["vao_luc"], None)
	la("cấu hình Chỉ giao khi đã Vào ca vẫn giao việc ca sau", len(cv.viec_can_tao([n["ca2"]], [_q(chi_khi_vao=1)], {})), 2)
	la("ca đã có giờ vào giữ nguyên", cc.ca_noi_tiep_da_vao(dict(b, vao_luc="2026-12-08 14:05:00"))["vao_luc"], "2026-12-08 14:05:00")
	la("không có ca sau", cc.ca_noi_tiep_da_vao(None), None)
	goc = (cv.cai_dat, cv.dam_bao, cv.viec_cua_dong)
	viec = {"L1": [Doi(_v(name="v1", ten_viec="Việc ca sáng", trang_thai=cv.XONG))],
		"L2": [Doi(_v(name="v2", ten_viec="Việc ca chiều", han_tu=None, ten_ca="", bang_chung="", ho_ten_xong="", ly_do=""))]}
	for x in viec["L1"]:
		x.update({"han_tu": None, "bang_chung": "", "ho_ten_xong": "", "ly_do": ""})
	try:
		cv.cai_dat = lambda: {"cai_dat": {"chan_dem": 0}, "quy_tac": [{"ma": "q1", "ten": "Q", "hoat_dong": 1, "chan_ra": 1}]}
		cv.dam_bao = lambda ds, c=None: 0
		cv.viec_cua_dong = lambda r, chuc_vu=None: viec.get(r["name"], [])
		the = cv.cho_cua_toi(None, [n["ca"], n["ca2"]], "2026-12-08 21:00:00")
		la("thẻ có việc của cả hai ca", sorted(x["ma"] for x in the["ds"]), ["v1", "v2"])
		la("số việc còn chặn gồm ca sau", (the["tong"], the["xong"], the["con_chan"]), (2, 1, 1))
		dung("câu chặn nói việc ca sau: " + the["cau_chan"], "Việc ca chiều" in the["cau_chan"])
	finally:
		cv.cai_dat, cv.dam_bao, cv.viec_cua_dong = goc


@ca("v752 điểm tháng: việc xong tính cho người bấm; việc chung chưa làm tính cho cả nhóm; dưới mức đúng ngưỡng")
def _diem_thang():
	bg = "2026-12-31 23:00:00"
	viec = [
		_v(name="1", trang_thai=cv.XONG, nv_xong="NV-A"),
		_v(name="2", trang_thai=cv.XONG_MUON, nv_xong="NV-B"),
		_v(name="3", han_den="2026-12-10 22:30:00"),
		_v(name="4", trang_thai=cv.KHONG, nv_xong="NV-C"),
		_v(name="5", nhan_vien="NV-C", cach="rieng", han_den="2026-12-11 22:30:00"),
	]
	# Việc riêng: người chịu đọc theo lịch hiện tại (nguoi_cua_viec), không theo tên chép lúc dựng (Codex #690).
	tv = {"3": ["NV-A", "NV-B"], "5": ["NV-C"]}
	d = cv.diem_thang(viec, tv, bg, 8)
	la("A: 10 và 0", (d["NV-A"]["so"], d["NV-A"]["tb"], d["NV-A"]["dat"]), (2, 5.0, 0))
	la("B: 5 và 0, vi phạm 2", (d["NV-B"]["tb"], d["NV-B"]["vi_pham"], d["NV-B"]["tien"], d["NV-B"]["muon_khong"]), (2.5, 2, 70000, 2))
	la("C: chờ xét không tính, việc riêng quá hạn 0", (d["NV-C"]["so"], d["NV-C"]["tb"]), (1, 0.0))
	la("mức 0 thì ai cũng đạt", {x["dat"] for x in cv.diem_thang(viec, tv, bg, 0).values()}, {1})
	d = cv.diem_thang([_v(name="1", trang_thai=cv.XONG, nv_xong="NV-A")], {}, bg, 10)
	la("đúng 10 với mức 10 là đạt", d["NV-A"]["dat"], 1)


@ca("v752 tệp bằng chứng: video mp4 hay webm tối đa 8 MB, ảnh JPEG tối đa 600 KB; tệp khác bị chặn")
def _tep():
	mp4 = b"\x00\x00\x00\x18ftypmp42" + b"\x00" * 100
	loi, x = cv.doc_tep_video("data:video/mp4;base64," + base64.b64encode(mp4).decode())
	la("mp4", (loi, x[1]), ("", "mp4"))
	loi, x = cv.doc_tep_video(base64.b64encode(b"\x1a\x45\xdf\xa3" + b"\x00" * 50).decode())
	la("webm", (loi, x[1]), ("", "webm"))
	loi, _x = cv.doc_tep_video(base64.b64encode(b"MZ" + b"\x00" * 50).decode())
	dung("tệp lạ: " + loi, "mp4 hoặc webm" in loi)
	loi, _x = cv.doc_tep_video(base64.b64encode(b"\x00\x00\x00\x18ftyp" + b"\x00" * (cv.VIDEO_TOI_DA)).decode())
	dung("quá 8 MB: " + loi, "quá 8 MB" in loi)
	loi, _x = cv.doc_tep_anh(base64.b64encode(b"\xff\xd8\xff" + b"\x00" * 10).decode())
	la("jpeg", loi, "")
	loi, _x = cv.doc_tep_anh(base64.b64encode(b"\x89PNG" + b"\x00" * 10).decode())
	dung("png bị chặn", "JPEG" in loi)


@ca("v752 bỏ việc khỏi cấu hình: đúng các cặp (cấu hình, việc) thôi giao; tắt cấu hình cũng thôi giao")
def _bi_bo():
	a = {"quy_tac": [{"ma": "q1", "hoat_dong": 1, "viec": [{"ma": "v1"}, {"ma": "v2"}]}, {"ma": "q2", "hoat_dong": 1, "viec": [{"ma": "v9"}]}]}
	b = {"quy_tac": [{"ma": "q1", "hoat_dong": 1, "viec": [{"ma": "v1"}]}, {"ma": "q2", "hoat_dong": 0, "viec": [{"ma": "v9"}]}]}
	la("cặp bị bỏ", cv.viec_bi_bo(a, b), {("q1", "v2"), ("q2", "v9")})
	la("không đổi", cv.viec_bi_bo(a, a), set())


@ca("v752 mốc ngày: chip Hôm qua, 7 ngày, Tháng này; tháng 2 năm thường, tháng 31 ngày; nhắc trước hạn đúng khoảng")
def _ngay():
	hn = datetime.date(2026, 3, 1)
	la("hôm qua qua tháng", cv.khoang("hom_qua", hn), (datetime.date(2026, 2, 28), datetime.date(2026, 2, 28)))
	la("7 ngày", cv.khoang("7_ngay", hn)[0], datetime.date(2026, 2, 23))
	la("tháng này", cv.khoang("thang", datetime.date(2026, 12, 31)), (datetime.date(2026, 12, 1), datetime.date(2026, 12, 31)))
	la("tháng 2", cv.tom_tat_thang("2026-02"), (datetime.date(2026, 2, 1), datetime.date(2026, 2, 28)))
	la("tháng 12", cv.tom_tat_thang("2026-12")[1], datetime.date(2026, 12, 31))
	la("tháng sai", cv.tom_tat_thang("2026-13x"), (None, None))
	v = _v(nhac_phut=15, nhac=0)
	la("nhắc", [cv.can_nhac(v, t) for t in ("2026-12-08 22:14:00", "2026-12-08 22:15:00", "2026-12-08 22:30:00")], [False, True, False])
	la("đã nhắc thì thôi", cv.can_nhac(dict(v, nhac=1), "2026-12-08 22:20:00"), False)


@ca("v752 nối vào chấm công: Ra ca gọi kiem_ra_ca SAU khoá người, màn Chấm công có thẻ việc; giờ chạy nền và mã tin Zalo đã khai")
def _noi():
	src = (GOC / "vagabond" / "cham_cong.py").read_text()
	i_ra = src.index('cong_viec.kiem_ra_ca([x for x in (r, ca_noi_tiep_da_vao(r2)) if x])')
	dung("chặn trước khi ghi Ra ca", i_ra < src.index('_ghi_dong(r.name, {"ra_luc": bg'))
	dung("sau khi đọc lịch sau khoá", src.index("Đọc lịch SAU khoá") < i_ra)
	dung("thẻ việc trên màn có cả ca nối tiếp", '"viec": _viec_cua_ca(hs, [x for x in (ca, nut.get("ca2")) if x], bg)' in src)
	hk = (GOC / "vagabond" / "hooks.py").read_text()
	for h in ("vagabond.cong_viec.dung_hang_ngay", "vagabond.cong_viec.xoa_video_cu", "vagabond.cong_viec.nhac_truoc_han"):
		dung("lịch " + h, h in hk)
	from vagabond import kenh_zalo as kz
	for m in ("ns_viec_nhac", "ns_viec_khong", "ns_viec_danh_gia"):
		dung("tin " + m, m in kz.TIN)
	la("điều kiện nhắc", kz.DIEU_KIEN.get("viec_chua_xong"), "vagabond.cong_viec.con_viec_chua_xong")
	mau = re.findall(r'ma_tin="(ns_viec_[a-z_]+)"', (GOC / "vagabond" / "cong_viec.py").read_text())
	dung("mọi mã tin dùng đều đã khai", mau and all(m in kz.TIN for m in mau))


@ca("v752 màn Công việc chạy thật (hanh_vi/cong_viec_752.js)")
def _man():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/cong_viec_752.js"], cwd=GOC, capture_output=True, text=True, timeout=120)
	la(r.stdout[-1500:] + r.stderr[-1500:], r.returncode, 0)
	so = re.search(r"(\d+) ca dat, 0 ca hong", r.stdout)
	dung("đủ số ca", so and int(so.group(1)) >= 8)
