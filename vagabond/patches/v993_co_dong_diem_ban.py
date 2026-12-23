"""v993: đặt ô Không triển khai trên dòng công thức món của điểm bán, một lần.

Anh Việt 23/12/2026: 66 công thức món nước D1 vừa nạp để mặc định ERPNext (dòng
bán thành phẩm Lab cũng trỏ công thức con), Khải định sửa đổi từng công thức để
tích tay. Luật nay do máy giữ (tru_nvl_cong_thuc.co_dong_diem_ban): bán thành
phẩm pha tại quầy thì phân rã, bán thành phẩm Lab, Pastry chuyển sang thì Không
triển khai. Hook BOM before_validate lo công thức lưu mới; bản vá này lo công
thức đã duyệt (dòng đã duyệt không sửa được qua form).

Chỉ đổi ô cờ của dòng công thức và dựng lại bảng nổ. Không đụng chứng từ, sổ
kho, sổ cái. Lặp lại được: dòng đã đúng luật thì để yên."""


def execute():
	from vagabond.tru_nvl_cong_thuc import sua_cong_thuc_da_duyet

	sua_cong_thuc_da_duyet()
