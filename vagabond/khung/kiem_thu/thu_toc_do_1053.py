"""v1053 tốc độ đợt 2: trang chủ hỏi số một lần cho cả chuông và ô Việc cần làm; chỉ mục hai ô hoá đơn."""
import json
import os
import subprocess
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _doc(*p):
	with open(os.path.join(GOC, *p), encoding="utf-8") as f:
		return f.read()


@ca("v1053 trang chủ: mở một lần chỉ đếm một lượt cho cả chuông và Việc cần làm, dù nạp danh mục, danh bạ hay lượt đếm về muộn; mở lại lấy số mới; hỏng thì im lặng")
def _():
	# Nạp nguyên app_bep.js, đi qua reset(scrHome) thật: hanh_vi/trang_chu_dem_1053.js.
	r = subprocess.run(["node", os.path.join(GOC, "khung", "kiem_thu", "hanh_vi", "trang_chu_dem_1053.js")],
		capture_output=True, text=True, timeout=60)
	la("node chạy được " + r.stderr[-600:], r.returncode, 0)
	k = json.loads(r.stdout)

	def mot(chuong, viec):
		return {"dem": ["vagabond.chuong.dem"], "chuong": chuong, "viec": viec}

	la("mở đầu: một lời gọi, đủ hai số", k["thuong"], mot("5", "3"))
	la("quyền đi cùng boot, không hỏi thêm danh bạ màn", k["co_ve_lai"], 0)
	la("nạp danh mục về sau lời đáp đếm: vẽ lần đầu", k["cham_ve_dau"], mot("5", "3"))
	la("danh bạ về cuối, vẽ lại: vẫn một lời gọi", k["cham"], mot("5", "3"))
	la("lượt đếm chưa về: hai chỗ để trống", k["dem_cham_cho"], mot("", ""))
	la("lượt đếm về sau khi trang đã vẽ lại: đủ hai số", k["dem_cham"], mot("5", "3"))
	la("vừa xử xong hai việc rồi về trang chủ: số mới ở cả hai chỗ", k["lai"], mot("3", "1"))
	la("hết việc: ô Việc ẩn số", k["het"], mot("2", ""))
	la("máy chủ hỏng: im lặng, chuông giữ số cũ", k["hong"], mot("2", ""))
	la("lần sau hỏi lại được", k["sau"], mot("6", "4"))


@ca("v1053 chuông: `viec` trả cho trang chủ đúng bằng số của Việc cần làm")
def _():
	from vagabond import chuong, viec_can_lam

	with um.patch.object(viec_can_lam, "dem", lambda: {"tong": 7}), um.patch.object(chuong, "_ma_tin_cua_toi", lambda: (None, [])), \
			um.patch.object(chuong, "_da_xem", lambda: ""), um.patch.object(chuong, "_doc_tin", lambda *a, **k: []):
		la("cùng số", chuong.dem()["viec"], 7)


@ca("v1053 bản vá: khai chỉ mục trước rồi mới tạo, đủ hai ô; site thiếu ô thì bỏ qua, không hỏng cập nhật")
def _():
	from vagabond.patches import v1047_chi_muc_ma_pancake as goc
	from vagabond.patches import v1053_chi_muc_hoa_don as v

	viec, thieu = [], {"vgb_ma_tham_chieu"}
	db = types.SimpleNamespace(get_value=lambda dt, f, c: None if f["fieldname"] in thieu else "CF-" + f["fieldname"],
		set_value=lambda dt, ten, c, x: viec.append((ten, c, x)), add_index=lambda dt, o: viec.append((dt, tuple(o))))
	with um.patch.object(goc, "frappe", types.SimpleNamespace(db=db, clear_cache=lambda **k: None)):
		v.execute()
		la("bỏ ô thiếu", viec, [("CF-custom_pancake_display_id", "search_index", 1), ("Sales Invoice", ("custom_pancake_display_id",))])
		thieu.clear()
		del viec[:]
		v.execute()
	la("đủ hai ô", [x[1][0] for x in viec if x[0] == "Sales Invoice"], ["custom_pancake_display_id", "vgb_ma_tham_chieu"])
	dung("đăng ký bản vá", "vagabond.patches.v1053_chi_muc_hoa_don" in _doc("patches.txt").split("\n"))
