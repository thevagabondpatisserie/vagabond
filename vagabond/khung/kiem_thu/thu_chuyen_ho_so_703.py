"""Ca kiểm v703: chuyển hồ sơ nhân viên đang làm từ iPOS HRM bằng tệp Excel (tài liệu nhân sự 8.2).

Anh Việt chốt 30/11/2026: tải tệp "Xuất Excel" của Danh sách nhân viên iPOS HRM lên app, chạy
thử, Chuyển thật. Khoá nối là mã nhân viên iPOS; chạy lại không tạo trùng, không ghi đè; không
chuyển lương, dân tộc, tôn giáo. Dữ liệu trong ca là dữ liệu giả cùng dạng.
"""

import ast
import json
import subprocess
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import chuyen_ho_so as ch

GOC = Path(__file__).resolve().parents[3]
TIEU_DE = ["STT", "Mã", "Nhân viên", "Email", "Số điện thoại", "Chi nhánh", "Bộ phận", "Chức vụ", "Level",
	"Ngày gia nhập công ty", "Ngày gia nhập chi nhánh", "Ngày gia nhập chi nhánh chính thức", "Chọn ngày sinh", "Giới tính",
	"Loại nhân viên", "Trạng thái thử việc", "Địa chỉ hiện tại", "Nơi thường trú", "Mức lương", "Ngân hàng",
	"Số tài khoản ngân hàng", "Số điện thoại khẩn cấp", "Tình trạng hôn nhân", "Dân tộc", "Tôn giáo", "Căn cước công dân",
	"Ngày cấp CCCD", "Mã số thuế", "Nghỉ ngày", "Lý do xin nghỉ"]


def _dong(ma, ten, email, **k):
	d = dict(zip(TIEU_DE, [""] * len(TIEU_DE)))
	d.update({"STT": 1, "Mã": ma, "Nhân viên": ten, "Email": email, "Số điện thoại": "0900000001", "Chi nhánh": "ĐIỂM MẪU",
		"Bộ phận": "SERVER", "Chức vụ": "Nhân viên", "Level": "--", "Ngày gia nhập công ty": "01/06/2025",
		"Chọn ngày sinh": "15/02/2000", "Giới tính": "Nữ", "Loại nhân viên": "Toàn thời gian", "Trạng thái thử việc": "Chính thức",
		"Địa chỉ hiện tại": "-", "Nơi thường trú": "1 Đường Mẫu", "Mức lương": "12345678", "Ngân hàng": "Ngân hàng Mẫu",
		"Số tài khoản ngân hàng": "000111222", "Số điện thoại khẩn cấp": "-", "Tình trạng hôn nhân": "Độc thân",
		"Dân tộc": "Kinh", "Tôn giáo": "Không", "Căn cước công dân": "-", "Ngày cấp CCCD": "-", "Mã số thuế": "-", "Nghỉ ngày": "-"})
	d.update(k)
	return [d[t] for t in TIEU_DE]


def _bang(*dong):
	return [TIEU_DE] + list(dong)


@ca("v703 đọc tệp iPOS: tìm dòng tiêu đề, '-' và '--' là trống, ngày dd/mm/yyyy, số điện thoại có số 0 đầu; tệp lạ báo lỗi")
def _doc():
	bg, loi = ch.doc_bang(_bang(_dong("A1", "Nhân Viên Một", "a1@example.com", **{"Số điện thoại": 900000001})))
	la("không lỗi", loi, "")
	b = ch.chuan_ban_ghi(bg[0])
	la("ngày", (b["ngay_vao"], b["ngay_sinh"]), ("2025-06-01", "2000-02-15"))
	la("trống", (b["noi_o"], b["so_cccd"], b["sdt_khan_cap"]), ("", "", ""))
	la("số điện thoại mất số 0 đầu vì Excel", b["sdt"], "0900000001")
	la("giới tính, hôn nhân theo chữ app", (b["gioi_tinh"], b["hon_nhan"]), ("Nữ", "Độc thân"))
	la("số dòng Excel", b["so_dong"], 2)
	la("dòng tiêu đề nằm dưới dòng tên bảng", ch.doc_bang([["Danh sách nhân viên"], []] + _bang(_dong("A1", "X", "x@example.com")))[0][0]["so_dong"], 4)
	dung("tệp lạ", "Danh sách nhân viên" in ch.doc_bang([["Tên", "Tuổi"], ["a", 1]])[1])
	dung("tệp rỗng", "không có dòng" in ch.doc_bang(_bang([""] * len(TIEU_DE)))[1])
	la("ngày sai", [ch.doc_ngay(v) for v in ("31/02/2025", "abc", "-", "2025-12-31")], ["", "", "", "2025-12-31"])


@ca("v703 không đọc lương, dân tộc, tôn giáo: không có trong bản ghi, không có trong khoá cột")
def _khong_luong():
	bg, _l = ch.doc_bang(_bang(_dong("A1", "Nhân Viên Một", "a1@example.com")))
	b = ch.chuan_ban_ghi(bg[0])
	gia_tri = json.dumps(b, ensure_ascii=False)
	dung("không có lương", "12345678" not in gia_tri)
	dung("không có Kinh", "Kinh" not in gia_tri)
	for c in ("Mức lương", "Dân tộc", "Tôn giáo"):
		dung("không đọc cột %s" % c, c not in ch.COT and c in ch.COT_BO)


@ca("v703 chạy thử: dòng thiếu mã, thiếu email, đã nghỉ, trùng mã hay trùng email trong tệp bị bỏ qua có lý do; người đã có không ghi đè, báo ô khác")
def _ke_hoach():
	bg, _l = ch.doc_bang(_bang(
		_dong("A1", "Nhân Viên Một", "a1@example.com"),
		_dong("", "Quản Lý Chung", "chung@example.com"),
		_dong("A3", "Nhân Viên Ba", "-"),
		_dong("A4", "Nhân Viên Bốn", "a4@example.com", **{"Nghỉ ngày": "01/11/2026"}),
		_dong("A1", "Nhân Viên Một Lặp", "khac@example.com"),
		_dong("A6", "Nhân Viên Sáu", "A1@EXAMPLE.COM"),
		_dong("A7", "Nhân Viên Bảy", "a7@example.com", **{"Số điện thoại": "0900000999"}),
	))
	cu = {"name": "HSNS-1", "ho_ten": "Nhân Viên Bảy", "sdt": "0900000001", "ngay_sinh": "2000-02-15"}
	kh = ch.ke_hoach(bg, {"A7": cu}, {}, [("PV-GIA", "Phục vụ")])
	kq = [(d["ma_ipos"], d["kq"]) for d in kh["dong"]]
	la("kết quả", kq, [("A1", "se_tao"), ("", "bo_qua"), ("A3", "bo_qua"), ("A4", "bo_qua"), ("A1", "bo_qua"), ("A6", "bo_qua"), ("A7", "da_co")])
	ly = [d["ly_do"] for d in kh["dong"]]
	dung("lý do thiếu mã", "Chưa có mã" in ly[1])
	dung("lý do email", "email" in ly[2])
	dung("lý do nghỉ", "nghỉ việc" in ly[3])
	dung("trùng mã", "Trùng mã" in ly[4])
	dung("trùng email không phân biệt hoa thường", "Trùng email" in ly[5])
	dung("ô khác", "Số điện thoại" in kh["dong"][6]["khac"] and "Ngày sinh" not in kh["dong"][6]["khac"])
	la("đếm", {k: kh["dem"][k] for k in ("se_tao", "da_co", "bo_qua", "tong")}, {"se_tao": 1, "da_co": 1, "bo_qua": 5, "tong": 7})
	la("người đã có theo email cũng là Đã có", ch.ke_hoach(bg[:1], {}, {"a1@example.com": {"name": "HS"}}, [])["dong"][0]["kq"], "da_co")
	dung("dòng Sẽ tạo báo phần thiếu", "Số căn cước" in kh["dong"][0]["thieu"])


@ca("v703 Codex #637: Chuyển thật dùng đúng dòng Sẽ tạo; dòng trùng mã phía sau (bị Bỏ qua) không bao giờ được dùng")
def _dong_dung():
	bg, _l = ch.doc_bang(_bang(
		_dong("A1", "Nhân Viên Đúng", "a1@example.com"),
		_dong("A1", "Nhân Viên Sai", "sai@example.com", **{"Số điện thoại": "0900000999"}),
	))
	kh = ch.ke_hoach(bg, {}, {}, [])
	b = ch.dong_duoc_chon(bg, kh["dong"], "A1")
	la("lấy dòng đầu", (b["ho_ten"], b["email"], b["sdt"]), ("Nhân Viên Đúng", "a1@example.com", "0900000001"))
	nguon = (GOC / "vagabond" / "chuyen_ho_so.py").read_text()
	t = nguon[nguon.index("def lam_chuyen("):nguon.index("def _tao_mot(")]
	dung("không còn dict theo mã từ mọi dòng", "theo_ma = {" not in t and "dong_duoc_chon(" in t)


@ca("v703 Codex #637: trạng thái thử việc iPOS mang sang; người còn thử việc (hoặc chưa rõ) không hiện Chính thức, có Phòng Nhân sự theo dõi, không tạo phiếu đánh giá")
def _thu_viec():
	from vagabond import thu_viec as tv
	la("chữ iPOS", [ch.tinh_trang_tv(x) for x in ("Chính thức", "Đang thử việc", "Thử việc", "", "-", "Chưa chính thức", "Khác")],
		[ch.TV_CHINH, ch.TV_DANG, ch.TV_DANG, ch.TV_CHUA_RO, ch.TV_CHUA_RO, ch.TV_CHUA_RO, ch.TV_CHUA_RO])
	bg, _l = ch.doc_bang(_bang(
		_dong("T1", "Nhân Viên Thử", "t1@example.com", **{"Trạng thái thử việc": "Đang thử việc", "Ngày gia nhập công ty": "05/11/2026"}),
		_dong("T2", "Nhân Viên Chính", "t2@example.com"),
	))
	kh = ch.ke_hoach(bg, {}, {}, [])
	la("dòng kế hoạch", [d["thu_viec"] for d in kh["dong"]], [ch.TV_DANG, ch.TV_CHINH])
	la("đếm còn thử việc", kh["dem"]["dang_tv"], 1)
	hn = "2026-12-01"
	la("thử việc iPOS không hiện Chính thức", tv.trang_thai_nv("Active", None, None, "", "", hn, "Đang thử việc")[:3], ("thu_viec", "Thử việc iPOS", "y"))
	dung("dòng phụ nói ai theo dõi", "Phòng Nhân sự" in tv.trang_thai_nv("Active", None, None, "", "", hn, "Đang thử việc")[3])
	la("chưa rõ cũng chờ xác nhận", tv.trang_thai_nv("Active", None, None, "", "", hn, "Chưa rõ")[0], "thu_viec")
	la("chính thức theo iPOS", tv.trang_thai_nv("Active", None, None, "", "", hn, "Chính thức")[0], "chinh_thuc")
	la("đã ghi nhận ngày chính thức thì Chính thức", tv.trang_thai_nv("Active", None, "2026-12-01", "", "", hn, "Đang thử việc")[0], "chinh_thuc")
	la("đã nghỉ vẫn là nghỉ", tv.trang_thai_nv("Left", None, None, "", "", hn, "Đang thử việc")[0], "nghi")
	k = tv.kiem_ghi_nhan_tv
	la("ghi nhận hợp lệ", k("Đang thử việc", "chinh_thuc", "2026-11-30", "2026-11-05", hn), "")
	dung("người đã chính thức không ghi nhận lại", k("Chính thức", "chinh_thuc", "2026-11-30", "", hn) != "")
	dung("ngày chưa tới", k("Đang thử việc", "chinh_thuc", "2026-12-05", "", hn) != "")
	dung("trước ngày vào", k("Đang thử việc", "nghi", "2026-11-01", "2026-11-05", hn) != "")
	dung("kết quả lạ", k("Đang thử việc", "dat", "2026-11-30", "", hn) != "")
	nguon = (GOC / "vagabond" / "chuyen_ho_so.py").read_text()
	t = nguon[nguon.index("def _tao_mot("):]
	t = t[:t.index("\ndef ", 5)]  # v793: chỉ thân _tao_mot (nhập kỳ thử việc đặt ngày chính thức ở hàm riêng)
	dung("hồ sơ lưu trạng thái thử việc", '"tv_ipos": tinh_trang_tv(' in t)
	dung("không tạo phiếu đánh giá, không đặt ngày chính thức", "Vagabond Danh Gia" not in t and "final_confirmation_date" not in t)
	nv = (GOC / "vagabond" / "thu_viec.py").read_text()
	g = nv[nv.index("def ghi_nhan_tv("):nv.index("def nhan_vien(")]
	dung("ghi nhận khoá dòng, kiểm quyền, không gửi email", "for update" in g and "PermissionError" in g and "sendmail" not in g)


@ca("v703 bộ phận: đoán theo tên không dấu khi khớp một bộ phận; nhiều chỗ khớp thì không đoán; người dùng chọn thì giữ lựa chọn, kể cả bỏ trống")
def _bo_phan():
	bp = [("PV-GIA", "Phục vụ"), ("SERVER-GIA", "Server"), ("BEP1", "Bếp bánh Baker"), ("BEP2", "Bếp Pastry")]
	la("khớp đúng tên", ch.khop_bo_phan("SERVER", bp), "SERVER-GIA")
	la("chứa nhau", ch.khop_bo_phan("pastry", bp), "BEP2")
	la("nhiều chỗ khớp", ch.khop_bo_phan("Bếp", bp), "")
	la("không khớp", ch.khop_bo_phan("KITCHEN", bp), "")
	bg, _l = ch.doc_bang(_bang(_dong("A1", "Một", "a1@example.com")))
	la("tự đoán", ch.ke_hoach(bg, {}, {}, bp)["bo_phan"], [{"ipos": "SERVER", "so": 1, "chon": "SERVER-GIA", "doan": 1}])
	la("người dùng chọn", ch.ke_hoach(bg, {}, {}, bp, {"SERVER": "PV-GIA"})["bo_phan"][0]["chon"], "PV-GIA")
	la("người dùng để trống thì không đoán lại", ch.ke_hoach(bg, {}, {}, bp, {"SERVER": ""})["bo_phan"][0]["chon"], "")


@ca("v703 Chuyển thật chỉ nhận mã của dòng Sẽ tạo, bỏ trùng; danh sách rỗng hoặc sai kiểu thì báo")
def _chon():
	dong = [{"ma_ipos": "A1", "kq": "se_tao"}, {"ma_ipos": "A2", "kq": "da_co"}, {"ma_ipos": "A3", "kq": "se_tao"}]
	la("lọc", ch.kiem_chon(["A1", "A2", "A1", "X", "A3"], dong), (["A1", "A3"], ""))
	dung("rỗng", ch.kiem_chon([], dong)[1])
	dung("sai kiểu", ch.kiem_chon("A1", dong)[1])
	dung("chỉ Đã có", ch.kiem_chon(["A2"], dong)[1])


@ca("v703 cửa máy chủ: mọi hàm whitelist kiểm quyền Phòng Nhân sự, giám đốc trước; Chuyển thật khoá rồi mới tính lại; chi_hs không mở ra ngoài")
def _cua():
	src = (GOC / "vagabond" / "chuyen_ho_so.py").read_text(encoding="utf-8")
	cay = ast.parse(src)
	ham = {f.name: f for f in cay.body if isinstance(f, ast.FunctionDef)}
	wl = [f for f in ham.values() if any("whitelist" in ast.unparse(d) for d in f.decorator_list)]
	la("mười cửa (v793 thêm hai cửa kỳ thử việc, hai cửa duyệt theo iPOS; v794 ba cửa phép đã dùng)", sorted(f.name for f in wl),
		["chay_thu", "chay_thu_duyet", "chay_thu_phep", "chay_thu_tv", "chuyen_that", "duyet_ipos", "loai_phep", "moi_tai_khoan", "nhap_phep", "nhap_tv"])
	for f in wl:
		dau = ast.unparse(f.body[1] if isinstance(f.body[0], ast.Expr) else f.body[0])
		kiem = "_kiem_duyet()" if f.name in ("chay_thu_duyet", "duyet_ipos") else "_kiem_quyen()"
		dung("%s kiểm quyền đầu tiên" % f.name, kiem in dau)
		dung("%s không nhận chi_hs" % f.name, "chi_hs" not in [a.arg for a in f.args.args])
	lam = ast.unparse(ham["lam_chuyen"])
	dung("khoá trước khi đọc kế hoạch", lam.index("get_lock") < lam.index("_ke_hoach("))
	dung("nhả khoá trong finally", "release_lock" in lam and "finally" in lam)
	lam_tv = ast.unparse(ham["lam_nhap_tv"])
	dung("v793 nhập kỳ thử việc khoá trước khi đọc kế hoạch", lam_tv.index("get_lock") < lam_tv.index("_ke_hoach_tv("))
	dung("v793 nhả khoá trong finally", "release_lock" in lam_tv and "finally" in lam_tv)
	dung("không lưu tệp lên site", "File" not in src.split("phần chạm Frappe")[1].split("def _bo_phan_erp")[0])
	cua = (GOC / "vagabond" / "khung" / "kiem_thu" / "thu_cua_ngo.py").read_text(encoding="utf-8")
	dung("đăng ký cửa ngõ", '"chuyen_ho_so.py"' in cua)


@ca("v703 hồ sơ chuyển từ iPOS: doctype có mã iPOS duy nhất, onboard không bắt buộc; Việc cần làm không tính hạn ngày đi làm")
def _doctype():
	d = json.loads((GOC / "vagabond/vagabond/doctype/vagabond_ho_so_nhan_su/vagabond_ho_so_nhan_su.json").read_text(encoding="utf-8"))
	o = {f["fieldname"]: f for f in d["fields"]}
	la("mã iPOS duy nhất", (o["ma_ipos"].get("unique"), o["onboard"].get("reqd"), o["onboard"].get("unique")), (1, 0, 1))
	dung("đủ ô mới", all(k in o for k in ("nguon", "chi_nhanh", "chuc_vu", "loai_nv")))
	dung("field_order đủ", all(f["fieldname"] in d["field_order"] for f in d["fields"]))
	dung("đẩy mốc modified", d["modified"] >= "2026-11-30 19")
	src = (GOC / "vagabond" / "ho_so_nhan_su.py").read_text(encoding="utf-8")
	dung("việc riêng cho người iPOS", "Kiểm tra và bổ sung hồ sơ nhân sự" in src and "r.nguon == NGUON_IPOS" in src)
	la("cùng một tên nguồn", ch.NGUON_IPOS, __import__("vagabond.ho_so_nhan_su", fromlist=["x"]).NGUON_IPOS)


@ca("v703 màn Chuyển hồ sơ và ô Nhân viên chạy thật trong DOM giả (hanh_vi/chuyen_ho_so_703.js)")
def _app():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/chuyen_ho_so_703.js"], cwd=GOC, capture_output=True, text=True, timeout=120)
	la("node xanh", (r.returncode, r.stderr[-400:]), (0, ""))
	dung("đủ 12 ca (v793 thêm 6)", "13 ca dat, 0 ca hong" in r.stdout)
