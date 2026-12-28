"""Cây kho bốn chặng của bếp và luật chọn kho nguồn khi nổ lệnh sản xuất.

Khải chốt 21/08/2026: mỗi bếp đi bốn chặng, mỗi chặng một kho, và kho nào
lấy hàng từ kho nào phải cố định thành luật chứ không để người tạo lệnh tự
chọn. Nguyên liệu về kho tổng 307 do bộ phận kho giữ, chuyển sang kho nguyên
liệu của bếp, rồi đi lên dần:

    Kho tổng 307
        v  chuyển kho nội bộ
    <Bếp> - Nguyên liệu          chặng nguyen_lieu
        v
    <Bếp> - BTP sơ cấp           lấy từ Nguyên liệu
        v
    <Bếp> - BTP sẵn sàng         lấy từ BTP sơ cấp, cộng Nguyên liệu
        v
    <Bếp> - Thành phẩm           lấy từ BTP sẵn sàng, cộng Nguyên liệu

CÂY BỐN CHẶNG TRÊN LÀ LỊCH SỬ, KHÔNG CÒN CHẠY
---------------------------------------------
Anh Việt chốt 28/08/2026: bỏ hẳn phương án chuyển hàng qua kho trung gian.
Hai kho BTP sơ cấp và BTP sẵn sàng của cả hai bếp đã tắt, mọi lệnh rút
nguyên liệu từ kho Nguyên liệu của bếp và cũng nhập trả về đó, trừ thành
phẩm thì nhập kho Thành phẩm. Xem ghi chú dài ở `LUAT_NGUON` phía dưới.

Giữ sơ đồ cũ ở đây để đọc lại được ý ban đầu, chứ đừng dựng lại theo nó.

VÌ SAO 307 KHÔNG LÀM KHO CHA
----------------------------
Đề bài ban đầu đặt `Kho tổng 307 - TV` làm kho cha của cả cây. Không làm
được: nó đang là kho lá và đã có 775 dòng sổ kho, 282 bản ghi tồn. ERPNext
từ chối đổi một kho đã phát sinh giao dịch thành kho nhóm, đúng câu
"Warehouses with existing transaction can not be converted to group" trong
`erpnext/stock/doctype/warehouse/warehouse.py`. Cùng một cái bẫy với TK 331
hôm 21/08, chỉ khác bảng.

Nên 307 đứng NGANG HÀNG, giữ vai kho nguyên liệu gốc; hai kho nhóm
`Bếp Baker - TV` và `Bếp Pastry - TV` vốn đã là kho nhóm sẵn thì làm cha cho
bốn kho lá của từng bếp. Luật backflush không đổi một dòng nào.

LUẬT NÀY CÀI Ở ĐÂU
------------------
Ở hook `validate` của Work Order chứ không ở chỗ tạo lệnh trên app. Lệnh sản
xuất sinh ra từ ít nhất bốn đường: màn Tạo lệnh, màn Bán thành phẩm cần làm,
mô đun phantom, và tay người trên Desk. Sửa một đường là ba đường kia vẫn
lấy sai kho, mà sai kho thì trừ nhầm tồn của bếp khác - không ai thấy cho
tới lúc kiểm kê.
"""

import json

import frappe
from frappe.utils import cint, flt

# Bốn chặng, theo đúng thứ tự đi lên.
NGUYEN_LIEU = "nguyen_lieu"
BTP_SO_CAP = "btp_so_cap"
BTP_SAN_SANG = "btp_san_sang"
THANH_PHAM = "thanh_pham"
CAC_CHANG = (NGUYEN_LIEU, BTP_SO_CAP, BTP_SAN_SANG, THANH_PHAM)

TEN_CHANG = {
	NGUYEN_LIEU: "Nguyên liệu",
	BTP_SO_CAP: "BTP sơ cấp",
	BTP_SAN_SANG: "BTP sẵn sàng",
	THANH_PHAM: "Thành phẩm",
}

# Kho của chặng nào lấy hàng từ chặng nào. Khoá là chặng của MÓN ĐANG LÀM,
# giá trị là danh sách chặng được phép lấy nguyên liệu, xếp theo thứ tự ưu
# tiên. Đọc ngược lại bảng của Khải: dòng "Thành phẩm" ghi "blf từ BTP sẵn
# sàng + Nguyên liệu" thành ra [BTP_SAN_SANG, NGUYEN_LIEU].
#
# ĐỔI LUẬT 28/08/2026: RÚT TUỘT TỪ KHO NGUYÊN LIỆU
# ------------------------------------------------
# Khải đề nghị tắt hẳn hai kho logic BTP sơ cấp và BTP sẵn sàng ở cả hai
# bếp, anh Việt chốt. Từ nay mọi lệnh lấy nguyên liệu từ MỘT kho duy nhất
# là kho Nguyên liệu của bếp, và cũng nhập trả về đó, trừ thành phẩm thì
# nhập kho Thành phẩm.
#
# Vì sao đổi, đo trên site ngày 28/08:
#
# * Bốn kho trung gian (hai bếp nhân hai chặng) có 23 bản ghi tồn kho mà
#   tồn đều bằng 0, và KHÔNG MỘT BÚT TOÁN KHO NÀO từng đi qua chúng. Dựng
#   ra từ 21/08 tới giờ chưa hàng nào ghé.
# * Sáu lệnh sản xuất từng trỏ vào chúng thì cả sáu đã bị huỷ. Đó chính là
#   những lệnh Khải thử rồi gặp "thiếu nguyên liệu" - luật cũ bảo lấy hàng
#   từ kho sơ cấp, mà kho đó rỗng nên ERPNext báo thiếu, hoàn toàn đúng.
# * Hàng thật nằm ở kho Nguyên liệu: Pastry 132 mã có tồn, Baker 84 mã.
#
# Nói cách khác bếp KHÔNG chuyển hàng qua kho trung gian trên thực tế. Giữ
# một luật đòi hàng ở nơi không có hàng thì luật đó chỉ làm bếp đứng.
#
# PHƯƠNG ÁN CHUYỂN KHO TRUNG GIAN: BỎ HẲN, KHÔNG DÙNG NỮA
# --------------------------------------------------------
# Anh Việt chốt 28/08/2026, sau khi Khải đề nghị: "phương án chuyển kho
# trung gian là bỏ luôn, không dùng nữa". Đây KHÔNG phải một công tắc tắt
# tạm chờ ngày bật lại. Bếp không đi qua kho trung gian trên thực tế, và
# một luật đòi hàng ở nơi không có hàng thì chỉ làm bếp đứng.
#
# Bản luật cũ chép lại đây để đọc lịch sử, ĐỪNG chép ngược lên trên:
#     BTP_SO_CAP:   [NGUYEN_LIEU]
#     BTP_SAN_SANG: [BTP_SO_CAP, NGUYEN_LIEU]
#     THANH_PHAM:   [BTP_SAN_SANG, BTP_SO_CAP, NGUYEN_LIEU]
# Ai muốn quay về bản đó thì phải hỏi anh Việt trước, vì quay về là bếp
# lại gặp đúng câu "thiếu nguyên liệu" mà Khải đã gặp sáu lần.
LUAT_NGUON = {
	BTP_SO_CAP: [NGUYEN_LIEU],
	BTP_SAN_SANG: [NGUYEN_LIEU],
	THANH_PHAM: [NGUYEN_LIEU],
}

# Chặng nào nhập hàng về kho nào. Chỉ thành phẩm mới rời kho Nguyên liệu.
LUAT_KHO_DICH = {
	BTP_SO_CAP: NGUYEN_LIEU,
	BTP_SAN_SANG: NGUYEN_LIEU,
	THANH_PHAM: THANH_PHAM,
}

# Hai chặng kho đã tắt hẳn. Giữ tên ở đây để hàm tắt kho và ca kiểm cùng
# đọc một chỗ, và để người sau biết bốn kho nào đang nằm im.
CHANG_TAT = (BTP_SO_CAP, BTP_SAN_SANG)

# Hai bếp, kèm tiền tố tên kho và người giữ kho.
BEP = {
	"baker": {"ten": "Baker", "kho_nhom": "Bếp Baker - TV"},
	"pastry": {"ten": "Pastry", "kho_nhom": "Bếp Pastry - TV"},
}

# Kho lá của từng bếp theo chặng. Tên kho ĐÃ CÓ giữ nguyên, hai kho mới đặt
# theo đúng nếp cũ "<Bếp> - <Chức năng>" để máy ghép hậu tố " - TV".
#
# Đề bài viết "Baker - BTP TV - sẵn sàng". Đặt đúng chữ đó thì ERPNext tự
# nối thêm hậu tố công ty thành "Baker - BTP TV - sẵn sàng - TV", hai chữ TV
# trong một tên. Nên rút còn "BTP sẵn sàng", tên đầy đủ ra
# "Baker - BTP sẵn sàng - TV". Đổi lại được nếu Khải muốn khác.
TEN_KHO = {
	NGUYEN_LIEU: "%s - Nguyên liệu",
	BTP_SO_CAP: "%s - BTP sơ cấp",
	BTP_SAN_SANG: "%s - BTP sẵn sàng",
	THANH_PHAM: "%s - Thành phẩm",
}

# Kho nguyên liệu gốc, nơi hàng mua về nằm trước khi chuyển sang bếp.
KHO_GOC = "Kho tổng 307 - TV"

# Tiền tố mã hàng nào thuộc chặng nào. Bảng tiền tố đã được anh Việt đóng
# băng trong phiếu duyệt quy ước dữ liệu chủ ngày 05/08/2026.
TIEN_TO_NGUYEN_LIEU = ("NVLT", "BPKG", "CCDC", "VVPP")
TIEN_TO_BTP = ("BTPB", "BTPN", "NBTP")
TIEN_TO_THANH_PHAM = ("BAWC", "BANU", "BAEN", "BACF", "BAWS", "BASS")

QUYEN = ("System Manager", "Manufacturing Manager", "Giám đốc", "AP Giám đốc")

# Chu trong ten mon de khai thang chang. Anh Viet chot 25/08/2026:
# "Cap 1 = kho so cap, Cap 2 = kho san sang".
CHU_CAP = ((BTP_SO_CAP, "cấp 1"), (BTP_SAN_SANG, "cấp 2"))

# Ba lựa chọn hiện trong ô "Chặng bán thành phẩm" trên hồ sơ món, theo đúng
# lời Khải 06/09/2026 (#206): thành phần là lớp lẻ đổ vào từ khi import
# (lớp bông lan, nhân bơ, kem dâu), ruột bánh là cấp 1, khuôn bánh là cấp 2.
# Ghi bằng CHỮ, không ghi mã máy: trước 06/09 ô này hiện "btp_so_cap" và
# "btp_san_sang" nên không ai dám chọn, 0 trên 260 mã bán thành phẩm được
# khai. Ô cũ đã khai bằng mã thì `ma_chang_khai_tay` vẫn đọc được.
NHAN_BTP_THANH_PHAN = "BTP thành phần"
NHAN_KHAI_TAY = (NHAN_BTP_THANH_PHAN, TEN_CHANG[BTP_SO_CAP], TEN_CHANG[BTP_SAN_SANG])

# Mã máy bản cũ trong ô -> chữ bản mới. Ô là Select: Frappe từ chối lưu hồ sơ
# món nếu giá trị không nằm trong danh sách lựa chọn, nên mã cũ còn sót lại
# sau khi đổi danh sách là hồ sơ đó không lưu được nữa. Đo trên site
# 06/09/2026: 0 mã đang mang mã cũ, bảng này để chắc, không để sửa dữ liệu.
MA_CU_SANG_CHU = {
	BTP_SO_CAP: TEN_CHANG[BTP_SO_CAP],
	BTP_SAN_SANG: TEN_CHANG[BTP_SAN_SANG],
}

# Danh sách lựa chọn của ô: ba chữ mới ĐỨNG TRƯỚC, hai mã máy cũ giữ ở cuối.
# Giữ mã cũ vì hồ sơ món nào đang mang mã cũ vẫn phải lưu được mà không ai
# phải sửa dữ liệu của nó (điều 11). Số khảo sát 0 không thay được yêu cầu
# tương thích: một hồ sơ lưu lại từ bản sao cũ, hay import về, là lại có.
# Frappe Select không tách nhãn và giá trị, nên đây là cách duy nhất không
# đụng dữ liệu. Codex chốt trên #215 ngày 06/09/2026.
LUA_CHON_O_CHANG = tuple(NHAN_KHAI_TAY) + tuple(MA_CU_SANG_CHU)

TRUONG_MOI = {"Item": [
	{
		"fieldname": "custom_chang_btp", "label": "Chặng bán thành phẩm",
		"fieldtype": "Select",
		"options": "\n" + "\n".join(LUA_CHON_O_CHANG),
		"insert_after": "item_group",
		"description": "Bán thành phẩm này đứng ở chặng nào. "
			"BTP thành phần: lớp lẻ như lớp bông lan, nhân bơ, kem dâu, thường "
			"không theo tồn kho, làm xong ghép ngay. "
			"BTP sơ cấp (cấp 1): ruột bánh, ghép các lớp thành phần lại. "
			"BTP sẵn sàng (cấp 2): khuôn bánh đã bọc lớp mousse, chờ trang trí. "
			"Khai ở đây thì máy nghe theo khi chọn kho cho lệnh sản xuất, "
			"không suy từ công thức nữa. Để trống thì máy vẫn suy như cũ.",
	},
], "Warehouse": [
	{
		"fieldname": "custom_nguoi_phu_trach", "label": "Người phụ trách kho",
		"fieldtype": "Link", "options": "User", "insert_after": "warehouse_name",
		"description": "Người giữ kho này. Dùng để biết hỏi ai khi tồn lệch.",
	},
	{
		"fieldname": "custom_chang", "label": "Chặng sản xuất",
		"fieldtype": "Select",
		"options": "\nnguyen_lieu\nbtp_so_cap\nbtp_san_sang\nthanh_pham",
		"insert_after": "custom_nguoi_phu_trach",
		"description": "Kho này đứng ở chặng nào trong bốn chặng của bếp. "
			"Để trống nghĩa là kho ngoài dây chuyền sản xuất.",
	},
	{
		"fieldname": "custom_kho_nguon", "label": "Kho nguồn chính",
		"fieldtype": "Link", "options": "Warehouse",
		"insert_after": "custom_chang", "ignore_user_permissions": 1,
		"description": "Khi làm món ở kho này, máy lấy nguyên liệu từ kho này trước.",
	},
	{
		"fieldname": "custom_kho_nguon_phu", "label": "Kho nguồn phụ",
		"fieldtype": "Link", "options": "Warehouse",
		"insert_after": "custom_kho_nguon", "ignore_user_permissions": 1,
		"description": "Thiếu ở kho nguồn chính thì tìm tiếp ở đây.",
	},
]}


# ---------------------------------------------------------------- phép thuần


def chang_theo_tien_to(ma):
	"""Chặng đoán từ tiền tố mã hàng. Bán thành phẩm trả về None vì còn phải
	nhìn công thức mới biết sơ cấp hay sẵn sàng."""
	ma = (ma or "").strip().upper()
	if not ma:
		return None
	for t in TIEN_TO_NGUYEN_LIEU:
		if ma.startswith(t):
			return NGUYEN_LIEU
	for t in TIEN_TO_THANH_PHAM:
		if ma.startswith(t):
			return THANH_PHAM
	for t in TIEN_TO_BTP:
		if ma.startswith(t):
			return None
	return None


def chang_theo_ten(ten):
	"""Chặng đọc thẳng từ tên món, khi tên có ghi rõ cấp.

	64 mã bánh ổ mang sẵn chữ "Cấp 1" hoặc "Cấp 2" trong tên. Anh Việt chốt
	25/08/2026: cấp 1 vào kho sơ cấp, cấp 2 vào kho sẵn sàng. Tên nói rõ thì
	không việc gì phải suy từ công thức.
	"""
	t = (ten or "").strip().lower()
	if not t:
		return None
	for chang, chu in CHU_CAP:
		if chu in t:
			return chang
	return None


def ma_chang_khai_tay(khai_tay):
	"""Mã chặng từ ô "Chặng bán thành phẩm" trên hồ sơ món. THUẦN.

	Nhận cả ba dạng: mã máy bản cũ ("btp_so_cap"), chữ hiện trên ô bản mới
	("BTP sơ cấp"), và "BTP thành phần". Thành phần xếp về SƠ CẤP cho việc
	chọn kho, đúng như Khải gom 28/08/2026 (xem đầu vagabond/ton_chang.py);
	ô trên hồ sơ món vẫn giữ nguyên chữ "BTP thành phần" để sau này luật in
	tem hay luật lô đọc được, không mất thông tin. Chữ lạ trả về None, không
	đoán bừa: đoán sai là lệnh sản xuất trừ nhầm kho.
	"""
	t = " ".join((khai_tay or "").split()).strip().lower()
	if not t:
		return None
	if t in (BTP_SO_CAP, BTP_SAN_SANG):
		return t
	if t == NHAN_BTP_THANH_PHAN.lower():
		return BTP_SO_CAP
	for ma in (BTP_SO_CAP, BTP_SAN_SANG):
		if t == TEN_CHANG[ma].lower():
			return ma
	return None


def chang_cua_mon(ma, co_btp_con, khai_tay=None, ten=None):
	"""Chặng của một món. Bốn nấc, nấc trên thắng nấc dưới.

	1. `khai_tay` - ô "Chặng bán thành phẩm" người khai trên hồ sơ món.
	   Người biết món đó đi kho nào rõ hơn máy, nên khai rồi thì máy im.
	2. Tiền tố mã - nguyên vật liệu và thành phẩm thì tiền tố đã nói hết.
	3. Chữ cấp trong `ten` - 64 mã bánh ổ mang sẵn "Cấp 1" hoặc "Cấp 2".
	   Anh Việt chốt 25/08/2026: cấp 1 vào kho sơ cấp, cấp 2 vào kho sẵn
	   sàng. Tên đã nói rõ thì không việc gì phải suy.
	4. Cấu trúc công thức - `co_btp_con` là True khi công thức có ít nhất
	   một dòng là bán thành phẩm. Món chỉ ghép từ nguyên liệu thô là sơ
	   cấp, món ăn thêm bán thành phẩm khác là đã ở chặng sẵn sàng.

	Đặt nấc 3 TRÊN nấc 4 là có chủ ý. Suy từ công thức đọc được cấu trúc
	nhưng không đọc được ý người đặt tên, mà tên là thứ bếp nhìn vào.
	"""
	kt = ma_chang_khai_tay(khai_tay)
	if kt:
		return kt
	c = chang_theo_tien_to(ma)
	if c:
		return c
	ma = (ma or "").strip().upper()
	for t in TIEN_TO_BTP:
		if ma.startswith(t):
			return chang_theo_ten(ten) or (
				BTP_SAN_SANG if co_btp_con else BTP_SO_CAP)
	return None


# v648 (anh Việt chốt 11/11/2026, phương án C): bếp chỉ bấm Hoàn tất món chính.
# Ruột bánh cấp 1, bánh khuôn cấp 2 còn thiếu tồn thì máy tự tạo và hoàn tất
# lệnh của chúng theo công thức ngay trước món chính, như bán thành phẩm làm tươi.
# Cấu trúc công thức và tồn từng cấp giữ nguyên (quyết định 28/08: cấp 1, cấp 2
# giữ tồn); món làm sẵn từ trước thì dùng tồn, máy chỉ làm phần còn thiếu.
CHANG_TU_LAM = (BTP_SO_CAP, BTP_SAN_SANG)


def la_btp_thanh_phan(khai_tay):
	"""Ô "Chặng bán thành phẩm" khai đúng "BTP thành phần" không. THUẦN."""
	return " ".join((khai_tay or "").split()).strip().lower() == NHAN_BTP_THANH_PHAN.lower()


def duoc_tu_lam(theo_ton, lam_tuoi, chang, co_cong_thuc):
	"""Máy được tự làm phần thiếu của món này khi hoàn tất món cha không. THUẦN.

	Chỉ món giữ tồn và có công thức (lệnh con của ERPNext phải là mã giữ tồn;
	mặt hàng ảo đã tự nổ trong lệnh cha). Làm tươi như trước; cấp 1, cấp 2 từ v648."""
	if not cint(theo_ton) or not co_cong_thuc:
		return False
	return bool(cint(lam_tuoi)) or chang in CHANG_TU_LAM


@frappe.whitelist()
def mon_tu_lam(ma=None):
	"""Các mã trong `ma` (danh sách JSON) mà máy tự làm phần thiếu khi hoàn tất
	món cha. Chỉ đọc. Một nguồn cho app (05-san-xuat.js freshOf)."""
	import json
	ds = json.loads(ma) if isinstance(ma, str) else (ma or [])
	ds = [str(x) for x in ds if x][:300]
	if not ds:
		return []
	ra = []
	# Hai ô tự thêm của hồ sơ món: site nào chưa có ô thì không hỏi cột đó
	# (bench CI thiếu custom_lam_tuoi, Codex #551 lượt bench 37c4961).
	meta = frappe.get_meta("Item")
	cot = ["name", "item_name", "is_stock_item"] + [o for o in ("custom_lam_tuoi", "custom_chang_btp") if meta.has_field(o)]
	co_bom = set(frappe.get_all("BOM", filters={"item": ["in", ds], "is_active": 1, "docstatus": 1}, pluck="item"))
	for it in frappe.get_all("Item", filters={"name": ["in", ds]}, fields=cot, limit_page_length=0):
		if not cint(it.is_stock_item) or it.name not in co_bom:
			continue
		khai = it.get("custom_chang_btp")
		chang = chang_cua_mon(it.name, _co_btp_con(it.name), khai, it.item_name)
		if la_btp_thanh_phan(khai):
			# Ô khai "BTP thành phần" xếp về kho sơ cấp (ma_chang_khai_tay) nhưng
			# KHÔNG phải ruột bánh cấp 1: phương án C chỉ tự làm cấp 1, cấp 2;
			# thành phần chỉ tự làm khi bật Làm tươi như trước v648.
			chang = None
		if duoc_tu_lam(it.is_stock_item, it.get("custom_lam_tuoi"), chang, True):
			ra.append(it.name)
	return ra


def ten_kho_cua(bep, chang, hau_to=" - TV"):
	"""Tên kho lá của một bếp ở một chặng."""
	b = BEP.get((bep or "").lower())
	if not b or chang not in TEN_KHO:
		return None
	return (TEN_KHO[chang] % b["ten"]) + hau_to


def bep_cua_kho(ten_kho):
	"""Đọc ngược tên kho ra tên bếp."""
	t = (ten_kho or "").strip().lower()
	for ma_bep, b in BEP.items():
		if t.startswith(b["ten"].lower() + " -"):
			return ma_bep
	return None


def chon_kho_nguon(chang_mon_lam, chang_nguyen_lieu, bep, ton_theo_kho=None):
	"""Kho nào cấp nguyên liệu này cho lệnh đang làm.

	`chang_mon_lam` là chặng của món đầu ra, `chang_nguyen_lieu` là chặng của
	dòng nguyên liệu. Trả về tên kho, hoặc None nếu luật không phủ tới (để
	nguyên kho mà người tạo lệnh đã chọn, không tự ý đổi).

	`ton_theo_kho` nếu có là bảng {tên kho: số tồn}: cùng một chặng mà kho
	đầu hết hàng thì thử kho tiếp theo trong luật. Không truyền thì lấy kho
	đầu tiên đúng luật.
	"""
	uu_tien = LUAT_NGUON.get(chang_mon_lam)
	if not uu_tien or not chang_nguyen_lieu:
		return None
	if chang_nguyen_lieu not in uu_tien:
		return None
	kho = ten_kho_cua(bep, chang_nguyen_lieu)
	if not kho:
		return None
	if ton_theo_kho is not None and not ton_theo_kho.get(kho):
		for c in uu_tien:
			k2 = ten_kho_cua(bep, c)
			if k2 and ton_theo_kho.get(k2):
				return k2
	return kho


def kho_cua_lenh(chang_mon, bep, hau_to=" - TV"):
	"""Ba kho của một lệnh sản xuất. THUẦN.

	Trả (kho nguyên liệu, kho dở dang, kho đích). Thiếu dữ kiện thì trả ba
	giá trị None để người gọi giữ nguyên thứ người tạo lệnh đã chọn.

	Khải chốt 28/08/2026: kho dở dang đi CHUNG với kho nguyên liệu. Bếp
	không có khu vực dở dang riêng, bột trộn xong nằm ngay tại bàn cạnh
	kho nguyên liệu chứ không chuyển đi đâu. Tách ra một kho dở dang riêng
	chỉ đẻ thêm hai bút toán chuyển kho cho mỗi mẻ, không ai đọc.
	"""
	if not chang_mon or chang_mon not in LUAT_KHO_DICH:
		return (None, None, None)
	nguon = ten_kho_cua(bep, NGUYEN_LIEU, hau_to)
	dich = ten_kho_cua(bep, LUAT_KHO_DICH[chang_mon], hau_to)
	if not nguon or not dich:
		return (None, None, None)
	return (nguon, nguon, dich)


def hau_to_cua_kho(ten_kho, mac_dinh=" - TV"):
	"""Hậu tố công ty của một tên kho bếp (" - TV" trên site thật, " - VK" trên
	bench CI). THUẦN.

	Codex #349 (2ef823d) + bench CI đỏ 19/09/2026: kho đích ghép cứng " - TV"
	nên trên site có hậu tố khác thì kho đích "không tồn tại", hook bỏ qua
	lặng và phiếu đi tiếp với kho sai. Kho bếp đặt tên "<Bếp> - <Chặng> - <Cty>"
	nên đọc hậu tố ngay từ kho đang chọn, không đoán.
	"""
	t = (ten_kho or "").strip()
	if bep_cua_kho(t) is None or t.count(" - ") < 2:
		return mac_dinh
	duoi = t.rsplit(" - ", 1)[1].strip()
	return (" - " + duoi) if duoi else mac_dinh


def kho_dich_bat_buoc(chang_mon, bep, kho_hien, hau_to=None):
	"""Kho đích ĐÚNG cho món này nếu kho đang chọn là kho bếp sai chặng. THUẦN.

	Khải 18/09/2026 (ảnh màn Tồn kho theo chặng): bánh thành phẩm nằm ở kho
	Nguyên liệu Pastry, "sai kho". Truy vết: lệnh LSX-180926-000201 có
	fg_warehouse = Pastry - Nguyên liệu, do ô "Nhập thành phẩm vào kho" trên
	app cho chọn bất kỳ kho bếp nào và nhớ lựa chọn đó cho các lệnh sau.

	Luật: kho đích của một lệnh do CHẶNG của món quyết (LUAT_KHO_DICH), không
	do ô chọn. Nếu kho đang chọn là một kho bếp (đọc ra được bếp) mà khác kho
	đích đúng thì trả về kho đích đúng để người gọi thay. Kho không phải kho
	bếp (Kho tổng 307, kho điểm bán...) thì trả None, không đụng: đó là lựa
	chọn có chủ ý của quản lý, luật này chỉ chặn nhầm giữa các kho bếp.
	Không biết chặng hay bếp cũng trả None.

	Nguyên liệu (NVLT, BPKG...) cũng có kho đúng là kho Nguyên liệu: nhập tay
	nguyên liệu vào kho Thành phẩm là sai kho y như chiều ngược lại (Codex
	#349). LUAT_KHO_DICH chỉ nói về đầu ra của lệnh sản xuất nên không có
	dòng nguyên liệu; ở đây bổ sung tại chỗ, không đổi luật lệnh.

	`hau_to` để None thì đọc từ chính `kho_hien` (xem hau_to_cua_kho).
	"""
	luat = dict(LUAT_KHO_DICH)
	luat[NGUYEN_LIEU] = NGUYEN_LIEU
	if not chang_mon or chang_mon not in luat or not bep:
		return None
	if hau_to is None:
		hau_to = hau_to_cua_kho(kho_hien)
	dich = ten_kho_cua(bep, luat[chang_mon], hau_to)
	if not dich:
		return None
	kh = (kho_hien or "").strip()
	if not kh or kh == dich:
		return None
	if bep_cua_kho(kh) is None:
		return None
	return dich


def khai_cay_kho():
	"""Bản khai đầy đủ tám kho lá, dùng chung cho việc dựng và việc kiểm."""
	ra = []
	for ma_bep, b in BEP.items():
		for chang in CAC_CHANG:
			nguon = LUAT_NGUON.get(chang) or []
			ra.append({
				"bep": ma_bep,
				"chang": chang,
				"ten": ten_kho_cua(ma_bep, chang),
				"cha": b["kho_nhom"],
				"kho_nguon": (ten_kho_cua(ma_bep, nguon[0]) if nguon else KHO_GOC),
				"kho_nguon_phu": (ten_kho_cua(ma_bep, nguon[1]) if len(nguon) > 1 else None),
			})
	return ra


# ------------------------------------------------------- phần chạm hệ thống


def _chan():
	if not set(frappe.get_roles()) & set(QUYEN):
		frappe.throw("Chỉ quản lý sản xuất hoặc giám đốc mới sắp lại cây kho được.")


def _cong_ty():
	return frappe.defaults.get_user_default("Company") or frappe.db.get_value(
		"Company", {"name": ["!=", ""]}, "name")


def _co_btp_con(ma):
	"""Công thức đang chạy của món này có dòng nào là bán thành phẩm không."""
	bom = frappe.db.get_value("BOM", {
		"item": ma, "is_active": 1, "is_default": 1, "docstatus": 1}, "name")
	if not bom:
		bom = frappe.db.get_value("BOM", {"item": ma, "docstatus": 1}, "name")
	if not bom:
		return False
	for con in frappe.get_all("BOM Item", filters={"parent": bom}, pluck="item_code"):
		if chang_theo_tien_to(con) is None and (con or "").strip().upper().startswith(
				TIEN_TO_BTP):
			return True
	return False


def _ho_so_mon(ma):
	"""Ô khai tay và tên món, đọc một lần. Món lạ thì trả hai chuỗi rỗng."""
	try:
		r = frappe.db.get_value("Item", ma,
			["custom_chang_btp", "item_name"], as_dict=True) or {}
		return (r.get("custom_chang_btp") or ""), (r.get("item_name") or "")
	except Exception:
		return "", ""


def bep_tu_chuoi(b):
	"""Đổi chữ người gõ thành mã bếp. THUẦN.

	Nhận cả mã ("pastry") lẫn tên hiển thị ("Bếp Pastry"), không phân biệt
	hoa thường. Không khớp thì trả None.
	"""
	if not b:
		return None
	b = str(b).strip().lower()
	if b in BEP:
		return b
	for ma_bep, x in BEP.items():
		if x["ten"].lower() in b:
			return ma_bep
	return None


def bep_theo_nhom(nhom, bep_cua, cha_cua, gioi_han=8):
	"""Bếp của một nhóm hàng, leo ngược lên nhóm cha. THUẦN.

	`bep_cua` là {tên nhóm: chữ khai ở ô Bếp phụ trách}, `cha_cua` là
	{tên nhóm: tên nhóm cha}. Cùng một luật với `bepOfItem` bên app
	(01-khung-app.js), kể cả chuyện leo tối đa 8 tầng để cây nhóm bị nối
	vòng cũng không treo.
	"""
	# v1009: nhóm GẦN NHẤT đã khai thì nghe theo, kể cả Quầy D1 hay Bếp Lab (không có
	# kho bếp, trả None), không leo tiếp lên nhóm cha Baker. Đúng như S.gbep bên app.
	return bep_tu_chuoi(chu_bep_theo_nhom(nhom, bep_cua, cha_cua, gioi_han))


def chu_bep_theo_nhom(nhom, bep_cua, cha_cua, gioi_han=8):
	"""Chữ ở ô Bếp phụ trách của nhóm hàng gần nhất có khai, leo ngược lên nhóm cha. THUẦN."""
	n, di = nhom, 0
	while n and di < gioi_han:
		o = ((bep_cua or {}).get(n) or "").strip()
		if o:
			return o
		n = (cha_cua or {}).get(n)
		di += 1
	return ""


def _cay_nhom_hang():
	"""Bản đồ nhóm hàng: ô Bếp phụ trách và nhóm cha của từng nhóm."""
	bep_cua, cha_cua = {}, {}
	try:
		for g in frappe.get_all(
			"Item Group",
			fields=["name", "parent_item_group", "custom_bep_phu_trach"],
			limit_page_length=0,
		):
			if g.get("custom_bep_phu_trach"):
				bep_cua[g["name"]] = g["custom_bep_phu_trach"]
			if g.get("parent_item_group"):
				cha_cua[g["name"]] = g["parent_item_group"]
	except Exception:
		return {}, {}
	return bep_cua, cha_cua


def _bep_cua_mon(ma):
	"""Bếp phụ trách món: đọc ô trên MÓN trước, chưa khai thì suy từ NHÓM HÀNG.

	04/09/2026: trước đây hàm này chỉ đọc ô trên món, món nào chưa khai là
	trả None và phiếu rơi về kho mặc định của ERPNext, tức Kho tổng 307,
	chứ không về kho bếp. App thì lâu nay vẫn suy theo nhóm hàng
	(`bepOfItem`), nên hai bên nói hai kiểu về cùng một món. Nay máy chủ
	theo đúng luật của app.
	"""
	o_mon = frappe.db.get_value("Item", ma, "custom_bep_phu_trach")
	if (o_mon or "").strip():
		# v1009: ô trên món đã khai thì nghe theo, kể cả khi đó là chỗ KHÔNG có kho bếp
		# (Quầy D1, Bếp Lab): trả None, không leo lên nhóm hàng. Đúng nhãn "ưu tiên hơn
		# nhóm" và đúng bepOfItem bên app (it.bep || nhóm).
		return bep_tu_chuoi(o_mon)
	nhom = frappe.db.get_value("Item", ma, "item_group")
	if not nhom:
		return None
	bep_cua, cha_cua = _cay_nhom_hang()
	return bep_theo_nhom(nhom, bep_cua, cha_cua)


@frappe.whitelist()
def dung_cay_kho(chay_that=0, cong_ty=None):
	"""Dựng tám kho lá của hai bếp, khai người phụ trách và luật kho nguồn.

	Gọi trống là chạy thử, chỉ trả kế hoạch. Chạy lại lần hai không đổi gì
	thêm. KHÔNG đụng vào kho đã có ngoài việc điền các ô mới.
	"""
	_chan()
	chay_that = cint(chay_that)
	cong_ty = cong_ty or _cong_ty()
	ke = {"chay_that": chay_that, "cong_ty": cong_ty, "se_mo": [], "se_khai": [],
		"da_dung": [], "canh_bao": []}

	w307 = frappe.db.get_value("Warehouse", KHO_GOC, ["name", "is_group"], as_dict=True)
	if not w307:
		ke["canh_bao"].append("Không thấy %s. Dừng, không đoán bừa." % KHO_GOC)
		return ke

	for k in khai_cay_kho():
		if not frappe.db.exists("Warehouse", k["cha"]):
			ke["canh_bao"].append("Chưa có kho nhóm %s, bỏ qua nhánh này." % k["cha"])
			continue
		co = frappe.db.exists("Warehouse", k["ten"])
		if not co:
			ke["se_mo"].append(k["ten"])
		else:
			ke["da_dung"].append(k["ten"])
		ke["se_khai"].append({
			"kho": k["ten"], "chang": TEN_CHANG[k["chang"]],
			"nguon": k["kho_nguon"], "nguon_phu": k["kho_nguon_phu"],
		})

	if not chay_that:
		ke["ghi_chu"] = (
			"Chạy thử. Sẽ mở %d kho mới, khai lại chặng và kho nguồn cho %d kho. "
			"%s giữ nguyên là kho lá nguyên liệu gốc, không đổi thành kho nhóm "
			"vì đã có giao dịch. Muốn ghi thật thì truyền chay_that=1."
			% (len(ke["se_mo"]), len(ke["se_khai"]), KHO_GOC))
		return ke

	for k in khai_cay_kho():
		if not frappe.db.exists("Warehouse", k["cha"]):
			continue
		if not frappe.db.exists("Warehouse", k["ten"]):
			doc = frappe.new_doc("Warehouse")
			doc.warehouse_name = k["ten"].rsplit(" - ", 1)[0]
			doc.company = cong_ty
			doc.parent_warehouse = k["cha"]
			doc.is_group = 0
			doc.insert(ignore_permissions=True)
	# Khai các ô mới SAU khi đã mở đủ kho: ô kho nguồn là Link, trỏ vào một
	# kho chưa tồn tại thì Frappe chặn ngay lúc lưu.
	for k in khai_cay_kho():
		if not frappe.db.exists("Warehouse", k["ten"]):
			continue
		gia = {"custom_chang": k["chang"]}
		if frappe.db.exists("Warehouse", k["kho_nguon"] or ""):
			gia["custom_kho_nguon"] = k["kho_nguon"]
		if k["kho_nguon_phu"] and frappe.db.exists("Warehouse", k["kho_nguon_phu"]):
			gia["custom_kho_nguon_phu"] = k["kho_nguon_phu"]
		frappe.db.set_value("Warehouse", k["ten"], gia, update_modified=False)
		frappe.clear_document_cache("Warehouse", k["ten"])
	frappe.db.commit()
	ke["ghi_chu"] = (
		"Xong. Đã mở %d kho mới và khai luật kho nguồn cho %d kho. Người phụ "
		"trách khai riêng bằng cửa gan_nguoi_phu_trach."
		% (len(ke["se_mo"]), len(ke["se_khai"])))
	return ke


@frappe.whitelist()
def gan_nguoi_phu_trach(bang=None, chay_that=0):
	"""Gắn người giữ kho. `bang` là danh sách {kho, email}.

	Tách khỏi dung_cay_kho vì người thì đổi, còn cây kho thì không.
	"""
	_chan()
	chay_that = cint(chay_that)
	if isinstance(bang, str):
		import json as _json
		bang = _json.loads(bang)
	bang = bang or []
	ke = {"chay_that": chay_that, "se_gan": [], "khong_thay": []}
	for d in bang:
		kho, email = (d.get("kho") or "").strip(), (d.get("email") or "").strip()
		if not frappe.db.exists("Warehouse", kho):
			ke["khong_thay"].append("kho " + kho)
			continue
		if email and not frappe.db.exists("User", email):
			ke["khong_thay"].append("người " + email)
			continue
		ke["se_gan"].append({"kho": kho, "email": email})
		if chay_that:
			frappe.db.set_value("Warehouse", kho, "custom_nguoi_phu_trach",
				email or None, update_modified=False)
			frappe.clear_document_cache("Warehouse", kho)
	if chay_that:
		frappe.db.commit()
	return ke


@frappe.whitelist()
def gan_chang_theo_ten(chay_that=0, gioi_han=1000):
	"""Cửa cho người gọi. Xem `_gan_chang_theo_ten`."""
	_chan()
	return _gan_chang_theo_ten(chay_that, gioi_han)


def _gan_chang_theo_ten(chay_that=0, gioi_han=1000):
	"""Khai chặng cho các món có ghi rõ cấp ngay trong tên.

	Anh Việt chốt 25/08/2026: cấp 1 vào kho sơ cấp, cấp 2 vào kho sẵn sàng.
	64 mã bánh ổ đã mang sẵn chữ đó trong tên nên khai được ngay, không phải
	chờ Khải duyệt. Các món không có chữ cấp trong tên thì tệp này KHÔNG
	đụng tới: chờ bảng duyệt của Khải.

	Gọi trống là chạy thử, chỉ trả kế hoạch. Lặp lại được. Món đã khai tay
	rồi thì giữ nguyên, không ghi đè lên quyết định của người.
	"""
	chay_that = cint(chay_that)
	gioi_han = cint(gioi_han) or 1000
	ds = frappe.get_all("Item", filters={"disabled": 0}, or_filters=[
		["item_code", "like", t + "%"] for t in TIEN_TO_BTP
	], fields=["name", "item_name", "custom_chang_btp"], limit=gioi_han,
		order_by="name asc")
	ra = {"chay_that": chay_that, "se_khai": [], "da_khai": [],
		"khong_co_chu_cap": 0}
	for it in ds:
		c = chang_theo_ten(it.item_name)
		if not c:
			ra["khong_co_chu_cap"] += 1
			continue
		cu = (it.get("custom_chang_btp") or "").strip()
		if cu:
			ra["da_khai"].append({"ma": it.name, "chang": cu})
			continue
		ra["se_khai"].append({"ma": it.name, "ten": it.item_name,
			"chang": TEN_CHANG[c]})
		if chay_that:
			# Ghi CHỮ đúng như lựa chọn trong ô, không ghi mã máy: ô là Select,
			# ghi mã vào thì hồ sơ món hiện một giá trị không có trong danh sách.
			frappe.db.set_value("Item", it.name, "custom_chang_btp", TEN_CHANG[c],
				update_modified=False)
			frappe.clear_document_cache("Item", it.name)
	if chay_that:
		frappe.db.commit()
	ra["ghi_chu"] = (
		"%s. Khai %d món theo chữ cấp trong tên, %d món đã khai từ trước, "
		"%d món không có chữ cấp nên để nguyên chờ bảng duyệt của kế toán giá thành."
		% ("Đã ghi" if chay_that else "Chạy thử, chưa ghi gì",
			len(ra["se_khai"]), len(ra["da_khai"]), ra["khong_co_chu_cap"]))
	return ra


@frappe.whitelist()
def soat_ma_chang_cu():
	"""ĐẾM những hồ sơ món còn mang mã máy cũ trong ô "Chặng bán thành phẩm".

	CHỈ ĐỌC. Không sửa hồ sơ nào.

	Vòng trước có một hàm `doi_ma_cu_sang_chu()` chạy tự động sau migrate,
	ghi thẳng vào ô này của mọi Item còn mang mã cũ. Đã gỡ. Lý do:

	1. Anh Việt chốt 13/08/2026, và AGENTS.md điều 11 chép lại: không tự sửa
	   dữ liệu cũ, phát hiện sai sót thì LIỆT KÊ cho anh Việt.
	2. Đo được 0 hồ sơ tại một thời điểm không bảo đảm 0 hồ sơ lúc deploy.
	   Người ta có thể khai tay thêm giữa hai mốc đó.
	3. Không cần sửa dữ liệu thì phần app vẫn chạy đúng: `ma_chang_khai_tay`
	   nhận CẢ mã máy cũ lẫn chữ mới và trả về cùng một chặng, nên lệnh sản
	   xuất chọn kho không hề lệch vì mã cũ.

	Còn lại đúng một rủi ro, và là rủi ro của người chứ không phải của máy:
	ô này là Select, hồ sơ nào còn mang mã cũ mà có người mở ra sửa rồi lưu
	bên Desk thì giá trị cũ có thể bị bỏ trắng. Hàm này để anh Việt biết
	CÓ BAO NHIÊU hồ sơ như vậy rồi tự quyết, chứ máy không tự đổi.
	"""
	_chan()
	ra = {"tong": 0, "theo_ma": {}}
	for cu in MA_CU_SANG_CHU:
		ds = frappe.get_all("Item", filters={"custom_chang_btp": cu}, pluck="name")
		ra["theo_ma"][cu] = ds
		ra["tong"] += len(ds)
	ra["ghi_chu"] = (
		"%d hồ sơ món còn mang mã máy cũ trong ô Chặng bán thành phẩm. "
		"Máy KHÔNG tự đổi. App vẫn đọc đúng chặng của các mã cũ này; chỉ khi "
		"có người mở hồ sơ ra sửa và lưu bên Desk thì giá trị cũ mới có thể "
		"bị bỏ trắng. Muốn dọn thì báo giám đốc quyết, đừng để hệ thống tự ghi."
		% ra["tong"])
	return ra


@frappe.whitelist()
def soat_chang(gioi_han=400):
	"""Xếp mọi bán thành phẩm vào chặng sơ cấp hay sẵn sàng, KHÔNG ghi gì.

	Bảng này để bếp trưởng đọc và chốt. Máy suy từ cấu trúc công thức chứ
	không đoán: món chỉ ghép từ nguyên liệu thô là sơ cấp, món có ăn thêm bán
	thành phẩm khác là sẵn sàng. Món chưa có công thức thì máy nói thẳng là
	chưa biết, không xếp bừa.
	"""
	_chan()
	gioi_han = cint(gioi_han) or 400
	# Loc theo CA BA tien to ban thanh pham. Bo loc cu la "BTP%" nen bo sot
	# sach nhom NBTP - dung 64 ma banh o co chu Cap 1 va Cap 2 trong ten.
	ds = frappe.get_all("Item", filters={"disabled": 0}, or_filters=[
		["item_code", "like", t + "%"] for t in TIEN_TO_BTP
	], fields=["name", "item_name", "custom_bep_phu_trach",
		"custom_chang_btp"], limit=gioi_han, order_by="name asc")
	ra = {"so_cap": [], "san_sang": [], "chua_co_cong_thuc": []}
	for it in ds:
		bom = frappe.db.get_value("BOM", {"item": it.name, "docstatus": 1}, "name")
		if not bom:
			ra["chua_co_cong_thuc"].append({"ma": it.name, "ten": it.item_name})
			continue
		c = chang_cua_mon(it.name, _co_btp_con(it.name),
			it.get("custom_chang_btp"), it.item_name)
		muc = "san_sang" if c == BTP_SAN_SANG else "so_cap"
		ra[muc].append({"ma": it.name, "ten": it.item_name,
			"bep": it.custom_bep_phu_trach or ""})
	ra["ghi_chu"] = (
		"Suy từ cấu trúc công thức, chưa ghi vào đâu cả. Bếp trưởng đọc rồi "
		"chốt, sai chỗ nào báo lại chỗ đó.")
	return ra


@frappe.whitelist()
def tat_kho_trung_gian(chay_that=0):
	"""Tắt bốn kho trung gian của hai bếp. Chạy thử là mặc định.

	Khải đề nghị 28/08/2026, anh Việt chốt. An toàn vì đo trên site cùng
	ngày: bốn kho này có 23 bản ghi tồn nhưng tồn đều 0, KHÔNG bút toán kho
	nào từng đi qua, không lệnh sản xuất còn hiệu lực nào trỏ vào, không hồ
	sơ món nào lấy chúng làm kho mặc định.

	Hàm TỰ KIỂM lại ba điều đó trước khi ghi chứ không tin vào lần đo hôm
	nay. Còn tồn hay còn bút toán là DỪNG: tắt một kho đang giữ hàng thật
	là làm hàng đó biến khỏi mọi màn hình mà sổ vẫn còn.

	Tắt chứ KHÔNG xoá. Xoá là mất đường tra lại, và sổ kho cũ trỏ vào một
	kho không còn tồn tại thì mọi màn đọc sổ đều vỡ. Tắt rồi thì kho biến
	khỏi mọi ô chọn nhưng vẫn tra lại được.
	"""
	_chan()
	chay_that = cint(chay_that)
	ke, can_dung = [], []
	for k in khai_cay_kho():
		if k["chang"] not in CHANG_TAT:
			continue
		ten = k["ten"]
		if not frappe.db.exists("Warehouse", ten):
			continue
		ton = sum(flt(b.actual_qty) for b in frappe.get_all(
			"Bin", filters={"warehouse": ten}, fields=["actual_qty"]))
		so_but_toan = frappe.db.count(
			"Stock Ledger Entry", {"warehouse": ten, "is_cancelled": 0})
		so_lenh = frappe.db.count(
			"Work Order", {"wip_warehouse": ten, "docstatus": ["<", 2]}) + frappe.db.count(
			"Work Order", {"fg_warehouse": ten, "docstatus": ["<", 2]}) + frappe.db.count(
			"Work Order", {"source_warehouse": ten, "docstatus": ["<", 2]})
		so_ho_so = frappe.db.count("Item Default", {"default_warehouse": ten})
		da_tat = cint(frappe.db.get_value("Warehouse", ten, "disabled"))
		vuong = []
		if abs(ton) > 0.0001:
			vuong.append("còn tồn %s" % ton)
		if so_but_toan:
			vuong.append("có %d bút toán kho" % so_but_toan)
		if so_lenh:
			vuong.append("có %d lệnh sản xuất đang trỏ vào" % so_lenh)
		if so_ho_so:
			vuong.append("có %d hồ sơ món lấy làm kho mặc định" % so_ho_so)
		dong = {"kho": ten, "da_tat": da_tat, "ton": ton,
			"but_toan": so_but_toan, "lenh": so_lenh, "ho_so": so_ho_so,
			"vuong": vuong}
		ke.append(dong)
		if vuong:
			can_dung.append(dong)
	if can_dung:
		return {"chay_that": chay_that, "da_tat": [], "ds": ke,
			"dung_vi": "Có kho còn vướng, không tắt kho nào cả.",
			"can_xem": can_dung}
	da = []
	if chay_that:
		for d in ke:
			if d["da_tat"]:
				continue
			frappe.db.set_value("Warehouse", d["kho"], "disabled", 1)
			da.append(d["kho"])
		frappe.db.commit()
	return {"chay_that": chay_that, "so_kho": len(ke),
		"da_tat": da, "se_tat": [d["kho"] for d in ke if not d["da_tat"]],
		"ds": ke}


def gan_kho_lenh(doc, method=None):
	"""Hook before_validate Work Order: điền sẵn ba ô kho theo món.

	Khải hỏi 28/08/2026: ba ô kho cứ phải chọn lại mỗi lần lập lệnh, gán
	chết theo mã món được không.

	Từ #206, kho nguồn khai trên món là mặc định cho lệnh mới. Chưa khai
	thì dùng quy tắc bếp/chặng hiện có. Kho được chọn riêng trên lệnh
	vẫn có ưu tiên cao nhất.

	CHỈ ĐIỀN Ô ĐANG TRỐNG. Người tạo lệnh đã chọn tay thì máy không đè -
	cùng một luật với hook giá và hook mã tham chiếu: máy không đè lên chữ
	người thật.
	"""
	from vagabond.san_xuat_desktop import dien_kho_mon

	# Kiểm kho khai trên món ở ngoài try: cấu hình sai phải báo để sửa.
	dien_kho_mon(doc)
	try:
		if not doc.get("production_item"):
			return
		bep = _bep_cua_mon(doc.production_item) or bep_cua_kho(
			doc.get("fg_warehouse") or "")
		if not bep:
			return
		kt, ten = _ho_so_mon(doc.production_item)
		chang = chang_cua_mon(doc.production_item,
			_co_btp_con(doc.production_item), kt, ten)
		nguon, dd, dich = kho_cua_lenh(chang, bep)
		for o, gia_tri in (("source_warehouse", nguon),
				("wip_warehouse", dd), ("fg_warehouse", dich)):
			if gia_tri and not (doc.get(o) or "").strip():
				if frappe.db.exists("Warehouse", gia_tri):
					doc.set(o, gia_tri)
	except Exception:
		frappe.log_error(frappe.get_traceback(),
			"vagabond: gan ba kho cho lenh san xuat")
	# v512: kho DICH la luat theo chang, khong phai lua chon. Chon nham kho
	# bep khac chang (thanh pham vao kho Nguyen lieu) thi may sua lai va noi
	# ro, ke ca khi nguoi tao lenh da chon tay. Xem kho_dich_bat_buoc.
	# Nam NGOAI try o tren (Codex #349): tra kho loi hay kho dung chua duoc
	# tao thi DUNG lenh, khong de lenh di tiep voi kho sai.
	if doc.docstatus == 0 and doc.get("production_item"):
		try:
			dung = _kho_dich_cua_ma(doc.production_item, doc.get("fg_warehouse"))
		except Exception:
			frappe.log_error(frappe.get_traceback(), "vagabond: kho dich theo chang cho lenh")
			frappe.throw(
				"Không xác định được kho đích theo chặng cho %s nên chưa lưu lệnh. "
				"Kiểm chặng và bếp phụ trách của món rồi lưu lại, hoặc báo kỹ thuật." % doc.production_item,
				title="Chưa rõ kho đích theo chặng")
		if dung:
			_phai_co_kho(dung, doc.production_item)
			cu = doc.get("fg_warehouse")
			doc.fg_warehouse = dung
			frappe.msgprint(
				"Kho nhập thành phẩm đã đổi từ %s sang %s: món %s phải về kho đó theo "
				"chặng, không chọn tay được." % (cu, dung, doc.production_item),
				title="Máy sửa kho đích theo chặng", indicator="orange")


def _phai_co_kho(ten, ma):
	"""Kho đích theo chặng phải tồn tại, không thì dừng phiếu (Codex #349, 2ef823d).

	Trước đây `if dung and frappe.db.exists(...)` sai một chữ: kho đúng chưa
	được dựng thì hook im lặng và phiếu đi tiếp vào kho sai, đúng cái lỗi
	hook này sinh ra để chặn. Bench CI 19/09 đã bắt được: kho ghép " - TV"
	không có trên site " - VK", hai ca đỏ.
	"""
	if not frappe.db.exists("Warehouse", ten):
		frappe.throw(
			"Kho đích theo chặng của %s là %s nhưng kho này chưa được tạo. Dựng kho "
			"(màn Kho sản xuất, Dựng cây kho) rồi lưu lại." % (ma, ten),
			title="Thiếu kho đích theo chặng")


def _kho_dich_cua_ma(ma, kho_hien):
	"""Kho đích đúng cho mã này nếu `kho_hien` là kho bếp sai CHẶNG, còn không thì None.

	Bếp lấy theo KHO ĐANG CHỌN, không theo bếp phụ trách trên món. Anh Việt
	chốt 20/09/2026: *"không cần chặn gì cả... cứ để hàng hoá thoải mái tự do
	lưu chuyển"*. Món của bếp Pastry nằm ở kho Baker là chuyện của hai bếp,
	máy không đổi bếp; máy chỉ sửa chặng trong cùng một bếp (thành phẩm vào
	kho Nguyên liệu). Một nguồn cho hook lệnh, hook phiếu, màn Tồn kho theo
	chặng và nút chuyển kho.
	"""
	bep = bep_cua_kho(kho_hien or "")
	if not bep:
		return None
	kt, ten = _ho_so_mon(ma)
	chang = chang_cua_mon(ma, _co_btp_con(ma), kt, ten)
	return kho_dich_bat_buoc(chang, bep, kho_hien)


# Ba loai phieu dua hang VAO mot kho bep bang tay. Nhap kho bep sai chang
# qua ba duong nay thi chi NHAC, khong chan, khong tu sua (anh Viet 20/09/2026:
# "cu de hang hoa thoai mai tu do luu chuyen"). Man Ton kho theo chang va
# Viec can lam se chi ra cho de chuyen ve.
MUC_DICH_CHUYEN_TAY = ("Material Transfer", "Material Receipt", "Material Transfer for Manufacture")


def nhac_nhap_sai_kho(doc, method=None):
	"""Hook validate Stock Entry: chuyển kho hay nhập tay đưa hàng vào kho bếp
	sai chặng thì NHẮC, không chặn (v512).

	Bản 19/09 chặn (ý 2). Anh Việt đổi 20/09: sợ chặn rồi phát sinh vấn đề,
	hàng hoá phải lưu chuyển tự do. Nên đây chỉ là lời nhắc, phiếu vẫn lưu
	và ghi sổ bình thường; hàng nằm sai chặng sẽ hiện ở màn Tồn kho theo
	chặng (chip Sai kho) và Việc cần làm để bếp chuyển về khi tiện.
	Manufacture vẫn do gan_kho_thanh_pham tự sửa chặng trong cùng bếp.
	"""
	if doc.docstatus != 0 or (doc.get("purpose") or "") not in MUC_DICH_CHUYEN_TAY:
		return
	nhac = []
	for d in doc.get("items") or []:
		if not d.get("t_warehouse") or not d.get("item_code"):
			continue
		try:
			dung = _kho_dich_cua_ma(d.item_code, d.t_warehouse)
		except Exception:
			# Chi la loi nhac: tra kho loi thi bo qua, khong lam hong phieu.
			frappe.log_error(frappe.get_traceback(), "vagabond: nhac nhap sai kho")
			continue
		if dung:
			nhac.append("%s vào %s (kho theo chặng là %s)" % (d.item_code, d.t_warehouse, dung))
	if nhac:
		frappe.msgprint(
			"Phiếu đưa hàng vào kho bếp khác chặng: " + "; ".join(nhac[:20])
			+ ". Vẫn ghi được; hàng sẽ hiện ở màn Tồn kho theo chặng để chuyển về khi tiện.",
			title="Hàng vào kho khác chặng", indicator="orange")


def canh_bao_kiem_ke_sai_kho(doc, method=None):
	"""Hook validate Stock Reconciliation: đếm thấy hàng ở kho bếp sai chặng thì
	CẢNH BÁO chứ không chặn (v512).

	Không chặn vì kiểm kê ghi lại thực tế: bánh nằm ở kệ nguyên liệu thật thì
	sổ phải ghi đúng chỗ đó, rồi chuyển về kho đúng bằng phiếu chuyển. Chặn
	ở đây là bắt người đếm nói dối sổ.
	"""
	if doc.docstatus != 0:
		return
	nhac = []
	for d in doc.get("items") or []:
		if not d.get("warehouse") or not d.get("item_code") or not flt(d.get("qty")):
			continue
		try:
			dung = _kho_dich_cua_ma(d.item_code, d.warehouse)
		except Exception:
			continue
		if dung:
			nhac.append("%s ở %s (kho đúng: %s)" % (d.item_code, d.warehouse, dung))
	if nhac:
		frappe.msgprint(
			"Kiểm kê thấy hàng nằm sai kho theo chặng: " + "; ".join(nhac[:20])
			+ ". Chốt kiểm kê xong hãy lập phiếu chuyển về đúng kho (màn Tồn kho theo chặng có nút sẵn).",
			title="Hàng nằm sai kho", indicator="orange")


def gan_kho_thanh_pham(doc, method=None):
	"""Hook before_validate Stock Entry: phiếu Manufacture nhập thành phẩm
	đúng kho theo chặng (v512).

	Lệnh sản xuất đã được sửa ở gan_kho_lenh, nhưng phiếu hoàn tất còn một
	đường nữa: app tạo Stock Entry Manufacture trực tiếp (không qua lệnh)
	với t_warehouse lấy từ ô chọn kho. Cùng một luật, cùng một hàm thuần.
	"""
	if doc.docstatus != 0 or (doc.get("purpose") or "") != "Manufacture":
		return
	doi = []
	for d in doc.get("items") or []:
		if not cint(d.get("is_finished_item")) or not d.get("item_code"):
			continue
		# Codex #349: KHONG nuot loi o day. Tra loi ma cho phieu di tiep voi
		# kho sai la tai dung cai loi hook nay sinh ra de chan. Loi thi dung
		# phieu, noi ro ma hang, de nguoi lap sua hoac bao ky thuat.
		try:
			dung = _kho_dich_cua_ma(d.item_code, d.get("t_warehouse"))
		except Exception:
			frappe.log_error(frappe.get_traceback(),
				"vagabond: gan kho thanh pham cho phieu san xuat")
			frappe.throw(
				"Không xác định được kho đích theo chặng cho %s nên chưa ghi phiếu. "
				"Kiểm chặng và bếp phụ trách của món rồi lưu lại, hoặc báo kỹ thuật." % d.item_code,
				title="Chưa rõ kho đích theo chặng")
		if dung:
			_phai_co_kho(dung, d.item_code)
			doi.append((d.item_code, d.t_warehouse, dung))
			d.t_warehouse = dung
			if (doc.get("to_warehouse") or "") == (doi[-1][1] or ""):
				doc.to_warehouse = dung
	if doi:
		frappe.msgprint(
			"Kho nhập thành phẩm đã đổi theo chặng: "
			+ "; ".join("%s: %s -> %s" % x for x in doi),
			title="Máy sửa kho đích theo chặng", indicator="orange")


def gan_kho_nguon(doc, method=None):
	"""Giữ kho dòng theo lựa chọn LSX, không suy lại bếp từ món (#206).

	ERPNext 16.28.0 WorkOrder.set_required_items ưu tiên source_warehouse
	của lệnh; set_warehouses chỉ điền dòng trống. Hook cũ chạy SAU lõi và
	đè Pastry thành Baker. Giữ cùng luật với lõi để cả Desk và API đúng.
	Dòng khác kho có chủ ý và lệnh cũ giữ nguyên, màn chi tiết cảnh báo.
	"""
	for d in doc.get("required_items") or []:
		if not d.get("source_warehouse"):
			d.source_warehouse = doc.get("source_warehouse")


# ---------------------------------------------------- hoàn tất lệnh, một cửa


def so_hoan_tat(q, can):
	"""Hai ô của hộp hoàn tất ra hai con số cho phiếu kho. THUẦN.

	`q` là số LÀM THEO LỆNH (trừ nguyên liệu), `can` là số CÂN THỰC TẾ
	(nhập kho). Trả về (fg_completed_qty, qty_dong_thanh_pham).

	Rà 03/09/2026: app đang đặt CẢ HAI ô của phiếu bằng số cân. ERPNext
	tính hao hụt bằng chênh `fg_completed_qty - qty dòng thành phẩm`
	(stock_entry.py, set_process_loss_qty) và chỉ đóng lệnh khi
	`produced_qty + process_loss_qty >= qty`. Đặt cả hai bằng số cân thì
	không có hao hụt nào được ghi, lệnh 1000 làm 1000 cân 900 sẽ còn treo
	100 "làm dở", hôm sau bếp bấm tiếp là trừ nguyên liệu lần hai.

	Luật: fg_completed_qty GIỮ số làm, chỉ dòng thành phẩm hạ xuống số cân.
	Cân DƯ thì nhập đủ số cân, fg_completed_qty cũng theo số cân (ERPNext
	không có hao hụt âm, và trần vượt lệnh 50% vẫn do ERPNext canh).
	"""
	q = flt(q)
	can = flt(can) if can not in (None, "") else q
	if can <= 0 or q <= 0:
		return q, q
	if can < q:
		return q, can
	return can, can


def _don_phieu_nhap_mo_coi(ten_lenh):
	"""Phiếu kho Manufacture còn NHÁP của lệnh này là rác của lần hoàn tất
	hỏng nửa chừng (insert xong, submit chết). ERPNext đếm cả phiếu nháp khi
	kiểm trùng (check_duplicate_entry_for_work_order, docstatus != 2), nên
	một phiếu nháp mồ côi là lệnh đó không bao giờ hoàn tất được nữa.

	Không xoá (QT-20, chan_xoa cũng chặn). Đánh dấu huỷ mềm bằng đúng đường
	của tiệm, rồi THÁO mối nối về lệnh để ERPNext thôi đếm.
	"""
	from vagabond import chung_tu

	if not ten_lenh:
		return []
	da = []
	for ten in frappe.get_all("Stock Entry", filters={
			"work_order": ten_lenh, "purpose": "Manufacture", "docstatus": 0},
			pluck="name"):
		try:
			doc = frappe.get_doc("Stock Entry", ten)
			chung_tu.danh_dau_huy(doc,
				"Phiếu nháp mồ côi của lần hoàn tất hỏng, máy dọn khi hoàn tất lại")
			frappe.db.set_value("Stock Entry", ten, "work_order", None,
				update_modified=False)
			da.append(ten)
		except Exception:
			frappe.log_error(frappe.get_traceback(),
				"vagabond: don phieu nhap mo coi %s" % ten)
	return da


# v655 (anh Việt chọn phương án B, 13/11/2026): BỎ việc máy tự lấy bù từ Kho
# tổng 307 khi hoàn tất lệnh (v648 cách 1). Uyên thu mua báo 13/11: năm phiếu
# PDC-2026-00744 tới 00748 trừ Kho tổng từng 14,245 ml, 22,792 ml Rượu Rhum
# vàng, trong khi kho tổng giao nguyên chai, nên tồn trên ERP lệch tồn thật và
# lẻ số không đếm được. Từ nay kho bếp thiếu thì bếp gửi PHIẾU XIN kho tổng
# (đúng phần thiếu, làm tròn lên số nguyên của đơn vị tồn kho); kho tổng giao
# bao nhiêu thì ghi bấy nhiêu ở màn Lập phiếu điều chuyển, ghi sổ xong hàng
# nằm ngay ở kho bếp, bếp bấm Hoàn tất lại.
NHAN_XIN_KHO_TONG = "Bếp xin nguyên liệu từ Kho tổng 307"


def _lam_tron_len(x, chu_so=3):
	"""THUẦN: làm tròn LÊN tới chu_so chữ số lẻ (gram lẻ không được hụt)."""
	import math
	m = 10 ** chu_so
	return math.ceil(flt(x) * m - 1e-6) / m


def so_xin(thieu):
	"""THUẦN: số xin kho tổng cho một phần thiếu: làm tròn LÊN số nguyên của
	đơn vị tồn kho (14,245 ml xin 15 ml), tối thiểu 1. Kho tổng giao nguyên chai
	thì ghi số thật lúc giao, phần dư nằm lại kho bếp cho lệnh sau."""
	import math
	t = flt(thieu)
	if t <= 0.0005:
		return 0
	return max(1, int(math.ceil(t - 1e-6)))


def gom_can_xin(dong):
	"""THUẦN: gộp dòng xin theo (mã, kho), bỏ dòng xuất thẳng từ Kho tổng và số
	âm. Trả (gom {(ma, kho): {ma, ten, dvt, kho, can}}, thu_tu)."""
	gom, thu_tu = {}, []
	for d in dong or []:
		kho = (d.get("kho") or "").strip()
		ma = (d.get("ma") or "").strip()
		if not ma or not kho or kho == KHO_GOC:
			continue
		k = (ma, kho)
		if k not in gom:
			gom[k] = dict(ma=ma, ten=d.get("ten") or ma, dvt=d.get("dvt") or "", kho=kho, can=0.0)
			thu_tu.append(k)
		gom[k]["can"] += max(0.0, flt(d.get("can")))
	return gom, thu_tu


def tinh_xin_kho_tong(dong, ton_bep, bu_thay=None):
	"""Phần nguyên liệu bếp phải xin Kho tổng 307. THUẦN.

	dong: [{ma, ten, dvt, kho, can}] (đơn vị tồn kho), ton_bep: {(ma, kho): tồn},
	bu_thay: {(ma, kho): phần hàng thay thế đã khai bù được} (máy chủ tự tính,
	lo_hang.bu_thay_the_nhom). Gộp cùng mã, cùng kho; bỏ dòng xuất thẳng từ Kho
	tổng. Phần thiếu = cần - tồn kho bếp - hàng thay thế, đọc lúc GỬI.

	Codex #562 (P1): trước đây app gửi kèm `thieu` tính lúc mở hộp xác nhận và
	máy dùng số đó; tồn đổi giữa lúc xem và lúc bấm Gửi là xin sai (thiếu 20 lúc
	xem, bấm Gửi khi tồn còn 10 vẫn xin 20). Nay bỏ qua `thieu` của app (app cũ
	còn trong bộ đệm vẫn gửi). Trả [{ma, ten, dvt, kho, can, co, thay, thieu, xin}]
	theo thứ tự gặp, chỉ dòng thiếu."""
	gom, thu_tu = gom_can_xin(dong)
	ra = []
	for k in thu_tu:
		g = gom[k]
		co = max(0.0, flt((ton_bep or {}).get(k)))
		thay = max(0.0, flt((bu_thay or {}).get(k)))
		con = g["can"] - co - thay
		# 26/12/2026: hàng thay thế làm tròn 6 số lẻ nên phép trừ còn dư vài phần triệu gram. Làm
		# tròn LÊN phần dư đó thì bếp còn 200 kg bơ thay thế vẫn ra dòng xin 1 gram.
		if con <= 0.0005:
			continue
		thieu = _lam_tron_len(con)
		xin = so_xin(thieu)
		if xin <= 0:
			continue
		ra.append(dict(g, can=_lam_tron_len(g["can"]), co=co, thay=thay, thieu=thieu, xin=xin))
	return ra


def dong_bu_thay(dong, ton_bep):
	"""THUẦN: dòng hỏi hàng thay thế (lo_hang.bu_thay_the_nhom) từ dòng xin:
	[{ma, kho, can, thieu}] với thiếu = cần gộp - tồn kho bếp lúc gửi."""
	gom, thu_tu = gom_can_xin(dong)
	return [dict(ma=k[0], kho=k[1], can=gom[k]["can"],
		thieu=max(0.0, gom[k]["can"] - max(0.0, flt((ton_bep or {}).get(k))))) for k in thu_tu]


def tru_phieu_dang_cho(xin, dang_cho):
	"""THUẦN: bớt phần đã có phiếu xin đang chờ kho tổng giao, để bấm hai lần
	hay hai lệnh cùng thiếu một món không sinh hai phiếu cho cùng phần thiếu.

	xin: kết quả tinh_xin_kho_tong; dang_cho: {(ma, kho): số còn chờ giao}.
	Trả (con_xin, da_co): con_xin là dòng còn phải xin thêm (xin đã trừ),
	da_co là dòng đã được phiếu đang chờ phủ hết."""
	con_xin, da_co = [], []
	con = dict(dang_cho or {})
	for x in xin or []:
		k = (x["ma"], x["kho"])
		cho = max(0.0, flt(con.get(k)))
		them = so_xin(flt(x["xin"]) - cho)
		con[k] = max(0.0, cho - flt(x["xin"]))
		if them > 0:
			con_xin.append(dict(x, xin=them, dang_cho=cho))
		else:
			da_co.append(dict(x, dang_cho=cho))
	return con_xin, da_co


def chia_theo_kho_tong(xin, ton_goc, con_cua=None):
	"""Chia phần bếp còn thiếu theo hàng Kho tổng đang có. THUẦN. Trả (giao, hết).

	Anh Việt 26/12/2026: phiếu chỉ còn món Kho tổng có hàng, món hết đưa sang Thu mua. Xin món kho
	không có thì phiếu treo mãi, không ai đi mua. `con_cua`: {mã chung: [mã theo hãng đã gom]}: kho còn
	hàng dưới mã nào thì phiếu ghi đúng mã đó, để kho ghi sổ được ngay. Mã được xin đích danh lấy
	trước, phần dư mới chia cho mã chung. Hai bếp chung một túi, kho chỉ giao số nguyên."""
	import math
	tui = {m: max(0, int(math.floor(flt(s) + 1e-6))) for m, s in (ton_goc or {}).items()}
	con = [flt(x["xin"]) for x in xin or []]
	giao = []

	def lay(i, x, ma):
		so = min(con[i], tui.get(ma, 0))
		if so <= 0:
			return
		tui[ma] -= so
		con[i] -= so
		giao.append((i, dict(x, ma=ma, xin=so)))
	for i, x in enumerate(xin or []):
		lay(i, x, x["ma"])
	for i, x in enumerate(xin or []):
		for m in (con_cua or {}).get(x["ma"]) or []:
			lay(i, x, m)
	return ([d for _i, d in sorted(giao, key=lambda g: g[0])],
		[dict(x, xin=con[i]) for i, x in enumerate(xin or []) if con[i] > 0])


def don_cho_ve_ma_chung(xin, cho, con_cua):
	"""Phiếu chờ ghi mã theo hãng: phần dư sau khi trả đủ dòng xin đích danh mã đó Ở CÙNG KHO NHẬN thì
	tính cho mã chung. THUẦN. Phải xét từng kho: bếp kia cần đích danh mã hãng không được làm mất
	phiếu chờ của bếp này (Codex PR 1045)."""
	can = {}
	for x in xin or []:
		can[(x["ma"], x["kho"])] = can.get((x["ma"], x["kho"]), 0.0) + flt(x["xin"])
	ra = dict(cho)
	for m, kho in can:
		for c in (con_cua or {}).get(m) or []:
			du = flt(ra.get((c, kho))) - can.get((c, kho), 0.0)
			if du > 0:
				ra[(c, kho)] -= du
				ra[(m, kho)] = flt(ra.get((m, kho))) + du
	return ra


def _dong_nguyen_lieu(phieu):
	"""Dòng nguyên liệu (xuất khỏi kho) của phiếu hoàn tất, theo đơn vị tồn kho."""
	ra = []
	for d in phieu.get("items") or []:
		if not d.get("s_warehouse") or cint(d.get("is_finished_item")) or cint(d.get("is_scrap_item")):
			continue
		sl = flt(d.get("transfer_qty")) or flt(d.get("qty")) * (flt(d.get("conversion_factor")) or 1)
		ra.append(dict(ma=d.get("item_code"), ten=d.get("item_name") or d.get("item_code"),
			dvt=d.get("stock_uom") or d.get("uom") or "", kho=d.get("s_warehouse"), can=sl))
	return ra


CO_LUI = "vgb_ghi_lui"


def ton_luc_ghi(ma, kho):
	"""Tồn một mã dùng được cho phiếu sắp ghi. Bình thường là tồn hiện tại; lượt tự ghi ban đêm ghi
	trước mốc kiểm kê (may_ghi_sx._lam_mot_banh) thì là tồn tại mốc đó. Cờ chỉ máy chủ đặt."""
	luc = frappe.flags.get(CO_LUI)
	if luc:
		from vagabond.lo_hang import _ton_khong_lo
		return _ton_khong_lo(ma, kho, luc)
	return flt(frappe.db.get_value("Bin", {"item_code": ma, "warehouse": kho}, "actual_qty"))


def _ton_bep(dong):
	ma = sorted({d["ma"] for d in dong if d.get("ma")})
	kho = sorted({d["kho"] for d in dong if d.get("kho")})
	if not ma or not kho:
		return {}
	if frappe.flags.get(CO_LUI):
		return {(m, k): ton_luc_ghi(m, k) for m, k in {(d["ma"], d["kho"]) for d in dong if d.get("ma") and d.get("kho")}}
	ton = {}
	for b in frappe.get_all("Bin", filters={"item_code": ["in", ma], "warehouse": ["in", kho]},
			fields=["item_code", "warehouse", "actual_qty"], limit_page_length=0):
		ton[(b.item_code, b.warehouse)] = flt(b.actual_qty)
	return ton


def _ma_theo_hang(cac_ma):
	"""{mã chung: [mã theo hãng]} dùng thay được cho nhau: đã gom, chưa ngừng, chưa hết hạn dùng, cùng đơn vị kho, và đã
	khai thay thế (cùng theo lô hay cùng không). Thiếu khai thay thế thì bếp nhận hàng về vẫn không Hoàn tất được."""
	from vagabond import hang_duoc_mua, lo_hang

	ve = hang_duoc_mua.ma_con_cua(cac_ma)
	if not ve:
		return {}
	mon = {i.name: i for i in frappe.get_all("Item", filters={"name": ["in", sorted(set(ve) | set(ve.values()))]},
		fields=["name", "stock_uom", "disabled"], limit_page_length=0)}
	thay, ra = {}, {}
	for c in sorted(ve):
		m = ve[c]
		if m not in thay:
			lo = bool(lo_hang._theo_lo(m))
			thay[m] = {x for x in lo_hang._cac_ma_thay_the(m) if bool(lo_hang._theo_lo(x)) == lo}
		if c in thay[m] and c in mon and m in mon and not cint(mon[c].disabled) and mon[c].stock_uom == mon[m].stock_uom \
				and not _ma_het_han(c):
			ra.setdefault(m, []).append(c)
	return ra


def _con_o_kho_tong(cac_ma):
	"""({mã: tồn Kho tổng 307 chuyển đi được}, {mã chung: [mã theo hãng]}). Mã hết hạn dùng thì ERPNext
	không cho chuyển, nên kho còn bao nhiêu cũng tính là không có."""
	con_cua = _ma_theo_hang(cac_ma)
	hoi = sorted(set(cac_ma) | {c for cac in con_cua.values() for c in cac})
	ton = _ton_bep([{"ma": m, "kho": KHO_GOC} for m in hoi])
	return {m: 0.0 if _ma_het_han(m) else ton.get((m, KHO_GOC), 0.0) for m in hoi}, con_cua


def _ma_het_han(ma):
	from frappe.utils import getdate, nowdate
	ngay = (frappe.get_cached_value("Item", ma, ["end_of_life"], as_dict=True) or {}).get("end_of_life")
	return bool(ngay) and str(ngay)[:4] != "0000" and getdate(ngay) <= getdate(nowdate())


def _hua_hom_nay(cac_ma):
	"""Hàng Kho tổng đã nằm trong phiếu xin gửi HÔM NAY mà chưa giao, của mọi kho nhận. Chỉ tính hôm
	nay: kho hay giao không theo phiếu, trừ cả phiếu cũ treo thì món còn hàng cũng thành hết."""
	if not cac_ma:
		return {}
	return {r.ma: flt(r.sl) for r in frappe.db.sql("""select i.item_code as ma, sum(i.stock_qty - i.ordered_qty) as sl
		from `tabMaterial Request Item` i join `tabMaterial Request` m on m.name = i.parent
		where m.docstatus = 1 and m.material_request_type = 'Material Transfer' and m.set_from_warehouse = %(goc)s
			and m.status in ('Pending', 'Partially Ordered', 'Partially Received') and m.transaction_date = %(nay)s
			and i.item_code in %(ma)s and i.stock_qty > i.ordered_qty
		group by i.item_code""", {"goc": KHO_GOC, "nay": frappe.utils.nowdate(), "ma": tuple(sorted(cac_ma))}, as_dict=True)}


def _phan_con_thieu(sach):
	"""Phần các kho bếp còn thiếu cho [{ma, kho, can}], sau tồn kho bếp và hàng thay thế. Chỉ đọc."""
	for d in sach:
		x = frappe.get_cached_value("Item", d["ma"], ["item_name", "stock_uom"], as_dict=True) or {}
		d["ten"], d["dvt"] = x.get("item_name") or d["ma"], x.get("stock_uom") or ""
	ton = _ton_bep(sach)
	bu = {(r["ma"], r["kho"]): flt(r["bu"]) for r in _bu_thay_the(dong_bu_thay(sach, ton))}
	return tinh_xin_kho_tong(sach, ton, bu)


def thieu_ca_kho_tong(sach):
	"""{mã: số} phần các kho bếp thiếu mà Kho tổng 307 cũng không có, cho Thu mua. Chỉ đọc.

	Không trừ phiếu xin đang chờ: phiếu đó cũng xin đúng phần thiếu này, kho hết thì vẫn phải mua."""
	xin = _phan_con_thieu(sach)
	ton, con_cua = _con_o_kho_tong({x["ma"] for x in xin})
	ra = {}
	for x in chia_theo_kho_tong(xin, ton, con_cua)[1]:
		ra[x["ma"]] = ra.get(x["ma"], 0.0) + x["xin"]
	return ra


def _phieu_xin_dang_cho(dong):
	"""{(mã, kho nhận): số còn chờ} của MỌI phiếu xin Kho tổng 307 đã gửi, còn
	hiệu lực và chưa giao xong, không kể ngày lập. Đọc SAU khoá xin_kho_tong.

	Codex #562 (P2): trước đây chỉ đọc phiếu lập trong 2 ngày; phiếu xin ngày
	10/11 kho chưa giao thì 13/11 bếp bấm lại sinh phiếu thứ hai cùng phần thiếu."""
	ma = sorted({d["ma"] for d in dong})
	kho = sorted({d["kho"] for d in dong})
	if not ma or not kho:
		return {}
	con_cua = _ma_theo_hang(ma)
	rows = frappe.db.sql("""select i.item_code, i.warehouse, i.stock_qty, i.ordered_qty
		from `tabMaterial Request Item` i join `tabMaterial Request` m on m.name = i.parent
		where m.docstatus = 1 and m.material_request_type = 'Material Transfer'
		and m.status in ('Pending', 'Partially Ordered', 'Partially Received')
		and m.set_from_warehouse = %(goc)s
		and i.item_code in %(ma)s and i.warehouse in %(kho)s for update""",
		dict(goc=KHO_GOC, ma=tuple(sorted(set(ma) | {c for cac in con_cua.values() for c in cac})), kho=tuple(kho)), as_dict=True)
	cho = {}
	for r in rows:
		k = (r.item_code, r.warehouse)
		cho[k] = cho.get(k, 0.0) + max(0.0, flt(r.stock_qty) - flt(r.ordered_qty))
	return don_cho_ve_ma_chung(dong, cho, con_cua)


KHOA_XIN = "vagabond:xin_kho_tong"


@frappe.whitelist()
def xin_kho_tong(dong=None, ten_lenh=None):
	"""Bếp gửi phiếu xin Kho tổng 307 đúng phần nguyên liệu kho bếp còn thiếu.

	dong: [{ma, kho, can}] (JSON), `can` là tổng cần theo đơn vị tồn kho mà app
	vừa tính cho lệnh (hay cả nhóm lệnh). Máy chủ tự đọc tồn kho bếp, tự tính
	phần thiếu và số xin (QT-19), trừ phần đã có phiếu xin đang chờ, rồi lập và
	gửi mỗi kho bếp một phiếu yêu cầu điều chuyển. Gửi xong Zalo báo nhóm Kho
	(tin_kho.khi_co_yeu_cau_chuyen). Kho tổng giao ở màn Lập phiếu điều chuyển."""
	if not set(frappe.get_roles()) & (set(QUYEN) | {"Manufacturing User", "Stock User"}):
		frappe.throw("Chỉ bếp, quản lý sản xuất hoặc giám đốc mới gửi phiếu xin kho tổng được.")
	if isinstance(dong, str):
		try:
			dong = json.loads(dong or "[]")
		except ValueError:
			dong = []
	sach, ngoai = [], []
	for d in dong or []:
		if not isinstance(d, dict):
			continue
		ma, kho = (d.get("ma") or "").strip(), (d.get("kho") or "").strip()
		if not ma or not kho or kho == KHO_GOC:
			continue
		if not frappe.db.exists("Warehouse", kho) or not bep_cua_kho(kho):
			# v1023 (Codex PR 990): phiếu hoàn tất có dòng hộp, túi ở Kho Sales cạnh nguyên
			# liệu kho bếp. Dòng kho không phải bếp bỏ qua, không chặn phần xin cho bếp.
			ngoai.append(kho)
			continue
		sach.append(dict(ma=ma, kho=kho, can=flt(d.get("can"))))
	if not sach and ngoai:
		frappe.throw("Kho %s không phải kho bếp nên không xin kho tổng cho kho này được." % ngoai[0])
	if not sach:
		return {"ok": 0, "phieu": [], "ghi_chu": "Không có nguyên liệu nào cần xin."}

	r = gui_xin_kho_tong(sach, ("lệnh %s" % ten_lenh) if ten_lenh else "")
	if r["phieu"] or r["da_co"]:
		r["ghi_chu"] += " Kho tổng giao xong (ghi sổ phiếu điều chuyển) thì bấm Hoàn tất lại."
	elif not r["hong"]:
		r["ghi_chu"] = "Kho bếp đã đủ nguyên liệu, không cần xin. Bấm Hoàn tất lại."
	if r["hong"]:
		# Codex PR 1005 (P2): dòng bị từ chối phải nêu tên, không thì bếp tưởng kho đã nhận yêu cầu.
		from vagabond import nguyen_lieu_ke_hoach as nlk
		cau = ["Chưa gửi được %s" % c for c in nlk.cau_rieng(nlk.bi_chan(r["hong"]))]
		r["ghi_chu"] = " ".join(([r["ghi_chu"].strip()] if r["ghi_chu"].strip() else []) + cau)
	return r


def gui_xin_kho_tong(sach, cho_viec="", may=0, chi_con_hang=0):
	"""Lập và gửi phiếu xin Kho tổng 307 cho các dòng [{ma, kho, can}]. MỘT đường cho lệnh và kế hoạch.

	Máy chủ tự đọc tồn kho bếp và phiếu đang chờ sau khi có khoá. Mỗi kho bếp một phiếu. Trả
	{ok, phieu, xin, da_co, hong, het, ghi_chu}; `hong` là dòng ERPNext không nhận, các dòng khác vẫn gửi.
	`chi_con_hang` (phiếu theo kế hoạch): chỉ xin phần Kho tổng đang có, phần không có trả ở `het`."""
	r = frappe.db.sql("select get_lock(%s, %s)", (KHOA_XIN, 30))
	if not r or cint(r[0][0]) != 1:
		frappe.throw("Đang có người gửi phiếu xin khác. Đợi vài giây rồi bấm lại.")
	try:
		# Khoá có tên giữ qua commit: commit để đọc ảnh dữ liệu MỚI sau khi có khoá.
		frappe.db.commit()
		# Codex #562 (P1): tồn kho bếp và hàng thay thế đọc SAU khoá, lúc gửi.
		xin = _phan_con_thieu(sach)
		if not xin:
			return {"ok": 0, "phieu": [], "xin": [], "da_co": [], "hong": [], "het": [], "ghi_chu": "Kho bếp đã đủ nguyên liệu, không cần xin."}
		con_xin, da_co = tru_phieu_dang_cho(xin, _phieu_xin_dang_cho(xin))
		phieu, hong, het = [], [], []
		if cint(chi_con_hang) and con_xin:
			ton, con_cua = _con_o_kho_tong({x["ma"] for x in con_xin})
			hua = _hua_hom_nay(set(ton))
			con_xin, het = chia_theo_kho_tong(con_xin, {m: s - hua.get(m, 0) for m, s in ton.items()}, con_cua)
			# Mã hết hạn dùng thì phiếu mua cũng bị ERPNext chặn: báo người sửa mã, không hứa sẽ mua.
			hong = [x for x in het if _ma_het_han(x["ma"])]
			het = [x for x in het if x not in hong]
			for x in con_xin:
				x["ten"] = frappe.get_cached_value("Item", x["ma"], "item_name") or x["ten"]
		for kho in sorted({x["kho"] for x in con_xin}):
			ten, loi = _lap_phieu_chiu_loi([x for x in con_xin if x["kho"] == kho], kho, cho_viec, may)
			hong += loi
			if ten:
				phieu.append(ten)
		frappe.db.commit()
	finally:
		frappe.db.sql("select release_lock(%s)", (KHOA_XIN,))
	da_xin = [x for x in con_xin if x not in hong]
	return {"ok": 1 if phieu else 0, "phieu": phieu, "xin": da_xin, "da_co": da_co, "hong": hong, "het": het,
		"ghi_chu": " ".join(c for c in (cau_da_xin(phieu, da_xin, da_co), cau_het(het)) if c)}


DIEM_XIN = "vgb_xin_kho_tong"


def _lap_phieu_chiu_loi(ds, kho, cho_viec, may):
	"""Lập phiếu cho một kho bếp. ERPNext chặn cả phiếu vì một dòng thì tìm đúng dòng đó, bỏ ra rồi
	lập lại phiếu với phần còn lại. Trả (tên phiếu hoặc "", các dòng bị bỏ)."""
	def thu(cac, giu):
		frappe.db.savepoint(DIEM_XIN)
		try:
			ten = _lap_phieu_xin(cac, kho, cho_viec, may)
		except Exception:
			frappe.db.rollback(save_point=DIEM_XIN)
			return ""
		if not giu:
			frappe.db.rollback(save_point=DIEM_XIN)
		return ten

	ten = thu(ds, True)
	if ten:
		return ten, []
	frappe.log_error(frappe.get_traceback(), "kho_san_xuat: phiếu xin %s bị chặn, thử từng dòng" % kho)
	duoc = [x for x in ds if thu([x], False)] if len(ds) > 1 else []
	ten = thu(duoc, True) if duoc else ""
	return ten, [x for x in ds if x not in duoc] if ten else list(ds)


def cau_da_xin(phieu, con_xin, da_co):
	"""THUẦN: câu báo sau khi gửi phiếu xin, nói việc làm tiếp."""
	def gon(ds):
		dau = ", ".join("%s %s %s" % (x["ten"], _goc_so(x["xin"]), x.get("dvt") or "") for x in ds[:3])
		return dau.replace("  ", " ").strip() + (" và %d nguyên liệu nữa" % (len(ds) - 3) if len(ds) > 3 else "")
	cau = []
	if phieu:
		cau.append("Đã gửi phiếu xin %s cho Kho tổng 307: %s. Zalo đã báo kho." % (", ".join(phieu), gon(con_xin)))
	if da_co:
		cau.append("%d nguyên liệu đã có phiếu xin đang chờ kho giao, không xin thêm." % len(da_co))
	return " ".join(cau)


def cau_het(het):
	"""THUẦN: câu báo món Kho tổng không đủ. Hai bếp cùng thiếu một món thì nêu tên một lần."""
	ten = list(dict.fromkeys(x["ten"] for x in het or []))
	if not ten:
		return ""
	return ("Kho tổng 307 không đủ %s%s. 06:00 sáng máy đưa món còn thiếu vào Gom yêu cầu mua. Cần gấp hơn thì báo Thu mua."
		% (", ".join(ten[:6]), " và %d món nữa" % (len(ten) - 6) if len(ten) > 6 else ""))


def _lap_phieu_xin(ds, kho, cho_viec="", may=0):
	"""Lập và gửi một phiếu yêu cầu điều chuyển Kho tổng 307 sang một kho bếp."""
	from frappe.utils import nowdate
	doc = frappe.new_doc("Material Request")
	doc.material_request_type = "Material Transfer"
	doc.vgb_may_soan = cint(may)
	doc.transaction_date = nowdate()
	doc.schedule_date = nowdate()
	doc.set_from_warehouse = KHO_GOC
	doc.set_warehouse = kho
	meta = frappe.get_meta("Material Request")
	if meta.has_field("bo_phan_yeu_cau"):
		# Tin Zalo kho (tin_kho.khi_co_yeu_cau_chuyen) in bộ phận và lệnh.
		doc.bo_phan_yeu_cau = ("Bếp, %s" % cho_viec) if cho_viec else "Bếp"
	if meta.has_field("nguoi_yeu_cau"):
		doc.nguoi_yeu_cau = frappe.utils.get_fullname(frappe.session.user) or frappe.session.user
	b = BEP.get(bep_cua_kho(kho) or "") or {}
	if meta.has_field("custom_bep_nhan") and b.get("ten"):
		bep_nhan = "Bếp %s" % b["ten"]
		if bep_nhan in (meta.get_field("custom_bep_nhan").options or "").split("\n"):
			doc.custom_bep_nhan = bep_nhan
	for x in ds:
		doc.append("items", {"item_code": x["ma"], "qty": x["xin"], "uom": x["dvt"] or None,
			"stock_uom": x["dvt"] or None, "conversion_factor": 1, "schedule_date": nowdate(),
			"from_warehouse": KHO_GOC, "warehouse": kho})
	doc.flags.ignore_permissions = True
	doc.insert(ignore_permissions=True)
	doc.submit()
	return doc.name


@frappe.whitelist()
def hoan_tat_phieu(phieu, q=None, can=None, lay_bu=None, hoi_lay_bu=None, lay_toi_da=None):
	"""Ghi phiếu kho hoàn tất lệnh trong MỘT yêu cầu.

	Trước 03/09/2026 app gọi insert rồi submit là hai lệnh rời. Rớt mạng
	giữa chừng, hay submit bị chặn (thiếu tồn dòng không theo lô, vượt trần
	50%), thì phiếu nháp nằm lại và khoá lệnh vĩnh viễn. Gom vào một yêu cầu
	thì Frappe bọc cả hai trong một giao dịch: submit hỏng là insert cũng
	lùi, không còn phiếu nháp nào rơi lại.

	`phieu` là phiếu do make_stock_entry của ERPNext dựng, app đã gắn mẻ và
	giờ ghi sổ. `q` và `can` là hai ô của hộp hoàn tất; máy chủ tự đặt số
	theo `so_hoan_tat`, app không tự đặt nữa.
	"""
	if not set(frappe.get_roles()) & (set(QUYEN) | {"Manufacturing User", "Stock User"}):
		frappe.throw("Chỉ bếp, quản lý sản xuất hoặc giám đốc mới hoàn tất lệnh được.")
	if isinstance(phieu, str):
		phieu = frappe.parse_json(phieu)
	phieu = frappe._dict(phieu or {})
	if phieu.get("doctype") != "Stock Entry" or phieu.get("purpose") != "Manufacture":
		frappe.throw("Phiếu gửi lên không phải phiếu hoàn tất lệnh sản xuất.")
	ten_lenh = phieu.get("work_order")

	da_don = _don_phieu_nhap_mo_coi(ten_lenh)

	fg, qty_tp = so_hoan_tat(q if q not in (None, "") else phieu.get("fg_completed_qty"), can)
	phieu["fg_completed_qty"] = fg
	for d in phieu.get("items") or []:
		if cint(d.get("is_finished_item")):
			d["qty"] = qty_tp
			d["transfer_qty"] = flt(qty_tp) * (flt(d.get("conversion_factor")) or 1)
	if abs(fg - qty_tp) > 0.0001:
		phieu["remarks"] = ("Làm theo lệnh %s, cân thực tế %s. Hao hụt %s."
			% (_goc_so(fg), _goc_so(qty_tp), _goc_so(fg - qty_tp)))

	# Hoàn tất trên app là ghi nhận ngay lúc làm, không phải cửa ghi lùi ngày.
	# ERPNext TransactionBase.validate_posting_time dùng giờ site khi cờ này
	# tắt. Không tin đồng hồ điện thoại: UTC từng đặt xuất trước nhập 7 giờ.
	# Ngoại lệ duy nhất: lượt tự ghi ban đêm ghi trước mốc kiểm kê (CO_LUI, máy chủ đặt).
	phieu["set_posting_time"] = 0
	if frappe.flags.get(CO_LUI):
		phieu.update(frappe.flags[CO_LUI], set_posting_time=1)

	# v655: không còn lấy bù từ Kho tổng 307 (xem NHAN_XIN_KHO_TONG). lay_bu,
	# hoi_lay_bu, lay_toi_da giữ trong chữ ký cho app cũ còn trong bộ đệm máy
	# bếp, máy chủ bỏ qua: kho thiếu thì báo thiếu, bếp gửi phiếu xin.
	doc = frappe.get_doc(phieu)
	# v650 (anh Việt 12/11/2026, LSX-121126-000604): kho bếp thiếu nguyên liệu
	# thì ERPNext ném câu dịch máy "Cần 0.361 đơn vị Món ... để hoàn tất giao
	# dịch này". Lùi về điểm lưu TRƯỚC rồi mới đọc tồn (bài học Codex #498), báo
	# câu việc cần làm, giữ lớp lỗi gốc.
	frappe.db.savepoint(DIEM_HOAN_TAT)
	try:
		doc.insert()
		doc.submit()
	except Exception as e:
		_loi_thieu_nvl(e, doc, ten_lenh)
		raise
	return {"name": doc.name, "da_don": da_don, "fg_completed_qty": fg,
		"qty_thanh_pham": qty_tp}


@frappe.whitelist()
def thay_the_cho_thieu(dong=None):
	"""Hàng thay thế đã khai bù được bao nhiêu phần thiếu của cả nhóm lệnh.

	Codex #553 (P1): app kiểm nguyên liệu cả nhóm trước khi ghi sổ. Lúc ghi,
	máy chủ lấy mã thay thế cùng kho (lo_hang.thay_ma_khong_lo cho mã không
	theo lô, gan_lo cho mã theo lô), nên phép kiểm hỏi đúng luật đó ở đây
	thay vì app tự đoán. Chỉ đọc, không ghi gì.

	dong: [{ma, kho, can, thieu}] (JSON). Mã gốc theo lô thì chỉ nhận mã thay
	theo lô, không theo lô thì mã thay không theo lô, đúng như hai đường ghi.
	Trả [{ma, kho, bu, con, thay: [{ma, ten, sl}]}]."""
	if not set(frappe.get_roles()) & (set(QUYEN) | {"Manufacturing User", "Stock User"}):
		frappe.throw("Chỉ bếp, quản lý sản xuất hoặc giám đốc mới kiểm được nguyên liệu.")
	if isinstance(dong, str):
		dong = json.loads(dong or "[]")
	dong = [d for d in (dong or []) if isinstance(d, dict) and d.get("ma") and d.get("kho")]
	ra = []
	for r in _bu_thay_the(dong):
		ra.append({"ma": r["ma"], "kho": r["kho"], "bu": r["bu"], "con": r["con"],
			"thay": [{"ma": m, "ten": frappe.get_cached_value("Item", m, "item_name") or m, "sl": so}
				for m, so in r["thay"]]})
	return ra


def _bu_thay_the(dong):
	"""Hàng thay thế cùng kho bù được bao nhiêu cho [{ma, kho, can, thieu}],
	đúng luật lúc ghi sổ (lo_hang.thay_ma_khong_lo, gan_lo). Dùng chung cho hộp
	kiểm cả nhóm (thay_the_cho_thieu) và lúc gửi phiếu xin (xin_kho_tong)."""
	from vagabond import lo_hang

	thay_cua, ton = {}, {}
	for d in dong:
		ma, kho = d["ma"], d["kho"]
		if flt(d.get("thieu")) <= lo_hang.LI_TI:
			continue
		if ma not in thay_cua:
			lo = bool(lo_hang._theo_lo(ma))
			thay_cua[ma] = [m for m in lo_hang._cac_ma_thay_the(ma) if bool(lo_hang._theo_lo(m)) == lo]
		for m in thay_cua[ma]:
			if (m, kho) not in ton:
				ton[(m, kho)] = ton_luc_ghi(m, kho)
	return lo_hang.bu_thay_the_nhom(dong, thay_cua, ton)


DIEM_HOAN_TAT = "vgb_hoan_tat_lenh"


def cau_thieu_nvl(ten_lenh, thieu, kho):
	"""THUẦN: câu báo khi kho bếp không đủ nguyên liệu để hoàn tất lệnh.

	thieu: [{"ten","sl","dvt","ghi"}] của tin_kho.gom_thieu_ton (sl là số lệnh
	cần, ghi là "kho đang có ..."). Nói rõ kho nào, món gì, rồi việc phải làm."""
	from vagabond import tin_kho

	ds = [d for d in (thieu or []) if (d.get("ten") or "").strip()]
	dong = ["%s cần %s%s" % (d["ten"].strip(), " ".join([x for x in (tin_kho.so(d.get("sl")), (d.get("dvt") or "").strip()) if x]),
		" (%s)" % d["ghi"] if d.get("ghi") else "") for d in ds[:4]]
	if len(ds) > 4:
		dong.append("+%d món khác" % (len(ds) - 4))
	# v1023: phiếu lấy hộp, túi ở kho nhận bánh còn nguyên liệu ở kho bếp, nên `kho` có thể là
	# danh sách các kho đang thiếu.
	cac = [kho] if isinstance(kho, str) or kho is None else list(kho)
	ten = " và ".join(t for t in (tin_kho.ten_kho(k) for k in cac if k) if t)
	return ("Chưa hoàn tất được lệnh %s: kho %s chưa đủ nguyên liệu. %s. Lệnh này chưa ghi sổ. "
		"Bấm Gửi phiếu xin kho tổng: kho tổng giao xong thì bấm Hoàn tất lại."
		% (ten_lenh or "", ten or "bếp", "; ".join(dong)))


def _loi_thieu_nvl(loi_goc, doc, ten_lenh):
	"""Lỗi ghi phiếu hoàn tất vì kho bếp thiếu tồn thì lùi điểm lưu, đọc tồn và
	ném câu dễ hiểu cùng lớp lỗi gốc. Không phải ca thiếu tồn thì TRẢ VỀ, người
	gọi ném lại nguyên lỗi gốc. Lỗi chết giao dịch thì không đụng điểm lưu."""
	from vagabond import tin_kho
	from vagabond.loi_csdl import chet_giao_dich

	if chet_giao_dich(loi_goc) or not tin_kho.la_loi_ton_loi(loi_goc):
		return
	frappe.db.rollback(save_point=DIEM_HOAN_TAT)
	try:
		thieu = tin_kho.kiem_thieu_ton(doc)
	except Exception:
		thieu = []
	if not thieu:
		return
	kho = []
	for d in thieu:
		if d.get("kho") and d["kho"] not in kho:
			kho.append(d["kho"])
	if not kho:
		kho = [next((r.get("s_warehouse") for r in (doc.get("items") or []) if r.get("s_warehouse")), "")]
	frappe.local.message_log = []
	lop = type(loi_goc) if isinstance(loi_goc, frappe.ValidationError) else frappe.ValidationError
	frappe.throw(cau_thieu_nvl(ten_lenh, thieu, kho), exc=lop, title="Kho bếp chưa đủ nguyên liệu")


def _goc_so(v):
	v = flt(v)
	return str(int(v)) if v == int(v) else ("%.3f" % v).rstrip("0").rstrip(".")
