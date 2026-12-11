# -*- coding: utf-8 -*-
"""v787 Máy tự kiểm hồ sơ nhân sự lúc điền và tải ảnh (anh Việt chốt 11/12/2026).

Phòng Nhân sự bên ngoài không còn duyệt hồ sơ; Kế toán hoặc giám đốc duyệt. Máy kiểm trước:
số căn cước khớp năm sinh và giới tính, trùng số với hồ sơ khác, ngày cấp, tên chủ tài khoản
nhận lương, ảnh căn cước tối, mờ, nhỏ. Lỗi chặn Gửi duyệt, lưu ý chỉ nhắc.

Dữ liệu giả cùng dạng, không có số căn cước thật.
"""

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import ho_so_tu_kiem as tk


@ca("v787 số căn cước: số thứ tư là thế kỷ và giới tính, số 5-6 là năm sinh; lệch là lỗi chặn gửi")
def _so():
	la("nam sinh 2001 khớp", tk.kiem_so_cccd("079201000412", "2001-03-14", "Nam"), ([], []))
	la("nữ sinh 2001 khớp", tk.kiem_so_cccd("079301000412", "2001-03-14", "Nữ"), ([], []))
	la("nam sinh 1995 khớp", tk.kiem_so_cccd("001095000777", "1995-07-01", "Nam"), ([], []))
	la("nữ sinh 1988 khớp", tk.kiem_so_cccd("048188000123", "1988-12-31", "Nữ"), ([], []))
	loi, _cb = tk.kiem_so_cccd("079000000412", "2001-03-14", "Nam")
	dung("năm sinh lệch (số cho 1900) là lỗi", len(loi) == 1 and "1900" in loi[0] and "2001" in loi[0])
	loi, _cb = tk.kiem_so_cccd("079201000412", "2001-03-14", "Nữ")
	dung("giới tính lệch là lỗi", len(loi) == 1 and "nam" in loi[0])
	loi, _cb = tk.kiem_so_cccd("079200000412", "2001-03-14", "Nữ")
	la("lệch cả năm và giới tính: hai lỗi", len(loi), 2)
	la("giới tính Khác: không kiểm giới tính", tk.kiem_so_cccd("079301000412", "2001-03-14", "Khác"), ([], []))
	la("chưa điền ngày sinh: không kiểm năm", tk.kiem_so_cccd("079201000412", "", "Nam"), ([], []))
	la("chứng minh 9 số: không kiểm", tk.kiem_so_cccd("123456789", "2001-03-14", "Nữ"), ([], []))
	la("số rỗng: không kiểm", tk.kiem_so_cccd("", "2001-03-14", "Nữ"), ([], []))
	loi, cb = tk.kiem_so_cccd("999201000412", "2001-03-14", "Nam")
	dung("mã tỉnh lạ chỉ là lưu ý, không chặn", not loi and len(cb) == 1 and "999" in cb[0])
	la("có khoảng trắng vẫn đọc đúng", tk.kiem_so_cccd("0792 0100 0412", "2001-03-14", "Nam"), ([], []))


@ca("v787 ngày cấp: trước ngày sinh là lỗi, trước 14 tuổi là lưu ý; sinh 29/02 không ném lỗi")
def _ngay_cap():
	la("bình thường", tk.kiem_ngay_cap("2022-05-12", "2001-03-14"), ([], []))
	dung("trước ngày sinh là lỗi", tk.kiem_ngay_cap("2000-01-01", "2001-03-14")[0])
	dung("đúng ngày sinh là lỗi", tk.kiem_ngay_cap("2001-03-14", "2001-03-14")[0])
	l, c = tk.kiem_ngay_cap("2014-01-01", "2001-03-14")
	dung("trước 14 tuổi chỉ lưu ý", not l and c)
	la("đúng ngày tròn 14 tuổi không báo", tk.kiem_ngay_cap("2015-03-14", "2001-03-14"), ([], []))
	l, c = tk.kiem_ngay_cap("2018-02-28", "2004-02-29")
	dung("sinh 29/02, cấp 28/02 năm 14 tuổi: lưu ý, không ném lỗi", not l and c)
	la("sinh 29/02, cấp 01/03 năm 14 tuổi: không báo", tk.kiem_ngay_cap("2018-03-01", "2004-02-29"), ([], []))
	la("thiếu một ngày thì không kiểm", tk.kiem_ngay_cap("", "2001-03-14"), ([], []))


@ca("v787 tên chủ tài khoản nhận lương khác họ tên thì lưu ý; khác dấu, hoa thường, khoảng trắng không tính")
def _chu_tk():
	la("trùng tên in hoa không dấu", tk.kiem_chu_tai_khoan("PHAN GIA HUY", "Phan Gia Huy"), [])
	la("khoảng trắng thừa", tk.kiem_chu_tai_khoan("PHAN  GIA HUY ", "Phan Gia  Huy"), [])
	la("chữ đ", tk.kiem_chu_tai_khoan("DO DUC ANH", "Đỗ Đức Anh"), [])
	dung("tên người khác thì lưu ý", len(tk.kiem_chu_tai_khoan("TRAN VAN A", "Phan Gia Huy")) == 1)
	la("chưa điền thì không báo", tk.kiem_chu_tai_khoan("", "Phan Gia Huy"), [])


@ca("v787 ảnh căn cước: nhỏ, tối, cháy sáng, mờ là lưu ý; số đo gắn với tệp nên tải lại là đổi")
def _anh():
	tot = {"ngan": 1000, "sang": 140, "net": 25}
	la("ảnh tốt", tk.kiem_anh("cccd_1", tot), [])
	la("khe không phải căn cước", tk.kiem_anh("bang_thpt", dict(tot, ngan=100)), [])
	dung("nhỏ", "nhỏ" in " ".join(tk.kiem_anh("cccd_1", dict(tot, ngan=400))))
	dung("tối", "tối" in " ".join(tk.kiem_anh("cccd_2", dict(tot, sang=20))))
	dung("cháy sáng", "cháy sáng" in " ".join(tk.kiem_anh("cccd_2", dict(tot, sang=250))))
	dung("mờ", "mờ" in " ".join(tk.kiem_anh("cccd_1", dict(tot, net=2))))
	dung("tên mặt trước, mặt sau đúng khe", "mặt sau" in tk.kiem_anh("cccd_2", dict(tot, sang=20))[0])
	la("không có số đo (tệp cũ trước v787) thì không báo", tk.kiem_anh("cccd_1", None), [])
	la("ngưỡng: đúng 500 điểm không báo nhỏ", tk.kiem_anh("cccd_1", dict(tot, ngan=500)), [])


@ca("v787 do_anh đo được ảnh thật: ảnh đen tối, ảnh phẳng mờ, ảnh có nét chữ rõ")
def _do_anh():
	try:
		from PIL import Image, ImageDraw
	except ImportError:
		return
	den = Image.new("RGB", (1000, 640), (10, 10, 10))
	d = tk.do_anh(den)
	la("cạnh ngắn", d["ngan"], 640)
	dung("ảnh đen là tối", "tối" in " ".join(tk.kiem_anh("cccd_1", d)))
	phang = Image.new("RGB", (1000, 640), (150, 150, 150))
	dung("ảnh phẳng không nét là mờ", "mờ" in " ".join(tk.kiem_anh("cccd_1", tk.do_anh(phang))))
	the = Image.new("RGB", (1000, 640), (230, 230, 225))
	v = ImageDraw.Draw(the)
	for i in range(18):
		v.text((40, 20 + i * 33), "CAN CUOC CONG DAN 0792010004%02d HO TEN PHAN GIA HUY" % i, fill=(20, 20, 20))
		v.line((30, 40 + i * 33, 970, 40 + i * 33), fill=(60, 60, 60), width=2)
	la("thẻ có chữ rõ: không lưu ý", tk.kiem_anh("cccd_1", tk.do_anh(the)), [])
	from PIL import ImageFilter
	dung("thẻ nhoè (lấy nét hỏng): mờ", "mờ" in " ".join(tk.kiem_anh("cccd_1", tk.do_anh(the.filter(ImageFilter.GaussianBlur(4))))))
	la("thẻ hơi mềm vẫn đọc được: không báo mờ", tk.kiem_anh("cccd_1", tk.do_anh(the.filter(ImageFilter.GaussianBlur(1)))), [])


@ca("v787 tổng hợp: lỗi chặn gửi, lưu ý không chặn, trùng số căn cước chặn, hồ sơ trống là chưa đủ")
def _tong():
	hs = {"so_cccd": "079201000412", "ngay_sinh": "2001-03-14", "gioi_tinh": "Nam", "ngay_cap": "2022-05-12",
		"chu_tai_khoan": "PHAN GIA HUY", "tep": {"cccd_1": {"ten": "a", "kiem": {"ngan": 1000, "sang": 140, "net": 25}}}}
	kq = tk.tong_hop(hs, "Phan Gia Huy", 0)
	la("đạt", kq["tt"], "dat")
	la("đạt: không chặn", tk.chan_gui(kq), "")
	kq = tk.tong_hop(hs, "Phan Gia Huy", 1)
	la("trùng số: cần sửa", kq["tt"], "can_sua")
	dung("trùng số: chặn gửi", "1 hồ sơ khác" in tk.chan_gui(kq))
	kq = tk.tong_hop(dict(hs, gioi_tinh="Nữ"), "Phan Gia Huy", 0)
	dung("lệch giới tính: chặn gửi", tk.chan_gui(kq).startswith("Máy kiểm thấy"))
	kq = tk.tong_hop(dict(hs, chu_tai_khoan="TRAN VAN A"), "Phan Gia Huy", 0)
	la("chủ tài khoản khác: lưu ý", kq["tt"], "luu_y")
	la("lưu ý: không chặn gửi", tk.chan_gui(kq), "")
	la("hồ sơ trống: chưa đủ", tk.tong_hop({}, "Phan Gia Huy", 0)["tt"], "chua_du")
	la("None an toàn", tk.tong_hop(None, None, None)["tt"], "chua_du")
	# Kết quả tính lại từ ô đang lưu: sửa ngày sinh cho khớp là hết lỗi, không giữ kết quả cũ.
	cu = dict(hs, ngay_sinh="2000-03-14")
	dung("trước khi sửa có lỗi", tk.tong_hop(cu, "Phan Gia Huy", 0)["loi"])
	la("sửa xong hết lỗi", tk.tong_hop(dict(cu, ngay_sinh="2001-03-14"), "Phan Gia Huy", 0)["loi"], [])


@ca("v787 Codex #737: mỗi câu máy kiểm gắn đúng phần hồ sơ để màn từng phần báo ngay lúc lưu")
def _theo_phan():
	hs = {"so_cccd": "079099000412", "ngay_sinh": "2001-03-14", "gioi_tinh": "Nữ", "ngay_cap": "2022-05-12",
		"chu_tai_khoan": "NGUYEN VAN B", "tep": {"cccd_2": {"kiem": {"ngan": 300, "sang": 120, "net": 20}}}}
	kq = tk.tong_hop(hs, "Phan Gia Huy", 1)
	la("mọi câu đều có trong muc", sorted(m["chu"] for m in kq["muc"]), sorted(kq["loi"] + kq["canh_bao"]))
	cua = lambda k: [m["chu"] for m in kq["muc"] if k in m["phan"]]
	dung("số căn cước lệch năm sinh thuộc phần Căn cước và Thông tin cơ bản",
		any("năm sinh" in x for x in cua("cccd")) and any("năm sinh" in x for x in cua("co_ban")))
	dung("trùng số chỉ thuộc phần Căn cước", any("hồ sơ khác" in x for x in cua("cccd")) and not any("hồ sơ khác" in x for x in cua("co_ban")))
	dung("chủ tài khoản thuộc phần Tài khoản nhận lương", any("chủ tài khoản" in x.lower() for x in cua("ngan_hang")))
	dung("ảnh nhỏ thuộc phần Căn cước", any("mặt sau" in x for x in cua("cccd")))
	la("phần Thông tin thêm không có câu", cua("them"), [])
	la("cờ lỗi khớp danh sách lỗi", [m["chu"] for m in kq["muc"] if m["loi"]], kq["loi"])


@ca("v787 nghiệm thu #737: nhận lại người đã nghỉ (hồ sơ cũ, Nhân viên Left) chỉ lưu ý; trùng người đang làm, đang chờ vẫn chặn")
def _nhan_lai():
	la("chia trùng", tk.chia_trung([{"name": "HS-3", "nv_trang_thai": "Left"}, {"name": "HS-1", "nv_trang_thai": "Left"},
		{"name": "HS-2", "nv_trang_thai": "Active"}, {"name": "HS-4", "nv_trang_thai": ""}, {"name": "HS-5", "nv_trang_thai": "Inactive"}]),
		(3, ["HS-1", "HS-3"]))
	la("rỗng", tk.chia_trung([]), (0, []))
	hs = {"so_cccd": "079301000412", "ngay_sinh": "2001-03-14", "gioi_tinh": "Nữ", "ngay_cap": "2022-05-12"}
	kq = tk.tong_hop(hs, "Phan Gia Huy", 0, ["HS-1"])
	la("người đã nghỉ: không lỗi, gửi được", (kq["loi"], tk.chan_gui(kq)), ([], ""))
	dung("người đã nghỉ: lưu ý nêu mã hồ sơ cũ để đối chiếu", any("HS-1" in x for x in kq["canh_bao"]))
	kq = tk.tong_hop(hs, "Phan Gia Huy", 1, ["HS-1"])
	dung("còn trùng người đang làm thì vẫn chặn", bool(tk.chan_gui(kq)))
	la("đối chứng không trùng: không lỗi, không lưu ý trùng", (tk.tong_hop(hs, "Phan Gia Huy", 0, [])["loi"], [x for x in tk.tong_hop(hs, "Phan Gia Huy", 0, [])["canh_bao"] if "trùng" in x]), ([], []))


@ca("v787 nghiệm thu #737: người nộp không nhận mã, trạng thái hồ sơ khác; người duyệt nhận đủ; lỗi chặn giữ nguyên")
def _hai_vai():
	hs = {"so_cccd": "079301000412", "ngay_sinh": "2001-03-14", "gioi_tinh": "Nữ", "ngay_cap": "2022-05-12", "chu_tai_khoan": "NGUYEN VAN B"}
	du = tk.tong_hop(hs, "Phan Gia Huy", 0, ["HSNS-26-01-0009"])
	nop = tk.ban_cho_nguoi_nop(du)
	import json
	dung("người duyệt thấy mã hồ sơ cũ", "HSNS-26-01-0009" in json.dumps(du, ensure_ascii=False))
	dung("người nộp: không có mã hồ sơ khác ở bất kỳ ô nào trả về", "HSNS-26-01-0009" not in json.dumps(nop, ensure_ascii=False))
	dung("người nộp: không có chữ đã nghỉ việc", "nghỉ việc" not in json.dumps(nop, ensure_ascii=False))
	dung("người nộp: câu chung", tk.CAU_NGUOI_NOP_DOI_CHIEU in nop["canh_bao"])
	la("lưu ý khác giữ nguyên", [x for x in nop["canh_bao"] if x != tk.CAU_NGUOI_NOP_DOI_CHIEU], [x for x in du["canh_bao"] if "HSNS" not in x])
	la("trạng thái chung giữ nguyên", nop["tt"], du["tt"])
	loi = tk.tong_hop(dict(hs, gioi_tinh="Nam"), "Phan Gia Huy", 1, ["HSNS-26-01-0009"])
	la("lỗi chặn giữ nguyên", tk.ban_cho_nguoi_nop(loi)["loi"], loi["loi"])
	dung("bản người nộp vẫn bị chặn gửi", bool(tk.chan_gui(tk.ban_cho_nguoi_nop(loi))))
	dung("không đổi bản gốc", "HSNS-26-01-0009" in json.dumps(du, ensure_ascii=False))
