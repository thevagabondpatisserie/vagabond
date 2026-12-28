# -*- coding: utf-8 -*-
"""v1148 Huỷ đơn từ Chat tư vấn khách và Quản lý đơn hàng đặt trước (anh Việt 28/12/2026).

Giữ các điều: máy chỉ gợi ý, Sales bấm mới huỷ; tin hỏi chính sách, tên người Huy không bị đọc là xin huỷ; số điện
thoại, số tiền không bị đọc là số tài khoản; tiền trả bằng thẻ, tiền mặt không rơi khỏi danh sách chờ hoàn và không cộng
hai lần với sao kê; tin gửi khách không hứa số hoàn. Mọi tên, số trong ca là dữ liệu giả."""

import json
import os
import subprocess

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import don_huy as DH  # noqa: E402
from vagabond import huy_don_thuan as T  # noqa: E402

NH = {"vcb": "VCB - Ngân hàng Thử Một", "vietcombank": "VCB - Ngân hàng Thử Một", "techcombank": "TCB - Ngân hàng Thử Hai", "mb": "MB - Ngân hàng Thử Ba"}


def tra(cum):
	return NH.get(cum, "")


def tin(*cac):
	return [{"chu": c, "luc": "2026-12-28 14:0%d:00" % i} for i, c in enumerate(cac)]


@ca("v1148 đọc ý xin huỷ: có dấu, không dấu, cancel; không nhầm với hỏi chính sách, tên Huy, câu dặn đừng huỷ")
def _y_huy():
	for c in ("Cho mình huỷ đơn này nhé", "Shop ơi HỦY giúp mình", "huy don giup minh", "minh khong lay banh nua", "cancel order giúp em"):
		dung("xin huỷ: " + c, T.y_huy(c))
	for c in ("Đừng huỷ đơn nha", "không cần huỷ đâu", "Mình tên Huy, sđt 0900000001", "Chính sách huỷ đơn thế nào ạ", "Tài xế huỷ rồi", "", None, "Bánh ngon quá"):
		dung("không phải xin huỷ: %s" % c, not T.y_huy(c))


@ca("v1148 lý do chọn sẵn theo tin quanh câu xin huỷ; không xin huỷ thì để trống cho Sales chọn")
def _ly_do():
	la("trùng đơn ở tin liền sau", T.doan_ly_do(["mình đặt trùng rồi", "huỷ đơn giúp mình"])[0], "Trung don")
	la("nhầm ngày", T.doan_ly_do(["huỷ giúp mình, đặt nhầm ngày"])[0], "Khach dat nham ngay")
	la("còn lại là đổi ý, kèm tin căn cứ", T.doan_ly_do(["huỷ đơn giúp mình"]), ("Khach doi y", "huỷ đơn giúp mình"))
	la("không xin huỷ", T.doan_ly_do(["đặt nhầm ngày rồi", "đổi giúp mình"]), ("", ""))
	khoa = {x["k"] for x in DH.ly_do_chon()}
	dung("lý do đoán ra nằm trong bảng chip", {"Trung don", "Khach dat nham ngay", "Khach doi y"} <= khoa)
	dung("dưới 8 chip", len(khoa) < 8)
	la("nhãn về khoá", [DH.khoa_ly_do(x) for x in ("Khách đổi ý", "Khach doi y", "Dời sang năm sau", "", None)], ["Khach doi y", "Khach doi y", "Khac", "", ""])


@ca("v1148 đọc số tài khoản khách nhắn: một tin, tách ba tin; bỏ số điện thoại, số tiền, ngày tháng")
def _tk():
	k = T.doc_tai_khoan(tin("STK 0123456789012 Vietcombank\nchủ tk: Khach Thu Mot"), tra)
	la("một tin", (k["so_tk"], k["ngan_hang"], k["ten_tk"]), ("0123456789012", NH["vcb"], "KHACH THU MOT"))
	k = T.doc_tai_khoan(tin("KHACH THU HAI", "1903 6666 000 111", "techcombank nha"), tra)
	la("tách ba tin", (k["so_tk"], k["ngan_hang"], k["ten_tk"]), ("19036666000111", NH["techcombank"], "KHACH THU HAI"))
	la("số điện thoại đứng một mình", T.doc_tai_khoan(tin("gọi mình 0900000001"), tra), None)
	la("số tiền", T.doc_tai_khoan(tin("mình đã chuyển khoản 1.250.000 rồi"), tra), None)
	la("không có gì", [T.doc_tai_khoan([], tra), T.doc_tai_khoan(None, tra), T.doc_tai_khoan([{"chu": None}], tra)], [None, None, None])
	la("số tiền đứng cạnh tên ngân hàng, chưa gửi số tài khoản", T.doc_tai_khoan(tin("mình trả qua vcb 1.250.000 nha"), tra), None)
	la("có cả số điện thoại lẫn số tài khoản", T.doc_tai_khoan(tin("sđt 0900000003, stk 0123456789012 vcb"), tra)["so_tk"], "0123456789012")
	la("số tài khoản là số di động, tin nói rõ", T.doc_tai_khoan(tin("stk 0900000002 mb"), tra)["so_tk"], "0900000002")


@ca("v1148 tiền khách trả ngoài sao kê: đủ các cách, không cộng hai lần khi sao kê về sau")
def _tra_khac():
	la("thẻ và tiền mặt", T.tra_khac({"charged_by_onepay": 500000, "cash": 100000, "prepaid": 600000}), [("Thẻ OnePay", 500000, "the"), ("Tiền mặt", 100000, "tk")])
	la("chuyển khoản ghi tay, sao kê chưa thấy", [x[1] for x in T.tra_khac({"transfer_money": 300000, "prepaid": 300000}, 0)], [300000])
	la("sao kê về sau thì thôi tính ghi tay", T.tra_khac({"transfer_money": 300000, "prepaid": 300000}, 300000), [])
	la("không trả gì", [T.tra_khac({}), T.tra_khac(None)], [[], []])
	la("đơn trả thẻ đứng ở Chờ hoàn", DH.trang_thai_don(0 + 500000, None, 0), DH.CHO_HOAN)
	la("số đang giữ hộ gồm cả thẻ", DH.tien_cho_hoan([{"trang_thai": DH.CHO_HOAN, "da_nhan": 200000, "tra_khac": 500000}, {"trang_thai": DH.CHO_HOAN, "da_nhan": 1000}]), 701000)


@ca("v1148 câu tiền trong tin gửi khách: đã nhận bao nhiêu, xin tài khoản khi cần, không hứa số hoàn; chưa trả thì trống")
def _cau_hoan():
	la("chưa trả", T.cau_hoan(0, []), "")
	c = T.cau_hoan(780000, [])
	dung("xin tài khoản", "780.000" in c and "số tài khoản" in c)
	c = T.cau_hoan(0, [("Thẻ OnePay", 500000, "the")])
	dung("trả thẻ thì không xin tài khoản", "số tài khoản" not in c and "thẻ" in c)
	from vagabond import tin_tu_dong_thuan as TD

	mau = next(m for m in TD.MAU if m[0] == "huy_don")[7]
	la("ô tiền trống thì bỏ cả dòng", TD.dien(mau, {"[Mã đơn]": "VGB1", "[Hoàn tiền]": ""}, "Quý khách").count("\n"), 1)


@ca("v1148 câu khoá: đã huỷ, đã ghi sổ, đang giao, đã giao có bước tiếp; Không giao được, Chờ giao thì huỷ được")
def _khoa():
	for tt, vd, hd in ((6, "", 0), (1, "", 1), (1, "Đang giao", 0), (3, "Đã giao", 0), (2, "", 0)):
		dung("khoá %s %s %s" % (tt, vd, hd), T.cau_khoa(tt, vd, hd))
	la("huỷ được", [T.cau_khoa(1, v, 0) for v in ("", "Chờ giao", "Chờ khách lấy", "Không giao được")], ["", "", "", ""])
	la("không việc thì không kể", T.viec_may({}), [])


@ca("v1148 chia dòng ảnh khung chat: giữ xuống dòng, cắt từ dài, không mất chữ")
def _dong():
	from vagabond.anh_bang import chia_dong

	la("vừa khổ", chia_dong("mot hai ba", 7, len), ["mot hai", "ba"])
	la("từ dài", chia_dong("abcdefghij", 4, len), ["abcd", "efgh", "ij"])
	la("xuống dòng và rỗng", [chia_dong("a\nb", 9, len), chia_dong("", 9, len)], [["a", "b"], [""]])


@ca("v1148 màn chạy thật trong node: bảng Huỷ đơn, form hoàn tiền điền sẵn, nút trên dòng đơn của chat")
def _man():
	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "huy_don_1148.js")
	r = subprocess.run(["node", tep], capture_output=True, timeout=60)
	la("node chạy được", [r.returncode, r.stderr.decode("utf-8")[-400:]], [0, ""])
	k = json.loads(r.stdout.decode("utf-8") or "{}")
	la("không lỗi", k.get("loi_chay"), None)
	la("mở bảng chưa huỷ gì", k.get("chua_huy"), 0)
	for c in ("Máy chọn theo tin khách", "Khoá link thanh toán", "Khách chưa trả tiền", "Đơn huỷ rồi không mở lại được"):
		dung("bảng có: " + c, c in (k.get("chu") or ""))
	la("bấm một lần", k.get("mot_cham"), {"ma": "VGB2612E0001", "ly_do": "Khách đổi ý", "gui_tin": 1, "chu": "", "ht": "HT-1"})
	la("xong thì báo, đóng, nạp lại chat", [k.get("xong"), k.get("dong"), k.get("bao")], [["chat"], True, "Đã huỷ. Đã nhắn khách."])
	la("lý do Khác trống thì chưa gửi", k.get("khac_trong"), [0, "Ghi rõ lý do huỷ, ít nhất 5 ký tự."])
	la("chữ Sales sửa còn nguyên", [k["sua"]["ly_do"], k["sua"]["chu"]], ["Khách dời sang năm sau", "Tin Sales sửa"])
	la("không nhắn khách", [k.get("nut_khong_nhan"), k.get("khong_nhan")], ["Huỷ đơn", 0])
	la("đơn khoá không có nút huỷ", k.get("khoa"), [True, False])
	la("chưa chọn lý do thì chưa huỷ; kênh chặn vẫn huỷ được", [k.get("chua_chon"), k.get("kenh_chan")], [0, [0, "Trùng đơn"]])
	la("lỗi thì bảng còn, bấm lại được", k.get("loi"), [True, 2])
	la("rời màn", k.get("roi_man"), True)
	la("form hoàn điền sẵn, gửi được ngay", k.get("hoan"), ["Khach doi y", "0123456789", "VCB - Ngân hàng Thử", "KHACH THU", 1, True, False])
	la("nói rõ máy đọc từ đâu; tin hỏng có báo", [k.get("hoan_doc"), k.get("tin_hong")], [True, 1])
	la("gửi hồ sơ xong ở lại chat", k.get("hoan_xong"), [2, False])
	la("ảnh chép hỏng vẫn mở form", k.get("anh_hong"), [True, 0])
	la("trả thẻ: ghi hoàn xong", k.get("the"), ["don_huy.xem_hoan", "don_huy.bo_qua", "go"])
	la("dòng đơn", k.get("dong_don"), {"mo": [1, 0], "gap": [0, 0], "huy": [0, 0], "cho_hoan_gap": [0, 1]})
