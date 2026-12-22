"""v958 Giảm giá Food App: phép tính lãi, xếp nhóm món, quyền, và màn chạy thật trên app_bep.js. Dữ liệu giả."""

import json
import os
import subprocess

from vagabond import giam_gia_app_thuan as T
from vagabond.khung.kiem_thu.nen import ca, dung, la


def _m(ban=28, von=30000, gia=100000, giam=0, giu=0.7, ton=None, du=None):
	"""Món giả: giá trên app, khách trả sau giảm sẵn, tiệm giữ 70% giá khách trả."""
	du = ban if du is None else du
	tra = gia * (1 - giam / 100.0)
	return {"item": "GIA-%s-%s" % (ban, von), "ten": "Món giả", "so_luong": ban, "sl_du": du, "gop_du": du * gia, "tra_du": du * tra, "rong_du": du * tra * giu,
		"von_du": du * von, "co_hang_kho": int(ton is not None), "ton_kho": ton}


def _s(**x):
	return T.so_mon(_m(**x), 28)


@ca("v958 lãi khi giảm: khớp tính tay, trần 20%, lãi còn từ 20% giá bán, phải bán thêm bao nhiêu")
def _lai():
	s = _s()
	la("số một phần", [round(s[k], 2) for k in ("gia", "tra", "von", "giu", "lai_nay", "dang_giam")], [100000, 100000, 30000, 0.7, 40000, 0])
	la("lãi còn", [round(T.lai(s, p)) for p in (0, 10, 20)], [40000, 33000, 26000])
	la("bán thêm làm tròn lên", [T.can_them(s, p) for p in (0, 10, 20)], [0, 22, 54])
	la("trần", T.toi_da(s), 20)
	la("đúng biên lãi 20%", (T.toi_da(_s(von=45000)), T.toi_da(_s(von=45001)), T.toi_da(_s(von=50000))), (10, 9, 0))
	la("chỉ bày mức còn đủ lãi", [x["muc"] for x in T.bang(_s(von=45000))], [5, 10])
	la("một mức", T.bang(s)[1], {"muc": 10, "gia": 90000, "lai": 33000, "them": 22, "tuan": 9})
	la("giảm xong hết lãi", T.can_them(_s(von=70000), 5), None)


@ca("v958 món thiếu số thì nói chưa đủ, không bịa lãi")
def _thieu():
	la("quá nửa chưa có giá vốn", (_s(du=13)["du"], T.bang(_s(du=13)), T.xet(_s(du=13), [28])[0]), (0, [], "chua"))
	la("đúng một nửa thì đủ", _s(du=14)["du"], 1)
	la("giá vốn 0", _s(von=0)["du"], 0)
	la("đồ tặng kèm bỏ ra", (_s(gia=0), _s(ban=0)), (None, None))
	la("chưa có ngày báo cáo nào", T.so_mon(_m(), 0)["du"], 0)
	la("đang giảm sẵn đọc từ đơn", round(_s(giam=12)["dang_giam"]), 12)


@ca("v958 xếp nhóm: bán chậm, tồn lâu, bán chạy, lãi mỏng, hết hàng, đang giảm sẵn")
def _nhom():
	ds = [4, 28, 56, 84, 140]

	def x(**k):
		return T.xet(_s(**k), ds)[:2]
	la("bán chậm", x(ban=4), ("giam", 10))
	la("bán chậm mà lãi chỉ chịu được 5%", x(ban=4, von=46000), ("giam", 5))
	la("tồn 14 ngày, 5 ngày, 2 ngày", (x(ban=56, ton=28), x(ban=56, ton=10), x(ban=56, ton=4)), (("giam", 20), ("giam", 15), ("giu", 0)))
	la("bán chạy lãi dày", x(ban=140), ("giam", 5))
	la("bán chạy lãi mỏng", x(ban=140, von=49000), ("combo", 0))
	la("bán chậm lãi mỏng, đang lỗ", (x(ban=4, von=49000), x(ban=140, von=75000)), (("khong", 0), ("khong", 0)))
	la("hết hàng", x(ban=4, ton=0), ("khong", 0))
	la("đang giảm sẵn", x(ban=4, giam=10), ("giu", 0))
	la("một món duy nhất không vỡ", T.xet(_s(), [28])[0], "giam")


@ca("v958 trạng thái theo ngày, kết quả đợt, ai bấm được gì")
def _buoc():
	la("qua ngày cuối", [T.tt_xem(t, "2026-12-21", "2026-12-22") for t in (T.TT_DA, T.TT_CAI, T.TT_CHO, T.TT_HUY)], [T.TT_XONG, T.TT_LO, T.TT_CHO, T.TT_HUY])
	la("đúng ngày cuối thì còn chạy", T.tt_xem(T.TT_DA, "2026-12-22", "2026-12-22"), T.TT_DA)
	k = T.ket_qua(T.so_mon(_m(ban=10, giam=10), 5), 1, 40000, 5)
	la("so với không giảm", (k["ban"], k["thuong"], k["lai"], k["lai_thuong"], k["hon"]), (10, 5, 330000, 200000, 130000))
	nua = T.ket_qua(T.so_mon(_m(ban=10, du=5), 5), 1, 40000, 5)
	la("Codex #945: mới đủ giá vốn 5/10 phần thì chưa kết luận lãi", (nua["ban"], nua["ban_du"], nua["lai"], nua["hon"]), (10, 5, None, None))
	la("không bán được phần nào", T.ket_qua(None, 1, 40000, 5)["hon"], -200000)
	la("thiếu giá vốn thì không so", T.ket_qua(T.so_mon(_m(ban=10, du=2), 5), 1, 40000, 5)["hon"], None)

	def q(tt, user, lap, gd, con=True):
		return "".join(k[0] for k, v in sorted(T.quyen({"trang_thai": tt, "nguoi_lap": "a", "con": con}, user, lap, gd).items()) if v)
	la("chờ duyệt: người lập, Marketing khác, giám đốc", (q(T.TT_CHO, "a", True, False), q(T.TT_CHO, "b", True, False), q(T.TT_CHO, "g", False, True)), ("hs", "", "dhst"))
	la("chờ cài", (q(T.TT_CAI, "a", True, False), q(T.TT_CAI, "b", True, False)), ("ch", "c"))
	la("đã cài: còn ngày mới dừng được", (q(T.TT_DA, "b", True, False), q(T.TT_DA, "b", True, False, False)), ("d", ""))
	la("người chỉ xem, đợt đã đóng", (q(T.TT_CHO, "x", False, False), q(T.TT_HUY, "g", True, True), q(T.TT_XONG, "g", True, True)), ("", "", ""))


@ca("v958 màn Giảm giá Food App chạy thật: đề xuất, lập đợt, duyệt, cài, xung đột, rời màn lúc đang gửi")
def _man():
	goc = os.path.dirname(os.path.abspath(__file__))
	r = subprocess.run(["node", os.path.join(goc, "hanh_vi", "giam_gia_app_958.js")], capture_output=True, timeout=60)
	la("node chạy được: " + r.stderr.decode("utf-8")[-600:], r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8"))
	la("địa chỉ", k["dia_chi"], ["GGA-26-0001", "", ""])
	dung("thẻ món", all(x in k["ds"] for x in ("Nên giảm 10%", "33.000 đ", "Thêm 22%", "Lập đợt giảm", "Tự chọn mức giảm", "Xem đợt giảm 5%: đã cài", "Chưa đủ số")))
	la("lọc nhóm và tìm không dấu", k["loc"], [["Bánh mẫu"], ["Trà mẫu"]])
	la("người chỉ xem không có nút lập", k["chi_xem"], 0)
	la("gửi một lần, đúng ô", k["gui"], [1, "5-GIA", "GIA-A", 15, 7, "2026-12-23", True])
	la("đổi mức thì lãi trên bảng đổi", k["bang"], [True, True])
	la("xung đột: mức đang chọn còn, gửi lại đè đúng bản mới", k["xung_dot"], [10, 9, 2, 9])
	la("rời màn lúc đang gửi", k["roi"], [True, True, True])
	la("giám đốc", k["gd"], [True, True, False, 3])
	la("trả lại phải có lý do", k["tra"], [0, 1, "Giảm ít hơn"])
	la("cài: hỏi lại, bấm Không thì không gửi", k["cai"], [0, 1])
	la("số đổi từ lúc gửi", k["lech"], ["", True, True, True, ""])
	la("kết quả", k["kq"], [True, True, True, True])
	la("bản nháp: chỉ giữ lựa chọn, không giữ lãi và tồn", k["nhap"], [False, 15, 7, "Ghi chú giả", True])
	la("tải lại app, mở tiếp: hỏi, lựa chọn còn, lãi đọc mới", k["mo_lai"], ["tiep", 15, 7, "Ghi chú giả", True, True])
	la("mức cũ không còn đủ lãi thì hạ mức, ngày đã qua thì dời", k["ha_muc"], [5, "2026-12-22", True])
	la("món hết mức giảm thì báo, về danh sách", k["het_muc"], [True, True])
	la("gửi xong nháp xoá; xung đột còn sửa được thì giữ", k["xoa_nhap"], [0, True, False])
	la("món thiếu giá vốn một phần thì nói rõ", k["thieu_von"], ["Lãi tính từ 20/28 phần đã đủ giá vốn.", ""])
	la("nhật ký dài gập còn 5", k["nk"], [5, True])
