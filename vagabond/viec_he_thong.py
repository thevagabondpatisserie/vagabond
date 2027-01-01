# -*- coding: utf-8 -*-
"""v1163: việc làm trên hệ thống trong thẻ Việc của ca. Máy đọc dữ liệu để biết xong hay chưa.

Anh Việt 28/12/2026: "Phải làm được việc trên hệ thống nữa. Và hệ thống phải là người giám sát nhân viên." Cùng ngày
anh chọn "Cả 8 việc: khoá 3, nhắc 5" và dặn "nhớ cho công tắc để tắt nhé phòng mấy bạn khiếu nại".

- Không có nút Đã xong: phiếu xử lý xong thì việc tự xong.
- Khoá (chốt két, nhận hàng chuyển, đơn đang giao): còn việc thì chưa Ra ca được. Kẹt thật thì báo Không làm được
  kèm lý do, vẫn Ra ca, nhưng điểm là 0 cho tới khi quản lý chấp nhận lý do.
- v1334 đếm bánh cuối ngày (anh Việt 01/01/2027: "Mấy cái việc mà đếm số này thì em phải cho vào việc cứng, nếu mà không
  làm thì sẽ không check out được"): cũng khoá, cho người về sau cùng có quyền đếm ở từng quầy và ở tủ Sales.
- v1351 (anh Việt 01/01/2027: "Có nút đó vào trong tất cả các việc để chủ động thêm bớt"): việc nào cũng có đủ ba nút Khoá Ra ca,
  Chỉ nhắc, Tắt. Việc thêm sau này cũng vậy.
- Nhắc: không giữ người, chỉ tính điểm và báo quản lý.
- Lúc Ra ca máy ghi kết quả từng việc thành một dòng Vagabond Viec Ca (cau_hinh = MA_CH): hết việc 10 điểm, còn việc 0;
  trong 24 giờ sau mà phiếu được xử lý xong thì thành Xong muộn, 5 điểm. Điểm vào thẳng màn Điểm hoàn thành việc có sẵn.
- Chỉ tính phiếu phát sinh từ lúc việc được bật (mốc `tu`), không bắt ai gánh tồn cũ.

Phần THUẦN ở trên, phần chạm hệ ở dưới.
"""

import datetime
import hashlib
import json

import frappe

MA_CH = "he_thong"
TEN_CH = "Việc trên hệ thống"
TAT, NHAC, KHOA = 0, 1, 2
CHO_KHACH_GIO = 2      # khách chờ quá chừng này giờ mới tính
O_CHUA_VE, O_CHUA_VE_BOI = "vgb_chua_ve_ngay", "vgb_chua_ve_boi"  # v1210: ngày Kho bấm Hàng chưa về, ai bấm
XONG_MUON_GIO = 24     # xử lý xong trong chừng này giờ sau Ra ca thì là Xong muộn
QUEN_RA_GIO = 2        # ca hết quá chừng này giờ mà chưa bấm Ra ca thì máy tự ghi kết quả
SAP_VAO_PHUT = 60      # đồng nghiệp chưa vào ca, trễ quá chừng này thì coi như không tới

# ma, tên, nấc lúc cài mới (0 tắt, 1 nhắc, 2 khoá), đơn vị đếm, việc phải làm. Việc nào cũng đổi được đủ ba nấc trên màn
# Giao việc tự động. Thêm một việc mới: một dòng ở đây, một hàm trong NGUON, một nhánh ở con_treo và _co_truoc.
VIEC = (
	("chot_ket", "Chốt két", KHOA, "ca", "Người về sau cùng ở quầy chốt ca, đếm tiền trong két."),
	("nhan_hang", "Nhận hàng chuyển tới", KHOA, "phiếu", "Kho D1, Kho NVHTN: mở phiếu, đếm hàng, bấm Đã nhận."),
	("giao_hang", "Kết thúc đơn đang giao", KHOA, "đơn", "Đơn mình đang giao phải bấm Đã giao hoặc Không giao được."),
	("dem_banh", "Đếm bánh cuối ngày", KHOA, "món", "Người về sau cùng ở quầy, ở Sales đếm hết bánh trong tủ ở tấm Đếm bánh."),
	("cong_thuc_moi", "Công thức món mới", KHOA, "món", "Món mới tới hạn mà Bếp chưa gửi phiếu Đề xuất công thức, hoặc Kế toán chưa duyệt phiếu từ hôm trước. Chỉ giữ người phụ trách."),
	("dem_nhap", "Đếm phiếu nhập kho", NHAC, "phiếu", "Hàng nhà cung cấp về kho mình giữ: đếm rồi ghi phiếu nhập."),
	("soan_hang", "Soạn hàng các nơi yêu cầu", NHAC, "yêu cầu", "Yêu cầu chuyển hàng tới hẹn, lấy từ kho mình giữ."),
	("xuat_nhap", "Xử lý phiếu xuất còn nháp", NHAC, "phiếu", "Phiếu xuất ở kho mình giữ còn nháp: người có quyền thì ghi sổ hoặc bỏ phiếu."),
	("khach_cho", "Trả lời khách đang chờ", NHAC, "khách", "Khách nhắn quá %d giờ mà tin chưa ai đọc. Khách chưa ai nhận là của Sales về sau cùng." % CHO_KHACH_GIO),
	("thu_mua", "Đặt mua và theo đơn mua quá hẹn", NHAC, "phiếu", "Yêu cầu mua quá ngày cần chưa đặt đủ, đơn mua quá hẹn chưa nhập đủ."),
	("giay_bep", "Gửi giấy bếp", TAT, "món", "Món phải ghi giấy hôm nay: ghi xong chụp gửi nhóm Zalo bếp, chờ máy đọc khoảng 10 phút. Người nhận món nào lo món đó, còn lại của người về sau cùng."),
	# v1229 trưởng phòng Sales ảo: bật tắt cùng công tắc ở Hôm nay của giám đốc, lúc Chỉ nhắc thì chỉ hiện trên thẻ, không tính điểm.
	("dem_mua", "Đếm bánh mùa cuối ngày", TAT, "món", "Sales về sau cùng đếm bánh mùa ở tấm Đếm bánh. Chỉ nhắc thì không tính điểm."),
	("phan_cong", "Phân công đơn sắp tới giờ", TAT, "đơn", "Đơn hôm nay còn một giờ tới hẹn mà chưa ai nhận giao. Chỉ nhắc thì không tính điểm."),
	("cho_tra", "Nhắc khách trả tiền", TAT, "đơn", "Đơn hôm nay gần giờ giao mà khách chưa trả. Chỉ nhắc thì không tính điểm."),
)
MA_SALES = ("dem_mua", "phan_cong", "cho_tra")
MA = tuple(v[0] for v in VIEC)
TEN = {v[0]: v[1] for v in VIEC}
MAC_KHOA = {v[0] for v in VIEC if v[2] == KHOA}
DON_VI = {v[0]: v[3] for v in VIEC}
CACH = {v[0]: v[4] for v in VIEC}


# ------------------------------------------------------------------ THUẦN

def _ra_luc(v):
	if isinstance(v, datetime.datetime):
		return v.replace(tzinfo=None, microsecond=0)
	try:
		return datetime.datetime.fromisoformat(str(v or "")[:19].replace("T", " "))
	except ValueError:
		return None


def lay(tho):
	"""THUẦN: {mã: {che_do, tu}} đủ mọi việc. Chưa có mốc bật thì coi như tắt: không biết tính từ phiếu nào."""
	tho = tho if isinstance(tho, dict) else {}
	ra = {}
	for ma in MA:
		x = tho.get(ma) if isinstance(tho.get(ma), dict) else {}
		cd = x.get("che_do")
		cd = cd if cd in (TAT, NHAC, KHOA) and not isinstance(cd, bool) else TAT
		ra[ma] = {"che_do": cd if _ra_luc(x.get("tu")) else TAT, "tu": x.get("tu") or ""}
	return ra


def doi(cu, gui, bay_gio):
	"""THUẦN: đổi chế độ một hay nhiều việc. gui: {mã: chế độ}. Từ Tắt mà bật thì mốc tính lại từ lúc này. Trả (lỗi, khối)."""
	ra = lay(cu)
	if not isinstance(gui, dict):
		return "Cài đặt việc trên hệ thống không đúng.", None
	for ma, cd in gui.items():
		if ma not in MA:
			return "Không có việc %s." % ma, None
		if isinstance(cd, bool) or cd not in (TAT, NHAC, KHOA):
			return "Việc %s không có chế độ này." % TEN[ma], None
		if cd and not ra[ma]["che_do"]:
			ra[ma]["tu"] = str(bay_gio)[:19]
		ra[ma]["che_do"] = cd
	return "", ra


def mac_dinh(bay_gio):
	"""THUẦN: nấc lúc cài mới, đúng lựa chọn của anh Việt: khoá 4 (v1334 thêm đếm bánh), nhắc 5."""
	return {v[0]: {"che_do": v[2], "tu": str(bay_gio)[:19]} for v in VIEC if v[2]}


def con_nguoi_sau(toi, nhom, bay_gio):
	"""THUẦN: cùng quầy còn ai đang làm hay sắp vào ca không. Còn thì chốt két là việc của người đó, không giữ tôi.
	nhom: dòng lịch cùng điểm, bộ phận hôm nay, kèm bd (giờ bắt đầu), kt (giờ kết thúc)."""
	for r in nhom:
		if r.get("nhan_vien") == toi or r.get("ra_luc"):
			continue
		if r.get("vao_luc"):
			return True
		bd = r.get("bd")
		if bd and bay_gio < r["kt"] and bay_gio <= bd + datetime.timedelta(minutes=SAP_VAO_PHUT):
			return True
	return False


def dong_the(ma, che_do, x, khong=None):
	"""THUẦN: một dòng của thẻ Việc của ca. x: {con: [mã phiếu], mo: {loai, ma}}; khong: lý do đã báo Không làm được."""
	n = len(x["con"])
	co_khoa = che_do == KHOA
	tt, k, chu, mau = ("Chưa làm", "chua", "Còn %d" % n, "r" if co_khoa else "y") if n else ("Xong", "xong", "Đã xong", "g")
	phu = "%sCòn %d %s · %s" % ("" if co_khoa else "Chỉ nhắc, không giữ Ra ca · ", n, DON_VI[ma], CACH[ma]) if n else "Máy đã kiểm, không còn %s nào" % DON_VI[ma]
	if n and khong is not None:
		tt, k, chu, mau, phu = "Không làm được", "khong", "Không làm được", "r", "Còn %d %s · Lý do: %s" % (n, DON_VI[ma], khong)
	return {"ma": "ht:" + ma, "ht": 1, "ten": TEN[ma], "han": "", "phu": phu, "bang_chung": "", "tt": tt, "k": k, "chu": chu, "mau": mau,
		"ai_xong": "", "ly_do": khong or "", "chan_ra": 1 if co_khoa else 0, "duoc_xong": 0, "chua_toi": "", "chung": 0,
		"mo": x.get("mo") or {}, "con": n, "chua_ve": 1 if ma == "dem_nhap" and n else 0}


def con_khoa(dong):
	"""THUẦN: các dòng còn giữ Ra ca."""
	return [d for d in dong if d.get("ht") and d["chan_ra"] and d["k"] == "chua"]


def cau_khoa(dong):
	"""THUẦN: câu báo khi việc trên hệ thống còn giữ Ra ca."""
	ten = ", ".join("%s (còn %d %s)" % (d["ten"], d["con"], DON_VI[d["ma"][3:]]) for d in dong)
	return "Chưa xong việc trên hệ thống: %s. Bấm vào việc để làm. Kẹt thật thì chọn Không làm được, ghi lý do rồi Ra ca." % ten


def khoa_dong(ma, lich):
	return hashlib.sha1(("ht|%s|%s" % (ma, lich)).encode()).hexdigest()[:32]


def ket_qua_moi(cu, con, bay_gio):
	"""THUẦN: trạng thái ghi lúc Ra ca. cu: dòng đã có hoặc None. Lý do Không làm được giữ nguyên khi phiếu còn đó hoặc quản
	lý đã xét; quản lý đã chấm thì không đụng. Trả trạng thái mới, None là giữ nguyên."""
	if cu and (cu.get("diem_qly") not in (None, "") or cu.get("xet")):
		return None
	if not con:
		return "Xong"
	return None if cu and cu.get("trang_thai") == "Không làm được" else "Chưa làm"


def da_chot(cu):
	"""THUẦN: lượt này máy đã ghi kết quả cuối chưa. cu: {mã việc: dòng đã có}. Dòng Không làm được nhân viên báo giữa ca chưa
	phải kết quả cuối (hạn trùng giờ báo); ghi_ket_qua đẩy hạn tới lúc ghi thì mới là đã chốt (Codex #1161)."""
	for v in cu.values():
		luc, han = _ra_luc(v.get("luc_xong")), _ra_luc(v.get("han_den"))
		if v.get("trang_thai") != "Không làm được" or not luc or not han or han > luc:
			return True
	return False


def cau_con_sot(ds):
	"""THUẦN: dòng Còn sót trong thông báo Ra ca gửi quản lý, rỗng khi xong hết."""
	ten = []
	for v in ds:
		if v.get("trang_thai") not in ("Chưa làm", "Không làm được"):
			continue
		n = len(doc_ma(v.get("gia_tri")))
		ten.append("%s%s%s" % (v.get("ten_viec"), " %d" % n if n else "", ", kẹt: %s" % v["ly_do"] if v.get("ly_do") else ""))
	return "Còn sót: " + "; ".join(ten) if ten else ""


def doc_ma(chuoi):
	"""THUẦN: danh sách mã phiếu còn sót chép trên dòng kết quả."""
	try:
		x = json.loads(chuoi or "[]")
	except (TypeError, ValueError):
		return []
	return [str(i) for i in x] if isinstance(x, list) else []


def loc_truoc(cac_ma, lap_luc, het):
	"""THUẦN: người quên Ra ca chỉ chịu các phiếu đã có lúc hết ca. lap_luc: {mã phiếu: giờ lập}; không rõ giờ lập thì bỏ,
	không trừ điểm ai vì điều máy không chắc."""
	return [x for x in cac_ma if _ra_luc(lap_luc.get(x)) and _ra_luc(lap_luc[x]) <= het]


def cho_tu_luc(tin, luc):
	"""THUẦN: tại thời điểm luc, khách đợi từ tin nào. tin: [(giờ, 1 nếu là tin mình gửi)]. Không còn đợi thì None."""
	co = sorted((t, ra) for t, ra in tin if t and t <= luc)
	tra = max((t for t, ra in co if ra), default=None)
	return next((t for t, ra in co if not ra and (tra is None or t > tra)), None)


# ------------------------------------------------------------- phần chạm Frappe

def _dt():
	from vagabond import cong_viec
	return cong_viec


def _boi_canh(r, user, bay_gio, het=None):
	from vagabond import xuat_kho
	return frappe._dict(user=user, nv=r.get("nhan_vien"), bo_phan=str(r.get("bo_phan") or ""), diem=r.get("diem") or "", ngay=str(r.get("ngay"))[:10],
		nay=str(het or bay_gio)[:10], bay_gio=bay_gio, het=het or bay_gio, vao=_ra_luc(r.get("vao_luc")), kho=xuat_kho._kho_phu_trach(user), vai=set(frappe.get_roles(user)))


def _mo(loai, ds):
	"""THUẦN: đường mở của một việc. Một phiếu thì mở thẳng, nhiều phiếu thì gửi đủ các phiếu máy đang đếm cho người ta chọn:
	danh sách của màn chung lọc theo ngày, loại phiếu hay số dòng riêng nên có thể thiếu (Codex #1161).
	ds: [{ma, ten, ngay, phu}], dòng mở màn khác với loai thì có loai riêng."""
	if len(ds) == 1:
		return {"loai": ds[0].get("loai") or loai, "ma": ds[0]["ma"]}
	return {"loai": loai, "ma": "", "ds": ds} if ds else {"loai": loai, "ma": ""}


def _dong_mo(ten, d, ngay="", phu="", ma_hien=""):
	return {"ma": d.name, "ten": "%s %s" % (ten, ma_hien or d.name), "ngay": str(ngay or "")[:10], "phu": phu or ""}


def _la_bp(b, ten):
	return b.bo_phan.split(" - ")[0].strip() == ten


def _con_nguoi(b, moi_diem=False, nhom_nv=None, giu=None):
	"""Cùng bộ phận (và cùng điểm) còn đồng nghiệp đang làm hay sắp vào ca không. Người đã duyệt nghỉ thì không tính.
	nhom_nv: chỉ xét đúng các nhân viên này, ở bộ phận và điểm nào cũng được. giu: dòng lịch nào được tính."""
	from vagabond import cham_cong as cc

	loc = {"ngay": ["in", sorted({b.ngay, str(b.bay_gio)[:10]})], "trang_thai": cc.DA_GUI}
	if nhom_nv is not None:
		loc["nhan_vien"] = ["in", sorted(nhom_nv) or [""]]
	else:
		loc["bo_phan"] = b.bo_phan
	if nhom_nv is None and not moi_diem:
		loc["diem"] = b.diem
	nhom = []
	for r in cc.dong_lich(loc):
		bd, kt = cc.khung_ca(r.ngay, r.gio_vao, r.gio_ra)
		if kt and kt > b.bay_gio - datetime.timedelta(hours=QUEN_RA_GIO) and (giu is None or giu(r)):
			nhom.append(dict(r, bd=bd, kt=kt))
	nghi = cc._nghi_va_xin([r["name"] for r in nhom]) or {}
	return con_nguoi_sau(b.nv, [r for r in nhom if not (nghi.get(r["name"]) or {}).get("nghi")], b.bay_gio)


def _chot_ket(b, tu):
	"""Ca quầy còn mở. Quầy thuộc về người cùng điểm, cùng bộ phận với người mở ca."""
	from vagabond import ban_hang, ca_quay
	from vagabond import cham_cong as cc
	from vagabond import ho_so_nhan_su as hs_m

	if not ban_hang.QUYEN_BAN_VA_KE_TOAN & b.vai:
		return None
	con, xong, sau = [], [], None
	for c in frappe.get_all(ca_quay.CA, filters={"mo_luc": [">=", tu]}, or_filters={"trang_thai": ca_quay.TT_DANG_MO, "ngay": b.nay},
			fields=["name", "quay", "ngay", "trang_thai", "nguoi_mo", "nguoi_chot"], limit_page_length=0):
		if c.trang_thai != ca_quay.TT_DANG_MO:
			if c.nguoi_chot == b.user:
				xong.append(c.name)
			continue
		if c.nguoi_mo != b.user:
			nv = frappe.db.get_value(hs_m.DT, {"nguoi_dung": c.nguoi_mo, "nhan_vien": ["is", "set"]}, "nhan_vien")
			if not nv or not cc.dong_lich({"nhan_vien": nv, "ngay": c.ngay, "bo_phan": b.bo_phan, "diem": b.diem, "trang_thai": cc.DA_GUI}):
				continue
		sau = _con_nguoi(b) if sau is None else sau
		if not sau:
			con.append(c.name)
	return {"con": con, "xong": xong, "mo": {"loai": "chot_ket"}} if con or xong else None


def _nhan_hang(b, tu):
	from vagabond import nhan_dieu_chuyen as ndc
	from vagabond import tin_kho, xuat_kho

	kho = [k for k in b.kho if ndc.phai_bam_nhan(k)]
	if not kho or not xuat_kho.VAI_XUAT & b.vai:
		return None
	moc = b.het - datetime.timedelta(hours=tin_kho.GIO_CHUA_NHAN_TU)
	loc = {"docstatus": 1, "purpose": xuat_kho.LOAI["chuyen"], "to_warehouse": ["in", kho], "vgb_huy": ["!=", 1]}
	ds = frappe.get_all("Stock Entry", filters=dict(loc, creation=[">=", tu], vgb_nhan_tt=["is", "not set"], **{tin_kho.MOC_GHI_SO: ["<=", moc]}),
		fields=["name", "posting_date", "from_warehouse"], order_by="creation asc", limit_page_length=0)
	con = [d.name for d in ds]
	xong = frappe.get_all("Stock Entry", filters=dict(loc, vgb_nhan_boi=b.user, vgb_nhan_luc=[">=", b.vao or b.nay + " 00:00:00"]), pluck="name", limit_page_length=0)
	return {"con": con, "xong": xong, "mo": _mo("nhan_hang", [_dong_mo("Phiếu chuyển", d, d.posting_date, d.from_warehouse) for d in ds])} if con or xong else None


def _giao_hang(b, tu):
	ds = frappe.get_all("Van Don", filters={"shipper": b.user, "ngay_giao": ["between", [str(tu)[:10], b.nay]], "la_dieu_chuyen": ["!=", 1]},
		fields=["name", "trang_thai", "ngay_giao", "creation", "ma_don", "khach"], order_by="ngay_giao asc", limit_page_length=0)
	# Đơn giao đúng ngày bật thì xét cả giờ lập: đơn có từ trước lúc bật không tính (Codex #1157). Đơn đặt trước mà giao từ
	# hôm sau trở đi thì vẫn là việc phát sinh sau lúc bật.
	ds = [d for d in ds if str(d.ngay_giao) > str(tu)[:10] or _ra_luc(d.creation) >= _ra_luc(tu)]
	con = [d.name for d in ds if d.trang_thai == "Đang giao"]
	xong = [d.name for d in ds if d.trang_thai != "Đang giao" and str(d.ngay_giao) == b.nay]
	return {"con": con, "xong": xong, "mo": _mo("giao_hang", [_dong_mo("Đơn", d, d.ngay_giao, d.khach, d.ma_don)
		for d in ds if d.trang_thai == "Đang giao"])} if con or xong else None


def _dem_nhap(b, tu):
	"""Phiếu nhập còn chờ đếm. v1210: chỉ giao cho người vào được màn nhận hàng (28 người giữ kho mà 24 người bấm vào là báo
	thiếu quyền), và bỏ phiếu đã có người bấm Hàng chưa về trong ngày: hàng chưa tới thì không ai đếm được."""
	from vagabond import nhan_hang

	if not b.kho or not nhan_hang.QUYEN_NHAN & b.vai:
		return None
	from vagabond.don_mua_cho import _loc_pn_song

	ds = frappe.db.sql("""select distinct pr.name, pr.docstatus, pr.posting_date, pr.supplier_name from `tabPurchase Receipt` pr left join `tabPurchase Receipt Item` i on i.parent = pr.name
		where ifnull(pr.is_return, 0) = 0""" + _loc_pn_song() + """ and pr.creation >= %(tu)s and pr.posting_date <= %(nay)s
			and (pr.docstatus = 0 or (pr.docstatus = 1 and pr.posting_date = %(nay)s))
			and i.warehouse in %(kho)s order by pr.name""",
		{"tu": tu, "nay": b.nay, "kho": tuple(b.kho)}, as_dict=True)
	from vagabond.nhan_du import phieu_het_don

	het = phieu_het_don([d.name for d in ds if not d.docstatus])
	het |= _chua_ve([d.name for d in ds if not d.docstatus], b.nay)
	ds = [d for d in ds if d.name not in het]
	con = [d.name for d in ds if not d.docstatus]
	return {"con": con, "xong": [d.name for d in ds if d.docstatus], "mo": _mo("nhap_kho", [_dong_mo("Phiếu nhập", d, d.posting_date, d.supplier_name)
		for d in ds if not d.docstatus])} if ds else None


def _chua_ve(cac_ma, ngay):
	"""Các phiếu nhập được bấm Hàng chưa về từ ngày này. Sang hôm sau hỏi lại."""
	if not cac_ma or not frappe.db.has_column("Purchase Receipt", O_CHUA_VE):
		return set()
	return set(frappe.get_all("Purchase Receipt", filters={"name": ["in", list(cac_ma)], O_CHUA_VE: [">=", ngay]}, pluck="name", limit_page_length=0))


@frappe.whitelist(methods=["POST"])
def hang_chua_ve(phieu=None):
	"""v1210: phiếu nhập có rồi mà hàng chưa tới. Hôm nay thôi nhắc mọi người giữ kho đó, không ai bị trừ điểm; người lập đơn
	mua được báo để gọi nhà cung cấp. Không đổi gì trên phiếu nhập: hàng tới lúc nào thì đếm lúc đó."""
	from vagabond import nhan_hang, xuat_kho

	nhan_hang._kiem_quyen()
	ph = frappe.db.get_value("Purchase Receipt", str(phieu or ""), ["name", "docstatus", O_CHUA_VE, "supplier_name"], as_dict=True, for_update=True)
	if not ph:
		frappe.throw("Không tìm thấy phiếu nhập này.")
	dong = frappe.get_all("Purchase Receipt Item", filters={"parent": ph.name}, fields=["warehouse", "item_name", "purchase_order"], order_by="idx", limit_page_length=0)
	if not {d.warehouse for d in dong} & set(xuat_kho._kho_phu_trach()):
		frappe.throw("Phiếu này không giao về kho bạn phụ trách.")
	if ph.docstatus:
		frappe.throw("Phiếu này đã được ghi nhận rồi, không còn chờ hàng.")
	nay = frappe.utils.nowdate()
	if str(ph.get(O_CHUA_VE) or "") == nay:
		return {"ok": 1, "da_co": 1}
	frappe.db.set_value("Purchase Receipt", ph.name, {O_CHUA_VE: nay, O_CHUA_VE_BOI: frappe.session.user}, update_modified=False)
	nhan_hang._ghi_vet("Purchase Receipt", ph.name, "báo hàng chưa về")
	_bao_chua_ve(ph, dong, nay)
	return {"ok": 1}


def _bao_chua_ve(ph, dong, nay):
	"""Tin riêng cho người lập từng đơn mua, một đơn một tin mỗi ngày."""
	from vagabond import kenh_zalo
	from vagabond.nhan_su import link_app

	ten = frappe.utils.get_fullname(frappe.session.user)
	for don in sorted({d.purchase_order for d in dong if d.purchase_order}):
		mon = [d.item_name for d in dong if d.purchase_order == don]
		kenh_zalo.bao("viec", "kho", "Hàng chưa về: %s" % ph.supplier_name, ["Món: %s%s" % (", ".join(mon[:3]), " và %d món nữa" % (len(mon) - 3) if len(mon) > 3 else ""),
			"Kho báo: %s" % ten], link="%s/don-mua-hang?mo=%s" % (link_app(), don), khoa="chua_ve:%s:%s" % (don, nay), nguoi="Thu mua", nguon=don,
			ma_tin="tm_don_mua_tre_hen", nguoi_giu=[[frappe.db.get_value("Purchase Order", don, "owner")]], vao_nhom=0)


def _soan_hang(b, tu):
	from vagabond import phieu_xin, xuat_kho

	if not b.kho or not xuat_kho.VAI_XUAT & b.vai:
		return None

	ds = [p for p in phieu_xin.soan_duoc(phieu_xin.dong_con(kho_xuat=b.kho, tu_ngay=str(tu)[:10])).values() if p["can_ngay"] and p["can_ngay"] <= b.nay]
	con = [p["name"] for p in ds]
	xong = frappe.get_all("Material Request", filters={"docstatus": 1, "material_request_type": "Material Transfer", "set_from_warehouse": ["in", b.kho],
		"schedule_date": b.nay, "status": ["not in", ["Stopped", "Cancelled"]]}, pluck="name", limit_page_length=0)
	return {"con": con, "xong": [x for x in xong if x not in con], "mo": _mo("chuyen_kho", [_dong_mo("Yêu cầu", frappe._dict(p), p["can_ngay"], p["kho_nhan"])
		for p in sorted(ds, key=lambda p: p["can_ngay"])])} if con or xong else None


def _xuat_nhap(b, tu):
	"""Người lập phiếu huỷ ở quầy không ghi sổ được, nên việc thuộc người giữ kho có quyền ghi sổ (xuat_kho.VAI_DUYET)."""
	from vagabond import xuat_kho

	if not b.kho or not xuat_kho.VAI_DUYET & b.vai:
		return None
	loc = {"purpose": ["in", ["Material Issue", "Material Transfer"]], "from_warehouse": ["in", b.kho], "vgb_huy": ["!=", 1]}
	ds = frappe.get_all("Stock Entry", filters=dict(loc, docstatus=0, creation=[">=", tu]), fields=["name", "purpose", "posting_date", "to_warehouse"],
		order_by="creation asc", limit_page_length=0)
	con = [d.name for d in ds]
	xong = frappe.get_all("Stock Entry", filters=dict(loc, docstatus=1, posting_date=b.nay, modified_by=b.user), pluck="name", limit_page_length=0)
	return {"con": con, "xong": xong, "mo": _mo("xuat_kho", [_dong_mo("Chuyển kho" if d.purpose == "Material Transfer" else "Xuất kho", d, d.posting_date, d.to_warehouse)
		for d in ds])} if con or xong else None


def _khach_cho(b, tu):
	from vagabond import hop_thu_khach as H
	from vagabond import khach_cho

	if not _la_bp(b, "Sales"):
		return None
	# Cùng nguồn với nút Khách chờ tiếp theo: tính từ tin đầu tiên chưa được trả lời, chỉ kênh đang gửi được.
	den = b.het - datetime.timedelta(hours=CHO_KHACH_GIO)
	cho = [x["ht"] for x in khach_cho._ds(H.cd(), b.bay_gio) if _ra_luc(tu) <= _ra_luc(x["tu"]) <= den]
	ds = frappe.get_all(H.DT_HT, filters={"name": ["in", cho], "kenh": ["!=", H.t.P.RIENG]}, or_filters=[["sales", "=", b.user], ["sales", "is", "not set"]],
		fields=["name", "sales"], order_by="khach_nhan_cuoi asc", limit_page_length=0) if cho else []
	# Khách chưa ai nhận là việc của Sales còn ở lại sau cùng, không tính cho người về trước.
	con = [d.name for d in ds if d.sales]
	if len(con) < len(ds) and not _con_nguoi(b, moi_diem=True):
		con = [d.name for d in ds]
	return {"con": con, "mo": {"loai": "khach_cho"}}


def _thu_mua(b, tu):
	from vagabond import gom_mua

	if not _la_bp(b, "Thu mua"):
		return None
	mr = sorted({d["phieu"] for d in gom_mua.dong_cho_gom()})
	mr = frappe.get_all("Material Request", filters={"name": ["in", mr or [""]], "creation": [">=", tu], "schedule_date": ["<", b.nay]}, pluck="name")
	po = _don_mua_no(creation=[">=", tu], schedule_date=["<", b.nay])
	ds = [{"loai": "gom_mua", "ma": "", "ten": "Gom yêu cầu mua", "ngay": "", "phu": "%d yêu cầu quá ngày cần" % len(mr)}] if mr else []
	return {"con": mr + po, "mo": _mo("don_mua", ds + [{"ma": x, "ten": "Đơn mua %s" % x, "ngay": "", "phu": "quá hẹn, chưa nhập đủ"} for x in po])}


PO_CHO = ("To Receive", "To Receive and Bill")


def _don_mua_no(**loc):
	"""Đơn mua đã đặt còn nợ hàng, cùng luật với Việc cần làm. Ô trang_thai_pnk tạo tay trên Desk nên bench không có."""
	loc.update({"docstatus": 1, "status": ["in", list(PO_CHO)], "vgb_huy": ["!=", 1]})
	co = frappe.db.has_column("Purchase Order", "trang_thai_pnk")
	ds = frappe.get_all("Purchase Order", filters=loc, fields=["name"] + (["trang_thai_pnk"] if co else []), order_by="name asc", limit_page_length=0)
	return [d.name for d in ds if d.get("trang_thai_pnk") != "Đã nhập đủ"]


TRUONG_MOI = {"Purchase Receipt": [
	{"fieldname": O_CHUA_VE, "label": "Kho báo hàng chưa về ngày", "fieldtype": "Date", "insert_after": "posting_time", "read_only": 1, "no_copy": 1, "allow_on_submit": 1},
	{"fieldname": O_CHUA_VE_BOI, "label": "Người báo hàng chưa về", "fieldtype": "Link", "options": "User", "insert_after": O_CHUA_VE, "read_only": 1, "no_copy": 1,
		"allow_on_submit": 1},
]}


def _sales_sau_cung(b):
	"""Việc chung của ca Sales: người về trước không bị nhắc khi còn đồng nghiệp ở lại."""
	return _la_bp(b, "Sales") and not _con_nguoi(b, moi_diem=True)


def quay_dem(ds_diem, user):
	"""THUẦN: {mã quầy: người đứng quầy đó} của các quầy đang bật có khai tài khoản này ở Cài đặt điểm bán."""
	return {d["ma"]: list(d.get("nhan_vien") or []) for d in ds_diem if d.get("bat") and d.get("co_quay") and user in (d.get("nhan_vien") or [])}


def quay_cua_ca(quay, chi_mot, lich_cung_diem):
	"""THUẦN: người đứng nhiều quầy thì hôm nay đang ở quầy nào. Quầy được giữ khi có người CHỈ đứng quầy đó đang có lịch cùng
	điểm làm với mình. quay: {mã: người}; chi_mot: {tài khoản: mã quầy duy nhất}; lich_cung_diem: tài khoản có lịch cùng điểm."""
	if len(quay) < 2:
		return sorted(quay)
	return sorted({chi_mot[u] for u in lich_cung_diem if chi_mot.get(u) in quay})


def _tu_dem_sales(b):
	"""Người về sau cùng trong những bạn Sales GHI ĐƯỢC số đếm. Qua 0 giờ thì bảng Sales của ngày vào ca đã khoá, không còn
	đường đếm nên không giữ người (Codex #1408); người quên Ra ca thì vẫn tính."""
	from vagabond import ho_so_nhan_su as hs_m

	def ghi_duoc(r):
		u = frappe.db.get_value(hs_m.DT, {"nhan_vien": r["nhan_vien"], "nguoi_dung": ["is", "set"]}, "nguoi_dung")
		return bool(u) and bool(frappe.has_permission("Kiem Banh Ngay", "write", user=u))

	if not _la_bp(b, "Sales") or str(b.het)[:10] > b.ngay or not frappe.has_permission("Kiem Banh Ngay", "write", user=b.user):
		return False
	return not _con_nguoi(b, moi_diem=True, giu=ghi_duoc)


def _noi_dem(b):
	"""Các nơi người này là người về sau cùng nên phải đếm. Đồng nghiệp chỉ tính người ĐẾM ĐƯỢC và hôm nay đang ở ĐÚNG quầy đó:
	pha chế không ghi được số đếm, hay quản lý hai quầy đang đứng quầy kia, thì việc vẫn là của mình."""
	from vagabond import cham_cong as cc
	from vagabond import diem_ban, kiem_cuoi_ngay, kiem_kho
	from vagabond import ho_so_nhan_su as hs_m

	noi = [kiem_cuoi_ngay.SALES] if _tu_dem_sales(b) else []
	ds = diem_ban.ds()
	if not kiem_kho.vai_sua() & b.vai or not quay_dem(ds, b.user):
		return noi
	dung = {u: quay_dem(ds, u) for d in ds for u in (d.get("nhan_vien") or [])}
	chi_mot = {u: next(iter(q)) for u, q in dung.items() if len(q) == 1}
	tk = {h.nhan_vien: h.nguoi_dung for h in frappe.get_all(hs_m.DT, filters={"nguoi_dung": ["in", sorted(dung)], "nhan_vien": ["is", "set"]},
		fields=["nguoi_dung", "nhan_vien"], limit_page_length=0)}
	cung = {}
	for r in cc.dong_lich({"ngay": ["in", sorted({b.ngay, str(b.bay_gio)[:10]})], "trang_thai": cc.DA_GUI, "nhan_vien": ["in", sorted(tk) or [""]]}):
		cung.setdefault((str(r.ngay)[:10], r.diem or ""), set()).add(tk[r.nhan_vien])

	def o_quay(u, ngay, diem):
		return quay_cua_ca(dung[u], chi_mot, cung.get((str(ngay)[:10], diem or ""), ()))

	for ma in o_quay(b.user, b.ngay, b.diem):
		nhom = {nv for nv, u in tk.items() if u != b.user and ma in dung[u] and kiem_kho.vai_sua() & set(frappe.get_roles(u))}
		if not _con_nguoi(b, nhom_nv=nhom, giu=lambda r, ma=ma: ma in o_quay(tk[r["nhan_vien"]], r["ngay"], r["diem"])):
			noi.append(ma)
	return noi


def _dem_banh(b, tu):
	"""v1334: bánh trong tủ ngày của ca phải đếm hết. Ca vào làm trước lúc bật việc này thì chưa tính."""
	from vagabond import kiem_cuoi_ngay

	if _ra_luc(tu) and (b.vao or _ra_luc(b.ngay + " 00:00:00")) < _ra_luc(tu):
		return None
	con, xong, mo = [], [], []
	for diem in _noi_dem(b):
		c, x = kiem_cuoi_ngay.con_phai_dem(diem, b.ngay)
		dau = "%s|%s" % (diem, b.ngay)
		con += ["%s|%s" % (dau, m) for m in c]
		xong += ["%s|%s" % (dau, m) for m in x]
		if c:
			mo.append({"ma": dau, "ten": "Đếm bánh %s: còn %d món" % (kiem_cuoi_ngay._ten_noi(diem), len(c)), "ngay": b.ngay, "phu": ""})
	return {"con": con, "xong": xong, "mo": _mo("dem_banh", mo)} if con or xong else None


def _con_dem_banh(cac_ma):
	"""Món trong danh sách còn sót tới giờ vẫn chưa đếm."""
	from vagabond import kiem_cuoi_ngay

	con = set()
	for diem, ngay in {tuple(x.split("|")[:2]) for x in cac_ma}:
		con |= {"%s|%s|%s" % (diem, ngay, m) for m in kiem_cuoi_ngay.con_phai_dem(diem, ngay)[0]}
	return [x for x in cac_ma if x in con]


def ten_sot(ma, cac_ma):
	"""Danh sách còn sót cho quản lý đọc. Đếm bánh thì ghi nơi, ngày và tên món thay cho mã."""
	if ma == "giay_bep" and cac_ma:
		ten = dict(frappe.get_all("Vagabond To Nop", filters={"name": ["in", list(cac_ma)]}, fields=["name", "ten"], as_list=True, limit_page_length=0))
		return [ten.get(x) or x for x in cac_ma]
	if ma != "dem_banh" or not cac_ma:
		return cac_ma
	from vagabond import kiem_cuoi_ngay

	tach = [x.split("|", 2) for x in cac_ma]
	ten = dict(frappe.get_all("Item", filters={"name": ["in", [t[2] for t in tach]]}, fields=["name", "item_name"], as_list=True, limit_page_length=0))
	noi = {d: kiem_cuoi_ngay._ten_noi(d) for d in {t[0] for t in tach}}
	return ["%s %s/%s: %s" % (noi[d], n[8:10], n[5:7], ten.get(m) or m) for d, n, m in tach]


def phan_giay(to, user, sau_cung):
	"""THUẦN: trong các món phải ghi giấy của bếp hôm nay, món nào là việc của người này: món chính mình nhận, và mọi món nếu là
	người về sau cùng. Trả (còn thiếu, đã ghi)."""
	cua = [t for t in to if not t.get("bo_luc") and (sau_cung or t.get("nhan_boi") == user)]
	return [t for t in cua if not t.get("nop_luc")], [t for t in cua if t.get("nop_luc")]


def _giay_bep(b, tu):
	"""v1351: giấy bếp của ngày (giay_nop.py lập danh sách món, đọc ảnh nhóm Zalo). Chưa bật đọc ảnh thì món nào cũng hiện thiếu
	nên không tính. Ca vào làm trước lúc bật việc này thì chưa tính."""
	from vagabond import giay_nop

	bep = giay_nop._ten_bep(b.bo_phan)
	if not bep or not giay_nop.dang_doc_anh() or (_ra_luc(tu) and (b.vao or _ra_luc(b.ngay + " 00:00:00")) < _ra_luc(tu)):
		return None
	to = giay_nop.cac_to(b.ngay, b.ngay, [bep])
	if not to:
		return None
	con, xong = phan_giay(to, b.user, not _con_nguoi(b, moi_diem=True))
	return {"con": [t.name for t in con], "xong": [t.name for t in xong], "mo": {"loai": "giay_bep"}} if con or xong else None


def _dem_mua(b, tu):
	from vagabond import mua_vu_dem

	if not _sales_sau_cung(b):
		return None
	con, xong = mua_vu_dem.con_phai_dem(b.nay)
	return {"con": con, "xong": xong, "mo": {"loai": "dem_mua"}} if con or xong else None


def _don_gan_gio(b, o, som):
	"""Đơn hôm nay đã tới lúc phải làm, cùng luật với thông báo của nhac_phan_cong."""
	from vagabond import so_don

	if not _sales_sau_cung(b):
		return None
	if b.get("don") is None:
		b.don = so_don.danh_sach(b.nay, b.nay)["rows"]
	con = [r["vdo"]["name"] for r in b.don if r.get(o) is not None and r[o] <= som and (r.get("vdo") or {}).get("name")]
	return {"con": con, "mo": {"loai": "don_hang"}}


def _phan_cong(b, tu):
	from vagabond import nhac_phan_cong as n
	return _don_gan_gio(b, "con_phut", n.NHAC_PHUT)


def _cho_tra(b, tu):
	from vagabond import nhac_phan_cong as n
	return _don_gan_gio(b, "con_phut_tra", n.NHAC_TRA_PHUT)


def _cong_thuc_moi(b, tu):
	"""Anh Việt 01/01/2027: món mới chưa có công thức thì dí Bếp và Kế toán giá thành, chưa gửi phiếu thì chưa Ra ca.
	Bếp: người phụ trách việc Nhập công thức đã tới hạn mà chưa gửi phiếu đủ size. Kế toán giá thành: phiếu gửi từ hôm trước chưa duyệt."""
	from vagabond import de_xuat_cong_thuc as D, mon_moi as M, mon_moi_buoc as U
	from vagabond.vai_cua_hang import VAI_QLCT

	ke_toan = VAI_QLCT in b.vai and _la_bp(b, "Kế toán")
	the_, con, dong, ng = {t.name: t for t in M._the_con(b.get("the"))}, [], [], None
	if not the_:
		return None
	for v in frappe.get_all(M.DT, filters={"viec": "cong_thuc", "tin": ["in", list(the_)], "creation": [">=", tu], "xong_luc": ["is", "not set"], "bo": ["is", "not set"]}, fields=["*"], order_by="han asc", limit_page_length=0):
		t, mon = the_[v.tin], None
		if str(v.han) <= b.nay:
			ng = ng or M._Nguoi()
			if b.user in ng.lo(v, phu_trach=1):
				mon = M.du_lieu(t.mon)
				if not M.da_xong_theo_app("cong_thuc", mon) and not U.da_gui_cong_thuc(mon):
					con.append(v.name)
					dong.append({"loai": "mon_moi", "ma": t.name, "ten": "Công thức %s" % mon["ten"], "ngay": str(v.han), "phu": "Chụp phiếu công thức gửi Kế toán"})
		if ke_toan:
			mon = mon or M.du_lieu(t.mon)
			for p in U.phieu_cong_thuc(mon):
				if p.trang_thai in (D.TT_CHO, D.TT_DA_TAO) and str(p.modified)[:10] < b.nay:
					con.append(p.name)
					dong.append({"loai": "dxct", "ma": p.name, "ten": "Duyệt công thức %s" % p.ten_banh, "ngay": "", "phu": p.trang_thai})
	return {"con": con, "mo": _mo("mon_moi", dong)} if con else None


def _cong_thuc_con(cac_ma):
	"""Trong các việc, phiếu đã ghi, cái nào vẫn còn: việc của Bếp chưa gửi phiếu, phiếu Kế toán chưa duyệt."""
	from vagabond import bang_tin as B, de_xuat_cong_thuc as D, mon_moi as M, mon_moi_buoc as U

	con = frappe.get_all(D.DT, filters={"name": ["in", cac_ma], "trang_thai": ["in", [D.TT_CHO, D.TT_DA_TAO]]}, pluck="name", limit_page_length=0)
	for v in frappe.get_all(M.DT, filters={"name": ["in", cac_ma], "xong_luc": ["is", "not set"], "bo": ["is", "not set"]}, fields=["name", "tin"], limit_page_length=0):
		t = frappe.db.get_value(B.DT, v.tin, ["mon", "go_luc"], as_dict=True)
		if t and not t.go_luc and not U.da_gui_cong_thuc(M.du_lieu(t.mon)):
			con.append(v.name)
	return con


NGUON = {"cong_thuc_moi": _cong_thuc_moi, "chot_ket": _chot_ket, "nhan_hang": _nhan_hang, "giao_hang": _giao_hang, "dem_banh": _dem_banh, "dem_nhap": _dem_nhap, "soan_hang": _soan_hang,
	"xuat_nhap": _xuat_nhap, "khach_cho": _khach_cho, "thu_mua": _thu_mua, "giay_bep": _giay_bep, "dem_mua": _dem_mua, "phan_cong": _phan_cong, "cho_tra": _cho_tra}


def con_treo(ma, cac_ma):
	"""Trong các phiếu còn sót lúc Ra ca, phiếu nào tới giờ vẫn chưa ai xử lý."""
	from vagabond import ca_quay, gom_mua
	from vagabond import hop_thu_khach as H

	if not cac_ma:
		return []
	co = ["in", list(cac_ma)]

	def ds(dt, **loc):
		return frappe.get_all(dt, filters=dict(loc, name=co), pluck="name", limit_page_length=0)
	if ma == "chot_ket":
		return ds(ca_quay.CA, trang_thai=ca_quay.TT_DANG_MO)
	if ma == "nhan_hang":
		return ds("Stock Entry", docstatus=1, vgb_huy=["!=", 1], vgb_nhan_tt=["is", "not set"])
	if ma == "giao_hang":
		return ds("Van Don", trang_thai="Đang giao")
	if ma == "dem_banh":
		return _con_dem_banh(cac_ma)
	if ma == "giay_bep":
		return ds("Vagabond To Nop", nop_luc=["is", "not set"], bo_luc=["is", "not set"])
	if ma in MA_SALES:  # việc trong ngày, không có đường làm bù sau Ra ca
		return list(cac_ma)
	if ma == "dem_nhap":
		from vagabond.nhan_du import phieu_het_don

		con = ds("Purchase Receipt", docstatus=0, **({"vgb_huy": ["!=", 1]} if frappe.db.has_column("Purchase Receipt", "vgb_huy") else {}))
		het = phieu_het_don(con) | _chua_ve(con, frappe.utils.nowdate())
		return [x for x in con if x not in het]
	if ma == "soan_hang":
		from vagabond import phieu_xin
		return sorted(phieu_xin.soan_duoc(phieu_xin.dong_con(phieu=cac_ma)))
	if ma == "xuat_nhap":
		return ds("Stock Entry", docstatus=0, vgb_huy=["!=", 1])
	if ma == "cong_thuc_moi":
		return _cong_thuc_con(list(cac_ma))
	if ma == "khach_cho":
		return ds(H.DT_HT, cho_tra_loi=1, luu_tru=0, so_chua_doc=[">", 0])  # cùng luật hop_thu_thuan.DK_CHUA_DOC
	mr = {d["phieu"] for d in gom_mua.dong_cho_gom()} & set(cac_ma)
	return sorted(mr) + _don_mua_no(name=co)


def _chi_trong_ca(ma, x, het):
	"""Bỏ phiếu lập sau giờ hết ca, cả phiếu còn sót lẫn phiếu đã xử lý xong: không trừ và cũng không cộng điểm vì phiếu
	không thuộc ca (Codex #1204). Khách chờ đã tính theo giờ khách nhắn (b.het) ngay ở nguồn. Hết phiếu thì None."""
	if ma == "khach_cho":
		return x
	con = _co_truoc(ma, x["con"], het)
	if ma == "cong_thuc_moi":
		return dict(x, con=con) if con else None
	if "xong" not in x:  # Thu mua: không còn phiếu nào quá hẹn là xong
		return dict(x, con=con)
	xong = _co_truoc(ma, x["xong"], het)
	return dict(x, con=con, xong=xong) if con or xong else None


def _khach_truoc(cac_ma, het, luc_ghi):
	"""Khách chờ trên dòng đã ghi: dựng lại từ tin nhắn, lúc máy ghi khách đợi từ bao giờ, giữ khách đã quá giờ chờ lúc hết ca."""
	from vagabond import hop_thu_khach as H

	tin, luc_ghi = {}, _ra_luc(luc_ghi)
	if not luc_ghi:
		return list(cac_ma)
	for t in frappe.get_all(H.DT_TIN, filters={"hoi_thoai": ["in", list(cac_ma)], "chieu": ["in", ["Vào", "Ra"]]},
			fields=["hoi_thoai", "luc", "chieu", "trang_thai"], limit_page_length=0):
		if t.chieu == "Vào" or t.trang_thai in ("Đã gửi", "Đang gửi"):
			tin.setdefault(t.hoi_thoai, []).append((_ra_luc(t.luc), 1 if t.chieu == "Ra" else 0))
	den = het - datetime.timedelta(hours=CHO_KHACH_GIO)
	return loc_truoc(cac_ma, {x: cho_tu_luc(tin.get(x, []), luc_ghi) for x in cac_ma}, den)


def _co_truoc(ma, cac_ma, het, luc_ghi=None):
	"""Các phiếu đã có từ trước lúc hết ca. luc_ghi: giờ máy ghi dòng cũ, chỉ dùng cho khách chờ của bản vá."""
	from vagabond import ca_quay

	if not cac_ma:
		return []
	if ma == "dem_banh":  # tủ của ngày, không có giờ lập phiếu
		return list(cac_ma)
	if ma == "khach_cho":
		return _khach_truoc(cac_ma, het, luc_ghi)
	dt = {"cong_thuc_moi": ["Vagabond Viec Mon Moi", "Vagabond De Xuat Cong Thuc"], "chot_ket": [ca_quay.CA], "nhan_hang": ["Stock Entry"], "giao_hang": ["Van Don"], "dem_nhap": ["Purchase Receipt"],
		"soan_hang": ["Material Request"], "xuat_nhap": ["Stock Entry"], "thu_mua": ["Material Request", "Purchase Order"],
		"giay_bep": ["Vagabond To Nop"]}[ma]
	luc = {d.name: d.creation for t in dt for d in frappe.get_all(t, filters={"name": ["in", list(cac_ma)]}, fields=["name", "creation"], limit_page_length=0)}
	return loc_truoc(cac_ma, luc, het)


def da_gom_mua(dem_banh):
	"""THUẦN: dòng Đếm bánh ĐÃ giao cho người này có gồm tủ Sales không, mà bảng của Sales gồm cả bánh mùa nên khỏi hiện hai dòng.
	Xét kết quả chứ không xét cài đặt: bật giữa ca, đọc hỏng hay chỉ đếm quầy thì bánh mùa vẫn phải nhắc (Codex #1420)."""
	from vagabond.kiem_cuoi_ngay import SALES

	return any(x.split("|")[0] == SALES for k in ("con", "xong") for x in (dem_banh or {}).get(k) or [])


def doc(r, cd, user=None, bay_gio=None, het=None):
	"""{mã việc: {con, mo}} của một người. Việc nào đọc hỏng thì ghi lỗi và bỏ qua: lỗi máy không được giữ người lại.
	het: giờ hết ca của người quên Ra ca. Phiếu lập sau giờ đó không phải việc của họ, việc chỉ có phiếu như vậy thì không tính."""
	from vagabond.loi_csdl import chet_giao_dich

	bat = {ma: x for ma, x in cd.items() if x["che_do"]}
	if not bat or not r:
		return {}
	bay_gio = _ra_luc(bay_gio) or _ra_luc(frappe.utils.now_datetime())
	b, ra = None, {}
	for ma in MA:
		if ma not in bat or (het and ma in MA_SALES):
			continue
		if ma == "dem_mua" and da_gom_mua(ra.get("dem_banh")) and bat["dem_banh"]["che_do"] >= bat[ma]["che_do"]:
			continue
		try:
			b = b or _boi_canh(r, user or frappe.session.user, bay_gio, het)
			x = NGUON[ma](b, bat[ma]["tu"])
			if x and het:
				x = _chi_trong_ca(ma, x, het)
		except Exception as e:
			if chet_giao_dich(e):
				raise
			frappe.log_error(frappe.get_traceback(), "viec_he_thong: doc %s" % ma)
			continue
		if x:
			ra[ma] = x
	return ra


def _da_ghi(dong):
	"""{mã việc: dòng kết quả đã có} của lượt Ra ca. Hai ca nối tiếp thì đọc cả hai: lý do có thể báo lúc còn ở ca đầu,
	Ra ca lại đóng cả ca sau (Codex #1157). Trùng việc thì ca sau thắng."""
	thu_tu = {r.get("name"): i for i, r in enumerate(dong)}
	ds = frappe.get_all(_dt().DT, filters={"cau_hinh": MA_CH, "lich_ca": ["in", list(thu_tu)]},
		fields=["name", "lich_ca", "ma_viec", "trang_thai", "ly_do", "xet", "diem_qly", "gia_tri", "han_den", "luc_xong"], limit_page_length=0)
	return {v.ma_viec: v for v in sorted(ds, key=lambda v: thu_tu.get(v.lich_ca, 0))}


def cac_dong(dong, cd, bay_gio=None, co=None):
	"""Các dòng việc trên hệ thống của thẻ Việc của ca. dong: các dòng lịch Ra ca sẽ đóng, dòng sau cùng nhận kết quả.
	co: kết quả doc() đã có sẵn (lúc Ra ca)."""
	r = dong[-1]
	co = doc(r, cd, bay_gio=bay_gio) if co is None else co
	khong = {ma: v.ly_do or "" for ma, v in _da_ghi(dong).items() if v.trang_thai == _dt().KHONG} if co else {}
	return [dong_the(ma, cd[ma]["che_do"], co[ma], khong.get(ma)) for ma in MA if ma in co]


def _luu(r, ma, gt, cu, bay_gio):
	"""Ghi một dòng kết quả. Ô khoa duy nhất nên hai lượt cùng lúc chỉ ra một dòng."""
	cv = _dt()
	if cu:
		d = frappe.get_doc(cv.DT, cu.name)
	else:
		bd, _kt = cv.khung_ca(r.get("ngay"), r.get("gio_vao"), r.get("gio_ra"))
		d = frappe.get_doc({"doctype": cv.DT, "khoa": khoa_dong(ma, r.get("name")), "ngay": r.get("ngay"), "diem": r.get("diem") or "",
			"nhom": "lc:" + r.get("name"), "cach": "rieng", "lich_ca": r.get("name"), "nhan_vien": r.get("nhan_vien"), "ho_ten": r.get("ho_ten") or "",
			"bo_phan": r.get("bo_phan") or "", "ca": r.get("ca") or "", "ten_ca": r.get("ten_ca") or "", "cau_hinh": MA_CH, "ten_cau_hinh": TEN_CH,
			"ma_viec": ma, "ten_viec": TEN[ma], "bang_chung": "", "han_tu": r.get("vao_luc") or bd, "chan_ra": 0, "cho_muon": 1, "ban_luu": 0})
	d.update(dict(gt, han_den=bay_gio))
	d.ban_luu = int(d.ban_luu or 0) + 1
	d.flags.vgb_cv = True
	if cu:
		d.save(ignore_permissions=True)
	else:
		d.insert(ignore_permissions=True)
	return d


def _nguoi_xong(r, bay_gio):
	return {"nv_xong": r.get("nhan_vien"), "ho_ten_xong": TEN_MAY, "luc_xong": bay_gio}


TEN_MAY = "Máy tự kiểm"
CHUA_XONG = {"nv_xong": None, "ho_ten_xong": "", "luc_xong": None, "nguoi_xong": None}


def ra_ca(dong, cd, bay_gio=None):
	"""Lúc Ra ca (cong_viec.kiem_ra_ca): đọc một lần. Trả (câu còn giữ, kết quả doc) để bên gọi chặn hoặc ghi kết quả.
	Lỗi máy thì coi như không giữ."""
	from vagabond.loi_csdl import chet_giao_dich

	try:
		co = doc(dong[-1], cd, bay_gio=bay_gio)
		giu = con_khoa(cac_dong(dong, cd, co=co)) if co else []
		return cau_khoa(giu) if giu else "", co
	except Exception as e:
		if chet_giao_dich(e):
			raise
		frappe.log_error(frappe.get_traceback(), "viec_he_thong: kiem ra ca")
		return "", {}


def ghi_ket_qua(dong, cd, user=None, bay_gio=None, co=None):
	"""Lúc Ra ca (hay khi người đó quên Ra ca): chép kết quả từng việc để tính điểm và báo quản lý. Hỏng thì ghi lỗi, không
	làm hỏng lượt Ra ca."""
	from vagabond.loi_csdl import chet_giao_dich

	if not dong or (co is not None and not co):
		return 0
	r, n = dong[-1], 0
	bay_gio = _ra_luc(bay_gio) or _ra_luc(frappe.utils.now_datetime())
	frappe.db.savepoint("vgb_ht_ghi")
	try:
		cu = _da_ghi(dong)
		for ma, x in (doc(r, cd, user, bay_gio) if co is None else co).items():
			tt = None if ma in MA_SALES and cd[ma]["che_do"] != KHOA else ket_qua_moi(cu.get(ma), x["con"], bay_gio)
			if not tt:
				continue
			gt = {"trang_thai": tt, "gia_tri": json.dumps(x["con"]), "ly_do": ""}
			gt.update(_nguoi_xong(r, bay_gio) if tt == _dt().XONG else CHUA_XONG)
			_luu(r, ma, gt, cu.get(ma), bay_gio)
			n += 1
		for v in cu.values():
			if v.trang_thai == _dt().KHONG:
				frappe.db.set_value(_dt().DT, {"name": v.name, "trang_thai": _dt().KHONG}, "han_den", bay_gio, update_modified=False)
	except Exception as e:
		if chet_giao_dich(e):
			raise
		frappe.db.rollback(save_point="vgb_ht_ghi")
		frappe.log_error(frappe.get_traceback(), "viec_he_thong: ghi ket qua")
		return 0
	return n


def bao_khong(hs, ma, ly_do, bay_gio=None):
	"""Nhân viên báo Không làm được một việc đang khoá Ra ca. Chỉ nhận khi việc đó đang thật sự còn."""
	from vagabond import cham_cong as cc

	cv = _dt()
	ma = str(ma or "")[3:]
	ly = cv._chu(ly_do, 300)
	if ma not in MA:
		frappe.throw("Không có việc này. Mở lại màn Chấm công.")
	if len(ly) < 3:
		frappe.throw("Ghi lý do không làm được để quản lý xem.")
	bg = _ra_luc(bay_gio) or cc._bay_gio()
	dong = cc.ca_sap_ra(hs.nhan_vien, bg)
	if not dong:
		frappe.throw("Bạn chưa vào ca nên chưa báo được việc này.")
	cd = cv.cai_dat()["he_thong"]
	if cd[ma]["che_do"] != KHOA:
		frappe.throw("Việc này không giữ Ra ca nên không cần báo Không làm được.")
	x = doc(dong[-1], cd, bay_gio=bg).get(ma)
	if not x or not x["con"]:
		return {"ok": 1, "da_co": 1, "viec": {"chu": "đã xong"}}
	cu = _da_ghi(dong).get(ma)
	if not cu or not (cu.xet or cu.diem_qly):
		d = _luu(dong[-1], ma, {"trang_thai": cv.KHONG, "ly_do": ly, "gia_tri": json.dumps(x["con"]), "nguoi_xong": frappe.session.user,
			"nv_xong": hs.nhan_vien, "ho_ten_xong": hs.ho_ten, "luc_xong": bg}, cu, bg)
		if cv.cai_dat()["cai_dat"]["bao_khong"]:
			cv._bao_khong(d)
	return {"ok": 1, "viec": dong_the(ma, cd[ma]["che_do"], x, ly)}


def quet(chi_ma=None, bay_gio=None):
	"""Mỗi giờ: việc còn sót đã được xử lý trong 24 giờ sau Ra ca thì thành Xong muộn; ca hết đã lâu mà người đó quên bấm
	Ra ca thì máy tự ghi kết quả. chi_ma: ca bench truyền đúng các dòng lịch của ca."""
	from vagabond import cham_cong as cc
	from vagabond import ho_so_nhan_su as hs_m

	cv = _dt()
	bg = _ra_luc(bay_gio) or cc._bay_gio()
	loc = {"cau_hinh": MA_CH, "trang_thai": cv.CHUA, "han_den": [">=", bg - datetime.timedelta(hours=XONG_MUON_GIO)]}
	if chi_ma is not None:
		loc["lich_ca"] = ["in", list(chi_ma) or [""]]
	n = 0
	for v in frappe.get_all(cv.DT, filters=loc, fields=["name", "ma_viec", "nhan_vien", "gia_tri"], limit_page_length=0):
		if v.ma_viec in MA and not con_treo(v.ma_viec, doc_ma(v.gia_tri)):
			d = frappe.get_doc(cv.DT, v.name, for_update=True)
			if d.trang_thai != cv.CHUA:
				continue
			d.update(dict(_nguoi_xong(v, bg), trang_thai=cv.XONG_MUON))
			d.flags.vgb_cv = True
			d.save(ignore_permissions=True)
			n += 1
	cd = cv.cai_dat()["he_thong"]
	if not any(x["che_do"] for x in cd.values()):
		return n
	for r in cc.dong_lich({"ngay": ["between", [bg.date() - datetime.timedelta(days=1), bg.date()]], "trang_thai": cc.DA_GUI}, chi_ma):
		_bd, kt = cc.khung_ca(r.ngay, r.gio_vao, r.gio_ra)
		if not r.vao_luc or r.ra_luc or bg < kt + datetime.timedelta(hours=QUEN_RA_GIO) or da_chot(_da_ghi([r])):
			continue
		user = frappe.db.get_value(hs_m.DT, {"nhan_vien": r.nhan_vien, "nguoi_dung": ["is", "set"]}, "nguoi_dung")
		if user:
			n += ghi_ket_qua([r], cd, user, bg, co=doc(r, cd, user, bg, het=kt))
	return n


def go_tinh_oan(chi_ma=None):
	"""Bản vá v1191, chạy một lần: dòng máy tự chấm cho người quên Ra ca mà tính cả phiếu lập sau giờ hết ca. Bỏ phiếu đó ra khỏi
	dòng, hết phiếu thì xoá dòng để không còn điểm 0 oan. Quản lý đã xét hay đã chấm thì không đụng. Trả số dòng đã sửa."""
	from vagabond import cham_cong as cc

	cv, n = _dt(), 0
	loc = {"cau_hinh": MA_CH, "trang_thai": ["in", [cv.CHUA, cv.XONG_MUON]]}
	if chi_ma is not None:
		loc["lich_ca"] = ["in", list(chi_ma) or [""]]
	for v in frappe.get_all(cv.DT, filters=loc, fields=["name", "lich_ca", "ma_viec", "gia_tri", "xet", "diem_qly", "han_den"], limit_page_length=0):
		r = frappe.db.get_value(cc.DT_LICH, v.lich_ca, ["ngay", "gio_vao", "gio_ra", "ra_luc"], as_dict=True)
		if not r or r.ra_luc or v.xet or v.diem_qly not in (None, "") or v.ma_viec not in MA:
			continue
		cu = doc_ma(v.gia_tri)
		con = _co_truoc(v.ma_viec, cu, cc.khung_ca(r.ngay, r.gio_vao, r.gio_ra)[1], v.han_den)
		if len(con) == len(cu):
			continue
		if con:
			frappe.db.set_value(cv.DT, v.name, "gia_tri", json.dumps(con), update_modified=False)
		else:
			frappe.db.delete(cv.DT, {"name": v.name})
		n += 1
	return n


def go_dem_nhap_oan(chi_ma=None):
	"""Bản vá v1210, chạy một lần: trước bản này việc Đếm phiếu nhập kho giao cả cho người không có quyền nhập kho và không có
	lối báo hàng chưa về, nên điểm 0 của việc này không nói được ai quên. Bỏ các dòng còn sót đó. Quản lý đã xét hay đã chấm thì
	giữ. Trả số dòng đã bỏ."""
	loc = {"cau_hinh": MA_CH, "ma_viec": "dem_nhap", "trang_thai": _dt().CHUA}
	if chi_ma is not None:
		loc["lich_ca"] = ["in", list(chi_ma) or [""]]
	ds = [v.name for v in frappe.get_all(_dt().DT, filters=loc, fields=["name", "xet", "diem_qly"], limit_page_length=0) if not v.xet and v.diem_qly in (None, "")]
	for ten in ds:
		frappe.db.delete(_dt().DT, {"name": ten})
	return len(ds)


def con_sot_cua(cac_lich):
	"""Dòng Còn sót cho thông báo Ra ca (bao_cham_cong)."""
	return cau_con_sot(frappe.get_all(_dt().DT, filters={"cau_hinh": MA_CH, "lich_ca": ["in", list(cac_lich) or [""]]},
		fields=["ten_viec", "trang_thai", "ly_do", "gia_tri"], order_by="creation asc", limit_page_length=0))


def danh_muc():
	"""Các việc cho màn Cài đặt."""
	return [{"ma": v[0], "ten": v[1], "phu": v[4]} for v in VIEC]
