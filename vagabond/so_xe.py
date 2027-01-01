# -*- coding: utf-8 -*-
"""Sổ xe giao hàng (v1344, anh Việt 01/01/2027: "đưa vào lịch sử sửa của cái xe", "máy tự đề xuất là thấy
sao đổ xăng nhiều thế", "tự nhắc cho [người] có cái xe máy đấy").

Không có màn mới, không có sổ tiền mới. Mỗi xe là một dòng trong sổ Thiết bị và bảo trì, nhóm "Xe giao hàng"
(`Vagabond Thiet Bi`, bao_tri.py). Chuyện xảy ra với xe nằm ở hai nơi đã có, tệp này chỉ gộp lại để đọc:
- `Chi Phi Shipper`: nhân viên bỏ tiền đổ xăng, sửa xe rồi khai, Thu mua hoặc Kế toán duyệt và hoàn ứng;
- `Vagabond Bao Tri`: Kho ghi Bảo dưỡng, Đã sửa (tiền của tiệm), ai giữ xe cũng Ghi km được.

MỘT nguồn: hạn nhớt, mức xăng, chi phí của xe luôn TÍNH từ hai nơi đó, không cất kết quả ở đâu.
Cảnh báo chỉ để người duyệt xem lại, không chặn khai, không chặn duyệt. Tệp này KHÔNG tạo bút toán nào.

Mốc bảo dưỡng: Honda khuyên thay nhớt sau 1.000 km đầu rồi 6.000 km, chạy trên 1.000 km một tháng thì rút ngắn;
Yamaha 2.000 tới 3.000 km. Xe giao hàng chạy phố cả ngày nên mặc định lấy 2.000 km, Kho sửa được từng xe.

Phần THUẦN đứng trước vạch, phần chạm hệ đứng sau.
"""

import datetime
import re

NHOM_XE = "Xe giao hàng"
XE_GA, XE_SO, XE_DIEN, XE_TAI = "Xe tay ga", "Xe số", "Xe điện", "Xe tải nhỏ"
LOAI_XE = (XE_GA, XE_SO, XE_DIEN, XE_TAI)

HM_NHOT, HM_HOP_SO, HM_KIEM = "Thay nhớt", "Dầu hộp số", "Kiểm tra định kỳ"
HANG_MUC = (HM_NHOT, HM_HOP_SO, HM_KIEM, "Phanh", "Vỏ, ruột xe", "Bình điện", "Bugi, lọc gió", "Khác")
XANG = "Đổ xăng"
LOAI_SUA = ("Bảo trì xe", "Vá/thay vỏ xe")

KM_NHOT, NGAY_NHOT = 2000, 180
KM_HOP_SO, NGAY_HOP_SO = 10000, 730
KM_KIEM, NGAY_KIEM = 6000, 180
SAP_KM, SAP_NGAY, SAP_GIAY_TO = 300, 7, 15
KM_MOI_NGAY_TOI_DA = 300
LAU_KHONG_KM = 14

VUOT_XANG = 1.3
TRAN_L100 = {XE_GA: 4.0, XE_SO: 3.5}
KM_TOI_THIEU = 100
LECH_GIA = 0.15
CU_XE = 0.3

QUA, SAP, DUNG = "qua", "sap", "dung"
KM_TOI_DA, LIT_TOI_DA = 999999, 200


# ------------------------------------------------------------ phần thuần

def ngay(v):
	if isinstance(v, datetime.datetime):
		return v.date()
	if isinstance(v, datetime.date):
		return v
	try:
		return datetime.date.fromisoformat(str(v or "")[:10])
	except ValueError:
		return None


def doc_so(v, toi_da, le=False, tu_0=False):
	"""Số người gõ hoặc máy đọc: trống là None, sai dạng hay ngoài khoảng thì ValueError. tu_0: nhận cả 0. THUẦN."""
	if v is None or str(v).strip() == "":
		return None
	try:
		n = float(str(v).strip().replace(",", ".") if le else str(v).strip())
	except ValueError:
		raise ValueError("không đọc được số %s" % str(v)[:20])
	if not (0 <= n <= toi_da if tu_0 else 0 < n <= toi_da):
		raise ValueError("số %s nằm ngoài khoảng cho phép" % str(v)[:20])
	return round(n, 2) if le else int(round(n))


def doc_km(v):
	"""Số km trên đồng hồ. Xe mới là 0 km, khác với chưa biết (None): mọi chỗ so bằng "is None". Ô trên sổ là Data vì ô Int
	của Frappe lưu trống thành 0. THUẦN."""
	t = str(v if v is not None else "").strip()
	return doc_so(re.sub("[.,]", "", t) if re.fullmatch(r"\d{1,3}([.,]\d{3})+", t) else v, KM_TOI_DA, tu_0=True)


def km_da_luu(v):
	"""Số km đọc từ sổ. Chữ lạ (ghi thẳng vào cơ sở dữ liệu) thì coi như chưa biết: một dòng hỏng không được làm đứng
	danh sách máy và lượt nhắc của cả đội. Đường lưu đã chặn bằng doc_km. THUẦN."""
	try:
		return doc_km(v)
	except ValueError:
		return None


def ds_hang_muc(v):
	"""Chuỗi "Thay nhớt, Phanh" hay danh sách về đúng hạng mục có trong HANG_MUC. THUẦN.
	"Vỏ, ruột xe" có dấu phẩy nên dò theo tên, không cắt phẩy."""
	if isinstance(v, (list, tuple)):
		return [x for x in HANG_MUC if x in v]
	chu = str(v or "")
	return [x for x in HANG_MUC if x in chu]


def so_vn(n):
	return "{:,}".format(int(round(n or 0))).replace(",", ".")


def le_vn(n):
	return ("%.1f" % n).replace(".", ",")


def danh_dau_km(ds, km_dau=None, ngay_khai=None):
	"""Số km nào tin được: không lùi, không nhảy quá KM_MOI_NGAY_TOI_DA mỗi ngày. Ghi km_ok vào từng dòng, trả
	[(ngày, km)] tin được. Một lần gõ nhầm vì thế không làm hỏng hạn nhớt và mức xăng của cả xe. THUẦN."""
	ra, khai = [], ngay(ngay_khai)
	cho = [(khai, int(km_dau))] if km_dau is not None and khai else []
	for e in ds:
		n = ngay(e.get("ngay"))
		while cho and n and cho[0][0] <= n:
			_them_moc(ra, *cho.pop())
		if e.get("km") is not None and n:
			e["km_ok"] = _them_moc(ra, n, int(e["km"]))
	while cho:
		_them_moc(ra, *cho.pop())
	return ra


def _them_moc(moc, n, km):
	if moc:
		n0, km0 = moc[-1]
		if km < km0 or km - km0 > max(500, KM_MOI_NGAY_TOI_DA * ((n - n0).days + 1)):
			return False
	moc.append((n, km))
	return True


def toc_do(moc):
	"""Km mỗi ngày theo 90 ngày gần nhất có số km; chưa đủ 3 ngày thì 0. THUẦN."""
	if not moc:
		return 0.0
	cuoi = moc[-1]
	gan = [x for x in moc if (cuoi[0] - x[0]).days <= 90]
	so_ngay = (cuoi[0] - gan[0][0]).days
	return (cuoi[1] - gan[0][1]) / float(so_ngay) if so_ngay >= 3 else 0.0


def km_luc(moc, n):
	"""Số km ở ngày n: lần ghi gần nhất trước đó, không có thì lần ghi đầu. THUẦN."""
	truoc = [x[1] for x in moc if x[0] <= n]
	return truoc[-1] if truoc else (moc[0][1] if moc else None)


def km_nay(moc, hom_nay):
	"""Số km hôm nay, ước theo nhịp chạy gần đây. THUẦN."""
	if not moc:
		return None
	return int(round(moc[-1][1] + toc_do(moc) * max(0, (ngay(hom_nay) - moc[-1][0]).days)))


def _cau_han(ten, tt, con_km, con_ngay):
	if tt == QUA:
		if con_km is not None and con_km < 0:
			return "%s trễ khoảng %s km" % (ten, so_vn(-con_km))
		return "%s trễ %d ngày" % (ten, -con_ngay)
	if con_ngay == 0:
		return "%s hết hạn hôm nay" % ten if con_km is None else "%s hôm nay" % ten
	if con_km is not None:
		return "%s còn khoảng %s km, chừng %d ngày" % (ten, so_vn(con_km), con_ngay)
	return "%s còn %d ngày" % (ten, con_ngay)


def tinh_han(xe, ds, moc, hom_nay):
	"""Các mục tới hạn của một xe, gần nhất đứng đầu. Mỗi mục tới hạn theo km hoặc theo ngày, cái nào tới trước.
	Chưa có lần làm nào thì tính từ lúc khai xe. THUẦN.

	Trả [{k, ten, tt, han, con_km, con_ngay, cau, lan_cuoi}]."""
	hn, khai = ngay(hom_nay), ngay(xe.get("ngay_khai")) or ngay(hom_nay)
	nay, nhip, ra = km_nay(moc, hn), toc_do(moc), []
	muc = [("kiem_tra", HM_KIEM, KM_KIEM, NGAY_KIEM)]
	if xe.get("loai") != XE_DIEN:
		muc.insert(0, ("nhot", HM_NHOT, int(xe.get("km_nhot") or KM_NHOT), NGAY_NHOT))
	if xe.get("loai") == XE_GA:
		muc.append(("hop_so", HM_HOP_SO, KM_HOP_SO, NGAY_HOP_SO))
	for k, ten, ck_km, ck_ngay in muc:
		lan = [e for e in ds if ten in (e.get("hang_muc") or [])]
		goc = ngay(lan[-1]["ngay"]) if lan else khai
		if lan and lan[-1].get("km_ok"):
			km_goc = int(lan[-1]["km"])
		else:
			km_goc = km_luc(moc, goc)
		con_km = km_goc + ck_km - nay if nay is not None and km_goc is not None else None
		con_ngay = (goc + datetime.timedelta(days=ck_ngay) - hn).days
		theo_km = None
		if con_km is not None and con_km < con_ngay * max(nhip, 0.0001):
			theo_km = con_km
			con_ngay = int(con_km / nhip) if nhip > 0 and con_km > 0 else (0 if con_km >= 0 else -1)
		tt = QUA if con_ngay < 0 else (SAP if con_ngay <= SAP_NGAY or (theo_km is not None and theo_km <= SAP_KM) else DUNG)
		ra.append({"k": k, "ten": ten, "tt": tt, "con_km": theo_km, "con_ngay": con_ngay, "goc": goc.isoformat(),
			"han": (hn + datetime.timedelta(days=con_ngay)).isoformat(), "cau": _cau_han(ten, tt, theo_km, con_ngay),
			"lan_cuoi": {"ngay": goc.isoformat(), "km": km_goc} if lan else None})
	for k, ten in (("bao_hiem", "Bảo hiểm bắt buộc"), ("kiem_dinh", "Kiểm định khí thải")):
		h = ngay(xe.get("han_" + k))
		if not h:
			continue
		con = (h - hn).days
		tt = QUA if con < 0 else (SAP if con <= SAP_GIAY_TO else DUNG)
		ra.append({"k": k, "ten": ten, "tt": tt, "con_km": None, "con_ngay": con, "goc": h.isoformat(), "han": h.isoformat(),
			"cau": _cau_han(ten, tt, None, con), "lan_cuoi": None})
	hang = {QUA: 0, SAP: 1, DUNG: 2}
	return sorted(ra, key=lambda m: (hang[m["tt"]], m["con_ngay"]))


def giua(ds):
	ds = sorted(ds)
	n = len(ds)
	return None if not n else (ds[n // 2] if n % 2 else (ds[n // 2 - 1] + ds[n // 2]) / 2.0)


def gia_xang(ds, n):
	"""Giá một lít ở giữa các lần đổ quanh ngày n 30 ngày, cần từ 3 lần có ghi số lít. THUẦN."""
	gia = [e["tien"] / e["lit"] for e in ds if e.get("lit") and e.get("tien") and ngay(e["ngay"]) and abs((ngay(e["ngay"]) - n).days) <= 30]
	return giua(gia) if len(gia) >= 3 else None


def lit_cua(e, gia):
	"""Số lít của một lần đổ; hoá đơn không ghi lít thì suy từ số tiền và giá gần đó. THUẦN."""
	if e.get("lit"):
		return e["lit"]
	return e["tien"] / gia if gia and e.get("tien") else None


def _l100(do):
	km = do[-1][0] - do[0][0] if len(do) > 1 else 0
	return sum(x[1] for x in do[1:]) / km * 100 if km >= KM_TOI_THIEU else None


def tieu_hao(do, loai=""):
	"""Mức xăng ba lần đổ gần nhất so với mức quen của chính xe đó. do: [(km, lít)] theo thứ tự ngày.
	Cộng dồn nhiều lần đổ nên đổ không đầy bình cũng không lệch. Xe chưa đủ lịch sử thì so với mức trần của loại xe.
	THUẦN. Trả {gan, quen, vuot}: gan, quen là lít trên 100 km, vuot là phần trăm vượt hoặc 0."""
	gan = _l100(do[-4:]) if len(do) >= 4 else None
	quen = _l100(do[:-3]) if len(do) >= 7 else None
	moc = quen * VUOT_XANG if quen else TRAN_L100.get(loai)
	so = quen or TRAN_L100.get(loai)
	return {"gan": gan, "quen": quen, "vuot": int(round((gan / so - 1) * 100)) if gan and moc and gan > moc else 0}


def xet_khoan(e, truoc, xe, gia, giu=None):
	"""Những điều người duyệt nên nhìn lại ở một khoản khai. Chỉ nêu, không chặn. THUẦN.

	e: khoản đang xét; truoc: mọi chuyện của xe trước nó (đã danh_dau_km); gia: giá xăng quanh ngày đó;
	giu: {user, ten} người đang giữ xe. Trả danh sách câu."""
	ra, n = [], ngay(e.get("ngay"))
	if e.get("km") is not None and e.get("km_ok") is False:
		cu = [x["km"] for x in truoc if x.get("km_ok")] or [xe.get("km_dau") or 0]
		ra.append("Số km %s không khớp lần trước (%s km), xem lại ảnh đồng hồ." % (so_vn(e["km"]), so_vn(cu[-1])))
	if giu and giu.get("user") and e.get("nguoi") and giu["user"] != e["nguoi"]:
		ra.append("Xe đang giao cho %s giữ, người khai là người khác." % giu.get("ten"))
	if e.get("loai") == XANG:
		lit = lit_cua(e, gia)
		binh = xe.get("dung_tich_binh")
		if lit and binh and lit > binh * 1.05:
			ra.append("Đổ %s lít, bình xe chỉ %s lít." % (le_vn(lit), le_vn(binh)))
		if any(x.get("loai") == XANG and ngay(x["ngay"]) == n for x in truoc):
			ra.append("Xe này đã đổ xăng một lần trong ngày.")
		if e.get("lit") and gia and abs(e["tien"] / e["lit"] / gia - 1) > LECH_GIA:
			ra.append("Giá %s đ một lít, các lần khác quanh %s đ." % (so_vn(e["tien"] / e["lit"]), so_vn(gia)))
		if e.get("km_ok"):
			t = tieu_hao([(x["km"], lit_cua(x, gia)) for x in list(truoc) + [e] if x.get("loai") == XANG and x.get("km_ok") and lit_cua(x, gia)], xe.get("loai"))
			if t["vuot"]:
				ra.append("Xăng nhiều: %s lít trên 100 km, %s." % (le_vn(t["gan"]),
					"mức quen của xe là %s" % le_vn(t["quen"]) if t["quen"] else "cao hơn mức thường của %s" % str(xe.get("loai")).lower()))
	if HM_NHOT in (e.get("hang_muc") or []) and e.get("km_ok"):
		cu = [x for x in truoc if HM_NHOT in (x.get("hang_muc") or []) and x.get("km_ok")]
		ck = int(xe.get("km_nhot") or KM_NHOT)
		if cu and e["km"] - cu[-1]["km"] < ck / 2:
			ra.append("Vừa thay nhớt cách đây %s km, chu kỳ của xe là %s km." % (so_vn(e["km"] - cu[-1]["km"]), so_vn(ck)))
	return ra


def khai_trung(ds):
	"""{mã: mã khoản trước} các khoản có thể khai hai lần: trùng số hoá đơn và số tiền, hoặc cùng người, ngày, loại,
	số tiền. ds theo thứ tự cũ tới mới; khoản bị từ chối không tính. THUẦN."""
	thay, ra = {}, {}
	for r in ds:
		if r.get("trang_thai") == "Từ chối":
			continue
		tien, hd = int(r.get("so_tien") or 0), str(r.get("so_hoa_don") or "").strip().lower()
		khoa = [("n", r.get("shipper"), str(r.get("ngay")), r.get("loai"), tien)] + ([("h", hd, tien)] if hd else [])
		cu = [thay[k] for k in khoa if k in thay]
		if cu:
			ra[r["name"]] = cu[0]
		for k in khoa:
			thay.setdefault(k, r["name"])
	return ra


def tong_ket(xe, ds, moc, hom_nay):
	"""Con số của một xe: xăng 30 ngày, chi phí 12 tháng, tiền mỗi km, lời khuyên. THUẦN."""
	hn = ngay(hom_nay)
	tu30, tu12 = hn - datetime.timedelta(days=30), hn - datetime.timedelta(days=365)
	xang = [e for e in ds if e.get("loai") == XANG]
	gia = gia_xang(xang, hn)
	t = tieu_hao([(e["km"], lit_cua(e, gia)) for e in xang if e.get("km_ok") and lit_cua(e, gia)], xe.get("loai"))
	x30 = [e for e in xang if ngay(e["ngay"]) > tu30]
	nam = [e for e in ds if ngay(e["ngay"]) > tu12 and e.get("tien")]
	sua = [e for e in nam if e.get("sua")]
	trong = [x for x in moc if x[0] > tu12]
	km_nam = trong[-1][1] - trong[0][1] if len(trong) > 1 else 0
	t_sua, t_nam = sum(e["tien"] for e in sua), sum(e["tien"] for e in nam)
	moc30 = [x for x in moc if x[0] > tu30]
	khuyen = []
	if t["vuot"]:
		khuyen.append("Xe tốn xăng hơn %s %d%%. Kiểm áp suất lốp, lọc gió, bugi, phanh bó; xe vẫn tốt thì xem lại các lần đổ xăng."
			% ("mức quen" if t["quen"] else "mức thường của loại xe", t["vuot"]))
	gt = xe.get("gia_tri") or 0
	if gt and t_sua > gt * CU_XE:
		khuyen.append("Tiền sửa 12 tháng bằng %d%% giá trị xe. Cân nhắc thay xe." % round(t_sua * 100.0 / gt))
	return {"xang_lan": len(x30), "xang_tien": sum(e["tien"] or 0 for e in x30),
		"km30": moc30[-1][1] - moc30[0][1] if len(moc30) > 1 else 0,
		"l100": round(t["gan"], 1) if t["gan"] else None, "l100_quen": round(t["quen"], 1) if t["quen"] else None, "vuot": t["vuot"],
		"sua_tien": t_sua, "sua_lan": len(sua), "nam_tien": t_nam,
		"dong_km": int(round(t_nam / km_nam)) if km_nam >= KM_TOI_THIEU else None, "khuyen": khuyen}


def chuan_khoan(d):
	"""Các ô về xe trên một khoản khai. Trả (sạch, lỗi). Ô nào trống thì bỏ trống, không bắt buộc. THUẦN."""
	loi, sach = [], {}
	for k, ten, doc in (("so_km", "Số km", doc_km), ("so_lit", "Số lít", lambda v: doc_so(v, LIT_TOI_DA, True))):
		try:
			sach[k] = doc(d.get(k))
		except ValueError as e:
			sach[k] = None
			loi.append("%s: %s." % (ten, e))
	hm = d.get("hang_muc")
	sach["hang_muc"] = ", ".join(ds_hang_muc(hm)) if d.get("loai") in LOAI_SUA else ""
	sach["xe"] = str(d.get("xe") or "").strip() or None
	if not sach["xe"]:
		sach["so_km"] = None
	if d.get("loai") != XANG:
		sach["so_lit"] = None
	return sach, loi


def chuan_doc(v, kieu, hom_nay=None):
	"""Câu trả lời của AI thành các ô của form; không tin được thì bỏ. kieu: hoa_don, dong_ho, ca_vet, giay_to. THUẦN."""
	from vagabond.doc_so_cong_thuc import lay_json
	v = (v if isinstance(v, dict) else lay_json(v)) or {}
	ra = {}

	def so(k, tran, le=False, tu_0=False):
		try:
			n = doc_so(v.get(k), tran, le, tu_0)
		except ValueError:
			n = None
		if n is not None:
			ra[k] = n

	def chu(k, dai):
		t = " ".join(str(v.get(k) or "").split())[:dai]
		if t and t.lower() not in ("null", "none", "không rõ") and not set(t) & set("<>{}[]`"):
			ra[k] = t

	if kieu == "dong_ho":
		so("so_km", KM_TOI_DA, tu_0=True)
	elif kieu == "ca_vet":
		chu("bien_so", 20)
		chu("hang", 80)
		chu("so_seri", 80)
		chu("chu_xe", 120)
	elif kieu == "giay_to":
		for k in ("han_bao_hiem", "han_kiem_dinh"):
			n = ngay(v.get(k))
			if n and 2020 <= n.year <= (ngay(hom_nay) or datetime.date.today()).year + 6:
				ra[k] = n.isoformat()
	else:
		so("so_tien", 100000000)
		so("so_lit", LIT_TOI_DA, True)
		chu("so_hoa_don", 40)
		chu("nha_cung_cap", 120)
		n, hn = ngay(v.get("ngay")), ngay(hom_nay)
		if n and hn and 0 <= (hn - n).days <= 60:
			ra["ngay"] = n.isoformat()
		hm = ds_hang_muc(v.get("hang_muc"))
		if hm:
			ra["hang_muc"] = hm
	return ra


# ------------------------------------------------------------ phần chạm hệ

import frappe  # noqa: E402
from frappe.utils import cint, flt, nowdate  # noqa: E402

DT_MAY = "Vagabond Thiet Bi"
DT_GHI = "Vagabond Bao Tri"
DT_CP = "Chi Phi Shipper"
TU_CHOI = "Từ chối"
CAU_LAM = {"": "Làm xong thì khai ở Chi phí xăng xe - sửa xe, chụp hoá đơn và đồng hồ km.",
	"bao_hiem": "Mua xong gửi giấy cho Kho chụp vào sổ xe.", "kiem_dinh": "Làm xong gửi giấy cho Kho chụp vào sổ xe."}
GHI_DUONG, GHI_KM = "Bảo dưỡng", "Ghi km"
ANH_GIAY = ("anh_ca_vet", "anh_ca_vet_sau", "anh_bao_hiem", "anh_kiem_dinh")
O_GIAY = ANH_GIAY + ("chu_xe", "noi_giu_ca_vet")
TRUONG_XE = ["name", "ten_may", "loai", "bien_so", "dung_tich_binh", "km_dau", "km_nhot", "han_bao_hiem", "han_kiem_dinh",
	"gia_tri", "creation", "ngung"]


def ds_xe(ten=None, ca_ngung=False):
	"""{mã: dòng xe}. Hỏng đọc thì để lỗi bay ra, người gọi quyết."""
	loc = {"nhom": NHOM_XE}
	if ten is not None:
		loc["name"] = ["in", list(ten) or [""]]
	if not ca_ngung:
		loc["ngung"] = 0
	ra = {}
	for r in frappe.get_all(DT_MAY, filters=loc, fields=TRUONG_XE, order_by="ten_may asc", limit_page_length=0):
		ra[r.name] = {"name": r.name, "ten_may": r.ten_may, "loai": r.loai, "bien_so": r.bien_so or "", "km_dau": km_da_luu(r.km_dau),
			"km_nhot": cint(r.km_nhot) or KM_NHOT, "dung_tich_binh": flt(r.dung_tich_binh), "gia_tri": flt(r.gia_tri),
			"ngay_khai": r.creation, "han_bao_hiem": r.han_bao_hiem, "han_kiem_dinh": r.han_kiem_dinh}
	return ra


def su_kien(ten):
	"""{xe: [chuyện của xe, cũ tới mới]} gộp khoản nhân viên khai và nhật ký Kho ghi. Khoản bị từ chối không tính."""
	ra = {x: [] for x in ten}
	if not ra:
		return ra
	for r in frappe.get_all(DT_CP, filters={"xe": ["in", list(ra)], "trang_thai": ["!=", TU_CHOI]}, fields=["name", "xe", "ngay", "creation",
			"loai", "so_tien", "so_lit", "so_km", "hang_muc", "shipper", "ghi_chu", "nha_cung_cap", "anh_hoa_don", "trang_thai"], limit_page_length=0):
		ra[r.xe].append({"ma": r.name, "nguon": "khai", "ngay": str(r.ngay), "luc": str(r.creation), "loai": r.loai, "tien": flt(r.so_tien),
			"lit": flt(r.so_lit) or None, "km": km_da_luu(r.so_km), "hang_muc": ds_hang_muc(r.hang_muc), "nguoi": r.shipper,
			"ghi_chu": r.ghi_chu or "", "noi": r.nha_cung_cap or "", "anh": r.anh_hoa_don or "", "tt": r.trang_thai, "sua": r.loai in LOAI_SUA})
	for r in frappe.get_all(DT_GHI, filters={"thiet_bi": ["in", list(ra)]}, fields=["name", "thiet_bi", "ngay", "luc", "loai_ghi", "so_tien",
			"so_km", "hang_muc", "nguoi", "ho_ten", "ghi_chu", "loi", "anh"], limit_page_length=0):
		ra[r.thiet_bi].append({"ma": r.name, "nguon": "kho", "ngay": str(r.ngay), "luc": str(r.luc), "loai": r.loai_ghi, "tien": flt(r.so_tien),
			"lit": None, "km": km_da_luu(r.so_km), "hang_muc": ds_hang_muc(r.hang_muc), "nguoi": r.nguoi, "ten": r.ho_ten or "",
			"ghi_chu": " · ".join([x for x in (r.loi, r.ghi_chu) if x]), "noi": "", "anh": r.anh or "", "tt": "", "sua": r.loai_ghi in (GHI_DUONG, "Đã sửa")})
	for ds in ra.values():
		ds.sort(key=lambda e: (e["ngay"], e["luc"]))
	return ra


def nguoi_giu(ten):
	"""{xe: {user, ten}} người đã bấm nhận và đang giữ (tai_san_ban_giao là nguồn)."""
	if not ten:
		return {}
	from vagabond import tai_san_ban_giao as ts
	return {r.thiet_bi: {"user": r.nguoi_nhan, "ten": r.ho_ten} for r in frappe.get_all(ts.DT, filters={"thiet_bi": ["in", list(ten)],
		"trang_thai": ts.GIU}, fields=["thiet_bi", "nguoi_nhan", "ho_ten"], limit_page_length=0)}


def han_ca_doi(hom_nay, ten=None, ca_ngung=False):
	"""{xe: {xe, ds, moc, muc}} cho cả đội xe hoặc đúng danh sách. MỘT chỗ tính hạn cho danh sách, chi tiết, nhắc."""
	xe = ds_xe(ten, ca_ngung)
	sk = su_kien(list(xe))
	ra = {}
	for k, x in xe.items():
		moc = danh_dau_km(sk[k], x["km_dau"], x["ngay_khai"])
		ra[k] = {"xe": x, "ds": sk[k], "moc": moc, "muc": tinh_han(x, sk[k], moc, hom_nay)}
	return ra


def chi_tiet_xe(name, hom_nay=None):
	"""Khối xe ở chi tiết máy: hạn từng mục, số km, xăng, chi phí, lịch sử gộp. Người giữ xe, Kho, quản lý, Kế toán,
	Thu mua thấy đủ; nhân viên khác quét tem chỉ thấy hạn để báo hỏng."""
	hn = hom_nay or nowdate()
	d = han_ca_doi(hn, [name], True).get(name)
	if not d:
		return None
	giu = nguoi_giu([name]).get(name) or {}
	ra = {"bien_so": d["xe"]["bien_so"], "muc": d["muc"], "km": km_nay(d["moc"], hn), "km_cuoi": d["moc"][-1][1] if d["moc"] else None,
		"km_ngay": d["moc"][-1][0].isoformat() if d["moc"] else "", "cua_toi": 1 if giu.get("user") == frappe.session.user else 0}
	if not xem_duoc(name, giu):
		return ra
	ra["giay"] = {k: v or "" for k, v in frappe.db.get_value(DT_MAY, name, list(O_GIAY), as_dict=True).items()}
	ten = _ten_nguoi([e["nguoi"] for e in d["ds"]])
	ra["tong"] = tong_ket(d["xe"], d["ds"], d["moc"], hn)
	ra["tong"]["km_giao"] = _km_giao(giu.get("user"), hn)
	ra["lich_su"] = [{"ma": e["ma"], "nguon": e["nguon"], "ngay": e["ngay"], "loai": e["loai"], "tien": e["tien"], "lit": e["lit"], "km": e["km"],
		"km_sai": 1 if e.get("km_ok") is False else 0, "hang_muc": e["hang_muc"], "ten": e.get("ten") or ten.get(e["nguoi"]) or "", "noi": e["noi"],
		"ghi_chu": e["ghi_chu"], "anh": e["anh"], "tt": e["tt"], "sua": 1 if e["sua"] else 0} for e in reversed(d["ds"])]
	return ra


def _ten_nguoi(ds):
	ds = list({x for x in ds if x})
	return {r.name: r.full_name or r.name for r in frappe.get_all("User", filters={"name": ["in", ds]}, fields=["name", "full_name"],
		limit_page_length=0)} if ds else {}


def _km_giao(user, hom_nay):
	"""Km các chặng giao máy xếp tuyến cho người giữ xe trong 30 ngày: chỉ lượt đi, để đối chiếu thô với đồng hồ xe."""
	if not user:
		return 0
	return int(round(sum(flt(x) for x in frappe.get_all("Van Don", filters={"shipper": user, "trang_thai": "Đã giao",
		"ngay_giao": ["between", [frappe.utils.add_days(hom_nay, -30), hom_nay]]}, pluck="km_chang", limit_page_length=0))))


def cho_man_chi_phi(ds):
	"""Phần xe cho màn Chi phí xăng xe - sửa xe: xe để chọn (xe mình giữ đứng đầu), hạn của xe mình, và điều cần nhìn
	lại trên từng khoản đang hiện. Ghi thẳng ten_xe, canh_bao vào từng dòng."""
	hn, toi = nowdate(), frappe.session.user
	doi = han_ca_doi(hn, ca_ngung=True)
	giu = nguoi_giu(list(doi))
	ngung = {r.name for r in frappe.get_all(DT_MAY, filters={"nhom": NHOM_XE, "ngung": 1}, fields=["name"], limit_page_length=0)}
	ten = _ten_nguoi([r.get("shipper") for r in ds])
	for r in ds:
		r["ten_nguoi"] = ten.get(r.get("shipper")) or str(r.get("shipper") or "").split("@")[0]
		x = doi.get(r.get("xe"))
		r["ten_xe"] = ten_xe(x["xe"]) if x else ""
		r["canh_bao"] = []
	dong = {r["name"]: r for r in ds}
	for k, x in doi.items():
		xang = [e for e in x["ds"] if e["loai"] == XANG]
		for i, e in enumerate(x["ds"]):
			if e["ma"] in dong:
				cho = e["tt"] == "Chờ duyệt"
				dong[e["ma"]]["canh_bao"] = xet_khoan(e, x["ds"][:i], x["xe"], gia_xang(xang, ngay(e["ngay"])), giu.get(k) if cho else None)
	for ma, cu in _trung_quanh(ds).items():
		if ma in dong:
			dong[ma]["canh_bao"].insert(0, "Có thể khai hai lần, giống khoản %s." % cu)
	xe = [{"ma": k, "ten": ten_xe(x["xe"]), "cua_toi": 1 if (giu.get(k) or {}).get("user") == toi else 0, "giu": (giu.get(k) or {}).get("ten") or "",
		"muc": [m for m in x["muc"] if m["tt"] != DUNG], "km": x["moc"][-1][1] if x["moc"] else None, "loai": x["xe"]["loai"]}
		for k, x in doi.items() if k not in ngung]
	xe.sort(key=lambda x: -x["cua_toi"])
	return {"xe": xe, "hang_muc": list(HANG_MUC), "loai_sua": list(LOAI_SUA)}


def ten_xe(x):
	return x["ten_may"] + (" · " + x["bien_so"] if x["bien_so"] and x["bien_so"] not in x["ten_may"] else "")


def _trung_quanh(ds):
	"""Khai trùng xét trên mọi khoản từ 60 ngày trước khoản cũ nhất đang hiện, không chỉ các khoản đang hiện."""
	if not ds:
		return {}
	tu = frappe.utils.add_days(min(str(r["ngay"]) for r in ds), -60)
	return khai_trung(frappe.get_all(DT_CP, filters={"ngay": [">=", tu]}, fields=["name", "shipper", "ngay", "loai", "so_tien", "so_hoa_don",
		"trang_thai"], order_by="creation asc", limit_page_length=0))


def chuan_phieu(doc):
	"""Chi Phi Shipper.validate: khoản sửa trên Desk hay API cũng qua đúng bộ chuẩn hoá của app.
	Chỉ xét khi các ô này đổi: dòng cũ có chữ lạ không được làm kẹt việc duyệt, hoàn ứng."""
	if not doc.is_new() and not any(doc.has_value_changed(o) for o in ("loai", "xe", "so_km", "so_lit", "hang_muc")):
		return
	sach, loi = chuan_khoan({"loai": doc.loai, "xe": doc.xe, "so_km": doc.so_km, "so_lit": doc.so_lit or None, "hang_muc": doc.hang_muc})
	if loi:
		frappe.throw("<br>".join(frappe.utils.escape_html(x) for x in loi))
	if sach["xe"] and doc.has_value_changed("xe"):
		kiem_xe(sach["xe"])
	sach["so_km"] = None if sach["so_km"] is None else str(sach["so_km"])
	doc.update(sach)


def kiem_xe(ma):
	"""Mã xe người chọn: có thật, thuộc nhóm xe, còn dùng."""
	if ma and not frappe.db.exists(DT_MAY, {"name": ma, "nhom": NHOM_XE, "ngung": 0}):
		frappe.throw("Không thấy xe %s đang dùng. Chọn lại xe." % ma)


def kiem_anh(url):
	"""Ảnh riêng tư gửi kèm phiếu phải do chính người đang bấm tải lên và chưa gắn vào đâu, không thì ai biết đường dẫn
	cũng gắn được ảnh của người khác vào phiếu mình rồi xem. Frappe tự gắn ảnh vào phiếu lúc lưu (attach_files_to_document)."""
	if url and not [x for x in frappe.get_all("File", filters={"file_url": url, "owner": frappe.session.user}, fields=["attached_to_name"],
			limit_page_length=0) if not x.attached_to_name]:
		frappe.throw("Không thấy ảnh vừa chụp trên máy chủ. Chụp lại rồi gửi.")


def xem_duoc(name, giu=None):
	"""Ai thấy tiền, giấy tờ của xe: Kho, quản lý, Kế toán, Thu mua và người đang giữ xe."""
	from vagabond import bao_tri, van_don
	giu = nguoi_giu([name]).get(name) or {} if giu is None else giu
	return bao_tri.sua_duoc() or van_don._la_ke_toan() or giu.get("user") == frappe.session.user


@frappe.whitelist()
def xem_anh(xe=None, truong=None, khoan=None):
	"""Mở ảnh riêng tư của một xe: cà vẹt, giấy bảo hiểm, hoá đơn trong lịch sử xe. Kho và người giữ xe không có quyền
	đọc hai sổ này trên Desk nên mở qua đây, kiểm đúng xe trước."""
	if not frappe.db.exists(DT_MAY, {"name": str(xe or ""), "nhom": NHOM_XE}) or not xem_duoc(xe):
		frappe.throw("Không có quyền xem giấy tờ xe này.", frappe.PermissionError)
	if khoan:
		if truong not in ("anh_hoa_don", "anh_km") or frappe.db.get_value(DT_CP, khoan, "xe") != xe:
			frappe.throw("Không thấy ảnh này.")
		dt, ma = DT_CP, khoan
	else:
		if truong not in ANH_GIAY:
			frappe.throw("Không thấy ảnh này.")
		dt, ma = DT_MAY, xe
	url = frappe.db.get_value(dt, ma, truong)
	ten = url and frappe.db.get_value("File", {"file_url": url, "attached_to_doctype": dt, "attached_to_name": ma}, "name")
	if not ten:
		frappe.throw("Không thấy ảnh này.")
	f = frappe.get_doc("File", ten)
	frappe.local.response.update({"type": "download", "filename": f.file_name, "filecontent": f.get_content(encodings=[]), "display_content_as": "inline"})


HE_THONG = "Bạn chép số và chữ trên ảnh thành JSON. Chỉ chép thứ thấy trên ảnh, không đoán. Ô nào không thấy rõ thì để chuỗi rỗng."
HOI = {
	"hoa_don": "Ảnh là hoá đơn, biên lai đổ xăng hoặc sửa xe máy ở Việt Nam, hoặc màn hình trụ bơm xăng. Trả về DUY NHẤT một khối JSON:\n"
		'{"so_tien": "<tổng tiền trả, chỉ chữ số>", "so_lit": "<số lít xăng, dấu chấm cho phần lẻ>", "so_hoa_don": "<số hoá đơn>", '
		'"nha_cung_cap": "<tên cửa hàng>", "ngay": "<YYYY-MM-DD>", "hang_muc": ["<chỉ lấy trong danh sách: ' + "; ".join(HANG_MUC[:-1]) + '>"]}',
	"dong_ho": "Ảnh là mặt đồng hồ xe máy. Đọc tổng số km đã chạy (ODO), không lấy vận tốc, không lấy TRIP, bỏ chữ số phần mười nếu ô đó khác "
		'màu. Trả về DUY NHẤT: {"so_km": "<chỉ chữ số>"}',
	"ca_vet": "Ảnh là giấy đăng ký xe máy (cà vẹt) ở Việt Nam. Trả về DUY NHẤT: "
		'{"bien_so": "<biển số>", "hang": "<nhãn hiệu>", "so_seri": "<số khung>", "chu_xe": "<tên chủ xe>"}',
	"giay_to": "Ảnh là giấy chứng nhận bảo hiểm trách nhiệm dân sự hoặc giấy kiểm định khí thải của xe máy. Trả về DUY NHẤT: "
		'{"han_bao_hiem": "<ngày hết hạn bảo hiểm YYYY-MM-DD>", "han_kiem_dinh": "<ngày hết hạn kiểm định YYYY-MM-DD>"}',
}


@frappe.whitelist(methods=["POST"])
def doc_anh(anh=None, kieu=None):
	"""AI đọc ảnh hoá đơn, đồng hồ km, giấy tờ xe rồi trả các ô để màn điền. KHÔNG ghi gì: người khai xem lại rồi mới gửi."""
	from vagabond import bao_tri, van_don
	if not (bao_tri.sua_duoc() or van_don._khai_chi_phi_duoc()):
		frappe.throw("Tài khoản chưa được cấp quyền khai chi phí xe.", frappe.PermissionError)
	if kieu not in HOI:
		frappe.throw("Không có loại ảnh này.")
	ten = frappe.db.get_value("File", {"file_url": str(anh or "")[:300], "owner": frappe.session.user}, "name")
	if not ten:
		frappe.throw("Không thấy ảnh vừa chụp trên máy chủ. Chụp lại.")
	return chuan_doc(bao_tri.ai_doc_anh(ten, HE_THONG, HOI[kieu], "doc_anh_xe", 600), kieu, nowdate())


# ------------------------------------------------------------ nhắc

def viec(nguoi, vai):
	"""Việc cần làm loại xe_giao: người giữ xe thấy mục quá hạn, sắp tới hạn của xe mình; Thu mua, Kế toán thấy
	khoản chờ duyệt có điều cần nhìn lại."""
	from vagabond import van_don, viec_tu_dong as vtd
	hn, ra = nowdate(), []
	xe = ds_xe()
	giu = nguoi_giu(list(xe))
	cua = [k for k, g in giu.items() if g["user"] == nguoi]
	for k, d in (han_ca_doi(hn, cua) if cua else {}).items():
		for m in d["muc"]:
			if m["tt"] == DUNG:
				continue
			v = vtd.dong_viec("xe_giao", k, m["ten"], m["cau"], m["han"], m["tt"] == QUA)
			v.update({"tt": "qua_han" if m["tt"] == QUA else "sap_han", "tieu_de": ten_xe(d["xe"]), "muc": m["k"]})
			ra.append(v)
		if d["moc"] and (ngay(hn) - d["moc"][-1][0]).days > LAU_KHONG_KM:
			v = vtd.dong_viec("xe_giao", k, "Ghi số km", "Lần ghi trước %s, chụp đồng hồ xe" % d["moc"][-1][0].strftime("%d/%m"), hn, False)
			v.update({"tt": "cho_lam", "tieu_de": ten_xe(d["xe"]), "muc": "km"})
			ra.append(v)
	if van_don.QUYEN_KE_TOAN & set(vai):
		cho = frappe.get_all(DT_CP, filters={"trang_thai": "Chờ duyệt"}, fields=["name", "shipper", "ngay", "loai", "so_tien", "xe"], limit_page_length=0)
		if cho:
			cho_man_chi_phi(cho)
		for r in cho:
			if r["canh_bao"]:
				v = vtd.dong_viec("xe_giao", r["name"], "Xem lại khoản khai", r["canh_bao"][0], str(r["ngay"]), False)
				v.update({"tt": "cho_duyet", "tieu_de": "%s %s đ, %s" % (r["loai"], so_vn(r["so_tien"]), r["ten_nguoi"]), "muc": "duyet",
					"ben_cho": "Kế toán"})  # Thu mua, Kế toán duyệt; giám đốc không phải bấm
				ra.append(v)
	return ra


def co_viec(nguoi):
	"""Người giữ xe không mang vai bán hàng vẫn vào được Việc cần làm."""
	try:
		return nguoi in {g["user"] for g in nguoi_giu(list(ds_xe())).values()}
	except Exception:
		frappe.log_error(frappe.get_traceback(), "so_xe: co viec")
		return False


def nhac(hom_nay=None, ten=None):
	"""07:40 mỗi sáng: nhắc riêng người đang giữ xe. Sắp tới hạn nhắc một lần, trễ thì mỗi tuần một lần.
	Dấu đã nhắc nằm ở sổ tin (ô dau), không ở bộ nhớ đệm, nên xoá bộ nhớ đệm không làm điện thoại reo lại.
	ten: chỉ xét đúng các xe này (ca bench truyền xe của ca)."""
	from vagabond import kenh_zalo, viec_tu_dong as vtd
	hn = ngay(hom_nay or nowdate())
	doi = han_ca_doi(hn, ten)
	giu, n = nguoi_giu(list(doi)), 0
	for k, d in doi.items():
		for m in d["muc"] if k in giu else []:
			if m["tt"] == DUNG:
				continue
			dau = "xe:%s:%s:%s:%s:%s" % (k, giu[k]["user"][:60], m["k"], m["goc"], "sap" if m["tt"] == SAP else "qua%d-%02d" % hn.isocalendar()[:2])
			if frappe.db.exists("Vagabond Tin Kenh", {"ma_tin": "kho_xe_giao", "nguon": k, "dau": dau}):
				continue
			kenh_zalo.bao_hoac_ghi_loi("viec", "kho", "%s: %s" % (m["ten"], ten_xe(d["xe"])), [m["cau"] + ".", CAU_LAM.get(m["k"], CAU_LAM[""])],
				link=vtd._url("/chi-phi-van-don"), khoa=dau, nguon=k, ma_tin="kho_xe_giao", nguoi_giu=giu[k]["user"], chi_giu=1, vao_nhom=0,
				dau=dau, day=(m["ten"], "%s: %s." % (ten_xe(d["xe"]), m["cau"])))
			n += 1
	return n
