"""v1373 (Sales báo 01/01/2027): lịch sử gắn người giao, xe, điểm lấy của vận đơn. Phép thuần, dữ liệu giả."""

import json
import os
import subprocess

from vagabond import so_don_thuan as t
from vagabond.khung.kiem_thu.nen import ca, la

TEN = {"a@vi-du.test": "Nhân viên A", "g@vi-du.test": "Người Giao"}
DIEM = {"TCV": "Quầy Giả", "SALES": "Bếp Giả"}


def _ls(vd=None, sua=None, may=None, vet=None):
	r = t.lich_su_gan(dict({"creation": "2027-01-01 08:00:11", "cach_nhan": "Tự lấy"}, **(vd or {})), sua, may, lambda u: TEN.get(u, u), lambda m: DIEM.get(m, m), vet)
	return [(x["luc"], x["cau"], x["ai"]) for x in r]


def _s(luc, ai, **doi):
	return {"luc": "2027-01-01 " + luc, "ai": ai, "doi": doi}


@ca("v1373 lịch sử phân công: dòng đầu nói khách hẹn gì, mỗi lần bấm một câu, đúng người, cũ trước mới sau")
def _bam():
	la("chỉ mới lập", _ls(), [("2027-01-01 08:00", "Lập vận đơn, khách hẹn tự lấy", "")])
	la("vận đơn cũ không ghi cách nhận", _ls({"cach_nhan": ""})[0][1], "Lập vận đơn")
	la("gắn điểm, đổi điểm, người chở, đã giao", _ls(sua=[_s("11:00:00", "", shipper=("", "g@vi-du.test"), kenh=("Khách tự lấy", "Shipper nội bộ"), trang_thai=("Chờ khách lấy", "Đang giao")),
		_s("09:34:26", "a@vi-du.test", diem_pickup=(None, "TCV"), trang_thai=("Chờ giao", "Chờ khách lấy")), _s("09:40:00", "a@vi-du.test", diem_pickup=("TCV", "SALES")),
		_s("12:00:00", "g@vi-du.test", trang_thai=("Đang giao", "Đã giao"))])[1:],
		[("2027-01-01 09:34", "Khách lấy tại Quầy Giả", "Nhân viên A"), ("2027-01-01 09:40", "Khách lấy tại Bếp Giả", "Nhân viên A"),
			("2027-01-01 11:00", "Phân công cho Người Giao", ""), ("2027-01-01 12:00", "Đã giao", "Người Giao")])
	la("xe hãng, gỡ xe, gỡ người, gỡ điểm", [x[1] for x in _ls(sua=[_s("09:00:00", "a@vi-du.test", kenh=("Shipper nội bộ", "BE"), trang_thai=("Chờ giao", "Đang giao")),
		_s("09:01:00", "a@vi-du.test", kenh=("BE", "Shipper nội bộ"), trang_thai=("Đang giao", "Chờ giao")), _s("09:02:00", "a@vi-du.test", shipper=("g@vi-du.test", None)),
		_s("09:03:00", "a@vi-du.test", diem_pickup=("TCV", ""))])[1:]], ["Giao bằng xe BE", "Gỡ xe BE", "Gỡ người giao Người Giao", "Gỡ điểm lấy Quầy Giả"])


@ca("v1373 lịch sử phân công: hệ thống đổi theo đơn thì gom một dòng, ghi Hệ thống; đổi ô khác thì không thành dòng")
def _may():
	m = lambda o, cu, moi, luc="10:00:05": {"luc": "2027-01-01 " + luc, "o": o, "cu": cu, "moi": moi}  # noqa: E731
	la("giao đổi sang tự lấy", _ls(may=[m("cach_nhan", "Giao tận nơi", "Tự lấy"), m("kenh", "Shipper nội bộ", "Khách tự lấy")]),
		[("2027-01-01 08:00", "Lập vận đơn, giao tận nơi", ""), ("2027-01-01 10:00", "Đơn đổi sang tự lấy", "")])
	la("tự lấy đổi sang giao, gỡ điểm đã gắn", _ls(may=[m("cach_nhan", "Tự lấy", "Giao tận nơi"), m("kenh", "Khách tự lấy", "Shipper nội bộ"), m("diem_pickup", "TCV", ""), m("trang_thai", "Chờ khách lấy", "Chờ giao")])[1:],
		[("2027-01-01 10:00", "Đơn đổi sang giao tận nơi. Gỡ điểm lấy Quầy Giả", "")])
	la("đổi cách nhận, chưa gắn gì", _ls(may=[m("cach_nhan", "Tự lấy", "Giao tận nơi"), m("kenh", "Khách tự lấy", "Shipper nội bộ")])[1:], [("2027-01-01 10:00", "Đơn đổi sang giao tận nơi", "")])
	la("một lượt vắt qua hai giây vẫn là một dòng", len(_ls(may=[m("cach_nhan", "Tự lấy", "Giao tận nơi", "10:00:05"), m("diem_pickup", "TCV", "", "10:00:06")])), 2)
	la("điểm theo đơn", _ls(may=[m("diem_pickup", "TCV", "SALES")])[1:], [("2027-01-01 10:00", "Khách lấy tại Bếp Giả", "")])
	la("lần đầu ghi cách nhận, ô ngoài", _ls(may=[m("cach_nhan", "", "Tự lấy")], sua=[_s("09:00:00", "a@vi-du.test", dia_chi=("1", "2"))]), _ls())


@ca("v1373 lịch sử phân công: hệ thống đổi vì có người sửa đơn thì ghi tên người sửa đơn đó; vết việc khác, vết sau lượt đổi, chữ trong ghi chú không tính")
def _ai_sua():
	m = lambda o, cu, moi: {"luc": "2027-01-01 10:00:05", "o": o, "cu": cu, "moi": moi}  # noqa: E731
	v = lambda luc, ai, chu: {"luc": "2027-01-01 " + luc, "ai": ai, "chu": chu}  # noqa: E731
	ai = lambda may, *vet: _ls(may=may, vet=list(vet))[-1][2]  # noqa: E731
	giao, diem = [m("cach_nhan", "Tự lấy", "Giao tận nơi"), m("diem_pickup", "TCV", "")], [m("diem_pickup", "TCV", "SALES")]
	la("người đổi cách nhận", ai(giao, v("09:58:00", "a@vi-du.test", "Sửa đơn: Địa chỉ: trống thành 1 Đường Giả; Đổi sang giao tận nơi; Phí giao: 0 đ thành 40.000 đ"),
		v("09:59:00", "g@vi-du.test", "Ghi khách đã trả Tiền mặt: 40.000 đ")), "Nhân viên A")
	la("vết của thẻ chat", ai(giao, v("09:58:00", "a@vi-du.test", "Sửa đơn: Cách nhận: Nhận tại quầy thành Giao tận nơi. Tổng 1 thành 2")), "Nhân viên A")
	la("người sửa gần nhất", ai(giao, v("09:58:00", "g@vi-du.test", "Sửa đơn: Đổi sang giao tận nơi"), v("09:00:00", "a@vi-du.test", "Sửa đơn: Đổi sang khách tự lấy")), "Người Giao")
	la("đổi cửa hàng", ai(diem, v("09:58:00", "a@vi-du.test", "Sửa đơn: Đổi cửa hàng")), "Nhân viên A")
	la("huỷ đơn", ai([m("trang_thai", "Chờ giao", "Huỷ")], v("09:58:00", "a@vi-du.test", "Huỷ đơn: khách đổi ý")), "Nhân viên A")
	# Huỷ đơn: vận đơn đổi trước, vết ghi sau trong cùng lượt bấm, có thể sang giây kế (Codex PR 1448).
	huy = [dict(m("trang_thai", "Chờ giao", "Huỷ"), ai="a@vi-du.test")]
	la("vết ghi sau cùng người", ai(huy, v("10:00:07", "a@vi-du.test", "Huỷ đơn: khách đổi ý")), "Nhân viên A")
	la("vết ghi sau của người khác, hay quá lâu", [ai(huy, v("10:00:07", "g@vi-du.test", "Huỷ đơn: x")), ai(huy, v("10:05:00", "a@vi-du.test", "Huỷ đơn: x"))], ["", ""])
	la("không rõ thì để Hệ thống", [ai(giao), ai(giao, v("10:00:06", "a@vi-du.test", "Sửa đơn: Đổi sang giao tận nơi")), ai(giao, v("09:58:00", "a@vi-du.test", "Sửa đơn: Đổi cửa hàng")),
		ai(giao, v("09:58:00", "a@vi-du.test", "Sửa đơn: Ghi chú: trống thành Đổi sang giao tận nơi")), ai(giao, v("09:58:00", "", "Sửa đơn: Đổi sang giao tận nơi"))], [""] * 5)


@ca("v1373 Chi tiết vận đơn chạy thật: lịch sử phân công hiện cả khi vận đơn đã huỷ, các khối khác của vận đơn huỷ giữ như cũ (hanh_vi/lich_su_gan_1371.js)")
def _man():
	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "lich_su_gan_1371.js")
	r = subprocess.run(["node", tep], capture_output=True, text=True, timeout=60)
	la("kết quả", json.loads(r.stdout.strip().splitlines()[-1]) if r.returncode == 0 else r.stdout[-800:] + r.stderr[-800:],
		{"cho": [True, True], "huy": [True, False], "hong": [False, True]})
