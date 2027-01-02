"""v1422 (anh Việt 02/01/2027 "Ok duyệt mẫu câu... Sau này chỉ việc thêm vào thôi"): nạp 42 câu đã duyệt vào màn Câu mẫu
trợ lý. Từ đó thêm, sửa, bỏ ngay trên app, không cần bản mới. Tên khách, ngày, giá trong câu đã đổi thành chỗ trống [..].
Chạy lại không nạp lần hai, không sửa câu người đã sửa hay bỏ."""
import frappe

# (chủ đề, dùng khi nào, câu)
CAU_GIAM_DOC_DUYET = [
	("chao_hoi", "Khách mới, chưa biết gọi anh hay chị", "Dạ em đang nói chuyện với anh hay chị [tên] ạ?"),
	("chao_hoi", "Đã biết cách gọi, khách mới chào", "Dạ em chào chị [tên]. Bánh này chị đặt cho dịp gì ạ?"),
	("chao_hoi", "Khách quen nhắn lại", "Dạ em chào chị [tên]. Lần trước chị dùng [bánh lần trước], vị có vừa ý chị không ạ?"),
	("hoi_don", "Khách đang có đơn sắp giao", "Dạ em chào chị [tên]. Bánh của chị hẹn giao [giờ giao] ạ. Chị cần đổi gì thì nhắn em nha."),
	("tu_van_chon", "Khách mua bánh sinh nhật, chưa nói ngày", "Dạ sinh nhật ngày nào vậy chị?"),
	("tu_van_chon", "Chưa biết số người", "Dạ tiệc khoảng mấy người ạ?"),
	("tu_van_chon", "Hỏi vị khách thích", "Dạ chị thích vị nào, hay người nhận thích vị thế nào ạ?"),
	("tu_van_chon", "Khách nói vị gì cũng được", "Dạ vậy chị thích chua chua trái cây, hay đậm chocolate, cà phê ạ?"),
	("tu_van_chon", "Khách mua làm quà", "Dạ bánh này chị tặng ai vậy ạ?"),
	("tu_van_chon", "Khách đặt cho tiệc gia đình", "Dạ tiệc có bé nhỏ hay người lớn tuổi không chị, để em chọn vị dễ ăn ạ."),
	("tu_van_chon", "Gửi mẫu cho khách chọn", "Dạ em gửi chị ba mẫu nhận được [ngày]. Mỗi bánh có một phối vị khác nhau ạ."),
	("hoi_vi", "Nói vị Very Cherry", "Very Cherry có chocolate đen, cherry với phúc bồn tử chua ngọt, kem vani thơm nhẹ rượu kirsch ạ."),
	("hoi_vi", "Nói vị Monsoon", "Monsoon thì thơm trà ô long với matcha, ở giữa là xoài, thơm, chanh dây nên ăn chua dịu ạ."),
	("hoi_vi", "Nói vị Ladyruby", "Ladyruby vị giống ly chè bưởi: đậu xanh, cốt dừa, cùi bưởi, bùi bùi béo béo ạ."),
	("hoi_vi", "Nói vị Hannari", "Hannari có matcha với trà rang, thêm vỏ chanh cho thơm. Chị thích vị trà rang không ạ?"),
	("hoi_vi", "Nói vị Mille Crepe Pandan Yuzu", "Mille Crepe Pandan Yuzu là nhiều lớp crepe mỏng, kem lá dứa với kem quýt yuzu, có thêm xoài và thơm ạ."),
	("hoi_vi", "Nói vị Roman de la Rose", "Roman de la Rose đậm chocolate đen, có cherry rừng với phúc bồn tử, thêm một lớp kem chocolate sữa ạ."),
	("hoi_vi", "Nói vị Tira-Missing-U", "Tira-Missing-U là cà phê với kem mascarpone, có rượu Kahlua nha chị."),
	("hoi_vi", "Nói vị Candle", "Candle có kem hạt dẻ cười bùi béo, thêm vị cà phê với lớp chocolate đen giòn ạ."),
	("hoi_vi", "Nói vị Epi", "Epi có bắp non, khoai tím với lá dứa, vị giống chè bắp ạ."),
	("tu_van_chon", "Khách phân vân Very Cherry với Monsoon", "Dạ chị thích chua ngọt thì lấy Very Cherry, còn thích vị trà thì Monsoon ạ."),
	("tu_van_chon", "Tiệc có ba mẹ, ông bà", "Dạ có ba mẹ thì em nghĩ Ladyruby dễ hợp hơn, vị giống chè bưởi ạ."),
	("tu_van_chon", "Khách còn phân vân", "Dạ chị cứ xem từ từ ạ. Phân vân giữa mẫu nào thì chị nhắn, em nói thêm về vị cho chị dễ chọn."),
	("tu_van_chon", "Khách chưa ưng mẫu đã gửi", "Dạ vậy em tìm vị khác cho chị. Chị muốn bớt béo hay bớt chua ạ?"),
	("tu_van_chon", "Khách nói để hỏi người nhà", "Dạ chị hỏi thử coi ở nhà thích vị gì, rồi nhắn em nha."),
	("hoi_gia", "Hỏi giá, đã biết size", "Dạ [bánh] ổ [size] giá [giá đang bán] ạ."),
	("hoi_gia", "Hỏi giá, chưa chọn size", "Dạ [bánh] từ [giá nhỏ nhất] tới [giá lớn nhất], tuỳ size chị nha."),
	("hoi_gia", "Khách chê giá Candle", "Dạ em hiểu ạ. Bánh Candle dùng chocolate Callebaut với hạt dẻ cười xay, bên em cũng ráng giữ giá lắm rồi ạ."),
	("con_banh", "Mẫu khách hỏi đã hết trong ngày đó", "Dạ [bánh] [ngày] hết rồi ạ. [bánh gần vị] cũng [vị giống nhau], chị xem thử nha."),
	("hoi_vi", "Khách hỏi bánh bơ khi chưa tới mùa", "Dạ mùa này chưa có bơ nên bên em chưa làm lại bánh bơ ạ. Chị thích béo thì em gửi chị xem Candle nha."),
	("hoi_vi", "Bánh khách chọn có rượu kirsch", "Dạ trong kem có chút rượu kirsch. Nhà có bé hay người đang mang thai thì chị nói em, em chọn mẫu khác ạ."),
	("hoi_vi", "Khách nói có người dị ứng mà chưa nói món gì", "Dạ chị cần tránh món gì ạ?"),
	("tu_van_chon", "Khách hỏi size theo số người", "Dạ [số người] người thì ổ [size] là vừa ạ."),
	("dat_don", "Khách đã chọn bánh và ngày", "Dạ vậy [bánh] [size], nhận [ngày]. Chị muốn nhận khoảng mấy giờ ạ?"),
	("gio_giao", "Chưa biết tự lấy hay giao", "Dạ chị ghé lấy hay để em giao tới ạ?"),
	("gio_giao", "Khách hỏi phí giao", "Dạ chị cho em xin địa chỉ, em coi phí giao cho chị ạ."),
	("dat_don", "Hỏi lời chúc", "Dạ chị muốn gửi lời chúc gì kèm bánh ạ?"),
	("dat_don", "Gửi link đặt bánh", "Dạ chị bấm vào đây chọn giờ và ghi lời chúc nha. Không tiện bấm thì chị nhắn, em đặt giúp ạ."),
	("bao_quan", "Dặn bảo quản", "Dạ nhận bánh xong chị để ngăn mát, tới lúc cắt hãy lấy ra ạ."),
	("thong_tin_quan", "Khách nhắn ngoài giờ", "Dạ giờ này bên em nghỉ rồi ạ. Chị cứ nhắn trước, từ 8 giờ sáng em trả lời chị nha."),
	("khieu_nai", "Khách chưa vừa ý", "Dạ em xin lỗi chị. Bánh chưa vừa ý chị chỗ nào, chị nói em nghe với ạ."),
	("khac", "Khách đặt xong, chào kết", "Dạ em cảm ơn chị. Chúc nhà chị tiệc thật vui ạ."),
]


def execute():
	try:
		from vagabond import tro_ly_hoc

		# Câu y hệt ở BẤT KỲ trạng thái nào là đã nạp: câu người đã bỏ thì không dựng dậy.
		return sum(1 for cd, khi, cau in CAU_GIAM_DOC_DUYET if not frappe.db.exists(tro_ly_hoc.DT, {"khi_nao": khi, "nguon": tro_ly_hoc.T.NGUON_TU_THEM})
			and tro_ly_hoc._them_mot(cau, cd, khi, True))
	except Exception:
		# Bản vá hỏng không được chặn cả lần cập nhật site.
		frappe.log_error(title="patches: v1422 nạp câu mẫu", message=frappe.get_traceback())
		return 0
