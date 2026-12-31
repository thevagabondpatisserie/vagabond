# -*- coding: utf-8 -*-
"""v889: bàn giao tài sản cho nhân viên (gộp PR #846, anh Việt 17/12/2026).

Phần THUẦN của tai_san_ban_giao: đọc phiếu giao, kiểm giao được không, thu về thiếu món, biên bản
escape, gom người giữ theo máy, cỡ tem theo nhóm, và các ràng buộc phép (không giữ lương, giấy tờ).

Dữ liệu giả.
"""
import ast
import io
import json
import os

from vagabond.khung.kiem_thu.nen import ca, dung, la, gia_lap

gia_lap()

from vagabond import tai_san_ban_giao as ts  # noqa: E402
from vagabond import bao_tri as bt  # noqa: E402

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@ca("v889 tài sản: món kèm gõ tay thành danh sách gọn, bỏ trùng, tối đa 20 món")
def _mon():
	la("ngăn bằng dòng, phẩy, chấm phẩy", ts.chuan_mon("2 pin\nSạc, thẻ nhớ 128 GB;  túi  "), ["2 pin", "Sạc", "thẻ nhớ 128 GB", "túi"])
	la("bỏ trùng không phân biệt hoa thường", ts.chuan_mon(["Sạc", "sạc", " SẠC "]), ["Sạc"])
	la("rỗng", ts.chuan_mon(None), [])
	la("tối đa 20 món", len(ts.chuan_mon(["món %d" % i for i in range(30)])), 20)
	la("món dài cắt 80 chữ", len(ts.chuan_mon(["x" * 200])[0]), 80)


@ca("v889 tài sản: phiếu giao bắt chọn người, ít nhất 1 ảnh tải trong app, hạn trả từ hôm nay tới 3 năm")
def _giao():
	anh = "/files/vgb-bt-gia-1.jpg"
	s, loi = ts.chuan_giao({"nhan_vien": "HR-EMP-GIA-1", "anh_giao_2": anh, "mon_kem": "Sạc"}, "2026-12-17")
	la("ảnh 2 dồn lên ảnh 1", (s["anh_giao_1"], s["anh_giao_2"]), (anh, ""))
	la("hợp lệ không lỗi", loi, [])
	la("không hạn thì None", s["han_tra"], None)
	la("không gửi người giữ lúc mở màn thì không đối chiếu", s["tu"], None)
	s, _ = ts.chuan_giao({"nhan_vien": "A", "anh_giao_1": anh, "tu": ""}, "2026-12-17")
	la("máy ở Kho lúc mở màn", s["tu"], "")
	_, loi = ts.chuan_giao({}, "2026-12-17")
	dung("thiếu người nhận", any("người nhận" in x for x in loi))
	dung("thiếu ảnh", any("ảnh" in x for x in loi))
	_, loi = ts.chuan_giao({"nhan_vien": "A", "anh_giao_1": "https://ngoai.example/a.jpg"}, "2026-12-17")
	dung("ảnh ngoài app bị chặn", any("tải trong app" in x for x in loi))
	_, loi = ts.chuan_giao({"nhan_vien": "A", "anh_giao_1": anh, "han_tra": "2026-12-16"}, "2026-12-17")
	dung("hạn trả hôm qua bị chặn", any("từ hôm nay" in x for x in loi))
	s, loi = ts.chuan_giao({"nhan_vien": "A", "anh_giao_1": anh, "han_tra": "2026-12-17"}, "2026-12-17")
	la("hạn trả đúng hôm nay được", (loi, s["han_tra"]), ([], "2026-12-17"))
	_, loi = ts.chuan_giao({"nhan_vien": "A", "anh_giao_1": anh, "han_tra": "2030-12-31"}, "2026-12-17")
	dung("quá 3 năm bị chặn", any("3 năm" in x for x in loi))
	_, loi = ts.chuan_giao({"nhan_vien": "A", "anh_giao_1": anh, "han_tra": "31/12"}, "2026-12-17")
	dung("hạn trả sai dạng", any("không đọc được" in x for x in loi))


@ca("v889 tài sản: đang chờ người nhận thì không giao tiếp; giao lại cho chính người đang giữ bị chặn; chuyển trả về dòng cũ")
def _kiem_giao():
	cho = {"trang_thai": ts.CHO, "ho_ten": "Nhân viên Giả B", "nhan_vien": "B"}
	giu = {"name": "BG-1", "trang_thai": ts.GIU, "ho_ten": "Nhân viên Giả A", "nhan_vien": "A"}
	cu, loi = ts.kiem_giao([giu, cho], "C")
	dung("đang chờ nhận thì chặn", cu is None and "chờ" in loi)
	cu, loi = ts.kiem_giao([giu], "A")
	dung("chính người đang giữ", cu is None and "đang giữ" in loi)
	cu, loi = ts.kiem_giao([giu], "C")
	la("chuyển người khác trả dòng đang giữ", (cu["name"], loi), ("BG-1", ""))
	cu, loi = ts.kiem_giao([], "C")
	la("máy ở Kho", (cu, loi), (None, ""))


@ca("v889 tài sản: thu về Kho thiếu món thì Trả thiếu kèm đúng món thiếu; đủ thì Đã trả")
def _thu():
	la("đủ", ts.ket_qua_thu(["Sạc", "2 pin"], ["sạc", " 2 PIN "]), (ts.TRA, []))
	la("thiếu", ts.ket_qua_thu(["Sạc", "2 pin", "Túi"], ["Túi"]), (ts.THIEU, ["Sạc", "2 pin"]))
	la("không món kèm", ts.ket_qua_thu([], []), (ts.TRA, []))


@ca("v889 tài sản: biên bản escape mọi chữ, đủ căn cứ luật, mã kiểm, tổng giá trị, số món")
def _bien_ban():
	bg = {"name": "BG-26-12-00001", "ho_ten": "<b>Giả</b>", "nhan_vien": "HR-EMP-GIA", "nguoi_nhan": "gia@vagabond.test",
		"nguoi_giao": "kho@vagabond.test", "ten_nguoi_giao": "Kho Giả", "giao_luc": "2026-12-17 09:00:00",
		"nhan_luc": "2026-12-17 10:05:00", "gia_tri": 38000000, "mon_kem": json.dumps(["Sạc", "<script>"]),
		"ma_kiem": ts.ma_kiem("BG-26-12-00001", "gia@vagabond.test", "2026-12-17 10:05:00"), "bo_phan": "Marketing"}
	may = {"name": "TB-GIA-1", "ten_may": "Máy ảnh giả", "hang": "Hãng", "model": "M1", "so_seri": "SN-GIA"}
	s = ts.bien_ban_html(bg, may, "Công ty Giả")
	dung("không có thẻ chưa escape", "<script>" not in s and "<b>Giả</b>" not in s)
	dung("có &lt;script&gt;", "&lt;script&gt;" in s)
	dung("tổng giá trị", "38.000.000" in s)
	dung("đủ 3 món (máy + 2 món kèm)", "đã kiểm đủ 3 món" in s)
	dung("mã kiểm", bg["ma_kiem"] in s and len(bg["ma_kiem"]) == 9)
	for c in ("Điều 129", "Điều 130", "Điều 175", "Giao dịch điện tử", "Bảo vệ dữ liệu cá nhân"):
		dung("căn cứ " + c, c in s)
	dung("ngày chữ", "ngày 17 tháng 12 năm 2026" in s)
	la("mã kiểm đổi khi đổi giờ nhận", ts.ma_kiem("A", "u", "1") != ts.ma_kiem("A", "u", "2"), True)


@ca("v889 tài sản: không giữ lương, giấy tờ để ép trả (Điều 17 BLLĐ); cam kết đủ 5 điều")
def _phap():
	la("5 điều cam kết", len(ts.CAM_KET), 5)
	chu = io.open(os.path.join(GOC, "tai_san_ban_giao.py"), encoding="utf-8").read()
	dung("tệp không đụng lương", "Salary" not in chu and "salary" not in chu)
	app = io.open(os.path.join(GOC, "public/js/bep/45-xuat-kho-them.js"), encoding="utf-8").read()
	dung("màn Thu về nhắc không giữ lương, giấy tờ", "Không giữ lương, giấy tờ để ép trả" in app)


@ca("v889 tài sản: gom người giữ theo máy (đang chuyển thì người cũ đứng tên kèm người chờ); dòng ra có màu chip")
def _gom():
	ds = [{"thiet_bi": "M1", "ho_ten": "Giả A", "nhan_vien": "A", "trang_thai": ts.GIU},
		{"thiet_bi": "M1", "ho_ten": "Giả B", "nhan_vien": "B", "trang_thai": ts.CHO},
		{"thiet_bi": "M2", "ho_ten": "Giả C", "nhan_vien": "C", "trang_thai": ts.CHO},
		{"thiet_bi": "M3", "ho_ten": "Giả D", "nhan_vien": "D", "trang_thai": ts.CHO},
		{"thiet_bi": "M3", "ho_ten": "Giả E", "nhan_vien": "E", "trang_thai": ts.GIU}]
	g = ts.gom_theo_may(ds)
	la("M1 người giữ + chờ", (g["M1"]["ho_ten"], g["M1"]["cho"]), ("Giả A", "Giả B"))
	la("M2 chỉ chờ", (g["M2"]["ho_ten"], g["M2"]["trang_thai"]), ("Giả C", ts.CHO))
	la("M3 thứ tự ngược vẫn người giữ đứng tên", (g["M3"]["ho_ten"], g["M3"]["cho"]), ("Giả E", "Giả D"))
	d = ts.dong_ra({"name": "BG-1", "thiet_bi": "M1", "trang_thai": ts.THIEU, "mon_thieu": '["Sạc"]', "gia_tri": None})
	la("dòng ra", (d["mau"], d["mon_thieu"], d["gia_tri"], d["may"]), ("r", ["Sạc"], 0.0, "M1"))
	la("mọi trạng thái có màu", sorted(ts.MAU), sorted(ts.TRANG_THAI))


@ca("v889 tem 3 cỡ cùng khổ 62mm (máy in nhiệt bếp); nhóm nào cũng có cỡ; máy văn phòng tem nhỏ")
def _tem():
	la("cùng khổ 62", sorted(set(c["rong"] for c in ts.CO_TEM)), [62])
	la("ba chiều dài", [c["cao"] for c in ts.CO_TEM], [45, 29, 20])
	for n in bt.NHOM_TEN:
		dung("nhóm %s có cỡ tem" % n, n in ts.TEM_THEO_NHOM)
	la("máy ảnh tem nhỏ", ts.co_tem_cua("Thiết bị văn phòng")["k"], "nho")
	la("tủ tem lớn", ts.co_tem_cua("Tủ lạnh, tủ đông")["k"], "to")
	la("nhóm lạ tem vừa", ts.co_tem_cua("bịa")["k"], "vua")
	app = io.open(os.path.join(GOC, "public/js/bep/45-xuat-kho-them.js"), encoding="utf-8").read()
	for c in ts.CO_TEM:
		dung("app có cỡ %s cùng tên" % c["k"], "ten: '%s', rong: %d, cao: %d" % (c["ten"], c["rong"], c["cao"]) in app)


@ca("v889 tài sản: hàm whitelist ghi đều đòi POST; nhận chỉ của đúng người; doctype cấm tạo trên Desk")
def _cua():
	cay = ast.parse(io.open(os.path.join(GOC, "tai_san_ban_giao.py"), encoding="utf-8").read())
	post = {}
	for n in cay.body:
		if isinstance(n, ast.FunctionDef):
			for dc in n.decorator_list:
				if isinstance(dc, ast.Call) and getattr(dc.func, "attr", "") == "whitelist":
					post[n.name] = any(k.arg == "methods" for k in dc.keywords)
				elif getattr(dc, "attr", "") == "whitelist":
					post[n.name] = False
	for ten in ("ban_giao", "huy", "nhan", "thu_ve", "xu_ly_thieu"):
		la("%s đòi POST" % ten, post.get(ten), True)
	chu = io.open(os.path.join(GOC, "tai_san_ban_giao.py"), encoding="utf-8").read()
	dung("nhận kiểm đúng tài khoản người nhận", "if doc.nguoi_nhan != u:" in chu)
	dc = io.open(os.path.join(GOC, "vagabond/doctype/vagabond_ban_giao_tai_san/vagabond_ban_giao_tai_san.py"), encoding="utf-8").read()
	dung("doctype chặn ghi ngoài app", "vgb_ban_giao" in dc)


@ca("v889 màn app tài sản: Người giữ trên máy bấm sang hồ sơ; giao, thu, nhận chặn đúng chỗ; hồ sơ nhân sự, nghỉ việc, Việc cần làm; tem 62 x 20mm")
def _hanh_vi():
	import subprocess
	goi = os.path.normpath(os.path.join(os.path.dirname(__file__), "hanh_vi", "tai_san_889.js"))
	r = subprocess.run(["node", goi], capture_output=True)
	la("node chạy được: " + r.stderr.decode("utf-8")[:300], r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8") or "{}")
	la("không nổ ngầm", k.get("no_nen"), [])
	la("khối Người giữ", k.get("khoi"), {"nguoi_giu": True, "chuyen": True, "thu": True, "bien_ban": True, "thieu_bam_duoc": True})
	la("bấm người giữ mở đúng hồ sơ nhân sự", k.get("bam_nguoi"), "HSNS-GIA-1")
	la("tem 3 cỡ, mặc định theo nhóm", k.get("tem_sheet"), {"so": 3, "cur": "nho", "ten": [c["ten"] for c in ts.CO_TEM]})
	la("in tem nhỏ đúng khổ qua máy in tem", k.get("tem_in"), {"vai": "tem", "rong": 62, "cao": 20, "page": True, "qr": True, "ten": True})
	la("chọn người nhận bằng ô chọn có tìm", k.get("giao_sheet"), "Giao cho ai?|Nhân viên Giả Hai")
	la("giao thiếu ảnh bị chặn", k.get("giao_chan_anh"), True)
	la("giao gửi đúng dữ liệu, kèm người giữ lúc mở màn", k.get("giao_gui"), {"may": "TB-00004", "nv": "HR-EMP-GIA-2", "mon": "Sạc\n2 pin", "anh": "/files/tem-gia.jpg", "tu": "BG-GIA-1"})
	la("sau giao máy hiện Chờ nhận", k.get("giao_sau"), "BG-GIA-2")
	la("thu về bỏ tích món: báo thiếu, nhắc không giữ lương", k.get("thu_bao_thieu"), True)
	la("thu về thiếu ảnh bị chặn", k.get("thu_chan_anh"), True)
	la("thu về gửi đúng món còn và đúng lần giao đang kiểm", k.get("thu_gui"), {"mon_co": ["2 pin"], "ma": "BG-GIA-1"})
	la("Codex #846: hai màn có bản nháp tự lưu", k.get("nhap_khai"), ["scrTsGiao", "scrTsThu"])
	la("Codex #846: mở lại app, phiếu giao dở hiện lại đủ ô và ảnh", k.get("nhap_giao"), {"nv": "Nhân viên Giả Hai", "mon": True, "anh": True, "goi_may": True})
	la("Codex #846: mở lại app, phiếu thu dở giữ món đã bỏ tích", k.get("nhap_thu"), {"co": ["2 pin"], "thieu": True})
	la("màn nhận đủ 5 cam kết, món kèm", k.get("nhan_man"), {"cam_ket": 5, "mon": True, "nut": True})
	la("chưa tích đồng ý thì không nhận", k.get("nhan_chua_tich"), True)
	la("tích rồi nhận đúng lần giao", k.get("nhan_gui"), ["BG-GIA-2", 1])
	la("nhận xong mở máy", k.get("nhan_mo_may"), "TB-00004")
	la("v1317: tài khoản web nhận xong về hồ sơ, không mở sổ máy", k.get("nhan_web"), ["", 1])
	la("v1317: tài khoản web bấm lại máy của mình thì xem được biên bản, máy lạ giữ câu lỗi", k.get("web_xem_lai"), [[1, "BG-GIA-1", False], [0, "", True], [0, "", True]])
	la("Việc cần làm: nhận mở màn nhận, trả thiếu mở máy", k.get("viec"), ["BG-GIA-3", "TB-00002"])
	la("hồ sơ nhân sự có thẻ tài sản", k.get("ho_so"), {"the": True, "tong": True, "nhan": True, "may": True, "khong_chu": True, "rong": ""})
	la("phiếu nghỉ việc nêu tài sản còn giữ", k.get("nghi_viec"), "Còn giữ 2 tài sản: Máy ảnh giả, Laptop giả. Kho thu về trước ngày làm cuối.")
