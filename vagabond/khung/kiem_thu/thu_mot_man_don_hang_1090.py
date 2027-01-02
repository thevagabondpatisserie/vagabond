"""v1097 (anh Việt chọn phương án A ngày 27/12/2026): Vận đơn gộp vào màn Đơn hàng. Dữ liệu giả, không đụng site."""

import os
import subprocess

from vagabond import so_don_thuan as t
from vagabond.khung.kiem_thu.nen import ca, dung, la


@ca("v1097 nhóm việc: mỗi dòng đúng một nhóm; đang trên đường thắng chờ trả tiền; khách ra điểm lấy không thành Đang giao")
def _nhom():
	def n(tt, vdo=None, **k):
		return t.nhom_viec(dict({"tt": tt, "nguon": "web", "vdo": vdo}, **k))

	la("theo trạng thái chung", [n(x) for x in ("da_huy", "da_giao", "can_xu", "cho_tt", "cho_giao")], ["huy", "xong", "xu", "tra", "gan"])
	la("đã có người giao là Đang giao", n("cho_giao", {"trang_thai": "Chờ giao", "shipper": "a@vi-du.test"}), "dang")
	la("đang đi thì không đòi tiền trước", n("cho_tt", {"trang_thai": "Đang giao"}), "dang")
	la("mới chọn hãng xe, chưa đặt được chuyến", n("cho_giao", {"trang_thai": "Chờ giao", "kenh": "Ahamove"}), "gan")
	la("khách mới hẹn tự lấy thì Sales còn phải phân công (v1134)", [n("cho_giao", v, tu_lay=1) for v in (None, {"trang_thai": "Chờ giao", "kenh": "Khách tự lấy"})], ["gan", "gan"])
	la("nguồn không có vận đơn để phân công", [n("cho_giao", None, tu_lay=1, nguon=x) for x in ("quay", "dat_truoc")], ["lay", "lay"])
	la("chờ khách lấy", n("cho_giao", {"trang_thai": "Chờ khách lấy"}), "lay")
	la("bánh đang chở ra điểm cho khách lấy", n("cho_giao", {"trang_thai": "Đang giao", "shipper": "a@vi-du.test", "diem_pickup": "TCV"}), "lay")
	la("đơn hỏng, huỷ thắng người giao còn ghi", [n(x, {"shipper": "a@vi-du.test"}) for x in ("can_xu", "da_giao", "da_huy")], ["xu", "xong", "huy"])
	la("web tại quầy đã gọi xe", n("cho_giao", None, nguon="quay", nhan_tt="Đã gọi xe"), "dang")
	dung("nhóm nào cũng có tên", {k for k, _ in t.NHOM} == {"xu", "tra", "gan", "lay", "dang", "xong", "huy"})


@ca("v1097 khối vận đơn: chỉ ô có giá trị, không mang ô lạ; đơn huỷ không vào bánh cần chuẩn bị")
def _khoi():
	la("gọn", t.khoi_van_don({"name": "VD-1", "shipper": "", "tien_thu_ho": 0, "lat": None, "kenh": "BE", "sdt": "0900000000"}), {"name": "VD-1", "kenh": "BE"})
	mon = [{"ma": "M", "ten": "Bánh A", "sl": 5}]
	la("tổng món", t.tong_mon([{"tt": "cho_giao", "mon": mon, "nguon": "web"}, {"tt": "da_huy", "mon": mon, "nguon": "web"}])[0]["sl"], 5)


@ca("v1097 nạp cả màn: nút việc kế tiếp, phân công, gọi xe, khách đã lấy, gộp chuyến, quyền từng vai, Vận đơn cũ chuyển sang, khung máy tính (hanh_vi/mot_man_don_hang_1090.js)")
def _man():
	r = subprocess.run(["node", os.path.join(os.path.dirname(__file__), "hanh_vi", "mot_man_don_hang_1090.js")],
		capture_output=True, text=True, timeout=120)
	la(r.stdout[-2500:] + r.stderr[-800:], r.returncode, 0)
