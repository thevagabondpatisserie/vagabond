"""v1066 bộ hồ sơ chứng từ theo tháng (anh Việt 25/12/2026: tên tệp chuyên nghiệp, phục vụ sao lưu).

Ở đây chốt phép xếp thư mục, chia phần, dấu danh sách, quyền và màn thật trong node. Đọc tệp thật,
nén thật nằm ở khung/kiem_that/thu_bo_ho_so_1066.py. Dữ liệu giả.
"""

import json
import os
import subprocess
from unittest import mock

from vagabond import bao_cao, bo_ho_so as bo, ten_ho_so as th
from vagabond.khung.kiem_thu.nen import ca, dung, la


def _d(tep, ma="DMH-1", co=10, nhom="mua-hang", loai="Purchase Order", ten=None, ngay="2026-12-05"):
	return {"tep": tep, "ma": ma, "co": co, "nhom": nhom, "loai": loai, "ten_loai": "Đơn mua hàng", "ngay": ngay, "ten": ten or tep + ".pdf"}


@ca("v1066 đường dẫn trong bộ: năm, tháng, loại, mã; trùng tên thì thêm số; tên gốc có gạch chéo không mở thêm thư mục")
def _duong():
	la("thư mục", bo.thu_muc("2026-12-05", "Phiếu thu, phiếu chi", "PC/2026/01"), "2026/12/Phieu-thu-phieu-chi/PC-2026-01")
	la("mã lạ không thoát ra ngoài", bo.thu_muc("2026-12-05", "Bút toán", "../../x"), "2026/12/But-toan/x")
	ds = bo.xep([_d("a", ten="scan.pdf"), _d("b", ten="scan.pdf"), _d("c", ma="DMH-2", ten="scan.pdf"), _d("e", ten="../../bg 1/2.pdf")])
	la("đường", [d["duong"].split("Don-mua-hang/")[1] for d in ds], ["DMH-1/scan.pdf", "DMH-1/scan (2).pdf", "DMH-2/scan.pdf", "DMH-1/-..-bg 1-2.pdf"])
	la("tên trống", bo.ten_an_toan(" .. "), "tep")


@ca("v1066 chia phần: không phần nào quá mức, không sót không lặp tệp, giấy một chứng từ nằm chung; chứng từ quá nặng mới cắt")
def _chia():
	ds = [_d("a", "1", 40), _d("b", "1", 30), _d("c", "2", 50), _d("d", "3", 20), _d("e", "4", 90), _d("f", "4", 60), _d("g", "9", 5, "thanh-toan", "Payment Entry")]
	p = bo.chia_phan(ds, 100)
	la("phần", [(x["nhom"], x["so"], x["co"], x["so_tep"], x["ten"]) for x in p], [("mua-hang", 1, 70, 2, "Mua hàng, phần 1/4"), ("mua-hang", 2, 70, 2, "Mua hàng, phần 2/4"),
		("mua-hang", 3, 90, 1, "Mua hàng, phần 3/4"), ("mua-hang", 4, 60, 1, "Mua hàng, phần 4/4"), ("thanh-toan", 1, 5, 1, "Thanh toán")])
	la("mọi tệp có phần", [d["so_phan"] for d in ds], [1, 1, 2, 2, 3, 4, 1])
	la("tệp to hơn cả phần vẫn đi một mình", [x["so_tep"] for x in bo.chia_phan([_d("a", "1", 10), _d("b", "2", 500), _d("c", "3", 10)], 100)], [1, 1, 1])
	la("không có tệp", bo.chia_phan([]), [])


@ca("v1066 dấu danh sách: thêm, bớt tệp thì lệch; đổi tên hồ sơ không làm lệch")
def _dau():
	def dau(ds):
		bo.xep(ds)
		bo.chia_phan(ds)
		return bo.dau_van(ds)
	goc = dau([_d("a"), _d("b")])
	la("cùng danh sách", dau([_d("a"), _d("b")]), goc)
	la("đổi tên", dau([_d("a", ten="moi.pdf"), _d("b")]), goc)
	dung("thêm tệp", dau([_d("a"), _d("b"), _d("c")]) != goc)
	dung("bớt tệp", dau([_d("a")]) != goc)


@ca("v1066 quyền: vai xem Báo cáo mà không phải kế toán thì không thấy BC20, chạy thẳng, xuất Excel hay tải đều bị chặn trước khi đọc tệp")
def _quyen():
	import frappe

	b = bao_cao.THEO_MA["BC20"]
	def loi(viec):
		try:
			viec()
		except Exception as e:
			return str(e)
		return ""
	for vai, duoc in ((["Sales Manager"], False), (["Vagabond Bao cao"], False), (["Accounts Manager"], True), (["System Manager"], True)):
		with mock.patch.object(frappe, "get_roles", lambda *a, v=vai: v, create=True), mock.patch.object(bo, "danh_sach", mock.Mock(side_effect=ValueError("đã đọc"))):
			la("%s được" % vai, bao_cao._duoc_bao_cao(b), duoc)
			with mock.patch.object(bao_cao, "_hoa_don", lambda *a, **k: []), mock.patch.object(bao_cao, "_diem_ban", lambda: []):
				la("%s thấy dòng trong danh sách" % vai, [x["ky"] for x in bao_cao.danh_sach()["bao_cao"] if x["ma"] == "BC20"], ["thang"] if duoc else [])
			for ten, viec in (("chạy", lambda: bao_cao.chay("BC20")), ("Excel", lambda: bao_cao.xuat_excel("BC20")), ("tải", lambda: bo.tai("2026-12-01", "2026-12-31", "mua-hang", 1, "x"))):
				la("%s %s" % (vai, ten), "đã đọc" in loi(viec), duoc)
	dung("báo cáo khác giữ quyền cũ", all(bao_cao._duoc_bao_cao(x) for x in bao_cao.DANH_SACH if x["ma"] != "BC20"))


@ca("v1066 hoá đơn điện tử đầu vào có loại giấy Hoá đơn; tờ bán ra không vào bộ")
def _hddt():
	la("loại", th.loai_giay("MInvoice Invoice", "", "x.pdf"), "hoa-don")
	dung("loại tờ bán ra", "Đầu ra" in bo.LOC_THEM["MInvoice Invoice"])


@ca("v1066 màn thật: BC20 mở vào kỳ tháng, có nút tải từng phần đúng kỳ, đúng phần; báo cáo khác không có")
def _man():
	js = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "bo_ho_so_1066.js")
	r = subprocess.run(["node", js], capture_output=True, text=True, timeout=120)
	dung("chạy được: " + r.stderr[-600:], r.returncode == 0)
	x = json.loads(r.stdout.strip().splitlines()[-1])
	la("kỳ gửi máy chủ", (x["ma"], x["ky"]), ("BC20", "thang"))
	la("số nút", len(x["nut"]), 3)
	la("nút đầu", x["nut"][0], "/api/method/vagabond.bo_ho_so.tai?tu=2026-12-01&den=2026-12-31&nhom=mua-hang&so=1&dau=abc")
	dung("chữ trên nút", "Tải Mua hàng, phần 1/2" in x["chu"] and "Tải Thanh toán" in x["chu"])
	la("báo cáo khác", (x["khac_ky"], x["khac_nut"]), ("ngay", 0))
