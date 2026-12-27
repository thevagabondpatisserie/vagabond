# -*- coding: utf-8 -*-
"""Bench v1082: nhóm chat Zalo của tiệm, tên người đặt, menu bánh đang có, chạy THẬT trên MariaDB. Trang, nhóm, khách, tin đều
giả, mã theo giờ chạy; Cài đặt đọc ghi ở bản riêng; Kiểm bánh chỉ đọc. Không gọi ra ngoài.
Ca hai: đơn Tạm, tin xác nhận kèm link ngắn, trang thanh toán, tiền về. KHÔNG có đường ghi sổ mới: máy chỉ đọc sao kê
(dòng giả của ca) rồi đổi trạng thái yêu cầu và giai đoạn chat, không lập phiếu thu, không bút toán."""

import json
import time
from unittest.mock import patch

import frappe
from frappe.utils import add_days, today

from vagabond import hop_thu_don as D, hop_thu_khach as H, link_ngan, pancake_tin as pt, thanh_toan, tin_tu_dong as TD
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_don_chat_erp_747 import _luu, _sao_ke
from vagabond.khung.kiem_that.thu_ho_so_tt_v445 import _tk_ngan_hang
from vagabond.khung.kiem_that.thu_sepay_mb_247 import _tai_khoan_cong_ty_moi


def _bi_chan(nhan, ham, co_chu):
	"""Việc này phải bị chặn, và câu báo có chữ dặn cách gỡ."""
	try:
		ham()
	except frappe.ValidationError as e:
		dung("%s: câu báo dặn cách gỡ" % nhan, co_chu in str(e))
		return
	dung("%s: phải bị chặn" % nhan, False)


def _giay(g):
	return time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(g))


@ca("1082 nhóm chat: tin vào kèm tên người nhắn, không ghi số, không nối khách, máy không tự gửi; Sales trả lời được")
def _():
	bay = int(time.time())
	trang, gid = "pzl_8%d" % bay, "9%d" % bay
	nhom = {"id": "pzl_g_%s_%s" % (trang[4:], gid), "type": "INBOX", "updated_at": _giay(bay - 5), "customers": [],
		"from": {"id": "pzl_g_" + gid, "name": "Nhóm Kiểm Thử", "is_group": True}}
	tin = [{"id": "g%d-%d" % (bay, i), "type": "INBOX", "original_message": chu, "inserted_at": _giay(bay - 20 + i),
		"from": {"id": "pzl_u_%d%d" % (bay, i), "name": ten, "is_group": True}} for i, (ten, chu) in enumerate(
			(("Người Giả A", "Cho nhóm đặt bánh, số 0398000111"), ("Người Giả B", "còn bánh kem không")))]

	def goi(pt_, duong, tok, params=None, than=None, phien="v1"):
		return {"conversations": [nhom]} if duong.endswith("/conversations") else {"messages": list(reversed(tin))}
	try:
		with nen.singles_rieng(H.DT_CD), patch.object(frappe.db, "commit", lambda *a, **k: None), patch.object(frappe.db, "rollback", lambda *a, **k: None), \
				patch.object(frappe, "enqueue", lambda *a, **k: None), patch.object(pt, "_goi", goi), patch.object(pt, "_khai", lambda c, k: (trang, "tok")), \
				patch.object(H, "_kiem", lambda *a, **k: None):
			for o, v in (("bat", 1), ("zcn_nhan", 1), ("zcn_gui", 1), ("pc_zcn_trang", trang), ("pc_zcn_tu", bay - 100), ("pc_zcn_moc", 0)):
				frappe.db.set_single_value(H.DT_CD, o, v, update_modified=False)
			la("hai tin mới", khong_nem("quét", lambda: pt._quet_kenh(H.cd(), "zalo_cn", time.monotonic() + 20)), 2)
			ds = frappe.get_all(H.DT_HT, filters={"ma_kenh": trang}, fields=["name", "ma_khach_kenh", "ten_hien", "sdt", "khach", "tin_cuoi"])
			la("một hội thoại mang tên nhóm, không số, không khách", [(x.ma_khach_kenh, x.ten_hien, x.sdt or "", x.khach or "") for x in ds],
				[("pzl_g_" + gid, "Nhóm Kiểm Thử", "", "")])
			ht = ds[0].name
			la("tên người nhắn lưu theo từng tin", frappe.get_all(H.DT_TIN, filters={"hoi_thoai": ht, "chieu": "Vào"}, pluck="nguoi_gui", order_by="luc asc"),
				["Người Giả A", "Người Giả B"])
			dung("dòng cuối có tên người nhắn", "Người Giả B" in (ds[0].tin_cuoi or ""))
			da_gui = []
			with patch.object(H, "_gui_kenh", lambda *a, **k: da_gui.append(1) or "gui-%d" % bay):
				dung("trợ lý không tự gửi vào nhóm", not H.gui_trong_khoa(ht, "Dạ còn ạ.", "Trợ lý", "", "tl%d" % bay)["ok"] and not da_gui)
				dung("Sales gửi được", H.gui_trong_khoa(ht, "Dạ còn ạ.", "Sales", frappe.session.user, "sl%d" % bay)["ok"] and da_gui == [1])
			la("thẻ Tạo đơn không lấy tên nhóm làm tên khách", D.mo_tao_don(ht)["p"].get("ten") or "", "")
			m = khong_nem("menu bánh đang có", lambda: D.menu_dang_co(ht))
			dung("menu đủ khoá", set(m) == {"chu", "so", "ngoai"} and (not m["so"] or "/banh-co-san-hom-nay" in m["chu"]))
			r = khong_nem("chip Đang có", lambda: D.mon_de_gui("", D.CO_SAN))
			dung("chip Đang có chỉ có bánh còn", all(x["con"] > 0 for x in r["ds"]))
	finally:
		frappe.cache().delete_value("%s%s:%s" % (pt.KHOA_XONG, trang, nhom["id"]))


@ca("1082 đơn Tạm tới lúc nhận tiền: thiếu địa chỉ thì chưa xác nhận; xác nhận xong gửi một tin kèm link ngắn; trang thanh toán đúng món, đúng tiền; tiền về thì trang và chat đổi, báo khách một lần, không bút toán")
def _():
	khoa = frappe.generate_hash(length=10).upper()
	ma_don = "KT" + "".join(c + "X" for c in khoa[:6])  # chữ xen số: không bao giờ trông như số tài khoản
	ht = _luu(frappe.get_doc({"doctype": H.DT_HT, "kenh": "zalo", "khoa": "kiem1082-" + khoa, "ma_khach_kenh": "k" + khoa,
		"ten_hien": "Khách Giả 1082", "giai_doan": "Đã nhận", "xung_ho": "Chị", "khach_nhan_cuoi": frappe.utils.now_datetime()})).name
	p = {"ten": "Chị Khách Giả", "sdt": "0900001082", "nguoi_nhan_la_nguoi_dat": 1, "tai_quay": 0, "dia_chi": "", "cua_hang": "KT1082",
		"ngay": str(add_days(today(), 2)), "khung_gio": "13h - 15h", "thanh_toan": "chuyen_khoan", "sales": "Administrator",
		"mon": [{"ma": "KT1082", "ten": "Bánh Giả", "sl": 2, "gia": 300000, "anh": "/files/gia.jpg"}], "phi_giao": 0, "giam": 0, "the": []}
	d = _luu(frappe.get_doc({"doctype": D.DT, "hoi_thoai": ht, "trang_thai": "Đã lên đơn", "ma_don": ma_don, "tong": 600000, "tam": 1,
		"gui_luc": frappe.utils.now_datetime(), "du_lieu": json.dumps(p, ensure_ascii=False)})).name
	xep, gui = [], []

	def chuan_bi(ma, sdt=None):
		cu = frappe.get_all("Vagabond Yeu Cau TT", filters={"ma_don": ma, "tinh_trang": "Cho thanh toan"}, pluck="name")
		yc = frappe.get_doc("Vagabond Yeu Cau TT", cu[0]) if cu else _luu(frappe.get_doc({"doctype": "Vagabond Yeu Cau TT", "ma_don": ma,
			"ma_bam": link_ngan.ma_thanh_toan(ma), "so_tien": 600000, "noi_dung_ck": "KTCK" + khoa, "tinh_trang": "Cho thanh toan", "ten_khach": "Chị Khách Giả"}))
		return {}, yc, "", "", ""

	def gui_gia(ht_, chu, nguon, nguoi, khoa_gui, *a, **k):
		gui.append(chu)
		return {"ok": 1, "tin": "", "loi": ""}

	def xep_gia(ham="", **k):
		# Chỉ giữ việc của chat: ghi sao kê có thể xếp thêm việc khác không thuộc ca này.
		ten = str(ham or k.get("method") or "").split(".")[-1]
		if ten in ("gui_su_kien", "quet_tien_chat"):
			xep.append((ten, k))
	gl = frappe.db.count("GL Entry"), frappe.db.count("Payment Entry")
	with nen.singles_rieng(H.DT_CD), patch.object(frappe, "enqueue", xep_gia), \
			patch.object(H, "_kiem", lambda *a, **k: None), patch.object(H, "gui_trong_khoa", gui_gia), \
			patch.object(thanh_toan, "chuan_bi_yeu_cau", chuan_bi):
		frappe.db.set_single_value(H.DT_CD, "bat", 1, update_modified=False)
		frappe.db.set_single_value(H.DT_CD, "zl_gui", 1, update_modified=False)
		frappe.db.set_single_value(H.DT_CD, "tin_tu_dong", json.dumps({"tin": {"xac_nhan": {"bat": 1}, "nhan_tien": {"bat": 1}}}), update_modified=False)
		dung("hai tin đang bật trong bản riêng", TD.cai()["tin"]["xac_nhan"]["bat"] and TD.cai()["tin"]["nhan_tien"]["bat"])
		_bi_chan("đơn Tạm thiếu địa chỉ", lambda: D.xac_nhan_don(d), "Sửa đơn")
		_bi_chan("đơn Tạm chưa gửi QR", lambda: D.gui_qr(d), "giữ tạm")
		la("vẫn Tạm, chưa xếp tin", (frappe.db.get_value(D.DT, d, "tam"), xep), (1, []))
		frappe.db.set_value(D.DT, d, "du_lieu", json.dumps(dict(p, dia_chi="12 Đường Giả, Phường Kiểm"), ensure_ascii=False))
		la("xác nhận được", (khong_nem("xác nhận", lambda: D.xac_nhan_don(d)) or {}).get("ok"), 1)
		la("hết Tạm, xếp đúng một tin xác nhận", (frappe.db.get_value(D.DT, d, "tam"), [(h, k["ma"], k["don"]) for h, k in xep]),
			(0, [("gui_su_kien", "xac_nhan", d)]))
		la("bấm lần hai không xếp thêm", (D.xac_nhan_don(d).get("lap"), len(xep)), (1, 1))
		k = {x: xep[0][1][x] for x in ("ma", "ht", "gia_tri", "khoa", "don")}
		la("tin xác nhận gửi", khong_nem("gửi tin", lambda: TD.gui_su_kien(**k)), "gui")
		yc = frappe.db.get_value("Vagabond Yeu Cau TT", {"ma_don": ma_don}, ["name", "ma_bam", "creation"], as_dict=True)
		la("đã báo rồi: việc nền khoá khác và màn cũ của Sales đều không gửi thêm", (TD.gui_su_kien(**dict(k, khoa="td:xn2:" + d)),
			D.gui_xac_nhan(d, "a", da_xn="").get("lap"), len(gui)), ("da_co", 1, 1))
		la("dấu tin tay đọc đúng trên bảng thật", (D.da_gui_tay(d, {}), D._tin_xac_nhan(d)), (False, []))
		duoi = frappe.db.get_value(D.DT, d, "ma_link")  # v1085: tin mang link của đơn, không mang link của mã QR
		dung("tin mang link của đúng đơn", len(gui) == 1 and "/don-hang/%s" % duoi in gui[0] and duoi.startswith(ma_don + "-"))
		x = frappe.db.get_value(D.DT, d, ["xac_nhan_luc", "link_tt"], as_dict=True)
		la("ghi giờ gửi, giữ link, khách quen quay lại giai đoạn Thanh toán",
			(bool(x.xac_nhan_luc), (x.link_tt or "").endswith(duoi), frappe.db.get_value(H.DT_HT, ht, "giai_doan")), (True, True, "Thanh toán"))
		khoa_dem = "vgb_tt_vua_ve:%s" % yc.name
		try:
			r = khong_nem("trang thanh toán", lambda: thanh_toan.xem(yc.ma_bam)) or {}
			la("trang: đúng tiền, chờ trả, đúng món, không lộ địa chỉ", (r.get("so_tien"), r.get("tinh_trang"), [(m["ten"], m["sl"]) for m in r["don"]["mon"]],
				"Đường Giả" in json.dumps(r, ensure_ascii=False)), (600000, "Cho thanh toan", [("Bánh Giả", 2)], False))
			xep.clear()
			la("chưa có tiền thì nhịp quét không đổi gì", (D.quet_tien_chat([ht]), xep), (0, []))
			ba = _tai_khoan_cong_ty_moi(_tk_ngan_hang(nen.cong_ty())).name
			_sao_ke(ba, 600000, "MBVCB.KTCK%s chuyen tien" % khoa)
			frappe.cache().delete_value(khoa_dem)
			la("tiền về: link của đơn báo đã trả ngay", (thanh_toan.xem(duoi)["tinh_trang"], thanh_toan.xem(duoi)["hanh"]["tieu"]), ("Da thanh toan", "Đã thanh toán thành công"))
			la("trang chỉ đọc, xếp việc quét đúng hội thoại", ([(h, k.get("chi_ht")) for h, k in xep], frappe.db.get_value("Vagabond Yeu Cau TT", yc.name, "tinh_trang")),
				([("quet_tien_chat", [ht])], "Cho thanh toan"))
			xep.clear()
			la("nhịp quét chuyển một hội thoại", D.quet_tien_chat([ht]), 1)
			la("yêu cầu đã trả, chat sang Đã nhận, báo khách một lần", (frappe.db.get_value("Vagabond Yeu Cau TT", yc.name, "tinh_trang"),
				frappe.db.get_value(H.DT_HT, ht, "giai_doan"), [k["ma"] for _h, k in xep]), ("Da thanh toan", "Đã nhận", ["nhan_tien"]))
			la("quét lại không báo thêm", (D.quet_tien_chat([ht]), len(xep)), (0, 1))
		finally:
			frappe.cache().delete_value(khoa_dem)
	la("không bút toán, không phiếu thu", (frappe.db.count("GL Entry"), frappe.db.count("Payment Entry")), gl)


@ca("1082 tốc độ: mã Trang giữ sẵn là bản mã hoá thật, đọc lại đúng, không hỏi Meta lần hai; chi tiêu một khách bằng số cộng cả danh sách; nhịp đổi sau commit")
def _():
	from vagabond import khach_hang as K, mxh

	hoi, goc = [], "MA-HE-THONG-GIA-%d" % time.time()

	def trang(c, hieu):
		hoi.append(1)
		return {"id": "P", "token": "MA-TRANG-GIA"}
	with patch.object(mxh, "nguon_cua", lambda c, h: (goc, "P-GIA", "")), patch.object(mxh, "_trang_hieu", trang):
		la("hai lần đọc, một lần hỏi", ([H._token_trang(), H._token_trang()], len(hoi)), (["MA-TRANG-GIA"] * 2, 1))
		la("xin mới khi mã cũ bị từ chối", (H._token_trang(lam_moi=True), len(hoi)), ("MA-TRANG-GIA", 2))
	khach = frappe.get_all("Customer", pluck="name", limit_page_length=60)
	dung("có khách để so", bool(khach))
	nhieu = K._chi_tieu(khach + ["KH-KHONG-CO-%d" % i for i in range(60)])
	la("từng khách bằng nhau", {k: v for x in khach[:5] for k, v in K._chi_tieu([x]).items()}, {k: v for k, v in nhieu.items() if k in khach[:5]})
	truoc = H.nhip()["n"]
	H.bao_man("HT-KIEM-1082", sau_commit=True)
	la("chưa commit: nhịp chưa đổi", H.nhip()["n"], truoc)
	frappe.db.after_commit.run()
	dung("commit xong: nhịp đổi", H.nhip()["n"] != truoc)
