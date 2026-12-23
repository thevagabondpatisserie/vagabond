"""Ca kiểm v978: lý do chờ xác nhận ghi đúng chuyện đã xảy ra; mục đồng ý lỡ tắt thì bật lại được.

Anh Việt 23/12/2026 thấy hàng chờ duyệt dài toàn "chấm ngoài vị trí" và "không đồng ý ghi mạng".
Điện thoại không lấy được định vị cũng bị ghi "ngoài vị trí" như người đứng xa. Lời đồng ý chỉ hỏi một
lần, lỡ tắt là mọi lượt sau đều chờ duyệt mà app không có chỗ bật lại. Dữ liệu giả.
"""

from vagabond.khung.kiem_thu.nen import ca, la
from vagabond import cham_cong as cc

A = {"ma": "a", "ten": "Điểm A", "ip": ["198.51.100.4"], "vi_do": 10.8000, "kinh_do": 106.6700, "ban_kinh": 100, "hoat_dong": 1}
DY = {"anh": 1, "vi_tri": 1, "thiet_bi": 1}


def _k(ip="192.0.2.9", vd=None, kd=None, diem=None, dy=DY, **cd):
	c = cc.lay_cai_dat({})
	c.update(dict({"kiem": "wifi_dinh_vi", "ngoai_vi_tri_cho_duyet": 1, "chi_thiet_bi": 1}, **cd))
	return cc.kiem_dieu_kien(c, diem or [A], ip, vd, kd, "dung", dy)


@ca("v978 lý do chờ xác nhận: không lấy được định vị, đứng xa bao nhiêu, điểm chưa khai vị trí là ba câu khác nhau; đúng một trong hai thì không chờ")
def _ly_do():
	k = _k()
	la("không có định vị", (k["cho_duyet"], k["chan"], k["ly_do_duyet"]), (1, "", "không đúng Wifi công ty, điện thoại không lấy được định vị"))
	la("đứng xa, tính theo mét", _k(vd=10.8018, kd=106.67)["ly_do_duyet"], "không đúng Wifi công ty, đứng cách Điểm A khoảng 200 m")
	la("đứng xa, tính theo km", _k(vd=10.82, kd=106.67)["ly_do_duyet"], "không đúng Wifi công ty, đứng cách Điểm A khoảng 2,2 km")
	chua = dict(A, vi_do=None, kinh_do=None)
	la("điểm chưa khai vị trí", _k(vd=10.8, kd=106.67, diem=[chua])["ly_do_duyet"], "không đúng Wifi công ty, điểm làm chưa khai vị trí")
	la("chỉ kiểm định vị thì không nói Wifi", _k(kiem="dinh_vi")["ly_do_duyet"], "điện thoại không lấy được định vị")
	la("chỉ kiểm Wifi thì không nói định vị", _k(kiem="wifi")["ly_do_duyet"], "không đúng Wifi công ty")
	la("đúng Wifi, không định vị", (_k(ip="198.51.100.4")["cho_duyet"], _k(ip="198.51.100.4")["ly_do_duyet"]), (0, ""))
	la("đúng vị trí, mạng khác", _k(vd=10.8001, kd=106.67)["cho_duyet"], 0)
	la("tắt chờ duyệt: vẫn chặn như cũ", (_k(ngoai_vi_tri_cho_duyet=0)["cho_duyet"], bool(_k(ngoai_vi_tri_cho_duyet=0)["chan"])), (0, True))


@ca("v978 khoảng cách đọc được: dưới 1 km ghi mét, từ đó ghi km dấu phẩy, không có 1000 m")
def _cach():
	la("các mốc", [cc.cach_chu(x) for x in (104.4, 994, 996, 1240, 12345)], ["104 m", "994 m", "1,0 km", "1,2 km", "12,3 km"])


@ca("v978 mục đồng ý đang tắt: chỉ kể mục mà cài đặt đang cần; chưa trả lời lời đồng ý thì rỗng; người không đồng ý vẫn chấm được và vẫn chờ xác nhận")
def _tat():
	cd = {"chup_anh": 1, "kiem": "wifi_dinh_vi", "chi_thiet_bi": 1}
	la("đủ ba", cc.dong_y_tat(DY, cd), [])
	la("tắt hai", cc.dong_y_tat({"anh": 1, "vi_tri": 0, "thiet_bi": 0}, cd), ["vi_tri", "thiet_bi"])
	la("cài đặt không cần ảnh, thiết bị", cc.dong_y_tat({"anh": 0, "vi_tri": 0, "thiet_bi": 0}, {"chup_anh": 0, "kiem": "wifi", "chi_thiet_bi": 0}), ["vi_tri"])
	la("chưa hỏi", (cc.dong_y_tat(None, cd), cc.dong_y_tat({}, cd)), ([], []))
	k = _k(ip="", dy={"anh": 1, "vi_tri": 0, "thiet_bi": 0})
	la("vẫn chấm được, lý do giữ câu cũ", (k["chan"], k["cho_duyet"], k["ly_do_duyet"]), ("", 1, "không đồng ý ghi mạng, không đồng ý đăng ký thiết bị"))
