# -*- coding: utf-8 -*-
"""Kế hoạch sản xuất trong ngày, dựng trên Production Plan của ERPNext.

Anh Việt giao 28/08/2026: nút "Lập kế hoạch sản xuất" trong phân hệ Sản
xuất, ghi chú "tính toán nguyên vật liệu, bán thành phẩm, thành phẩm sản
xuất trong ngày". Nửa đêm máy tự lập phiếu cho ngày hôm sau từ toàn bộ
phiếu yêu cầu sản xuất các bên đã gửi; 5h sáng bếp vào ca mở ra đọc rồi
chuẩn bị.

KHÔNG ĐẺ DOCTYPE MỚI, đây là điều kiện anh Việt đặt
---------------------------------------------------
Production Plan của ERPNext đã có sẵn đúng bốn thứ đề bài cần:

    material_requests    các YCSX được gom vào kế hoạch
    po_items             thành phẩm phải làm, kèm số đã có lệnh
    sub_assembly_items   BTP nổ ra theo từng cấp BOM, kèm tồn hiện tại
    mr_items             nguyên liệu mỗi kho bếp cần (v1026: nguyen_lieu_ke_hoach)

nên tệp này KHÔNG tính lại số thành phẩm, bán thành phẩm nào của ERPNext. Nó chỉ làm ba việc:
gom đúng danh sách YCSX vào phiếu, gọi đúng hàm của ERPNext, rồi dọn kết
quả ra thành hình cho app đọc. Riêng nguyên liệu cho kho bếp
thì ERPNext chỉ có phép "phải mua gì", nên đi đường riêng. Số còn lại vẫn là phép của ERPNext, nên
màn app và màn Desk luôn nói cùng một con số - đó là yêu cầu "luôn đồng bộ
giữa 2 bản".

MỘT PHIẾU MỖI NGÀY CHO CẢ TIỆM
------------------------------
Anh Việt chốt 28/08/2026. Tách theo bếp thì nguyên liệu dùng chung hai bếp
bị tính hai lần ở hai phiếu, và người đi lấy hàng ở kho tổng phải tự cộng.
Một phiếu thì máy cộng hộ, còn muốn xem riêng từng bếp thì lọc bằng chip.

VÌ SAO KHÔNG BẬT `skip_available_sub_assembly_item`
---------------------------------------------------
ERPNext có sẵn công tắc đó: bật lên thì món nào còn đủ tồn sẽ KHÔNG hiện
trong bảng BTP nữa. Nghe tiện mà nguy: bếp mở phiếu ra thấy thiếu vài dòng
so với hôm qua, không biết là do đủ hàng hay do máy sót. Và công tắc đó bắt
buộc phải chọn MỘT kho BTP cho cả phiếu, trong khi tiệm có hai bếp.

Nên ở đây giữ đủ mọi dòng, và đặt bốn cột cạnh nhau đúng như đề bài:

    cần theo BOM   ERPNext nổ ra, chưa trừ gì cả
    tồn đầu ngày   số ở kho lúc 0h, đọc từ sổ kho
    tồn hiện tại   số ngay lúc mở màn
    còn phải làm   cần trừ tồn hiện tại, không âm

Dòng nào đủ tồn thì mang chip "Đủ tồn" và số còn phải làm bằng 0. Bếp vẫn
nhìn thấy nó, vẫn biết vì sao không cần làm.

NGÀY CỦA PHIẾU ĐỌC THEO `schedule_date` CỦA YCSX
-------------------------------------------------
`get_pending_material_requests` của ERPNext lọc theo `transaction_date`,
tức NGÀY LẬP phiếu. Bếp cần ngược lại: ngày HẸN GIAO. Một phiếu lập hôm
nay hẹn ngày kia mà lọc theo ngày lập thì rơi vào kế hoạch sai ngày. Nên
danh sách YCSX ở đây tự chọn theo `schedule_date` rồi đổ thẳng vào bảng
`material_requests`, sau đó vẫn gọi `get_items()` của ERPNext để nổ.

Đơn quá hạn được kéo theo, có gắn dấu. Anh Việt chốt: một ngày bếp nghỉ mà
đơn rơi mất thì không ai biết.
"""

# ------------------------------------------------------------ phần thuần

TRANG_THAI_BO = ("Stopped", "Cancelled")

# Don qua han duoc keo sang ke hoach hom sau, nhung chi trong CUA SO nay.
#
# Anh Viet chot 28/08/2026 la gom don qua han, va do van la luat. Nhung do
# tren site that cung ngay: 233 phieu YCSX deu dang o trang thai Pending,
# phieu cu nhat tu 28/07, tuc mot thang khong phieu nao duoc dong. Ly do la
# bep lam banh xong nhung khong ra lenh san xuat noi nguoc ve phieu, nen
# ERPNext khong bao gio biet phieu da xong.
#
# Gom het mot thang do vao ke hoach ngay mai thi ke hoach dau tien da sai:
# bep se thay 230 phieu trong khi thuc te chi con vai phieu chua lam. Nen
# cua so mac dinh la HAI ngay - hom qua va hom kia, du de vot mot ngay bep
# nghi ma khong keo theo no cu ca thang.
#
# Phan cu hon cua so KHONG bi giau di: `ton_dong()` liet ke ra cho anh Viet
# doc. Sua du lieu cu la viec cua anh Viet, khong phai cua man hinh nay.
SO_NGAY_QUA_HAN = 2

# Chip trạng thái của một dòng cần làm.
MUC_DU = "du"
MUC_THIEU = "thieu"
MUC_MOT_PHAN = "mot_phan"
MUC_DA_CO_LENH = "da_co_lenh"
MUC_CHUA_BOM = "chua_bom"

TEN_MUC = {
	MUC_DU: "Đủ tồn",
	MUC_THIEU: "Phải làm",
	MUC_MOT_PHAN: "Thiếu một phần",
	MUC_DA_CO_LENH: "Đã có lệnh",
	MUC_CHUA_BOM: "Chưa có công thức",
}

MAU_MUC = {
	MUC_DU: "g",
	MUC_THIEU: "w",
	MUC_MOT_PHAN: "w",
	MUC_DA_CO_LENH: "n",
	MUC_CHUA_BOM: "r",
}


def _so(x):
	try:
		return float(x or 0)
	except (TypeError, ValueError):
		return 0.0


def con_phai_lam(can, ton, quan_ton=True):
	"""Cần bao nhiêu, còn tồn bao nhiêu, thì phải làm thêm bao nhiêu. THUẦN.

	Không bao giờ trả số âm: dư hàng không có nghĩa là làm âm mẻ.

	`quan_ton` sai nghĩa là món này KHÔNG quản tồn kho - nước máy, điện,
	đá lạnh chạy máy. Không quản tồn thì tồn luôn bằng không, mà bằng
	không thì phép trừ nào cũng ra thiếu. Xem `muc_cua`.
	"""
	if not quan_ton:
		return 0.0
	thieu = _so(can) - _so(ton)
	return thieu if thieu > 0 else 0.0


def con_lam_sau_lenh(can, ton, da_lenh, quan_ton=True):
	"""Còn phải làm SAU KHI trừ phần đã có lệnh. THUẦN.

	Ngày 03/09/2026 rà lại: ô "còn làm" trên thẻ kế hoạch chỉ trừ tồn mà
	không trừ số đã ra lệnh, nên tải lại trang là thẻ vẫn hiện đủ số và
	nút Tạo lệnh vẫn mở. Bấm lần hai là ra thêm một lệnh nữa cho cùng dòng.
	Số hiện ra phải là số THẬT SỰ còn thiếu lệnh, không thì nút nói dối.
	"""
	con = con_phai_lam(can, ton, quan_ton) - _so(da_lenh)
	return con if con > 0 else 0.0


def muc_cua(can, ton, da_co_lenh=0, co_bom=True, quan_ton=True):
	"""Chip trạng thái của một dòng. THUẦN.

	Thứ tự xét là có chủ ý. "Chưa có công thức" đứng TRƯỚC mọi thứ vì dòng
	đó máy không tính được gì cả, gắn chip "đủ tồn" lên nó là nói dối. "Đã
	có lệnh" đứng trên "phải làm" vì việc đã giao đi rồi, bếp bấm tạo lệnh
	lần nữa là ra hai lệnh cho một mẻ.

	MÓN KHÔNG QUẢN TỒN luôn là "đủ" (anh Việt 02/09/2026: *"món Nước, ml
	vẫn bị quản tồn và báo thiếu trong khi cái này là nước máy, không
	quản"*). Những món đó không có phiếu nhập, không có tồn kho, nên tồn
	đọc ra luôn bằng không và mọi mẻ bánh đều bị đánh dấu thiếu. Bếp nhìn
	chip đỏ giả mãi thành quen rồi bỏ qua cả lúc thiếu thật, đó mới là cái
	giá thật của lỗi này.
	"""
	if not co_bom:
		return MUC_CHUA_BOM
	if not quan_ton:
		return MUC_DU
	thieu = con_phai_lam(can, ton)
	if _so(da_co_lenh) > 0:
		if _so(da_co_lenh) + _so(ton) >= _so(can):
			return MUC_DA_CO_LENH
		return MUC_MOT_PHAN
	if thieu <= 0:
		return MUC_DU
	return MUC_THIEU


def gom_theo_ma(dong):
	"""Gom nhiều dòng cùng một mã thành một. THUẦN.

	Giữ lại danh sách nguồn để bếp còn biết số đó của điểm bán nào. Gom mà
	đánh mất nguồn thì lúc con số trông lạ không ai truy lại được.
	"""
	ra = {}
	for d in dong or []:
		ma = (d.get("ma") or "").strip()
		if not ma:
			continue
		o = ra.get(ma)
		if not o:
			o = ra[ma] = {"ma": ma, "ten": d.get("ten") or ma,
				"dvt": d.get("dvt") or "", "sl": 0.0, "nguon": []}
		o["sl"] += _so(d.get("sl"))
		nguon = (d.get("nguon") or "").strip()
		if nguon:
			cu = [x for x in o["nguon"] if x["ten"] == nguon]
			if cu:
				cu[0]["sl"] += _so(d.get("sl"))
			else:
				o["nguon"].append({"ten": nguon, "sl": _so(d.get("sl"))})
	return sorted(ra.values(), key=lambda x: x["ma"])


def gom_lenh_theo_mon(cac_lenh):
	"""Gộp các lệnh sản xuất cùng một món thành một thẻ cha. THUẦN.

	Anh Việt 30/08/2026: máy tạo ra 6 lệnh cho 6 phiếu YCSX gộp, "nhìn vào
	thì không rõ lệnh nào với lệnh nào là dùng cho phiếu YCSX, ngày cần
	bánh". Cách gỡ là hai lớp: thẻ cha gom theo MÓN cho dễ nhìn, mở ra thì
	thấy từng lệnh con kèm chip nối về phiếu yêu cầu và ngày cần.

	Món chỉ có ĐÚNG MỘT lệnh thì `gop` bằng 0: bếp bấm phát vào là hoàn
	thành luôn chứ không phải mở thêm một lớp cho một dòng duy nhất. Bớt
	một chạm cho phần lớn thẻ.

	Số của thẻ cha là TỔNG của các lệnh con, không phải số lớn nhất. Ngày
	cần của thẻ cha là ngày SỚM NHẤT trong đám con, vì đó là hạn thật sự.
	"""
	nhom, thu_tu = {}, []
	for l in cac_lenh or []:
		ma = (l.get("ma_mon") or "").strip()
		if not ma:
			continue
		o = nhom.get(ma)
		if not o:
			o = nhom[ma] = {"ma_mon": ma, "ten_mon": l.get("ten_mon") or ma,
				"anh": l.get("anh") or "", "dvt": l.get("dvt") or "",
				"bep": l.get("bep") or "", "so_can": 0.0, "so_da": 0.0,
				"ngay_can": "", "ycsx": [], "con": []}
			thu_tu.append(ma)
		if not o["anh"] and l.get("anh"):
			o["anh"] = l["anh"]
		if not o["bep"] and l.get("bep"):
			o["bep"] = l["bep"]
		o["so_can"] += _so(l.get("so_can"))
		o["so_da"] += _so(l.get("so_da"))
		nc = (l.get("ngay_can") or "").strip()
		if nc and (not o["ngay_can"] or nc < o["ngay_can"]):
			o["ngay_can"] = nc
		for y in (l.get("ycsx") or []):
			if y and y not in o["ycsx"]:
				o["ycsx"].append(y)
		o["con"].append(l)
	ra = []
	for ma in thu_tu:
		o = nhom[ma]
		o["so_lenh"] = len(o["con"])
		o["gop"] = 1 if len(o["con"]) > 1 else 0
		ra.append(o)
	return ra


def thieu_cua_lenh(cac_dong, ton, ty_le, khong_quan_ton=None):
	"""Nguyên liệu nào của một lệnh không đủ tồn. THUẦN.

	Anh Việt duyệt 31/08/2026: chip "Thiếu nguyên liệu" đọc được NGAY trên
	màn danh sách, để bếp không bấm hoàn thành rồi mới bị máy chặn.

	`cac_dong` là [{"ma", "can", "kho"}] của một lệnh, `ton` là bảng tra
	{(mã, kho): số}, `ty_le` là phần còn phải làm chia cho tổng số của
	lệnh. Trả về danh sách mã thiếu, theo đúng thứ tự dòng.

	Nhân theo TỶ LỆ CÒN LẠI chứ không lấy nguyên số cần của cả lệnh: lệnh
	làm được 8 trên 10 rồi thì chỉ còn cần nguyên liệu cho 2, mà báo thiếu
	theo số của cả 10 là báo động giả. Bếp nhìn chip đỏ mãi thành quen rồi
	bỏ qua cả lúc thiếu thật.
	"""
	ty_le = _so(ty_le)
	if ty_le <= 0:
		return []
	bo_qua = set(khong_quan_ton or ())
	ra = []
	for d in cac_dong or []:
		ma = (d.get("ma") or "").strip()
		if not ma:
			continue
		# Mon khong quan ton khong bao gio thieu. Xem `muc_cua`.
		if ma in bo_qua:
			continue
		can = _so(d.get("can")) * ty_le
		if can <= 0:
			continue
		co = _so(ton.get((ma, (d.get("kho") or "").strip())))
		if co < can - 0.0001:
			ra.append(ma)
	return ra


def chip_cua_lenh(l):
	"""Chữ trên các chip nối của một lệnh. THUẦN.

	Trả về danh sách chuỗi ngắn, app chỉ việc vẽ. Đặt ở phần thuần để câu
	chữ có ca kiểm canh: đổi "YCSX" thành cái khác là ca kiểm đỏ, chứ không
	phải đợi bếp mở màn ra mới thấy.
	"""
	ra = []
	for y in (l.get("ycsx") or [])[:3]:
		ra.append(str(y))
	du = len(l.get("ycsx") or []) - 3
	if du > 0:
		ra.append("và %d phiếu nữa" % du)
	if l.get("ngay_can"):
		ra.append("Cần %s" % _ngay_goc(l["ngay_can"]))
	if l.get("noi_giao"):
		ra.append(str(l["noi_giao"]))
	return ra


def _ngay_goc(v):
	"""2026-08-31 -> 31/08. Chuỗi rỗng hay lạ thì trả nguyên si."""
	v = str(v or "").strip()
	if len(v) >= 10 and v[4] == "-" and v[7] == "-":
		return "%s/%s" % (v[8:10], v[5:7])
	return v


def chon_bep(*ung_vien):
	"""Bếp của một dòng: lấy ứng viên đầu tiên có giá trị. THUẦN.

	Thứ tự tin cậy giảm dần, người gọi tự xếp: hồ sơ món trước, rồi bếp của
	món cha, rồi kho đang gắn, cuối cùng là chip bếp người dùng đang xem.
	Tách ra thành hàm riêng để kiểm được bằng dữ liệu dựng tay, và để chỗ
	nào cần đoán bếp cũng đoán theo đúng một luật.
	"""
	for x in ung_vien:
		x = (x or "").strip().lower()
		if x:
			return x
	return ""


def chia_so_luong(cac_con, tong):
	"""Chia số lượng muốn làm cho từng dòng phiếu yêu cầu. THUẦN.

	`cac_con` là số còn phải làm của từng dòng, theo đúng thứ tự. `tong` là
	số bếp gõ vào. Trả về (danh sách số cho từng dòng, phần dôi ra).

	Ba tình huống:
	  - Gõ đúng bằng tổng: mỗi dòng nhận đúng phần của nó.
	  - Gõ ÍT hơn: rót lần lượt từ dòng đầu tới khi hết số. Dòng chưa được
	    rót thì lần sau ra lệnh tiếp, phiếu yêu cầu của nó vẫn còn treo
	    đúng số cũ.
	  - Gõ NHIỀU hơn (bếp làm chẵn mẻ): mỗi dòng vẫn nhận đúng phần của nó,
	    phần dôi trả về riêng. Người gọi ra thêm MỘT lệnh cho phần dôi và
	    KHÔNG neo lệnh đó vào phiếu yêu cầu nào. Nhét phần dôi vào một
	    phiếu yêu cầu bất kỳ là làm sai số của điểm bán đó.
	"""
	cac_con = [_so(x) for x in (cac_con or [])]
	tong = _so(tong)
	if tong <= 0:
		return ([], 0.0)
	ra, con_lai = [], tong
	for c in cac_con:
		if con_lai <= 0:
			ra.append(0.0)
			continue
		phan = c if c <= con_lai else con_lai
		ra.append(phan)
		con_lai -= phan
	return (ra, con_lai if con_lai > 0 else 0.0)


def nhan_cong_thuc(sl_trong_bom, so_bom_lam_ra, so_can_lam):
	"""Một mẻ cần bao nhiêu nguyên liệu. THUẦN.

	Công thức khai "làm ra `so_bom_lam_ra` sản phẩm thì tốn `sl_trong_bom`
	nguyên liệu". Bếp cần làm `so_can_lam` thì nhân lên theo tỉ lệ.

	Công thức khai làm ra 0 sản phẩm là công thức hỏng, trả 0 chứ KHÔNG
	chia cho 0: một màn hình bếp không được phép nổ vì một dòng danh mục
	khai thiếu.
	"""
	mau = _so(so_bom_lam_ra)
	if mau <= 0:
		return 0.0
	return _so(sl_trong_bom) / mau * _so(so_can_lam)


def neo_nvl_theo_btp(nvl, btp, ma_cua_bom):
	"""Xổ nguyên liệu ra dưới đúng bán thành phẩm. PHÉP THUẦN.

	Trả về dict: tên dòng BTP -> danh sách dòng NVL.

	ERPNext có ô `sub_assembly_item_reference` để neo, NHƯNG nó chỉ điền ô
	đó trong `on_submit`. Phiếu của bếp nằm ở dạng NHÁP cho tới khi bấm
	Chốt, nên đọc ô đó trên phiếu nháp thì luôn rỗng. Đo trên site
	28/08/2026: 47 dòng nguyên liệu, 0 dòng có neo.

	Nên ở đây TỰ ĐỐI CHIẾU, theo hai bước:
	  1. Dòng nguyên liệu ghi nó thuộc MÓN nào ở ô `main_item_code`. Đó là
	     mã thành phẩm, KHÔNG phải mã bán thành phẩm. Lấy các dòng BTP có
	     `parent_item_code` bằng đúng món đó.
	  2. Trong số đó, chọn dòng BTP nào có công thức (`bom_no`) thật sự
	     chứa mã nguyên liệu này.

	`ma_cua_bom` là dict: tên công thức -> tập mã nguyên liệu trong đó.

	ĐỪNG neo bằng cặp (`main_item_code`, `from_bom`) như bản v346. Hai ô đó
	đều nói về THÀNH PHẨM: `from_bom` là công thức của thành phẩm, không
	bao giờ trùng `bom_no` của bán thành phẩm, nên không dòng nào neo được.
	Đã đo trên site 29/08/2026: 0 trên 47 dòng.

	Một nguyên liệu nằm trong hai công thức BTP của cùng một món thì neo
	vào CẢ HAI. Đây chỉ là danh sách xổ ra để bếp nhìn, không phải số để
	cộng; bảng tổng nguyên liệu vẫn là bảng phẳng ở tab riêng.
	"""
	btp_cua_mon = {}
	for b in btp:
		mon = (b.get("parent_item_code") or "").strip()
		if mon:
			btp_cua_mon.setdefault(mon, []).append(b)

	ra = {}
	for x in nvl:
		san = (x.get("sub_assembly_item_reference") or "").strip()
		if san:
			ra.setdefault(san, []).append(x)
			continue
		ma = (x.get("item_code") or "").strip()
		mon = (x.get("main_item_code") or "").strip()
		if not ma or not mon:
			continue
		for b in btp_cua_mon.get(mon, []):
			cong_thuc = (b.get("bom_no") or "").strip()
			if not cong_thuc:
				continue
			if ma in (ma_cua_bom.get(cong_thuc) or ()):
				ra.setdefault(b.get("name"), []).append(x)
	return ra


def cau_tom_tat(so_tp, so_btp, so_nvl, so_ycsx, so_thieu):
	"""Một câu nói gọn cả phiếu, đặt trên đầu màn hình. THUẦN."""
	if not so_ycsx:
		return ("Chưa có phiếu yêu cầu sản xuất nào cho ngày này. "
			"Kế hoạch trống là đúng, không phải máy sót.")
	cau = ("Gom %d phiếu yêu cầu: %d thành phẩm, %d bán thành phẩm, %d nguyên liệu."
		% (so_ycsx, so_tp, so_btp, so_nvl))
	if so_thieu:
		cau += " Còn %d mã thiếu nguyên liệu ở kho bếp." % so_thieu
	return cau


# ------------------------------------------------------- phần cần Frappe


import frappe
from frappe.utils import add_days, cint, flt, getdate, nowdate, nowtime

from vagabond import kho_san_xuat as ksx
from vagabond import ton_chang as tc

QUYEN_XEM = ("System Manager", "Manufacturing Manager", "Manufacturing User",
	"Bếp phó", "Giám đốc", "AP Giám đốc")
QUYEN_SUA = ("System Manager", "Manufacturing Manager", "Giám đốc", "AP Giám đốc")

# Vai được nhận thông báo 5h sáng.
VAI_NHAC = ("Manufacturing Manager", "Bếp phó")

TRUONG_MOI = {"Production Plan": [
	{
		"fieldname": "vgb_ngay_bep", "label": "Ngày bếp làm",
		"fieldtype": "Date", "insert_after": "posting_date",
		"read_only": 1, "no_copy": 1,
		"description": "Ngày mà bếp thực sự làm mẻ này. Đọc từ ngày hẹn giao "
			"của các phiếu yêu cầu sản xuất, không phải ngày lập phiếu.",
	},
	{
		"fieldname": "vgb_tu_dong", "label": "Máy tự lập",
		"fieldtype": "Check", "insert_after": "vgb_ngay_bep",
		"read_only": 1, "no_copy": 1,
		"description": "Phiếu do nhịp nửa đêm tự lập, không phải người bấm.",
	},
	{
		"fieldname": "vgb_qua_han", "label": "Số phiếu quá hạn gom vào",
		"fieldtype": "Int", "insert_after": "vgb_tu_dong",
		"read_only": 1, "no_copy": 1,
		"description": "Bao nhiêu phiếu yêu cầu hẹn ngày cũ mà bếp chưa làm "
			"xong, được kéo sang kế hoạch này.",
	},
]}


def _chan(quyen=QUYEN_XEM):
	if not set(frappe.get_roles()) & set(quyen):
		frappe.throw("Bạn chưa được cấp quyền xem kế hoạch sản xuất.")


def _cong_ty():
	return frappe.defaults.get_user_default("Company") or frappe.db.get_value(
		"Company", {"name": ["!=", ""]}, "name")


def ngay_mai(hom_nay=None):
	"""Ngày kế hoạch mặc định: hôm sau ngày đang đứng."""
	return getdate(add_days(getdate(hom_nay or nowdate()), 1))


# ---------------------------------------------------- chọn YCSX cho phiếu


def ycsx_can_lam(ngay, gom_qua_han=1, cong_ty=None, so_ngay=None):
	"""Các phiếu YCSX phải nằm trong kế hoạch của ngày này.

	Lọc theo `schedule_date` chứ không phải `transaction_date`, xem lý do ở
	đầu tệp. Chỉ lấy dòng còn dư (`qty > ordered_qty`): phần đã ra lệnh sản
	xuất rồi thì không gom lại, không thì bếp làm gấp đôi.
	"""
	ngay = getdate(ngay)
	cong_ty = cong_ty or _cong_ty()
	so_ngay = cint(so_ngay) if so_ngay is not None else SO_NGAY_QUA_HAN
	som_nhat = add_days(ngay, -so_ngay) if cint(gom_qua_han) else ngay
	dieu = ["mr.material_request_type = 'Manufacture'", "mr.docstatus = 1",
		"mr.status not in ('Stopped', 'Cancelled')", "mr.company = %(cong_ty)s",
		"mri.qty > ifnull(mri.ordered_qty, 0)",
		"mri.schedule_date <= %(ngay)s", "mri.schedule_date >= %(som_nhat)s"]
	ds = frappe.db.sql("""
		select mr.name, mr.transaction_date, mri.schedule_date, mri.item_code,
			mri.item_name, mri.qty - ifnull(mri.ordered_qty, 0) as con_lai,
			mri.uom, mri.warehouse
		from `tabMaterial Request Item` mri
		join `tabMaterial Request` mr on mr.name = mri.parent
		where %s
		order by mri.schedule_date asc, mr.name asc
	""" % " and ".join(dieu),
		{"ngay": ngay, "som_nhat": som_nhat, "cong_ty": cong_ty}, as_dict=True)
	for d in ds:
		d["qua_han"] = 1 if getdate(d.schedule_date) < ngay else 0
	return ds


def _phieu_cua_ngay(ngay, cong_ty=None):
	"""Phiếu kế hoạch còn hiệu lực của một ngày, nếu đã có."""
	loc_doc = {"vgb_ngay_bep": getdate(ngay), **({"company": cong_ty} if cong_ty is not None else {}), "docstatus": ["<", 2]}
	return frappe.db.get_value("Production Plan", loc_doc, "name")


# ------------------------------------------------------------ lập phiếu


def _dung_phieu(ngay, ds_ycsx, cong_ty):
	"""Dựng đối tượng Production Plan và để ERPNext nổ. KHÔNG lưu.

	VÌ SAO `combine_items` PHẢI TẮT KHI NGUỒN LÀ PHIẾU YÊU CẦU SẢN XUẤT
	------------------------------------------------------------------
	Ô "Gộp món" của ERPNext chỉ chạy đúng khi nguồn là Đơn bán. Bật nó với
	nguồn là Phiếu yêu cầu sản xuất thì hỏng hai chỗ, đọc trong
	`production_plan.add_items`:

	1. Nó nhét TÊN PHIẾU YÊU CẦU vào ô `sales_order` của bảng tham chiếu,
	   mà ô đó là ô Link trỏ sang doctype Đơn bán. Lưu phiếu là Frappe từ
	   chối ngay: "Không tìm thấy Dòng #1: Tham chiếu đơn bán:
	   YCSX-2026-00150". Anh Việt gặp đúng câu này khi bấm Lập kế hoạch
	   ngày 28/08/2026.

	2. Nguy hơn cái trên và không ai thấy: đoạn cuối `add_items` gán số
	   lượng ĐÃ GỘP cho TỪNG dòng, chứ không xoá bớt dòng:

	       for po_item in self.po_items:
	           po_item.planned_qty = refs[po_item.bom_no]["qty"]

	   Ba điểm bán cùng đặt 10 cái bánh X thì ra ba dòng, mỗi dòng 30, tổng
	   90. Bếp làm gấp ba. Với nguồn Đơn bán thì màn Desk gọi tiếp
	   `combine_so_items()` để dồn ba dòng thành một, còn nguồn Phiếu yêu
	   cầu KHÔNG có bước đó.

	Nên ở đây tắt hẳn. Mỗi dòng phiếu yêu cầu thành một dòng riêng, số lượng
	đúng của điểm bán đó, và mỗi dòng giữ được tên phiếu yêu cầu gốc - bếp
	nhìn ra ngay món này của bên nào đặt.

	Phần GỘP thật sự cần thì vẫn còn: `combine_sub_items` gộp bán thành phẩm
	và nguyên liệu của cả phiếu lại, mà đó mới là con số bếp đi lấy hàng.
	"""
	doc = frappe.new_doc("Production Plan")
	doc.company = cong_ty
	doc.posting_date = nowdate()
	doc.vgb_ngay_bep = getdate(ngay)
	doc.get_items_from = "Material Request"
	# combine_items PHAI TAT khi nguon la Material Request. Xem ghi chu dai
	# ngay duoi day.
	doc.combine_items = 0
	doc.combine_sub_items = 1
	# KHÔNG bật skip_available_sub_assembly_item, xem lý do ở đầu tệp.
	doc.skip_available_sub_assembly_item = 0
	ten_mr, qua_han = [], 0
	for d in ds_ycsx:
		if d.name in ten_mr:
			continue
		ten_mr.append(d.name)
		if cint(d.get("qua_han")):
			qua_han += 1
	doc.vgb_qua_han = qua_han
	for ten in ten_mr:
		doc.append("material_requests", {
			"material_request": ten,
			"material_request_date": frappe.db.get_value(
				"Material Request", ten, "transaction_date"),
		})
	_nap_dong_yc(doc)
	# v1133: một mã đã ngừng trên phiếu yêu cầu cũ làm hỏng cả phiếu kế hoạch (sau khi gộp mã sỉ).
	doc.flags.vgb_ma_ngung = _sua_ma_ngung(doc)
	# Ngày bắt đầu dự kiến của từng dòng là ngày bếp làm, không phải hôm nay.
	for d in doc.po_items:
		d.planned_start_date = getdate(ngay)
	if doc.po_items:
		doc.get_sub_assembly_items()
	# Hang rao thu hai cho loi 1 o tren. `combine_items` dang tat nen bang
	# nay le ra phai rong; don lai phong khi ban ERPNext sau doi cach lam.
	# Mot dong thua o day la ca phieu khong luu duoc.
	doc.set("prod_plan_references", [])
	return doc


def _nap_dong_yc(doc):
	"""`get_items()` của ERPNext, chịu được mã đã ngừng trên phiếu yêu cầu cũ.

	add_items hỏi chi tiết món bằng get_item_details(throw=False); mã đã tắt thì hàm đó trả dict rỗng
	thường, dòng phiếu yêu cầu không có mô tả là nổ AttributeError trước cả khi lưu (bench v1133). Bọc
	thành frappe._dict để dòng đó vẫn vào bảng với đơn vị tính trống, rồi _sua_ma_ngung xử lý."""
	from erpnext.manufacturing.doctype.production_plan import production_plan as pp

	goc = pp.get_item_details

	def chi_tiet(*a, **k):
		return frappe._dict(goc(*a, **k) or {})
	pp.get_item_details = chi_tiet
	try:
		doc.get_items()
	finally:
		pp.get_item_details = goc


def chon_ma_thay(ma_ngung, anh_xa, mon_moi):
	"""Mã đã ngừng trên phiếu yêu cầu cũ thì làm gì. Phép thuần.

	`anh_xa`: {mã cũ: mã thay} (Anh Xa Ma Si đang áp dụng, như đơn Pancake về hoá đơn);
	`mon_moi`: {mã: {"stock_uom", "bom", "description"}} của mã đang dùng, có công thức chạy.
	Trả {mã ngừng: (mã thay hoặc None, câu lý do)}: có mã thay dùng được thì đổi dòng sang mã thay
	(cùng công thức, chỉ đổi mã: anh Việt chốt 17/12 bánh sỉ chung công thức bánh lẻ), không thì bỏ RIÊNG
	dòng đó, các dòng khác của phiếu vẫn lập được.
	"""
	ra = {}
	for ma in sorted(ma_ngung):
		moi = anh_xa.get(ma)
		if moi and moi != ma and (mon_moi.get(moi) or {}).get("stock_uom") and (mon_moi.get(moi) or {}).get("bom"):
			ra[ma] = (moi, "%s đã gộp vào %s" % (ma, moi))
		elif moi and moi != ma:
			ra[ma] = (None, "%s đã gộp vào %s nhưng %s chưa có công thức chạy" % (ma, moi, moi))
		else:
			ra[ma] = (None, "%s đã ngừng dùng, không có mã thay" % ma)
	return ra


def _sua_ma_ngung(doc):
	"""Dòng thành phẩm mang mã đã ngừng (ERPNext để trống đơn vị tính, công thức: lưu phiếu là hỏng cả phiếu).

	Đổi sang mã thay theo Anh Xa Ma Si, giữ nguyên tham chiếu dòng phiếu yêu cầu (lệnh sản xuất ra từ dòng
	này vẫn trừ đúng phần còn phải làm của dòng phiếu đó); không có mã thay thì bỏ riêng dòng. Trả
	{"doi": [câu], "bo": [câu]} để ghi lên phiếu và câu trả lời. Không sửa phiếu yêu cầu cũ."""
	ma = sorted({d.item_code for d in (doc.po_items or []) if d.item_code})
	if not ma:
		return {"doi": [], "bo": []}
	ngung = set(frappe.get_all("Item", filters={"name": ["in", ma], "disabled": 1}, pluck="name"))
	ngung |= {d.item_code for d in doc.po_items if d.item_code and not d.get("stock_uom")}
	if not ngung:
		return {"doi": [], "bo": []}
	from vagabond.vagabond.doctype.anh_xa_ma_si.anh_xa_ma_si import bang_anh_xa

	anh_xa = {k: v for k, v in bang_anh_xa().items() if k in ngung}
	mon_moi = {}
	for m in frappe.get_all("Item", filters={"name": ["in", sorted(set(anh_xa.values())) or ["__khong__"]],
			"disabled": 0}, fields=["name", "stock_uom", "description", "default_bom"]):
		bom = m.default_bom if m.default_bom and frappe.db.get_value(
			"BOM", {"name": m.default_bom, "is_active": 1, "docstatus": 1}, "name") else frappe.db.get_value(
			"BOM", {"item": m.name, "is_active": 1, "is_default": 1, "docstatus": 1}, "name")
		mon_moi[m.name] = {"stock_uom": m.stock_uom, "bom": bom, "description": m.description}
	quyet = chon_ma_thay(ngung, anh_xa, mon_moi)
	ghi, giu = {"doi": [], "bo": []}, []
	for d in doc.po_items:
		if d.item_code not in quyet:
			giu.append(d)
			continue
		moi, ly_do = quyet[d.item_code]
		cau = "%s (phiếu %s)" % (ly_do, d.get("material_request") or "?")
		if moi:
			m = mon_moi[moi]
			d.item_code, d.stock_uom, d.bom_no = moi, m["stock_uom"], m["bom"]
			d.description = m["description"] or d.description
			giu.append(d)
			ghi["doi"].append(cau)
		else:
			ghi["bo"].append(cau)
	for i, d in enumerate(giu, 1):
		d.idx = i
	doc.set("po_items", giu)
	return ghi


def cau_ma_ngung(ghi):
	"""Câu báo cho bếp và cho người bấm: dòng nào đổi mã, dòng nào bỏ. Phép thuần."""
	ghi = ghi or {}
	phan = []
	if ghi.get("doi"):
		phan.append("Đổi %d dòng mã cũ sang mã đang dùng: %s." % (len(ghi["doi"]), "; ".join(ghi["doi"])))
	if ghi.get("bo"):
		phan.append("Bỏ %d dòng mã đã ngừng, cửa hàng đặt lại bằng mã đang dùng nếu vẫn cần: %s."
			% (len(ghi["bo"]), "; ".join(ghi["bo"])))
	return " ".join(phan)


def _nap_nvl(doc):
	"""Đổ bảng nguyên liệu mr_items: số cần theo từng kho bếp (nguyen_lieu_ke_hoach).

	Hỏng bảng nguyên liệu thì phiếu vẫn còn thành phẩm và bán thành phẩm để bếp
	làm việc, mất cả phiếu mới là hỏng.
	"""
	from vagabond import nguyen_lieu_ke_hoach

	try:
		nguyen_lieu_ke_hoach.nap_bang(doc)
	except Exception:
		doc.set("mr_items", [])
		frappe.log_error(frappe.get_traceback(), "ke_hoach_sx: nap nguyen lieu")


@frappe.whitelist()
def lap(ngay=None, chay_that=0, gom_qua_han=1):
	"""Lập phiếu kế hoạch cho một ngày. Chạy thử là mặc định.

	Gọi trống là chỉ ĐỌC và trả về kế hoạch sẽ ra sao. Phải truyền
	`chay_that=1` mới ghi xuống hệ.

	Đã có phiếu còn hiệu lực cho ngày đó thì KHÔNG lập nữa, trả lại phiếu cũ.
	Nhịp nửa đêm và người bấm tay dùng chung hàm này, nên chỗ chặn trùng phải
	nằm ở đây chứ không nằm ở nhịp.
	"""
	_chan(QUYEN_SUA)
	chay_that = cint(chay_that)
	ngay = getdate(ngay) if ngay else ngay_mai()
	cong_ty = _cong_ty()

	da_co = _phieu_cua_ngay(ngay)
	if da_co:
		return {"ok": 1, "da_co": 1, "ten": da_co, "ngay": str(ngay),
			"ghi_chu": "Ngày %s đã có phiếu kế hoạch %s rồi, không lập thêm."
				% (ngay.strftime("%d/%m/%Y"), da_co)}

	ds = ycsx_can_lam(ngay, gom_qua_han, cong_ty)
	if not ds:
		return {"ok": 0, "ten": "", "ngay": str(ngay), "so_ycsx": 0,
			"ghi_chu": "Không có phiếu yêu cầu sản xuất nào hẹn ngày %s, "
				"nên chưa lập kế hoạch." % ngay.strftime("%d/%m/%Y")}

	doc = _dung_phieu(ngay, ds, cong_ty)
	_nap_nvl(doc)
	ma_ngung = cau_ma_ngung(doc.flags.get("vgb_ma_ngung"))
	ke = {
		"ngay": str(ngay), "so_ycsx": len({d.name for d in ds}),
		"so_tp": len(doc.po_items or []),
		"so_btp": len(doc.sub_assembly_items or []),
		"so_nvl": len(doc.mr_items or []),
		"qua_han": cint(doc.vgb_qua_han),
		"chay_that": chay_that,
		"ma_ngung": ma_ngung,
	}
	if not chay_that:
		ke["ok"] = 0
		ke["ghi_chu"] = ("Chạy thử, chưa ghi gì. Sẽ lập phiếu cho ngày %s: "
			"%d thành phẩm, %d bán thành phẩm, %d nguyên liệu."
			% (ngay.strftime("%d/%m/%Y"), ke["so_tp"], ke["so_btp"], ke["so_nvl"]))
		if ma_ngung:
			ke["ghi_chu"] += " " + ma_ngung
		return ke

	if not doc.po_items:
		ke["ok"] = 0
		ke["ghi_chu"] = ("Các phiếu yêu cầu ngày %s không có mã nào đang có "
			"công thức chạy, nên chưa lập được kế hoạch. Kiểm lại công thức "
			"của các mã đó." % ngay.strftime("%d/%m/%Y"))
		if ma_ngung:
			ke["ghi_chu"] += " " + ma_ngung
		return ke

	doc.vgb_tu_dong = cint(frappe.flags.get("vgb_ke_hoach_tu_dong") or 0)
	doc.flags.ignore_permissions = True
	doc.insert()
	if ma_ngung:
		doc.add_comment("Comment", ma_ngung)
	frappe.db.commit()
	ke["ok"] = 1
	ke["ten"] = doc.name
	ke["ghi_chu"] = ("Đã lập phiếu %s cho ngày %s ở dạng NHÁP. Bếp đọc xong "
		"bấm Chốt kế hoạch thì mới tạo được lệnh sản xuất."
		% (doc.name, ngay.strftime("%d/%m/%Y")))
	if ma_ngung:
		ke["ghi_chu"] += " " + ma_ngung
	return ke


def tu_lap_nua_dem():
	"""Nhịp 0h: lập sẵn kế hoạch cho ngày hôm nay (ngày vừa sang).

	Chạy lúc 00:00 nên "ngày mai" theo cách nói của anh Việt chính là NGÀY
	HÔM NAY theo đồng hồ máy. Đặt thẳng `nowdate()` chứ không cộng thêm một
	ngày, không thì bếp 5h sáng mở ra thấy kế hoạch của ngày kia.

	v646: anh tắt việc "Lệnh sản xuất từ kế hoạch" trong Cài đặt tự động hoá
	thì nhịp này không lập phiếu nữa (đọc cài đặt hỏng thì vẫn lập như cũ).
	"""
	from vagabond import viec_tu_dong

	if not viec_tu_dong.bat("lenh_tu_ke_hoach"):
		return
	try:
		frappe.flags.vgb_ke_hoach_tu_dong = 1
		frappe.set_user("Administrator")
		ra = lap(nowdate(), chay_that=1)
		frappe.logger().info("ke_hoach_sx: %s" % ra.get("ghi_chu"))
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ke_hoach_sx: nhip nua dem")
	finally:
		frappe.flags.vgb_ke_hoach_tu_dong = 0


def nhac_bep_sang():
	"""Nhịp 5h: rung điện thoại bếp trưởng khi kế hoạch đã sẵn.

	v604: anh Việt 18/10/2026 đưa tin nhắc việc nội bộ lên nhóm Zalo. Giữ chuông
	web cho bếp trưởng, thêm tin Zalo "Kế hoạch sản xuất hôm nay (05:00)". Chưa
	có nhóm Bếp thì bao_hoac_ghi_loi để lại Error Log, chuông web vẫn kêu."""
	try:
		from vagabond import thong_bao

		ten = _phieu_cua_ngay(nowdate())
		if not ten:
			return
		so_tp = frappe.db.count("Production Plan Item", {"parent": ten})
		so_btp = frappe.db.count("Production Plan Sub Assembly Item", {"parent": ten})
		than = ("%d món thành phẩm, %d bán thành phẩm cần làm hôm nay. "
			"Mở ra đọc rồi bấm Chốt kế hoạch." % (so_tp, so_btp))
		try:
			from vagabond import kenh_zalo

			kenh_zalo.bao_hoac_ghi_loi(
				"viec", "san_xuat", "Kế hoạch sản xuất hôm nay: %s" % ten, [than],
				link=frappe.utils.get_url("/lap-ke-hoach-san-xuat"), khoa="khsx-sang:%s" % ten,
				nguon=ten, ma_tin="bep_ke_hoach_sx")
			frappe.db.commit()
		except Exception:
			frappe.log_error(frappe.get_traceback(), "ke_hoach_sx: bao zalo bep sang")
		thong_bao.bao_cho_vai(list(VAI_NHAC), "Kế hoạch sản xuất hôm nay",
			than, duong_dan="/bep#lap-ke-hoach-san-xuat", tag="ke-hoach-sx")
	except Exception:
		frappe.log_error(frappe.get_traceback(), "ke_hoach_sx: nhac bep sang")


# ------------------------------------------------------------ đọc phiếu


def _kho_bep():
	"""Các kho lá của hai bếp, để đọc tồn. Kho đã tắt tự rơi ra."""
	return [k["kho"] for k in tc.kho_cua_bep(None)]


def _ton_hien_tai(cac_ma, cac_kho):
	"""Tồn ngay lúc này của từng mã, cộng qua các kho được hỏi."""
	if not cac_ma or not cac_kho:
		return {}
	ra = {}
	for i in range(0, len(cac_ma), 400):
		for b in frappe.get_all("Bin", filters={
			"item_code": ["in", cac_ma[i:i + 400]], "warehouse": ["in", cac_kho],
		}, fields=["item_code", "actual_qty"], limit_page_length=0):
			ra[b.item_code] = ra.get(b.item_code, 0.0) + flt(b.actual_qty)
	return ra


def _ton_dau_ngay(cac_ma, cac_kho, ngay):
	"""Tồn lúc 0h của ngày kế hoạch, đọc từ sổ kho.

	Lấy dòng sổ CUỐI CÙNG trước mốc 0h của từng cặp (mã, kho) rồi cộng lại.
	Không dùng `get_stock_balance` từng mã: 200 mã nhân 8 kho là 1.600 lần
	chạy vòng xuống cơ sở dữ liệu, màn hình sẽ treo.

	Ngày kế hoạch là hôm nay hoặc tương lai thì mốc 0h đã qua nên số này là
	số thật. Ngày tương lai xa thì nó bằng tồn hiện tại, và như vậy là đúng:
	chưa có bút toán nào giữa hai mốc.
	"""
	if not cac_ma or not cac_kho:
		return {}
	moc = "%s 00:00:00" % getdate(ngay)
	ra = {}
	for i in range(0, len(cac_ma), 300):
		lo = cac_ma[i:i + 300]
		try:
			ds = frappe.db.sql("""
				select x.item_code, x.qty_after_transaction
				from (
					select sle.item_code, sle.warehouse, sle.qty_after_transaction,
						row_number() over (
							partition by sle.item_code, sle.warehouse
							order by timestamp(sle.posting_date, sle.posting_time) desc,
								sle.creation desc
						) as thu_tu
					from `tabStock Ledger Entry` sle
					where sle.is_cancelled = 0
						and sle.item_code in %(ma)s
						and sle.warehouse in %(kho)s
						and timestamp(sle.posting_date, sle.posting_time) < %(moc)s
				) x
				where x.thu_tu = 1
			""", {"ma": lo, "kho": cac_kho, "moc": moc}, as_dict=True)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "ke_hoach_sx: ton dau ngay")
			return {}
		for d in ds:
			ra[d.item_code] = ra.get(d.item_code, 0.0) + flt(d.qty_after_transaction)
	return ra


def _ton_kho_goc(cac_ma):
	"""Tồn ở Kho tổng 307, nơi hàng mua về nằm trước khi chuyển sang bếp."""
	return _ton_hien_tai(cac_ma, [ksx.KHO_GOC])


def _chang_cua(cac_ma, cong_ty=None):
	"""Chặng đã gom của từng mã, đọc từ công thức đang chạy."""
	if not cac_ma:
		return {}
	ra = {}
	for i in range(0, len(cac_ma), 400):
		loc_doc = {
			**({"company": cong_ty} if cong_ty is not None else {}), "item": ["in", cac_ma[i:i + 400]], "docstatus": 1, "is_active": 1,
		}
		for b in frappe.get_all("BOM", filters=loc_doc, fields=["item", "custom_chang", "is_default"], limit_page_length=0):
			c = tc.chang_cua_nhan(b.get("custom_chang"))
			if not c:
				continue
			if b.item not in ra or cint(b.get("is_default")):
				ra[b.item] = c
	return ra


def _thanh_phan_bom(cac_bom):
	"""Từng công thức gồm những gì, kèm số lượng và số mẻ công thức làm ra.

	Trả dict: tên công thức -> {"so_ra": số sản phẩm một mẻ,
	"dong": [{ma, ten, dvt, sl}]}.

	Dùng cho việc XỔ RA danh sách nguyên liệu ngay trên thẻ món để bếp
	duyệt trước khi ra lệnh (anh Việt 30/08/2026). Đọc một lượt cho cả
	phiếu chứ không hỏi từng công thức.
	"""
	ra = {}
	cac_bom = sorted({b for b in (cac_bom or []) if b})
	if not cac_bom:
		return ra
	for i in range(0, len(cac_bom), 200):
		lo = cac_bom[i:i + 200]
		for b in frappe.get_all("BOM", filters={"name": ["in", lo]},
				fields=["name", "quantity"], limit_page_length=0):
			ra[b.name] = {"so_ra": flt(b.quantity) or 1.0, "dong": []}
		for d in frappe.get_all("BOM Item", filters={"parent": ["in", lo]},
				fields=["parent", "item_code", "item_name", "qty", "uom",
					"stock_uom", "stock_qty"],
				order_by="idx", limit_page_length=0):
			o = ra.get(d.parent)
			if o is None:
				continue
			o["dong"].append({
				"ma": d.item_code, "ten": d.item_name or d.item_code,
				"dvt": d.stock_uom or d.uom or "",
				"sl": flt(d.stock_qty) or flt(d.qty),
			})
	return ra


def _ma_cua_bom(cac_bom):
	"""Mỗi công thức chứa những mã nguyên liệu nào. Đọc một lượt, không
	hỏi từng công thức một."""
	ra = {}
	cac_bom = sorted({b for b in (cac_bom or []) if b})
	if not cac_bom:
		return ra
	for i in range(0, len(cac_bom), 200):
		for d in frappe.get_all("BOM Item", filters={
			"parent": ["in", cac_bom[i:i + 200]],
		}, fields=["parent", "item_code"], limit_page_length=0):
			ra.setdefault(d.parent, set()).add(d.item_code)
	return ra


def _ho_so_cua(cac_ma):
	"""{ma: {"anh", "ten", "quan_ton"}} cho một loạt mã, đọc một lượt.

	Ảnh: anh Việt 29/08/2026 *"chỗ tên món phải đi kèm ảnh món cho dễ nhận
	dạng, cái này phải làm ở backend"*. Nên ảnh đi cùng dòng dữ liệu chứ
	không để app tự đi hỏi thêm một vòng.

	TÊN đọc thẳng từ danh mục Hàng hoá chứ không lấy tên nằm sẵn trong dòng
	công thức. ERPNext chép tên món vào dòng công thức lúc thêm dòng và
	KHÔNG bao giờ chép lại, nên đổi tên món xong thì công thức cũ vẫn giữ
	tên cũ mãi mãi. Ngày 02/09/2026 anh Việt chụp màn Kế hoạch sản xuất
	hiện "Nước, ml" cho một món đã đổi tên thành "Nước, gram" từ lâu; đúng
	43 công thức đang giữ cái tên cũ đó.

	`quan_ton` là cờ hàng tồn kho của món. Món không quản tồn không bao giờ
	bị báo thiếu, xem `muc_cua`.
	"""
	ra = {}
	cac_ma = sorted({m for m in (cac_ma or []) if m})
	for i in range(0, len(cac_ma), 200):
		for d in frappe.get_all("Item", filters={
			"name": ["in", cac_ma[i:i + 200]]},
			fields=["name", "image", "item_name", "is_stock_item"],
			limit_page_length=0):
			ra[d["name"]] = {
				"anh": d.get("image") or "",
				"ten": d.get("item_name") or "",
				"quan_ton": bool(cint(d.get("is_stock_item"))),
			}
	return ra


def _anh_cua(cac_ma):
	"""Chỉ ảnh, giữ cho những chỗ gọi từ trước khỏi phải sửa."""
	return {m: o["anh"] for m, o in _ho_so_cua(cac_ma).items() if o["anh"]}


def _bep_cua_nhieu(cac_ma):
	"""Bếp phụ trách của từng món, đọc một lượt thay vì hỏi từng mã."""
	ra = {}
	cac_ma = sorted({m for m in (cac_ma or []) if m})
	for i in range(0, len(cac_ma), 200):
		for d in frappe.get_all("Item", filters={
			"name": ["in", cac_ma[i:i + 200]]},
			fields=["name", "custom_bep_phu_trach"], limit_page_length=0):
			b = (d.get("custom_bep_phu_trach") or "").strip().lower()
			if not b:
				continue
			if b in ksx.BEP:
				ra[d["name"]] = b
				continue
			for ma_bep, x in ksx.BEP.items():
				if x["ten"].lower() in b:
					ra[d["name"]] = ma_bep
					break
	return ra


def _kho_dich_cua(ma, bep, chang=None):
	"""Kho nhập thành phẩm của một món, theo luật kho của tiệm.

	KHÔNG dùng kho mặc định của ERPNext cho việc này. Kho mặc định là MỘT
	ô cho cả công ty, nên mọi lệnh đều nhập về cùng một kho: ngày 29/08/2026
	lệnh BTP nhập thẳng vào kho Nguyên liệu, sai chặng. Luật của tiệm cần
	hai dữ kiện là chặng của món và bếp nào làm, nên phải tính chứ không
	tra được từ một ô.
	"""
	if not ma or not bep:
		return ""
	try:
		kt, ten = ksx._ho_so_mon(ma)
		c = chang or ksx.chang_cua_mon(ma, ksx._co_btp_con(ma), kt, ten)
		_, _, dich = ksx.kho_cua_lenh(c, bep)
		if dich and frappe.db.exists("Warehouse", dich):
			return dich
	except Exception:
		frappe.log_error(frappe.get_traceback(), "vagabond: doan kho dich")
	return ""


def _cac_kho_chon():
	"""Danh sách kho cho bếp tự chọn khi ra lệnh.

	Anh Việt 29/08/2026: "lỡ có những món cả 2 kho đều dùng thì sao". Nên
	máy chỉ ĐOÁN kho rồi hiện ra, bếp đổi được sang kho bếp kia.
	"""
	ra = []
	for k in ksx.khai_cay_kho():
		ten = k.get("ten") if isinstance(k, dict) else k
		if ten and frappe.db.exists("Warehouse", ten) and not cint(
				frappe.db.get_value("Warehouse", ten, "disabled")):
			ra.append(ten)
	return sorted(set(ra))


def _bep_cua(ma, kho):
	"""Bếp của một dòng: ưu tiên hồ sơ món, không có thì đoán theo kho."""
	return ksx._bep_cua_mon(ma) or ksx.bep_cua_kho(kho or "") or ""


@frappe.whitelist()
def xem(ngay=None, ten=None):
	"""Toàn bộ phiếu kế hoạch, đã dọn thành hình cho màn app. CHỈ ĐỌC."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("KHSX", _chan)
	cong_ty = _cong_ty_doc_them()
	if ten and cong_ty is not None:
		_kiem_cong_ty_doc("Production Plan", ten, cong_ty)
	if ten:
		ngay = frappe.db.get_value("Production Plan", ten, "vgb_ngay_bep")
	ngay = getdate(ngay) if ngay else getdate(nowdate())
	ten = ten or (_phieu_cua_ngay(ngay) if cong_ty is None else _phieu_cua_ngay(ngay, cong_ty))
	nen = {"ngay": str(ngay), "ten": ten or "",
		"thu_tu_chang": list(tc.THU_TU), "ten_chang": dict(tc.TEN)}
	if not ten:
		nen.update({"co_phieu": 0, "thanh_pham": [], "btp": [], "nvl": [],
			"tom_tat": ("Ngày %s chưa có phiếu kế hoạch. Bấm Lập kế hoạch để "
				"máy gom các phiếu yêu cầu sản xuất lại."
				% ngay.strftime("%d/%m/%Y"))})
		if cong_ty is not None:
			nen["chi_doc"] = 1
			nen["tom_tat"] = "Ngày này chưa có phiếu kế hoạch."
		return nen

	doc = frappe.get_doc("Production Plan", ten)
	if cong_ty is not None:
		for ma in {d.get("material_request") for d in (doc.material_requests or []) + (doc.po_items or []) if d.get("material_request")}:
			_kiem_cong_ty_doc("Material Request", ma, cong_ty)
	kho_bep = _kho_bep()
	kho_doc = None
	if cong_ty is not None:
		kho_doc = set(frappe.get_all("Warehouse", filters={"company": cong_ty}, pluck="name", limit_page_length=0))
		kho_bep = [k for k in kho_bep if k in kho_doc]

	if cong_ty is not None:
		for d in (doc.po_items or []) + (doc.sub_assembly_items or []) + (doc.mr_items or []):
			if d.get("bom_no"):
				_kiem_cong_ty_doc("BOM", d.get("bom_no"), cong_ty)
			for o in ("warehouse", "fg_warehouse"):
				if d.get(o) and d.get(o) not in kho_doc:
					frappe.throw("Kho trên phiếu không thuộc công ty đang xem.", frappe.PermissionError)

	tp = [dict(d.as_dict()) for d in (doc.po_items or [])]
	btp = [dict(d.as_dict()) for d in (doc.sub_assembly_items or [])]
	nvl = [dict(d.as_dict()) for d in (doc.mr_items or [])]

	# Thanh phan cong thuc cua tung mon, de the nao cung xo ra duoc danh
	# sach nguyen lieu ngay tai cho (anh Viet 30/08/2026: "click vao dong
	# banh thi xo ra danh sach NVL de xem truoc roi quay lai tao lenh").
	cong_thuc = _thanh_phan_bom(
		[x.get("bom_no") for x in tp] + [x.get("bom_no") for x in btp])

	cac_ma = sorted({x.get("item_code") for x in tp if x.get("item_code")}
		| {x.get("production_item") for x in btp if x.get("production_item")}
		| {x.get("item_code") for x in nvl if x.get("item_code")}
		| {d["ma"] for o in cong_thuc.values() for d in o["dong"]})
	ho_so = _ho_so_cua(cac_ma)
	anh = {m: o["anh"] for m, o in ho_so.items() if o["anh"]} if cong_ty is None else {}
	# Ten THAT trong danh muc, va co quan ton hay khong. Xem `_ho_so_cua`.
	ten_that = {m: o["ten"] for m, o in ho_so.items() if o["ten"]}
	khong_quan_ton = {m for m, o in ho_so.items() if not o["quan_ton"]}
	bep_khai = _bep_cua_nhieu(cac_ma)
	# Bep cua mot THANH PHAM: ho so mon truoc, khong khai thi lay bep cua
	# ban thanh pham con cua no trong chinh phieu nay. KHONG doan theo kho
	# trong dong thanh pham: o do la kho DIEM BAN dat hang, khong phai bep
	# lam ra mon. Ngay 29/08/2026 lenh banh Greengold nhap thang vao Kho
	# Sales Online vi doan theo o kho do.
	for x in btp:
		cha = (x.get("parent_item_code") or "").strip()
		con = (x.get("production_item") or "").strip()
		if cha and cha not in bep_khai and bep_khai.get(con):
			bep_khai[cha] = bep_khai[con]
	ton_nay = _ton_hien_tai(cac_ma, kho_bep)
	ton_dau = _ton_dau_ngay(cac_ma, kho_bep, ngay)
	ton_goc = _ton_kho_goc(cac_ma) if cong_ty is None else _ton_hien_tai(cac_ma, [ksx.KHO_GOC] if ksx.KHO_GOC in kho_doc else [])
	chang = _chang_cua(cac_ma, cong_ty=cong_ty)

	def _dong(ma, ten_mon, dvt, can, da_lenh, kho, khoa, them=None):
		t_nay = flt(ton_nay.get(ma, 0))
		t_dau = flt(ton_dau.get(ma, 0))
		c = chang.get(ma, "")
		qt = ma not in khong_quan_ton
		m = muc_cua(can, t_nay, da_lenh, co_bom=True, quan_ton=qt)
		d = {
			"khoa": khoa, "ma": ma,
			# Ten trong danh muc di TRUOC ten chep san trong dong: dong cu
			# giu ten cu mai mai, xem `_ho_so_cua`.
			"ten": ten_that.get(ma) or ten_mon or ma,
			"quan_ton": 1 if qt else 0, "dvt": dvt or "",
			"can": flt(can), "ton_dau": t_dau, "ton_nay": t_nay,
			"ton_goc": flt(ton_goc.get(ma, 0)),
			"con_lam": con_lam_sau_lenh(can, t_nay, da_lenh, qt),
			"da_lenh": flt(da_lenh),
			"chang": c, "ten_chang": tc.ten_chang(c) if c else "",
			"chip_chang": tc.CHIP.get(c, ""), "muc": m, "ten_muc": TEN_MUC[m],
			"mau": MAU_MUC[m], "kho": kho or "", "anh": anh.get(ma, ""),
			"bep": chon_bep(bep_khai.get(ma, ""), ksx.bep_cua_kho(kho or "") or ""),
		}
		if them:
			d.update(them)
		return d

	def _thanh_phan(bom, so_lam):
		"""Danh sách nguyên liệu của MỘT mẻ, đã nhân theo số cần làm."""
		o = cong_thuc.get(bom or "")
		if not o:
			return []
		ds = []
		for d in o["dong"]:
			can = nhan_cong_thuc(d["sl"], o["so_ra"], so_lam)
			t_nay = flt(ton_nay.get(d["ma"], 0))
			qt = d["ma"] not in khong_quan_ton
			ds.append({
				"ma": d["ma"], "ten": ten_that.get(d["ma"]) or d["ten"],
				"dvt": d["dvt"], "quan_ton": 1 if qt else 0,
				"can": can, "ton_nay": t_nay,
				"ton_goc": flt(ton_goc.get(d["ma"], 0)),
				"con_lam": con_phai_lam(can, t_nay, qt),
				"anh": anh.get(d["ma"], ""),
			})
		return ds

	# GOM THANH PHAM THEO MA.
	#
	# ERPNext de moi dong phieu yeu cau thanh mot dong rieng, nen mot ma
	# banh sau diem ban dat la sau dong. Do tren site 28/08/2026: 110 dong
	# cho 38 ma. Bep mo ra thay BANU00021 sau lan thi khong biet phai lam
	# bao nhieu.
	#
	# Gom lai mot dong mot ma, va GIU DANH SACH NGUON ben trong de bep con
	# truy duoc so do cua diem ban nao. Gom ma danh mat nguon thi luc con so
	# trong la khong ai truy lai duoc.
	gom_tp = {}
	for x in tp:
		ma = x.get("item_code")
		o = gom_tp.get(ma)
		if not o:
			o = gom_tp[ma] = {
				"ma": ma, "ten_mon": x.get("item_name") or x.get("description"),
				"dvt": x.get("stock_uom"), "can": 0.0, "da_lenh": 0.0,
				"da_lam": 0.0, "kho": x.get("warehouse"),
				"bom": x.get("bom_no") or "", "khoa": [], "nguon": [],
			}
		o["can"] += flt(x.get("planned_qty"))
		o["da_lenh"] += flt(x.get("ordered_qty"))
		o["da_lam"] += flt(x.get("produced_qty"))
		o["khoa"].append(x.get("name"))
		o["nguon"].append({
			"ycsx": x.get("material_request") or "",
			"kho": x.get("warehouse") or "",
			"sl": flt(x.get("planned_qty")),
		})

	ra_tp = []
	for o in sorted(gom_tp.values(), key=lambda z: z["ma"]):
		# Khoa la danh sach ten dong, noi bang dau phay. Nut tao lenh se ra
		# lenh cho TUNG dong, de moi lenh noi ve dung phieu yeu cau cua no -
		# do la cach phieu yeu cau duoc dong lai.
		d = _dong(o["ma"], o["ten_mon"], o["dvt"], o["can"], o["da_lenh"],
			o["kho"], ",".join(o["khoa"]),
			{"bom": o["bom"], "da_lam": o["da_lam"], "nguon": o["nguon"],
				"so_nguon": len(o["nguon"])})
		# Kho giao la kho DIEM BAN dat, giu lai de bep biet hang di dau.
		# Kho NHAP thanh pham thi theo luat kho cua tiem, khong lay kho
		# diem ban: banh lam xong nhap kho Thanh pham cua bep da, chuyen
		# sang diem ban la mot phieu dieu chuyen rieng.
		d["kho_giao"] = o["kho"] or ""
		d["kho_dich"] = _kho_dich_cua(o["ma"], d["bep"])
		d["nvl"] = _thanh_phan(o["bom"], o["can"])
		ra_tp.append(d)

	# Nguyên liệu xổ ra dưới từng bán thành phẩm. Luật neo nằm trong
	# `neo_nvl_theo_btp`, đọc chú thích ở đó trước khi sửa.
	nvl_theo_btp = neo_nvl_theo_btp(nvl, btp,
		_ma_cua_bom([x.get("bom_no") for x in btp]))

	def _dong_nvl(x):
		ma = x.get("item_code")
		return _dong(ma, x.get("item_name"), x.get("uom"), x.get("quantity"),
			x.get("ordered_qty"), x.get("warehouse"), x.get("name"),
			{"da_xin": flt(x.get("requested_qty")),
				"toi_thieu": flt(x.get("min_order_qty")),
				"du_kien": flt(x.get("projected_qty")),
				"cua_mon": x.get("main_item_code") or ""})

	ra_btp = []
	for x in btp:
		d = _dong(x.get("production_item"), x.get("item_name"),
			x.get("stock_uom") or x.get("uom"), x.get("qty"),
			x.get("ordered_qty"), x.get("fg_warehouse"), x.get("name"),
			{"bom": x.get("bom_no") or "", "cap": cint(x.get("bom_level")),
				"cua_mon": x.get("parent_item_code") or "",
				"da_lam": flt(x.get("wo_produced_qty"))})
		d["nvl"] = [_dong_nvl(n) for n in nvl_theo_btp.get(x.get("name"), [])]
		# Khong neo duoc dong nao thi doc thang cong thuc, de the nao bam
		# vao cung xo ra duoc thanh phan.
		if not d["nvl"]:
			d["nvl"] = _thanh_phan(x.get("bom_no"), flt(x.get("qty")))
		b = chon_bep(d["bep"], bep_khai.get(d["cua_mon"], ""))
		d["bep"] = b
		d["kho_dich"] = x.get("fg_warehouse") or _kho_dich_cua(d["ma"], b)
		ra_btp.append(d)
	ra_btp.sort(key=lambda d: (-d["cap"], d["ma"]))

	ra_nvl = [_dong_nvl(x) for x in nvl]
	ra_nvl.sort(key=lambda d: (0 if d["muc"] == MUC_THIEU else 1, d["ma"]))

	so_thieu = len([d for d in ra_nvl if d["muc"] == MUC_THIEU])
	nen.update({
		"co_phieu": 1, "trang_thai": doc.status, "docstatus": doc.docstatus,
		"da_chot": 1 if doc.docstatus == 1 else 0,
		"tu_dong": cint(doc.get("vgb_tu_dong")), "qua_han": cint(doc.get("vgb_qua_han")),
		"so_ycsx": len(doc.material_requests or []),
		"ycsx": [d.material_request for d in (doc.material_requests or [])],
		"thanh_pham": ra_tp, "btp": ra_btp, "nvl": ra_nvl,
		"so_thieu": so_thieu, "cac_kho": _cac_kho_chon(),
		"tom_tat": cau_tom_tat(len(ra_tp), len(ra_btp), len(ra_nvl),
			len(doc.material_requests or []), so_thieu),
	})
	if cong_ty is not None:
		for d in ra_tp + ra_btp:
			if d.get("kho_dich") not in kho_doc:
				d["kho_dich"] = ""
		nen["chi_doc"] = 1
		nen["cac_kho"] = [k for k in nen["cac_kho"] if k in kho_doc]
	return nen


# ------------------------------------------------------------ hành động


@frappe.whitelist()
def chot(ten):
	"""Ghi sổ phiếu kế hoạch. ERPNext bắt buộc bước này mới tạo lệnh được."""
	_chan(QUYEN_SUA)
	doc = frappe.get_doc("Production Plan", ten)
	if doc.docstatus == 1:
		return {"ok": 1, "ten": ten, "ghi_chu": "Phiếu %s đã chốt từ trước rồi." % ten}
	if doc.docstatus == 2:
		frappe.throw("Phiếu %s đã huỷ, không chốt lại được. Lập phiếu mới." % ten)
	doc.submit()
	frappe.db.commit()
	return {"ok": 1, "ten": ten,
		"ghi_chu": "Đã chốt kế hoạch %s. Giờ tạo lệnh sản xuất được rồi." % ten}


@frappe.whitelist()
def tao_lenh(ten, khoa, loai="btp", so_luong=None, kho=None):
	"""Tạo lệnh sản xuất cho một dòng, hoặc một nhóm dòng cùng mã.

	`khoa` nhận nhiều tên dòng nối bằng dấu phẩy. Màn hình gom thành phẩm
	theo mã nên một thẻ trên màn ứng với nhiều dòng phiếu, mỗi dòng của một
	phiếu yêu cầu khác nhau. Ra lệnh cho TỪNG dòng chứ không gộp thành một
	lệnh to: có vậy mỗi lệnh mới neo về đúng phiếu yêu cầu của nó, và phiếu
	yêu cầu mới tự đóng lại khi làm xong. Gộp thành một lệnh thì năm phiếu
	yêu cầu treo mãi ở trạng thái Pending, đúng cái đống 233 phiếu tồn đọng
	đang có trên hệ.

	`so_luong` là số bếp gõ vào khi muốn làm khác số máy tính (anh Việt
	29/08/2026: bếp hay làm chẵn mẻ nên nhiều hơn số cần). Cách chia nằm ở
	`chia_so_luong`: phần dôi ra thành MỘT lệnh riêng không neo vào phiếu
	yêu cầu nào.

	`kho` là kho nhập thành phẩm bếp chọn. Bỏ trống thì máy đoán theo chặng
	và bếp của món.

	TỰ CHỐT PHIẾU. ERPNext bắt buộc phiếu kế hoạch phải ghi sổ mới tạo lệnh
	được, nhưng anh Việt 29/08/2026 bỏ nút chốt tổng vì bếp không chốt cả
	phiếu một lượt được. Nên bước chốt lùi xuống đây, chạy ngầm ở lần ra
	lệnh đầu tiên.
	"""
	_chan(QUYEN_SUA)
	cac_khoa = [x.strip() for x in str(khoa or "").split(",") if x.strip()]
	if not cac_khoa:
		return {"ok": 0, "ghi_chu": "Không có dòng nào để tạo lệnh."}

	da_chot_o_day = _chot_ngam(ten)

	doc = frappe.get_doc("Production Plan", ten)
	loai_n = (loai or "btp").strip().lower()
	bang = doc.po_items if loai_n == "tp" else doc.sub_assembly_items
	tra = {d.name: d for d in (bang or [])}
	cac_con = []
	for k in cac_khoa:
		d = tra.get(k)
		if not d:
			cac_con.append(0.0)
		elif loai_n == "tp":
			cac_con.append(max(flt(d.planned_qty) - flt(d.ordered_qty), 0.0))
		else:
			cac_con.append(max(flt(d.qty) - flt(d.ordered_qty), 0.0))

	# Ca dong da ra lenh du roi thi DUNG, ke ca khi man hinh gui kem so
	# luong. Truoc 03/09/2026: tai lai trang, o so van hien so cu, bam lai
	# la toan bo so do thanh "phan doi", may de them mot lenh roi phieu.
	# Bep muon lam doi that thi vao man Tao lenh cua app, o do noi ro.
	if not any(flt(c) > 0 for c in cac_con):
		return {"ok": 0, "ghi_chu": "Các dòng này đã ra lệnh đủ số rồi. "
			"Muốn làm thêm thì tạo lệnh ở màn Tạo lệnh sản xuất."}

	if so_luong in (None, "", 0, "0"):
		phan, doi = cac_con, 0.0
	else:
		phan, doi = chia_so_luong(cac_con, so_luong)

	ra, hong = [], []
	for k, sl in zip(cac_khoa, phan):
		if flt(sl) <= 0:
			continue
		r = _tao_mot_lenh(ten, k, loai_n, so_luong=sl, kho=kho)
		if r.get("ok"):
			ra.append(r.get("lenh"))
		else:
			hong.append(r.get("ghi_chu"))

	if doi > 0 and cac_khoa:
		r = _tao_mot_lenh(ten, cac_khoa[0], loai_n, so_luong=doi, kho=kho,
			roi_phieu=1)
		if r.get("ok"):
			ra.append(r.get("lenh"))
		else:
			hong.append(r.get("ghi_chu"))

	if not ra:
		return {"ok": 0, "ghi_chu": hong[0] if hong else
			"Không có dòng nào để tạo lệnh."}
	cau = "Đã tạo %d lệnh sản xuất: %s." % (len(ra), ", ".join(ra))
	if doi > 0:
		cau += (" Trong đó một lệnh %s Gram là phần làm dôi ra, không gắn "
			"vào phiếu yêu cầu nào." % _goc(doi))
	if da_chot_o_day:
		cau += " Phiếu kế hoạch %s cũng vừa được ghi sổ." % ten
	if hong:
		cau += " Có %d dòng bỏ qua." % len(hong)
	return {"ok": 1, "lenh": ra, "doi": doi, "ghi_chu": cau}


def _goc(v):
	"""Số gọn để ghép vào câu thông báo."""
	v = flt(v)
	return str(int(v)) if abs(v - int(v)) < 0.005 else ("%.2f" % v)


def _chot_ngam(ten):
	"""Ghi sổ phiếu kế hoạch nếu nó còn nháp. Trả về 1 nếu vừa chốt ở đây.

	Tách riêng để chỗ nào cũng báo cho bếp biết phiếu vừa được ghi sổ chứ không
	làm lén.
	"""
	trang = frappe.db.get_value("Production Plan", ten, "docstatus")
	if trang is None:
		frappe.throw("Không thấy phiếu kế hoạch %s." % ten)
	if cint(trang) == 2:
		frappe.throw("Phiếu %s đã huỷ. Lập phiếu mới cho ngày này." % ten)
	if cint(trang) == 1:
		return 0
	doc = frappe.get_doc("Production Plan", ten)
	doc.submit()
	frappe.db.commit()
	return 1



def _tao_mot_lenh(ten, khoa, loai="btp", so_luong=None, kho=None, roi_phieu=0):
	"""Tạo lệnh sản xuất cho ĐÚNG MỘT dòng của phiếu.

	ERPNext có sẵn nút tạo lệnh cho cả phiếu một lượt. Bếp cần ngược lại:
	làm tới đâu ra lệnh tới đó, vì mẻ bột trộn xong mới biết có đủ để ráp
	bánh hay không.

	Dùng `create_work_order` của chính Production Plan chứ không tự dựng
	Work Order: số lượng, công thức và cách trừ phần đã có lệnh đều phải
	giống hệt nút của Desk, không thì hai bản lệch nhau.

	`roi_phieu=1` là lệnh cho phần bếp làm dôi ra: vẫn đúng món đúng công
	thức, nhưng CẮT mọi mối nối về phiếu yêu cầu và về dòng kế hoạch. Nối
	vào thì ERPNext tưởng điểm bán đặt nhiều hơn thật, và phiếu yêu cầu tự
	đóng sớm trong khi hàng chưa giao đủ.

	KHO NHẬP THÀNH PHẨM không lấy kho mặc định của ERPNext nữa. Kho mặc
	định là một ô cho cả công ty nên mọi lệnh đổ về một kho: ngày
	29/08/2026 lệnh BTP nhập thẳng vào kho Nguyên liệu, còn lệnh khác thì
	để trống hẳn, màn app hiện "Chưa có". Thứ tự lấy kho bây giờ là: kho
	bếp chọn tay, rồi luật kho của tiệm theo chặng và bếp, cuối cùng mới
	tới kho mặc định của ERPNext.
	"""
	_chan(QUYEN_SUA)
	doc = frappe.get_doc("Production Plan", ten)
	if doc.docstatus != 1:
		frappe.throw("Phiếu %s chưa ghi sổ nên chưa tạo lệnh được." % ten)

	from erpnext.manufacturing.doctype.work_order.work_order import get_default_warehouse

	kho_mac_dinh = get_default_warehouse(doc.company)
	loai = (loai or "btp").strip().lower()

	if loai == "tp":
		dong = [d for d in (doc.po_items or []) if d.name == khoa]
		if not dong:
			frappe.throw("Không thấy dòng thành phẩm này trong phiếu %s." % ten)
		d = dong[0]
		con = flt(d.planned_qty) - flt(d.ordered_qty)
		if so_luong not in (None, ""):
			con = flt(so_luong)
		if con <= 0:
			return {"ok": 0, "ghi_chu": "Món %s đã ra lệnh đủ số rồi." % d.item_code}
		ma_mon = d.item_code
		mon = frappe._dict({
			"production_item": d.item_code, "use_multi_level_bom": d.include_exploded_items,
			"material_request": None if roi_phieu else d.material_request,
			"material_request_item": None if roi_phieu else d.material_request_item,
			"bom_no": d.bom_no, "description": d.description, "stock_uom": d.stock_uom,
			# KHONG dat fg_warehouse = d.warehouse. O do la kho DIEM BAN
			# dat hang, khong phai kho bep nhap hang lam ra. Ngay
			# 29/08/2026 lenh banh Greengold nhap thang vao Kho Sales
			# Online vi lay o nay. Kho nhap do luat kho quyet dinh o duoi.
			"company": doc.company, "fg_warehouse": "",
			"production_plan": doc.name,
			"production_plan_item": None if roi_phieu else d.name,
			"planned_start_date": d.planned_start_date, "qty": con,
		})
	else:
		dong = [d for d in (doc.sub_assembly_items or []) if d.name == khoa]
		if not dong:
			frappe.throw("Không thấy dòng bán thành phẩm này trong phiếu %s." % ten)
		d = dong[0]
		con = flt(d.qty) - flt(d.ordered_qty)
		if so_luong not in (None, ""):
			con = flt(so_luong)
		if con <= 0:
			return {"ok": 0, "ghi_chu": "Món %s đã ra lệnh đủ số rồi." % d.production_item}
		ma_mon = d.production_item
		mon = frappe._dict({"company": doc.company})
		doc.prepare_data_for_sub_assembly_items(d, mon)
		mon["qty"] = con
		if roi_phieu:
			mon["production_plan_sub_assembly_item"] = None
			mon["material_request"] = None
			mon["material_request_item"] = None

	# MON KHONG QUAN TON (bán thành phẩm phantom) thì KHÔNG ra lệnh riêng.
	# Nó tự nổ trong lệnh của món cha. Ra lệnh riêng thì ERPNext cho tạo
	# nhưng phiếu kho lúc hoàn tất chặn "is not a stock Item", lệnh treo mãi.
	if not cint(frappe.db.get_value("Item", ma_mon, "is_stock_item")):
		return {"ok": 0, "ghi_chu": "Món %s không quản tồn kho, nó tự nổ trong "
			"lệnh của món cha nên không cần lệnh riêng." % ma_mon}

	# HAI CO BAT BUOC cua moi lenh, dat o day cho CA HAI nhanh. Ra soat
	# 03/09/2026: `prepare_data_for_sub_assembly_items` cua ERPNext ghi cung
	# use_multi_level_bom = 0 cho lenh BTP, va khong dong nao dat
	# skip_transfer. Lenh no mot cap thi ERPNext LOC IM LANG moi dong ban
	# thanh pham phantom khoi bang nguyen lieu (bom.py, dieu kien
	# is_stock_item), hoan tat van bao thanh cong ma bot trung ben trong
	# khong bi tru. Con skip_transfer = 0 thi nguyen lieu rut o kho do dang
	# thay vi kho tung dong. Ca hai deu la luat da chot (21/08, 28/08).
	mon["use_multi_level_bom"] = 1
	mon["skip_transfer"] = 1

	# BA KHO CUA LENH, theo dung mot luat.
	#
	# Thu tu: kho bep chon tay tren app, roi luat kho cua tiem theo chang
	# va bep, cuoi cung moi toi kho mac dinh cua ERPNext. Dat o day chu
	# khong de ERPNext dien, vi kho mac dinh la MOT o cho ca cong ty con
	# kho dung phu thuoc hai thu: mon thuoc chang nao va bep nao lam.
	#
	# Kho bep chon phai la KHO BEP. Kho diem ban (Sales Online, D1, NVHTN)
	# la kho ban hang, banh lam xong phai ve kho bep roi moi dieu chuyen.
	kho_chon = (kho or "").strip()
	if kho_chon and not frappe.db.exists("Warehouse", kho_chon):
		kho_chon = ""
	if kho_chon and kho_chon not in _cac_kho_chon():
		return {"ok": 0, "ghi_chu": "Kho %s không phải kho bếp. Bánh làm xong "
			"nhập kho bếp trước, chuyển sang điểm bán là phiếu điều chuyển riêng."
			% kho_chon}
	bep = chon_bep(ksx._bep_cua_mon(ma_mon) or "",
		ksx.bep_cua_kho(kho_chon) or "")
	if bep:
		try:
			kt, ten_mon = ksx._ho_so_mon(ma_mon)
			chang = ksx.chang_cua_mon(ma_mon, ksx._co_btp_con(ma_mon), kt, ten_mon)
			nguon, dd, dich = ksx.kho_cua_lenh(chang, bep)
			for o, gt in (("source_warehouse", nguon), ("wip_warehouse", dd),
					("fg_warehouse", dich)):
				if gt and frappe.db.exists("Warehouse", gt):
					mon[o] = gt
		except Exception:
			frappe.log_error(frappe.get_traceback(), "vagabond: ba kho cua lenh")
	if kho_chon:
		mon["fg_warehouse"] = kho_chon

	from erpnext.manufacturing.doctype.production_plan.production_plan import (
		set_default_warehouses,
	)

	set_default_warehouses(mon, kho_mac_dinh)
	ten_lenh = doc.create_work_order(mon)
	if not ten_lenh:
		return {"ok": 0, "ghi_chu": "ERPNext không tạo lệnh cho dòng này, "
			"thường là do số cần làm đã về 0 hoặc đã có lệnh trùng."}
	doc.reload()
	doc.update_ordered_status()
	doc.update_requested_status()
	doc.set_status()
	doc.db_update_all()
	frappe.db.commit()
	return {"ok": 1, "lenh": ten_lenh,
		"ghi_chu": "Đã tạo lệnh sản xuất %s." % ten_lenh}


@frappe.whitelist()
def xin_chuyen_nvl(ten, bep=None, gui=None, may=0):
	"""Gửi phiếu xin Kho tổng 307 chuyển nguyên liệu mà kho bếp còn thiếu cho kế hoạch này.

	Tính lại lúc bấm, theo phần bánh CHƯA làm và tồn thật ở kho bếp, nên không phụ thuộc bảng
	nguyên liệu chép lúc lập phiếu. Trừ phần đã có phiếu xin đang chờ: bấm hai lần không ra hai
	phiếu. Một món máy không tính được (đã ngừng dùng, chưa khai bếp...) thì để riêng và nêu tên,
	các món còn lại vẫn đi (v1026). Phiếu chỉ xin phần Kho tổng đang có (anh Việt 26/12/2026); phần
	Kho tổng cũng hết thì 06:00 vào Gom yêu cầu mua (viec_tu_dong.lam_ycmh_tu_dong).

	`gui` giữ trong chữ ký cho app cũ còn trong bộ đệm: phiếu luôn được gửi để kho thấy ngay.
	`may`: phiếu do lịch tự động gửi, mang dấu Máy soạn."""
	from vagabond import nguyen_lieu_ke_hoach as nlk

	_chan(QUYEN_SUA)
	doc = frappe.get_doc("Production Plan", ten)
	if cint(doc.docstatus) == 2:
		frappe.throw("Phiếu %s đã huỷ. Lập phiếu mới cho ngày này." % ten)
	can, rieng, ten_mon = nlk.tinh(doc)
	bep = (bep or "").strip().lower()
	if bep:
		can = [d for d in can if d["bep"] == bep]
	r = ksx.gui_xin_kho_tong(can, "kế hoạch %s" % ten, may=may, chi_con_hang=1)
	rieng += nlk.bi_chan(r["hong"])
	cau = [r["ghi_chu"]] + ["Để riêng %s" % c for c in nlk.cau_rieng(rieng, ten_mon)]
	return {"ok": 1 if r["phieu"] else 0, "phieu": r["phieu"], "rieng": nlk.cau_rieng(rieng, ten_mon),
		"het": ksx.cau_het(r.get("het")), "ghi_chu": " ".join(c for c in cau if c)}


@frappe.whitelist()
def dat_ton(ma, kho, so_luong, ghi_chu=None):
	"""Đặt lại số tồn của một món tại một kho bếp. LÀ MỘT LỆNH KIỂM KÊ THẬT.

	Anh Việt 30/08/2026: "cho bếp đỡ phải làm kiểm kê mà vẫn có thể nhập
	vào luôn rồi sản xuất luôn cho gọn".

	Máy dựng một phiếu Stock Reconciliation của ERPNext rồi ghi sổ ngay,
	đúng y như bếp đi làm kiểm kê trên Desk. KHÔNG có đường tắt nào khác:
	sổ kho và sổ cái phải khớp nhau, sửa số tồn mà không đi qua phiếu là
	để lại một khoản chênh không ai giải thích được.

	BỐN HÀNG RÀO:

	1. CHỈ KHO BẾP. Danh sách kho lấy từ `_cac_kho_chon()`. Không cho đụng
	   Kho tổng 307 và các kho điểm bán: hàng ở đó không phải bếp đếm.
	2. GHI SỔ Ở THỜI ĐIỂM HIỆN TẠI, không bao giờ lùi ngày. Lùi ngày là
	   sửa dữ liệu quá khứ, làm lệch giá vốn của ngày đã chốt sổ. Đây cũng
	   là lý do ô "Tồn đầu" trên màn KHÔNG cho sửa: con số đó là chuyện đã
	   xảy ra lúc 0h, đọc từ sổ ra chứ không phải một ô để gõ.
	3. MÓN CHƯA TỪNG CÓ GIÁ thì dừng và nói rõ. ERPNext cần đơn giá để ghi
	   sổ cái; đoán bừa một con số là bịa giá vốn.
	4. GHI LẠI NGƯỜI VÀ LÝ DO vào ô ghi chú của phiếu, để sau này soát lại
	   còn biết con số từ đâu ra.
	"""
	_chan(QUYEN_SUA)
	ma = (ma or "").strip()
	kho = (kho or "").strip()
	if not ma or not kho:
		frappe.throw("Thiếu mã món hoặc kho.")
	if kho not in _cac_kho_chon():
		frappe.throw("Chỉ đặt lại tồn cho kho của bếp. Kho %s không nằm "
			"trong danh sách đó." % kho)
	moi = flt(so_luong)
	if moi < 0:
		return {"ok": 0, "ghi_chu": "Số tồn không thể âm."}

	dang_co = _ton_hien_tai([ma], [kho]).get(ma, 0.0)
	if abs(flt(dang_co) - moi) < 0.0001:
		return {"ok": 1, "ton": moi, "ghi_chu": "Tồn của %s tại %s vốn đã là "
			"%s rồi, không cần sửa." % (ma, kho, _goc(moi))}

	gia = _gia_von(ma, kho)
	if moi > 0 and not gia:
		return {"ok": 0, "ghi_chu": "Món %s chưa từng có giá vốn ở kho nào "
			"nên máy không ghi sổ được. Nhập kho món này một lần qua phiếu "
			"nhập bình thường trước, sau đó ô tồn mới sửa được." % ma}

	doc = frappe.get_doc({
		"doctype": "Stock Reconciliation",
		"company": _cong_ty(),
		"purpose": "Stock Reconciliation",
		"posting_date": nowdate(),
		"posting_time": nowtime(),
		"set_posting_time": 1,
		"items": [{
			"item_code": ma, "warehouse": kho, "qty": moi,
			"valuation_rate": gia,
		}],
		"remarks": ("Bếp đếm lại tồn trên màn Kế hoạch sản xuất. Người nhập: "
			"%s. Số cũ %s, số mới %s.%s"
			% (frappe.session.user, _goc(dang_co), _goc(moi),
				(" Ghi chú: " + str(ghi_chu)) if ghi_chu else "")),
	})
	doc.insert()
	doc.submit()
	frappe.db.commit()
	return {"ok": 1, "phieu": doc.name, "ton": moi,
		"ghi_chu": "Đã đặt tồn %s tại %s thành %s bằng phiếu kiểm kê %s."
			% (ma, kho.replace(" - TV", ""), _goc(moi), doc.name)}


def _gia_von(ma, kho):
	"""Đơn giá để ghi sổ kiểm kê: giá ở chính kho đó trước, không có thì
	giá bình quân của món ở mọi kho, cuối cùng mới tới giá khai trong hồ sơ
	món. Không tìm được thì trả 0 để người gọi dừng lại."""
	try:
		g = frappe.db.get_value("Bin", {"item_code": ma, "warehouse": kho},
			"valuation_rate")
		if flt(g) > 0:
			return flt(g)
		for b in frappe.get_all("Bin", filters={"item_code": ma},
				fields=["valuation_rate"], limit_page_length=20):
			if flt(b.valuation_rate) > 0:
				return flt(b.valuation_rate)
		g = frappe.db.get_value("Item", ma, "valuation_rate")
		if flt(g) > 0:
			return flt(g)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "vagabond: doc gia von de kiem ke")
	return 0.0


@frappe.whitelist()
def huy_phieu(ten, ly_do=None):
	"""Huỷ một phiếu kế hoạch. Anh Việt 29/08/2026 xin nút huỷ và sửa phiếu.

	ERPNext không cho SỬA phiếu đã ghi sổ, chỉ cho huỷ rồi lập lại. Nên nút
	trên app cũng chỉ có huỷ, không hứa sửa: hứa sửa rồi báo lỗi của ERPNext
	thì tệ hơn là nói thẳng từ đầu.

	CHẶN khi phiếu đã đẻ ra lệnh sản xuất. Huỷ phiếu mẹ trong lúc lệnh con
	đang chạy thì lệnh mất gốc, mà số đã ra lệnh trên phiếu cũng không ai
	tính lại được. Muốn huỷ thật thì huỷ các lệnh con trước.
	"""
	_chan(QUYEN_SUA)
	doc = frappe.get_doc("Production Plan", ten)
	if doc.docstatus == 2:
		return {"ok": 1, "ten": ten, "ghi_chu": "Phiếu %s đã huỷ từ trước." % ten}
	con = frappe.get_all("Work Order", filters={
		"production_plan": ten, "docstatus": ["<", 2]},
		fields=["name"], limit_page_length=10)
	if con:
		return {"ok": 0, "ghi_chu": "Chưa huỷ được: phiếu %s đã tạo %d lệnh sản "
			"xuất (%s...). Huỷ các lệnh đó trước rồi quay lại."
			% (ten, len(con), con[0].name)}
	if doc.docstatus == 0:
		doc.delete()
		frappe.db.commit()
		return {"ok": 1, "ten": ten, "xoa": 1,
			"ghi_chu": "Phiếu %s còn nháp nên đã xoá hẳn. Lập lại được ngay." % ten}
	doc.cancel()
	frappe.db.commit()
	return {"ok": 1, "ten": ten,
		"ghi_chu": "Đã huỷ phiếu %s. Bấm Lập kế hoạch để lập lại cho ngày này." % ten}


@frappe.whitelist()
def huy_lenh(ten, ly_do=None):
	"""Huỷ một lệnh sản xuất, và trả số đã ra lệnh về cho phiếu kế hoạch.

	Lệnh đã làm ra hàng rồi thì KHÔNG huỷ: hàng đã nhập kho, huỷ lệnh là
	để lại một khoản tồn không có gốc. Trường hợp đó phải đi đường Dừng
	lệnh của ERPNext, và đó là việc của quản lý sản xuất chứ không phải
	một nút trên app bếp.
	"""
	_chan(QUYEN_SUA)
	doc = frappe.get_doc("Work Order", ten)
	if doc.docstatus == 2:
		return {"ok": 1, "ten": ten, "ghi_chu": "Lệnh %s đã huỷ từ trước." % ten}
	if flt(doc.produced_qty) > 0:
		return {"ok": 0, "ghi_chu": "Lệnh %s đã làm ra %s rồi nên không huỷ "
			"được. Báo quản lý sản xuất để dừng lệnh."
			% (ten, _goc(doc.produced_qty))}
	if flt(doc.material_transferred_for_manufacturing) > 0:
		return {"ok": 0, "ghi_chu": "Lệnh %s đã chuyển nguyên liệu vào sản "
			"xuất nên không huỷ được. Trả nguyên liệu về kho trước." % ten}
	phieu = doc.get("production_plan")
	if doc.docstatus == 0:
		doc.delete()
	else:
		doc.cancel()
	frappe.db.commit()
	if phieu and frappe.db.exists("Production Plan", phieu):
		try:
			pp = frappe.get_doc("Production Plan", phieu)
			pp.update_ordered_status()
			pp.set_status()
			pp.db_update_all()
			frappe.db.commit()
		except Exception:
			frappe.log_error(frappe.get_traceback(), "vagabond: tra so sau khi huy lenh")
	return {"ok": 1, "ten": ten, "phieu": phieu or "",
		"ghi_chu": "Đã huỷ lệnh %s. Số của món đã trả lại cho kế hoạch, ra "
			"lệnh mới được ngay." % ten}


@frappe.whitelist()
def sua_so_lenh(ten, so_luong):
	"""Sửa số lượng của một lệnh còn nháp.

	Chỉ sửa được khi lệnh CHƯA ghi sổ. Lệnh đã ghi sổ mà đổi số thì bảng
	nguyên liệu cần dùng không đổi theo, bếp lấy hàng theo số cũ mà làm
	theo số mới. Trường hợp đó huỷ lệnh rồi ra lại.
	"""
	_chan(QUYEN_SUA)
	doc = frappe.get_doc("Work Order", ten)
	if doc.docstatus != 0:
		return {"ok": 0, "ghi_chu": "Lệnh %s đã ghi sổ nên không sửa số được. "
			"Huỷ lệnh rồi ra lệnh mới với số đúng." % ten}
	moi = flt(so_luong)
	if moi <= 0:
		return {"ok": 0, "ghi_chu": "Số lượng phải lớn hơn 0."}
	doc.qty = moi
	doc.save()
	frappe.db.commit()
	return {"ok": 1, "ten": ten,
		"ghi_chu": "Lệnh %s đổi thành %s %s." % (ten, _goc(moi), doc.stock_uom or "")}


@frappe.whitelist()
def tinh_hinh_giu_cho():
	"""Công tắc giữ chỗ nguyên liệu đang bật hay tắt, và bật thì ảnh hưởng gì.

	KHÔNG tự bật. `enable_stock_reservation` là công tắc của cả hệ Kho, bật
	lên là mọi đơn bán cũng bắt đầu giữ chỗ theo, không riêng gì sản xuất.
	Đổi một công tắc cỡ đó phải là quyết định của anh Việt chứ không phải
	của một màn hình bếp.
	"""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("KHSX", _chan)
	bat = cint(frappe.db.get_single_value("Stock Settings", "enable_stock_reservation"))
	return {
		"bat": bat,
		"ghi_chu": ("Giữ chỗ nguyên liệu đang BẬT. Phiếu kế hoạch chốt xong sẽ "
			"khoá phần nguyên liệu đã tính, bếp kia và đơn lẻ không rút mất."
			if bat else
			"Giữ chỗ nguyên liệu đang TẮT. Muốn bật thì vào Cài đặt kho của "
			"ERPNext bật ô Enable Stock Reservation. Lưu ý đây là công tắc "
			"chung: bật lên thì đơn bán cũng bắt đầu giữ chỗ theo, không "
			"riêng phần sản xuất."),
	}


@frappe.whitelist()
def ton_dong(truoc_ngay=None, gioi_han=200):
	"""Các YCSX quá hạn NGOÀI cửa sổ, tức nằm ngoài kế hoạch hằng ngày.

	Đo trên site 28/08/2026: 233 phiếu YCSX đều đang ở trạng thái Pending,
	phiếu cũ nhất từ 28/07. Không phải bếp nợ một tháng hàng: bếp làm xong
	rồi nhưng không ra lệnh sản xuất nối ngược về phiếu, nên ERPNext không
	bao giờ biết phiếu đã xong.

	Hàm này CHỈ ĐỌC và liệt kê ra. KHÔNG tự đóng phiếu nào: đó là dữ liệu
	quá khứ, và quy tắc của tiệm là liệt kê cho anh Việt chứ không tự sửa.
	"""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("KHSX", _chan)
	cong_ty = _cong_ty_doc_them()
	truoc = getdate(truoc_ngay) if truoc_ngay else add_days(
		getdate(nowdate()), -SO_NGAY_QUA_HAN)
	gioi_han = cint(gioi_han) or 200
	tham_doc = {"truoc": truoc, "gioi_han": gioi_han, **({"cong_ty": cong_ty} if cong_ty is not None else {})}
	ds = frappe.db.sql("""
		select mr.name, mri.schedule_date, mri.item_code, mri.item_name,
			mri.qty - ifnull(mri.ordered_qty, 0) as con_lai, mri.uom,
			mri.warehouse, mr.owner
		from `tabMaterial Request Item` mri
		join `tabMaterial Request` mr on mr.name = mri.parent
		where mr.material_request_type = 'Manufacture' and mr.docstatus = 1
			and mr.status not in ('Stopped', 'Cancelled')
			and mri.qty > ifnull(mri.ordered_qty, 0)
			and mri.schedule_date < %(truoc)s""" + (" and mr.company = %(cong_ty)s" if cong_ty is not None else "") + """
		order by mri.schedule_date asc
		limit %(gioi_han)s
	""", tham_doc, as_dict=True)
	phieu = sorted({d.name for d in ds})
	som = str(ds[0].schedule_date) if ds else ""
	return {
		"truoc_ngay": str(truoc), "so_phieu": len(phieu), "so_dong": len(ds),
		"som_nhat": som, "ds": [dict(d) for d in ds],
		"ghi_chu": ("Có %d phiếu yêu cầu sản xuất hẹn trước ngày %s mà hệ vẫn "
			"coi là chưa làm, phiếu cũ nhất hẹn %s. Phần lớn là do bếp làm "
			"xong nhưng không ra lệnh sản xuất nối về phiếu, chứ không phải "
			"nợ hàng thật. Anh Việt xem rồi quyết đóng hay để, màn này không "
			"tự đóng phiếu nào."
			% (len(phieu), truoc.strftime("%d/%m/%Y"),
				getdate(som).strftime("%d/%m/%Y") if som else "-"))
			if ds else "Không có phiếu yêu cầu nào tồn đọng ngoài cửa sổ.",
	}


def _ycsx_cua_lenh(cac_lenh):
	"""Phiếu YCSX, ngày cần và nơi giao của từng lệnh, đọc một lượt.

	Mỗi lệnh do máy tạo ra đều mang sẵn `material_request` (phiếu yêu cầu)
	và `material_request_item` (dòng nào trong phiếu đó). Ngày cần và điểm
	bán đặt hàng nằm ở DÒNG chứ không ở đầu phiếu, vì một phiếu có thể hẹn
	nhiều ngày cho nhiều món.
	"""
	cac_dong = sorted({(l.get("material_request_item") or "").strip()
		for l in cac_lenh or []} - {""})
	ho_so = {}
	for i in range(0, len(cac_dong), 200):
		for d in frappe.get_all("Material Request Item", filters={
			"name": ["in", cac_dong[i:i + 200]],
			"parenttype": "Material Request"},
			fields=["name", "parent", "schedule_date", "warehouse"],
			limit_page_length=0):
			ho_so[d["name"]] = d
	# Lenh nao khong co dong (lenh phan doi ra, hay lenh bam tay tren Desk)
	# thi con vot duoc ngay hen o dau phieu.
	cac_phieu = sorted({(l.get("material_request") or "").strip()
		for l in cac_lenh or []} - {""})
	ngay_phieu = {}
	for i in range(0, len(cac_phieu), 200):
		for d in frappe.get_all("Material Request", filters={
			"name": ["in", cac_phieu[i:i + 200]]},
			fields=["name", "schedule_date"], limit_page_length=0):
			ngay_phieu[d["name"]] = str(d.get("schedule_date") or "")
	ra = {}
	for l in cac_lenh or []:
		phieu = (l.get("material_request") or "").strip()
		dong = ho_so.get((l.get("material_request_item") or "").strip()) or {}
		ngay = str(dong.get("schedule_date") or "") or ngay_phieu.get(phieu, "")
		kho = (dong.get("warehouse") or "").strip()
		ra[l["name"]] = {
			"ycsx": [phieu] if phieu else [],
			"ngay_can": ngay[:10],
			"noi_giao": _ten_ngan_kho(kho),
		}
	return ra


def _ten_ngan_kho(kho):
	"""Kho tổng 307 - TV -> Kho tổng 307. Bỏ đuôi viết tắt công ty."""
	kho = (kho or "").strip()
	if not kho:
		return ""
	return kho.rsplit(" - ", 1)[0].strip() if " - " in kho else kho


def _dvt_cua(cac_ma):
	"""Đơn vị tính của món và các đơn vị quy đổi đã khai, đọc một lượt.

	Anh Việt 30/08/2026: ô nhập số lượng lúc hoàn thành phiếu cần "chỗ chọn
	đơn vị tính lúc nhập, gợi ý theo đơn vị tính mặc định của món" - bán
	thành phẩm cân theo gram nhưng bếp hay đọc ra kilogram.
	"""
	cac_ma = sorted({m for m in (cac_ma or []) if m})
	goc, ra = {}, {}
	for i in range(0, len(cac_ma), 200):
		for d in frappe.get_all("Item", filters={
			"name": ["in", cac_ma[i:i + 200]]},
			fields=["name", "stock_uom"], limit_page_length=0):
			goc[d["name"]] = d.get("stock_uom") or ""
	for i in range(0, len(cac_ma), 200):
		# LOC BANG `parenttype`, KHONG dua ten bang cha vao lam doi so rieng
		# cua get_all. Ban Frappe cua site nem thang TypeError "execute() got an
		# unexpected keyword argument 'parent'", va no chi lo ra khi goi
		# that tren site chu ban gia lap trong bo kiem thu khong biet.
		# Ngay 31/08/2026 no lam ca man Lenh san xuat tra ve 500.
		for d in frappe.get_all("UOM Conversion Detail", filters={
			"parent": ["in", cac_ma[i:i + 200]], "parenttype": "Item"},
			fields=["parent", "uom", "conversion_factor"], limit_page_length=0):
			if flt(d.get("conversion_factor")) > 0:
				ra.setdefault(d["parent"], []).append(
					{"dvt": d["uom"], "he_so": flt(d["conversion_factor"])})
	for ma in cac_ma:
		ds = ra.setdefault(ma, [])
		g = goc.get(ma) or ""
		# Don vi goc PHAI co trong danh sach va he so cua no luon la 1.
		# Thieu no thi o chon don vi mo ra khong co chinh don vi dang hien
		# ben canh con so, bep tuong may hong.
		if g and not [x for x in ds if x["dvt"] == g]:
			ds.insert(0, {"dvt": g, "he_so": 1.0})
		ds.sort(key=lambda x: (x["he_so"], x["dvt"]))
	return ra


def _thieu_nvl(cac_lenh):
	"""Đếm nguyên liệu thiếu cho từng lệnh CHƯA XONG, đọc một lượt.

	Chỉ soi lệnh còn phải làm. Lệnh đã xong thì bảng nguyên liệu của nó là
	chuyện quá khứ, soi nữa chỉ tốn hai vòng đọc.

	Đọc bảng con `Work Order Item` bằng cách lọc `parenttype`, KHÔNG đưa
	tên bảng cha vào làm đối số riêng của get_all - xem lại v354.
	"""
	con_lam = [l for l in (cac_lenh or [])
		if (l.get("status") or "") not in TRANG_THAI_XONG
		and flt(l.get("qty")) - flt(l.get("produced_qty")) > 0.0001]
	if not con_lam:
		return {}
	ten = sorted({l["name"] for l in con_lam})
	kho_lenh = {l["name"]: (l.get("source_warehouse") or "") for l in con_lam}

	dong = {}
	for i in range(0, len(ten), 100):
		for d in frappe.get_all("Work Order Item", filters={
			"parent": ["in", ten[i:i + 100]], "parenttype": "Work Order"},
			fields=["parent", "item_code", "required_qty", "source_warehouse"],
			limit_page_length=0):
			kho = (d.get("source_warehouse") or "").strip() \
				or kho_lenh.get(d["parent"], "")
			dong.setdefault(d["parent"], []).append({
				"ma": d["item_code"], "can": flt(d.get("required_qty")),
				"kho": kho})

	can_tra = {(x["ma"], x["kho"]) for ds in dong.values() for x in ds}
	ton = {}
	cac_ma = sorted({m for m, _ in can_tra})
	cac_kho = sorted({k for _, k in can_tra if k})
	if cac_ma and cac_kho:
		for i in range(0, len(cac_ma), 200):
			for b in frappe.get_all("Bin", filters={
				"item_code": ["in", cac_ma[i:i + 200]],
				"warehouse": ["in", cac_kho]},
				fields=["item_code", "warehouse", "actual_qty"],
				limit_page_length=0):
				ton[(b["item_code"], b["warehouse"])] = flt(b.get("actual_qty"))

	# Mon khong quan ton (nuoc may, dien) khong bao gio thieu. Doc mot luot
	# cho ca lo lenh chu khong hoi tung ma. Xem `muc_cua`.
	khong_quan_ton = {m for m, o in _ho_so_cua(cac_ma).items() if not o["quan_ton"]}

	ra = {}
	for l in con_lam:
		tong = flt(l.get("qty"))
		con = tong - flt(l.get("produced_qty"))
		ty_le = (con / tong) if tong > 0 else 0.0
		ra[l["name"]] = thieu_cua_lenh(
			dong.get(l["name"]) or [], ton, ty_le, khong_quan_ton)
	return ra


# Trang thai lenh -> chu tieng Viet. Giu dung mot ban o day, app doc theo.
TEN_TRANG_THAI = {
	"Draft": "Nháp", "Submitted": "Đã duyệt", "Not Started": "Chưa bắt đầu",
	"In Process": "Đang làm", "Completed": "Đã xong", "Stopped": "Đã dừng",
	"Closed": "Đã đóng", "Cancelled": "Đã huỷ",
}

TRANG_THAI_XONG = ("Completed", "Stopped", "Closed", "Cancelled")


@frappe.whitelist()
def ds_lenh(gioi_han=150):
	"""Danh sách lệnh sản xuất cho app, kèm ảnh, bếp, chip nối về YCSX.

	MỘT vòng gọi cho cả màn hình. Bếp nhập 40-50 phiếu một ngày nên mỗi
	vòng gọi thừa là một nhịp chờ thừa; các chip lọc bên app lọc trên danh
	sách đã có sẵn, không hỏi lại máy chủ.

	Đọc thêm đơn vị quy đổi ngay từ đây để ô "Hoàn thành phiếu" mở ra là có
	sẵn danh sách đơn vị, không phải đợi thêm một vòng nữa.
	"""
	_chan()
	gioi_han = cint(gioi_han) or 150
	ds = frappe.get_all("Work Order", filters={"docstatus": ["<", 2]},
		fields=["name", "production_item", "item_name", "qty", "produced_qty",
			"status", "docstatus", "planned_start_date", "stock_uom",
			"fg_warehouse", "source_warehouse", "material_request",
			"material_request_item", "production_plan"],
		order_by="creation desc", limit_page_length=gioi_han)
	if not ds:
		return {"lenh": [], "nhom": [], "cac_bep": []}

	cac_ma = [d["production_item"] for d in ds if d.get("production_item")]
	anh = _anh_cua(cac_ma)
	bep_mon = _bep_cua_nhieu(cac_ma)
	dvt = _dvt_cua(cac_ma)
	noi = _ycsx_cua_lenh(ds)
	thieu = _thieu_nvl(ds)

	cac_lenh = []
	for d in ds:
		ma = d.get("production_item") or ""
		bep = chon_bep(bep_mon.get(ma) or "",
			ksx.bep_cua_kho(d.get("fg_warehouse") or "") or "",
			ksx.bep_cua_kho(d.get("source_warehouse") or "") or "")
		x = dict(noi.get(d["name"]) or {"ycsx": [], "ngay_can": "", "noi_giao": ""})
		x.update({
			"ten": d["name"], "ma_mon": ma, "ten_mon": d.get("item_name") or ma,
			"anh": anh.get(ma, ""), "dvt": d.get("stock_uom") or "",
			"so_can": flt(d.get("qty")), "so_da": flt(d.get("produced_qty")),
			"trang_thai": d.get("status") or "",
			"ten_trang_thai": TEN_TRANG_THAI.get(d.get("status") or "",
				d.get("status") or ""),
			"xong": 1 if (d.get("status") or "") in TRANG_THAI_XONG else 0,
			"nhap": 1 if cint(d.get("docstatus")) == 0 else 0,
			"ngay_lam": str(d.get("planned_start_date") or "")[:10],
			"kho_dich": d.get("fg_warehouse") or "",
			"kho_nguon": d.get("source_warehouse") or "",
			"phieu": d.get("production_plan") or "",
			"bep": bep, "ten_bep": (ksx.BEP.get(bep) or {}).get("ten", ""),
			"cac_dvt": dvt.get(ma) or [],
			"thieu": thieu.get(d["name"]) or [],
		})
		x["chip"] = chip_cua_lenh(x)
		cac_lenh.append(x)

	cac_bep, thay = [], set()
	for l in cac_lenh:
		if l["bep"] and l["bep"] not in thay:
			thay.add(l["bep"])
			cac_bep.append({"ma": l["bep"], "ten": l["ten_bep"] or l["bep"]})
	return {"lenh": cac_lenh, "nhom": gom_lenh_theo_mon(cac_lenh),
		"cac_bep": sorted(cac_bep, key=lambda x: x["ten"])}


def doc_ma_quet(ma):
	"""Bỏ phần thừa quanh mã vừa quét. THUẦN.

	Máy quét hay gắn thêm khoảng trắng và ký tự xuống dòng, và tem của tiệm
	có lúc in kèm tiền tố URL khi mã là QR. Cắt về phần cuối cùng sau dấu
	gạch chéo rồi bỏ khoảng trắng.
	"""
	ma = str(ma or "").strip().strip("\r\n").strip()
	if not ma:
		return ""
	if "/" in ma:
		ma = ma.rsplit("/", 1)[-1].strip()
	return ma


@frappe.whitelist()
def tim_lenh(ma):
	"""Quét một mã bất kỳ, trả về lệnh sản xuất tương ứng.

	Anh Việt duyệt 31/08/2026: bếp quét tem mẻ là nhảy thẳng vào lệnh, khỏi
	tìm trong danh sách.

	Ba đường tra, theo thứ tự chắc chắn giảm dần:
	  1. Chính mã lệnh sản xuất.
	  2. Mã mẻ - mẻ nào cũng ghi lệnh đã sinh ra nó ở ô `custom_lenh_san_xuat`.
	  3. Mã vạch hàng hoá - không ra được MỘT lệnh, nhưng trả về mã món để
	     app lọc danh sách theo món đó. Vẫn hơn là báo không thấy gì.
	"""
	_chan()
	ma = doc_ma_quet(ma)
	if not ma:
		return {"ok": 0, "ghi_chu": "Chưa quét được mã nào."}

	if frappe.db.exists("Work Order", ma):
		return {"ok": 1, "lenh": ma, "ghi_chu": "Mở lệnh %s." % ma}

	if frappe.db.exists("Batch", ma):
		lenh = frappe.db.get_value("Batch", ma, "custom_lenh_san_xuat")
		if lenh and frappe.db.exists("Work Order", lenh):
			return {"ok": 1, "lenh": lenh, "me": ma,
				"ghi_chu": "Mẻ %s thuộc lệnh %s." % (ma, lenh)}
		mon = frappe.db.get_value("Batch", ma, "item")
		if mon:
			return {"ok": 1, "ma_mon": mon,
				"ghi_chu": "Mẻ %s chưa gắn lệnh nào, lọc theo món." % ma}
		return {"ok": 0, "ghi_chu": "Mẻ %s chưa gắn lệnh sản xuất nào." % ma}

	mon = frappe.db.get_value("Item Barcode", {"barcode": ma}, "parent") \
		or (ma if frappe.db.exists("Item", ma) else "")
	if mon:
		return {"ok": 1, "ma_mon": mon, "ghi_chu": "Lọc theo món %s." % mon}
	return {"ok": 0, "ghi_chu": "Không tìm thấy lệnh, mẻ hay món nào mang mã %s." % ma}


@frappe.whitelist()
def ds_phieu(so_ngay=14):
	"""Vài phiếu gần đây, để bếp lật lại ngày hôm trước."""
	from vagabond.quyen_vao import kiem_doc_o
	kiem_doc_o("KHSX", _chan)
	cong_ty = _cong_ty_doc_them()
	so_ngay = cint(so_ngay) or 14
	tu = add_days(nowdate(), -so_ngay)
	loc_doc = {
		"vgb_ngay_bep": [">=", tu], **({"company": cong_ty} if cong_ty is not None else {}), "docstatus": ["<", 2],
	}
	ds = frappe.get_all("Production Plan", filters=loc_doc, fields=["name", "vgb_ngay_bep", "docstatus", "status", "total_planned_qty",
		"vgb_tu_dong"], order_by="vgb_ngay_bep desc", limit_page_length=40)
	return [{"ten": d.name, "ngay": str(d.vgb_ngay_bep),
		"da_chot": 1 if d.docstatus == 1 else 0, "trang_thai": d.status,
		"tong": flt(d.total_planned_qty), "tu_dong": cint(d.vgb_tu_dong)}
		for d in ds]


MAU_IN = "Vagabond - Kế hoạch sản xuất"


def dung_mau_in():
	"""Tạo bản ghi Print Format lần đầu, nếu chưa có. Gọi từ after_migrate.

	`mau_in.dong_bo()` CỐ Ý không tự tạo bản ghi mới, xem tài liệu của nó:
	một bản ghi sinh ra lặng lẽ trong lúc migrate thì không ai biết nó từ
	đâu ra. Nên việc tạo lần đầu nằm ở đây, có tên hàm rõ ràng. Tạo xong thì
	nội dung HTML để nhịp đồng bộ chung giữ, y như mọi mẫu in khác.
	"""
	try:
		if frappe.db.exists("Print Format", MAU_IN):
			return 0
		from vagabond.mau_in import doc_mau
		from vagabond.mau_in.le_in import LE_MM

		doc = frappe.get_doc({
			"doctype": "Print Format", "name": MAU_IN,
			"doc_type": "Production Plan", "module": "Vagabond",
			"standard": "No", "print_format_type": "Jinja",
			"custom_format": 1, "raw_printing": 0, "disabled": 0,
			"margin_top": LE_MM, "margin_bottom": LE_MM,
			"margin_left": LE_MM, "margin_right": LE_MM,
			"html": doc_mau("ke_hoach_san_xuat.html"),
		})
		doc.flags.ignore_permissions = True
		doc.insert(ignore_permissions=True)
		return 1
	except Exception:
		# Khong bao gio duoc lam hong after_migrate.
		frappe.log_error(frappe.get_traceback(), "ke_hoach_sx: dung mau in")
		return 0


def _cong_ty_doc_them():
	if set(frappe.get_roles()) & set(QUYEN_XEM):
		return None
	from vagabond.ncc import _cong_ty_doc
	return _cong_ty_doc()


def _kiem_cong_ty_doc(dt, ten, cong_ty):
	if not frappe.db.exists(dt, {"name": ten, "company": cong_ty}):
		frappe.throw("Phiếu không thuộc công ty đang xem.", frappe.PermissionError)
