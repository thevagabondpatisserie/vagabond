# -*- coding: utf-8 -*-
"""v772 WhatsApp dự phòng cho tin tự động (anh Việt chọn 10/12/2026).

Tin xác nhận đơn web và tin chăm sóc (cảm ơn báo điểm, hoàn điểm, báo điểm,
nhắc điểm): khách không chọn kênh được, nên Zalo hỏng RIÊNG khách đó thì máy
gửi mẫu WhatsApp. Lỗi cả lượt (hết hạn mức, mất mạng, mẫu lệch) không rơi sang
WhatsApp. Chạy hàm thật với bộ giả của v653, v684, v621. Dữ liệu giả cùng dạng.
"""

import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu import thu_whatsapp_653 as k653
from vagabond.khung.kiem_thu import thu_xac_nhan_don_684 as k684
from vagabond.khung.kiem_thu import thu_zalo_kich_ban_621 as k621

from vagabond import kenh_khach as kk  # noqa: E402

GT_XN = {"ten_khach": "Chị Thử", "ma_don": "91500", "ngay_nhan": "24/12/2026 10:00-12:00", "cach_nhan": "Giao tận nơi",
	"so_tien": 936000, "trang_thai": "Chờ thanh toán", "ma_xem": "TOK-1"}


@ca("v772 THUẦN mẫu WhatsApp dự phòng: đúng tên mẫu, tham số đúng thứ tự, tiền có chấm và đ, nút mang token; thiếu ô thì không gửi")
def _thuan():
	ten, comp = kk.tham_so_wa("xac_nhan_don", GT_XN)
	la("tên mẫu", ten, "vgb_xac_nhan_don")
	la("thân", [p["text"] for p in comp[0]["parameters"]],
		["Chị Thử", "91500", "24/12/2026 10:00-12:00", "Giao tận nơi", "936.000đ", "Chờ thanh toán"])
	la("nút mang token", comp[1], {"type": "button", "sub_type": "url", "index": "0", "parameters": [{"type": "text", "text": "TOK-1"}]})
	ten, ly = kk.tham_so_wa("xac_nhan_don", dict(GT_XN, ma_xem=""))
	la("không token thì không gửi", (ten, "ma_xem" in ly), ("", True))
	ten, ly = kk.tham_so_wa("hoan_diem", {"ten_khach": "A", "ma_don": "9", "diem_hoan": "0", "tong_diem": "10", "hang": ""})
	la("ô rỗng thì không gửi (Meta từ chối tham số rỗng)", (ten, "hang" in ly), ("", True))
	ten, comp = kk.tham_so_wa("hoan_diem", {"ten_khach": "A", "ma_don": "9", "diem_hoan": 0, "tong_diem": "10", "hang": "EXPLORER"})
	la("số 0 là giá trị thật, vẫn gửi", [p["text"] for p in comp[0]["parameters"]], ["A", "9", "0", "10", "EXPLORER"])
	la("chăm sóc chỉ có thân, không nút", len(comp), 1)
	la("loại không có mẫu", kk.tham_so_wa("sinh_nhat", {})[0], "")
	la("mọi kịch bản chăm sóc có mẫu", sorted(k for k in kk.MAU_WA if k != "xac_nhan_don"),
		sorted(__import__("vagabond.zalo_kich_ban", fromlist=["x"]).CHAM_SOC_WA))
	la("tên mẫu không trùng", len({v[0] for v in kk.MAU_WA.values()}), len(kk.MAU_WA))


@ca("v772 gui_du_phong gọi Graph đúng mẫu và tham số; chưa khai WhatsApp hay thiếu ô thì không gọi")
def _gui():
	g = k653.Graph()
	ok, loi = k653._chay(g, lambda: kk.gui_du_phong(dict(k653.CFG), "84900000111", "xac_nhan_don", GT_XN))
	t = g.goi[0][2]["template"]
	la("gửi", (ok, g.goi[0][2]["to"], t["name"], t["components"][0]["parameters"][4]["text"]), (True, "84900000111", "vgb_xac_nhan_don", "936.000đ"))
	g = k653.Graph()
	ok, loi = k653._chay(g, lambda: kk.gui_du_phong({"wa_token": "x"}, "84900000111", "xac_nhan_don", GT_XN))
	la("chưa khai số WhatsApp", (ok, loi, g.goi), (False, "WhatsApp chưa khai", []))
	g = k653.Graph()
	ok, loi = k653._chay(g, lambda: kk.gui_du_phong(dict(k653.CFG), "84900000111", "xac_nhan_don", dict(GT_XN, ma_don="")))
	la("thiếu ô: không gọi Graph", (ok, g.goi), (False, []))
	g = k653.Graph(tra=(404, {"error": {"message": "Template name does not exist"}}))
	ok, loi = k653._chay(g, lambda: kk.gui_du_phong(dict(k653.CFG), "84900000111", "bao_diem",
		{"ten_khach": "A", "ma_khach": "KH-1", "tong_diem": "10", "hang": "X"}))
	la("mẫu chưa duyệt: báo lỗi, không vỡ luồng", (ok, "does not exist" in loi), (False, True))


@ca("v772 xác nhận đơn web: Zalo từ chối riêng khách này thì gửi WhatsApp, ghi Đã gửi kèm lý do; lỗi cả lượt thì không; WhatsApp cũng hỏng thì Lỗi ghi đủ hai kênh")
def _xac_nhan():
	from vagabond import tin_xac_nhan_don as t, zalo_kich_ban as zk
	goi = []

	def wa(ok=True):
		return lambda c, so, loai, gt: (goi.append((so, loai, gt.get("ma_xem"), gt.get("so_tien"))) or (ok, "" if ok else "WhatsApp hỏng"))
	rows = {"DW-1": k684._dong(vgb_zxn="Cho gui")}
	with k684._moi_truong(rows, tra_zalo={"error": -108, "message": "Phone number invalid"}) as (vet, db), \
			um.patch.object(kk, "gui_du_phong", wa()):
		vet.auth[("DW-1", "vgb_zxn_ma")] = "TOK"
		la("gửi qua WhatsApp", (t.gui("DW-1"), rows["DW-1"]["vgb_zxn"], vet.auth), ("da_gui", "Da gui", {}))
		la("đúng số, loại, token, tiền", goi[-1], ("84901234567", "xac_nhan_don", "TOK", 936000))
		dung("ghi rõ đã gửi qua WhatsApp", "WhatsApp" in rows["DW-1"]["vgb_zxn_loi"])
	n = len(goi)
	for ma in sorted(zk.LOI_DUNG_LUOT)[:3] + [-124]:
		rows = {"DW-2": k684._dong(vgb_zxn="Cho gui")}
		with k684._moi_truong(rows, tra_zalo={"error": ma, "message": "x"}) as (vet, db), um.patch.object(kk, "gui_du_phong", wa()):
			vet.auth[("DW-2", "vgb_zxn_ma")] = "TOK"
			t.gui("DW-2")
	la("lỗi cả lượt: không gửi WhatsApp", len(goi), n)
	rows = {"DW-3": k684._dong(vgb_zxn="Cho gui")}
	with k684._moi_truong(rows, tra_zalo={"error": -108, "message": "Phone number invalid"}) as (vet, db), \
			um.patch.object(kk, "gui_du_phong", wa(False)):
		vet.auth[("DW-3", "vgb_zxn_ma")] = "TOK"
		la("hai kênh hỏng", (t.gui("DW-3"), rows["DW-3"]["vgb_zxn"]), ("loi", "Loi"))
		dung("lý do đủ hai kênh", "-108" in rows["DW-3"]["vgb_zxn_loi"] and "WhatsApp hỏng" in rows["DW-3"]["vgb_zxn_loi"])
	rows = {"DW-4": k684._dong(vgb_zxn="Cho gui")}
	with k684._moi_truong(rows) as (vet, db), um.patch.object(kk, "gui_du_phong", wa()):
		vet.auth[("DW-4", "vgb_zxn_ma")] = "TOK"
		n = len(goi)
		la("Zalo gửi được: không gọi WhatsApp", (t.gui("DW-4"), len(goi)), ("da_gui", n))


@ca("v772 tin chăm sóc kịch bản Zalo: cảm ơn báo điểm Zalo hỏng riêng khách thì gửi WhatsApp đúng tham số, phí 0; lỗi cả lượt thì không; tin ưu đãi vẫn đi đường cũ")
def _cham_soc():
	from vagabond import zalo_kich_ban as zk
	goi = []

	def chay(tra, ok=True, ma="sau_mua"):
		si = {"HDB-1": k621.D(docstatus=1, posting_date=k621.D8(2026, 10, 29), posting_time="15:30:12", grand_total=450000)}
		rows = [k621.D(name="T1", khach="K1", hoa_don="HDB-1", diem=9000, khoa="sau_mua:HDB-1", trang_thai="Chờ gửi")]
		m = k621.Moi(k621._cau(ma), rows, {"K1": k621._hs(sdt="84900000222")}, [tra], si=si)
		m.diem = {"HDB-1": (9000, True)}
		with um.patch.object(zk, "_gui_wa_cham_soc", lambda kh, loai, gt: (goi.append((kh["sdt84"], loai, gt.get("diem_tich"))) or
				(ok, "" if ok else "WhatsApp hỏng"))):
			m.chay(zk.gui_hang_doi)
		return m
	m = chay({"error": -108, "message": "Phone number invalid"})
	la("gửi qua WhatsApp", (m.tt(), goi[-1]), ({"T1": "Đã gửi"}, ("84900000222", "sau_mua", "9.000")))
	v1 = [v for d, n, v in m.sv if n == "T1" and v.get("trang_thai") == "Đã gửi"][0]
	la("phí 0, ghi rõ WhatsApp", (v1["gia"], "WhatsApp" in v1.get("loi", "")), (0, True))
	n = len(goi)
	chay({"error": -124, "message": "quota"})
	la("lỗi cả lượt: không gửi WhatsApp", len(goi), n)
	m = chay({"error": -108, "message": "Phone number invalid"}, ok=False)
	la("hai kênh hỏng: Lỗi", m.tt(), {"T1": "Lỗi"})
	dung("ít nhất ba mẫu chăm sóc có trong danh sách", {"sau_mua", "hoan_diem", "bao_diem", "nhac_diem"} <= set(zk.CHAM_SOC_WA))
	dung("ưu đãi có voucher không nằm trong danh sách chăm sóc", "sinh_nhat" not in zk.CHAM_SOC_WA)
