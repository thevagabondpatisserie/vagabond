"""v1168: gieo bộ lọc dùng chung cho màn Đơn hàng theo các bộ tiệm đang lưu trên Pancake, một lần.

Mỗi điểm bán đang mở ba bộ: giao sáng, giao chiều, tự lấy. Tên đã có thì để yên, kể cả bộ quản lý đã xoá."""


def execute():
	from vagabond import bo_loc_luu, diem_ban

	bo_loc_luu.gieo_don_hang([(d["ma"], d.get("ten_ngan") or d["ten"]) for d in diem_ban.ds() if d.get("bat") and d.get("quay")])
