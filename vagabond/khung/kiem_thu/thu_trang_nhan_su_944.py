"""v944 Trang Biến động nhân sự cho Phòng Nhân sự, lịch sử sửa, phép cộng dần, tệp theo bảng lương.

Anh Việt 22/12/2026: Phòng Nhân sự tự đăng nhập xem đúng lúc này, không vào app; nhân viên sửa thì
trang tự có, có lịch sử; phép tính theo cách bảng lương Adecco (mốc còn lại, mỗi tháng thêm 1 ngày).
Dữ liệu giả cùng dạng.
"""
import datetime as dt
import io
import json
import os
import re
import subprocess
import sys
import types

from vagabond.khung.kiem_thu.nen import ca, dung, la

if "frappe.rate_limiter" not in sys.modules:
	sys.modules["frappe.rate_limiter"] = types.ModuleType("frappe.rate_limiter")
	sys.modules["frappe.rate_limiter"].rate_limit = lambda **k: (lambda f: f)

from vagabond import bang_ns as b  # noqa: E402
from vagabond import cham_cong as cc  # noqa: E402
from vagabond import chuyen_ho_so as ch  # noqa: E402
from vagabond import lich_su_ns as ls  # noqa: E402
from vagabond import tep_luong_mau as tm  # noqa: E402
from vagabond import ten_mien as mien  # noqa: E402
from vagabond import trang_doi_tac_ns as tr  # noqa: E402
from vagabond import yeu_cau_ns as yc  # noqa: E402

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
D = dt.date
LN = {"ma": "pn", "ngay_nam": 12, "toi_da_thang": 3, "cach_cong": "thang"}


def _doc(p):
	with open(os.path.join(GOC, p), encoding="utf-8") as f:
		return f.read()


def _moc(so, den="2026-11-30"):
	return json.dumps({"moc": {"pn": {"den": den, "so": so}}})


def _con(goc, da, d):
	return yc.con_dan(LN, goc, yc.theo_thang(da, goc["den"]), d)["con_nam"]


# ------------------------------------------------------------- phép cộng dần

@ca("v944 phép cộng dần: mốc 30/11 còn 5, tháng 12 được 6, sang năm cộng tiếp; ngày nghỉ trước mốc không trừ lần hai")
def _dan():
	g = yc.goc_phep(_moc(5), "pn", "2024-01-01", True)
	la("có mốc thì không xét thử việc", (g["so"], g["moc"], g["thu_viec"]), (5.0, 1, 0))
	la("tháng mốc", _con(g, [], D(2026, 11, 15)), 5)
	la("01/12", _con(g, [], D(2026, 12, 1)), 6)
	la("31/12", _con(g, [], D(2026, 12, 31)), 6)
	la("28/02/2027", _con(g, [], D(2027, 2, 28)), 8)
	la("nghỉ 28/11 tới 02/12 chỉ trừ 2 ngày sau mốc", _con(g, [("2026-11-28", "2026-12-02")], D(2026, 12, 20)), 4)
	la("nửa ngày", _con(yc.goc_phep(_moc(2.5), "pn", None, False), [], D(2026, 12, 5)), 3.5)
	la("mốc 0 vẫn là mốc", yc.goc_phep(_moc(0), "pn", None, False)["so"], 0.0)
	la("không âm", _con(g, [("2026-12-01", "2026-12-20")], D(2026, 12, 20)), 0)


@ca("v944 phép cộng dần: ngày đã duyệt ở tháng sau trừ bằng phép tháng đó, thiếu mới lấn phép đang có")
def _dan_sau():
	g = yc.goc_phep(_moc(1), "pn", None, False)
	la("tháng 12 còn 2, tháng 1 đã duyệt 1 ngày: vẫn 2", _con(g, [("2027-01-05", "2027-01-05")], D(2026, 12, 10)), 2)
	la("tháng 1 đã duyệt 3 ngày: tháng 12 hết phép", _con(g, [("2027-01-05", "2027-01-07")], D(2026, 12, 10)), 0)


@ca("v944 phép cộng dần: người chưa có mốc cộng từ tháng vào làm (sớm nhất 6/2026); đang thử việc là 0, hết thử việc được cộng lại từ đầu")
def _dan_moi():
	la("vào 20/12, hết thử việc, tháng 2", _con(yc.goc_phep("", "pn", "2026-12-20", False), [], D(2027, 2, 5)), 3)
	la("vào từ 2020 cũng chỉ cộng từ 6/2026", _con(yc.goc_phep("", "pn", "2020-03-01", False), [], D(2026, 12, 5)), 7)
	p = yc.con_dan(LN, yc.goc_phep("", "pn", "2026-12-20", True), {}, D(2027, 1, 5))
	la("thử việc", (p["con_nam"], p["thu_viec"]), (0, 1))
	la("không có ngày vào làm lẫn mốc thì tính cách cũ", yc.goc_phep("", "pn", None, False), None)
	la("ngày hết thử việc vẫn là thử việc", yc.dang_thu_viec("2027-01-31", None, D(2027, 1, 31)), True)
	la("hôm sau thì hết", yc.dang_thu_viec("2027-01-31", None, D(2027, 2, 1)), False)
	la("đã ghi chính thức sớm", yc.dang_thu_viec("2027-01-31", "2027-01-10", D(2027, 1, 12)), False)
	la("xem lại tháng cũ: chính thức từ 01/12 thì 30/11 còn thử việc, 01/12 thì hết",
		[yc.dang_thu_viec("2026-12-31", D(2026, 12, 1), x) for x in (D(2026, 11, 30), D(2026, 12, 1))], [True, False])
	da_dung = json.dumps({"2026": {"pn": {"so": 2}}})
	la("đã dùng trên iPOS vẫn trừ", _con(yc.goc_phep(da_dung, "pn", "2026-06-10", False), [], D(2026, 12, 5)), 5)


@ca("v944 phép cộng dần: ô hỏng không làm vỡ; 14 ngày một năm làm tròn xuống nửa ngày; câu cho người nộp, người duyệt không nói trong năm")
def _dan_chu():
	la("ô hỏng", [yc.doc_moc(x, "pn") for x in ("hỏng", "[]", "{}", None, '{"moc": 3}', '{"moc":{"pn":{"so":null}}}')], [None] * 6)
	la("14 ngày", [yc.ngay_cong(14, n) for n in (1, 6, 12)], [1.0, 7.0, 14.0])
	p = yc.con_dan(LN, yc.goc_phep(_moc(0.5), "pn", None, False), {}, D(2026, 12, 5))
	la("dòng duyệt", yc.chu_phep(p), "đang có 1,5 ngày phép")
	la("vượt", yc.canh_bao_phep(p, 2, "2026-12-05", "2026-12-06"), "Xin 2 ngày, số ngày phép đang có chỉ còn 1,5.")
	la("đủ", yc.canh_bao_phep(p, 1, "2026-12-05", "2026-12-05"), "")
	tv = yc.con_dan(LN, dict(yc.goc_phep(_moc(0.5), "pn", None, False), thu_viec=1), {}, D(2026, 12, 5))
	dung("thử việc", "đang thử việc" in yc.canh_bao_phep(tv, 1, "2026-12-05", "2026-12-05") and "thử việc" in yc.chu_phep(tv))


@ca("v944 loại nghỉ: cách cộng mỗi tháng chỉ khi có số ngày mỗi năm; cài đặt cũ giữ cách cả năm")
def _loai():
	def c(**k):
		return cc.chuan_loai_nghi(dict({"ten": "Phép năm", "ma": "pn"}, **k))[1]["cach_cong"]
	la("bốn trường hợp", (c(ngay_nam=12, cach_cong="thang"), c(ngay_nam=12), c(cach_cong="thang"), c(ngay_nam=12, cach_cong="lạ")), ("thang", "nam", "nam", "nam"))


@ca("v944 nhập số phép còn lại: tháng phải đã hết; đúng số và đúng tháng thì Giữ nguyên; số 0 vẫn ghi; bảng cũ hơn số trên app thì không đè")
def _nhap():
	hn = D(2026, 12, 22)
	la("tháng", [ch.den_moc(x, hn) for x in ("2026-11", "2026-12", "2025-01", "", None, "2026-13")], [D(2026, 11, 30)] + [None] * 5)
	la("cuối tháng 2", ch.den_moc("2027-02", D(2027, 3, 1)), D(2027, 2, 28))
	bang = [["Họ tên", "Email", "Số ngày phép còn lại"], ["A", "a@example.com", 5], ["B", "b@example.com", 0], ["C", "c@example.com", 2.5], ["D", "d@example.com", 1]]
	ds, loi = ch.doc_bang_phep(bang, True)
	la("đọc", (len(ds), loi), (4, ""))
	dung("đưa nhầm bảng đã dùng thì báo", "còn lại" in ch.doc_bang_phep([["Email", "Số ngày phép đã dùng"], ["a@example.com", 1]], True)[1])
	co = {k + "@example.com": {"ho_so": k, "ho_ten": k, "phep_ipos": v} for k, v in (("a", _moc(5)), ("b", ""), ("c", _moc(2.5, "2026-10-31")), ("d", _moc(4, "2026-12-31")))}
	kh = ch.ke_hoach_phep(ds, co, "pn", 2026, D(2026, 11, 30))
	la("kết quả", [x["kq"] for x in kh["dong"]], [ch.PH_GIU, ch.PH_SE_GHI, ch.PH_SE_GHI, ch.PH_LOI])
	la("Codex #925: số 0 vẫn là 0 tới lúc ghi, trống và sai mới là không có", [x["so"] for x in kh["dong"]], [5.0, 0.0, 2.5, 1.0])
	tho0 = ch.ghi_moc("", "pn", D(2026, 11, 30), kh["dong"][1]["so"], "x", "2026-12-22 10:00:00")
	la("còn 0 tới 30/11 thì tháng 12 được 1 ngày, không tính lại từ ngày vào làm",
		yc.con_dan({"ngay_nam": 12}, yc.goc_phep(tho0, "pn", D(2026, 1, 1), 0), {}, D(2026, 12, 22))["con_nam"], 1.0)
	tho = ch.ghi_moc(json.dumps({"2026": {"pn": {"so": 3}}}), "pn", D(2026, 11, 30), 5, "x", "2026-12-22 10:00:00")
	la("giữ số đã dùng, thêm mốc", (yc.doc_phep_ngoai(tho, "pn", 2026), yc.doc_moc(tho, "pn")), (3.0, {"den": D(2026, 11, 30), "so": 5.0}))


@ca("v944 ai nằm trên trang gửi Phòng Nhân sự: chưa chọn thì bộ phận Giám đốc ẩn, còn lại hiện; Kế toán chọn thì theo Kế toán")
def _duoc_hien():
	la("mặc định", [b.duoc_hien("", x) for x in ("Giám đốc", " giám  đốc ", "Kho", "", None)], [False, False, True, True, True])
	la("đã chọn", (b.duoc_hien("Hiện", "Giám đốc"), b.duoc_hien("Ẩn", "Kho")), (True, False))


@ca("v944 Codex #925: lịch sử đi kèm danh sách không mang giá trị của mục kín; mục thường giữ nguyên trước, sau")
def _doi_kin():
	x = {"nhan_vien": "N1", "cu": "079000000001", "moi": "079000000002"}
	for muc in b.KIN + ("tai_khoan",):
		r = b.doi_cho_danh_sach(dict(x, muc=muc))
		dung(muc, "0790000000" not in json.dumps(r) and r["moi"].startswith("Đã đổi"))
	la("mục thường", b.doi_cho_danh_sach(dict(x, muc="email")), dict(x, muc="email"))
	dung("trang gọi đúng hàm che", 'doi_cho_danh_sach(x) for x in d["thay_doi"]' in _doc("vagabond/trang_doi_tac_ns.py"))


# ------------------------------------------------------------- lịch sử, tự sửa

HS = {"ho_ten": "Nguyễn Thị Mẫu", "email": "cu@example.com", "so_tai_khoan": "1110000071", "ngan_hang": "Ngân hàng Mẫu", "chu_tai_khoan": "NGUYEN THI MAU",
	"so_cccd": "079000000071", "ngay_sinh": D(2000, 1, 1), "noi_o": "1 Đường Mẫu"}


@ca("v944 lịch sử: chỉ ghi mục thật sự đổi; số tài khoản, căn cước chỉ 4 số cuối; hai số trùng 4 số cuối vẫn là đổi")
def _lich_su():
	la("đổi email", ls.so_sanh(HS, dict(HS, email="moi@example.com")), [("email", "cu@example.com", "moi@example.com")])
	la("ngày kiểu chữ không tính là đổi", ls.so_sanh(HS, dict(HS, ngay_sinh="2000-01-01")), [])
	r = ls.so_sanh(HS, dict(HS, so_tai_khoan="2220000071"))
	la("cùng 4 số cuối vẫn ghi", [x[0] for x in r], ["tai_khoan"])
	dung("không lộ số đầy đủ", "2220000071" not in json.dumps(r) and "số cuối 0071" in r[0][2])
	dung("căn cước", "079000000072" not in str(ls.so_sanh(HS, dict(HS, so_cccd="079000000072"))))


@ca("v944 tự sửa: chỉ năm ô, email sai dạng bị chặn, không xoá trống ô đang có, ô lạ bị bỏ qua")
def _tu_sua():
	la("ô lạ bị bỏ", ls.kiem_tu_sua({"ho_ten": "Tên Khác", "so_tai_khoan": "9"}, HS)[1], {})
	la("áp email", ls.kiem_tu_sua({"email": " Moi@Example.com "}, HS), ("", {"email": "moi@example.com"}))
	dung("email sai", bool(ls.kiem_tu_sua({"email": "moi@"}, HS)[0]))
	dung("xoá trống", "không để trống" in ls.kiem_tu_sua({"noi_o": ""}, HS)[0])
	dung("tên chủ khác", bool(ls.luu_y_tai_khoan("Nguyễn Thị Mẫu", "TRAN VAN B")) and not ls.luu_y_tai_khoan("Nguyễn Thị Mẫu", "NGUYEN THI MAU"))


@ca("v944 xác nhận tài khoản: chỉ yêu cầu đang chờ; Kế toán không tự xác nhận số của mình, giám đốc thì được; từ chối phải có lý do")
def _xac_nhan():
	k = ls.kiem_xu_ly
	la("được", k(ls.CHO, True, False, False, True, ""), "")
	dung("đã xử lý", bool(k(ls.DA_DOI, True, False, False, True, "")))
	dung("của mình", bool(k(ls.CHO, True, False, True, True, "")) and not k(ls.CHO, True, True, True, True, ""))
	dung("vai khác", bool(k(ls.CHO, False, False, False, True, "")))
	dung("thiếu lý do", bool(k(ls.CHO, True, False, False, False, " ")) and not k(ls.CHO, True, False, False, False, "Sai số"))


# ------------------------------------------------------------- trang và đăng nhập

@ca("v944 đường: trang chỉ có ở '/' của hr; tên miền khách, app, ERP không mở được trang này và trang khách không có link sang hr, ERP")
def _duong():
	m = mien.MIEN_NS
	la("bốn đường", (tr.la_trang(m, "/", m), tr.la_trang(m.upper() + ":443", "", m), tr.la_trang(m, "/bep", m), tr.la_trang(mien.MIEN_APP, "/", m)), (True, True, False, False))
	khac = (mien.MIEN_APP, mien.MIEN_DESK, mien.MIEN_GIAO, "vagabond.s.frappe.cloud") + tuple(mien.CAC_MIEN_KHACH)
	la("miền khác không mở được", [(h, d) for h in khac for d in ("/", "/doi-tac-nhan-su", "/hr") if tr.la_trang(h, d, m)], [])
	la("hr không ra trang khách, app, Desk, đăng nhập nội bộ",
		[mien.chuyen_mien_ns(m, d) for d in ("/banh", "/mon/x", "/thanh-vien", "/tt/x", "/bep", "/app", "/desk", "/login", "/doi-tac-nhan-su")], ["/"] * 9)
	la("miền khác không bị đẩy sang hr", [h for h in khac if mien.chuyen_mien_ns(h, "/banh")], [])
	goc, lech = os.path.join(GOC, "vagabond"), []
	for thu_muc in ("public/web_vue", "public/web_order", "www", "web_moi"):
		for g, _d, tep in os.walk(os.path.join(goc, thu_muc)):
			for t in tep:
				if t.endswith((".html", ".js", ".py", ".vue", ".css", ".xml", ".txt")):
					with open(os.path.join(g, t), encoding="utf-8", errors="ignore") as f:
						s = f.read()
					lech += ["%s: %s" % (t, x) for x in (mien.MIEN_NS, mien.MIEN_DESK) if x in s]
	la("trang khách không nhắc hr, erp", lech, [])
	dung("đăng ký trang", "vagabond.trang_doi_tac_ns.TrangDoiTacNS" in _doc("vagabond/hooks.py"))
	dung("có lịch dọn", '"vagabond.trang_doi_tac_ns.don_dep"' in _doc("vagabond/hooks.py"))


@ca("v944 mã đăng nhập: hết hạn, đã dùng, sai quá 5 lần đều không vào dù đúng mã; email sai dạng rỗng")
def _ma():
	bg = dt.datetime(2026, 12, 22, 9, 0)
	r = {"bam": "x", "so_lan_sai": 0, "da_dung": 0, "het_han": bg + dt.timedelta(minutes=1)}
	k = tr.ket_luan_ma
	la("đúng, sai", (k(r, "x", bg), k(r, "y", bg)), ("", "sai"))
	la("không vào", (k(None, "x", bg), k(dict(r, da_dung=1), "x", bg), k(dict(r, het_han=bg), "x", bg), k(dict(r, so_lan_sai=5), "x", bg)), ("het_han", "het_han", "het_han", "sai_qua_nhieu"))
	la("email", [tr.chuan_email(x) for x in (" A@Example.com ", "a@b", "a@b.com,c@d.com", None, "a" * 140 + "@b.com")], ["a@example.com", "", "", "", ""])
	la("các tháng qua năm", tr.cac_thang(D(2027, 1, 31), 3), ["2027-01", "2026-12", "2026-11"])


@ca("v944 danh sách không mang số căn cước, tài khoản, mã số thuế, địa chỉ; tình trạng đúng thứ tự nghỉ, thiếu, vừa đổi, đủ")
def _danh_sach():
	n = dict(HS, ngay_cap="2020-01-01", ma_so_thue="0000000071", thuong_tru="x", hon_nhan="x", nguoi_phu_thuoc="x", luong=None, nhan_vien="NV1")
	x = b.cho_danh_sach(n)
	la("không có ô kín", [k for k in b.KIN if k in x], [])
	la("thiếu lương", (x["thieu"], x["du_muc"], x["tong_muc"]), (["lương"], 4, 5))
	du = dict(n, luong=1)
	la("bốn tình trạng", [b.tinh_trang(dict(du, ngay_nghi="2026-12-20"))[0], b.tinh_trang(n, "Email")[0], b.tinh_trang(du, "Email"), b.tinh_trang(du)[0]],
		[b.NGHI, b.THIEU, (b.VUA_DOI, "Vừa đổi email"), b.DU])
	la("trong tháng", [b.trong_thang(*x, D(2026, 12, 1), D(2026, 12, 31)) for x in ((D(2027, 1, 1), None, "Active"), (None, D(2026, 11, 30), "Left"), (None, D(2026, 12, 1), "Left"), (None, None, "Left"))],
		[False, False, True, False])


# ------------------------------------------------------------- Excel

def _nguoi(**k):
	n = dict(HS, nhan_vien="NV1", ma="VG071", bo_phan="Kho", chuc_vu="Thủ kho", loai="Toàn thời gian", tinh_trang="Chính thức", ngay_sinh="2000-01-01",
		ngay_vao="2026-06-01", ngay_nghi="", ma_so_thue="0000000071", luong=8000000, luong_gio=None, cong=20, gio=160, phep_nam=12, phep_con=6.5, phep_thang=1,
		phep_theo_thang=[0] * 11 + [1], cach_luong="Lương theo tháng", ly_do_nghi="", phu_cap_so=None, ten_phu_cap="")
	n.update(k)
	return n


def _co_openpyxl():
	"""Máy CI tầng khung không có openpyxl: phần dựng tệp thật chạy ở bench (thu_trang_nhan_su_944)."""
	try:
		import openpyxl  # noqa: F401
		return True
	except ImportError:
		dung("vẫn bỏ ba nhóm số kín", {"so_cccd", "ma_so_thue", "so_tai_khoan"} <= set(tm.KIN))
		return False


def _tep(nguoi, kin, cham=None, doi=(), thang="2026-12"):
	from openpyxl import Workbook, load_workbook
	wb = Workbook()
	wb.remove(wb.active)
	tm.dung(wb, {"thang": thang, "nguoi": nguoi, "cham": cham or {}, "thay_doi": list(doi)}, kin)
	f = io.BytesIO()
	wb.save(f)
	f.seek(0)
	return load_workbook(f)


@ca("v944 Excel: đủ tám trang đúng tên và thứ tự; lương, phép, công vào đúng cột có tiêu đề; thuế, bảo hiểm để trống")
def _excel():
	if not _co_openpyxl():
		return
	wb = _tep([_nguoi()], False, {"NV1": {1: 8, 2: "AL"}})
	la("trang", wb.sheetnames, ["Salary", "12 2026", "Overtime", "AL", "MTF", "PC khác", "Resigned", "Changed data"])
	def tim(ws, v):
		return [(c.row, c.column) for hang in ws.iter_rows() for c in hang if c.value == v]
	la("lương ở cột G", [c for _r, c in tim(wb["Salary"], 8000000)], [7])
	la("phép còn ở cột Q trang AL", [c for _r, c in tim(wb["AL"], 6.5)], [17])
	ws = wb["12 2026"]
	hang = tim(ws, "VG071")[0][0]
	la("ngày 1, ngày 2", (ws.cell(hang, 11).value, ws.cell(hang, 12).value), (8, "AL"))
	for trang, cot, chu in (("Salary", 7, "lương"), ("AL", 17, "còn lại"), ("AL", 6, "email")):
		tieu = " ".join(str(wb[trang].cell(r, cot).value or "") for r in range(1, 14)).lower()
		dung("%s cột %d đúng tiêu đề %s" % (trang, cot, chu), chu in tieu or (chu == "lương" and "salary" in tieu))


def _cot_an(ws):
	"""Số thứ tự các cột đang ẩn. Khi đọc lại, openpyxl gộp cột liền nhau vào một khoảng min tới max."""
	return {c for d in ws.column_dimensions.values() if d.hidden for c in range(d.min, d.max + 1)}


@ca("v957 nghỉ vắt qua tháng: mỗi tháng tính với phép có tới tháng đó; phép tháng sau không cho mượn về tháng trước; mức tối đa cũng xét từng tháng")
def _nghi_qua_thang():
	cd = cc.lay_cai_dat({})
	def xin(so, tu, den, da=(), ln=LN):
		goc = yc.goc_phep(_moc(so, "2026-10-31"), "pn", None, False)
		p = yc.con_dan(ln, goc, yc.theo_thang(da, goc["den"]), D(*map(int, tu.split("-"))))
		du = {"ly_do": "việc nhà", "loai_nghi": "pn", "tu_ngay": tu, "den_ngay": den}
		so_ngay = (D(*map(int, den.split("-"))) - D(*map(int, tu.split("-")))).days + 1
		return yc.kiem_gui("nghi", du, None, cd, 0, "2026-11-20 09:00", p), yc.canh_bao_phep(p, so_ngay, tu, den)
	la("30/11 tới 01/12, mỗi tháng một ngày", xin(0, "2026-11-30", "2026-12-01"), ("", ""))
	la("29/11 tới 30/11 chỉ có một ngày", xin(0, "2026-11-29", "2026-11-30"),
		("Số ngày phép đang có là 1, xin 2 ngày. Chọn loại nghỉ khác.", "Xin 2 ngày, số ngày phép đang có chỉ còn 1."))
	la("29/11 tới 01/12: tháng 11 đã thiếu", xin(0, "2026-11-29", "2026-12-01"),
		("Tới hết tháng 11/2026 có 1 ngày phép, xin 2 ngày. Chọn loại nghỉ khác.", "Tới hết tháng 11/2026 xin 2 ngày, chỉ có 1 ngày phép."))
	la("30/11 tới 02/12: tháng 12 thiếu", xin(0, "2026-11-30", "2026-12-02"),
		("Tới hết tháng 12/2026 có 2 ngày phép, xin 3 ngày. Chọn loại nghỉ khác.", "Tới hết tháng 12/2026 xin 3 ngày, chỉ có 2 ngày phép."))
	da = [("2026-12-10", "2026-12-10")]
	la("phép tháng 12 đã duyệt cho ngày khác", bool(xin(0, "2026-11-30", "2026-12-01", da)[0]), True)
	la("qua năm mới", xin(0, "2026-12-31", "2027-01-02"), ("", ""))
	la("qua năm mới, thiếu", bool(xin(0, "2026-12-31", "2027-01-03")[0]), True)
	it = dict(LN, toi_da_thang=1)
	la("mức một ngày mỗi tháng, mỗi tháng một ngày", xin(5, "2026-11-30", "2026-12-01", ln=it), ("", ""))
	la("mức một ngày mỗi tháng, tháng 12 hai ngày", xin(5, "2026-11-30", "2026-12-02", ln=it),
		("Loại nghỉ này còn 1 ngày trong tháng 12/2026, xin 2 ngày.", "Tháng 12/2026 xin 2 ngày, loại nghỉ này chỉ còn 1 ngày trong tháng."))
	tv = yc.con_dan(LN, yc.goc_phep("", "pn", "2026-10-20", True), {}, D(2026, 11, 30))
	dung("thử việc qua tháng", "đang thử việc" in yc.canh_bao_phep(tv, 2, "2026-11-30", "2026-12-01"))
	json.dumps(tv)
	dung("màn duyệt đưa đúng khoảng ngày", "canh_bao_phep(pl, so, r.tu_ngay or r.ngay, r.den_ngay or r.ngay)" in _doc("vagabond/yeu_cau_ns.py"))


@ca("v957 Changed data: cột Effective Date là ngày hiệu lực của phiếu, không phải ngày duyệt; sửa hồ sơ thường thì là ngày sửa; hai ngày hiệu lực là hai dòng")
def _ngay_hieu_luc():
	doi = [{"luc": "2026-12-22 09:00", "hieu_luc": hl, "ma": "VG071", "ho_ten": "Người Thử", "muc": m, "moi": v} for hl, m, v in (
		("", "email", "moi@example.com"), ("2026-12-01", "chuc_vu", "Tổ trưởng"), ("2026-12-01", "ten_bo_phan", "Bếp"), ("2026-11-15", "loai_nv", "Toàn thời gian"))]
	ra = tm.dong_doi(doi)
	la("ngày từng dòng", [k[0] for k, _c in ra], ["2026-11-15", "2026-12-01", "2026-12-22"])
	la("cùng ngày hiệu lực thì một dòng", [len(c) for _k, c in ra], [1, 2, 1])
	if _co_openpyxl():
		ws = _tep([_nguoi()], False, None, doi)["Changed data"]
		la("cột Effective Date", [str(c.value)[:10] for h in ws.iter_rows(min_row=12, min_col=69, max_col=69) for c in h if c.value], ["2026-11-15", "2026-12-01", "2026-12-22"])


@ca("v957 lịch sử ở danh sách và ở hồ sơ từng người cùng một khuôn dòng, đủ ngày hiệu lực; không nơi nào tự dựng dòng riêng")
def _mot_khuon_dong():
	x = {"luc": dt.datetime(2026, 12, 22, 9, 0, 5), "nhan_vien": "NV1", "ho_ten": "Người Thử", "muc": "luong", "ten_muc": "Lương", "cu": None, "moi": "9 đ",
		"nguon": ls.NGUON_PHIEU, "hieu_luc": D(2026, 12, 1)}
	r = ls.mot_dong(x, "VG071")
	la("ngày hiệu lực, ngày sửa, ô trống", (r["hieu_luc"], r["luc"], r["cu"], r["ma"]), ("2026-12-01", "2026-12-22 09:00", "", "VG071"))
	la("sửa hồ sơ thường", ls.mot_dong(dict(x, hieu_luc=None))["hieu_luc"], "")
	la("hai nơi cùng gọi", [_doc(p).count("mot_dong(") for p in ("vagabond/bang_ns.py", "vagabond/trang_doi_tac_ns.py")], [1, 1])


@ca("v957 Excel: cột ngày hiện đúng số ngày của tháng; cột nào có số thì không bị ẩn, kể cả email và tài khoản ở trang Changed data")
def _excel_cot_an():
	if not _co_openpyxl():
		return
	ngay = set(range(tm.COT_NGAY_1, tm.COT_NGAY_1 + 31))
	doi = [{"luc": "2026-12-05 09:00", "ma": "VG071", "ho_ten": "Người Thử", "muc": k, "moi": "x"} for k in tm.COT_DOI]
	for thang, so in (("2026-11", 30), ("2026-12", 31), ("2027-02", 28), ("2028-02", 29)):
		wb = _tep([_nguoi(phu_cap_so=300000, ten_phu_cap="Gửi xe", ngay_nghi=thang + "-20")], False, {"NV1": {str(d): 8 for d in range(1, so + 1)}}, doi, thang)
		cham = wb["%s %s" % (thang[5:], thang[:4])]
		la("%s ẩn đúng cột ngày thừa" % thang, sorted(_cot_an(cham) & ngay), list(range(tm.COT_NGAY_1 + so, tm.COT_NGAY_1 + 31)))
		la("%s cột có số mà bị ẩn" % thang, [(ws.title, c.coordinate) for ws, tu in ((wb["Salary"], 15), (cham, 13), (wb["AL"], 6), (wb["MTF"], 2), (wb["PC khác"], 2),
			(wb["Resigned"], 12), (wb["Changed data"], 12)) for hang in ws.iter_rows(min_row=tu) for c in hang if c.value is not None and c.column in _cot_an(ws)], [])
		la("%s nhãn công" % thang, wb["PC khác"].cell(1, 11).value, "Công tháng %d" % int(thang[5:]))
	dung("cột mẫu ẩn mà app không có số thì vẫn ẩn", bool(_cot_an(wb["Salary"])) and bool(_cot_an(wb["Changed data"])))


@ca("v944 Excel: tệp gửi email không có căn cước, số tài khoản, mã số thuế; chữ nhân viên tự gõ bắt đầu bằng = không thành công thức")
def _excel_kin():
	if not _co_openpyxl():
		return
	def chu(wb):
		return " ".join(str(c.value) for ws in wb for hang in ws.iter_rows() for c in hang if c.value is not None)
	kin, du = chu(_tep([_nguoi()], True)), chu(_tep([_nguoi()], False))
	for so in ("079000000071", "1110000071", "0000000071"):
		dung("kín bỏ %s" % so[-4:], so not in kin.split() and so in du.split())
	wb = _tep([_nguoi(noi_o='=HYPERLINK("x")', ho_ten="=1+1")], False)
	la("không có ô công thức", [c.coordinate for ws in wb for hang in ws.iter_rows() for c in hang if c.data_type == "f"], [])


@ca("v944 mẫu bảng lương trong repo chỉ có tiêu đề: không email, không dãy số từ 8 chữ số")
def _mau_sach():
	s = _doc("vagabond/du_lieu/mau_bang_luong.json")
	la("không có dữ liệu người", (re.findall(r"[\w.]+@[\w.]+", s), re.findall(r"\d{8,}", s)), ([], []))


# ------------------------------------------------------------- màn hình

@ca("v944 trang và màn app: chữ người gõ được thoát ký tự, chip lọc nằm sau nút Lọc, phiên cũ về cửa đăng nhập, thẻ tự sửa chỉ của chính chủ")
def _man():
	r = subprocess.run(["node", os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "trang_nhan_su_944.js")], capture_output=True, text=True, timeout=60)
	dung("node: " + (r.stdout + r.stderr)[-600:], r.returncode == 0)
