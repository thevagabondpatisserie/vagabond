"""Sáu loại yêu cầu của nhân viên và ô Duyệt (nhân sự đợt 2, v703).

Tên giữ như iPOS HRM: Xin nghỉ, Xin đi muộn, Xin về sớm, Đổi ca, Nhờ làm thay, Bổ sung công.
Ô Duyệt gom thêm: Ca phát sinh, Thiết bị mới, Ảnh khuôn mặt, Xác nhận lượt chấm (người không
đồng ý chụp ảnh hoặc chấm ngoài vị trí). Mỗi yêu cầu một dòng "Vagabond Yeu Cau Nhan Su".

Luật (tài liệu docs/nhan-su mục 3, 4, 7):
- Đổi ca, Nhờ làm thay: người kia bấm Đồng ý trước, rồi mới tới quản lý; 2 cấp như iPOS.
- Cấp 1: người phụ trách bộ phận (hoặc phụ trách quầy của điểm). Cấp 2 và mọi cấp: Kế toán,
  giám đốc, Phòng Nhân sự. Không ai tự duyệt yêu cầu của mình.
- Từ chối phải ghi lý do; người gửi xem được trong Yêu cầu của tôi.
- Hai người bấm Duyệt cùng lúc chỉ ghi một lượt (khoá dòng, đọc trạng thái sau khoá).
- Xin đi muộn, Xin về sớm tối đa 3 lần mỗi tháng (Cài đặt sửa được; 0 là không cho gửi).

Phần THUẦN ở trên, phần chạm hệ ở dưới.
"""

import datetime
import json

from vagabond import cham_cong as cc

DT = "Vagabond Yeu Cau Nhan Su"
CHO_NHAN = "Chờ người nhận"
CHO_DUYET = "Chờ duyệt"
CHO_CAP_2 = "Chờ duyệt cấp 2"
DA_DUYET = "Đã duyệt"
TU_CHOI = "Từ chối"
DA_HUY = "Đã huỷ"
DANG_CHO = (CHO_NHAN, CHO_DUYET, CHO_CAP_2)
VAI_KE_TOAN = {"Accounts Manager", "AP Kiểm soát (FIN)"}
VAI_GIAM_DOC = {"Giám đốc", "AP Giám đốc"}
LOAI_DUYET = ("phat_sinh", "thiet_bi", "khuon_mat", "xac_nhan")
NHOM = {"nghi": "nghi", "di_muon": "muon_som", "ve_som": "muon_som", "doi_ca": "doi_ca", "lam_thay": "doi_ca",
	"bo_sung": "cham_cong", "phat_sinh": "cham_cong", "xac_nhan": "cham_cong", "tang_ca": "cham_cong", "thiet_bi": "thiet_bi", "khuon_mat": "thiet_bi"}
TEN_NHOM = {"nghi": "Nghỉ", "muon_som": "Đi muộn, về sớm", "doi_ca": "Đổi ca, làm thay", "cham_cong": "Chấm công",
	"thiet_bi": "Thiết bị, khuôn mặt"}
CHIP_TT = {CHO_NHAN: "y", CHO_DUYET: "y", CHO_CAP_2: "y", DA_DUYET: "g", TU_CHOI: "r", DA_HUY: "x"}
PHUT_XIN = (15, 30, 45, 60, 90, 120)


def kiem_gui(loai, du, lich, cd, so_lan_thang, bay_gio, phep=None):
	"""THUẦN: kiểm một yêu cầu trước khi gửi. lich: dòng lịch của ca (dict) hoặc None.
	so_lan_thang: số yêu cầu cùng loại đã gửi trong tháng (không tính đã huỷ, từ chối).
	phep: {"con_nam", "con_thang"} của loại nghỉ chọn (None là không giới hạn). Trả lỗi hoặc ""."""
	if loai not in cc.LOAI_YC:
		return "Loại yêu cầu không đúng."
	c = cd["yeu_cau"][loai]
	if not c["bat"]:
		return "%s đang tắt trong Cài đặt nhân sự." % cc.TEN_YC[loai]
	if c["toi_da"] is not None and so_lan_thang >= c["toi_da"]:
		return ("%s không được gửi." % cc.TEN_YC[loai]) if c["toi_da"] == 0 else \
			"Tháng này đã gửi %d lần %s, tối đa %d lần." % (so_lan_thang, cc.TEN_YC[loai].lower(), c["toi_da"])
	if not str(du.get("ly_do") or "").strip():
		return "Ghi lý do."
	bay_gio = cc.luc(bay_gio)
	if loai in ("di_muon", "ve_som", "doi_ca", "lam_thay") and not lich:
		return "Chọn ca cần gửi yêu cầu."
	if lich:
		if lich.get("trang_thai") != cc.DA_GUI:
			return "Ca này chưa có trong lịch đã gửi."
		bd, kt = cc.khung_ca(lich.get("ngay"), lich.get("gio_vao"), lich.get("gio_ra"))
		if loai != "bo_sung" and c["truoc_gio"] and bd and bay_gio > bd - datetime.timedelta(hours=c["truoc_gio"]):
			return "%s phải gửi trước giờ vào ca ít nhất %d giờ." % (cc.TEN_YC[loai], c["truoc_gio"])
		if loai in ("di_muon", "ve_som", "doi_ca", "lam_thay", "nghi") and bd and bay_gio >= kt:
			return "Ca này đã qua. Dùng Bổ sung công nếu cần sửa giờ."
		if loai in ("doi_ca", "lam_thay") and (lich.get("vao_luc") or lich.get("ra_luc")):
			return "Ca này đã có giờ chấm nên không đổi được."
	if loai in ("di_muon", "ve_som"):
		try:
			p = int(du.get("so_phut"))
		except (TypeError, ValueError):
			return "Chọn số phút."
		if p not in PHUT_XIN:
			return "Chọn số phút trong danh sách."
	if loai == "nghi":
		if not du.get("loai_nghi"):
			return "Chọn loại nghỉ."
		tu, den = cc.ngay(du.get("tu_ngay")), cc.ngay(du.get("den_ngay"))
		if not lich and (not tu or not den or den < tu):
			return "Chọn ngày nghỉ."
		if tu and den and (den - tu).days > 60:
			return "Mỗi yêu cầu nghỉ tối đa 61 ngày."
		# v712 (anh Việt chốt 03/12/2026 chiều): hết phép thì không cho nộp. Hai công tắc trong Cài đặt
		# (chan_het_phep, chan_vuot_thang), mặc định bật; tắt thì vẫn gửi được, người duyệt thấy
		# số còn và câu vượt mức (canh_bao_phep) rồi quyết.
		so = 1 if lich else (den - tu).days + 1
		if phep and phep.get("dan"):
			a, b = (cc.ngay(lich["ngay"]),) * 2 if lich else (tu, den)
			vuot = vuot_phep_dan(phep, a, b)
			if cd.get("chan_het_phep") and vuot:
				if phep.get("thu_viec"):
					return "Đang thử việc nên chưa dùng được loại nghỉ này. Chọn loại nghỉ khác."
				thang, xin, co = vuot
				return ("Đã dùng hết số ngày phép đang có." if co <= 0 else
					"Số ngày phép đang có là %s, xin %d ngày." % (so_chu(co), xin) if mot_thang(a, b) else
					"Tới hết tháng %s có %s ngày phép, xin %d ngày." % (thang, so_chu(co), xin)) + " Chọn loại nghỉ khác."
			vuot = vuot_thang_dan(phep, a, b)
			if cd.get("chan_vuot_thang") and vuot:
				return "Loại nghỉ này còn %s ngày trong tháng%s, xin %d ngày." % (so_chu(vuot[2]), "" if mot_thang(a, b) else " " + vuot[0], vuot[1])
		elif phep:
			if cd.get("chan_het_phep") and phep.get("con_nam") is not None and so > phep["con_nam"]:
				return ("Đã hết phép năm của loại nghỉ này." if phep["con_nam"] <= 0 else
					"Loại nghỉ này còn %s ngày trong năm, xin %d ngày." % (so_chu(phep["con_nam"]), so)) + " Chọn loại nghỉ khác."
			if cd.get("chan_vuot_thang") and phep.get("con_thang") is not None and so > phep["con_thang"]:
				return "Loại nghỉ này còn %s ngày trong tháng, xin %d ngày." % (so_chu(phep["con_thang"]), so)
	if loai in ("doi_ca", "lam_thay"):
		if not du.get("nguoi_nhan"):
			return "Chọn người %s." % ("đổi ca cùng" if loai == "doi_ca" else "làm thay")
		if du.get("nguoi_nhan") == (lich or {}).get("nhan_vien"):
			return "Không chọn chính mình."
		if loai == "doi_ca" and not du.get("lich_ca_doi"):
			return "Chọn ca của người đổi cùng."
	if loai == "bo_sung":
		if cc.phut(du.get("gio_vao")) is None and cc.phut(du.get("gio_ra")) is None:
			return "Ghi giờ vào hoặc giờ ra cần bổ sung."
		for o in ("gio_vao", "gio_ra"):
			if du.get(o) and cc.phut(du.get(o)) is None:
				return "Giờ phải dạng 06:00."
		d = cc.ngay((lich or {}).get("ngay") or du.get("tu_ngay"))
		if not d:
			return "Chọn ngày cần bổ sung."
		if d > cc.ngay(bay_gio):
			return "Không bổ sung công cho ngày chưa tới."
	return ""


def buoc_sau(tt, cap_can, viec):
	"""THUẦN: trạng thái sau một việc. viec: dong_y_nhan / tu_choi_nhan / duyet / tu_choi / huy.
	Trả (trạng thái mới, lỗi)."""
	if viec == "huy":
		return (DA_HUY, "") if tt in DANG_CHO else (tt, "Yêu cầu đã xử lý, không huỷ được.")
	if viec in ("dong_y_nhan", "tu_choi_nhan"):
		if tt != CHO_NHAN:
			return tt, "Yêu cầu không còn chờ bạn đồng ý."
		return (CHO_DUYET, "") if viec == "dong_y_nhan" else (TU_CHOI, "")
	if viec == "duyet":
		if tt == CHO_DUYET:
			return (CHO_CAP_2 if int(cap_can or 1) >= 2 else DA_DUYET), ""
		if tt == CHO_CAP_2:
			return DA_DUYET, ""
		return tt, "Yêu cầu không còn chờ duyệt."
	if viec == "tu_choi":
		if tt in (CHO_DUYET, CHO_CAP_2):
			return TU_CHOI, ""
		return tt, "Yêu cầu không còn chờ duyệt."
	return tt, "Việc không đúng."


def duyet_duoc(tt, nguoi, nguoi_gui, la_kt_gd, la_phu_trach):
	"""THUẦN: người này duyệt bước hiện tại được không. Cấp 1: phụ trách hoặc Kế toán, giám đốc;
	cấp 2: Kế toán, giám đốc. Không tự duyệt yêu cầu của mình."""
	if nguoi == nguoi_gui:
		return False
	if tt == CHO_DUYET:
		return bool(la_kt_gd or la_phu_trach)
	if tt == CHO_CAP_2:
		return bool(la_kt_gd)
	return False


def con_phep(loai_nghi, da_nam, da_thang, cho_duyet=0, ngoai=0):
	"""THUẦN: số ngày còn của một loại nghỉ (None là không giới hạn). da_nam, da_thang chỉ gồm
	ngày ĐÃ DUYỆT; ngày đang chờ duyệt đi riêng ở cho_duyet, không trừ trước (v712). v794: ngoai là
	số ngày đã dùng trong năm ghi ngoài app (nhập từ iPOS HRM), cộng vào đã dùng của năm."""
	nam = loai_nghi.get("ngay_nam")
	thang = loai_nghi.get("toi_da_thang")
	da_nam = da_nam + (ngoai or 0)
	return {"con_nam": None if nam is None else max(0, nam - da_nam),
		"con_thang": None if thang is None else max(0, thang - da_thang), "da_nam": da_nam, "da_thang": da_thang,
		"ngay_nam": nam, "toi_da_thang": thang, "cho_duyet": cho_duyet, "ngoai": ngoai or 0}


# ---------------- v944 Phép cộng dần theo tháng (cách tính của bảng lương Adecco) ----------------
# Anh Việt 22/12/2026 chọn "Theo cách Adecco": số còn lại tới cuối tháng mốc, mỗi tháng làm sau đó
# cộng 1 ngày (12 ngày mỗi năm chia 12 tháng), trừ ngày nghỉ đã duyệt trên app. Người chưa có mốc
# tính từ tháng vào làm, sớm nhất tháng 6/2026 là tháng Adecco bắt đầu cộng; đang thử việc thì chưa
# dùng được, hết thử việc thì cộng lại từ tháng vào làm. Bật theo từng loại nghỉ: cach_cong = "thang".
CONG_TU = datetime.date(2026, 6, 1)
THANG_XET = 4   # một yêu cầu tối đa 61 ngày nên chạm nhiều nhất bốn tháng (31/12 tới 01/03)


def so_thang(den, d):
	"""THUẦN: số tháng sau tháng của den, tính tới hết tháng của d (không âm)."""
	return max(0, (d.year - den.year) * 12 + d.month - den.month)


def ngay_cong(ngay_nam, thang):
	"""THUẦN: số ngày phép cộng sau số tháng làm, làm tròn xuống nửa ngày."""
	return int(float(ngay_nam or 0) * thang / 12 * 2 + 1e-9) / 2


def doc_moc(tho, ma):
	"""THUẦN: mốc phép còn lại của loại ma trong ô phep_ipos: {"den": ngày, "so": số ngày} hoặc None."""
	try:
		d = json.loads(tho or "{}") if not isinstance(tho, dict) else tho
		v = (d.get("moc") or {}).get(ma) or {}
		if v.get("so") is None or not cc.ngay(v.get("den")):
			return None
		return {"den": cc.ngay(v["den"]), "so": float(v["so"])}
	except (ValueError, TypeError, AttributeError):
		return None


def goc_phep(tho, ma, ngay_vao, thu_viec):
	"""THUẦN: điểm bắt đầu cộng dần của một người. None: chưa có mốc lẫn ngày vào làm."""
	m = doc_moc(tho, ma)
	if m:
		return dict(m, moc=1, thu_viec=0)
	vao = cc.ngay(ngay_vao)
	if not vao:
		return None
	dau = max(vao, CONG_TU).replace(day=1)
	ngoai = sum(doc_phep_ngoai(tho, ma, n) for n in range(dau.year, dau.year + 60))
	return {"den": dau - datetime.timedelta(days=1), "so": -ngoai, "moc": 0, "thu_viec": 1 if thu_viec else 0}


def theo_thang(khoang, den, het=None):
	"""THUẦN: {(năm, tháng): số ngày nghỉ} của các khoảng (từ, đến), chỉ ngày sau den, tới het nếu có."""
	ra = {}
	for tu, toi in khoang:
		a, b = max(cc.ngay(tu), den + datetime.timedelta(days=1)), cc.ngay(toi)
		b = min(b, het) if het else b
		while a <= b:
			ra[(a.year, a.month)] = ra.get((a.year, a.month), 0) + 1
			a += datetime.timedelta(days=1)
	return ra


def con_dan(loai_nghi, goc, da, d, cho_duyet=0):
	"""THUẦN: số phép đang có vào tháng của d theo cách cộng dần. da: theo_thang của ngày ĐÃ DUYỆT.
	Ngày đã duyệt ở tháng sau được trừ bằng phép tháng đó, thiếu mới lấn vào phép đang có.
	theo: từ tháng của d trở đi, "co" là tổng số ngày xin được tới hết tháng đó, "muc" là mức tối đa còn lại
	của riêng tháng đó; một yêu cầu vắt qua nhiều tháng được kiểm theo từng tháng (Codex #925)."""
	d = max(d, goc["den"])
	def ton(n, t):
		x = datetime.date(n, t, 1)
		return goc["so"] + ngay_cong(loai_nghi.get("ngay_nam"), so_thang(goc["den"], x)) - sum(v for k, v in da.items() if k <= (n, t))
	da_thang, toi_da = da.get((d.year, d.month), 0), loai_nghi.get("toi_da_thang")
	theo = []
	for i in range(THANG_XET):
		k = ((d.year * 12 + d.month - 1 + i) // 12, (d.month - 1 + i) % 12 + 1)
		con = 0 if goc.get("thu_viec") else max(0, min([ton(*k)] + [ton(*x) for x in da if x > k]))
		theo.append({"thang": "%04d-%02d" % k, "co": int(con) if con == int(con) else con,
			"muc": None if toi_da is None else max(0, toi_da - da.get(k, 0))})
	da_dung = sum(v for k, v in da.items() if k <= (d.year, d.month))
	return {"dan": 1, "thu_viec": goc.get("thu_viec") or 0, "moc": str(goc["den"]) if goc.get("moc") else "",
		"theo": theo, "con_nam": theo[0]["co"], "ngay_nam": loai_nghi.get("ngay_nam"), "da_nam": da_dung, "da_thang": da_thang,
		"con_thang": None if toi_da is None else max(0, toi_da - da_thang), "toi_da_thang": toi_da, "cho_duyet": cho_duyet, "ngoai": 0}


def mot_thang(tu, den):
	"""THUẦN: khoảng nghỉ nằm gọn trong một tháng."""
	return str(tu)[:7] == str(den)[:7]


def vuot_phep_dan(phep, tu, den):
	"""THUẦN: tháng đầu tiên mà số ngày xin cộng dồn vượt số phép có tới hết tháng đó: (tháng, xin, có) hoặc None."""
	tong = 0
	for t, so in _xin_theo_thang(tu, den):
		tong += so
		co = next((x["co"] for x in phep["theo"] if x["thang"] == t), phep["con_nam"])
		if tong > co:
			return "%s/%s" % (t[5:], t[:4]), tong, co
	return None


def vuot_thang_dan(phep, tu, den):
	"""THUẦN: tháng đầu tiên mà số ngày xin vượt mức tối đa còn lại của riêng tháng đó: (tháng, xin, còn) hoặc None."""
	for t, so in _xin_theo_thang(tu, den):
		muc = next((x["muc"] for x in phep["theo"] if x["thang"] == t), phep["con_thang"])
		if muc is not None and so > muc:
			return "%s/%s" % (t[5:], t[:4]), so, muc
	return None


def _xin_theo_thang(tu, den):
	dem = theo_thang([(tu, den)], cc.ngay(tu) - datetime.timedelta(days=1))
	return [("%04d-%02d" % k, dem[k]) for k in sorted(dem)]


def dang_thu_viec(het_thu_viec, ngay_chinh_thuc, d):
	"""THUẦN: còn thử việc vào ngày d (ngày chính thức chưa tới và chưa qua ngày hết thử việc). Xem lại tháng cũ
	thì xét đúng ngày đó: ghi chính thức từ 01/12 thì 30/11 vẫn là thử việc (Codex #925)."""
	return bool(het_thu_viec and cc.ngay(het_thu_viec) >= d and not (ngay_chinh_thuc and cc.ngay(ngay_chinh_thuc) <= d))


def so_chu(x):
	"""THUẦN: 3 thành "3", 2.5 thành "2,5" (phép nhập từ iPOS có thể nửa ngày)."""
	try:
		x = round(float(x or 0), 2)
	except (TypeError, ValueError):
		return "0"
	return str(int(x)) if x == int(x) else ("%g" % x).replace(".", ",")


def canh_bao_phep(phep, so_ngay, tu=None, den=None):
	"""THUẦN: câu cho người duyệt khi yêu cầu nghỉ vượt số ngày còn (đã trừ ngày đã duyệt). Phép cộng dần cần
	thêm khoảng ngày tu, den để kiểm từng tháng."""
	if not phep:
		return ""
	if phep.get("dan"):
		vuot = vuot_phep_dan(phep, tu, den)
		if vuot and phep.get("thu_viec"):
			return "Xin %d ngày, người này đang thử việc nên chưa dùng được loại nghỉ này." % so_ngay
		if vuot:
			return "Xin %d ngày, số ngày phép đang có chỉ còn %s." % (so_ngay, so_chu(vuot[2])) if mot_thang(tu, den) else \
				"Tới hết tháng %s xin %d ngày, chỉ có %s ngày phép." % (vuot[0], vuot[1], so_chu(vuot[2]))
		vuot = vuot_thang_dan(phep, tu, den)
		if vuot:
			return "Xin %d ngày, loại nghỉ này chỉ còn %s ngày trong tháng." % (so_ngay, so_chu(vuot[2])) if mot_thang(tu, den) else \
				"Tháng %s xin %d ngày, loại nghỉ này chỉ còn %s ngày trong tháng." % (vuot[0], vuot[1], so_chu(vuot[2]))
		return ""
	if phep.get("con_nam") is not None and so_ngay > phep["con_nam"]:
		return "Xin %d ngày, loại nghỉ này chỉ còn %s ngày trong năm." % (so_ngay, so_chu(phep["con_nam"]))
	if phep.get("con_thang") is not None and so_ngay > phep["con_thang"]:
		return "Xin %d ngày, loại nghỉ này chỉ còn %s ngày trong tháng." % (so_ngay, so_chu(phep["con_thang"]))
	return ""


def chu_phep(phep):
	"""THUẦN: dòng phụ trên thẻ duyệt."""
	if not phep or phep.get("ngay_nam") is None:
		return ""
	chu = "còn %s/%s ngày trong năm" % (so_chu(phep["con_nam"]), so_chu(phep["ngay_nam"]))
	if phep.get("dan"):
		chu = "đang thử việc, chưa có phép" if phep.get("thu_viec") else "đang có %s ngày phép" % so_chu(phep["con_nam"])
	if phep.get("ngoai"):
		chu += " (đã dùng %s ngày trên iPOS)" % so_chu(phep["ngoai"])
	if phep.get("cho_duyet"):
		chu += ", đang chờ duyệt %d ngày" % phep["cho_duyet"]
	return chu


def so_ngay_trong(tu, den, d0, d1):
	"""THUẦN: số ngày của khoảng [tu, den] rơi trong [d0, d1]."""
	a, b = max(cc.ngay(tu), cc.ngay(d0)), min(cc.ngay(den), cc.ngay(d1))
	return max(0, (b - a).days + 1)


# ------------------------------------------------------------- phần chạm Frappe

import frappe  # noqa: E402

F = ["name", "loai", "nhan_vien", "ho_ten", "bo_phan", "diem", "lich_ca", "ngay", "tu_ngay", "den_ngay", "so_phut", "gio_vao",
	"gio_ra", "loai_nghi", "ten_loai_nghi", "nguoi_nhan", "nguoi_nhan_ten", "lich_ca_doi", "ly_do", "trang_thai", "cap_can",
	"nguoi_gui", "nguoi_duyet_1", "nguoi_duyet_2", "ly_do_tu_choi", "luot_cham", "thiet_bi", "creation", "modified", "ban_luu",
	"thong_tin", "he_so", "nhac_luc"]


def _tao(gt):
	doc = frappe.get_doc(dict(gt, doctype=DT, ban_luu=0))
	doc.flags.vgb_yc = True
	doc.insert(ignore_permissions=True)
	if doc.trang_thai == CHO_DUYET:
		from vagabond import nhac_duyet_ns
		nhac_duyet_ns.xep(doc.name)
	return doc


def _nk(doc, viec, ghi="", nguoi=None):
	"""nguoi: để trống là người đang đăng nhập; việc hệ thống tự làm truyền "Hệ thống"."""
	try:
		nk = json.loads(doc.get("nhat_ky") or "[]")
	except ValueError:
		nk = []
	from frappe.utils import get_fullname
	nk.append({"luc": str(cc._bay_gio())[:16], "nguoi": nguoi or get_fullname(frappe.session.user), "viec": viec, "ghi": str(ghi or "")[:300]})
	doc.nhat_ky = json.dumps(nk[-40:], ensure_ascii=False)


def _hs_toi():
	hs = cc.toi()
	if not hs:
		frappe.throw("Tài khoản chưa nối với hồ sơ nhân viên. Báo Phòng Nhân sự.")
	return hs


def _so_lan_thang(nv, loai, ngay_ca):
	d0, d1 = cc.dau_thang(ngay_ca), cc.cuoi_thang(ngay_ca)
	return frappe.db.count(DT, {"nhan_vien": nv, "loai": loai, "ngay": ["between", [d0, d1]],
		"trang_thai": ["not in", [DA_HUY, TU_CHOI]]})


def _da_nghi(nv, loai_nghi, d0, d1, bo=None, cho=False):
	"""Số ngày nghỉ của loại này trong [d0, d1]: đã duyệt, hoặc (cho=True) đang chờ duyệt."""
	n = 0
	for r in frappe.get_all(DT, filters={"nhan_vien": nv, "loai": "nghi", "loai_nghi": loai_nghi,
			"trang_thai": ["in", list(DANG_CHO)] if cho else DA_DUYET, "tu_ngay": ["<=", d1], "den_ngay": [">=", d0]},
			fields=["name", "tu_ngay", "den_ngay"], limit_page_length=0):
		if r.name != bo:
			n += so_ngay_trong(r.tu_ngay, r.den_ngay, d0, d1)
	return n


def phep_loai(nv, ln, ngay_xet, bo=None):
	"""MỘT nguồn cho số phép của một người với một loại nghỉ (màn gửi, màn duyệt, báo cáo): năm và
	tháng của ngay_xet. bo: mã yêu cầu đang xét, không tính vào số chờ duyệt. v794: cộng số ngày đã
	dùng trên iPOS HRM của năm đó (phep_ngoai)."""
	d = cc.ngay(ngay_xet)
	goc = _goc_cua(nv, ln, d) if ln.get("cach_cong") == "thang" else None
	if goc:
		xa = datetime.date(d.year + 2, 12, 31)
		khoang = [(r.tu_ngay, r.den_ngay) for r in frappe.get_all(DT, filters={"nhan_vien": nv, "loai": "nghi", "loai_nghi": ln["ma"],
			"trang_thai": DA_DUYET, "den_ngay": [">", goc["den"]]}, fields=["tu_ngay", "den_ngay"], limit_page_length=0)]
		return con_dan(ln, goc, theo_thang(khoang, goc["den"]), d,
			_da_nghi(nv, ln["ma"], goc["den"] + datetime.timedelta(days=1), xa, bo=bo, cho=True))
	n0, n1 = datetime.date(d.year, 1, 1), datetime.date(d.year, 12, 31)
	return con_phep(ln, _da_nghi(nv, ln["ma"], n0, n1), _da_nghi(nv, ln["ma"], cc.dau_thang(d), cc.cuoi_thang(d)),
		_da_nghi(nv, ln["ma"], n0, n1, bo=bo, cho=True), phep_ngoai(nv, ln["ma"], d.year))


def _goc_cua(nv, ln, d):
	"""Điểm bắt đầu cộng dần của một nhân viên, đọc từ hồ sơ nhân sự và Nhân viên."""
	from vagabond import ho_so_nhan_su as hs_m
	h = frappe.db.get_value(hs_m.DT, {"nhan_vien": nv}, ["phep_ipos", "het_thu_viec"], as_dict=True, order_by="creation desc") or {}
	e = frappe.db.get_value("Employee", nv, ["date_of_joining", "final_confirmation_date"], as_dict=True) or {}
	return goc_phep(h.get("phep_ipos"), ln["ma"], e.get("date_of_joining"),
		dang_thu_viec(h.get("het_thu_viec"), e.get("final_confirmation_date"), d))


def doc_phep_ngoai(tho, ma, nam):
	"""THUẦN: số ngày đã dùng ngoài app của loại ma trong năm, từ ô phep_ipos của hồ sơ
	({"2026": {"mã loại": {"so": 3, "luc": ..., "nguoi": ...}}}). Hỏng hay thiếu là 0."""
	try:
		d = json.loads(tho or "{}") if not isinstance(tho, dict) else tho
		v = ((d.get(str(nam)) or {}).get(ma) or {}).get("so")
		return max(0.0, float(v or 0))
	except (ValueError, TypeError, AttributeError):
		return 0.0


def phep_ngoai(nv, ma, nam):
	from vagabond import ho_so_nhan_su as hs_m
	tho = frappe.db.get_value(hs_m.DT, {"nhan_vien": nv}, "phep_ipos", order_by="creation desc") if nv else None
	return doc_phep_ngoai(tho, ma, nam)


def phep_cua(hs, hn, loai_nghi=None):
	cd = cc._cd()
	ra = []
	for ln in cd["loai_nghi"]:
		if not ln.get("hoat_dong") or (loai_nghi and ln["ma"] != loai_nghi):
			continue
		ap = ln.get("ap_dung")
		toan = str(hs.get("loai_nv") or "").lower().startswith("toàn")
		if (ap == "toan_tg" and not toan) or (ap == "ban_tg" and toan):
			continue
		ra.append(dict(phep_loai(hs.nhan_vien, ln, hn), ma=ln["ma"], ten=ln["ten"], co_luong=ln["co_luong"],
			chan_nam=1 if cd.get("chan_het_phep") else 0, chan_thang=1 if cd.get("chan_vuot_thang") else 0))
	return ra


@frappe.whitelist(methods=["POST"])
def gui(loai=None, du_lieu=None):
	"""Nhân viên gửi yêu cầu. Khoá theo người để hai lần bấm không tạo hai yêu cầu."""
	hs = _hs_toi()
	du = json.loads(du_lieu) if isinstance(du_lieu, str) else (du_lieu or {})
	frappe.db.sql("select name from `tabEmployee` where name=%s for update", hs.nhan_vien)
	return _gui(hs, loai, du)


def _gui(hs, loai, du, bay_gio=None):
	cd = cc._cd()
	bg = cc.luc(bay_gio) or cc._bay_gio()
	lich = None
	if du.get("lich_ca"):
		lich = frappe.db.get_value(cc.DT_LICH, du["lich_ca"], cc.F_LICH, as_dict=True)
		if not lich or lich.nhan_vien != hs.nhan_vien:
			frappe.throw("Không thấy ca của bạn.")
	ngay_yc = cc.ngay((lich or {}).get("ngay") or du.get("tu_ngay")) or bg.date()
	# Yêu cầu cùng ca, cùng loại đang chờ: không tạo thêm.
	if lich and frappe.db.exists(DT, {"lich_ca": lich.name, "loai": loai, "trang_thai": ["in", list(DANG_CHO)]}):
		frappe.throw("Ca này đã có yêu cầu %s đang chờ." % cc.TEN_YC.get(loai, "").lower())
	from vagabond import may_duyet_ns as md
	# v1234: máy duyệt ngay nên bấm Gửi hai lần, hay gửi lại vì mất mạng, thấy đơn trước đã duyệt chứ không còn chờ. Trả lại đơn đó.
	da = md.da_duyet_cung_ca(lich, loai, F)
	if da and int(da[0].so_phut or 0) == int(du.get("so_phut") or 0):
		return _dong(da[0])
	phep = None
	ln = None
	if loai == "nghi":
		ln = next((x for x in cd["loai_nghi"] if x["ma"] == du.get("loai_nghi") and x.get("hoat_dong")), None)
		if not ln and du.get("loai_nghi"):
			frappe.throw("Loại nghỉ không còn dùng.")
		if ln:
			phep = phep_loai(hs.nhan_vien, ln, ngay_yc)
	loi = kiem_gui(loai, du, lich, cd, _so_lan_thang(hs.nhan_vien, loai, ngay_yc), bg, phep)
	if loi:
		frappe.throw(loi)
	if loai == "bo_sung":
		from vagabond import quen_ra
		loi = quen_ra.loi_bo_sung(du, [lich] if lich else quen_ra._dong_ngay(hs.nhan_vien, ngay_yc), cd, bg)
		if loi:
			frappe.throw(loi)
	may = (md.NGUOI, "")
	gt = {"loai": loai, "nhan_vien": hs.nhan_vien, "ho_ten": hs.ho_ten, "bo_phan": hs.bo_phan, "diem": (lich or {}).get("diem") or "",
		"lich_ca": (lich or {}).get("name"), "ngay": ngay_yc, "ly_do": str(du.get("ly_do")).strip()[:500],
		"nguoi_gui": frappe.session.user, "cap_can": cd["yeu_cau"][loai]["cap"], "trang_thai": CHO_DUYET}
	if loai == "nghi":
		gt.update({"loai_nghi": ln["ma"], "ten_loai_nghi": ln["ten"], "tu_ngay": ngay_yc if lich else cc.ngay(du["tu_ngay"]),
			"den_ngay": ngay_yc if lich else cc.ngay(du["den_ngay"])})
	elif loai in ("di_muon", "ve_som"):
		gt["so_phut"] = int(du["so_phut"])
		may = md.xet_muon_som(hs, loai, lich, gt["so_phut"], cd, bg)
		md.ghi(gt, *may)
	elif loai == "bo_sung":
		if not lich:
			# v1022: ngày đó có ca đang thiếu đúng giờ này thì điền vào ca ấy, không đẻ thêm Ca phát sinh cạnh ca trống.
			from vagabond import cham_hoi
			gt["lich_ca"] = cham_hoi.ca_thieu_ngay(hs.nhan_vien, ngay_yc, du, bg)
			if gt["lich_ca"] and frappe.db.exists(DT, {"lich_ca": gt["lich_ca"], "loai": loai, "trang_thai": ["in", list(DANG_CHO)]}):
				frappe.throw("Ca này đã có yêu cầu bổ sung công đang chờ.")
		gt.update({"gio_vao": du.get("gio_vao") or "", "gio_ra": du.get("gio_ra") or ""})
	elif loai in ("doi_ca", "lam_thay"):
		from vagabond import ho_so_nhan_su as hs_m
		kia = frappe.db.get_value(hs_m.DT, {"nhan_vien": du["nguoi_nhan"]}, ["ho_ten", "nguoi_dung"], as_dict=True)
		if not kia:
			frappe.throw("Không thấy người nhận.")
		gt.update({"nguoi_nhan": du["nguoi_nhan"], "nguoi_nhan_ten": kia.ho_ten, "trang_thai": CHO_NHAN})
		if loai == "doi_ca":
			kc = frappe.db.get_value(cc.DT_LICH, du["lich_ca_doi"], ["nhan_vien", "trang_thai", "vao_luc", "ra_luc"], as_dict=True)
			if not kc or kc.nhan_vien != du["nguoi_nhan"] or kc.trang_thai != cc.DA_GUI or kc.vao_luc or kc.ra_luc:
				frappe.throw("Ca của người đổi cùng không đổi được.")
			gt["lich_ca_doi"] = du["lich_ca_doi"]
		# Codex #637: chặn ngay lúc gửi nếu đổi xong có người bị hai ca chồng giờ (bước duyệt
		# cuối kiểm lại lần nữa vì lịch có thể đã đổi trong lúc chờ).
		doi = [(lich.name, du["nguoi_nhan"])] + ([(du["lich_ca_doi"], hs.nhan_vien)] if loai == "doi_ca" else [])
		_kiem_trung_khi_doi(doi, [x[0] for x in doi])
	doc = _tao(gt)
	_nk(doc, "Gửi yêu cầu")
	md.nhat_ky(doc, *may)
	doc.save(ignore_permissions=True)
	return _cho_man(doc)


# ---------- các loại duyệt hệ thống tự tạo

def tao_phat_sinh(lich, hs):
	_tao({"loai": "phat_sinh", "nhan_vien": hs.nhan_vien, "ho_ten": hs.ho_ten, "bo_phan": hs.bo_phan, "diem": lich.diem or "",
		"lich_ca": lich.name, "ngay": lich.ngay, "ly_do": "Chấm công khi chưa có lịch", "nguoi_gui": frappe.session.user,
		"cap_can": 1, "trang_thai": CHO_DUYET})


def tu_duyet_phat_sinh_dang_cho(chi_ma=None):
	"""v823 (anh Việt 15/12/2026): Ca phát sinh tự chấm không cần duyệt nữa. Các đơn Ca phát sinh còn
	chờ từ trước thì ghi nhận luôn: dòng lịch chờ duyệt thành Đã gửi, đơn thành Đã duyệt, nhật ký đơn ghi
	rõ máy tự ghi nhận theo quyết định này. Bỏ qua tháng đã khoá kỳ (số đã gửi Phòng Nhân sự) và dòng lịch
	đã huỷ. chi_ma: chỉ xét các đơn này (ca bench). Chạy lại không đổi gì. Trả số đơn đã ghi nhận."""
	loc = {"loai": "phat_sinh", "trang_thai": ["in", list(DANG_CHO)]}
	if chi_ma is not None:
		loc["name"] = ["in", list(chi_ma) or [""]]
	da = 0
	for ten in frappe.get_all(DT, filters=loc, pluck="name", order_by="creation asc", limit_page_length=0):
		frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT, (ten,))
		doc = frappe.get_doc(DT, ten)
		if doc.trang_thai not in DANG_CHO or not doc.lich_ca:
			continue
		thang = str(doc.ngay or "")[:7]
		if thang and frappe.db.get_value(cc.DT_KY, {"thang": thang, "khoa": 1}, "name"):
			continue
		tt = frappe.db.sql("select trang_thai from `tab%s` where name=%%s for update" % cc.DT_LICH, (doc.lich_ca,))
		tt = tt[0][0] if tt else None
		if tt not in (cc.CHO_DUYET, cc.DA_GUI):
			continue
		if tt == cc.CHO_DUYET:
			frappe.db.set_value(cc.DT_LICH, doc.lich_ca, "trang_thai", cc.DA_GUI)
		doc.trang_thai = DA_DUYET
		doc.ban_luu = int(doc.ban_luu or 0) + 1
		_nk(doc, "Duyệt", "Máy tự ghi nhận: từ 15/12/2026 Ca phát sinh không cần duyệt.")
		doc.flags.vgb_yc = True
		doc.save(ignore_permissions=True)
		da += 1
	return da


def tao_thiet_bi(tb, hs, ma, cd, bg):
	"""Trả True khi hỏi được máy cũ (doi_may.py); người phụ trách vẫn duyệt được bất cứ lúc nào."""
	from vagabond import doi_may
	doc = _tao({"loai": "thiet_bi", "nhan_vien": hs.nhan_vien, "ho_ten": hs.ho_ten, "bo_phan": hs.bo_phan, "ngay": cc._hom_nay(),
		"ly_do": "Đăng ký thiết bị chấm công mới", "thiet_bi": tb, "nguoi_gui": frappe.session.user, "cap_can": 1,
		"trang_thai": CHO_DUYET})
	return doi_may.khi_tao(doc, ma, cd, bg)


def tao_khuon_mat(hs):
	for r in frappe.get_all(DT, filters={"nhan_vien": hs.nhan_vien, "loai": "khuon_mat", "trang_thai": CHO_DUYET}, pluck="name"):
		frappe.db.set_value(DT, r, "trang_thai", DA_HUY, update_modified=False)
	_tao({"loai": "khuon_mat", "nhan_vien": hs.nhan_vien, "ho_ten": hs.ho_ten, "bo_phan": hs.bo_phan, "ngay": cc._hom_nay(),
		"ly_do": "Ảnh đăng ký khuôn mặt", "nguoi_gui": frappe.session.user, "cap_can": 1, "trang_thai": CHO_DUYET})


def tao_xac_nhan_luot(luot, hs):
	_tao({"loai": "xac_nhan", "nhan_vien": hs.nhan_vien, "ho_ten": hs.ho_ten, "bo_phan": hs.bo_phan, "diem": luot.diem or "",
		"lich_ca": luot.lich_ca, "ngay": cc.luc(luot.luc).date(), "luot_cham": luot.name,
		"ly_do": "%s lúc %s: %s" % (luot.loai, str(luot.luc)[11:16], luot.ly_do_xac_nhan or "cần xác nhận"),
		"nguoi_gui": frappe.session.user, "cap_can": 1, "trang_thai": CHO_DUYET})


# ---------- đọc cho cham_cong

def da_duyet_cho_lich(ds_ma):
	"""{mã lịch: {"nghi": tên loại nghỉ, "di_muon": phút, "ve_som": phút}} từ yêu cầu đã duyệt."""
	if not ds_ma:
		return {}
	lich = {r.name: r for r in frappe.get_all(cc.DT_LICH, filters={"name": ["in", ds_ma]}, fields=["name", "nhan_vien", "ngay"],
		limit_page_length=0)}
	ra = {}
	for r in frappe.get_all(DT, filters={"lich_ca": ["in", ds_ma], "trang_thai": DA_DUYET, "loai": ["in", ["di_muon", "ve_som", "nghi", "tang_ca"]]},
			fields=["lich_ca", "loai", "so_phut", "ten_loai_nghi", "he_so"], limit_page_length=0):
		x = ra.setdefault(r.lich_ca, {})
		if r.loai == "nghi":
			x["nghi"] = r.ten_loai_nghi or "Nghỉ phép"
		elif r.loai == "tang_ca":
			x["tang_ca"] = {"phut": int(r.so_phut or 0), "he_so": r.he_so}
		else:
			x[r.loai] = int(r.so_phut or 0)
	nv = list({r.nhan_vien for r in lich.values()})
	if nv:
		ngay_ds = [r.ngay for r in lich.values()]
		for y in frappe.get_all(DT, filters={"nhan_vien": ["in", nv], "loai": "nghi", "trang_thai": DA_DUYET, "lich_ca": ["is", "not set"],
				"tu_ngay": ["<=", max(ngay_ds)], "den_ngay": [">=", min(ngay_ds)]},
				fields=["nhan_vien", "tu_ngay", "den_ngay", "ten_loai_nghi"], limit_page_length=0):
			for m, r in lich.items():
				if r.nhan_vien == y.nhan_vien and cc.ngay(y.tu_ngay) <= cc.ngay(r.ngay) <= cc.ngay(y.den_ngay):
					ra.setdefault(m, {})["nghi"] = y.ten_loai_nghi or "Nghỉ phép"
	return ra


def nghi_trong(d0, d1, nvs):
	"""{nhân viên: [ngày]} đã được duyệt nghỉ trong [d0, d1] (cho Xếp lịch làm mờ người nghỉ)."""
	ra = {}
	if not nvs:
		return ra
	for y in frappe.get_all(DT, filters={"nhan_vien": ["in", list(nvs)], "loai": "nghi", "trang_thai": DA_DUYET,
			"tu_ngay": ["<=", d1], "den_ngay": [">=", d0]}, fields=["nhan_vien", "tu_ngay", "den_ngay"], limit_page_length=0):
		d = max(cc.ngay(y.tu_ngay), cc.ngay(d0))
		while d <= min(cc.ngay(y.den_ngay), cc.ngay(d1)):
			ra.setdefault(y.nhan_vien, []).append(str(d))
			d += datetime.timedelta(days=1)
	return ra


def cua_toi_ds(nv):
	ds = frappe.get_all(DT, filters={"nhan_vien": nv, "loai": ["in", list(cc.LOAI_YC) + ["tang_ca"]]}, fields=F, order_by="creation desc",
		limit_page_length=60)
	cho_toi = frappe.get_all(DT, filters={"nguoi_nhan": nv, "trang_thai": CHO_NHAN}, fields=F, order_by="creation desc",
		limit_page_length=20)
	return {"cua_toi": [_dong(r) for r in ds], "cho_toi": [_dong(r) for r in cho_toi]}


# ---------- màn Duyệt

def _pham_vi_duyet():
	vai = cc._vai()
	return cc.quan_ly_cua(vai, chuc="duyet"), cc.la_ke_toan_gd(vai) or cc.pns_chuc(vai, "duyet")


def _la_phu_trach(r, pv):
	return cc._trong_pham_vi({"bo_phan": r.get("bo_phan"), "diem": r.get("diem")}, pv)


def _quyen_kt(r, vai, kt_gd):
	"""v957 (anh Việt 22/12/2026): tăng ca trên 20 giờ một tháng do Kế toán duyệt, không phải giám đốc hay Phòng Nhân sự."""
	return bool(set(vai) & VAI_KE_TOAN) if r.get("loai") == "tang_ca" and r.get("trang_thai") == CHO_CAP_2 else kt_gd


def _khong_nhac_gd(r, vai, nguoi):
	"""v957: giám đốc không phải duyệt tăng ca nên không đếm vào việc của giám đốc, trừ khi chính giám đốc là
	người phụ trách bộ phận hay điểm đó."""
	if r.get("loai") != "tang_ca" or not set(vai) & VAI_GIAM_DOC:
		return False
	from vagabond import tu_lo_lich
	return r.get("trang_thai") != CHO_DUYET or nguoi not in tu_lo_lich.phu_trach_cua(cc._cd(), r)


def _bo_duyet_duoc(r, nguoi, kt_gd, la_phu_trach):
	"""v1234: đơn máy tự duyệt thì người phụ trách, Kế toán, giám đốc từ chối lại được khi kỳ công chưa khoá."""
	from vagabond import may_duyet_ns, tang_ca
	return bool(r.get("trang_thai") == DA_DUYET and may_duyet_ns.may_tu_duyet(r) and nguoi != r.get("nguoi_gui") and (kt_gd or la_phu_trach) and not tang_ca._ky_khoa(r.get("ngay")))


def _dong(r, nguoi=None, pv=None, kt_gd=False):
	from vagabond import may_duyet_ns
	tt = r.trang_thai
	tom = _tom_tat(r)
	d = {"ma": r.name, "loai": r.loai, "ten_loai": cc.TEN_YC.get(r.loai, r.loai), "nhom": NHOM.get(r.loai, ""),
		"ho_ten": r.ho_ten, "bo_phan": r.bo_phan or "", "diem": r.diem or "", "ngay": str(r.ngay or ""),
		"ten_ngay": cc.ten_ngay(r.ngay), "tt": tt, "mau": CHIP_TT.get(tt, "x"), "tom_tat": tom, "ly_do": r.ly_do or "",
		"ly_do_tu_choi": r.ly_do_tu_choi or "", "nguoi_nhan_ten": r.nguoi_nhan_ten or "", "ban_luu": int(r.ban_luu or 0),
		"co_anh": 1 if r.luot_cham else 0, "luot_cham": r.luot_cham or "", "creation": str(r.creation)[:16],
		"thong_tin": r.thong_tin or "",
		# v978: đơn hệ thống tự duyệt nói rõ duyệt vì sao (tu_duyet_cham.py).
		"tu_duyet": (r.thong_tin or "") if tt == DA_DUYET and (r.loai in ("xac_nhan", "thiet_bi") or may_duyet_ns.may_tu_duyet(r)) else ""}
	if nguoi is not None:
		d["duyet"] = 1 if duyet_duoc(tt, nguoi, r.nguoi_gui, _quyen_kt(r, cc._vai(), kt_gd), _la_phu_trach(r, pv)) else 0
		# v876: dòng của chính người xem không có nút Duyệt (không ai tự duyệt): màn nói rõ vì sao.
		d["cua_minh"] = 1 if (nguoi == r.nguoi_gui and tt in (CHO_DUYET, CHO_CAP_2)) else 0
		d["bo_duyet"] = 1 if _bo_duyet_duoc(r, nguoi, kt_gd, _la_phu_trach(r, pv)) else 0
		if tt in (CHO_DUYET, CHO_CAP_2):
			from vagabond import nhac_duyet_ns
			d["han"] = nhac_duyet_ns.chu_han(r, cc._bay_gio())
	return d


def _tom_tat(r):
	if r.loai == "nghi":
		if r.tu_ngay and r.den_ngay and r.tu_ngay != r.den_ngay:
			return "%s · %s tới %s" % (r.ten_loai_nghi or "", cc.ngay(r.tu_ngay).strftime("%d/%m"), cc.ngay(r.den_ngay).strftime("%d/%m"))
		return r.ten_loai_nghi or ""
	if r.loai in ("di_muon", "ve_som"):
		return "%d phút" % int(r.so_phut or 0)
	if r.loai == "tang_ca":
		from vagabond import tang_ca
		return tang_ca.tom_tat(r)
	if r.loai == "bo_sung":
		return "Đề nghị giờ " + " · ".join(x for x in ("vào %s" % r.gio_vao if r.gio_vao else "", "ra %s" % r.gio_ra if r.gio_ra else "") if x)
	if r.loai in ("doi_ca", "lam_thay"):
		return ("Đổi với " if r.loai == "doi_ca" else "Người làm thay: ") + (r.nguoi_nhan_ten or "")
	return ""


@frappe.whitelist()
def ds_duyet(tt="cho", tu=None, den=None):
	"""Danh sách cho ô Duyệt: trong phạm vi của người xem. tt: cho / da_duyet / tu_choi."""
	cc._kiem_quan_ly("duyet")
	return lam_ds_duyet(tt, tu, den)


def lam_ds_duyet(tt="cho", tu=None, den=None, chi_ma=None):
	pv, kt_gd = _pham_vi_duyet()
	nguoi = frappe.session.user
	hn = cc._hom_nay()
	d0 = cc.ngay(tu) or (hn - datetime.timedelta(days=62))
	d1 = cc.ngay(den) or (hn + datetime.timedelta(days=62))
	loc = {"ngay": ["between", [d0, d1]], "trang_thai": ["!=", CHO_NHAN]}
	if chi_ma is not None:
		loc["name"] = ["in", list(chi_ma) or [""]]
	ds = frappe.get_all(DT, filters=loc, fields=F, order_by="creation desc", limit_page_length=0)
	if not tu and not den:
		# Đơn còn chờ thì phải thấy dù ngày của đơn nằm ngoài khoảng đọc: đơn bị nhắc mà mở màn không thấy là kẹt mãi.
		co = {r.name for r in ds}
		ds += [r for r in frappe.get_all(DT, filters=dict({k: v for k, v in loc.items() if k == "name"}, trang_thai=["in", [CHO_DUYET, CHO_CAP_2]]), fields=F, limit_page_length=0) if r.name not in co]
	ds = [r for r in ds if _la_phu_trach(r, pv)]
	# Đơn còn chờ đứng đầu, đơn gửi trước đứng trước; phần đã xử lý vẫn mới trước.
	cho = sorted((r for r in ds if r.trang_thai in (CHO_DUYET, CHO_CAP_2)), key=lambda r: str(r.creation))
	ds = cho + [r for r in ds if r.trang_thai not in (CHO_DUYET, CHO_CAP_2)]
	dong = [_dong(r, nguoi, pv, kt_gd) for r in ds]
	# Đơn phần mình: đang chờ thì theo người phải duyệt, đã xử lý thì thêm đơn chính mình đã bấm. Màn mặc định chỉ bày phần này.
	from vagabond import nhac_duyet_ns
	minh = nhac_duyet_ns.phan_cua(nguoi, cc._vai(), ds) | _da_bam(ds, nguoi)
	for x in dong:
		x["phan_minh"] = 1 if x["ma"] in minh else 0
	dem = {"cho": sum(1 for x in dong if x["tt"] in (CHO_DUYET, CHO_CAP_2)), "da_duyet": sum(1 for x in dong if x["tt"] == DA_DUYET),
		"tu_choi": sum(1 for x in dong if x["tt"] == TU_CHOI)}
	_them_thong_tin(dong)
	return {"dong": dong, "dem": dem, "hom_nay": str(hn), "ten_nhom": TEN_NHOM}


def _them_thong_tin(dong):
	"""Thông tin giúp quyết ngay trên thẻ: phép còn (Xin nghỉ), số lần trong tháng (đi muộn, về
	sớm), ca còn bao nhiêu người nếu duyệt (nghỉ, làm thay)."""
	from vagabond import doi_may, tu_duyet_cham
	cd = cc._cd()
	tu_duyet_cham.gan_bang_chung([x for x in dong if x["tt"] == CHO_DUYET], cd)
	for x in dong:
		if x["tt"] not in (CHO_DUYET, CHO_CAP_2) or x["loai"] == "xac_nhan":
			continue
		r = frappe.db.get_value(DT, x["ma"], F, as_dict=True)
		phu = []
		if r.loai == "thiet_bi":
			p, c = cc.chu_doi_may(r.nhan_vien, r.thiet_bi)
			phu.append(p)
			if c:
				x["canh_bao"] = c
			if r.thong_tin == doi_may.KHONG_PHAI:
				x["canh_bao"] = r.thong_tin
			elif doi_may.dang_cho(r, cc._bay_gio()):
				phu.append("đang chờ điện thoại cũ xác nhận")
			x["ly_do"] = ""     # câu có sẵn "Đăng ký thiết bị chấm công mới" chỉ lặp lại tên đơn
		if r.loai in ("di_muon", "ve_som"):
			n = _so_lan_thang(r.nhan_vien, r.loai, r.ngay)
			td = cd["yeu_cau"][r.loai]["toi_da"]
			phu.append("tháng này %d%s lần" % (n, ("/%d" % td) if td is not None else ""))
		if r.loai == "tang_ca":
			from vagabond import tang_ca
			p, c = tang_ca.thong_tin_duyet(r)
			phu.append(p)
			if c:
				x["canh_bao"] = c
		if r.loai == "nghi" and r.loai_nghi:
			ln = next((y for y in cd["loai_nghi"] if y["ma"] == r.loai_nghi), None)
			if ln:
				pl = phep_loai(r.nhan_vien, ln, r.ngay, bo=r.name)
				if chu_phep(pl):
					phu.append(chu_phep(pl))
				so = so_ngay_trong(r.tu_ngay, r.den_ngay, r.tu_ngay, r.den_ngay) if (r.tu_ngay and r.den_ngay) else 1
				vuot = canh_bao_phep(pl, so, r.tu_ngay or r.ngay, r.den_ngay or r.ngay)
				if vuot:
					x["canh_bao"] = vuot
		if r.loai in ("nghi", "lam_thay") and r.lich_ca:
			l = frappe.db.get_value(cc.DT_LICH, r.lich_ca, ["ca", "ngay", "diem", "bo_phan"], as_dict=True)
			c = next((y for y in cd["ca"] if l and y["ma"] == l.ca), None)
			# Bộ phận có số người riêng thì chỉ đếm người bộ phận đó; chưa có thì so cả cửa hàng như số chung của ca.
			rieng = cc.co_so_rieng(cd, l.bo_phan) if l else False
			can = cc.so_nguoi_ca(cd, l.bo_phan, c)[0] if c else 0
			if can and r.loai == "nghi":
				ds = cc.dong_lich(dict({"ca": l.ca, "ngay": l.ngay, "diem": l.diem, "trang_thai": cc.DA_GUI}, **({"bo_phan": l.bo_phan} if rieng else {})))
				co = len(ds) - len(cc.ma_nghi(ds))
				if co - 1 < can:
					x["canh_bao"] = " ".join(y for y in (x.get("canh_bao"), "Duyệt thì ca %s còn %d/%d người." % (c["ten"], co - 1, can)) if y)
		x["phu"] = " · ".join(phu)


def _doc_khoa(ma):
	if not ma or not frappe.db.sql("select name from `tab%s` where name=%%s for update" % DT, (ma,)):
		frappe.throw("Không thấy yêu cầu.")
	return frappe.get_doc(DT, ma)


@frappe.whitelist(methods=["POST"])
def xu_ly(ma=None, viec=None, ly_do=None):
	"""Duyệt, Từ chối (quản lý); Đồng ý, Không đồng ý (người nhận đổi ca, làm thay); Huỷ (người gửi).
	Khoá dòng rồi đọc trạng thái (hai người bấm cùng lúc chỉ ghi một lượt)."""
	if viec == "duyet":
		from vagabond import tang_ca
		tang_ca.khoa_truoc(ma)
	doc = _doc_khoa(ma)
	nguoi = frappe.session.user
	if viec in ("dong_y_nhan", "tu_choi_nhan"):
		hs = cc.toi()
		if not hs or hs.nhan_vien != doc.nguoi_nhan:
			frappe.throw("Yêu cầu này không gửi cho bạn.", frappe.PermissionError)
	elif viec == "huy":
		if doc.nguoi_gui != nguoi:
			frappe.throw("Chỉ người gửi huỷ được yêu cầu.", frappe.PermissionError)
	elif viec in ("duyet", "tu_choi"):
		pv, kt_gd = _pham_vi_duyet()
		bo_duyet = viec == "tu_choi" and _bo_duyet_duoc(doc, nguoi, kt_gd, _la_phu_trach(doc, pv))
		if not bo_duyet and not duyet_duoc(doc.trang_thai, nguoi, doc.nguoi_gui, _quyen_kt(doc, cc._vai(), kt_gd), _la_phu_trach(doc, pv)):
			if doc.trang_thai in (DA_DUYET, TU_CHOI, DA_HUY):
				return dict(_dong(doc), da_xu_ly=1)
			frappe.throw("Bạn không duyệt được bước này.", frappe.PermissionError)
		if viec == "tu_choi" and not str(ly_do or "").strip():
			frappe.throw("Ghi lý do từ chối.")
	else:
		frappe.throw("Việc không đúng.")
	moi, loi = (TU_CHOI, "") if viec == "tu_choi" and bo_duyet else buoc_sau(doc.trang_thai, doc.cap_can, viec)
	if loi:
		if viec in ("duyet", "tu_choi") and doc.trang_thai in (DA_DUYET, TU_CHOI, DA_HUY):
			return dict(_dong(doc), da_xu_ly=1)
		frappe.throw(loi)
	if viec == "duyet" and doc.loai == "tang_ca":
		moi = tang_ca.khi_duyet(doc, moi)
	if viec == "duyet":
		if doc.trang_thai == CHO_DUYET:
			doc.nguoi_duyet_1 = nguoi
		else:
			doc.nguoi_duyet_2 = nguoi
	if moi == DA_DUYET:
		_ap_dung(doc)
	if moi == TU_CHOI and viec == "tu_choi":
		doc.ly_do_tu_choi = str(ly_do).strip()[:300]
		_khi_tu_choi(doc)
	if viec == "tu_choi_nhan":
		doc.ly_do_tu_choi = "Người nhận không đồng ý"
	doc.trang_thai = moi
	if moi in (CHO_DUYET, CHO_CAP_2):
		# Đơn vừa sang tay người duyệt khác: coi như chưa nhắc ai để người mới được báo ngay.
		from vagabond import nhac_duyet_ns
		doc.nhac_luc, doc.nhac_so, doc.nhac_hong = None, 0, None
		nhac_duyet_ns.xep(doc.name)
	doc.ban_luu = int(doc.ban_luu or 0) + 1
	_nk(doc, {"duyet": "Duyệt", "tu_choi": "Từ chối", "huy": "Huỷ", "dong_y_nhan": "Người nhận đồng ý",
		"tu_choi_nhan": "Người nhận không đồng ý"}[viec], ly_do)
	doc.flags.vgb_yc = True
	doc.save(ignore_permissions=True)
	return _cho_man(doc)


def _cho_man(doc):
	return _dong(frappe._dict(doc.as_dict()))


def _ap_dung(doc):
	"""Lúc yêu cầu được duyệt cấp cuối: sửa lịch, thiết bị, ảnh đăng ký tương ứng."""
	L = cc.DT_LICH
	if doc.loai == "phat_sinh":
		frappe.db.set_value(L, doc.lich_ca, "trang_thai", cc.DA_GUI)
	elif doc.loai == "thiet_bi":
		frappe.db.set_value(cc.DT_TB, doc.thiet_bi, "trang_thai", "Đã duyệt")
	elif doc.loai == "khuon_mat":
		from vagabond import ho_so_nhan_su as hs_m
		ma = frappe.db.get_value(hs_m.DT, {"nhan_vien": doc.nhan_vien}, "name")
		frappe.db.set_value(hs_m.DT, ma, "anh_dang_ky_tt", "Đã duyệt", update_modified=False)
	elif doc.loai == "xac_nhan":
		frappe.db.set_value(cc.DT_LUOT, doc.luot_cham, "cho_xac_nhan", 0, update_modified=False)
		con = frappe.db.count(cc.DT_LUOT, {"lich_ca": doc.lich_ca, "cho_xac_nhan": 1})
		if not con:
			frappe.db.set_value(L, doc.lich_ca, "cho_xac_nhan", 0)
	elif doc.loai == "bo_sung":
		_ap_bo_sung(doc)
	elif doc.loai == "lam_thay":
		_kiem_trung_khi_doi([(doc.lich_ca, doc.nguoi_nhan)], [doc.lich_ca])
		_doi_nguoi(doc.lich_ca, doc.nguoi_nhan, doc.nguoi_nhan_ten)
	elif doc.loai == "doi_ca":
		a = frappe.db.get_value(L, doc.lich_ca, ["nhan_vien", "ho_ten"], as_dict=True)
		b = frappe.db.get_value(L, doc.lich_ca_doi, ["nhan_vien", "ho_ten"], as_dict=True)
		_kiem_trung_khi_doi([(doc.lich_ca, b.nhan_vien), (doc.lich_ca_doi, a.nhan_vien)], [doc.lich_ca, doc.lich_ca_doi])
		_doi_nguoi(doc.lich_ca, b.nhan_vien, b.ho_ten)
		_doi_nguoi(doc.lich_ca_doi, a.nhan_vien, a.ho_ten)


def trung_khi_doi(doi, lich, bo):
	"""THUẦN: sau khi đổi người, có ai bị hai ca chồng giờ không. doi: [(mã dòng, người mới)];
	lich: các dòng lịch quanh ngày đó của những người liên quan (dict có ma, nhan_vien, ngay,
	gio_vao, gio_ra, trang_thai); bo: các dòng đang được đổi (không so với chính nó theo người cũ).
	Trả (tên người, dòng trùng) hoặc None."""
	theo_ma = {r["ma"]: r for r in lich}
	con = [r for r in lich if r["ma"] not in bo]
	sau = [dict(theo_ma[m], nhan_vien=nv) for m, nv in doi if m in theo_ma]
	for r in sau:
		t = cc.trung_gio(r, con + [x for x in sau if x["ma"] != r["ma"]])
		if t:
			return r["nhan_vien"], t
	return None


def _kiem_trung_khi_doi(doi, bo):
	"""Đọc lịch hiện tại của người nhận SAU khoá dòng (Codex #637: duyệt làm thay, đổi ca không
	được tạo hai ca chồng giờ cho một người)."""
	nv = list({x[1] for x in doi} | {frappe.db.get_value(cc.DT_LICH, m, "nhan_vien") for m in bo})
	frappe.db.sql("select name from `tabEmployee` where name in %s for update", (tuple(nv),))
	ngay_ds = [cc.ngay(frappe.db.get_value(cc.DT_LICH, m, "ngay")) for m in bo]
	lich = [dict(r, ma=r.name) for r in cc.dong_lich({"nhan_vien": ["in", nv], "trang_thai": ["!=", cc.HUY],
		"ngay": ["between", [min(ngay_ds) - datetime.timedelta(days=1), max(ngay_ds) + datetime.timedelta(days=1)]]})]
	for m in bo:
		if m not in {x["ma"] for x in lich}:
			lich.append(dict(frappe.db.get_value(cc.DT_LICH, m, cc.F_LICH, as_dict=True), ma=m))
	t = trung_khi_doi(doi, lich, bo)
	if t:
		ten = frappe.db.get_value("Employee", t[0], "employee_name") or t[0]
		frappe.throw("%s đã có %s %s - %s cùng giờ nên không đổi được. Từ chối yêu cầu hoặc sửa lịch trước." % (
			ten, t[1].get("ten_ca") or "ca", t[1]["gio_vao"], t[1]["gio_ra"]))


def _doi_nguoi(lich_ma, nv, ten):
	r = frappe.db.sql("select name, vao_luc, ra_luc from `tab%s` where name=%%s for update" % cc.DT_LICH, (lich_ma,), as_dict=True)
	if not r or r[0].vao_luc or r[0].ra_luc:
		frappe.throw("Ca đã có giờ chấm nên không đổi người được.")
	frappe.db.set_value(cc.DT_LICH, lich_ma, {"nhan_vien": nv, "ho_ten": ten, "nhuong_luc": None, "nhuong_bao": 0})


def _ap_bo_sung(doc):
	gt = {"ly_do_sua": ("Bổ sung công: " + (doc.ly_do or ""))[:300], "nguoi_sua": frappe.session.user}
	if doc.lich_ca:
		# v823: khoá dòng lịch rồi mới đọc, để nhật ký sửa giờ ghi đúng giờ cũ khi có người sửa cùng lúc.
		frappe.db.sql("select name from `tab%s` where name=%%s for update" % cc.DT_LICH, (doc.lich_ca,))
		l = frappe.get_doc(cc.DT_LICH, doc.lich_ca)
		bd, kt = cc.khung_ca(l.ngay, l.gio_vao, l.gio_ra)
		# Cùng một luật dựng giờ với Sửa giờ của quản lý (cc.gio_sua).
		if doc.gio_vao:
			gt["sua_vao"] = cc.gio_sua(bd, doc.gio_vao)
		if doc.gio_ra:
			gt["sua_ra"] = cc.gio_sua(bd, doc.gio_ra, True)
		cc.ghi_nhat_ky_sua(l, gt, "bo_sung")
		cc._ghi_dong(l.name, gt)
	else:
		# Ngày không có ca: thành ca phát sinh đã duyệt với giờ đề nghị.
		from vagabond import ho_so_nhan_su as hs_m
		hs = frappe.db.get_value(hs_m.DT, {"nhan_vien": doc.nhan_vien}, ["loai_nv"], as_dict=True) or {}
		d = cc.ngay(doc.ngay)
		gio_vao, gio_ra = doc.gio_vao or doc.gio_ra, doc.gio_ra or doc.gio_vao
		l = frappe.get_doc({"doctype": cc.DT_LICH, "ngay": d, "nhan_vien": doc.nhan_vien, "ho_ten": doc.ho_ten, "bo_phan": doc.bo_phan,
			"diem": doc.diem or "", "ten_ca": "Ca phát sinh", "gio_vao": gio_vao, "gio_ra": gio_ra, "he_so": 1, "can_ra": 1,
			"loai_nv": hs.get("loai_nv") or "", "phat_sinh": 1, "trang_thai": cc.DA_GUI, "ban_luu": 0})
		bd, kt = cc.khung_ca(d, gio_vao, gio_ra)
		l.update({"sua_vao": bd if doc.gio_vao else None, "sua_ra": kt if doc.gio_ra else None, **gt})
		g2 = {"sua_vao": l.sua_vao, "sua_ra": l.sua_ra, "ly_do_sua": gt["ly_do_sua"]}
		cc.ghi_nhat_ky_sua(frappe._dict(), g2, "bo_sung")
		l.nhat_ky_sua = g2["nhat_ky_sua"]
		l.flags.vgb_cc = True
		l.insert(ignore_permissions=True)
		doc.lich_ca = l.name


def _khi_tu_choi(doc):
	"""Từ chối ca phát sinh thì huỷ dòng; từ chối thiết bị thì đánh dấu Từ chối; từ chối xác nhận
	lượt chấm thì bỏ giờ của lượt đó khỏi ca; từ chối ảnh khuôn mặt thì để nhân viên chụp lại."""
	if doc.loai == "phat_sinh":
		frappe.db.set_value(cc.DT_LICH, doc.lich_ca, "trang_thai", cc.HUY)
	elif doc.loai == "thiet_bi":
		frappe.db.set_value(cc.DT_TB, doc.thiet_bi, "trang_thai", "Từ chối")
	elif doc.loai == "khuon_mat":
		from vagabond import ho_so_nhan_su as hs_m
		ma = frappe.db.get_value(hs_m.DT, {"nhan_vien": doc.nhan_vien}, "name")
		frappe.db.set_value(hs_m.DT, ma, "anh_dang_ky_tt", "Từ chối", update_modified=False)
	elif doc.loai == "xac_nhan":
		lt = frappe.db.get_value(cc.DT_LUOT, doc.luot_cham, ["loai"], as_dict=True)
		frappe.db.set_value(cc.DT_LUOT, doc.luot_cham, "cho_xac_nhan", 0, update_modified=False)
		con = frappe.db.count(cc.DT_LUOT, {"lich_ca": doc.lich_ca, "cho_xac_nhan": 1})
		gt = {"vao_luc": None}
		if not lt or lt.loai != "Vào ca":
			# Ca có thể có nhiều lượt Nghỉ, Ra ca, Vào lại: tính lại từ các lượt, bỏ mọi lượt đã bị từ chối.
			bo = set(frappe.get_all(DT, filters={"lich_ca": doc.lich_ca, "loai": "xac_nhan", "trang_thai": TU_CHOI}, pluck="luot_cham", limit_page_length=0)) | {doc.luot_cham}
			ds = frappe.get_all(cc.DT_LUOT, filters={"lich_ca": doc.lich_ca}, fields=["name", "loai", "luc"], order_by="luc asc, creation asc", limit_page_length=0)
			gt = cc.dung_lai(frappe.db.get_value(cc.DT_LICH, doc.lich_ca, ["ra_luc"], as_dict=True) or {}, [(x.loai, x.luc, x.name in bo) for x in ds])
		cc._ghi_dong(doc.lich_ca, dict(gt, cho_xac_nhan=1 if con else 0))


def dem_cho_duyet():
	pv, kt_gd = _pham_vi_duyet()
	nguoi = frappe.session.user
	return len(_cho_phan_minh(nguoi, cc._vai(), pv, kt_gd))


def _da_bam(ds, nguoi):
	"""THUẦN: các đơn ĐÃ XONG do chính người này bấm. Đơn đã duyệt cấp 1 mà còn chờ cấp 2 thì không còn là phần của người cấp 1."""
	return {r.name for r in ds if r.trang_thai not in DANG_CHO and nguoi in (r.nguoi_duyet_1, r.nguoi_duyet_2)}


def _cho_phan_minh(nguoi, vai, pv, kt_gd):
	"""Các đơn đang chờ CHÍNH người này: đúng phần phải duyệt và bấm Duyệt được."""
	from vagabond import nhac_duyet_ns
	ds = nhac_duyet_ns._dang_cho()
	minh = nhac_duyet_ns.phan_cua(nguoi, vai, ds)
	return [r for r in ds if r.name in minh and duyet_duoc(r.trang_thai, nguoi, r.nguoi_gui, _quyen_kt(r, vai, kt_gd), _la_phu_trach(r, pv))]


def viec(nguoi, vai):
	"""Việc cần làm: yêu cầu chờ mình duyệt (gom một dòng mỗi loại), yêu cầu chờ mình đồng ý."""
	from vagabond import viec_tu_dong as vtd
	ra = []
	if cc.la_quan_ly(vai, nguoi, "duyet"):
		pv = cc.quan_ly_cua(vai, nguoi, "duyet")
		kt_gd = cc.la_ke_toan_gd(vai) or cc.pns_chuc(vai, "duyet")
		from vagabond import nhac_duyet_ns
		dem, bg = {}, cc._bay_gio()
		for r in _cho_phan_minh(nguoi, vai, pv, kt_gd):
			x = dem.setdefault(r.loai, [0, r.ngay, 0])
			x[0] += 1
			x[1] = min(x[1], r.ngay)
			x[2] += nhac_duyet_ns.chu_han(r, bg)["tre"]
		for loai, (so, ng, tre) in dem.items():
			d = vtd.dong_viec("yeu_cau_ns", loai, "Đơn nhân sự chờ duyệt", "%d đơn%s" % (so, ", %d đơn quá 24 giờ" % tre if tre else ""), ng, bool(tre))
			d.update({"mo": "duyet", "tieu_de": cc.TEN_YC.get(loai, "Đơn nhân sự khác"), "nhom_don": NHOM.get(loai, "")})
			ra.append(d)
	hs = cc.toi()
	if hs:
		for r in frappe.get_all(DT, filters={"nguoi_nhan": hs.nhan_vien, "trang_thai": CHO_NHAN}, fields=F, limit_page_length=0):
			d = vtd.dong_viec("yeu_cau_ns", r.name, "%s chờ bạn đồng ý" % cc.TEN_YC.get(r.loai), "%s · %s" % (r.ho_ten, cc.ten_ngay(r.ngay)),
				r.ngay, False)
			d.update({"mo": "lich", "tieu_de": cc.TEN_YC.get(r.loai, "Đơn nhân sự khác")})
			ra.append(d)
	# v794: phiếu biến động nhân sự chờ Kế toán, giám đốc duyệt (cùng nhóm Yêu cầu nhân sự).
	from vagabond import bien_dong_ns, lich_su_ns, phieu_phat_ns
	return ra + bien_dong_ns.viec(nguoi, vai) + phieu_phat_ns.viec(vai) + lich_su_ns.viec(vai)
