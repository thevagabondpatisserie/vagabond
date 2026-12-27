"""Ca kiểm v978: lý do chờ xác nhận ghi đúng chuyện đã xảy ra; mục đồng ý lỡ tắt thì bật lại được.

Anh Việt 23/12/2026 thấy hàng chờ duyệt dài toàn "chấm ngoài vị trí" và "không đồng ý ghi mạng".
Điện thoại không lấy được định vị cũng bị ghi "ngoài vị trí" như người đứng xa. Lời đồng ý chỉ hỏi một
lần, lỡ tắt là mọi lượt sau đều chờ duyệt mà app không có chỗ bật lại. Dữ liệu giả.
"""

from types import SimpleNamespace
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import cham_cong as cc
from vagabond import tu_duyet_cham as td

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


@ca("v978 mục đồng ý đang tắt: chỉ kể mục mà cài đặt đang cần; chưa trả lời lời đồng ý thì rỗng; đơn cũ giữ câu lý do cũ")
def _tat():
	cd = {"chup_anh": 1, "kiem": "wifi_dinh_vi", "chi_thiet_bi": 1}
	la("đủ ba", cc.dong_y_tat(DY, cd), [])
	la("tắt hai", cc.dong_y_tat({"anh": 1, "vi_tri": 0, "thiet_bi": 0}, cd), ["vi_tri", "thiet_bi"])
	la("cài đặt không cần ảnh, thiết bị", cc.dong_y_tat({"anh": 0, "vi_tri": 0, "thiet_bi": 0}, {"chup_anh": 0, "kiem": "wifi", "chi_thiet_bi": 0}), ["vi_tri"])
	la("chưa hỏi", (cc.dong_y_tat(None, cd), cc.dong_y_tat({}, cd)), ([], []))
	k = _k(ip="", dy={"anh": 1, "vi_tri": 0, "thiet_bi": 0})
	la("điều kiện của lượt cũ giữ câu cũ", (k["chan"], k["cho_duyet"], k["ly_do_duyet"]), ("", 1, "không đồng ý ghi mạng, không đồng ý đăng ký thiết bị"))


@ca("v1101 hộp nhắc lúc vào app: ai tắt mục ghi vị trí vẫn được nhắc mục đó; bấm Đồng ý chỉ bật đúng mục đã bấm, không tắt hay bật thay mục khác")
def _nhac_moi_lan():
	cd = {"chup_anh": 1, "kiem": "wifi", "chi_thiet_bi": 1}
	tat = {"phien_ban": "x", "luc": "cũ", "anh": 0, "vi_tri": 0, "thiet_bi": 0}
	la("đang tắt vị trí", cc.nhac_dong_y(dict(DY, vi_tri=0), cd), {"hoi_vi_tri": 0, "dong_y_tat": ["vi_tri"]})
	la("đủ", cc.nhac_dong_y(DY, cd), {"hoi_vi_tri": 1, "dong_y_tat": []})
	la("chưa đọc lời đồng ý", cc.nhac_dong_y(None, cd), {"hoi_vi_tri": 1, "dong_y_tat": []})
	la("chỉ bật mục đã bấm", cc.them_dong_y(tat, ["vi_tri"], "mới"), {"phien_ban": "x", "luc": "mới", "anh": 0, "vi_tri": 1, "thiet_bi": 0})
	la("không tắt mục đang bật", cc.them_dong_y(DY, ["anh"], "mới"), dict(DY, luc="mới"))
	la("bản gốc giữ nguyên", tat["vi_tri"], 0)


@ca("v1101 chưa đồng ý đủ thì KHÔNG ghi Vào ca, Ra ca: máy chủ chặn trước mọi lần ghi, câu nói đúng mục còn tắt và chỗ bật; đủ rồi thì đi tiếp")
def _chan_cham():
	class Chan(Exception):
		pass

	class DiTiep(Exception):
		pass

	def nem(m, *a, **k):
		raise Chan(m)

	def di_tiep(*a, **k):
		raise DiTiep()
	cd = {"chup_anh": 1, "kiem": "wifi", "chi_thiet_bi": 1}
	hs = SimpleNamespace(nhan_vien="NV-GIA", ho_ten="Người Giả", bo_phan="BP")

	def bam(dy, vua=()):
		with patch.object(cc.frappe, "throw", nem), patch.object(cc.frappe, "get_all", lambda *a, **k: list(vua)), \
				patch.object(cc, "dong_lich", lambda *a: []), patch.object(cc, "bien_nhan_lap", lambda v, bg: "lap"), \
				patch.object(cc, "chon_ca_cham", di_tiep):
			try:
				return cc._cham(hs, dy, cd, "t" * 30, None, None, None, "Máy", bay_gio="2026-12-28 06:00:00")
			except (Chan, DiTiep) as e:
				return str(e) or "đi tiếp"
	for k, chu in (("anh", "chụp ảnh khuôn mặt"), ("vi_tri", "ghi vị trí và địa chỉ mạng"), ("thiet_bi", "đăng ký thiết bị")):
		cau = bam(dict(DY, **{k: 0}))
		dung("chặn khi tắt " + k, chu in cau and "Xem lại lựa chọn" in cau)
	la("đủ thì đi tiếp", bam(DY), "đi tiếp")
	la("bấm lặp trong 60 giây vẫn trả lượt vừa ghi", bam(dict(DY, vi_tri=0), [{"name": "x"}]), "lap")
	k = _k(ip="", dy={"anh": 1, "vi_tri": 0, "thiet_bi": 0}, chi_thiet_bi=1)
	cach = [x["cach"] for x in k["dk"] if "chưa đồng ý" in x.get("cach", "")]
	dung("chỉ dẫn từng điều kiện không còn hứa chờ quản lý xác nhận", len(cach) == 3 and all("bật lại mới chấm được" in x for x in cach))
	la("không thiếu thì không có câu chặn", cc.cau_thieu_dong_y([]), "")


LD = "không đúng Wifi công ty, điện thoại không lấy được định vị"
B = {"ma": "b", "ten": "Điểm B", "ip": ["198.51.100.8"], "vi_do": 10.9000, "kinh_do": 106.7000, "ban_kinh": 100, "hoat_dong": 1}


def _luot(**k):
	return dict({"nhan_vien": "NV1", "ip": "198.51.100.4", "vi_do": 0.0, "kinh_do": 0.0, "anh": "/x.jpg", "ly_do_xac_nhan": LD}, **k)


def _cd(**k):
	c = cc.lay_cai_dat({})
	c.update(dict({"kiem": "wifi_dinh_vi", "ngoai_vi_tri_cho_duyet": 1, "chi_thiet_bi": 1, "chup_anh": 1}, **k))
	return c


@ca("v978 tự duyệt: mạng lúc bấm nay đã khai cho điểm làm, đúng điện thoại, có ảnh thì duyệt và ghi rõ vì sao; ghim đã dời về đúng chỗ thì đúng vị trí cũng đủ")
def _tu_duyet_duoc():
	la("đúng Wifi", td.xet(_cd(), [A], _luot(), "dung", False), "đúng Wifi Điểm A, đúng điện thoại đã đăng ký, có ảnh")
	la("đúng vị trí, mạng 4G", td.xet(_cd(), [A], _luot(ip="192.0.2.9", vi_do=10.8001, kinh_do=106.67), "dung", False),
		"đúng vị trí Điểm A, đúng điện thoại đã đăng ký, có ảnh")
	la("cài đặt không cần ảnh, thiết bị", td.xet(_cd(chup_anh=0, chi_thiet_bi=0), [A], _luot(anh=None), "moi", False), "đúng Wifi Điểm A")
	la("trong nhà định vị trôi vài trăm mét vẫn duyệt", bool(td.xet(_cd(), [A], _luot(vi_do=10.805, kinh_do=106.67), "dung", False)), True)


@ca("v978 KHÔNG tự duyệt khi thiếu một bằng chứng: mạng lạ, mạng của điểm khác, máy chưa duyệt, thiếu ảnh, không đồng ý ghi dữ liệu, điện thoại dùng chung, định vị ở nơi khác hẳn")
def _khong_tu_duyet():
	def k(cd=None, diem=None, tb="dung", chung=False, **l):
		return td.xet(cd or _cd(), diem or [A], _luot(**l), tb, chung)
	la("ca nền đạt", bool(k()), True)
	la("mạng lạ, không định vị", k(ip="192.0.2.9"), "")
	la("không ghi mạng", k(ip=""), "")
	la("mạng của điểm khác mà ca chỉ chấm ở A", k(ip="198.51.100.8"), "")
	la("máy chờ duyệt, bị từ chối, lạ", [k(tb=x) for x in ("cho", "tu_choi", "moi", "dau")], [""] * 4)
	la("thiếu ảnh", k(anh=None), "")
	for ld in ("không đồng ý ghi mạng, không đồng ý đăng ký thiết bị", LD + ", không đồng ý đăng ký thiết bị", "không đồng ý chụp ảnh"):
		la(ld, k(ly_do_xac_nhan=ld), "")
	la("điện thoại chấm cho hai người", k(chung=True), "")
	la("mạng khớp mà định vị cách hơn 2 km", k(vi_do=10.82, kinh_do=106.67), "")
	la("định vị xa điểm A nhưng đứng đúng điểm B được chấm", bool(k(diem=[A, B], ip="198.51.100.8", vi_do=10.9, kinh_do=106.7)), True)
	la("không có điểm nào", td.xet(_cd(), [], _luot(), "dung", False), "")


@ca("v978 đồng nghiệp cùng mạng: đếm người khác đứng đúng điểm, không đếm chính mình; mạng cũng gặp ở ngoài điểm (4G) thì không kể")
def _dong_nghiep():
	l = _luot(ip="192.0.2.9")
	def x(nv, vd=10.8, kd=106.67, ip="192.0.2.9"):
		return {"nhan_vien": nv, "ip": ip, "vi_do": vd, "kinh_do": kd}
	la("hai người", td.dong_nghiep_cung_mang(l, [x("NV1"), x("NV2"), x("NV2"), x("NV3"), x("NV4", ip="192.0.2.1"), x("NV5", 0, 0)], [A]), (2, "Điểm A"))
	la("gặp ngoài điểm", td.dong_nghiep_cung_mang(l, [x("NV2"), x("NV3"), x("NV4", 10.85)], [A]), (0, ""))
	la("chỉ có mình", td.dong_nghiep_cung_mang(l, [x("NV1")], [A]), (0, ""))
	la("lượt không ghi mạng", td.dong_nghiep_cung_mang(_luot(ip=""), [x("NV2", ip="")], [A]), (0, ""))


@ca("v978 bằng chứng trên đơn: chip nói đúng từng thứ, không lộ địa chỉ mạng; câu gợi ý chỉ hiện khi có việc làm được")
def _bang_chung():
	def b(cung=(0, ""), gy=False, tb="dung", chung=False, cd=None, **l):
		r = td.bang_chung(cd or _cd(), [A], _luot(**l), tb, chung, cung, gy)
		dung("không lộ địa chỉ mạng", "198.51" not in str(r) and "192.0.2" not in str(r))
		dung("chip gọn", all(len(x["chu"]) <= 16 for x in r["chip"]))
		return [x["chu"] for x in r["chip"]], r
	la("đủ", b()[0], ["Đúng Wifi tiệm", "Không định vị", "Đúng điện thoại", "Có ảnh"])
	c, r = b(cung=(3, "Điểm A"), gy=True, ip="192.0.2.9")
	la("Wifi lạ", c[0], "Wifi lạ")
	dung("đồng nghiệp và việc làm được", r["goi_y"].startswith("3 đồng nghiệp đứng đúng Điểm A") and "Thêm mạng này" in r["goi_y"])
	dung("chưa đủ người thì không bảo thêm mạng", "Thêm mạng này" not in b(cung=(1, "Điểm A"), ip="192.0.2.9")[1]["goi_y"])
	la("lý do cũ nói không đúng Wifi mà nay đã khai thì giải thích, không để chip và lý do trái nhau", b(cung=(3, "Điểm A"), gy=True)[1]["goi_y"],
		"Lúc chấm, mạng này chưa khai cho Điểm A; nay đã khai nên là đúng Wifi tiệm.")
	la("đứng xa", b(ip="192.0.2.9", vi_do=10.82, kinh_do=106.67)[0][:2], ["Wifi lạ", "Cách 2,2 km"])
	dung("mạng khớp, định vị nơi khác: câu đỏ", "định vị ở nơi khác" in b(vi_do=10.82, kinh_do=106.67)[1]["canh_bao"])
	c, r = b(chung=True)
	dung("máy dùng chung: chip và câu đỏ", "Máy dùng chung" in c and "người khác" in r["canh_bao"])
	c, r = b(ip="", ly_do_xac_nhan="không đồng ý ghi mạng", tb="moi", anh=None)
	la("không đồng ý", c, ["Không ghi mạng", "Không định vị", "Máy chưa duyệt", "Không ảnh"])
	dung("chỉ đường bật lại", "Xem lại lựa chọn" in r["goi_y"])


@ca("v978 nối dây: đổi Điểm làm thì xét lại ngay, sửa ô khác thì không; việc nền 08:05 mỗi sáng")
def _noi_day():
	import os
	from unittest.mock import patch
	goi = []
	with patch.object(cc.frappe, "db", create=True), patch.object(cc, "_ban_cd", lambda: 1), patch.object(cc, "_ghi_nk_cd", lambda a, b: None), \
			patch.object(td, "xep_chay", lambda: goi.append(1)):
		cc._ghi_cd({"diem": [A], "chup_anh": 1}, {"diem": [A], "chup_anh": 0})
		la("sửa ô khác", len(goi), 0)
		cc._ghi_cd({"diem": [A]}, {"diem": [dict(A, ip=A["ip"] + ["192.0.2.9"])]})
		la("thêm mạng", len(goi), 1)
	hk = open(os.path.join(os.path.dirname(cc.__file__), "hooks.py"), encoding="utf-8").read()
	dung("lịch 08:05", '"5 8 * * *", []).append("vagabond.tu_duyet_cham.chay")' in hk)


@ca("v978 bắt buộc Wifi tiệm (anh Việt chốt 23/12/2026): đứng đúng tiệm mà dùng 4G thì chờ duyệt, không tự duyệt; đúng Wifi thì xong ngay; tắt chờ duyệt thì chặn")
def _bat_wifi():
	o = {"vd": 10.8001, "kd": 106.67, "kiem": "wifi"}
	k = _k(**o)
	la("4G ở đúng tiệm", (k["cho_duyet"], k["chan"], k["ly_do_duyet"]), (1, "", "không đúng Wifi công ty"))
	la("đúng Wifi", _k(ip="198.51.100.4", kiem="wifi")["cho_duyet"], 0)
	la("tắt chờ duyệt", _k(ngoai_vi_tri_cho_duyet=0, **o)["chan"], cc.CAU_CHAN_WIFI)
	l = _luot(ip="192.0.2.9", vi_do=10.8001, kinh_do=106.67, ly_do_xac_nhan="không đúng Wifi công ty")
	la("hệ thống không tự duyệt vì định vị", td.xet(_cd(kiem="wifi"), [A], l, "dung", False), "")
	b = td.bang_chung(_cd(kiem="wifi"), [A], l, "dung", False, (0, ""), False)
	la("người duyệt vẫn thấy định vị", [x["chu"] for x in b["chip"]][:2], ["Wifi lạ", "Đúng vị trí"])


@ca("v978 gợi ý Thêm mạng: mạng cũ im hẳn thì gợi ý; vài người dùng 4G trong khi Wifi tiệm vẫn chạy thì không gợi ý")
def _goi_y_4g():
	def x(nv, gio, ip):
		return {"nhan_vien": nv, "ip": ip, "vi_do": 10.8, "kinh_do": 106.67, "luc": "2026-12-20 %s:00" % gio}
	moi = [x("NV1", "08:00", "192.0.2.9"), x("NV2", "09:00", "192.0.2.9"), x("NV1", "17:00", "192.0.2.9")]
	cu = "198.51.100.4"
	la("đổi thật: mạng cũ chỉ có trước đó", [g["loai"] for g in cc.soat_diem([A], moi + [x("NV%d" % i, "07:0%d" % i, cu) for i in range(5)])], ["mang_moi"])
	la("Wifi tiệm vẫn chạy", cc.soat_diem([A], moi + [x("NV%d" % i, "1%d:00" % i, cu) for i in range(3)]), [])
	la("một lượt mạng cũ lẻ loi không che lần đổi thật", len(cc.soat_diem([A], moi + [x("NV3", "10:00", cu)])), 1)
