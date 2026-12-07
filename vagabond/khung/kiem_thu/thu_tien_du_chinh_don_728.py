"""v728 Chuyển lại tiền dư khi khách đổi size ngay trên đơn (Loan Anh 07/12/2026).

Ca thật: đơn Pancake trả OnePay, khách đổi size nhỏ hơn, Sales sửa ngay trên đơn đó
rồi bấm Chuyển lại tiền dư. Bảng kê OnePay của ngày đơn chưa về nên máy chưa thấy dư
và mời chọn đơn cũ; Sales gõ số của chính đơn thì gặp câu "Đó là số đơn của chính hoá
đơn này" mà không biết làm gì tiếp. Máy giữ luật v667 (OnePay chỉ tính theo bảng kê),
nhưng nói rõ: chưa có bảng kê (kèm ngày bảng kê mới nhất) thì chờ rồi mở lại; có bảng
kê mà không vượt tổng đơn thì không có phần dư.

Ca chạy CHÍNH các hàm của hoan_tien với biên giả của ca v667; màn Sales chạy thật trong
node (hanh_vi/tien_du_onepay_667.js, ca v728).
"""

from vagabond import hoan_tien as ht
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_tien_du_onepay_667 import SI_NAME, _gia, _si


@ca("v728 câu khi khách trả trên chính đơn: chưa có bảng kê thì nói chờ kèm ngày bảng kê mới nhất; có bảng kê mà không vượt tổng thì nói không có phần dư")
def _cau():
	c = ht.cau_chinh_don("99001", 0, 934000, "2026-12-03")
	dung("nói chưa có trong bảng kê", "chưa có trong bảng kê OnePay" in c)
	dung("ngày bảng kê mới nhất dạng ngày Việt", "tới ngày 03/12/2026" in c)
	dung("nói mở lại khi bảng kê về, không cần gõ số đơn", "không cần gõ số đơn" in c and "mở lại Chuyển lại tiền dư" in c)
	dung("không đọc được ngày thì bỏ câu ngày", "tới ngày" not in ht.cau_chinh_don("99001", 0, 934000, None))
	c2 = ht.cau_chinh_don("99001", 934000, 934000, "2026-12-07")
	dung("có bảng kê, không vượt: nói số và không có phần dư", "934.000 đ" in c2 and "không có phần dư" in c2)
	dung("không có gạch dài", "–" not in c + c2 and "—" not in c + c2)


@ca("v728 gõ số của chính đơn ở màn chọn đơn cũ: vẫn từ chối (không lấy tiền đơn cũ), nhưng câu nói rõ bảng kê OnePay chưa về và khi nào mở lại")
def _go_chinh_don():
	bo, g = _gia(_si())
	with bo:
		try:
			ht.xem_tien_du(SI_NAME, don_cu="97790")
			loi = "KHONG NEM"
		except ValueError as e:
			loi = str(e)
	dung("từ chối với câu mới: " + loi, "chưa có trong bảng kê OnePay" in loi and "97790" in loi)
	dung("đọc ngày bảng kê mới nhất", any("max(ngay)" in q for q in g["sql"]))
	la("không ghi phiếu", g["insert"], [])


@ca("v728 xem tiền dư đơn OnePay chưa thấy dư: trả câu cho lựa chọn Khách trả ngay trên đơn này; đơn đã dư hay đã chọn đơn cũ thì không")
def _xem():
	bo, _g = _gia(_si())
	with bo:
		t = ht.xem_tien_du(SI_NAME)
		dung("có câu chính đơn", "Tiền OnePay của đơn 97790 chưa có trong bảng kê" in t["chinh_don"])
		t2 = ht.xem_tien_du(SI_NAME, don_cu="97615")
	la("đã chọn đơn cũ thì không có câu", t2["chinh_don"], "")
