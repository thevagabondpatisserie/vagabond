"""v1159 (Sales xin, anh Việt chuyển 28/12/2026 16:36): ô Cần phân công gồm cả đơn chưa trả tiền "để không bị miss đơn";
máy báo đơn sắp tới giờ mà chưa phân công. Dữ liệu giả, không đụng site."""

import os
import subprocess

from vagabond import chong_nham
from vagabond import nhac_phan_cong as n
from vagabond import so_don_thuan as t
from vagabond.khung.kiem_thu.nen import ca, dung, la


def _o(tt, vdo=None, **k):
	r = dict({"tt": tt, "nguon": "web", "vdo": vdo}, **k)
	r["nhom"] = t.nhom_viec(r)
	return t.cac_o(r)


@ca("v1159 các ô của một đơn: chưa trả và chưa phân công thì ở cả hai ô; phân công rồi vẫn ở Chờ trả tiền; trả rồi thì một ô như cũ")
def _cac_o():
	cho = {"trang_thai": "Chờ giao"}
	la("chưa trả, chưa ai nhận", [_o("cho_tt", v, tu_lay=x) for v in (None, cho) for x in (0, 1)], [["tra", "gan"]] * 4)
	la("chưa trả, chọn hãng xe mà chưa đặt chuyến", _o("cho_tt", dict(cho, kenh="BE")), ["tra", "gan"])
	la("chưa trả, đã có người giao", _o("cho_tt", dict(cho, shipper="a@vi-du.test")), ["tra", "dang"])
	la("chưa trả, đang trên đường", _o("cho_tt", {"trang_thai": "Đang giao"}), ["tra", "dang"])
	la("chưa trả, đã gắn điểm lấy", _o("cho_tt", {"trang_thai": "Chờ khách lấy", "diem_pickup": "TCV"}), ["tra"])
	la("nguồn không phân công ở màn này", [_o("cho_tt", None, nguon=x) for x in ("quay", "dat_truoc")], [["tra"]] * 2)
	la("đã trả thì như cũ", [_o("cho_giao", v) for v in (cho, dict(cho, shipper="a@vi-du.test"), {"trang_thai": "Chờ khách lấy"})], [["gan"], ["dang"], ["lay"]])
	la("xong, huỷ, cần xử lý chỉ ở ô của nó", [_o(x, cho) for x in ("da_giao", "da_huy", "can_xu")], [["xong"], ["huy"], ["xu"]])


@ca("v1159 đơn chưa trả tiền cũng được nhắc sắp tới giờ, đã có người nhận thì thôi")
def _phut():
	def p(tt, vdo):
		r = {"tt": tt, "nguon": "web", "vdo": vdo, "ngay": "2026-12-28", "gio": "10h - 12h"}
		r["nhom"] = t.nhom_viec(r)
		r["o"] = t.cac_o(r)
		return chong_nham.con_phut(r, "2026-12-28", 9 * 60)

	la("còn 60 phút", [p("cho_tt", {"trang_thai": "Chờ giao"}), p("cho_giao", {"trang_thai": "Chờ giao"})], [60, 60])
	la("có người, đã gắn điểm", [p("cho_tt", {"trang_thai": "Chờ giao", "shipper": "a@vi-du.test"}), p("cho_tt", {"trang_thai": "Chờ khách lấy", "diem_pickup": "TCV"})], [None, None])


@ca("v1159 máy báo: chọn đúng đơn, chữ không có tên khách, dời giờ báo lại, giữ nguyên bản chụp chống nhầm; lịch có đăng ký")
def _bao():
	def r(ma, phut, tt="cho_giao", vdo=1):
		return {"ma": ma, "con_phut": phut, "gio": "10h - 12h", "ngay": "2026-12-28", "tt": tt, "khach": "Khách Giả", "vdo": {"name": "VD-" + ma} if vdo else None}

	ds = [r("A", 60), r("B", 61), r("C", 0, "cho_tt"), r("D", -60), r("E", -61), r("F", None), r("G", 30, vdo=0)]
	la("trong 60 phút trước và sau giờ hẹn", [x["ma"] for x in n.chon(ds)], ["A", "C", "D"])
	la("chữ còn phút", n.chu([r("A", 45), r("B", 50)]), ("2 đơn chưa phân công", "Sớm nhất 10h - 12h, còn 45 phút. Bấm để mở Đơn hàng Madeleine."))
	la("đã tới giờ, có đơn chưa trả", n.chu([r("C", -5, "cho_tt")]), ("1 đơn chưa phân công", "Sớm nhất 10h - 12h, đã tới giờ. 1 đơn khách chưa trả tiền. Bấm để mở Đơn hàng Madeleine."))
	cu = chong_nham.ghi_chup("", "in", {"gio": "x"})
	moi = chong_nham.ghi_nhac(cu, "2026-12-28 10h - 12h")
	la("một lần, dời giờ thì báo lại", [chong_nham.can_nhac(x, h) for x, h in ((cu, "2026-12-28 10h - 12h"), (moi, "2026-12-28 10h - 12h"), (moi, "2026-12-28 14h - 16h"))], [True, False, True])
	la("bản chụp cũ còn, dấu đơn đổi không bị ảnh hưởng", (chong_nham.doc_chup(moi)["in"], chong_nham.hop(moi, {})), ({"anh": {"gio": "x"}}, 0))
	from vagabond import hooks

	dung("có lịch", "vagabond.nhac_phan_cong.quet" in hooks.scheduler_events["cron"]["*/15 * * * *"])


@ca("v1159 gửi hỏng hết thì bỏ dấu, 15 phút sau báo lại; gửi được một lần là thôi; ghi dấu rồi mới gửi; giữ tin khi máy mất mạng")
def _gui_hong():
	from types import SimpleNamespace as NS
	from unittest.mock import patch
	from vagabond import chuong_chat, thong_bao

	class Dong(dict):
		__getattr__ = dict.get

	kho = Dong(name="VD-A", ban_chup="", shipper="", booking_id="", diem_pickup="", trang_thai="Chờ giao")
	viec, may = [], [0]
	db = NS(sql=lambda *a, **k: [Dong(kho)], set_value=lambda dt, ten, o, x, **k: kho.update({o: x}))
	gia = NS(db=db, utils=NS(now_datetime=lambda: None))

	def gui(*a, **k):
		viec.append(("gui", k.get("giu_phut"), chong_nham.can_nhac(kho.ban_chup, n.hen(r))))
		return {"gui": may[0]}

	def luot(**k):
		return n.nhac([dict(r, **k)], lambda: viec.append("chot"))

	r = {"con_phut": 45, "gio": "10h - 12h", "ngay": "2026-12-28", "tt": "cho_giao", "vdo": {"name": "VD-A"}}
	with patch.object(n, "frappe", gia), patch.object(chuong_chat, "_sales", lambda: ["a@vi-du.test", "b@vi-du.test"]), \
		patch.object(chuong_chat, "_dang_lam", lambda *a: set()), patch.object(thong_bao, "gui", gui):
		la("mọi lần gửi hỏng", (luot(), viec), (0, ["chot", ("gui", 45, False), ("gui", 45, False)]))
		may[0] = 1
		la("15 phút sau gửi được, rồi thôi", (luot(con_phut=5), luot(con_phut=-10), viec[3:]), (1, 0, ["chot", ("gui", 15, False), ("gui", 15, False)]))
	h = "2026-12-28 10h - 12h"
	la("chỉ bỏ dấu của đúng giờ hẹn", [chong_nham.can_nhac(chong_nham.bo_nhac(chong_nham.ghi_nhac("", x), h), x) for x in (h, "2026-12-28 14h - 16h")], [True, False])


@ca("v1159 nạp cả màn: đếm và lọc hai ô, hai nút trên đơn chưa trả, dấu chưa trả khi đang giao, vai không phải Sales (hanh_vi/can_phan_cong_1159.js)")
def _man():
	r = subprocess.run(["node", os.path.join(os.path.dirname(__file__), "hanh_vi", "can_phan_cong_1159.js")], capture_output=True, text=True, timeout=120)
	la(r.stdout[-2500:] + r.stderr[-800:], r.returncode, 0)
