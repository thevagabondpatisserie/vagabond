"""v1097 tám việc chống nhầm đơn (anh Việt chọn 27/12/2026 12:09): phần thuần. Dữ liệu giả, không đụng site.

Bấm nút trên màn: hanh_vi/mot_man_don_hang_1090.js. Ghi thật trên ERPNext: kiem_that/thu_chong_nham_1090.py.
"""

import json
import os
import re

from vagabond import chong_nham as c
from vagabond import so_don_thuan as t
from vagabond.khung.kiem_thu.nen import ca, dung, la

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VD = {"shipper": "a@vi-du.test", "kenh": "Shipper nội bộ", "diem_pickup": None, "trang_thai": "Đang giao", "chuyen": "CH-1", "booking_id": ""}
MON = [{"ma": "M1", "ten": "Bánh A", "sl": 2}, {"ma": "M2", "ten": "Bánh B", "sl": 1}]
DON = {"ngay_giao": "2026-11-20", "tag_gio": "9h - 11h", "dia_chi": "1 Đường Giả", "tien_thu_ho": 100000, "ghi_chu_in": "Mừng  bé"}


@ca("v1097 T1 so ai đang giữ đơn: rỗng, None và 0 như nhau; khác mỗi mã chuyến vẫn là đổi; màn cũ không gửi thì không hỏi")
def _lech():
	la("không đổi", c.lech(VD, c.thay_cua(VD)), [])
	la("ô rỗng gửi lên là chuỗi rỗng", c.lech(VD, dict(VD, diem_pickup="", booking_id=None)), [])
	la("khác chuyến", c.lech(VD, dict(VD, chuyen="CH-2")), ["chuyen"])
	la("khác người và trạng thái", c.lech(VD, {"kenh": "Shipper nội bộ", "trang_thai": "Chờ giao", "chuyen": "CH-1"}), ["shipper", "trang_thai"])
	la("màn cũ", c.lech(VD, None), [])
	la("đọc giá trị màn gửi", [c.doc_thay(x) for x in (None, "", "{hỏng", "[1]", '{"a": 1}', {"b": 2})], [None, None, None, None, {"a": 1}, {"b": 2}])


@ca("v1097 T1 câu hỏi lại nói đơn đang ở tay ai, ai phân công")
def _mo_ta():
	gan = {"boi": "Sales Giả", "cho": "a@vi-du.test", "luc": "2026-11-20 09:15:30"}
	la("có người", c.mo_ta_giu(VD, "Người Giao", gan), "Đang giao cho Người Giao, chuyến CH-1 (Sales Giả phân công lúc 09:15)")
	la("bản chụp của người giao trước thì không ghi tên người phân công", c.mo_ta_giu(VD, "Người Giao", dict(gan, cho="b@vi-du.test")), "Đang giao cho Người Giao, chuyến CH-1")
	la("đã gọi xe", c.mo_ta_giu({"kenh": "Ahamove", "booking_id": "X", "trang_thai": "Đang giao"}), "Đang giao cho Ahamove, đã gọi xe")
	la("vừa bị gỡ", c.mo_ta_giu({"trang_thai": "Chờ giao", "kenh": "Shipper nội bộ"}), "Đơn hiện chưa có người giao")
	la("đã giao", c.mo_ta_giu({"trang_thai": "Đã giao"}, "Người Giao"), "Đơn đang ở trạng thái Đã giao, người giao Người Giao")


@ca("v1097 T4 đơn đổi sau phân công: chỉ báo giá trị khác; đồng bộ ghi lại y nguyên, đảo thứ tự món, đổi cách gọi tên món thì không báo")
def _doi():
	luc = c.chup(DON, MON)
	bc = c.ghi_chup("", "gan", luc, boi="S", cho="a@vi-du.test")
	la("y nguyên", c.doi(bc, c.chup(dict(DON, ghi_chu_in="Mừng bé "), list(reversed(MON)))), None)
	la("đổi tên gọi món", c.doi(bc, c.chup(DON, [dict(MON[0], ten="Bánh A mới"), MON[1]])), None)
	d = c.doi(bc, c.chup(dict(DON, tag_gio="13h - 15h", tien_thu_ho=0), [dict(MON[0], sl=3), MON[1]]))
	la("đúng ô, cũ và mới", [(x["nhan"], x["cu"], x["moi"]) for x in d["ds"]], [("Giờ giao", "9h - 11h", "13h - 15h"),
		("Món", "Bánh A x2, Bánh B x1", "Bánh A x3, Bánh B x1"), ("Thu khi giao", "100.000đ", "0đ")])
	la("lúc phân công chưa có món thì chưa so món", c.doi(c.ghi_chup("", "gan", c.chup(DON, [])), luc), None)
	la("đơn phân công trước bản này", [c.doi("", luc), c.doi("{hỏng", luc), c.hop(None, luc)], [None, None, 0])


@ca("v1097 T4 in phiếu rồi mới đổi cũng báo; bấm Đã báo thì hết; đổi tiếp lại báo; gỡ người giao thì bỏ bản chụp phân công")
def _bao():
	cu, moi = c.chup(DON, MON), c.chup(dict(DON, dia_chi="2 Đường Giả"), MON)
	bc = c.ghi_chup(c.ghi_chup("", "in", cu), "gan", moi, boi="S", cho="x")
	d = c.doi(bc, moi)
	la("phân công sau khi đổi, phiếu in trước", (d["viec"], [x["k"] for x in d["ds"]]), ("in phiếu", ["dia_chi"]))
	la("dấu là của bản đang hiện", d["dau"], c.dau(moi))
	dung("đổi tiếp thì dấu khác", c.dau(moi) != c.dau(cu))
	xong = c.da_bao(bc, moi)
	la("đã báo", c.doi(xong, moi), None)
	la("vẫn nhớ ai phân công", c.doc_chup(xong)["gan"]["boi"], "S")
	dung("đổi tiếp lại báo", c.doi(xong, cu))
	la("gỡ người giao", sorted(c.doc_chup(c.ghi_chup(bc, "gan", None))), ["in"])


@ca("v1097 T8 kiểm hộp: đổi món hay lời chúc phải kiểm lại, đổi giờ thì không; bấm Đã báo không tính là đã kiểm lại")
def _hop():
	bc = c.ghi_chup("", "hop", c.chup(DON, MON))
	la("đã kiểm", c.hop(bc, c.chup(dict(DON, tag_gio="15h"), MON)), 1)
	doi = c.chup(dict(DON, ghi_chu_in="Chúc mừng"), MON)
	la("đổi lời chúc", c.hop(bc, doi), 2)
	la("đổi số lượng", c.hop(bc, c.chup(DON, [dict(MON[0], sl=1), MON[1]])), 2)
	la("Đã báo không thay cho mở hộp", c.hop(c.da_bao(bc, doi), doi), 2)
	la("dấu đối chiếu đổi khi đổi món, lời chúc; không đổi khi đổi giờ", [c.dau_hop(c.chup(d, m)) == c.dau_hop(c.chup(DON, MON)) for d, m in (
		(dict(DON, tag_gio="15h"), list(reversed(MON))), (dict(DON, ghi_chu_in="Chúc mừng"), MON), (DON, MON[:1]))], [True, False, False])
	la("kiểm hộp không phải là đơn đổi sau phân công", c.doi(bc, doi), None)


@ca("v1097 T3 một khách nhiều đơn khác với hai khách trùng tên; khác ngày, đơn huỷ, điều chuyển kho, khách lẻ không tính")
def _khach():
	def r(ma, khach, sdt, **k):
		return dict({"ma": ma, "ngay": "2026-11-20", "khach": khach, "sdt": sdt, "nhom": "gan", "nguon": "web"}, **k)
	ds = [r("1", "Chị Thu Mẫu", "0900 000 111"), r("2", "Thu Mẫu", "+84900000111"), r("3", "thu mau", "0900000222"), r("4", "Thu Mẫu", ""),
		r("5", "Thu Mẫu", "0900000111", ngay="2026-11-21"), r("6", "Thu Mẫu", "0900000333", nhom="huy"), r("7", "Khách lẻ", ""), r("8", "Khách", ""),
		r("9", "Hai Giả", "0900000444"), r("10", "Chị Hai Giả", "0900000444"), r("11", "Thu Mẫu", "", nguon="dieu_chuyen")]
	ra = {x["ma"]: (x.get("cung_so"), x.get("trung_ten"), x.get("sdt4")) for x in c.dau_khach(ds)}
	la("dấu", ra, {"1": (2, 1, "0111"), "2": (2, 1, "0111"), "3": (None, 1, "0222"), "4": (None, 1, ""), "5": (None, None, None), "6": (None, None, None),
		"7": (None, None, None), "8": (None, None, None), "9": (2, None, "0444"), "10": (2, None, "0444"), "11": (None, None, None)})


@ca("v1097 T6 sắp tới giờ: chỉ đơn hôm nay cần phân công chưa có người, trong 90 phút hoặc đã quá giờ; lên đầu ngày của nó")
def _gap():
	def r(**k):
		return dict({"ma": "A", "ngay": "2026-11-20", "gio": "9h - 11h", "nhom": "gan", "nguon": "web", "vdo": {}}, **k)
	def phut(x, nay=8 * 60 + 20):
		return c.con_phut(x, "2026-11-20", nay)
	la("còn, vừa đủ 90, quá xa, quá giờ", [phut(r()), phut(r(), 450), phut(r(), 449), phut(r(), 600)], [40, 90, None, -60])
	la("không thuộc diện nhắc", [phut(r(**k)) for k in ({"ngay": "2026-11-21"}, {"nhom": "lay"}, {"nhom": "tra"}, {"nguon": "dieu_chuyen"}, {"nguon": "si"},
		{"gio": ""}, {"vdo": {"shipper": "a"}}, {"vdo": {"booking_id": "X"}})], [None] * 8)
	la("đơn chưa vào giao hàng vẫn nhắc", phut(r(vdo=None)), 40)
	ds = [r(ma="1", gio="7h"), r(ma="2", con_phut=0), r(ma="3", ngay="2026-11-19", gio="20h"), r(ma="4", gio="6h", tt="da_huy", con_phut=0)]
	la("thứ tự", [x["ma"] for x in t.sap_xep(ds)], ["3", "2", "1", "4"])


@ca("v1097 mọi đường phân công ở máy chủ khoá dòng, so rồi mới ghi, và ghi bản chụp; màn không còn chỗ gọi thẳng")
def _mot_cua():
	vd = open(os.path.join(GOC, "van_don.py"), encoding="utf-8").read()
	for ham in ("nhan_don", "gan_shipper", "gop_chuyen", "book_xe"):
		than = vd.split("\ndef %s(" % ham)[1].split("\ndef ")[0]
		vt = [than.find(x) for x in ("for_update=True", "_so_thay(", "chup_gan(doc)", "doc.save()")]
		dung(ham + ": khoá, so, chụp, ghi đúng thứ tự", -1 not in vt and vt == sorted(vt))
	js = "".join(open(os.path.join(GOC, "public", "js", "bep", f), encoding="utf-8").read() for f in ("12-van-don.js", "63-don-dat-truoc.js"))
	la("gọi thẳng không qua vdGoiThay", re.findall(r"api\('vagabond\.van_don\.(?:gan_shipper|gop_chuyen|book_xe|nhan_don)'", js), [])
	la("màn gửi đúng sáu ô máy chủ so", json.loads(re.search(r"VD_O_THAY = (\[.*?\]);", js).group(1).replace("'", '"')), list(c.O_THAY))
