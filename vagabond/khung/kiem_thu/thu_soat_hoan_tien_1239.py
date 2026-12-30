# -*- coding: utf-8 -*-
"""v1239 Soát phiếu hoàn tiền (anh Việt 30/12/2026: "Máy tự nối, thiếu thì nhắc").

Giữ các điều: tiền quẹt thẻ, tiền mặt có trong số khách đã trả mà không đếm hai lần; phiếu Trả hàng xin đúng phần khách
trả dư phải bị nhắc là chọn nhầm nút; thiếu chat, thiếu tài khoản thì Cần xem; câu lên danh sách và Zalo không có số tài
khoản. Mọi tên, số trong ca là dữ liệu giả."""

import json
import os
import re
import subprocess
from types import SimpleNamespace
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import hoan_tien as ht  # noqa: E402
from vagabond import soat_hoan_tien as S  # noqa: E402
from vagabond import soat_hoan_tien_thuan as T  # noqa: E402

NH = {"vcb": "VCB - Ngân hàng Thử Một", "mb": "MB - Ngân hàng Thử Ba"}


def tra(cum):
	return NH.get(cum, "")


def K(chu, loai="Chữ"):
	return {"khach": 1, "loai": loai, "chu": chu, "luc": "09:20 05/03"}


def V(chu, loai="Chữ"):
	return {"khach": 0, "loai": loai, "chu": chu, "luc": "09:15 05/03"}


CHAT = [K("Tiệm còn nhận bánh cuối tuần không"), V("Dạ được ạ"), K("mình chọn lại bánh khác nhé"), V("Anh cho em xin số điện thoại"),
	K("Số điện thoại: 0900000001"), V("dạ bên em chuyển lại 412.000 trong tuần này"), V("[Ảnh]", "Ảnh"), K("[Ảnh]", "Ảnh"),
	K("shop đổi bánh khác rồi hoàn tiền thừa cho mình nha"), K("Cảm ơn shop"), V("Dạ ạ")]


def x(**doi):
	d = {"loai": "", "so_tien": 412000, "tong": 738000, "nhan": 738000, "nguon": {"sepay": 738000}, "so_tk": "0011002200330",
		"chat": {"co": 1, "y": 1, "so": 1, "luc": "09:20 05/03"}, "tk": {"kq": "khop", "so": "0011002200330"}, "trung": []}
	d.update(doi)
	return d


def dong(kq, ma):
	return [d for d in kq["dong"] if d["ma"] == ma][0]


@ca("v1239 đơn quẹt thẻ 665.000 cho đơn 640.000: đã nhận 665.000, dư 25.000")
def _the():
	the = T.tien_the_cua_don([{"loai": "ban", "tien_hang": 665000}])
	la("tiền thẻ", the, 665000)
	la("phần dư", ht.tran_tien_du(the, 640000)[:2], (True, 25000))
	la("đã hoàn về thẻ thì trừ, dù bảng kê ghi số dương hay âm", [T.tien_the_cua_don([{"loai": "ban", "tien_hang": 665000}, {"loai": "hoan", "tien_hang": s}])
		for s in (25000, -25000)], [640000, 640000])
	la("một lần quẹt trả hai hoá đơn: phần của hoá đơn kia không phải tiền dư", T.tien_the_cua_don([{"loai": "ban", "tien_hang": 665000}], 25000), 640000)


@ca("v1239 tiền mặt: đơn nhiều cách lấy đúng dòng Tiền mặt; đơn ghi Tiền mặt mà sao kê đã thấy tiền thì không đếm hai lần")
def _mat():
	hai = [{"pt": "Tiền mặt", "so_tien": 300000}, {"pt": "Chuyển khoản", "so_tien": 200000}]
	la("dòng tiền mặt", T.tien_mat_quay("Tiền mặt", hai, 500000, 250000), 300000)
	la("cả tờ", T.tien_mat_quay("Tiền mặt", [], 500000, 0), 500000)
	la("ghi nhầm phương thức", T.tien_mat_quay("Tiền mặt", [], 500000, 500000), 0)
	la("đơn thẻ", T.tien_mat_quay("Thẻ - ShinhanBank", [], 500000, 0), 0)


@ca("v1239 nguon_tien là một nguồn: tổng đã nhận của nút Chuyển lại tiền dư gồm đủ bốn nguồn")
def _mot_nguon():
	si = SimpleNamespace(name="HDB-THU-1", get=lambda k, m=None: {"vgb_pt_thanh_toan": "Thẻ - ShinhanBank", "grand_total": 640000}.get(k, m))
	with patch.object(ht, "_tien_da_nhan", lambda s: 0.0), patch.object(ht, "_onepay_da_ve", lambda s, d="": (0.0, [])), \
		patch.object(S, "tien_the", lambda s: 665000.0), patch.object(S, "tien_mat", lambda s, da: 0.0):
		la("từng nguồn", ht.nguon_tien(si), {"sepay": 0, "onepay": 0, "the": 665000, "tien_mat": 0})
		la("tổng", ht._tien_da_nhan_tien_du(si), 665000)
	with patch.object(ht, "nguon_tien", lambda s, d="": {"sepay": 100000.0, "onepay": 200000.0, "the": 300000.0, "tien_mat": 50000.0}):
		la("trả nhiều cách thì cộng đủ", ht._tien_da_nhan_tien_du(si), 650000)


@ca("v1239 đọc ý khách: xin đổi, hoàn, phản ánh; không nhầm đợi bánh, hỏi phí giao, câu bảo khỏi hoàn")
def _y():
	for c in ("hoàn tiền giúp mình phần thừa", "cho mình đổi bánh khác nhé", "doi mau banh giup minh", "chuyển lại giúp mình tiền dư", "bánh bị hư rồi shop", "hủy đơn giúp mình", "refund please"):
		dung("xin: " + c, T.y_xin(c))
	for c in ("Mình đang đợi bánh", "đợi lại chút nha", "Mình chuyển tiền rồi nhé", "Không cần hoàn tiền đâu", "Hoàn thành đơn chưa ạ", "Gửi lại địa chỉ giúp mình", "", None):
		dung("không xin: %s" % c, not T.y_xin(c))


@ca("v1239 nhận ra đúng số tiền trong chat, không bắt nhầm số dài hơn")
def _so():
	for c in ("còn lại 412.000 anh nhé", "hoàn 412k", "412000đ", "412,000 vnd", "tổng 412.000."):
		dung(c, T.co_so_tien(c, 412000))
	for c in ("1.412.000", "412.000.000", "4120001", "1412k", "41.200", ""):
		dung("không: " + c, not T.co_so_tien(c, 412000))


@ca("v1239 đoạn chat lấy quanh tin khách xin và tin nhắc đúng số, cũ trước, đủ ảnh khách gửi, không chép cả khung chat")
def _doan():
	d = T.tim_doan(CHAT, 412000)
	la("khách có xin, có nhắc số", (d["y"], d["so"], d["luc"]), (True, True, "09:20 05/03"))
	la("tin đậm", [a["chu"][:12] for a in d["doan"] if a["dam"]], ["dạ bên em ch", "shop đổi bán"])
	dung("có ảnh khách gửi", any(a["loai"] == "Ảnh" and a["khach"] for a in d["doan"]))
	dung("tin đầu cuộc chat không bị chép", d["doan"][0]["chu"].startswith("Anh cho em xin"))
	la("không có căn cứ thì không chép gì", T.tim_doan([K("Bánh ngon quá")], 412000)["doan"], [])
	dung("tối đa 12 tin", len(T.tim_doan([K("hoàn tiền giúp mình")] * 90, 1)["doan"]) <= T.DOAN_TOI_DA)
	la("tiệm nói hoàn tiền thì không phải khách xin", T.tim_doan([V("bên em hoàn tiền cho mình nhé")], 412000)["y"], False)


@ca("v1239 tài khoản: khớp số khách nhắn, khác số thì báo lệch, khách gửi ảnh thì nói chưa đọc được")
def _tk():
	la("khớp", T.so_tai_khoan("0011002200330", [K("VCB 0011 0022 00330 NGUYEN VAN MAU")], tra)[0], "khop")
	la("lệch", T.so_tai_khoan("9988776655443", [K("VCB 0011002200330 NGUYEN VAN MAU")], tra), ("lech", "0011002200330"))
	doi = [K("VCB 0011002200330 NGUYEN VAN MAU"), K("chuyển vào số này nhé: VCB 9988776655443 NGUYEN VAN MAU")]
	la("khách đổi tài khoản, phiếu còn ghi số cũ thì lệch", T.so_tai_khoan("0011002200330", doi, tra), ("lech", "9988776655443"))
	la("phiếu ghi đúng số mới thì khớp", T.so_tai_khoan("9988776655443", doi, tra)[0], "khop")
	la("ảnh", T.so_tai_khoan("0011002200330", CHAT, tra)[0], "anh")
	la("không có gì", T.so_tai_khoan("0011002200330", [K("dạ")], tra)[0], "khong")
	la("số liên hệ không phải số tài khoản", T.so_tai_khoan("0900000001", [K("Số điện thoại: 0900000001")], tra)[0], "khong")
	la("số tài khoản là số điện thoại, khách nói rõ", T.so_tai_khoan("0900000001", [K("stk 0900000001 MB")], tra)[0], "khop")
	la("tiệm nhắn số thì không tính", T.so_tai_khoan("0011002200330", [V("VCB 0011002200330")], tra)[0], "khong")
	dung("cùng tên bỏ dấu", T.cung_ten("LAM THU NGHIEM", "Ms. Lâm Thử Nghiệm"))
	dung("một chữ thì không đủ", not T.cung_ten("MAU", "Nguyễn Văn Mẫu"))


@ca("v1239 khách trả 1.150.000, đơn 738.000, xin hoàn 412.000 bằng Trả hàng thì Cần xem vì chọn nhầm nút")
def _nham_nut():
	kq = T.soat(x(nhan=1150000, nguon={"onepay": 1150000}))
	la("tiền đủ", dong(kq, "tien")["muc"], T.DAT)
	la("nhầm nút", (kq["nhan"], dong(kq, "loai")["muc"]), ("Cần xem", T.XEM))
	dung("nói rõ phải làm gì", "Chuyển lại tiền dư" in dong(kq, "loai")["cau"])
	kq = T.soat(x(loai="Tien nop thua", nhan=1150000, nguon={"onepay": 1150000}))
	la("lập đúng nút thì Nên chi", kq["nhan"], "Nên chi")
	la("trả hàng thật, khách không trả dư", T.soat(x())["nhan"], "Nên chi")


@ca("v1239 từng chỗ thiếu đều Cần xem, không chỗ nào lặng lẽ qua")
def _thieu():
	for nhan, doi, ma in (
		("chưa thấy tiền", dict(nhan=0, nguon={}), "tien"), ("hoàn quá số đã nhận", dict(nhan=300000, nguon={"sepay": 300000}), "tien"),
		("chuyển quá phần dư", dict(loai="Tien nop thua", nhan=1000000), "tien"),
		("phần dư có tiền mặt", dict(loai="Tien nop thua", nhan=1150000, nguon={"sepay": 738000, "tien_mat": 412000}), "tien"),
		("không có chat", dict(chat={"co": 0}), "chat"), ("chat không nhắc", dict(chat={"co": 1, "y": 0, "so": 0}), "chat"),
		("mới Sales nhắc số", dict(chat={"co": 1, "y": 0, "so": 1}), "chat"),
		("lệch tài khoản", dict(tk={"kq": "lech", "so": "9988776655443"}), "tk"), ("chưa đối chiếu được", dict(tk={"kq": "anh"}), "tk"),
		("phiếu khác", dict(trung=[{"name": "HT-THU-2", "so_tien": 412000, "cung_don": 1}]), "trung")):
		kq = T.soat(x(**doi))
		la(nhan, (kq["nhan"], [d["ma"] for d in kq["dong"] if d["muc"] == T.XEM], len(kq["ngan"])), ("Cần xem", [ma], 1))
	la("nói đúng chuyện chưa thấy tiền", T.soat(x(nhan=0, nguon={}))["ngan"], ["chưa thấy tiền khách trả"])
	la("ảnh nhưng đúng tên khách: chỉ lưu ý", T.soat(x(tk={"kq": "anh", "ten": 1}))["nhan"], "Nên chi")
	la("toàn tiền mặt: chỉ lưu ý", dong(T.soat(x(nguon={"tien_mat": 738000})), "tien")["muc"], T.NHAC)


@ca("v1239 không câu nào in đủ số tài khoản; câu lên danh sách, Zalo không có cả bốn số cuối")
def _kin():
	kq = T.soat(x(so_tk="9988776655443", tk={"kq": "lech", "so": "0011002200330"}, chat={"co": 0}))
	cac = " ".join(d["cau"] for d in kq["dong"])
	dung("bốn số cuối", "…0330" in cac and "…5443" in cac and "0011002200330" not in cac and "9988776655443" not in cac)
	la("câu ngắn", T.cau_ngan(kq), "Cần xem: chưa có chat của khách, tài khoản khác số khách nhắn")
	dung("không có số", not re.search(r"\d", T.cau_ngan(kq)))
	la("sạch thì chỉ một chữ", T.cau_ngan(T.soat(x())), "Nên chi")


@ca("v1239 nhóm chat và Zalo riêng bị loại ở mọi đường tìm: đơn nối thẳng, hồ sơ khách kéo theo, số điện thoại")
def _loai_nhom():
	import sys

	import frappe

	from vagabond import chat_rieng, gop_kenh
	from vagabond import hop_thu_khach as H
	from vagabond.khung.kiem_thu.nen import Doi

	khung = {"HT-NGUOI": ("zalo", "u-thu"), "HT-NHOM": ("zalo_cn", "pzl_g_thu"), "HT-RIENG": (chat_rieng.RIENG, "r-thu")}
	theo_don = []

	def doc(dt, filters=None, fields=None, pluck=None, **kw):
		if dt == S.DT_DON:
			return list(theo_don)
		assert dt == H.DT_HT, dt
		f = filters or {}
		ten = f["name"][1] if "name" in f else list(khung)
		ten = [n for n in ten if n in khung]
		return ten if pluck else [Doi(name=n, kenh=khung[n][0], ma_khach_kenh=khung[n][1]) for n in ten]

	d = Doi(ma_don_pancake="100001", sdt="0900000001", khach="")
	with patch.dict(sys.modules, {"vagabond.khach_hang": SimpleNamespace(la_khach_gop=lambda k: not k)}), patch.object(frappe, "get_all", doc), patch.object(gop_kenh, "nhom_cua", lambda h: [h, "HT-NHOM", "HT-RIENG", "HT-NGUOI"] if h == "HT-NGUOI" else [h]), \
		patch.object(chat_rieng, "chu_cua", lambda h: "nv" if h == "HT-RIENG" else None):
		for ten, don, mong in (("đơn nối thẳng nhóm", ["HT-NHOM"], []), ("hồ sơ khách kéo theo nhóm", ["HT-NGUOI"], ["HT-NGUOI"]),
			("đơn từ chat riêng", ["HT-RIENG"], []), ("tìm theo số điện thoại", [], ["HT-NGUOI"])):
			theo_don[:] = don
			la(ten, S._hoi_thoai(d, None, {}), mong)


@ca("v1239 màn: thẻ soát, chip danh sách, form Sales nhắc sang nút tiền dư (chạy hàm thật trong node)")
def _man():
	p = os.path.join(os.path.dirname(__file__), "hanh_vi", "soat_hoan_tien_1239.js")
	r = subprocess.run(["node", p], capture_output=True, text=True, timeout=60)
	k = json.loads((r.stdout.strip().splitlines() or ["{}"])[-1])
	la("node", (k.get("hong"), k.get("loi")), (0, []))
