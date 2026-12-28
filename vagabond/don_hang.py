"""Tao don that ben Pancake POS tu trang dat banh.

Cho khach vang lai goi, nen KHONG duoc tin bat ky con so nao trinh duyet
gui len. Phi giao tinh lai o may chu; so luong, so dien thoai, ma hang
deu duoc lam sach truoc khi gui di.

TU #367 (25/09/2026): moi lan gui la MOT ban ghi `Vagabond Don Web` ghi va
commit TRUOC khi goi Pancake. Pancake mat phan hoi thi ban ghi sang Cho doi
soat, khach van sang trang bien nhan, va tac vu 5 phut tu di tim don. Xem
dau tep vagabond/don_web.py.

Dinh dang cac truong theo tai lieu docs.pancake.biz/pos/api/ va da bat
bang cach ban don thu that:
  - tags               : mang SO, khong phai mang object
  - estimate_delivery_date : ISO datetime, khong phai dd/mm/yyyy
  - account            : ma nguon don dang SO. Gui order_sources_name
                         thi Pancake bo qua lang le, khong bao loi
  - received_at_shop   : true khi khach tu lay tai cua hang
"""

import contextlib
import json
import re

import frappe
import requests
from frappe.rate_limiter import rate_limit

from vagabond import cua_don, diem_web, don_dau_web, don_web, khuyen_mai, loi_gian, nguon_den, phuong_giao
from vagabond.giao_hang import phi_giao
from vagabond.lib import PANCAKE, TIMEOUT, cache_get, cache_set, cfg, key

MAX_DONG = 30
MAX_SL = 20


def _so(s):
	return "".join(ch for ch in str(s or "") if ch.isdigit())


def _lam_sach_hang(items, tang=("BAPK00020", "BAPK00018")):
	"""Bo dong rac, gop dong trung ma, chan so luong vo ly.

	tang: dĩa, nĩa tặng kèm theo yêu cầu (anh Việt 20/11/2026), trang đặt bánh gửi
	thành dòng giá 0. Đơn CHỈ có các mã này là đơn rỗng: ai cũng gọi thẳng cửa
	tạo đơn được. Trùng MA_DIA_TANG, MA_NIA_TANG ở web_vue/kho/thuan.js (ca
	thu_dia_nia_678 chốt hai bên khớp)."""
	gom = {}
	for it in (items or [])[:MAX_DONG]:
		ma = str((it or {}).get("variation_id") or "").strip()
		try:
			sl = int((it or {}).get("quantity") or 0)
		except (TypeError, ValueError):
			continue
		if not ma or sl < 1:
			continue
		gom[ma] = min(gom.get(ma, 0) + sl, MAX_SL)
	if not [ma for ma in gom if ma not in tang]:
		return []
	return [{"variation_id": ma, "quantity": sl} for ma, sl in gom.items()]


# v692 (giám đốc chốt 24/11/2026): trần dĩa, nĩa tặng theo cỡ bánh. Bánh tới 16cm
# được 10 bộ, bánh 18cm trở lên 15 bộ, nhân số chiếc; món không có cỡ 1 bộ mỗi món;
# phụ kiện (mã BAPK) không tính; cộng cả đơn, không quá MAX_SL. Trùng tranDcDong,
# tranDcGio ở web_vue/kho/thuan.js (ca thu_dia_nia_theo_co_692 chạy cùng bộ số).
DC_CO_NHO = 16
DC_BO_NHO = 10
DC_BO_LON = 15


# v705 (anh Việt 01/12/2026): Bûche mùa này mặc định 10 bộ mỗi chiếc. Số riêng từng bánh
# Marketing ghi ở Nội dung bánh (noi_dung_web.dung_cu_rieng) thắng mọi luật mặc định.
DC_BO_BUCHE = 10


def tran_dung_cu(dong, khong_dc=(), rieng=None):
	"""THUẦN. dong: [(mã, cỡ cm, số lượng)] của mọi món trong đơn. Trả số bộ dĩa,
	nĩa tặng tối đa của cả đơn. khong_dc: các mã không được dĩa, nĩa (v693:
	Panettone của mùa đang chạy, anh Việt chốt 26/11/2026). rieng: {mã: số bộ mỗi
	chiếc} (v705: Bûche mặc định, số Marketing ghi), thắng khong_dc và luật theo cỡ."""
	rieng = rieng or {}
	tong = 0
	for ma, cm, sl in dong or []:
		try:
			q = max(0, int(sl or 0))
		except (TypeError, ValueError):
			continue
		if str(ma or "").upper().startswith("BAPK"):
			continue
		if ma in rieng:
			tong += q * max(0, int(rieng[ma] or 0))
			continue
		if ma in khong_dc:
			continue
		try:
			c = int(cm or 0)
		except (TypeError, ValueError):
			continue
		tong += q * ((DC_BO_NHO if c <= DC_CO_NHO else DC_BO_LON) if c > 0 else 1)
	return min(MAX_SL, tong)


def _chot_dung_cu(hang, ten_mon=None):
	"""Máy chủ CHỐT số dĩa, nĩa tặng theo trần cỡ bánh (trang cũ, gọi thẳng cửa tạo
	đơn hay sửa số trên trình duyệt đều không vượt). ten_mon: {mã: tên món} nếu đã
	đọc; không có thì đọc hồ sơ món. Dòng còn 0 thì bỏ."""
	tang = _lam_sach_hang.__defaults__[0]
	if not any(h["variation_id"] in tang for h in hang):
		return hang
	from vagabond.kiem_banh import _tach_ten_size

	if ten_mon is None:
		ten_mon = _gia_va_ten([h["variation_id"] for h in hang if h["variation_id"] not in tang])[1]
	# v693: Panettone không có dĩa, nĩa. Không đọc được mùa thì tính như trước.
	rieng = {}
	try:
		from vagabond import mua_vu_web

		khong_dc = mua_vu_web.ma_khong_dung_cu()
		# v705: Bûche của mùa đang chạy mặc định DC_BO_BUCHE bộ mỗi chiếc.
		rieng.update({ma: DC_BO_BUCHE for ma in mua_vu_web.ma_buche()})
	except Exception:
		frappe.log_error(frappe.get_traceback(), "Vagabond: không đọc được loại hàng mùa vụ cho dĩa, nĩa")
		khong_dc = set()
	try:
		# v705: số riêng từng bánh Marketing ghi ở Nội dung bánh, bản đã xuất bản.
		from vagabond import noi_dung_web

		rieng.update(noi_dung_web.dung_cu_rieng())
	except Exception:
		frappe.log_error(frappe.get_traceback(), "Vagabond: không đọc được số dĩa, nĩa riêng từng bánh")
	tran = tran_dung_cu([(h["variation_id"], _tach_ten_size(ten_mon.get(h["variation_id"]) or "")[1], h["quantity"])
		for h in hang if h["variation_id"] not in tang], khong_dc, rieng)
	ra = []
	for h in hang:
		if h["variation_id"] in tang:
			sl = min(int(h["quantity"]), tran)
			if sl < 1:
				continue
			h = dict(h, quantity=sl)
		ra.append(h)
	return ra


_UUID = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")


def _uuid_tu_ma(c, k, ma, don=None):
	"""Doi ma hang nguoi doc duoc (BAWC00139) thanh variation_id UUID.

	Trang dat banh dung ma in tren tem cho de doi chieu, nhung Pancake chi
	nhan UUID. Gui ma thang vao tao don thi Pancake tra "Server internal
	error" - da dinh that ngay 31/07, khach bam gui la hong ca don.
	"""
	ma = str(ma or "").strip()
	if _UUID.match(ma.lower()):
		return ma
	# v965: sổ đơn ERP nhận thẳng mã món. don là mã đơn đang sửa; không có thì là đơn mới.
	if cua_don.la_ma(don) if don else cua_don.bat():
		return ma
	ck = "vgb:vid:" + ma
	hit = cache_get(ck)
	if hit:
		return hit
	try:
		r = requests.get(
			"%s/shops/%s/products/variations" % (PANCAKE, c.pancake_shop_id),
			params={"api_key": k, "search": ma, "page_size": 5},
			timeout=TIMEOUT,
		)
	except Exception:
		frappe.log_error(title="Vagabond: khong tra duoc ma hang", message=frappe.get_traceback())
		return None
	if r.status_code != 200:
		return None
	for v in (r.json() or {}).get("data") or []:
		if str(v.get("display_id") or "").strip().lower() == ma.lower():
			vid = v.get("id")
			if vid:
				cache_set(ck, vid, 86400)
				return vid
	return None


def _lam_sach_the(tags):
	"""Pancake chi nhan mang so. Gui object thi the khong duoc gan."""
	ra = []
	for t in (tags or [])[:10]:
		if isinstance(t, dict):
			t = t.get("id")
		try:
			n = int(t)
		except (TypeError, ValueError):
			continue
		if n not in ra:
			ra.append(n)
	return ra


# v598 (16/10/2026): ten cac the trang dat banh tu gan (khop THE_* va SLOTS
# trong trang/banh.html). Dung de ghi thanh chu khi Pancake chan the.
TEN_THE = {74: "Xuất hoá đơn", 68: "Bánh tặng", 32: "Chụp ảnh gửi trước khi giao",
	33: "Gọi trước khi giao", 73: "Cấp đông bánh", 98: "Viết thiệp"}


def la_loi_the(ma_http, du_lieu):
	"""THUAN: Pancake tu choi CHI vi the (vd. nhom the chi cho 1 the, the da xoa).

	Ngay 16/10/2026 Pancake gom "Xuat hoa don" va "Banh tang" vao nhom "Khach yeu
	cau" chi cho mot the: don co ca hai bi tra 422 "[tags]: ...", ca don hong.
	Loi kiem du lieu nhu vay la Pancake CHUA tao don, nen gui lai mot lan an toan."""
	if ma_http not in (400, 422) or not isinstance(du_lieu, dict):
		return False
	return str(du_lieu.get("message") or "").strip().lower().startswith("[tags]")


def bot_the(tags):
	"""THUAN: giu the dau (khung gio, trang luon dat dau) va tra ve (con lai, chu ghi chu).

	Cac the bo di ghi thanh chu de Sales gan tay, khong mat yeu cau cua khach."""
	tags = list(tags or [])
	giu, bo = tags[:1], tags[1:]
	if not bo:
		return giu, ""
	ten = [TEN_THE.get(t) or ("thẻ số %s" % t) for t in bo]
	return giu, "Thẻ Pancake chưa gắn được, Sales gắn tay: " + ", ".join(ten) + "."


def cau_mien_phi(nguong):
	"""Dòng ghi chú cho sales khi đơn web được miễn phí giao. THUẦN."""
	try:
		n = int(float(nguong or 0))
	except (TypeError, ValueError):
		n = 0
	if n > 0:
		return "MIỄN PHÍ GIAO: đơn web từ %s đ, không thu phí giao của khách." % "{:,}".format(n).replace(",", ".")
	return "MIỄN PHÍ GIAO: không thu phí giao của khách."


def cau_mien_phi_hop(hop):
	"""Dòng ghi chú cho sales khi đơn web đủ số hộp theo mùa. THUẦN."""
	return "MIỄN PHÍ GIAO: đơn web từ %d %s, không thu phí giao của khách." % (hop["tu"], hop["ten"])


def _them_dong(chu, dong):
	chu = (chu or "").strip()
	return (chu + "\n" + dong) if chu else dong


def _ngay_iso(v):
	"""Doi ngay nhan ve ISO datetime.

	Nhan san ISO thi giu nguyen. Nhan dd/mm/yyyy thi doi, vi ban portal cu
	gui kieu do va Pancake im lang bo qua.
	"""
	v = str(v or "").strip()
	if not v:
		return None
	m = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4})$", v)
	if m:
		d, thg, nam = m.groups()
		return "%s-%02d-%02dT00:00:00" % (nam, int(thg), int(d))
	return v

def _ngay_pancake(v):
	"""Doi ngay nhan ve moc Pancake hieu dung theo UTC.

	Trang web gui gio Viet Nam khong kem mui gio. Pancake doc chuoi do nhu UTC,
	nen 19 gio bi thanh 2 gio sang hom sau. Chuoi ngay cua portal cu khong co
	gio van giu cach doi cu de tranh doi nghia cua don cu.
	"""
	v = str(v or "").strip()
	if not v:
		return None
	m = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4})$", v)
	if m:
		d, thg, nam = m.groups()
		return "%s-%02d-%02dT00:00:00" % (nam, int(thg), int(d))
	m = re.match(r"^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})(?::(\d{2}))?$", v)
	if not m:
		return v
	nam, thg, ngay, gio, phut, giay = [int(x or 0) for x in m.groups()]
	gio -= 7
	if gio < 0:
		gio += 24
		ngay -= 1
		if ngay == 0:
			thg -= 1
			if thg == 0:
				thg, nam = 12, nam - 1
			ngay = [31, 29 if nam % 4 == 0 and (nam % 100 != 0 or nam % 400 == 0) else 28,
				31, 30, 31, 30, 31, 31, 30, 31, 30, 31][thg - 1]
	return "%04d-%02d-%02dT%02d:%02d:%02dZ" % (nam, thg, ngay, gio, phut, giay)


def _hoa_don_pancake(hd, so_erp=False):
	"""Goi thong tin hoa don theo dung dinh dang invoice_info_list cua Pancake.

	v1121: khách không có mã số thuế (cơ quan nhà nước, trường, hội, khách nước ngoài) thì sổ đơn ERP
	(so_erp) vẫn giữ tên, địa chỉ, email. Pancake thật chưa kiểm được có nhận khối thiếu mã nên không gửi."""
	from vagabond import hoa_don_vat

	mst, loi = hoa_don_vat.doc_mst(hd.get("tax_code"))
	mst = _so(hd.get("tax_code")) if loi else _so(mst)
	if not mst and not (so_erp and str(hd.get("name") or "").strip()):
		return None
	dia_chi = (hd.get("address") or "").strip()
	return [
		{
			"invoice_type": "company",
			"is_requested": True,
			"invoice_detail": {
				"company_tax_id": mst,
				"company_name": (hd.get("name") or "").strip(),
				"company_address": dia_chi,
				"company_email": (hd.get("email") or "").strip(),
			},
		}
	]


def _gia_va_ten(cac_ma):
	"""Gia ban va ten mon theo ho so mon ERP. Khach vang lai goi nen dung
	get_all (khong soi quyen), chi doc ba cot."""
	if not cac_ma:
		return {}, {}
	ds = frappe.get_all(
		"Item",
		filters={"item_code": ["in", list(cac_ma)]},
		fields=["item_code", "item_name", "standard_rate"],
		limit_page_length=0,
	)
	return (
		{x["item_code"]: x.get("standard_rate") or 0 for x in ds},
		{x["item_code"]: x.get("item_name") or x["item_code"] for x in ds},
	)


def _ip_va_trinh_duyet():
	try:
		req = frappe.local.request
		return getattr(frappe.local, "request_ip", None), str(req.headers.get("User-Agent") or "")[:400]
	except Exception:
		return None, ""


def _diem_lay(ma_diem, khoa=False):
	"""Điểm nhận theo MÃ cửa hàng: (điểm, None) hoặc (None, lý do chặn).

	Nhận diện bằng mã (Codex #453 vòng 2): tên có thể trùng, đơn chỉ có tên
	(trang cũ) thì chặn, không đoán. Tên và địa chỉ lấy từ máy chủ. khoa=True
	đọc hiện tại và giữ khoá hàng nội dung web tới lúc commit (Codex #454)."""
	from vagabond import noi_dung_web
	diem = {d["id"]: d for d in noi_dung_web.diem_nhan(noi_dung_web._ban_cong_khai(khoa=khoa))}
	if not diem:
		return None, "khong_con_diem_nhan"
	if ma_diem not in diem:
		return None, "diem_nhan_khong_con"
	return diem[ma_diem], None


def _uu_dai_don(hang_goc, gia, ma, sdt, ngay):
	"""Ưu đãi của một giỏ web theo giá máy chủ. Lỗi phụ không chặn đơn
	không mã: không có mã thì đơn vẫn đi, chỉ không giảm."""
	gio = [{"item_code": h["variation_id"], "qty": int(h.get("quantity") or 0),
		"rate": float(gia.get(h["variation_id"]) or 0)} for h in hang_goc]
	try:
		return khuyen_mai.ap_web(gio, ma=ma, sdt=sdt, ngay=(ngay or "")[:10] or None)
	except Exception:
		frappe.log_error(title="Vagabond: ưu đãi đơn web", message=frappe.get_traceback())
		if ma:
			return {"tong_giam": 0, "ap": [], "ly_do": "Chưa kiểm được mã lúc này. Quý khách thử lại sau ít phút."}
		return {"tong_giam": 0, "ap": [], "ly_do": ""}


def _don_dau(sdt, tien_banh):
	"""v645: (trạng thái, cài đặt) ưu đãi đơn đầu tiên trên web. Cài đặt đọc
	MỘT lần cho cả lượt (công tắc, mức giảm, có bắt mã Zalo, chỗ hiển thị trong
	màn Khuyến mãi). Lỗi phụ không chặn đơn và không bao giờ cho giảm oan: hỏng
	thì coi như không có ưu đãi."""
	try:
		ch = don_dau_web.cau_hinh()
		return don_dau_web.xet(sdt, tien_banh, ch), ch
	except Exception:
		frappe.log_error(title="Vagabond: ưu đãi đơn đầu tiên trên web", message=frappe.get_traceback())
		return don_dau_web.KHONG, don_dau_web.chuan({"bat": 0})


def _giu_luot_uu_dai(uu, hang_goc, gia, ma, sdt, ngay):
	"""Codex #460: giữ lượt TRƯỚC khi gửi Pancake. Khoá hàng các chương trình
	sắp áp (FOR UPDATE) rồi tính lại: hai đơn tranh lượt cuối thì đơn sau phải
	chờ đơn trước ghi lượt và commit, lần tính lại của nó mới thấy lượt đã hết.
	Bên gọi đã commit ngay trước đó, nên ảnh chụp đọc của lần tính lại được dựng
	SAU khi có khoá, không phải ảnh chụp cũ từ đầu yêu cầu."""
	khuyen_mai.khoa_ctkm([a["ma"] for a in uu.get("ap") or [] if a.get("ma")])
	return _uu_dai_don(hang_goc, gia, ma, sdt, ngay)


def _bo_ctkm(uu):
	return sorted(str(a.get("ma")) for a in uu.get("ap") or [])


def _tra_uu_dai_khi_tu_choi(kq, ma, giu_ma, ten_ban_ghi):
	"""Pancake từ chối: trả lượt và mã dùng một lần đã giữ cho đơn, để khách
	gửi lại được. Mất phản hồi thì GIỮ: đơn có thể đã nằm bên Pancake. Trả lỗi
	thì không mất: đơn đã ở trạng thái Đã huỷ, `tra_uu_dai_don_huy` chạy định
	kỳ sẽ trả lại (Codex #460 vòng 2)."""
	if kq.get("ket_qua") != "tu_choi":
		return
	try:
		khuyen_mai.tra_luot_web(don_web.GHI_CHU_DON_WEB % ten_ban_ghi)
		frappe.db.commit()
	except Exception:
		frappe.db.rollback()
		frappe.log_error(title="Vagabond: trả ưu đãi đơn web (việc định kỳ sẽ trả lại)", message=frappe.get_traceback())


def tra_uu_dai_don_huy():
	"""Việc định kỳ 15 phút: trả lượt ưu đãi và (v652) hoàn điểm của đơn web đã huỷ."""
	n = _tra_luot_don_huy()
	try:
		con = diem_web.don_huy_con_giu_diem()
	except Exception:
		frappe.log_error(title="Vagabond: dò đơn web huỷ còn giữ điểm", message=frappe.get_traceback())
		con = []
	for ten in con:
		try:
			diem_web.hoan_don_web(ten, "Đơn web đã huỷ")
			frappe.db.commit()
		except Exception:
			frappe.db.rollback()
			frappe.log_error(title="Vagabond: hoàn điểm đơn web đã huỷ", message=frappe.get_traceback())
	return n


def _tra_luot_don_huy():
	"""Việc định kỳ: đơn web đã huỷ mà còn giữ lượt chương trình hoặc mã dùng
	một lần (chưa gắn hoá đơn) thì trả lại. Lưới an toàn cho lần trả ngay lúc
	Pancake từ chối bị lỗi, và cho đơn chờ đối soát về sau mới thành Đã huỷ."""
	from vagabond import don_quay

	hang = frappe.db.sql(
		"select gc from ("
		" select sd.ghi_chu as gc from `tabVagabond CTKM Su Dung` sd"
		" where sd.kenh='Website' and ifnull(sd.hoa_don, '')='' and ifnull(sd.da_tra, 0)=0"
		" and sd.ghi_chu like 'Đơn web %%'"
		" union"
		" select v.ghi_chu as gc from `tabVagabond Voucher` v"
		" where v.trang_thai='Da dung' and v.hoa_don is null and v.ghi_chu like 'Đơn web %%'"
		") x join `tabVagabond Don Web` d on x.gc = concat('Đơn web ', d.name)"
		" where d.trang_thai='Da huy'"
		# Codex #573: đơn giao của quầy (WEBORDER) không qua Pancake: quầy từ chối,
		# hoặc khách bỏ không trả quá một ngày, thì cũng trả lượt đã giữ.
		" or (ifnull(d.vgb_kenh, '')=%s and (d.vgb_tt_quay=%s"
		" or (d.vgb_tt_quay=%s and d.creation < now() - interval 1 day)))"
		" limit 200", (don_quay.KENH, don_quay.TT_TU_CHOI, don_quay.TT_CHO_TRA))
	n = 0
	for (gc,) in hang:
		try:
			khuyen_mai.tra_luot_web(gc)
			frappe.db.commit()
			n += 1
		except Exception:
			frappe.db.rollback()
			frappe.log_error(title="Vagabond: trả ưu đãi đơn huỷ", message=frappe.get_traceback())
	return n


TEN_DIEM = "Điểm thành viên"


def _diem_don(sdt, tien_banh_con, dung):
	"""v652: phần điểm thành viên của một giỏ web (diem_web.thong_tin)."""
	return diem_web.thong_tin(sdt, max(0, int(tien_banh_con or 0)), dung is True or dung == 1)


def _diem_hien(dv):
	"""Phần điểm gửi cho trình duyệt: không có mã khách."""
	if not dv:
		return None
	return {k: dv.get(k) for k in ("trang_thai", "so_du", "toi_da", "tien_toi_da", "dung", "tien", "len_hang")}


def _tra_diem_khi_tu_choi(kq, ten_ban_ghi):
	"""v652: Pancake từ chối thì hoàn điểm đã trừ cho đơn ngay. Lỗi thì việc
	định kỳ tra_uu_dai_don_huy hoàn sau (đơn đã ở Đã huỷ)."""
	if kq.get("ket_qua") != "tu_choi":
		return
	try:
		diem_web.hoan_don_web(ten_ban_ghi, "Pancake từ chối đơn")
		frappe.db.commit()
	except Exception:
		frappe.db.rollback()
		frappe.log_error(title="Vagabond: hoàn điểm đơn web (việc định kỳ sẽ hoàn lại)", message=frappe.get_traceback())


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=30, seconds=60)
def xem_uu_dai(don=None):
	"""Trang đặt bánh hỏi giỏ này được giảm bao nhiêu (để hiện). Không ghi gì,
	không giữ mã; tạo đơn mới là lúc tính thật."""
	if isinstance(don, str):
		try:
			don = json.loads(don)
		except ValueError:
			return {"ok": 0, "ly_do": "du_lieu_khong_doc_duoc"}
	if not isinstance(don, dict):
		return {"ok": 0, "ly_do": "thieu_du_lieu"}
	hang = _lam_sach_hang(don.get("items"))
	if not hang:
		return {"ok": 1, "giam": 0, "ap": []}
	gia, _ten = _gia_va_ten([h["variation_id"] for h in hang])
	ma = str(don.get("ma_uu_dai") or "").strip().upper()[:40]
	sdt = _so(don.get("dien_thoai"))
	uu = _uu_dai_don(hang, gia, ma, sdt, _ngay_iso(don.get("ngay_nhan")))
	# v645: ưu đãi đơn đầu tiên trên web, không cộng với mã, giữ cái lớn hơn.
	tien_banh = don_web.tinh_tien_banh(hang, gia)[0]
	tt, ch = _don_dau(sdt, tien_banh)
	uu, bo_ma = don_dau_web.tron(uu, tt, bool(ma), ch["giam"])
	dd = dict(don_dau_web.phan_hoi(tt, ch), ap_dung=1 if uu.get("don_dau") else 0, bo_ma=1 if bo_ma else 0)
	dd["kenh_ma"] = don_dau_web.kenh_ma_web()
	if ma and uu.get("ly_do"):
		return {"ok": 0, "ly_do": "ma_uu_dai", "chi_tiet": uu["ly_do"], "giam": 0, "ap": [], "don_dau": dd}
	giam_uu = int(uu.get("tong_giam") or 0)
	ap = [{"ten": a.get("ten"), "giam": a.get("giam")} for a in uu.get("ap") or []]
	# v652: điểm thành viên trừ SAU CÙNG, chỉ trên tiền bánh còn lại.
	dv = _diem_don(sdt, tien_banh - giam_uu, don.get("dung_diem")) if sdt else None
	if dv and dv["tien"]:
		ap.append({"ten": TEN_DIEM, "giam": dv["tien"]})
	return {"ok": 1, "giam": giam_uu + int((dv or {}).get("tien") or 0), "ap": ap, "don_dau": dd,
		"diem": _diem_hien(dv), "khach": _khach_web(sdt)}


def _khach_web(sdt):
	"""v682 (BẢN 2 mục 2.2): thẻ Thành viên dưới ô số điện thoại cần biết số đã
	từng đặt web chưa (lời chào) và trình duyệt này đã xác thực đúng số chưa
	(phiên Thành viên). Không trả tên, điểm, địa chỉ. Lỗi phụ thì coi như chưa
	đặt, chưa xác thực (thẻ chỉ mời xác thực, không lộ gì)."""
	x = don_dau_web.chin_so(sdt)
	if not x:
		return None
	try:
		xac = don_dau_web.chin_so(don_dau_web.sdt_phien()) == x
		return {"da_dat": 1 if don_dau_web.da_dat_web(sdt) else 0, "xac_thuc": 1 if xac else 0}
	except Exception:
		frappe.log_error(title="Vagabond: thẻ Thành viên đơn web", message=frappe.get_traceback())
		return {"da_dat": 0, "xac_thuc": 0}


def _gan_giam_pancake(hang, hang_goc, gia, giam):
	"""Đưa giảm giá vào trường cấp dòng mà cửa tạo đơn Pancake thực sự nhận.

	Pancake công bố `discount_each_product` trên OrderItem. Chia theo tỷ lệ
	thành tiền; khi số giảm không chia hết số lượng thì tách dòng để tổng vẫn
	đúng từng đồng, thay vì gửi `total_discount` chỉ là trường kết quả đọc ra.
	"""
	tong = sum(int(float(gia.get(goc["variation_id"]) or 0)) * int(goc["quantity"])
		for goc in hang_goc)
	con_giam, con_tien, ra = int(giam or 0), tong, []
	# v678: dòng giá 0 (dĩa, nĩa tặng kèm) đứng sau mọi dòng có tiền thì con_tien
	# đã về 0: không chia cho 0, dòng 0 đ không nhận giảm (dòng có tiền cuối cùng
	# đã nhận đủ phần còn lại vì tỷ lệ của nó là 1).
	for i, (dong, goc) in enumerate(zip(hang, hang_goc)):
		sl = int(dong["quantity"])
		thanh_tien = int(float(gia.get(goc["variation_id"]) or 0)) * sl
		phan = con_giam if i == len(hang) - 1 else (round(con_giam * thanh_tien / con_tien) if con_tien > 0 else 0)
		phan = max(0, min(phan, thanh_tien))
		moi_don_vi, du = divmod(phan, sl)
		for so_luong, muc in ((sl - du, moi_don_vi), (du, moi_don_vi + 1)):
			if so_luong:
				moi = dict(dong, quantity=so_luong, discount_each_product=muc,
					is_discount_percent=False)
				ra.append(moi)
		con_giam -= phan
		con_tien -= thanh_tien
	return ra


def _doc_lai_don_pancake(shop_id, khoa, ma_don):
	try:
		r = cua_don.qua(requests).get("%s/shops/%s/orders/%s" % (PANCAKE, shop_id, ma_don),
			params={"api_key": khoa}, timeout=TIMEOUT)
		if r.status_code != 200:
			return None
		return (r.json() or {}).get("data") or None
	except (requests.RequestException, ValueError, TypeError, AttributeError):
		# Đơn đã tạo thật: lỗi đọc lại phải thành cảnh báo, không báo tạo đơn hỏng.
		return None


def _tong_pancake(don):
	"""GET pos.pages.fm trả tổng trước giảm; total_discount dòng đã nhân lượng.

	Đọc thật 13/10/2026: 91853 = 8.230.000 - 220.000 - 190.000;
	91391 = 3.850.000 - 50.000 cấp đơn. Không trừ discount_each_product
	trực tiếp: đó có thể là phần trăm, còn total_discount dòng là số tiền.
	"""
	from vagabond import gia_pancake

	if not isinstance(don, dict):
		return None
	try:
		giam_dong = sum(float(x.get("total_discount") or 0) for x in (don.get("items") or []))
		return int(round(float(don.get("total_price")) - giam_dong
			- float(don.get("total_discount") or 0) + gia_pancake.phi_thu_khach(don)))
	except (TypeError, ValueError):
		return None


def _bao_lech_tong_pancake(ma_don, mong_doi, thuc_te, ten_don):
	from vagabond.kenh_zalo import bao
	bao("canh_bao", "don_web", "Đơn web lệch tổng tiền trên Pancake", [
		# v613: tin đơn hàng không hiện tiền (anh Việt 27/10/2026); số nằm trên phiếu.
		"Tổng tiền đơn Pancake %s %s số máy chủ đã chốt. Sales mở phiếu so số, sửa trước khi gửi mã QR."
		% (ma_don, "khác" if thuc_te is not None else "chưa đọc được để so với")
	], link="/app/vagabond-don-web/%s" % ten_don, khoa="don-web-lech-tong:%s" % ma_don,
		ma_tin="bh_pancake_lech_tong")
	frappe.db.commit()


def _gui_pancake(shop_id, k, body, ten):
	"""Mot lan POST tao don. Tra (ma_http, du_lieu, loi_mang); loi thi ghi Error Log."""
	ma_http, du_lieu, loi_mang = 0, None, False
	try:
		r = cua_don.qua(requests).post(
			"%s/shops/%s/orders" % (PANCAKE, shop_id),
			params={"api_key": k},
			json=body,
			timeout=TIMEOUT,
		)
		ma_http = r.status_code
		try:
			du_lieu = r.json()
		except ValueError:
			du_lieu = None
		# v988: bị chặn vì thẻ thì don_hang gửi lại ngay và ghi dòng riêng, không ghi hai dòng một đơn.
		if ma_http not in (200, 201) and not (la_loi_the(ma_http, du_lieu) and len((body or {}).get("tags") or []) > 1):
			frappe.log_error(title="Vagabond: Pancake tu choi don", message="%s HTTP %s: %s" % (ten, ma_http, (r.text or "")[:800]))
	except Exception:
		loi_mang = True
		frappe.log_error(title="Vagabond: Pancake khong tao duoc don", message=frappe.get_traceback())
	return ma_http, du_lieu, loi_mang


@frappe.whitelist(allow_guest=True, methods=["POST"])
@rate_limit(limit=10, seconds=60)
def tao_don(don=None):
	"""Nhan don tu trang dat banh: ghi ban ghi don web, roi tao don ben Pancake."""
	if isinstance(don, str):
		try:
			don = json.loads(don)
		except ValueError:
			return {"ok": 0, "ly_do": "du_lieu_khong_doc_duoc"}
	if not isinstance(don, dict):
		return {"ok": 0, "ly_do": "thieu_du_lieu"}

	# Trang cu con mo trong trinh duyet tu truoc dot #367 khong gui nonce va o
	# dong y. Nhan don khong co hai thu do la mat chong trung va mat bang
	# chung dong y, nen bao khach tai lai trang chu khong doan.
	nonce = str(don.get("nonce") or "")
	if not don_web.nonce_hop_le(nonce):
		return {"ok": 0, "ly_do": "can_tai_lai_trang"}
	if don.get("dong_y") is not True:
		return {"ok": 0, "ly_do": "chua_dong_y_chinh_sach"}

	hang = _lam_sach_hang(don.get("items"))
	if not hang:
		return {"ok": 0, "ly_do": "gio_hang_rong"}
	# v681: lời chúc, cờ, thiệp theo từng chiếc. Số thiệp ép kim BAPK00002 máy
	# chủ CHỐT bằng đúng số chiếc chọn ép kim, trước mọi phép tính tiền, ưu đãi
	# và khoá chống trùng. Trang cũ không gửi khoá chiec thì giữ giỏ như cũ.
	# v731: màu bánh Candle. Dòng món màu trình duyệt gửi bị bỏ TRƯỚC khi chuẩn
	# chiếc và tính dĩa, nĩa (tên món màu có chữ "Size 16 cm", để lại thì bị đếm
	# thành một chiếc bánh); giỏ chỉ còn món màu là giỏ rỗng.
	from vagabond import chiec_banh, mau_banh

	hang_khach = hang
	bang_mau = mau_banh.doc_bang_an_toan()
	hang = mau_banh.bo_dong_mau(hang, bang_mau)
	if not hang:
		return {"ok": 0, "ly_do": "gio_hang_rong"}
	chiec = chiec_banh.chuan_chiec(don.get("chiec"), hang)
	hang = chiec_banh.chot_thiep_ep_kim(hang, chiec)
	# v692: dĩa, nĩa tặng không vượt trần theo cỡ bánh, chốt cùng chỗ với thiệp ép kim.
	hang = _chot_dung_cu(hang)
	# Codex #673: khoá chống trùng tính trên giỏ KHÁCH GỬI (chốt thiệp và dĩa, nĩa như
	# trước v731), không tính trên dòng màu máy chủ thêm. Bảng màu là trạng thái máy chủ:
	# lần gửi lại mà đọc bảng hỏng thì dòng màu gốc không còn, khoá lệch, đơn bị đặt trùng.
	# Không dòng nào bị bỏ thì giỏ đang có chính là giỏ khách gửi đã chốt, khỏi tính lại.
	if len(hang_khach) == len(mau_banh.bo_dong_mau(hang_khach, bang_mau)):
		hang_khoa = hang
	else:
		hang_khoa = _chot_dung_cu(chiec_banh.chot_thiep_ep_kim(hang_khach, chiec_banh.chuan_chiec(don.get("chiec"), hang_khach)))
	# v731: mỗi chiếc Candle một dòng món màu, máy chủ tính lại từ đầu theo từng
	# chiếc, trước mọi phép tính tiền và ưu đãi.
	hang, chiec = mau_banh.chot(hang, chiec, bang_mau)

	# v761: đơn khách tự điền qua form Chat tư vấn khách. Địa chỉ chọn trong sổ thì máy
	# chủ thay bằng bản trong sổ (trang chỉ có số người nhận đã che), ô Sales ẩn thì bỏ,
	# TRƯỚC mọi phép kiểm địa chỉ. Lỗi form trả sau phép tìm trùng bên dưới.
	form_ten, form_loi, form_so = None, None, None
	if don.get("form"):
		from vagabond import form_khach

		form_ten, form_loi = form_khach.doc_form(don)
		form_so = don.pop("_so_dia_chi", None)

	ten = (don.get("ho_ten") or "").strip()
	dien_thoai = _so(don.get("dien_thoai"))
	if not ten or len(dien_thoai) < 9:
		return {"ok": 0, "ly_do": "thieu_ten_hoac_so_dien_thoai"}

	tu_lay = bool(don.get("tu_lay"))
	ghi_chu_nhanh = chiec_banh.chuan_ghi_chu_nhanh(don.get("ghi_chu_nhanh"), tu_lay)
	dia_chi = (don.get("dia_chi") or "").strip()
	if not tu_lay and len(dia_chi) < 8:
		return {"ok": 0, "ly_do": "thieu_dia_chi_giao"}
	# v684 (BẢN 2 mục 2.3): khách chọn phường mới ở ô Phường giao thì địa chỉ gửi
	# Pancake mang tên phường mới. Mã phường lạ (không có trong bảng) bị bỏ qua,
	# địa chỉ giữ đúng như khách gõ. Tự lấy thì không có phường.
	phuong = None if tu_lay else phuong_giao.tim(don.get("phuong"))
	dia_chi = phuong_giao.dia_chi_co_phuong(dia_chi, phuong) if phuong else dia_chi
	ma_diem = str(don.get("diem_lay_id") or "").strip()
	ngay = _ngay_iso(don.get("ngay_nhan"))

	# Codex #461: lần gửi lại cùng nonce (Pancake đã nhận lần đầu nhưng phản
	# hồi bị mất) phải nhận lại ĐÚNG biên nhận cũ, TRƯỚC mọi phép từ chối
	# nghiệp vụ. Chính đơn đầu có thể đã làm mã dùng một lần thành Đã dùng,
	# lấy lượt cuối của chương trình, hết hạn mức hàng mùa vụ, hay điểm nhận
	# vừa tắt; từ chối ở đó thì khách tưởng đơn chưa gửi, tải lại và đặt trùng.
	# Một chỗ tìm trùng duy nhất cho mọi lối từ chối; phép tìm lại trong khoá
	# ghi bên dưới vẫn giữ để chặn hai lần bấm cùng lúc. Phía trên chỉ còn
	# phép kiểm dữ liệu khách gửi (lần gửi lại mang đúng dữ liệu đó); mọi phép
	# kiểm theo trạng thái máy chủ có thể đổi, kể cả cấu hình Pancake, phải ở
	# dưới đây (Codex #461 vòng 2).
	khoa = don_web.khoa_chong_trung(dien_thoai, hang_khoa, ngay, nonce)
	trung = don_web.tim_trung(khoa)
	if trung:
		return don_web.phan_hoi(trung, nonce, trung=True)
	if form_ten and form_khach.la_gio_khoa(form_ten):
		# v1139 (anh Việt 28/12): bánh Sales chọn sẵn, khách chỉ điền thông tin. Ghi vào bản nháp thẻ Tạo đơn,
		# không lên đơn web; Sales kiểm rồi bấm Tạo đơn, khách thanh toán ở link của đơn.
		cua_lay = ""
		if tu_lay:
			diem, ly_do = _diem_lay(ma_diem)
			if ly_do:
				return {"ok": 0, "ly_do": ly_do}
			dia_chi = diem["a"]
			cua_lay = form_khach._cua_hang({"tu_lay": True, "diem_lay_ten": diem["n"], "dia_chi": diem["a"]}, {})
		so = form_so or {}
		nn = don.get("nguoi_nhan") if isinstance(don.get("nguoi_nhan"), dict) else None
		return form_khach.nop_thong_tin(form_ten, don, {
			"ten": ten, "sdt": dien_thoai, "nguoi_nhan": nn, "tu_lay": tu_lay, "dia_chi": dia_chi, "cua_hang_lay": cua_lay,
			"lat": so.get("lat", don.get("lat")), "lng": so.get("lng", don.get("lng")), "ma_dia_chi": so.get("ma_dia_chi"),
			"ngay_nhan": ngay, "chiec": chiec or [], "ghi_chu": (don.get("note") or "").strip(),
			"hoa_don": don.get("hoa_don") if isinstance(don.get("hoa_don"), dict) else None}, form_loi)
	if don.get("form"):
		form_loi = form_loi or (form_khach.kiem_form(form_ten) if form_ten else "form_khong_co")
		if form_loi:
			return {"ok": 0, "ly_do": form_loi}
	from vagabond import don_quay

	hd_loi = don_quay.loi_hoa_don_web(don.get("hoa_don"))
	if hd_loi:
		return {"ok": 0, "ly_do": "hoa_don_cong_ty", "chi_tiet": hd_loi}

	c = cfg()
	k = key(c, "pancake_api_key")
	if not k or not c.pancake_shop_id:
		return {"ok": 0, "ly_do": "chua_dien_khoa_pancake"}

	if tu_lay:
		# v586 (Codex #453): điểm nhận phải còn bật ở thẻ Cửa hàng ngay lúc
		# gửi. Trang khách có thể còn giữ danh sách cũ trong máy khách. Đây là
		# phép chặn sớm (đọc thường); phép quyết định nằm ngay trước lúc ghi.
		diem, ly_do = _diem_lay(ma_diem)
		if ly_do:
			return {"ok": 0, "ly_do": ly_do}
		dia_chi = diem["a"]
		don["diem_lay_ten"] = diem["n"]

	# v667: món của đợt "Đặc biệt tuần này" chỉ nhận trong giờ mở đơn và đúng
	# ngày giao của đợt. Trang khách đã khoá ngày khác, ở đây chặn lại vì ai
	# cũng gọi thẳng được. Đọc đợt hỏng thì ghi lỗi, không chặn đơn thường.
	from vagabond import dac_biet_tuan as dbt
	try:
		dot = dbt.dot_cong_khai()
		ma_dbt = dbt.ma_theo_khoa(dot) if dot else {}
	except Exception:
		frappe.log_error(frappe.get_traceback(), "Vagabond: không đọc được đợt Đặc biệt tuần này")
		dot, ma_dbt = None, {}
	hang_dbt = [{"ma": h["variation_id"], "sl": int(h.get("quantity") or 0)} for h in hang]
	ly_dbt = dbt.kiem_don(dot, hang_dbt, ma_dbt, ngay, dbt.luc_vn())
	if ly_dbt:
		return {"ok": 0, "ly_do": ly_dbt, "ngay_giao": list(dot.get("ngay_giao") or [])}
	# Đơn có món của đợt: xét lại giờ mở, giờ chốt, ngày giao và số lượng dưới
	# khoá đợt, ngay trước lúc ghi (Codex #579: bấm 19:59, tới lúc ghi đã 20:01).
	co_dbt = bool(dot) and bool(dbt.dong_cua_dot(hang_dbt, ma_dbt))

	# F21 cách B: tìm nonce ở trên, rồi mới đọc tồn tại lúc gửi. Nguồn
	# không đọc được thì nhận như cũ, nhưng phải báo Sales đối chiếu.
	from vagabond import ton_don_web
	# v697 (anh Việt gửi ảnh 27/11/2026): Ours Bûche nhận 23/12 bị từ chối "bánh
	# đặt trước, nhận trong 3 ngày tới" vì mã Bûche cũng có trên bảng BTP. Hàng của
	# mùa đang bán trên web theo lịch và hạn mức của Mùa vụ (kiểm ở dưới), không theo
	# luật ba ngày của bánh đặt trước thường. Đọc mùa MỘT lần cho cả hai phép.
	from vagabond import mua_vu_web

	try:
		mua_web = mua_vu_web.doc_mua_web()
		loi_mua = None
	except Exception:
		mua_web, loi_mua = None, frappe.get_traceback()
	try:
		# v671 (Minh Vũ 18/11/2026): món của đợt giữ số theo đợt (đã xét ở trên và
		# dưới khoá đợt), không xét tồn tủ hay Đủ decor như bánh đặt trước thường.
		nhac_ton = ton_don_web.kiem(mua_vu_web.bo_hang_mua(dbt.bo_mon_dot(hang, ma_dbt), mua_web), ngay)
	except Exception:
		ton_don_web.bao_loi(ngay)
		nhac_ton = []
	if nhac_ton:
		return {"ok": 0, "ly_do": "het_hang", "nhac": nhac_ton}

	# CHOT CHAN HAN MUC MUA VU (them 21/08/2026 cung dot dua hang mua vu len web).
	#
	# Trinh duyet da khoa nut o nhung mon het hang, nhung ai cung goi thang
	# endpoint nay duoc, va giua luc khach mo trang voi luc khach bam dat co the
	# da co nguoi khac mua mat. Hang mua vu la hang co han muc cung: ban lo mot
	# hop la mot loi hua khong giu duoc, khong phai mot dong so am tren bang.
	#
	# Goi thang kiem_han_muc chu khong goi kiem_truoc_khi_ban, vi ham kia co
	# _kiem_quyen() danh cho nhan vien, con day la khach vang lai.
	try:
		from vagabond import mua_vu

		nhac = mua_vu.kiem_han_muc(
			[{"item_code": h["variation_id"], "qty": h.get("quantity") or 0} for h in hang],
			ngay=ngay, khi_loi=lambda: ton_don_web.bao_loi(ngay),
		)
		if nhac:
			return {"ok": 0, "ly_do": "het_hang_mua_vu", "nhac": nhac}
	except Exception:
		# Hong phep kiem KHONG duoc chan don thuong. Ghi log roi di tiep: chan
		# nham ca tiem vi mot loi phu la cai gia dat hon nhieu so voi mot don
		# mua vu lot qua, ma Sales con xem lai don do truoc khi lam.
		ton_don_web.bao_loi(ngay)

	# v693 (anh Việt chốt 26/11/2026): hàng mùa vụ Giáng sinh có lịch nhận riêng
	# (Panettone chỉ nhận theo thứ đã cài và đặt trước đủ ngày, Bûche đặt trước đủ
	# ngày, không quá ngày kết thúc mùa) và sốt chấm tối đa 2 hũ mỗi bánh Panettone.
	# Trang khách đã khoá ngày sai, ở đây chặn lại vì ai cũng gọi thẳng được. Nằm
	# dưới phép tìm trùng nonce vì phụ thuộc ngày hôm nay và cài đặt của mùa. Đọc
	# mùa hỏng thì ghi lỗi, không chặn đơn thường.
	try:
		if loi_mua:
			raise RuntimeError(loi_mua)
		tu_choi_mua = mua_vu_web.kiem_don(hang, ngay, mua_web, don.get("items"), MAX_SL)
		if chiec and not tu_choi_mua:
			chiec = mua_vu_web.chot_chiec(chiec, (mua_web or {}).get("loai_theo_ma"))
	except Exception:
		frappe.log_error(frappe.get_traceback(), "Vagabond: không kiểm được lịch nhận hàng mùa vụ")
		tu_choi_mua = None
	if tu_choi_mua:
		return {"ok": 0, "ly_do": tu_choi_mua["ly_do"], "nhac": tu_choi_mua["nhac"]}

	# Tien banh TINH LAI o day theo gia ho so mon (QT-19). Con so trinh duyet
	# hien cho khach khong duoc dung de quyet mien phi giao.
	hang_goc = [dict(h) for h in hang]
	# v671: dòng đem đi kiểm và giữ tồn tủ, Đủ decor, refill (món của đợt giữ số theo đợt).
	# v697: hàng của mùa đang bán cũng không giữ theo tủ, BTP (giữ theo trần ngày của Mùa vụ).
	hang_ton = mua_vu_web.bo_hang_mua(dbt.bo_mon_dot(hang_goc, ma_dbt), mua_web)
	gia, ten_mon = _gia_va_ten([h["variation_id"] for h in hang_goc])
	tien_banh, _thieu_gia = don_web.tinh_tien_banh(hang_goc, gia)

	# v589: ưu đãi từ ERP, tính lại ở máy chủ bằng đúng bộ tính của quầy
	# (khuyen_mai.ap_web). Số giảm trình duyệt hiện chỉ để khách xem.
	ma_uu_dai = str(don.get("ma_uu_dai") or "").strip().upper()[:40]
	uu = _uu_dai_don(hang_goc, gia, ma_uu_dai, dien_thoai, ngay)
	# v645: ưu đãi đơn đầu tiên trên web (số đã xác thực qua Zalo, chưa từng có
	# đơn web, tiền bánh đủ ngưỡng). Không cộng với mã: giữ cái lớn hơn. Đơn
	# dùng ưu đãi này thì KHÔNG giữ mã hay lượt chương trình nào.
	uu_goc = uu
	tt_dau, ch_dau = _don_dau(dien_thoai, tien_banh)
	uu, _bo_ma = don_dau_web.tron(uu, tt_dau, bool(ma_uu_dai), ch_dau["giam"])
	dung_dau = bool(uu.get("don_dau"))
	if dung_dau:
		ma_uu_dai = ""
	# Số máy chủ vẫn là số chốt. Số khách đã thấy chỉ là mốc xác nhận: nếu
	# ưu đãi đổi trong lúc khách đọc giỏ, phải cho họ xem tổng mới rồi tự bấm
	# lại, kể cả khi thay đổi đó có lợi hơn cho khách.
	giam = int(uu.get("tong_giam") or 0)
	# Mã đã dùng/hết lượt phải nói đúng lý do ngay lần gửi đầu.
	# Nếu so số giảm trước, khách chỉ nhận `uu_dai_doi` không có
	# lý do, dù máy chủ đã biết mã không còn hợp lệ.
	if ma_uu_dai and uu.get("ly_do"):
		return {"ok": 0, "ly_do": "ma_uu_dai", "chi_tiet": uu["ly_do"]}
	# v652: điểm thành viên, trừ sau cùng trên tiền bánh còn lại (không trừ phí
	# giao). Khách chọn dùng điểm mà lúc gửi không còn dùng được (phiên hết, số
	# dư đổi, giỏ đổi làm trần đổi) thì cho khách xem lại, không tự bỏ điểm.
	dung_diem = don.get("dung_diem") is True or don.get("dung_diem") == 1
	dv = _diem_don(dien_thoai, tien_banh - giam, True) if dung_diem else None
	if dung_diem and (dv or {}).get("trang_thai") != "dung_duoc":
		return {"ok": 0, "ly_do": "diem_doi", "diem": _diem_hien(dv)}
	so_diem = int((dv or {}).get("dung") or 0)
	tien_diem = int((dv or {}).get("tien") or 0)
	giam_tong = giam + tien_diem
	try:
		giam_da_xem = int(float(don.get("giam_da_xem") or 0))
	except (TypeError, ValueError):
		giam_da_xem = 0
	if giam_tong != giam_da_xem:
		ap_doi = [{"ten": a.get("ten"), "giam": a.get("giam")} for a in uu.get("ap") or []]
		if tien_diem:
			ap_doi.append({"ten": TEN_DIEM, "giam": tien_diem})
		return {"ok": 0, "ly_do": "uu_dai_doi", "uu": {"giam": giam_tong, "ap": ap_doi}, "diem": _diem_hien(dv)}
	# Phi giao TINH LAI o day. Con so tu trinh duyet gui len chi de hien
	# cho khach xem, khong duoc dung lam so tien that.
	# Truyen luon moc gio khach chon, vi gia Ahamove doi theo gio.
	# Don tu lay thi khong goi Ahamove.
	bao_phi = None
	if not tu_lay:
		bao_phi = phi_giao(
			addr=dia_chi, lat=don.get("lat"), lng=don.get("lng"), luc_giao=ngay
		)
		# Ngoai vung giao thi KHONG tao don. Chan o trinh duyet roi van phai
		# chan lai o day, vi ai cung goi thang endpoint duoc.
		if bao_phi.get("ly_do") == "ngoai_vung_giao":
			return {
				"ok": 0,
				"ly_do": "ngoai_vung_giao",
				"khoang_cach": bao_phi.get("khoang_cach"),
				"ban_kinh": bao_phi.get("ban_kinh"),
			}
	# Ngưỡng miễn phí giao xét trên tiền bánh SAU ưu đãi.
	# v675: miễn phí giao chỉ trong bán kính (mặc định 7 km từ điểm xuất hàng).
	from vagabond import mien_phi_km
	bao_phi = mien_phi_km.gan_co(bao_phi, mien_phi_km.doc())
	# 28/12/2026: hộp Tết có mức riêng theo số hộp, tiền hộp không tính vào mức của bánh thường.
	hop_mp = mien_phi_km.hop_cua_mua((mua_web or {}).get("doc"))
	du_hop, tien_xet = mien_phi_km.xet_hop(tien_banh, giam, hang_goc, gia, hop_mp)
	phi = don_web.quyet_phi_giao(tien_xet, don_web.nguong_mien_phi(), tu_lay, bao_phi, du_hop)

	# Doi ma hang sang UUID truoc khi gui. Thieu mot ma la dung lai bao ngay,
	# con hon de Pancake tu choi ca don voi loi chung chung. Lam TRUOC khi ghi
	# ban ghi: loi o day la chac chan chua co don nao.
	# v731: món màu GỐC (0 đ) mà Pancake chưa có thì bỏ dòng đó và ghi lỗi cho kỹ
	# thuật, không chặn đơn bánh (dòng 0 đ không đổi tiền; màu vẫn nằm ở ghi chú in).
	mau_goc = mau_banh.ma_mau_goc(bang_mau)
	bo_mau_goc = []
	for i, h in enumerate(hang):
		vid = _uuid_tu_ma(c, k, h["variation_id"])
		if not vid and h["variation_id"] in mau_goc:
			bo_mau_goc.append(i)
			continue
		if not vid:
			return {"ok": 0, "ly_do": "khong_tim_thay_ma_hang", "ma": h["variation_id"]}
		h["variation_id"] = vid
	if bo_mau_goc:
		frappe.log_error(title="Vagabond: đơn web bỏ dòng màu bánh gốc",
			message="Pancake chưa có món màu gốc: " + ", ".join(hang[i]["variation_id"] for i in bo_mau_goc))
		hang = [h for i, h in enumerate(hang) if i not in bo_mau_goc]
		hang_goc = [h for i, h in enumerate(hang_goc) if i not in bo_mau_goc]

	nguoi_nhan = (don.get("nguoi_nhan") or {}) if isinstance(don.get("nguoi_nhan"), dict) else {}
	shop_id = c.pancake_shop_id

	body = {
		"shop_id": int(shop_id),
		"bill_full_name": ten,
		"bill_phone_number": dien_thoai,
		"bill_email": (don.get("email") or "").strip(),
		"shipping_address": {
			"full_name": (nguoi_nhan.get("ho_ten") or ten).strip(),
			"phone_number": _so(nguoi_nhan.get("dien_thoai")) or dien_thoai,
			# Pancake BO QUA full_address khi tao don - phai gui "address".
			# Don #91428 ngay 06/08/2026 la vet that: khach chon dia chi tu so,
			# phi giao tinh ra 26.000d (tuc dia chi co that), nhung don ve POS
			# co full_address rong tron, sales khong biet giao di dau. Do lai
			# bang PUT chi mot truong "address" thi Pancake tu tach ra duong,
			# phuong, tinh va tu dung lai full_address.
			"address": dia_chi,
			"full_address": dia_chi,
		},
		"items": hang,
		"note_print": (don.get("note_print") or "").strip(),
		"note": (don.get("note") or "").strip(),
		# partner_fee = tien tiem TRA cho ben giao (chi phi cua tiem).
		# shipping_fee = tien tiem THU cua khach. Phai gui ca hai, neu chi gui
		# partner_fee thi Pancake tinh cod = tien hang, ma QR chi thu tien banh,
		# thieu dung phan phi giao (don thu #91429 ngay 06/08/2026: QR ra
		# 680.000d trong khi phai thu 706.000d). Da kiem 07/08/2026: gui kem
		# shipping_fee thi Pancake tu cong cod = total_price + shipping_fee va
		# ma QR ra dung so.
		#
		# #367: truoc day ca hai o cung nhan mot con so. Nay tach that: don
		# duoc mien phi giao thi khach tra 0 nhung tiem van tra Ahamove.
		"partner_fee": int(phi.get("phi_ahamove") or 0),
		"shipping_fee": int(phi.get("phi_khach") or 0),
		"received_at_shop": tu_lay,
		"status": 0,
	}
	if giam_tong:
		body["items"] = _gan_giam_pancake(hang, hang_goc, gia, giam_tong)
	if phi.get("mien_phi"):
		# 21/10/2026: khach duoc mien phi giao tren web nhung sales nhin don
		# Pancake chi thay phi giao 0, tuong chua tinh nen thu them. Ghi ro
		# bang co va bang chu, o ca ghi chu noi bo lan ghi chu in.
		body["is_free_shipping"] = True
		chu_mp = cau_mien_phi_hop(hop_mp) if du_hop else cau_mien_phi(don_web.nguong_mien_phi())
		body["note_print"] = _them_dong(body.get("note_print"), chu_mp)
		body["note"] = _them_dong(body.get("note"), chu_mp)

	if form_ten:
		ten_sales = frappe.db.get_value("User", frappe.db.get_value(form_khach.DT, form_ten, "sales"), "full_name") or ""
		body["note"] = _them_dong(body.get("note"), form_khach.F.dong_sales(ten_sales))

	nguon = str(c.pancake_order_source_id or "").strip()
	if nguon:
		try:
			body["account"] = int(nguon)
		except ValueError:
			body["account_name"] = nguon

	if ngay:
		body["estimate_delivery_date"] = _ngay_pancake(ngay)

	the = _lam_sach_the(don.get("tags"))
	if the:
		body["tags"] = the

	hd = don.get("hoa_don") if isinstance(don.get("hoa_don"), dict) else None
	hd_pancake = _hoa_don_pancake(hd, cua_don.bat()) if hd else None
	if hd_pancake:
		body["invoice_info_list"] = hd_pancake

	# v638, v675: ba cách trả trước (chuyển khoản, thẻ quốc tế, ATM nội địa); tiền
	# mặt khi nhận bánh đã bỏ (giám đốc chốt 19/11/2026). Giá trị lạ, tiền mặt,
	# hoặc chọn thẻ khi cổng OnePay đang tắt (trang khách giữ danh sách cũ), về
	# chuyển khoản: biên nhận vẫn có mã VietQR để khách trả ngay.
	from vagabond import onepay as _op
	from vagabond import thanh_toan_web_thuan as ttt

	# v808: "Trả tại cửa hàng" chỉ nhận khi ô Mã giới thiệu là số nhân viên đang làm.
	nv_gt = False
	if ttt.chuan_pt(don.get("thanh_toan")) == ttt.PT_TAI_QUAY:
		from vagabond import gioi_thieu

		nv_gt = gioi_thieu.so_la_nhan_vien(don.get("ma_gioi_thieu"))
	thanh_toan = ttt.chuan_pt_don_moi(don.get("thanh_toan"), the_dung=_op.dung_duoc(), nv_gioi_thieu=nv_gt)
	from vagabond import goi_y_mua

	snapshot = {
		"mon": [
			{"ma": h["variation_id"], "ten": ten_mon.get(h["variation_id"]) or h["variation_id"],
			 "sl": int(h["quantity"]), "gia": int(float(gia.get(h["variation_id"]) or 0))}
			for h in hang_goc
		],
		# v668: món khách thêm từ khối Gợi ý mua thêm (để đo, chỉ đơn mới có).
		"goi_y": goi_y_mua.ma_goi_y(don.get("goi_y"), [h["variation_id"] for h in hang_goc]),
		# v681: từng chiếc bánh (lời chúc, cờ, thiệp) và mã viên ghi chú chọn nhanh,
		# chốt lúc đặt để biên nhận và đối soát đọc lại. Trang cũ không gửi thì không có khoá.
		**({"chiec": chiec_banh.anh_chup_chiec(chiec, ten_mon)} if chiec is not None else {}),
		"ghi_chu_nhanh": ghi_chu_nhanh,
		"gio_tre_nhat": chiec_banh.chuan_gio_tre(don.get("gio_tre_nhat"), ghi_chu_nhanh),
		"nguoi_dat": {"ho_ten": ten, "dien_thoai": dien_thoai, "email": (don.get("email") or "").strip()},
		"nguoi_nhan": {"ho_ten": (nguoi_nhan.get("ho_ten") or "").strip(),
			"dien_thoai": _so(nguoi_nhan.get("dien_thoai"))} if nguoi_nhan else None,
		"tu_lay": tu_lay,
		"dia_chi": dia_chi,
		# v684: phường mới khách chọn (biên nhận hiện tên phường, không hiện địa chỉ).
		**({"phuong": {"ma": phuong["ma"], "ten": phuong["ten"]}} if phuong else {}),
		"diem_lay_ten": (don.get("diem_lay_ten") or "").strip()[:80] if tu_lay else "",
		"ngay_nhan": ngay,
		"ghi_chu": body["note"],
		"ghi_chu_in": body["note_print"],
		"the": the,
		"hoa_don": {
			"tax_code": _so(hd.get("tax_code")).strip("0") and _so(hd.get("tax_code")), "name": (hd.get("name") or "").strip(),
			"address": (hd.get("address") or "").strip(), "email": (hd.get("email") or "").strip(),
		} if hd and (hd_pancake or (hd.get("name") or "").strip()) else None,
		"thanh_toan": thanh_toan,
		# v638: mã giới thiệu (số điện thoại nhân viên), chỉ giữ chữ số 8 đến 12 số.
		# Phần hoa hồng đọc khoá này; ở đây không làm gì thêm.
		"gioi_thieu_sdt": ttt.chuan_gioi_thieu(don.get("ma_gioi_thieu")),
		"phi": phi,
		"thieu_gia": _thieu_gia,
		# v652: giam là TỔNG giảm (ưu đãi + điểm): mọi nơi tính số phải thu
		# (thanh_toan_web_thuan.tien_ban_ghi, OnePay, mã QR) đọc đúng một số.
		"uu_dai": dict({"ma": ma_uu_dai, "giam": giam_tong, "ap": (uu.get("ap") or []) + (
			[{"ma": "", "ten": TEN_DIEM, "giam": tien_diem}] if tien_diem else [])},
			**({"don_dau": 1} if dung_dau else {}), **({"diem": {"so_diem": so_diem, "tien": tien_diem}} if so_diem else {})) if giam_tong else None,
	}

	ip, ua = _ip_va_trinh_duyet()

	# GHI BAN GHI TRUOC, COMMIT, roi moi goi Pancake. Khoa tep bao quanh phep
	# tim trung va phep ghi, de hai lan bam cung luc khong cung lot qua.
	# v645: đơn dùng ưu đãi đơn đầu tiên thì khoá thêm theo số, xét lại ngay
	# dưới khoá: hai đơn cùng số gửi cùng lúc chỉ một đơn được giảm.
	# v697: đơn có hàng của mùa đang bán thì khoá thêm theo ngày nhận và xét trần
	# mỗi ngày, ngày ngưng dưới khoá: hai đơn cùng ngày không cùng lấy chỗ cuối.
	co_mua_ngay = bool(mua_web and ngay and set(mua_web.get("ma_mua") or ()) & {h["variation_id"] for h in hang_goc})
	with don_web.khoa_ghi(khoa), (don_dau_web.khoa_so(dien_thoai) if dung_dau else contextlib.nullcontext()), \
			(dbt.khoa_suat(dot) if co_dbt else contextlib.nullcontext()), \
			(mua_vu_web.khoa_ngay(ngay) if co_mua_ngay else contextlib.nullcontext()):
		trung = don_web.tim_trung(khoa)
		if trung:
			return don_web.phan_hoi(trung, nonce, trung=True)
		if co_mua_ngay:
			# Kết thúc giao dịch đọc từ đầu yêu cầu để thấy đơn vừa commit của khách
			# khác và nút Ngưng nhận vừa bấm. Đọc hỏng thì ghi lỗi, không chặn đơn.
			frappe.db.commit()
			try:
				tc_ngay = mua_vu_web.xet_ngay_that(hang_goc, ngay, mua_web)
			except Exception:
				frappe.log_error(frappe.get_traceback(), "Vagabond: không xét được trần ngày mùa vụ")
				tc_ngay = None
			if tc_ngay:
				return {"ok": 0, "ly_do": tc_ngay["ly_do"], "nhac": tc_ngay["nhac"]}
		if co_dbt:
			# v667: đọc SAU khoá đợt. Kết thúc giao dịch đọc từ đầu yêu cầu để thấy
			# đơn vừa commit của khách khác và bản đợt Marketing vừa lưu (MariaDB
			# đọc thường thấy ảnh chụp cũ). Giờ lấy lại tại đây, không dùng giờ
			# lúc nhận yêu cầu: chờ giá, phí giao, khoá có thể vượt qua giờ chốt.
			frappe.db.commit()
			try:
				dot_x = dbt.dot_de_xet(dot, dbt.dot_cong_khai())
				ma_x = ma_dbt if dot_x is dot else dbt.hop_ma(ma_dbt, dbt.ma_theo_khoa(dot_x))
			except Exception:
				frappe.log_error(frappe.get_traceback(), "Vagabond: không đọc lại được đợt Đặc biệt tuần này")
				dot_x, ma_x = dot, ma_dbt
			hang_ton = mua_vu_web.bo_hang_mua(dbt.bo_mon_dot(hang_goc, ma_x), mua_web)
			ly_dbt = dbt.kiem_don(dot_x, hang_dbt, ma_x, ngay, dbt.luc_vn())
			if ly_dbt:
				return {"ok": 0, "ly_do": ly_dbt, "ngay_giao": list(dot_x.get("ngay_giao") or [])}
			if any(m.get("toi_da") for m in dot_x.get("mon_dt") or []):
				vuot = dbt.vuot_suat(dot_x, hang_dbt, ma_x, dbt.da_dat(dot_x, ma_x))
				if vuot:
					return {"ok": 0, "ly_do": dbt.HET_SUAT, "nhac": vuot}
		if dung_dau:
			# Kết thúc giao dịch đọc từ đầu yêu cầu để thấy đơn vừa commit.
			frappe.db.commit()
			if don_dau_web.da_dat_web(dien_thoai):
				return {"ok": 0, "ly_do": "uu_dai_doi", "uu": {
					"giam": int(uu_goc.get("tong_giam") or 0) if not uu_goc.get("ly_do") else 0,
					"ap": [{"ten": a.get("ten"), "giam": a.get("giam")} for a in (uu_goc.get("ap") or [])
						if not uu_goc.get("ly_do")],
				}}
		elif giam:
			# Kết thúc giao dịch đọc từ đầu yêu cầu, để lần tính lại dưới khoá đọc
			# ảnh chụp MỚI. Làm trước mọi khoá hàng khác (khoá điểm nhận #454
			# phải giữ tới commit ghi bản ghi).
			frappe.db.commit()
			uu2 = _giu_luot_uu_dai(uu, hang_goc, gia, ma_uu_dai, dien_thoai, ngay)
			if (int(uu2.get("tong_giam") or 0) != giam or uu2.get("ly_do")
					or _bo_ctkm(uu2) != _bo_ctkm(uu)):
				# Đơn khác vừa lấy lượt cuối, chương trình vừa tắt, hoặc lần tính
				# lại chọn chương trình KHÁC cái đã khoá (Codex #460 vòng 2).
				frappe.db.rollback()
				return {"ok": 0, "ly_do": "ma_uu_dai", "chi_tiet": uu2.get("ly_do") or
					"Ưu đãi vừa thay đổi (chương trình đã hết lượt hoặc vừa tắt). Quý khách xem lại tổng tiền rồi gửi lại."}
			uu = uu2
		if tu_lay:
			# Codex #454: xếp hàng với Marketing. Đọc lại điểm nhận bằng phép
			# khoá hàng nội dung web, giữ khoá tới commit ngay dưới, để điểm vừa
			# tắt hay đổi địa chỉ trong lúc đơn đang xử lý không lọt vào sổ.
			# Không khoá từ đầu hàm vì giữa đó còn gọi Pancake tra mã hàng.
			diem, ly_do = _diem_lay(ma_diem, khoa=True)
			if ly_do or (diem["a"], diem["n"]) != (dia_chi, don["diem_lay_ten"]):
				return {"ok": 0, "ly_do": ly_do or "diem_nhan_khong_con"}
		# Kiểm lần cuối và giữ trong cùng transaction tạo đơn. Lỗi hạ tầng
		# vẫn nhận theo cách B, nhưng thiếu hàng thật thì không tạo đơn.
		from vagabond import giu_ton_web
		frappe.db.savepoint("giu_ton_web")
		try:
			nhac_ton, giu_ton = giu_ton_web.kiem_va_giu(hang_ton, ngay)
			# v646 Codex 549: suất refill kiểm và giữ cùng transaction, không để
			# hai khách cùng lấy suất cuối (cửa ngoài chỉ đếm từ xa).
			nhac_rf, giu_rf = giu_ton_web.kiem_va_giu_refill(hang_ton, ngay)
			nhac_ton = list(nhac_ton or []) + list(nhac_rf or [])
		except Exception:
			frappe.db.rollback(save_point="giu_ton_web")
			ton_don_web.bao_loi(ngay)
			nhac_ton, giu_ton, giu_rf = [], None, None
		if nhac_ton:
			frappe.db.rollback()
			return {"ok": 0, "ly_do": "het_hang", "nhac": nhac_ton}
		if giu_ton:
			snapshot[giu_ton_web.O] = giu_ton
		if giu_rf:
			snapshot[giu_ton_web.O_RF] = giu_rf
		ban_ghi = don_web.tao_ban_ghi(nonce, {
			"ho_ten": ten,
			"dien_thoai": dien_thoai,
			"ngay_nhan": (ngay or "").replace("T", " ") or None,
			"tu_lay": 1 if tu_lay else 0,
			"thanh_toan": thanh_toan,
			"tien_banh": tien_banh,
			"phi_khach": phi.get("phi_khach") or 0,
			"phi_ahamove": phi.get("phi_ahamove") or 0,
			"tiem_chiu_phi": phi.get("tiem_chiu") or 0,
			"mien_phi_giao": 1 if phi.get("mien_phi") else 0,
			"trang_thai_phi": phi.get("trang_thai"),
			"khoa_chong_trung": khoa,
			"fbp": str(don.get("fbp") or "")[:250] if don_web.fb_hop_le(don.get("fbp")) else "",
			"fbc": str(don.get("fbc") or "")[:250] if don_web.fb_hop_le(don.get("fbc")) else "",
			"trinh_duyet": ua,
			# v835: khách đến từ đâu (Google Shopping, Facebook...), máy phân loại, không ném.
			"nguon_den": nguon_den.tu_don(don, form=bool(form_ten)),
			"snapshot": json.dumps(snapshot, ensure_ascii=False),
		})
		if form_ten:
			# v761: đánh dấu form Đã gửi dưới khoá dòng form, cùng giao dịch với bản ghi đơn:
			# hai thẻ trình duyệt cùng gửi một form thì chỉ một đơn qua.
			form_loi = form_khach.chot_form(form_ten, ban_ghi.name)
			if form_loi:
				frappe.db.rollback()
				return {"ok": 0, "ly_do": form_loi}
		if so_diem:
			# v652: trừ điểm trong cùng giao dịch với bản ghi, dưới khoá dòng khách.
			if diem_web.giu_diem(ban_ghi.name, dv["khach"], so_diem, tien_banh - giam) != so_diem:
				frappe.db.rollback()
				return {"ok": 0, "ly_do": "diem_doi", "diem": _diem_hien(_diem_don(dien_thoai, tien_banh - giam, True))}
		giu_ma = bool(giam and ma_uu_dai and khuyen_mai.ma_dung_mot_lan(ma_uu_dai))
		if giam and not dung_dau:
			# Giữ lượt TRONG khoá, theo ngày nhận (đúng ngày đã soát hạn mức), cùng
			# giao dịch với bản ghi. Ghi chú "Đơn web <mã>" là sợi dây để trả lại
			# khi Pancake từ chối hoặc việc định kỳ dọn đơn đã huỷ.
			gc = don_web.GHI_CHU_DON_WEB % ban_ghi.name
			try:
				if giu_ma and not khuyen_mai.giu_ma_mot_lan(ma_uu_dai, gc):
					# Hai đơn cùng gõ một mã dùng một lần: đơn sau dừng ở đây.
					frappe.db.rollback()
					return {"ok": 0, "ly_do": "ma_uu_dai", "chi_tiet": "Mã %s vừa được dùng cho một đơn khác." % ma_uu_dai}
				# Phép giữ CHẶT (Codex #460 vòng 2): lỗi là ném, không nuốt.
				khuyen_mai.giu_luot_web(uu.get("kq") or {}, khach=ten, sdt=dien_thoai,
					ngay=(ngay or "")[:10] or None, ghi_chu=gc)
			except Exception:
				frappe.db.rollback()
				frappe.log_error(title="Vagabond: giữ ưu đãi đơn web", message=frappe.get_traceback())
				return {"ok": 0, "ly_do": "ma_uu_dai",
					"chi_tiet": "Chưa giữ được ưu đãi lúc này. Quý khách thử gửi lại sau ít phút."}
		frappe.db.commit()

	if don.get("nhan_uu_dai") is True:
		# v617: khách TỰ tích ô "nhận tin món mới và ưu đãi" (ô để trống sẵn).
		# Ghi đồng ý Zalo và gọi điện vào sổ, nơi ghi Web, kèm câu đã tích. Ghi
		# sau khi đơn đã lưu và trong khối riêng: lỗi ở đây không bao giờ làm
		# hỏng đơn, chỉ ghi Error Log cho kỹ thuật.
		try:
			from vagabond import crm

			crm.ghi_dong_y_web(dien_thoai, ten, ban_ghi.name)
			frappe.db.commit()
		except Exception:
			frappe.db.rollback()
			frappe.log_error(title="Vagabond: ghi đồng ý nhận tin từ web", message=frappe.get_traceback())

	sn = don.get("sinh_nhat")
	if isinstance(sn, dict) and (sn.get("ngay") or sn.get("thang")):
		# v821 (anh Việt chọn C 15/12/2026): khách chọn ngày sinh ở giỏ hàng để
		# nhận quà sinh nhật Club. Ghi vào hồ sơ khi hồ sơ chưa có ngày sinh, sau
		# khi đơn đã lưu và trong khối riêng như ô nhận tin: lỗi không hỏng đơn.
		try:
			from vagabond import thanh_vien

			thanh_vien.ghi_sinh_nhat_tu_don(dien_thoai, ten, sn.get("ngay"), sn.get("thang"), ban_ghi.name)
			frappe.db.commit()
		except Exception:
			frappe.db.rollback()
			frappe.log_error(title="Vagabond: ghi ngày sinh từ đơn web", message=frappe.get_traceback())

	# KHONG tu gui lai: Pancake khong co co che chong trung cong khai nao de
	# dua vao, gui lai sau mot lan mat phan hoi la nguy co hai don.
	# NGOAI LE DUY NHAT (v598): Pancake tra loi ro rang la chan THE ("[tags]"),
	# tuc chua tao don. Khi do gui lai MOT lan, chi giu the khung gio, ghi cac the
	# con lai vao ghi chu, de mot cau hinh the ben Pancake khong lam hong ca don.
	ma_http, du_lieu, loi_mang = _gui_pancake(shop_id, k, body, ban_ghi.name)
	if la_loi_the(ma_http, du_lieu) and len(body.get("tags") or []) > 1:
		giu, chu = bot_the(body["tags"])
		body["tags"] = giu
		body["note_print"] = _them_dong(body.get("note_print"), chu)
		body["note"] = _them_dong(body.get("note"), chu)
		loi_gian.ghi("Vagabond: Pancake chan the don web",
			"%s: Pancake chan the, da gui lai chi the khung gio. Kiem cau hinh nhom the "
			"tren Pancake (nhom chi cho mot the). %s" % (ban_ghi.name, chu), fr=frappe)
		ma_http, du_lieu, loi_mang = _gui_pancake(shop_id, k, body, ban_ghi.name)

	kq = don_web.phan_loai_pancake(ma_http, du_lieu, loi_mang)
	don_web.cap_nhat_sau_pancake(ban_ghi, kq)
	frappe.db.commit()

	if kq["ket_qua"] == "da_nhan":
		# v609: tin "Đơn web mới" cho Sales, sau khi Pancake đã nhận. Không chặn đơn.
		from vagabond import tin_kho
		# Codex #495 P2: phí chưa rõ (Ahamove không báo được) KHÔNG ép thành 0;
		# truyền nguyên phi để tin nói "phí giao chưa rõ" thay cho một Tổng giả.
		tin_kho.bao_don_web_moi(ban_ghi.name, ten, ngay, tu_lay, don.get("diem_lay_ten"), dia_chi, snapshot["mon"],
			tien_banh - giam_tong, phi, kq.get("pancake_display_id") or kq.get("pancake_id"))
		frappe.db.commit()
		# v684 (anh Việt 22/11/2026): tin Zalo xác nhận đơn cho khách, nút mở
		# đúng trang biên nhận. Chưa khai mã mẫu thì thôi; không bao giờ chặn đơn.
		from vagabond import tin_xac_nhan_don

		tin_xac_nhan_don.xep(ban_ghi, nonce)

	if giam_tong and kq["ket_qua"] == "da_nhan":
		ma_don = kq.get("pancake_id")
		doc_lai = _doc_lai_don_pancake(shop_id, k, ma_don)
		mong_doi = int(tien_banh - giam_tong + (phi.get("phi_khach") or 0))
		thuc_te = _tong_pancake(doc_lai)
		if thuc_te != mong_doi:
			_bao_lech_tong_pancake(ma_don, mong_doi, thuc_te, ban_ghi.name)

	if giam:
		_tra_uu_dai_khi_tu_choi(kq, ma_uu_dai, giu_ma, ban_ghi.name)
	if so_diem:
		_tra_diem_khi_tu_choi(kq, ban_ghi.name)

	if form_ten:
		# v761: Pancake từ chối thì form mở lại cho khách sửa; nhận (hay chưa rõ) thì ghi đơn
		# vào hội thoại như Sales vừa lên đơn. Không bao giờ làm hỏng đơn của khách.
		if kq["ket_qua"] == "tu_choi":
			form_khach.tra_lai(form_ten)
		else:
			form_khach.sau_dat(form_ten, ban_ghi.name, don_web.phan_hoi(ban_ghi, nonce)["duong_dan"], form_so)

	if kq["ket_qua"] == "tu_choi":
		return {"ok": 0, "ly_do": kq["ly_do"]}

	don_web.xep_capi(ban_ghi.name, "GuiDon", ip=ip, ua=ua)
	return don_web.phan_hoi(ban_ghi, nonce)
