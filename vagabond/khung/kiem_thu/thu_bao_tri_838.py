# -*- coding: utf-8 -*-
"""v838: sổ Thiết bị và bảo trì (anh Việt chọn hướng B 16/12/2026, PR #804).

Phần thuần của vagabond/bao_tri.py và hành vi màn app (nạp nguyên app_bep.js vào node).
Dữ liệu giả.
"""
import datetime
import io
import json
import os
import re
import subprocess
import sys

from vagabond.khung.kiem_thu.nen import ca, dung, la, nem, gia_lap

gia_lap()

# Bản Frappe giả chung chưa có get_url khi chạy lẻ tệp này (cùng cách thu_tin_zalo_604).
if not hasattr(sys.modules["frappe"].utils, "get_url"):
	sys.modules["frappe"].utils.get_url = lambda *a, **k: "https://vagabond.test"

from vagabond import bao_tri as bt  # noqa: E402

D = datetime.date
GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _may(**k):
	m = {"ngung": 0, "chu_ky_ngay": 30, "vs_cuoi": None, "lan_ve_sinh_truoc": None, "ngay_khai": "2026-11-01 09:00:00",
		"hong_luc": "", "sua_luc": ""}
	m.update(k)
	return m


@ca("v838 trạng thái máy: mốc là vệ sinh cuối, rồi lần trước khi có sổ, rồi ngày khai; 28/02, cuối tháng, cuối năm")
def _trang_thai():
	t = bt.trang_thai_may(_may(vs_cuoi="2026-12-01", lan_ve_sinh_truoc="2026-10-01"), "2026-12-16")
	la("mốc là lần vệ sinh trong nhật ký", (t["moc"], t["han"], t["con_ngay"], t["tt"]), (D(2026, 12, 1), D(2026, 12, 31), 15, bt.TT_DUNG))
	t = bt.trang_thai_may(_may(lan_ve_sinh_truoc="2026-11-10"), "2026-12-16")
	la("chưa có nhật ký: mốc là lần trước Kho khai", (t["moc"], t["con_ngay"], t["tt"]), (D(2026, 11, 10), -6, bt.TT_QUA_HAN))
	t = bt.trang_thai_may(_may(), "2026-11-25")
	la("máy mới chưa khai lần trước: tính từ ngày khai", (t["moc"], t["han"], t["tt"]), (D(2026, 11, 1), D(2026, 12, 1), bt.TT_SAP))
	t = bt.trang_thai_may(_may(vs_cuoi="2027-01-31"), "2027-02-28")
	la("31/01 + 30 ngày qua tháng 2", (t["han"], t["con_ngay"], t["tt"]), (D(2027, 3, 2), 2, bt.TT_SAP))
	t = bt.trang_thai_may(_may(vs_cuoi="2026-12-02", chu_ky_ngay=30), "2027-01-01")
	la("đúng ngày hạn qua năm: hạn hôm nay là sắp tới, không quá hạn", (t["con_ngay"], t["tt"]), (0, bt.TT_SAP))
	t = bt.trang_thai_may(_may(vs_cuoi="2026-12-01", chu_ky_ngay=30), "2027-01-01")
	la("qua hạn một ngày", (t["con_ngay"], t["tt"]), (-1, bt.TT_QUA_HAN))
	t = bt.trang_thai_may(_may(vs_cuoi="2026-12-01", chu_ky_ngay=30), "2026-12-23")
	la("còn 8 ngày là đúng hạn, 7 ngày là sắp tới",
		(t["tt"], bt.trang_thai_may(_may(vs_cuoi="2026-12-01"), "2026-12-24")["tt"]), (bt.TT_DUNG, bt.TT_SAP))
	t = bt.trang_thai_may(_may(chu_ky_ngay=0, vs_cuoi="2020-01-01"), "2026-12-16")
	la("chu kỳ 0: không nhắc lịch, không quá hạn", (t["tt"], t["han"], t["con_ngay"]), (bt.TT_KHONG_NHAC, None, None))
	t = bt.trang_thai_may(_may(ngung=1, hong_luc="2026-12-10 10:00:00"), "2026-12-16")
	la("ngưng dùng đứng trên hỏng", t["tt"], bt.TT_NGUNG)
	t = bt.trang_thai_may(_may(vs_cuoi="2026-12-15", hong_luc="2026-12-15 10:00:00"), "2026-12-16")
	la("có báo hỏng chưa sửa: đang hỏng dù đúng hạn", t["tt"], bt.TT_HONG)
	t = bt.trang_thai_may(_may(vs_cuoi="2026-12-15", hong_luc="2026-12-15 10:00:00", sua_luc="2026-12-15 16:30:00"), "2026-12-16")
	la("sửa sau lần báo: hết hỏng", t["tt"], bt.TT_DUNG)
	t = bt.trang_thai_may(_may(vs_cuoi="2026-12-15", hong_luc="2026-12-16 08:00:00", sua_luc="2026-12-15 16:30:00"), "2026-12-16")
	la("báo hỏng lại sau lần sửa: hỏng lại", t["tt"], bt.TT_HONG)


@ca("v838 chu kỳ: 0 là không nhắc (giữ 0, không thay mặc định), ô trống lấy mặc định theo loại, quá 365 là lỗi")
def _chu_ky():
	la("0", bt.doc_chu_ky(0), (0, ""))
	la("chuỗi 0", bt.doc_chu_ky("0"), (0, ""))
	la("30 ngày", bt.doc_chu_ky("30 ngày"), (30, ""))
	la("trống", bt.doc_chu_ky(""), (None, ""))
	la("None", bt.doc_chu_ky(None), (None, ""))
	dung("366 là lỗi", bool(bt.doc_chu_ky(366)[1]))
	dung("chữ là lỗi", bool(bt.doc_chu_ky("ba mươi")[1]))
	dung("âm là lỗi", bool(bt.doc_chu_ky("-5")[1]))
	diem = {"Q1": "Cửa hàng Giả"}
	# v889: bộ phận là Department của Nhân sự (bo_phan_chung), đường lưu truyền tập mã hợp lệ.
	bpc = {"Quầy - GIẢ": {"ma": "Quầy - GIẢ", "ten": "Quầy"}}
	goc = {"ten_may": "Tủ đông giả 2 cánh", "loai": "Máy lạnh", "diem": "Q1", "bo_phan_dung": "Quầy - GIẢ"}
	_cm = bt.chuan_may

	def _chuan(d, dm, bp=bpc):
		return _cm(d, dm, bp)
	s, loi = _chuan(goc, diem)
	la("máy lạnh để trống chu kỳ: 60 ngày", (loi, s["chu_ky_ngay"], s["ten_diem"]), ([], 60, "Cửa hàng Giả"))
	s, loi = _chuan(dict(goc, chu_ky_ngay=0), diem)
	la("chu kỳ 0 giữ nguyên", (loi, s["chu_ky_ngay"]), ([], 0))
	s, loi = _chuan(dict(goc, loai="Tủ đông"), diem)
	la("tủ đông mặc định 30", s["chu_ky_ngay"], 30)
	# Anh Việt chọn tách dàn nóng (16/12/2026): loại riêng, mặc định 90, chu kỳ 0 vẫn giữ 0.
	s, loi = _chuan(dict(goc, loai="Dàn nóng"), diem)
	la("dàn nóng là loại hợp lệ, mặc định 90", (loi, s["chu_ky_ngay"]), ([], 90))
	s, loi = _chuan(dict(goc, loai="Dàn nóng", chu_ky_ngay="0"), diem)
	la("dàn nóng chu kỳ 0 giữ 0", (loi, s["chu_ky_ngay"]), ([], 0))
	la("mọi loại có chu kỳ mặc định (số riêng của loại hoặc số của nhóm)",
		[x for x in bt.LOAI_MAY if not isinstance(bt.chu_ky_mac_dinh(x, bt.nhom_cua(x)), int)], [])
	la("loại riêng giữ số cũ v838", [bt.chu_ky_mac_dinh(x, bt.nhom_cua(x)) for x in ("Tủ đông", "Máy lạnh", "Dàn nóng")], [30, 60, 90])
	j = json.load(io.open(os.path.join(GOC, "vagabond", "doctype", "vagabond_thiet_bi", "vagabond_thiet_bi.json"), encoding="utf-8"))
	o = [x for x in j["fields"] if x["fieldname"] == "nhom"][0]["options"].split("\n")
	la("ô Nhóm máy trên doctype trùng danh sách nhóm (loại là chữ, Kho thêm được loại mới)", o, list(bt.NHOM_TEN))
	la("ô Bộ phận dùng nối Department của Nhân sự",
		[(x["fieldtype"], x.get("options")) for x in j["fields"] if x["fieldname"] == "bo_phan_dung"], [("Link", "Department")])
	s, loi = _chuan(dict(goc, bo_phan_dung="Cửa hàng"), diem)
	dung("chữ cũ Cửa hàng không còn là bộ phận hợp lệ", any("bộ phận" in x for x in loi))
	s, loi = _chuan({}, diem)
	la("phiếu rỗng: đủ 4 lỗi (tên, loại, điểm, bộ phận)", len(loi), 4)
	s, loi = _chuan(dict(goc, diem="KHONG_CO"), diem)
	dung("điểm không có trong danh mục là lỗi (không gõ tay mã)", any("điểm" in x for x in loi))
	s, loi = _chuan(dict(goc, lan_ve_sinh_truoc="hôm qua"), diem)
	dung("ngày trước hỏng là lỗi", any("không đọc được" in x for x in loi))
	s, loi = _chuan(dict(goc, anh="https://ngoai.invalid/a.jpg"), diem)
	dung("ảnh đường ngoài là lỗi", any("Ảnh" in x for x in loi))


@ca("v838 ghi nhật ký: Vệ sinh bắt ảnh trước, sau; ngày trong 30 ngày; Báo hỏng phải nói bị gì; tiền sửa 0 giữ 0")
def _ghi():
	hn = "2026-12-16"
	s, loi = bt.chuan_ghi("Vệ sinh", {"anh_truoc": "/files/a.jpg"}, hn)
	dung("thiếu ảnh sau là lỗi", any("ảnh sau" in x for x in loi))
	s, loi = bt.chuan_ghi("Vệ sinh", {"anh_truoc": "/files/a.jpg", "anh_sau": "/files/b.jpg"}, hn)
	la("đủ ảnh: ngày mặc định hôm nay", (loi, s["ngay"]), ([], hn))
	s, loi = bt.chuan_ghi("Vệ sinh", {"anh_truoc": "/files/a.jpg", "anh_sau": "/files/../b.jpg"}, hn)
	dung("đường ảnh có .. là lỗi", bool(loi))
	s, loi = bt.chuan_ghi("Vệ sinh", {"anh_truoc": "/files/a.jpg", "anh_sau": "/files/b.svg"}, hn)
	dung("ảnh svg là lỗi", bool(loi))
	_, loi = bt.chuan_ghi("Vệ sinh", {"anh_truoc": "/files/a.jpg", "anh_sau": "/files/b.jpg", "ngay": "2026-12-17"}, hn)
	dung("ngày tương lai là lỗi", bool(loi))
	_, loi = bt.chuan_ghi("Vệ sinh", {"anh_truoc": "/files/a.jpg", "anh_sau": "/files/b.jpg", "ngay": "2026-11-16"}, hn)
	la("đúng 30 ngày trước vẫn ghi được", loi, [])
	_, loi = bt.chuan_ghi("Vệ sinh", {"anh_truoc": "/files/a.jpg", "anh_sau": "/files/b.jpg", "ngay": "2026-11-15"}, hn)
	dung("31 ngày trước là lỗi", bool(loi))
	_, loi = bt.chuan_ghi("Báo hỏng", {}, hn)
	dung("báo hỏng trống là lỗi", bool(loi))
	s, loi = bt.chuan_ghi("Báo hỏng", {"loi": ["Không lạnh", "Lỗi bịa"]}, hn)
	la("lỗi lạ bị bỏ, lỗi đúng giữ", (loi, s["loi"]), ([], "Không lạnh"))
	s, loi = bt.chuan_ghi("Báo hỏng", {"ghi_chu": "  Cửa   kêu  "}, hn)
	la("chỉ ghi chữ cũng được", loi, [])
	s, loi = bt.chuan_ghi("Đã sửa", {"so_tien": 0}, hn)
	la("tiền 0 giữ 0", (loi, s["so_tien"]), ([], 0))
	s, loi = bt.chuan_ghi("Đã sửa", {"so_tien": ""}, hn)
	la("tiền trống là None", (loi, s["so_tien"]), ([], None))
	s, loi = bt.chuan_ghi("Đã sửa", {"so_tien": "1.200.000 đ"}, hn)
	la("tiền có chấm, đ", s["so_tien"], 1200000)
	_, loi = bt.chuan_ghi("Đã sửa", {"so_tien": "1tr2"}, hn)
	dung("tiền chữ là lỗi", bool(loi))
	_, loi = bt.chuan_ghi("Bịa", {}, hn)
	dung("loại lạ là lỗi", bool(loi))
	nem("tiền âm", lambda: bt.doc_tien(-5), ValueError)


@ca("v838 bậc nhắc: 24 giờ nhóm bộ phận, 72 giờ Ban giám đốc; chưa trễ không nhắc; trễ tính theo ngày trọn")
def _bac():
	la("chưa tới hạn", bt.bac_nhac(3, 24, 72), 0)
	la("hạn hôm nay", bt.bac_nhac(0, 24, 72), 0)
	la("không có hạn", bt.bac_nhac(None, 24, 72), 0)
	la("trễ 1 ngày", bt.bac_nhac(-1, 24, 72), 1)
	la("trễ 2 ngày", bt.bac_nhac(-2, 24, 72), 1)
	la("trễ 3 ngày", bt.bac_nhac(-3, 24, 72), 2)
	la("giờ bậc 1 sửa 48", bt.bac_nhac(-1, 48, 72), 0)
	la("bậc 2 bỏ trống chỉ bậc 1", bt.bac_nhac(-9, 24, 0), 1)
	la("nhóm Bán hàng", bt.ma_tin_nhom("Bán hàng"), "bh_bao_tri")
	la("nhóm Bếp", bt.ma_tin_nhom("Bếp"), "bep_bao_tri")
	la("lạ thì về Kho", bt.ma_tin_nhom("Bịa"), "kho_bao_tri")
	la("máy cũ chưa chọn bộ phận Nhân sự: theo chữ cũ Cửa hàng", bt.nhom_tin_may(None, "Cửa hàng"), "Bán hàng")


@ca("v838 tin sáng Kho: hỏng trước, quá hạn trễ nhiều trước, sắp tới gần trước; không có số tiền")
def _tin_sang():
	ds = [{"ten_may": "Sắp xa", "ten_diem": "A", "tt": bt.TT_SAP, "con_ngay": 6},
		{"ten_may": "Trễ ít", "ten_diem": "A", "tt": bt.TT_QUA_HAN, "con_ngay": -1},
		{"ten_may": "Đúng", "ten_diem": "A", "tt": bt.TT_DUNG, "con_ngay": 20},
		{"ten_may": "Hỏng", "ten_diem": "B", "tt": bt.TT_HONG, "con_ngay": 9},
		{"ten_may": "Trễ nhiều", "ten_diem": "A", "tt": bt.TT_QUA_HAN, "con_ngay": -10},
		{"ten_may": "Sắp gần", "ten_diem": "A", "tt": bt.TT_SAP, "con_ngay": 1}]
	d = bt.dong_tin_sang(ds)
	la("thứ tự", [x.split(",")[0].replace("Đang hỏng: ", "") for x in d], ["Hỏng", "Trễ nhiều", "Trễ ít", "Sắp gần", "Sắp xa"])
	dung("không chữ đ, số tiền", not any(re.search(r"\d{3}\.\d{3}|đồng", x) for x in d))
	la("câu trễ", bt.cau_han({"tt": bt.TT_QUA_HAN, "con_ngay": -10}), "vệ sinh trễ 10 ngày")
	la("câu hôm nay", bt.cau_han({"tt": bt.TT_SAP, "con_ngay": 0}), "hạn vệ sinh hôm nay")


@ca("v838 chi phí năm: chỉ lần Đã sửa trong năm của hôm nay, tiền trống là 0")
def _chi_phi():
	ghi = [{"loai_ghi": "Đã sửa", "ngay": "2026-01-01", "so_tien": 1000000},
		{"loai_ghi": "Đã sửa", "ngay": "2026-12-31", "so_tien": None},
		{"loai_ghi": "Đã sửa", "ngay": "2025-12-31", "so_tien": 9000000},
		{"loai_ghi": "Vệ sinh", "ngay": "2026-06-01", "so_tien": 5}]
	la("2026", bt.chi_phi_nam(ghi, "2026-12-16"), (1000000, 2))


@ca("v838 nối đủ: màn TBI có địa chỉ, việc tự động mở màn có thật, tin Zalo đủ 5 mã, bản vá đăng ký")
def _noi():
	from vagabond import duong_app, kenh_zalo, viec_tu_dong as vtd, viec_can_lam as vcl
	man = {k: t for k, t, *_ in duong_app.MAN}
	la("khoá TBI", man.get("TBI"), "Thiết bị và bảo trì")
	ma = [x for x in vtd.VIEC if x["ma"] == "bao_tri_thiet_bi"]
	la("việc tự động bao_tri_thiet_bi: Kho, tắt sẵn, mở màn TBI",
		[(x["bo_phan"], x.get("mac_dinh"), x.get("man")) for x in ma], [("Kho", 0, "TBI")])
	for m in ("kho_bao_tri_sang", "kho_bao_tri", "bh_bao_tri", "bep_bao_tri", "bgd_bao_tri_qua_han"):
		dung("tin %s có trong danh mục" % m, m in kenh_zalo.TIN)
		dung("tin %s có mốc cho bản vá" % m, m in kenh_zalo.TIN_MOC)
	dung("loại bao_tri có trong Việc cần làm", "bao_tri" in [x[0] for x in vcl.LOAI_PHIEU])
	dung("nhân viên không có vai bán hàng vẫn thấy việc bảo trì", "bao_tri" in vcl.VIEC_KHONG_CAN_BAN_HANG)
	pt = io.open(os.path.join(GOC, "patches.txt"), encoding="utf-8").read()
	dung("patches.txt có bản vá tin", "vagabond.patches.v838_tin_bao_tri" in pt)
	dung("patches.txt có dong_bo_cau_truc #v863", "vagabond.patches.dong_bo_cau_truc #v863" in pt)
	for dt in ("vagabond_thiet_bi", "vagabond_bao_tri"):
		j = json.load(io.open(os.path.join(GOC, "vagabond", "doctype", dt, dt + ".json"), encoding="utf-8"))
		dung("%s chỉ System Manager ghi" % dt, all(p.get("role") == "System Manager" or not p.get("write") for p in j["permissions"]))
		dung("%s theo dõi thay đổi" % dt, j.get("track_changes") == 1)


@ca("v838 chọn thợ quen: hơn 50 nhà cung cấp vẫn tải đủ để ô tìm của hộp chọn tìm được mọi tên (Codex #804)")
def _ds_tho():
	import frappe
	ncc = [{"name": "NCC-%03d" % i, "supplier_name": "Thợ giả %03d" % i} for i in range(60)]

	class _R(dict):
		__getattr__ = dict.get

	def get_all(dt, filters=None, fields=None, order_by=None, limit_page_length=20, **k):
		la("chỉ đọc Supplier", dt, "Supplier")
		return [_R(x) for x in (ncc if not limit_page_length else ncc[:limit_page_length])]
	cu = (frappe.get_all, bt._kiem_sua)
	frappe.get_all, bt._kiem_sua = get_all, (lambda: None)
	try:
		ds = bt.ds_tho()
	finally:
		frappe.get_all, bt._kiem_sua = cu
	la("đủ 60 thợ", len(ds), 60)
	la("thợ cuối vẫn có", ds[-1], {"name": "NCC-059", "ten": "Thợ giả 059"})


@ca("v838 tin máy: mã tin ghi bằng chữ ở nơi gửi, Kho không có số tiền, mỗi bậc một khoá")
def _noi_gui():
	s = io.open(os.path.join(GOC, "bao_tri.py"), encoding="utf-8").read()
	for m in ("kho_bao_tri_sang", "kho_bao_tri", "bh_bao_tri", "bep_bao_tri", "bgd_bao_tri_qua_han"):
		dung("nơi gửi %s" % m, 'ma_tin="%s"' % m in s)
	for k in ("bt_sang:", "bt_bgd:", "bt_bp:", "bt_hong:"):
		dung("khoá %s" % k, '"%s' % k in s)


@ca("v838 màn app: lọc chip, đếm trên cả sổ, Đã sửa chỉ khi hỏng, tem QR mở đúng máy, trả lời muộn không đè màn mới, nháp mở lại")
def _hanh_vi():
	goi = os.path.normpath(os.path.join(os.path.dirname(__file__), "hanh_vi", "bao_tri_838.js"))
	r = subprocess.run(["node", goi], capture_output=True)
	la("node chạy được: " + r.stderr.decode("utf-8")[:300], r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8") or "{}")
	la("không nổ ngầm", k.get("no_nen"), [])
	la("QR: đúng đường mới nhận mã", k.get("qr"), ["TB-00001", "", "", "", "TB-00002"])
	la("đếm chip: cần làm 3, đang hỏng 1, quá hạn 1, tất cả 5; lọc điểm Q1 còn 2 cần làm; đang chọn một chip thì chip khác vẫn đếm cả sổ",
		k.get("dem"), {"tat_ca": 5, "can_lam": 3, "hong": 1, "qua": 1, "q1_can": 2, "khi_chon": [5, 1]})
	la("thứ tự dòng: hỏng, quá hạn, sắp tới", k.get("xep"), ["TB-00003", "TB-00001", "TB-00002", "TB-00004", "TB-00005"])
	la("chip mặc định Cần làm chỉ hiện 3 máy cần làm", k.get("hien_can_lam"), ["TB-00003", "TB-00001", "TB-00002"])
	la("máy hỏng: nút Đã sửa, không Đã vệ sinh", k.get("nut_hong"), {"sua": True, "vs": False, "hong": True})
	la("máy đúng hạn: nút Đã vệ sinh, không Đã sửa", k.get("nut_tot"), {"sua": False, "vs": True, "hong": True})
	la("nhân viên không quyền: chỉ Báo hỏng", k.get("nut_nv"), {"sua": False, "vs": False, "hong": True})
	la("mở máy trên mạng chậm rồi quay lại: không vẽ chi tiết đè danh sách", k.get("cham"), {"ve_them": 0, "dinh_ds": True})
	la("ghi Vệ sinh dở, tải lại app: mở lại từ Phiếu đang soạn dở đúng máy, đúng chữ", k.get("nhap"),
		{"so": 1, "loai": "bao_tri_ghi", "may": "TB-00001", "loai_ghi": "Vệ sinh", "ghi_chu": "Lau dàn giả"})
	# Codex #804: trả lời lưu về sau khi người dùng đã rời form.
	la("Lưu máy chậm, đã sang form máy khác: không vẽ đè, form mới còn nguyên", k.get("roi_may"),
		{"f": "TB-00001", "d": "TB-00001", "o_form": True, "ve_them": 0})
	la("Lưu Vệ sinh chậm, đã sang Báo hỏng máy khác: không xoá form, không lùi màn", k.get("roi_ghi"),
		{"g": "Báo hỏng/TB-00001", "d": "TB-00001", "dai": 0, "ve_them": 0})
	la("Lưu chậm, đã về chi tiết đúng máy đó: chi tiết vẽ lại với số mới", k.get("roi_ve_ct"),
		{"d": "Đã lưu TB-00004", "ct": True, "moi": True})
	la("đứng yên chờ lưu: về chi tiết như cũ", k.get("dung_yen"), {"d": "Đã lưu TB-00004", "f": True, "ct": True})
	la("app mở qua đêm: lần ghi mới lấy ngày hôm nay, ô ngày cho chọn hôm nay, qua ngày đọc lại cài đặt", k.get("qua_dem"),
		{"ngay": True, "max": True, "doc_lai": 1})
