# -*- coding: utf-8 -*-
"""v1149 Huỷ đơn từ Chat tư vấn khách và Quản lý đơn hàng đặt trước (anh Việt 28/12/2026).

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


@ca("v1149 đọc ý xin huỷ: có dấu, không dấu, cancel; không nhầm với hỏi chính sách, tên Huy, câu dặn đừng huỷ")
def _y_huy():
	for c in ("Cho mình huỷ đơn này nhé", "Shop ơi HỦY giúp mình", "huy don giup minh", "minh khong lay banh nua", "cancel order giúp em"):
		dung("xin huỷ: " + c, T.y_huy(c))
	for c in ("Đừng huỷ đơn nha", "không cần huỷ đâu", "Mình tên Huy, sđt 0900000001", "Chính sách huỷ đơn thế nào ạ", "Tài xế huỷ rồi", "", None, "Bánh ngon quá"):
		dung("không phải xin huỷ: %s" % c, not T.y_huy(c))


@ca("v1149 lý do chọn sẵn theo tin quanh câu xin huỷ; không xin huỷ thì để trống cho Sales chọn")
def _ly_do():
	la("trùng đơn ở tin liền sau", T.doan_ly_do(["mình đặt trùng rồi", "huỷ đơn giúp mình"])[0], "Trung don")
	la("nhầm ngày", T.doan_ly_do(["huỷ giúp mình, đặt nhầm ngày"])[0], "Khach dat nham ngay")
	la("còn lại là đổi ý, kèm tin căn cứ", T.doan_ly_do(["huỷ đơn giúp mình"]), ("Khach doi y", "huỷ đơn giúp mình"))
	la("không xin huỷ", T.doan_ly_do(["đặt nhầm ngày rồi", "đổi giúp mình"]), ("", ""))
	khoa = {x["k"] for x in DH.ly_do_chon()}
	dung("lý do đoán ra nằm trong bảng chip", {"Trung don", "Khach dat nham ngay", "Khach doi y"} <= khoa)
	dung("dưới 8 chip", len(khoa) < 8)
	la("nhãn về khoá", [DH.khoa_ly_do(x) for x in ("Khách đổi ý", "Khach doi y", "Dời sang năm sau", "", None)], ["Khach doi y", "Khach doi y", "Khac", "", ""])


@ca("v1149 đọc số tài khoản khách nhắn: một tin, tách ba tin; bỏ số điện thoại, số tiền, ngày tháng")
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
	stk = "STK 0123456789012 VCB, chủ tk: Khach Thu Mot"
	for lien_he in ("Sđt liên hệ 0900000001", "gọi mình 0900000001 nha", "giao giúp mình số 0900000001", "zalo 0900000001", "liên hệ 02800000001", "hotline 1900000001"):
		k = T.doc_tai_khoan(tin(lien_he, stk), tra)
		la("số liên hệ nhắn sau không lấn số tài khoản: " + lien_he, (k["so_tk"], k["ngan_hang"], k["ten_tk"]), ("0123456789012", NH["vcb"], "KHACH THU MOT"))
		la("nhắn trước cũng vậy: " + lien_he, T.doc_tai_khoan(tin(stk, lien_he), tra)["so_tk"], "0123456789012")
	la("chỉ có ngân hàng và số liên hệ thì để trống", T.doc_tai_khoan(tin("Sđt liên hệ 0900000001", "mình dùng vcb"), tra), None)
	la("chữ liên hệ ở xa, chữ tài khoản sát số", T.doc_tai_khoan(tin("gọi mình sau, stk 0123456789012 vcb"), tra)["so_tk"], "0123456789012")
	la("số di động sát tên ngân hàng", T.doc_tai_khoan(tin("vcb 0900000002"), tra)["so_tk"], "0900000002")
	la("vừa nhãn liên hệ vừa số tài khoản di động", T.doc_tai_khoan(tin("sđt 0900000003, stk 0900000002 mb"), tra)["so_tk"], "0900000002")
	la("số tài khoản là số di động, tin nói rõ", T.doc_tai_khoan(tin("stk 0900000002 mb"), tra)["so_tk"], "0900000002")


@ca("v1149 tiền khách trả ngoài sao kê: đủ các cách, không cộng hai lần khi sao kê về sau")
def _tra_khac():
	la("thẻ và tiền mặt", T.tra_khac({"charged_by_onepay": 500000, "cash": 100000, "prepaid": 600000}), [("Thẻ OnePay", 500000, "the"), ("Tiền mặt", 100000, "tk")])
	la("chuyển khoản ghi tay, sao kê chưa thấy", [x[1] for x in T.tra_khac({"transfer_money": 300000, "prepaid": 300000}, 0)], [300000])
	la("sao kê về sau thì thôi tính ghi tay", T.tra_khac({"transfer_money": 300000, "prepaid": 300000}, 300000), [])
	la("không trả gì", [T.tra_khac({}), T.tra_khac(None)], [[], []])
	la("đơn trả thẻ đứng ở Chờ hoàn", DH.trang_thai_don(0 + 500000, None, 0), DH.CHO_HOAN)
	_hai_phan()
	la("số đang giữ hộ gồm cả thẻ", DH.tien_cho_hoan([{"trang_thai": DH.CHO_HOAN, "da_nhan": 200000, "tra_khac": 500000}, {"trang_thai": DH.CHO_HOAN, "da_nhan": 1000}]), 701000)


def _hai_phan():
	"""Codex #1148: 300.000 chuyển khoản và 100.000 tiền mặt. Hoàn xong phần nào chỉ rời phần đó."""
	def x(da_nhan, khac, xong, hs):
		tt, ck = DH.tinh_hoan(da_nhan, khac, xong, hs)
		return tt, DH.con_giu({"trang_thai": tt, "ck_xong": ck, "da_nhan": da_nhan, "tra_khac": khac, "tra_khac_xong": xong})
	la("mới huỷ", x(300, 100, 0, None), (DH.CHO_HOAN, 400))
	la("hồ sơ đang chạy", x(300, 100, 0, "Cho chi"), (DH.DANG_HOAN, 400))
	la("chuyển khoản xong, tiền mặt còn nợ khách", x(300, 100, 0, "Hoan thanh"), (DH.CHO_HOAN, 100))
	la("tiền mặt xong trước, chưa có hồ sơ", x(300, 100, 100, None), (DH.CHO_HOAN, 300))
	la("tiền mặt xong trước, hồ sơ đang chạy", x(300, 100, 100, "Cho chi"), (DH.DANG_HOAN, 300))
	la("tiền mặt xong, hồ sơ bị huỷ thì chuyển khoản quay lại chờ", x(300, 100, 100, "Da huy"), (DH.CHO_HOAN, 300))
	la("xong cả hai", x(300, 100, 100, "Hoan thanh"), (DH.DA_HOAN, 0))
	la("chỉ tiền mặt", [x(0, 100, 0, None), x(0, 100, 100, None)], [(DH.CHO_HOAN, 100), (DH.DA_HOAN, 0)])
	la("ghi thêm tiền mặt sau khi đã hoàn thì đòi tiếp phần thêm", x(0, 150, 100, None), (DH.CHO_HOAN, 50))
	la("khoản ghi tay đã hoàn, sao kê mới thấy: không đòi hoàn lần hai", x(100, 0, 100, None), (DH.DA_HOAN, 0))
	la("chưa trả gì", x(0, 0, 0, None), (DH.KHONG_PHAI, 0))
	la("bỏ qua thì giữ", DH.tinh_hoan(300, 100, 0, None, 1), (DH.BO_QUA, 0))
	la("đơn chỉ chuyển khoản y như cũ", [DH.tinh_hoan(5, 0, 0, h)[0] == DH.trang_thai_don(5, h) for h in (None, "Cho chi", "Da huy", "Hoan thanh")], [True] * 4)


@ca("v1149 câu tiền trong tin gửi khách: đã nhận bao nhiêu, xin tài khoản khi cần, không hứa số hoàn; chưa trả thì trống")
def _cau_hoan():
	la("chưa trả", T.cau_hoan(0, []), "")
	c = T.cau_hoan(780000, [])
	dung("xin tài khoản", "780.000" in c and "số tài khoản" in c)
	c = T.cau_hoan(0, [("Thẻ OnePay", 500000, "the")])
	dung("trả thẻ thì không xin tài khoản", "số tài khoản" not in c and "thẻ" in c)
	from vagabond import tin_tu_dong_thuan as TD

	mau = next(m for m in TD.MAU if m[0] == "huy_don")[7]
	la("ô tiền trống thì bỏ cả dòng", TD.dien(mau, {"[Mã đơn]": "VGB1", "[Hoàn tiền]": ""}, "Quý khách").count("\n"), 1)


@ca("v1149 câu khoá: đã huỷ, đã ghi sổ, đang giao, đã giao có bước tiếp; Không giao được, Chờ giao thì huỷ được")
def _khoa():
	for tt, vd, hd in ((6, "", 0), (1, "", 1), (1, "Đang giao", 0), (3, "Đã giao", 0), (2, "", 0)):
		dung("khoá %s %s %s" % (tt, vd, hd), T.cau_khoa(tt, vd, hd))
	la("huỷ được", [T.cau_khoa(1, v, 0) for v in ("", "Chờ giao", "Chờ khách lấy", "Không giao được")], ["", "", "", ""])
	la("không việc thì không kể", T.viec_may({}), [])


@ca("v1149 chia dòng ảnh khung chat: giữ xuống dòng, cắt từ dài, không mất chữ")
def _dong():
	from vagabond.anh_bang import chia_dong

	la("vừa khổ", chia_dong("mot hai ba", 7, len), ["mot hai", "ba"])
	la("từ dài", chia_dong("abcdefghij", 4, len), ["abcd", "efgh", "ij"])
	la("xuống dòng và rỗng", [chia_dong("a\nb", 9, len), chia_dong("", 9, len)], [["a", "b"], [""]])


@ca("v1149 màn chạy thật trong node: bảng Huỷ đơn, form hoàn tiền điền sẵn, nút trên dòng đơn của chat")
def _man():
	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "huy_don_1149.js")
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
	la("trả thẻ: ghi hoàn xong", k.get("the"), ["don_huy.xem_hoan", "don_huy.xong_tra_khac", "go"])
	la("đơn trả hai cách: hồ sơ chuyển khoản xong rồi vẫn ghi được phần tiền mặt", k.get("hai_cach"), ["don_huy.xem_hoan", "don_huy.xong_tra_khac", "go"])
	la("chưa có hồ sơ: ghi phần tiền mặt ngay trong form, chữ đang gõ còn nguyên, form còn mở", k.get("hai_cach_form"), [1, "0123456789", True, False])
	la("dòng đơn", k.get("dong_don"), {"mo": [1, 0], "gap": [0, 0], "huy": [0, 0], "cho_hoan_gap": [0, 1]})


@ca("v1149 khách vừa chuyển khoản không ghi mã: nối tiền TRƯỚC khi huỷ, tin soạn sẵn được soạn lại cho có câu hoàn; Sales đã sửa chữ thì giữ; dò hỏng vẫn huỷ; đơn đủ tiền thì không dò")
def _tien_vua_ve():
	from unittest.mock import MagicMock, patch

	from vagabond import don_erp, noi_tien_don
	from vagabond import huy_don as HD

	def chay(chu, phai=390000, ve=390000, hong=False, gui=1):
		so, buoc, tin = {"da_tra": 0 if phai else 390000}, [], []

		def quet(ngay=None):
			buoc.append("noi:" + str(ngay))
			if hong:
				raise RuntimeError("gia lap")
			so["da_tra"] = ve

		def doc(dt, ten, o=None, **k):
			if o == "trang_thai":
				return 0
			return {"phai_tra": 390000, "da_tra": so["da_tra"]}

		db = MagicMock()
		db.get_value.side_effect = doc
		with patch.object(HD.frappe, "db", db), patch.object(noi_tien_don, "quet", quet), patch.object(don_erp, "_kiem_ghi", lambda: None), \
				patch.object(don_erp, "doi_trang_thai", lambda *a: buoc.append("huy") or {"loi_nhan": "Đã huỷ."}), patch.object(HD, "_cho_hoan", lambda ma: 1), \
				patch.object(HD.frappe, "log_error", lambda **k: buoc.append("ghi loi"), create=True), patch.object(HD.frappe, "get_traceback", lambda: "", create=True), \
				patch.object(HD, "_don_chat", lambda ma: MagicMock(hoi_thoai="HT-1")), patch.object(HD, "_duoc_chat", lambda: True), \
				patch.object(HD.cua_don, "doc", lambda ma: {}), patch.object(HD, "_tien", lambda o: (so["da_tra"], [])), \
				patch.object(HD, "_chu_tin", lambda ma, ht, nhan, khac: "Tin máy, đã nhận %d" % nhan), \
				patch("vagabond.gop_kenh.ht_gui", lambda d, ht: "HT-1"), \
				patch("vagabond.hop_thu_khach.gui_trong_khoa", lambda ht, c, *a: tin.append(c) or {"ok": 1}):
			r = HD.huy("VGB2612E0001", "Khách đổi ý", gui, chu, "HT-1")
		return buoc, tin, r["loi_nhan"]

	b, t, n = chay("Tin máy, đã nhận 0")
	la("nối trước, huỷ sau, đúng đơn", b, ["noi:VGB2612E0001", "huy"])
	la("tin soạn lại theo số vừa thấy", t, ["Tin máy, đã nhận 390000"])
	dung("nói cho Sales khoản vừa thấy", "390.000" in n)
	la("chữ Sales sửa giữ nguyên", chay("Chào chị Thử, đơn đã huỷ")[1], ["Chào chị Thử, đơn đã huỷ"])
	b, t, n = chay("Tin máy, đã nhận 0", hong=True)
	la("dò hỏng: ghi nhật ký, vẫn huỷ, tin như cũ, không nói thừa", (b, t, n), (["noi:VGB2612E0001", "ghi loi", "huy"], ["Tin máy, đã nhận 0"], "Đã huỷ."))
	la("đơn đủ tiền không dò", chay("", phai=0)[0], ["huy"])


@ca("v1149 huỷ đơn từ trang bánh: khoá chỗ giữ bánh, đơn web rồi đơn chat; đơn web đổi theo đơn vừa huỷ; đổi hỏng thì lùi đúng phần đó, đơn vẫn huỷ; khoá chết thì ném ra")
def _don_web():
	from unittest.mock import MagicMock, patch

	from vagabond import doi_chieu_don_web, giu_ton_web, loi_csdl
	from vagabond import huy_don as HD
	from vagabond import thanh_toan_web as tw

	o, buoc = {"id": "VGB2612E0001", "status": 6}, []
	db = MagicMock()
	db.sql.side_effect = lambda *a, **k: buoc.append("chat")
	db.rollback.side_effect = lambda **k: buoc.append("lui " + str(k.get("save_point")))

	def web(ten, ap=None, chet=False):
		buoc.clear()
		with patch.object(HD.frappe, "db", db), patch.object(tw, "ten_cua_don", lambda ma, khoa=False: (buoc.append("don web") if khoa else None) or ten), \
				patch.object(giu_ton_web, "khoa", lambda: buoc.append("giu banh")), patch.object(doi_chieu_don_web, "ap_dung", ap or (lambda t, d, *a: buoc.append((t, d["id"], d["status"])))), \
				patch.object(loi_csdl, "chet_giao_dich", lambda e: chet), patch.object(HD.frappe, "log_error", lambda **k: buoc.append("ghi loi"), create=True), \
				patch.object(HD.frappe, "get_traceback", lambda: "", create=True):
			HD.khoa_don_chat(o["id"])
			try:
				HD._huy_don_web(o)
			except RuntimeError:
				buoc.append("nem")
		return list(buoc)

	def hong(*a):
		raise RuntimeError("gia lap")

	la("đúng thứ tự khoá, đổi đúng đơn", web("DW-1"), ["giu banh", "don web", "chat", ("DW-1", "VGB2612E0001", 6)])
	la("đơn không từ trang bánh", web(""), ["chat"])
	la("đổi hỏng", web("DW-1", hong)[3:], ["lui huy_don_web", "ghi loi"])
	la("khoá chết", web("DW-1", hong, True)[3:], ["nem"])
	la("đơn vừa huỷ được đọc là huỷ", doi_chieu_don_web.ket_luan(o, "VGB2612E0001"), "huy")


@ca("v1149 đơn từ Zalo riêng: chủ số thì máy mở bản mã để điền tài khoản; Sales khác không thấy chữ nào, không gửi được tin; không chép khung chat vào hồ sơ (Codex #1151)")
def _zalo_rieng():
	from types import SimpleNamespace
	from unittest.mock import patch

	from vagabond import don_huy, gop_kenh, hop_thu_khach
	from vagabond import chat_rieng as R
	from vagabond import huy_don as HD

	kin, ro, gui = R.DAU + "x", "STK 0123456789012 vcb", []
	dong = [HD.frappe._dict(noi_dung=kin, luc="2026-12-28 14:00:00")]
	d = HD.frappe._dict(name="DC-1", ma_don="VGB2612E0001", hoi_thoai="HT-1", gui_luc="2026-12-28 13:00:00")
	db = SimpleNamespace(get_value=lambda *a, **k: {} if k.get("as_dict") else "HS-1", exists=lambda *a, **k: None)
	for ten, chu, toi, mong_tin, mong_ds, mong_anh in (("chủ số", "a@vi-du.test", "a@vi-du.test", 1, [ro], 0), ("Sales khác", "a@vi-du.test", "b@vi-du.test", 0, [], 0),
			("hỏng dữ liệu, không rõ chủ", "", "", 0, [], 0), ("chat chung", None, "b@vi-du.test", 1, [kin], 1)):
		del gui[:]
		with patch.object(HD.frappe, "db", db), patch.object(HD.frappe, "get_all", lambda *a, **k: [HD.frappe._dict(x) for x in dong], create=True), \
				patch.object(HD, "_don_chat", lambda ma: d), patch.object(HD, "_duoc_chat", lambda: True), patch.object(HD, "_cac_ht", lambda ht: [ht]), \
				patch.object(R, "chu_cua", lambda ht, c=chu: c), patch.object(R, "nguoi_xem", lambda t=toi: t), \
				patch.object(R, "mo_dong", lambda ds, c=chu, t=toi: [x.update(noi_dung=ro if c == t else R.CHU_KHONG_DOC) or x for x in ds] if c is not None else ds), \
				patch.object(gop_kenh, "ht_gui", lambda d, ht: "HT-1"), patch.object(HD, "_tien", lambda o: (0, [])), patch.object(HD, "_tra_nh", lambda: tra), \
				patch.object(hop_thu_khach, "gui_trong_khoa", lambda *a, **k: gui.append(a[0]) or {"ok": 1}):
			la(ten + ": tin đọc được", [x.chu for x in HD._tin_khach("HT-1", "2026-12-28")], mong_ds)
			la(ten + ": nhắn khách", (HD._bao_khach("VGB2612E0001", "Đã huỷ", "HT-1")["ok"], len(gui)), (mong_tin, mong_tin))
			o = HD.dien_hoan("VGB2612E0001")
			la(ten + ": ô điền sẵn", (o.get("so_tk"), o["co_chat"]), ("0123456789012" if mong_ds == [ro] else None, mong_anh))
			if chu is not None:
				with patch.object(don_huy, "_quyen", lambda: None), patch.object(hop_thu_khach, "_kiem", lambda *a: None):
					la(ten + ": không chép khung chat", HD.bang_chung_chat("VGB2612E0001"), {})
