"""Ca kiểm v793: danh sách nhân sự bổ sung theo iPOS HRM (anh Việt 12/12/2026).

Nhập ngày chính thức, kỳ thử việc từ bảng iPOS; chip Thử việc iPOS có ngày hết thử việc, quá
ngày thì Quá hạn ghi nhận; ảnh đại diện cắt vuông, tên tệp ngẫu nhiên. Dữ liệu trong ca là dữ
liệu giả cùng dạng.
"""

import datetime
import subprocess
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import chuyen_ho_so as ch
from vagabond import thu_viec as tv
from vagabond import anh_dai_dien as ad

GOC = Path(__file__).resolve().parents[3]
TD = ["Mã", "Nhân viên", "Email", "Trạng thái thử việc", "Bắt đầu thử việc", "Kết thúc thử việc"]


def _bang(*dong):
	return [["Bảng kỳ thử việc"], TD] + [list(d) for d in dong]


@ca("v793 đọc bảng kỳ thử việc: tìm dòng tiêu đề, ngày dd/mm/yyyy và ô ngày Excel, email chữ thường; tệp lạ báo lỗi")
def _doc():
	bg, loi = ch.doc_bang_tv(_bang(["A1", "Nhân Viên Một", "A1@Example.com", "Đạt", "14/05/2024", datetime.datetime(2024, 7, 13)]))
	la("không lỗi", loi, "")
	la("bản ghi", (bg[0]["email"], bg[0]["bd"], bg[0]["kt"], bg[0]["tt"], bg[0]["so_dong"]),
		("a1@example.com", "2024-05-14", "2024-07-13", "Đạt", 3))
	dung("tệp lạ", "thiếu cột" in ch.doc_bang_tv([["Tên", "Tuổi"], ["a", 1]])[1])
	dung("không có dòng", "không có dòng" in ch.doc_bang_tv(_bang(["", "", "", "", "", ""]))[1])
	dung("quá trần dòng", "hơn" in ch.doc_bang_tv(_bang(*[["A", "X", "x%d@example.com" % i, "Đạt", "", "01/01/2025"]
		for i in range(ch.TOI_DA_DONG + 2)]))[1])


@ca("v793 chữ trạng thái thử việc iPOS: Đạt, Đang thử việc, Chưa có dữ liệu; Không đạt là chữ lạ")
def _tt():
	la("các chữ", [ch.tt_tv(x) for x in ("Đạt", "đạt", "Hoàn thành", "Đang thử việc", "Chưa có dữ liệu thử việc", "", None, "Không đạt", "Chưa chính thức")],
		["dat", "dat", "dat", "dang", "khong", "khong", "khong", "", ""])
	la("cộng ngày qua cuối tháng, năm nhuận", (ch.ngay_cong("2024-02-28"), ch.ngay_cong("2026-12-31")), ("2024-02-29", "2027-01-01"))


def _hs(**k):
	d = {"ho_so": "HS-X", "ho_ten": "Nhân Viên X", "nhan_vien": "E-X", "tv_ipos": "Chính thức", "het": "", "ngay_vao": "2024-05-14", "ct": ""}
	d.update(k)
	return d


def _r(email, tt, bd="2024-05-14", kt="2024-07-13"):
	return {"email": email, "ho_ten": "Tên trong tệp", "tt": tt, "bd": bd, "kt": kt, "so_dong": 3}


@ca("v793 kế hoạch nhập kỳ thử việc: Đạt ghi ngày chính thức (ngày sau kết thúc); đang thử việc ghi ngày hết; không ghi đè, không đổi người đã xong")
def _ke_hoach():
	co = {"a@x.vn": _hs(), "b@x.vn": _hs(ho_so="HS-B", tv_ipos="Đang thử việc", ngay_vao="2026-11-01"),
		"c@x.vn": _hs(ho_so="HS-C", ct="2024-07-14"), "d@x.vn": _hs(ho_so="HS-D", ct="2024-08-01"), "e@x.vn": _hs(ho_so="HS-E", nhan_vien=""),
		"f@x.vn": _hs(ho_so="HS-F", ngay_vao="2025-01-01"), "g@x.vn": _hs(ho_so="HS-G", tv_ipos="Chính thức"),
		"h@x.vn": _hs(ho_so="HS-H", tv_ipos="Chưa rõ", het="2027-01-10"), "i@x.vn": _hs(ho_so="HS-I")}
	kq = ch.ke_hoach_tv([
		_r("a@x.vn", "Đạt"),
		_r("b@x.vn", "Đang thử việc", "2026-11-01", "2027-01-01"),
		_r("c@x.vn", "Đạt"),
		_r("d@x.vn", "Đạt"),
		_r("e@x.vn", "Đạt"),
		_r("f@x.vn", "Đạt"),
		_r("g@x.vn", "Đang thử việc", "2026-11-01", "2027-01-01"),
		_r("h@x.vn", "Đang thử việc", "2026-11-10", "2027-01-10"),
		_r("i@x.vn", "Chưa có dữ liệu thử việc", "", ""),
		_r("z@x.vn", "Đạt"),
		_r("a@x.vn", "Đạt"),
		_r("i@x.vn", "Không đạt"),
		_r("i@x.vn", "Đạt", "2024-05-14", ""),
		_r("i@x.vn", "Đạt", "2024-08-01", "2024-07-13"),
	], co)
	d = kq["dong"]
	la("Đạt mới: ghi ngày sau kết thúc", (d[0]["kq"], d[0]["ngay"], d[0]["ho_so"]), (ch.TV_SE_CHINH, "2024-07-14", "HS-X"))
	la("đang thử việc: ghi ngày hết", (d[1]["kq"], d[1]["ngay"]), (ch.TV_SE_HET, "2027-01-01"))
	la("đã có đúng ngày", d[2]["kq"], ch.TV_GIU)
	la("ngày khác: không ghi đè", (d[3]["kq"], "không ghi đè" in d[3]["ly_do"]), (ch.TV_GIU, True))
	la("chưa có hồ sơ Nhân viên", d[4]["kq"], ch.TV_LOI)
	la("chính thức trước ngày vào làm", (d[5]["kq"], "trước ngày vào làm" in d[5]["ly_do"]), (ch.TV_LOI, True))
	la("app đã ghi nhận xong", d[6]["kq"], ch.TV_GIU)
	la("đã có đúng ngày hết", d[7]["kq"], ch.TV_GIU)
	la("iPOS chưa có dữ liệu", d[8]["kq"], ch.TV_GIU)
	la("không thấy email", d[9]["kq"], ch.TV_KHONG_THAY)
	la("email lặp", (d[10]["kq"], d[10]["ly_do"]), (ch.TV_LOI, "Email lặp lại trong bảng."))
	la("chữ lạ, thiếu ngày, ngược ngày đều Cần sửa (dòng email lặp)", [x["kq"] for x in d[11:]], [ch.TV_LOI] * 3)
	la("đếm", kq["dem"], {ch.TV_SE_CHINH: 1, ch.TV_SE_HET: 1, ch.TV_GIU: 5, ch.TV_LOI: 6, ch.TV_KHONG_THAY: 1})
	kq2 = ch.ke_hoach_tv([_r("i@x.vn", "Không đạt"), _r("b@x.vn", "Đạt", "2024-05-14", ""), _r("a@x.vn", "Đạt", "2024-08-01", "2024-07-13")], co)
	la("lý do từng loại Cần sửa", [x["ly_do"][:20] for x in kq2["dong"]],
		["Trạng thái thử việc ", "Thiếu ngày kết thúc ", "Ngày kết thúc trước "])


class _Doc(NS):
	pass


@ca("v793 Codex #741: Đạt mà ngày chính thức chưa tới thì Cần sửa (cùng luật Không ghi nhận ngày chưa tới); đúng hôm nay vẫn ghi; dòng mang trạng thái iPOS cho chip")
def _chua_toi():
	co = {"a@x.vn": _hs(ngay_vao="2026-11-01"), "b@x.vn": _hs(ho_so="HS-B", ngay_vao="2026-11-01"),
		"c@x.vn": _hs(ho_so="HS-C", tv_ipos="Đang thử việc", ngay_vao="2026-11-01")}
	kq = ch.ke_hoach_tv([_r("a@x.vn", "Đạt", "2026-12-01", "2027-02-01"), _r("b@x.vn", "Đạt", "2026-11-01", "2026-12-11"),
		_r("c@x.vn", "Đang thử việc", "2026-12-01", "2027-02-01")], co, "2026-12-12")
	d = kq["dong"]
	la("ngày chính thức 02/02/2027 chưa tới", (d[0]["kq"], "chưa tới" in d[0]["ly_do"]), (ch.TV_LOI, True))
	la("ngày chính thức đúng hôm nay vẫn ghi", (d[1]["kq"], d[1]["ngay"]), (ch.TV_SE_CHINH, "2026-12-12"))
	la("đang thử việc kỳ tương lai vẫn ghi ngày hết", d[2]["kq"], ch.TV_SE_HET)
	la("trạng thái iPOS trên dòng", [x["tt"] for x in d], ["dat", "dat", "dang"])
	la("hôm nay trả về cho màn", kq["hom_nay"], "2026-12-12")
	la("chữ lạ là khac", ch.ke_hoach_tv([_r("a@x.vn", "Không đạt")], co, "2026-12-12")["dong"][0]["tt"], "khac")


@ca("v793 ghi thật kỳ thử việc: khoá trước khi tính kế hoạch; người Đã nghỉ giữ trạng thái chỉ thêm ngày; bản ghi Giữ nguyên không đụng")
def _ghi():
	thu = []
	docs = {"HS-1": _Doc(name="HS-1", nhan_vien="E-1", tv_ipos="Đang thử việc", tv_ipos_xong=None, het_thu_viec=None),
		"HS-2": _Doc(name="HS-2", nhan_vien="E-2", tv_ipos="Đã nghỉ", tv_ipos_xong=None, het_thu_viec=None),
		"HS-3": _Doc(name="HS-3", nhan_vien="E-3", tv_ipos="Chưa rõ", tv_ipos_xong=None, het_thu_viec=None)}
	kh = {"dong": [{"kq": ch.TV_SE_CHINH, "ho_so": "HS-1", "ngay": "2024-07-14", "kt": "2024-07-13"},
		{"kq": ch.TV_SE_CHINH, "ho_so": "HS-2", "ngay": "2024-07-14", "kt": "2024-07-13"},
		{"kq": ch.TV_SE_HET, "ho_so": "HS-3", "ngay": "2027-01-10", "kt": "2027-01-10"},
		{"kq": ch.TV_GIU, "ho_so": "HS-9", "ngay": "", "kt": ""}], "dem": {}}

	def sql(q, a=None):
		thu.append(("sql", q.split("(")[0]))
		return [[1]]
	db = NS(sql=sql, set_value=lambda dt, n, o, v: thu.append(("set", dt, n, o, v)))
	gia = NS(db=db, throw=lambda m, *a: (_ for _ in ()).throw(Exception(m)))
	from vagabond import ho_so_nhan_su as hs_m
	with patch.object(ch, "frappe", gia), \
			patch.object(ch, "_ke_hoach_tv", lambda tep, chi: thu.append(("ke_hoach", tep)) or kh), \
			patch.object(hs_m, "_doc_khoa", lambda ma: thu.append(("khoa", ma)) or docs[ma]), \
			patch.object(hs_m, "_ghi_nk", lambda d, t, c="": thu.append(("nk", d.name, c))), \
			patch.object(hs_m, "_luu", lambda d: thu.append(("luu", d.name))):
		kq = ch.lam_nhap_tv("tep")
	la("khoá trước rồi mới tính kế hoạch", [x[0] for x in thu[:2]], ["sql", "ke_hoach"])
	la("nhả khoá cuối", thu[-1], ("sql", "select release_lock"))
	la("ngày chính thức ghi lên hồ sơ Nhân viên", [x for x in thu if x[0] == "set"],
		[("set", "Employee", "E-1", "final_confirmation_date", "2024-07-14"), ("set", "Employee", "E-2", "final_confirmation_date", "2024-07-14")])
	la("người đang thử việc thành Chính thức", (docs["HS-1"].tv_ipos, docs["HS-1"].tv_ipos_xong, docs["HS-1"].het_thu_viec), ("Chính thức", "2024-07-14", "2024-07-13"))
	la("người Đã nghỉ giữ trạng thái", (docs["HS-2"].tv_ipos, docs["HS-2"].tv_ipos_xong), ("Đã nghỉ", None))
	la("người còn thử việc chỉ có ngày hết", (docs["HS-3"].tv_ipos, docs["HS-3"].het_thu_viec), ("Chưa rõ", "2027-01-10"))
	la("không đụng dòng Giữ nguyên", "HS-9" in str(thu), False)
	la("đã ghi", kq["da_ghi"], 3)


@ca("v793 duyệt hồ sơ chuyển từ iPOS: chỉ Chưa gửi, Trả lại có Nhân viên đang làm; Chờ duyệt, đã nghỉ, chưa có Nhân viên không duyệt")
def _chia_duyet():
	kh = ch.chia_duyet_ipos([
		{"name": "H1", "trang_thai": "Chưa gửi", "nhan_vien": "E1", "nv_trang_thai": "Active"},
		{"name": "H2", "trang_thai": "Trả lại", "nhan_vien": "E2", "nv_trang_thai": "Active"},
		{"name": "H3", "trang_thai": "Chờ duyệt", "nhan_vien": "E3", "nv_trang_thai": "Active"},
		{"name": "H4", "trang_thai": "Đã duyệt", "nhan_vien": "E4", "nv_trang_thai": "Active"},
		{"name": "H5", "trang_thai": "Chưa gửi", "nhan_vien": "E5", "nv_trang_thai": "Inactive"},
		{"name": "H6", "trang_thai": "Chưa gửi", "nhan_vien": "E6", "nv_trang_thai": "Left"},
		{"name": "H7", "trang_thai": "Chưa gửi", "nhan_vien": "", "nv_trang_thai": ""},
		{"name": "H8", "trang_thai": "", "nhan_vien": "E8", "nv_trang_thai": "Active"},
		{"name": "H9", "trang_thai": "Chưa gửi", "nhan_vien": "E9", "nv_trang_thai": ""},
	])
	la("từng dòng", [d["kq"] for d in kh["dong"]], [ch.DI_SE_DUYET, ch.DI_SE_DUYET, ch.DI_CHO_DUYET, ch.DI_DA_DUYET,
		ch.DI_NGHI, ch.DI_NGHI, ch.DI_KHONG_NV, ch.DI_SE_DUYET, ch.DI_KHONG_NV])
	la("đếm", kh["dem"], {ch.DI_SE_DUYET: 3, ch.DI_CHO_DUYET: 1, ch.DI_DA_DUYET: 1, ch.DI_NGHI: 2, ch.DI_KHONG_NV: 2})
	la("rỗng", ch.chia_duyet_ipos(None), {"dong": [], "dem": {}})
	la("gộp giấy tờ thiếu, bỏ dòng đồng ý, nhiều nhất trước",
		ch.dem_thieu([["Đồng ý cho dùng thông tin hồ sơ", "Căn cước: ảnh", "Học vấn: sơ yếu"], ["Căn cước: ảnh"], []]),
		[{"muc": "Căn cước: ảnh", "so": 2}, {"muc": "Học vấn: sơ yếu", "so": 1}])


@ca("v793 ghi duyệt theo iPOS: khoá trước rồi mới tính; đọc lại sau khoá, người vừa tự gửi để nguyên; KHÔNG ghi lời đồng ý thay nhân viên; nhật ký ghi phần thiếu")
def _ghi_duyet():
	from vagabond import ho_so_nhan_su as hs_m
	thu = []
	docs = {"H1": _Doc(name="H1", nguon=ch.NGUON_IPOS, trang_thai="Chưa gửi", dong_y_luc=None, dong_y_phien_ban=None,
			nguoi_duyet=None, luc_duyet=None, phan_tra_lai="[]", ly_do_tra_lai=""),
		"H2": _Doc(name="H2", nguon=ch.NGUON_IPOS, trang_thai="Chờ duyệt", dong_y_luc=None, dong_y_phien_ban=None,
			nguoi_duyet=None, luc_duyet=None, phan_tra_lai="[]", ly_do_tra_lai=""),
		"H3": _Doc(name="H3", nguon=ch.NGUON_IPOS, trang_thai="Trả lại", dong_y_luc=None, dong_y_phien_ban=None,
			nguoi_duyet=None, luc_duyet=None, phan_tra_lai='["cccd"]', ly_do_tra_lai="mờ")}
	kh = {"dong": [{"ma": "H1", "kq": ch.DI_SE_DUYET}, {"ma": "H2", "kq": ch.DI_SE_DUYET},
		{"ma": "H3", "kq": ch.DI_SE_DUYET}, {"ma": "H9", "kq": ch.DI_NGHI}], "dem": {}}

	def sql(q, a=None):
		thu.append(("sql", q.split("(")[0]))
		return [[1]]
	gia = NS(db=NS(sql=sql), session=NS(user="kt@example.com"), throw=lambda m, *a: (_ for _ in ()).throw(Exception(m)))
	with patch.object(ch, "frappe", gia), \
			patch.object(ch, "_ke_hoach_duyet", lambda chi: thu.append(("ke_hoach", chi)) or kh), \
			patch.object(hs_m, "_cd", lambda: {"muc": {}}), \
			patch.object(hs_m, "_hs", lambda d: {}), \
			patch.object(hs_m, "_da_dong_y", lambda d: False), \
			patch.object(hs_m, "con_thieu", lambda hs, muc, dy, ca_han=False: ["Đồng ý cho dùng thông tin hồ sơ", "Căn cước: ảnh căn cước hai mặt"]), \
			patch.object(hs_m, "_bay_gio", lambda: "2026-12-12 12:00:00"), \
			patch.object(hs_m, "_doc_khoa", lambda ma: thu.append(("khoa", ma)) or docs[ma]), \
			patch.object(hs_m, "_ghi_nk", lambda d, t, c="": thu.append(("nk", d.name, t, c))), \
			patch.object(hs_m, "_luu", lambda d: thu.append(("luu", d.name))):
		kq = ch.lam_duyet_ipos(["H1", "H2", "H3"])
	la("khoá trước rồi mới tính kế hoạch", [x[0] for x in thu[:2]], ["sql", "ke_hoach"])
	la("truyền đúng danh sách giới hạn", thu[1], ("ke_hoach", ["H1", "H2", "H3"]))
	la("nhả khoá cuối", thu[-1], ("sql", "select release_lock"))
	la("H1, H3 đã duyệt", (docs["H1"].trang_thai, docs["H3"].trang_thai), ("Đã duyệt", "Đã duyệt"))
	la("người duyệt, lúc duyệt", (docs["H1"].nguoi_duyet, docs["H1"].luc_duyet), ("kt@example.com", "2026-12-12 12:00:00"))
	la("H3 bỏ phần trả lại", (docs["H3"].phan_tra_lai, docs["H3"].ly_do_tra_lai), ("[]", ""))
	la("H2 vừa tự gửi (Chờ duyệt) để nguyên", (docs["H2"].trang_thai, ("luu", "H2") in thu), ("Chờ duyệt", False))
	la("không ghi lời đồng ý thay", [(d.dong_y_luc, d.dong_y_phien_ban) for d in docs.values()], [(None, None)] * 3)
	nk = [x for x in thu if x[0] == "nk"]
	la("nhật ký", [(x[1], x[2]) for x in nk], [("H1", "Duyệt theo iPOS HRM"), ("H3", "Duyệt theo iPOS HRM")])
	dung("nhật ký ghi chưa tự gửi và phần thiếu", "chưa tự gửi" in nk[0][3] and "ảnh căn cước" in nk[0][3])
	la("không đụng dòng không duyệt", "H9" in str(thu), False)
	la("đếm", (kq["da_duyet"], kq["thieu"]), (2, [{"muc": "Căn cước: ảnh căn cước hai mặt", "so": 2}]))


@ca("v793 duyệt theo iPOS: chỉ người duyệt hồ sơ (Kế toán, giám đốc) chạy được; Phòng Nhân sự khi công tắc tắt, Sales thì chặn")
def _quyen_duyet():
	from vagabond import ho_so_nhan_su as hs_m
	from vagabond import onboard
	for vai, duoc in (({"Accounts Manager"}, True), ({"Giám đốc"}, True), ({"Sales User"}, False), ({onboard.VAI_PNS}, False)):
		loi = []
		gia = NS(PermissionError=PermissionError, throw=lambda m, ex=None: (_ for _ in ()).throw((ex or Exception)(m)))
		with patch.object(ch, "frappe", gia), patch.object(ch, "_vai", lambda: vai), patch.object(hs_m, "_co_tk_pns", lambda: False):
			try:
				ch._kiem_duyet()
			except PermissionError as e:
				loi.append(str(e))
		la("vai %s" % sorted(vai), not loi, duoc)


@ca("v793 Codex #741: bổ sung sau duyệt chỉ khi Đã duyệt, chính chủ, còn thiếu; chỉ điền ô trống, ô đã có (ngày, danh sách, chữ, địa chỉ hai khoảng trắng) giữ nguyên bản gốc")
def _bo_sung():
	from vagabond import ho_so_nhan_su as hs_m
	la("đủ điều kiện", hs_m.co_bo_sung("Đã duyệt", True, ["x"]), True)
	la("không phải chính chủ", hs_m.co_bo_sung("Đã duyệt", False, ["x"]), False)
	la("đã đủ", hs_m.co_bo_sung("Đã duyệt", True, []), False)
	la("chưa duyệt đi luồng thường", [hs_m.co_bo_sung(t, True, ["x"]) for t in ("Chưa gửi", "Chờ duyệt", "Trả lại")], [False] * 3)
	cu = {"ngay_sinh": "2000-01-02", "gioi_tinh": "Nữ", "noi_o": "Nhà cũ", "thuong_tru": "", "khong_co_bang_thpt": 0,
		"bang_cap": [{"khe": "bang_1", "ten": "Cao đẳng"}], "chung_chi": [], "so_cccd": None}
	ra, bo = hs_m.giu_o_da_co(cu, {"ngay_sinh": "2000-01-03", "gioi_tinh": "Nữ", "noi_o": "Nhà mới", "thuong_tru": "Quê",
		"so_cccd": "079000000001", "khong_co_bang_thpt": 1, "chung_chi": [{"khe": "chung_chi_1"}], "bang_cap": []})
	la("ô trống nhận mới, ô đã có giữ nguyên", ra, {"ngay_sinh": "2000-01-02", "gioi_tinh": "Nữ", "noi_o": "Nhà cũ", "thuong_tru": "Quê",
		"so_cccd": "079000000001", "khong_co_bang_thpt": 1, "chung_chi": [{"khe": "chung_chi_1"}], "bang_cap": [{"khe": "bang_1", "ten": "Cao đẳng"}]})
	la("ô gửi khác bị bỏ qua", sorted(bo), ["bang_cap", "ngay_sinh", "noi_o"])
	# Codex #741 vòng 4: địa chỉ iPOS hai khoảng trắng, chuẩn hoá gom lại: vẫn giữ nguyên bản gốc, không chặn lượt lưu.
	ra, bo = hs_m.giu_o_da_co({"noi_o": "12  Đường Thử Nghiệm", "thuong_tru": ""}, {"noi_o": "12 Đường Thử Nghiệm", "thuong_tru": "Quê"})
	la("địa chỉ gốc giữ nguyên, ô trống được điền", ra, {"noi_o": "12  Đường Thử Nghiệm", "thuong_tru": "Quê"})
	la("ngày dạng date so với chuỗi", hs_m.giu_o_da_co({"ngay_cap": datetime.date(2021, 5, 6)}, {"ngay_cap": "2021-05-06"})[1], [])
	la("danh sách dạng chuỗi JSON", hs_m.giu_o_da_co({"bang_cap": '[{"ten": "A"}]'}, {"bang_cap": [{"ten": "A"}]})[1], [])


@ca("v793 ô Nhân viên: người thử việc iPOS có ngày hết thì hiện ngày; quá ngày thì đỏ Quá hạn ghi nhận; có ngày chính thức thì Chính thức")
def _chip():
	hn = "2026-12-12"
	la("còn hạn", tv.trang_thai_nv("Active", "2027-01-10", None, "", "", hn, "Đang thử việc"),
		("thu_viec", "Thử việc iPOS", "y", "Hết thử việc 10/01/2027"))
	la("quá ngày", tv.trang_thai_nv("Active", "2026-12-01", None, "", "", hn, "Chưa rõ")[:3], ("thu_viec", "Quá hạn ghi nhận", "r"))
	la("hôm nay là ngày cuối chưa quá", tv.trang_thai_nv("Active", hn, None, "", "", hn, "Đang thử việc")[1], "Thử việc iPOS")
	la("đã nhập ngày chính thức", tv.trang_thai_nv("Active", "2024-07-13", "2024-07-14", "", "", hn, "Chính thức"),
		("chinh_thuc", "Chính thức", "g", "Chính thức từ 14/07/2024"))
	la("có phiếu đánh giá thì theo phiếu", tv.trang_thai_nv("Active", "2026-12-01", None, tv.CHO_DUYET, tv.DAT, hn, "Đang thử việc")[1], "Chờ duyệt")
	la("chưa có ngày hết giữ như cũ", tv.trang_thai_nv("Active", None, None, "", "", hn, "Đang thử việc")[3], "Phòng Nhân sự theo dõi trên iPOS tới hết kỳ")


@ca("v793 ảnh đại diện: khung vuông giữa ảnh ngang, dọc, vuông; tên tệp ngẫu nhiên không chứa tên người")
def _anh():
	la("ảnh ngang", ad.khung_vuong(1200, 800), (200, 0, 1000, 800))
	la("ảnh dọc", ad.khung_vuong(600, 1000), (0, 200, 600, 800))
	la("ảnh vuông", ad.khung_vuong(500, 500), (0, 0, 500, 500))
	la("ảnh hỏng", ad.khung_vuong(0, 300), (0, 0, 0, 0))
	a, b = ad.ten_tep(), ad.ten_tep()
	dung("hai tên khác nhau, đúng dạng", a != b and a.startswith("anh-dai-dien-") and a.endswith(".jpg") and len(a) == len("anh-dai-dien-.jpg") + 16)


@ca("v793 màn Nhân viên, Ngày chính thức từ iPOS, Tài khoản chạy thật trong DOM giả (hanh_vi/chuyen_ho_so_703.js)")
def _hanh_vi():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/chuyen_ho_so_703.js"], cwd=GOC, capture_output=True, text=True, timeout=120)
	dung("ca hành vi đạt:\n" + r.stdout[-1500:] + r.stderr[-500:], r.returncode == 0 and "v793" in r.stdout and "0 ca hong" in r.stdout)
