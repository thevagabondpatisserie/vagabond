# -*- coding: utf-8 -*-
"""Bánh sỉ trên web cho quán cà phê, khách sạn, nhà hàng (v630).

Anh Việt chốt 02/11/2026 (Phần 2 đề xuất "Thiết kế riêng và Bánh sỉ", hướng
sau góp ý Codex vòng 1):

  - Trang công khai /banh-si KHÔNG hiện giá. Quán đăng ký (tên, MST, số Zalo,
    loại hình, lượng mỗi tuần) vào phiếu "Vagabond Dang Ky Si", tin Zalo cho
    nhóm Bán hàng. Sales gọi lại.
  - Sales duyệt trên app: gắn vào khách có sẵn hoặc tạo khách mới ở nhóm
    "Khách sỉ B2B", bật "Đặt sỉ trên web", bật hay tắt "Trả cuối kỳ 15 ngày".
  - Giá RIÊNG từng khách, Sales khai một lần mỗi món. Món chưa có giá riêng
    thì khách đó không thấy. Máy không bao giờ nhận giá từ trình duyệt.
  - Khách đăng nhập bằng mã OTP qua Zalo như trang thành viên, cookie riêng
    `vgb_khach_si`. Phiên là Guest: mọi hàm dùng chung mà trang gọi KHÔNG được
    có cổng quyền nhân viên (bài học Codex #517 vòng 8).
  - Ngày giao sớm nhất = ngày đặt + 3 (giờ Việt Nam). Có "Đặt lại như đơn trước".

NƠI LƯU GIÁ RIÊNG (vì sao không để chung bảng giá bán mặc định)
==============================================================
Item Price có ô `customer`, lõi ERPNext lọc đúng theo khách. Nhưng ba chỗ cũ
của app đọc bảng giá bán mặc định mà KHÔNG lọc khách: chon_mon._gia_ban (giá
hiện trên web), pancake_sp._gia_niem_yet (giá đẩy sang Pancake), doi_soat
(ghi đè giá theo mã). Để giá riêng chung bảng đó là giá sỉ của một quán có
thể thành giá công khai trên web hay trên Pancake. Nên giá riêng nằm ở MỘT
bảng giá bán RIÊNG "Giá sỉ theo khách" (BANG_GIA), mỗi dòng mang `customer`.
Đọc qua MỘT hàm `gia_cua_khach`, dùng cho trang khách, lúc lập đơn và màn
Sales. Đổi giá sửa tại chỗ (Item Price bật track_changes nên có vết ai đổi,
lúc nào, từ bao nhiêu); bỏ món thì khoá hạn `valid_upto`, không xoá.

DÒNG TIỀN, TỪNG BƯỚC
====================
1. Khách đặt: Sales Order đã ghi sổ (bước "nhận đơn"), giá = giá riêng ĐÃ GỒM
   VAT đọc ở máy chủ, mẫu thuế "đã gồm trong giá" như mọi phiếu bán của app
   (hoa_don_thue_vnd.nap_mau_thue). Chưa có bút toán, chưa trừ kho.
2a. Khách "Trả cuối kỳ 15 ngày": không thu gì lúc đặt.
2b. Khách trả trước: QR mang mã đơn BSIyymmNNNN, số = cả đơn. Tiền về thì bộ
   máy chung ung_truoc_don.khop chiếm dòng sao kê (sổ đối soát chung, ô
   `vgb_gd_tkr`) và lập phiếu thu ứng trước NHÁP trỏ đúng phiếu đặt; kế toán
   đính giấy báo Có rồi ghi sổ.
3. Ngày giao (màn Đơn sỉ web): Phiếu giao hàng lập TỪ phiếu đặt (trừ kho, ghi
   giá vốn như đường xuất bán sỉ xuat_ban), rồi Hoá đơn lập TỪ phiếu giao
   (update_stock = 0; hach_toan_kho.du_dieu_kien_ban bỏ qua tờ có phiếu giao,
   nên không trừ kho hai lần).
     - Công nợ: phương thức "Công nợ", hạn = ngày hoá đơn + 15, hiện ở màn
       Công nợ phải thu và QR gộp phiếu đòi nợ như khách sỉ hiện nay.
     - Trả trước: phương thức "Trả trước", tắt tự cấn, CHỈ cấn phiếu thu đã
       ghi sổ của đúng phiếu đặt; cấn thiếu thì chặn.

KHÔNG ĐẾM HAI LẦN
=================
  - Một dòng sao kê chỉ được chiếm một lần cho toàn hệ (sổ đối soát chung).
  - Một đơn một hoá đơn: `custom_pancake_id = BSI-<mã>` vướng
    ban_hang.chan_trung_ma_pancake và khoá duy nhất dưới cơ sở dữ liệu.
  - Phiếu giao lập từ phiếu đặt: phiếu đặt đã giao đủ thì lõi không cho lập
    thêm; hoá đơn lập từ phiếu giao: phiếu giao đã lập hoá đơn thì lõi chặn.
  - Còn phải thu tính ở máy chủ, không nhận số từ màn hình.
"""

# ------------------------------------------------------------ phần thuần
#
# Không chạm Frappe để bộ kiểm tầng khung chạy được ở CI tay không.

import hashlib
import json
import re
from datetime import date, timedelta

NHOM_KHACH = "Khách sỉ B2B"
BANG_GIA = "Giá sỉ theo khách"
DT_DK = "Vagabond Dang Ky Si"
SO = "Sales Order"
SI = "Sales Invoice"
DN = "Delivery Note"
PE = "Payment Entry"
TIEN_TO_MA = "BSI"
RE_MA = re.compile(r"BSI[0-9]{8}")
SO_NGAY_GIAO = 3
KY_NO = 15
NGAY_DAT_TOI_DA = 60
# v786 (#704 đợt 3): Bếp làm đơn sỉ trước ngày giao. Chưa ai xếp thì ngày làm là
# ngày giao trừ LAM_TRUOC ngày; Bếp đổi trên Kiểm bánh, sớm nhất LAM_SOM_NHAT ngày.
LAM_TRUOC = 1
LAM_SOM_NHAT = 7
SL_TOI_DA = 5000
DONG_TOI_DA = 60
GIA_TOI_DA = 20000000
GHI_CHU_TOI_DA = 500
PT_CONG_NO = "Công nợ"
PT_TRA_TRUOC = "Trả trước"
NGUON = "Khách sỉ"
COOKIE = "vgb_khach_si"
LECH = 1.0

LOAI_HINH = (("cafe", "Quán cà phê"), ("khach_san", "Khách sạn"), ("nha_hang", "Nhà hàng"), ("khac", "Khác"))
LUONG = (("duoi_50", "Dưới 50 cái"), ("50_200", "50 - 200 cái"), ("tren_200", "Trên 200 cái"))
TT_DK = ("Chờ duyệt", "Đã duyệt", "Từ chối")
# v769 (#704): quán mới chọn nhu cầu khi đăng ký. Mã trùng si/kho-si.js NHU_CAU.
NHU_CAU = (("thu_banh", "Thử bánh"), ("bang_gia", "Nhận bảng giá"))
NHU_CAU_CU = "Nhận bảng giá"
# v1101 (anh Việt 27/12/2026): Sales bấm Thêm quán ở màn Khách sỉ web thay quán điền form trang Bánh sỉ.
NHU_CAU_SALES = "Sales thêm"

# Duyệt khách, bật công nợ, khai giá: Sales (anh Việt 06/10: "Sales giữ quyền
# sửa bảng giá, khách hàng") và giám đốc.
QUYEN_SALES_SI = ("Sales User", "Sales Manager", "System Manager", "Giám đốc")
# Giao hàng, kiểm tiền về: như màn Đơn đặt trước, thêm kho (đường xuất bán sỉ
# xuat_ban.QUYEN_BAN cho kho lập phiếu giao).
QUYEN_GIAO_SI = ("Sales User", "Sales Manager", "System Manager", "VGB - Quản lý cửa hàng",
	"Accounts User", "Accounts Manager", "Giám đốc", "Stock User", "Stock Manager")
# Bếp xem danh sách theo ngày giao để lên kế hoạch, KHÔNG thấy tiền.
QUYEN_XEM_SI = QUYEN_GIAO_SI + ("Manufacturing User", "Manufacturing Manager")

# Trạng thái đơn. (mã, nhãn). Thứ tự là thứ tự chip.
TRANG_THAI = (
	("cho_tt", "Chờ chuyển khoản"),
	("cho_giao", "Chờ giao"),
	("da_giao", "Đã giao"),
	("da_huy", "Đã huỷ"),
)


def so_tien(x):
	try:
		return float(x or 0)
	except (TypeError, ValueError):
		return 0.0


def tron(x):
	return float(round(so_tien(x)))


def vnd(x):
	return "{:,.0f}".format(tron(x)).replace(",", ".") + " đ"


def ngay_iso(x):
	"""Chuỗi YYYY-MM-DD hợp lệ thành date, sai thì None. THUẦN."""
	if isinstance(x, date):
		return x
	s = str(x or "")
	try:
		return date.fromisoformat(s[:10]) if len(s) >= 10 else None
	except ValueError:
		return None


def chuan_sdt(s):
	"""Số di động Việt Nam về dạng 0xxxxxxxxx, sai thì rỗng.

	MỘT nguồn với `lib.sdt` (bench #531): bản cũ nhận mọi số 0[35789]xxxxxxxx,
	nên số đầu 095, 080... qua được form trong khi tra khách, gửi Zalo và
	tạo khách đọc theo lib.sdt; hai phép phải là một."""
	from vagabond.lib import sdt

	return sdt(s)


def logo_khach(u):
	"""Logo khách (Customer.image) được hiện trên màn app. THUẦN.

	AGENTS 2b.4: khách có logo thì hiện logo. Chỉ nhận ảnh CÔNG KHAI dạng
	/files/... : ảnh /private cần đăng nhập, đường ngoài hay có ký tự lạ thì
	bỏ, màn hiện ô biểu tượng nhóm 🏢."""
	u = str(u or "").strip()
	if not u.startswith("/files/") or ".." in u or re.search(r"[\s\\\"'<>]", u):
		return ""
	return u


def chuan_mst(s):
	"""Mã số thuế: rỗng, 10 số, 12 số (hộ kinh doanh theo CCCD) hoặc 10 số
	kèm mã chi nhánh 3 số. THUẦN. Sai dạng thì ValueError."""
	t = re.sub(r"[\s.]", "", str(s or ""))
	if not t:
		return ""
	if re.fullmatch(r"[0-9]{10}", t) or re.fullmatch(r"[0-9]{12}", t):
		return t
	m = re.fullmatch(r"([0-9]{10})-?([0-9]{3})", t)
	if m:
		return m.group(1) + "-" + m.group(2)
	raise ValueError("Mã số thuế gồm 10 số (hoặc 10 số kèm mã chi nhánh 3 số). Để trống nếu chưa có.")


def _lua_chon(bang, ma):
	return next((n for k, n in bang if k == ma), None)


def chuan_dang_ky(raw):
	"""Kiểm một phiếu đăng ký khách gửi. THUẦN. Trả bản sạch, lỗi thì ValueError."""
	if not isinstance(raw, dict):
		raise ValueError("Kiểm tra lại thông tin đăng ký.")
	ten = re.sub(r"\s+", " ", str(raw.get("ten_quan") or "")).strip()
	if len(ten) < 2 or len(ten) > 140:
		raise ValueError("Điền tên quán hoặc tên công ty.")
	sdt = chuan_sdt(raw.get("sdt"))
	if not sdt:
		raise ValueError("Điền số điện thoại di động có Zalo, dùng để đăng nhập sau này.")
	mst = chuan_mst(raw.get("mst"))
	loai = str(raw.get("loai_hinh") or "")
	if not _lua_chon(LOAI_HINH, loai):
		raise ValueError("Chọn loại hình: quán cà phê, khách sạn, nhà hàng hoặc khác.")
	luong = str(raw.get("luong") or "")
	if not _lua_chon(LUONG, luong):
		raise ValueError("Chọn lượng bánh dự kiến mỗi tuần.")
	ghi_chu = re.sub(r"\s+", " ", str(raw.get("ghi_chu") or "")).strip()
	if len(ghi_chu) > GHI_CHU_TOI_DA:
		raise ValueError("Ghi chú tối đa %d ký tự." % GHI_CHU_TOI_DA)
	# v769 (#704): trang cũ còn mở trong máy khách không gửi nhu cầu: form cũ là form xin bảng giá.
	# Gửi lên mà sai mã (kể cả chuỗi rỗng) thì báo lỗi, không tự đổi thành mặc định.
	nc = raw.get("nhu_cau")
	nhu_cau = NHU_CAU_CU if nc is None else _lua_chon(NHU_CAU, str(nc))
	if not nhu_cau:
		raise ValueError("Chọn Thử bánh hoặc Nhận bảng giá.")
	return {"ten_quan": ten, "sdt": sdt, "mst": mst, "loai_hinh": _lua_chon(LOAI_HINH, loai),
		"luong_tuan": _lua_chon(LUONG, luong), "ghi_chu": ghi_chu, "nhu_cau": nhu_cau}


def ngay_som_nhat(hom_nay):
	"""Ngày giao sớm nhất: ngày đặt + 3 (anh Việt chốt 02/11/2026). THUẦN."""
	return ngay_iso(hom_nay) + timedelta(days=SO_NGAY_GIAO)


def han_no(ngay_hoa_don):
	"""Hạn trả của hoá đơn công nợ: ngày hoá đơn + 15. THUẦN."""
	return ngay_iso(ngay_hoa_don) + timedelta(days=KY_NO)


def cach_tra(cuoi_ky):
	"""Khách bật "Trả cuối kỳ 15 ngày" thì Công nợ, không thì Trả trước. THUẦN."""
	return PT_CONG_NO if int(cuoi_ky or 0) else PT_TRA_TRUOC


def chuan_gia(x):
	"""Giá Sales gõ cho một món (ĐÃ GỒM VAT). Số nguyên dương có trần. THUẦN."""
	s = re.sub(r"[\s.,đ]", "", str(x if x is not None else ""))
	if not re.fullmatch(r"[0-9]{1,9}", s or "x"):
		raise ValueError("Giá là số tiền đồng, ví dụ 28000.")
	g = int(s)
	if g <= 0 or g > GIA_TOI_DA:
		raise ValueError("Giá phải lớn hơn 0 và không quá %s." % vnd(GIA_TOI_DA))
	return g


def chon_gia(rows, ngay):
	"""Từ các dòng Item Price riêng của MỘT khách, ra {mã món: dòng} đang áp
	ngày `ngay`. THUẦN. Nhiều dòng cùng hiệu lực thì lấy dòng có ngày bắt đầu
	muộn nhất, rồi dòng sửa sau cùng. Giá không dương thì bỏ (không bán 0 đồng)."""
	n = ngay_iso(ngay)
	ra = {}
	for r in rows or []:
		tu, den = ngay_iso(r.get("valid_from")), ngay_iso(r.get("valid_upto"))
		if (tu and tu > n) or (den and den < n) or so_tien(r.get("price_list_rate")) <= 0:
			continue
		ma = r.get("item_code")
		cu = ra.get(ma)
		khoa = (str(tu or ""), str(r.get("modified") or ""))
		if not cu or khoa > (str(ngay_iso(cu.get("valid_from")) or ""), str(cu.get("modified") or "")):
			ra[ma] = r
	return ra


def thoi_ban_cu(rows, ngay, den_hd=(), truoc=None):
	"""v899: các món một khách đã bị nút Thôi bán cũ (trước v890) ngừng bán. THUẦN.

	Nút cũ khoá hạn dòng giá riêng tới hôm qua, không xoá. Món tính là đã thôi
	bán khi: không còn dòng nào đang áp hay sắp áp, và dòng hết hạn muộn nhất
	KHÔNG trùng ngày hết hạn của một giá hợp đồng (`den_hd`: {(mã, ngày)}), vì
	hợp đồng có hạn hết thì quán về giá bảng chứ không phải thôi bán.

	`truoc` (mốc giờ v890 chạy trên site): từ v890 nút đó đổi thành Bỏ giá hợp
	đồng (quán về giá bảng, vẫn bán), nên chỉ tính dòng hết hạn muộn nhất được
	sửa TRƯỚC mốc này. None là không giới hạn (site chưa từng chạy v890)."""
	n = ngay_iso(ngay)
	theo_mon = {}
	for r in rows or []:
		theo_mon.setdefault(r.get("item_code"), []).append(r)
	ra = set()
	for ma, ds in theo_mon.items():
		con = [r for r in ds if not ngay_iso(r.get("valid_upto")) or ngay_iso(r.get("valid_upto")) >= n]
		if con:
			continue
		cuoi = max(ds, key=lambda r: (ngay_iso(r.get("valid_upto")), str(r.get("modified") or "")))
		muon = ngay_iso(cuoi.get("valid_upto"))
		if (ma, str(muon)) in set((m, str(d)) for m, d in (den_hd or ())):
			continue
		if truoc is not None and str(cuoi.get("modified") or "") >= str(truoc):
			continue
		ra.add(ma)
	return ra


def chuan_dong(dong, bang_gia):
	"""Các dòng khách gửi -> dòng sạch, GIÁ LẤY TỪ `bang_gia` của máy chủ. THUẦN.

	Món không có giá riêng của khách thì chặn (khách không thấy món đó, gửi
	thẳng mã lạ là đường vòng). Cùng món hai dòng thì cộng số lượng. Giá,
	thành tiền, tổng trình duyệt gửi đều bị bỏ qua.
	"""
	if not isinstance(dong, list) or not dong:
		raise ValueError("Chọn ít nhất một món với số lượng lớn hơn 0.")
	if len(dong) > DONG_TOI_DA:
		raise ValueError("Một đơn tối đa %d món." % DONG_TOI_DA)
	gop, thu_tu = {}, []
	for d in dong:
		if not isinstance(d, dict):
			raise ValueError("Kiểm tra lại các món trong đơn.")
		ma = str(d.get("ma") or "")
		try:
			sl = int(str(d.get("sl") if d.get("sl") is not None else ""))
		except ValueError:
			raise ValueError("Số lượng là số nguyên.")
		if sl == 0:
			continue
		if sl < 0 or sl > SL_TOI_DA:
			raise ValueError("Số lượng mỗi món từ 1 tới %d." % SL_TOI_DA)
		if ma not in (bang_gia or {}):
			raise ValueError("Có món chưa mở giá cho quý khách. Tải lại trang để xem danh sách mới.")
		if ma not in gop:
			thu_tu.append(ma)
			gop[ma] = 0
		gop[ma] += sl
	ra = []
	for ma in thu_tu:
		sl = gop[ma]
		if sl > SL_TOI_DA:
			raise ValueError("Số lượng mỗi món từ 1 tới %d." % SL_TOI_DA)
		# v890: giá theo mức số cái của CẢ món trong đơn (gia_si.gia_theo_sl).
		g = tron(_gia_sl(bang_gia[ma], sl))
		ra.append({"ma": ma, "ten": bang_gia[ma].get("ten") or ma, "sl": sl, "gia": g, "tien": g * sl})
	if not ra:
		raise ValueError("Chọn ít nhất một món với số lượng lớn hơn 0.")
	return ra


def _gia_sl(dong_gia, sl):
	"""Giá một cái của một món khi đặt `sl` cái. Dòng không có mức (dữ liệu cũ) thì giá phẳng. THUẦN."""
	from vagabond.gia_si import gia_theo_sl

	muc = dong_gia.get("muc") or [[1, dong_gia.get("gia")]]
	return gia_theo_sl(muc, sl)


def chuan_don(raw, bang_gia, hom_nay):
	"""Kiểm một đơn sỉ khách gửi. THUẦN. Trả {ngay, dong, ghi_chu, tong}."""
	if not isinstance(raw, dict):
		raise ValueError("Kiểm tra lại đơn hàng.")
	ngay = ngay_iso(raw.get("ngay"))
	som = ngay_som_nhat(hom_nay)
	if not ngay:
		raise ValueError("Chọn ngày giao.")
	if ngay < som:
		raise ValueError("Ngày giao sớm nhất là %s (đặt trước %d ngày)." % (som.strftime("%d/%m/%Y"), SO_NGAY_GIAO))
	if ngay > som + timedelta(days=NGAY_DAT_TOI_DA):
		raise ValueError("Chỉ nhận đặt trong vòng %d ngày tới." % NGAY_DAT_TOI_DA)
	ghi_chu = re.sub(r"\s+", " ", str(raw.get("ghi_chu") or "")).strip()
	if len(ghi_chu) > GHI_CHU_TOI_DA:
		raise ValueError("Ghi chú tối đa %d ký tự." % GHI_CHU_TOI_DA)
	dong = chuan_dong(raw.get("dong"), bang_gia)
	# Nơi giao kèm đơn; khách không gửi (trang cũ còn mở) thì đơn lấy theo sổ địa chỉ của quán.
	giao = si_van_don.chuan_giao(raw.get("giao"))
	return dict({"ngay": ngay.isoformat(), "dong": dong, "ghi_chu": ghi_chu, "tong": sum(d["tien"] for d in dong)},
		**({"giao": giao} if giao else {}))


def dat_lai(dong_cu, bang_gia):
	""""Đặt lại như đơn trước": số lượng đơn cũ, GIÁ HÔM NAY. THUẦN.

	Trả (các dòng {ma, sl} còn đặt được, các mã đã thôi bán cho khách). Không
	mang giá cũ sang: giá luôn đọc lại ở máy chủ lúc gửi.
	"""
	con, bo = [], []
	for d in dong_cu or []:
		ma, sl = d.get("ma"), int(so_tien(d.get("sl")))
		if sl <= 0:
			continue
		if ma in (bang_gia or {}):
			con.append({"ma": ma, "sl": sl})
		else:
			bo.append(ma)
	return con, bo


def goi_y_gia(lich_su, anh_xa, da_co):
	"""Gợi ý giá cho Sales: giá khách đã trả gần nhất cho từng mã bánh gốc. THUẦN.

	`lich_su`: dòng hoá đơn của khách {item_code, rate, ngay, hoa_don};
	`anh_xa`: {mã sỉ BAWS: mã gốc} (Anh Xa Ma Si, kể cả dòng chưa bật, vì chỉ
	để gợi ý); `da_co`: mã đã có giá riêng thì không gợi ý lại. Giá gợi ý là
	`rate` của dòng hoá đơn (đơn giá đã gồm VAT, cách app ghi mọi hoá đơn bán).
	"""
	ra = {}
	for r in lich_su or []:
		goc = (anh_xa or {}).get(r.get("item_code")) or r.get("item_code")
		if not goc or goc in (da_co or ()) or so_tien(r.get("rate")) <= 0:
			continue
		cu = ra.get(goc)
		if not cu or (str(r.get("ngay") or ""), str(r.get("hoa_don") or "")) > (cu["ngay"], cu["hoa_don"]):
			ra[goc] = {"ma": goc, "gia": tron(r.get("rate")), "ngay": str(r.get("ngay") or ""),
				"hoa_don": str(r.get("hoa_don") or ""), "tu_ma": r.get("item_code") if r.get("item_code") != goc else ""}
	return sorted(ra.values(), key=lambda x: (x["ngay"], x["ma"]), reverse=True)


def ma_tiep_theo(ma_cuoi, hom_nay):
	"""Mã đơn kế tiếp theo tháng: BSI + yymm + 4 số. THUẦN."""
	hn = ngay_iso(hom_nay)
	dau = "%s%02d%02d" % (TIEN_TO_MA, hn.year % 100, hn.month)
	so = 0
	if ma_cuoi and str(ma_cuoi).startswith(dau) and str(ma_cuoi)[len(dau):].isdigit():
		so = int(str(ma_cuoi)[len(dau):])
	return "%s%04d" % (dau, so + 1)


def bam(du_lieu):
	"""Dấu nội dung một lần gửi để nhận ra gửi lại cùng nội dung. THUẦN."""
	return hashlib.sha256(json.dumps(du_lieu, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def xet_trang_thai(tra_truoc, tong, ds_phieu, co_hoa_don, da_huy):
	"""Trạng thái đơn sỉ. THUẦN. Trả (mã, nhãn)."""
	from vagabond.ung_truoc_don import con_phai_thu

	nhan = dict(TRANG_THAI)
	if da_huy:
		return ("da_huy", nhan["da_huy"])
	if co_hoa_don:
		return ("da_giao", nhan["da_giao"])
	if tra_truoc and con_phai_thu(tong, ds_phieu) > 0:
		return ("cho_tt", nhan["cho_tt"])
	return ("cho_giao", nhan["cho_giao"])


def loi_giao(tra_truoc, con_lai, ds_phieu):
	"""Đơn này giao được chưa. THUẦN. Rỗng là giao được.

	Trả trước: phải đủ tiền VÀ mọi phiếu thu đã ghi sổ (hoá đơn chỉ cấn phiếu
	đã ghi sổ). Công nợ: giao được ngay, hoá đơn ghi nợ hạn 15 ngày.
	"""
	if not tra_truoc:
		return ""
	if so_tien(con_lai) > 0:
		return "Đơn trả trước còn phải thu %s. Chờ khách chuyển đủ rồi giao." % vnd(con_lai)
	nhap = [p.get("name") for p in ds_phieu or [] if int(p.get("docstatus") or 0) == 0]
	if nhap:
		return ("Phiếu thu %s (chuyển khoản) chờ kế toán đính giấy báo Có và ghi sổ. Nhờ kế toán ghi sổ rồi bấm lại."
			% ", ".join(nhap))
	return ""


# v770 (#704 đợt 2, anh Việt chọn 10/12/2026): một đơn hai mốc ngày ngay trên
# phiếu đặt. Khách gửi Ngày muốn nhận; Sales chốt Ngày giao xác nhận sau khi
# xem lịch Bếp. Khác ngày khách chọn thì khách đồng ý trong tài khoản rồi mới
# tính là đã chốt. Trạng thái lịch tách khỏi trạng thái tiền (TRANG_THAI).
LICH = (
	("cho_xep", "Chờ xếp lịch"),
	("cho_khach", "Chờ khách đồng ý"),
	("da_chot", "Đã chốt"),
)
# Chữ trên trang khách cho từng trạng thái lịch (chữ #704).
LICH_KHACH = {"cho_xep": "Chờ Sales xác nhận", "cho_khach": "Sales đề xuất ngày giao mới", "da_chot": "Đã chốt ngày giao"}


def xet_lich(muon, xac_nhan, dong_y):
	"""Trạng thái lịch giao của một đơn sỉ. THUẦN. Trả (mã, nhãn).

	Đơn đặt trước v770 không có Ngày muốn nhận: coi như đã chốt theo ngày giao
	sẵn có (không di trú đơn cũ, #704). Đã chốt khi Sales chốt đúng ngày khách
	muốn, hoặc khi khách đã đồng ý ĐÚNG ngày Sales đang đề xuất: Sales dời lần
	nữa thì lời đồng ý cũ không còn khớp, đơn tự về Chờ khách đồng ý."""
	nhan = dict(LICH)
	m, x, d = ngay_iso(muon), ngay_iso(xac_nhan), ngay_iso(dong_y)
	if not m:
		return ("da_chot", nhan["da_chot"])
	if not x:
		return ("cho_xep", nhan["cho_xep"])
	if x == m or x == d:
		return ("da_chot", nhan["da_chot"])
	return ("cho_khach", nhan["cho_khach"])


def ngay_dang_hen(muon, xac_nhan, ngay_giao_cu):
	"""Ngày đang hẹn để xếp đơn lên lịch Bếp. THUẦN.
	Đơn cũ: ngày giao trên phiếu đặt. Đơn mới: ngày Sales chốt hoặc đề xuất,
	chưa có thì ngày khách muốn."""
	if not ngay_iso(muon):
		return ngay_iso(ngay_giao_cu)
	return ngay_iso(xac_nhan) or ngay_iso(muon)


def kiem_ngay_xep(ngay, hom_nay):
	"""Ngày Sales chốt có hợp lệ không. THUẦN. Trả date hoặc ném ValueError.
	Sales biết lịch Bếp nên được chốt sớm hơn mốc khách tự đặt (hôm nay + 3),
	nhưng không chốt vào ngày đã qua hay quá xa."""
	n, hn = ngay_iso(ngay), ngay_iso(hom_nay)
	if not n:
		raise ValueError("Chọn ngày giao.")
	if n < hn:
		raise ValueError("Ngày giao đã qua. Chọn từ hôm nay trở đi.")
	if n > hn + timedelta(days=NGAY_DAT_TOI_DA):
		raise ValueError("Ngày giao quá xa, tối đa %d ngày tới." % NGAY_DAT_TOI_DA)
	return n


def loi_dong_y_muon(ngay_xn, hom_nay):
	"""Khách bấm đồng ý khi ngày Sales đề xuất đã qua thì không chốt. THUẦN.
	Rỗng là đồng ý được (Codex #708: đề xuất 11/12, khách đồng ý 12/12)."""
	n, hn = ngay_iso(ngay_xn), ngay_iso(hom_nay)
	if n and hn and n < hn:
		return "Ngày giao Sales đề xuất (%s) đã qua. Quý khách nhắn Zalo để Sales đề xuất ngày mới." % n.strftime("%d/%m/%Y")
	return ""


def ngay_lam_tinh(luu, hen):
	"""Ngày Bếp làm một đơn sỉ. THUẦN. Bếp đã xếp (`luu`, không sau ngày giao)
	thì theo Bếp; chưa xếp thì ngày giao trừ LAM_TRUOC ngày. Chưa có ngày giao
	thì None."""
	h = ngay_iso(hen)
	if not h:
		return None
	n = ngay_iso(luu)
	if n and n <= h:
		return n
	return h - timedelta(days=LAM_TRUOC)


def ngay_lam_mac_dinh(hen, hom_nay):
	"""Ngày làm lưu lúc ngày giao vừa đổi. THUẦN. None là để mặc định (ngày giao
	trừ LAM_TRUOC); mặc định rơi vào ngày đã qua (giao hôm nay) thì làm hôm nay."""
	h, hn = ngay_iso(hen), ngay_iso(hom_nay)
	if h and hn and h - timedelta(days=LAM_TRUOC) < hn:
		return min(h, hn) if h >= hn else None
	return None


def ngay_giu_si(lam, hen):
	"""Các ngày đơn sỉ giữ chỗ trên Kiểm bánh: từ ngày làm tới hết ngày giao. THUẦN.

	Codex #730: bánh làm thứ Năm nằm trong tủ qua đêm, chuyển sang tồn thứ Sáu
	(chốt ngày chỉ trừ số đã rời tủ). Nên thứ Sáu vẫn phải giữ chỗ tới lúc giao;
	giao xong (hoá đơn) thì Giữ chỗ nhả và Kênh khác ngày giao trừ, như đơn
	thường. Trả list chuỗi ISO; thiếu ngày hay ngày làm sau ngày giao thì chỉ
	ngày có."""
	a, b = ngay_iso(lam), ngay_iso(hen)
	if not a or not b or a > b:
		return [str(x) for x in (a or b,) if x]
	return [str(a + timedelta(days=i)) for i in range((b - a).days + 1)]


def kiem_ngay_lam(ngay, hen, hom_nay):
	"""Ngày làm Bếp chọn có hợp lệ không. THUẦN. Trả date hoặc ném ValueError."""
	n, h, hn = ngay_iso(ngay), ngay_iso(hen), ngay_iso(hom_nay)
	if not n:
		raise ValueError("Chọn ngày làm.")
	if not h:
		raise ValueError("Đơn chưa có ngày giao.")
	if n > h:
		raise ValueError("Ngày làm phải trước hoặc đúng ngày giao %s." % h.strftime("%d/%m"))
	if n < hn:
		raise ValueError("Ngày làm đã qua. Chọn từ hôm nay trở đi.")
	if n < h - timedelta(days=LAM_SOM_NHAT):
		raise ValueError("Làm sớm nhất %d ngày trước ngày giao." % LAM_SOM_NHAT)
	return n


def tinh_vao_bep(lich, trang_thai):
	"""Đơn này có được cộng vào số Bếp phải làm (và trừ vào Bán được) không. THUẦN.

	Chỉ đơn đủ điều kiện: lịch đã chốt VÀ đúng điều kiện tiền của luồng cũ
	(công nợ: ngay; trả trước: đã nhận đủ tiền, tức trạng thái Chờ giao). Đơn
	đã giao đã có hoá đơn, số đó đã nằm ở Kênh khác của ngày giao nên không
	cộng lần nữa; đơn huỷ thì không còn."""
	return lich == "da_chot" and trang_thai == "cho_giao"


def ngay_du_tien(tong, phieu):
	"""Ngày đơn trả trước nhận đủ tiền: cộng dồn phiếu thu chưa huỷ theo ngày
	ghi, ngày đầu tiên đủ tổng (#704 ca trả tiền trễ). THUẦN. None khi chưa đủ
	hay phiếu thiếu ngày."""
	can = so_tien(tong)
	if can <= 0:
		return None
	da = 0.0
	ds = [p for p in phieu or [] if int(p.get("docstatus") or 0) < 2]
	for p in sorted(ds, key=lambda x: str(x.get("ngay") or "")):
		da += so_tien(p.get("so_tien"))
		if tron(can - da) <= 0:
			return ngay_iso(p.get("ngay"))
	return None


def ngay_vao_bep(tra_truoc, dat_luc, du_tien, cong_no_tu=None):
	"""Ngày đơn bắt đầu được cộng vào số Bếp phải làm. THUẦN.

	Công nợ: từ ngày đặt; đơn đặt lúc còn trả trước rồi mới chuyển sang công nợ thì từ ngày chuyển
	(`cong_no_tu`), trước đó Bếp chưa thấy đơn trong số phải làm. Trả trước: từ ngày đủ tiền (không
	sớm hơn ngày đặt). None khi trả trước chưa đủ tiền."""
	dat = ngay_iso(str(dat_luc or "")[:10])
	if not tra_truoc:
		tu = ngay_iso(cong_no_tu)
		return max(tu, dat) if tu and dat else (tu or dat)
	du = ngay_iso(du_tien)
	if not du:
		return None
	return max(du, dat) if dat else du


def sang_cong_no_duoc(cuoi_ky, t):
	"""Đơn đang chờ chuyển khoản này chuyển sang công nợ được không. THUẦN.

	Anh Việt 30/12/2026: khách thuộc hệ công nợ thì đơn sỉ là đơn công nợ, kể cả đơn đặt trước khi bật.
	Đơn đã có phiếu thu (kể cả phiếu nháp) thì giữ Trả trước: tiền đó phải cấn đúng vào hoá đơn của đơn."""
	return bool(int(cuoi_ky or 0) and t.get("tra_truoc") and t.get("trang_thai") == "cho_tt" and not t.get("phieu"))


def doi_lam_duoc(r, hom_nay):
	"""Bếp còn đổi ngày làm của đơn này được không (#704 ca trả tiền trễ). THUẦN.

	Đơn còn mở, còn ngày hợp lệ từ hôm nay tới ngày giao. Ngày làm cũ đã qua mà
	đơn chưa đủ điều kiện tiền thì chưa cho xếp lại (chờ tiền về), không tự
	cộng vào số phải làm."""
	hn, h = ngay_iso(hom_nay), ngay_iso(r.get("ngay_hen"))
	if not hn or not h or r.get("trang_thai") not in ("cho_tt", "cho_giao") or hn > h:
		return False
	lam = ngay_iso(r.get("ngay_lam")) or ngay_lam_tinh(None, h)
	if lam and lam < hn and not tinh_vao_bep(r.get("lich"), r.get("trang_thai")):
		return False
	return True


def ly_do_qua_lam(r, hom_nay):
	"""Đơn còn mở có ngày làm dự kiến đã qua mà chưa chắc Bếp đã làm: trả mã lý
	do, rỗng nếu không thuộc nhóm này. THUẦN.

	  - qua_giao: đã quá ngày giao, Sales trao đổi lịch mới với khách;
	  - cho_tien: chưa đủ điều kiện tiền, chưa cộng, chờ tiền về;
	  - vao_tre: đủ tiền (hay chốt) từ ngày làm trở về sau, Bếp chưa có trong số
	    phải làm của ngày đó.
	Đơn vào số làm TRƯỚC ngày làm thì đã nằm trong số Bếp làm hôm đó: không
	thuộc nhóm này."""
	hn = ngay_iso(hom_nay)
	lam = ngay_iso(r.get("ngay_lam")) or ngay_lam_tinh(None, r.get("ngay_hen"))
	if not hn or not lam or lam >= hn or r.get("lich") != "da_chot" \
			or r.get("trang_thai") not in ("cho_tt", "cho_giao"):
		return ""
	h = ngay_iso(r.get("ngay_hen"))
	if h and h < hn:
		return "qua_giao"
	if not tinh_vao_bep(r.get("lich"), r.get("trang_thai")):
		return "cho_tien"
	vao = ngay_iso(r.get("vao_bep"))
	if not vao or vao >= lam:
		return "vao_tre"
	return ""


def loi_giao_lich(lich):
	"""Đơn chưa chốt lịch thì chưa giao. THUẦN. Rỗng là giao được."""
	if lich == "cho_xep":
		return "Đơn chưa chốt ngày giao. Bấm Chốt ngày giao trước."
	if lich == "cho_khach":
		return "Khách chưa đồng ý ngày giao mới. Chờ khách bấm đồng ý trong tài khoản."
	return ""


def nhom_bep(ds, ngay, hom_nay=None):
	"""Nhóm Đơn sỉ theo ngày cho màn Kiểm bánh. THUẦN.

	`ds`: đơn sỉ đã bỏ tiền (mỗi đơn có lich, trang_thai, ngay_hen, ngay_lam, dong).
	v786: nhóm theo NGÀY LÀM (Bếp xếp), không theo ngày giao: đơn giao thứ Sáu
	làm thứ Năm hiện ở thứ Năm. Trả {cho_xep: [...], da_chot: [...], tong: [...]}:
	  - cho_xep: đơn chưa chốt (Chờ xếp lịch, Chờ khách đồng ý) dự kiến làm ngày
	    này, để Bếp cân đối, KHÔNG cộng;
	  - da_chot: đơn đã chốt làm ngày này, mỗi đơn có cờ `tinh` (đủ điều kiện);
	  - tong: tổng theo món của đơn `tinh`, là số đã trừ vào Bán được;
	  - giao_hom_nay: đơn đủ điều kiện có ngày làm trước, giao ngày này (Giữ
	    chỗ tới lúc giao), chỉ để xem; máy không biết bánh đã làm chưa nên
	    chỉ nhắc kiểm tra bánh trước khi giao;
	  - qua_lam (chỉ trên tờ hôm nay, #704 ca trả tiền trễ): đơn còn mở có ngày
	    làm dự kiến đã qua mà chưa chắc Bếp đã làm (ly_do_qua_lam), tách khỏi
	    tổng, không tự cộng, không tự dời ngày.
	Mỗi đơn có cờ `doi_duoc` (Bếp còn đổi ngày làm được không, doi_lam_duoc).
	Đơn đã huỷ không hiện."""
	n = ngay_iso(ngay)
	hn = ngay_iso(hom_nay)
	cho, chot, tong = [], [], {}
	giao, qua = [], []
	for r in ds or []:
		lam = ngay_iso(r.get("ngay_lam")) or ngay_lam_tinh(None, r.get("ngay_hen"))
		if r.get("trang_thai") == "da_huy":
			continue
		r = dict(r, doi_duoc=1 if doi_lam_duoc(r, hn) else 0)
		if hn and n == hn:
			ly = ly_do_qua_lam(r, hn)
			if ly:
				qua.append(dict(r, ly_do=ly))
				continue
		# Codex #730: đơn làm hôm trước, giao hôm nay vẫn giữ chỗ tới lúc giao.
		if lam != n and ngay_iso(r.get("ngay_hen")) == n and r.get("lich") == "da_chot" \
				and tinh_vao_bep(r.get("lich"), r.get("trang_thai")):
			giao.append(r)
		if lam != n:
			continue
		if r.get("lich") != "da_chot":
			cho.append(r)
			continue
		tinh = tinh_vao_bep(r.get("lich"), r.get("trang_thai"))
		chot.append(dict(r, tinh=1 if tinh else 0))
		if not tinh:
			continue
		for d in r.get("dong") or []:
			x = tong.setdefault(d.get("ma"), {"ma": d.get("ma"), "ten": d.get("ten") or d.get("ma"), "anh": d.get("anh") or "", "sl": 0})
			x["sl"] += so_tien(d.get("sl"))
	return {"cho_xep": cho, "da_chot": chot, "tong": sorted(tong.values(), key=lambda x: str(x["ten"])), "giao_hom_nay": giao,
		"qua_lam": qua}


def la_hoa_don_si_web(pt, ma_don_hd, ds_so, ma_cua_so):
	"""Hoá đơn ngày giao của ĐÚNG một đơn sỉ web. THUẦN.

	Nguồn "Khách sỉ" chỉ cho phương thức Chuyển khoản, Tiền mặt ở quầy
	(ban_hang.NGUON_META), nên phép so phương thức với nguồn chặn nhầm hoá đơn
	Công nợ, Trả trước của đơn sỉ web do MÁY lập. Chỉ miễn khi: phương thức là
	một trong hai, mã hoá đơn là BSI-<mã>, MỌI dòng trỏ phiếu đặt, và phiếu đặt
	đó mang đúng mã ấy (`ma_cua_so`: {phiếu đặt: vgb_si_ma} đọc từ cơ sở dữ liệu).
	"""
	if str(pt or "").strip() not in (PT_CONG_NO, PT_TRA_TRUOC):
		return False
	m = str(ma_don_hd or "")
	if not m.startswith(TIEN_TO_MA + "-") or not RE_MA.fullmatch(m[len(TIEN_TO_MA) + 1:]):
		return False
	ds = [str(x or "").strip() for x in ds_so or []]
	if not ds or not all(ds):
		return False
	return all((ma_cua_so or {}).get(x) == m[len(TIEN_TO_MA) + 1:] for x in ds)


def tom_tat_no(hd, phieu, han, hom_nay):
	"""Khối Công nợ trên trang khách. THUẦN.

	`hd`: tờ chưa gom {name, ngay, tien}; `phieu`: phiếu đòi nợ còn mở
	{ma_phieu, con_thieu, hoa_don}; `han`: {tờ: hạn}. Trả tổng còn phải trả,
	hạn gần nhất, số tờ quá hạn, danh sách tờ kèm hạn (gần nhất lên đầu).
	"""
	hn = ngay_iso(hom_nay)
	dong = [{"hoa_don": h["name"], "ngay": str(h.get("ngay") or ""), "tien": tron(h.get("tien")),
		"han": str((han or {}).get(h["name"]) or "")} for h in hd or []]
	for p in phieu or []:
		for x in p.get("hoa_don") or []:
			dong.append({"hoa_don": x, "ngay": "", "tien": 0.0, "han": str((han or {}).get(x) or ""), "phieu": p.get("ma_phieu")})
	tong = sum(d["tien"] for d in dong) + sum(tron(p.get("con_thieu")) for p in phieu or [])
	cac_han = sorted(d["han"] for d in dong if d["han"])
	qua = [d for d in dong if d["han"] and ngay_iso(d["han"]) and ngay_iso(d["han"]) < hn]
	dong.sort(key=lambda d: (d["han"] or "9999", d["hoa_don"]))
	return {"tong": tong, "han_gan": cac_han[0] if cac_han else "", "so_qua_han": len(qua), "dong": dong}


def tin_dang_ky(dk):
	"""Tin Zalo nhóm Bán hàng khi có quán đăng ký. Không mang số tiền. THUẦN."""
	dau = "QUÁN ĐĂNG KÝ THỬ BÁNH SỈ" if dk.get("nhu_cau") == "Thử bánh" else "QUÁN ĐĂNG KÝ ĐẶT BÁNH SỈ"
	dong = [dau, "Tên: %s" % dk.get("ten_quan", ""), "Nhu cầu: %s" % (dk.get("nhu_cau") or NHU_CAU_CU),
		"Loại hình: %s · Mỗi tuần: %s" % (dk.get("loai_hinh", ""), dk.get("luong_tuan", "")),
		"Số Zalo: %s" % dk.get("sdt", "")]
	if dk.get("mst"):
		dong.append("MST: %s" % dk["mst"])
	if dk.get("ghi_chu"):
		dong.append("Ghi chú: %s" % dk["ghi_chu"])
	if dk.get("gui_bang"):
		# v890: bảng giá tự gửi; Sales chỉ cần biết, không phải gửi lại.
		dong.append("Bảng giá cho quán mới: %s" % dk["gui_bang"])
	dong.append("Sales gọi lại, duyệt ở app: Đơn hàng và Sales > Khách sỉ web.")
	return "\n".join(dong)


def tin_don(don, loai):
	"""Tin Zalo đơn sỉ cho Sales và bếp. KHÔNG ghi số tiền (nhóm Bán hàng, Bếp
	không nhận tiền, luật 22/10/2026). THUẦN."""
	ngay = ngay_iso(don.get("ngay"))
	dau = {"moi_no": "ĐƠN SỈ WEB MỚI, TRẢ CUỐI KỲ", "moi_tt": "ĐƠN SỈ WEB MỚI, CHỜ CHUYỂN KHOẢN",
		"da_tt": "ĐƠN SỈ WEB ĐÃ NHẬN TIỀN", "bep": "ĐƠN SỈ WEB CẦN LÀM"}[loai]
	dong = [dau, "Mã đơn: %s" % don.get("ma", ""), "Khách: %s" % don.get("khach", "")]
	# v770: ngày trong dữ liệu đơn là ngày KHÁCH MUỐN NHẬN; Sales chốt ngày giao
	# trên màn Đơn sỉ web sau khi xem lịch Bếp. Đã chốt thì bên gọi truyền ngay_giao.
	giao = ngay_iso(don.get("ngay_giao"))
	if giao:
		dong.append("Ngày giao: %s" % giao.strftime("%d/%m/%Y"))
	elif ngay:
		dong.append("Ngày khách muốn nhận: %s (chờ Sales chốt ngày giao)" % ngay.strftime("%d/%m/%Y"))
	for d in (don.get("dong") or [])[:30]:
		dong.append("%s x %s" % (d.get("ten") or d.get("ma"), int(so_tien(d.get("sl")))))
	if len(don.get("dong") or []) > 30:
		dong.append("và %d món nữa" % (len(don["dong"]) - 30))
	if don.get("ghi_chu"):
		dong.append("Ghi chú: %s" % don["ghi_chu"])
	if loai in ("moi_no", "moi_tt") and (don.get("phi_giao") or {}).get("trang_thai") == "chua_ro":
		dong.append("Đơn chưa có phí giao: Sales mở đơn, bấm Điền phí giao.")
	return "\n".join(dong)


# ------------------------------------------------------------- chạm Frappe

from vagabond.phi_giao import MA_PHI_GIAO  # noqa: E402

import frappe  # noqa: E402
from frappe.rate_limiter import rate_limit  # noqa: E402
from frappe.utils import flt, nowdate  # noqa: E402

from vagabond import si_phi_giao, si_van_don  # noqa: E402

TRUONG_MOI = {
	"Customer": [
		{"fieldname": "vgb_si_web", "label": "Đặt sỉ trên web", "fieldtype": "Check", "insert_after": "customer_group",
			"description": "Bật thì khách đăng nhập trang Bánh sỉ bằng số Zalo bên dưới và đặt theo giá riêng."},
		{"fieldname": "vgb_si_cuoi_ky", "label": "Trả cuối kỳ 15 ngày", "fieldtype": "Check", "insert_after": "vgb_si_web",
			"description": "Sales duyệt từng khách. Bật: hoá đơn ghi công nợ, hạn 15 ngày. Tắt: khách chuyển khoản trước khi giao."},
		{"fieldname": "vgb_si_sdt", "label": "Số Zalo đặt sỉ", "fieldtype": "Data", "insert_after": "vgb_si_cuoi_ky",
			"description": "Số di động khách dùng đăng nhập trang Bánh sỉ (nhận mã qua Zalo)."},
		{"fieldname": "vgb_si_nguoi", "label": "Người đặt hàng sỉ", "fieldtype": "Table", "options": "Vagabond Nguoi Dat Si",
			"insert_after": "vgb_si_sdt",
			"description": "Mỗi người phụ trách đặt hàng một dòng: số di động có Zalo, tên, chức vụ nếu có. Số nào cũng đăng nhập trang Bánh sỉ đặt cho quán."},
		{"fieldname": "vgb_si_gpkd", "label": "Giấy phép kinh doanh", "fieldtype": "Attach", "insert_after": "vgb_si_nguoi",
			"read_only": 1, "no_copy": 1,
			"description": "Sales tải ở màn Giá khách sỉ. Không bắt buộc; quán trả cuối kỳ 15 ngày nên có."},
	],
	SO: [
		{"fieldname": "vgb_si_ma", "label": "Mã đơn sỉ web", "fieldtype": "Data", "insert_after": "vgb_tkr_lan",
			"read_only": 1, "no_copy": 1, "in_standard_filter": 1,
			"description": "Mã khách ghi khi chuyển khoản. Máy điền khi khách sỉ đặt trên web."},
		{"fieldname": "vgb_si_tt", "label": "Cách trả đơn sỉ", "fieldtype": "Data", "insert_after": "vgb_si_ma",
			"read_only": 1, "no_copy": 1, "description": "Công nợ (trả cuối kỳ 15 ngày) hoặc Trả trước."},
		{"fieldname": "vgb_si_du_lieu", "label": "Dữ liệu đơn sỉ web", "fieldtype": "Long Text", "ignore_xss_filter": 1, "insert_after": "vgb_si_tt",
			"read_only": 1, "hidden": 1, "no_copy": 1},
		# DUY NHẤT (Codex #531 f2): hàng rào cuối dưới khoá hàng khách và phép
		# tra lại mã lần gửi có khoá trong `dat`. Chuỗi rỗng thành NULL nên các
		# phiếu đặt không phải đơn sỉ web không đụng nhau.
		{"fieldname": "vgb_si_lan", "label": "Mã lần gửi đơn sỉ", "fieldtype": "Data", "insert_after": "vgb_si_du_lieu",
			"read_only": 1, "hidden": 1, "no_copy": 1, "unique": 1},
		# v770 (#704 đợt 2): hai mốc ngày trên cùng phiếu đặt. Ngày giao trên
		# dòng hàng (delivery_date) theo ngày đang hẹn, đổi khi lịch đã chốt.
		{"fieldname": "vgb_si_ngay_muon", "label": "Ngày muốn nhận (khách sỉ)", "fieldtype": "Date",
			"insert_after": "vgb_si_lan", "read_only": 1, "no_copy": 1,
			"description": "Ngày khách chọn khi đặt trên web. Giữ nguyên để tra lại."},
		{"fieldname": "vgb_si_ngay_xn", "label": "Ngày giao xác nhận", "fieldtype": "Date",
			"insert_after": "vgb_si_ngay_muon", "read_only": 1, "no_copy": 1,
			"description": "Sales chốt ở màn Đơn sỉ web sau khi xem lịch Bếp. Khác ngày khách muốn thì chờ khách đồng ý."},
		{"fieldname": "vgb_si_ngay_dong_y", "label": "Ngày khách đã đồng ý", "fieldtype": "Date",
			"insert_after": "vgb_si_ngay_xn", "read_only": 1, "hidden": 1, "no_copy": 1},
		# v786 (#704 đợt 3): Bếp xếp ngày làm trên Kiểm bánh. Trống là ngày giao trừ 1.
		{"fieldname": "vgb_si_ngay_lam", "label": "Ngày làm (Bếp xếp)", "fieldtype": "Date",
			"insert_after": "vgb_si_ngay_dong_y", "read_only": 1, "no_copy": 1,
			"description": "Bếp đổi ở nhóm Đơn sỉ trên Kiểm bánh. Trống thì Bếp làm trước ngày giao 1 ngày."},
	],
}


def dam_bao():
	"""Bảng giá riêng và nhóm khách sỉ phải có (gọi sau migrate, không ghi đè)."""
	if not frappe.db.exists("Price List", BANG_GIA):
		frappe.get_doc({"doctype": "Price List", "price_list_name": BANG_GIA, "selling": 1, "buying": 0,
			"currency": "VND", "enabled": 1}).insert(ignore_permissions=True)
	if not frappe.db.exists("Customer Group", NHOM_KHACH):
		goc = frappe.db.get_value("Customer Group", {"is_group": 1, "parent_customer_group": ["in", ["", None]]}, "name") \
			or "All Customer Groups"
		frappe.get_doc({"doctype": "Customer Group", "customer_group_name": NHOM_KHACH, "parent_customer_group": goc,
			"is_group": 0}).insert(ignore_permissions=True)


def _cong_ty():
	return frappe.db.get_single_value("Global Defaults", "default_company")


def _hom_nay():
	return str(nowdate())


def _vai():
	return set(frappe.get_roles())


def _kiem_quyen_sales():
	if not set(QUYEN_SALES_SI) & _vai():
		frappe.throw("Duyệt khách sỉ, bật công nợ và khai giá riêng mở cho Sales và giám đốc.")


def _kiem_quyen_giao():
	if not set(QUYEN_GIAO_SI) & _vai():
		frappe.throw("Giao đơn sỉ web mở cho Sales, quản lý cửa hàng, kho, kế toán và giám đốc.")


def _kiem_quyen_xem():
	if not set(QUYEN_XEM_SI) & _vai():
		frappe.throw("Màn Đơn sỉ web mở cho Sales, cửa hàng, kho, bếp, kế toán và giám đốc.")


def _co_tien():
	"""Người xem được thấy số tiền (bếp chỉ thấy món và số lượng)."""
	return bool(set(QUYEN_GIAO_SI) & _vai())


def _ds_diem():
	from vagabond import diem_ban

	return diem_ban.ds(chi_bat=True)


def _quay():
	from vagabond.ung_truoc_don import quay_chuyen_khoan

	return quay_chuyen_khoan(_ds_diem())


def _nuot_loi_tin(e, ten):
	from vagabond.loi_csdl import chet_giao_dich

	if chet_giao_dich(e):
		raise e
	frappe.log_error(frappe.get_traceback(), "banh_si: tin Zalo %s" % ten)


def _tat_tin():
	return getattr(frappe.flags, "vagabond_kiem_that", False)


def _bao_dang_ky(dk, ten):
	"""Quán vừa đăng ký: nhóm Bán hàng gọi lại."""
	if _tat_tin():
		return
	try:
		from vagabond import kenh_zalo

		tieu_de, dong = kenh_zalo.tach_tin(tin_dang_ky(dk))
		kenh_zalo.bao_hoac_ghi_loi("viec", "don_web", tieu_de, dong, khoa="si_dk:%s" % ten, nguon=ten,
			ma_tin="bh_si_dang_ky")
	except Exception as e:
		_nuot_loi_tin(e, "bh_si_dang_ky")


def _bao_don_moi(don, so_name, tra_truoc):
	"""Đơn mới: Sales biết; đơn công nợ là đơn chắc chắn nên bếp biết ngay."""
	if _tat_tin():
		return
	try:
		from vagabond import kenh_zalo

		tieu_de, dong = kenh_zalo.tach_tin(tin_don(don, "moi_tt" if tra_truoc else "moi_no"))
		kenh_zalo.bao_hoac_ghi_loi("viec", "don_web", tieu_de, dong, khoa="si_moi:%s" % so_name, nguon=so_name,
			ma_tin="bh_si_don_moi")
	except Exception as e:
		_nuot_loi_tin(e, "bh_si_don_moi")
	if not tra_truoc:
		_bao_bep(don, so_name)


def _bao_da_tt(don, so_name):
	"""Đơn trả trước nhận tiền: Sales xác nhận, bếp lên kế hoạch."""
	if _tat_tin():
		return
	try:
		from vagabond import kenh_zalo

		tieu_de, dong = kenh_zalo.tach_tin(tin_don(don, "da_tt"))
		kenh_zalo.bao_hoac_ghi_loi("viec", "don_web", tieu_de, dong, khoa="si_tt:%s" % so_name, nguon=so_name,
			ma_tin="bh_si_da_tt")
	except Exception as e:
		_nuot_loi_tin(e, "bh_si_da_tt")
	_bao_bep(don, so_name)


def _bao_bep(don, so_name):
	"""Bếp nhận đơn CHẮC CHẮN làm: công nợ ngay lúc đặt, trả trước khi tiền về."""
	if _tat_tin():
		return
	try:
		from vagabond import kenh_zalo

		tieu_de, dong = kenh_zalo.tach_tin(tin_don(don, "bep"))
		kenh_zalo.bao_hoac_ghi_loi("thong_bao", "san_xuat", tieu_de, dong, khoa="si_bep:%s" % so_name, nguon=so_name,
			ma_tin="bep_si_don")
	except Exception as e:
		_nuot_loi_tin(e, "bep_si_don")


# ----------------------------------------------------------- giá riêng

def _dong_gia(khach, ds_mon=None):
	"""Dòng giá riêng của một quán. v1257: đưa `ds_mon` và khach=None thì đọc của MỌI quán
	cho các món đó (so giá xin với quán khác); mỗi dòng có tên khách để tách."""
	loc = {"item_code": ["in", list(ds_mon) or ["__"]], "customer": ["is", "set"]} if khach is None and ds_mon is not None else {"customer": khach}
	return frappe.get_all("Item Price", filters={"price_list": BANG_GIA, "selling": 1, **loc},
		fields=["name", "item_code", "customer", "price_list_rate", "valid_from", "valid_upto", "modified", "uom"],
		limit_page_length=0)


def gia_cua_khach(khach, ngay=None):
	"""MỘT nguồn giá quán sỉ trả: {mã: {gia, muc, nguon, ten, anh, dvt, nhom, ip,
	tu}} của món đang bán ngày `ngay`. Trang khách, lúc lập đơn và màn Sales đều
	đọc đây. v890: ba tầng trên cùng mã món, tầng trên thắng (gia_si.chon_tang):
	giá hợp đồng của quán (dòng giá riêng, đã duyệt) > bảng giá sỉ quán được gán
	> bảng giá cho quán mới. `muc` là các mức theo số cái, `gia` là giá mức 1.
	Không cổng quyền (trang khách là Guest); cửa gọi tự kiểm."""
	if not khach:
		return {}
	from vagabond import gia_si

	hn = ngay or _hom_nay()
	dang = chon_gia(_dong_gia(khach), hn)
	_bac, muc_bac, _moi, muc_moi = gia_si.tang_bang(khach, hn)
	gop = gia_si.chon_tang({ma: r.price_list_rate for ma, r in dang.items()}, muc_bac, muc_moi)
	# v899: món Sales đã Ngừng bán cho quán thì không bán, kể cả khi bảng giá chung có giá.
	for ma in mon_ngung(khach):
		gop.pop(ma, None)
	if not gop:
		return {}
	mon = {r.name: r for r in frappe.get_all("Item", filters={"name": ["in", list(gop)], "disabled": 0,
		"is_sales_item": 1, "has_variants": 0}, fields=["name", "item_name", "image", "stock_uom", "item_group"],
		limit_page_length=0)}
	ra = {}
	for ma, g in gop.items():
		if ma not in mon:
			continue
		r = dang.get(ma) if g["nguon"] == gia_si.NGUON_HD else None
		ra[ma] = {"gia": tron(g["gia"]), "muc": g["muc"], "nguon": g["nguon"], "ten": mon[ma].item_name or ma,
			"anh": mon[ma].image or "", "dvt": mon[ma].stock_uom or "", "nhom": mon[ma].item_group or "",
			"ip": r.name if r else "", "tu": str(r.valid_from or "") if r else ""}
	return ra


DT_NGUNG = "Vagabond Si Ngung Ban"


def mon_ngung(khach):
	"""Mã các món đang ngừng bán cho một khách (một nguồn cho gia_cua_khach)."""
	if not khach:
		return set()
	return set(frappe.get_all(DT_NGUNG, filters={"khach": khach, "dang_ngung": 1}, pluck="mon", limit_page_length=0))


def cap_ngung(ds_mon):
	"""{(khách, mã)} đang ngừng bán, của mọi quán cho vài món. Cùng bảng với mon_ngung."""
	return {(r.khach, r.mon) for r in frappe.get_all(DT_NGUNG, filters={"mon": ["in", list(ds_mon) or ["__"]], "dang_ngung": 1},
		fields=["khach", "mon"], limit_page_length=0)}


def chan_neu_ngung(khach, ma):
	"""Chặn gửi giá hợp đồng cho món đang ngừng bán: phải Bán lại trước."""
	if ma in mon_ngung(khach):
		frappe.throw("Món này đang ngừng bán cho quán. Bấm Bán lại ở mục Món đã ngừng bán rồi mới gửi giá hợp đồng.")


# ------------------------------------------------------------- phiên khách

def _dn():
	"""dang_nhap kéo requests: nạp trong thân hàm (CI tay không)."""
	from vagabond import dang_nhap

	return dang_nhap


def _khong_cache():
	frappe.local.response_headers["Cache-Control"] = "private, no-store"


DT_NGUOI, O_NGUOI = "Vagabond Nguoi Dat Si", "vgb_si_nguoi"


def khach_mang_so(so, tru="", chi_dang_mo=True, cot=("name", "customer_name")):
	"""MỘT nguồn (v1101, anh Việt 27/12/2026: một công ty nhiều người đặt): khách sỉ web có số này ở ô
	số chính hoặc ở bảng Người đặt hàng sỉ. Đăng nhập, chặn trùng số, Thêm quán, Tìm khách sỉ cùng gọi."""
	if not so:
		return []
	loc = {"vgb_si_web": 1}
	if chi_dang_mo:
		loc["disabled"] = 0
	ra = [r for r in frappe.get_all("Customer", filters=dict(loc, vgb_si_sdt=so), fields=list(cot), limit_page_length=0)
		if r.name != tru]
	co = {r.name for r in ra}
	cha = sorted({r.parent for r in frappe.get_all(DT_NGUOI, filters={"parenttype": "Customer", "parentfield": O_NGUOI,
		"sdt": so}, fields=["parent"], limit_page_length=0) if r.get("parent")} - co - {tru})
	if cha:
		ra += frappe.get_all("Customer", filters=dict(loc, name=["in", cha]), fields=list(cot), limit_page_length=0)
	return ra


def ds_nguoi_dat(sdt_chinh, dong):
	"""Danh sách người đặt của một khách để hiện và dùng chung (vận đơn, đơn sỉ): bảng Người đặt hàng sỉ,
	số chính cũ chưa có trong bảng thì đứng đầu, chưa ghi tên. Phép thuần."""
	ra, co = [], set()
	for r in dong or []:
		so = chuan_sdt(r.get("sdt")) or ""
		if so and so not in co:
			co.add(so)
			ra.append({"sdt": so, "ten": (r.get("ten") or "").strip(), "chuc_vu": (r.get("chuc_vu") or "").strip()})
	if sdt_chinh and sdt_chinh not in co:
		ra.insert(0, {"sdt": sdt_chinh, "ten": "", "chuc_vu": ""})
	return ra


def nguoi_dat_cua(khach, chinh=None):
	"""Người đặt hàng của một khách sỉ: [{"sdt", "ten", "chuc_vu"}], số chính đứng đầu. Mô đun khác (vận đơn,
	đơn sỉ) đọc ở đây. `chinh`: số chính đã đọc sẵn thì truyền vào, khỏi đọc lại."""
	if chinh is None:
		chinh = frappe.db.get_value("Customer", khach, "vgb_si_sdt") or ""
	dong = frappe.get_all(DT_NGUOI, filters={"parenttype": "Customer", "parent": khach, "parentfield": O_NGUOI},
		fields=["sdt", "ten", "chuc_vu"], order_by="idx asc", limit_page_length=0)
	return ds_nguoi_dat(chinh, dong)


def _khach_cua_sdt(noi_dia):
	"""Khách sỉ đã mở web mang số Zalo này (số chính hay một người đặt). Trả (dict, lý do). Nhiều khách cùng
	số thì không đoán, để Sales đối chiếu. Dict kèm nguoi_dat: người đang đăng nhập đặt."""
	if not noi_dia:
		return None, "chua_mo_si"
	ds = khach_mang_so(noi_dia, cot=("name", "customer_name", "vgb_si_cuoi_ky", "tax_id"))
	if len(ds) > 1:
		return None, "can_doi_chieu"
	if not ds:
		return None, "chua_mo_si"
	kh = ds[0]
	kh["nguoi_dat"] = next((n for n in nguoi_dat_cua(kh.name) if n["sdt"] == noi_dia), {"sdt": noi_dia, "ten": "", "chuc_vu": ""})
	return kh, ""


def _khach_phien():
	"""Khách của phiên cookie `vgb_khach_si`. Trả (dict, lý do)."""
	so = _dn()._phien(frappe.request.cookies.get(COOKIE))
	if not so:
		return None, "chua_dang_nhap"
	return _khach_cua_sdt(_dn()._sdt_noi_dia(so))


@frappe.whitelist(allow_guest=True)
@rate_limit(limit=60, seconds=600)
def san_sang():
	"""Trang hỏi có gửi mã OTP được không (chưa khai mẫu ZNS thì ẩn đăng nhập)."""
	from vagabond.lib import cfg

	from vagabond import kenh_khach

	mo = kenh_khach.kenh_mo(cfg())
	# v767: khách sỉ chọn nhận mã qua Zalo hay WhatsApp.
	return {"otp": 1 if (mo["zalo"] or mo["whatsapp"]) else 0, "kenh_ma": mo, "so_ngay": SO_NGAY_GIAO}


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=12, seconds=600)
def gui_ma(sdt, kenh=None):
	"""Gửi mã OTP CHỈ cho số đã được Sales mở đặt sỉ: số lạ không tốn tin.
	v767: gửi qua kênh khách chọn (Zalo mặc định, hoặc WhatsApp)."""
	from vagabond import kenh_khach
	from vagabond.lib import cfg

	k = kenh_khach.chuan_kenh(kenh)
	if not kenh_khach.kenh_mo(cfg())[k]:
		return {"ok": 0, "ly_do": "chua_mo", "kenh": k}
	kh, ly = _khach_cua_sdt(chuan_sdt(sdt))
	if not kh:
		return {"ok": 0, "ly_do": ly}
	r = _dn().gui_ma(sdt, k)
	# v653: kênh đã gửi (zalo, whatsapp) để màn nói đúng kênh.
	return {"ok": r.get("ok", 0), "ly_do": r.get("ly_do", ""), "song_giay": r.get("song_giay", 0), "kenh": r.get("kenh") or k, "so": r.get("so", "")}


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=30, seconds=600)
def xac_thuc(sdt, ma):
	kh, ly = _khach_cua_sdt(chuan_sdt(sdt))
	if not kh:
		return {"ok": 0, "ly_do": ly}
	r = _dn().xac_thuc(sdt, ma)
	if not r.get("ok"):
		return {"ok": 0, "ly_do": r.get("ly_do", "ma_khong_dung")}
	# Cookie riêng, như thanh_vien: không đặt domain, chỉ đúng tên miền khách.
	frappe.local.cookie_manager.set_cookie(COOKIE, r["token"], httponly=True, secure=True, samesite="Strict",
		max_age=_dn().PHIEN_SONG_NGAY * 86400)
	_khong_cache()
	return {"ok": 1}


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=30, seconds=600)
def thoat():
	_dn().thoat(frappe.request.cookies.get(COOKIE))
	frappe.local.cookie_manager.delete_cookie(COOKIE)
	_khong_cache()
	return {"ok": 1}


def _don_cua_khach(khach, gioi_han=30):
	"""Đơn của một khách cho trang Tài khoản: MỌI đơn đang mở (chờ chuyển
	khoản, chờ giao) cộng `gioi_han` đơn mới nhất (lịch sử). Codex #531 vòng 8:
	câu cũ cắt 30 đơn mới nhất TRƯỚC khi chia đang mở và lịch sử, nên khách có
	một đơn chờ chuyển khoản rồi đặt thêm 30 đơn thì đơn đó biến mất khỏi "Đơn
	sắp giao" cùng nút mở lại QR."""
	from vagabond.ung_truoc_don import dk_don_mo, gop_ten_don

	dk = dk_don_mo("vgb_si_ma", TIEN_TO_MA)
	mo = frappe.db.sql("""select so.name, so.creation from `tabSales Order` so where so.customer = %s
		and ifnull(so.vgb_si_ma, '') != '' and """ + dk + " order by so.creation desc", (khach,), as_dict=True)
	gan = frappe.db.sql("""select so.name, so.creation from `tabSales Order` so where so.customer = %s
		and ifnull(so.vgb_si_ma, '') != '' and so.docstatus in (1, 2) order by so.creation desc limit %s""",
		(khach, int(gioi_han)), as_dict=True)
	ds = sorted(gop_ten_don(mo, gan), key=lambda r: str(r.get("creation") or ""), reverse=True)
	return [tom_tat(r["name"]) for r in ds]


def _hang_don(so_name, khoa=False):
	if khoa:
		# Đọc hiện tại các dòng (ô parent có chỉ mục): phiếu đặt của giao dịch
		# khác vừa commit thì ảnh chụp không có dòng nào.
		ds = frappe.db.sql("""select item_code, item_name, qty, rate, amount, idx from `tabSales Order Item`
			where parent = %s and parenttype = 'Sales Order' order by idx asc for update""", (so_name,), as_dict=True)
	else:
		ds = frappe.get_all("Sales Order Item", filters={"parent": so_name}, fields=["item_code", "item_name", "qty",
			"rate", "amount", "idx"], order_by="idx asc", limit_page_length=0)
	anh = {r.name: r.image or "" for r in frappe.get_all("Item", filters={"name": ["in", [d.item_code for d in ds] or ["__"]]},
		fields=["name", "image"], limit_page_length=0)}
	return [{"ma": d.item_code, "ten": d.item_name, "sl": flt(d.qty), "gia": tron(d.rate), "tien": tron(d.amount),
		"anh": anh.get(d.item_code, "")} for d in ds]


@frappe.whitelist(allow_guest=True)
@rate_limit(limit=60, seconds=600)
def toi():
	"""Mọi thứ trang khách sỉ cần sau khi đăng nhập: bảng giá riêng, đơn sắp
	giao, lịch sử, công nợ. Khách luôn lấy từ số đã xác thực, không nhận mã
	khách từ trình duyệt."""
	_khong_cache()
	kh, ly = _khach_phien()
	if not kh:
		return {"ok": 0, "ly_do": ly}
	hn = _hom_nay()
	bang = gia_cua_khach(kh.name, hn)
	don = _don_cua_khach(kh.name)
	cu = next((d for d in don if d["trang_thai"] != "da_huy"), None)
	lai, bo = dat_lai(cu["dong"], bang) if cu else ([], [])
	ra = {"ok": 1, "ten": kh.customer_name or kh.name, "cuoi_ky": 1 if kh.vgb_si_cuoi_ky else 0,
		"ky_no": KY_NO, "phi_nguong": si_phi_giao.nguong(), "hom_nay": hn, "ngay_som": str(ngay_som_nhat(hn)), "so_ngay": SO_NGAY_GIAO,
		"mon": [{"ma": k, "ten": v["ten"], "gia": v["gia"], "muc": v.get("muc") or [[1, v["gia"]]], "anh": v["anh"],
			"dvt": v["dvt"], "nhom": v["nhom"]} for k, v in sorted(bang.items(), key=lambda x: (x[1]["nhom"], x[1]["ten"]))],
		"sap_giao": [d for d in don if d["trang_thai"] in ("cho_tt", "cho_giao")],
		"lich_su": [d for d in don if d["trang_thai"] in ("da_giao", "da_huy")][:20],
		"don_truoc": {"ma": cu["ma"], "ngay": cu["ngay"], "dong": lai, "bo": len(bo)} if cu else None,
		"giao": si_van_don.giao_mac_dinh(kh.name), "no": None}
	if kh.vgb_si_cuoi_ky:
		from vagabond import cong_no

		n = cong_no.no_cua_khach(kh.name)
		ra["no"] = tom_tat_no(n["hd"], n["phieu"], n["han"], hn)
	return ra


def _ma_moi():
	dau = ma_tiep_theo("", _hom_nay())[:-4]
	cuoi = frappe.db.sql(
		"select vgb_si_ma from `tabSales Order` where vgb_si_ma like %s order by vgb_si_ma desc limit 1 for update",
		(dau + "%",))
	ma = ma_tiep_theo(cuoi[0][0] if cuoi else "", _hom_nay())
	for _ in range(50):
		if not frappe.db.exists(SO, {"vgb_si_ma": ma}):
			return ma
		ma = ma_tiep_theo(ma, _hom_nay())
	frappe.throw("Chưa sinh được mã đơn. Bấm gửi lại.")


def _da_gui(khach, lan, dau, khoa=False):
	"""Đơn cùng mã lần gửi đã có thì trả đơn đó. khoa=True: đọc HIỆN TẠI (for
	update) sau khi đã chờ khoá hàng khách; đọc thường lúc đó vẫn là ảnh chụp
	REPEATABLE READ từ lần đọc phiên khách, không thấy đơn lần bấm trước vừa
	lập (Codex #531 f2)."""
	r = frappe.db.get_value(SO, {"vgb_si_lan": lan}, ["name", "customer", "vgb_si_du_lieu"], as_dict=True,
		for_update=khoa)
	if not r:
		return None
	if r.customer != khach or json.loads(r.vgb_si_du_lieu or "{}").get("bam") != dau:
		frappe.throw("Đơn này đã được gửi. Tải lại trang để đặt đơn mới.")
	return _ket_qua(r.name, khoa=khoa)


def _kho_mac_dinh(ma, cty):
	if not frappe.db.get_value("Item", ma, "is_stock_item"):
		return None
	return (frappe.db.get_value("Item Default", {"parent": ma, "company": cty}, "default_warehouse")
		or frappe.db.get_single_value("Stock Settings", "default_warehouse"))


def _lap_don(kh, don, lan):
	"""Sales Order đã ghi sổ, giá = giá riêng máy chủ (gồm VAT). Phí giao (si_phi_giao) là dòng cuối."""
	from vagabond.hoa_don_thue_vnd import nap_mau_thue
	from vagabond.thu_tien import nang_quyen_lap_phieu

	cty = _cong_ty()
	tt = cach_tra(kh.vgb_si_cuoi_ky)
	with nang_quyen_lap_phieu():
		so = frappe.new_doc(SO)
		so.company = cty
		so.customer = kh.name
		so.order_type = "Sales"
		so.transaction_date = _hom_nay()
		so.delivery_date = don["ngay"]
		so.currency = "VND"
		so.conversion_rate = 1
		so.selling_price_list = BANG_GIA
		so.ignore_pricing_rule = 1
		so.vgb_si_ma = _ma_moi()
		so.vgb_si_tt = tt
		so.vgb_si_lan = lan
		so.vgb_si_ngay_muon = don["ngay"]
		so.vgb_si_du_lieu = json.dumps(dict(don, ma=so.vgb_si_ma, khach=kh.customer_name or kh.name,
			nguoi_dat=kh.get("nguoi_dat") or {}), ensure_ascii=False)
		for d in don["dong"]:
			dong = {"item_code": d["ma"], "qty": d["sl"], "rate": d["gia"], "price_list_rate": d["gia"],
				"delivery_date": don["ngay"]}
			kho = _kho_mac_dinh(d["ma"], cty)
			if kho:
				dong["warehouse"] = kho
			so.append("items", dong)
		phi = (don.get("phi_giao") or {}).get("phi") or 0
		if phi:
			so.append("items", dict(si_phi_giao.dong_phieu(phi), delivery_date=don["ngay"]))
		# Giá riêng ĐÃ GỒM VAT: nạp mẫu thuế "đã gồm trong giá" như hoá đơn bán
		# của app, để tổng phiếu đặt đúng bằng tổng tiền khách thấy.
		nap_mau_thue(so)
		so.flags.ignore_permissions = True
		so.insert(ignore_permissions=True)
		tong = flt(so.rounded_total) or flt(so.grand_total)
		if abs(tong - don["tong"] - phi) > LECH:
			frappe.log_error("Đơn sỉ %s tổng %s khác tổng giá riêng %s cộng phí giao %s" % (so.name, tong, don["tong"], phi),
				"banh_si: tổng phiếu đặt lệch giá")
			frappe.throw("Chưa nhận đơn được lúc này. Quý khách gọi Sales để đặt.")
		so.submit()
	return so


def _qr(ma, so):
	from vagabond import qr_chuyen_khoan, tai_khoan

	tk = tai_khoan.tk_cho(NGUON, _quay())
	return {"ngan_hang": tk.get("bank") or "", "stk": tk.get("stk") or "", "ten_tk": tk.get("ten") or "",
		"so_tien": tron(so), "noi_dung": ma, "anh": qr_chuyen_khoan.anh_qr(tk, so, ma)}


def _ket_qua(so_name, khoa=False):
	"""khoa=True: dựng phản hồi bằng phép đọc hiện tại, dùng khi phiếu đặt vừa
	được tìm thấy sau khi chờ khoá (lần gửi lại). Đọc thường lúc đó là ảnh chụp
	cũ, không thấy phiếu đặt lần trước vừa commit (Codex #531 vòng 3)."""
	t = tom_tat(so_name, khoa=khoa)
	if t["tra_truoc"] and t["con_lai"] > 0 and t["trang_thai"] == "cho_tt":
		t["qr"] = _qr(t["ma"], t["con_lai"])
	return dict(t, ok=1)


def _bao_phi_truoc(khach, raw, lan):
	"""Báo phí của hãng cho đơn sắp lập. Đơn đã gửi rồi, đơn sai hay đơn đủ mức miễn phí thì không hỏi;
	`dat` kiểm lại đơn sau khoá và báo lỗi ở đó."""
	if frappe.db.exists(SO, {"vgb_si_lan": lan}):
		return None
	try:
		don = chuan_don(raw, gia_cua_khach(khach, _hom_nay()), _hom_nay())
	except (TypeError, ValueError):
		return None
	if don["tong"] >= si_phi_giao.nguong():
		return None
	return si_phi_giao.bao(khach, don.get("giao") or si_van_don.giao_cua_don(khach, {}), don["ngay"])


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=20, seconds=600)  # hỏi phí giao bên trong cũng đếm vào cùng khoá: đơn có phí là hai lượt
def dat(du_lieu, ma_lan_gui):
	"""Khách sỉ gửi đơn. Gửi lại cùng mã lần gửi thì trả đơn cũ. Phí giao vừa tính khác số quán đang
	thấy thì chưa lập đơn, trả {ok: 0, ly_do: "phi_doi"} kèm số mới để quán xem lại."""
	if not isinstance(ma_lan_gui, str) or not re.fullmatch(r"[a-f0-9-]{36}", ma_lan_gui):
		frappe.throw("Tải lại trang để bắt đầu đặt hàng.")
	kh, ly = _khach_phien()
	if not kh:
		frappe.throw("Phiên đăng nhập đã hết. Đăng nhập lại bằng số Zalo rồi gửi đơn.")
	try:
		raw = json.loads(du_lieu) if isinstance(du_lieu, str) else du_lieu
		if not isinstance(raw, dict) or len(json.dumps(raw, ensure_ascii=False)) > 20000:
			raise ValueError("Đơn quá dài hoặc không hợp lệ.")
	except (TypeError, ValueError) as e:
		frappe.throw(str(e))
	# Số phí quán đang thấy không phải nội dung đơn: gửi lại sau khi phí đổi vẫn là cùng một đơn.
	dau = bam({k: v for k, v in raw.items() if k != "phi_giao"})
	lan = hashlib.sha256(("bsi:" + ma_lan_gui).encode()).hexdigest()[:40]
	# Hỏi hãng giao TRƯỚC khi khoá, để không giữ khoá trong lúc chờ mạng.
	bao = _bao_phi_truoc(kh.name, raw, lan)
	# Khoá hàng khách: hai lần bấm gửi cùng lúc xếp hàng, lần sau thấy đơn lần trước.
	frappe.db.sql("select name from `tabCustomer` where name=%s for update", (kh.name,))
	cu = _da_gui(kh.name, lan, dau, khoa=True)
	if cu:
		return cu
	try:
		don = chuan_don(raw, gia_cua_khach(kh.name, _hom_nay()), _hom_nay())
	except (TypeError, ValueError) as e:
		frappe.throw(str(e))
	don["phi_giao"] = si_phi_giao.quyet(don["tong"], si_phi_giao.nguong(), bao)
	if not si_phi_giao.quan_da_thay(raw, don["phi_giao"]):
		if "phi_giao" not in raw:
			frappe.throw("Đơn này có phí giao. Quý khách vui lòng tải lại trang để xem phí trước khi gửi.")
		return {"ok": 0, "ly_do": "phi_doi", "phi": don["phi_giao"]["phi"], "nguong": don["phi_giao"]["nguong"]}
	don["bam"] = dau
	if don.get("giao"):
		# Chép cả phường, toạ độ của dòng trong sổ để xếp tuyến và gọi xe.
		don["giao"] = si_van_don.giao_cua_don(kh.name, {"giao": si_van_don.nho_dia_chi(kh.name, don["giao"])})
	so = _lap_don(kh, don, lan)
	_bao_don_moi(dict(don, ma=so.vgb_si_ma, khach=kh.customer_name or kh.name), so.name, so.vgb_si_tt == PT_TRA_TRUOC)
	frappe.db.commit()
	return _ket_qua(so.name)


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=60, seconds=600)
def trang_thai_don(ma):
	"""Trang khách hỏi đơn trả trước đã nhận tiền chưa. Chỉ đơn CỦA khách phiên
	này; hỏi xong máy thử khớp sao kê của đúng đơn đó."""
	kh, ly = _khach_phien()
	if not kh or not (isinstance(ma, str) and RE_MA.fullmatch(ma)):
		frappe.throw("Không tìm thấy đơn.")
	ten = frappe.db.get_value(SO, {"vgb_si_ma": ma, "customer": kh.name, "docstatus": 1}, "name")
	if not ten:
		frappe.throw("Không tìm thấy đơn.")
	try:
		khop_don(ten)
		frappe.db.commit()
	except Exception as e:
		frappe.db.rollback()
		from vagabond.loi_csdl import chet_giao_dich

		if chet_giao_dich(e):
			raise
		frappe.log_error(frappe.get_traceback(), "banh_si: khớp khi khách hỏi")
	t = tom_tat(ten)
	# Tổng và tình trạng phí: Sales vừa đổi phí giao thì trang mở lại đơn để lấy số và mã QR mới.
	return {"trang_thai": t["trang_thai"], "nhan": t["nhan"], "con_lai": t["con_lai"], "tong": t["tong"], "phi_tt": t["phi_tt"]}


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=10, seconds=600)
def qr_no():
	"""Khách công nợ bấm "Thanh toán qua QR": QR gộp phiếu đòi nợ (cong_no)."""
	kh, ly = _khach_phien()
	if not kh:
		return {"ok": 0, "ly_do": ly}
	if not kh.vgb_si_cuoi_ky:
		return {"ok": 0, "ly_do": "khong_cong_no"}
	from vagabond import cong_no

	n = cong_no.qr_no_cua_khach(kh.name)
	frappe.db.commit()
	return {"ok": 1, "phieu": n["phieu"], "no": tom_tat_no(n["hd"], n["phieu"], n["han"], _hom_nay())}


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=30, seconds=600)
def qr_don(ma):
	"""Khách sỉ trả trước mở lại QR của MỘT đơn chưa chuyển tiền (Codex #531 f4).

	QR trước đây chỉ nằm trong bộ nhớ trang ngay sau lúc đặt: khách tải lại
	trang hoặc sang Tài khoản là mất, không chuyển tiền được. Chỉ đơn CỦA khách
	phiên này (khách lấy từ cookie, không nhận mã khách từ trình duyệt). Số
	tiền là phần còn phải thu máy chủ tính (`tom_tat`); đơn đã nhận đủ tiền, đơn
	công nợ, đơn huỷ không có QR (cùng luật `_ket_qua` lúc đặt)."""
	_khong_cache()
	kh, ly = _khach_phien()
	if not kh or not (isinstance(ma, str) and RE_MA.fullmatch(ma)):
		frappe.throw("Không tìm thấy đơn.")
	ten = frappe.db.get_value(SO, {"vgb_si_ma": ma, "customer": kh.name, "docstatus": 1}, "name")
	if not ten:
		frappe.throw("Không tìm thấy đơn.")
	return _ket_qua(ten)


# ---------------------------------------------------- đăng ký (khách vãng lai)

def _da_nhan_dk(ten, dau, khoa=False):
	cu = frappe.db.get_value(DT_DK, ten, ["name", "bam_noi_dung", "nhu_cau", "gui_bang"], as_dict=True, for_update=khoa)
	if not cu:
		return None
	if cu.bam_noi_dung != dau:
		frappe.throw("Đăng ký trước đã được nhận. Tải lại trang để gửi thêm.")
	ra = {"ok": 1, "ma": cu.name[:8].upper()}
	if cu.nhu_cau == NHU_CAU_CU:
		ra["bang_gia"] = 1 if str(cu.gui_bang or "").startswith("Đã gửi") else 0
	return ra


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=5, seconds=600)
def dang_ky(du_lieu, ma_lan_gui):
	"""Quán gửi đăng ký đặt bánh sỉ. Gửi lại cùng mã lần gửi thì trả kết quả cũ."""
	if not isinstance(ma_lan_gui, str) or not re.fullmatch(r"[a-f0-9-]{36}", ma_lan_gui):
		frappe.throw("Tải lại trang để bắt đầu đăng ký.")
	try:
		raw = json.loads(du_lieu) if isinstance(du_lieu, str) else du_lieu
		chuoi = json.dumps(raw, sort_keys=True, ensure_ascii=False)
		if not isinstance(raw, dict) or len(chuoi) > 3000:
			raise ValueError("Đăng ký quá dài hoặc không hợp lệ.")
		dk = chuan_dang_ky(raw)
	except (TypeError, ValueError) as e:
		frappe.throw(str(e))
	dau = hashlib.sha256(chuoi.encode()).hexdigest()
	ten = hashlib.sha256(("bsi_dk:" + ma_lan_gui).encode()).hexdigest()[:40]
	cu = _da_nhan_dk(ten, dau)
	if cu:
		return cu
	d = frappe.get_doc(dict(dk, doctype=DT_DK, name=ten, bam_noi_dung=dau, trang_thai="Chờ duyệt"))
	xin_bang = dk["nhu_cau"] == NHU_CAU_CU
	if xin_bang:
		from vagabond import gia_si

		d.ma_xem = gia_si.ma_xem(ten)
	d.flags.dang_ky_web = True
	moc = "dang_ky_si_" + frappe.generate_hash(length=12)
	frappe.db.savepoint(moc)
	so_thong_bao = len(frappe.local.message_log or [])
	try:
		d.insert(ignore_permissions=True)
	except frappe.DuplicateEntryError:
		frappe.db.rollback(save_point=moc)
		cu = _da_nhan_dk(ten, dau, khoa=True)
		if not cu:
			raise
		del frappe.local.message_log[so_thong_bao:]
		return cu
	ra = {"ok": 1, "ma": d.name[:8].upper()}
	if xin_bang:
		# v890 (anh Việt 17/12): quán để lại thông tin là nhận bảng giá ngay qua
		# Zalo, Sales không phải làm gì. Zalo lỗi không làm hỏng đăng ký.
		da_gui, kq = gia_si.gui_bang_gia(d.name, dk["sdt"], dk["ten_quan"], d.ma_xem)
		dk = dict(dk, gui_bang=kq)
		ra["bang_gia"] = 1 if da_gui else 0
	_bao_dang_ky(dk, d.name)
	return ra


def kiem_phieu_dang_ky(doc):
	"""Hook validate của Vagabond Dang Ky Si: chỉ nhận từ trang web; Sales chỉ
	đổi trạng thái, khách gắn, ghi chú xử lý, không sửa chữ khách đã gửi."""
	if doc.is_new():
		if not (getattr(doc.flags, "dang_ky_web", None) or getattr(doc.flags, "sales_them", None)):
			frappe.throw("Đăng ký bánh sỉ chỉ nhận từ trang Bánh sỉ hoặc nút Thêm quán ở màn Khách sỉ web.")
		return
	cu = doc.get_doc_before_save()
	if cu:
		for ten in ("ten_quan", "mst", "sdt", "loai_hinh", "luong_tuan", "ghi_chu", "bam_noi_dung", "nhu_cau"):
			if str(cu.get(ten) or "") != str(doc.get(ten) or ""):
				frappe.throw("Giữ nguyên đăng ký khách đã gửi. Ghi thay đổi vào ghi chú xử lý.")
		if cu.trang_thai != "Chờ duyệt" and doc.trang_thai != cu.trang_thai:
			frappe.throw("Đăng ký đã %s, không đổi trạng thái lại được." % cu.trang_thai.lower())
	if doc.trang_thai not in TT_DK:
		frappe.throw("Chọn trạng thái đăng ký hợp lệ.")


# ------------------------------------------------------------ màn Sales (app)

@frappe.whitelist(methods=["POST"])
def them_quan(du_lieu, ma_lan_gui):
	"""v1101 (anh Việt 27/12/2026): Sales thêm quán sỉ ngay ở màn Khách sỉ web, cùng các ô của form
	trang Bánh sỉ, rồi duyệt tiếp như một đăng ký (sheet Duyệt). Không gửi bảng giá, không báo nhóm.
	Số đó đã có đăng ký chờ duyệt thì trả đăng ký đó, không tạo thêm. Gửi lại cùng mã lần gửi thì
	trả đúng đăng ký cũ."""
	_kiem_quyen_sales()
	if not isinstance(ma_lan_gui, str) or not re.fullmatch(r"[a-f0-9-]{36}", ma_lan_gui):
		frappe.throw("Mở lại nút Thêm quán rồi gửi lại.")
	try:
		raw = json.loads(du_lieu) if isinstance(du_lieu, str) else du_lieu
		if not isinstance(raw, dict):
			raise ValueError("Kiểm tra lại thông tin quán.")
		dk = chuan_dang_ky(dict(raw, nhu_cau=NHU_CAU[0][0]))
	except (TypeError, ValueError) as e:
		frappe.throw(str(e))
	dk["nhu_cau"] = NHU_CAU_SALES
	ten = hashlib.sha256(("bsi_dk:" + ma_lan_gui).encode()).hexdigest()[:40]
	dau = hashlib.sha256(json.dumps(dk, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
	truong = ["name", "ten_quan", "mst", "sdt", "loai_hinh", "luong_tuan", "ghi_chu", "trang_thai", "khach", "xu_ly",
		"creation", "nhu_cau", "bam_noi_dung"]
	if frappe.db.exists(DT_DK, ten):
		# Codex PR 1084: lần gửi trước đã lưu mà màn không nhận được trả lời, Sales sửa rồi gửi lại cùng mã:
		# không âm thầm trả bản cũ như thể đã lưu thông tin mới.
		if frappe.db.get_value(DT_DK, ten, ["bam_noi_dung"], as_dict=True).bam_noi_dung != dau:
			frappe.throw("Quán này đã được thêm với thông tin lần gửi trước. Đóng sheet, mở đăng ký ở tab Chờ duyệt để xem.")
	else:
		cho = frappe.get_all(DT_DK, filters={"sdt": dk["sdt"], "trang_thai": "Chờ duyệt"}, fields=truong,
			order_by="creation desc", limit_page_length=1)
		if cho:
			cho[0].pop("bam_noi_dung", None)
			return frappe._dict(cho[0], luc=str(cho[0].creation or "")[:16], da_co=1)
		khac = khach_mang_so(dk["sdt"], chi_dang_mo=False)
		if khac:
			frappe.throw("Số %s đã là số đặt sỉ của %s. Mở thẻ Khách đang đặt để xem quán." % (
				dk["sdt"], khac[0].customer_name or khac[0].name))
		d = frappe.get_doc(dict(dk, doctype=DT_DK, name=ten, trang_thai="Chờ duyệt",
			bam_noi_dung=dau, xu_ly="Sales thêm quán ở màn Khách sỉ web."))
		d.flags.sales_them = True
		d.insert(ignore_permissions=True)
		frappe.db.commit()
	r = frappe.db.get_value(DT_DK, ten, truong, as_dict=True)
	r.pop("bam_noi_dung", None)
	r["luc"] = str(r.creation or "")[:16]
	return r


@frappe.whitelist()
def ds_dang_ky(trang_thai=""):
	_kiem_quyen_sales()
	truong = ["name", "ten_quan", "mst", "sdt", "loai_hinh", "luong_tuan", "ghi_chu", "trang_thai", "khach", "xu_ly",
		"creation", "luc_duyet", "nhu_cau"]
	cho = TT_DK[0]
	# Codex #531 v8: đăng ký CHỜ DUYỆT là việc đang chờ, đọc đủ; chỉ phần đã xử
	# lý (đã duyệt, từ chối) mới cắt 300 dòng mới nhất.
	rows = []
	if trang_thai in ("", cho) or trang_thai not in TT_DK:
		rows += frappe.get_all(DT_DK, filters={"trang_thai": cho}, fields=truong, order_by="creation desc",
			limit_page_length=0)
	if trang_thai != cho:
		loc = {"trang_thai": trang_thai} if trang_thai in TT_DK else {"trang_thai": ["!=", cho]}
		rows += frappe.get_all(DT_DK, filters=loc, fields=truong, order_by="creation desc", limit_page_length=300)
	rows.sort(key=lambda r: str(r.get("creation") or ""), reverse=True)
	dem = {t: 0 for t in TT_DK}
	for r in frappe.db.sql("select trang_thai, count(*) from `tab%s` group by trang_thai" % DT_DK):
		dem[r[0]] = r[1]
	ten = {r.name: r.customer_name for r in frappe.get_all("Customer", filters={"name": ["in", [x.khach for x in rows
		if x.khach] or ["__"]]}, fields=["name", "customer_name"], limit_page_length=0)}
	for r in rows:
		r["ten_khach"] = ten.get(r.khach, "")
		r["luc"] = str(r.creation or "")[:16]
	return {"rows": rows, "dem": dem, "trang_thai": list(TT_DK)}


@frappe.whitelist()
def tim_khach(tu_khoa=""):
	"""Tìm khách có sẵn để gắn đăng ký (tên, mã, số điện thoại, MST)."""
	_kiem_quyen_sales()
	tu = str(tu_khoa or "").strip()
	loc = {"disabled": 0}
	if tu:
		from vagabond import tim_kiem

		loc = tim_kiem.them_loc(loc, "Customer", tu, ["name", "customer_name", "mobile_no", "tax_id"])
	ds = frappe.get_all("Customer", filters=loc, fields=["name", "customer_name", "customer_group", "mobile_no",
		"tax_id", "vgb_si_web", "vgb_si_cuoi_ky", "vgb_si_sdt", "image"], order_by="modified desc", limit_page_length=30)
	for r in ds:
		r["logo"] = logo_khach(r.pop("image", None))
	return ds


def _chan_trung_sdt(sdt, khach):
	khac = khach_mang_so(sdt, tru=khach, chi_dang_mo=False)
	if khac:
		frappe.throw("Số %s đang là số đặt sỉ của %s. Một số Zalo chỉ đăng nhập cho một khách." % (
			sdt, khac[0].customer_name or khac[0].name))


@frappe.whitelist(methods=["POST"])
def duyet(name, khach="", ten_khach="", mst="", dat_web=1, cuoi_ky=0):
	"""Duyệt một đăng ký: gắn vào khách có sẵn (`khach`) hoặc tạo khách mới ở
	nhóm Khách sỉ B2B, bật đặt sỉ web, bật hay tắt trả cuối kỳ 15 ngày."""
	_kiem_quyen_sales()
	dk = frappe.get_doc(DT_DK, name)
	if dk.trang_thai != "Chờ duyệt":
		frappe.throw("Đăng ký này đã %s." % dk.trang_thai.lower())
	khach = str(khach or "").strip()
	if khach:
		if not frappe.db.exists("Customer", {"name": khach, "disabled": 0}):
			frappe.throw("Không tìm thấy khách %s." % khach)
	else:
		ten = re.sub(r"\s+", " ", str(ten_khach or dk.ten_quan or "")).strip()
		if len(ten) < 2:
			frappe.throw("Điền tên khách để tạo hồ sơ.")
		try:
			ma_so = chuan_mst(mst if mst else dk.mst)
		except ValueError as e:
			frappe.throw(str(e))
		dam_bao()
		c = frappe.get_doc({"doctype": "Customer", "customer_name": ten, "customer_group": NHOM_KHACH,
			"customer_type": "Company" if ma_so else "Individual", "tax_id": ma_so or None, "mobile_no": dk.sdt})
		c.flags.ignore_permissions = True
		c.insert(ignore_permissions=True)
		khach = c.name
	_chan_trung_sdt(dk.sdt, khach)
	doi = {"vgb_si_web": 1 if int(dat_web or 0) else 0, "vgb_si_cuoi_ky": 1 if int(cuoi_ky or 0) else 0}
	# v1101: quán đã có người đặt khác thì số mới thêm thành một người đặt, không thay số chính của quán.
	co = [n["sdt"] for n in nguoi_dat_cua(khach)]
	if not co:
		doi["vgb_si_sdt"] = dk.sdt
	elif dk.sdt not in co:
		so_dong = frappe.db.count(DT_NGUOI, {"parenttype": "Customer", "parent": khach, "parentfield": O_NGUOI})
		frappe.get_doc({"doctype": DT_NGUOI, "parent": khach, "parenttype": "Customer", "parentfield": O_NGUOI,
			"idx": so_dong + 1, "sdt": dk.sdt, "ten": "", "chuc_vu": ""}).db_insert()
	frappe.db.set_value("Customer", khach, doi)
	dk.trang_thai = "Đã duyệt"
	dk.khach = khach
	dk.nguoi_duyet = frappe.session.user
	dk.luc_duyet = frappe.utils.now_datetime()
	dk.flags.ignore_permissions = True
	dk.save(ignore_permissions=True)
	frappe.db.commit()
	return dict({"ok": 1, "khach": khach}, **(_don_sang_cong_no(khach) if doi["vgb_si_cuoi_ky"] else {}))


@frappe.whitelist(methods=["POST"])
def tu_choi(name, ly_do=""):
	_kiem_quyen_sales()
	ly_do = re.sub(r"\s+", " ", str(ly_do or "")).strip()
	if len(ly_do) < 5:
		frappe.throw("Ghi lý do từ chối.")
	dk = frappe.get_doc(DT_DK, name)
	if dk.trang_thai != "Chờ duyệt":
		frappe.throw("Đăng ký này đã %s." % dk.trang_thai.lower())
	dk.trang_thai = "Từ chối"
	dk.xu_ly = ly_do[:500]
	dk.nguoi_duyet = frappe.session.user
	dk.luc_duyet = frappe.utils.now_datetime()
	dk.flags.ignore_permissions = True
	dk.save(ignore_permissions=True)
	frappe.db.commit()
	return {"ok": 1}


@frappe.whitelist()
def ds_khach(tim=""):
	"""Khách đã mở đặt sỉ trên web, kèm số món có giá riêng."""
	_kiem_quyen_sales()
	loc = {"vgb_si_web": 1}
	tu = str(tim or "").strip()
	if tu:
		from vagabond import tim_kiem

		loc = tim_kiem.them_loc(loc, "Customer", tu, ["name", "customer_name", "vgb_si_sdt", "tax_id"])
	from vagabond import gia_si

	rows = frappe.get_all("Customer", filters=loc, fields=["name", "customer_name", "tax_id", "vgb_si_sdt",
		"vgb_si_cuoi_ky", "disabled", "image", "vgb_si_bang_gia"], order_by="customer_name asc", limit_page_length=300)
	hn = _hom_nay()
	moi = gia_si.bang_quan_moi()
	for r in rows:
		# so_mon: món có giá hợp đồng riêng; bac: bảng giá quán trả cho món còn lại.
		r["so_mon"] = len(chon_gia(_dong_gia(r.name), hn))
		r["bac"] = gia_si.bac_cua_khach(r.name) or moi or ""
		r.pop("vgb_si_bang_gia", None)
		r["logo"] = logo_khach(r.pop("image", None))
	return {"rows": rows}


@frappe.whitelist(methods=["POST"])
def luu_khach(khach, dat_web=None, cuoi_ky=None, sdt=None):
	"""Bật tắt đặt sỉ web, trả cuối kỳ, đổi số Zalo đăng nhập của một khách."""
	_kiem_quyen_sales()
	if not frappe.db.exists("Customer", khach):
		frappe.throw("Không tìm thấy khách %s." % khach)
	doi = {}
	if dat_web is not None:
		doi["vgb_si_web"] = 1 if int(dat_web or 0) else 0
	if cuoi_ky is not None:
		doi["vgb_si_cuoi_ky"] = 1 if int(cuoi_ky or 0) else 0
	if sdt is not None:
		s = chuan_sdt(sdt)
		if not s:
			frappe.throw("Số Zalo đặt sỉ là số di động Việt Nam, ví dụ 0909123456.")
		_chan_trung_sdt(s, khach)
		# Một nguồn người đặt: đổi số chính là đổi số của người đứng đầu danh sách, số cũ không còn đăng nhập.
		ds = nguoi_dat_cua(khach)
		dau = dict(ds[0], sdt=s) if ds else {"sdt": s, "ten": "", "chuc_vu": ""}
		_ghi_nguoi_dat(khach, [dau] + [n for n in ds[1:] if n["sdt"] != s])
		doi["vgb_si_sdt"] = s
	if doi:
		frappe.db.set_value("Customer", khach, doi)
		frappe.get_doc("Customer", khach).add_comment("Info", "Khách sỉ web: %s" % ", ".join(
			"%s = %s" % (k, v) for k, v in doi.items()))
		frappe.db.commit()
	return dict({"ok": 1}, **(_don_sang_cong_no(khach) if doi.get("vgb_si_cuoi_ky") else {}))


def sang_cong_no(so_name):
	"""Chuyển MỘT đơn đang chờ chuyển khoản sang công nợ theo hồ sơ khách. Trả mã đơn, rỗng là không chuyển.

	Không ghi sổ đồng nào: chỉ đổi cách trả của phiếu đặt. Hoá đơn về sau vẫn do người bấm ở giao_hang,
	ghi nợ hạn 15 ngày như mọi đơn công nợ. Tiền vừa về được khớp TRƯỚC, đơn có tiền thì giữ Trả trước."""
	_khoa_don(so_name)
	so = frappe.db.get_value(SO, so_name, ["customer", "vgb_si_du_lieu"], as_dict=True, for_update=True)
	khach = so.customer
	cuoi_ky = frappe.db.get_value("Customer", khach, "vgb_si_cuoi_ky")
	if not int(cuoi_ky or 0):
		return ""
	khop_don(so_name)
	t = tom_tat(so_name, khoa=True)
	if not sang_cong_no_duoc(cuoi_ky, t) or _phieu_giao_cua(so_name, khoa=True):
		return ""
	du_lieu = dict(json.loads(so.vgb_si_du_lieu or "{}"), cong_no_tu=str(_hom_nay()))
	frappe.db.set_value(SO, so_name, {"vgb_si_tt": PT_CONG_NO, "vgb_si_du_lieu": json.dumps(du_lieu, ensure_ascii=False)})
	frappe.get_doc(SO, so_name).add_comment("Comment", "Khách trả công nợ: đơn chuyển từ Trả trước sang Công nợ, không chờ chuyển khoản.")
	_do_lai_giu_cho(*ngay_giu_si(t.get("ngay_lam"), t["ngay_hen"]))
	si_van_don.dong_bo_kem(so_name)
	return t["ma"]


def _don_sang_cong_no(khach):
	"""Khách vừa bật trả cuối kỳ: chuyển luôn các đơn đang mở. Đơn nào hỏng thì nhịp 5 phút làm lại."""
	ra = []
	for ten in frappe.get_all(SO, filters={"customer": khach, "vgb_si_ma": ["is", "set"], "vgb_si_tt": PT_TRA_TRUOC,
			"docstatus": 1, "status": ["not in", ["Closed", "Cancelled", "Completed"]]}, pluck="name", limit_page_length=0):
		try:
			ma = sang_cong_no(ten)
			frappe.db.commit()
		except Exception:
			frappe.db.rollback()
			frappe.log_error(frappe.get_traceback(), "banh_si: chuyển công nợ %s" % ten)
			continue
		if ma:
			ra.append(ma)
	return {"don_cong_no": ra, "nhac": "Đã chuyển %d đơn đang chờ sang công nợ: %s." % (len(ra), gon_ds(ra)) if ra else ""}


def chuan_nguoi_dat(ds):
	"""Danh sách người đặt Sales gửi: mỗi dòng có số di động hợp lệ, tên tối đa 80 chữ, không trùng số.
	Danh sách rỗng được (quán tạm không ai đăng nhập). Phép thuần, sai thì ValueError tiếng Việt."""
	if not isinstance(ds, list):
		raise ValueError("Kiểm tra lại danh sách người đặt.")
	if len(ds) > 20:
		raise ValueError("Một quán tối đa 20 người đặt.")
	ra, co = [], set()
	for i, r in enumerate(ds, 1):
		if not isinstance(r, dict):
			raise ValueError("Kiểm tra lại người thứ %d." % i)
		ten = " ".join(str(r.get("ten") or "").split())
		chuc_vu = " ".join(str(r.get("chuc_vu") or "").split())
		so = chuan_sdt(r.get("sdt"))
		if not so:
			raise ValueError("Số của %s chưa đúng số di động Việt Nam, ví dụ 0909123456." % (ten or "người thứ %d" % i))
		if len(ten) > 80 or len(chuc_vu) > 60:
			raise ValueError("Tên hoặc chức vụ người thứ %d dài quá." % i)
		if so in co:
			raise ValueError("Số %s ghi hai lần." % so)
		co.add(so)
		ra.append({"sdt": so, "ten": ten, "chuc_vu": chuc_vu})
	return ra


@frappe.whitelist(methods=["POST"])
def luu_nguoi_dat(khach, ds):
	"""v1101 (anh Việt 27/12/2026: một công ty nhiều người đặt): Sales lưu danh sách người đặt của quán.
	Số đầu là số chính (ô Số Zalo đặt sỉ, giữ cho mọi chỗ đang đọc ô đó). Số đã là số của khách sỉ khác bị chặn."""
	_kiem_quyen_sales()
	if not frappe.db.exists("Customer", khach):
		frappe.throw("Không tìm thấy khách %s." % khach)
	try:
		moi = chuan_nguoi_dat(json.loads(ds) if isinstance(ds, str) else ds)
	except (TypeError, ValueError) as e:
		frappe.throw(str(e))
	for n in moi:
		_chan_trung_sdt(n["sdt"], khach)
	_ghi_nguoi_dat(khach, moi)
	frappe.get_doc("Customer", khach).add_comment("Info", "Khách sỉ web: người đặt hàng %s." % (", ".join("%s%s %s" % (n["ten"] or "chưa ghi tên",
		" (%s)" % n["chuc_vu"] if n["chuc_vu"] else "", n["sdt"])
		for n in moi) or "trống"))
	frappe.db.commit()
	return {"ok": 1, "nguoi": moi}


def _ghi_nguoi_dat(khach, moi):
	"""Chỗ ghi duy nhất của danh sách người đặt (luu_nguoi_dat, luu_khach đổi số chính).
	Ghi thẳng bảng con và ô số chính (set_value), không lưu cả hồ sơ khách: khách cũ thiếu ô
	bắt buộc của ERPNext không làm hỏng việc thêm người đặt."""
	frappe.db.delete(DT_NGUOI, {"parenttype": "Customer", "parent": khach, "parentfield": O_NGUOI})
	for i, n in enumerate(moi, 1):
		frappe.get_doc(dict(n, doctype=DT_NGUOI, parent=khach, parenttype="Customer", parentfield=O_NGUOI, idx=i)).db_insert()
	frappe.db.set_value("Customer", khach, "vgb_si_sdt", moi[0]["sdt"] if moi else "")


O_GPKD, LOAI_GPKD = "vgb_si_gpkd", "giay-phep-kd"


def ten_gpkd(khach, ten_khach, cac_ten_cu, duoi):
	"""Tên hồ sơ của giấy phép kinh doanh: <mã khách>_giay-phep-kd_<tên quán>_<số thứ tự>.<đuôi>
	(cùng quy ước ten_ho_so; khách hàng nằm ngoài nhịp tự đặt tên nên đặt ở đây)."""
	from vagabond import ten_ho_so

	return ten_ho_so.ten_tep_chuan(khach, LOAI_GPKD, ten_khach, ten_ho_so.stt_ke(cac_ten_cu, khach, LOAI_GPKD), duoi)


@frappe.whitelist(methods=["POST"])
def luu_gpkd(khach, ds_url):
	"""v1101 (anh Việt 27/12/2026, hỏi có cần hồ sơ như GPKD): Sales tải ảnh hoặc PDF giấy phép
	kinh doanh của quán ở màn Giá khách sỉ. Không bắt buộc; quán trả cuối kỳ thì màn nhắc.
	Tệp buộc vào khách, tự đặt tên theo quy ước, ô Giấy phép kinh doanh giữ tệp mới nhất."""
	_kiem_quyen_sales()
	from vagabond import ten_ho_so, tep_dinh_kem

	kh = frappe.db.get_value("Customer", khach, ["name", "customer_name"], as_dict=True)
	if not kh:
		frappe.throw("Không tìm thấy khách %s." % khach)
	ds = tep_dinh_kem.doc_ds(ds_url)
	if not ds:
		frappe.throw("Chọn ảnh hoặc tệp PDF giấy phép kinh doanh rồi bấm Lưu.")
	xong = tep_dinh_kem.gan_vao("Customer", kh.name, O_GPKD, ds, LOAI_GPKD)
	if not xong:
		frappe.throw("Tệp chưa gửi xong. Chọn lại tệp rồi bấm Lưu.")
	if ten_ho_so.cot():
		tep = frappe.get_all("File", filters={"attached_to_doctype": "Customer", "attached_to_name": kh.name,
			"attached_to_field": O_GPKD}, fields=["name", "file_url", "file_name", ten_ho_so.O_TEN], limit_page_length=0)
		cu = [r.get(ten_ho_so.O_TEN) for r in tep if r.get(ten_ho_so.O_TEN)]
		for r in tep:
			if r.file_url in xong and not r.get(ten_ho_so.O_TEN):
				moi = ten_gpkd(kh.name, kh.customer_name, cu, ten_ho_so.duoi_cua(r.file_name) or ten_ho_so.duoi_cua(r.file_url))
				frappe.db.set_value("File", r.name, {ten_ho_so.O_TEN: moi, ten_ho_so.O_LOAI: LOAI_GPKD}, update_modified=False)
				cu.append(moi)
	frappe.db.set_value("Customer", kh.name, O_GPKD, xong[-1])
	frappe.get_doc("Customer", kh.name).add_comment("Info", "Khách sỉ web: đã tải giấy phép kinh doanh.")
	frappe.db.commit()
	return {"ok": 1, "url": xong[-1]}


def _anh_xa_si():
	"""{mã sỉ BAWS: mã gốc} từ Anh Xa Ma Si, CẢ dòng chưa bật (chỉ để gợi ý giá)."""
	if not frappe.db.table_exists("Anh Xa Ma Si"):
		return {}
	return {r.ma_si: r.ma_goc for r in frappe.get_all("Anh Xa Ma Si", filters={"ma_goc": ["is", "set"]},
		fields=["ma_si", "ma_goc"], limit_page_length=0)}


def _lich_su_gia(khach, so_ngay=180):
	return frappe.db.sql(
		"""select i.item_code, i.rate, s.posting_date as ngay, s.name as hoa_don
		from `tabSales Invoice Item` i join `tabSales Invoice` s on s.name = i.parent
		where s.docstatus = 1 and s.is_return = 0 and (s.customer = %s or s.vgb_khach_no = %s)
		and s.posting_date >= %s and i.rate > 0 and i.item_code != %s""",
		(khach, khach, frappe.utils.add_days(_hom_nay(), -so_ngay), MA_PHI_GIAO), as_dict=True)


@frappe.whitelist()
def bang_gia(khach):
	"""Màn Giá riêng của một khách: giá đang áp và gợi ý giá đã trả gần nhất
	(hoá đơn 180 ngày, mã sỉ BAWS gộp về mã gốc qua Anh Xa Ma Si)."""
	_kiem_quyen_sales()
	kh = frappe.db.get_value("Customer", khach, ["name", "customer_name", "vgb_si_web", "vgb_si_cuoi_ky", "vgb_si_gpkd",
		"vgb_si_sdt", "tax_id", "image"], as_dict=True)
	if not kh:
		frappe.throw("Không tìm thấy khách %s." % khach)
	kh["logo"] = logo_khach(kh.pop("image", None))
	gia = gia_cua_khach(khach)
	from vagabond import gia_si

	# Gợi ý bỏ qua món đã có giá hợp đồng và món đang ngừng bán; món chỉ có giá bảng vẫn gợi ý được.
	ngung = _ds_ngung(khach)
	goi_y = goi_y_gia(_lich_su_gia(khach), _anh_xa_si(),
		{m for m, v in gia.items() if v["nguon"] == gia_si.NGUON_HD} | {r["ma"] for r in ngung})
	ten = {r.name: r for r in frappe.get_all("Item", filters={"name": ["in", [g["ma"] for g in goi_y] or ["__"]],
		"disabled": 0, "is_sales_item": 1, "has_variants": 0}, fields=["name", "item_name", "image", "stock_uom"],
		limit_page_length=0)}
	goi_y = [dict(g, ten=ten[g["ma"]].item_name, anh=ten[g["ma"]].image or "", dvt=ten[g["ma"]].stock_uom or "")
		for g in goi_y if g["ma"] in ten][:60]
	bac = gia_si.bac_cua_khach(khach)
	kh["nguoi"] = nguoi_dat_cua(khach, kh.get("vgb_si_sdt") or "")
	# v1287: hoá đơn sỉ của quán đứng tên ai, và các công ty của khách để chọn (cùng sổ với Madeleine).
	from vagabond import cong_ty_khach
	kh["xhd"] = _dung_ten(khach)
	kh["cong_ty"] = cong_ty_khach.cua(khach)
	moi = gia_si.bang_quan_moi()
	return {"khach": kh, "gia": [dict(v, ma=k) for k, v in sorted(gia.items(), key=lambda x: x[1]["ten"])],
		"goi_y": goi_y, "bac": bac or "", "bang_moi": moi or "", "ds_bang": gia_si.ds_bang_chon(),
		"hd": gia_si.hd_cua_khach(khach), "san": gia_si.bang_muc_san() or "", "san_mon": gia_si.san_tung_mon(),
		"ngung": ngung}


def _ds_ngung(khach):
	"""Món đang ngừng bán của một khách cho màn Giá khách sỉ: tên, ảnh, lúc, lý do."""
	ds = frappe.get_all(DT_NGUNG, filters={"khach": khach, "dang_ngung": 1},
		fields=["mon", "ten_mon", "ly_do", "nguon", "luc_ngung"], order_by="luc_ngung desc", limit_page_length=0)
	anh = {i.name: i.image or "" for i in frappe.get_all("Item", filters={"name": ["in", [r.mon for r in ds] or ["__"]]},
		fields=["name", "image"], limit_page_length=0)}
	return [{"ma": r.mon, "ten": r.ten_mon or r.mon, "anh": anh.get(r.mon, ""), "ly_do": r.ly_do or "",
		"nguon": r.nguon or "", "luc": str(r.luc_ngung or "")} for r in ds]


@frappe.whitelist()
def tim_mon(tu_khoa=""):
	"""Tìm món bán (không mẫu biến thể) để thêm giá riêng."""
	_kiem_quyen_sales()
	tu = str(tu_khoa or "").strip()
	loc = {"disabled": 0, "is_sales_item": 1, "has_variants": 0}
	if tu:
		from vagabond import tim_kiem

		loc = tim_kiem.them_loc(loc, "Item", tu, ["name", "item_name"])
	return frappe.get_all("Item", filters=loc, fields=["name", "item_name", "image", "stock_uom", "item_group"],
		order_by="modified desc", limit_page_length=40)


@frappe.whitelist(methods=["POST"])
def luu_gia(khach, ma, gia, so_hd="", tu_ngay=None, den_ngay=None):
	"""Khai hoặc đổi giá riêng (ĐÃ GỒM VAT) của một món cho một khách.

	v890: giá riêng là GIÁ HỢP ĐỒNG, đi qua gia_si.gui_gia_hd: không thấp hơn
	mức sàn thì ghi ngay (như cũ), thấp hơn thì chờ Kế toán duyệt. Không còn
	đường ghi thẳng Item Price ở đây (tránh vòng qua bước duyệt)."""
	_kiem_quyen_sales()
	from vagabond import gia_si

	kq = gia_si.gui_gia_hd(khach, ma, gia, so_hd=so_hd, tu_ngay=tu_ngay, den_ngay=den_ngay)
	return dict(kq, gia=gia_cua_khach(khach).get(ma))


@frappe.whitelist(methods=["POST"])
def ngung_ban(khach, ma, ly_do=""):
	"""v899: Ngừng bán một món cho một quán. Món biến khỏi trang Bánh sỉ của quán
	(gia_cua_khach), kể cả khi bảng giá chung có giá; giá hợp đồng giữ nguyên để
	Bán lại thì áp lại. Bấm hai lần không tạo hai dòng."""
	_kiem_quyen_sales()
	if not frappe.db.exists("Customer", khach):
		frappe.throw("Không tìm thấy khách %s." % khach)
	if not frappe.db.exists("Item", ma):
		frappe.throw("Không tìm thấy món %s." % ma)
	# Khoá hàng khách trước khi đọc: hai lần bấm cùng lúc thì lần sau thấy dòng của lần trước.
	frappe.db.sql("select name from `tabCustomer` where name=%s for update", (khach,))
	if frappe.db.exists(DT_NGUNG, {"khach": khach, "mon": ma, "dang_ngung": 1}):
		return {"ok": 1, "da_co": 1}
	frappe.get_doc({"doctype": DT_NGUNG, "khach": khach, "mon": ma, "dang_ngung": 1,
		"ly_do": re.sub(r"\s+", " ", str(ly_do or "")).strip()[:300], "nguon": "Sales bấm Ngừng bán",
		"nguoi_ngung": frappe.session.user, "luc_ngung": frappe.utils.now_datetime()}).insert(ignore_permissions=True)
	frappe.db.commit()
	return {"ok": 1}


@frappe.whitelist(methods=["POST"])
def ban_lai(khach, ma):
	"""v899: bán lại món đã ngừng bán cho quán; giữ dòng cũ làm lịch sử."""
	_kiem_quyen_sales()
	frappe.db.sql("select name from `tabCustomer` where name=%s for update", (khach,))
	ds = frappe.get_all(DT_NGUNG, filters={"khach": khach, "mon": ma, "dang_ngung": 1}, pluck="name")
	for n in ds:
		frappe.db.set_value(DT_NGUNG, n, {"dang_ngung": 0, "nguoi_ban_lai": frappe.session.user,
			"luc_ban_lai": frappe.utils.now_datetime()})
	frappe.db.commit()
	return {"ok": 1, "so": len(ds)}


@frappe.whitelist(methods=["POST"])
def bo_gia(khach, ma):
	"""Bỏ giá hợp đồng một món của khách: khoá hạn dòng giá tới hôm qua, không
	xoá; quán trả giá bảng của quán. Muốn thôi bán hẳn thì dùng ngung_ban (v899)."""
	_kiem_quyen_sales()
	hn = _hom_nay()
	dang = chon_gia([r for r in _dong_gia(khach) if r.item_code == ma], hn).get(ma)
	if not dang:
		frappe.throw("Món %s chưa có giá riêng cho khách này." % ma)
	hom_qua = str(ngay_iso(hn) - timedelta(days=1))
	ip = frappe.get_doc("Item Price", dang.name)
	if str(ip.valid_from or "") > hom_qua:
		# Dòng khai hôm nay rồi bỏ hôm nay: lùi ngày bắt đầu để hạn hợp lệ.
		ip.valid_from = hom_qua
	ip.valid_upto = hom_qua
	ip.flags.ignore_permissions = True
	ip.save(ignore_permissions=True)
	frappe.db.commit()
	return {"ok": 1}


# --------------------------------------------------- đơn sỉ: khớp tiền, giao

def _bao_tt_dau(so_name, ma):
	don = json.loads(frappe.db.get_value(SO, so_name, "vgb_si_du_lieu") or "{}")
	# v770: lịch đã chốt thì tin ghi Ngày giao, chưa chốt ghi ngày khách muốn.
	r = frappe.db.get_value(SO, so_name, ["vgb_si_ngay_muon", "vgb_si_ngay_xn", "vgb_si_ngay_dong_y", "delivery_date"],
		as_dict=True)
	if isinstance(r, dict) and xet_lich(r.get("vgb_si_ngay_muon"), r.get("vgb_si_ngay_xn"), r.get("vgb_si_ngay_dong_y"))[0] == "da_chot":
		don["ngay_giao"] = str(ngay_dang_hen(r.get("vgb_si_ngay_muon"), r.get("vgb_si_ngay_xn"), r.get("delivery_date")) or "")
	_bao_da_tt(don, so_name)


def khop_don(so_name):
	"""Tìm tiền về cho MỘT đơn sỉ trả trước (bộ máy chung ung_truoc_don.khop).
	Lần đầu phải chuyển đủ cả đơn. Trả số phiếu thu nháp đã lập."""
	from vagabond import ung_truoc_don as utd

	if frappe.db.get_value(SO, so_name, "vgb_si_tt") != PT_TRA_TRUOC:
		return 0
	return utd.khop(so_name, "vgb_si_ma", RE_MA, lambda so, tong: tong, _quay, _cong_ty,
		lambda ma, g: "Tiền chuyển khoản đơn sỉ web %s, dòng sao kê %s." % (ma, g.get("name")),
		_bao_tt_dau, "số tiền đơn", TIEN_TO_MA, "banh_si")


def quet():
	"""Nhịp 5 phút: khớp tiền về cho mọi đơn sỉ trả trước còn phải thu; khách đã bật trả cuối kỳ
	(kể cả bật trên Desk) thì đơn chưa có tiền chuyển sang công nợ."""
	cuoi_ky = set(frappe.get_all("Customer", filters={"vgb_si_cuoi_ky": 1}, pluck="name", limit_page_length=0))
	ds = frappe.get_all(SO, filters={"vgb_si_ma": ["is", "set"], "vgb_si_tt": PT_TRA_TRUOC, "docstatus": 1,
		"status": ["not in", ["Closed", "Cancelled", "Completed"]], "per_billed": ["<", 100]},
		fields=["name", "customer"], limit_page_length=0)  # Codex #531 v8: mọi đơn còn chờ tiền, không cắt
	for r in ds:
		ten = r["name"]
		try:
			(sang_cong_no if r["customer"] in cuoi_ky else khop_don)(ten)
			frappe.db.commit()
		except Exception as e:
			frappe.db.rollback()
			from vagabond.loi_csdl import chet_giao_dich

			if chet_giao_dich(e):
				continue
			frappe.log_error(frappe.get_traceback(), "banh_si: quét %s" % ten)
	si_van_don.quet()


def _hoa_don_cua(ma, khoa=False):
	return frappe.db.get_value(SI, {"custom_pancake_id": "%s-%s" % (TIEN_TO_MA, ma), "docstatus": ["<", 2]},
		["name", "docstatus", "due_date", "outstanding_amount"], as_dict=True, for_update=khoa)


def _phieu_giao_cua(so_name, khoa=False):
	"""Phiếu giao đã ghi sổ của phiếu đặt. khoa=True: đọc hiện tại sau khoá
	(against_sales_order có chỉ mục trong ERPNext nên chỉ khoá đúng các dòng đó)."""
	if khoa:
		ds = frappe.db.sql("""select p.name from `tabDelivery Note` p join `tabDelivery Note Item` i
			on i.parent = p.name where i.against_sales_order = %s and p.docstatus = 1 for update""", (so_name,))
		return tuple({r[0]: r for r in ds}.values())
	return frappe.db.sql("""select distinct p.name from `tabDelivery Note` p join `tabDelivery Note Item` i
		on i.parent = p.name where i.against_sales_order = %s and p.docstatus = 1""", (so_name,))


def tom_tat(so_name, khoa=False):
	"""Một đơn sỉ cho trang khách và màn app. Mọi con số tính ở đây.

	khoa=True: mọi phép đọc (phiếu đặt, phiếu thu, hoá đơn, dòng hàng) là đọc
	hiện tại, dùng khi dựng phản hồi cho lần gửi lại sau khoá (Codex #531 vòng 3)."""
	from vagabond.ung_truoc_don import con_phai_thu, ds_phieu

	so = frappe.db.get_value(SO, so_name, ["name", "docstatus", "customer", "customer_name", "delivery_date",
		"transaction_date", "grand_total", "rounded_total", "net_total", "total_taxes_and_charges", "vgb_si_ma",
		"vgb_si_tt", "vgb_si_du_lieu", "creation", "vgb_si_ngay_muon", "vgb_si_ngay_xn", "vgb_si_ngay_dong_y",
		"vgb_si_ngay_lam"], as_dict=True, for_update=khoa)
	tong = flt(so.rounded_total) or flt(so.grand_total)
	tra_truoc = so.vgb_si_tt == PT_TRA_TRUOC
	cac_phieu = ds_phieu(so_name, khoa) if tra_truoc else []
	hd = _hoa_don_cua(so.vgb_si_ma, khoa)
	ma, nhan = xet_trang_thai(tra_truoc, tong, cac_phieu, bool(hd and int(hd.docstatus) == 1), int(so.docstatus) == 2)
	don = json.loads(so.vgb_si_du_lieu or "{}")
	dong, phi = si_phi_giao.tach_dong(_hang_don(so_name, khoa))
	lich, lich_nhan = xet_lich(so.vgb_si_ngay_muon, so.vgb_si_ngay_xn, so.vgb_si_ngay_dong_y)
	hen = ngay_dang_hen(so.vgb_si_ngay_muon, so.vgb_si_ngay_xn, so.delivery_date)
	return {
		# v770: lịch giao tách khỏi trạng thái tiền.
		"lich": lich, "lich_nhan": lich_nhan, "lich_khach": LICH_KHACH[lich],
		"ngay_muon": str(so.vgb_si_ngay_muon or ""), "ngay_xn": str(so.vgb_si_ngay_xn or ""),
		"ngay_hen": str(hen or ""), "tinh_bep": 1 if tinh_vao_bep(lich, ma) else 0,
		# v786: ngày Bếp làm (đã xếp hay mặc định ngày giao trừ 1).
		"ngay_lam": str(ngay_lam_tinh(so.vgb_si_ngay_lam, hen) or ""), "lam_da_xep": 1 if ngay_iso(so.vgb_si_ngay_lam) else 0,
		# #704 ca trả tiền trễ: ngày đơn bắt đầu vào số Bếp phải làm.
		"vao_bep": str(ngay_vao_bep(tra_truoc, so.creation, ngay_du_tien(tong, [{"so_tien": p["so_tien"],
			"docstatus": p["docstatus"], "ngay": str(p.get("posting_date") or "")} for p in cac_phieu]), don.get("cong_no_tu")) or ""),
		"name": so.name, "ma": so.vgb_si_ma, "trang_thai": ma, "nhan": nhan, "khach": so.customer_name or so.customer,
		"ma_khach": so.customer, "ngay": str(so.delivery_date or ""), "dat_luc": str(so.creation or "")[:16],
		"tra_truoc": 1 if tra_truoc else 0, "cach_tra": so.vgb_si_tt or "",
		"tong": tron(tong), "tien_hang": tron(tong - phi), "phi_giao": tron(phi), "phi_tt": si_phi_giao.trang_thai_phi(don.get("phi_giao"), phi),
		"chua_vat": tron(so.net_total), "vat": tron(so.total_taxes_and_charges),
		"con_lai": con_phai_thu(tong, cac_phieu) if tra_truoc else 0.0,
		"so_cai": int(sum(d["sl"] for d in dong)), "dong": dong,
		"ghi_chu": don.get("ghi_chu", ""), "nguoi_dat": don.get("nguoi_dat") or {}, "hoa_don": hd.name if hd and int(hd.docstatus) == 1 else "",
		"han_no": str(hd.due_date or "") if hd and not tra_truoc else "",
		"phieu": [{"name": p["name"], "so_tien": tron(p["so_tien"]), "docstatus": int(p["docstatus"]),
			"ngay": str(p.get("posting_date") or ""), "gd": p.get("vgb_gd_tkr") or ""} for p in cac_phieu],
	}


def _an_tien(t):
	"""Bếp xem đơn: bỏ mọi số tiền."""
	for k in ("tong", "tien_hang", "phi_giao", "phi_tt", "chua_vat", "vat", "con_lai"):
		t[k] = None
	t["phieu"] = []
	t["dong"] = [dict(d, gia=None, tien=None) for d in t["dong"]]
	return t


def _logo_cac_khach(ds_khach):
	"""{mã khách: logo} đọc MỘT lượt cho cả danh sách, không đọc từng khách."""
	ten = sorted({str(x) for x in ds_khach or [] if x})
	if not ten:
		return {}
	return {r.name: logo_khach(r.image) for r in frappe.get_all("Customer", filters={"name": ["in", ten]},
		fields=["name", "image"], limit_page_length=0)}


@frappe.whitelist()
def ds_don(trang_thai_loc="", tim=""):
	"""Đơn sỉ web theo ngày giao (30 ngày qua tới mọi ngày tới)."""
	_kiem_quyen_xem()
	tu = str(frappe.utils.add_days(_hom_nay(), -30))
	from vagabond.ung_truoc_don import ten_don_man

	ten = ten_don_man("vgb_si_ma", TIEN_TO_MA, tu)
	co_tien = _co_tien()
	rows = [tom_tat(t) if co_tien else _an_tien(tom_tat(t)) for t in ten]
	logo = _logo_cac_khach([r.get("ma_khach") for r in rows])
	for r in rows:
		r["logo"] = logo.get(r.get("ma_khach"), "")
	dem = {k: 0 for k, _ in TRANG_THAI}
	for r in rows:
		dem[r["trang_thai"]] = dem.get(r["trang_thai"], 0) + 1
	from vagabond import xuat_kho

	return {"rows": rows, "dem": dem, "hom_nay": _hom_nay(), "trang_thai": [{"k": k, "ten": t} for k, t in TRANG_THAI],
		"co_tien": 1 if co_tien else 0, "giao_duoc": 1 if co_tien else 0,
		"kho": [{"ma": k.name, "ten": k.warehouse_name or k.name} for k in xuat_kho._kho_that(_cong_ty())] if co_tien else [],
		"la_ke_toan": 1 if _la_ke_toan() else 0}


def _la_ke_toan():
	from vagabond.thu_tien import la_ke_toan

	return la_ke_toan()


@frappe.whitelist()
def xem_don(name):
	_kiem_quyen_xem()
	t = tom_tat(name)
	t["logo"] = _logo_cac_khach([t.get("ma_khach")]).get(t.get("ma_khach"), "")
	if _co_tien():
		t["giao"], t["van_don"] = si_van_don.giao_cua_don(t["ma_khach"], si_van_don._du_lieu(name)), si_van_don.cua_don(name)
	if not _co_tien():
		return _an_tien(t)
	if t["tra_truoc"] and t["con_lai"] > 0 and t["trang_thai"] == "cho_tt":
		t["qr"] = _qr(t["ma"], t["con_lai"])
	from vagabond import xuat_kho

	t["kho"] = [{"ma": k.name, "ten": k.warehouse_name or k.name} for k in xuat_kho._kho_that(_cong_ty())]
	if not t.get("hoa_don"):
		# Sheet Giao hàng: món nào trừ ở kho nào, hoá đơn đứng tên ai, để thấy trước khi bấm.
		t["kho_mon"] = _dem_kho_mon(name, t["kho"])
		t["xhd"] = _dung_ten(t["ma_khach"])
	t["la_ke_toan"] = 1 if _la_ke_toan() else 0
	t["cho_hang"] = _con_cho_hang(t["hoa_don"]) if t.get("hoa_don") else []
	t["loi_giao"] = (loi_giao_lich(t.get("lich")) or loi_giao(t["tra_truoc"], t["con_lai"], t["phieu"])) \
		if t["trang_thai"] in ("cho_tt", "cho_giao") else ""
	t["xep_duoc"] = 1 if (t["trang_thai"] in ("cho_tt", "cho_giao") and set(QUYEN_SALES_SI) & _vai()) else 0
	return t


def _dem_kho_mon(name, ds_kho):
	"""[{ten, so}] số món lấy ở từng kho khi để mỗi món theo kho của nó; rỗng là phải chọn kho."""
	ten = {k["ma"]: k["ten"] for k in ds_kho}
	_chinh, mon = xep_kho(_kho_mon(name, _cong_ty(), set(ten)))
	dem = {}
	for k in mon.values():
		dem[k] = dem.get(k, 0) + 1
	return [{"ten": ten[k], "so": so} for k, so in sorted(dem.items(), key=lambda x: (-x[1], x[0])) if k]


def _khoa_don(name):
	r = frappe.db.sql("select name from `tabSales Order` where name=%s and ifnull(vgb_si_ma,'')!='' for update", (name,))
	if not r:
		frappe.throw("Không có đơn sỉ web %s." % name)


@frappe.whitelist(methods=["POST"])
def kiem_tien_ve(name):
	_kiem_quyen_giao()
	_khoa_don(name)
	lap = khop_don(name)
	si_van_don.dong_bo_kem(name)
	frappe.db.commit()
	return {"ok": 1, "lap": lap, "don": tom_tat(name)}


@frappe.whitelist(methods=["POST"])
def ghi_so_phieu(name, phieu, anh=None):
	"""Kế toán đính giấy báo Có rồi ghi sổ phiếu thu chuyển khoản nháp của đơn."""
	_kiem_quyen_giao()
	if not _la_ke_toan():
		frappe.throw("Chỉ kế toán ghi sổ phiếu thu chuyển khoản, sau khi đính giấy báo Có.")
	_khoa_don(name)
	from vagabond.ung_truoc_don import ghi_so_nhap

	ghi_so_nhap(name, phieu, anh)
	frappe.db.commit()
	return {"ok": 1, "don": tom_tat(name)}


def _nguoi_mua(khach):
	"""Bốn ô người mua của hoá đơn. v1287: công ty khai ở sổ Công ty xuất hoá đơn của khách (cong_ty_khach) thắng, để
	tên quán giữ tên quen; chưa khai thì theo MST trên hồ sơ khách; không có MST thì "Bán cho người tiêu dùng"."""
	from vagabond import cong_ty_khach, hoa_don_vat
	from vagabond.ban_hang import XHD_MAC_DINH

	c = frappe.db.get_value("Customer", khach, ["customer_name", "tax_id", "customer_primary_address",
		"customer_primary_contact"], as_dict=True) or {}
	mst = str(c.get("tax_id") or "").strip()
	cty = cong_ty_khach.xuat_cho(cong_ty_khach.cua_so(khach), bool(mst))
	if cty:
		return {"vgb_xhd_ten": cty.get("ten_cty"), "vgb_xhd_mst": hoa_don_vat.chuan_mst(cty.get("mst")) or "",
			"vgb_xhd_dia_chi": cty.get("dia_chi") or "", "vgb_xhd_email": cty.get("email") or ""}
	if not mst:
		return {"vgb_xhd_ten": XHD_MAC_DINH, "vgb_xhd_mst": "", "vgb_xhd_dia_chi": "", "vgb_xhd_email": ""}
	dia_chi, email = "", ""
	if c.get("customer_primary_address"):
		a = frappe.db.get_value("Address", c["customer_primary_address"], ["address_line1", "address_line2", "city",
			"state"], as_dict=True) or {}
		dia_chi = ", ".join(x for x in [a.get("address_line1"), a.get("address_line2"), a.get("city"), a.get("state")] if x)
	if c.get("customer_primary_contact"):
		email = frappe.db.get_value("Contact", c["customer_primary_contact"], "email_id") or ""
	return {"vgb_xhd_ten": c.get("customer_name") or khach, "vgb_xhd_mst": mst, "vgb_xhd_dia_chi": dia_chi,
		"vgb_xhd_email": email}


def _dung_ten(khach):
	"""Người mua sẽ in trên hoá đơn sỉ của quán, cho màn hình. le: quán chưa khai, hoá đơn ra "Bán cho người tiêu dùng"."""
	from vagabond.ban_hang import XHD_MAC_DINH

	m = _nguoi_mua(khach)
	return {"ten_cty": m["vgb_xhd_ten"], "mst": m["vgb_xhd_mst"], "dia_chi": m["vgb_xhd_dia_chi"], "email": m["vgb_xhd_email"],
		"le": 1 if m["vgb_xhd_ten"] == XHD_MAC_DINH else 0}


def xep_kho(dong, chon=""):
	"""(kho chính, {mã: kho}) của một đơn sỉ. THUẦN.

	dong: [(mã, kho của món hoặc rỗng)] đúng thứ tự phiếu đặt. chon: người bán chọn hẳn một kho thì mọi món lấy ở đó.
	Không chọn: món nào trừ kho món đó (v1287). Món chưa có kho đi theo kho nhiều món nhất."""
	if chon:
		return chon, {ma: chon for ma, _k in dong}
	co = [k for _ma, k in dong if k]
	chinh = max(co, key=lambda k: (co.count(k), -co.index(k))) if co else ""
	ra = {}
	for ma, k in dong:
		ra[ma] = ra.get(ma) or k
	return chinh, {ma: k or chinh for ma, k in ra.items()}


def _kho_mon(name, cty, that):
	"""[(mã, kho)] món theo dõi tồn của phiếu đặt: kho trên phiếu, không dùng được nữa thì kho đang khai của món."""
	ra = []
	for d in frappe.get_all("Sales Order Item", filters={"parent": name}, fields=["item_code", "warehouse"], order_by="idx asc",
			limit_page_length=0):
		if frappe.get_cached_value("Item", d.item_code, "is_stock_item"):
			k = d.warehouse if d.warehouse in that else _kho_mac_dinh(d.item_code, cty)
			ra.append((d.item_code, k if k in that else ""))
	return ra


def _gan_kho(dong, kho, kho_mon):
	for it in dong:
		it.warehouse = kho_mon.get(it.get("item_code")) or kho


def _theo_kho(ton, kho, kho_mon):
	"""{kho: [{ma, sl}]} để đếm tồn từng kho."""
	ra = {}
	for d in ton:
		ra.setdefault(kho_mon.get(d["ma"]) or kho, []).append(d)
	return ra


def _lap_phieu_giao(name, kho, hn, nguoi_nhan, t, goc, kho_mon=None):
	"""Phiếu giao hàng từ phiếu đặt, trừ kho và ghi giá vốn ngay."""
	from erpnext.selling.doctype.sales_order.sales_order import make_delivery_note
	from vagabond import xuat_ban
	from vagabond.thu_tien import _giu_chu

	dn = make_delivery_note(name)
	dn.posting_date = hn
	_gan_kho(dn.items, kho, kho_mon or {})
	dn.set_warehouse = kho if len({it.warehouse for it in dn.items}) == 1 else None
	dn.vgb_nguoi_nhan = nguoi_nhan
	dn.set(xuat_ban.O_DIEN_GIAI, xuat_ban.dien_giai(t["khach"], nguoi_nhan, "Đơn sỉ web %s" % t["ma"]))
	dn.flags.ignore_permissions = True
	dn.insert(ignore_permissions=True)
	dn.submit()
	_giu_chu(dn, goc)
	return dn


def gon_ds(ds, n=2):
	"""Câu nhắc không nối cả danh sách dài: vài mục đầu rồi "và N nữa". THUẦN."""
	ds = list(ds or [])
	return ", ".join(ds[:n]) + (" và %d nữa" % (len(ds) - n) if len(ds) > n else "")


def _con_cho_hang(ten_si):
	"""Món của hoá đơn kho chưa có để trừ: ["Bánh A 2 cái"]. Rỗng là đã trừ đủ."""
	from vagabond import tru_kho_bu as tb

	si = frappe.get_doc(SI, ten_si)
	kho = tb._kho_diem_ban(si)
	if not int(si.get("vgb_chua_tru_kho") or 0) or not kho:
		return []
	return ["%s %s %s" % (frappe.get_cached_value("Item", ma, "item_name") or ma, ("%g" % sl).replace(".", ","),
		(frappe.get_cached_value("Item", ma, "stock_uom") or "").lower())
		for (ma, _k), sl in sorted(tb.con_thieu(tb.can_cua(si, kho), tb.da_tru_cua(ten_si)).items())]


@frappe.whitelist(methods=["POST"])
def giao_hang(name, kho="", nguoi_nhan=""):
	"""Giao đơn sỉ và xuất hoá đơn. Kho đủ hàng: phiếu giao hàng lập TỪ phiếu đặt
	(trừ kho, giá vốn), hoá đơn lập TỪ phiếu giao (không trừ kho lần hai).

	v1255 (anh Việt chọn 30/12/2026 "Cho, làm như bán lẻ"): kho thiếu hàng hay lô không đủ thì
	KHÔNG chặn. Hoá đơn lập thẳng từ phiếu đặt, ghi kho người bán chọn, đi đúng đường của hoá đơn
	bán lẻ (hach_toan_kho, tru_kho_bu): trừ phần đang có, phần thiếu trừ bù khi hàng về, Nợ 632.
	v1287: kho để trống thì mỗi món trừ ở kho của nó; chọn một kho thì mọi món lấy ở kho đó.
	Công nợ: hạn +15 ngày. Trả trước: cấn ĐÚNG các phiếu thu đã ghi sổ của đơn."""
	_kiem_quyen_giao()
	from vagabond import hach_toan_kho, xuat_kho
	from vagabond.thu_tien import _giu_chu, nang_quyen_lap_phieu
	from vagabond.ung_truoc_don import cap_ung_truoc

	# Codex #531 vòng 6: sau khoá, quyết định bằng đọc hiện tại.
	_khoa_don(name)
	t = tom_tat(name, khoa=True)
	if t["trang_thai"] == "da_giao":
		frappe.throw("Đơn %s đã giao, hoá đơn %s." % (t["ma"], t["hoa_don"]))
	if t["trang_thai"] == "da_huy":
		frappe.throw("Đơn %s đã huỷ." % t["ma"])
	loi = loi_giao_lich(t.get("lich")) or loi_giao(t["tra_truoc"], t["con_lai"], t["phieu"])
	if loi:
		frappe.throw(loi)
	if _phieu_giao_cua(name, khoa=True):
		frappe.throw("Đơn %s đã có phiếu giao hàng nhưng chưa có hoá đơn. Nhờ kế toán lập hoá đơn từ phiếu giao đó."
			% t["ma"])
	cty = _cong_ty()
	that = {k.name for k in xuat_kho._kho_that(cty)}
	if kho and kho not in that:
		frappe.throw("Chọn kho xuất hàng.")
	kho, kho_mon = xep_kho([] if kho else _kho_mon(name, cty, that), kho)
	hn = _hom_nay()
	ton = [{"ma": d["ma"], "sl": d["sl"]} for d in t["dong"] if frappe.db.get_value("Item", d["ma"], "is_stock_item")]
	# Chưa bật bán trừ kho thì hoá đơn thiếu hàng không để lại dấu giá vốn: giữ chặn như cũ.
	bu_duoc = hach_toan_kho.ban_tru_kho_dang_bat(cty, hn)
	if not kho:
		frappe.throw("Các món của đơn chưa khai kho. Chọn kho xuất hàng.")
	theo_kho = _theo_kho(ton, kho, kho_mon)
	if not bu_duoc:
		for k, ds in theo_kho.items():
			xuat_kho._chan_qua_ton(k, ds)
	thang = bool(bu_duoc and any(xuat_kho.thieu_ton(k, ds) for k, ds in theo_kho.items()))
	so = frappe.get_doc(SO, name)
	nguoi_nhan = re.sub(r"\s+", " ", str(nguoi_nhan or "")).strip()[:140]
	moc = "bsi_giao_" + frappe.generate_hash(length=8)
	frappe.db.savepoint(moc)
	try:
		with nang_quyen_lap_phieu() as goc:
			dn = None
			if not thang:
				try:
					dn = _lap_phieu_giao(name, kho, hn, nguoi_nhan, t, goc, kho_mon)
				except frappe.ValidationError as e:
					# Lô hết hạn, lô không đủ, thành phần bộ thiếu: phép đếm tồn ở trên không thấy.
					if not bu_duoc or hach_toan_kho.loi_khong_lui(e):
						raise
					frappe.db.rollback(save_point=moc)
					frappe.clear_last_message()
			if dn:
				from erpnext.stock.doctype.delivery_note.delivery_note import make_sales_invoice

				si = make_sales_invoice(dn.name)
			else:
				from erpnext.selling.doctype.sales_order.sales_order import make_sales_invoice

				# Hàng đi theo hoá đơn, không có phiếu giao: phiếu đặt xong khi hoá đơn xong, thôi giữ tồn.
				frappe.db.set_value(SO, name, "skip_delivery_note", 1)
				si = make_sales_invoice(name, ignore_permissions=True)
				si.set(hach_toan_kho.O_KHO_XUAT, kho)
				_gan_kho(si.items, kho, kho_mon)
			si.posting_date = hn
			si.set_posting_time = 1
			si.update_stock = 0
			# Ô quầy để TRỐNG như mọi đơn online (diem_ban.ma_theo_quay đọc trống là Sales Online). Ghi mã "SALES" thì
			# bộ lọc hoá đơn điện tử (dấu @ là quầy trống) bỏ sót cả lúc xuất 23:00 lẫn lúc cảnh báo 23:55.
			si.vgb_quay = ""
			si.custom_nguon = NGUON
			si.vgb_ma_tham_chieu = t["ma"]
			si.custom_pancake_id = "%s-%s" % (TIEN_TO_MA, t["ma"])
			si.custom_pancake_display_id = t["ma"]
			for k, v in _nguoi_mua(so.customer).items():
				si.set(k, v)
			si.remarks = ("Đơn sỉ web %s, phiếu đặt %s, %s." % (t["ma"], so.name, "phiếu giao " + dn.name if dn
				else "xuất từ %s, kho thiếu hàng thì trừ bù sau%s" % (", ".join(sorted(theo_kho)) or kho, ", người nhận " + nguoi_nhan if nguoi_nhan else ""))
				+ ((" Ghi chú: " + t["ghi_chu"]) if t["ghi_chu"] else ""))[:1000]
			# Hạn công nợ đặt thẳng ở ô due_date (site chưa có Payment Terms
			# Template); bỏ mẫu điều khoản của khách nếu có, không thì lõi
			# validate_due_date_with_template chặn hạn dài hơn mẫu.
			si.payment_terms_template = None
			si.set("payment_schedule", [])
			si.allocate_advances_automatically = 0
			si.set("advances", [])
			if t["tra_truoc"]:
				si.vgb_pt_thanh_toan = PT_TRA_TRUOC
				si.due_date = hn
				cap_ung_truoc(si, [p["name"] for p in t["phieu"] if p["docstatus"] == 1])
			else:
				si.vgb_pt_thanh_toan = PT_CONG_NO
				si.due_date = str(han_no(hn))
			si.flags.ignore_permissions = True
			si.insert(ignore_permissions=True)
			si.submit()
			_giu_chu(si, goc)
	except Exception as e:
		frappe.db.rollback(save_point=moc)
		frappe.log_error(frappe.get_traceback(), "banh_si: giao hàng %s" % name)
		frappe.throw("Chưa giao được đơn %s: %s. Chưa có phiếu giao hay hoá đơn nào được lập, bấm lại sau khi xử lý."
			% (t["ma"], frappe.utils.strip_html(str(e))[:300]))
	frappe.db.commit()
	cho = [] if dn else _con_cho_hang(si.name)
	return {"ok": 1, "phieu_giao": dn.name if dn else "", "hoa_don": si.name, "don": tom_tat(name), "cho_hang": cho,
		"nhac": ("Đã xuất hoá đơn %s. Kho chưa đủ: %s. Hàng về là máy tự trừ, không cần làm gì thêm." % (si.name, gon_ds(cho))) if cho else ""}


@frappe.whitelist(methods=["POST"])
def huy_don(name, ly_do=""):
	"""Huỷ đơn khi CHƯA giao và CHƯA nhận đồng nào (kể cả phiếu nháp đã chiếm
	sao kê). Đơn có tiền đi đường hoàn tiền, không huỷ ở đây."""
	_kiem_quyen_giao()
	from vagabond.thu_tien import nang_quyen_lap_phieu

	ly_do = re.sub(r"\s+", " ", str(ly_do or "")).strip()
	if len(ly_do) < 5:
		frappe.throw("Ghi lý do huỷ.")
	# Codex #531 vòng 6: sau khoá, quyết định bằng đọc hiện tại.
	_khoa_don(name)
	t = tom_tat(name, khoa=True)
	if t["trang_thai"] in ("da_giao", "da_huy"):
		frappe.throw("Đơn %s đã %s." % (t["ma"], t["nhan"].lower()))
	if t["phieu"]:
		frappe.throw("Đơn %s đã có tiền chuyển về. Huỷ đơn có tiền phải lập phiếu hoàn tiền ở màn Hoàn tiền." % t["ma"])
	if _phieu_giao_cua(name, khoa=True):
		frappe.throw("Đơn %s đã có phiếu giao hàng, không huỷ ở đây." % t["ma"])
	so = frappe.get_doc(SO, name)
	with nang_quyen_lap_phieu():
		so.add_comment("Comment", "Huỷ đơn sỉ web: %s" % ly_do)
		so.flags.ignore_permissions = True
		so.cancel()
	nhac = si_van_don.dong_bo_kem(name)
	frappe.db.commit()
	return {"ok": 1, "nhac": nhac, "don": tom_tat(name)}


# ------------------------------------------------- v770: lịch giao hai mốc

def _doi_ngay_giao(name, ngay):
	"""Ngày giao trên phiếu đặt và mọi dòng hàng theo ngày đã chốt. Ô
	delivery_date cho sửa sau ghi sổ; ghi thẳng vì phiếu đã khoá ở bên gọi."""
	frappe.db.sql("update `tabSales Order Item` set delivery_date=%s where parent=%s and parenttype='Sales Order'",
		(str(ngay), name))
	frappe.db.set_value(SO, name, "delivery_date", str(ngay), update_modified=False)


def _do_lai_giu_cho(*cac_ngay):
	"""Đo lại cột Giữ chỗ của Kiểm bánh cho các ngày bị đổi. Hỏng thì nhịp 5
	phút đo lại, không chặn thao tác của Sales hay khách."""
	from vagabond import kiem_banh

	for n in sorted({str(x) for x in cac_ngay if x}):
		try:
			kiem_banh.cap_nhat_giu_cho(n)
		except Exception:
			frappe.log_error(frappe.get_traceback(), "banh_si: đo lại giữ chỗ ngày %s" % n)


def _dat_lai_ngay_lam(name, hen):
	"""Ngày giao vừa đổi: ngày làm Bếp xếp theo ngày cũ hết hiệu lực, về mặc định
	(giao hôm nay thì làm hôm nay)."""
	m = ngay_lam_mac_dinh(hen, _hom_nay())
	frappe.db.set_value(SO, name, "vgb_si_ngay_lam", str(m) if m else None, update_modified=False)


@frappe.whitelist(methods=["POST"])
def xep_ngay_lam(name, ngay):
	"""v786 (#704 đợt 3): Bếp (hay Sales) xếp ngày làm một đơn sỉ trên Kiểm bánh.
	Ngày giao Sales chốt giữ nguyên; số sỉ chuyển sang Bán được của ngày làm."""
	_kiem_quyen_xem()
	_khoa_don(name)
	t = tom_tat(name, khoa=True)
	if t["trang_thai"] not in ("cho_tt", "cho_giao"):
		frappe.throw("Đơn %s đã %s, không xếp ngày làm được." % (t["ma"], t["nhan"].lower()))
	if not doi_lam_duoc(t, _hom_nay()) and ngay_iso(t.get("ngay_hen")) and ngay_iso(t["ngay_hen"]) >= ngay_iso(_hom_nay()):
		frappe.throw("Đơn %s chưa đủ tiền và ngày làm dự kiến đã qua. Chờ tiền về rồi mới xếp lại ngày làm." % t["ma"])
	try:
		n = kiem_ngay_lam(ngay, t["ngay_hen"], _hom_nay())
	except ValueError as e:
		frappe.throw(str(e))
	cu = ngay_giu_si(t.get("ngay_lam"), t["ngay_hen"])
	frappe.db.set_value(SO, name, "vgb_si_ngay_lam", str(n), update_modified=True)
	frappe.get_doc(SO, name).add_comment("Comment", "Bếp xếp ngày làm %s (giao %s)." % (
		n.strftime("%d/%m/%Y"), ngay_iso(t["ngay_hen"]).strftime("%d/%m/%Y")))
	_do_lai_giu_cho(*sorted(set(cu) | set(ngay_giu_si(n, t["ngay_hen"]))))
	frappe.db.commit()
	return {"ok": 1, "don": _an_cho_bep(tom_tat(name))}


def lich_cua_don(ds_ten):
	"""{phiếu đặt: (ngày làm, ngày giao)} cho các đơn sỉ web trong `ds_ten`. Phiếu
	đặt thường không có trong kết quả. Một nguồn cho Giữ chỗ và suất Refill."""
	ds = [x for x in (ds_ten or []) if x]
	if not ds:
		return {}
	rows = frappe.get_all(SO, filters={"name": ["in", ds], "vgb_si_ma": ["is", "set"]},
		fields=["name", "delivery_date", "vgb_si_ngay_muon", "vgb_si_ngay_xn", "vgb_si_ngay_lam"], limit_page_length=0)
	ra = {}
	for r in rows:
		hen = ngay_dang_hen(r.vgb_si_ngay_muon, r.vgb_si_ngay_xn, r.delivery_date)
		ra[r.name] = (ngay_lam_tinh(r.vgb_si_ngay_lam, hen), hen)
	return ra


def ngay_lam_cua_don(ds_ten):
	"""{phiếu đặt: ngày làm} cho các đơn sỉ web (suất Refill tính theo ngày làm)."""
	return {k: v[0] for k, v in lich_cua_don(ds_ten).items()}


@frappe.whitelist(methods=["POST"])
def xep_lich(name, ngay):
	"""Sales chốt Ngày giao xác nhận. Trùng ngày khách muốn: đã chốt ngay. Khác:
	đơn chờ khách đồng ý trong tài khoản, ngày giao trên phiếu chưa đổi."""
	_kiem_quyen_sales()
	_khoa_don(name)
	t = tom_tat(name, khoa=True)
	if t["trang_thai"] not in ("cho_tt", "cho_giao"):
		frappe.throw("Đơn %s đã %s, không xếp lịch được." % (t["ma"], t["nhan"].lower()))
	if not t["ngay_muon"]:
		frappe.throw("Đơn %s đặt trước khi có lịch hai mốc, ngày giao giữ như cũ." % t["ma"])
	try:
		n = kiem_ngay_xep(ngay, _hom_nay())
	except ValueError as e:
		frappe.throw(str(e))
	cu = t["ngay_hen"]
	frappe.db.set_value(SO, name, "vgb_si_ngay_xn", str(n), update_modified=True)
	# Chỉ đặt lại ngày làm khi ngày hẹn thật sự đổi: Sales lưu lại đúng ngày cũ thì
	# giữ ngày Bếp đã xếp (góp ý anh Việt #730).
	if ngay_iso(t["ngay_hen"]) != n:
		_dat_lai_ngay_lam(name, n)
	lich = xet_lich(t["ngay_muon"], n, frappe.db.get_value(SO, name, "vgb_si_ngay_dong_y"))[0]
	if lich == "da_chot":
		_doi_ngay_giao(name, n)
	frappe.get_doc(SO, name).add_comment("Comment", "Sales %s ngày giao %s (khách muốn %s)." % (
		"chốt" if lich == "da_chot" else "đề xuất", n.strftime("%d/%m/%Y"), ngay_iso(t["ngay_muon"]).strftime("%d/%m/%Y")))
	_do_lai_giu_cho(*sorted({str(x) for x in (cu, n) if x} | set(ngay_giu_si(t.get("ngay_lam"), cu))
		| set(ngay_giu_si(ngay_lam_tinh(frappe.db.get_value(SO, name, "vgb_si_ngay_lam"), n), n))))
	nhac = si_van_don.dong_bo_kem(name)
	frappe.db.commit()
	return {"ok": 1, "nhac": nhac, "don": tom_tat(name)}


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=20, seconds=600)
def dong_y_lich(ma, ngay):
	"""Khách đồng ý ngày giao Sales đề xuất. Chỉ đơn CỦA khách phiên này, và chỉ
	đúng ngày khách đang thấy: Sales vừa dời lần nữa thì khách phải xem lại."""
	_khong_cache()
	kh, ly = _khach_phien()
	if not kh or not (isinstance(ma, str) and RE_MA.fullmatch(ma)):
		frappe.throw("Không tìm thấy đơn.")
	ten = frappe.db.get_value(SO, {"vgb_si_ma": ma, "customer": kh.name, "docstatus": 1}, "name")
	if not ten:
		frappe.throw("Không tìm thấy đơn.")
	_khoa_don(ten)
	t = tom_tat(ten, khoa=True)
	if t["lich"] == "da_chot":
		return {"ok": 1, "don": t}
	if t["lich"] != "cho_khach" or t["trang_thai"] not in ("cho_tt", "cho_giao"):
		frappe.throw("Đơn này chưa có ngày giao mới để đồng ý.")
	if ngay_iso(ngay) != ngay_iso(t["ngay_xn"]):
		frappe.throw("Sales vừa đổi ngày đề xuất. Tải lại trang để xem ngày mới.")
	loi = loi_dong_y_muon(t["ngay_xn"], _hom_nay())
	if loi:
		frappe.throw(loi)
	frappe.db.set_value(SO, ten, "vgb_si_ngay_dong_y", t["ngay_xn"], update_modified=True)
	_doi_ngay_giao(ten, t["ngay_xn"])
	# Ngày hẹn lúc chờ khách đã là ngày đề xuất: ngày làm Bếp xếp cho chính đề
	# xuất đó giữ nguyên, chỉ từ lúc đồng ý mới tính giữ chỗ (#730).
	if ngay_iso(t["ngay_hen"]) != ngay_iso(t["ngay_xn"]):
		_dat_lai_ngay_lam(ten, t["ngay_xn"])
	frappe.get_doc(SO, ten).add_comment("Comment", "Khách đồng ý ngày giao %s." % ngay_iso(t["ngay_xn"]).strftime("%d/%m/%Y"))
	_do_lai_giu_cho(*sorted({str(x) for x in (t["ngay_muon"], t["ngay_xn"]) if x} | set(ngay_giu_si(t.get("ngay_lam"), t["ngay_hen"]))
		| set(ngay_giu_si(ngay_lam_tinh(frappe.db.get_value(SO, ten, "vgb_si_ngay_lam"), t["ngay_xn"]), t["ngay_xn"]))))
	si_van_don.dong_bo_kem(ten)
	frappe.db.commit()
	return {"ok": 1, "don": tom_tat(ten)}


def _an_cho_bep(t):
	"""Đơn sỉ cho màn Kiểm bánh: mã đơn, tên quán, món, số, ngày. Không tiền,
	không giá, không số điện thoại (#704)."""
	return {k: t.get(k) for k in ("name", "ma", "khach", "trang_thai", "nhan", "lich", "lich_nhan", "ngay_muon",
		"ngay_xn", "ngay_hen", "ngay_lam", "lam_da_xep", "ghi_chu", "vao_bep")} | {"dong": [{"ma": d["ma"], "ten": d["ten"], "sl": d["sl"], "anh": d["anh"]}
		for d in t.get("dong") or []]}


def don_mo_si():
	"""Tên mọi đơn sỉ web còn mở (chưa giao xong, chưa huỷ, chưa đóng). Không cắt
	số: đơn cũ chưa xếp được lịch không được chặn đơn mới (sổ mẫu lỗi loại 2)."""
	return frappe.get_all(SO, filters={"vgb_si_ma": ["is", "set"], "docstatus": 1,
		"status": ["not in", ["Closed", "Cancelled", "Completed"]], "per_billed": ["<", 100]},
		pluck="name", limit_page_length=0)


def don_bep(ngay):
	"""Nhóm Đơn sỉ theo ngày cho màn Kiểm bánh (đã bỏ tiền)."""
	# sua_lam: người xem có quyền xếp ngày làm (cùng cửa xep_ngay_lam); không thì màn ẩn nút.
	return dict(nhom_bep([_an_cho_bep(tom_tat(t)) for t in don_mo_si()], ngay, _hom_nay()),
		sua_lam=1 if set(QUYEN_XEM_SI) & _vai() else 0)


def don_khong_tinh(ds_ten):
	"""Trong các phiếu đặt `ds_ten`, những đơn sỉ web CHƯA đủ điều kiện cộng vào
	Bếp (chưa chốt lịch, trả trước chưa nhận đủ tiền). dat_banh bỏ các đơn này
	khỏi cột Giữ chỗ của Kiểm bánh. Một nguồn: tinh_vao_bep."""
	si = frappe.get_all(SO, filters={"name": ["in", list(ds_ten) or ["__"]], "vgb_si_ma": ["is", "set"]},
		pluck="name", limit_page_length=0) if ds_ten else []
	return {t for t in si if not tom_tat(t)["tinh_bep"]}


def mien_so_nguon(doc):
	"""Gọi từ ban_hang.kiem_truoc_khi_luu: hoá đơn này có phải hoá đơn ngày
	giao của đúng một đơn sỉ web (máy lập) không. Đọc mã đơn từ phiếu đặt."""
	pt = (doc.get("vgb_pt_thanh_toan") or "").strip()
	ma = str(doc.get("custom_pancake_id") or "")
	if pt not in (PT_CONG_NO, PT_TRA_TRUOC) or not ma.startswith(TIEN_TO_MA + "-"):
		return False
	ds = [d.get("sales_order") for d in (doc.get("items") or [])]
	co = [x for x in set(ds) if x]
	ma_cua_so = {r.name: r.vgb_si_ma for r in frappe.get_all(SO, filters={"name": ["in", co or ["__"]]},
		fields=["name", "vgb_si_ma"], limit_page_length=0)} if co else {}
	return la_hoa_don_si_web(pt, ma, ds, ma_cua_so)
