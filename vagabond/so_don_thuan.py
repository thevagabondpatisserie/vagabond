# -*- coding: utf-8 -*-
"""v745 Quản lý đơn hàng đặt trước: phần THUẦN (không chạm Frappe).

Anh Việt 08/12/2026: "Đơn hàng khi lên cho ngày nào thì sẽ nằm trong danh sách
đơn hàng của điểm bán (trong tương lai) luôn, kể cả đơn web". Anh chọn màn mới
gộp mọi nguồn, đặt ngay dưới ô Chat tư vấn khách, tên "Quản lý đơn hàng đặt trước".

v1097 (anh Việt chọn 27/12/2026): màn mang tên "Đơn hàng" và gộp luôn Vận đơn. Mỗi
dòng mang khối vận đơn của nó (khoá `vdo`) và thuộc đúng một nhóm việc (nhom_viec):
Cần xử lý, Chờ trả tiền, Cần phân công, Khách tự lấy, Đang giao, Đã giao, Đã huỷ.
Sửa nội dung đơn vẫn đi qua đúng một đường của từng nguồn, không thêm nơi sửa thứ hai.

Nguồn đọc thẳng trong ERP, không chờ Pancake (anh Việt 08/12 chọn thôi lên đơn
chat qua Pancake; việc đó làm ở thread riêng):
  - chat: Vagabond Don Hop Thu đã lên đơn, ngày nhận và cửa hàng trong du_lieu;
  - web: Vagabond Don Web (trang đặt bánh), ngày nhận ngay_nhan;
  - quay: Vagabond Don Web kênh WEBORDER (giao ngay), ngày là ngày đặt;
  - dat_truoc: đơn bánh thiết kế riêng (thiet_ke_rieng.ds_don);
  - si: đơn sỉ web (banh_si.ds_don), chưa gắn điểm bán;
  - pancake: Van Don kéo từ Pancake mà không thuộc đơn chat hay đơn web nào
    (Sales lên tay trên Pancake, đơn tặng).

Một đơn chat hay web đã có Van Don thì GỘP về một dòng: nguồn và điểm theo đơn
gốc, trạng thái giao theo Van Don. Không đếm hai lần.
"""

import datetime
import re
import unicodedata

# Trạng thái chung trên màn (chip có đếm). Màu theo bảng chung 2b.3.
TT = (
	("cho_tt", "Chờ thanh toán"),
	("cho_giao", "Chờ giao"),
	("can_xu", "Cần xử lý"),
	("da_giao", "Đã giao"),
	("da_huy", "Đã huỷ"),
)
NHAN_TT = dict(TT)

NGUON = (
	("chat", "Chat"),
	("web", "Web"),
	("quay", "Web tại quầy"),
	("dat_truoc", "Thiết kế riêng"),
	("si", "Sỉ"),
	("event", "Event"),
	# v975: đơn trong sổ đơn ERP không tới từ chat, web: Sales lên ngoài chat, đơn tặng.
	("tay", "Sales lên"),
	("pancake", "Pancake"),
)
NHAN_NGUON = dict(NGUON)

# v1097: nhóm việc trên màn Đơn hàng. Một dòng chỉ nằm trong đúng một nhóm.
NHOM = (
	("xu", "Cần xử lý"),
	("tra", "Chờ trả tiền"),
	("gan", "Cần phân công"),
	("lay", "Khách tự lấy"),
	("dang", "Đang giao"),
	("xong", "Đã giao"),
	("huy", "Đã huỷ"),
)

# Các ô của Vận đơn mà màn cần để làm việc giao hàng ngay trên dòng và trong đơn.
O_VAN_DON = ("name", "ma_don", "trang_thai", "kenh", "shipper", "diem_pickup", "dia_chi", "lat", "lng", "booking_id", "cuoc_ngoai",
	"tracking_url", "ly_do_loi", "chuyen", "tien_thu_ho", "da_doi_soat", "goi_truoc", "chup_truoc", "tre_khung_gio", "bao_quan",
	"so_kien", "kiem_hop_luc", "roi_bep_luc", "cach_nhan", "tai_xe")

# Cách khách nhận bánh theo đơn (Van Don.cach_nhan).
TU_LAY, GIAO_TAN_NOI = "Tự lấy", "Giao tận nơi"
# Nguồn không có vận đơn nên không có bước phân công.
KHONG_VAN_DON = ("quay", "dat_truoc")

# Cửa sổ đọc mặc định: 7 ngày đã qua tới 60 ngày tới. Màn cho chọn ngày lẻ.
NGAY_LUI = 7
NGAY_TOI = 60
# Khoảng tối đa một lần đọc, chặn ai đó gửi khoảng cả năm.
KHOANG_TOI_DA = 92

# Dòng ghi chú do thẻ Tạo đơn của Chat tư vấn khách viết (hop_thu_thuan.ghi_chu_don).
DAU_CUA_HANG = ("Nhận tại quầy:", "Cửa hàng làm và giao:")

# Màn gốc của từng nguồn (khoá điều hướng của app /bep).
MAN_GOC = {"chat": "HTK", "web": "VD", "tay": "VD", "pancake": "VD", "quay": "DGQ", "dat_truoc": "DDT", "si": "BSI", "event": "EVT"}


def bo_dau(s):
	s = unicodedata.normalize("NFD", str(s or "")).replace("đ", "d").replace("Đ", "D")
	s = "".join(c for c in s if unicodedata.category(c) != "Mn").lower()
	return re.sub(r"[^a-z0-9]+", " ", s).strip()


def _ten_cua(d):
	"""Các cách gọi một điểm: mã, tên, tên ngắn, nhãn pickup ("Pickup tại 9TCV")."""
	ra = []
	for k in ("ma", "ten", "ten_ngan", "ngan", "nhan"):
		v = bo_dau(d.get(k))
		if v and v not in ra:
			ra.append(v)
	return ra


def diem_theo_ten(ten, ds_diem):
	"""Mã điểm có tên trùng (bỏ dấu, hoa thường) với chữ cho trước, không có thì rỗng.

	So TRỌN tên, không so một phần: "District 1" không được khớp "District 10"."""
	t = bo_dau(ten)
	if not t:
		return ""
	for d in ds_diem or []:
		if t in _ten_cua(d):
			return str(d.get("ma") or "")
	return ""


def diem_theo_ghi_chu(ghi_chu, ds_diem):
	"""Đơn Pancake do thẻ Tạo đơn của Chat tư vấn khách lên có dòng
	"Cửa hàng làm và giao: X" hoặc "Nhận tại quầy: X". Đọc X ra mã điểm."""
	for dong in str(ghi_chu or "").splitlines():
		dong = dong.strip()
		for dau in DAU_CUA_HANG:
			if dong.startswith(dau):
				ma = diem_theo_ten(dong[len(dau):], ds_diem)
				if ma:
					return ma
	return ""


def _dau_dia_chi(s):
	"""Phần số nhà và tên đường (trước dấu phẩy đầu), đã bỏ dấu."""
	return bo_dau(str(s or "").split(",")[0])


def diem_theo_dia_chi(dia_chi, ds_diem):
	"""Đơn web tự lấy: địa chỉ đơn là địa chỉ cửa hàng (trình biên tập web).
	Khớp khi số nhà và tên đường trùng; trùng hai điểm thì không đoán."""
	dau = _dau_dia_chi(dia_chi)
	if not dau:
		return ""
	khop = [str(d.get("ma") or "") for d in ds_diem or [] if _dau_dia_chi(d.get("dia_chi")) == dau]
	return khop[0] if len(khop) == 1 else ""


def diem_cua_don(d, ds_diem):
	"""Điểm ghi trên ĐƠN hiện tại, chép sang vận đơn mỗi lượt đồng bộ: dòng cửa hàng trong ghi chú, rồi địa chỉ cửa hàng của
	đơn tự lấy. Khác với diem_pickup là điểm Sales đã phân công. Một phép cho màn Đơn hàng và lượt đồng bộ. THUẦN."""
	return diem_theo_ghi_chu(d.get("ghi_chu"), ds_diem) or (diem_theo_dia_chi(d.get("dia_chi"), ds_diem) if hen_tu_lay(d) else "")


def lech_diem(d, ds_diem):
	"""Mã điểm ghi trên đơn khi đơn tự lấy đang phân công ở điểm KHÁC, rỗng là khớp hoặc chưa phân công. THUẦN."""
	gan, don = str(d.get("diem_pickup") or "").upper(), diem_cua_don(d, ds_diem) if hen_tu_lay(d) else ""
	return don if gan and don and gan != don.upper() else ""


def theo_diem_lay(cu, moi, ds_diem):
	"""Khách đổi cửa hàng lấy bánh sau khi Sales đã phân công: điểm phân công đi theo đơn. Chỉ theo khi trước đó hai bên đang
	khớp; Sales cố ý chọn điểm khác, hay bánh đang được chở tới điểm cũ, thì giữ nguyên và màn báo lệch. THUẦN."""
	nay = dict(cu, **moi)
	gan = str(nay.get("diem_pickup") or "").upper()
	if not gan or not hen_tu_lay(cu) or not hen_tu_lay(nay) or cu.get("shipper") or cu.get("booking_id") or cu.get("trang_thai") == "Đang giao":
		return {}
	truoc, sau = diem_cua_don(cu, ds_diem), diem_cua_don(nay, ds_diem)
	return {"diem_pickup": sau} if truoc and sau and truoc != sau and gan == truoc.upper() else {}


def gio_tu_khung(khung):
	"""'13h - 15h' giữ nguyên; rỗng thì rỗng."""
	return str(khung or "").strip()


def gio_tu_datetime(v):
	"""'2026-12-24 13:00:00' -> '13:00'; 00:00 coi như chưa hẹn giờ."""
	m = re.search(r"(\d{2}):(\d{2})", str(v or "")[10:])
	if not m or (m.group(1), m.group(2)) == ("00", "00"):
		return ""
	return "%s:%s" % (m.group(1), m.group(2))


def tt_van_don(trang_thai):
	"""Trạng thái giao của Van Don ra trạng thái chung; rỗng nếu chưa biết."""
	t = str(trang_thai or "").strip()
	if t in ("Chờ giao", "Đang giao", "Chờ khách lấy"):
		return "cho_giao"
	if t == "Đã giao":
		return "da_giao"
	if t == "Không giao được":
		return "can_xu"
	if t in ("Huỷ", "Hủy"):
		return "da_huy"
	return ""


def tt_chat(d_trang_thai, thanh_toan, da_tra, vd_tt="", huy=False):
	"""Đơn chat: huỷ khi Pancake đã báo huỷ (dấu huy_luc của đơn chat, có cả khi chưa
	có Van Don, BL-14); giao theo Van Don khi đã có; còn lại chờ thanh toán nếu khách
	chọn chuyển khoản/thẻ mà chưa trả, ngược lại chờ giao."""
	if huy:
		return "da_huy"
	g = tt_van_don(vd_tt)
	if g in ("da_giao", "da_huy", "can_xu"):
		return g
	if str(d_trang_thai or "") != "Đã lên đơn":
		return "cho_tt"
	if thanh_toan in ("chuyen_khoan", "the") and not da_tra:
		return "cho_tt"
	return "cho_giao"


def tt_web(trang_thai, tt_thu, thanh_toan, vd_tt=""):
	"""Đơn web: huỷ khi Don Web đã huỷ; giao theo Van Don; chưa thu online mà
	khách chọn trả online thì chờ thanh toán."""
	if str(trang_thai or "") == "Da huy":
		return "da_huy"
	g = tt_van_don(vd_tt)
	if g in ("da_giao", "da_huy", "can_xu"):
		return g
	# Mã cách trả của đơn web (thanh_toan_web_thuan): bank, card, atm trả trước;
	# cash là đơn cũ trả khi nhận. v808: quay (Trả tại cửa hàng) cũng chờ thanh toán
	# tới khi quầy thu ở màn Thu tiền đơn web (tt_thu lấy từ thu_ho_quay.tt_thu_gop).
	tra_online = str(thanh_toan or "").strip().lower() in ("bank", "card", "atm", "quay")
	if tra_online and str(tt_thu or "") != "Da thu":
		return "cho_tt"
	return "cho_giao"


TT_QUAY = {"Chờ trả tiền": "cho_tt", "Chờ quầy xác nhận": "can_xu", "Đã xác nhận": "cho_giao", "Đã gọi xe": "cho_giao",
	"Đã giao": "da_giao", "Từ chối": "da_huy"}
TT_TKR = {"cho_coc": "cho_tt", "da_coc": "cho_giao", "du_tien": "cho_giao", "da_giao": "da_giao", "da_huy": "da_huy"}
TT_SI = {"cho_tt": "cho_tt", "cho_giao": "cho_giao", "da_giao": "da_giao", "da_huy": "da_huy"}


def so_luong(v):
	"""Số lượng món: số nguyên thì trả số nguyên, số lẻ (đơn event đặt theo ký) giữ phần lẻ. THUẦN."""
	x = round(float(v or 0), 3)
	return int(x) if x == int(x) else x


def dong(nguon, ma, ngay, khach, mon, diem="", gio="", tt="cho_giao", nhan_tt=None, tu_lay=0, mo="", sdt="",
		dia_chi="", pancake_id="", tien=None, ghi_chu="", thu=None, loi_chuc="", sales=""):
	"""Một dòng chung của màn. mon: [{ma, ten, sl, dvt}], dvt bỏ trống là cái.

	thu: tiền quầy hay shipper phải thu khi trao bánh (None là nguồn không theo
	dõi, như sỉ trả sau); chốt một lần ở chot_thu. loi_chuc: chữ viết lên bánh
	(cột Ghi chú để in của Pancake). sales: tên Sales phụ trách."""
	return {
		"khoa": "%s:%s" % (nguon, ma), "nguon": nguon, "nhan_nguon": NHAN_NGUON.get(nguon, nguon), "ma": str(ma or ""),
		"ngay": str(ngay or "")[:10], "gio": gio or "", "khach": str(khach or "").strip(), "sdt": str(sdt or ""),
		"mon": [{"ma": str(m.get("ma") or ""), "ten": str(m.get("ten") or m.get("ma") or ""),
			"sl": so_luong(m.get("sl")), **({"dvt": str(m["dvt"])} if str(m.get("dvt") or "cái").strip().lower() not in ("cái", "nos") else {})} for m in (mon or []) if (m.get("ten") or m.get("ma"))],
		"diem": diem or "", "tu_lay": 1 if tu_lay else 0, "dia_chi": str(dia_chi or ""),
		"tt": tt, "nhan_tt": nhan_tt or NHAN_TT.get(tt, ""), "mo": mo or "", "man": MAN_GOC.get(nguon, ""),
		"pancake_id": str(pancake_id or ""), "tien": tien, "ghi_chu": str(ghi_chu or "")[:200],
		"thu": thu, "loi_chuc": str(loi_chuc or "").strip()[:200], "sales": str(sales or "").strip(),
		# Nguyên văn để ghi_chu_don tách phần, so_don bỏ trước khi gửi về màn; đừng đặt tên bắt đầu bằng "_" vì chot_thu bỏ sớm (loi_chuc cắt 200 chữ là mất thiệp của bánh sau).
		"chu_ghi": str(loi_chuc or "").strip(), "chu_khac": str(ghi_chu or "").strip(),
	}


def gan_khach_cu(rows, so, dau):
	"""THUẦN: r["khach_cu"] 1 hoặc 0. so: {khoá dòng: số}; dau: {số: ngày mua lần đầu}. Mua lần đầu đúng ngày lên đơn là
	chính đơn này nên vẫn là khách mới. Nguồn không ghi ngày lên đơn thì so với ngày nhận."""
	for r in rows:
		s = so.get(r["khoa"])
		if s:
			r["khach_cu"] = 1 if dau.get(s) and dau[s][:10] < str(r.get("tao") or r.get("ngay") or "")[:10] else 0


def ma_tran(ma):
	"""Mã chỉ còn chữ và số, viết hoa: khách đọc có gạch hay không (nội dung chuyển khoản bỏ gạch) đều so được. THUẦN."""
	return re.sub(r"[^A-Z0-9]", "", bo_dau(ma).upper())


def giong_ma(ma):
	"""Chuỗi đủ dài và có số thì mới đi tìm như một mã đơn. Số điện thoại không phải mã. THUẦN."""
	k = ma_tran(ma)
	return len(k) >= 5 and bool(re.search(r"[0-9]", k)) and not re.match(r"^(0|84)[0-9]{8,}$", k)


def la_do_kem(ma, bep):
	"""Dĩa, nĩa, nến, phí giao: đếm riêng để số bánh cần chuẩn bị là số bánh thật. THUẦN.
	bep: các mã bếp làm trong khoảng đang đọc, None khi đọc hỏng (không đoán). Rỗng vẫn là câu trả lời thật."""
	return bep is not None and bool(ma) and ma not in bep


MA_TOI_DA = 20


def tach_ma(chu):
	"""Nhiều mã dán một lượt, cách nhau bằng dấu cách, dấu phẩy hay xuống dòng: ["101495", "101496"]. Trống khi chữ gõ
	không phải nhiều mã (một mã có dấu cách, tên khách, số điện thoại viết rời). THUẦN. Cùng phép với sddNhieuMa ở màn."""
	ds = [x for x in re.split(r"[\s,;]+", str(chu or "").strip()) if x]
	if len(ds) < 2 or re.match(r"^\+?(0|84)[0-9]{8,10}$", "".join(ds)) or not all(giong_ma(x) for x in ds):
		return []
	ra, da = [], set()
	for x in ds:
		if ma_tran(x) not in da:
			da.add(ma_tran(x))
			ra.append(x)
	return ra[:MA_TOI_DA]


# Đơn mới (anh Việt giao 29/12/2026, Sales báo sót đơn): nơi ghi "đã mở" là View Log của Frappe, theo chứng từ gốc của đơn.
XEM_DT = {"web": "Vagabond Don Web", "so": "Vagabond So Don", "vd": "Van Don", "dat": "Sales Order"}
MOI_NGAY = 7


def khoa_xem(r):
	"""Các chứng từ mang đơn này, đầu danh sách là nơi ghi khi mở: ["web:DW-1", "so:VGB1", "vd:VD-1"]. THUẦN.
	Đơn web có mã VGB sau khi vào sổ, có vận đơn sau nữa: hỏi đủ mọi nơi để đơn đã mở không thành Mới lần nữa."""
	ds = []
	if r.get("nguon") in ("web", "quay") and r.get("mo"):
		ds.append("web:" + r["mo"])
	if r.get("don_erp"):
		ds.append("so:" + r["don_erp"])
	if r.get("nguon") in ("dat_truoc", "si") and r.get("mo"):
		ds.append("dat:" + r["mo"])
	if r.get("vd"):
		ds.append("vd:" + r["vd"])
	return ds


def la_moi(r, da_mo, tu):
	"""Đơn chưa nhân viên bán hàng nào mở. tu: mốc 'YYYY-MM-DD HH:MM', đơn lên trước đó thì thôi. THUẦN.
	Đơn Sales tự lên thì người lên đã biết; đơn đã có người giao, đang giao, đã xong thì đã có người xử lý."""
	if da_mo or not r.get("xem") or not r.get("dat") or r["dat"] < tu:
		return False
	if r.get("nguon") in ("chat", "tay", "event") and r.get("sales"):
		return False
	v = r.get("vdo") or {}
	return r.get("nhom") in ("xu", "tra", "gan", "lay") and not v.get("shipper") and not v.get("booking_id")


def ma_nguon(r, tang=""):
	"""Các mã riêng của nơi đơn sinh ra, để hiện cạnh mã chính: [{nhan, ma}]. THUẦN.

	Anh Việt 28/12/2026 09:31: khách nói chuyện bằng mã của nơi khách đặt, không biết mã nội bộ của tiệm.
	r["ma_goc"]: [(nhãn, mã)] do phần đọc nguồn ghi. tang: số phiếu tặng của đơn tặng. Mã trùng mã chính thì thôi."""
	ds = list(r.get("ma_goc") or [])
	giao = str((r.get("vdo") or {}).get("ma_don") or "")
	if giao.isdigit():
		ds.append(("Pancake", giao))
	if tang:
		ds.append(("Phiếu tặng", tang))
	ra, da = [], {ma_tran(r.get("ma"))}
	for nhan, ma in ds:
		k = ma_tran(ma)
		if k and k not in da:
			da.add(k)
			ra.append({"nhan": nhan, "ma": str(ma)})
	return ra


def gop_tim_ma(ds):
	"""Bỏ dòng trùng đơn (đơn gốc và vận đơn của nó), giữ dòng đứng trước. Dòng có ngày thắng dòng không ngày. THUẦN."""
	ra, vi_tri = [], {}
	for x in ds or []:
		k = x["khoa"]
		if k not in vi_tri:
			vi_tri[k] = len(ra)
			ra.append(x)
		elif x["ngay"] and not ra[vi_tri[k]]["ngay"]:
			ra[vi_tri[k]] = x
	return ra


def banh_truoc(mon, bep):
	"""(món xếp lại, số món là bánh): bánh đứng trước, phụ thu giao hàng, dĩa, nĩa, nến, thiệp đứng sau, mỗi
	nhóm giữ thứ tự trên đơn. bep: các mã bếp phải làm (don_ve_erp.mon_bep_lam). THUẦN."""
	banh = [m for m in mon or [] if m.get("ma") in bep]
	return banh + [m for m in mon or [] if m.get("ma") not in bep], len(banh)


def khoi_van_don(d):
	"""Khối vận đơn của một dòng: chỉ ô có giá trị, để gói gửi về máy không phình. THUẦN."""
	return {k: d.get(k) for k in O_VAN_DON if d.get(k) not in (None, "", 0)}


def nhom_viec(r):
	"""Nhóm việc của MỘT dòng, nơi duy nhất quyết định (ô số, bộ lọc và nút trên dòng đều đọc r["nhom"]).

	Đơn đã giao, đã huỷ, cần xử lý theo trạng thái chung. Đơn đang đi trên đường thì là Đang
	giao dù khách chưa trả: việc kế tiếp là giao, không phải đòi tiền. Đơn chờ giao mà đã có
	người giao cũng là Đang giao (anh Việt chốt 04/09/2026). Khách ra điểm lấy thì ở Khách tự
	lấy kể cả lúc bánh đang được chở tới điểm đó (05/09/2026). Khách mới HẸN tự lấy thì vẫn Cần
	phân công: Sales gắn điểm lấy mới sang Khách tự lấy (28/12/2026). Đơn không có vận đơn để phân
	công (tại quầy, bánh thiết kế riêng) thì giữ ở Khách tự lấy. THUẦN."""
	tt = r.get("tt")
	if tt in ("da_huy", "da_giao", "can_xu"):
		return {"da_huy": "huy", "da_giao": "xong", "can_xu": "xu"}[tt]
	v = r.get("vdo") or {}
	ra_diem = bool(v.get("diem_pickup")) or v.get("trang_thai") == "Chờ khách lấy"
	if not ra_diem and (v.get("trang_thai") == "Đang giao" or v.get("shipper")):
		return "dang"
	# Đơn web tại quầy không có vận đơn: xe đã gọi thì chữ trạng thái của quầy nói.
	if r.get("nguon") == "quay" and r.get("nhan_tt") == "Đã gọi xe":
		return "dang"
	if tt == "cho_tt":
		return "tra"
	return "lay" if ra_diem or (r.get("tu_lay") and r.get("nguon") in KHONG_VAN_DON) else "gan"


def cac_o(r):
	"""Các ô số mà một dòng được đếm và lọc, từ nhom và tt đã chốt. Nơi duy nhất quyết định, màn chỉ đọc r["o"].

	Trả tiền và phân công là hai việc riêng, đơn thiếu cả hai thì nằm ở cả hai ô (anh Việt 28/12/2026 16:36):
	- chưa ai nhận giao, chưa gắn điểm lấy thì ở Cần phân công dù khách chưa trả;
	- phân công trước rồi mà tiền chưa về thì vẫn ở Chờ trả tiền, không mất dấu khoản phải đòi. THUẦN."""
	nhom = r.get("nhom")
	if nhom in ("xu", "xong", "huy"):
		return [nhom]
	v = r.get("vdo") or {}
	ra = {nhom}
	if r.get("tt") == "cho_tt":
		ra.add("tra")
		if nhom == "tra" and r.get("nguon") not in KHONG_VAN_DON and not (v.get("diem_pickup") or v.get("trang_thai") == "Chờ khách lấy"):
			ra.add("gan")
	return [k for k, _ten in NHOM if k in ra]


def hen_tu_lay(d):
	"""Khách hẹn tự lấy hay giao tận nơi, theo ĐƠN chứ không theo người đang chở. Vận đơn lập trước v1134
	chưa có ô cach_nhan thì đọc theo kênh như cũ. THUẦN."""
	cach = d.get("cach_nhan")
	return cach == TU_LAY if cach else d.get("kenh") == "Khách tự lấy"


O_GAN = ("shipper", "kenh", "diem_pickup", "trang_thai")
TT_KET = ("Đã giao", "Không giao được", "Huỷ")


def _cau_gan(doi, ten_nguoi, ten_diem):
	"""Một lần đổi vận đơn thành câu đọc được. doi {ô: (cũ, mới)}."""
	kenh_nha = ("", "Shipper nội bộ", "Khách tự lấy")
	c, m = {o: str(v[0] or "") for o, v in doi.items()}, {o: str(v[1] or "") for o, v in doi.items()}
	ra = []
	if m.get("shipper"):
		ra.append("Phân công cho " + ten_nguoi(m["shipper"]))
	elif c.get("shipper"):
		ra.append("Gỡ người giao " + ten_nguoi(c["shipper"]))
	if m.get("kenh", "") not in kenh_nha:
		ra.append("Giao bằng xe " + m["kenh"])
	elif c.get("kenh", "") not in kenh_nha:
		ra.append("Gỡ xe " + c["kenh"])
	if m.get("diem_pickup"):
		ra.append("Khách lấy tại " + ten_diem(m["diem_pickup"]))
	elif c.get("diem_pickup"):
		ra.append("Gỡ điểm lấy " + ten_diem(c["diem_pickup"]))
	if m.get("trang_thai") in TT_KET:
		ra.append(m["trang_thai"])
	# Lượt đầu chỉ ghi cách nhận cho vận đơn cũ thì cũ rỗng: không phải khách đổi.
	if c.get("cach_nhan") and m.get("cach_nhan"):
		ra.insert(0, "Đơn đổi sang " + m["cach_nhan"].lower())
	elif not ra and m.get("kenh") == "Khách tự lấy":
		ra.append("Chuyển sang khách tự lấy")
	if not ra and m.get("trang_thai"):
		ra.append("Chuyển sang " + m["trang_thai"])
	return ". ".join(ra)


def _ai_sua_don(vet, doi, luc, boi=""):
	"""Hệ thống đổi vận đơn vì có người sửa ĐƠN: lấy người đó từ vết sửa gần nhất trước lượt đổi, đúng việc đã đổi. Không thấy thì rỗng.
	boi: người đứng tên lượt đổi. Huỷ đơn đổi vận đơn TRƯỚC rồi mới ghi vết trong cùng lượt bấm, nên vết của chính người đó trong một phút sau vẫn tính."""
	han = str(datetime.datetime.fromisoformat(luc) + datetime.timedelta(minutes=1))
	dau = (("Đổi sang khách tự lấy", "Đổi sang giao tận nơi", "Cách nhận:") if "cach_nhan" in doi else ("Đổi cửa hàng", "Cửa hàng:") if "diem_pickup" in doi
		else ("Huỷ đơn",) if str((doi.get("trang_thai") or ("", ""))[1]) == "Huỷ" else ())
	for x in sorted(vet or [], key=lambda x: str(x["luc"]), reverse=True):
		if dau and str(x["luc"])[:19] <= (han if boi and x.get("ai") == boi else luc) and any(c.startswith(dau) for c in re.sub("^Sửa đơn: ", "", str(x["chu"])).split("; ")):
			return x.get("ai") or ""
	return ""


def lich_su_gan(vd, sua=None, may=None, ten_nguoi=str, ten_diem=str, vet=None):
	"""Ai hay hệ thống gắn người giao, xe, điểm lấy cho vận đơn, lúc nào. Cũ trước mới sau. THUẦN.

	vd: vận đơn hiện tại. sua: [{luc, ai, doi: {ô: (cũ, mới)}}] lần lưu có người bấm, ai rỗng là hệ thống. may: các ô lượt đồng bộ
	đổi theo đơn [{luc, o, cu, moi, ai}], ai là người đứng tên lượt đó. vet: vết sửa trên đơn gốc [{luc, ai, chu}], để lượt đổi theo đơn mang tên người đã sửa đơn. Dòng đầu nói cách nhận lúc vận đơn lập, vì nhãn Khách tự lấy có ngay từ lúc đó."""
	nhom, boi, l = {}, {}, ""
	for x in sorted(may or [], key=lambda x: str(x["luc"])):
		# Một lượt đồng bộ ghi mỗi ô một dòng, có thể vắt qua giây kế: cách nhau dưới 2 giây và ô chưa có thì vẫn là một lượt.
		nay = str(x["luc"])[:19]
		if not l or x["o"] in nhom[l] or (datetime.datetime.fromisoformat(nay) - datetime.datetime.fromisoformat(l)).total_seconds() > 2:
			l = nay
		nhom.setdefault(l, {})[x["o"]] = (x["cu"], x["moi"])
		boi.setdefault(l, x.get("ai") or "")
	dau = next((g["cach_nhan"][0] for _l, g in sorted(nhom.items()) if g.get("cach_nhan") and g["cach_nhan"][0]), vd.get("cach_nhan"))
	ra = [{"luc": str(vd.get("creation") or "")[:16], "cau": "Lập vận đơn" + (", khách hẹn tự lấy" if dau == TU_LAY else ", giao tận nơi" if dau else ""), "ai": ""}]
	tiep = [(str(x["luc"])[:19], x.get("ai") or "", {o: v for o, v in x["doi"].items() if o in O_GAN}) for x in sua or []]
	tiep += [(l, _ai_sua_don(vet, g, l, boi[l]), g) for l, g in nhom.items()]
	for luc, ai, doi in sorted(tiep, key=lambda x: x[0]):
		cau = _cau_gan(doi, ten_nguoi, ten_diem)
		if cau:
			ra.append({"luc": luc[:16], "cau": cau, "ai": ten_nguoi(ai) if ai else ""})
	return ra


def theo_cach_nhan(cu, tu_lay):
	"""Đơn gốc đổi giữa tự lấy và giao tận nơi thì vận đơn đổi theo. Trả các ô phải ghi, rỗng là không đổi. THUẦN.

	Đang có người chở hay đã đặt xe thì chỉ ghi cách nhận mới, không gỡ người chở: bánh đang trên đường,
	Sales thấy dấu đơn vừa đổi rồi tự gọi. Vận đơn cũ đã gắn điểm mà chưa ghi cách nhận thì không biết
	khách hẹn gì lúc đầu nên chỉ ghi lần đầu, không gỡ điểm Sales đã gắn."""
	moi = TU_LAY if tu_lay else GIAO_TAN_NOI
	truoc = cu.get("cach_nhan")
	if truoc == moi:
		return {}
	ra = {"cach_nhan": moi}
	if cu.get("shipper") or cu.get("booking_id") or cu.get("trang_thai") == "Đang giao" or (not truoc and cu.get("diem_pickup")):
		return ra
	if not truoc and hen_tu_lay(cu) == bool(tu_lay):
		return ra
	if tu_lay:
		return ra if cu.get("diem_pickup") else dict(ra, kenh="Khách tự lấy", trang_thai="Chờ giao")
	return dict(ra, kenh="Shipper nội bộ", diem_pickup="", trang_thai="Chờ giao")


def con_tra_lai(phai_tra, da_tra):
	"""Khách trả dư bao nhiêu, dưới một đồng là không dư. THUẦN."""
	du = round(float(da_tra or 0) - float(phai_tra or 0))
	return int(du) if du >= 1 else 0


def chot_diem_giao_web(gia_tri, mac_dinh, khong_chon):
	"""Giá trị ô điểm đơn web giao: ô trống (chưa từng lưu) là mặc định anh chốt;
	dấu khong_chon là người quản lý đã chọn "Chưa chọn" (trả rỗng)."""
	v = str(gia_tri if gia_tri is not None else "").strip().upper()
	if not v:
		return mac_dinh
	if v == khong_chon:
		return ""
	return v


def chot_ngay(rows, ngay_vd, tu, den):
	"""Ngày nhận hiện hành của đơn chat, web: ngày giao trên Van Don cùng mã
	Pancake. Sales dời lịch trên Pancake thì Van Don đổi theo (_theo_ngay_giao),
	đơn gốc giữ ngày cũ. ngay_vd: {pancake_id: (ngay, gio)}. Trả dòng còn trong
	khoảng [tu, den] theo ngày hiện hành, bỏ dòng trùng khoá."""
	ra, da = [], set()
	for r in rows or []:
		r = dict(r)
		pid = str(r.get("pancake_id") or "")
		v = (ngay_vd or {}).get(pid) if pid else None
		# Ngày và giờ chốt độc lập: Sales có thể chỉ đổi giờ trong cùng ngày (Codex #682 v2).
		if v and str(v[0] or "")[:10]:
			r["ngay"] = str(v[0])[:10]
		if v and v[1]:
			r["gio"] = v[1]
		if r.get("khoa") in da or not trong_khoang(r.get("ngay"), tu, den):
			continue
		da.add(r.get("khoa"))
		ra.append(r)
	return ra


def gop_van_don(rows, ds_vd):
	"""Gộp Van Don vào dòng chat/web cùng đơn Pancake; Van Don còn lại thành
	dòng nguồn Pancake. Trả danh sách mới, không đổi danh sách vào.

	ds_vd: [{pancake_id, trang_thai, ...dòng đã dựng sẵn ở khoá 'dong'}]."""
	theo_id = {}
	ra = []
	for r in rows or []:
		r = dict(r)
		if r.get("pancake_id"):
			theo_id[r["pancake_id"]] = r
		ra.append(r)
	for v in ds_vd or []:
		pid = str(v.get("pancake_id") or "")
		goc = theo_id.get(pid) if pid else None
		if goc is not None:
			goc["vd"] = v.get("name") or ""
			if v["dong"].get("vdo"):
				goc["vdo"] = v["dong"]["vdo"]
			goc["_vd_tt"] = v.get("trang_thai") or ""
			goc["_vd_cod"] = v.get("tien_thu_ho")
			# Tiền thu khi giao: Van Don (thu hộ Pancake) là nguồn hiện hành khi đã có.
			if v.get("tien_thu_ho") is not None:
				goc["thu"] = v.get("tien_thu_ho")
			# Lịch giao (giờ, địa chỉ) và lời chúc Sales sửa trên Pancake thì Van Don
			# đổi theo, đơn gốc không: Van Don thắng khi có giá trị (cùng loại Codex #682 v2).
			for k in ("gio", "dia_chi", "loi_chuc", "chu_ghi"):
				if v["dong"].get(k):
					goc[k] = v["dong"][k]
			# Khách đổi bánh sau khi đặt: đơn web, đơn chat giữ món lúc khách gửi, vận đơn theo đơn mới nhất (v1160, đơn 101077).
			if v["dong"].get("mon"):
				goc["mon"] = v["dong"]["mon"]
			# Khách đổi cách nhận sau khi đặt: đơn web giữ cách nhận lúc khách gửi, vận đơn theo đơn mới nhất.
			if (v["dong"].get("vdo") or {}).get("cach_nhan") and bool(goc.get("tu_lay")) != bool(v["dong"].get("tu_lay")):
				goc.update({"tu_lay": v["dong"].get("tu_lay"), "dia_chi": v["dong"].get("dia_chi") or "",
					"diem": v["dong"].get("diem") or goc.get("diem")})
			# Khách đổi cửa hàng lấy bánh: đơn web giữ cửa hàng lúc khách gửi, vận đơn theo đơn mới nhất (Loan Anh 01/01/2027).
			if v["dong"].get("diem") and (not goc.get("diem") or (goc.get("tu_lay") and v["dong"].get("tu_lay"))):
				goc["diem"] = v["dong"]["diem"]
			continue
		ra.append(v["dong"])
	for r in ra:
		chot_tt(r)
	return ra


def gop_si(rows, ds_vd):
	"""Ghép vận đơn vào dòng đơn sỉ cùng phiếu đặt. Vận đơn không có dòng đơn (người xem không có quyền
	đơn sỉ) đứng riêng một dòng. THUẦN.

	Đơn đã huỷ giữ Đã huỷ; vận đơn đã huỷ coi như chưa có, đơn có hoá đơn mà vận đơn huỷ (chua_toi)
	thì vẫn Cần phân công. Còn lại việc giao theo vận đơn: hoá đơn xuất
	lúc bánh rời kho nên có hoá đơn chưa phải là đã tới quán. Đã giao mà chưa có hoá đơn thì vào Cần xử
	lý để không sót hoá đơn."""
	theo = {v["don_si"]: v["dong"] for v in ds_vd or [] if v["dong"].get("nhan_tt") != "Huỷ"}
	ra = []
	for r in rows or []:
		v = theo.pop(r.get("mo"), None)
		if v and r.get("tt") != "da_huy":
			co_hd = r.get("tt") == "da_giao"
			r = dict(r, vd=v["vd"], vdo=v.get("vdo"), gio=v.get("gio") or r.get("gio"), dia_chi=v.get("dia_chi") or "",
				sdt=v.get("sdt") or "")
			if v["tt"] == "da_giao" and not co_hd:
				r.update({"tt": "can_xu", "nhan_tt": "Chờ xuất hoá đơn", "cho_hoa_don": 1})
			elif v["tt"] == "can_xu" or co_hd:
				r.update({"tt": v["tt"], "nhan_tt": NHAN_TT.get(v["tt"], "")})
		elif r.get("chua_toi") and r.get("tt") == "da_giao":
			r = dict(r, tt="cho_giao", nhan_tt=NHAN_TT["cho_giao"])
		ra.append(r)
	return ra + list(theo.values())


def dong_event(ev, tien, hom_nay, da_lap=False):
	"""Một đơn event thành dòng của màn. ev: don_event._tom_tat; tien: don_event._tien_don. THUẦN.

	Còn phải thu mà không phải khách trả sau hoá đơn thì là Chờ thanh toán, vẫn phân công trước được. Tiền không giao cho
	người giao thu nên thu luôn 0. Đơn cũ hơn hôm qua mà chưa từng có vận đơn là đơn giao từ trước khi có màn này: ghi Đã qua
	ngày giao, không bắt ai phân công lại (da_lap: đơn từng có vận đơn, kể cả đã huỷ, thì vẫn phải thấy)."""
	con, tra_sau = int(tien.get("con") or 0), 1 if tien.get("tra_sau") else 0
	qua = not da_lap and (_so_ngay(hom_nay) - _so_ngay(ev["ngay"]) > 1)
	tt = "da_huy" if ev.get("trang_thai") == "Huỷ" else "da_giao" if qua else "cho_tt" if con > 0 and not tra_sau else "cho_giao"
	r = dong("event", ev["ma"], ev["ngay"], ev.get("ten_khach") or ev.get("ten"), ev.get("mon"), gio=ev.get("gio"), tt=tt,
		nhan_tt="Đã qua ngày giao" if tt == "da_giao" else None, mo=ev["name"], sdt=ev.get("sdt_khach"), dia_chi=ev.get("dia_diem"),
		tien=tien.get("gia_tri"), ghi_chu="In logo, thiệp: %s" % ev["noi_dung_in"] if ev.get("co_in") else "", thu=0, sales=ev.get("sales"))
	r.update({"ten_event": ev.get("ten") or "", "loai_event": ev.get("ten_loai") or "", "con": con, "tra_sau": tra_sau,
		"da_thu": int(tien.get("da_ghi_so") or 0) + int(tien.get("cho_ghi_so") or 0), "phan_cong": 1 if tt in ("cho_tt", "cho_giao") else 0,
		"tao": str(ev.get("tao") or "")[:16]})
	return r


def _so_ngay(s):
	return datetime.date(*(int(x) for x in str(s)[:10].split("-"))).toordinal()


def gop_event(rows, ds_vd):
	"""Ghép vận đơn vào dòng đơn event. Đơn huỷ giữ Đã huỷ, vận đơn huỷ coi như chưa phân công. Vận đơn không có dòng đơn
	(người xem không có quyền đơn event) đứng riêng. THUẦN."""
	theo = {v["don_event"]: v["dong"] for v in ds_vd or [] if v["dong"].get("nhan_tt") != "Huỷ"}
	ra = []
	for r in rows or []:
		v = theo.pop(r.get("mo"), None)
		if v and r.get("tt") != "da_huy":
			r = dict(r, vd=v["vd"], vdo=v.get("vdo"), gio=r.get("gio") or v.get("gio"))
			if v["tt"] in ("da_giao", "can_xu"):
				r.update({"tt": v["tt"], "nhan_tt": NHAN_TT.get(v["tt"], "")})
		ra.append(r)
	return ra + list(theo.values())


def ap_phieu_dat(r, tien, da_giao, tien_mat):
	"""Đơn chat lên thẳng ERP (v747, mã CHT) không có Van Don: tổng, còn phải thu
	và huỷ đọc từ phiếu đặt qua don_chat_erp.tom_tat (MỘT nguồn tiền của đơn chat
	ERP); da_giao khi phiếu đặt đã ra hoá đơn. THUẦN.

	tien: kết quả tom_tat (None là không đọc được phiếu: giữ dòng như cũ).
	Tiền mặt: quầy thu phần còn lại khi trao bánh. Chuyển khoản còn thiếu là chờ
	thanh toán, không thu khi giao."""
	if not tien:
		return r
	con = max(0, int(round(float(tien.get("con_lai") or 0))))
	if tien.get("tong") is not None:
		r["tien"] = tien.get("tong")
	r["thu"] = con if tien_mat else 0
	if tien.get("huy"):
		r["_erp_tt"] = "da_huy"
	elif da_giao:
		r["_erp_tt"] = "da_giao"
	else:
		r["_erp_tt"] = "cho_giao" if tien_mat or con <= 0 else "cho_tt"
	return r


def chot_tt(r):
	"""Tính lại trạng thái dòng chat/web sau khi gộp Van Don, rồi bỏ khoá phụ.

	Đơn chat lên thẳng ERP (mã CHT) theo phiếu đặt (ap_phieu_dat). Đơn chat qua
	Pancake chỉ biết khách đã chuyển khoản qua Van Don: đã có Van Don mà tiền thu
	hộ về 0 là khách đã trả."""
	vd_tt = r.get("_vd_tt") or ""
	tu_the = r.get("nguon") in ("chat", "tay") and "_d_tt" in r
	if r.get("nguon") == "chat" and r.get("_erp_tt"):
		r["tt"] = r["_erp_tt"]
	elif tu_the:
		cod = r.get("_vd_cod")
		da_tra = bool(r.get("vd")) and cod is not None and float(cod or 0) <= 0
		r["tt"] = tt_chat(r.get("_d_tt"), r.get("_pt"), da_tra, vd_tt, r.get("_huy"))
	elif r.get("nguon") == "web" and "_web_tt" in r:
		r["tt"] = tt_web(r.get("_web_tt"), r.get("_thu"), r.get("_pt"), vd_tt)
	if tu_the or r.get("nguon") in ("chat", "web"):
		r["nhan_tt"] = NHAN_TT.get(r["tt"], "")
	for k in [k for k in r if k.startswith("_")]:
		r.pop(k)
	return r


def chot_thu(r):
	"""Tiền cần thu khi giao của MỘT dòng, nơi duy nhất màn đọc (dòng, tổng ngày):
	đơn đã giao hay huỷ là 0; số âm về 0; nguồn không theo dõi giữ None."""
	v = r.get("thu")
	if v is None:
		r["nhan_thu"] = nhan_thu(r)
		return r
	try:
		v = float(v)
	except (TypeError, ValueError):
		v = 0.0
	r["thu"] = 0 if r.get("tt") in ("da_giao", "da_huy") or v <= 0 else int(round(v))
	r["nhan_thu"] = nhan_thu(r)
	return r


def nhan_thu(r):
	"""Chữ dòng "Cần thu khi giao" khi không có tiền phải thu (BL-14): tách chưa trả,
	đã trả, đã huỷ. Trước đây mọi số 0 đều là "Không còn phải thu", đơn chờ chuyển
	khoản đọc như đã trả. Có tiền phải thu thì rỗng (màn hiện số tiền). THUẦN."""
	if r.get("cong_no") and r.get("tt") != "da_huy":
		return "Khách trả công nợ, không thu khi giao"
	if r.get("nguon") == "event" and r.get("tra_sau") and (r.get("con") or 0) > 0 and r.get("tt") != "da_huy":
		return "Khách trả sau hoá đơn, không thu khi giao"
	if r.get("nguon") == "event" and not r.get("tien") and r.get("tt") != "da_huy":
		return "Đơn chưa ghi giá gói, không thu khi giao"
	if r.get("thu") is None or (r.get("thu") or 0) > 0:
		return ""
	tt = r.get("tt")
	if tt == "da_huy":
		return "Đơn đã huỷ, không thu"
	if tt == "cho_tt":
		return "Chưa trả: chờ khách chuyển khoản, không thu khi giao"
	if tt == "da_giao":
		return "Đã giao xong"
	return "Khách đã trả, không thu khi giao"


def trong_ngay(r):
	"""Đơn phát sinh trong ngày (anh Việt 29/12/2026): ngày đặt trùng ngày nhận, kiểu đơn gấp. Không biết lúc đặt thì không tính."""
	dat = str(r.get("dat") or "")[:10]
	return len(dat) == 10 and dat == str(r.get("ngay") or "")[:10]


def tre_giao(r, hom_nay):
	"""Đơn đã qua ngày nhận mà chưa xong (chip Đơn cũ chưa xong). Phần lớn là chưa bấm Đã giao, nên chỉ để lọc,
	không cảnh báo; đơn có thể quên giao thì ở chong_nham.quen_giao."""
	return str(r.get("ngay") or "")[:10] < str(hom_nay)[:10] and r.get("tt") in ("cho_tt", "cho_giao", "can_xu")


def trong_khoang(ngay, tu, den):
	n = str(ngay or "")[:10]
	return bool(n) and str(tu) <= n <= str(den)


def chuan_khoang(tu, den, hom_nay, add_days):
	"""(tu, den) hợp lệ: mặc định 7 ngày qua tới 60 ngày tới; đảo nếu ngược;
	khoảng dài quá KHOANG_TOI_DA thì cắt. add_days(ngay, n) -> 'YYYY-MM-DD'."""
	ok = lambda s: bool(re.match(r"^\d{4}-\d{2}-\d{2}$", str(s or "")))
	tu = str(tu) if ok(tu) else add_days(hom_nay, -NGAY_LUI)
	den = str(den) if ok(den) else add_days(hom_nay, NGAY_TOI)
	if tu > den:
		tu, den = den, tu
	gioi_han = add_days(tu, KHOANG_TOI_DA)
	if den > gioi_han:
		den = gioi_han
	return tu, den


def tong_mon(rows):
	"""Số bánh cần chuẩn bị theo món, bỏ đơn huỷ: [{ma, ten, sl}] nhiều trước."""
	dem = {}
	for r in rows or []:
		if r.get("tt") == "da_huy":
			continue
		for m in r.get("mon") or []:
			k = m.get("ma") or m.get("ten")
			if not k:
				continue
			x = dem.setdefault(k, {"ma": m.get("ma") or "", "ten": m.get("ten") or k, "sl": 0})
			x["sl"] = so_luong(x["sl"] + so_luong(m.get("sl")))
	return sorted(dem.values(), key=lambda x: (-x["sl"], x["ten"]))


def phut_gio(gio):
	"""Số phút từ 0h của giờ BẮT ĐẦU, để xếp theo giờ thật chứ không theo chữ (v821):
	'7h - 9h' là 420, '10:15' là 615, '13h30 - 15h' là 810. Không đọc được giờ thì 9999 (cuối ngày)."""
	m = re.match(r"\s*(\d{1,2})\s*(?:[h:gG.]\s*(\d{1,2})?)?", str(gio or ""))
	if not m:
		return 9999
	h, ph = int(m.group(1)), int(m.group(2) or 0)
	if h > 23 or ph > 59:
		return 9999
	return h * 60 + ph


def sap_xep(rows):
	"""Theo ngày nhận, giờ bắt đầu (theo phút, không theo chữ), rồi mã; đơn huỷ xuống cuối ngày của nó.
	v1097: đơn sắp tới giờ mà chưa có người giao (con_phut, chong_nham.con_phut) lên đầu ngày."""
	return sorted(rows or [], key=lambda r: (r.get("ngay") or "9999", 1 if r.get("tt") == "da_huy" else 0,
		0 if r.get("con_phut") is not None else 1,
		phut_gio(r.get("gio")), r.get("ma") or ""))
