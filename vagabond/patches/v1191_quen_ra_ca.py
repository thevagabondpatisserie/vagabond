"""v1191: gỡ điểm 0 oan của người quên bấm Ra ca. Trước bản này máy tự chấm bằng phiếu đang còn lúc máy chạy, nên tính cả phiếu
lập sau giờ họ hết ca. Chỉ đụng dòng máy tự ghi, quản lý chưa xét, chưa chấm. Chạy lại không đổi gì thêm."""


def execute():
	from vagabond import viec_he_thong

	viec_he_thong.go_tinh_oan()
