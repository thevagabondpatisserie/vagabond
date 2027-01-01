# -*- coding: utf-8 -*-
"""Bài hướng dẫn soạn sẵn cho lò nướng, máy trộn bột, máy cán bột, và tên chất tẩy rửa dùng chung cho mọi bài (v1319).

Anh Việt 31/12/2026 19:28: "Lò nướng các thứ nữa, em có chất tẩy rửa lò, lò sàn, lò đối lưu. Máy trộn bột công suất lớn, bàn máy
cán bột ngàn lớp"; 19:29: "Ghi nước tẩy rửa trung tính nhé. em tra toàn bộ mã hàng chất tẩy rửa mà mình mua vào ấy để sử dụng tên
sản phẩm, mã sản phẩm cho đúng trong tài liệu". Mã theo bảng rà mã 23/12/2026. Tiệm chưa có mã nước tẩy lò, nên bài lò dùng nước
trung tính; mua loại chuyên cho lò thì Kho thêm vào bài. Nguồn từng điều: docs/nghiep-vu/huong-dan-may-sop-31-12-2026.md. THUẦN.
"""

TRUNG_TINH = "Nước tẩy rửa trung tính (CCDC00257)"
KHAN = "Khăn lau đa năng (CCDC00065)"
GANG = "Găng tay cao su (CCDC00055, CCDC00056)"
GANG_NONG = "Găng tay chịu nhiệt (CCDC00078)"
NUOC_AM = "Nước ấm dưới 40 độ"
PHA = "Pha nước tẩy rửa trung tính theo nhãn can, vết nhẹ khoảng 20 ml với 1 lít nước ấm"
CAM = "Không dùng javel (CCDC00063), nước tẩy bồn cầu (CCDC00057), bột chà, cọ sắt."

HINH_BEP = ("lo_nguoi", "lo_dang", "lo_khay", "lo_mo", "lo_long", "lo_kinh", "lo_gioang", "lo_quat", "ls_nguoi", "ls_dang", "ls_mo", "ls_quet", "ls_lau",
	"ls_kinh", "tr_rut", "tr_do", "tr_chup", "tr_vet", "tr_lau", "tr_moc", "tr_than", "tr_thu", "cb_rut", "cb_phu", "cb_khe", "cb_dua", "cb_gap", "cb_choi", "cb_dao",
	"cb_truc", "cb_than", "cb_thu")

_HOI = "Hơi nóng phả ra trước. Đứng sang bên, mang găng chịu nhiệt."
# Mùi khét, khói: ngừng hẳn, không thử lại. Để riêng, không gộp với lỗi quá tải (góp ý an toàn trên PR 1380).
KHET = {"gap": "Mùi khét, có khói, tia lửa", "lam": "Dừng máy ngay. Tới được an toàn thì ngắt điện. Gọi quản lý ca, bấm Báo hỏng. Không chạy lại khi thợ chưa kiểm xong."}
_CHAY = {"gap": "Cháy, khét, có khói lạ", "lam": "Không mở cửa lò. Tắt lò, tới được an toàn thì ngắt aptomat. Gọi quản lý ca, bấm Báo hỏng. Không nướng lại khi thợ chưa kiểm xong."}


def _lo_doi_luu():
	tat = {"ten": "Tắt lò, chờ nguội, ngắt điện", "mo_ta": "Mở hé cửa cho nguội dưới 40 độ rồi mới lau.", "hinh": "lo_nguoi", "can_than": "Không tạt nước vào lò còn nóng."}
	kinh = {"ten": "Lau kính cửa", "mo_ta": "Lau hai mặt kính bằng khăn ẩm đã pha, rồi lau lại bằng khăn sạch.", "hinh": "lo_kinh", "can_than": "Kính phải nguội hẳn. Không dùng cọ sắt."}
	return (
		{"k": "hang_ngay", "ten": "Nướng một mẻ", "khi": "Mỗi mẻ nướng", "can": [GANG_NONG], "buoc": [
			{"ten": "Bật lò, chờ đủ nhiệt", "mo_ta": "Chờ màn hình lên đúng nhiệt độ của công thức.", "hinh": "lo_dang"},
			{"ten": "Xếp khay cách đều", "mo_ta": "Chừa khe giữa các khay để gió nóng đi đều.", "hinh": "lo_khay", "can_than": "Không để giấy lót bay phần thừa, quạt hút vào là cháy."},
			{"ten": "Mở cửa từ từ khi lấy bánh", "mo_ta": "Hé cửa cho hơi thoát, rồi mới mở hết.", "hinh": "lo_mo", "can_than": _HOI}],
			"dat": ["Bánh trên và dưới chín đều màu.", "Cửa đóng kín, không xì hơi nóng."],
			"loi": [{"gap": "Bánh chín không đều", "lam": "Bớt khay, chừa khe rộng hơn. Vẫn vậy thì bấm Báo hỏng."}, _CHAY]},
		{"k": "cuoi_ca", "ten": "Lau lò cuối ca", "khi": "Cuối ca, khi lò đã nguội", "can": [TRUNG_TINH, NUOC_AM, KHAN, GANG], "buoc": [
			tat,
			{"ten": "Lấy khay, giá ra rửa riêng", "mo_ta": "Quét hết vụn bánh dưới đáy lò.", "hinh": "lo_khay"},
			{"ten": "Lau lòng lò", "mo_ta": PHA + ". Vắt khăn, lau từ trên xuống, rồi lau lại bằng khăn nước sạch.", "hinh": "lo_long", "can_than": CAM},
			kinh],
			"dat": ["Đáy lò không còn vụn.", "Sờ vào lòng lò không còn nhờn."],
			"loi": [{"gap": "Vết cháy lau không ra", "lam": "Để tới bài Vệ sinh lớn, đừng cạo."}]},
		{"k": "ve_sinh", "ten": "Vệ sinh lớn", "khi": "Mỗi tháng một lần, theo lịch app nhắc", "can": [TRUNG_TINH, NUOC_AM, KHAN, GANG, "Miếng rửa chén (CCDC00241)"], "buoc": [
			tat,
			{"ten": "Tháo khay, giá, rửa sạch", "mo_ta": "Rửa ở bồn bằng nước ấm pha nước tẩy rửa trung tính, xả hết bọt, lau khô.", "hinh": "ke_rua"},
			{"ten": "Làm mềm vết cháy", "mo_ta": "Pha theo mức vết bám nặng trên nhãn can. Đắp khăn đã pha lên vết cháy, để đúng thời gian nhãn ghi, lau ra, rồi lau lại bằng nước sạch.", "hinh": "lo_long", "can_than": CAM},
			{"ten": "Xem quạt trong lò", "mo_ta": "Nhìn cánh quạt có mỡ bám không. Lau tấm che bằng khăn vắt khô.", "hinh": "lo_quat", "can_than": "Không xịt nước vào quạt. Không tự tháo tấm che."},
			{"ten": "Lau gioăng cửa", "mo_ta": "Lau cả vòng gioăng, xem có rách, xẹp không.", "hinh": "lo_gioang", "can_than": "Không kéo mạnh, không chà."},
			kinh,
			{"ten": "Lắp lại, chạy không cho khô", "mo_ta": "Nhiệt độ, thời gian theo sách kèm máy. Lò khô, hết mùi mới nướng bánh. Chụp ảnh sau, bấm Đã vệ sinh.", "hinh": "lo_dang"}],
			"dat": ["Lòng lò sạch, khô, không còn mùi.", "Cửa đóng kín đều cả vòng gioăng."],
			"loi": [{"gap": "Mỡ bám dày trên cánh quạt", "lam": "Bấm Báo hỏng để gọi thợ tháo ra làm sạch."},
				{"gap": "Gioăng rách, xẹp", "lam": "Chụp hình chỗ rách, bấm Báo hỏng để thay."},
				{"gap": "Vết cháy vẫn còn", "lam": "Báo Thu mua tìm nước tẩy chuyên cho lò, hỏi hãng lò trước khi dùng."}]},
	)


def _lo_san():
	nguoi = {"ten": "Tắt lò, chờ nguội hẳn, ngắt điện", "mo_ta": "Sàn đá giữ nóng lâu. Đọc nhiệt độ dưới 40 độ mới lau.", "hinh": "ls_nguoi", "can_than": "Không đổ nước lên sàn lò: đá dễ nứt."}
	kinh = {"ten": "Lau kính và mặt trước", "mo_ta": "Dùng khăn ẩm đã pha, rồi lau lại bằng khăn sạch.", "hinh": "ls_kinh", "can_than": "Kính còn nóng gặp khăn ướt là nứt."}
	return (
		{"k": "hang_ngay", "ten": "Nướng một mẻ", "khi": "Mỗi mẻ nướng", "can": [GANG_NONG], "buoc": [
			{"ten": "Bật lò sớm, chờ sàn nóng đều", "mo_ta": "Chỉnh lửa trên, lửa dưới của từng tầng theo công thức.", "hinh": "ls_dang"},
			{"ten": "Mở cửa, đẩy khay vào sâu", "mo_ta": "Đặt khay nhẹ tay, không thả rơi lên sàn đá.", "hinh": "ls_mo", "can_than": _HOI},
			{"ten": "Quét vụn giữa các mẻ", "mo_ta": "Dùng chổi cán dài kéo vụn, đường, phô mai ra trước.", "hinh": "ls_quet", "can_than": "Vụn cháy để lại làm khét mẻ sau."}],
			"dat": ["Đáy bánh vàng đều.", "Sàn lò không còn vụn cháy."],
			"loi": [{"gap": "Một bên bánh cháy hơn", "lam": "Xoay khay giữa mẻ. Ngày nào cũng vậy thì bấm Báo hỏng."}, _CHAY]},
		{"k": "cuoi_ca", "ten": "Quét sàn lò cuối ca", "khi": "Cuối ca, khi lò đã nguội", "can": ["chổi cán dài", KHAN, TRUNG_TINH, NUOC_AM], "buoc": [
			nguoi,
			{"ten": "Quét sạch sàn từng tầng", "mo_ta": "Quét từ trong ra ngoài, kỹ ở góc và khe.", "hinh": "ls_quet"},
			kinh],
			"dat": ["Sàn từng tầng không còn vụn.", "Kính nhìn rõ bên trong."],
			"loi": [{"gap": "Đường cháy dính chặt", "lam": "Để tới bài Vệ sinh lớn, đừng tạt nước."}]},
		{"k": "ve_sinh", "ten": "Vệ sinh lớn", "khi": "Mỗi tháng một lần, theo lịch app nhắc", "can": ["chổi cán dài", "cây cạo nhựa hoặc gỗ", "máy hút bụi", KHAN, TRUNG_TINH, NUOC_AM, GANG], "buoc": [
			nguoi,
			{"ten": "Cạo nhẹ vết cháy trên sàn", "mo_ta": "Cạo nằm ngang mặt đá, rồi quét, hút hết bụi ở góc.", "hinh": "ls_quet", "can_than": "Không dùng chất tẩy trên sàn đá: đá hút vào rồi ám lên bánh."},
			{"ten": "Lau sàn và lòng lò", "mo_ta": "Khăn nước sạch, vắt thật khô, quấn vào đầu chổi để lau sâu bên trong.", "hinh": "ls_lau"},
			kinh,
			{"ten": "Chạy không cho khô", "mo_ta": "Nhiệt độ, thời gian theo sách kèm máy. Lò khô, hết mùi mới nướng bánh. Chụp ảnh sau, bấm Đã vệ sinh.", "hinh": "ls_dang"}],
			"dat": ["Sàn lò khô, phẳng, không còn mảng đen dày.", "Cửa từng tầng đóng kín."],
			"loi": [{"gap": "Sàn đá nứt, vỡ", "lam": "Ngừng dùng tầng đó, chụp hình, bấm Báo hỏng."},
				{"gap": "Sàn lò bằng thép, không phải đá", "lam": "Lau như lòng lò, khăn ẩm có pha nước tẩy rửa trung tính, rồi lau lại nước sạch."},
				{"gap": "Đèn trong lò không sáng", "lam": "Không tự thay. Bấm Báo hỏng."}]},
	)


def _tron():
	rut = {"ten": "Tắt máy, rút điện", "mo_ta": "Máy đấu thẳng thì ngắt aptomat.", "hinh": "tr_rut", "can_than": "Luôn ngắt điện trước khi đưa tay vào cối."}
	rua = {"ten": "Rửa cối và móc trộn", "mo_ta": "Cối, móc tháo được thì đem ra bồn rửa. Cối gắn liền máy thì lau tại chỗ, không để đọng nước.", "hinh": "tr_moc", "can_than": CAM}
	return (
		{"k": "dung", "ten": "Trộn một mẻ bột", "khi": "Mỗi mẻ trộn", "can": ["cân nguyên liệu", "tem máy ghi sức trộn"], "buoc": [
			{"ten": "Cho nước vào trước, bột vào sau", "mo_ta": "Cân đủ nguyên liệu. Bột khô, ít nước thì chia mẻ nhỏ hơn.", "hinh": "tr_do", "can_than": "Không quá sức ghi trên tem máy: cháy động cơ, gãy móc."},
			{"ten": "Hạ chụp che, chạy số chậm", "mo_ta": "Bột quyện lại rồi mới lên số nhanh.", "hinh": "tr_chup", "can_than": "Tắt máy, chờ cối đứng hẳn rồi mới đổi số nếu máy đổi số bằng cần gạt."},
			{"ten": "Chờ cối đứng hẳn, lấy bột ra", "mo_ta": "Mở chụp, dùng cây vét nhựa lấy bột.", "hinh": "tr_vet", "can_than": "Không thò tay, không đưa cây vét vào khi máy còn quay. Buộc tóc, tháo trang sức, xắn tay áo."}],
			"dat": ["Bột mịn, cối gần sạch bột bám.", "Máy chạy êm, không giật."],
			"loi": [{"gap": "Bấm mà máy không chạy", "lam": "Xem chụp che đã hạ hết, cối đã vào khớp, nút dừng khẩn đã nhả chưa."},
				{"gap": "Máy ì, kêu to", "lam": "Tắt máy, so mẻ bột với sức trộn ghi trên tem máy, quá sức thì chia mẻ. Đúng sức mà vẫn ì thì rút điện, bấm Báo hỏng."},
				KHET]},
		{"k": "cuoi_ca", "ten": "Rửa cối, móc trộn", "khi": "Sau mẻ cuối, hoặc khi đổi loại bột", "can": [TRUNG_TINH, NUOC_AM, KHAN, "cây vét nhựa"], "buoc": [
			rut,
			{"ten": "Vét hết bột bám", "mo_ta": "Vét thành cối, móc, trục giữa khi bột còn mềm.", "hinh": "tr_vet"},
			rua,
			{"ten": "Lau lại, để khô", "mo_ta": "Lau hai lần bằng khăn nước sạch cho hết bọt, rồi lau khô.", "hinh": "tr_lau"},
			{"ten": "Lau chụp che và thân máy", "mo_ta": PHA + ", vắt khăn thật khô.", "hinh": "tr_than", "can_than": "Không xịt nước, không dội vòi vào máy."}],
			"dat": ["Cối, móc khô, không còn bột ở chân móc.", "Chụp che nhìn trong, đóng mở nhẹ."],
			"loi": [{"gap": "Bột khô cứng ở chân móc", "lam": "Đắp khăn ấm cho bột mềm rồi vét bằng cây nhựa, không dùng dao."}]},
		{"k": "ve_sinh", "ten": "Vệ sinh lớn", "khi": "Mỗi tháng một lần, theo lịch app nhắc", "can": [TRUNG_TINH, NUOC_AM, KHAN, "cọ mềm khô", "máy hút bụi"], "buoc": [
			rut, rua,
			{"ten": "Hút bột ở khe và sau máy", "mo_ta": "Quét, hút khe gió, gầm máy, chân máy.", "hinh": "tr_than", "can_than": "Không thổi hơi: bột chui vào động cơ và bay mù."},
			{"ten": "Xem dầu ở đầu trộn", "mo_ta": "Lau khô quanh trục móc rồi nhìn xem có dầu rỉ ra không.", "hinh": "tr_lau", "can_than": "Thấy dầu nhỏ xuống cối thì ngừng dùng máy ngay."},
			{"ten": "Chạy thử không tải", "mo_ta": "Cối trống, hạ chụp, chạy số chậm. Thử chụp che theo sách kèm máy: mở chụp là máy phải tự dừng. Chụp ảnh sau, bấm Đã vệ sinh.", "hinh": "tr_thu", "can_than": "Không đưa tay vào cối khi thử."}],
			"dat": ["Mở chụp che là máy dừng.", "Không rỉ dầu, không tiếng lạ."],
			"loi": [{"gap": "Mở chụp mà máy vẫn quay", "lam": "Rút điện, treo giấy Không dùng, bấm Báo hỏng."}, {"gap": "Rỉ dầu, dây đai kêu rít", "lam": "Bấm Báo hỏng để gọi thợ."}]},
	)


def _can_bot():
	rut = {"ten": "Tắt máy, rút điện", "mo_ta": "Máy đấu thẳng thì ngắt aptomat.", "hinh": "cb_rut", "can_than": "Luôn ngắt điện trước khi tháo dao gạt, chạm vào trục cán."}
	dao = {"ten": "Tháo dao gạt, lau sạch", "mo_ta": "Mở khe cán hết cỡ, nhấc dao gạt ra. Lau bằng khăn ấm đã pha, lau khô, lắp lại đúng chiều.", "hinh": "cb_dao", "can_than": "Lưỡi dao gạt bén: cầm qua khăn dày."}
	return (
		{"k": "dung", "ten": "Cán bột ngàn lớp", "khi": "Mỗi lần cán", "can": ["bột áo", "thước đo độ dày"], "buoc": [
			{"ten": "Hạ bàn, rắc bột áo mỏng", "mo_ta": "Rắc đều lên băng và miếng bột, vừa đủ khỏi dính.", "hinh": "cb_phu"},
			{"ten": "Mở khe rộng hơn miếng bột", "mo_ta": "Lượt đầu chỉ ép nhẹ cho bột phẳng.", "hinh": "cb_khe"},
			{"ten": "Cán qua lại, giảm khe từng nấc", "mo_ta": "Bột ra hết khỏi trục rồi mới chỉnh khe, đổi chiều.", "hinh": "cb_dua", "can_than": "Không luồn tay dưới chụp che. Không để dao, khuôn, khăn trên băng khi máy chạy."},
			{"ten": "Xong thì dừng máy, gập bàn", "mo_ta": "Quét bột áo trước khi gập. Nâng tới khi chốt khoá.", "hinh": "cb_gap", "can_than": "Giữ chắc bàn khi nâng, hạ: rơi xuống kẹp tay."}],
			"dat": ["Miếng bột dày đều hai mép.", "Lớp bơ không vỡ, không lòi ra."],
			"loi": [{"gap": "Bột nhăn, gợn sóng", "lam": "Giảm khe quá nhiều một lượt. Mở lại, giảm từng chút."},
				{"gap": "Bột dính trục", "lam": "Dừng máy, rắc thêm bột áo, xem dao gạt còn áp sát trục không."},
				{"gap": "Bơ chảy, lòi ra", "lam": "Đem bột vào tủ mát nghỉ rồi cán tiếp."}, KHET]},
		{"k": "cuoi_ca", "ten": "Làm sạch sau khi cán", "khi": "Cuối ca, hoặc khi đổi loại bột", "can": ["chổi mềm khô", "cây vét nhựa", TRUNG_TINH, KHAN], "buoc": [
			rut,
			{"ten": "Chải khô băng tải", "mo_ta": "Chải bột từ giữa ra hai đầu, hứng bằng khay.", "hinh": "cb_choi", "can_than": "Không xịt nước, không thổi hơi."},
			{"ten": "Gỡ bột bám trên trục", "mo_ta": "Dùng cây vét nhựa, rồi lau bằng khăn hơi ẩm.", "hinh": "cb_truc", "can_than": "Không dùng dao: trục xước là bột dính mãi."},
			dao,
			{"ten": "Đổ khay bột, lau thân, gập bàn", "mo_ta": "Khay hứng dưới trục đổ mỗi ngày, bột để lâu có mọt.", "hinh": "cb_gap"}],
			"dat": ["Trục, băng không còn bột ẩm.", "Dao gạt áp sát trục, đủ hai lưỡi."],
			"loi": [{"gap": "Băng có bột ẩm dính chặt", "lam": "Để khô rồi chải, đừng cạo bằng vật bén."}]},
		{"k": "ve_sinh", "ten": "Vệ sinh lớn", "khi": "Mỗi tháng một lần, theo lịch app nhắc", "can": [TRUNG_TINH, NUOC_AM, KHAN, "chổi mềm khô", "cây vét nhựa"], "buoc": [
			rut,
			{"ten": "Chải khô, rồi lau băng tải", "mo_ta": PHA + ". Vắt khăn thật khô, lau hai mặt băng, lau lại nước sạch, để khô.", "hinh": "cb_choi", "can_than": "Chỉ dùng nước tẩy trung tính, không cồn, không javel: băng cứng và nứt."},
			{"ten": "Làm sạch trục cán", "mo_ta": "Vét, lau trục trên, trục dưới và hai đầu trục.", "hinh": "cb_truc"},
			dao,
			{"ten": "Hút bột gầm máy, lau thân", "mo_ta": "Lau nút bấm bằng khăn vắt khô.", "hinh": "cb_than", "can_than": "Không để nước chảy vào nút bấm, tủ điện."},
			{"ten": "Chạy thử không bột", "mo_ta": "Băng chạy giữa, không lệch. Thử chụp che theo sách kèm máy: nhấc chụp là máy phải tự dừng. Chụp ảnh sau, bấm Đã vệ sinh.", "hinh": "cb_thu", "can_than": "Không đưa tay gần trục khi thử."}],
			"dat": ["Băng khô, chạy giữa, không trượt.", "Nhấc chụp che là máy dừng."],
			"loi": [{"gap": "Băng lệch, trượt hoặc sờn mép", "lam": "Bấm Báo hỏng để thợ căng lại hoặc thay."}, {"gap": "Nhấc chụp mà máy vẫn chạy", "lam": "Rút điện, treo giấy Không dùng, bấm Báo hỏng."},
				{"gap": "Băng bằng vải", "lam": "Tháo ra giặt dưới 40 độ, phơi căng cho khô rồi mới lắp."}]},
	)


BAI_BEP = {"Lò đối lưu": _lo_doi_luu(), "Lò tầng": _lo_san(), "Máy trộn bột": _tron(), "Máy cán bột": _can_bot()}
# Máy khai loại tự gõ hoặc loại Khác thì nhận theo tên. Đọc từ trên xuống, chữ nào có trước thì lấy.
_THEO_TEN = (("lò nướng sàn", "Lò tầng"), ("lò sàn", "Lò tầng"), ("lò tầng", "Lò tầng"), ("lò nướng đối lưu", "Lò đối lưu"), ("lò đối lưu", "Lò đối lưu"), ("lò nướng xoay", "Lò đối lưu"),
	("lò xoay", "Lò đối lưu"), ("trộn bột", "Máy trộn bột"), ("cối đánh trứng", "Máy trộn bột"), ("cán bột", "Máy cán bột"), ("cán croissant", "Máy cán bột"))


def loai_theo_ten(chu):
	"""Loại bài hợp với tên máy, không có thì rỗng. THUẦN."""
	c = " ".join(str(chu or "").split()).lower()
	return next((l for t, l in _THEO_TEN if t in c), "")
