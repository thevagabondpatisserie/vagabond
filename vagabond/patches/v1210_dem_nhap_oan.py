"""v1210: gỡ điểm 0 oan của việc Đếm phiếu nhập kho. Trước bản này việc giao cả cho người không có quyền nhập kho và không có
lối báo hàng chưa về. Chỉ đụng dòng máy tự ghi, quản lý chưa xét, chưa chấm. Chạy lại không đổi gì thêm."""


def execute():
	from vagabond import viec_he_thong

	viec_he_thong.go_dem_nhap_oan()
