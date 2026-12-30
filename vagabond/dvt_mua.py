# -*- coding: utf-8 -*-
"""Doi chieu DON VI giua hoa don mua va phieu nhap kho.

Vi sao co tep nay - ca that ngay 26/08/2026
------------------------------------------------------------------------
Hoa don dien tu HDM-26-08-00104 cua Thuc pham Ngon Co Dien ghi mot dong:

    Hat de dong lanh, so luong 4, don vi "BAG", don gia 280.000

Phieu nhap PNK-2026-00162 cua chinh lo hang do ghi:

    Hat de dong lanh, so luong 4, don vi "Tui" (1 Tui = 1.000 Gram),
    don gia 161.000

Mon nay khai don vi kho la Gram. Trong bang quy doi cua mon co "Tui" va
"Kg", KHONG co "BAG". May doc hoa don khong tra ra duoc "BAG" la gi nen
lui ve don vi kho, thanh ra dong hoa don la 4 GRAM chu khong phai 4 TUI.

Tien thi van dung, vi 4 nhan 280.000 deu ra 1.120.000 du don vi nao. Chi
co SO LUONG sai gap mot nghin lan. Man doi chieu thi so "4" voi "4" nen
bao la khop so luong, chi lech gia. Nghia la cai sai nguy hiem nhat lai
la cai duy nhat khong ai nhin thay.

Bai hoc: so luong khong so duoc neu chua quy ve cung mot don vi. Va don
gia cung vay - 280.000 mot gram voi 161.000 mot tui la hai con so khong
cung ho, dat canh nhau roi tru cho nhau la ra mot so vo nghia.

Tep nay THUAN, khong cham Frappe, de kiem thu duoc khong can site.
"""


# Don vi ma nha cung cap hay ghi bang tieng Anh hoac viet tat tren hoa don
# dien tu. Ben trai la thu doc duoc tren hoa don, ben phai la ten don vi
# ma he minh dang dung.
#
# Bang nay chi de GOI Y cho nguoi ta khai, KHONG tu dong sua chung tu. May
# doan don vi ho roi ghi thang vao so la dung cai sai da xay ra hom nay,
# chi khac chieu.
BANG_GOI_Y = {
	"BAG": "Túi",
	"SACK": "Túi",
	"POUCH": "Túi",
	"BOX": "Hộp",
	"CARTON": "Thùng",
	"CTN": "Thùng",
	"CASE": "Thùng",
	"CAN": "Lon",
	"TIN": "Lon",
	"BOTTLE": "Chai",
	"BTL": "Chai",
	"JAR": "Hũ",
	"PACK": "Gói",
	"PACKET": "Gói",
	"PKG": "Gói",
	"PCS": "Cái",
	"PC": "Cái",
	"PIECE": "Cái",
	"EA": "Cái",
	"EACH": "Cái",
	"UNIT": "Cái",
	"ROLL": "Cuộn",
	"SET": "Bộ",
	"TRAY": "Khay",
	"DOZEN": "Tá",
	"KG": "Kg",
	"KGS": "Kg",
	"KGM": "Kg",
	"G": "Gram",
	"GR": "Gram",
	"GRAM": "Gram",
	"GRM": "Gram",
	"L": "Lít",
	"LIT": "Lít",
	"LTR": "Lít",
	"LITRE": "Lít",
	"LITER": "Lít",
	"ML": "Ml",
	"MLT": "Ml",
}

DAU = (
	"àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩị"
	"òóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ"
)
KHONG_DAU = (
	"aaaaaaaaaaaaaaaaaeeeeeeeeeeeiiiii"
	"ooooooooooooooooouuuuuuuuuuuyyyyyd"
)


def bo_dau(s):
	"""Bo dau tieng Viet va ha ve chu thuong. THUAN.

	Dựng sẵn (NFC) trước khi tra bảng: có nhà cung cấp gửi hoá đơn chữ "Túi" tách rời thành u + dấu sắc.
	Không gộp lại thì "Túi" đó khác "Túi" trong Món, máy báo thiếu quy đổi dù đã khai (29/12/2026)."""
	s = unicodedata.normalize("NFC", str(s or "")).lower()
	ra = []
	for c in s:
		i = DAU.find(c)
		ra.append(KHONG_DAU[i] if i >= 0 else c)
	return "".join(ra)


def chuan(s):
	"""Chuan hoa mot ten don vi de so sanh: bo dau, bo khoang trang, thuong."""
	return "".join(bo_dau(s).split())


def cung_don_vi(a, b):
	"""Hai ten don vi co phai la mot khong. THUAN."""
	ca, cb = chuan(a), chuan(b)
	return bool(ca) and ca == cb


def goi_y_don_vi(dvt_ncc):
	"""Ten don vi ben minh ma don vi cua nha cung cap co the la. '' neu chiu.

	Chi tra goi y, viec khai la cua nguoi.
	"""
	k = chuan(dvt_ncc).upper()
	if not k:
		return ""
	for nguon, dich in BANG_GOI_Y.items():
		if chuan(nguon).upper() == k:
			return dich
	return ""


def he_so(hs):
	"""He so quy doi ve don vi kho. Thieu hoac phi ly thi coi la 1."""
	try:
		v = float(hs or 0)
	except (TypeError, ValueError):
		return 1.0
	return v if v > 0 else 1.0


def ton(sl, hs):
	"""So luong quy ve DON VI KHO."""
	try:
		s = float(sl or 0)
	except (TypeError, ValueError):
		s = 0.0
	return s * he_so(hs)


def gia_moi_don_vi_kho(gia, hs):
	"""Don gia quy ve mot don vi kho.

	280.000 mot Tui 1.000 Gram la 280 dong mot gram. Chi khi ca hai ben
	deu quy ve day thi tru nhau moi co nghia.
	"""
	try:
		g = float(gia or 0)
	except (TypeError, ValueError):
		g = 0.0
	return g / he_so(hs)


def lech_don_vi(dvt_hd, hs_hd, dvt_pnk, hs_pnk):
	"""True khi hai ben khai don vi khac nhau THAT SU.

	Ten khac nhau ma he so bang nhau thi khong sao: "Kg" va "Ky" cung la
	1.000 gram, so luong ghi ra nhu nhau, khong viec gi phai chan.
	"""
	return abs(he_so(hs_hd) - he_so(hs_pnk)) > 1e-9


# Ba ket qua cua phep xet don vi giua mot dong hoa don va mot dong phieu nhap.
DVT_KHOP = "khop"        # cung ten, so luong nhu nhau
DVT_KHAC_TEN = "khac_ten"  # so luong quy ve kho nhu nhau, chi khac cai ten
DVT_LECH = "lech"        # he so khac nhau, so luong that lech


def xet_don_vi(dvt_hd, hs_hd, dvt_pnk, hs_pnk):
	"""Hai dong nay khop don vi tới mức nào. THUẦN. Trả một trong ba hằng trên.

	VÌ SAO PHẢI CÓ HÀM NÀY, ca thật 27/08/2026
	--------------------------------------------------------------------
	Trước đó màn Đối chiếu và phép nối xét khác nhau. Màn hình gọi
	`lech_don_vi`, hàm đó coi hai đơn vị là một khi hệ số bằng nhau, nên
	"Gói" 1.000 và "Kg" 1.000 được báo là KHỚP, hiện nút xanh Khớp và ghi
	sổ. Còn phép nối thì đòi thêm tên phải trùng, nên bấm vào lại bị từ
	chối. Màn hình bảo được, nút bảo không.

	Nay cả hai gọi chung hàm này. Trường hợp giữa - cùng số lượng nhưng
	khác tên - có tên riêng để mỗi bên xử đúng phần của mình: màn hình
	không coi là lệch, còn phép nối thì tự đổi tên cho khớp rồi đi tiếp,
	vì ERPNext đòi ô đơn vị của hai bên bằng nhau từng chữ.
	"""
	# Cùng tên vẫn có thể khác hệ số do danh mục đã đổi sau lần nhận.
	# Không cho tên đơn vị che mất chênh lệch số lượng quy về kho.
	if abs(he_so(hs_hd) - he_so(hs_pnk)) > 1e-9:
		return DVT_LECH
	if cung_don_vi(dvt_hd, dvt_pnk):
		return DVT_KHOP
	return DVT_KHAC_TEN


def so_ton_khop(sl_hd, hs_hd, sl_pnk, hs_pnk, sai_so=0.0001):
	"""Hai ben co cung so luong khi da quy ve don vi kho khong."""
	return abs(ton(sl_hd, hs_hd) - ton(sl_pnk, hs_pnk)) <= sai_so


def loi_lech_don_vi(idx, ten_mon, sl_hd, dvt_hd, hs_hd, sl_pnk, dvt_pnk, hs_pnk, dvt_kho, dvt_ncc=""):
	"""Cau tieng Viet giai thich lech don vi, kem viec can lam.

	Viet han ra day thay vi de ERPNext nem mot cau tieng Anh, vi nguoi doc
	cau nay la Uyen va ke toan chu khong phai lap trinh vien.
	"""
	gy = goi_y_don_vi(dvt_ncc)
	cau = (
		"Dòng %d: món %s trên hoá đơn ghi %g %s, phiếu nhập ghi %g %s. "
		"Quy về %s thì hoá đơn là %g còn phiếu nhập là %g, chênh nhau nên chưa nối được."
		% (
			idx,
			ten_mon,
			float(sl_hd or 0),
			dvt_hd or dvt_kho,
			float(sl_pnk or 0),
			dvt_pnk or dvt_kho,
			dvt_kho,
			ton(sl_hd, hs_hd),
			ton(sl_pnk, hs_pnk),
		)
	)
	if dvt_ncc and not cung_don_vi(dvt_ncc, dvt_hd):
		cau += ' Nhà cung cấp ghi đơn vị "%s" trên hoá đơn điện tử' % dvt_ncc
		if gy:
			cau += ", nhiều khả năng là %s" % gy
		cau += ". Khai đơn vị đó vào bảng quy đổi của món rồi tải lại hoá đơn."
	return cau


def dong_dich_vu(item_code):
	"""Dong nay co phai dong dich vu chua anh xa vao Mon khong. THUAN.

	Hoa don dien tu hay co dong kieu "Chuyen", "Phieu", "Dich vu chiu thue"
	khong tra ra ma hang nao ca. Nhung dong do KHONG co don vi kho de doi
	chieu, nen dem chung vao con so lech don vi la dem nham.

	Ngay 27/08/2026 nhip ra keu 1.185 to lech don vi trong khi lech that
	chi 505 to. 3.798 tren 4.443 dong bi keu la dong dich vu kieu nay. Con
	so nhieu nhu vay thi vai hom la khong ai nhin nua, canh bao coi nhu
	chet. Nen tach hai loai ra, dem rieng, va con so dua ra man hinh chi
	dem dong co ma hang that.
	"""
	return not str(item_code or "").strip()


NGUONG_DO_TAM = 8


def mon_bi_do_tam(so_ten_ncc, nguong=NGUONG_DO_TAM):
	"""Mon nay co dang bi dung lam cho do tam khong. THUAN.

	Mot mon kho nhan qua nhieu TEN HANG khac nhau cua nha cung cap la dau
	hieu xau: nguoi ta khong tim ra mon dung nen tien tay gan dai vao mon
	nao ten na na.

	Ca that 27/08/2026: mon NVLT00231 "Nuoc, ml" - von la nuoc may de san
	xuat, khong theo doi ton, chi co don vi ml - dang nhan 18 ten hang khac
	nhau: nuoc da bao, nuoc suoi chai, nuoc sparkling, nuoc mam chay, va ca
	"Che troi nuoc" voi "nuoc tra bi dao" cua hoa don nha hang. Khop vi cung
	co chu "nuoc" trong ten, chu khong phai vi cung mot thu.

	Nguong 8 dat theo so lieu that: sau NVLT00231 (18 ten) va DVTI00017
	"Chi phi tiep khach" (11 ten, von la mon gom co chu y), mon dong thu ba
	chi co 7 ten. Nen 8 tach dung hai ca ngoai le ra khoi phan con lai.

	Mon gom co chu y thi khai vao `MON_GOM_CO_Y` de khoi bi keu mai.
	"""
	return int(so_ten_ncc or 0) >= int(nguong or NGUONG_DO_TAM)


# Nhung mon VON DI la cho gom nhieu thu, bi keu la keu oan.
MON_GOM_CO_Y = {"DVTI00017"}


def dang_do_tam(item_code, so_ten_ncc, nguong=NGUONG_DO_TAM):
	"""Nhu tren nhung tru san cac mon gom co chu y. THUAN."""
	if str(item_code or "").strip() in MON_GOM_CO_Y:
		return False
	return mon_bi_do_tam(so_ten_ncc, nguong)


def he_so_de_xuat(sl_hd, sl_pnk, hs_pnk):
	"""He so nen khai cho don vi la cua nha cung cap. 0 neu khong dam doan.

	Vi sao doan duoc, va vi sao chi doan duoc TRONG MOT TRUONG HOP
	--------------------------------------------------------------------
	Hoa don ghi "4 BAG", phieu nhap cung lo hang do ghi "4 Tui" voi 1 Tui
	la 1.000 Gram. Hai ben cung con so 4, tuc cai thung cua ho va cai tui
	cua minh la mot. Vay 1 BAG = 1.000 Gram.

	So luong hai ben KHAC nhau thi chiu. "4 BAG" voi "2 Tui" co the la mot
	BAG bang hai tui, cung co the la nha cung cap giao thieu. May khong
	phan biet duoc, ma doan sai o day la hong gia von, nen tra 0 va de
	nguoi go.
	"""
	try:
		a = float(sl_hd or 0)
		b = float(sl_pnk or 0)
	except (TypeError, ValueError):
		return 0.0
	if a <= 0 or b <= 0:
		return 0.0
	if abs(a - b) > 0.0001:
		return 0.0
	return he_so(hs_pnk)


def don_vi_chua_khai(dvt_ncc, dvt_dang_dung, he_so_dang_dung):
	"""Dong nay co dang mang don vi bia ra khong. THUAN.

	True khi nha cung cap co ghi don vi, ma don vi minh dang dung tren dong
	lai khac ten VA he so dang la 1. Do dung la dau van tay cua duong ha
	ngam: tra khong ra he so nen tam lay don vi kho voi he so 1.

	He so khac 1 thi khong tinh, vi luc do da tra ra bang quy doi that.

	Phep nay truoc nam trong `minvoice_chung_tu.py`. Dua ve day 31/08/2026
	de tang thuan giu tron mot phep, va de bo kiem chay duoc tren may CI
	tay khong - nap `minvoice_chung_tu` la keo theo ca Frappe.
	"""
	ncc = (dvt_ncc or "").strip()
	if not ncc:
		return False
	if cung_don_vi(ncc, dvt_dang_dung):
		return False
	return abs(he_so(he_so_dang_dung) - 1.0) < 1e-9


# ------------------------------------------------------- phan can Frappe

def can_nguoi_khai_he_so(dvt_ncc, tim_thay, he_so_nhap, item_code=None, he_so_cho=None):
	"""Lúc gắn Món cho một dòng hoá đơn, có phải hỏi người hệ số quy đổi không.
	THUẦN. Trả một trong ba:

	  "dung"   đã biết quy đổi (Món đã khai đơn vị đó, hoặc đó là đơn vị kho,
	           hoặc nhà cung cấp không ghi đơn vị) - gắn luôn.
	  "khai"   chưa biết, nhưng người đã gõ hệ số hợp lệ - ghi hệ số đó vào
	           bảng quy đổi của Món rồi gắn.
	  "hoi"    chưa biết và chưa có hệ số - KHÔNG gắn, hỏi người.

	Anh Việt 22/09/2026: "staff đã nhập món, nhập đơn vị thì máy ghi luôn vào
	thông tin của Món để sau này chỉ việc map cho nhanh". Bản trước đó gắn tạm
	hệ số 1 rồi nhắc "nhớ khai đơn vị": một hộp thành một gram cho tới khi có
	người nhớ ra."""
	import math
	if tim_thay or not str(dvt_ncc or "").strip():
		return "dung"
	# Codex #358 P1: hệ số người gõ là câu trả lời cho câu hỏi về MỘT Món.
	# Màn hình gửi kèm `he_so_cho` là Món đã được hỏi; lệch Món đang gắn
	# (người đổi Món sau khi được hỏi) hoặc thiếu hẳn thì coi như chưa gõ và
	# hỏi lại, không ghi "1 Lần = 1 Set" của Món cũ vào Món mới.
	if item_code is not None and str(he_so_cho or "").strip() != str(item_code).strip():
		return "hoi"
	try:
		hs = float(he_so_nhap)
	except (TypeError, ValueError):
		return "hoi"
	return "khai" if math.isfinite(hs) and hs > 0 else "hoi"


# Sức chứa của ô `ten_hang_ncc` (Data của Frappe). Tên dài hơn bị cắt cụt lúc
# lưu, nên phép đọc đơn vị từ mô tả không tin được nữa - xem `dvt_ncc_cua_dong`.
GIOI_HAN_TEN = 140


def dvt_ncc_cua_dong(mo_ta, uom_dong, ten_ncc=None, dvt_o=None):
	"""Đơn vị nhà cung cấp GHI trên dòng hoá đơn. THUẦN.

	Đọc trong mô tả trước. Không có thì lấy ô đơn vị của dòng, TRỪ "Nos":
	dòng trống mã lấy "Nos" làm đơn vị lót khi hoá đơn gốc không ghi đơn vị
	(minvoice_chung_tu._dong_pi). Codex #358: lấy nhầm "Nos" làm đơn vị nhà
	cung cấp thì máy hỏi "1 Nos bằng bao nhiêu Gram" rồi ghi vĩnh viễn một
	quy đổi bịa vào Món. Đơn vị gốc thật là "Nos" thì mô tả có "(Nos)".
	Trả rỗng nghĩa là nhà cung cấp không ghi đơn vị: gắn theo đơn vị kho hệ
	số 1, không khai quy đổi nào."""
	# Ô riêng do máy ghi lúc dựng phiếu là NGUỒN DUY NHẤT khi có. Chỉ dòng
	# dựng trước v518 mới không có ô này, lúc đó mới phải đọc mò.
	o = str(dvt_o or "").strip()
	if o:
		return "" if o == KHONG_GHI else o
	s = str(mo_ta or "").strip()
	ten = str(ten_ncc or "").strip()
	# Codex #358 vòng 25: tên lưu dài ĐÚNG BẰNG sức chứa của ô là tên đụng
	# trần, không có cách nào biết nhà cung cấp còn ghi thêm gì phía sau. Tên
	# 140 ký tự rồi mới tới "(500g)" thì cắt tiền tố xong còn đúng "(500g)",
	# trông y như một đơn vị mà thật ra là đuôi tên. Chưa chắc thì coi như
	# chưa biết đơn vị, để người chốt.
	dung_tran = len(ten) >= GIOI_HAN_TEN
	# Codex #358: TÊN HÀNG của nhà cung cấp cũng có thể kết thúc bằng ngoặc
	# ("Hạt dẻ (500g)"). Mô tả dựng theo khuôn "<tên hàng>...( <đơn vị> )",
	# nên cắt đúng phần tên hàng ra rồi mới đọc ngoặc cuối: còn lại rỗng
	# nghĩa là hoá đơn KHÔNG ghi đơn vị, không được lấy "500g" làm đơn vị
	# rồi ghi vĩnh viễn một quy đổi bịa vào Món.
	if dung_tran:
		# Không đọc mô tả nữa, nhưng ô `uom` của dòng (nếu là đơn vị thật,
		# không phải đơn vị lót) vẫn là một câu trả lời rõ ràng (Codex #358
		# vòng 26), nên vẫn để phép lùi bên dưới chạy.
		dvt = ""
	elif ten and s.startswith(ten):
		con = s[len(ten):].strip()
		# Khối lời đoán "[Máy đoán ...]" do máy ghi, không phải tên hàng.
		if con.startswith("["):
			j = con.find("]")
			con = con[j + 1:].strip() if j >= 0 else con
		# Codex #358 vòng 24: cắt tên xong thì phần còn lại phải ĐÚNG là nhóm
		# ngoặc đơn vị. Ô `ten_hang_ncc` chỉ chứa 140 ký tự đầu, nên tên nhà
		# cung cấp dài hơn thế bị cắt cụt: phần còn lại vẫn là ĐUÔI TÊN chứ
		# không phải đơn vị. Đọc "(500g)" trong cái đuôi đó rồi hỏi "1 500g
		# bằng bao nhiêu Gram" là ghi vĩnh viễn một quy đổi bịa vào Món.
		dvt = dvt_tren_hoa_don(con) if con.startswith("(") else ""
	else:
		dvt = dvt_tren_hoa_don(s)
	if dvt:
		return dvt
	raw = str(uom_dong or "").strip()
	return "" if raw in (DVT_LOT, DVT_LOT_LE) else raw


def chan_hang_kho_khong_dvt(dvt_ncc, la_hang_kho):
	"""Hàng tồn kho mà hoá đơn gốc KHÔNG ghi đơn vị thì không gắn được. THUẦN.

	Codex #358: lấy đơn vị kho hệ số 1 cho dòng như vậy là biến một gói
	không rõ lượng thành một đơn vị kho, đúng cái mà
	`minvoice_chung_tu.dich_vu_khong_ghi_don_vi` chỉ mở cho hàng KHÔNG quản
	lý tồn kho. Dịch vụ thì vẫn lấy đơn vị của Món, hệ số 1, như cũ."""
	return not str(dvt_ncc or "").strip() and bool(int(la_hang_kho or 0))


def cach_go_thieu_dvt(cua_nguon, dvt_khai, he_so):
	"""Dòng hàng kho mà hoá đơn gốc không ghi đơn vị thì gỡ bằng đường nào. THUẦN.

	  "khai"  người đã gõ đơn vị nhà cung cấp và hệ số - ghi vào Món rồi gắn.
	  "nguon" chưa gõ, mà cửa "Sửa mã theo hóa đơn gốc" còn mở - sang đó lấy
	          lượng thật của bản gốc, chuẩn hơn vì không ai phải nhớ.
	  "hoi"   cửa nguồn đóng - hỏi người đơn vị và hệ số ngay tại chỗ.

	Codex #358 vòng 19: tờ TRẢ HÀNG không đi được cửa nguồn
	(`sua_ma_hoa_don.lua_chon` trả `co_nguon` sai cho mọi tờ `is_return`),
	nên mời sang đó là đường cụt. Đường hỏi người mở cho MỌI tờ, vì vậy
	không tờ nào còn kẹt.
	"""
	import math
	if str(dvt_khai or "").strip():
		try:
			hs = float(he_so)
		except (TypeError, ValueError):
			hs = 0.0
		if math.isfinite(hs) and hs > 0:
			return "khai"
	return "nguon" if cua_nguon else "hoi"


def dong_may_doan_chua_chot(dong):
	"""Các dòng còn mang lời đoán của máy mà người chưa chốt Món. THUẦN.

	Trả danh sách (idx, Món máy đoán). Codex #358 P1: dòng trống mã mà ERPNext
	vẫn cho ghi sổ như một dòng dịch vụ; dòng máy đoán ra Món nhưng chưa
	biết quy đổi thì phải chờ người chốt Món và hệ số rồi mới ghi sổ.
	Chỉ bắt dòng có lời đoán: dòng trống mã kiểu cũ (phí, dịch vụ không map)
	vẫn đi như trước, ngày 22/09/2026 có 239 tờ đã ghi sổ theo đường đó."""
	ra = []
	for d in dong or []:
		d = d or {}
		# Ô RIÊNG là dấu duy nhất còn giá trị: máy xoá nó khi người chốt Món
		# qua cửa gắn Món (gan_ma_hang) hoặc cửa sửa theo hoá đơn gốc, hai
		# cửa đó mới biết quy đổi thật. Gõ thẳng mã vào ô Mã hàng trên lưới
		# Desk KHÔNG xoá dấu, nên dòng vẫn chờ chốt: hệ số lúc đó còn là 1
		# (Codex #358), tức là đoán lượng nhập.
		mon = str(d.get("vgb_mon_may_doan") or "").strip()
		if mon:
			ra.append((cint_thuan(d.get("idx")), mon))
			continue
		if str(d.get("item_code") or "").strip():
			continue
		# Đường lui cho dòng dựng trước v518: lúc đó lời đoán chỉ nằm ở mô tả.
		mon = mon_may_doan(d.get("description"))
		if mon:
			ra.append((cint_thuan(d.get("idx")), mon))
	return ra


def cint_thuan(x):
	try:
		return int(float(x or 0))
	except (TypeError, ValueError):
		return 0


DVT_LOT = "Nos"   # đơn vị lót của dòng trống mã, không phải đơn vị nhà cung cấp
# Đơn vị lót khi số lượng lẻ (2,5). "Nos" bắt số nguyên, nên dòng trống mã
# 2,5 kg mà đơn vị gốc chưa có trong danh mục thì cả tờ không dựng được và
# bị thử lại mỗi 15 phút (tờ ngày 26/02/2026 thử 1.943 lần, anh Việt
# 29/09/2026: "sửa ngay đi không lại kẹt luồng đồng bộ"). Máy tự tạo đơn
# vị này, cho phép số lẻ, và nó cũng chỉ là đơn vị lót như "Nos".
DVT_LOT_LE = "Đơn vị lẻ"


def la_so_le(sl):
	"""Số lượng có phần lẻ không. THUẦN."""
	try:
		v = float(sl or 0)
	except (TypeError, ValueError):
		return False
	return abs(v - round(v)) > 1e-9


def dvt_lot_cho(sl, uom, bat_nguyen):
	"""Đơn vị ghi lên dòng trống mã. THUẦN.

	uom: đơn vị trong danh mục trùng tên đơn vị nhà cung cấp (có thể rỗng).
	bat_nguyen(u): đơn vị u có bắt số nguyên không. Số lượng lẻ mà đơn vị
	đang chọn bắt số nguyên thì dùng đơn vị lót lẻ, không làm hỏng cả tờ."""
	u = str(uom or "").strip() or DVT_LOT
	if la_so_le(sl) and bat_nguyen(u):
		return DVT_LOT_LE
	return u
KHONG_GHI = "(không ghi)"   # hoá đơn gốc để trống ô đơn vị


def mon_may_doan(mo_ta):
	"""Mã Món máy đã đoán và ghi lên mô tả dòng lúc dựng phiếu. THUẦN.
	'' nếu không có. Khớp đúng khuôn minvoice_chung_tu.mo_ta_dong ghi ra."""
	s = str(mo_ta or "")
	i = s.find("[Máy đoán Món ")
	if i < 0:
		return ""
	ma = s[i + len("[Máy đoán Món "):].split(",", 1)[0].strip()
	return ma if ma and " " not in ma else ""


import unicodedata
import frappe
from frappe.utils import flt


def dvt_tren_hoa_don(mo_ta):
	"""Doc lai don vi goc nha cung cap ghi, neu con dau vet trong mo ta.

	Ban ghi hoa don dien tu dinh don vi vao cuoi mo ta trong ngoac don.
	Doc duoc thi noi ro cho nguoi ta, khong doc duoc thi thoi, KHONG doan.
	"""
	s = str(mo_ta or "").strip()
	if not s.endswith(")"):
		return ""
	i = s.rfind("(")
	if i < 0:
		return ""
	trong = s[i + 1 : -1].strip()
	if not trong or len(trong) > 20 or "(" in trong:
		return ""
	return trong


def he_so_cua_mon(item_code, dvt):
	"""He so quy doi cua mot don vi tren mot mon. 0 neu mon khong khai."""
	if not item_code or not dvt:
		return 0.0
	v = frappe.db.get_value(
		"UOM Conversion Detail", {"parent": item_code, "uom": dvt}, "conversion_factor"
	)
	return flt(v)
