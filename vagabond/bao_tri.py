# -*- coding: utf-8 -*-
"""Thiết bị và bảo trì: sổ tủ đông, tủ mát, máy lạnh của Kho (v838, anh Việt chọn hướng B 16/12/2026).

Vì sao có tệp này
-----------------
Kho nhận thêm việc vệ sinh định kỳ và gọi thợ sửa tủ đông, tủ mát, máy lạnh. Tủ đông vừa
phải thay block cả chục triệu vì quá bẩn: không ai nhớ lần vệ sinh trước là bao giờ. Đề xuất
và so sánh ba hướng ở docs/nghiep-vu/bao-tri-thiet-bi-de-xuat-16-12-2026.md (PR #804, Codex
rà đạt); anh Việt chọn hướng B: sổ thiết bị gọn của riêng app, không dùng Asset Maintenance.

Hai doctype nhỏ:
- `Vagabond Thiet Bi`: mỗi máy một dòng (tên, loại, điểm, bộ phận dùng, chỗ đặt, chu kỳ
  vệ sinh, thợ quen, tài sản kế toán nếu có).
- `Vagabond Bao Tri`: nhật ký, mỗi lần Vệ sinh, Báo hỏng, Đã sửa một dòng.

MỘT nguồn sự thật: hạn vệ sinh và trạng thái máy luôn TÍNH từ nhật ký (trang_thai_may), không
cất ở dòng máy. Lần vệ sinh trước khi có sổ (Kho khai lúc thêm máy) là mốc dự phòng.

Chi phí sửa chỉ là con số Kho ghi để xem chi phí năm của từng máy; tiền trả thợ vẫn đi Đề nghị
chi như cũ (liên kết, không ghi sổ mới). Tệp này KHÔNG tạo bút toán nào.

Nhắc: viec_tu_dong (việc "bao_tri_thiet_bi", tắt sẵn), Việc cần làm (loại bao_tri), tin Zalo
(5 mã: tin sáng Kho, máy hỏng/quá hạn cho Kho, Cửa hàng, Bếp, quá lâu lên Ban giám đốc).

Phần THUẦN đứng trước vạch, phần chạm hệ đứng sau.
"""

import datetime
import json
import re

# ------------------------------------------------------------ phần thuần

DT_MAY = "Vagabond Thiet Bi"
DT_GHI = "Vagabond Bao Tri"

# "Máy lạnh" là dàn lạnh trong phòng. Dàn nóng ngoài trời khai thành một máy riêng, tem QR riêng,
# chu kỳ riêng (anh Việt chọn tách dàn nóng 16/12/2026): mỗi máy vẫn một chu kỳ, không thêm cột.
LOAI_MAY = ("Tủ đông", "Tủ mát", "Máy lạnh", "Dàn nóng", "Khác")
# Chu kỳ mặc định khi thêm máy (số em khuyên, anh Việt chốt tách dàn nóng 90 ngày 16/12/2026).
# Kho sửa được từng máy. 0 là "không nhắc lịch" (máy chỉ ghi báo hỏng, sửa).
CHU_KY_MAC_DINH = {"Tủ đông": 30, "Tủ mát": 30, "Máy lạnh": 60, "Dàn nóng": 90, "Khác": 90}
CHU_KY_TOI_DA = 365

BO_PHAN_DUNG = ("Cửa hàng", "Bếp", "Kho")
GHI_VS = "Vệ sinh"
GHI_HONG = "Báo hỏng"
GHI_SUA = "Đã sửa"
LOAI_GHI = (GHI_VS, GHI_HONG, GHI_SUA)

LOI_HONG = ("Không lạnh", "Đóng tuyết dày", "Chảy nước", "Kêu to", "Không lên điện", "Khác")

TT_HONG = "Đang hỏng"
TT_QUA_HAN = "Quá hạn"
TT_SAP = "Sắp tới hạn"
TT_DUNG = "Đúng hạn"
TT_KHONG_NHAC = "Không nhắc lịch"
TT_NGUNG = "Ngưng dùng"
TRANG_THAI = (TT_HONG, TT_QUA_HAN, TT_SAP, TT_DUNG, TT_KHONG_NHAC, TT_NGUNG)
# Màu chip từng dòng (luật màn 2b điều 3): đỏ cần xử, vàng chờ, xanh xong, xám ngưng.
MAU_TT = {TT_HONG: "r", TT_QUA_HAN: "r", TT_SAP: "w", TT_DUNG: "g", TT_KHONG_NHAC: "n", TT_NGUNG: "n"}
# Trạng thái "cần làm": hiện ở Việc cần làm và chip Cần làm của màn.
CAN_LAM = (TT_HONG, TT_QUA_HAN, TT_SAP)
SAP_TOI_NGAY = 7

TOI_DA_TEN = 80
TOI_DA_CHU = 500

# Mã tin Zalo (kenh_zalo.TIN). Bậc 1 tới nhóm bộ phận dùng máy, bậc 2 tới Ban giám đốc.
TIN_SANG = "kho_bao_tri_sang"
TIN_BO_PHAN = {"Cửa hàng": "bh_bao_tri", "Bếp": "bep_bao_tri", "Kho": "kho_bao_tri"}
TIN_BGD = "bgd_bao_tri_qua_han"


def _gon(s, dai=None):
	t = " ".join(str(s or "").split())
	return t[:dai] if dai else t


def ngay(v):
	"""Chuỗi, date hoặc datetime ra date; rỗng hay hỏng thì None. THUẦN."""
	if v is None or v == "":
		return None
	if isinstance(v, datetime.datetime):
		return v.date()
	if isinstance(v, datetime.date):
		return v
	m = re.match(r"^(\d{4})-(\d{1,2})-(\d{1,2})", str(v).strip())
	if not m:
		return None
	try:
		return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
	except ValueError:
		return None


def doc_chu_ky(v):
	"""Số ngày chu kỳ người gõ. Trả (số, lỗi). 0 là "không nhắc lịch", giá trị người dùng
	đã chọn, không bị thay bằng mặc định (luật 14). Ô trống thì (None, "") để nơi gọi
	lấy mặc định theo loại máy. THUẦN."""
	if v is None:
		return None, ""
	t = str(v).strip().lower().replace("ngày", "").strip()
	if t == "":
		return None, ""
	if not t.isdigit():
		return None, "Chu kỳ vệ sinh ghi số ngày, ví dụ 30."
	n = int(t)
	if n > CHU_KY_TOI_DA:
		return None, "Chu kỳ vệ sinh tối đa %d ngày." % CHU_KY_TOI_DA
	return n, ""


def doc_tien(v):
	"""Tiền sửa người gõ ("1.200.000", "1200000 đ") ra số nguyên đồng, hoặc None khi ô
	trống. Có chữ lạ thì ValueError. THUẦN."""
	if v is None:
		return None
	if isinstance(v, (int, float)):
		if v < 0:
			raise ValueError("Chi phí sửa không âm.")
		return int(round(v))
	t = str(v).strip().lower()
	if not t:
		return None
	t = re.sub(r"(vnđ|vnd|đ|₫)$", "", t).strip().replace(".", "").replace(",", "").replace(" ", "")
	if not t.isdigit():
		raise ValueError("Chi phí sửa chỉ gồm chữ số, ví dụ 1.200.000.")
	return int(t)


def anh_hop_le(u):
	"""Ảnh là tệp công khai đã tải lên chính site (/files/...). Không nhận đường ngoài,
	tệp riêng, đường có ký tự lạ. THUẦN."""
	u = str(u or "").strip()
	if not u:
		return True
	return bool(re.match(r"^/files/[A-Za-z0-9._\-() ]{1,180}$", u)) and ".." not in u and not u.lower().endswith(".svg")


def chuan_may(d, diem_co):
	"""Đọc phiếu khai máy màn gửi lên. diem_co: {mã điểm: tên}. Trả (máy sạch, lỗi). THUẦN."""
	d = d or {}
	loi = []
	ten = _gon(d.get("ten_may"), TOI_DA_TEN)
	if len(ten) < 3:
		loi.append("Gõ tên máy, ví dụ Tủ đông đứng 2 cánh.")
	loai = _gon(d.get("loai"))
	if loai not in LOAI_MAY:
		loi.append("Chọn loại máy.")
	diem = _gon(d.get("diem"))
	if diem not in (diem_co or {}):
		loi.append("Chọn điểm đặt máy.")
	bp = _gon(d.get("bo_phan_dung"))
	if bp not in BO_PHAN_DUNG:
		loi.append("Chọn bộ phận dùng máy.")
	ck, l = doc_chu_ky(d.get("chu_ky_ngay"))
	if l:
		loi.append(l)
	elif ck is None:
		ck = CHU_KY_MAC_DINH.get(loai, 30)
	truoc = d.get("lan_ve_sinh_truoc")
	ln = ngay(truoc)
	if truoc not in (None, "") and ln is None:
		loi.append("Ngày vệ sinh lần trước không đọc được.")
	anh = _gon(d.get("anh"), 300)
	if not anh_hop_le(anh):
		loi.append("Ảnh máy phải chụp và tải trong app.")
	sach = {
		"ten_may": ten, "loai": loai, "diem": diem, "ten_diem": (diem_co or {}).get(diem, ""),
		"bo_phan_dung": bp, "cho_dat": _gon(d.get("cho_dat"), 140), "chu_ky_ngay": ck,
		"lan_ve_sinh_truoc": ln.isoformat() if ln else None, "tho": _gon(d.get("tho"), 140) or None,
		"tai_san": _gon(d.get("tai_san"), 140) or None, "anh": anh,
		"ngung": 1 if d.get("ngung") in (1, "1", True, "true") else 0,
		"ghi_chu": str(d.get("ghi_chu") or "").strip()[:TOI_DA_CHU],
	}
	return sach, loi


def chuan_ghi(loai, d, hom_nay):
	"""Đọc một lần ghi nhật ký. Trả (dòng sạch, lỗi). THUẦN.

	Vệ sinh: bắt buộc ảnh trước và ảnh sau (luật ảnh của Công việc của ca); ngày làm không
	ở tương lai, không quá 30 ngày trước (ghi bù). Báo hỏng: chọn ít nhất một lỗi hoặc ghi
	rõ. Đã sửa: tiền là số không âm hoặc để trống."""
	d = d or {}
	loi = []
	if loai not in LOAI_GHI:
		return None, ["Không có loại ghi %s." % (loai or "")]
	hn = ngay(hom_nay)
	nl = ngay(d.get("ngay")) if d.get("ngay") not in (None, "") else hn
	if nl is None:
		loi.append("Ngày làm không đọc được.")
	elif hn and (nl > hn or (hn - nl).days > 30):
		loi.append("Ngày làm phải từ 30 ngày trước tới hôm nay.")
	sach = {"loai_ghi": loai, "ngay": nl.isoformat() if nl else None,
		"ghi_chu": str(d.get("ghi_chu") or "").strip()[:TOI_DA_CHU]}
	if loai == GHI_VS:
		for k, ten in (("anh_truoc", "ảnh trước"), ("anh_sau", "ảnh sau")):
			v = _gon(d.get(k), 300)
			if not v:
				loi.append("Chụp %s khi vệ sinh." % ten)
			elif not anh_hop_le(v):
				loi.append("Ảnh %s phải chụp trong app." % ten.replace("ảnh ", ""))
			sach[k] = v
	if loai == GHI_HONG:
		ds = [x for x in (d.get("loi") or []) if x in LOI_HONG]
		if not ds and not sach["ghi_chu"]:
			loi.append("Chọn máy bị gì, hoặc ghi rõ ở ô Ghi thêm.")
		sach["loi"] = ", ".join(ds)
	if loai in (GHI_HONG, GHI_SUA):
		v = _gon(d.get("anh"), 300)
		if not anh_hop_le(v):
			loi.append("Ảnh phải chụp trong app.")
		sach["anh"] = v
	if loai == GHI_SUA:
		try:
			sach["so_tien"] = doc_tien(d.get("so_tien"))
		except ValueError as e:
			loi.append(str(e))
			sach["so_tien"] = None
		sach["de_nghi_chi"] = _gon(d.get("de_nghi_chi"), 140) or None
		sach["tho"] = _gon(d.get("tho"), 140) or None
	return sach, loi


def dang_hong(hong_luc, sua_luc):
	"""Máy còn hỏng: có lần báo hỏng sau lần Đã sửa gần nhất. THUẦN (chuỗi ISO so được)."""
	if not hong_luc:
		return False
	return not sua_luc or str(hong_luc) > str(sua_luc)


def han_ve_sinh(moc, chu_ky):
	"""Hạn vệ sinh kế tiếp = mốc + chu kỳ. Chu kỳ 0 hoặc thiếu mốc thì None. THUẦN."""
	m = ngay(moc)
	if m is None or not chu_ky:
		return None
	return m + datetime.timedelta(days=int(chu_ky))


def trang_thai_may(may, hom_nay):
	"""MỘT nguồn trạng thái của một máy. THUẦN.

	may: {ngung, chu_ky_ngay, vs_cuoi (ngày Vệ sinh cuối trong nhật ký), lan_ve_sinh_truoc,
	ngay_khai, hong_luc, sua_luc}. Mốc tính hạn là lần vệ sinh cuối trong nhật ký; chưa có thì
	lần vệ sinh trước khi có sổ Kho khai; chưa khai thì ngày thêm máy (máy mới coi như sạch).

	Trả {tt, han (date|None), con_ngay (int|None, âm là trễ), moc}."""
	hn = ngay(hom_nay)
	moc = ngay(may.get("vs_cuoi")) or ngay(may.get("lan_ve_sinh_truoc")) or ngay(may.get("ngay_khai"))
	ck = may.get("chu_ky_ngay")
	han = han_ve_sinh(moc, ck)
	con = (han - hn).days if (han and hn) else None
	if may.get("ngung"):
		tt = TT_NGUNG
	elif dang_hong(may.get("hong_luc"), may.get("sua_luc")):
		tt = TT_HONG
	elif han is None:
		tt = TT_KHONG_NHAC
	elif con < 0:
		tt = TT_QUA_HAN
	elif con <= SAP_TOI_NGAY:
		tt = TT_SAP
	else:
		tt = TT_DUNG
	return {"tt": tt, "han": han, "con_ngay": con, "moc": moc}


def cau_han(t):
	"""Câu ngắn về hạn cho dòng danh sách và tin Zalo. THUẦN."""
	con = t.get("con_ngay")
	if t.get("tt") == TT_NGUNG:
		return "đã ngưng dùng"
	if con is None:
		return "không nhắc lịch vệ sinh"
	if con < 0:
		return "vệ sinh trễ %d ngày" % (-con)
	if con == 0:
		return "hạn vệ sinh hôm nay"
	return "còn %d ngày tới hạn vệ sinh" % con


def bac_nhac(con_ngay, h1, h2):
	"""Máy quá hạn bao lâu thì nhắc bậc nào: 0 chưa, 1 nhóm bộ phận dùng máy, 2 Ban giám đốc.
	h1, h2 là số giờ của Cài đặt tự động hoá (mặc định 24, 72). Trễ tính theo ngày trọn:
	trễ N ngày là N*24 giờ. THUẦN."""
	if con_ngay is None or con_ngay >= 0:
		return 0
	gio = -con_ngay * 24
	if h2 and gio >= int(h2):
		return 2
	if h1 and gio >= int(h1):
		return 1
	return 0


def tin_bo_phan(bo_phan_dung):
	"""Mã tin bậc 1 theo bộ phận dùng máy. THUẦN."""
	return TIN_BO_PHAN.get(bo_phan_dung) or TIN_BO_PHAN["Kho"]


def dong_tin_sang(ds):
	"""Các dòng tin sáng nhóm Kho từ danh sách máy đã tính trạng thái. THUẦN.

	Thứ tự: đang hỏng, quá hạn (trễ nhiều trước), sắp tới hạn (gần trước). Không có số tiền
	(tin bộ phận Kho, kenh_zalo.khong_duoc_tien)."""
	hong = [m for m in ds if m["tt"] == TT_HONG]
	qua = sorted([m for m in ds if m["tt"] == TT_QUA_HAN], key=lambda m: m["con_ngay"])
	sap = sorted([m for m in ds if m["tt"] == TT_SAP], key=lambda m: m["con_ngay"])
	ra = []
	for m in hong:
		ra.append("Đang hỏng: %s, %s" % (m["ten_may"], m.get("ten_diem") or ""))
	for m in qua + sap:
		ra.append("%s, %s: %s" % (m["ten_may"], m.get("ten_diem") or "", cau_han(m)))
	return ra


def chi_phi_nam(ghi, hom_nay):
	"""Tổng tiền các lần Đã sửa trong năm dương lịch của hom_nay, và số lần. THUẦN."""
	hn = ngay(hom_nay)
	tong, lan = 0, 0
	for g in ghi or []:
		if g.get("loai_ghi") != GHI_SUA:
			continue
		n = ngay(g.get("ngay"))
		if n and hn and n.year == hn.year:
			lan += 1
			tong += int(g.get("so_tien") or 0)
	return tong, lan


def doc_json(s):
	if isinstance(s, dict):
		return s
	try:
		v = json.loads(s or "{}")
	except (TypeError, ValueError):
		return {}
	return v if isinstance(v, dict) else {}


# ------------------------------------------------------------ phần chạm hệ

import frappe  # noqa: E402
from frappe.utils import cint, flt, getdate, now_datetime, nowdate  # noqa: E402

VAI_KHO = {"Stock User", "Stock Manager", "Kiểm kê viên", "Nhan hang dieu chuyen"}
VAI_QUAN_LY = {"Sales Manager", "VGB - Quản lý cửa hàng", "Manufacturing Manager"}
VAI_GD = {"System Manager", "AP Giám đốc", "Giám đốc"}
# Khai máy, ghi Vệ sinh, Đã sửa: Kho, quản lý cửa hàng, quản lý bếp, giám đốc.
# Báo hỏng: mọi tài khoản nhân viên (quét tem QR trên máy).
VAI_SUA = VAI_KHO | VAI_QUAN_LY | VAI_GD
MA_VIEC = "bao_tri_thiet_bi"


def _vai():
	return set(frappe.get_roles())


def sua_duoc(vai=None):
	return bool(VAI_SUA & (vai if vai is not None else _vai()))


def _kiem_dang_nhap():
	u = frappe.session.user
	if not u or u == "Guest" or frappe.db.get_value("User", u, "user_type") != "System User":
		frappe.throw("Đăng nhập tài khoản nhân viên để mở Thiết bị và bảo trì.", frappe.PermissionError)


def _kiem_sua():
	_kiem_dang_nhap()
	if not sua_duoc():
		frappe.throw("Chỉ Kho, quản lý cửa hàng, quản lý bếp hoặc giám đốc ghi được việc này.", frappe.PermissionError)


def _diem():
	"""Điểm làm đang hoạt động (cùng danh mục Chấm công): {mã: tên}."""
	from vagabond import cham_cong
	return {d["ma"]: d.get("ten") or d["ma"] for d in cham_cong._cd()["diem"] if d.get("hoat_dong", 1)}


def _ten(user):
	if not user:
		return ""
	return frappe.db.get_value("User", user, "full_name") or user


def _kiem_anh_co(urls):
	"""Ảnh phải là tệp đã tải lên site (bảng File), không chỉ đúng dạng đường dẫn."""
	for u in urls:
		if u and not frappe.db.exists("File", {"file_url": u, "is_private": 0}):
			frappe.throw("Không thấy ảnh vừa chụp trên máy chủ. Chụp lại rồi lưu.")


def _kiem_lien_ket(tho=None, tai_san=None, de_nghi_chi=None):
	"""Mã danh mục người chọn được kiểm lại ở đường ghi (luật 12)."""
	if tho and not frappe.db.exists("Supplier", tho):
		frappe.throw("Không thấy thợ (nhà cung cấp) %s. Chọn lại trong danh sách." % tho)
	if tai_san and not frappe.db.exists("Asset", tai_san):
		frappe.throw("Không thấy tài sản %s. Chọn lại trong danh sách." % tai_san)
	if de_nghi_chi and not frappe.db.exists("Vagabond De Nghi Chi", de_nghi_chi):
		frappe.throw("Không thấy đề nghị chi %s. Chọn lại trong danh sách." % de_nghi_chi)


def _tong_hop_ghi(ten_may=None):
	"""Theo từng máy: ngày Vệ sinh cuối, lúc Báo hỏng cuối, lúc Đã sửa cuối. Một câu SQL cho
	cả sổ (không LIMIT): mỗi máy một dòng."""
	dk, ts = "", ()
	if ten_may is not None:
		dk, ts = " where thiet_bi in %s", (tuple(ten_may),)
	rows = frappe.db.sql("""select thiet_bi,
			max(case when loai_ghi=%%s then ngay end) as vs_cuoi,
			max(case when loai_ghi=%%s then luc end) as hong_luc,
			max(case when loai_ghi=%%s then luc end) as sua_luc
		from `tab%s`%s group by thiet_bi""" % (DT_GHI, dk), (GHI_VS, GHI_HONG, GHI_SUA) + ts, as_dict=True)
	return {r.thiet_bi: r for r in rows}


def _dong_may(m, tong, hom_nay):
	g = tong.get(m.name) or {}
	vao = {"ngung": cint(m.ngung), "chu_ky_ngay": cint(m.chu_ky_ngay), "vs_cuoi": g.get("vs_cuoi"),
		"lan_ve_sinh_truoc": m.lan_ve_sinh_truoc, "ngay_khai": m.creation,
		"hong_luc": str(g.get("hong_luc") or ""), "sua_luc": str(g.get("sua_luc") or "")}
	t = trang_thai_may(vao, hom_nay)
	return {
		"name": m.name, "ten_may": m.ten_may, "loai": m.loai, "diem": m.diem, "ten_diem": m.ten_diem or m.diem,
		"bo_phan_dung": m.bo_phan_dung, "cho_dat": m.cho_dat or "", "chu_ky_ngay": cint(m.chu_ky_ngay),
		"anh": m.anh or "", "ngung": cint(m.ngung), "tt": t["tt"], "mau": MAU_TT[t["tt"]],
		"han": t["han"].isoformat() if t["han"] else "", "con_ngay": t["con_ngay"],
		"moc": t["moc"].isoformat() if t["moc"] else "", "cau_han": cau_han(t),
		"hong_luc": str(g.get("hong_luc") or "")[:16],
	}


TRUONG_MAY = ["name", "ten_may", "loai", "diem", "ten_diem", "bo_phan_dung", "cho_dat", "chu_ky_ngay", "anh", "ngung",
	"lan_ve_sinh_truoc", "creation", "tho", "tai_san", "ghi_chu"]


def tinh_ca_so(hom_nay=None, ten_may=None):
	"""Mọi máy (hoặc đúng danh sách máy) kèm trạng thái tính từ nhật ký."""
	hom_nay = hom_nay or nowdate()
	if ten_may is not None and not list(ten_may):
		return []  # danh sách rỗng là "không máy nào", không phải "cả sổ"
	loc = {"name": ["in", list(ten_may)]} if ten_may is not None else {}
	may = frappe.get_all(DT_MAY, filters=loc, fields=TRUONG_MAY, order_by="ten_may asc", limit_page_length=0)
	tong = _tong_hop_ghi(ten_may)
	return [_dong_may(m, tong, hom_nay) for m in may]


def cong_tac_bat():
	"""Công tắc ở Cài đặt tự động hoá (tắt sẵn). Tắt thì không nhắc Zalo, không có dòng Việc cần làm."""
	try:
		from vagabond import viec_tu_dong as vtd
		c = vtd.cau_hinh().get(MA_VIEC) or {}
		return bool(c.get("bat")), c
	except Exception:
		frappe.log_error(frappe.get_traceback(), "bao_tri: đọc công tắc")
		return False, {}


# ------------------------------------------------------------ cửa cho màn

@frappe.whitelist()
def cai_dat():
	_kiem_dang_nhap()
	bat, _c = cong_tac_bat()
	return {"diem": [{"ma": k, "ten": v} for k, v in _diem().items()], "loai": list(LOAI_MAY),
		"chu_ky": CHU_KY_MAC_DINH, "bo_phan": list(BO_PHAN_DUNG), "loi_hong": list(LOI_HONG),
		"trang_thai": list(TRANG_THAI), "sua": 1 if sua_duoc() else 0, "nhac_bat": 1 if bat else 0,
		"sap_toi": SAP_TOI_NGAY, "hom_nay": nowdate()}


@frappe.whitelist()
def danh_sach():
	"""Mọi máy kèm trạng thái. Sổ chỉ vài chục máy: trả cả sổ, màn lọc và đếm chip trên cả sổ."""
	_kiem_dang_nhap()
	return {"ds": tinh_ca_so(), "hom_nay": nowdate()}


@frappe.whitelist()
def chi_tiet(name):
	_kiem_dang_nhap()
	if not name or not frappe.db.exists(DT_MAY, name):
		frappe.throw("Không thấy máy %s." % (name or ""))
	d = tinh_ca_so(ten_may=[name])[0]
	m = frappe.db.get_value(DT_MAY, name, ["tho", "tai_san", "ghi_chu", "lan_ve_sinh_truoc"], as_dict=True)
	ghi = frappe.get_all(DT_GHI, filters={"thiet_bi": name}, fields=["name", "loai_ghi", "ngay", "luc", "ho_ten",
		"anh_truoc", "anh_sau", "anh", "loi", "ghi_chu", "so_tien", "de_nghi_chi", "tho"],
		order_by="luc desc", limit_page_length=0)
	tong, lan = chi_phi_nam(ghi, nowdate())
	d.update({"tho": m.tho or "", "ten_tho": frappe.db.get_value("Supplier", m.tho, "supplier_name") if m.tho else "",
		"tai_san": m.tai_san or "", "ghi_chu": m.ghi_chu or "",
		"lan_ve_sinh_truoc": str(m.lan_ve_sinh_truoc or ""), "chi_phi_nam": tong, "lan_sua_nam": lan,
		"nam": getdate(nowdate()).year, "sua": 1 if sua_duoc() else 0,
		"ghi": [dict(g, luc=str(g.luc or "")[:16], ngay=str(g.ngay or ""), so_tien=flt(g.so_tien)) for g in ghi]})
	return d


@frappe.whitelist(methods=["POST"])
def luu_may(du_lieu=None, name=None):
	"""Thêm máy hoặc sửa máy. Kho, quản lý, giám đốc."""
	_kiem_sua()
	p, loi = chuan_may(doc_json(du_lieu), _diem())
	if loi:
		frappe.throw("Phiếu còn thiếu:<br>" + "<br>".join(loi))
	_kiem_lien_ket(tho=p["tho"], tai_san=p["tai_san"])
	_kiem_anh_co([p["anh"]])
	if name:
		if not frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT_MAY, (name,)):
			frappe.throw("Không thấy máy %s." % name)
		doc = frappe.get_doc(DT_MAY, name)
	else:
		doc = frappe.new_doc(DT_MAY)
	doc.update(p)
	doc.flags.vgb_bao_tri = True
	if doc.is_new():
		doc.insert(ignore_permissions=True)
	else:
		doc.save(ignore_permissions=True)
	return chi_tiet(doc.name)


def _ghi_trung(may, loai, nguoi, bay):
	"""Bấm hai lần: cùng người, cùng loại, cùng máy trong 2 phút thì là lần bấm trước."""
	tu = bay - datetime.timedelta(minutes=2)
	return frappe.db.get_value(DT_GHI, {"thiet_bi": may, "loai_ghi": loai, "nguoi": nguoi, "luc": [">=", tu]}, "name")


@frappe.whitelist(methods=["POST"])
def ghi(name, loai=None, du_lieu=None):
	"""Ghi nhật ký: Vệ sinh, Báo hỏng (mọi nhân viên), Đã sửa. Khoá dòng máy trước khi đọc
	trạng thái, hai người bấm cùng lúc không cùng đi qua."""
	_kiem_dang_nhap()
	if loai != GHI_HONG:
		_kiem_sua()
	if not name or not frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT_MAY, (name,)):
		frappe.throw("Không thấy máy %s." % (name or ""))
	m = frappe.get_doc(DT_MAY, name)
	nguoi, bay = frappe.session.user, now_datetime()
	# Bấm hai lần (mạng chậm): đọc SAU khoá dòng máy, lần sau trả kết quả lần trước, kể cả
	# Đã sửa (lần đầu đã làm máy hết hỏng, không báo lỗi "không có báo hỏng").
	if _ghi_trung(name, loai, nguoi, bay):
		return chi_tiet(name)
	p, loi = chuan_ghi(loai, doc_json(du_lieu), nowdate())
	if loi:
		frappe.throw("Phiếu còn thiếu:<br>" + "<br>".join(loi))
	if cint(m.ngung):
		frappe.throw("Máy đã ngưng dùng. Mở Sửa máy, bỏ Ngưng dùng rồi ghi.")
	trang = tinh_ca_so(ten_may=[name])[0]
	if loai == GHI_SUA and trang["tt"] != TT_HONG:
		frappe.throw("Máy không có báo hỏng nào đang chờ sửa. Tải lại màn.")
	_kiem_anh_co([p.get("anh_truoc"), p.get("anh_sau"), p.get("anh")])
	_kiem_lien_ket(tho=p.get("tho"), de_nghi_chi=p.get("de_nghi_chi"))
	doc = frappe.new_doc(DT_GHI)
	doc.update(p)
	doc.update({"thiet_bi": name, "ten_may": m.ten_may, "diem": m.diem, "luc": bay, "nguoi": nguoi, "ho_ten": _ten(nguoi)})
	doc.flags.vgb_bao_tri = True
	doc.insert(ignore_permissions=True)
	if loai == GHI_HONG:
		_bao_hong(m, doc)
	return chi_tiet(name)


def _link(name):
	from vagabond import viec_tu_dong as vtd
	return vtd._url("/thiet-bi-va-bao-tri?mo=%s" % name)


def _bao_hong(m, g):
	"""Máy hỏng: tin Zalo ngay cho Kho và nhóm bộ phận dùng máy. Mỗi lần báo một khoá.
	Mỗi nhánh ghi mã tin bằng chữ (ca thu_tin_zalo_604 dò nơi phát)."""
	from vagabond import kenh_zalo
	dong = ["%s, %s%s" % (m.ten_may, m.ten_diem or m.diem, (", " + m.cho_dat) if m.cho_dat else ""),
		"Bị gì: %s" % ("; ".join([x for x in (g.loi, g.ghi_chu) if x]) or "chưa ghi"),
		"Người báo: %s" % g.ho_ten, "Kho gọi thợ, sửa xong mở máy bấm Đã sửa."]
	tieu = "Máy hỏng: %s" % m.ten_may
	khoa = "bt_hong:%s" % g.name
	kenh_zalo.bao_hoac_ghi_loi("canh_bao", "kho", tieu, dong, link=_link(m.name), khoa=khoa, nguon=m.name,
		ma_tin="kho_bao_tri")
	if m.bo_phan_dung == "Cửa hàng":
		kenh_zalo.bao_hoac_ghi_loi("canh_bao", "kho", tieu, dong, link=_link(m.name), khoa=khoa + ":bh", nguon=m.name,
			ma_tin="bh_bao_tri")
	elif m.bo_phan_dung == "Bếp":
		kenh_zalo.bao_hoac_ghi_loi("canh_bao", "kho", tieu, dong, link=_link(m.name), khoa=khoa + ":bep", nguon=m.name,
			ma_tin="bep_bao_tri")


TT_DNC = {"Nhap": "Nháp", "Cho duyet": "Chờ duyệt", "Cho giam doc": "Chờ giám đốc", "Cho ke toan": "Chờ kế toán",
	"Hoan tat": "Hoàn tất", "Da chi": "Đã chi", "Bi tra lai": "Bị trả lại"}


@frappe.whitelist()
def ds_de_nghi_chi(tim=None):
	"""Đề nghị chi để liên kết khi ghi Đã sửa: phiếu chính người đang ghi lập trong 90 ngày,
	chưa huỷ. Không đọc phiếu của người khác."""
	_kiem_sua()
	from frappe.utils import add_days
	loc = {"nguoi_tao": frappe.session.user, "creation": [">=", add_days(nowdate(), -90)], "trang_thai": ["!=", "Da huy"]}
	from vagabond import tim_kiem
	loc = tim_kiem.them_loc(loc, "Vagabond De Nghi Chi", _gon(tim, 60), ["name", "ten_khoan_chi"], 500)
	rows = frappe.get_all("Vagabond De Nghi Chi", filters=loc,
		fields=["name", "ten_khoan_chi", "tong_tien", "trang_thai", "creation"], order_by="creation desc", limit_page_length=0)
	return [{"name": r.name, "ten": r.ten_khoan_chi or r.name, "tien": flt(r.tong_tien), "tt": TT_DNC.get(r.trang_thai, r.trang_thai or ""),
		"ngay": str(r.creation)[:10]} for r in rows]


@frappe.whitelist()
def ds_tho(tim=None):
	"""Thợ quen: nhà cung cấp đang dùng, tìm theo tên.

	Không LIMIT (Codex #804): hộp chọn trên app chỉ lọc danh sách đã nhận, nên phải tải đủ mọi nhà
	cung cấp đang dùng thì gõ tên thợ nằm sau 50 tên đầu mới tìm thấy. Hai cột, vài trăm dòng."""
	_kiem_sua()
	tim = _gon(tim, 60)
	from vagabond import tim_kiem
	# Một phép tìm chung (v583): gõ có dấu, không dấu đều ra.
	loc = tim_kiem.them_loc({"disabled": 0}, "Supplier", tim, ["name", "supplier_name"], 500)
	rows = frappe.get_all("Supplier", filters=loc, fields=["name", "supplier_name"], order_by="supplier_name asc",
		limit_page_length=0)
	return [{"name": r.name, "ten": r.supplier_name or r.name} for r in rows]


# ------------------------------------------------------------ Việc cần làm, nhắc

def viec(vai, ten_may=None):
	"""Dòng Việc cần làm loại bao_tri: máy đang hỏng, quá hạn, sắp tới hạn. Chỉ khi công tắc
	bật. Ai thấy loại này do ma trận viec_can_lam quyết."""
	bat, _c = cong_tac_bat()
	if not bat:
		return []
	from vagabond import viec_tu_dong as vtd
	ra = []
	for m in tinh_ca_so(ten_may=ten_may):
		if m["tt"] not in CAN_LAM:
			continue
		phu = "%s · %s" % (m["ten_diem"], ("báo hỏng " + m["hong_luc"][5:16]) if m["tt"] == TT_HONG else m["cau_han"])
		d = vtd.dong_viec("bao_tri", m["name"], "Bảo trì máy", phu, m["han"] or m["hong_luc"][:10], m["tt"] != TT_SAP)
		if m["tt"] == TT_SAP:
			d["tt"] = "sap_han"
		elif m["tt"] == TT_HONG:
			d["tt"] = "dang_hong"
		d["tieu_de"] = m["ten_may"]
		ra.append(d)
	return ra


def lam_nhac(c, bay, ten_may=None):
	"""Nhịp 15 phút (viec_tu_dong.HANH_DONG). Giờ chạy (06:00): MỘT tin sáng cho nhóm Kho
	liệt kê máy hỏng, quá hạn, sắp tới hạn. Mỗi lượt: máy quá hạn quá h1 giờ nhắc nhóm bộ phận
	dùng máy, quá h2 giờ nhắc Ban giám đốc; mỗi máy mỗi hạn nhắc một lần mỗi bậc.
	ten_may: chỉ xét đúng các máy này (ca bench truyền máy của ca, luật #592)."""
	from vagabond import kenh_zalo, viec_tu_dong as vtd
	ds = tinh_ca_so(getdate(bay), ten_may)
	ngay_s = getdate(bay).isoformat()
	if vtd.den_gio(c.get("gio"), bay):
		dong = dong_tin_sang(ds)
		khoa = "bt_sang:%s" % ngay_s
		if dong and vtd._chua_bao(khoa):
			kenh_zalo.bao_hoac_ghi_loi("viec", "kho", "Vệ sinh, sửa máy hôm nay (%d máy)" % len(dong),
				dong[:15] + (["và %d máy nữa" % (len(dong) - 15)] if len(dong) > 15 else []) +
				["Vệ sinh xong mở máy, chụp ảnh trước, sau, bấm Đã vệ sinh."],
				link=vtd._url("/thiet-bi-va-bao-tri"), khoa=khoa, ma_tin="kho_bao_tri_sang")
			vtd._da_bao(khoa)
	h1, h2 = cint(c.get("han")), cint(c.get("han2"))
	for m in ds:
		if m["tt"] != TT_QUA_HAN:
			continue
		bac = bac_nhac(m["con_ngay"], h1, h2)
		dong = ["%s, %s: %s (hạn %s)." % (m["ten_may"], m["ten_diem"], m["cau_han"], getdate(m["han"]).strftime("%d/%m")),
			"Nhắc Kho vệ sinh ngay; vệ sinh xong mở máy bấm Đã vệ sinh."]
		if bac >= 2:
			khoa = "bt_bgd:%s:%s" % (m["name"], m["han"])
			if vtd._chua_bao(khoa):
				kenh_zalo.bao_hoac_ghi_loi("canh_bao", "kho", "Máy quá hạn vệ sinh %d ngày" % (-m["con_ngay"]), dong,
					link=_link(m["name"]), khoa=khoa, nguon=m["name"], ma_tin="bgd_bao_tri_qua_han")
				vtd._da_bao(khoa)
		if bac >= 1:
			khoa = "bt_bp:%s:%s" % (m["name"], m["han"])
			if vtd._chua_bao(khoa):
				ma = tin_bo_phan(m["bo_phan_dung"])
				tieu = "Máy quá hạn vệ sinh: %s" % m["ten_may"]
				if ma == "bh_bao_tri":
					kenh_zalo.bao_hoac_ghi_loi("canh_bao", "kho", tieu, dong, link=_link(m["name"]), khoa=khoa,
						nguon=m["name"], ma_tin="bh_bao_tri")
				elif ma == "bep_bao_tri":
					kenh_zalo.bao_hoac_ghi_loi("canh_bao", "kho", tieu, dong, link=_link(m["name"]), khoa=khoa,
						nguon=m["name"], ma_tin="bep_bao_tri")
				else:
					kenh_zalo.bao_hoac_ghi_loi("canh_bao", "kho", tieu, dong, link=_link(m["name"]), khoa=khoa,
						nguon=m["name"], ma_tin="kho_bao_tri")
				vtd._da_bao(khoa)


def tinh_hinh():
	"""Cột Gần nhất ở Cài đặt tự động hoá."""
	ds = tinh_ca_so()
	if not ds:
		return "Chưa khai máy nào ở màn Thiết bị và bảo trì", "x"
	can = [m for m in ds if m["tt"] in (TT_HONG, TT_QUA_HAN)]
	sap = [m for m in ds if m["tt"] == TT_SAP]
	if can:
		return "%d máy hỏng hoặc quá hạn, %d sắp tới hạn" % (len(can), len(sap)), "r"
	return ("%d máy sắp tới hạn" % len(sap)) if sap else ("%d máy, đều đúng hạn" % len(ds)), ("y" if sap else "g")
