"""v1008 Lịch tự chạy tự chuyển người từ ca dư sang ca trống. Dữ liệu giả."""

import datetime
from unittest.mock import patch

from vagabond import cham_cong as cc
from vagabond import lich_tu_chay as lt
from vagabond import tu_lo_lich as tl
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_lich_tu_chay_955 import T, _cd, _r

NV = [{"nhan_vien": n, "ho_ten": n, "loai_nv": lt.TOAN_TG, "bo_phan": "BP1"} for n in ("E1", "E2", "E3")]


def _lap(truoc, tay=(), nghi=None, gio=48, chi_diem=None, **k):
	"""Chạy _lap trên một bảng lịch giả ghi, xoá, đọc lại được. truoc, tay: (số ngày từ đầu tuần, người, ca[, điểm])."""
	cd = _cd()
	cd["bo_phan"]["BP1"].update(dict({"can_ca": 1, "toi_da_ca": 2, "gio_tuan": gio}, **k))
	bang, so = {}, [0]

	def them(d, nv, ma, diem="d1", tt=cc.NHAP):
		so[0] += 1
		bang["M%d" % so[0]] = _r("M%d" % so[0], str(d), nv, ma, tt, diem)
		return bang["M%d" % so[0]]
	for i, *x in truoc:
		them(T + datetime.timedelta(days=i - 7), *x, tt=cc.DA_GUI)
	tay_ma = {them(T + datetime.timedelta(days=i), *x).name for i, *x in tay}

	def doc(loc, chi=None):
		a, b = (str(cc.ngay(x)) for x in loc["ngay"][1])
		return [r for r in bang.values() if a <= r.ngay <= b]
	with patch.object(cc, "_nhan_vien_bp", lambda b, chi_nv=None: NV), patch.object(cc, "dong_lich", doc), patch.object(cc, "ma_nghi", lambda ds: set()), \
			patch.object(cc, "dong_moi", lambda d, hs, c, diem, tt: them(d, hs.nhan_vien, c["ma"], diem, tt)), \
			patch.object(lt.frappe, "delete_doc", lambda dt, ma, **q: bang.pop(ma), create=True), \
			patch.object(tl, "so_dung_ca", lambda d, b, c, diem: sum(1 for r in bang.values() if (r.ngay, r.ca, r.diem) == (str(d), c, diem))), \
			patch.object(tl, "_nghi", lambda *a: nghi or {}), patch.object(tl, "_lich_khoa", lambda nv, d: [dict(r, ma=r.name) for r in bang.values() if r.nhan_vien == nv]):
		n = lt._lap(cd, "BP1", T)[0]
	moi = sorted(((cc.ngay(r.ngay) - T).days, r.ca, r.nhan_vien) for r in bang.values() if r.ngay >= str(T) and r.name not in tay_ma and chi_diem in (None, r.diem))
	la("đếm bằng số ca máy đã lặp; ca xếp tay còn nguyên", (n if chi_diem is None else len(moi), tay_ma - set(bang)), (len(moi), set()))
	return moi


DU = [(i, "E3", "fs") for i in range(6)]   # ca sáng thứ Hai tới thứ Bảy, trống Chủ Nhật


@ca("v1008 ca trống mà ngày khác dư người thì chuyển một người sang, tổng số ca không đổi; không có chỗ dư, khác điểm, đã nghỉ, đã có ca hôm đó thì để trống")
def _chuyen():
	hai = DU + [(2, "E1", "fs")]
	co_1 = sorted([(i, "fs", "E3") for i in range(6)] + [(6, "fs", "E1")])
	la("E1 dư ở thứ Tư sang Chủ Nhật", _lap(hai), co_1)
	giu = sorted([(i, "fs", "E3") for i in range(6)] + [(2, "fs", "E1")])
	la("E1 nghỉ Chủ Nhật thì E3 đứng cùng ca chuyển thay", _lap(hai, nghi={"E1": ["2027-01-03"]}), sorted([(i, "fs", "E3") for i in (0, 1, 3, 4, 5, 6)] + [(2, "fs", "E1")]))
	la("cả hai nghỉ Chủ Nhật thì để trống", _lap(hai, nghi={"E1": ["2027-01-03"], "E3": ["2027-01-03"]}), giu)
	la("không ngày nào dư", _lap(DU), [(i, "fs", "E3") for i in range(6)])
	la("cần đủ hai người thì không có chỗ dư để chuyển", _lap(hai, can_ca=2), giu)
	# Dư hai người ở điểm hai, cả hai chỉ còn rảnh Chủ Nhật: chuyển trong điểm hai, không lấp chỗ trống của điểm một.
	ban = {n: [str(T + datetime.timedelta(days=i)) for i in (0, 1, 3, 4, 5)] for n in ("E1", "E2")}
	khac = [_lap(DU + [(2, "E1", "fs", "d2"), (2, "E2", "fs", "d2")], nghi=ban, chi_diem=x) for x in ("d1", "d2")]
	la("dư ở điểm khác không lấp điểm này", khac, [[(i, "fs", "E3") for i in range(6)], [(2, "fs", "E2"), (6, "fs", "E1")]])
	la("đủ 48 giờ vẫn chuyển được vì không thêm ca", _lap(hai, gio=48), co_1)


@ca("v1008 chọn người: không bắt làm ca tối rồi ca sáng hôm sau khi còn người khác; không đụng ca xếp tay")
def _chon():
	# Chủ Nhật trống ca sáng. E1 và E2 cùng dư ở thứ Tư; E1 làm tối thứ Bảy.
	truoc = [(i, "E3", "fs") for i in (0, 1, 3, 4, 5)] + [(2, "E1", "fs"), (2, "E2", "fs")]
	la("E2 sang Chủ Nhật", [x for x in _lap(truoc, tay=[(5, "E1", "ft")], ca_can=["fs"]) if x[0] == 6], [(6, "fs", "E2")])
	la("hai ca sát nhau", [lt.nghi_ngan(_r("x", "2027-01-03", "E1"), [_r("y", *y)]) for y in (("2027-01-02", "E1", "ft"), ("2027-01-02", "E1"), ("2027-01-04", "E1"))], [True, False, False])
	# Thứ Tư: E1 máy lặp, E2 người phụ trách xếp tay. Người chuyển phải là E1.
	la("ca xếp tay đứng yên", [x for x in _lap(DU[:2] + DU[3:] + [(2, "E1", "fs")], tay=[(2, "E2", "fs")]) if x[0] in (2, 6)], [(6, "fs", "E1")])


@ca("v1008 (Codex #980) có người vừa tự nhận đủ ca trống sau lúc đọc danh sách: đếm lại bằng phép đọc có khoá, không chuyển thêm người")
def _dem_lai():
	that = lt.cho_trong
	co = {"ngay": str(T + datetime.timedelta(days=6)), "ca": "fs", "diem": "d1", "gio_vao": "06:00", "gio_ra": "14:30", "nghi_giua": 30, "thieu": 1}
	with patch.object(lt, "cho_trong", lambda *a: [co]):   # danh sách cũ vẫn nói Chủ Nhật thiếu một người
		la("E2 vừa nhận Chủ Nhật, E1 ở yên", [x for x in _lap(DU + [(2, "E1", "fs")], tay=[(6, "E2", "fs")]) if x[2] == "E1"], [(2, "fs", "E1")])
	dung("danh sách thật được trả lại", lt.cho_trong is that)
