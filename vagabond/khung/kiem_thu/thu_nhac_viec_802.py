"""Ca kiểm v802: tin Zalo "Việc cần làm" và màn Việc được nhắc (nhac_viec.py).

Anh Việt 13/12/2026, mục 2 "Nhắc việc đã giao": một lần đọc biết ai làm, làm gì, ở đâu, trước
mấy giờ, có một link mở đúng chỗ làm; tới hạn chỉ nhắc phần chưa xong; đọc lại trước khi gửi; chống
trùng theo việc, bước, người nhận, mốc nhắc; mở link chỉ để xem; quyền kiểm ở máy chủ, kể cả link
chuyển tiếp. Dữ liệu trong ca là dữ liệu giả.
"""

import datetime
import re
import subprocess
import types
import unittest.mock as um
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la, nem

frappe = gia_lap()
if not hasattr(frappe.utils, "get_url"):
	frappe.utils.get_url = lambda *a, **k: "https://vagabond.test" + (a[0] if a else "")
from vagabond import nhac_viec as nv  # noqa: E402
from vagabond import kenh_zalo as kz  # noqa: E402
from vagabond import tin_kho as tk  # noqa: E402
from vagabond import cong_viec as cv  # noqa: E402
from vagabond import nhan_dieu_chuyen as ndc  # noqa: E402

GOC = Path(__file__).resolve().parents[3]
def _d(**k):
	return frappe._dict(k)


@ca("v802 mẫu tin Việc cần làm: nơi, hạn, động từ, một link; không hạn thì không bịa hạn")
def _mau():
	bg = datetime.datetime(2026, 12, 13, 13, 0)
	t = nv.soan("Kho Mẫu", "Đếm hàng trên phiếu nhập PN-MAU và ghi số thực nhận", "Mở phiếu để đếm hàng",
		"https://app.vi-du.test/viec-duoc-nhac?loai=dc&ds=PN-MAU", nv.chu_han(datetime.datetime(2026, 12, 13, 15, 0), bg))
	la("đúng khuôn anh duyệt", t, "VIỆC CẦN LÀM | Kho Mẫu. Trước 15:00 hôm nay, đếm hàng trên phiếu nhập PN-MAU và ghi số thực nhận.\n"
		"Mở phiếu để đếm hàng: https://app.vi-du.test/viec-duoc-nhac?loai=dc&ds=PN-MAU")
	t2 = nv.soan("Kho Mẫu", "Đếm hàng", "Mở phiếu", "L", "")
	dung("không hạn thì không có chữ Trước", "Trước" not in t2)
	la("ngày mai", nv.chu_han(datetime.datetime(2026, 12, 14, 7, 0), bg), "Trước 07:00 ngày mai")
	la("qua năm: 31/12 sang 01/01 vẫn là ngày mai", nv.chu_han(datetime.datetime(2027, 1, 1, 0, 30), datetime.datetime(2026, 12, 31, 23, 50)),
		"Trước 00:30 ngày mai")
	la("xa hơn ghi ngày", nv.chu_han(datetime.datetime(2026, 12, 20, 9, 5), bg), "Trước 09:05 20/12")
	la("không có hạn", nv.chu_han(None, bg), "")
	dai = nv.soan("Kho", "x" * 5000, "Mở", "https://l")
	dung("tin quá dài vẫn giữ nguyên link ở cuối", len(dai) <= nv.TOI_DA_KY_TU and dai.endswith("Mở: https://l"))
	dung("tên người giữ chữ hoa sau hạn", nv.soan("Điểm", "Người Mẫu A làm xong", "Mở", "L", "Trước 21:45 hôm nay", giu_hoa=True).startswith("VIỆC CẦN LÀM | Điểm. Trước 21:45 hôm nay, Người Mẫu A"))
	dung("không gạch dài", not any(c in t for c in (chr(0x2013), chr(0x2014))))


@ca("v802 đường dẫn chỉ mang mã chứng từ: mã lạ bị bỏ, tối đa 30 mã, loại lạ báo lỗi")
def _duong():
	la("đường tập", nv.duong_tap("cv", ["VC-26-12-00002", "VC-26-12-00001"]), "/viec-duoc-nhac?loai=cv&ds=VC-26-12-00002,VC-26-12-00001")
	la("mã lạ bị bỏ, trùng bị bỏ, quá ngắn bị bỏ", nv.kiem_ma("PDC-1,PDC-1,<script>,a b,../x,ab,VC-2"), ["PDC-1", "VC-2"])
	nem("loại lạ không dựng được đường", lambda: nv.duong_tap("xx", ["PDC-1"]), ValueError)
	loi, ma = nv.kiem_tap("xx", "PDC-1")
	dung("loại lạ: câu lỗi tiếng Việt", loi and ma is None)
	loi, ma = nv.kiem_tap("dc", "")
	dung("rỗng: câu lỗi", loi and ma is None)
	loi, ma = nv.kiem_tap("dc", ",".join("PDC-%03d" % i for i in range(45)))
	la("tối đa 30 mã", (loi, len(ma)), ("", 30))
	nem("máy chủ: loại lạ thì throw", lambda: nv.tap("xx", "PDC-1"))


@ca("v802 chống trùng: khoá theo loại, bước, mốc, tập mã (không theo thứ tự); nguon tối đa 140 ký tự; lô tối đa 8")
def _khoa():
	a = nv.khoa("cv", "truoc_han", ["VC-2", "VC-1"], "2026-12-13 15:00:00")
	la("không phụ thuộc thứ tự", a, nv.khoa("cv", "truoc_han", ["VC-1", "VC-2"], "2026-12-13 15:00"))
	dung("đổi mốc là tin khác", a != nv.khoa("cv", "truoc_han", ["VC-1", "VC-2"], "2026-12-13 16:00"))
	dung("đổi bước là tin khác", a != nv.khoa("cv", "qua_han", ["VC-1", "VC-2"], "2026-12-13 15:00"))
	dung("khoá không lộ mã", "VC-1" not in a)
	ma = ["VC-26-12-%05d" % i for i in range(20)]
	lo = nv.chia_lo(ma)
	la("20 việc thành 8, 8, 4", [len(x) for x in lo], [8, 8, 4])
	dung("mỗi lô ghép được nguon", all(len(nv.ghep_nguon(x)) <= 140 for x in lo))
	dai = ["MAT-STE-2026-%05d" % i for i in range(10)]
	lo2 = nv.chia_lo(dai)
	dung("mã dài: lô bị chia theo 140 ký tự, không nổ", all(len(nv.ghep_nguon(x)) <= 140 for x in lo2) and sum(len(x) for x in lo2) == 10)
	nem("vượt 140 thì ném lỗi, không cắt ngầm", lambda: nv.ghep_nguon(dai), ValueError)
	la("đọc lại mã đã nhắc", nv.da_nhac(["PDC-1,PDC-2", None, "PDC-3"]), {"PDC-1", "PDC-2", "PDC-3"})


@ca("v802 kho: gom theo kho nhận, bỏ phiếu đã nhắc, hơn 8 phiếu chia lô; tin một phiếu và nhiều phiếu không ghi hạn")
def _kho():
	t0 = datetime.datetime(2026, 12, 13, 8, 0)
	ds = [_d(name="PDC-%02d" % i, from_warehouse="Kho Tổng - TV", to_warehouse="Kho Mẫu A - TV", modified=t0 + datetime.timedelta(minutes=i))
		for i in range(10)] + [_d(name="PDC-90", from_warehouse="Kho Tổng - TV", to_warehouse="", t_warehouse="Kho Mẫu B - TV", modified=t0)]
	g = tk.nhom_chua_nhan(ds, {"PDC-00"})
	la("kho A 9 phiếu thành 8 + 1, kho B lấy kho của dòng", [(k, [d.name for d in l]) for k, l in g],
		[("Kho Mẫu A - TV", ["PDC-%02d" % i for i in range(1, 9)]), ("Kho Mẫu A - TV", ["PDC-09"]), ("Kho Mẫu B - TV", ["PDC-90"])])
	mot = tk.soan_chua_nhan("Kho Mẫu B - TV", [ds[-1]], "https://l")
	dung("một phiếu: động từ, phiếu, kho xuất, mở phiếu", mot.startswith("VIỆC CẦN LÀM | Kho Mẫu B. Đếm hàng và xác nhận số thực nhận cho phiếu chuyển PDC-90 từ Kho Tổng")
		and mot.endswith("Mở phiếu để đếm hàng: https://l"))
	nhieu = tk.soan_chua_nhan("Kho Mẫu A - TV", ds[1:9], "https://l")
	dung("nhiều phiếu: đếm số, kể tên, mở danh sách", "cho 8 phiếu chuyển tới" in nhieu and "PDC-01 (từ Kho Tổng)" in nhieu and nhieu.endswith("Mở danh sách để đếm hàng: https://l"))
	dung("tin kho không bịa hạn", "Trước" not in mot + nhieu)
	la("trạng thái: chờ", tk.trang_thai_nhan(_d(docstatus=1))[:2], ("cho", "Chờ xác nhận"))
	la("trạng thái: đủ", tk.trang_thai_nhan(_d(docstatus=1, vgb_nhan_tt="Đã nhận đủ"))[:2], ("xong", "Đã nhận đủ"))
	la("trạng thái: thiếu", tk.trang_thai_nhan(_d(docstatus=1, vgb_nhan_tt="Nhận thiếu"))[:2], ("thieu", "Nhận thiếu"))
	la("trạng thái: huỷ", tk.trang_thai_nhan(_d(docstatus=2))[:2], ("huy", "Đã huỷ"))


@ca("v802 kho, màn Việc được nhắc: chỉ phiếu về kho mình phụ trách; link chuyển tiếp sang người khác chỉ thấy con số")
def _kho_quyen():
	phieu = [_d(name="PDC-1", from_warehouse="Kho Tổng - TV", to_warehouse="Kho Mẫu A - TV", modified="2026-12-13 08:00:00", docstatus=1),
		_d(name="PDC-2", from_warehouse="Kho Tổng - TV", to_warehouse="Kho Mẫu B - TV", modified="2026-12-13 08:05:00", docstatus=1,
			vgb_nhan_tt="Đã nhận đủ")]

	def ga(dt, **k):
		if dt == "Stock Entry":
			return [x for x in phieu if x.name in k["filters"]["name"][1]]
		return [_d(parent="PDC-1"), _d(parent="PDC-1"), _d(parent="PDC-2")]
	with um.patch.object(frappe, "get_all", ga, create=True), um.patch("vagabond.xuat_kho._kho_phu_trach", lambda: ["Kho Mẫu A - TV"]):
		kq = tk.tap_chua_nhan(["PDC-1", "PDC-2"])
	la("v1102 kho không phải bấm Đã nhận: chỉ xem, không đòi xác nhận", [(r["ma"], r["chu"], r["mo"]) for r in kq["dong"]], [("PDC-1", "Không cần nhận", "dc_xem")])
	with um.patch.object(frappe, "get_all", ga, create=True), um.patch("vagabond.xuat_kho._kho_phu_trach", lambda: ["Kho Mẫu A - TV"]), \
			um.patch.object(ndc, "KHO_PHAI_NHAN", ("Kho Mẫu A",)):
		kq = tk.tap_chua_nhan(["PDC-1", "PDC-2"])
	la("kho A thấy PDC-1, đang chờ thì mở bước xác nhận", [(r["ma"], r["k"], r["mo"]) for r in kq["dong"]], [("PDC-1", "cho", "dc_xn")])
	la("PDC-2 không thuộc kho mình: chỉ đếm", kq["an"], 1)
	dung("dòng không lộ tên tài khoản", all("@" not in r["phu"] for r in kq["dong"]))
	with um.patch.object(frappe, "get_all", ga, create=True), um.patch("vagabond.xuat_kho._kho_phu_trach", lambda: ["Kho Mẫu B - TV"]):
		kq = tk.tap_chua_nhan(["PDC-1", "PDC-2"])
	la("kho B: PDC-2 đã nhận đủ chỉ xem", [(r["ma"], r["k"], r["mo"]) for r in kq["dong"]], [("PDC-2", "xong", "dc_xem")])
	with um.patch.object(frappe, "get_all", ga, create=True), um.patch("vagabond.xuat_kho._kho_phu_trach", lambda: []):
		kq = tk.tap_chua_nhan(["PDC-1", "PDC-2"])
	la("chưa khai kho: không thấy gì, có cờ để màn nói cách gỡ", (kq["dong"], kq["an"], kq["chua_khai_kho"]), ([], 2, 1))


@ca("v802 Codex #755 vòng 2: kho chưa nhận xét đã nhắc theo TỪNG nhóm nhận; nhóm A có tin rồi thì nhóm B vẫn được gửi bù; truy vấn sổ tin lọc theo nhóm và đúng phiếu")
def _kho_nhom():
	phieu = [_d(name="PDC-1", from_warehouse="Kho Tổng - TV", to_warehouse="Kho Mẫu A - TV", modified=datetime.datetime(2026, 12, 13, 5, 0)),
		_d(name="PDC-2", from_warehouse="Kho Tổng - TV", to_warehouse="Kho Mẫu A - TV", modified=datetime.datetime(2026, 12, 13, 5, 5))]
	goi = []
	db = types.SimpleNamespace(sql=lambda q, a=None, **k: [[1]], commit=lambda: None)
	bao = lambda loai, chu_de, tieu_de, dong=None, **k: (goi.append((k.get("chi_chat"), k.get("nguon"))), ["ZL-1"])[1]
	da = {"c-A": {"PDC-1"}, "c-B": set()}
	with um.patch.object(frappe, "get_all", lambda dt, **k: [frappe._dict(x) for x in phieu] if dt == "Stock Entry" else [], create=True), \
			um.patch.object(frappe, "db", db, create=True), um.patch.object(tk.kenh_zalo, "bao", bao), \
			um.patch.object(ndc, "KHO_PHAI_NHAN", ("Kho Mẫu A",)), um.patch.object(tk, "_chat_nhan", lambda: ["c-A", "c-B"]), um.patch.object(tk, "_da_nhac_chua_nhan", lambda ten, chat: da[chat]):
		kq = tk.nhac_chuyen_chua_nhan(bay_gio=datetime.datetime(2026, 12, 13, 9, 0))
	la("nhóm A chỉ còn PDC-2, nhóm B nhận đủ hai phiếu, mỗi tin chỉ ghi cho đúng nhóm", sorted(goi), [("c-A", "PDC-2"), ("c-B", "PDC-1,PDC-2")])
	la("đếm tin", kq, {"tin": 2})
	goi.clear()
	with um.patch.object(frappe, "get_all", lambda dt, **k: [frappe._dict(x) for x in phieu] if dt == "Stock Entry" else [], create=True), \
			um.patch.object(frappe, "db", db, create=True), um.patch.object(tk.kenh_zalo, "bao", bao), \
			um.patch.object(ndc, "KHO_PHAI_NHAN", ("Kho Mẫu A",)), um.patch.object(tk, "_chat_nhan", lambda: []), um.patch.object(tk, "_bao_thieu_nhom_mot_lan", lambda: goi.append("thieu")):
		la("không nhóm nhận: không ghi tin", tk.nhac_chuyen_chua_nhan(bay_gio=datetime.datetime(2026, 12, 13, 9, 0)), {"tin": 0})
	la("thiếu nhóm thì báo kỹ thuật", goi, ["thieu"])
	hoi = []

	def ga(dt, **k):
		hoi.append(k)
		if "or_filters" in k:
			return ["PDC-1,PDC-9", "PDC-3"]
		return [kz.khoa_tin("chua-nhan:PDC-2", "c-A")]
	with um.patch.object(frappe, "get_all", ga, create=True):
		la("đã nhắc của nhóm A: tin mới PDC-1 và khoá kiểu cũ PDC-2; mã ngoài tập bị bỏ", tk._da_nhac_chua_nhan(["PDC-1", "PDC-2"], "c-A"), {"PDC-1", "PDC-2"})
	la("truy vấn sổ tin lọc đúng nhóm", hoi[0]["filters"]["chat_id"], "c-A")
	la("và đúng các phiếu đang xét", hoi[0]["or_filters"], [["nguon", "like", "%PDC-1%"], ["nguon", "like", "%PDC-2%"]])
	la("không nhóm thì không đọc sổ", tk._da_nhac_chua_nhan(["PDC-1"], ""), set())
	ghi = []
	nhom = [{"bat": 1, "chat_id": "c-A", "ten_nhom": "A", "tin_nhan": "kho_chuyen_chua_nhan"},
		{"bat": 1, "chat_id": "c-B", "ten_nhom": "B", "tin_nhan": "kho_chuyen_chua_nhan"}]
	doc = lambda d: types.SimpleNamespace(insert=lambda **k: ghi.append(d["chat_id"]))
	with um.patch.object(kz, "_cac_nhom", lambda: nhom), um.patch.object(frappe, "get_doc", doc, create=True), um.patch.object(frappe, "generate_hash", lambda **k: "x", create=True), \
			um.patch.object(frappe, "db", types.SimpleNamespace(savepoint=lambda sp: None, rollback=lambda **k: None), create=True):
		kz._ghi_hop_thu({"loai": "viec", "chu_de": "kho", "ma_tin": "kho_chuyen_chua_nhan", "noi_dung": "VIỆC CẦN LÀM | x", "khoa": "k", "chi_chat": "c-B"})
		la("chi_chat: chỉ ghi dòng cho nhóm đó", ghi, ["c-B"])
		ghi.clear()
		kz._ghi_hop_thu({"loai": "viec", "chu_de": "kho", "ma_tin": "kho_chuyen_chua_nhan", "noi_dung": "VIỆC CẦN LÀM | x", "khoa": "k"})
		la("không chi_chat: mọi nhóm nhận như cũ", ghi, ["c-A", "c-B"])


@ca("v802 việc của ca: câu ai làm việc gì, việc chung, nhiều việc; hạn lấy từ hạn việc giao")
def _cau_cv():
	bg = datetime.datetime(2026, 12, 13, 21, 20)
	h = datetime.datetime(2026, 12, 13, 21, 45)
	cau, mo, han = cv.cau_nhac([{"ten_viec": "Lau tủ bánh", "ho_ten": "Người Mẫu A", "cach": "rieng", "han_den": h}], bg)
	la("một việc riêng", (cau, mo, han), ("Người Mẫu A làm xong việc Lau tủ bánh và bấm Đã xong trên app", "Mở việc để đánh dấu", "Trước 21:45 hôm nay"))
	cau, _, _ = cv.cau_nhac([{"ten_viec": "Tắt đèn bảng hiệu", "ho_ten": "", "cach": "chung", "han_den": h}], bg)
	la("việc chung", cau, "Một người trong ca làm xong việc Tắt đèn bảng hiệu và bấm Đã xong trên app")
	cau, mo, _ = cv.cau_nhac([{"ten_viec": "A", "ho_ten": "Người Mẫu A", "cach": "rieng", "han_den": h},
		{"ten_viec": "B", "ho_ten": "", "cach": "chung", "han_den": h}], bg)
	la("nhiều việc", (cau, mo), ("Làm xong 2 việc của ca và bấm Đã xong trên app: A (Người Mẫu A), B", "Mở danh sách việc để đánh dấu"))


@ca("v802 việc của ca, đọc lại trước khi gửi: chỉ việc còn Chưa làm và còn người làm; xong hết thì không gửi")
def _soan_lai_cv():
	h = datetime.datetime(2026, 12, 13, 21, 45)
	v1 = _d(name="VC-1", ten_viec="Lau tủ bánh", cach="rieng", diem="d1", ten_ca="Ca tối", han_den=h)
	v2 = _d(name="VC-2", ten_viec="Đổ rác", cach="rieng", diem="d1", ten_ca="Ca tối", han_den=h)
	gia_cc = types.SimpleNamespace(_bay_gio=lambda: datetime.datetime(2026, 12, 13, 21, 30), _cd=lambda: {"diem": [{"ma": "d1", "ten": "Điểm Mẫu"}]})
	with um.patch.object(cv, "_cc", lambda: gia_cc), um.patch.object(cv, "_con_mo", lambda n, bg: [v1, v2]), \
			um.patch.object(cv, "_nguoi_hien_tai", lambda ds: {"VC-2": "Người Mẫu B"}), um.patch("vagabond.lien_ket_app.goc_app", lambda: "https://app.vi-du.test"):
		t = cv.soan_lai_nhac("VC-1,VC-2")
	dung("chỉ việc còn người làm (VC-1 ca đã huỷ thì bỏ), đúng người hiện tại",
		t.startswith("VIỆC CẦN LÀM | Điểm Mẫu, Ca tối. Trước 21:45 hôm nay, Người Mẫu B làm xong việc Đổ rác") and "Lau tủ" not in t)
	dung("link mở đúng việc còn lại", t.endswith("/viec-duoc-nhac?loai=cv&ds=VC-2"))
	with um.patch.object(cv, "_cc", lambda: gia_cc), um.patch.object(cv, "_con_mo", lambda n, bg: []):
		la("xong hết: None", cv.soan_lai_nhac("VC-1,VC-2"), None)


@ca("v802 việc của ca, màn Việc được nhắc: người làm, người đã làm, quản lý trong phạm vi thấy; link chuyển tiếp chỉ thấy con số")
def _cv_quyen():
	bg = datetime.datetime(2026, 12, 13, 21, 30)
	ds = [_d(name="VC-1", ten_viec="Lau tủ", cach="rieng", diem="d1", ten_ca="Ca tối", ngay=datetime.date(2026, 12, 13), trang_thai="Chưa làm", nv_xong=None, ho_ten_xong="", ly_do="", han_den=None),
		_d(name="VC-2", ten_viec="Đổ rác", cach="rieng", diem="d1", ten_ca="Ca tối", ngay=datetime.date(2026, 12, 13), trang_thai="Xong", nv_xong="NV-B", ho_ten_xong="Người Mẫu B", ly_do="", han_den=None),
		_d(name="VC-3", ten_viec="Kiểm két", cach="rieng", diem="d2", ten_ca="Ca tối", ngay=datetime.date(2026, 12, 13), trang_thai="Chưa làm", nv_xong=None, ho_ten_xong="", ly_do="", han_den=None)]
	tv = {"VC-1": ["NV-A"], "VC-2": ["NV-A"], "VC-3": ["NV-C"]}
	cho = lambda v, b, t: {"ai": "Người", "han": "21:00 - 21:45", "k": "chua" if v.trang_thai == "Chưa làm" else "xong", "chu": v.trang_thai, "mau": "y"}

	def chay(nhan_vien, ql=False, pv=()):
		gia_cc = types.SimpleNamespace(_bay_gio=lambda: bg, la_quan_ly=lambda: ql, quan_ly_cua=lambda: "pv", _cd=lambda: {"diem": []})
		with um.patch.object(cv, "_cc", lambda: gia_cc), um.patch.object(frappe, "get_all", lambda *a, **k: list(ds), create=True), \
				um.patch.object(cv, "_hs", lambda: _d(nhan_vien=nhan_vien) if nhan_vien else None), \
				um.patch.object(cv, "_thanh_vien", lambda d, *a, **k: (tv, None)), um.patch.object(cv, "_cho_man_ql", cho), \
				um.patch.object(cv, "_loc_pham_vi", lambda d, p, *a: [v for v in d if v.name in pv]):
			return cv.tap_nhac(["VC-1", "VC-2", "VC-3"], bg)
	kq = chay("NV-A")
	la("người làm: thấy việc của mình, việc chưa làm hôm nay mở trên Chấm công", [(r["ma"], r["mo"]) for r in kq["dong"]], [("VC-1", "cham_cong"), ("VC-2", "")])
	la("việc người khác: chỉ đếm", kq["an"], 1)
	kq = chay("NV-B")
	la("người đã bấm Đã xong (ca đã đổi người) vẫn xem được, chỉ xem", [(r["ma"], r["mo"], r["nguoi_xong"]) for r in kq["dong"]], [("VC-2", "", "Người Mẫu B")])
	kq = chay("NV-X")
	la("link chuyển tiếp cho người ngoài: không thấy gì", (kq["dong"], kq["an"]), ([], 3))
	kq = chay(None, ql=True, pv=("VC-3",))
	la("quản lý điểm d2: thấy VC-3, mở chi tiết việc", [(r["ma"], r["mo"]) for r in kq["dong"]], [("VC-3", "cv_ct")])
	la("quản lý: chip mở rộng sang màn Công việc", kq["mo_rong"]["khoa"], "NSCV")


@ca("v802 Codex #755: ca qua đêm (việc mang ngày bắt đầu ca hôm qua, hạn sau nửa đêm) vẫn mở trên Chấm công")
def _qua_dem():
	bg = datetime.datetime(2026, 12, 14, 0, 40)
	la("ca hôm nay", cv.ca_dang_lam(datetime.date(2026, 12, 14), datetime.datetime(2026, 12, 14, 9, 0), bg), True)
	la("ca qua đêm, hạn sau nửa đêm", cv.ca_dang_lam(datetime.date(2026, 12, 13), datetime.datetime(2026, 12, 14, 1, 0), bg), True)
	la("ca hôm qua, hạn hôm qua", cv.ca_dang_lam(datetime.date(2026, 12, 13), datetime.datetime(2026, 12, 13, 22, 0), bg), False)
	la("ca hôm kia", cv.ca_dang_lam(datetime.date(2026, 12, 12), datetime.datetime(2026, 12, 14, 1, 0), bg), False)
	la("không hạn, ca hôm qua", cv.ca_dang_lam(datetime.date(2026, 12, 13), None, bg), False)
	la("cuối tháng sang đầu tháng", cv.ca_dang_lam(datetime.date(2026, 11, 30), datetime.datetime(2026, 12, 1, 0, 30), datetime.datetime(2026, 12, 1, 0, 10)), True)
	v = _d(name="VC-9", ten_viec="Đóng lò", cach="rieng", diem="d1", ten_ca="Ca đêm", ngay=datetime.date(2026, 12, 13), trang_thai="Chưa làm",
		nv_xong=None, ho_ten_xong="", ly_do="", han_den=datetime.datetime(2026, 12, 14, 1, 0))
	gia_cc = types.SimpleNamespace(_bay_gio=lambda: bg, la_quan_ly=lambda: False, quan_ly_cua=lambda: "pv", _cd=lambda: {"diem": []})
	cho = lambda v, b, t: {"ai": "Người", "han": "00:30 - 01:00", "k": "chua", "chu": "Chưa làm", "mau": "y"}
	with um.patch.object(cv, "_cc", lambda: gia_cc), um.patch.object(frappe, "get_all", lambda *a, **k: [v], create=True), \
			um.patch.object(cv, "_hs", lambda: _d(nhan_vien="NV-A")), um.patch.object(cv, "_thanh_vien", lambda d, *a, **k: ({"VC-9": ["NV-A"]}, None)), \
			um.patch.object(cv, "_cho_man_ql", cho):
		kq = cv.tap_nhac(["VC-9"], bg)
	la("việc ca đêm của tôi mở trên Chấm công", [(r["ma"], r["mo"]) for r in kq["dong"]], [("VC-9", "cham_cong")])


@ca("v802 kênh Zalo: soạn lại ngay trước khi gửi (sau kiểm lại, cả gửi lại sau lỗi); lỗi soạn lại thì gửi tin cũ và ghi Error Log")
def _kenh():
	la("đổi", kz.soan_lai("viec_chua_xong", "VC-1", "cũ", lambda n: "mới"), ("mới", True))
	la("giữ khi trùng", kz.soan_lai("viec_chua_xong", "VC-1", "cũ", lambda n: "cũ"), ("cũ", False))
	la("None: không còn gì phải nhắc, bỏ tin", kz.soan_lai("viec_chua_xong", "VC-1", "cũ", lambda n: None), (None, True))
	la("chuỗi rỗng giữ tin cũ", kz.soan_lai("viec_chua_xong", "VC-1", "cũ", lambda n: ""), ("cũ", False))
	la("lỗi giữ tin cũ, báo lỗi", kz.soan_lai("viec_chua_xong", "VC-1", "cũ", lambda n: 1 / 0), ("cũ", None))
	la("không có mã kiểm: không gọi", kz.soan_lai("", "", "cũ", lambda n: 1 / 0), ("cũ", False))
	dung("mã soạn lại đều có hàm điều kiện", all(k in kz.DIEU_KIEN for k in kz.SOAN_LAI))
	# _gui_mot thật: dòng đã nhận, còn cần, soạn lại thành tin mới -> Zalo nhận đúng tin mới, sổ ghi tin mới.
	gui, ghi, loi = [], [], []
	r = _d(name="ZL-1", chat_id="c1", loai="viec", noi_dung="tin cũ 2 việc", kiem="viec_chua_xong", nguon="VC-1,VC-2", ma_lo="m1", anh=None)
	db = types.SimpleNamespace(sql=lambda *a, **k: None, commit=lambda: None,
		set_value=lambda dt, n, f, v=None, **k: ghi.append((n, f, v)), get_value=lambda *a, **k: _d(trang_thai="Chưa rõ", ma_lo="m1"))
	with um.patch.object(kz, "_nhan_mot", lambda ten: dict(r)), um.patch.object(kz, "_con_can", lambda k, n: True), \
			um.patch.object(kz, "_gui_zalo", lambda c, t, a: (gui.append(t), ("Đã gửi", ""))[1]), um.patch.object(frappe, "db", db, create=True), \
			um.patch.object(frappe, "get_attr", lambda p: (lambda n: "tin mới 1 việc"), create=True), \
			um.patch.object(frappe, "log_error", lambda *a, **k: loi.append(a), create=True):
		kz._gui_mot("ZL-1", {"c1": {"bat": 1}}, "10:00")
	la("Zalo nhận tin đã soạn lại", gui, ["tin mới 1 việc"])
	dung("sổ ghi lại nội dung đã gửi", ("ZL-1", "noi_dung", "tin mới 1 việc") in ghi)
	gui[:] = []
	with um.patch.object(kz, "_nhan_mot", lambda ten: dict(r)), um.patch.object(kz, "_con_can", lambda k, n: False), \
			um.patch.object(kz, "_gui_zalo", lambda c, t, a: (gui.append(t), ("Đã gửi", ""))[1]), um.patch.object(frappe, "db", db, create=True):
		kz._gui_mot("ZL-1", {"c1": {"bat": 1}}, "10:00")
	la("xong hết trước giờ gửi: không gửi", gui, [])
	# Codex #755: ca huỷ hết người sau khi tin vào hàng đợi: điều kiện và soạn lại cùng một nguồn nên
	# điều kiện báo hết; kể cả khi chỉ bước soạn lại thấy hết (đua giữa hai bước) thì tin cũng bị bỏ.
	gui[:] = []; ghi[:] = []
	with um.patch.object(kz, "_nhan_mot", lambda ten: dict(r)), um.patch.object(kz, "_con_can", lambda k, n: True), \
			um.patch.object(kz, "_gui_zalo", lambda c, t, a: (gui.append(t), ("Đã gửi", ""))[1]), um.patch.object(frappe, "db", db, create=True), \
			um.patch.object(frappe, "get_attr", lambda p: (lambda n: None), create=True):
		kz._gui_mot("ZL-1", {"c1": {"bat": 1}}, "10:00")
	la("soạn lại báo hết: không gửi tin cũ", gui, [])
	dung("dòng tin chuyển Bỏ qua", any(n == "ZL-1" and isinstance(f, dict) and f.get("trang_thai") == kz.BO_QUA for n, f, v in ghi))
	h = datetime.datetime(2026, 12, 13, 21, 45)
	v1 = _d(name="VC-1", ten_viec="Lau tủ", cach="rieng", diem="d1", ten_ca="Ca tối", han_den=h)
	gia_cc = types.SimpleNamespace(_bay_gio=lambda: datetime.datetime(2026, 12, 13, 21, 30), _cd=lambda: {"diem": []})
	with um.patch.object(cv, "_cc", lambda: gia_cc), um.patch.object(cv, "_con_mo", lambda n, bg: [v1]), um.patch.object(cv, "_nguoi_hien_tai", lambda ds: {}):
		la("ca huỷ hết người: hàm kiểm lại báo hết", cv.con_viec_chua_xong("VC-1"), False)
	with um.patch.object(cv, "_cc", lambda: gia_cc), um.patch.object(cv, "_con_mo", lambda n, bg: [v1]), um.patch.object(cv, "_nguoi_hien_tai", lambda ds: {"VC-1": "Người Mẫu A"}):
		la("còn người: hàm kiểm lại báo còn", cv.con_viec_chua_xong("VC-1"), True)


@ca("v802 màn Việc được nhắc chạy thật (hanh_vi/nhac_viec_802.js)")
def _man():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/nhac_viec_802.js"], cwd=GOC, capture_output=True, text=True, timeout=120)
	la(r.stdout[-1500:] + r.stderr[-1500:], r.returncode, 0)
	so = re.search(r"(\d+) ca dat, 0 ca hong", r.stdout)
	dung("đủ số ca", so and int(so.group(1)) >= 6)


@ca("v1102 anh Việt chốt: chỉ Kho D1 và Kho NVHTN phải bấm Đã nhận và được nhắc")
def _kho_phai_nhan():
	la("theo tên kho, có hay không đuôi công ty", [ndc.phai_bam_nhan(k) for k in ("Kho D1 - TV", "Kho NVHTN", "Kho Sales Online - TV", "Pastry - Nguyên liệu - TV", "Kho D10 - TV", "", None)],
		[True, True, False, False, False, False, False])
