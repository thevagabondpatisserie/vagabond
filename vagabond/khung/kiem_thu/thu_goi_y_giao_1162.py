"""v1162 (anh Việt 28/12/2026 16:59 "Ok. Làm luôn các ý này"): gợi ý sẵn người giao, hãng xe; nhắc gửi lại mã QR khi gần giờ
giao mà khách chưa trả. Dữ liệu giả."""

import json

from vagabond import chong_nham
from vagabond import goi_y_giao as g
from vagabond import nhac_phan_cong as n
from vagabond.khung.kiem_thu.nen import ca, dung, la

A, B = "a@vi-du.test", "b@vi-du.test"
NAY = "2026-12-28"


def _su(them=()):
	"""60 đơn cũ: buổi sáng A đi Phường Một rồi Phường Hai, B đi Phường Ba; tối đi BE."""
	ds = []
	for i in range(12):
		ng = "2026-12-%02d" % (i + 1)
		ds += [(ng, "Phường Một", 9, A), (ng, "Phường Hai", 10, A), (ng, "Phường Ba", 9, B), (ng, "Phường Một", 19, "BE"), (ng, "Phường Ba", 20, "BE")]
	return g.mo_hinh(ds + list(them))


def _don(ma, gio, vdo=None, o=("gan",), **k):
	return dict({"ma": ma, "ngay": NAY, "gio": gio, "o": list(o), "nhom": o[0], "vdo": dict({"name": "VD-" + ma, "kenh": "Shipper nội bộ"}, **(vdo or {}))}, **k)


def _gan(rows, phuong, trong_ca=(A, B), mh=None, phut=8 * 60):
	g.gan_goi_y(rows, mh or _su(), set(trong_ca), {A: "Người A", B: "Người B"}, {"VD-" + k: v for k, v in phuong.items()}, NAY, phut)
	return {r["ma"]: [x["v"] for x in r.get("gy") or []] for r in rows}


@ca("v1162 gợi ý: đang giữ đơn gần đó cùng giờ thì cùng người; khung tối thường đi hãng thì hãng trước; không quá hai tên, có lý do")
def _co_ban():
	la("cùng phường, cùng giờ", _gan([_don("1", "9h - 11h", {"shipper": B}, ("dang",)), _don("2", "10h - 12h")], {"1": "Phường Lạ", "2": "Phường Lạ"})["2"], [B, A])
	la("phường hay đi chung", _gan([_don("1", "9h - 11h", {"shipper": A}, ("dang",)), _don("2", "10h - 12h")], {"1": "Phường Một", "2": "Phường Hai"})["2"][0], A)
	la("chưa ai giữ đơn: người hay giao phường đó", _gan([_don("2", "9h - 11h")], {"2": "Phường Ba"})["2"][0], B)
	r = [_don("2", "19h - 21h")]
	la("khung tối: hãng trước, người sau", (_gan(r, {"2": "Phường Một"})["2"][0], len(r[0]["gy"])), ("app:BE", 2))
	la("đủ tên và lý do", [sorted(x) for x in r[0]["gy"]], [["ten", "v", "vi"]] * 2)
	dung("lý do nói đúng hãng", r[0]["gy"][0]["vi"] == "Khung giờ và phường này thường đi BE" and r[0]["gy"][0]["ten"] == "BE")


@ca("v1162 gợi ý: đơn vừa gợi ý tính là đang giữ, không dồn quá số đơn một người chở nổi trong một khung")
def _khong_don():
	rows = [_don(str(i), "9h - 11h") for i in range(14)]
	kq = _gan(rows, {str(i): "Phường Một" for i in range(14)})
	dau = [x[0] for x in kq.values()]
	la("mỗi người tối đa, còn lại đi hãng", (dau.count(A), dau.count(B), dau.count("app:BE")), (g.TOI_DA_KHUNG, g.TOI_DA_KHUNG, 4))


@ca("v1162 gợi ý: đơn đã giao xong hay đã huỷ không tính là đang giữ, người vừa rảnh được gợi ý lại (Codex #1154)")
def _da_xong():
	def thu(nhom):
		cu = [_don("c%d" % i, "9h - 11h", {"shipper": A}, (nhom,)) for i in range(g.TOI_DA_KHUNG)]
		r = _don("moi", "10h - 12h")
		_gan(cu + [r], dict({"c%d" % i: "Phường Một" for i in range(g.TOI_DA_KHUNG)}, moi="Phường Một"), (A,))
		return [(x["v"], x["vi"].startswith("Đang giữ")) for x in r["gy"]]
	la("đang giữ đủ đơn thì thôi", thu("dang"), [("app:BE", False)])
	la("đã giao xong, đã huỷ thì rảnh", [thu(n)[0] for n in ("xong", "huy")], [(A, False)] * 2)


@ca("v1162 không gợi ý khi không có căn cứ: tự lấy, đã có người, đã chọn hãng, đã gọi xe, ngày khác, không ở ô Cần phân công, chưa ai vào ca")
def _khong():
	rows = [_don("lay", "9h - 11h", tu_lay=1), _don("co", "9h - 11h", {"shipper": A}), _don("hang", "9h - 11h", {"kenh": "Ahamove"}), _don("xe", "9h - 11h", {"booking_id": "X"}),
		_don("mai", "9h - 11h", ngay="2026-12-29"), _don("tra", "9h - 11h", o=("tra",)), dict(_don("khong_vd", "9h - 11h"), vdo=None)]
	la("không dòng nào có gợi ý", [r["ma"] for r in rows if _gan(rows, {}) and r.get("gy")], [])
	sang = lambda phut, gio="9h - 11h": _gan([_don("1", gio)], {"1": "Phường Ba"}, (), phut=phut)["1"]
	la("sáng sớm chưa ai vào ca thì chờ, sát giờ thì hãng", (sang(6 * 60), sang(8 * 60 + 30), sang(8 * 60, "19h - 21h")), ([], ["app:BE"], ["app:BE"]))
	it = g.mo_hinh([("2026-12-01", "Phường Một", 9, "BE")] * 3)
	la("chưa đủ đơn cũ: không nói gì về hãng", (_gan([_don("1", "9h")], {}, (), it)["1"], _gan([_don("1", "9h")], {}, (A,), it)["1"]), ([], [A]))


@ca("v1162 đọc dữ liệu: ô phường trống thì đọc địa chỉ, giờ không đọc được, mô hình cất được dạng JSON")
def _doc():
	la("phường", [g.lay_phuong(*x) for x in (("Phường Một", "x"), ("", "1 Đường Giả, Phường Hai, TP HCM"), ("", "1 Đường Phường Giả"), (None, None))], ["Phường Một", "Phường Hai", "", ""])
	la("giờ", [g.khung(x) for x in ("9h - 11h", "13h30 - 15h", "", "0h")], [9, 13, None, 0])
	mh = json.loads(json.dumps(_su()))
	la("qua bộ nhớ đệm vẫn như cũ", (mh, mh["n"], mh["hang_quen"]), (_su(), 60, "BE"))
	dung("không có giờ vẫn chạy", _gan([_don("1", "")], {"1": "Phường Ba"})["1"][0] == B)


@ca("v1162 nhắc trả tiền: đơn giao hôm nay chưa trả, đã phân công hay chưa; trừ thu khi giao, tự lấy, đã giao; chữ và dấu riêng")
def _nhac_tra():
	def p(gio="10h - 12h", phut=9 * 60, vdo=None, **k):
		return chong_nham.con_phut_tra(dict({"tt": "cho_tt", "nguon": "web", "o": ["tra", "gan"], "ngay": NAY, "gio": gio, "thu": 0, "vdo": vdo}, **k), NAY, phut)

	la("trong 90 phút", (p(), p(phut=8 * 60 + 30), p(phut=8 * 60 + 29), p(phut=10 * 60 + 5), p(o=["tra", "dang"]), p(thu=100)), (60, 90, None, -5, 60, 60))
	la("không nhắc", [p(tt="cho_giao", thu=100), p(tu_lay=1), p(vdo={"diem_pickup": "TCV"}), p(tt="cho_giao", o=["gan"]), p(ngay="2026-12-29"), p(nguon="si"), p(gio="")], [None] * 7)
	r = lambda ma, phut: {"ma": ma, "gio": "10h - 12h", "con_phut_tra": phut, "vdo": {"name": ma}}
	la("chữ", n.chu_tra([r("A", 80), r("B", 45)]), ("2 đơn chưa trả tiền", "Giao sớm nhất 10h - 12h, còn 45 phút. Mở ô Chờ trả tiền, gửi lại mã QR cho khách."))
	la("chọn theo ô phút riêng", [x["ma"] for x in n.chon([r("A", 90), r("B", 91), r("C", None), {"con_phut": 5, "vdo": {"name": "D"}}], *n.VIEC["tra"][:2])], ["A"])
	h = "2026-12-28 10h - 12h"
	x = chong_nham.ghi_nhac("", h)
	la("hai dấu độc lập", (chong_nham.can_nhac(x, h, "nhac_tra"), chong_nham.doc_chup(chong_nham.bo_nhac(chong_nham.ghi_nhac(x, h, "nhac_tra"), h, "nhac_tra"))), (True, {"nhac": h}))
	la("đọc lại sau khoá", [n._con_viec(_D(shipper=s, trang_thai=t, tien_thu_ho=300000), v) for v, s, t in (("tra", A, "Đang giao"), ("tra", A, "Đã giao"), ("gan", A, "Chờ giao"), ("gan", "", "Chờ giao"))], [True, False, False, True])
	la("tiền vừa về sau lúc đọc danh sách thì thôi nhắc", n._con_viec(_D(shipper=A, trang_thai="Đang giao", tien_thu_ho=0), "tra"), False)


class _D(dict):
	__getattr__ = dict.get
