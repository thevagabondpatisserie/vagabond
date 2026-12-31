"""Kiem banh ngay: thay bang Lark ghi tay bang so dem tu Pancake.

Nguyen tac cot loi (chot voi anh Viet 01/08/2026):
- KHONG co cot sua tay "phat sinh". Chot khach nao la tao don Pancake ngay
  cho khach do - don chinh la "giu cho". May dem, khong ai phai nho.
- "Da dat"    = don giao hom nay, tao TRUOC hom nay.
- "Phat sinh" = don giao hom nay, tao TRONG hom nay.
- "Cho chot"   = don giao hom nay con trang thai Moi (0) - khach dang nhan
  tin tu van, sales tao don giu cho mem, TRU AO vao co the ban (y Loan Anh
  01/08). Khach huy thi huy don, so tu tra lai; chot xong thi don doi trang
  thai, tu nhay sang Da dat / Phat sinh - tru that.
- "Kenh khac" = banh ban qua Grab, Shopee, Be, GreenSM, khach si, quay -
  nhung kenh khong di qua Pancake nen khong co don Pancake de dem. Dem
  thang tu hoa don ban ra trong ngay (08/08/2026, y Loan Anh: truoc day
  phai tao mot don Pancake gia de tru so, thanh ra mot khach hai bill).
- Co the ban  = ton dau + bep san xuat - da dat - phat sinh - cho chot
                - kenh khac.

Ky thuat da do that:
- Loc don theo ngay giao: updateStatus=estimate_delivery_date kem
  startDateTime/endDateTime la UNIX GIAY (truyen ISO thi Pancake tra 0 don
  ma khong bao loi - nga o day mot lan roi).
- Trang thai loai khoi phep dem: 6 canceled, 7 removed.
"""

import json
import pickle
import re
import time
from datetime import datetime, timedelta

import frappe
from frappe.utils import add_days, getdate, now_datetime

from vagabond import pancake_nhip, tat_ban_web
from vagabond import kiem_cuoi_ngay_thuan, quyen_kiem_banh
from vagabond.anh_web import chon_anh
from vagabond.lib import PANCAKE, TIMEOUT, cache_get, cfg, giau_khoa, key


def _mang():
	"""Nap requests luc DUNG, khong nap luc import tep.

	Ly do: bo kiem thu tang khung chay tren may CI tay khong, khong co
	requests. Cac phep THUAN trong tep nay (TIEN_TO_MA, TIEN_TO_THEM_TAY,
	_dang_ma_dung) phai kiem thu duoc ma khong keo theo thu vien mang.
	Ngay 23/08/2026 CI do 2 ca vi dung dong "import requests" o dau tep nay.
	Cung mot le do voi "import erpnext nam TRONG ham" o duong tra truoc.
	"""
	import requests

	from vagabond import cua_don

	# v965: API đơn đi qua cửa đơn; công tắc bỏ Pancake tắt thì cửa trả lại đúng requests.
	return cua_don.qua(requests)

from vagabond.lib import PANCAKE_BO_QUA

BO_QUA_TT = PANCAKE_BO_QUA  # cùng nguồn trạng thái với lịch sử thành viên
MAX_TRANG = 10

# Theo doi banh o (BAWC) va banh si (BAWS) - anh Viet mo them BAWS 02/08.
# Phu kien, phi giao, hop nen... khong thuoc bang kiem banh.
#
# BANG NAY CHI QUYET DINH "MAY TU DUA VAO BANG".
# Doi no la doi thu may tu nhat ve tu don Pancake, va bang kiem banh se ngap
# nhung dong khong ai muon dem. Muon cho bep THEM TAY mot ma thi mo
# TIEN_TO_THEM_TAY ben duoi, dung dong vao day.
TIEN_TO_MA = ("BAWC", "BAWS")

# Ma bep duoc TIM va THEM TAY vao bang kiem banh, va bang se GIU lai qua moi
# lan dong bo.
#
# Anh Viet 23/08/2026: *"sua lai logic filter de Bep co the tim va them cac
# mon banh le, banh man (nhu Patechaud) va cac BTP can kiem dem trong ngay"*.
#
#   BAWC  banh o sinh nhat        BAEN  banh lanh (banh le)
#   BAWS  banh si                 BACF  banh kho (banh le)
#   BANU  banh nuong - Patechaud nam o day, day la "banh man" anh Viet noi
#   BASS  hop banh theo mua       BTPB  ban thanh pham banh
#                                 BTPN  ban thanh pham nuoc
#
# CO Y BO RA: BAPK phu kien, BATP topping, BPKG bao bi, DVBH/DVTI dich vu,
# NU** do uong, NVLT nguyen lieu tho, CCDC cong cu, VVPP van phong pham,
# KMCB combo khuyen mai, SLOP khoa hoc. Nhung thu do khong ai kiem dem o bang
# banh, de vao chi lam danh sach tim kiem dai them ma khong dung duoc.
# v1268: bánh theo mùa. Không tự thành dòng, chỉ hiện ở khối "Bánh mùa giao ngày này".
TIEN_TO_MUA = ("BASS",)
TIEN_TO_THEM_TAY = TIEN_TO_MA + ("BANU", "BAEN", "BACF", "BASS", "BTPB", "BTPN")

# Man hinh tu goi dong bo lien tuc; chan doi lai Pancake day hon muc nay.
#
# NANG TU 12 LEN 45 GIAY (26/08/2026). Ly do: moi man hinh dang mo tu goi
# dong_bo 30 giay mot lan, va MOI lan dong bo la hai luot keo don, moi luot
# den muoi trang. Ba may sales mo cung luc la Pancake nhan hon hai chuc luot
# hoi mot phut, ca ngay, chua ke man mua vu va man van don cung goi. Pancake
# tra ve 403 la phai. Bon muoi lam giay van du tuoi cho mot bang kiem banh.
GIAN_CACH_DONG_BO = 45  # giay

# Pancake tu choi thi NGHI HAN, khong thu lai ngay.
#
# Vi sao phai co: khi bi tu choi vi goi qua day, cach lam sai nhat la goi
# lai ngay - no keo dai dung cai tinh trang minh dang muon thoat ra. Nghi
# ba phut roi hay thu, va trong ba phut do man hinh van bay so cua lan dong
# bo gan nhat, co ghi ro la so cu.
NGHI_SAU_TU_CHOI = 180  # giay
# So lan thu lai mot luot keo don truoc khi chiu thua, va gian cach giua cac
# lan. Tang dan chu khong deu nhau: bi chan ma dap cua deu tay thi khong bao
# gio duoc mo.
THU_LAI = (2, 5)  # giay


def _khoang_unix(ngay):
	"""Nua dem den nua dem cua mot ngay theo gio Viet Nam, ra unix giay."""
	from zoneinfo import ZoneInfo

	d = getdate(ngay)
	dau = datetime(d.year, d.month, d.day, tzinfo=ZoneInfo("Asia/Ho_Chi_Minh"))
	return int(dau.timestamp()), int((dau + timedelta(days=1)).timestamp()) - 1


class LoiPancake(Exception):
	"""Pancake khong tra loi duoc. Mang theo ma HTTP de ben goi xu ly khac nhau."""

	def __init__(self, ma, loi_nguoi_doc):
		self.ma = ma
		self.loi_nguoi_doc = loi_nguoi_doc
		super().__init__(loi_nguoi_doc)


# Giau khoa API truoc khi bat ky chuoi nao di ra man hinh. Ban goc va ly do
# nam trong vagabond/lib.py - dat o do vi Pancake khong phai mo dun duy nhat
# gui khoa di trong duong dan.
_giau_khoa = giau_khoa


def _keo_don(c, k, update_status, dau, cuoi):
	"""Keo het don trong khoang thoi gian, lat qua tung trang.

	Ba dieu tep cu khong lam, va ca ba deu da can tro Sales that:

	  1. Ban cu nem thang loi cua thu vien mang len man hinh,
	     KEM CA KHOA API. Nay doi thanh mot cau tieng Viet, va khoa bi giau
	     o `_giau_khoa` truoc khi bat ky ai doc duoc.
	  2. Bi tu choi mot cai la chiu thua ngay. Nay thu lai hai lan, gian
	     cach tang dan.
	  3. Het muoi trang thi lang le dung, bo phan con lai. Ngay dong don thi
	     dung la "banh da ban ma cot Da dat khong nhuc nhich" - dung cai loi
	     Sales bao 26/08. Nay noi ra bang mot ngoai le, khong nuot.
	"""
	import time

	ra = []
	for trang in range(1, MAX_TRANG + 1):
		ds = None
		for lan in range(len(THU_LAI) + 1):
			try:
				r = _mang().get(
					"%s/shops/%s/orders" % (PANCAKE, c.pancake_shop_id),
					params={
						"api_key": k,
						"updateStatus": update_status,
						"startDateTime": dau,
						"endDateTime": cuoi,
						"page_size": 100,
						"page_number": trang,
					},
					timeout=TIMEOUT,
				)
			except Exception as e:
				if lan < len(THU_LAI):
					time.sleep(THU_LAI[lan])
					continue
				raise LoiPancake(0, "Không nối được Pancake: %s" % _giau_khoa(e))
			if r.status_code == 200:
				body = r.json()
				if (not isinstance(body, dict) or body.get("success") is False
					or not isinstance(body.get("data"), list)):
					raise LoiPancake(0, "Pancake trả phản hồi không đầy đủ; chưa thể kết luận danh sách đơn.")
				ds = body["data"]
				break
			# 403 va 429 la "goi qua day" hoac "khoa sai"; 5xx la ben ho tro
			# tro. Ca ba deu dang thu lai. 4xx con lai thi thu lai vo ich.
			if r.status_code not in (403, 408, 429, 500, 502, 503, 504):
				raise LoiPancake(r.status_code, _loi_theo_ma(r.status_code))
			if lan < len(THU_LAI):
				time.sleep(THU_LAI[lan])
				continue
			raise LoiPancake(r.status_code, _loi_theo_ma(r.status_code))
		ra.extend(ds or [])
		if len(ds or []) < 100:
			return ra
	# Ra khoi vong for nghia la trang thu MAX_TRANG van con day 100 don.
	raise LoiPancake(
		0,
		"Ngày này có hơn %d đơn, nhiều hơn mức máy kéo về một lượt. "
		"Số trên bảng sẽ thiếu. Báo quản trị hệ thống để nới mức kéo."
		% (MAX_TRANG * 100),
	)


def dat_chua_roi(doc):
	"""v1200: ghi vào từng dòng số bánh của đơn hôm nay CÒN trong tủ (chưa ai chở, khách chưa lấy). KHÔNG tự lưu.
	Đọc hỏng thì giữ số cũ."""
	from vagabond.trang_don_thuan import dang_giao

	try:
		don = kiem_cuoi_ngay_thuan.doc_don(getattr(doc, "don_trong_ngay", None))
		vd = []
		ma = sorted({x[0] for x in don if x[0]})
		for i in range(0, len(ma), 200):
			vd += frappe.get_all("Van Don", filters={"pancake_id": ["in", ma[i:i + 200]]},
					fields=["pancake_id", "trang_thai", "roi_bep_luc", "kenh", "tracking_url"], order_by="modified asc",
					limit_page_length=0, ignore_permissions=True)
		con = kiem_cuoi_ngay_thuan.chua_roi(don, kiem_cuoi_ngay_thuan.chon_van_don(vd), dang_giao)
	except Exception:
		frappe.log_error(title="Kiểm bánh: chưa đọc được đơn còn trong tủ", message=frappe.get_traceback())
		return
	for d in doc.dong:
		d.chua_roi = con.get(d.ma_hang, 0)


def _loi_theo_ma(ma):
	"""Cau tieng Viet cho tung ma HTTP, viet cho Sales doc chu khong cho lap trinh."""
	if ma in (403, 429):
		return (
			"Pancake đang từ chối lượt gọi (mã %s). Thường là do nhiều máy cùng "
			"mở màn kiểm bánh nên gọi quá dày, đợi vài phút là hết. Nếu vài "
			"tiếng vẫn vậy thì khoá API Pancake trong Cài đặt đã hết hạn."
			% ma
		)
	if ma == 401:
		return "Pancake không nhận khoá API. Vào Cài đặt dán lại khoá Pancake."
	if ma >= 500:
		return "Máy chủ Pancake đang trục trặc (mã %s). Lát nữa thử lại." % ma
	return "Pancake trả về mã %s, chưa kéo được đơn." % ma


def _dem_banh(dons, dang_theo_doi=None):
	"""Gop so luong theo ma hang.

	dang_theo_doi: tap ma DA CO tren bang kiem banh hom do. Nhung ma nay duoc
	dem du tien to cua chung khong nam trong TIEN_TO_MA - de bep them tay mot
	dong Patechaud thi cot "Da dat" cua no cung chay chu khong dung im o 0.
	Mot dong chi dem duoc ton va bep lam, con don thi khong, la mot dong noi
	nua su that.

	May van chi TU dua vao bang cac ma thuoc TIEN_TO_MA - xem cho goi ham.

	Tra ve (dem, ten, hinh, khach) - ten, anh va TEN KHACH lay ngay tu don,
	khoi ton them luot goi nao. Ten khach de sales ban giao ca cho nhau.
	"""
	theo_doi = {str(x).upper() for x in (dang_theo_doi or set())}
	dem, ten, hinh, khach = {}, {}, {}, {}
	for o in dons:
		if o.get("status") in BO_QUA_TT:
			continue
		ten_khach = (o.get("bill_full_name") or "").strip()
		for it in o.get("items") or []:
			vi = it.get("variation_info") or {}
			ma = str(vi.get("display_id") or it.get("variation_id") or "").strip()
			if not ma.upper().startswith(TIEN_TO_MA) and ma.upper() not in theo_doi:
				continue
			dem[ma] = dem.get(ma, 0) + int(it.get("quantity") or 0)
			if vi.get("name"):
				ten[ma] = vi["name"]
			anh = vi.get("images") or []
			if anh and anh[0]:
				hinh[ma] = anh[0]
			if ten_khach and ten_khach not in khach.setdefault(ma, []):
				khach[ma].append(ten_khach)
	return dem, ten, hinh, khach


def _tra_anh_ten(c, k, ma):
	"""Tra anh + ten cua mot ma tu danh muc Pancake, thieu thi lay ben Next.

	Nhieu ma (vi du BAWC00053) co anh o cap SAN PHAM nhung variation nam
	trong don hang lai KHONG nhung anh - dem tu don thi thieu. Ham nay tra
	thang danh muc: uu tien anh cua variation, thieu thi lay anh san pham.

	Ma khong co tren Pancake thi lui ve danh muc Hang hoa ben Next. Han bao
	03/08/2026: BAWC00025 hien tren man kiem banh khong co ten - ly do la
	ma do CHI ton tai ben Next (Banh O Hokkaido, size 16cm), Pancake khong
	co variation nao mang ma nay nen ham tra ve rong, man hinh in ra trong.
	"""
	try:
		r = _mang().get(
			"%s/shops/%s/products/variations" % (PANCAKE, c.pancake_shop_id),
			params={"api_key": k, "search": ma, "page_size": 5},
			timeout=TIMEOUT,
		)
		for v in (r.json() or {}).get("data") or []:
			if str(v.get("display_id") or "").strip().lower() == ma.lower():
				ten = ((v.get("product") or {}).get("name")) or v.get("name") or ""
				ds = v.get("images") or ((v.get("product") or {}).get("images")) or []
				return ten, (ds[0] if ds else "")
	except Exception:
		pass
	return _tra_ben_next(ma)


def _tra_ben_next(ma):
	"""Lui ve danh muc Hang hoa ben Next khi Pancake khong co ma."""
	it = frappe.db.get_value("Item", ma, ["item_name", "image"], as_dict=True)
	if not it:
		return "", ""
	anh = it.image or ""
	if anh.startswith("/private"):
		anh = ""
	return it.item_name or "", anh


def _dang_ma_dung(ma):
	"""Mã có dạng dùng được ở bảng kiểm bánh: tiền tố hợp lệ + ít nhất 5 chữ số.

	Chặn mã cụt kiểu "BAWC" gõ nhầm. Vẫn cho hậu tố size cũ
	(BAWC00114MINI12CM) vì đơn cũ còn mang mã đó.

	Dùng TIEN_TO_THEM_TAY chứ không phải TIEN_TO_MA: hàm này gác cái mà NGƯỜI
	gõ hoặc chọn vào, còn TIEN_TO_MA gác cái MÁY tự nhặt từ đơn Pancake. Hai
	việc khác nhau, trộn làm một thì mở cái này là vỡ cái kia.
	"""
	return bool(
		re.match(r"^(%s)\d{5}" % "|".join(TIEN_TO_THEM_TAY), str(ma or "").strip().upper())
	)


def so_ban_ra(da_dat=0, phat_sinh=0, don_khac=0):
	"""Số bánh BÁN RA trong ngày. Phép THUẦN.

	Ba cột máy đếm: đơn Pancake tạo trước hôm nay, đơn tạo trong ngày, và
	bánh bán qua kênh không đi qua Pancake. `cho_chot` và `giu_cho` KHÔNG
	nằm ở đây: hai cột đó là giữ chỗ, bánh còn nguyên trong tủ.
	"""
	return max(0, int(da_dat or 0) + int(phat_sinh or 0) + int(don_khac or 0))


def so_roi_tu(da_dat=0, phat_sinh=0, don_khac=0, huy=0):
	"""Số bánh RỜI KHỎI TỦ trong ngày: bán ra cộng huỷ. Phép THUẦN.

	Vì sao huỷ phải nằm ở đây: bánh huỷ đã rời khỏi tủ thật, không được phép
	chạy sang tồn đầu ngày mai. Không tính là mỗi ngày huỷ bao nhiêu thì tồn
	ảo cộng dồn bấy nhiêu.

	HAI HÀM CHỨ KHÔNG MỘT (Codex chốt trên PR #218, 06/09/2026). Bản đầu gộp
	cả hai thành một hàm `so_da_tieu` rồi dùng chung cho cả phép trừ lô hàng
	lẫn phép trừ vỏ BTP. Làm vậy là lặng lẽ đổi luôn quy tắc trừ BTP, mà anh
	Việt chỉ mới duyệt "thêm cột huỷ để theo dõi" chứ chưa duyệt cho huỷ ăn
	vào vỏ BTP. Gom về một nguồn KHÔNG có nghĩa là ép hai đại lượng nghiệp vụ
	bằng nhau: `so_ban_ra` là nền chung, `so_roi_tu` cộng thêm phần huỷ, và
	mỗi nơi gọi đúng đại lượng của mình.
	"""
	return so_ban_ra(da_dat, phat_sinh, don_khac) + max(0, int(huy or 0))


def tru_theo_lo(lo, so_tieu):
	"""Trừ số đã tiêu vào các lô, LÔ CŨ TRƯỚC. Phép THUẦN, sửa tại chỗ `lo`.

	`lo` là danh sách các cặp `[số lượng, NSX]` xếp từ cũ tới mới. Bán trước
	lấy hàng cũ trước (đúng như sales tư vấn clear hàng tồn), nên phép trừ
	cũng ăn vào lô cũ trước.

	Trả về phần KHÔNG trừ được, tức là đã tiêu nhiều hơn tồn có ghi nhận.
	Bên gọi hiện bỏ qua số dư này; tách ra để sau còn dựng cảnh báo lệch mà
	không phải sờ lại vòng lặp.

	Tách khỏi `chot_ngay` ngày 06/09/2026 để kiểm thử được không cần site:
	trước đó vòng này nằm lọt trong một hàm phải có `frappe.get_doc` mới
	chạy, nên chưa từng có ca kiểm nào chạm tới.
	"""
	con = int(so_tieu or 0)
	for cap in lo:
		an = min(int(cap[0] or 0), con)
		cap[0] = int(cap[0] or 0) - an
		con -= an
	return con


# ------------------------------------------------- nguồn của từng ô tồn
#
# Issue #216, Codex chốt theo uỷ quyền của anh Việt (07/09/2026): ô tồn ngày
# mai có HAI nguồn ghi, máy chuyển lúc chốt ngày hôm trước và người đếm tay,
# mà bảng không phân biệt được, nên chốt ngày ĐÈ MẤT số đếm tay khi hôm nay
# còn tồn, còn khi hôm nay về 0 thì lại bỏ mặc số cũ. Đo thật trong bàn giao
# PR #223. Nay mỗi ô tồn mang một NGUỒN:
#
#   Tu chuyen    máy ghi lúc chốt ngày hôm trước; chốt lại được đè, kể cả về 0
#   Da kiem dem  người gõ trên màn Kiểm bánh; chốt KHÔNG đụng, chỉ ghi số máy
#                bên cạnh để đối chiếu. Đếm ra 0 cũng là một số đếm hợp lệ.
#   (trống)      số có từ trước khi có ô nguồn. Khác 0 thì "Cần xác nhận": máy
#                không đè, không cộng; bằng 0 thì coi như ô trống, máy ghi được.
#
# Chốt ngày ghi SỐ TUYỆT ĐỐI, không cộng dồn: chạy lại cho cùng kết quả.

NGUON_MAY = "Tu chuyen"
NGUON_TAY = "Da kiem dem"
# Ô MỚI thật sự: dòng vừa được dựng (them_dong, dong_bo, chốt ngày đẻ dòng
# ngày mai), chưa ai ghi số. Máy được ghi vào. Khác hẳn ô nguồn TRỐNG: đó là
# dữ liệu có từ trước khi có cột nguồn, KHÔNG suy được là máy hay tay, kể cả
# khi giá trị là 0 (0 có thể chính là số người đã đếm). Codex P1 vòng 4 trên
# PR #224: không được đoán nguồn từ giá trị.
NGUON_TRONG = "Chua ghi"
O_TON = ("ton_cu", "ton_d2", "ton_d1")
NSX_CUA = {"ton_cu": "nsx_cu", "ton_d2": "nsx_d2", "ton_d1": "nsx_d1"}
NHAN_NGUON = {NGUON_MAY: "Tự chuyển", NGUON_TAY: "Đã kiểm đếm", NGUON_TRONG: ""}


def trang_thai_o(nguon, gia_tri=None):
	"""Nhãn người đọc của một ô tồn. THUẦN. KHÔNG nhìn giá trị.

	Tự chuyển / Đã kiểm đếm theo nguồn; ô mới chưa ghi thì trống; nguồn
	trống (dữ liệu cũ) thì Cần xác nhận, dù là 0 hay dương."""
	if nguon in NHAN_NGUON:
		return NHAN_NGUON[nguon]
	return "Cần xác nhận"


def may_duoc_ghi(nguon, gia_tri=None):
	"""Chốt ngày có được ghi vào ô này không. THUẦN. KHÔNG nhìn giá trị.

	Chỉ ô do máy chuyển và ô mới chưa ai ghi. Ô đã đếm tay và ô không rõ
	nguồn (dữ liệu cũ, kể cả 0) thì máy đứng ngoài."""
	return nguon in (NGUON_MAY, NGUON_TRONG)


def chuyen_ton(d, ngay, ban):
	"""Tồn của MỘT dòng chạy sang ngày mai khi đã rời tủ `ban` cái. THUẦN.

	Trả [(ô ngày mai, số, NSX)] cho ba ô tồn. Bán hàng cũ trước nên phép trừ ăn
	vào lô cũ trước: ton_cu -> ton_d2 -> ton_d1 -> sx; phần còn dư lùi một bậc
	tuổi. Một nguồn cho chốt ngày và cho lần chuyển lại sau chốt (v660).
	"""
	# v1200: món đã đếm thì chuyển theo số đếm của từng ngày làm, trừ phần rời tủ sau lúc đếm.
	lo = kiem_cuoi_ngay_thuan.lo_chuyen(d, ngay)
	tru_theo_lo(lo, kiem_cuoi_ngay_thuan.tru_khi_chuyen(d, ban))
	# lo[0]+lo[1] dồn thành "cũ hơn" của ngày mai, lấy NSX cũ nhất làm mốc
	cu = lo[0][0] + lo[1][0]
	nsx_cu = lo[0][1] if lo[0][0] else (lo[1][1] if lo[1][0] else None)
	return [("ton_cu", cu, nsx_cu), ("ton_d2", lo[2][0], lo[2][1]), ("ton_d1", lo[3][0], ngay)]


def so_sau_chot(dem_moi, so_luc_chot):
	"""Bánh bán thêm SAU giờ chốt của một nhóm cột: số đếm bây giờ trừ số đã
	khoá lúc chốt, không âm. THUẦN. Số đếm tụt xuống dưới số lúc chốt (đơn
	đổi ngày, huỷ) thì coi là 0: bảng đã chốt giữ nguyên, không cộng lại tồn."""
	return max(0, int(dem_moi or 0) - int(so_luc_chot or 0))


def roi_tu_ca_sau_chot(d):
	"""Số rời tủ của dòng tính cả phần bán sau chốt. THUẦN."""
	return (so_roi_tu(d.get("da_dat"), d.get("phat_sinh"), d.get("don_khac"), d.get("huy"))
		+ max(0, int(d.get("sau_chot_pc") or 0)) + max(0, int(d.get("sau_chot_khac") or 0)))


def dong_moi(**kw):
	"""Khai một dòng MỚI cho bảng: ba ô tồn mang nguồn Chua ghi. THUẦN.

	Mọi chỗ đẻ dòng (them_dong, dong_bo, chốt ngày) đều đi qua đây, để máy
	phân biệt được dòng mới với dòng cũ không rõ nguồn mà không cần nhìn số."""
	d = {"nguon_" + o: NGUON_TRONG for o in O_TON}
	d.update(kw)
	return d


def co_dau_vet(d):
	"""Dòng có dấu vết nghiệp vụ không xoá được: đã đếm tay ô nào, có ai đếm
	lúc nào, hay máy đã chuyển số vào (kể cả 0). THUẦN. Codex P1 vòng 4:
	đếm ra 0 rồi vẫn xoá được dòng là mất luôn ai đếm lúc nào."""
	for o in O_TON:
		if d.get("nguon_" + o) == NGUON_TAY:
			return True
		if int(d.get("may_chuyen_" + o) or 0):
			return True
	# v1200: đã đếm tủ, kể cả đếm ra 0, cũng là dấu vết.
	return bool(int(d.get("da_dem") or 0) or (d.get("kiem_dem_ghi") or "").strip() not in ("", "{}"))


def dong_duoc_xoa(d):
	"""Cùng điều kiện cho bảng, API xoá và lưu Document từ Desk."""
	return not co_dau_vet(d) and not any(int(d.get(t) or 0) for t in SO_PHAI_RONG)


def ghi_o_chuyen(m, o, so, nsx):
	"""Máy ghi một ô tồn của dòng ngày mai lúc chốt. THUẦN với dòng có get/set.

	Luôn ghi `may_chuyen_<o>` để màn hình bày số máy bên cạnh số người, dù ô
	có được đè hay không. Trả về True nếu đã ghi vào ô."""
	m.set("may_chuyen_" + o, int(so or 0))
	if not may_duoc_ghi(m.get("nguon_" + o)):
		return False
	m.set(o, int(so or 0))
	m.set(NSX_CUA[o], nsx if so else None)
	m.set("nguon_" + o, NGUON_MAY)
	return True


def ghi_dem_tay(d, o, so, ai, luc):
	"""Người đếm một ô tồn: ghi số, đánh dấu nguồn tay, ghi ai và lúc nào. THUẦN."""
	d.set(o, int(so or 0))
	d.set("nguon_" + o, NGUON_TAY)
	try:
		ghi = json.loads(d.get("kiem_dem_ghi") or "{}")
	except Exception:
		ghi = {}
	if not isinstance(ghi, dict):
		ghi = {}
	ghi[o] = {"ai": ai or "", "luc": str(luc or "")}
	d.set("kiem_dem_ghi", json.dumps(ghi, ensure_ascii=False))


def _doc_kiem_dem_ghi(d):
	try:
		ghi = json.loads(d.get("kiem_dem_ghi") or "{}")
		return ghi if isinstance(ghi, dict) else {}
	except Exception:
		return {}


def _nguon_ton_cho_man(d):
	"""Mỗi dòng chỉ giải mã dấu kiểm một lần thay vì hai lần cho mỗi ô."""
	ghi = _doc_kiem_dem_ghi(d)
	return {
		o: {
			"trang_thai": trang_thai_o(d.get("nguon_" + o)),
			"may_chuyen": int(d.get("may_chuyen_" + o) or 0),
			"ai": (ghi.get(o) or {}).get("ai", ""),
			"luc": (ghi.get(o) or {}).get("luc", ""),
		}
		for o in O_TON
	}


def _co_that(c, k, ma):
	"""Ma co that: co tren Pancake, hoac co trong danh muc Hang hoa ben Next."""
	if frappe.db.exists("Item", ma):
		return True
	ten, _anh = _tra_anh_ten(c, k, ma)
	return bool(ten)


def _lay_hoac_tao(ngay):
	ma = "KB-%s" % getdate(ngay)
	if frappe.db.exists("Kiem Banh Ngay", ma):
		return frappe.get_doc("Kiem Banh Ngay", ma)
	doc = frappe.new_doc("Kiem Banh Ngay")
	doc.ngay = getdate(ngay)
	doc.insert(ignore_permissions=True)
	return doc


def _bat_dau_nghi(ngay):
	"""Bao ca he nghi goi Pancake mot lat.

	Nghi CHUNG chu khong phai rieng man kiem banh: chinh cai canh moi mo dun
	tu dem gio rieng roi thay nhau dap cua la thu da nuoi cai loi 403 hai ngay
	26 va 27/08. Xem vagabond/pancake_nhip.py.
	"""
	pancake_nhip.bat_dau_nghi()


def _con_nghi(ngay):
	"""Con bao nhieu giay nua ca he moi duoc goi Pancake. 0 la goi duoc ngay."""
	return pancake_nhip.con_nghi()


def _bang_kem_loi(ngay, loi, cho_giay=0):
	"""Bang cua lan dong bo gan nhat, kem mot cau noi ro vi sao chua moi.

	Man hinh doc `loi` de bay mot dong canh bao, va doc `cho_giay` de biet
	bao lau nua hay goi lai - khong thi no cu goi ba muoi giay mot lan vao
	dung cai cua dang dong.
	"""
	ra = bang(ngay)
	ra["loi"] = loi
	ra["cho_giay"] = int(cho_giay or 0)
	return ra


def la_dung_ban_ghi(e):
	"""THUẦN: lỗi "bản ghi vừa bị sửa sau khi mở" (TimestampMismatchError) của Frappe."""
	return type(e).__name__ == "TimestampMismatchError"


@frappe.whitelist()
def dong_bo(ngay=None):
	"""Dem lai "da dat" va "phat sinh" cua mot ngay tu Pancake.

	Chay tay bang nut tren man hinh, va tu dong 5 phut mot lan.

	v643 (còn tồn v604, Error Log "dong bo kiem banh loi" 15 lần từ 31/10 tới
	06/11): bảng KB-<ngày> có người ghi khác (hook hoá đơn đếm đơn kênh khác,
	giữ chỗ, bếp sửa tay) chen vào giữa lúc nhịp này đọc và lưu, Frappe ném
	TimestampMismatchError. Lùi giao dịch rồi làm lại một lần trên bản mới;
	lần hai vẫn đụng thì trả bảng hiện có, nhịp 5 phút sau làm tiếp, không ghi
	Error Log vì đây không phải hỏng.
	"""
	# v660: xem lại ngày cũ thì chỉ ĐỌC bảng, không kéo Pancake viết lại.
	if ngay and getdate(ngay) < getdate():
		return bang(ngay)
	return _dong_bo_thu_lai(ngay)


def _ghi_don_mua(doc, ngay, dons):
	"""v1268: ghi khối chỉ xem "Bánh mùa giao ngày này". KHÔNG tự lưu, không đụng dòng nào của bảng, nên không đổi
	Bán được, tồn, số web nhận. Trả True khi danh sách đổi. Đọc hỏng thì giữ danh sách cũ."""
	from vagabond import dat_banh

	try:
		phieu = [{"ma": d.get("item_code"), "don": d.get("parent"),
				"sl": dat_banh.con_giu_cho(d.get("qty"), d.get("delivered_qty"), d.get("da_xuat_hd"))}
			for d in dat_banh.dong_phieu_dat(ngay) if str(d.get("item_code") or "").upper().startswith(TIEN_TO_MUA)]
		ds = kiem_cuoi_ngay_thuan.don_mua(dons, phieu, TIEN_TO_MUA, BO_QUA_TT)
		thieu = {m["ma"]: m for m in ds if not (m["ten"] and m["hinh"])}
		for it in frappe.get_all("Item", filters={"name": ["in", sorted(thieu)]}, fields=["name", "item_name", "image"],
				limit_page_length=0, ignore_permissions=True) if thieu else []:
			m, anh = thieu.get(str(it.name).upper()), str(it.get("image") or "")
			if m:
				m["ten"] = m["ten"] or it.get("item_name") or ""
				m["hinh"] = m["hinh"] or ("" if anh.startswith("/private") else anh)
	except Exception:
		frappe.log_error(title="Kiểm bánh: chưa đọc được đơn bánh mùa", message=frappe.get_traceback())
		return False
	moi = json.dumps(ds, ensure_ascii=False)
	if moi == (getattr(doc, "don_mua", None) or "[]"):
		return False
	doc.don_mua = moi
	return True


def ma_dang_theo_doi(doc):
	"""Tập mã (viết hoa) đang có dòng trên bảng. Một nguồn cho mọi phép đếm."""
	return {str(d.ma_hang or "").upper() for d in doc.dong if d.ma_hang}


def ngay_da_qua(ngay, hom_nay):
	"""Ngày của bảng đứng trước hôm nay. THUẦN."""
	return bool(ngay) and getdate(ngay) < getdate(hom_nay)


def chan_ngay_da_qua(ngay):
	"""Codex #569: bảng ngày đã qua chỉ để tra soát. Mọi cửa ghi (sửa ô, thêm
	mã, xoá dòng) dừng ở đây, kể cả bảng quên chốt: sửa Bếp làm của ngày cũ sẽ
	trừ kho bán thành phẩm của hôm nay."""
	if ngay_da_qua(ngay, getdate()):
		frappe.throw("Bảng kiểm bánh ngày %s đã qua nên chỉ xem được. Số cần sửa thì ghi ở bảng hôm nay."
			% getdate(ngay).strftime("%d/%m/%Y"), title="Bảng ngày cũ chỉ xem")


class DongBoBiChen(frappe.ValidationError):
	"""Codex #546 vòng 4: hai lần đồng bộ đều bị người ghi khác chen. Nhịp nền
	và màn hình thì trả bảng hiện có; CHỐT NGÀY thì phải dừng, không được chốt
	trên số đã cũ."""


def _dong_bo_thu_lai(ngay=None, chot=False):
	for lan in range(2):
		try:
			return _dong_bo_mot_lan(ngay)
		except Exception as e:
			if not la_dung_ban_ghi(e):
				raise
			frappe.db.rollback()
			if hasattr(frappe, "clear_last_message"):
				frappe.clear_last_message()
			if lan:
				if chot:
					frappe.throw("Bảng kiểm bánh ngày %s đang có người khác cập nhật cùng lúc nên máy chưa lấy được số "
						"bán mới nhất. Đợi vài giây rồi bấm Chốt lại." % ngay, exc=DongBoBiChen,
						title="Chưa chốt được")
				return bang(ngay)


def _dong_bo_mot_lan(ngay=None):
	c = cfg()
	k = key(c, "pancake_api_key")
	if not k or not c.pancake_shop_id:
		frappe.throw("Chua dien khoa Pancake trong Vagabond Settings")

	ngay = getdate(ngay) if ngay else getdate()

	# Man hinh cua moi nhan vien tu goi ham nay lien tuc. Vua dong bo xong
	# trong vong GIAN_CACH_DONG_BO giay thi tra bang luon, khong goi lai
	# Pancake - vua nhanh vua khoi lam phien API cua nguoi ta.
	ma_doc = "KB-%s" % ngay
	if frappe.db.exists("Kiem Banh Ngay", ma_doc):
		luc = frappe.db.get_value("Kiem Banh Ngay", ma_doc, "dong_bo_luc")
		if luc and (now_datetime() - luc).total_seconds() < GIAN_CACH_DONG_BO:
			return bang(ngay)

	# Dang trong ky nghi sau khi bi Pancake tu choi: tra bang cu kem loi.
	con = _con_nghi(ngay)
	if con:
		return _bang_kem_loi(
			ngay,
			"Pancake vừa từ chối nên máy đang nghỉ %d giây rồi thử lại. "
			"Số dưới đây là của lần đồng bộ gần nhất." % con,
			con,
		)

	dau, cuoi = _khoang_unix(ngay)

	# Keo don. Pancake tu choi thi KHONG lam do ca man hinh: ghi nho de nghi
	# mot lat, roi tra ve bang cua lan dong bo gan nhat kem mot cau noi ro so
	# do la so cu. Sales van lam viec duoc, va van biet minh dang nhin so cu.
	#
	# Truoc 26/08/2026 cho nay nem thang ngoai le cua thu vien mang len man,
	# nen Sales doc duoc mot dong do dai loang ngoang co ca khoa API trong
	# do, va khong biet phai lam gi.
	try:
		giao_hom_nay = _keo_don(c, k, "estimate_delivery_date", dau, cuoi)
		tao_hom_nay = _keo_don(c, k, "inserted_at", dau, cuoi)
	except LoiPancake as e:
		pancake_nhip.ghi_hong(
			e.loi_nguoi_doc, nghi=(e.ma in (403, 408, 429) or e.ma >= 500)
		)
		frappe.log_error(_giau_khoa(frappe.get_traceback()), "kiem_banh: keo don Pancake")
		return _bang_kem_loi(ngay, e.loi_nguoi_doc, _con_nghi(ngay))
	pancake_nhip.ghi_ok()
	ma_tao_hom_nay = {o.get("id") for o in tao_hom_nay}

	# Chia ba ro (y Loan Anh 01/08):
	# - CHO CHOT: don con trang thai Moi (0) - sales dang tu van, giu cho mem.
	# - DA DAT / PHAT SINH: don DA CHOT (khac Moi), chia theo tao truoc hay
	#   tao trong ngay giao. Chot xong don tu nhay tu Cho chot sang day.
	moi_don = [o for o in giao_hom_nay if o.get("status") == 0]
	chot_don = [o for o in giao_hom_nay if o.get("status") != 0]
	ps_don = [o for o in chot_don if o.get("id") in ma_tao_hom_nay]
	dd_don = [o for o in chot_don if o.get("id") not in ma_tao_hom_nay]
	# Mo so TRUOC khi dem: phep dem can biet bang dang theo doi nhung ma nao,
	# de dem ca don cua dong bep them tay (Patechaud, banh le, BTP).
	from vagabond import giu_ton_web
	giu_ton_web.khoa()
	doc = _lay_hoac_tao(ngay)
	dang_theo_doi = ma_dang_theo_doi(doc)

	dem_dd, ten1, hinh1, _k1 = _dem_banh(dd_don, dang_theo_doi)
	dem_ps, ten2, hinh2, khach_ps = _dem_banh(ps_don, dang_theo_doi)
	dem_cho, ten3, hinh3, khach_cho = _dem_banh(moi_don, dang_theo_doi)
	if doc.tinh_trang == "Da chot":
		# v660: bảng đã chốt giữ nguyên số lúc chốt (trước đây nhịp này vẫn viết
		# lại Đã đặt, Phát sinh nên mở ngày cũ không còn là số lúc chốt). Đơn
		# phát sinh sau giờ chốt ghi riêng và trừ tiếp vào tồn đã chuyển. Cột
		# Chờ chốt là giữ chỗ mềm, vẫn đo lại: đơn Mới chốt xong sau giờ chốt
		# rời cột này sang Bán sau chốt, không bị trừ hai lần vào Bán được.
		pc = {ma: dem_dd.get(ma, 0) + dem_ps.get(ma, 0) for ma in set(dem_dd) | set(dem_ps)}
		khac, _mo_ta = _dem_don_khac(ngay, dang_theo_doi)
		doi_cho = False
		for d in doc.dong:
			n = dem_cho.get(d.ma_hang, 0)
			if n != int(d.cho_chot or 0):
				d.cho_chot = n
				d.ten_khach_cho = ", ".join(khach_cho.get(d.ma_hang, []))
				doi_cho = True
		doi = ghi_sau_chot(doc.dong, pc, khac, _giu_cho_bay_gio(ngay))
		doi_mua = _ghi_don_mua(doc, ngay, giao_hom_nay)
		doc.dong_bo_luc = now_datetime()
		if doi or doi_cho or doi_mua:
			doc.save(ignore_permissions=True)
		else:
			frappe.db.set_value("Kiem Banh Ngay", ma_doc, "dong_bo_luc", doc.dong_bo_luc, update_modified=False)
		chuyen_lai_ton(doc, doi)
		# v671: cùng luật đếm với nhánh dưới (Có thể bán trừ mọi đơn giao ngày đó).
		giu_ton_web.da_dem(ngay, [o.get("id") for o in giao_hom_nay])
		frappe.db.commit()
		return bang(ngay)
	ten1.update(ten2)
	ten1.update(ten3)
	hinh1.update(hinh2)
	hinh1.update(hinh3)

	# Don dong khong phai hang kiem banh (phi giao, phu kien) lot vao tu ban
	# truoc. Loc theo TIEN_TO_THEM_TAY chu KHONG phai TIEN_TO_MA:
	#
	# Bep them tay mot dong Patechaud vao bang, den lan dong bo sau (5 phut
	# mot lan, chay ngam) dong do bien mat khong dau vet - vi bo loc cu chi
	# giu BAWC/BAWS. Bep se tuong minh bam hut hoac may nuot mat so vua dem.
	# Cho bep THEM ma khong cho bang GIU thi tinh nang do khong ton tai.
	# Dòng gõ trên Desk có thể mang mã lạ. Chỉ dọn dòng trắng, không làm
	# mất số hoặc audit rồi khiến validate chặn cả ngày kiểm bánh.
	giu_la = [d for d in doc.dong
		if not str(d.ma_hang or "").upper().startswith(TIEN_TO_THEM_TAY)
		and not dong_duoc_xoa(d)]
	if giu_la:
		frappe.log_error(title="Kiểm bánh: giữ dòng mã cần đối chiếu",
			message="Ngày %s, mã: %s. Dòng có số hoặc dấu kiểm đếm nên được giữ lại."
			% (ngay, ", ".join(str(d.ma_hang or "") for d in giu_la)))
	doc.dong = [
		d for d in doc.dong
		if str(d.ma_hang or "").upper().startswith(TIEN_TO_THEM_TAY) or not dong_duoc_xoa(d)
	]
	co = {d.ma_hang: d for d in doc.dong}
	for ma in set(list(dem_dd) + list(dem_ps) + list(dem_cho)):
		if ma not in co:
			d = doc.append("dong", dong_moi(ma_hang=ma, ten_banh=ten1.get(ma, "")))
			co[ma] = d
		elif ten1.get(ma) and not co[ma].ten_banh:
			co[ma].ten_banh = ten1[ma]
	# Don kenh khac (Grab, Shopee, quay...) khong nam trong Pancake, dem
	# rieng tu hoa don ban ra. Chay o day de moi lan dong bo la so dung.
	_ghi_don_khac(doc, ngay)
	# Giữ chỗ của khách đặt bánh ổ. Nhịp đồng bộ phải đo lại cột này để TỰ
	# CHỮA nếu một lần hook phiếu đặt bị lỗi: không có dòng này thì một
	# hook hỏng là số giữ chỗ sai vĩnh viễn cho tới khi có người sờ tay.
	# Codex bắt ở PR #197.
	_ghi_giu_cho(doc, ngay)
	co = {d.ma_hang: d for d in doc.dong}

	for ma, d in co.items():
		d.da_dat = dem_dd.get(ma, 0)
		d.phat_sinh = dem_ps.get(ma, 0)
		d.cho_chot = dem_cho.get(ma, 0)
		d.ten_khach_ps = ", ".join(khach_ps.get(ma, []))
		d.ten_khach_cho = ", ".join(khach_cho.get(ma, []))
		# Anh moi ben Pancake phai de len anh cu. Truoc day chi nhan khi o
		# anh con trong nen doi anh ben Pancake xong web van anh cu
		# (Minh Vu bao 10/08/2026).
		if hinh1.get(ma) and hinh1[ma] != d.hinh:
			d.hinh = hinh1[ma]

	# Bu anh cho dong con thieu: don khong nhung anh thi tra danh muc.
	# Moi ma toi da mot lan moi 6 tieng (cache) de khoi goi Pancake vo ich
	# voi ma that su khong co anh; anh da luu thi khong bao gio tra lai.
	nho = frappe.cache()
	for ma, d in co.items():
		if d.hinh:
			continue
		khoa = "kb_tra_anh:%s" % ma
		if nho.get_value(khoa):
			continue
		nho.set_value(khoa, "1", expires_in_sec=6 * 3600)
		ten_p, anh_p = _tra_anh_ten(c, k, ma)
		if anh_p:
			d.hinh = anh_p
		if ten_p and not d.ten_banh:
			d.ten_banh = ten_p

	theo_doi = {str(x).upper() for x in dang_theo_doi}
	doc.don_trong_ngay = json.dumps(kiem_cuoi_ngay_thuan.don_cua_ngay(chot_don,
		lambda ma: ma.upper().startswith(TIEN_TO_MA) or ma.upper() in theo_doi, BO_QUA_TT))
	_ghi_don_mua(doc, ngay, giao_hom_nay)
	dat_chua_roi(doc)
	doc.dong_bo_luc = now_datetime()
	doc.save(ignore_permissions=True)
	# v671: hôm nay và ngày mai đều là nguồn số của web theo cột Có thể bán, cột
	# này trừ cả Đã đặt, Phát sinh lẫn Chờ chốt, nên mọi đơn giao ngày đó đã được
	# đếm (trước v671 ngày sau theo Đủ decor chỉ trừ Đã đặt).
	giu_ton_web.da_dem(ngay, [o.get("id") for o in giao_hom_nay])
	frappe.db.commit()
	return bang(ngay)




# Nguon don KHONG di qua Pancake: don ban tay cua sales (Grab, Shopee, Be,
# GreenSM, khach si) va don tinh tien tai quay. Don Pancake da duoc dem tu
# API o tren roi, dem lai o day la tru hai lan.
NGUON_PANCAKE = ("", "pancake")


def _dem_don_khac(ngay, dang_theo_doi=None):
	"""Dem banh da ban qua kenh khac Pancake trong ngay, tu hoa don ban ra.

	dang_theo_doi: tap ma da co tren bang, de dong bep them tay (Patechaud,
	banh le, BTP) cung duoc tru khi ban tai quay - giong het ly do o _dem_banh.

	Loan Anh 08/08/2026: khach dat gap qua Grab thi sales bam don tay ben
	Doanh thu Sales; truoc day phai tao them mot don Pancake gia chi de tru
	so tren bang kiem banh, thanh ra mot khach hai bill. Nay dem thang.

	Tra ve (dem, mo_ta): dem[ma hang] = so luong, mo_ta[ma hang] = danh sach
	"GrabFood #GF-441" de sales biet so do tu don nao ra.
	"""
	ngay = getdate(ngay)
	from vagabond import ngay_ban

	# vgb_huy 0: bill da huy khong con la hang ban ra nen khong duoc tru
	# so tren bang kiem banh, khong thi sales dem thieu banh trong kho.
	# Ngay: theo ngay ban tai quay, khong theo ngay ghi so (v573, Dễ báo
	# hàng tặng duyệt hôm sau bị trừ hai lần).
	sis = frappe.db.sql(
		"""select si.name, si.custom_nguon, si.custom_pancake_display_id
		from `tabSales Invoice` si
		where si.docstatus < 2 and ifnull(si.vgb_huy, 0) = 0
		  and """ + ngay_ban.dk_sql("si"),
		{"ngay": ngay},
		as_dict=True,
	)
	theo_ten = {}
	for si in sis:
		if str(si.custom_nguon or "").strip().lower() in NGUON_PANCAKE:
			continue
		theo_ten[si.name] = si
	if not theo_ten:
		return {}, {}

	dong = frappe.get_all(
		"Sales Invoice Item",
		filters={"parent": ["in", sorted(theo_ten)]},
		fields=["parent", "item_code", "qty"],
		limit_page_length=0,
	)
	dem, mo_ta = {}, {}
	theo_doi = {str(x).upper() for x in (dang_theo_doi or set())}
	for r in dong:
		ma = str(r.item_code or "").strip()
		if not ma.upper().startswith(TIEN_TO_MA) and ma.upper() not in theo_doi:
			continue
		sl = int(r.qty or 0)
		if sl <= 0:
			continue
		dem[ma] = dem.get(ma, 0) + sl
		si = theo_ten[r.parent]
		nhan = "%s%s" % (
			si.custom_nguon or "Kenh khac",
			" #" + str(si.custom_pancake_display_id) if si.custom_pancake_display_id else "",
		)
		if sl > 1:
			nhan += " (%d)" % sl
		ds = mo_ta.setdefault(ma, [])
		if nhan not in ds:
			ds.append(nhan)
	return dem, mo_ta


def _them_dong_thieu(doc, co, thieu):
	"""Thêm các mã chưa có dòng trên bảng, lấy tên và ảnh từ danh mục Hàng hoá.

	Dùng chung cho cột Kênh khác và cột Giữ chỗ. Trước đây chỉ cột Kênh khác
	có đường thêm dòng, nên một loại bánh mới chỉ có khách đặt trước mà chưa
	bán buổi nào thì không bao giờ hiện trên bảng, và số giữ chỗ của nó không
	trừ vào khả năng bán. Codex bắt ở PR #197.
	"""
	if not thieu:
		return
	ten_moi = {}
	for it in frappe.get_all(
		"Item",
		filters={"name": ["in", sorted(thieu)]},
		fields=["name", "item_name", "image"],
		limit_page_length=0,
	):
		ten_moi[it.name] = it
	for ma in thieu:
		x = ten_moi.get(ma) or {}
		anh = x.get("image") or ""
		d = doc.append(
			"dong",
			dong_moi(
				ma_hang=ma,
				ten_banh=x.get("item_name") or ma,
				hinh=anh if not str(anh).startswith("/private") else "",
			),
		)
		co[ma] = d


def _ghi_giu_cho(doc, ngay):
	"""Đo cột "Giữ chỗ" từ phiếu đặt bánh ổ. KHÔNG tự save.

	Ngày đã chốt số thì không đụng vào nữa, giống hệt cột Kênh khác: số của
	ngày đó đã khoá, tồn còn lại đã chạy sang ngày mai theo con số lúc chốt.

	Trả về None khi ĐỌC HỎNG, và khi đó không sửa một ô nào. Bản đầu ghi 0
	vào mọi dòng trong trường hợp này, tức là một trục trặc cơ sở dữ liệu
	vài giây sẽ nhả toàn bộ bánh đã giữ của khách ra bán tiếp. Codex bắt
	đúng ở PR #197.
	"""
	if doc.tinh_trang == "Da chot":
		return {}
	from vagabond import dat_banh

	try:
		dem = dat_banh.dem_giu_cho(ngay)
	except Exception:
		frappe.log_error(
			title="Vagabond: doc so giu cho that bai, giu nguyen so cu",
			message=frappe.get_traceback(),
		)
		return None
	co = {d.ma_hang: d for d in doc.dong}
	_them_dong_thieu(doc, co, [ma for ma in dem if ma not in co])
	for ma, d in co.items():
		d.giu_cho = int(dem.get(str(ma or "").upper()) or 0)
	return dem


def _ghi_don_khac(doc, ngay):
	"""Do cot "Kenh khac" vao mot ban ghi kiem banh. KHONG tu save.

	Ngay da chot so thi khong dung vao nua - so cua ngay do da khoa, ton
	con lai da chay sang ngay mai theo con so luc chot.
	"""
	if doc.tinh_trang == "Da chot":
		return {}
	dem, mo_ta = _dem_don_khac(ngay, ma_dang_theo_doi(doc))
	co = {d.ma_hang: d for d in doc.dong}
	_them_dong_thieu(doc, co, [ma for ma in dem if ma not in co])
	for ma, d in co.items():
		d.don_khac = dem.get(ma, 0)
		d.ten_khach_khac = ", ".join(mo_ta.get(ma, []))
	return dem


@frappe.whitelist()
def cap_nhat_don_khac(ngay=None):
	"""Do lai rieng cot "Kenh khac" cho mot ngay, khong dung den Pancake.

	Goi ngay sau khi sales bam xong mot don tay, de so tren man kiem banh
	tru lien chu khong doi lich 5 phut.
	"""
	ngay = getdate(ngay) if ngay else getdate()
	ma = "KB-%s" % ngay
	dem, _ = _dem_don_khac(ngay)
	if not frappe.db.exists("Kiem Banh Ngay", ma):
		if not dem:
			return {"ok": 1, "bo_qua": 1}
	doc = _lay_hoac_tao(ngay)
	if doc.tinh_trang == "Da chot":
		# v660: bán ở quầy, kênh khác sau giờ chốt ghi riêng và trừ tiếp vào tồn
		# đã chuyển; các cột lúc chốt giữ nguyên.
		# Hai bill bấm cùng lúc: giữ khoá bảng ngày đó TRƯỚC rồi mới đếm và đọc
		# lại bảng, để lượt sau thấy bill của lượt trước (sổ mẫu lỗi loại 1).
		frappe.db.sql("select name from `tabKiem Banh Ngay` where name = %s for update", (ma,))
		doc = frappe.get_doc("Kiem Banh Ngay", ma)
		# Codex #569 vòng 2: đếm theo ĐÚNG tập mã bảng đang theo dõi (một nguồn với
		# nhịp Pancake và _ghi_don_khac), không thì mã bếp thêm tay như Patechaud
		# bị bỏ khỏi phép đếm và số bán sau chốt nhịp nền vừa ghi bị xoá.
		dem, _ = _dem_don_khac(ngay, ma_dang_theo_doi(doc))
		doi = _luu_sau_chot(doc, None, dem)
		frappe.db.commit()
		return {"ok": 1, "da_chot": 1, "sau_chot": doi}
	_ghi_don_khac(doc, ngay)
	_ghi_giu_cho(doc, ngay)
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	return {"ok": 1, "ma_hang": len(dem)}


def cap_nhat_giu_cho(ngay=None):
	"""Đo lại riêng cột "Giữ chỗ" cho một ngày nhận.

	KHÔNG tự commit: hàm này chạy bên trong lượt lưu phiếu đặt của người
	dùng, commit ở giữa là cắt đôi giao dịch của họ. Khung tự commit khi
	lượt lưu xong.
	"""
	ngay = getdate(ngay) if ngay else getdate()
	ma = "KB-%s" % ngay
	if not frappe.db.exists("Kiem Banh Ngay", ma):
		from vagabond import dat_banh

		if not dat_banh.dem_giu_cho(ngay):
			return {"ok": 1, "bo_qua": 1}
	doc = _lay_hoac_tao(ngay)
	if doc.tinh_trang == "Da chot":
		return {"ok": 1, "da_chot": 1}
	if _ghi_giu_cho(doc, ngay) is None:
		return {"ok": 0, "doc_hong": 1}
	doc.save(ignore_permissions=True)
	return {"ok": 1}


def khi_doi_phieu_dat(doc, method=None):
	"""Hook Sales Order: phiếu đặt đổi thì đo lại cột Giữ chỗ.

	Codex bắt ở PR #197: bản đầu chỉ đo cột này bên trong đường của hoá
	đơn, mà không móc vào sự kiện nào của phiếu đặt. Nghĩa là lập một phiếu
	đặt hợp lệ xong, cột giữ chỗ vẫn bằng 0 cho tới khi tình cờ có một hoá
	đơn khác chạy qua, và bánh đã bán cho khách đặt vẫn hiện là bán được.

	Đo CẢ ngày cũ lẫn ngày mới, vì dời ngày nhận thì ngày cũ phải nhả số
	ra. Nuốt lỗi vì hook này chạy giữa lượt lưu của người dùng: bảng kiểm
	bánh sai một nhịp thì nhịp đồng bộ 5 phút chữa được, còn chặn không cho
	sales lưu phiếu đặt của khách thì không chữa được bằng gì.
	"""
	if doc.get("vgb_pc_id"):
		# v964: phiếu đặt sinh từ đơn Pancake không giữ chỗ (đơn Pancake đã đếm ở cột Đã đặt).
		return
	try:
		from vagabond import dat_banh

		cu = doc.get_doc_before_save() if hasattr(doc, "get_doc_before_save") else None
		ngay = dat_banh.gop_ngay(
			dat_banh.ngay_nhan_cua(doc), dat_banh.ngay_nhan_cua(cu)
		)
		for n in ngay:
			try:
				cap_nhat_giu_cho(n)
			except Exception:
				frappe.log_error(
					title="Vagabond: cap nhat giu cho mot ngay that bai",
					message=frappe.get_traceback(),
				)
	except Exception:
		frappe.log_error(
			title="Vagabond: hook phieu dat banh",
			message=frappe.get_traceback(),
		)


def khi_doi_hoa_don(doc, method=None):
	"""Hook Sales Invoice: huy hoac xoa hoa don thi tra so lai bang kiem banh.

	Do lai CA NGAY CU LAN NGAY MOI (sua 05/09/2026, Codex bat duoc o issue
	#195). Ban cu chi goi voi `doc.posting_date`, tuc ngay MOI. Ai doi ngay
	chung tu tu 20 sang 22 thi ngay 20 van tru mot cai banh cua to hoa don
	da khong con o do nua, va sales tu choi khach oan. Loi im lang: khong
	cau bao nao keu len, chi lo ra khi co nguoi ngoi doi tay hai bang.
	"""
	try:
		if str(doc.get("custom_nguon") or "").strip().lower() in NGUON_PANCAKE:
			return
		if not any(
			str(r.item_code or "").upper().startswith(TIEN_TO_MA) for r in (doc.get("items") or [])
		):
			return
		from vagabond.ngay_ban import cac_ngay_phai_do

		cu = (doc.get_doc_before_save() or {}) if hasattr(doc, "get_doc_before_save") else {}
		for ngay in cac_ngay_phai_do(
			(cu or {}).get("posting_date") if cu else None, doc.posting_date,
			doc.get("vgb_ngay_ban"),
		):
			cap_nhat_don_khac(ngay)
	except Exception:
		frappe.log_error(title="Vagabond: cap nhat kiem banh khi doi hoa don", message=frappe.get_traceback())


def dong_bo_tu_dong():
	"""Cho scheduler goi. Nuot loi de khong lam ban nhat ky he thong moi 5 phut."""
	try:
		dong_bo()
	except Exception:
		frappe.log_error(title="Vagabond: dong bo kiem banh loi", message=frappe.get_traceback())
	# v671: tab Đặt bánh trước của web lấy số theo phiếu NGÀY MAI, nên phiếu
	# ngày mai (nếu bếp đã mở) cũng phải đếm đơn Pancake mỗi nhịp, không chỉ khi
	# có người mở màn ngày mai. Chưa có phiếu thì không tự tạo.
	try:
		mai = add_days(getdate(), 1)
		if frappe.db.exists("Kiem Banh Ngay", "KB-%s" % mai):
			dong_bo(mai)
	except Exception:
		frappe.log_error(title="Vagabond: dong bo kiem banh ngay mai loi", message=frappe.get_traceback())


@frappe.whitelist()
def bang(ngay=None):
	"""Du lieu cho man hinh dien thoai."""
	ngay = getdate(ngay) if ngay else getdate()
	ma = "KB-%s" % ngay
	if not frappe.db.exists("Kiem Banh Ngay", ma):
		return {"ngay": str(ngay), "co_so": 0, "dong": [], "don_mua": []}
	from vagabond import kiem_cuoi_ngay

	doc = frappe.get_doc("Kiem Banh Ngay", ma)
	tat = tat_ban_web.bang([d.ma_hang for d in doc.dong], ngay)
	ten = _ten_nguoi_sx({d.get("sx_nguoi") for d in doc.dong if d.get("sx_nguoi")})
	co_dong = ma_dang_theo_doi(doc)
	return {
		"ngay": str(ngay),
		"co_so": 1,
		"tinh_trang": doc.tinh_trang,
		# v764: ô Bếp làm chỉ bên Sales sửa; màn ẩn bút chì theo cờ này.
		"sua_sx": int(quyen_kiem_banh.phien_sua_bep_lam()),
		"dong_bo_luc": str(doc.dong_bo_luc or ""),
		"chot_luc": str(doc.chot_luc or ""),
		# v1268: bánh mùa giao ngày này, chỉ để xem. co_dong: món đã có dòng trên bảng.
		"don_mua": [dict(m, co_dong=int(m["ma"] in co_dong)) for m in kiem_cuoi_ngay_thuan.doc_mua(getattr(doc, "don_mua", None))],
		"dong": [
			{
				"ma_hang": d.ma_hang, "ten_banh": d.ten_banh, "hinh": d.hinh or "",
				"ton_cu": d.ton_cu or 0, "nsx_cu": str(d.nsx_cu or ""),
				"ton_d2": d.ton_d2 or 0, "nsx_d2": str(d.nsx_d2 or ""),
				"ton_d1": d.ton_d1 or 0, "nsx_d1": str(d.nsx_d1 or ""),
				"sx": d.sx or 0, "huy": d.huy or 0, "da_dat": d.da_dat or 0,
				# v1200: kết quả đếm tủ; chưa đếm thì trống, số máy không lộ ra trước khi đếm.
				"dem": kiem_cuoi_ngay.ket_qua(True, d),
				# v653: ai sửa ô Bếp làm lần gần nhất, chữ ngắn "Hân 21:05".
				"sx_ai": ai_sua_sx(d, ten),
				"phat_sinh": d.phat_sinh or 0, "ten_khach_ps": d.ten_khach_ps or "",
				"cho_chot": d.cho_chot or 0, "ten_khach_cho": d.ten_khach_cho or "",
				"don_khac": d.don_khac or 0, "ten_khach_khac": d.ten_khach_khac or "",
				"co_the_ban": d.co_the_ban or 0,
				# v660: bánh bán sau giờ chốt (Pancake + kênh khác), đã trừ vào Bán được.
				"ban_sau_chot": int(d.get("sau_chot_pc") or 0) + int(d.get("sau_chot_khac") or 0),
				# Cong tac tam ngung ban tren web. Bay len man de nguoi bam
				# nhin thay ngay minh vua tat cai gi, va den bao gio ban lai.
				"tat_web": (tat.get(d.ma_hang) or {}).get("tat", 0),
				"tat_web_den": (tat.get(d.ma_hang) or {}).get("den_ngay", ""),
				# Nguồn từng ô tồn (#216): nhãn, số máy chuyển, ai đếm lúc nào.
				"nguon": _nguon_ton_cho_man(d),
				# Máy chủ quyết dòng có xoá được không; màn hình chỉ bày nút theo
				# khoá này, không tự suy từ số (Codex P1 vòng 4).
				"xoa_duoc": int(dong_duoc_xoa(d)),
			}
			for d in doc.dong
		],
	}


@frappe.whitelist()
def don_si(ngay=None):
	"""v770 (#704 đợt 2): nhóm Đơn sỉ theo ngày dưới bảng Kiểm bánh.

	v786: theo ngày LÀM Bếp xếp (mặc định trước ngày giao 1 ngày).
	Chờ xếp lịch để Bếp cân đối (không cộng); Đã chốt theo ngày làm, chỉ đơn
	đủ điều kiện (banh_si.tinh_vao_bep) mới cộng vào số phải làm và trừ vào Bán
	được qua cột Giữ chỗ. Không giá, không tiền, không số điện thoại."""
	if frappe.session.user == "Guest":
		frappe.throw("Đăng nhập để xem.", frappe.PermissionError)
	from vagabond import banh_si

	ngay = getdate(ngay) if ngay else getdate()
	return dict(banh_si.don_bep(ngay), ngay=str(ngay))


@frappe.whitelist(methods=["POST"])
def xep_ngay_lam_si(name, ngay):
	"""v786 (#704 đợt 3): nút Lưu ngày làm ở nhóm Đơn sỉ. Quyền, khoá đơn và
	kiểm ngày ở banh_si.xep_ngay_lam."""
	from vagabond import banh_si

	return banh_si.xep_ngay_lam(name, ngay)


def _ten_nguoi_sx(ds):
	"""{email: tên đầy đủ} cho dòng "ai sửa Bếp làm" (v653). Một câu đọc."""
	if not ds:
		return {}
	try:
		return {r.name: r.full_name for r in frappe.get_all("User", filters={"name": ["in", sorted(ds)]},
			fields=["name", "full_name"], limit_page_length=0, ignore_permissions=True)}
	except Exception:
		return {}


def ai_sua_sx(d, ten=None):
	"""Chữ ngắn dưới ô Bếp làm: "Hân 21:05" (tên đầy đủ, không hiện email;
	máy sửa thì "Máy"). THUẦN với `ten` là {email: tên}."""
	ai = d.get("sx_nguoi") if hasattr(d, "get") else None
	if not ai:
		return ""
	luc = str(d.get("sx_luc") or "")
	nguoi = (ten or {}).get(ai) or str(ai).split("@")[0]
	if ai == "Administrator":
		nguoi = "Máy"
	return (nguoi + " " + luc[11:16]).strip() if len(luc) >= 16 else nguoi


# Cot nguoi go tay. "huy" vao day tu 06/09/2026: cua hang go so banh hong,
# het han, roi vo, nem thu ngay tren bang nay (anh Viet chot huong A cua
# issue #216). Cac cot may dem thi khong ai sua duoc.
SUA_DUOC = {"ton_cu", "ton_d2", "ton_d1", "sx", "huy"}


@frappe.whitelist()
def luu_o(ngay, ma_hang, truong, gia_tri):
	"""Sua mot o tu dien thoai: ton dau (sales kiem tu) hoac san xuat (bep).

	Cac cot may dem (da dat, phat sinh, co the ban) KHONG sua duoc tu day -
	do la ca ly do phan he nay ton tai.
	"""
	if truong not in SUA_DUOC:
		frappe.throw("Cot nay may tu dem, khong sua tay duoc")
	if truong == "sx":
		# v764: chặn sớm ở cửa, lớp doctype chặn lại lần nữa cho Desk, API.
		quyen_kiem_banh.chan_neu_khong_duoc()
	chan_ngay_da_qua(ngay)
	doc = frappe.get_doc("Kiem Banh Ngay", "KB-%s" % getdate(ngay))
	if doc.tinh_trang == "Da chot":
		frappe.throw("Ngay nay da chot so, khong sua nua")
	for d in doc.dong:
		if d.ma_hang == ma_hang:
			so = doc_so_o(truong, gia_tri, ma_hang)
			if truong in O_TON:
				# Ô tồn người đếm: đánh dấu nguồn tay để chốt ngày hôm trước
				# (hay chốt lại) không đè mất. Đếm ra 0 cũng là số đếm. #216.
				ghi_dem_tay(d, truong, so, frappe.session.user, now_datetime())
			else:
				d.set(truong, so)
			da_dem = d.get("da_dem")
			# Cửa này đã tự ghi nguồn; báo cho lớp doctype khỏi đánh dấu lại.
			frappe.flags.vgb_ton_da_co_nguon = True
			try:
				doc.save()  # giu quyen that cua nguoi dang sua, de con vet ai sua gi
			finally:
				frappe.flags.vgb_ton_da_co_nguon = False
			frappe.db.commit()
			return {"ok": 1, "co_the_ban": d.co_the_ban, "dem_lai": 1 if da_dem and not d.get("da_dem") else 0}
	frappe.throw("Khong thay ma hang %s" % ma_hang)


def doc_so_o(truong, gia_tri, ma_hang=None):
	"""Đọc số người gõ cho một ô, theo đúng chính sách của TỪNG cột. THUẦN.

	Cột "huy" (Codex trên PR #218, vòng 4, 06/09/2026): kiểm GIÁ TRỊ GỐC
	trước khi ép kiểu, dùng CHUNG một quy tắc với lớp doctype
	(`KiemBanhNgay._doc_so_huy`): rỗng là 0, số nguyên không âm thì nhận,
	còn lại NÉM LỖI có kèm mã hàng. Bản trước `luu_o` làm `max(0, int(...))`
	nên 1.9 thành 1 và -0.5 thành 0 ngay ở cửa này, lớp doctype không bao
	giờ thấy giá trị gốc, và người gõ không được báo gì. Một quy tắc ở hai
	chỗ thì sớm muộn lệch nhau, nên cửa này gọi thẳng hàm của doctype chứ
	không chép lại (điều 18).

	Các cột khác (ton_cu, ton_d2, ton_d1, sx) GIỮ NGUYÊN cách đọc cũ
	`max(0, int(...))`. Codex dặn rõ: chỉ sửa trường huy, không tự đổi
	chính sách các cột khác khi chưa ai duyệt.
	"""
	if truong == "huy":
		from vagabond.vagabond.doctype.kiem_banh_ngay.kiem_banh_ngay import KiemBanhNgay

		return KiemBanhNgay._doc_so_huy(gia_tri, ma_hang)
	return max(0, int(gia_tri or 0))


@frappe.whitelist()
def them_dong(ngay, ma_hang):
	"""Bep them banh se lam hom nay ma chua co don nao."""
	chan_ngay_da_qua(ngay)
	c = cfg()
	k = key(c, "pancake_api_key")
	ma_hang = str(ma_hang or "").strip()
	if not ma_hang:
		frappe.throw("Thieu ma hang")
	if not _dang_ma_dung(ma_hang):
		frappe.throw(
			"Mã %s không đúng dạng. Bảng này nhận bánh ổ, bánh sỉ, bánh nướng, "
			"bánh lạnh, bánh khô, hộp bánh theo mùa và bán thành phẩm - mã phải "
			"bắt đầu bằng %s kèm 5 chữ số, ví dụ BAWC00098 hay BANU00065."
			% (ma_hang, ", ".join(TIEN_TO_THEM_TAY))
		)
	doc = _lay_hoac_tao(ngay)
	if any(d.ma_hang == ma_hang for d in doc.dong):
		frappe.throw("Mã này đã có trong bảng.")
	if not _co_that(c, k, ma_hang):
		frappe.throw(
			"Không tìm thấy mã %s ở cả Pancake lẫn danh mục Hàng hoá bên Next. "
			"Kiểm tra lại mã, hoặc tạo mã đó trước rồi thêm sau." % ma_hang
		)
	ten, anh = _tra_anh_ten(c, k, ma_hang)
	doc.append("dong", dong_moi(ma_hang=ma_hang, ten_banh=ten, hinh=anh))
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	return {"ok": 1, "ten_banh": ten}


SO_PHAI_RONG = (
	"ton_cu", "ton_d2", "ton_d1", "sx", "huy",
	"da_dat", "phat_sinh", "cho_chot", "don_khac", "giu_cho",
)


@frappe.whitelist()
def xoa_dong(ngay, ma_hang):
	"""Go mot dong go nham khoi bang - chi khi dong do trang tron.

	Han bao 03/08/2026 co hai dong rac trong so: BAWC00025 va mot dong ten
	dung "BAWC". Truoc day khong co duong nao go ra, phai vao Desk. Gio man
	hinh co dau x tren the nao chua co so nao.
	"""
	chan_ngay_da_qua(ngay)
	doc = frappe.get_doc("Kiem Banh Ngay", "KB-%s" % getdate(ngay))
	if doc.tinh_trang == "Da chot":
		frappe.throw("Ngày này đã chốt sổ, không xoá dòng được nữa")
	for d in doc.dong:
		if d.ma_hang != ma_hang:
			continue
		if not dong_duoc_xoa(d):
			frappe.throw("Mã %s đang có số hoặc dấu kiểm đếm. Giữ dòng để đối chiếu, không xoá được." % ma_hang)
		doc.remove(d)
		doc.save(ignore_permissions=True)
		frappe.db.commit()
		return {"ok": 1}
	frappe.throw("Khong thay ma hang %s" % ma_hang)


@frappe.whitelist()
def tat_ban_web_dat(ma_hang=None, tat=1, den_ngay=None):
	"""Bat hoac tat ban mot ma tren web, bam tu man Kiem banh.

	Chi la mot cua vao: phep that nam trong vagabond/tat_ban_web.py, dung
	chung voi man Kiem mua vu. Co cua rieng o day vi trang /kiem-banh goi API
	bang tien to `vagabond.kiem_banh.`, khong goi thang mo dun khac duoc.
	"""
	if den_ngay:
		chan_ngay_da_qua(den_ngay)
	return tat_ban_web.dat(ma_hang=ma_hang, tat=tat, den_ngay=den_ngay)


@frappe.whitelist()
def chot_ngay(ngay=None):
	"""Chot so cuoi ngay: so con lai chay sang ton dau ngay mai, theo lo cu truoc.

	Ban truoc lay hang cu truoc (dung nhu sales tu van clear hang ton), nen
	phep tru cung an vao lo cu truoc: ton_cu -> ton_d2 -> ton_d1 -> sx.
	Phan con du doi sang ngay mai lui mot bac tuoi.
	"""
	ngay = getdate(ngay) if ngay else getdate()
	doc = frappe.get_doc("Kiem Banh Ngay", "KB-%s" % ngay)
	if doc.tinh_trang == "Da chot":
		frappe.throw("Ngay %s da chot roi" % ngay)

	# Dong bo lan cuoi cho so moi nhat truoc khi khoa. Codex #546 vòng 4: hai
	# lần đều bị chen thì DỪNG (DongBoBiChen), không chốt trên số cũ.
	_dong_bo_thu_lai(ngay, chot=True)
	doc.reload()
	dat_chua_roi(doc)

	mai = _lay_hoac_tao(add_days(ngay, 1))
	co_mai = {d.ma_hang: d for d in mai.dong}

	for d in doc.dong:
		# Trừ lô hàng dùng SỐ RỜI TỦ: bánh huỷ cũng phải biến khỏi tồn ngày mai.
		so = chuyen_ton(d, ngay, so_roi_tu(d.da_dat, d.phat_sinh, d.don_khac, d.huy))
		m = co_mai.get(d.ma_hang)
		if not m:
			# Khong con gi va ngay mai chua co dong thi khong de dong trong.
			if not any(x[1] for x in so):
				continue
			m = mai.append("dong", dong_moi(ma_hang=d.ma_hang, ten_banh=d.ten_banh))
			co_mai[d.ma_hang] = m
		# Tung o theo NGUON cua no (#216): o may chuyen thi ghi de, ke ca ve 0
		# (truoc day con 0 la bo qua, so cu nam lai); o nguoi da dem thi giu,
		# chi ghi so may ben canh; o chua ro nguon ma co so thi giu de xac nhan.
		for o, n, nsx in so:
			ghi_o_chuyen(m, o, n, nsx)

	# Chốt là đường của MÁY: lớp doctype không được coi các ô vừa ghi là
	# người sửa tay (xem KiemBanhNgay._giu_nguon_ton).
	frappe.flags.vgb_ton_da_co_nguon = True
	try:
		mai.save(ignore_permissions=True)
	finally:
		frappe.flags.vgb_ton_da_co_nguon = False

	# v649 (Loan Anh đề xuất, anh Việt chọn A 11/11/2026): chốt sổ KHÔNG trừ
	# kho BTP nữa. Vỏ BTP và Đủ decor đã trừ ngay lúc bếp nhập ô Bếp làm (xem
	# btp.tru_vo_theo_sx, gọi từ KiemBanhNgay.on_update). Trước v649 chỗ này
	# trừ theo số BÁN RA lúc chốt; giữ lại thì mỗi cái bánh bị trừ hai lần.

	doc.tinh_trang = "Da chot"
	doc.chot_luc = now_datetime()
	doc.save(ignore_permissions=True)
	frappe.db.commit()
	return {"ok": 1, "ngay_mai": str(add_days(ngay, 1))}


def nha_giu_sau_chot(giu_luc_chot, giu_bay_gio, ban_khac_sau_chot):
	"""Số bánh GIỮ CHỖ lúc chốt mà sau chốt khách đã tới nhận và ra bill. THUẦN.

	Codex #569: bánh giữ chỗ đã trừ vào Bán được lúc chốt (cột Giữ chỗ khoá
	lại). Khách tới nhận sau chốt thì bill của họ vào Bán sau chốt, cùng một
	bánh bị trừ hai lần. Phần giữ chỗ đã nhả (số lúc chốt trừ số còn giữ bây
	giờ) được bù lại, nhưng không quá số bill sau chốt: phiếu giữ chỗ bị huỷ mà
	không ai mua thì bảng đã chốt giữ nguyên, không cộng lại.
	"""
	nha = max(0, int(giu_luc_chot or 0) - max(0, int(giu_bay_gio or 0)))
	return min(nha, max(0, int(ban_khac_sau_chot or 0)))


def ghi_sau_chot(dong, dem_pc=None, dem_khac=None, dem_giu=None):
	"""Ghi số bán sau chốt vào các dòng của bảng ĐÃ CHỐT. THUẦN với dòng get/set.

	dem_pc: {mã: đã đặt + phát sinh đếm lúc này} hoặc None nếu lượt này không
	đếm Pancake; dem_khac tương tự cho kênh khác; dem_giu: {mã: số còn giữ chỗ
	lúc này} hoặc None khi chưa đọc được (giữ nguyên ô bù). Các cột lúc chốt
	KHÔNG đổi. Trả tập mã có số bán sau chốt vừa đổi."""
	doi = set()
	for d in dong:
		ma = d.get("ma_hang")
		if dem_pc is not None:
			n = so_sau_chot(dem_pc.get(ma, 0), int(d.get("da_dat") or 0) + int(d.get("phat_sinh") or 0))
			if n != int(d.get("sau_chot_pc") or 0):
				d.set("sau_chot_pc", n)
				doi.add(ma)
		if dem_khac is not None:
			n = so_sau_chot(dem_khac.get(ma, 0), d.get("don_khac"))
			if n != int(d.get("sau_chot_khac") or 0):
				d.set("sau_chot_khac", n)
				doi.add(ma)
		if dem_giu is not None:
			n = nha_giu_sau_chot(d.get("giu_cho"), dem_giu.get(str(ma or "").upper(), 0), d.get("sau_chot_khac"))
			if n != int(d.get("sau_chot_nha_giu") or 0):
				d.set("sau_chot_nha_giu", n)
				doi.add(ma)
	return doi


def _giu_cho_bay_gio(ngay):
	"""{mã: số còn giữ chỗ lúc này} của một ngày, None khi đọc hỏng (khi đó
	không đụng ô bù giữ chỗ, giống _ghi_giu_cho)."""
	from vagabond import dat_banh

	try:
		return {str(k or "").upper(): int(v or 0) for k, v in (dat_banh.dem_giu_cho(ngay) or {}).items()}
	except Exception:
		frappe.log_error(title="Vagabond: doc so giu cho that bai, giu nguyen so cu", message=frappe.get_traceback())
		return None


def chuyen_lai_ton(doc, ma_doi):
	"""v660 (anh Việt chọn 15/11/2026): bánh bán sau giờ chốt thì máy tự trừ
	tiếp vào tồn đã chuyển sang ngày mai.

	Chỉ ghi các mã có số bán sau chốt vừa đổi, đúng một nguồn với chốt ngày
	(chuyen_ton, ghi_o_chuyen): ô người đã đếm tay thì giữ, chỉ ghi số máy bên
	cạnh. Ngày mai đã chốt hoặc chưa có bảng thì thôi. Ghi số tuyệt đối nên
	chạy lại bao nhiêu lần cũng ra một kết quả.
	"""
	# Luôn xét cả các mã ĐANG có bán sau chốt, không chỉ mã vừa đổi ở lượt này:
	# lượt trước ghi được số bán sau chốt mà chưa kịp sửa tồn hôm sau (bảng hôm
	# sau đang có người lưu) thì lượt này tự chữa.
	ma_doi = set(ma_doi or ()) | {d.ma_hang for d in doc.dong
		if int(d.get("sau_chot_pc") or 0) or int(d.get("sau_chot_khac") or 0)}
	if not ma_doi:
		return 0
	ngay = getdate(doc.ngay)
	ma_mai = "KB-%s" % add_days(ngay, 1)
	if not frappe.db.exists("Kiem Banh Ngay", ma_mai):
		return 0
	mai = frappe.get_doc("Kiem Banh Ngay", ma_mai)
	if mai.tinh_trang == "Da chot":
		return 0
	co_mai = {d.ma_hang: d for d in mai.dong}
	n = 0
	for d in doc.dong:
		if d.ma_hang not in ma_doi:
			continue
		so = chuyen_ton(d, ngay, roi_tu_ca_sau_chot(d))
		m = co_mai.get(d.ma_hang)
		if not m:
			if not any(x[1] for x in so):
				continue
			m = mai.append("dong", dong_moi(ma_hang=d.ma_hang, ten_banh=d.ten_banh))
			co_mai[d.ma_hang] = m
		# Chỉ đếm là đổi khi số máy chuyển khác số đang ghi: lượt không đổi gì thì
		# không lưu lại bảng hôm sau (khỏi chen vào người đang nhập).
		khac = any(int(m.get("may_chuyen_" + o) or 0) != int(sl or 0) for o, sl, _nsx in so)
		for o, sl, nsx in so:
			ghi_o_chuyen(m, o, sl, nsx)
		n += 1 if khac else 0
	if n:
		frappe.flags.vgb_ton_da_co_nguon = True
		try:
			mai.save(ignore_permissions=True)
		finally:
			frappe.flags.vgb_ton_da_co_nguon = False
	return n


def _luu_sau_chot(doc, dem_pc=None, dem_khac=None):
	"""Bảng đã chốt: chỉ ghi số bán sau chốt rồi chuyển lại tồn. Trả số mã đổi."""
	doi = ghi_sau_chot(doc.dong, dem_pc, dem_khac, _giu_cho_bay_gio(doc.ngay))
	if doi:
		doc.save(ignore_permissions=True)
	chuyen_lai_ton(doc, doi)
	return len(doi)


RE_SIZE = re.compile(r"^(.*?)[,\s]*\bsize\b\s*(\d+)\s*cm\b.*$", re.IGNORECASE)
# Ten ben Next deu bat dau bang "Banh O ..."; trang ban hang goi ten ngan.
RE_TIEN_TO = re.compile(r"^b[áa]nh\s+[ổo]\s+", re.IGNORECASE)


def _tach_ten_size(ten):
	"""Bánh Ổ Kankin, size 12cm  ->  ("Kankin", 12).

	Ten khong co size thi tra size 0, trang ban hang tu hieu la banh mot co.
	"""
	t = str(ten or "").strip()
	m = RE_SIZE.match(t)
	if not m:
		return RE_TIEN_TO.sub("", t).strip(), 0
	goc = (m.group(1) or "").replace(",", " ").strip()
	return RE_TIEN_TO.sub("", goc).strip(), int(m.group(2))


# Anh va mo ta tren web phai bam theo danh muc Pancake. Sales thay anh
# hay sua mo ta ben do thi web doi theo trong vong nua tieng (Minh Vu bao
# 10/08/2026: anh banh Hannari doi roi ma web van anh cu).
CACHE_SP_GIAY = 1800
CACHE_SP_LOI_GIAY = 600
# v1103: quá nửa tiếng thì khách vẫn nhận bản đang nhớ ngay, việc nền hỏi lại Pancake. Trước đây
# hết nửa tiếng là mất bản nhớ của mọi món cùng lúc, và người mở trang đầu tiên phải chờ hỏi
# Pancake từng món một (27/12/2026: cứ 30 phút một khách chờ 2 tới 4 giây).
GIU_SP_GIAY = 86400
KHOA_SP_CHO = "vgb_sp_cho_hoi_lai"
KHOA_SP_DANG = "vgb_sp_dang_hoi_lai"
GIAY_KHOA_SP = 300


def _sach_html(s):
	"""Mo ta Pancake la HTML. Doi <br>, </p>, <li> thanh xuong dong roi bo
	het the, de web hien duoc thanh tung dong tang huong lop vi."""
	s = str(s or "")
	if not s:
		return ""
	s = re.sub(r"(?i)<\s*br\s*/?>", "\n", s)
	s = re.sub(r"(?i)</\s*(p|div|li|tr|h[1-6])\s*>", "\n", s)
	s = re.sub(r"(?i)<\s*li[^>]*>", "\n", s)
	s = re.sub(r"<[^>]+>", " ", s)
	s = (
		s.replace("&nbsp;", " ").replace("&amp;", "&").replace("&lt;", "<")
		.replace("&gt;", ">").replace("&quot;", '"').replace("&#39;", "'")
	)
	dong = [re.sub(r"[ \t]+", " ", d).strip() for d in s.split("\n")]
	return "\n".join([d for d in dong if d])


def _mo_ta_san_pham(c, k, sp_id):
	"""Mo ta cua mot SAN PHAM ben Pancake theo id.

	Endpoint bien the chi tra ban rut gon nen phai hoi rieng trang san pham
	moi lay duoc mo ta sales viet.
	"""
	if not sp_id:
		return ""
	try:
		r = _mang().get(
			"%s/shops/%s/products/%s" % (PANCAKE, c.pancake_shop_id, sp_id),
			params={"api_key": k},
			timeout=TIMEOUT,
		)
		d = (r.json() or {})
		d = d.get("data") if isinstance(d.get("data"), dict) else d
		for truong in (
			"description", "note_product", "note", "content", "detail", "summary",
		):
			gt = _sach_html(d.get(truong) or "")
			if gt:
				return gt
	except Exception:
		pass
	return ""


def _giai_nho_sp(hit):
	"""Chuỗi trong bộ nhớ đệm -> dict, không đọc được thì None. THUẦN."""
	if hit is None:
		return None
	try:
		return json.loads(hit) if isinstance(hit, str) else hit
	except Exception:
		return None


def _doc_thang_sp(redis, khoa):
	"""Bản nhớ đang nằm trong Redis, bỏ qua bản nhớ riêng của lượt đang chạy (frappe.local.cache)."""
	tho = redis.get(khoa)
	return _giai_nho_sp(pickle.loads(tho)) if tho else None


def _ghi_nho_sp(ma, moi, ttl, duoc_ghi):
	"""So rồi ghi bản nhớ của một mã trong MỘT thao tác Redis: `duoc_ghi(bản đang có)` đúng mới ghi,
	và có người ghi hay xoá chen vào giữa thì Redis bỏ lượt ghi này, đọc lại rồi xét lại. Mọi chỗ ghi
	bản nhớ đi qua đây (Codex #1089). Trả True khi đã ghi."""
	for _lan in range(3):
		try:
			kho = frappe.cache()
			khoa = kho.make_key("vgb:sp:" + str(ma))
			with kho.pipeline() as ong:
				ong.watch(khoa)
				if not duoc_ghi(_doc_thang_sp(ong, khoa)):
					return False
				chu = json.dumps(moi)
				ong.multi()
				ong.set(khoa, pickle.dumps(chu), ex=ttl)
				ong.execute()
			frappe.local.cache[khoa] = chu
			return True
		except Exception:
			continue
	return False


def _hoi_sp_pancake(c, k, ma):
	"""Hỏi thẳng Pancake ảnh và mô tả của một mã. Pancake lỗi hay quá giờ thì ném lỗi."""
	ra = {"anhs": [], "mo_ta": "", "khoa_bt": [], "khoa_sp": []}
	r = _mang().get(
		"%s/shops/%s/products/variations" % (PANCAKE, c.pancake_shop_id),
		params={"api_key": k, "search": ma, "page_size": 5},
		timeout=TIMEOUT,
	)
	ds = (r.json() or {}).get("data")
	if not isinstance(ds, list):
		# Hết lượt gọi hay sai khoá: Pancake vẫn trả JSON nhưng không có danh sách. Coi là lỗi,
		# đừng nhớ thành "món này không có ảnh".
		raise ValueError("Pancake không trả danh sách sản phẩm")
	for v in ds:
		if str(v.get("display_id") or "").strip().lower() != str(ma).lower():
			continue
		sp = v.get("product") or {}
		ra["khoa_bt"] = sorted(list(v.keys()))
		ra["khoa_sp"] = sorted(list(sp.keys()))
		for u in (v.get("images") or []) + (sp.get("images") or []):
			u = str(u or "").strip()
			if u and u not in ra["anhs"]:
				ra["anhs"].append(u)
		ra["mo_ta"] = _sach_html(
			sp.get("description")
			or v.get("description")
			or sp.get("note_product")
			or sp.get("note")
			or ""
		)
		# API bien the tra ban RUT GON cua san pham, thuong khong kem mo
		# ta. Chua co mo ta thi hoi thang trang san pham (Minh Vu bao
		# 10/08/2026: sua mo ta ben Pancake ma web khong doi).
		if not ra["mo_ta"]:
			ra["mo_ta"] = _mo_ta_san_pham(c, k, sp.get("id") or v.get("product_id"))
		break
	ra["anhs"] = ra["anhs"][:5]
	return ra


def _sp_pancake(c, k, ma):
	"""Anh + mo ta cua mot ma ben Pancake. Tra {"anhs": [...], "mo_ta": "..."}.

	Trang dat banh co day 5 o anh (anh chinh, can canh, mat cat, chi tiet,
	dong goi) va khoi mo ta - tat ca lay tu danh muc Pancake, sales sua ben
	do la web tu doi, khong phai sua ma. Nho cache vi ham nay chay trong
	endpoint khach vang lai goi; ban nho qua nua tieng thi van tra ngay va
	xep viec nen hoi lai (v1103).
	"""
	hit = _giai_nho_sp(cache_get("vgb:sp:" + str(ma)))
	if hit is not None:
		if hit.get("luc") and time.time() - hit["luc"] > CACHE_SP_GIAY:
			_xep_hoi_lai_sp(ma)
		return hit
	luc = time.time()

	def chua_co_ban_moi_hon(nay):
		return not nay or (nay.get("luc") or 0) <= luc
	try:
		ra = _hoi_sp_pancake(c, k, ma)
	except Exception:
		# v912: Pancake lỗi hay quá giờ (TIMEOUT 12 giây) thì nhớ "chưa có" 10 phút. Trước
		# đây không nhớ gì, nên mỗi lượt tính tab In store lại hỏi Pancake và chờ hết giờ.
		loi = {"anhs": [], "mo_ta": ""}
		_ghi_nho_sp(ma, loi, CACHE_SP_LOI_GIAY, lambda nay: not (nay or {}).get("luc"))
		return loi
	ra["luc"] = luc
	_ghi_nho_sp(ma, ra, GIU_SP_GIAY, chua_co_ban_moi_hon)
	return ra


def _xep_hoi_lai_sp(ma):
	"""Ghi mã vào danh sách chờ và xếp MỘT việc nền cho cả danh sách. Không xếp được thì thôi:
	khách vẫn có bản đang nhớ, lượt đọc sau thử lại."""
	try:
		c = frappe.cache()
		c.sadd(KHOA_SP_CHO, str(ma))
		if c.set(c.make_key(KHOA_SP_DANG), 1, nx=True, ex=GIAY_KHOA_SP):
			frappe.enqueue("vagabond.kiem_banh.hoi_lai_sp_nen", queue="short", timeout=GIAY_KHOA_SP)
	except Exception:
		pass


def hoi_lai_sp_nen():
	"""Việc nền: hỏi lại Pancake từng mã trong danh sách chờ."""
	kho = frappe.cache()
	c = cfg()
	k = key(c, "pancake_api_key")
	het_gio = time.time() + GIAY_KHOA_SP - 60
	try:
		while time.time() < het_gio:
			ma = kho.spop(KHOA_SP_CHO)
			if not ma:
				break
			if k and c.pancake_shop_id:
				_hoi_lai_mot_sp(c, k, ma.decode() if isinstance(ma, bytes) else str(ma))
	finally:
		kho.delete_value(KHOA_SP_DANG)


def _hoi_lai_mot_sp(c, k, ma):
	"""Thay bản nhớ của một mã. Pancake lỗi thì GIỮ ảnh đang có, 10 phút sau mới hỏi lại. Bản nhớ
	đã bị xoá hay thay trong lúc hỏi (người bấm lấy bản mới) thì không ghi đè."""
	kho = frappe.cache()
	cu = _doc_thang_sp(kho, kho.make_key("vgb:sp:" + str(ma)))
	if not cu or not cu.get("luc") or time.time() - cu["luc"] <= CACHE_SP_GIAY:
		return
	luc = time.time()
	try:
		moi = _hoi_sp_pancake(c, k, ma)
		moi["luc"] = luc
	except Exception:
		moi = dict(cu, luc=luc - CACHE_SP_GIAY + CACHE_SP_LOI_GIAY)
	_ghi_nho_sp(ma, moi, GIU_SP_GIAY, lambda nay: bool(nay) and nay.get("luc") == cu["luc"])


def _anh_pancake(c, k, ma):
	"""Danh sach anh cua mot ma - giu ten cu cho cac cho dang goi."""
	return (_sp_pancake(c, k, ma) or {}).get("anhs") or []


@frappe.whitelist()
def tra_sp_pancake(ma=None, moi=0, soi=0):
	"""Xem Pancake dang giu anh va mo ta gi cho mot ma hang.

	Dung khi trang dat banh hien sai anh hay sai mo ta: goi ham nay ra la
	biet ngay loi o Pancake (sales chua sua) hay o he thong minh. Truyen
	moi=1 de bo qua bo nho dem, hoi thang Pancake.
	"""
	if frappe.session.user == "Guest":
		frappe.throw("Cần đăng nhập.")
	ma = (ma or "").strip()
	if not ma:
		frappe.throw("Thiếu mã hàng.")
	c = cfg()
	k = key(c, "pancake_api_key")
	if not (k and c.pancake_shop_id):
		frappe.throw("Chưa điền khoá Pancake trong Vagabond Settings.")
	if frappe.utils.cint(moi):
		try:
			frappe.cache().delete_value("vgb:sp:" + ma)
		except Exception:
			pass
	sp = _sp_pancake(c, k, ma) or {}
	dong = [d for d in (sp.get("mo_ta") or "").split("\n") if d.strip()]
	return {
		"ma": ma,
		"anhs": sp.get("anhs") or [],
		"mo_ta": dong[0] if dong else "",
		"tang": dong[1:][:12],
		"khoa_bien_the": sp.get("khoa_bt") or [],
		"khoa_san_pham": sp.get("khoa_sp") or [],
		"soi": _soi_pancake(c, k, ma) if frappe.utils.cint(soi) else {},
	}


def _soi_pancake(c, k, ma):
	"""Do het cac truong CHU cua mot ma ben Pancake ra de tim xem mo ta nam o
	dau. Chi dung khi go loi, khong goi trong luong chay thuong."""
	def chu(d, tien):
		ra = {}
		for k2, v2 in (d or {}).items():
			if isinstance(v2, str) and v2.strip():
				ra[tien + k2] = v2.strip()[:400]
		return ra
	ra = {}
	try:
		r = _mang().get(
			"%s/shops/%s/products/variations" % (PANCAKE, c.pancake_shop_id),
			params={"api_key": k, "search": ma, "page_size": 5},
			timeout=TIMEOUT,
		)
		for v in (r.json() or {}).get("data") or []:
			if str(v.get("display_id") or "").strip().lower() != str(ma).lower():
				continue
			sp = v.get("product") or {}
			ra.update(chu(v, "bt."))
			ra.update(chu(sp, "sp."))
			sp_id = sp.get("id") or v.get("product_id")
			ra["_sp_id"] = str(sp_id or "")
			if sp_id:
				r2 = _mang().get(
					"%s/shops/%s/products/%s" % (PANCAKE, c.pancake_shop_id, sp_id),
					params={"api_key": k},
					timeout=TIMEOUT,
				)
				ra["_http"] = str(r2.status_code)
				d2 = (r2.json() or {})
				d2 = d2.get("data") if isinstance(d2.get("data"), dict) else d2
				ra.update(chu(d2, "ep."))
				ra["_khoa_ep"] = ", ".join(sorted(list((d2 or {}).keys())))
			break
	except Exception:
		# Giau khoa: o chan doan nay in thang ra man hinh cho nguoi dung xem.
		ra["_loi"] = _giau_khoa(frappe.get_traceback()[-400:])
	return ra


@frappe.whitelist(allow_guest=True)
def co_the_ban_hom_nay():
	"""Trang đặt bánh gọi mỗi phút trên mọi trình duyệt đang mở: kết quả giống
	nhau cho mọi khách nên đệm 30 giây cho cả site (v693, sự cố hết trần thời
	gian máy chủ 25/11/2026, xem bo_dem_web)."""
	from vagabond.bo_dem_web import qua_bo_dem

	return qua_bo_dem("co_the_ban_hom_nay", _co_the_ban_hom_nay_tinh)


def _co_the_ban_hom_nay_tinh():
	"""Cho trang dat banh order.thevagabondpatisserie.com.

	Truoc 06/08/2026 ham nay chi tra cap ma - so luong, con ten, anh, gia thi
	trang ban hang giu cung trong bien CAKES. Hau qua do that: hom 06/08 tu co
	4 ma con ban (6 banh) nhung web chi hien duoc 1 ma, vi 3 ma kia khong nam
	trong CAKES. Rieng Roman De La Rose trong CAKES con mang ma tu bia
	BAWC00901-903 - ma khong ton tai o dau ca, nen mai mai khong bao gio khop.

	Nay tra ve luon ten - gia - anh, de bat ky ma nao bep them tay o man kiem
	banh (khach bom hang, bep du do) cung tu len web, khong phai sua code.
	"""
	ngay = getdate()
	ma = "KB-%s" % ngay
	chi_hien = _web_chi_hien()
	rong = {"ngay": str(ngay), "banh": {}, "mon": [], "nhom": [], "dat_truoc": _dat_truoc_theo_decor(), "chi_hien": chi_hien,
		"dac_biet": _mon_dac_biet()}
	if not frappe.db.exists("Kiem Banh Ngay", ma):
		return rong
	doc = frappe.get_doc("Kiem Banh Ngay", ma)
	# v719 (Loan Anh báo 04/12/2026): số trên thẻ trừ luôn suất các đơn web đang
	# giữ mà nhịp đếm chưa có, cùng phép với bước gửi đơn (giu_ton_web).
	con_hn = dict(zip(map(id, doc.dong), con_tung_dong(doc.dong, ngay)))
	# Trang nay ban LE. Ma BAWS la banh si, chi bep va sales nam voi nhau
	# ben man kiem banh, khong duoc bay len web (anh Viet 10/08/2026).
	dong = [
		d for d in doc.dong
		if con_hn[id(d)] > 0
		and not str(d.ma_hang or "").upper().startswith("BAWS")
	]
	# Cong tac tay: con ton ma van phai tat, vi mot ly do bat kha khang nao do
	# ma may khong biet duoc (anh Viet 27/08/2026). Loc SAU phep dem chu khong
	# truoc: bang kiem banh van phai hien du so that cho bep va sales, chi rieng
	# WEB la khong bay ma do.
	tat = tat_ban_web.bang([d.ma_hang for d in dong], ngay)
	dong = [d for d in dong if not (tat.get(d.ma_hang) or {}).get("tat")]
	if not dong:
		return rong

	ds = frappe.get_all(
		"Item",
		filters={"item_code": ["in", [d.ma_hang for d in dong]]},
		fields=TRUONG_LEN_WEB,
		limit_page_length=0,
	)
	it = {x["item_code"]: x for x in ds}
	# v606: cùng một luật với tab Đặt bánh trước (duoc_len_web).
	dong = [d for d in dong if duoc_len_web(it.get(d.ma_hang), tat)]
	if not dong:
		return rong

	mon = []
	for d in dong:
		x = it.get(d.ma_hang) or {}
		ten_day = x.get("item_name") or d.ten_banh or d.ma_hang
		goc, cm = _tach_ten_size(ten_day)
		# #367: anh ho so mon ERP truoc, anh luu trong dong (chup tu don
		# Pancake) sau. Mot ham chon cho moi nhanh, xem vagabond/anh_web.py.
		anh = chon_anh(x.get("image"), (), d.hinh, ma_hang=d.ma_hang)[0]
		mon.append(
			{
				"ma": d.ma_hang,
				"ten": goc,
				"ten_day": ten_day,
				"cm": cm,
				"gia": int(x.get("standard_rate") or 0),
				"anh": anh,
				"con": con_hn[id(d)],
				"_anh_erp": x.get("image") or "",
				"_anh_dong": d.hinh or "",
			}
		)

	# Gom cac size cua cung mot banh lai cho web khoi phai tu doan.
	nhom, thu_tu = {}, []
	for m in mon:
		k = m["ten"].lower()
		if k not in nhom:
			nhom[k] = {"ten": m["ten"], "anh": "", "anhs": [], "sizes": []}
			thu_tu.append(k)
		g = nhom[k]
		g["sizes"].append({
			"ma": m["ma"], "cm": m["cm"], "gia": m["gia"], "con": m["con"],
			"_anh_erp": m.pop("_anh_erp"), "_anh_dong": m.pop("_anh_dong"),
		})
	for k in nhom:
		nhom[k]["sizes"].sort(key=lambda s: (s["cm"] or 999))

	ds_nhom = _anh_noi_dung_web([nhom[k] for k in thu_tu])
	# v644: bánh khách chưa được thấy (chưa đưa lên web, Chờ ảnh, Đã ẩn) bỏ
	# khỏi CẢ bảng số và danh sách món, không chỉ khỏi nhóm: trang Vue dựng
	# thẻ từ danh mục sẵn có theo số tồn của từng mã.
	con = {s["ma"]: g["anh"] for g in ds_nhom for s in g["sizes"]}
	mon = [dict(m, anh=con[m["ma"]]) for m in mon if m["ma"] in con]

	return {
		"ngay": str(ngay),
		"banh": {d.ma_hang: con_hn[id(d)] for d in dong if d.ma_hang in con},
		"mon": mon,
		"nhom": ds_nhom,
		"dat_truoc": _dat_truoc_theo_decor(),
		"chi_hien": chi_hien,
		"dac_biet": rong["dac_biet"],
	}


def _mon_dac_biet():
	"""v671 (Minh Vũ 18/11/2026): món của đợt "Đặc biệt tuần này" khách đang
	thấy, theo ĐỢT chứ không theo tồn tủ hay ô Đủ decor (dac_biet_tuan.nhom_cua_dot).
	Cùng luật mã được bán trên web với hai tab kia (duoc_len_web). Danh sách
	này KHÔNG vào bảng số của tab Có sẵn hôm nay hay Đặt bánh trước: món chỉ
	làm cho đợt không lọt sang hai tab đó. Đọc hỏng thì ghi lỗi, trả rỗng,
	không làm hỏng hai tab kia."""
	from vagabond import banh_web
	from vagabond import dac_biet_tuan as dbt

	try:
		dot = dbt.dot_cong_khai()
		khoa = [m["khoa"] for m in (dot or {}).get("mon_dt") or []]
		if not khoa:
			return []
		the = frappe.get_all(banh_web.DT, filters={"khoa": ["in", khoa]},
			fields=["khoa", "ten", "trang_thai", "anh", "mo_ta", "tang", "di_ung", "bao_quan", "ma_hang"],
			limit_page_length=0, ignore_permissions=True)
		the_ds = [{"khoa": t.khoa, "ten": t.ten, "trang_thai": t.trang_thai,
			"anhs": [x["url"] for x in banh_web.doc_anh(t.anh)][:banh_web.SO_ANH_TOI_DA],
			"mo_ta": banh_web.tach_dong(t.mo_ta), "tang": banh_web.tach_dong(t.tang, banh_web.SO_TANG_TOI_DA),
			"di_ung": banh_web.tach_dong(t.get("di_ung")), "bao_quan": banh_web.tach_dong(t.get("bao_quan")),
			"ma": banh_web.tach_dong(t.ma_hang)} for t in the]
		ma = sorted({m for t in the_ds for m in t["ma"]
			if not str(m or "").upper().startswith("BAWS")})
		if not ma:
			return []
		it = frappe.get_all("Item", filters={"item_code": ["in", ma]}, fields=TRUONG_LEN_WEB,
			limit_page_length=0, ignore_permissions=True)
		tat = tat_ban_web.bang(ma, getdate())
		gia_ma = {x["item_code"]: {"cm": _tach_ten_size(x.get("item_name"))[1], "gia": int(x.get("standard_rate") or 0)}
			for x in it if duoc_len_web(x, tat)}
		return dbt.nhom_cua_dot(dot, the_ds, gia_ma)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "Vagabond: không đọc được món Đặc biệt tuần này")
		return []


def _web_chi_hien():
	"""v644, Codex PR #547: 1 khi bảng Bánh trên web đang dùng. Trang Vue khi
	đó chỉ hiện bánh máy chủ trả về, kể cả khi danh sách rỗng."""
	from vagabond import banh_web

	return 1 if banh_web.dang_dung() else 0


def _anh_noi_dung_web(ds_nhom):
	"""v644: ảnh, mô tả, tầng hương vị và việc hiện hay ẩn của từng bánh lấy
	từ bảng Bánh trên web (banh_web.py, Marketing sửa ở trình biên tập). Bảng
	chưa dùng (chưa gieo) thì chạy đường cũ _bo_anh_mo_ta, không ẩn bánh nào."""
	from vagabond import banh_web

	ra = banh_web.ap_cho_web(ds_nhom)
	if ra is None:
		_bo_anh_mo_ta(ds_nhom)
		return ds_nhom
	return ra


def _bo_anh_mo_ta(ds_nhom):
	"""Bo anh, mo ta va tang huong lop vi cho tung nhom banh.

	Mo ta o Pancake nam trong truong note_product: dong dau la gioi thieu,
	cac dong sau la tang huong lop vi. Sales sua ben Pancake la web doi
	theo trong nua tieng (Minh Vu bao 10/08/2026). Dung chung cho ca tab
	banh trong ngay lan tab dat banh truoc - truoc day chi tab trong ngay
	co anh va mo ta, tab dat truoc thi khong.

	ANH (#367, 25/09/2026): truoc day ham nay de anh Pancake len anh ho so
	mon ERP, va thoat som khi chua dien khoa Pancake nen nhom khong anh nao
	ra o den. Nay thu tu do `anh_web.chon_anh` quyet: ERP, Pancake, anh luu
	trong dong, anh nen. Moi size mang san `_anh_erp` va `_anh_dong`; ham nay
	boc hai khoa rieng do ra truoc khi tra cho khach.
	"""
	c = cfg()
	khoa = key(c, "pancake_api_key")
	co_pancake = bool(khoa and c.pancake_shop_id)
	for g in ds_nhom or []:
		anhs, mo_ta = [], ""
		sizes = g.get("sizes") or []
		anh_erp = [s.pop("_anh_erp", "") for s in sizes]
		anh_dong = [s.pop("_anh_dong", "") for s in sizes]
		if co_pancake:
			for s in sizes:
				sp = _sp_pancake(c, khoa, s["ma"]) or {}
				for u in sp.get("anhs") or []:
					if u not in anhs:
						anhs.append(u)
				if not mo_ta and (sp.get("mo_ta") or "").strip():
					mo_ta = sp["mo_ta"].strip()
				if len(anhs) >= 5 and mo_ta:
					break
		dong_luu = next((u for u in anh_dong if u), "") or g.get("anh") or ""
		g["anh"], g["anhs"] = chon_anh(anh_erp, anhs, dong_luu,
			ma_hang=[s.get("ma") for s in sizes])
		dong_mo_ta = [d for d in (mo_ta or "").split("\n") if d.strip()]
		g["mo_ta"] = dong_mo_ta[0] if dong_mo_ta else ""
		g["tang"] = [d.strip() for d in dong_mo_ta[1:]][:12]


TRUONG_LEN_WEB = ["item_code", "item_name", "image", "standard_rate", "disabled", "is_sales_item"]


def duoc_len_web(x, tat=None):
	"""THUẦN, NGUỒN DUY NHẤT cho cả hai tab của trang đặt bánh (bánh có sẵn hôm
	nay và đặt bánh trước): một mã có được hiện cho khách không.

	v606 (Minh Vũ báo 20/10/2026): tab Đặt bánh trước không xét nút "Tắt bán
	web" của màn Kiểm bánh, nên Kankin còn số Đủ decor vẫn hiện dù đã tắt; và
	mã phụ BAWC00080L20CM không giá, không ảnh hiện thành "Tira-Missing-U 3.0
	từ 0 đ" kèm ảnh nền. Luật: phải có Item, không ngừng dùng, là hàng bán,
	giá lớn hơn 0, và không đang tắt bán web.
	"""
	if not x:
		return False
	if int(x.get("disabled") or 0):
		return False
	if not int(x.get("is_sales_item") if x.get("is_sales_item") is not None else 1):
		return False
	try:
		gia = float(x.get("standard_rate") or 0)
	except (TypeError, ValueError):
		gia = 0
	if gia <= 0:
		return False
	return not ((tat or {}).get(x.get("item_code")) or {}).get("tat")


def con_dat_truoc_mai(dong_mai, la_ngay_refill=lambda ma: False, giu=None):
	"""{mã: số} tab Đặt bánh trước còn nhận cho NGÀY MAI. Phép THUẦN.

	Số là cột Có thể bán của phiếu Kiểm bánh ngày mai (máy tính ở
	KiemBanhNgay.validate). Bỏ mã bánh sỉ BAWS, dòng không dương, và mã mà ngày
	mai thuộc khoảng mẻ refill (đơn ngày đó trừ vào mẻ, số theo mẻ). Một mã
	nhiều dòng thì cộng lại. v719: `giu` {mã: số} là suất các đơn web nhận ngày
	mai mà nhịp đếm chưa có (giu_ton_web.giu_cho_ngay), trừ sau khi cộng."""
	ra = {}
	for d in dong_mai or []:
		ma = str(getattr(d, "ma_hang", None) or "")
		if not ma or ma.upper().startswith("BAWS") or la_ngay_refill(ma):
			continue
		ra[ma] = ra.get(ma, 0) + int(getattr(d, "co_the_ban", None) or 0)
	ra = {m: n - int((giu or {}).get(m, 0)) for m, n in ra.items()}
	return {m: n for m, n in ra.items() if n > 0}


def con_sau_giu(dong, giu):
	"""[số] Có thể bán của từng dòng phiếu sau khi trừ suất đơn web đang giữ. Phép THUẦN.

	Cùng thứ tự với `dong`. Một mã nhiều dòng thì trừ dần từ dòng đầu, tổng các
	dòng bằng tổng Có thể bán trừ số đang giữ (không âm), như bước gửi đơn."""
	con_giu, ra = dict(giu or {}), []
	for d in dong or []:
		ma = str(getattr(d, "ma_hang", None) or "")
		n = max(0, int(getattr(d, "co_the_ban", None) or 0))
		tru = min(n, max(0, int(con_giu.get(ma, 0))))
		con_giu[ma] = int(con_giu.get(ma, 0)) - tru
		ra.append(n - tru)
	return ra


def con_tung_dong(dong, ngay):
	"""[số] còn bán thật của từng dòng Kiểm bánh ngày này, đã trừ đơn web đang giữ. MỘT phép cho trang đặt bánh và
	bảng tra bánh của Sales (tra_banh)."""
	from vagabond import giu_ton_web

	return con_sau_giu(dong, giu_ton_web.giu_cho_ngay(_giu_web_chua_dem(ngay), ngay, ngay))


def _giu_web_chua_dem(ngay):
	"""Suất đơn web đang giữ cho các số hiển thị. Đọc hỏng thì trả rỗng (thẻ hiện số
	của phiếu như trước v719), bước gửi đơn vẫn kiểm dưới khoá."""
	try:
		from vagabond import giu_ton_web

		return giu_ton_web.chua_dem(ngay)
	except Exception:
		frappe.logger("don_web").error("Kiem banh: chua doc duoc suat don web dang giu")
		return {}


def _dat_truoc_theo_decor():
	"""Danh mục tab ĐẶT BÁNH TRƯỚC của trang đặt bánh.

	v671 (Loan Anh góp ý 18/11/2026, anh Việt chốt): tab này nhận NGÀY MAI, số
	theo cột Có thể bán của phiếu Kiểm bánh NGÀY MAI (tồn chuyển qua lúc chốt,
	Bếp làm cho ngày mai, đã trừ đơn đã đặt, chờ chốt, giữ chỗ của ngày mai),
	cùng cách tính với tab Có sẵn hôm nay. Trước v671 tab lấy theo ô Đủ decor
	của bảng BTP (chốt 07/08/2026, nhận 3 ngày tới); ô Đủ decor nay chỉ còn là
	số nội bộ của bếp. Tên hàm giữ nguyên cho các nơi gọi cũ.
	v675: thêm ngày kia và ngày thứ ba; v677 số hai ngày đó theo BTP sẵn còn
	nhận (ton_don_web.con_btp), không theo Đủ decor.

	Bánh có mẻ refill (v646) từng theo mẻ. v723 (Sales báo 06/12/2026, giám đốc
	chốt): web không bán theo đợt Refill nữa (refill.hieu_luc_web rỗng), nên mọi
	bánh theo phiếu ngày mai và BTP sẵn; ô Refill chỉ còn là ghi chú của bếp.
	"""
	try:
		kho = frappe.get_single("BTP Banh O")
		dong_btp = list(kho.dong or [])
		cap_nhat = str(kho.cap_nhat_luc or "") or None
	except Exception:
		dong_btp, cap_nhat = [], None
	# Trang order ban LE: ma BAWS la banh si, khong duoc bay len (anh Viet
	# 10/08/2026).
	# v646 Refill (anh Việt duyệt 09/11): bánh có mẻ refill còn nhận đơn cũng lên
	# tab này, kèm ngày có bánh và ngày nhận tới để web chỉ cho chọn đúng khoảng.
	from vagabond import refill

	ngay = getdate()
	mai = add_days(ngay, 1)
	rf, so_rf = {}, None
	if dong_btp and refill.hieu_luc_web(dong_btp, ngay):
		so_rf = refill.tinh(dong=dong_btp)
		# Chưa đếm được đơn (Pancake lỗi) thì KHÔNG mở bán refill: thà ẩn còn hơn nhận lố.
		# v660: một bánh nhiều đợt, giữ các đợt đã đếm được.
		rf = {m: [r for r in ds if r.get("con") is not None] for m, ds in (so_rf.get("refill") or {}).items()}
		rf = {m: ds for m, ds in rf.items() if ds}
	ma_kb = "KB-%s" % mai
	dong_mai = frappe.get_doc("Kiem Banh Ngay", ma_kb).dong if frappe.db.exists("Kiem Banh Ngay", ma_kb) else []
	# v675: đợt đã nhận đủ đơn không giữ ngày mai nữa, bánh bán theo phiếu ngày mai
	# (cùng phép bo_dot_du_don với cửa nhận đơn và cửa tạo đơn).
	rf_mo = refill.bo_dot_du_don(rf, so_rf) if rf else {}
	# v719: trừ suất các đơn web đang giữ mà nhịp đếm chưa có, cùng phép với bước gửi đơn.
	from vagabond import giu_ton_web
	giu_web = _giu_web_chua_dem(ngay)
	con_mai = con_dat_truoc_mai(dong_mai, lambda ma: bool(refill.ngay_cua_refill(rf_mo, ma, mai)),
		giu_ton_web.giu_cho_ngay(giu_web, mai, ngay))
	# v675 (Sales 19/11/2026, giám đốc chốt): ngày kia và ngày thứ ba nhận đặt trước.
	# v677 (Loan Anh 20/11/2026, anh Việt chọn A): số theo BTP sẵn còn nhận, cùng phép
	# ton_don_web.con_btp với cửa nhận đơn, cửa giữ hàng và bảng Kiểm bánh.
	from vagabond import ton_don_web

	kb3 = [(mai, dong_mai)]
	for i in range(2, ton_don_web.SO_NGAY_DAT_TRUOC + 1):
		ng_i = add_days(ngay, i)
		if frappe.db.exists("Kiem Banh Ngay", "KB-%s" % ng_i):
			kb3.append((ng_i, frappe.get_doc("Kiem Banh Ngay", "KB-%s" % ng_i).dong))
	giu_xa = giu_ton_web.giu_cho_ngay(giu_web, add_days(ngay, 2), ngay)
	con_xa = {m: n - giu_xa.get(m, 0) for m, (n, _t) in ton_don_web.con_btp(dong_btp, kb3, ngay, refill.hieu_luc_web(dong_btp, ngay),
		so_rf, ton_don_web.da_lam_dot_vuot(so_rf, ngay)).items() if n - giu_xa.get(m, 0) > 0 and not m.upper().startswith("BAWS")
		# Ngày kia và ngày thứ ba đều thuộc đợt refill còn nhận thì hai ngày đó theo đợt.
		and any(not refill.ngay_cua_refill(rf_mo, m, add_days(ngay, i)) for i in range(2, ton_don_web.SO_NGAY_DAT_TRUOC + 1))}
	# v1096 (anh Việt chọn 27/12/2026): từ ngày thứ tư tới ngày cuối của cài đặt, mỗi mã nhận
	# tối đa một số bánh mỗi ngày, cùng phép với cửa nhận đơn và cửa giữ hàng (dat_xa_web).
	from vagabond import dat_xa_web
	mo_xa = dat_xa_web.cho_web(dong_btp, ngay) if dong_btp else None

	def con_nhieu_nhat(ma):
		"""Số còn của ngày xa trống nhất; 0 khi mã không nhận xa hoặc mọi ngày đã đủ."""
		return dat_xa_web.con_cao_nhat(mo_xa, ma)
	# Mỗi mã một dòng nguồn (tên, ảnh): phiếu ngày mai trước, bảng BTP cho mã chỉ còn refill hay BTP sẵn.
	nguon = {}
	for b in dong_btp:
		if any((r.get("con") or 0) > 0 for r in rf.get(b.ma_hang) or []) or b.ma_hang in con_xa or con_nhieu_nhat(b.ma_hang) > 0:
			nguon[b.ma_hang] = b
	for d in dong_mai:
		if d.ma_hang in con_mai:
			nguon[d.ma_hang] = d
	dong = [b for b in nguon.values() if not str(b.ma_hang or "").upper().startswith("BAWS")]
	if not dong:
		return {"cap_nhat_luc": cap_nhat, "nhom": []}

	ds = frappe.get_all(
		"Item",
		filters={"item_code": ["in", [b.ma_hang for b in dong]]},
		fields=TRUONG_LEN_WEB,
		limit_page_length=0,
	)
	it = {x["item_code"]: x for x in ds}
	# v606: nút "Tắt bán web" của màn Kiểm bánh nay áp cho cả tab này.
	tat = tat_ban_web.bang([b.ma_hang for b in dong], ngay)

	nhom, thu_tu = {}, []
	for b in dong:
		x = it.get(b.ma_hang)
		if not duoc_len_web(x, tat):
			# Ma trong kho BTP khong co Item ben Next (vd go nham ma), ma
			# khong gia (hien "tu 0 d"), ngung dung, hay dang tat ban web:
			# khong dua len trang khach (v606, xem duoc_len_web).
			continue
		con = con_mai.get(b.ma_hang, 0)
		# Các đợt còn suất, đợt sớm nhất đứng đầu (v660).
		ds_rf = [r for r in rf.get(b.ma_hang) or [] if int(r.get("con") or 0) > 0]
		r = ds_rf[0] if ds_rf else None
		con_rf = int((r or {}).get("con") or 0)
		xa = con_xa.get(b.ma_hang, 0)
		con_trong = con_nhieu_nhat(b.ma_hang)
		if con <= 0 and con_rf <= 0 and xa <= 0 and con_trong <= 0:
			continue
		ten_day = x.get("item_name") or b.ten_banh or b.ma_hang
		goc, cm = _tach_ten_size(ten_day)
		k = goc.lower()
		if k not in nhom:
			nhom[k] = {"ten": goc, "anh": "", "sizes": []}
			thu_tu.append(k)
		g = nhom[k]
		# #367: anh chon o _bo_anh_mo_ta qua anh_web.chon_anh, ERP truoc.
		g["sizes"].append(
			{
				"ma": b.ma_hang,
				"cm": cm,
				"gia": int(x.get("standard_rate") or 0),
				# v675: con giữ cho trang cũ (số đầu tiên còn nhận); con_mai là ngày mai
				# theo phiếu, con_xa là ngày kia và ngày thứ ba theo BTP sẵn (v677).
				"con": con if con > 0 else (xa if xa > 0 else (con_rf if con_rf > 0 else con_trong)),
				"con_mai": con,
				"con_xa": xa,
				"_anh_erp": x.get("image") or "",
				"_anh_dong": b.hinh or "",
			}
		)
		if mo_xa and b.ma_hang in mo_xa["ma"]:
			# Số còn từng ngày xa; ngày không ghi là còn đủ trần của tháng đó (xa_thang, v1100).
			g["sizes"][-1]["xa_ngay"] = mo_xa["ma"][b.ma_hang]
			g["sizes"][-1]["xa_thang"] = mo_xa["thang"][b.ma_hang]
		if con_rf > 0:
			# Khoảng ngày nhận của refill; chỉ còn refill (phiếu ngày mai hết) thì web
			# chỉ cho chọn ngày trong khoảng này.
			# "ds" là mọi đợt còn suất: web cho chọn ngày trong bất kỳ đợt nào và lấy
			# số còn của đúng đợt chứa ngày đó. tu, den, con là đợt sớm nhất, giữ
			# cho trang khách còn mở bản cũ.
			g["sizes"][-1]["refill"] = {"tu": r["tu"], "den": r["den"], "con": con_rf, "chi_refill": 0 if (con > 0 or xa > 0) else 1,
				"ds": [{"tu": x["tu"], "den": x["den"], "con": int(x.get("con") or 0)} for x in ds_rf]}
	for k in nhom:
		nhom[k]["sizes"].sort(key=lambda s: (s["cm"] or 999))
	ra = _anh_noi_dung_web([nhom[k] for k in thu_tu])
	return {
		"cap_nhat_luc": cap_nhat,
		"nhom": ra,
		# v1096: ngày cuối và trần của các ngày xa; None là web chỉ nhận trong ba ngày tới.
		"xa": {"den": mo_xa["den"], "tran": mo_xa["tran"]} if mo_xa else None,
	}


@frappe.whitelist()
def tim_mon(tu_khoa="", ngay=None):
	"""Bang tim mon cho nut "Them ma" - tra ve ma, ten, anh, da co trong bang chua.

	Anh Viet 03/08/2026: nut Them ma dang bat go tay vao window.prompt, sales
	tren dien thoai go nham hoai. Doi thanh bang tim co ten, ma va anh giong
	bang chon mon luc chot doanh thu.
	"""
	q = str(tu_khoa or "").strip()

	# Vi sao viet thang SQL o day thay vi frappe.get_all
	# ---------------------------------------------------
	# Dieu kien that la:  (tien to nam trong danh sach)  VA  (khop tu khoa).
	# Phep "like" cua get_all chi nhan MOT gia tri, con or_filters thi chi co
	# mot nhom OR duy nhat - khong dien duoc mot AND long mot OR. Ghep tay
	# bang chuoi thi ro rang va di dung mot luot hoi.
	#
	# Moi gia tri deu di qua tham so %s, khong noi chuoi vao cau lenh.
	#
	# v583: tham so doi sang dang CO TEN de ghep chung dieu kien tim theo tung
	# tu, bo dau, bo dau cau (tim_kiem.py).
	from vagabond import tim_kiem

	ten_tham = {"tt%d" % i: "%s%%" % t for i, t in enumerate(TIEN_TO_THEM_TAY)}
	dieu = " OR ".join("item_code LIKE %%(tt%d)s" % i for i in range(len(TIEN_TO_THEM_TAY)))
	cau = """select item_code, item_name, image from `tabItem`
		where ifnull(disabled, 0) = 0 and (%s)""" % dieu
	d_tim, t_tim = tim_kiem.sql(q, ["item_code", "item_name"])
	if d_tim:
		cau += " and " + d_tim
		ten_tham.update(t_tim)
	cau += " order by item_code limit 80"
	ds = frappe.db.sql(cau, ten_tham, as_dict=True)
	da_co = set()
	if ngay:
		ten_bang = "KB-%s" % getdate(ngay)
		if frappe.db.exists("Kiem Banh Ngay", ten_bang):
			da_co = {
				r.ma_hang
				for r in frappe.get_doc("Kiem Banh Ngay", ten_bang).dong
			}
	ra = []
	for it in ds:
		ma = it.get("item_code") or ""
		if not _dang_ma_dung(ma):
			continue
		anh = it.get("image") or ""
		if anh.startswith("/private"):
			anh = ""
		ra.append(
			{
				"ma": ma,
				"ten": it.get("item_name") or "",
				"anh": anh,
				"da_co": 1 if ma in da_co else 0,
			}
		)
	return ra
