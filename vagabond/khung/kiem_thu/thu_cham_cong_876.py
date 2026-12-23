"""Ca kiểm v876: mạng Wifi điểm làm đổi, ghim vị trí lệch, chip Wifi không doạ khi định vị cứu được.

Test chấm công 16/12/2026: nhà mạng đổi địa chỉ mạng của một điểm làm, máy vẫn giữ địa chỉ cũ nên
mọi lượt ở đó gạch đỏ Wifi; người nào điện thoại không lấy được định vị trong nhà thì rơi vào hàng chờ
duyệt "chấm ngoài vị trí". Ở một điểm khác ghim vị trí đặt lệch xa nên chỉ còn Wifi cứu. Máy đọc lượt
chấm 7 ngày để gợi ý sửa, nút trên Cài đặt chỉ áp đúng gợi ý máy tính lại. Dữ liệu giả: địa chỉ mạng
dải tài liệu (192.0.2.x, 198.51.100.x, 203.0.113.x), toạ độ giả.
"""

import json
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import cham_cong as cc

GOC = Path(__file__).resolve().parents[3]

# Điểm A, điểm B cách nhau khoảng 3,3 km (toạ độ giả).
A = {"ma": "a", "ten": "Điểm A", "ip": ["198.51.100.4"], "vi_do": 10.8000, "kinh_do": 106.6700, "ban_kinh": 100, "hoat_dong": 1}
B = {"ma": "b", "ten": "Điểm B", "ip": ["203.0.113.9"], "vi_do": 10.7800, "kinh_do": 106.6950, "ban_kinh": 100, "hoat_dong": 1}
MANG_MOI = "192.0.2.44"


def _l(nv, ip, vd=None, kd=None):
	return {"nhan_vien": nv, "ip": ip, "vi_do": 0.0 if vd is None else vd, "kinh_do": 0.0 if kd is None else kd}


def _gan(d, dvd=0.0002, dkd=0.0001):
	"""Toạ độ cách điểm d vài chục mét."""
	return d["vi_do"] + dvd, d["kinh_do"] + dkd


@ca("v876 mạng đổi: nhiều người đúng vị trí điểm A mà mạng lạ thì gợi ý thêm mạng đó cho A; lượt không có định vị (cột lưu 0) không tính")
def _mang_moi():
	ds = [_l("NV1", MANG_MOI, *_gan(A)), _l("NV2", MANG_MOI, *_gan(A, -0.0003)), _l("NV3", MANG_MOI, *_gan(A, 0.0001, -0.0002)),
		_l("NV4", MANG_MOI)]
	g = cc.soat_diem([A, B], ds)
	la("một gợi ý mạng mới cho A", [(x["ma"], x["loai"], x["ip"], x["so_luot"], x["so_nguoi"]) for x in g], [("a", "mang_moi", MANG_MOI, 3, 3)])


@ca("v876 mạng đổi: không gợi ý khi chỉ một người, dưới 3 lượt, mạng đã thuộc điểm khác, hoặc mạng từng gặp ở ngoài mọi điểm (4G, mạng nhà)")
def _mang_moi_khong():
	mot = [_l("NV1", MANG_MOI, *_gan(A))] * 4
	la("một người", cc.soat_diem([A, B], mot), [])
	hai_luot = [_l("NV1", MANG_MOI, *_gan(A)), _l("NV2", MANG_MOI, *_gan(A))]
	la("hai lượt", cc.soat_diem([A, B], hai_luot), [])
	cua_b = [_l("NV%d" % i, "203.0.113.9", *_gan(A)) for i in range(4)]
	la("mạng của B đứng ở A không gợi ý cho A", cc.soat_diem([A, B], cua_b), [])
	xa = [_l("NV%d" % i, MANG_MOI, *_gan(A)) for i in range(4)] + [_l("NV9", MANG_MOI, 10.9, 106.9)]
	la("mạng từng gặp ở xa", cc.soat_diem([A, B], xa), [])
	tat = dict(A, hoat_dong=0)
	la("điểm tắt không gợi ý", cc.soat_diem([tat, B], [_l("NV%d" % i, MANG_MOI, *_gan(A)) for i in range(4)]), [])


@ca("v876 ghim lệch: nhiều người vào đúng Wifi điểm B mà định vị tụ một chỗ cách ghim 1,2 km thì gợi ý dời ghim về chỗ tụ")
def _ghim_lech():
	# Chỗ tụ thật cách ghim B khoảng 1,2 km về phía bắc.
	vd, kd = B["vi_do"] + 0.0108, B["kinh_do"]
	ds = [_l("NV%d" % (i % 3), "203.0.113.9", vd + (i % 3) * 0.00005, kd - (i % 2) * 0.00005) for i in range(6)]
	ds += [_l("NV7", "203.0.113.9")]   # không có định vị: bỏ qua
	g = cc.soat_diem([A, B], ds)
	la("một gợi ý", [(x["ma"], x["loai"], x["so_luot"], x["so_nguoi"]) for x in g], [("b", "ghim_lech", 6, 3)])
	dung("toạ độ ở chỗ tụ", cc.khoang_cach(g[0]["vi_do"], g[0]["kinh_do"], vd, kd) < 20)
	dung("cách ghim khoảng 1,2 km", 1150 <= g[0]["cach_m"] <= 1250)


@ca("v876 ghim lệch: không gợi ý khi lượt rải rác (không tụ), khi phần lớn lượt đã trong bán kính, hay khi chỉ một người")
def _ghim_lech_khong():
	rai = [_l("NV%d" % i, "203.0.113.9", B["vi_do"] + 0.01 * (i + 1), B["kinh_do"] + 0.01 * (i % 2)) for i in range(6)]
	la("rải rác", cc.soat_diem([A, B], rai), [])
	vd, kd = B["vi_do"] + 0.0108, B["kinh_do"]
	lech = [_l("NV%d" % i, "203.0.113.9", vd, kd) for i in range(3)]
	dung_cho = [_l("NV%d" % i, "203.0.113.9", *_gan(B)) for i in range(4)]
	la("đa số đúng chỗ", cc.soat_diem([A, B], lech + dung_cho), [])
	la("một người", cc.soat_diem([A, B], [_l("NV1", "203.0.113.9", vd, kd)] * 5), [])
	# Codex PR 831: một người 4 lượt tụ một chỗ, người thứ hai 1 lượt ở chỗ khác xa: chỗ tụ chỉ một
	# điện thoại xác nhận, không được dời ghim theo đó.
	mot_tu = [_l("NV1", "203.0.113.9", vd, kd)] * 4 + [_l("NV2", "203.0.113.9", vd + 0.02, kd + 0.02)]
	la("chỗ tụ chỉ một người", cc.soat_diem([A, B], mot_tu), [])
	# Chỗ tụ có hai người, đủ 3 lượt trong cụm (người thứ ba ở xa không đếm): vẫn gợi ý, số đếm theo cụm.
	hai_tu = [_l("NV1", "203.0.113.9", vd, kd)] * 3 + [_l("NV2", "203.0.113.9", vd, kd + 0.00005)] * 2
	g = cc.soat_diem([A, B], hai_tu + [_l("NV3", "203.0.113.9", vd + 0.02, kd)])
	la("cụm hai người", [(x["loai"], x["so_luot"], x["so_nguoi"]) for x in g], [("ghim_lech", 5, 2)])


@ca("v876 áp gợi ý: thêm mạng giữ mạng cũ, tối đa 10, không trùng; dời ghim chỉ đổi toạ độ; điểm đã bị xoá thì báo; khối gốc không bị đổi")
def _ap():
	tho = {"diem": [json.loads(json.dumps(A)), json.loads(json.dumps(B))], "kiem": "wifi_dinh_vi"}
	loi, moi = cc.ap_goi_y(tho, {"ma": "a", "loai": "mang_moi", "ip": MANG_MOI})
	la("thêm mạng", (loi, moi["diem"][0]["ip"], moi["diem"][1]["ip"], moi["kiem"]), ("", ["198.51.100.4", MANG_MOI], ["203.0.113.9"], "wifi_dinh_vi"))
	la("khối gốc giữ nguyên", tho["diem"][0]["ip"], ["198.51.100.4"])
	_, lai = cc.ap_goi_y(moi, {"ma": "a", "loai": "mang_moi", "ip": MANG_MOI})
	la("bấm lại không trùng", lai["diem"][0]["ip"], ["198.51.100.4", MANG_MOI])
	day = {"diem": [dict(A, ip=["192.0.2.%d" % i for i in range(10)])]}
	_, d = cc.ap_goi_y(day, {"ma": "a", "loai": "mang_moi", "ip": MANG_MOI})
	la("tối đa 10, bỏ cũ nhất", (len(d["diem"][0]["ip"]), d["diem"][0]["ip"][-1], "192.0.2.0" in d["diem"][0]["ip"]), (10, MANG_MOI, False))
	_, g = cc.ap_goi_y(tho, {"ma": "b", "loai": "ghim_lech", "vi_do": 10.7908, "kinh_do": 106.695})
	la("dời ghim", (g["diem"][1]["vi_do"], g["diem"][1]["kinh_do"], g["diem"][1]["ip"], g["diem"][1]["ban_kinh"]), (10.7908, 106.695, ["203.0.113.9"], 100))
	la("điểm không còn", cc.ap_goi_y(tho, {"ma": "z", "loai": "mang_moi", "ip": MANG_MOI})[0], "Điểm làm không còn trong cài đặt.")
	la("gợi ý sai loại", cc.ap_goi_y(tho, {"ma": "a", "loai": "khac"})[0], "Gợi ý không đúng.")


@ca("v876 kiểm điều kiện: Wifi + Định vị mà mạng lệch thì câu không bảo kết nối lại (định vị cứu được), lúc mở màn chip Wifi xám; chỉ Wifi thì vẫn câu cũ và đỏ")
def _cau_wifi():
	cd = cc.lay_cai_dat({})
	dy = {"anh": 1, "vi_tri": 1, "thiet_bi": 1}
	k = cc.kiem_dieu_kien(cd, [A], "192.0.2.99", None, None, "dung", dy)
	w = [x for x in k["dk"] if x["k"] == "wifi"][0]
	la("câu mạng lệch", (w["ok"], w["cach"]), (0, cc.CAU_MANG_LECH))
	dung("không bảo kết nối lại", "Kết nối rồi bấm lại" not in w["cach"])
	m = cc.dk_luc_mo_man(json.loads(json.dumps(k["dk"])))
	la("lúc mở màn: Wifi và vị trí xám", [(x["k"], x["ok"]) for x in m if x["k"] in ("wifi", "vi_tri")], [("wifi", None), ("vi_tri", None)])
	k2 = cc.kiem_dieu_kien(cd, [A], "192.0.2.99", *_gan(A), "dung", dy)
	la("đúng vị trí thì chấm được", (k2["chan"], k2["cho_duyet"], k2["diem"]), ("", 0, "a"))
	for cho, cau in ((0, cc.CAU_CHAN_WIFI), (1, cc.CAU_NOI_WIFI)):
		k3 = cc.kiem_dieu_kien(dict(cd, kiem="wifi", ngoai_vi_tri_cho_duyet=cho), [A], "192.0.2.99", None, None, "dung", dy)
		la("chỉ Wifi: câu theo cài đặt chặn hay chờ duyệt (v978)", [x["cach"] for x in k3["dk"] if x["k"] == "wifi"], [cau])
	la("chỉ Wifi: lúc mở màn vẫn đỏ", [x["ok"] for x in cc.dk_luc_mo_man(k3["dk"]) if x["k"] == "wifi"], [0])


@ca("v876 tin Zalo: tiêu đề và dòng nói điểm nào, mấy người, bấm nút nào; khoá cùng gợi ý thì trùng, khác mạng thì khác, không chứa địa chỉ mạng thô")
def _tin():
	g1 = {"ma": "a", "ten": "Điểm A", "loai": "mang_moi", "ip": MANG_MOI, "so_luot": 9, "so_nguoi": 4}
	td, dong = cc.soan_soat_diem(g1)
	la("tiêu đề mạng", td, "Điểm A: mạng Wifi có vẻ đã đổi")
	dung("dòng có số và nút", "9 lượt của 4 người" in dong[0] and "Thêm mạng này" in dong[1])
	dung("tin không có địa chỉ mạng", MANG_MOI not in td + " ".join(dong))
	g2 = {"ma": "b", "ten": "Điểm B", "loai": "ghim_lech", "vi_do": 10.7908, "kinh_do": 106.695, "cach_m": 1200, "so_luot": 6, "so_nguoi": 3}
	td2, dong2 = cc.soan_soat_diem(g2)
	la("tiêu đề ghim", td2, "Điểm B: ghim vị trí lệch khoảng 1200 m")
	dung("nút dời ghim", "Dời ghim về chỗ này" in dong2[1])
	k1 = cc.khoa_soat_diem(g1)
	la("khoá ổn định", k1, cc.khoa_soat_diem(dict(g1, so_luot=12)))
	dung("khác mạng khác khoá", k1 != cc.khoa_soat_diem(dict(g1, ip="192.0.2.45")))
	dung("khoá không chứa địa chỉ mạng", MANG_MOI not in k1)
	la("khoá ghim gộp chỗ tụ gần nhau", cc.khoa_soat_diem(g2), cc.khoa_soat_diem(dict(g2, vi_do=10.79081)))


@ca("v876 nối dây: hàm áp gợi ý có cửa ngõ, việc nền 08:15 đăng ký, mã tin có trong nhóm tin và bản trên Cài đặt trùng từng chữ")
def _noi_day():
	from vagabond import kenh_zalo, tin_gop
	la("mã tin", kenh_zalo.TIN["ns_diem_lech"][4], "tuyen_dung")
	la("nhóm tin", tin_gop.LOAI_CUA_MA["ns_diem_lech"], "v19")
	js = (GOC / "vagabond/public/js/cai_dat_loi_chung.js").read_text(encoding="utf-8")
	t = kenh_zalo.TIN["ns_diem_lech"]
	dung("bản trên Cài đặt trùng từng chữ", "ns_diem_lech: ['Nhân sự', '%s', '%s']" % (t[1], t[2]) in js)
	dung("nằm trong nhóm v19", "'ns_viec_danh_gia', 'ns_diem_lech']" in js)
	hk = (GOC / "vagabond/hooks.py").read_text(encoding="utf-8")
	dung("lịch 08:15", '"15 8 * * *", []).append("vagabond.cham_cong.bao_soat_diem")' in hk)
