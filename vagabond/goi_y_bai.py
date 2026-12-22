# -*- coding: utf-8 -*-
"""v957 Bài đăng: đoán chủ đề và gợi ý tiêu đề (anh Việt 22/12/2026: Marketing để trống chủ
đề, muốn máy đoán sẵn để chỉ việc bấm chọn; bài cần có tiêu đề riêng như sổ Evernote).

Cả tệp là phép THUẦN, không chạm Frappe. Phần đọc, ghi nằm ở bai_dang.py.
  - doan_chu_de: đoán ngay từ chữ của bài, không gọi AI, không tốn lượt;
  - cau_hoi_goi_y, doc_goi_y: một lượt AI trả ba tiêu đề và chủ đề hợp nhất, khi người
    soạn bấm Gợi ý tiêu đề."""

import json
import re
import unicodedata

SO_CHU_DE = 3
SO_TIEU_DE = 3
TRAN_TIEU_DE = 100
DIEM_IT_NHAT = 3
TRAN_CHU = 4000

# Chữ nhận biết của mười hai chủ đề gieo sẵn (khoá là tên bỏ dấu, chữ thường). 3 điểm: một
# chữ là đủ để gợi ý; 1 điểm: chỉ góp thêm. Không dùng địa chỉ, "đặt bánh", "nhắn tin" vì
# bài nào cũng có ở chân bài. Chủ đề Marketing tự tạo thì khớp theo tên chủ đề.
TU_CHU_DE = {
	"chuong trinh khuyen mai": ((3, ("khuyến mãi", "khuyến mại", "ưu đãi", "giảm giá", "voucher", "mua 1 tặng 1", "đồng giá", "flash sale", "mã giảm")),
		(1, ("tặng kèm", "quà tặng", "áp dụng"))),
	"content cho story": ((3, ("story",)),),
	"gioi thieu banh nuong": ((3, ("croissant", "danish", "pain au chocolat", "brioche", "sourdough", "bánh nướng", "puff pastry", "kouign amann", "cookie", "madeleine", "financier", "viennoiserie", "panettone")),
		(1, ("ra lò", "ngàn lớp", "bánh mì", "lò nướng"))),
	"gioi thieu banh o": ((3, ("bánh ổ", "bánh kem", "bánh sinh nhật", "mille crepe", "mille crepes", "mille crêpe", "mille crêpes", "chiffon", "gateau", "gâteau", "cheesecake")),
		(1, ("sinh nhật", "nến", "castella", "cốt bánh"))),
	"gioi thieu entremet": ((3, ("entremet", "entremets", "mousse", "bûche", "buche")),
		(1, ("glaze", "confit", "crémeux", "cremeux", "dacquoise", "insert"))),
	"gioi thieu mon nuoc moi": ((3, ("latte", "món nước", "đồ uống", "thức uống", "cà phê", "espresso", "cold brew", "trà sữa", "mocktail", "matcha latte")),
		(1, ("trà", "ly nước", "uống", "đá xay"))),
	"khong gian - dia diem": ((3, ("không gian", "khai trương", "chi nhánh", "cửa hàng mới", "bàn tiệc", "góc ngồi")),
		(1, ("trang trí", "ghé tiệm", "ghé quầy", "ấm cúng", "thực khách"))),
	"seasonal item": ((3, ("giáng sinh", "noel", "noël", "trung thu", "tết", "valentine", "halloween", "phục sinh", "theo mùa", "mùa đông", "mùa thu", "mùa hè", "mùa xuân", "8/3", "20/10", "20/11", "seasonal")),
		(1, ("năm mới", "mùa lễ", "giới hạn", "dịp lễ"))),
	"sharing - kien thuc": ((3, ("nguồn gốc", "lịch sử", "kiến thức", "từ nguyên", "khoa học", "bạn có biết")),
		(1, ("kỹ thuật", "nghiên cứu", "thế kỷ", "vì sao", "tại sao", "ra đời"))),
	"sonneto social": ((3, ("sonneto",)), (1, ("khoá học", "học viên", "lớp học"))),
	"tin tuyen dung": ((3, ("tuyển dụng", "ứng tuyển", "tuyển nhân viên", "gửi cv", "cần tuyển")), (1, ("ứng viên", "cv", "phỏng vấn", "ca làm"))),
	"weekend set": ((3, ("weekend", "cuối tuần")), (1, ("set bánh", "combo"))),
}

# "Không ưu đãi", "không giảm giá" là câu Marketing ghi để dặn AI, không phải bài khuyến mãi.
PHU_DINH = re.compile(r"không\s+(?:có\s+|kèm\s+|áp dụng\s+)?(?:ưu đãi|giảm giá|khuyến mãi|khuyến mại|voucher)")
DAU_CU = (("óa", "oá"), ("òa", "oà"), ("ỏa", "oả"), ("õa", "oã"), ("ọa", "oạ"), ("úy", "uý"), ("ùy", "uỳ"), ("ủy", "uỷ"), ("ũy", "uỹ"), ("ụy", "uỵ"))


def chuan_chu(s):
	"""Chữ thường, dấu dựng sẵn (điện thoại hay gửi dấu tách rời), dấu đặt kiểu mới, một
	khoảng trắng. GIỮ dấu tiếng Việt: bỏ dấu thì "trả" thành "trà", "tét" thành "tết"."""
	s = unicodedata.normalize("NFC", str(s or "")).lower()
	for cu, moi in DAU_CU:
		s = s.replace(cu, moi)
	return re.sub(r"\s+", " ", s)


def _dem(tu, chu):
	return len(re.findall(r"(?<!\w)%s(?!\w)" % re.escape(chuan_chu(tu)), chu))


def doan_chu_de(y_chinh, chu_de, tieu_de="", story=False, so=SO_CHU_DE):
	"""Các chủ đề hợp nhất với bài, hợp nhất trước. chu_de: [{"ma", "ten", ...}] theo thứ
	tự trên màn. Trả bản sao các dòng đó kèm "vi" (câu vì sao gợi ý). Chữ ở tiêu đề và dòng
	đầu tính gấp đôi vì đó là chuyện chính của bài. Không đủ căn cứ thì trả rỗng, không đoán bừa."""
	from vagabond.bai_dang import bo_dau
	than = PHU_DINH.sub(" ", chuan_chu(str(y_chinh or "")[:TRAN_CHU]))
	dong_dau = str(y_chinh or "").strip().split("\n", 1)[0][:200]
	dau = PHU_DINH.sub(" ", chuan_chu("%s . %s" % (tieu_de or "", dong_dau)))
	ra = []
	for i, cd in enumerate(chu_de or []):
		ten = str(cd.get("ten") or "")
		khoa = bo_dau(ten)
		nhom = list(TU_CHU_DE.get(khoa) or ())
		rieng = re.sub(r"^giới thiệu ", "", chuan_chu(ten)).strip()
		if len(rieng) > 1 and not any(rieng == chuan_chu(t) for _, tu in nhom for t in tu):
			nhom.append((3, (rieng,)))
		diem, thay = 0, []
		for d, tu in nhom:
			for t in tu:
				n, nd = _dem(t, than), _dem(t, dau)
				if n or nd:
					diem += d + (d if nd else 0) + min(max(n - 1, 0), 2)
					thay.append((d, t))
		if story and khoa == "content cho story":
			diem += 100
		if diem < DIEM_IT_NHAT:
			continue
		thay = [t for _, t in sorted(thay, key=lambda x: -x[0])][:3]
		vi = "Bài có chữ: " + ", ".join(thay) if thay else "Kiểu bài là Story"
		ra.append((-diem, i, dict(cd, vi=vi)))
	return [x[2] for x in sorted(ra, key=lambda x: x[:2])[:so]]


def cau_hoi_goi_y(y_chinh, chu_de):
	"""Câu xin tiêu đề và chủ đề. Chủ đề đánh số để AI không trả tên lạ."""
	cau = ("Lần này không viết bài. Đọc Ý CHÍNH bên dưới rồi:\n"
		"1. Đặt %d tiêu đề cho bài, khác hướng nhau, mỗi tiêu đề 4 đến 12 chữ, tối đa 80 ký tự, tiếng Việt có dấu, không biểu tượng, "
		"không hashtag, không dấu chấm cuối. Đọc tiêu đề là biết bài nói về món gì, dịp gì. Chỉ dùng thông tin có trong Ý CHÍNH.\n"
		"2. Chọn 1 đến 2 số chủ đề hợp nhất trong danh sách, hợp nhất đứng trước. Không chủ đề nào hợp thì để trống." % SO_TIEU_DE)
	cau += "\n\n<chu_de>\n%s\n</chu_de>" % "\n".join("%d. %s" % (i, str(c.get("ten") or "").strip()[:60]) for i, c in enumerate(chu_de or [], 1))
	cau += "\n\nChỉ trả về JSON dạng {\"tieu_de\": [\"...\", \"...\", \"...\"], \"chu_de\": [1]}."
	return cau + "\n\n<y_chinh>\n%s\n</y_chinh>" % str(y_chinh or "").strip()[:TRAN_CHU]


def chuan_tieu_de(s, tran=TRAN_TIEU_DE):
	"""Một dòng, bỏ khoảng trắng thừa, gạch dài thành gạch thường."""
	return re.sub(r"\s+", " ", str(s or "").replace(chr(0x2014), "-").replace(chr(0x2013), "-")).strip()[:tran].strip()


def doc_goi_y(chu, chu_de):
	"""Đọc câu trả lời của AI. Trả {"tieu_de": [...], "chu_de": [dòng chủ đề]}; số ngoài
	danh sách, trùng, sai dạng thì bỏ. Trả lời hỏng thì cả hai rỗng."""
	rong = {"tieu_de": [], "chu_de": []}
	m = re.search(r"\{.*\}", str(chu or ""), re.S)
	if not m:
		return rong
	try:
		goi = json.loads(m.group(0))
	except ValueError:
		return rong
	td, cd = goi.get("tieu_de"), goi.get("chu_de")
	for t in td if isinstance(td, list) else []:
		t = chuan_tieu_de(t).strip(" .\"'“”") if isinstance(t, str) else ""
		if t and t not in rong["tieu_de"]:
			rong["tieu_de"].append(t)
	rong["tieu_de"] = rong["tieu_de"][:SO_TIEU_DE]
	da = set()
	for s in cd if isinstance(cd, list) else [cd]:
		if isinstance(s, bool) or not re.match(r"^\d{1,3}$", str(s if s is not None else "").strip()):
			continue
		s = int(s)
		if 1 <= s <= len(chu_de or []) and s not in da and len(da) < 2:
			da.add(s)
			rong["chu_de"].append(dict(chu_de[s - 1], vi="AI đọc bài và chọn"))
	return rong
