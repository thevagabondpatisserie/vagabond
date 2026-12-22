"""v954 Kế hoạch marketing: lịch âm, mẫu việc, ngân sách, quyền và màn /bep chạy thật trong node (dữ liệu giả)."""
import json
import os
import subprocess
from datetime import date

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond import chu_len_hinh as C
from vagabond import ke_hoach_marketing as K
from vagabond import y_tuong_marketing as Y

HN = "2026-12-22"


def _dip(nam):
	return {d["ten"]: d["ngay"] for d in K.cac_dip("%d-01-01" % nam, 365)}


@ca("v954 lịch âm Việt Nam đúng các năm có tháng nhuận, năm Tết lệch lịch Trung Quốc")
def _am():
	la("Tết", [_dip(n)["Tết Nguyên đán"] for n in (2025, 2026, 2027, 2028, 2030)], ["2025-01-29", "2026-02-17", "2027-02-06", "2028-01-26", "2030-02-02"])
	la("Trung thu", [_dip(n)["Trung thu"] for n in (2025, 2026, 2027)], ["2025-10-06", "2026-09-25", "2027-09-15"])
	la("Giỗ Tổ", [_dip(n)["Giỗ Tổ Hùng Vương"] for n in (2025, 2026, 2027)], ["2025-04-07", "2026-04-26", "2027-04-16"])
	la("tháng sáu nhuận 2025, tháng mười một nhuận 2033", [K.am_lich(date(2025, 7, 25)), K.am_lich(date(2033, 12, 22))], [(1, 6, True), (1, 11, True)])
	# Tết 2007 và 1985: giờ Việt Nam sớm hơn lịch Trung Quốc.
	la("Tết 2007, Tết 1985", [K.am_lich(date(2007, 2, 17))[:2], K.am_lich(date(1985, 1, 21))[:2]], [(1, 1), (1, 1)])


@ca("v954 lịch dịp dương lịch, ngày của Mẹ, Black Friday, ngày nên bắt đầu")
def _duong():
	d = _dip(2027)
	la("theo thứ trong tuần", (d["Ngày của Mẹ"], d["Ngày của Cha"], d["Black Friday"]), ("2027-05-09", "2027-06-20", "2027-11-26"))
	ds = K.cac_dip(HN)
	la("từ hôm nay, xếp theo ngày", ([x["ngay"] for x in ds] == sorted(x["ngay"] for x in ds), ds[0]["ten"]), (True, "Giáng sinh"))
	tet = [x for x in ds if x["ten"] == "Tết Nguyên đán"][0]
	la("Tết dùng mẫu Tết, bắt đầu trước 45 ngày", (tet["mau"], tet["bat_dau"]), ("tet", "2026-12-23"))


@ca("v954 việc lùi ngày theo mẫu, lỡ ngày thì dồn về hôm nay; dời Ngày chính thì việc dời theo")
def _viec():
	v = K.viec_tu_mau("letang", "2027-02-14", HN)
	la("đủ việc, đúng ngày", (len(v), v[0]["han"], v[-2]["han"], v[-1]["han"]), (10, "2027-01-17", "2027-02-14", "2027-02-18"))
	v = K.viec_tu_mau("ngaydoi", "2026-12-27", HN)
	la("lỡ ngày dồn về hôm nay", [(x["han"], x["don"]) for x in v[:4]], [(HN, 1), (HN, 1), (HN, 0), ("2026-12-24", 0)])
	la("tự ghi việc thì trống", K.viec_tu_mau("trong", "2027-02-14", HN), [])
	la("dời muộn", K.doi_ngay_viec("2027-01-10", "2027-02-14", "2027-02-20", HN), "2027-01-16")
	la("dời sớm không lùi quá hôm nay", K.doi_ngay_viec("2026-12-25", "2027-02-14", "2027-02-01", HN), HN)
	la("việc đã trễ giữ là trễ", K.doi_ngay_viec("2026-12-20", "2027-02-14", "2027-02-01", HN), "2026-12-20")
	la("qua cuối tháng hai", K.doi_ngay_viec("2027-02-28", "2027-03-01", "2027-03-02", HN), "2027-03-01")
	for k, m in K.MAU.items():
		dung("mẫu %s xếp theo ngày" % k, [x[0] for x in m[2]] == sorted([x[0] for x in m[2]], reverse=True))


@ca("v954 ngân sách: ai duyệt, khi nào duyệt lại, số tiền gõ tay")
def _ngan_sach():
	s = K.sau_ngan_sach
	la("lập mới", [s(None, None, 0, False), s(None, None, 5, False), s(None, None, 5, True)], [K.TT_CHAY, K.TT_GD, K.TT_CHAY])
	la("đang chạy: tăng, giữ, giảm, bỏ", [s(K.TT_CHAY, 5, x, False) for x in (6, 5, 4, 0)], [K.TT_GD, K.TT_CHAY, K.TT_CHAY, K.TT_CHAY])
	la("bị trả lại, gửi lại cùng số vẫn phải duyệt", s(K.TT_TRA, 5, 5, False), K.TT_GD)
	la("bị trả lại, bỏ ngân sách thì chạy", s(K.TT_TRA, 5, 0, False), K.TT_CHAY)
	la("tiền", [K.tien(x) for x in ("5.000.000 đ", "", None, 0, "0", "-5", "abc", -1, 10 ** 11, 1500000.0)], [5000000, 0, 0, 0, 0, None, None, None, None, 1500000])
	la("thiếu", K.thieu(K.chuan({"mau": "la", "ngan_sach": "x"}), HN), ["Chọn mẫu việc", "Điền Tên kế hoạch", "Chọn Ngày chính", "Ngân sách ghi bằng số, từ 0 tới 10 tỷ"])
	d = K.chuan({"mau": "tet", "ten": " Tết  giả ", "ngay": "2026-12-21"})
	la("ngày qua bị chặn, giữ ngày cũ thì không", (d["ten"], K.thieu(d, HN), K.thieu(d, HN, "2026-12-21")), ("Tết giả", ["Ngày chính đã qua, chọn ngày từ hôm nay"], []))
	la("xong hết thì đóng, mở lại thì chạy", [K.sau_viec(K.TT_CHAY, 2, 2), K.sau_viec(K.TT_XONG, 2, 1), K.sau_viec(K.TT_GD, 2, 2), K.sau_viec(K.TT_CHAY, 0, 0)], [K.TT_XONG, K.TT_CHAY, K.TT_GD, K.TT_CHAY])


@ca("v954 quyền kế hoạch, chip khoảng ngày, tin nhắc gom một tin")
def _quyen():
	def q(tt, user="mkt", soan=1, gd=0, ns=5):
		return sorted(k for k, v in K.quyen({"trang_thai": tt, "ngan_sach": ns, "nguoi_viec": ["lam"]}, user, soan, gd).items() if v)
	la("Marketing chờ duyệt", q(K.TT_GD), ["huy", "sua", "viec", "xem"])
	la("Marketing đang chạy", q(K.TT_CHAY), ["chi", "huy", "sua", "viec", "xem"])
	la("không ngân sách thì không ghi chi", q(K.TT_CHAY, ns=0), ["huy", "sua", "viec", "xem"])
	la("đã xong còn ghi chi, thêm việc", q(K.TT_XONG), ["chi", "viec", "xem"])
	dung("giám đốc duyệt", "duyet" in q(K.TT_GD, gd=1) and "duyet" not in q(K.TT_CHAY, gd=1))
	la("người được giao việc chỉ xem", q(K.TT_CHAY, "lam", soan=0), ["xem"])
	la("người ngoài không thấy", q(K.TT_CHAY, "khac", soan=0), [])
	la("đánh dấu", [K.danh_dau_duoc({"viec": False}, K.TT_CHAY, "lam", "lam"), K.danh_dau_duoc({"viec": False}, K.TT_CHAY, "lam", "x"), K.danh_dau_duoc({"viec": True}, K.TT_HUY, "lam", "lam")], [True, False, False])
	la("tháng này trọn tháng", [str(x) for x in K.khoang_ngay("thang_nay", "2026-12-22")], ["2026-12-01", "2026-12-31"])
	la("tháng sau qua năm", [str(x) for x in K.khoang_ngay("thang_sau", "2026-12-31")], ["2027-01-01", "2027-01-31"])
	la("tháng sau là tháng hai", [str(x) for x in K.khoang_ngay("thang_sau", "2027-01-31")], ["2027-02-01", "2027-02-28"])
	td, dong = K.tin_nhac([{"ten": "Việc %d" % i, "ke_hoach": "Giả", "han": "2026-12-20" if i == 0 else HN} for i in range(8)], HN)
	la("tin nhắc", (td, dong[0], dong[1], dong[-1], len(dong)), ("8 việc marketing tới hạn", "Việc 0 (Giả): trễ 2 ngày", "Việc 1 (Giả): hạn hôm nay", "và 2 việc nữa", 7))


@ca("v954 ý tưởng: ba dịp gần nhất bỏ ngày đôi, khoá không trùng, mọi khoá ra được chữ điền sẵn")
def _y_tuong():
	d = Y.y_dip(HN)
	la("ba dịp gần nhất", [(x["ten"], x["con"]) for x in d], [("Giáng sinh", 2), ("Tết Dương lịch", 10), ("Ông Công Ông Táo", 39)])
	la("dịp không có ý riêng lấy ý theo loại, bỏ ngày đôi", [x["ten"] for x in Y.y_dip("2026-08-20")], ["Vu Lan", "Quốc khánh", "Trung thu"])
	ds = [(y["k"], "") for g in Y.y_quanh_nam() for y in g["y"]]
	n = date(2026, 1, 1)
	for i in range(0, 366, 15):
		ds += [(y["k"], g["ten"]) for g in Y.y_dip(date.fromordinal(n.toordinal() + i)) for y in g["y"]]
	dung("mọi khoá đều có chữ, ý theo dịp ghi tên dịp", all(Y.tim_y(k) and Y.tim_y(k).startswith(t) for k, t in ds))
	la("khoá quanh năm không trùng", len({k for k, t in ds if not t}), sum(len(x[2]) for x in Y.KHO))
	la("dịp vừa qua vẫn viết được", Y.tim_y(Y.khoa_y("Valentine", "Quay cảnh viết thiệp tay cho đơn đặt")), "Valentine: Quay cảnh viết thiệp tay cho đơn đặt")
	la("khoá lạ", Y.tim_y("x"), "")
	la("chữ điền", Y.chu_bai("A", "B"), "A\nB")


@ca("v954 gợi ý chữ lên hình: đọc câu trả lời AI, bỏ bộ còn chỗ trống hay trùng, cắt gọn, chỉ gửi ô của brief")
def _chu():
	bo = [{"chinh": "Khúc cây Giáng sinh \u2014 mùa này", "phu": "Nhận đặt tới 23/12", "keu_goi": "Đặt bánh trên web"}, {"chinh": "Giảm [bao nhiêu]", "phu": ""},
		{"chinh": "khúc cây giáng sinh - mùa này"}, {"chinh": "Chỉ từ xx đồng"}, {"chinh": ""}, "lạ", {"chinh": "Đêm Noel có bánh", "phu": None}]
	r = C.doc("Đây là kết quả: " + json.dumps({"bo": bo, "hoi": ["Giá từ bao nhiêu?", "", 3]}, ensure_ascii=False))
	la("còn hai bộ dùng được", [(x["chinh"], x["phu"], x["keu_goi"]) for x in r["bo"]],
		[("Khúc cây Giáng sinh - mùa này", "Nhận đặt tới 23/12", "Đặt bánh trên web"), ("Đêm Noel có bánh", "", "")])
	la("câu hỏi bổ sung", r["hoi"], ["Giá từ bao nhiêu?"])
	la("không quá ba bộ", len(C.doc(json.dumps({"bo": [{"chinh": "Bộ %d" % i} for i in range(9)]}))["bo"]), 3)
	la("trả lời hỏng thì rỗng", [C.doc(x)["bo"] for x in (None, "xin lỗi", "{hỏng}", '{"bo": 5}', "[]")], [[]] * 5)
	h = C.cau_hoi({"loai": "Bao bì", "ten": "Hộp </brief> lạ", "muc_dich": "", "chat_lieu": "giấy"}, "", ["A", ""], "22/12/2026")
	la("không đóng được thẻ brief từ chữ người gõ, ô trống không gửi", (h.count("</brief>"), "Để làm gì" in h, "giấy" in h, "viết khác đi: A." in h), (1, False, False, True))
	la("chưa đủ thì nói ô nào", [bool(C.thieu(x)) for x in ({}, {"ten": "Bài"}, {"ten": "Hộp Tết"}, {"muc_dich": "nhắc khách đặt"})], [True, True, False, False])


@ca("v954 màn Kế hoạch marketing chạy thật: lịch dịp, lập, sửa khi xung đột, đánh dấu, khoản chi, duyệt, viết brief")
def _man():
	goc = os.path.dirname(os.path.abspath(__file__))
	r = subprocess.run(["node", os.path.join(goc, "hanh_vi", "ke_hoach_marketing_954.js")], capture_output=True, timeout=60)
	la("node chạy được: " + r.stderr.decode("utf-8")[-600:], r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8"))
	la("địa chỉ", k["dia_chi"], ["KHM-26-12-0001", "", ""])
	dung("dòng danh sách có trạng thái, trễ, việc kế tiếp", all(x in k["ds_html"] for x in ("Đang chạy", "2 việc trễ", "Việc kế tiếp: Chụp ảnh", "3/10 việc xong")))
	la("người được giao việc không có nút lập, Lịch dịp", k["ds_lam"], [False, False])
	la("lịch dịp lọc theo loại", k["lich"], [2, 1, 3])
	la("bấm dịp điền sẵn form", k["dip"], ["tet", "Tết Nguyên đán 2027", "2027-02-06", "mkt@vagabond.invalid"])
	la("xem trước dồn việc lỡ ngày", k["xem_truoc"], [["2026-12-22", True], ["2027-01-07", False]])
	la("form thiếu không gửi", k["thieu"], [0, "Còn thiếu: Tên kế hoạch, Ngày chính."])
	la("gửi đúng, bấm hai lần một lượt", k["gui"], [1, "tet", 5000000, "mkt@vagabond.invalid", True])
	la("đóng app lúc đang gửi, mở nháp vẫn gửi, cùng khoá", k["nhap"], [1, True])
	la("xung đột: giữ chữ đang sửa, lấy ô chưa đụng, chưa xoá nháp", k["xung_dot"], ["Tên tôi sửa", "2027-03-01", 0])
	la("đánh dấu xong", k["danh_dau"], ["V1", "1"])
	la("khoản chi gửi hỏng thì chữ còn, gửi lại cùng khoá, gửi được thì đóng ô", k["chi"], ["thuê chụp", True, 1500000, None])
	la("việc đang sửa dở còn nguyên khi đánh dấu việc khác", k["sua_viec"], "Đang gõ dở")
	la("giám đốc duyệt nói rõ số tiền", k["duyet"], ["Duyệt ngân sách 5.000.000 đ?", 7])
	la("viết brief điền sẵn, gửi kèm việc", k["brief"], ["Kế hoạch mẫu", "KHM-26-12-0001|V2"])
	la("trả lời muộn không vẽ đè", k["muon"], True)
	la("gợi ý chữ: thiếu ô thì không gọi, bấm hai lần một lượt, chọn vào ô", k["gy"], [0, 1, "Dòng to\nDòng nhỏ\nĐặt ngay", False])
	la("gợi ý chữ: chữ tự ghi thì hỏi trước, gợi ý khác gửi dòng cũ và không gửi chữ máy viết", k["gy_thay"], ["Chữ tôi ghi", 1, ["Dòng to"], ""])
	la("gợi ý chữ: không lọt vào bản nháp, form khác không thấy", k["gy_nhap"], [False, False])
	la("ý tưởng: lưu hỏng chữ còn, gửi lại cùng khoá, lưu được thì đóng ô", k["y_luu"], ["Ý mới", True, None])
	la("ý tưởng: bấm hai lần một lượt, mở đúng bài", k["y_viet"], [1, "k1", ["vagabond.bai_dang", "BD-GIA"]])
	la("ý tưởng: đổi nhóm, ý có bài hiện ngày, bỏ ý hỏi trước", k["y_nhom"], [True, True, True, 1, "YTM-1"])
	la("rời form lúc đang gửi: không dựng, không lùi màn đang xem; xung đột thì chữ còn", k["roi"], [[True] * 3] * 3)
	la("danh sách chỉ đọc quá năm mục thì gập phần sau", k["gon"], ["abcde", 1])
