"""v957 Tăng ca trên ERPNext THẬT: ô mới có thật, gửi rồi duyệt đúng cấp, bảng công và tệp tính lương nhận đúng giờ.

Cổng kế toán H10.5: giờ tăng ca chỉ vào tệp tính lương sau khi người phụ trách (tới 20 giờ) hay Kế toán (trên 20 tới
40 giờ) duyệt, theo mức anh Việt chốt 22/12/2026. Luật bench #592: người, bộ phận, dòng lịch do ca tự tạo, ở tháng
sau nữa; cài đặt là khối giả qua patch; bảng công chỉ đọc dòng của ca.
"""

import datetime
import uuid
from unittest.mock import patch

import frappe

from vagabond import cham_cong as cc
from vagabond import tang_ca as tc
from vagabond import yeu_cau_ns as yc
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_nhan_su_them_712 import _cd, _nguoi

def _loi(f, *a):
	"""Câu báo khi bị chặn; sai quyền là PermissionError, không phải ValidationError."""
	try:
		f(*a)
	except (frappe.ValidationError, frappe.PermissionError) as e:
		frappe.clear_messages()
		return str(e)
	return ""


PT, KT, GD = {"Employee"}, {"Accounts Manager"}, {"Giám đốc"}


def _thu_hai():
	"""Một thứ Hai ít nhất 42 ngày nữa, ba ngày đầu tuần không vướng lễ và cùng một tháng."""
	t = cc.dau_tuan(frappe.utils.getdate(frappe.utils.nowdate())) + datetime.timedelta(days=42)
	while t.day > 25 or any((t + datetime.timedelta(days=i)).strftime("%m-%d") in tc.LE_CO_DINH for i in range(3)):
		t += datetime.timedelta(days=7)
	return t


@ca("v957 tăng ca trên ERPNext thật: ra trễ thì hỏi, gửi một lần, người phụ trách duyệt tới 20 giờ, trên 20 chỉ Kế toán, quá 40 không gửi được; tệp tính lương có đúng giờ theo hệ số và công của ca không đổi")
def _tron():
	_hs, nv, bp, ho = _nguoi(uuid.uuid4().hex[:6], 1)
	cd = _cd(tang_ca=1, ngay_le=[], bo_phan={bp: {"phu_trach": ["Administrator"], "toi_da": 1}})
	t = _thu_hai()
	ngay = [t + datetime.timedelta(days=i) for i in range(3)]
	khai = cd["ca"][0]
	ma = []
	for d, ra in zip(ngay, ("16:17", "16:00", "15:30")):
		ma.append(cc.dong_moi(d, ho[0], khai, "d-km", cc.DA_GUI).name)
		nen._DA_TAO.append((cc.DT_LICH, ma[-1]))
		frappe.db.set_value(cc.DT_LICH, ma[-1], {"vao_luc": "%s 05:58:00" % d, "ra_luc": "%s %s:00" % (d, ra)})
	vai = [PT]

	def man():
		return tc.cho_man(ho[0], cc.dong_lich({"name": ["in", ma]}), cd)

	def bang():
		kq = cc.lam_bang_cong("thang", thang=str(t)[:7], chi_ma=ma, bay_gio="%s 23:00:00" % ngay[2])
		return kq["nguoi"][0]["tong"]

	def gui(i, phut):
		k = tc.gui(ma[i], phut, "Khách đông")
		nen._DA_TAO.append((yc.DT, k["ma"]))
		# Người gửi và người duyệt phải khác tài khoản; ca chạy bằng Administrator nên đổi người gửi.
		frappe.db.set_value(yc.DT, k["ma"], "nguoi_gui", "Guest")
		return k

	def tt(m):
		return frappe.db.get_value(yc.DT, m, "trang_thai")

	def co_san(gio):
		doc = yc._tao({"loai": tc.LOAI, "nhan_vien": nv[0], "ho_ten": ho[0].ho_ten, "bo_phan": bp, "ngay": ngay[0], "so_phut": gio * 60, "he_so": 1.5, "ly_do": "Ca kiểm", "nguoi_gui": "Guest",
			"cap_can": 1, "trang_thai": yc.DA_DUYET})
		nen._DA_TAO.append((yc.DT, doc.name))

	with patch.object(cc, "_cd", lambda: cd), patch.object(cc, "toi", lambda: ho[0]), patch.object(cc, "_vai", lambda: vai[0]), \
			patch.object(cc, "quan_ly_cua", lambda *a, **k: (bool(vai[0] & (KT | GD)), {bp}, set())):
		truoc = bang()
		la("hỏi cả ba ca", [(x["ma"], x["phut"], x["khong"]) for x in man()["ds"]], [(ma[0], 105, 0), (ma[1], 90, 0), (ma[2], 60, 0)])
		tc.khong(ma[2])
		la("Không làm thêm thì thôi hỏi", [x["khong"] for x in man()["ds"]], [0, 0, 1])
		a = gui(0, 105)
		la("người phụ trách duyệt", (a["nguoi_duyet"], tt(a["ma"])), ("người phụ trách", yc.CHO_DUYET))
		dung("gửi lần hai bị chặn", "đã gửi" in _loi(tc.gui, ma[0], 30, "x"))
		dung("nhiều hơn giờ ở lại bị chặn", "ở lại" in _loi(tc.gui, ma[1], 105, "x"))
		la("chờ duyệt thì chưa vào bảng công", bang().get("tc_15"), None)
		la("duyệt", yc.xu_ly(a["ma"], "duyet")["tt"], yc.DA_DUYET)
		sau = bang()
		la("1,75 giờ hệ số 1,5; công và giờ công giữ nguyên", (sau.get("tc_15"), sau["cong"], sau["gio"]), (1.75, truoc["cong"], truoc["gio"]))
		la("tệp tính lương", [sau.get(k, "") for _c, k in cc.COT_XUAT[-3:]], [1.75, "", ""])
		la("màn Chấm công hiện đã duyệt", man()["gui"], {ma[0]: "Tăng ca 1 giờ 45 phút: đã duyệt"})

		co_san(18)
		b = gui(1, 90)
		la("19,75 + 1,5 giờ: lên Kế toán", (b["nguoi_duyet"], tt(b["ma"])), ("Kế toán", yc.CHO_CAP_2))
		dung("người phụ trách không duyệt được", _loi(yc.xu_ly, b["ma"], "duyet"))
		vai[0] = GD
		dung("giám đốc cũng không", _loi(yc.xu_ly, b["ma"], "duyet"))
		vai[0] = KT
		la("Kế toán duyệt", yc.xu_ly(b["ma"], "duyet")["tt"], yc.DA_DUYET)
		la("cộng dồn", bang().get("tc_15"), 3.25)
		co_san(18)
		dung("39,25 giờ: gửi thêm 1 giờ bị chặn", "quá mức 40 giờ" in _loi(tc.gui, ma[2], 60, "x"))
		la("còn đúng 45 phút", [x["con"] for x in man()["ds"]], [45])
		c = gui(2, 45)
		la("đúng 40 giờ thì được", tt(c["ma"]), yc.CHO_CAP_2)
		frappe.db.set_value(cc.DT_LICH, ma[2], "ra_luc", "%s 14:50:00" % ngay[2])
		dung("giờ ra đổi sau khi gửi thì không duyệt được", "chỉ ở lại 15 phút" in _loi(yc.xu_ly, c["ma"], "duyet"))
		frappe.db.set_value(cc.DT_LICH, ma[2], "ra_luc", "%s 15:00:00" % ngay[2])
		yc.xu_ly(c["ma"], "tu_choi", "Giờ ra đã sửa")
		la("bị từ chối thì gửi lại được đúng số phút mới", [(x["ma"], x["phut"]) for x in man()["ds"]], [(ma[2], 30)])
		e = gui(2, 30)
		la("duyệt lần gửi lại", yc.xu_ly(e["ma"], "duyet")["tt"], yc.DA_DUYET)
		dung("đã duyệt rồi thì không gửi thêm", "đã gửi" in _loi(tc.gui, ma[2], 15, "x"))
