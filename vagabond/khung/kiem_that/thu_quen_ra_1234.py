"""v1234 quên Ra ca trên ERPNext THẬT: người quên tự chọn trừ ngày phép hay nghỉ không lương, đơn bù giờ ra không tạo được.

Luật bench #592: người, bộ phận, dòng lịch do ca tự tạo ở tháng sau nữa; cài đặt là khối giả qua patch; việc nhắc chỉ nhận dòng của ca.
"""

import datetime
from unittest.mock import patch

import frappe

from vagabond import cham_cong as cc
from vagabond import quen_ra as qr
from vagabond import yeu_cau_ns as yc
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_cham_hoi_1022 import _dung
from vagabond.khung.kiem_that.thu_tang_ca_957 import _loi

LOAI = [{"ma": "phep_nam", "ten": "Phép năm thử", "co_luong": 1, "ngay_nam": 1, "toi_da_thang": None, "hoat_dong": 1, "ap_dung": ""},
	{"ma": "khong_luong", "ten": "Không lương thử", "co_luong": 0, "ngay_nam": 0, "toi_da_thang": None, "hoat_dong": 1, "ap_dung": ""}]


def _quen(h, i, **o):
	return h.xep(i, vao_luc="%s 05:58:00" % h.ngay[i], **o)


def _sang(h, i):
	return cc.luc("%s 09:00:00" % (h.ngay[i] + datetime.timedelta(days=1)))


def _chon(h, ma, cach, bg):
	r = qr._chon(h.ho[0], ma, cach, bg)
	for d in frappe.get_all(yc.DT, filters={"lich_ca": ma, "loai": "nghi"}, pluck="name"):
		if (yc.DT, d) not in nen._DA_TAO:
			nen._DA_TAO.append((yc.DT, d))
	return r


def _don(nv):
	return [(x.trang_thai, x.loai_nghi, cc.ngay(x.tu_ngay)) for x in frappe.get_all(yc.DT, filters={"nhan_vien": nv, "loai": "nghi"},
		fields=["trang_thai", "loai_nghi", "tu_ngay"], order_by="tu_ngay asc")]


@ca("v1234 thật: quên Ra ca thì màn hỏi; chọn trừ phép ra đúng một đơn đã duyệt, bấm lại không thêm; hết phép thì chỉ còn không lương; bảng công ghi nghỉ, 0 công")
def _chon_that():
	with _dung(loai_nghi=LOAI) as h:
		nv, bg = h.nv[0], _sang(h, 1)
		a, b = _quen(h, 0), _quen(h, 1)
		tinh = lambda: cc.tinh_nhieu(cc.dong_lich({"nhan_vien": nv}), h.cd, bg)
		the = qr.the_hoi(h.ho[0], tinh(), h.cd, bg)
		la("hỏi ca gần nhất, đủ hai cách", (the["ma"], the["chon"]["phep"], the["chon"]["khong_luong"]), (b, 1, 1))
		la("trừ phép", (_chon(h, b, "phep", bg)["da_co"], _don(nv)), (0, [(yc.DA_DUYET, "phep_nam", h.ngay[1])]))
		la("bấm lại, đổi cách cũng không thêm", (_chon(h, b, "khong_luong", bg)["da_co"], len(_don(nv))), (1, 1))
		the = qr.the_hoi(h.ho[0], tinh(), h.cd, bg)
		la("ca kế: hết phép", (the["ma"], the["chon"]["phep"], the["chon"]["khong_luong"]), (a, 0, 1))
		dung("chọn phép khi đã hết thì chặn", "Không còn ngày phép" in _loi(_chon, h, a, "phep", bg))
		_chon(h, a, "khong_luong", bg)
		la("hai đơn", _don(nv), [(yc.DA_DUYET, "khong_luong", h.ngay[0]), (yc.DA_DUYET, "phep_nam", h.ngay[1])])
		la("bảng công", sorted((t["k"], t["cong"]) for _r, t in tinh()), [("nghi_phep", 0), ("nghi_phep", 0)])
		la("hết hỏi", qr.the_hoi(h.ho[0], tinh(), h.cd, bg), None)


@ca("v1234 thật: không chọn được ca của người khác, ca còn đang làm, ca đã có công, kỳ đã khoá; đơn bù giờ ra không tạo, quên Vào ca vẫn gửi được; vào lại rồi quên thì giữ công cũ")
def _chan():
	with _dung(so=2, loai_nghi=LOAI) as h:
		a, bg = _quen(h, 0), _sang(h, 0)
		c = h.xep(1, ra_luc="%s 14:31:00" % h.ngay[1])
		d = _quen(h, 2, ra_truoc="%s 14:32:00" % h.ngay[2])
		dung("người khác", "Không thấy ca của bạn" in _loi(qr._chon, h.ho[1], a, "phep", bg))
		dung("đang làm", "không còn phải chọn" in _loi(qr._chon, h.ho[0], a, "phep", cc.luc("%s 14:40:00" % h.ngay[0])))
		dung("đã có công", "không còn phải chọn" in _loi(qr._chon, h.ho[0], d, "phep", _sang(h, 2)))
		with patch("vagabond.tang_ca._ky_khoa", lambda n: True):
			dung("kỳ khoá", "đã khoá" in _loi(qr._chon, h.ho[0], a, "phep", bg))
			la("kỳ khoá thì không hỏi", qr.the_hoi(h.ho[0], cc.tinh_nhieu(cc.dong_lich({"name": a}), h.cd, bg), h.cd, bg), None)
		gui = lambda **du: _loi(yc._gui, h.ho[0], "bo_sung", dict({"ly_do": "Ca kiểm"}, **du), _sang(h, 2))
		la("chọn ca, xin giờ ra", gui(lich_ca=a, gio_ra="14:30"), qr.CAU_TRA)
		la("không chọn ca, khai cả hai giờ", gui(tu_ngay=str(h.ngay[0]), gio_vao="06:00", gio_ra="14:30"), qr.CAU_TRA)
		la("đã ra rồi vào lại", gui(lich_ca=d, gio_ra="16:30"), qr.CAU_GIU)
		# h.tinh đọc lúc 23:00 của chính ngày này, khi ca còn trong hạn bấm ra; đọc sáng hôm sau mới là đã quên.
		sau = cc.tinh_nhieu(cc.dong_lich({"name": d}), h.cd, _sang(h, 2))[0][1]
		la("vẫn đủ công tới lần ra đã bấm", (sau["k"], sau["cong"]), ("dung_gio", 1.0))
		la("chưa đơn nào sinh ra", frappe.db.count(yc.DT, {"nhan_vien": h.nv[0]}), 0)
		la("quên Vào ca vẫn gửi", gui(lich_ca=c, gio_vao="06:00"), "")
		x = frappe.get_all(yc.DT, filters={"nhan_vien": h.nv[0]}, fields=["name", "trang_thai"])
		nen._DA_TAO.extend((yc.DT, y.name) for y in x)
		la("chờ người phụ trách", [y.trang_thai for y in x], [yc.CHO_DUYET])


@ca("v1234 thật: việc 09:00 chỉ báo người còn ca chưa chọn, chọn rồi thì thôi; tắt công tắc thì không báo")
def _nhac():
	from vagabond import ho_so_nhan_su as hs_m
	with _dung(loai_nghi=LOAI) as h:
		a, bg, tin = _quen(h, 0), _sang(h, 0), []
		frappe.db.set_value(hs_m.DT, h.ho[0].name, "nguoi_dung", "Guest", update_modified=False)
		with patch("vagabond.thong_bao.gui", lambda *x, **k: tin.append(x) or {"gui": 1}):
			la("báo một người", (qr.nhac([a], bg), [(x[0], x[3]) for x in tin]), (1, [("Guest", "/cham-cong")]))
			with patch.dict(h.cd, {"hoi_quen_ra": 0}):
				la("tắt", qr.nhac([a], bg), 0)
			_chon(h, a, "khong_luong", bg)
			la("chọn rồi", (qr.nhac([a], bg), len(tin)), (0, 1))
