"""v1082 (anh Việt 26/12/2026: "tên người đặt không tự map gợi ý xuống ... luôn bắt đầu là Anh rồi đến tên khách"):
ô Tên người đặt tự điền kèm Anh, Chị; nháp cũ tự cập nhật; hồ sơ khách vẫn mang tên thật. Tên đều bịa."""

import json
import os
import subprocess

from vagabond.khung.kiem_thu.nen import ca, gia_lap, la

gia_lap()

from vagabond import hop_thu_thuan as t, ten_goi as g, tin_tu_dong_thuan as td  # noqa: E402

JS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "ten_nguoi_dat_1082.js")


@ca("v1082 tên gợi ý: hồ sơ trước, chưa nối thì tên trên kênh; nam Anh, nữ Chị, chưa rõ thì chỉ tên; tên tạm thì để trống")
def _goi_y():
	def x(*a):
		r = g.goi_y(*a)
		return r["ten"], r["tu"], r["xung"]
	la("nam có hồ sơ", x("K1", "Nguyễn Văn Thử", "nick", "anh"), ("Anh Nguyễn Văn Thử", "ho_so", "Anh"))
	la("nữ chưa nối", x("", "Khách Instagram", "⟡Trâm 𝗔♪", "chị"), ("Chị Trâm A", "kenh", "Chị"))
	la("chưa rõ: không đoán", x("", "", "Trần Thử", "anh/chị"), ("Trần Thử", "kenh", ""))
	la("tên hồ sơ có Mr.", x("K1", "Mr.Thử", "", "anh/chị"), ("Anh Thử", "ho_so", "Anh"))
	la("đã có Anh thì không lặp", x("K1", "Anh Thử", "", "anh")[0], "Anh Thử")
	la("nữ tên Anh Thư", x("K1", "Anh Thư", "", "chị")[0], "Chị Anh Thư")
	la("công ty không thêm Anh", x("K1", "Công ty TNHH Thử", "", "anh")[0], "Công ty TNHH Thử")
	la("tên hồ sơ tạm thì lấy tên kênh", x("K1", "Khách 1234", "Lê Thử", "anh")[:2], ("Anh Lê Thử", "kenh"))
	la("không có tên nào", x("", "", "Khách Facebook", "anh")[0], "")
	la("tên kênh toàn biểu tượng", x("", "", "🌖✨", "anh")[0], "")
	la("chữ Việt dạng tổ hợp rời", g.sach_ten_kenh("Nguye\u0302\u0303n Thử"), "Nguyễn Thử")


@ca("v1082 bỏ Anh, Chị khi lập hồ sơ: chỉ bỏ đúng chữ đang gọi, tên Anh Thư của khách nữ giữ nguyên")
def _bo():
	la("nam", g.bo("Anh Nguyễn Thử", "anh"), "Nguyễn Thử")
	la("nữ", g.bo("Chị Anh Thư", "chị"), "Anh Thư")
	la("khách nữ, Sales gõ tên trần", g.bo("Anh Thư", "chị"), "Anh Thư")
	la("chưa rõ", g.bo("Anh Thư", "anh/chị"), "Anh Thư")
	la("trống", g.bo(None, "anh"), "")
	la("so cùng người", g.tran("Anh Nguyễn Thử") == g.tran("Mr. nguyễn  thử"), True)


@ca("v1082 nháp cũ: tên máy điền thì cập nhật, tên Sales gõ, xoá hay trợ lý đọc được thì giữ")
def _nhap():
	moi = {"ten": "Anh Lê Thử", "tu": "ho_so", "xung": "Anh"}

	def d(**p):
		return g.dat(p, moi)["ten"]
	la("nháp thử cũ", d(ten="KHÁCH THỬ", mon=[{"ma": "M"}]), "Anh Lê Thử")
	la("tên máy điền lần trước", d(ten="Lê Thử", ten_may="Lê Thử", mon=[{"ma": "M"}]), "Anh Lê Thử")
	la("Sales gõ", d(ten="Cô Ba", ten_may="Lê Thử", sales_sua=["ten"]), "Cô Ba")
	la("Sales xoá", d(ten="", ten_may="Lê Thử", sales_sua=["ten"]), "")
	la("trợ lý đọc từ chat", d(ten="Chị Hoa", ten_may="Lê Thử", ai_dien=["ten"]), "Chị Hoa")
	la("nháp trước v1082 đã chọn món", d(ten="Cô Ba", mon=[{"ma": "M"}]), "Cô Ba")
	la("nháp trước v1082 chưa chọn món", d(ten="Lê Cũ", mon=[]), "Anh Lê Thử")
	la("trợ lý điền ở nháp trước v1082", d(ten="Lê Cũ", mon=[], ai_dien=["ten"]), "Lê Cũ")
	la("chưa có gợi ý thì không xoá tên", g.dat({"ten": "Lê Thử", "ten_may": "Lê Thử"}, {"ten": "", "tu": "", "xung": ""})["ten"], "Lê Thử")
	sach, _l = t.chuan_nhap({"ten": "Anh A", "ten_may": "Anh A", "ten_tu": "la"}, {}, [])
	la("lưu nháp giữ dấu máy điền", (sach["ten_may"], sach["ten_tu"]), ("Anh A", ""))


@ca("v1082 giới tính Facebook báo chỉ dùng khi chưa có gì chắc hơn")
def _xung():
	la("Facebook báo nữ", td.xung_ho("", "", ["cho mình hỏi"], "Nữ"), "chị")
	la("khách tự xưng thắng", td.xung_ho("", "", ["anh đặt bánh"], "Nữ"), "anh")
	la("Sales chọn thắng", td.xung_ho("Chị", "", [], "Nam"), "chị")
	la("không có gì", td.xung_ho("", "", [], ""), "anh/chị")


@ca("v1082 màn thật: nút Anh, Chị hiện khi chưa rõ, chạm là tên đổi; tên trợ lý thay được tên mạng xã hội, không thay tên Sales gõ")
def _man():
	r = subprocess.run(["node", JS], capture_output=True, text=True, timeout=60)
	la("node chạy", r.returncode, 0) if r.returncode == 0 else la("lỗi node", r.stderr[-800:], "")
	kq = json.loads(r.stdout)
	la("mọi điều", [k for k, v in kq.items() if v is not True], [])
