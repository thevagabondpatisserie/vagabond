# -*- coding: utf-8 -*-
"""v1042 (anh Việt 25/12/2026): hộp Tết trên tab In season.

Ca chốt:
  - hộp Tết mượn lịch nhận của loại Panettone thì dòng lịch và câu từ chối đơn gọi đúng tên hộp,
    mùa Giáng sinh vẫn gọi Panettone, Bûche như cũ;
  - bánh mùa trước do đồng bộ đơn tự kéo vào bảng thì không lên web; món đã khai số làm hay
    ô của web mà bán hết thì vẫn hiện "Tạm hết".
Trang Vue chạy thật kiểm ở ca DOM T1042 trong cong_cu/kiem_web_vue_dom.cjs. Dữ liệu GIẢ."""
import datetime

from vagabond.khung.kiem_thu.nen import ca, gia_lap, la

gia_lap()

from vagabond import in_san_web as s  # noqa: E402
from vagabond import mua_vu_web as w  # noqa: E402

LUAT = {"panettone": {"truoc": 3, "thu": [2, 4, 6]}, "buche": {"truoc": 2, "thu": None}}


def _dong(*ds):
	return [{"ten": ten, "loai": loai} for ten, loai in ds]


@ca("v1042 tên khách đọc của loại: hộp mượn lịch thì gọi tên hộp, mùa có bánh đúng loại thì giữ tên loại")
def _():
	la("hộp Tết", w.ten_loai_mua(_dong(("Hộp Thử", "Panettone"))), {"panettone": "Hộp Thử"})
	la("hai size một hộp chỉ gọi một lần", w.ten_loai_mua(_dong(("Hộp Thử", "Panettone"), ("Hộp  Thử", "panettone"))), {"panettone": "Hộp Thử"})
	la("hai hộp", w.ten_loai_mua(_dong(("Hộp A", "Panettone"), ("Hộp B", "Panettone")))["panettone"], "Hộp A và Hộp B")
	la("ba hộp", w.ten_loai_mua(_dong(("A", "Panettone"), ("B", "Panettone"), ("C", "Panettone")))["panettone"], "Bánh theo mùa")
	la("mùa Giáng sinh, tên món gõ không dấu", w.ten_loai_mua(_dong(("Classic Panettone", "Panettone"), ("Saigonettone", "Panettone"), ("Bánh Ours Buche", "Bûche"), ("Khác", "Khác"))),
		{"panettone": "Panettone", "buche": "Bûche"})
	la("không có loại", (w.ten_loai_mua(_dong(("X", ""))), w.ten_loai_mua(None)), ({}, {}))


@ca("v1042 dòng lịch của bản in sẵn và câu từ chối ngày sai cùng gọi tên hộp Tết, không còn chữ Panettone")
def _():
	d = {"luat": LUAT, "ten_loai": {"panettone": "Hộp Thử"}, "nhom": [{"ten": "Hộp Thử", "loai": "panettone", "sizes": []}]}
	la("bản in sẵn", s.luat_tab_mua(d, s._chu({"nhan": {}})), "Hộp Thử: nhận thứ 2, thứ 4, thứ 6, đặt trước ít nhất 3 ngày")
	mua = {"loai_theo_ma": {"H1": "panettone"}, "luat": LUAT, "den_ngay": datetime.date(2027, 2, 1), "ten_loai": {"panettone": "Hộp Thử"}}
	kq = w.xet_don([{"variation_id": "H1", "quantity": 1}], datetime.date(2027, 1, 5), datetime.date(2026, 12, 25), mua)
	la("câu từ chối", (kq["ly_do"], kq["nhac"][0].startswith("Hộp Thử chỉ nhận thứ 2"), "Panettone" in kq["nhac"][0]), ("ngay_mua_vu", True, False))


@ca("v1042 dòng máy tự kéo từ đơn mùa trước không lên web; món đã khai mà bán hết vẫn hiện")
def _():
	bang = [({}, False), ({"san_xuat": 0, "nha_in_giao": None, "nhom_web": " ", "loai_web": ""}, False), ({"da_dat": 4, "don_khac": 2}, False),
		({"san_xuat": 5, "da_dat": 5}, True), ({"nha_in_giao": 9}, True), ({"nhom_web": "Hộp Thử"}, True)]
	for dong, mong in bang:
		la(str(dong), w.co_ban_tren_web(dong), mong)
	la("có loại Panettone, Bûche", w.co_ban_tren_web({}, False, "buche"), True)
	la("hộp có định mức ruột", w.co_ban_tren_web({}, True), True)
