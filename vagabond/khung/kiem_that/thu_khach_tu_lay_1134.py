"""v1134 ca TÍCH HỢP: khách đổi qua lại giữa giao tận nơi và tự lấy ở bước phân công, trên ERPNext thật.

Đối chiếu đơn nguồn tới số tiền phải trả lại, thu thêm; vận đơn theo đơn; không sinh bút toán, hoá đơn, phiếu thu
(H10.5: tiền chỉ ra khi Kế toán duyệt phiếu Chuyển lại tiền dư có sẵn). Dữ liệu giả, cách ly như thu_so_don_erp_965."""

import json
from unittest.mock import patch

from frappe.utils import flt

from vagabond import don_erp as E
from vagabond import so_don
from vagabond import sua_don as SD
from vagabond import van_don as vd
from vagabond.khung.kiem_that.nen import ca, khong_nem, la
from vagabond.khung.kiem_that.thu_so_don_erp_965 import CUA_HANG, NGAY, _banh, _canh, _keo, _len, _p, _so_sach, _vd, nem

DIEM = [dict(CUA_HANG, ten_ngan="KT965")]


def _dong(ma):
	with patch.object(so_don, "_ds_diem", lambda: DIEM):
		kq = khong_nem("mở màn Đơn hàng", lambda: so_don.danh_sach(NGAY, NGAY))
	return next((r for r in (kq or {}).get("rows") or [] if r.get("pancake_id") == ma), {})


def _tt(ma):
	v = _vd(ma)
	return v.cach_nhan, v.kenh, v.diem_pickup or "", v.trang_thai


@ca("v1134 thật: đơn hẹn tự lấy vào Cần phân công, gắn điểm mới sang Khách tự lấy; giao đổi sang tự lấy bỏ phí giao, ghi đúng số phải trả lại; đổi lại giao thì thu thêm, gỡ điểm; không chứng từ kế toán")
def _doi_qua_lai():
	ma = _banh(270000)
	with _canh():
		lay = _len(_p(ma, sdt="0900000966", tai_quay=1, dia_chi="", phi_giao=0, giam=0))
		giao = _len(_p(ma, giam=0))
		if not lay or not giao:
			return
		_keo()
		la("hẹn tự lấy: chưa tự xếp vào Khách tự lấy", (_tt(lay["ma"]), _dong(lay["ma"]).get("nhom"), _dong(lay["ma"]).get("tu_lay")),
			(("Tự lấy", "Khách tự lấy", "", "Chờ giao"), "gan", 1))
		khong_nem("gắn điểm lấy", lambda: vd.gan_shipper(_vd(lay["ma"]).name, diem="KT965"))
		_keo()
		la("gắn điểm xong mới sang Khách tự lấy, đồng bộ lại vẫn giữ", (_tt(lay["ma"]), _dong(lay["ma"]).get("nhom")), (("Tự lấy", "Khách tự lấy", "KT965", "Chờ khách lấy"), "lay"))
		khong_nem("bỏ điểm", lambda: vd.gan_shipper(_vd(lay["ma"]).name, bo_diem=1))
		la("bỏ điểm thì về Cần phân công, vẫn là hẹn tự lấy", (_dong(lay["ma"]).get("nhom"), _dong(lay["ma"]).get("tu_lay")), ("gan", 1))

		m = giao["ma"]
		khong_nem("khách trả đủ", lambda: E.ghi_da_tra(m, "chuyen_khoan", 570000))
		x = khong_nem("xem trước", lambda: SD.doi_tu_lay(m, "KT965", 1)) or {}
		la("đơn nguồn 2 bánh 270.000 cộng phí 30.000: bỏ phí, trả lại đúng 30.000", (x.get("tong_cu"), x.get("tong_moi"), x.get("da_tra"), x.get("chenh"), x.get("loi")),
			(570000, 540000, 570000, {"loai": "tra_du", "so": 30000}, []))
		la("xem trước chưa ghi gì", E.mo(m)["don"]["tien"]["tong"], 570000)
		nem("bản đã xem cũ thì không ghi", lambda: SD.doi_tu_lay(m, "KT965", 0, "2020-01-01 00:00:00"))
		nem("điểm lạ", lambda: SD.doi_tu_lay(m, "KHONGCO", 0))
		khong_nem("đổi sang tự lấy", lambda: SD.doi_tu_lay(m, "KT965", 0, x.get("phien_ban")))
		khong_nem("gắn điểm", lambda: vd.gan_shipper(_vd(m).name, diem="KT965"))
		_keo()
		d = E.mo(m)["don"]
		la("đơn: tự lấy, không phí giao, dấu trả lại, chưa có hoá đơn", (d["p"]["tu_lay"], d["tien"]["phi"], d["tien"]["tong"], d["tra_lai"]),
			(1, 0, 540000, {"so": 30000, "hoa_don": "", "hddt": "", "co_phieu": 0}))
		r = _dong(m)
		la("màn Đơn hàng: ô Khách tự lấy, nhắc trả lại, không thu gì", (r.get("nhom"), r.get("tra_lai"), flt(r.get("thu"))), ("lay", 30000, 0.0))
		la("vận đơn theo", _tt(m), ("Tự lấy", "Khách tự lấy", "KT965", "Chờ khách lấy"))
		la("bấm lại không đổi gì", SD.doi_tu_lay(m, "KT965", 1), {"doi": 0})

		t = SD.mo_sua_don(m)
		p = dict(t["p"], tai_quay=0, dia_chi="2 Đường Mới, Phường Mẫu", phi_giao=45000)
		kq = khong_nem("đổi lại giao tận nơi", lambda: SD.cap_nhat_don(m, json.dumps(p, default=str), t["sua"]["phien_ban"])) or {}
		la("thu thêm đúng 15.000, mời gửi mã QR", (kq.get("tong"), kq.get("chenh"), kq.get("gui_qr")), (585000, {"loai": "thu_them", "so": 15000}, 1))
		_keo()
		r = _dong(m)
		la("vận đơn gỡ điểm, về Cần phân công, thu đúng phần thiếu", (_tt(m), _vd(m).dia_chi, flt(_vd(m).tien_thu_ho), r.get("nhom"), r.get("tra_lai")),
			(("Giao tận nơi", "Shipper nội bộ", "", "Chờ giao"), "2 Đường Mới, Phường Mẫu", 15000.0, "gan", None))
		la("không bút toán, hoá đơn, phiếu thu", (_so_sach(m), _so_sach(lay["ma"])), ((0, 0, 0), (0, 0, 0)))
