# -*- coding: utf-8 -*-
"""v1271 (anh Việt 31/12/2026): "Hệ thống mà gửi Zalo không được thì gửi qua
WhatsApp". Ba tin cuối chưa có WhatsApp dự phòng: mời thêm ngày sinh, nhắc sinh
nhật, mời đặt sớm hộp Tết. Chạy hàm thật với bộ giả của v621, v653. Dữ liệu giả.

Việc KHÔNG được xảy ra: gửi lời mời mua cho khách chưa đồng ý; lỗi của cả lượt
Zalo làm tin rơi sang WhatsApp; thêm kịch bản mới mà quên WhatsApp.
"""

import json
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import kenh_khach as kk, whatsapp as wa, zalo_kich_ban as zk  # noqa: E402
from vagabond.khung.kiem_thu import thu_whatsapp_653 as k653  # noqa: E402
from vagabond.khung.kiem_thu.thu_zalo_kich_ban_621 import D, Moi, _cau, _hs  # noqa: E402

TS = json.dumps([{"name": "ten_khach", "type": "STRING", "maxLength": 30, "require": True}])
GT = {
	"them_ngay_sinh": {"ten_khach": "Lan Anh", "ma_khach": "KH-1", "hang": "VOYAGER", "tong_diem": "25.400"},
	"nhac_sinh_nhat": {"ten_khach": "Lan Anh", "ten_dip": "Sinh nhật", "ngay_sinh_nhat": "10/01/2027", "ngay_nhan": "09/01/2027",
		"goi_y_banh": "Bánh Thử A, Bánh Thử B", "hang": "VOYAGER", "tong_diem": "1", "ma_khach": "KH-1", "so_ngay_con": "7"},
	"dat_som_tet": {"ten_khach": "Lan Anh", "ma_khach": "KH-1", "hang": "VOYAGER", "tong_diem": "1"},
}
GUI_THAT = kk.gui_du_phong  # bộ giả v621 trả cấu hình rỗng, ca này thay bằng cấu hình giả có WhatsApp
THAN = {
	"them_ngay_sinh": ("vgb_them_ngay_sinh", ["Lan Anh", "KH-1", "VOYAGER", "25.400"]),
	"nhac_sinh_nhat": ("vgb_nhac_sinh_nhat", ["Lan Anh", "Sinh nhật", "10/01/2027", "09/01/2027", "Bánh Thử A, Bánh Thử B"]),
	"dat_som_tet": ("vgb_dat_som_tet", ["Lan Anh"]),
}


def _chay(ma, tra, dong_y=True, wa_tra=None):
	"""Một dòng chờ của kịch bản `ma`, Zalo trả `tra`. Trả (Moi, các lần gọi Graph)."""
	g = k653.Graph(**({"tra": wa_tra} if wa_tra else {}))
	rows = [D(name="T1", khach="KH-1", hoa_don="", diem=0, khoa=ma + ":KH-1:2026", trang_thai="Chờ gửi")]
	m = Moi(_cau(ma, ctkm="", mau_tham_so=TS), rows, {"KH-1": _hs(dong_y=dong_y, sdt="84900000333")}, [tra])
	with um.patch.object(zk, "_gia_tri_" + ma, lambda row, kh: (dict(GT[ma]), "")), \
			um.patch.object(kk, "gui_du_phong", lambda c, *a: GUI_THAT(dict(k653.CFG), *a)):
		k653._chay(g, lambda: m.chay(zk.gui_hang_doi))
	return m, g.goi


@ca("v1271 THUẦN ba mẫu còn thiếu: đúng tên, đúng thứ tự ô; hai tin mời mua có nút Ngừng nhận ưu đãi, tin ngày sinh thì không; thiếu ô thì không gửi")
def _thuan():
	for ma, (ten, o) in THAN.items():
		t, comp = kk.tham_so_wa(ma, GT[ma])
		la(ma, (t, [p["text"] for p in comp[0]["parameters"]]), (ten, o))
		la(ma + " nút", comp[1:], [] if ma == "them_ngay_sinh" else [
			{"type": "button", "sub_type": "quick_reply", "index": "1", "parameters": [{"type": "payload", "payload": wa.NUT_NGUNG}]}])
	la("chưa có bánh gợi ý thì không gửi", kk.tham_so_wa("nhac_sinh_nhat", dict(GT["nhac_sinh_nhat"], goi_y_banh=""))[0], "")


@ca("v1271 mọi kịch bản gửi khách đều có đường WhatsApp: kèm voucher đi mẫu ưu đãi, còn lại phải nằm trong danh sách chăm sóc")
def _du():
	la("kịch bản không voucher", sorted(k["ma"] for k in zk.KICH_BAN if not k["km"]), sorted(zk.CHAM_SOC_WA))


@ca("v1271 Zalo từ chối riêng khách thì ba tin gửi WhatsApp, ghi Đã gửi, phí 0; lỗi cả lượt thì không gửi WhatsApp")
def _gui():
	for ma, (ten, _o) in THAN.items():
		m, goi = _chay(ma, {"error": -118, "message": "Zalo account not existed"})
		la(ma, (m.tt(), len(goi)), ({"T1": "Đã gửi"}, 1))
		la(ma + " đúng số, mẫu", (goi[0][2]["to"], goi[0][2]["template"]["name"]), ("84900000333", ten))
		v = [v for _d, n, v in m.sv if n == "T1" and v.get("trang_thai") == "Đã gửi"][0]
		la(ma + " phí, ghi rõ", (v["gia"], "WhatsApp" in v["loi"]), (0, True))
		m, goi = _chay(ma, {"error": -124, "message": "quota"})
		la(ma + " lỗi cả lượt", (goi, m.tt().get("T1") != "Đã gửi"), ([], True))
		m, goi = _chay(ma, {"error": 0, "data": {"msg_id": "1"}})
		la(ma + " Zalo gửi được thì thôi", (m.tt(), goi), ({"T1": "Đã gửi"}, []))


@ca("v1271 khách chưa đồng ý nhận tin: không gửi lời nhắc sinh nhật, lời mời hộp Tết qua WhatsApp; tin thiếu ngày sinh là việc của hồ sơ nên vẫn gửi")
def _dong_y():
	for ma in THAN:
		m, goi = _chay(ma, {"error": -118, "message": "x"}, dong_y=False)
		if ma == "them_ngay_sinh":
			la(ma, (len(goi), m.tt()), (1, {"T1": "Đã gửi"}))
			continue
		la(ma, (goi, m.tt()), ([], {"T1": "Lỗi"}))
		dung(ma + " ghi lý do", any("chưa đồng ý" in str(v.get("loi")) for _d, _n, v in m.sv))
