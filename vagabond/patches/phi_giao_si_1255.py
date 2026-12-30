"""v1255: ghi sẵn mức 3.000.000 cho ô Đơn sỉ miễn phí giao từ, để lần lưu Cài đặt trên Desk không
biến ô chưa có giá trị thành 0 (mọi đơn sỉ miễn phí). Ô đã có giá trị thì giữ nguyên."""


def execute():
	from vagabond import si_phi_giao

	si_phi_giao.gieo_mac_dinh()
