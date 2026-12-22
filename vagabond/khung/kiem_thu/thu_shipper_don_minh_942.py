"""v942 (anh Việt 22/12/2026): nhân viên giao hàng chỉ mở được đơn của mình, và màn Chấm công
tự nói đang đăng nhập tài khoản ai. Phần mở thật qua frappe.client nằm ở ca bench cùng số;
phần màn Chấm công ở hanh_vi/cham_cong_703.js. Dữ liệu giả."""

from vagabond import van_don_quyen as Q
from vagabond.khung.kiem_thu.nen import ca, la

TOI = "giao1@example.com"
NGOAI = ("Ahamove", "GreenSM", "Grab", "BE", "Lalamove")


def _don(**k):
	d = {"shipper": "", "trang_thai": "Chờ giao", "kenh": "Shipper nội bộ"}
	d.update(k)
	return d


@ca("v942 chỉ người giữ riêng việc giao hàng mới bị thu hẹp; kiêm bán hàng thì thấy đủ")
def _ai():
	la("shipper", Q.chi_shipper(True, False), True)
	la("shipper kiêm Sales", Q.chi_shipper(True, {"Sales User"}), False)
	la("Sales", Q.chi_shipper(False, {"Sales User"}), False)
	la("kế toán", Q.chi_shipper(False, set()), False)


@ca("v942 đơn của mình mở được ở mọi trạng thái, đơn người khác thì không")
def _cua_ai():
	for tt in ("Chờ giao", "Đang giao", "Đã giao", "Huỷ", "Không giao được"):
		la("của mình " + tt, Q.don_duoc_mo(_don(shipper=TOI, trang_thai=tt), TOI, NGOAI), True)
		la("người khác " + tt, Q.don_duoc_mo(_don(shipper="giao2@example.com", trang_thai=tt), TOI, NGOAI), False)


@ca("v942 đơn chưa ai nhận: đơn nội bộ còn chờ thì mở để bấm Nhận đơn; đã giao, đã huỷ, đơn gọi hãng xe thì không")
def _chua_ai():
	la("chờ giao", Q.don_duoc_mo(_don(shipper=None), TOI, NGOAI), True)
	la("vừa bỏ hàng xuống quầy", Q.don_duoc_mo(_don(trang_thai="Chờ khách lấy", kenh="Khách tự lấy"), TOI, NGOAI), True)
	la("đã giao", Q.don_duoc_mo(_don(trang_thai="Đã giao"), TOI, NGOAI), False)
	la("huỷ", Q.don_duoc_mo(_don(trang_thai="Huỷ"), TOI, NGOAI), False)
	la("hãng xe", Q.don_duoc_mo(_don(kenh="Ahamove", trang_thai="Đang giao"), TOI, NGOAI), False)
