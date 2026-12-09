"""Sổ địa chỉ khách: tự gom địa chỉ cũ, nhập một lần từ Pancake (v751).

Anh Việt 08/12/2026: "Sổ địa chỉ khi nối thông tin khách thì sẽ tự đồng bộ luôn chứ
nhỉ? Em xuất hết danh sách sổ địa chỉ của khách trên Pancake để import vào hồ sơ
khách của ERP". Anh chọn chỉ nhập cho khách ĐÃ CÓ hồ sơ ERP (khớp số điện thoại);
khách mới có sổ ngay khi Sales nối khách trong Chat tư vấn khách.

Hai đường, cùng một hàm ghi (_them_vao_so) và cùng một phép so trùng (khoa_dia_chi):
1. gom_cho_khach(khach): khi nối khách (việc nền) hoặc khi mở sổ còn trống. Đọc Pancake
   theo số điện thoại của khách và các Vận đơn cùng số.
2. nhap_tu_pancake(): quản trị hệ thống bấm một lần, việc nền đọc hết khách Pancake
   (khoảng 45 nghìn khách, 100 khách một trang), chỉ ghi cho khách có hồ sơ ERP.

Dữ liệu khách chỉ đi giữa máy chủ Pancake và site, không qua repo, không ra trình duyệt.
"""

import re
import unicodedata

import frappe

DT_DC = "Vagabond Dia Chi Khach"
KHOA_TIEN_DO = "vagabond:nhap_dc_pancake"
CO_TRANG = 100
KENH_TU_LAY = "Khách tự lấy"


# ---------------------------------------------------------------- phép thuần

def _bo_dau(s):
	s = unicodedata.normalize("NFD", str(s or "")).replace("đ", "d").replace("Đ", "D")
	return "".join(ch for ch in s if unicodedata.category(ch) != "Mn")


def khoa_dia_chi(s):
	"""THUẦN: khoá so trùng hai địa chỉ: bỏ dấu, chữ thường, dấu câu thành một khoảng trắng,
	GIỮ ranh giới giữa các từ và dấu "/" của số nhà (Codex #689: "1/23" và "12/3" là hai nhà).
	"38 Tạ Hiện, P. Thạnh Mỹ Lợi" và "38 ta hien p thanh my loi" là một."""
	s = re.sub(r"[^a-z0-9/]+", " ", _bo_dau(s).lower())
	s = re.sub(r"\s*/\s*", "/", s)
	return re.sub(r"\s+", " ", s).strip()


def _dau_dia_chi(s):
	"""THUẦN: số nhà và tên đường (đoạn trước dấu phẩy đầu) đã chuẩn hoá, rỗng nếu đoạn đó không có
	chữ số hoặc dưới ba từ (như "Tầng 1"), để không coi nhầm mọi địa chỉ "Tầng 1, ..." là cửa hàng."""
	k = khoa_dia_chi(str(s or "").split(",")[0])
	return k if re.search(r"\d", k) and len(k.split()) >= 3 else ""


def la_dia_chi_cua_hang(dc, ds_ch):
	"""THUẦN: địa chỉ này là địa chỉ một cửa hàng của tiệm (đơn khách tự lấy ghi địa chỉ cửa hàng
	vào Vận đơn và vào sổ Pancake). Khớp cả địa chỉ, hoặc khớp số nhà và tên đường (Codex #689)."""
	k, d = khoa_dia_chi(dc), _dau_dia_chi(dc)
	for ch in ds_ch or []:
		kc = khoa_dia_chi(ch)
		if kc and (k == kc or (d and d == _dau_dia_chi(ch))):
			return True
	return False


def chin_so(s):
	"""THUẦN: chín số cuối của số điện thoại, rỗng nếu không đủ chín số."""
	so = re.sub(r"\D", "", str(s or ""))
	return so[-9:] if len(so) >= 9 else ""


_PHUONG = re.compile(r"(?:^|,)\s*((?:Phường|Phuong|P\.|Xã|Xa|Đặc khu|Thị trấn)\s*[^,]+)", re.I)
_TINH = re.compile(r"((?:Thành phố|TP\.?|Tỉnh)\s*[^,]+|Hồ Chí Minh|Ho Chi Minh|Hà Nội|Ha Noi)\s*,?\s*(?:Việt Nam|Vietnam)?\s*$", re.I)


def tach_phuong(dia_chi):
	"""THUẦN: (phường hoặc xã, tỉnh hoặc thành phố) đọc từ địa chỉ chữ, rỗng nếu không thấy.
	Chỉ để điền sẵn; Sales sửa được ở ô Phường."""
	s = str(dia_chi or "").strip()
	m = _PHUONG.search(s)
	phuong = re.sub(r"^P\.\s*", "Phường ", m.group(1).strip(), flags=re.I) if m else ""
	t = _TINH.search(s)
	tinh = t.group(1).strip() if t else ""
	return phuong[:140], tinh[:140]


def phuong_tinh(res):
	"""THUẦN: phường hoặc xã, tỉnh hoặc thành phố của một kết quả Goong (Place Detail). Lấy ô
	compound nếu Goong trả, không thì đọc từ địa chỉ chữ. Dùng để tách ô Phường ở thẻ Tạo đơn."""
	cp = (res or {}).get("compound") or {}
	ph, ti = tach_phuong((res or {}).get("formatted_address"))
	return {"phuong": str(cp.get("commune") or ph or "").strip()[:140], "tinh": str(cp.get("province") or ti or "").strip()[:140]}


def dia_chi_pancake(kh):
	"""THUẦN: các địa chỉ trong một bản ghi khách Pancake (dạng API khoá shop):
	[{dia_chi, nguoi_nhan, sdt_nhan}]. Bỏ địa chỉ quá ngắn, bỏ trùng."""
	ra, da = [], set()
	for a in (kh or {}).get("shop_customer_addresses") or []:
		dc = str(a.get("full_address") or a.get("address") or "").strip()
		k = khoa_dia_chi(dc)
		if len(dc) < 8 or not k or k in da:
			continue
		da.add(k)
		ra.append({"dia_chi": dc[:500], "nguoi_nhan": str(a.get("full_name") or "").strip()[:140],
			"sdt_nhan": re.sub(r"\D", "", str(a.get("phone_number") or ""))[:15]})
	return ra


def sdt_cua_pancake(kh):
	"""THUẦN: chín số cuối của mọi số điện thoại của một khách Pancake."""
	so = set()
	for x in (kh or {}).get("phone_numbers") or []:
		c = chin_so(x if isinstance(x, str) else (x or {}).get("phone_number"))
		if c:
			so.add(c)
	return so


def gom_van_don(ds):
	"""THUẦN: các dòng Vận đơn của một số điện thoại (mới nhất trước) gom theo địa chỉ (khoa_dia_chi).
	Mỗi địa chỉ lấy NGUYÊN một dòng đại diện: dòng mới nhất có toạ độ (cả cặp lat, lng của cùng dòng),
	không có thì dòng mới nhất; đếm số lần giao. Không cắt số địa chỉ: lượt gom sau lấy được phần còn
	lại sau khi lọc trùng (Codex #689). Bỏ Vận đơn khách tự lấy: địa chỉ trên đó là địa chỉ cửa hàng."""
	nhom, thu_tu = {}, []
	for r in ds or []:
		if r.get("kenh") == KENH_TU_LAY:
			continue
		dc = str(r.get("dia_chi") or "").strip()
		k = khoa_dia_chi(dc)
		if len(dc) < 8 or not k:
			continue
		g = nhom.get(k)
		if g is None:
			g = nhom[k] = {"dai_dien": r, "so_lan": 0, "lan_cuoi": r.get("ngay_giao")}
			thu_tu.append(k)
		g["so_lan"] += 1
		if r.get("lat") not in (None, "") and r.get("lng") not in (None, "") and g["dai_dien"].get("lat") in (None, ""):
			g["dai_dien"] = r
	ra = []
	for i, k in enumerate(thu_tu):
		g, r = nhom[k], nhom[k]["dai_dien"]
		co_toa = r.get("lat") not in (None, "") and r.get("lng") not in (None, "")
		ra.append({"dia_chi": str(r.get("dia_chi") or "").strip()[:500], "phuong": r.get("phuong") or "",
			"lat": r.get("lat") if co_toa else None, "lng": r.get("lng") if co_toa else None,
			"nguoi_nhan": r.get("nguoi_nhan") or "", "sdt_nhan": r.get("sdt_nhan") or "",
			"so_lan": g["so_lan"], "lan_cuoi": str(g["lan_cuoi"] or "") or None, "_i": i})
	ra.sort(key=lambda x: (-x["so_lan"], x["_i"]))
	for x in ra:
		x.pop("_i")
	return ra


def can_them(da_co, moi, ds_ch=()):
	"""THUẦN: lọc các địa chỉ mới chưa có trong sổ (theo khoa_dia_chi), giữ thứ tự. Bỏ địa chỉ cửa hàng
	(ds_ch): một nguồn lọc cho cả Vận đơn lẫn Pancake (Codex #689)."""
	da = {khoa_dia_chi(x) for x in da_co or []}
	ra = []
	for x in moi or []:
		k = khoa_dia_chi(x.get("dia_chi"))
		if k and k not in da and not la_dia_chi_cua_hang(x.get("dia_chi"), ds_ch):
			da.add(k)
			ra.append(x)
	return ra


# ---------------------------------------------------------------- chạm hệ

def _dia_chi_cua_hang():
	"""Địa chỉ mọi điểm bán, kể cả điểm đã tắt (đơn tự lấy cũ vẫn mang địa chỉ điểm đó)."""
	from vagabond import diem_ban

	return [d.get("dia_chi") for d in diem_ban.ds() if d.get("dia_chi")]


def _them_vao_so(khach, ds, nguon, ds_ch=None):
	"""Ghi các địa chỉ chưa có vào sổ của khách, bỏ địa chỉ cửa hàng. Trả số dòng đã thêm."""
	if not khach or not ds:
		return 0
	if ds_ch is None:
		ds_ch = _dia_chi_cua_hang()
	frappe.db.sql("select name from `tabCustomer` where name = %s for update", khach)
	da_co = frappe.get_all(DT_DC, filters={"khach": khach}, pluck="dia_chi", limit_page_length=500)
	moi = can_them(da_co, ds, ds_ch)
	co_md = bool(da_co)
	for i, x in enumerate(moi[:20]):
		phuong, tinh = x.get("phuong") or "", x.get("tinh") or ""
		if not phuong and not tinh:
			phuong, tinh = tach_phuong(x["dia_chi"])
		frappe.get_doc({"doctype": DT_DC, "khach": khach, "ten_goi": "Địa chỉ giao", "dia_chi": x["dia_chi"],
			"nguoi_nhan": x.get("nguoi_nhan") or "", "sdt_nhan": x.get("sdt_nhan") or "", "phuong": phuong, "tinh": tinh,
			"lat": x.get("lat") or None, "lng": x.get("lng") or None, "so_lan": x.get("so_lan") or 0,
			"lan_cuoi": x.get("lan_cuoi") or None, "nguon": nguon,
			"mac_dinh": 0 if (co_md or i) else 1}).insert(ignore_permissions=True)
	return len(moi[:20])


def _pancake_theo_sdt(so):
	"""Địa chỉ trên Pancake của khách có số này (khớp chín số cuối)."""
	import requests

	from vagabond.lib import PANCAKE, TIMEOUT, cfg, key

	c = cfg()
	k = key(c, "pancake_api_key")
	if not k or not c.pancake_shop_id or not so:
		return []
	try:
		r = requests.get("%s/shops/%s/customers" % (PANCAKE, c.pancake_shop_id),
			params={"api_key": k, "search": so}, timeout=TIMEOUT)
		r.raise_for_status()
	except Exception:
		frappe.log_error(title="Sổ địa chỉ: chưa đọc được Pancake", message=frappe.get_traceback())
		return []
	ra = []
	for kh in (r.json() or {}).get("data") or []:
		if chin_so(so) in sdt_cua_pancake(kh):
			ra.extend(dia_chi_pancake(kh))
	return ra


def _van_don_theo_sdt(so):
	c = chin_so(so)
	if not c:
		return []
	# Đọc từng dòng (mới nhất trước) rồi gom trong Python: mỗi địa chỉ giữ nguyên cặp toạ độ của một
	# Vận đơn, không ghép max(lat), max(lng) của hai dòng khác nhau (Codex #689).
	# Bỏ Vận đơn khách tự lấy ngay trong câu đọc để chúng không chiếm chỗ của LIMIT (Codex #689).
	ds = frappe.db.sql("""select dia_chi, phuong, lat, lng, nguoi_nhan, sdt_nhan, ngay_giao, kenh
		from `tabVan Don` where sdt like %s and ifnull(dia_chi, '') != '' and ifnull(kenh, '') != %s
		order by ngay_giao desc, creation desc limit 2000""", ("%" + c, KENH_TU_LAY), as_dict=True)
	return gom_van_don(ds)


def gom_cho_khach(khach, chi_khi_trong=False):
	"""Gom địa chỉ cũ của khách (Vận đơn trước, Pancake sau) vào sổ. Trả số dòng đã thêm."""
	if not khach or not frappe.db.exists("Customer", khach):
		return 0
	if chi_khi_trong and frappe.db.exists(DT_DC, {"khach": khach}):
		return 0
	so = frappe.db.get_value("Customer", khach, "mobile_no") or ""
	if not chin_so(so):
		return 0
	ds_ch = _dia_chi_cua_hang()
	n = _them_vao_so(khach, _van_don_theo_sdt(so), "Vận đơn", ds_ch)
	n += _them_vao_so(khach, _pancake_theo_sdt(so), "Pancake", ds_ch)
	return n


def gom_nen(khach):
	"""Việc nền sau khi Sales nối khách."""
	try:
		gom_cho_khach(khach)
		frappe.db.commit()
	except Exception:
		frappe.db.rollback()
		frappe.log_error(title="Sổ địa chỉ: gom địa chỉ khi nối khách", message=frappe.get_traceback())


def _la_quan_tri():
	return "System Manager" in frappe.get_roles()


@frappe.whitelist(methods=["POST"])
def nhap_tu_pancake():
	"""Nút "Nhập sổ địa chỉ từ Pancake" (quản trị hệ thống): xếp việc nền, không chờ."""
	if not _la_quan_tri():
		frappe.throw("Chỉ quản trị hệ thống được nhập sổ địa chỉ từ Pancake.", frappe.PermissionError)
	td = frappe.cache().get_value(KHOA_TIEN_DO) or {}
	if td.get("dang_chay"):
		return {"ok": 0, "td": td}
	frappe.cache().set_value(KHOA_TIEN_DO, {"dang_chay": 1, "trang": 0, "them": 0, "khach": 0}, expires_in_sec=6 * 3600)
	frappe.enqueue("vagabond.so_dia_chi._nhap_nen", queue="long", timeout=3 * 3600, job_id="nhap_dc_pancake", deduplicate=True)
	return {"ok": 1, "td": tien_do()}


@frappe.whitelist()
def tien_do():
	"""Tiến độ lần nhập gần nhất: {dang_chay, trang, tong_trang, khach, them, xong, loi}."""
	if not _la_quan_tri():
		return {}
	return frappe.cache().get_value(KHOA_TIEN_DO) or {}


def _ban_do_khach():
	"""{chín số cuối: mã khách ERP} của khách đang dùng. Số trùng nhiều khách thì bỏ (không đoán)."""
	m, trung = {}, set()
	for x in frappe.db.sql("select name, mobile_no from `tabCustomer` where disabled = 0 and ifnull(mobile_no, '') != ''", as_dict=True):
		c = chin_so(x.mobile_no)
		if not c:
			continue
		if c in m and m[c] != x.name:
			trung.add(c)
		m[c] = x.name
	for c in trung:
		m.pop(c, None)
	return m


def _nhap_nen():
	import requests

	from vagabond.khach_hang import la_khach_gop
	from vagabond.lib import PANCAKE, TIMEOUT, cfg, key

	c = cfg()
	k = key(c, "pancake_api_key")
	td = {"dang_chay": 1, "trang": 0, "tong_trang": 0, "khach": 0, "them": 0}
	if not k or not c.pancake_shop_id:
		frappe.cache().set_value(KHOA_TIEN_DO, dict(td, dang_chay=0, loi="Chưa khai khoá Pancake trong Cài đặt."), expires_in_sec=7 * 86400)
		return
	bd = _ban_do_khach()
	ds_ch = _dia_chi_cua_hang()
	trang = 1
	while True:
		try:
			r = requests.get("%s/shops/%s/customers" % (PANCAKE, c.pancake_shop_id),
				params={"api_key": k, "page_size": CO_TRANG, "page_number": trang}, timeout=max(TIMEOUT, 30))
			r.raise_for_status()
			j = r.json() or {}
		except Exception:
			frappe.log_error(title="Sổ địa chỉ: nhập từ Pancake dừng ở trang %s" % trang, message=frappe.get_traceback())
			td.update(dang_chay=0, loi="Pancake chưa trả lời ở trang %s. Bấm nhập lại: địa chỉ đã có không bị nhập trùng." % trang)
			break
		ds = j.get("data") or []
		td["tong_trang"] = int(j.get("total_pages") or 0)
		for kh in ds:
			ma = next((bd[s] for s in sdt_cua_pancake(kh) if s in bd), None)
			dc = dia_chi_pancake(kh)
			if not ma or not dc or la_khach_gop(ma):
				continue
			try:
				n = _them_vao_so(ma, dc, "Pancake", ds_ch)
				frappe.db.commit()
			except Exception:
				frappe.db.rollback()
				frappe.log_error(title="Sổ địa chỉ: chưa ghi được một khách", message=frappe.get_traceback())
				continue
			if n:
				td["khach"] += 1
				td["them"] += n
		td["trang"] = trang
		frappe.cache().set_value(KHOA_TIEN_DO, td, expires_in_sec=7 * 86400)
		if not ds or (td["tong_trang"] and trang >= td["tong_trang"]):
			td.update(dang_chay=0, xong=1)
			break
		trang += 1
	frappe.cache().set_value(KHOA_TIEN_DO, td, expires_in_sec=7 * 86400)
