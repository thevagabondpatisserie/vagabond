# -*- coding: utf-8 -*-
"""v1300 (Quản lý cửa hàng xin 31/12/2026): Bảng chấm công lọc và xuất Excel theo chi nhánh. Dữ liệu giả."""
import inspect
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()
import frappe  # noqa: E402

from vagabond import bao_cao_ns as bc  # noqa: E402
from vagabond import cham_cong as cc  # noqa: E402

CD = [{"ma": "mot", "ten": "Quầy Một", "hoat_dong": 1}, {"ma": "hai", "ten": "Quầy Hai", "hoat_dong": 1}, {"ma": "cu", "ten": "Quầy Cũ", "hoat_dong": 0}]
CA_TIEM = (True, set(), set())


def _dong(ma, nv, diem, k="dung_gio", bp="PHA", ps=0, ngay="2027-01-04"):
	return frappe._dict(name=ma, nhan_vien=nv, ho_ten="Nhân Viên " + nv, bo_phan=bp, diem=diem, k=k, phat_sinh=ps, ngay=ngay, ten_ca="Ca Sáng", ca="s",
		gio_vao="06:00", gio_ra="14:30", vao_luc=ngay + " 06:00:00", ra_luc=ngay + " 14:30:00", trang_thai=cc.DA_GUI, sua_vao=None, sua_ra=None, cho_xac_nhan=0)


DS = [_dong("L1", "A", "mot"), _dong("L2", "A", "hai", "quen_ra"), _dong("L3", "B", "mot", "di_muon"), _dong("L4", "C", "hai"), _dong("L5", "D", ""),
	_dong("P1", "E", "mot", ps=1), _dong("P2", "F", "mot", ps=1), _dong("P3", "F", "hai", ps=1), _dong("L6", "G", "hai", bp="BEP")]


def _bang(che_do="thang", diem=None, pv=CA_TIEM, ds=None):
	def tinh(ds, cd, bg):
		return [(r, {"k": r.k, "chu": r.k, "mau": "g", "gio": 8, "cong": 1, "ps": r.phat_sinh, "muon": 5 if r.k == "di_muon" else 0}) for r in ds]
	with patch.object(cc, "_cd", lambda: dict(cc.MAC_DINH, diem=CD, gio_chuan_phat_sinh=8)), patch.object(cc, "dong_lich", lambda loc, chi_ma=None: list(DS if ds is None else ds)), \
			patch.object(cc, "tinh_nhieu", tinh), patch.object(cc, "_sua_gio_duoc", lambda: 1), patch.object(cc, "la_ke_toan_gd", lambda *a: True), \
			patch.object(cc.nghi_tuan_ns, "cua", lambda ds: {}), patch.object(cc.nghi_tuan_ns, "cho_man", lambda *a: {}), \
			patch.object(frappe.db, "get_value", lambda *a, **k: None, create=True):
		return cc.lam_bang_cong(che_do, "2027-01-04", "2027-01", bay_gio="2027-01-31 23:00:00", pv=pv, diem=diem)


def _nguoi(kq):
	return sorted(x["nhan_vien"] for x in kq["nguoi"])


@ca("v1300 lọc chi nhánh ở Hôm nay, Tuần, Tháng: chỉ ca của chi nhánh đó, số đếm theo đúng ca còn lại; ca chưa ghi chi nhánh có chỗ xem riêng")
def _loc():
	hn = _bang("hom_nay", "mot")
	la("ngày", ([x["ma"] for x in hn["dong"]], hn["dem"]["da_vao"], hn["diem"], hn["ten_diem"]), (["L3", "L1", "P1", "P2"], 4, "mot", "Quầy Một"))
	la("tuần", _nguoi(_bang("tuan", "hai")), ["A", "C", "F", "G"])
	la("tháng", _nguoi(_bang("thang", "mot")), ["A", "B", "E", "F"])
	a = next(x for x in _bang("thang", "mot")["nguoi"] if x["nhan_vien"] == "A")
	la("người làm hai nơi: chỉ cộng ca ở đây, không mang lỗi của nơi kia", (a["tong"]["so_ca"], a["tong"]["quen_ra"], a["mau"], a["mot_phan"], len(a["dong"])), (1, 0, "g", 1, 1))
	hai = _bang("thang", "hai|" + cc.DIEM_TRONG)
	la("chọn nhiều", (_nguoi(hai), hai["ten_diem"]), (["A", "C", "D", "F", "G"], "Quầy Hai, Chưa ghi chi nhánh"))
	la("loại trừ", (_nguoi(_bang("thang", "!mot")), _bang("thang", "!mot")["ten_diem"]), (["A", "C", "D", "F", "G"], "Trừ Quầy Một"))
	la("chọn đủ các nơi của một người thì lại là bảng đủ", next(x for x in _bang("thang", "mot|hai")["nguoi"] if x["nhan_vien"] == "F")["mot_phan"], 0)
	la("chưa ghi chi nhánh", _nguoi(_bang("thang", cc.DIEM_TRONG)), ["D"])
	la("cộng các chi nhánh bằng đúng bảng đủ", sum(x["tong"]["so_ca"] for d in ("mot", "hai", cc.DIEM_TRONG) for x in _bang("thang", d)["nguoi"]),
		sum(x["tong"]["so_ca"] for x in _bang("thang")["nguoi"]))


@ca("v1300 không lọc thì mọi số y như trước; Ca phát sinh làm trọn ở một chi nhánh giữ nguyên số tiếng cần, làm hai nơi thì không báo thiếu oan")
def _giu():
	day = _bang("thang")
	la("đủ người, không ai bị ghi một phần", (_nguoi(day), sum(x["mot_phan"] for x in day["nguoi"]), day["ten_diem"]), (list("ABCDEFG"), 0, ""))
	mot = {x["nhan_vien"]: x["tong"] for x in _bang("thang", "mot")["nguoi"]}
	het = {x["nhan_vien"]: x["tong"] for x in day["nguoi"]}
	la("làm trọn một nơi: cùng số", mot["E"], het["E"])
	dung("bảng đủ có số tiếng cần", het["F"].get("can_ps_gio", 0) > 0)
	la("làm hai nơi", (mot["F"]["gio_ps"], "thieu_ps_gio" in mot["F"], "can_ps_gio" in mot["F"]), (8, False, False))
	la("câu hỏi Khoá kỳ vẫn đếm cả tháng", (day["can_sua"], _bang("thang", "mot")["can_sua"], [x for x in _bang("thang", "mot")["nguoi"] if x["mau"] == "r"]), (1, 1, []))


@ca("v1300 lọc chi nhánh chỉ thu hẹp: người phụ trách một bộ phận không thấy thêm ai, hàng lọc chỉ có chi nhánh trong phạm vi của họ")
def _quyen():
	pv = (False, {"PHA"}, set())
	la("lọc Quầy Hai không ra người bộ phận khác", _nguoi(_bang("thang", "hai", pv)), ["A", "C", "F"])
	la("hàng lọc", [d["ten"] for d in _bang("thang", None, pv)["ds_diem"]], ["Quầy Một", "Quầy Hai", "Chưa ghi chi nhánh"])
	bep = _bang("thang", None, (False, {"BEP"}, set()))
	la("chỉ có ca ở một nơi", [d["ma"] for d in bep["ds_diem"]], ["hai"])
	la("chọn nơi không có ca của mình thì rỗng", _nguoi(_bang("thang", "mot", (False, {"BEP"}, set()))), [])
	la("cả tiệm thấy mọi chi nhánh đang dùng, chi nhánh ngưng thì ẩn", [d["ma"] for d in _bang("thang", None, ds=[])["ds_diem"]], ["mot", "hai"])
	la("chọn nơi không có ca trong kỳ vẫn có tên", _bang("thang", "cu", ds=[])["ten_diem"], "Quầy Cũ")
	try:
		_bang("thang", "la/../x")
		dung("chuỗi sai dạng phải bị chặn", False)
	except frappe.ValidationError:
		pass
	xoa = _bang("hom_nay", "bo-roi", ds=[])
	la("đang lọc chi nhánh đã xoá mà kỳ này không có ca: vẫn đọc được, còn mục để bỏ chọn", (xoa["dong"], xoa["ten_diem"], [d["ma"] for d in xoa["ds_diem"]]),
		([], "Chi nhánh đã xoá", ["mot", "hai", "bo-roi"]))
	la("chi nhánh đã xoá khỏi cài đặt: không lộ mã", cc.ds_chi_nhanh(["bo-roi"], CD, (False, set(), set())), [{"ma": "bo-roi", "ten": "Chi nhánh đã xoá"}])


@ca("v1300 tệp Excel ghi rõ chi nhánh ở tên tệp và dòng đầu; không lọc thì chữ cũ giữ nguyên; tệp tính lương không nhận chi nhánh")
def _tep():
	la("không lọc", cc.ghi_chu_ky("2027-01", {"khoa": 1}), "Bảng công tháng 01/2027. Đã khoá kỳ.")
	la("một chi nhánh", cc.ghi_chu_ky("2027-01", {"khoa": 1}, "Quầy Một", 2),
		"Bảng công tháng 01/2027. Đã khoá kỳ. Chi nhánh: Quầy Một. 2 người còn có ca ở chi nhánh khác, số ở đây chỉ là phần làm tại chi nhánh đang lọc.")
	la("đuôi tên tệp", [cc.duoi_tep_diem(x) for x in ("", "mot", cc.DIEM_TRONG, "mot|hai", "!mot")], ["", "-mot", "-chua-ghi-chi-nhanh", "-mot-hai", "-tru-mot"])
	la("bảng ngày", (bc.bang_ngay_xuat([], "2027-01-04", "Quầy Một")[0][0], bc.bang_ngay_xuat([], "2027-01-04")[0][0]),
		("Bảng chấm công ngày 04/01/2027. Chi nhánh: Quầy Một", "Bảng chấm công ngày 04/01/2027"))
	from vagabond import bang_ns, luong_ky
	for m in (luong_ky, bang_ns):
		dung("tệp tính lương đọc cả tiệm", "pv=(True, set(), set())" in inspect.getsource(m) and "diem=" not in "".join(
			x for x in inspect.getsource(m).splitlines() if "lam_bang_cong(" in x))
