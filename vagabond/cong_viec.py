"""Công việc của ca: giao việc tự động, đánh dấu xong có ảnh hoặc video, chấm điểm, chặn Ra ca (v752).

Anh Việt 08/12/2026: thêm phần Công việc như iPOS HRM (Danh sách công việc, Giao việc tự động
theo nhân viên, bộ phận, ca làm việc, chức vụ; khung giờ phải xong; vi phạm; Mẫu công việc) và
"bắt buộc nhân viên phải hoàn thành mới được checkout". Duyệt 5 ảnh cùng tối, chốt:
- 1A: việc không làm được thì nhân viên bấm Không làm được, ghi lý do, vẫn Ra ca; quản lý xét sau.
- 2A: xong muộn, không xong ghi vi phạm (số lần, số tiền theo cấu hình) để trừ vào thưởng hay KPI;
  KHÔNG trừ lương (Bộ luật Lao động 2019, Điều 127 cấm phạt tiền, cắt lương thay kỷ luật).
- Góp ý chuyển thêm: hiện tên người bấm Đã xong; chấm thang 10 điểm; tổng hợp điểm tháng, dưới mức
  thì đưa vào đánh giá; cho đính kèm video bên cạnh ảnh.

Mô hình:
- Cấu hình (công tắc chung, các cấu hình giao việc tự động, mẫu công việc) là MỘT khối JSON trên
  Cài đặt nhân sự (ô cong_viec), có số phiên bản và khoá tên như Cài đặt chấm công.
- Mỗi việc thật của một ngày là một dòng "Vagabond Viec Ca", dựng khi cần (mở màn Chấm công, bấm
  Ra ca, mở danh sách, nhịp nền) từ các dòng lịch Đã gửi. Khoá riêng (ô khoa, duy nhất) giữ cho hai
  lượt dựng cùng lúc chỉ ra một dòng. Dòng chép lại tên việc, hạn, tiền vi phạm lúc dựng: sửa cấu
  hình sau đó không đổi việc đã giao.
- Việc "chung" (một người trong nhóm làm là xong) nhóm theo ngày, điểm làm và ca; việc "riêng" gắn
  với một dòng lịch.

Phần THUẦN ở trên (không chạm Frappe), phần chạm hệ ở dưới.
"""

import datetime
import hashlib
import json
import re

import frappe

from vagabond.bo_loc_luu import khop_loc, qua, tri

DT = "Vagabond Viec Ca"
MA_HE_THONG = "he_thong"     # v1163: dòng kết quả máy tự ghi (viec_he_thong.py), không ai bấm Đã xong được
CHUA = "Chưa làm"
XONG = "Xong"
XONG_MUON = "Xong muộn"
KHONG = "Không làm được"
TRANG_THAI = (CHUA, XONG, XONG_MUON, KHONG)
CHAP_NHAN = "Chấp nhận"
KHONG_CHAP_NHAN = "Không chấp nhận"

DOI_TUONG = (("ca", "Ca làm việc"), ("bo_phan", "Bộ phận"), ("chuc_vu", "Cấp quản lý"), ("nhan_vien", "Nhân viên"))
LAP = (("ngay", "Mỗi ngày có ca"), ("thu", "Chọn thứ"), ("mot_lan", "Một lần"))
BANG_CHUNG = ("", "anh", "video")
NHAC = (0, 15, 30)
DIEM_CHAM = ((10, "Tốt"), (8, "Đạt"), (5, "Chưa kỹ"), (0, "Không đạt"))
DIEM_DUNG_HAN = 10
DIEM_MUON = 5
DIEM_KHONG = 0

MAC_DINH = {"chan_dem": 1, "muc_dat": 8, "giu_video_ngay": 30, "bao_khong": 1}
GIOI_HAN = {"muc_dat": (0, 10), "giu_video_ngay": (1, 365)}
CONG_TAC = ("chan_dem", "bao_khong")
NAC_TAT, NAC_NHAC, NAC_KHOA = 0, 1, 2    # v1351: ba nấc của MỌI việc, việc tự thêm lẫn việc trên hệ thống
TOI_DA_QUY_TAC = 60
TOI_DA_VIEC = 30
TOI_DA_MAU = 30
TOI_DA_GIA_TRI = 80
TOI_DA_TIEN = 10000000
VIDEO_TOI_DA = 8 * 1024 * 1024
ANH_TOI_DA = 600 * 1024
RE_GIO = re.compile(r"^([01]?\d|2[0-3]):([0-5]\d)$")
RE_NGAY = re.compile(r"^\d{4}-\d{2}-\d{2}$")
RE_MA = re.compile(r"^[a-z0-9-]{3,40}$")


# ------------------------------------------------------------- thuần: cấu hình

def _chu(v, toi_da):
	return " ".join(str(v or "").split())[:toi_da]


def _so(v, mac_dinh, gh):
	if v is None or v == "":
		return mac_dinh
	try:
		n = int(str(v).strip())
	except (TypeError, ValueError):
		return mac_dinh
	return n if gh[0] <= n <= gh[1] else mac_dinh


def bo_cong_tac_chung(tho):
	"""THUẦN: bỏ công tắc chung "Xong việc mới được Ra ca" (anh Việt 01/01/2027: nút khoá nằm ở từng việc). Khối lưu từ trước mà
	công tắc chung đang tắt thì việc nào cũng thành Chỉ nhắc, đúng như đang chạy: lên bản mới không tự khoá ai."""
	tho = dict(tho) if isinstance(tho, dict) else {}
	cd = tho.get("cai_dat")
	if not isinstance(cd, dict) or "chan_ra" not in cd:
		return tho
	tho["cai_dat"] = {k: v for k, v in cd.items() if k != "chan_ra"}
	if cd["chan_ra"] is not None and not cd["chan_ra"]:
		tho["quy_tac"] = [dict(q, chan_ra=0) if isinstance(q, dict) else q for q in tho.get("quy_tac") or []]
	return tho


def che_do(q):
	"""THUẦN: nấc của một việc tự thêm."""
	if not q.get("hoat_dong", 1):
		return NAC_TAT
	return NAC_KHOA if q.get("chan_ra", 1) else NAC_NHAC


def doi_che_do(ds, gui, hom_nay, bay_gio):
	"""THUẦN: đổi nấc từng việc tự thêm, không kiểm lại phần khác của việc: danh mục đã đổi thì vẫn tắt được. Đang Tắt mà bật
	thì giao từ lúc này, không tính Quá hạn cho ca đã qua. Trả (lỗi, danh sách)."""
	if not isinstance(gui, dict):
		return "Cài đặt việc không đúng.", None
	la = set(gui) - {q.get("ma") for q in ds}
	if la:
		return "Việc này vừa bị xoá. Mở lại màn rồi chọn lại.", None
	ra = []
	for q in ds:
		if q.get("ma") in gui:
			cd = gui[q["ma"]]
			if isinstance(cd, bool) or cd not in (NAC_TAT, NAC_NHAC, NAC_KHOA):
				return "Việc %s không có chế độ này." % q.get("ten"), None
			if cd and che_do(q) == NAC_TAT:
				q = dict(q, tu_ngay=hom_nay, tu_luc=bay_gio)
			q = dict(q, hoat_dong=1 if cd else 0, chan_ra=(1 if cd == NAC_KHOA else 0) if cd else q.get("chan_ra", 1))
		ra.append(q)
	return "", ra


def lay_cai_dat(tho):
	"""THUẦN: khối Công việc đã lưu gộp mặc định. Giá trị 0 là 0 (đọc bằng is None)."""
	tho = bo_cong_tac_chung(tho)
	cd_tho = tho.get("cai_dat") if isinstance(tho.get("cai_dat"), dict) else {}
	cd = dict(MAC_DINH)
	for k, gh in GIOI_HAN.items():
		if cd_tho.get(k) is not None:
			cd[k] = _so(cd_tho.get(k), MAC_DINH[k], gh)
	for k in CONG_TAC:
		if cd_tho.get(k) is not None:
			cd[k] = 1 if cd_tho.get(k) else 0
	qt = [q for q in (tho.get("quy_tac") or []) if isinstance(q, dict) and q.get("ma")]
	mau = [m for m in (tho.get("mau") or []) if isinstance(m, dict) and m.get("ma")]
	from vagabond import viec_he_thong
	return {"cai_dat": cd, "quy_tac": qt, "mau": mau, "he_thong": viec_he_thong.lay(tho.get("he_thong"))}


def ma_moi(tien_to, ten, them=""):
	"""THUẦN: mã ổn định cho dòng mới (băm tên và mốc), đủ ngắn để làm khoá."""
	return "%s-%s" % (tien_to, hashlib.sha1(("%s|%s" % (ten, them)).encode()).hexdigest()[:10])


def chuan_viec(ds, cu_ma=None):
	"""THUẦN: danh sách việc của một cấu hình hay mẫu. Trả (lỗi, ds). Việc đã có giữ mã cũ."""
	if not isinstance(ds, list) or not ds:
		return "Thêm ít nhất một việc.", None
	if len(ds) > TOI_DA_VIEC:
		return "Một cấu hình tối đa %d việc." % TOI_DA_VIEC, None
	ra, da = [], set()
	for i, v in enumerate(ds):
		v = v if isinstance(v, dict) else {"ten": v}
		ten = _chu(v.get("ten"), 100)
		if not ten:
			return "Việc thứ %d chưa có tên." % (i + 1), None
		bc = v.get("bang_chung") or ""
		if bc not in BANG_CHUNG:
			return "Bằng chứng của việc %s không hợp lệ." % ten, None
		ma = str(v.get("ma") or "")
		if not RE_MA.match(ma) or ma in da:
			ma = ma_moi("v", ten, "%s|%d" % (cu_ma or "", i))
			while ma in da:
				ma = ma_moi("v", ma, i)
		da.add(ma)
		ra.append({"ma": ma, "ten": ten, "bang_chung": bc})
	return "", ra


def chuan_quy_tac(q, danh_muc, hom_nay):
	"""THUẦN: một cấu hình giao việc tự động. danh_muc: {"ca": set, "diem": set, "bo_phan": set,
	"chuc_vu": set, "nhan_vien": set} các mã đang dùng (kiểm lại mã danh mục ở đường ghi).
	hom_nay: YYYY-MM-DD, ngày bắt đầu áp cho cấu hình mới. Trả (lỗi, cấu hình)."""
	if not isinstance(q, dict):
		return "Cấu hình không đúng.", None
	ten = _chu(q.get("ten"), 80)
	if not ten:
		return "Cấu hình cần có tên.", None
	ma = str(q.get("ma") or "")
	if not RE_MA.match(ma):
		ma = ""
	loi, viec = chuan_viec(q.get("viec"), ma)
	if loi:
		return "%s (%s)" % (loi, ten), None
	dt = q.get("doi_tuong")
	if dt not in dict(DOI_TUONG):
		return "Chọn giao cho Ca làm việc, Bộ phận, Cấp quản lý hay Nhân viên (%s)." % ten, None
	gt = [str(x) for x in (q.get("gia_tri") or []) if x not in (None, "")]
	gt = sorted(set(gt))
	if not gt:
		return "Chọn ít nhất một %s để giao (%s)." % (dict(DOI_TUONG)[dt].lower(), ten), None
	if len(gt) > TOI_DA_GIA_TRI:
		return "Chọn tối đa %d mục để giao (%s)." % (TOI_DA_GIA_TRI, ten), None
	la = [x for x in gt if x not in (danh_muc.get(dt) or set())]
	if la:
		return "%s %s không còn trong danh mục (%s). Chọn lại." % (dict(DOI_TUONG)[dt], ", ".join(la[:3]), ten), None
	diem = sorted(set(str(x) for x in (q.get("diem") or []) if x))
	la = [x for x in diem if x not in (danh_muc.get("diem") or set())]
	if la:
		return "Điểm làm %s không còn trong Cài đặt chấm công (%s)." % (", ".join(la[:3]), ten), None
	cach = "rieng" if dt == "nhan_vien" else ("rieng" if q.get("cach") == "rieng" else "chung")
	lap = q.get("lap") if q.get("lap") in dict(LAP) else "ngay"
	thu = sorted(set(int(x) for x in (q.get("thu") or []) if str(x).isdigit() and 0 <= int(x) <= 6))
	if lap == "thu" and not thu:
		return "Chọn ít nhất một thứ trong tuần (%s)." % ten, None
	ngay = str(q.get("ngay") or "")
	if lap == "mot_lan":
		if not RE_NGAY.match(ngay):
			return "Chọn ngày giao việc một lần (%s)." % ten, None
		if ngay < hom_nay and not q.get("ma"):
			return "Ngày giao việc một lần đã qua (%s)." % ten, None
	else:
		ngay = ""
	tu, den = str(q.get("tu") or "").strip(), str(q.get("den") or "").strip()
	if bool(tu) != bool(den):
		return "Khung giờ phải xong cần đủ giờ bắt đầu và giờ kết thúc, hoặc bỏ trống cả hai (%s)." % ten, None
	if tu and not (RE_GIO.match(tu) and RE_GIO.match(den)):
		return "Giờ trong khung giờ phải xong viết dạng 21:45 (%s)." % ten, None
	if tu:
		tu, den = "%05s" % tu, "%05s" % den
		tu, den = tu.replace(" ", "0"), den.replace(" ", "0")
	tien = {}
	for k in ("tien_muon", "tien_khong"):
		v = q.get(k)
		if v in (None, ""):
			tien[k] = 0
			continue
		try:
			n = int(str(v).replace(".", "").replace(",", "").strip())
		except ValueError:
			return "Số tiền vi phạm phải là số (%s)." % ten, None
		if not 0 <= n <= TOI_DA_TIEN:
			return "Số tiền vi phạm từ 0 tới %s đ (%s)." % ("{:,}".format(TOI_DA_TIEN).replace(",", "."), ten), None
		tien[k] = n
	nhac = int(q.get("nhac_phut") or 0) if str(q.get("nhac_phut") or 0).isdigit() else 0
	if nhac not in NHAC:
		nhac = 0
	return "", {
		"ma": ma or ma_moi("q", ten, hom_nay + "|" + json.dumps(viec, ensure_ascii=False)), "ten": ten, "viec": viec,
		"doi_tuong": dt, "gia_tri": gt, "cach": cach, "diem": diem, "lap": lap, "thu": thu, "ngay": ngay,
		"tu": tu, "den": den,
		"chan_ra": 1 if q.get("chan_ra", 1) else 0, "cho_muon": 1 if q.get("cho_muon", 1) else 0,
		"phat_muon": 1 if q.get("phat_muon") else 0, "tien_muon": tien["tien_muon"],
		"phat_khong": 1 if q.get("phat_khong") else 0, "tien_khong": tien["tien_khong"],
		"chi_khi_vao": 1 if q.get("chi_khi_vao") else 0, "nhac_phut": nhac,
		"hoat_dong": 1 if q.get("hoat_dong", 1) else 0,
	}


def _moc_ap(g, cu_q, hom_nay, bay_gio):
	"""THUẦN: mốc bắt đầu áp của một cấu hình. Cấu hình mới hay vừa sửa áp từ lúc lưu (không dựng
	việc cho ca đã qua rồi tính Quá hạn); cấu hình không đổi giữ mốc cũ. Mốc người gửi lên không tin."""
	bo = ("tu_ngay", "tu_luc", "chan_ra")  # đổi khoá sang nhắc không phải giao việc lại
	if cu_q and {k: v for k, v in cu_q.items() if k not in bo} == {k: v for k, v in g.items() if k not in bo}:
		return cu_q.get("tu_ngay") or hom_nay, cu_q.get("tu_luc") or ""
	return hom_nay, bay_gio or (hom_nay + " 00:00:00")


def kiem_khoi(du, cu, danh_muc, hom_nay, bay_gio=None):
	"""THUẦN: khối gửi lên (cai_dat, quy_tac, mau; phần nào không gửi thì giữ phần cũ). Trả (lỗi, khối).
	bay_gio: "YYYY-MM-DD HH:MM:SS" lúc lưu, làm mốc áp cho cấu hình mới hay vừa sửa."""
	if not isinstance(du, dict):
		return "Dữ liệu cài đặt công việc không đúng.", None
	cu = bo_cong_tac_chung(cu)
	ra = {"cai_dat": dict(cu.get("cai_dat") or {}), "quy_tac": list(cu.get("quy_tac") or []), "mau": list(cu.get("mau") or [])}
	if isinstance(du.get("cai_dat"), dict):
		for k, gh in GIOI_HAN.items():
			if k in du["cai_dat"]:
				v = du["cai_dat"][k]
				if v in (None, ""):
					ra["cai_dat"][k] = None
					continue
				try:
					n = int(str(v).strip())
				except ValueError:
					return "Ô %s phải là số nguyên." % k, None
				if not gh[0] <= n <= gh[1]:
					return "Ô %s phải từ %d tới %d." % (k, gh[0], gh[1]), None
				ra["cai_dat"][k] = n
		for k in CONG_TAC:
			if k in du["cai_dat"]:
				ra["cai_dat"][k] = 1 if du["cai_dat"][k] else 0
	if cu.get("he_thong"):
		ra["he_thong"] = cu["he_thong"]
	if cu.get("dieu_hanh_sales"):  # v1229: công tắc của trưởng phòng Sales ảo, đổi ở Hôm nay của giám đốc
		ra["dieu_hanh_sales"] = cu["dieu_hanh_sales"]
	if "he_thong" in du:
		from vagabond import viec_he_thong
		loi, ra["he_thong"] = viec_he_thong.doi(cu.get("he_thong"), du["he_thong"], bay_gio or hom_nay + " 00:00:00")
		if loi:
			return loi, None
	if "quy_tac" in du:
		if not isinstance(du["quy_tac"], list) or len(du["quy_tac"]) > TOI_DA_QUY_TAC:
			return "Tối đa %d cấu hình giao việc." % TOI_DA_QUY_TAC, None
		ds, ma = [], set()
		for q in du["quy_tac"]:
			loi, g = chuan_quy_tac(q, danh_muc, hom_nay)
			if loi:
				return loi, None
			if g["ma"] in ma:
				return "Trùng mã cấu hình %s." % g["ma"], None
			ma.add(g["ma"])
			cu_q = next((x for x in cu.get("quy_tac") or [] if isinstance(x, dict) and x.get("ma") == g["ma"]), None)
			g["tu_ngay"], g["tu_luc"] = _moc_ap(g, cu_q, hom_nay, bay_gio)
			ds.append(g)
		ra["quy_tac"] = ds
	if "che_do" in du:
		loi, ra["quy_tac"] = doi_che_do(ra["quy_tac"], du["che_do"], hom_nay, bay_gio or hom_nay + " 00:00:00")
		if loi:
			return loi, None
	if "mau" in du:
		if not isinstance(du["mau"], list) or len(du["mau"]) > TOI_DA_MAU:
			return "Tối đa %d mẫu công việc." % TOI_DA_MAU, None
		ds, ma, ten_da = [], set(), set()
		for m in du["mau"]:
			m = m if isinstance(m, dict) else {}
			ten = _chu(m.get("ten"), 60)
			if not ten:
				return "Mẫu công việc cần có tên.", None
			if ten.lower() in ten_da:
				return "Trùng tên mẫu %s." % ten, None
			ten_da.add(ten.lower())
			loi, viec = chuan_viec(m.get("viec"), m.get("ma"))
			if loi:
				return "%s (mẫu %s)" % (loi, ten), None
			mm = str(m.get("ma") or "")
			if not RE_MA.match(mm) or mm in ma:
				mm = ma_moi("m", ten, len(ds))
			ma.add(mm)
			ds.append({"ma": mm, "ten": ten, "viec": viec})
		ra["mau"] = ds
	return "", ra


def viec_bi_bo(cu, moi):
	"""THUẦN: các cặp (mã cấu hình, mã việc) có trong khối cũ mà khối mới không còn giao (cấu hình
	bị xoá, tắt, hay việc bị bỏ). Việc Chưa làm từ hôm nay của các cặp này thôi giao."""
	def cap(k):
		return {(q["ma"], v["ma"]) for q in (k or {}).get("quy_tac") or [] if q.get("hoat_dong", 1)
			for v in q.get("viec") or []}
	return cap(cu) - cap(moi)


# ------------------------------------------------------------- thuần: giao việc

def _ngay(v):
	if isinstance(v, datetime.datetime):
		return v.date()
	if isinstance(v, datetime.date):
		return v
	try:
		return datetime.datetime.strptime(str(v)[:10], "%Y-%m-%d").date()
	except (TypeError, ValueError):
		return None


def _luc(v):
	if isinstance(v, datetime.datetime):
		return v.replace(microsecond=0)
	if v in (None, ""):
		return None
	try:
		return datetime.datetime.strptime(str(v)[:19], "%Y-%m-%d %H:%M:%S")
	except ValueError:
		try:
			return datetime.datetime.strptime(str(v)[:16], "%Y-%m-%d %H:%M")
		except ValueError:
			return None


def _gio(ngay_ca, hhmm):
	m = RE_GIO.match(str(hhmm or ""))
	if not m or not ngay_ca:
		return None
	return datetime.datetime.combine(ngay_ca, datetime.time(int(m.group(1)), int(m.group(2))))


def khung_ca(ngay_ca, gio_vao, gio_ra):
	"""THUẦN: giờ bắt đầu, kết thúc của ca (ca qua đêm kết thúc ngày hôm sau)."""
	d = _ngay(ngay_ca)
	bd, kt = _gio(d, gio_vao), _gio(d, gio_ra)
	if bd and kt and kt <= bd:
		kt += datetime.timedelta(days=1)
	return bd, kt


def han_viec(q, r):
	"""THUẦN: (từ, đến) phải xong của việc cấu hình q giao cho dòng lịch r. Khung giờ để trống là
	trong giờ ca. Khung giờ của ca qua đêm rơi sau nửa đêm thì tính sang ngày hôm sau."""
	bd, kt = khung_ca(r.get("ngay"), r.get("gio_vao"), r.get("gio_ra"))
	if not q.get("tu"):
		return bd, kt
	d = _ngay(r.get("ngay"))
	t1, t2 = _gio(d, q["tu"]), _gio(d, q["den"])
	if not t1 or not t2:
		return bd, kt
	if t2 <= t1:
		t2 += datetime.timedelta(days=1)
	if bd and kt and kt.date() > d and t2 < bd:
		t1 += datetime.timedelta(days=1)
		t2 += datetime.timedelta(days=1)
	return t1, t2


def nhom_cua(q, r, chuc_vu):
	"""THUẦN: khoá nhóm của việc. Việc riêng: dòng lịch. Việc chung: ngày, điểm, ca (và bộ phận hay
	chức vụ khi giao theo hai thứ đó), một người trong nhóm làm là xong."""
	if q.get("cach") == "rieng" or q.get("doi_tuong") == "nhan_vien":
		return "lc:" + str(r.get("name"))
	ca = str(r.get("ca") or "")
	if q["doi_tuong"] == "bo_phan":
		return "bp:%s:%s" % (r.get("bo_phan") or "", ca)
	if q["doi_tuong"] == "chuc_vu":
		return "cv:%s:%s" % (chuc_vu or "", ca)
	return "ca:" + ca


def nhom_cua_dong(r, chuc_vu):
	"""THUẦN: mọi khoá nhóm mà một dòng lịch có thể thuộc (để đọc việc của dòng đó, kể cả việc đã
	dựng trước khi cấu hình đổi)."""
	ca = str(r.get("ca") or "")
	return ["lc:" + str(r.get("name")), "ca:" + ca, "bp:%s:%s" % (r.get("bo_phan") or "", ca), "cv:%s:%s" % (chuc_vu or "", ca)]


def khoa_viec(q_ma, v_ma, ngay_ca, diem, nhom):
	return hashlib.sha1(("%s|%s|%s|%s|%s" % (q_ma, v_ma, ngay_ca, diem or "", nhom)).encode()).hexdigest()[:32]


def ap_cho(q, r, chuc_vu):
	"""THUẦN: cấu hình q có giao việc cho dòng lịch r không."""
	if not q.get("hoat_dong", 1):
		return False
	if r.get("phat_sinh") or not r.get("ca"):
		return False
	d = _ngay(r.get("ngay"))
	if not d:
		return False
	if q.get("tu_ngay") and str(d) < q["tu_ngay"]:
		return False
	if q.get("diem") and (r.get("diem") or "") not in q["diem"]:
		return False
	if q.get("chi_khi_vao") and not r.get("vao_luc"):
		return False
	gt = q.get("gia_tri") or []
	dt = q.get("doi_tuong")
	if dt == "ca" and str(r.get("ca") or "") not in gt:
		return False
	if dt == "bo_phan" and str(r.get("bo_phan") or "") not in gt:
		return False
	if dt == "chuc_vu" and str(chuc_vu or "") not in gt:
		return False
	if dt == "nhan_vien" and str(r.get("nhan_vien") or "") not in gt:
		return False
	lap = q.get("lap") or "ngay"
	if lap == "thu" and d.weekday() not in (q.get("thu") or []):
		return False
	if lap == "mot_lan" and str(d) != q.get("ngay"):
		return False
	return True


def viec_can_tao(dong, quy_tac, chuc_vu_cua):
	"""THUẦN: các việc phải có cho các dòng lịch (Đã gửi). chuc_vu_cua: {nhân viên: mã chức vụ}.
	Trả danh sách dict theo khoá (mỗi khoá một lần, dòng lịch đầu tiên của nhóm làm nguồn)."""
	ra = {}
	for r in dong:
		cv = (chuc_vu_cua or {}).get(r.get("nhan_vien")) or ""
		for q in quy_tac or []:
			if not ap_cho(q, r, cv):
				continue
			nhom = nhom_cua(q, r, cv)
			t1, t2 = han_viec(q, r)
			if q.get("tu_luc") and t2 and str(t2) < q["tu_luc"]:
				continue
			for v in q.get("viec") or []:
				k = khoa_viec(q["ma"], v["ma"], str(_ngay(r.get("ngay"))), r.get("diem"), nhom)
				if k in ra:
					continue
				ra[k] = {"khoa": k, "ngay": str(_ngay(r.get("ngay"))), "diem": r.get("diem") or "", "nhom": nhom,
					"cach": "rieng" if nhom.startswith("lc:") else "chung", "lich_ca": r.get("name"),
					"nhan_vien": r.get("nhan_vien") if nhom.startswith("lc:") else "",
					"ho_ten": r.get("ho_ten") if nhom.startswith("lc:") else "", "bo_phan": r.get("bo_phan") or "",
					"ca": r.get("ca") or "", "ten_ca": r.get("ten_ca") or "", "cau_hinh": q["ma"], "ten_cau_hinh": q["ten"],
					"ma_viec": v["ma"], "ten_viec": v["ten"], "bang_chung": v.get("bang_chung") or "",
					"han_tu": t1, "han_den": t2, "chan_ra": q.get("chan_ra", 1), "cho_muon": q.get("cho_muon", 1),
					"phat_muon": q.get("phat_muon", 0), "tien_muon": q.get("tien_muon", 0) if q.get("phat_muon") else 0,
					"phat_khong": q.get("phat_khong", 0), "tien_khong": q.get("tien_khong", 0) if q.get("phat_khong") else 0,
					"doi_tuong": q["doi_tuong"], "gia_tri": json.dumps(q.get("gia_tri") or []), "nhac_phut": q.get("nhac_phut", 0)}
	return list(ra.values())


def la_thanh_vien(v, r, chuc_vu):
	"""THUẦN: dòng lịch r có thuộc nhóm của việc v không (để đánh dấu, để chặn Ra ca, để chia điểm)."""
	if str(_ngay(v.get("ngay"))) != str(_ngay(r.get("ngay"))) or (v.get("diem") or "") != (r.get("diem") or ""):
		return False
	return v.get("nhom") in nhom_cua_dong(r, chuc_vu)


# ------------------------------------------------------------- thuần: trạng thái, điểm, vi phạm

def tinh_viec(v, bay_gio):
	"""THUẦN: chip, điểm, vi phạm của một việc lúc bay_gio.
	Điểm (thang 10): quản lý chấm thì lấy điểm quản lý; không thì 10 xong đúng hạn, 5 xong muộn,
	0 quá hạn chưa làm hoặc lý do không được chấp nhận. Không làm được đang chờ xét hay được chấp
	nhận thì không tính điểm. Vi phạm: xong muộn (khi cấu hình bật), không xong (quá hạn hoặc lý do
	không được chấp nhận)."""
	bay_gio = _luc(bay_gio)
	tt = v.get("trang_thai") or CHUA
	han = _luc(v.get("han_den"))
	xong_luc = _luc(v.get("luc_xong"))
	qly = v.get("diem_qly")
	qly = None if qly in (None, "") else int(qly)
	k, chu, mau, diem, vp, tien = "chua", "Chưa làm", "y", None, 0, 0
	if tt == XONG:
		k, chu, mau, diem = "xong", "Xong " + str(xong_luc or "")[11:16], "g", DIEM_DUNG_HAN
	elif tt == XONG_MUON:
		k, chu, mau, diem = "xong_muon", "Xong muộn " + str(xong_luc or "")[11:16], "y", DIEM_MUON
		if v.get("phat_muon"):
			vp, tien = 1, int(v.get("tien_muon") or 0)
	elif tt == KHONG:
		xet = v.get("xet") or ""
		if xet == CHAP_NHAN:
			k, chu, mau = "chap_nhan", "Đã chấp nhận lý do", "x"
		elif xet == KHONG_CHAP_NHAN:
			k, chu, mau, diem = "khong_nhan", "Không chấp nhận", "r", DIEM_KHONG
			if v.get("phat_khong"):
				vp, tien = 1, int(v.get("tien_khong") or 0)
		else:
			k, chu, mau = "khong", "Không làm được", "r"
			if v.get("cau_hinh") == MA_HE_THONG:
				# v1163: việc máy thấy còn dở thì chưa được chấp nhận lý do là chưa xong.
				diem = DIEM_KHONG
	elif han and bay_gio and bay_gio > han:
		k, chu, mau, diem = "qua_han", "Quá hạn", "r", DIEM_KHONG
		if v.get("phat_khong"):
			vp, tien = 1, int(v.get("tien_khong") or 0)
	if qly is not None and k in ("xong", "xong_muon"):
		diem = qly
	return {"k": k, "chu": chu, "mau": mau, "diem": diem, "vi_pham": vp, "tien": tien}


def chua_toi_gio(v, bay_gio):
	"""THUẦN: chưa tới đầu khung giờ của việc thì chưa được bấm Đã xong (Codex #690): trả "HH:MM" đầu
	khung, rỗng khi đã tới giờ hay việc không có khung."""
	tu = _luc(v.get("han_tu"))
	bay_gio = _luc(bay_gio)
	if tu and bay_gio and bay_gio < tu:
		return str(tu)[11:16]
	return ""


def xong_hay_muon(v, bay_gio):
	"""THUẦN: bấm Đã xong lúc bay_gio thì ghi Xong hay Xong muộn; None khi quá hạn mà cấu hình
	không cho xong muộn (chỉ còn Không làm được)."""
	han = _luc(v.get("han_den"))
	bay_gio = _luc(bay_gio)
	if not han or bay_gio <= han:
		return XONG
	return XONG_MUON if v.get("cho_muon") else None


def ma_khoa(quy_tac):
	"""THUẦN: mã các việc tự thêm đang Khoá Ra ca."""
	return {q["ma"] for q in quy_tac or [] if che_do(q) == NAC_KHOA}


def con_chan(viec, quy_tac):
	"""THUẦN: các việc còn chặn Ra ca. Đọc nút HIỆN TẠI của việc chứ không đọc ô chan_ra chép lúc giao, nên đổi nút là có tác
	dụng ngay với việc đã giao."""
	khoa = ma_khoa(quy_tac)
	return [v for v in viec if (v.get("trang_thai") or CHUA) == CHUA and v.get("cau_hinh") in khoa]


def cau_chan(ds):
	"""THUẦN: câu báo khi còn việc chặn Ra ca."""
	ten = [v.get("ten_viec") or "" for v in ds]
	dau = ", ".join(ten[:3]) + (" và %d việc nữa" % (len(ten) - 3) if len(ten) > 3 else "")
	return ("Còn %d việc của ca chưa xong: %s. Bấm vào từng việc, chọn Đã xong hoặc Không làm được (ghi lý do) rồi Ra ca."
		% (len(ds), dau))


def cau_chan_dem(d):
	"""THUẦN: câu báo khi chưa đếm xong phiếu Đếm hôm nay (d: kiem_ke.viec_dem_cua_toi)."""
	return ("%s chưa đếm xong %d món hôm nay (đã đếm %d). Bấm vào việc này để mở phiếu, nhập đủ số, bấm Chốt phiếu rồi Ra ca."
		% (d["ten"], d["so_mon"], d["da_dem"]))


def dong_dem(d):
	"""THUẦN: phiếu Đếm hôm nay thành một dòng của thẻ Việc của ca. Không có lối Không làm được:
	anh Việt 28/12/2026, không đếm thì không Ra ca."""
	x = bool(d["xong"])
	return {"ma": "dem:" + d["kho"], "dem": 1, "kho": d["kho"], "ten": "Đếm %d món %s" % (d["so_mon"], d["ten"]), "han": "",
		"phu": "Đã chốt phiếu" if x else "Đã đếm %d/%d món · một người đếm là cả bộ phận xong" % (d["da_dem"], d["so_mon"]),
		"bang_chung": "", "tt": XONG if x else CHUA, "k": "xong" if x else "chua", "chu": "Đã đếm" if x else "Chưa xong",
		"mau": "g" if x else "y", "ai_xong": "", "ly_do": "", "chan_ra": 1, "duoc_xong": 0, "chua_toi": "", "chung": 1}


def nguoi_cua_viec(v, dong, chuc_vu_cua, nghi):
	"""THUẦN: ai đang phải làm việc v theo lịch HIỆN TẠI (Codex #690): dòng lịch Đã gửi cùng ngày,
	điểm, thuộc nhóm của việc, không có nghỉ đã duyệt. Dòng đã đổi người (Làm thay, Đổi ca) thì là
	người mới; dòng đã huỷ hay đã duyệt nghỉ thì không còn ai. dong: dòng lịch Đã gửi; nghi: tập mã
	dòng lịch có nghỉ đã duyệt."""
	nghi = nghi or set()
	return sorted({r.get("nhan_vien") for r in dong if r.get("nhan_vien") and r.get("name") not in nghi
		and la_thanh_vien(v, r, (chuc_vu_cua or {}).get(r.get("nhan_vien")) or "")})


def ai_chiu(v, thanh_vien):
	"""THUẦN: điểm và vi phạm của một việc thuộc về ai. Đã xong: người bấm. Không làm được: người
	báo. Chưa làm: người đang phải làm theo lịch hiện tại (nguoi_cua_viec), kể cả việc riêng: người
	cũ đã được thay ca, ca đã huỷ, người đã duyệt nghỉ không chịu điểm."""
	if (v.get("trang_thai") or CHUA) in (XONG, XONG_MUON, KHONG):
		return [v["nv_xong"]] if v.get("nv_xong") else []
	return sorted(set(x for x in thanh_vien if x))


def diem_thang(viec, thanh_vien_cua, bay_gio, muc_dat, trong=None):
	"""THUẦN: tổng hợp tháng theo người. viec: các dòng việc; thanh_vien_cua: {tên việc: [nhân viên]}.
	trong: None là xem mọi người; tập (nhân viên, ngày, điểm) là phạm vi người xem (Codex #690: quản
	lý bộ phận chỉ thấy người có lịch trong phạm vi của mình vào đúng ngày, điểm của việc).
	Trả {nhân viên: {so, tong, tb, vi_pham, tien, muon_khong, dat}}; chỉ việc có điểm mới tính."""
	ra = {}
	for v in viec:
		t = tinh_viec(v, bay_gio)
		if t["diem"] is None and not t["vi_pham"]:
			continue
		for nv in ai_chiu(v, thanh_vien_cua.get(v.get("name")) or []):
			if trong is not None and (nv, str(_ngay(v.get("ngay"))), v.get("diem") or "") not in trong:
				continue
			x = ra.setdefault(nv, {"so": 0, "tong": 0, "vi_pham": 0, "tien": 0, "muon_khong": 0})
			if t["diem"] is not None:
				x["so"] += 1
				x["tong"] += t["diem"]
			x["vi_pham"] += t["vi_pham"]
			x["tien"] += t["tien"]
			if t["k"] in ("xong_muon", "qua_han", "khong_nhan"):
				x["muon_khong"] += 1
	for x in ra.values():
		x["tb"] = round(float(x["tong"]) / x["so"], 1) if x["so"] else None
		x["dat"] = 1 if x["tb"] is None or x["tb"] >= muc_dat else 0
	return ra


def doc_tep_video(s):
	"""THUẦN: video gửi lên (data URL hoặc base64). Trả (lỗi, (byte, đuôi))."""
	import base64
	s = str(s or "")
	dau = s[:80]
	if "," in dau:
		s = s.split(",", 1)[1]
	try:
		du = base64.b64decode(s)
	except Exception:
		return "Video không đọc được. Quay lại.", None
	if not du:
		return "Video trống. Quay lại.", None
	if len(du) > VIDEO_TOI_DA:
		return "Video quá %d MB. Quay ngắn hơn (tối đa 30 giây)." % (VIDEO_TOI_DA // (1024 * 1024)), None
	if du[4:8] == b"ftyp":
		return "", (du, "mp4")
	if du[:4] == b"\x1a\x45\xdf\xa3":
		return "", (du, "webm")
	return "Video phải là tệp mp4 hoặc webm quay trong app. Quay lại.", None


def doc_tep_anh(s):
	"""THUẦN: ảnh gửi lên (JPEG app đã nén). Trả (lỗi, byte)."""
	import base64
	s = str(s or "")
	if "," in s[:80]:
		s = s.split(",", 1)[1]
	try:
		du = base64.b64decode(s)
	except Exception:
		return "Ảnh không đọc được. Chụp lại.", None
	if len(du) > ANH_TOI_DA or du[:3] != b"\xff\xd8\xff":
		return "Ảnh phải là ảnh JPEG đã nén. Chụp lại.", None
	return "", du


def tom_tat_thang(thang):
	"""THUẦN: ngày đầu, ngày cuối của tháng YYYY-MM."""
	m = re.match(r"^(\d{4})-(\d{2})$", str(thang or ""))
	if not m:
		return None, None
	d = datetime.date(int(m.group(1)), int(m.group(2)), 1)
	c = (d.replace(day=28) + datetime.timedelta(days=4))
	return d, c - datetime.timedelta(days=c.day)


# ------------------------------------------------------------- thuần: xem lại việc đã hoàn thành (#763)
# Anh Việt 14/12/2026 (#763, tiếp #690): sau Ra ca và sang ngày vẫn xem lại được việc Đã hoàn thành,
# đúng người bấm và giờ thật (kể cả ca qua đêm, việc được chấm lại điểm). MỘT nguồn lịch sử: chính dòng
# Vagabond Viec Ca; người và giờ hoàn thành là luc_xong, ho_ten_xong do _danh_dau ghi MỘT lần dưới khoá
# (bấm lặp trả da_co, không ghi đè). Người chấm lại (nguoi_cham, luc_xet) là ô riêng, không đè lên.
# Không suy ra từ giờ Ra ca, giờ sửa cuối hay người quản lý; thiếu thì nói "chưa có thông tin".

CHUA_CO_TT = "chưa có thông tin"
TRANG_CO = 30
DA_XONG_K = ("xong", "xong_muon")


def bo_dau_cv(s):
	"""THUẦN: chữ thường, bỏ dấu tiếng Việt (để tìm), như nsgBoDau ở app."""
	import unicodedata
	t = unicodedata.normalize("NFD", str(s or "").lower().replace("đ", "d").replace("Đ", "d"))
	return "".join(c for c in t if unicodedata.category(c) != "Mn")


def khoang_xem(k, ngay_chon, hom_nay):
	"""THUẦN: khoảng ngày ca của màn Công việc. k "chon": đúng một ngày ngay_chon, không quá hôm nay
	(xem ngày cũ); ngày sai thì (None, None)."""
	if k == "chon":
		d = _ngay(ngay_chon)
		if not d or d > hom_nay:
			return None, None
		return d, d
	return khoang(k, hom_nay)


def thuoc_chip(k, chip):
	"""THUẦN: chip trạng thái của màn có gồm việc ở trạng thái k không. "da_xong" (Đã hoàn thành) gồm
	Xong và Xong muộn; "khong" gồm mọi việc Không làm được (chờ xét, chấp nhận, không chấp nhận)."""
	if not chip:
		return True
	if chip == "da_xong":
		return k in DA_XONG_K
	if chip == "khong":
		return k in ("khong", "khong_nhan", "chap_nhan")
	return k == chip


def chu_luc(luc, ngay_ca):
	"""THUẦN: giờ thật của một thao tác để hiện: "HH:MM ngày dd/mm", thêm "(sau nửa đêm)" khi khác
	ngày ca (ca qua đêm), thêm năm khi khác năm của ngày ca. Thiếu giờ thì "chưa có thông tin"."""
	l = _luc(luc)
	if not l:
		return CHUA_CO_TT
	d = _ngay(ngay_ca)
	chu = "%s ngày %s" % (l.strftime("%H:%M"), l.strftime("%d/%m" if (not d or d.year == l.year) else "%d/%m/%Y"))
	if d and l.date() > d:
		chu += " (sau nửa đêm)"
	return chu


def thong_tin_xong(v):
	"""THUẦN: người và giờ của lần hoàn thành (hoặc báo Không làm được) đúng như máy chủ ghi lúc bấm,
	tách khỏi người được giao. Việc chưa làm: None. Thiếu người hay giờ: "chưa có thông tin", không tự
	điền từ chỗ khác."""
	if (v.get("trang_thai") or CHUA) == CHUA:
		return None
	nguoi = " ".join(str(v.get("ho_ten_xong") or "").split())
	luc = _luc(v.get("luc_xong"))
	return {"nguoi": nguoi or CHUA_CO_TT, "luc": chu_luc(luc, v.get("ngay")), "luc_iso": str(luc or "")[:16],
		"thieu": 0 if (nguoi and luc) else 1, "qua_dem": 1 if (luc and _ngay(v.get("ngay")) and luc.date() > _ngay(v.get("ngay"))) else 0}


def sap_moi_nhat(dong):
	"""THUẦN: việc hoàn thành mới nhất trước (theo giờ bấm thật); thiếu giờ xếp cuối, không đoán."""
	co = [r for r in dong if r.get("luc_xong")]
	thieu = [r for r in dong if not r.get("luc_xong")]
	co.sort(key=lambda r: (str(r.get("luc_xong")), str(r.get("ma") or "")), reverse=True)
	return co + thieu


def khop_tim(r, tim):
	"""THUẦN: dòng r có khớp chữ tìm không (mọi từ, bỏ dấu): tên việc, người, ca, điểm, lý do, cấu hình."""
	q = bo_dau_cv(tim).split()
	if not q:
		return True
	c = bo_dau_cv(" ".join(str(r.get(k) or "") for k in ("ten", "ai", "nguoi_xong", "ly_do", "ten_diem", "cau_hinh", "ten_ca")))
	return all(t in c for t in q)


def cat_trang(dong, trang, co=TRANG_CO):
	"""THUẦN: một trang của danh sách (đã lọc phạm vi, trạng thái, tìm xong): (các dòng, số còn lại, số trang)."""
	try:
		t = max(0, int(trang or 0))
	except (TypeError, ValueError):
		t = 0
	dau = t * co
	return list(dong[dau:dau + co]), max(0, len(dong) - dau - co), t


def viec_cua_toi(v, nhan_vien, nhom_toi):
	"""THUẦN: việc v có trong phạm vi xem của chính nhân viên không: chính mình bấm, hoặc việc thuộc
	nhóm của một dòng lịch của mình (nhom_toi: tập (ngày, điểm, nhóm))."""
	if nhan_vien and v.get("nv_xong") == nhan_vien:
		return True
	return (str(_ngay(v.get("ngay"))), v.get("diem") or "", v.get("nhom")) in nhom_toi


# ------------------------------------------------------------- chạm hệ


F_VIEC = ["name", "khoa", "ngay", "diem", "nhom", "cach", "lich_ca", "nhan_vien", "ho_ten", "bo_phan", "ca", "ten_ca", "cau_hinh",
	"ten_cau_hinh", "ma_viec", "ten_viec", "bang_chung", "han_tu", "han_den", "chan_ra", "cho_muon", "phat_muon", "tien_muon",
	"phat_khong", "tien_khong", "doi_tuong", "gia_tri", "nhac_phut", "nhac", "trang_thai", "luc_xong", "nguoi_xong", "nv_xong",
	"ho_ten_xong", "tep", "loai_tep", "ly_do", "xet", "nguoi_xet", "luc_xet", "diem_qly", "nhan_xet", "nguoi_cham", "ban_luu"]


def _cc():
	from vagabond import cham_cong
	return cham_cong


def _tho(khoa=False):
	"""khoa: đọc bản mới nhất và giữ dòng, cho nơi ghi mà giao dịch đã đọc cài đặt từ trước."""
	r = frappe.db.sql("select value from `tabSingles` where doctype=%s and field='cong_viec'" + (" for update" if khoa else ""), _cc().DT_CD)
	try:
		return json.loads(r[0][0]) if r and r[0][0] else {}
	except ValueError:
		return {}


def _ban(khoa=False):
	r = frappe.db.sql("select value from `tabSingles` where doctype=%s and field='ban_cong_viec'" + (" for update" if khoa else ""), _cc().DT_CD)
	try:
		return int(r[0][0]) if r and r[0][0] else 0
	except (TypeError, ValueError):
		return 0


def cai_dat():
	return lay_cai_dat(_tho())


def _chuc_vu_cua(ds_nv):
	"""{nhân viên: mã chức vụ} từ hồ sơ nhân sự (chữ chức vụ đổi về mã)."""
	if not ds_nv:
		return {}
	from vagabond import ho_so_nhan_su as hs_m
	from vagabond.moi_nhan_vien import CHUC_VU
	ma = {t: k for k, t in CHUC_VU}
	ra = {}
	for r in frappe.get_all(hs_m.DT, filters={"nhan_vien": ["in", list(ds_nv)]}, fields=["nhan_vien", "chuc_vu"],
			order_by="creation asc", limit_page_length=0):
		ra[r.nhan_vien] = ma.get(r.chuc_vu or "", "nhan_vien")
	return ra


def _danh_muc():
	cc = _cc()
	cd = cc._cd()
	from vagabond.moi_nhan_vien import CHUC_VU
	return {
		"ca": {c["ma"] for c in cd["ca"]}, "diem": {d["ma"] for d in cd["diem"]},
		"bo_phan": set(frappe.get_all("Department", filters={"disabled": 0, "is_group": 0}, pluck="name", limit_page_length=0)),
		"chuc_vu": {k for k, _t in CHUC_VU},
		"nhan_vien": set(frappe.get_all("Employee", filters={"status": "Active"}, pluck="name", limit_page_length=0)),
	}


def dam_bao(dong, cv=None):
	"""Dựng các việc còn thiếu cho các dòng lịch (Đã gửi, có ca). Hai lượt chạy cùng lúc: ô khoa
	duy nhất giữ một dòng, lượt sau bỏ qua lỗi trùng."""
	cv = cv or cai_dat()
	if not cv["quy_tac"]:
		return 0
	cc = _cc()
	dong = [r for r in dong if r.get("trang_thai") == cc.DA_GUI and r.get("ca") and not r.get("phat_sinh")]
	if not dong:
		return 0
	_doi_nguoi_rieng(dong)
	nghi = {m for m, x in (cc._nghi_va_xin([r.get("name") for r in dong]) or {}).items() if x.get("nghi")}
	dong = [r for r in dong if r.get("name") not in nghi]
	if not dong:
		return 0
	can = viec_can_tao(dong, cv["quy_tac"], _chuc_vu_cua({r.get("nhan_vien") for r in dong}))
	if not can:
		return 0
	co = set(frappe.get_all(DT, filters={"khoa": ["in", [x["khoa"] for x in can]]}, pluck="khoa", limit_page_length=0))
	n = 0
	for x in can:
		if x["khoa"] in co:
			continue
		doc = frappe.get_doc(dict(x, doctype=DT, trang_thai=CHUA, ban_luu=0))
		doc.flags.vgb_cv = True
		try:
			frappe.db.savepoint("vgb_cv_dung")
			doc.insert(ignore_permissions=True)
			n += 1
		except (frappe.DuplicateEntryError, frappe.UniqueValidationError):
			frappe.db.rollback(save_point="vgb_cv_dung")
	return n


def _doi_nguoi_rieng(dong):
	"""Việc riêng Chưa làm chép tên người theo dòng lịch lúc dựng. Dòng lịch đổi người (Làm thay,
	Đổi ca) thì chép lại người mới để màn quản lý hiện đúng tên (điểm đã tính theo lịch hiện tại)."""
	theo = {"lc:" + str(r.get("name")): r for r in dong if r.get("name")}
	if not theo:
		return 0
	n = 0
	for v in frappe.get_all(DT, filters={"nhom": ["in", list(theo)], "trang_thai": CHUA}, fields=["name", "nhom", "nhan_vien"],
			limit_page_length=0):
		r = theo.get(v.nhom)
		if r and r.get("nhan_vien") and v.nhan_vien != r.get("nhan_vien"):
			frappe.db.set_value(DT, v.name, {"nhan_vien": r.get("nhan_vien"), "ho_ten": r.get("ho_ten") or ""}, update_modified=False)
			n += 1
	return n


def viec_cua_dong(r, chuc_vu=None):
	"""Các việc của một dòng lịch (riêng của dòng đó và chung của nhóm)."""
	if chuc_vu is None:
		chuc_vu = _chuc_vu_cua({r.get("nhan_vien")}).get(r.get("nhan_vien")) or ""
	ds = frappe.get_all(DT, filters={"ngay": _ngay(r.get("ngay")), "diem": r.get("diem") or "", "nhom": ["in", nhom_cua_dong(r, chuc_vu)],
		"cau_hinh": ["!=", MA_HE_THONG]},
		fields=F_VIEC, order_by="han_den asc, name asc", limit_page_length=0)
	return ds


def cho_man_nv(v, bay_gio, khoa=None):
	"""v1351: chan_ra theo nút HIỆN TẠI của việc (khoa: mã các việc đang Khoá), không theo lúc giao."""
	khoa = ma_khoa(cai_dat()["quy_tac"]) if khoa is None else khoa
	t = tinh_viec(v, bay_gio)
	return {"ma": v.name, "ten": v.ten_viec, "han": "%s - %s" % (str(v.han_tu or "")[11:16], str(v.han_den or "")[11:16]),
		"bang_chung": v.bang_chung or "", "tt": v.trang_thai, "k": t["k"], "chu": t["chu"], "mau": t["mau"],
		"ai_xong": v.ho_ten_xong or "", "ly_do": v.ly_do or "", "chan_ra": 1 if v.cau_hinh in khoa else 0,
		"duoc_xong": 1 if (v.trang_thai == CHUA and not chua_toi_gio(v, bay_gio) and xong_hay_muon(v, bay_gio)) else 0,
		"chua_toi": chua_toi_gio(v, bay_gio) if v.trang_thai == CHUA else "", "chung": 1 if v.cach == "chung" else 0}


def _viec_dem(dong, cv):
	"""Việc Đếm hôm nay của các dòng lịch đang nói tới, kể cả Ca phát sinh (bộ phận Kho chưa có lịch
	ca). Đọc hỏng thì ghi lỗi và coi như không có: lỗi máy không được giữ người lại."""
	if not cv["cai_dat"]["chan_dem"]:
		return None
	from vagabond.loi_csdl import chet_giao_dich
	try:
		from vagabond import kiem_ke
		return kiem_ke.viec_dem_cua_toi(dong[0].get("bo_phan"), [r.get("ngay") for r in dong])
	except Exception as e:
		if chet_giao_dich(e):
			raise
		frappe.log_error(frappe.get_traceback(), "cong_viec: doc viec dem hom nay")
		return None


def _viec_ht(dong, cv, bay_gio):
	"""v1163: các dòng việc trên hệ thống. Đọc hỏng thì coi như không có: lỗi máy không được giữ người lại."""
	from vagabond import viec_he_thong
	from vagabond.loi_csdl import chet_giao_dich
	try:
		return viec_he_thong.cac_dong(dong, cv["he_thong"], bay_gio)
	except Exception as e:
		if chet_giao_dich(e):
			raise
		frappe.log_error(frappe.get_traceback(), "cong_viec: doc viec he thong")
		return []


def cho_cua_toi(hs, ca, bay_gio):
	"""Phần Công việc trên màn Chấm công: việc của ca đang nói tới, số còn chặn Ra ca. ca: một dòng
	lịch hay danh sách dòng (hai ca nối tiếp: Ra ca ghi cho cả hai nên kiem_ra_ca đọc việc của cả
	hai, thẻ cũng phải hiện đủ việc của cả hai, Codex #690)."""
	dong = [x for x in (ca if isinstance(ca, (list, tuple)) else [ca]) if x]
	if not dong:
		return None
	cv = cai_dat()
	dam_bao(dong, cv)
	ds, da = [], set()
	for r in dong:
		for v in viec_cua_dong(r):
			if v.name not in da:
				da.add(v.name)
				ds.append(v)
	ds.sort(key=lambda v: (str(v.han_den or ""), v.name))
	d = _viec_dem(dong, cv)
	ht = _viec_ht(dong, cv, bay_gio)
	if not ds and not d and not ht:
		return None
	khoa = ma_khoa(cv["quy_tac"])
	chan = con_chan(ds, cv["quy_tac"])
	thieu = 1 if d and not d["xong"] else 0
	from vagabond import viec_he_thong
	giu = viec_he_thong.con_khoa(ht)
	cau = ([cau_chan_dem(d)] if thieu else []) + ([viec_he_thong.cau_khoa(giu)] if giu else []) + ([cau_chan(chan)] if chan else [])
	return {"ds": ([dong_dem(d)] if d else []) + ht + [cho_man_nv(v, bay_gio, khoa) for v in ds],
		"xong": len([v for v in ds if v.trang_thai != CHUA]) + (1 if d and d["xong"] else 0) + len([x for x in ht if x["k"] != "chua"]),
		"tong": len(ds) + (1 if d else 0) + len(ht), "con_chan": len(chan) + thieu + len(giu),
		"con_ten": ([d["ten"]] if thieu else []) + [x["ten"] for x in giu] + [v.ten_viec for v in chan], "cau_chan": " ".join(cau),
		"chan_bat": 1 if khoa or thieu or giu else 0}


def kiem_ra_ca(dong_ra):
	"""Gọi trong cham_cong._cham (đang giữ khoá người, lịch đọc SAU khoá) trước khi ghi Ra ca:
	dựng việc còn thiếu rồi đọc lại, còn việc chặn thì ném lỗi, không ghi Ra ca."""
	cv = cai_dat()
	if not dong_ra:
		return
	# v1146: phiếu Đếm hôm nay có công tắc riêng.
	d = _viec_dem(dong_ra, cv)
	if d and not d["xong"]:
		frappe.throw(cau_chan_dem(d))
	# v1163: việc trên hệ thống, mỗi việc một công tắc riêng.
	from vagabond import viec_he_thong
	giu, ht = viec_he_thong.ra_ca(dong_ra, cv["he_thong"])
	if giu:
		frappe.throw(giu)
	if ma_khoa(cv["quy_tac"]):
		dam_bao(dong_ra, cv)
		chan = []
		for r in dong_ra:
			chan += con_chan(viec_cua_dong(r), cv["quy_tac"])
		if chan:
			frappe.throw(cau_chan(chan))
	viec_he_thong.ghi_ket_qua(dong_ra, cv["he_thong"], co=ht)


def _hs():
	return _cc().toi()


def _khoa(ten):
	k = "vgb_cv_" + hashlib.md5(str(ten).encode()).hexdigest()[:16]
	if not frappe.db.sql("select get_lock(%s, 10)", (k,))[0][0]:
		frappe.throw("Đang có người ghi việc này. Đợi vài giây rồi bấm lại.")
	return k


def _mo(k):
	frappe.db.sql("select release_lock(%s)", (k,))


def _doc_khoa(ma):
	r = frappe.db.sql("select %s from `tab%s` where name=%%s for update" % (", ".join("`%s`" % f for f in F_VIEC), DT), (ma,), as_dict=True)
	if not r:
		frappe.throw("Không tìm thấy việc %s." % ma)
	return r[0]


def _dong_cua_toi_cho(v, hs):
	"""Dòng lịch của người đang đăng nhập thuộc nhóm của việc v (None nếu không thuộc)."""
	cc = _cc()
	cv = _chuc_vu_cua({hs.nhan_vien}).get(hs.nhan_vien) or ""
	for r in cc.dong_lich({"nhan_vien": hs.nhan_vien, "ngay": _ngay(v.ngay), "trang_thai": cc.DA_GUI}):
		if la_thanh_vien(v, r, cv):
			return r
	return None


@frappe.whitelist(methods=["POST"])
def danh_dau(ma=None, viec=None, ly_do=None, anh=None, video=None):
	"""Nhân viên đánh dấu một việc: viec "xong" (kèm ảnh hay video nếu việc cần) hoặc "khong" (ghi
	lý do). Khoá dòng việc, đọc lại SAU khoá: việc đã có người đánh dấu thì trả trạng thái đang có."""
	hs = _hs()
	if not hs:
		frappe.throw("Tài khoản chưa nối với hồ sơ nhân viên. Báo Phòng Nhân sự.")
	if viec not in ("xong", "khong"):
		frappe.throw("Chọn Đã xong hoặc Không làm được.")
	ht = str(ma or "").startswith("ht:")
	if ht and viec == "xong":
		frappe.throw(CAU_MAY_TU_BIET)
	k = _khoa("%s|%s" % (ma, hs.nhan_vien) if ht else ma)
	try:
		if ht:
			from vagabond import viec_he_thong
			return viec_he_thong.bao_khong(hs, ma, ly_do)
		return _danh_dau(hs, ma, viec, ly_do, anh, video)
	finally:
		_mo(k)


CAU_MAY_TU_BIET = "Việc này máy tự biết xong khi phiếu được xử lý, không bấm Đã xong được. Mở màn làm việc để làm."


def _danh_dau(hs, ma, viec, ly_do, anh, video, bay_gio=None):
	cc = _cc()
	bg = _luc(bay_gio) or cc._bay_gio()
	v = frappe._dict(_doc_khoa(ma))
	if v.cau_hinh == MA_HE_THONG:
		frappe.throw(CAU_MAY_TU_BIET)
	if not _dong_cua_toi_cho(v, hs):
		frappe.throw("Việc này không thuộc ca của bạn.", frappe.PermissionError)
	if v.trang_thai != CHUA:
		return {"ok": 1, "da_co": 1, "viec": cho_man_nv(v, bg)}
	gt = {"nguoi_xong": frappe.session.user, "nv_xong": hs.nhan_vien, "ho_ten_xong": hs.ho_ten, "luc_xong": bg}
	if viec == "khong":
		ly = _chu(ly_do, 300)
		if len(ly) < 3:
			frappe.throw("Ghi lý do không làm được để quản lý xem.")
		gt.update({"trang_thai": KHONG, "ly_do": ly})
	else:
		tu = chua_toi_gio(v, bg)
		if tu:
			frappe.throw("Chưa tới giờ làm việc này (từ %s). Tới giờ đó mới bấm Đã xong được." % tu)
		tt = xong_hay_muon(v, bg)
		if not tt:
			frappe.throw("Việc này đã quá hạn và không cho xong muộn. Chọn Không làm được và ghi lý do.")
		if v.bang_chung == "anh" and not anh:
			frappe.throw("Việc này cần chụp một ảnh khi xong.")
		if v.bang_chung == "video" and not video and not anh:
			frappe.throw("Việc này cần quay video hoặc chụp ảnh khi xong.")
		gt["trang_thai"] = tt
	tep = None
	if video:
		loi, x = doc_tep_video(video)
		if loi:
			frappe.throw(loi)
		tep = (x[0], x[1], "video")
	elif anh:
		loi, du = doc_tep_anh(anh)
		if loi:
			frappe.throw(loi)
		tep = (du, "jpg", "anh")
	doc = frappe.get_doc(DT, v.name)
	doc.update(gt)
	doc.ban_luu = int(doc.ban_luu or 0) + 1
	doc.flags.vgb_cv = True
	doc.save(ignore_permissions=True)
	if tep:
		f = frappe.get_doc({"doctype": "File", "file_name": "viec-%s.%s" % (doc.name, tep[1]), "is_private": 1, "content": tep[0],
			"attached_to_doctype": DT, "attached_to_name": doc.name})
		f.flags.ignore_permissions = True
		f.insert(ignore_permissions=True)
		frappe.db.set_value(DT, doc.name, {"tep": f.file_url, "loai_tep": tep[2]}, update_modified=False)
		doc.tep, doc.loai_tep = f.file_url, tep[2]
	if viec == "khong" and cai_dat()["cai_dat"]["bao_khong"]:
		_bao_khong(doc)
	return {"ok": 1, "viec": cho_man_nv(frappe._dict(doc.as_dict()), bg)}


def _bao_khong(doc):
	"""Báo nhóm Nhân sự qua Zalo khi có việc Không làm được (công tắc trong Cài đặt)."""
	try:
		from vagabond import kenh_zalo
		from vagabond.bao_cham_cong import chuong_theo_nguoi
		from frappe.utils import get_url
		kenh_zalo.bao("viec", "tuyen_dung", "Việc không làm được: %s" % doc.ten_viec,
			["%s báo lúc %s" % (doc.ho_ten_xong or "", str(doc.luc_xong or "")[11:16]), "Ca: %s, %s" % (doc.ten_ca or "", doc.diem or ""),
			"Lý do: %s" % (doc.ly_do or "")], link=get_url("/bep/cong-viec"), khoa="viec-khong:" + doc.name, ma_tin="ns_viec_khong",
			chuong_rieng=lambda: chuong_theo_nguoi(_cc()._cd(), [doc], None, lambda rs: {}))
	except Exception:
		frappe.log_error(frappe.get_traceback(), "cong_viec: bao khong %s" % doc.name)


# ---------- quản lý

def _pham_vi_xem():
	"""#763: phạm vi XEM màn Công việc: (pv quản lý hoặc None, hồ sơ của mình hoặc None). Quản lý xem
	trong phạm vi quản lý (như _pham_vi); nhân viên có hồ sơ xem việc của ca mình (chỉ xem, không chấm).
	Không phải quản lý, không có hồ sơ: chặn ở máy chủ."""
	cc = _cc()
	pv = cc.quan_ly_cua()
	if not (pv[0] or pv[1] or pv[2]):
		pv = None
	hs = cc.toi()
	if pv is None and not hs:
		frappe.throw("Màn Công việc chỉ mở cho nhân viên có hồ sơ nhân sự và người quản lý ca.", frappe.PermissionError)
	return pv, hs


def _nhom_toi(hs, tu, den, chi_lich=None):
	"""Tập (ngày, điểm, nhóm) của các dòng lịch Đã gửi của chính người này trong khoảng (để lọc việc chung)."""
	cc = _cc()
	dong = cc.dong_lich({"nhan_vien": hs.nhan_vien, "ngay": ["between", [tu, den]], "trang_thai": cc.DA_GUI}, chi_lich)
	cv = _chuc_vu_cua({hs.nhan_vien}).get(hs.nhan_vien) or ""
	return {(str(_ngay(r.ngay)), r.diem or "", n) for r in dong for n in nhom_cua_dong(r, cv)}


def _viec_cua_toi(hs, tu, den, chi_lich=None):
	"""Việc trong phạm vi của chính nhân viên (viec_cua_toi), đọc thẳng theo nhóm và người bấm, không
	đọc cả tiệm."""
	nt = _nhom_toi(hs, tu, den, chi_lich)
	loc = {"ngay": ["between", [tu, den]]}
	if chi_lich is not None:
		loc["lich_ca"] = ["in", list(chi_lich) or [""]]
	ds, da = [], set()
	cac = [dict(loc, nv_xong=hs.nhan_vien)]
	if nt:
		cac.append(dict(loc, nhom=["in", sorted({x[2] for x in nt})]))
	for f in cac:
		for v in frappe.get_all(DT, filters=f, fields=F_VIEC, limit_page_length=0):
			if v.name not in da and viec_cua_toi(v, hs.nhan_vien, nt):
				da.add(v.name)
				ds.append(v)
	return ds


def _la_viec_cua_toi(v, hs):
	return bool(hs and (v.get("nv_xong") == hs.nhan_vien or _dong_cua_toi_cho(v, hs)))


def _pham_vi():
	cc = _cc()
	if not cc.la_quan_ly():
		frappe.throw("Màn Công việc chỉ mở cho người phụ trách bộ phận, phụ trách quầy, người được gán ở Quyền nhân sự, Kế toán và giám đốc.",
			frappe.PermissionError)
	return cc.quan_ly_cua()


def _trong(v, pv):
	return _cc()._trong_pham_vi({"bo_phan": v.get("bo_phan"), "diem": v.get("diem")}, pv)


def trong_pham_vi_viec(v, pv, dong, chuc_vu_cua, trong_dong):
	"""THUẦN: việc v có trong phạm vi người xem không. Việc riêng: theo bộ phận, điểm chép trên việc.
	Việc chung (Codex #690): bộ phận trên việc chỉ là của dòng lịch đầu tiên, nên xét thêm mọi dòng
	lịch thành viên của nhóm (dong: dòng Đã gửi cùng ngày, điểm; trong_dong(r): dòng r trong phạm vi)."""
	if trong_dong({"bo_phan": v.get("bo_phan"), "diem": v.get("diem")}):
		return True
	if v.get("cach") != "chung":
		return False
	return any(trong_dong(r) for r in dong if la_thanh_vien(v, r, (chuc_vu_cua or {}).get(r.get("nhan_vien")) or ""))


def _loc_pham_vi(ds, pv, chi_lich=None):
	"""Các việc trong phạm vi pv; việc chung xét theo dòng lịch thành viên (một nguồn cho danh sách,
	chi tiết, tệp, chấm điểm, điểm tháng)."""
	cc = _cc()
	if pv[0]:
		return list(ds)
	can = [v for v in ds if v.get("cach") == "chung" and not _trong(v, pv)]
	dong, cv = [], {}
	if can:
		dong = cc.dong_lich({"ngay": ["in", sorted({_ngay(v["ngay"]) for v in can})], "diem": ["in", sorted({v.get("diem") or "" for v in can})],
			"trang_thai": cc.DA_GUI}, chi_lich)
		cv = _chuc_vu_cua({r.nhan_vien for r in dong})
	tr = lambda r: cc._trong_pham_vi(r, pv)
	return [v for v in ds if trong_pham_vi_viec(v, pv, [r for r in dong if str(_ngay(r.ngay)) == str(_ngay(v["ngay"]))], cv, tr)]


def _dam_bao_khoang(tu, den, pv, chi_ma=None):
	"""Dựng việc cho các dòng lịch Đã gửi trong khoảng (chỉ tới hôm nay), trong phạm vi người xem."""
	cc = _cc()
	hn = cc._hom_nay()
	den = min(den, hn)
	if den < tu:
		return
	loc = {"ngay": ["between", [tu, den]], "trang_thai": cc.DA_GUI}
	dong = [r for r in cc.dong_lich(loc, chi_ma) if cc._trong_pham_vi(r, pv)]
	dam_bao(dong)


def khoang(k, hom_nay):
	"""THUẦN: khoảng ngày của chip Ngày."""
	if k == "hom_qua":
		d = hom_nay - datetime.timedelta(days=1)
		return d, d
	if k == "7_ngay":
		return hom_nay - datetime.timedelta(days=6), hom_nay
	if k == "thang":
		return hom_nay.replace(day=1), hom_nay
	return hom_nay, hom_nay


def _thanh_vien(ds_viec, chi_lich=None, pv=None):
	"""Người đang phải làm từng việc theo lịch HIỆN TẠI (Đã gửi, không nghỉ đã duyệt), cả việc riêng
	lẫn việc chung: {tên việc: [nhân viên]}. Kèm tập (nhân viên, ngày, điểm) có lịch trong phạm vi pv
	(None khi pv xem mọi nơi) để lọc người khi tổng hợp điểm (Codex #690)."""
	cc = _cc()
	if not ds_viec:
		return {}, None
	ngay_ds = sorted({_ngay(v["ngay"]) for v in ds_viec})
	diem_ds = sorted({v.get("diem") or "" for v in ds_viec})
	dong = cc.dong_lich({"ngay": ["in", ngay_ds], "diem": ["in", diem_ds], "trang_thai": cc.DA_GUI}, chi_lich)
	nghi = {m for m, x in (cc._nghi_va_xin([r.name for r in dong]) or {}).items() if x.get("nghi")}
	cv = _chuc_vu_cua({r.nhan_vien for r in dong})
	ra = {v["name"]: nguoi_cua_viec(v, dong, cv, nghi) for v in ds_viec}
	trong = None
	if pv is not None and not pv[0]:
		trong = {(r.nhan_vien, str(_ngay(r.ngay)), r.diem or "") for r in dong if r.name not in nghi and cc._trong_pham_vi(r, pv)}
	return ra, trong


def _cho_man_ql(v, bg, tv):
	t = tinh_viec(v, bg)
	if v.trang_thai == CHUA and not tv.get(v.name):
		# Ca đã huỷ, người đã duyệt nghỉ: không ai phải làm, không tính điểm (Codex #690).
		t = dict(t, k="khong_ai", chu="Không còn ai làm", mau="x", diem=None, vi_pham=0, tien=0)
	so = len(tv.get(v.name) or []) if v.cach == "chung" else 1
	ai = ("%s · %d người" % (v.ten_ca or "Ca", so)) if v.cach == "chung" else (v.ho_ten or "")
	xong = thong_tin_xong(v)
	t["chu"] = t["chu"].strip()  # thiếu giờ thì chip chỉ ghi "Xong", không để khoảng trắng thừa
	return {"ma": v.name, "ten": v.ten_viec, "ai": ai, "han": "%s - %s" % (str(v.han_tu or "")[11:16], str(v.han_den or "")[11:16]),
		"ngay": str(v.ngay), "diem": v.diem or "", "k": t["k"], "chu": t["chu"], "mau": t["mau"], "diem_so": t["diem"],
		"nguoi_xong": (xong or {}).get("nguoi", ""), "loai_tep": v.loai_tep or "", "ly_do": v.ly_do or "", "cau_hinh": v.ten_cau_hinh or "",
		"giao": "" if v.cach == "chung" else (" ".join(str(v.ho_ten or "").split()) or CHUA_CO_TT), "ten_ca": v.ten_ca or "", "xong": xong, "luc_xong": (xong or {}).get("luc_iso", ""),
		"cham_lai": 1 if v.diem_qly not in (None, "") else 0}


# #763: "Đã hoàn thành" (Xong và Xong muộn) thay chip Xong; tt "xong" cũ vẫn lọc đúng (thuoc_chip).
NHOM_CHIP = (("", "Tất cả"), ("da_xong", "Đã hoàn thành"), ("chua", "Chưa làm"), ("xong_muon", "Xong muộn"), ("khong", "Không làm được"),
	("qua_han", "Quá hạn"))


@frappe.whitelist()
def danh_sach(ngay=None, diem=None, tt=None, chi_lich=None, ngay_chon=None, tim=None, trang=None):
	"""Màn Công việc: việc trong khoảng ngày ca và phạm vi người xem, đếm theo trạng thái. Quản lý: phạm
	vi quản lý (cộng việc của chính mình); nhân viên: việc của ca mình (#763). Lọc phạm vi, trạng thái,
	tìm đều ở máy chủ TRƯỚC khi cắt trang; số đếm tính trên cùng phạm vi. Đã hoàn thành: mới nhất trước."""
	cc = _cc()
	pv, hs = _pham_vi_xem()
	bg = cc._bay_gio()
	hn = bg.date()
	k = ngay or "hom_nay"
	tu, den = khoang_xem(k, ngay_chon, hn)
	if not tu:
		frappe.throw("Chọn một ngày từ hôm nay trở về trước.")
	chi = json.loads(chi_lich) if isinstance(chi_lich, str) and chi_lich else chi_lich
	ds = []
	if pv is not None:
		# Ngày cũ trước tháng này: chỉ đọc việc đã có, không dựng thêm việc cho ca đã qua lâu.
		if not (k == "chon" and tu < hn.replace(day=1)):
			_dam_bao_khoang(tu, den, pv, chi)
		loc = {"ngay": ["between", [tu, den]]}
		if chi is not None:
			loc["lich_ca"] = ["in", list(chi) or [""]]
		ds = _loc_pham_vi(frappe.get_all(DT, filters=loc, fields=F_VIEC, limit_page_length=0), pv, chi)
	if hs and not (pv and pv[0]):
		da = {v.name for v in ds}
		ds += [v for v in _viec_cua_toi(hs, tu, den, chi) if v.name not in da]
	ds.sort(key=lambda v: (str(v.han_den or ""), v.name))
	ds.sort(key=lambda v: str(v.ngay or ""), reverse=True)
	tv, _trong_nv = _thanh_vien(ds, chi)
	dong = [_cho_man_ql(v, bg, tv) for v in ds]
	cd = cc._cd()
	ten_diem = {d["ma"]: d["ten"] for d in cd["diem"]}
	for x in dong:
		x["ten_diem"] = ten_diem.get(x["diem"], x["diem"])
	# Chip điểm theo quyền: xem mọi nơi thì mọi điểm đang hoạt động; không thì điểm mình phụ trách và
	# điểm có việc trong phạm vi.
	co_diem = None if (pv and pv[0]) else ({x["diem"] for x in dong} | set((pv or (0, set(), set()))[2]) | set(tri(diem)[1]))
	diem_ds = [{"ma": d["ma"], "ten": d["ten"]} for d in cd["diem"] if (d.get("hoat_dong") if co_diem is None else d["ma"] in co_diem)]
	theo_diem = [x for x in dong if khop_loc(diem, x["diem"])]
	dem = {c: len([x for x in theo_diem if thuoc_chip(x["k"], c)]) for c, _t in NHOM_CHIP}
	loc_tt = [x for x in theo_diem if qua(tt, lambda c: thuoc_chip(x["k"], c))]
	if tim:
		loc_tt = [x for x in loc_tt if khop_tim(x, tim)]
	if tt == "da_xong":
		loc_tt = sap_moi_nhat(loc_tt)
	trang_ds, con, so_trang = cat_trang(loc_tt, trang)
	return {"dong": trang_ds, "dem": dem, "nhom": [{"k": c, "t": t} for c, t in NHOM_CHIP], "diem": diem_ds,
		"sua_cau_hinh": 1 if (pv is not None and cc.la_ke_toan_gd()) else 0, "ql": 1 if pv is not None else 0,
		"tu": str(tu), "den": str(den), "hom_nay": str(hn), "tong": len(loc_tt), "con": con, "trang": so_trang}


def _ten_nguoi_dung(u):
	if not u:
		return ""
	try:
		return frappe.utils.get_fullname(u) or u
	except Exception:
		return u


@frappe.whitelist()
def chi_tiet(ma=None):
	"""Chi tiết một việc. Quản lý trong phạm vi: xem, chấm, xét. Nhân viên: chỉ xem việc của ca mình
	(#763). Tách ba người: được giao, bấm Đã xong (hay báo Không làm được), chấm lại gần nhất."""
	cc = _cc()
	pv, hs = _pham_vi_xem()
	v = frappe.db.get_value(DT, ma, F_VIEC, as_dict=True) if ma else None
	ql = bool(v and pv is not None and _loc_pham_vi([v], pv))
	if not v or not (ql or _la_viec_cua_toi(v, hs)):
		frappe.throw("Không tìm thấy việc hoặc việc ngoài phạm vi của bạn.", frappe.PermissionError)
	bg = cc._bay_gio()
	tv, _trong_nv = _thanh_vien([v])
	x = _cho_man_ql(v, bg, tv)
	ten = {}
	if tv.get(v.name):
		ten = {e.name: e.employee_name for e in frappe.get_all("Employee", filters={"name": ["in", tv[v.name]]},
			fields=["name", "employee_name"], limit_page_length=0)}
	cua_minh = bool(hs and v.nv_xong and hs.nhan_vien == v.nv_xong)
	t = tinh_viec(v, bg)
	thanh_vien = [ten.get(n, n) for n in tv.get(v.name) or []]
	giao = ("Cả ca %s" % (v.ten_ca or "")).strip() if v.cach == "chung" else (" ".join(str(v.ho_ten or "").split()) or CHUA_CO_TT)
	cham = None
	if v.diem_qly not in (None, "") or v.xet:
		cham = {"nguoi": _ten_nguoi_dung(v.nguoi_cham or v.nguoi_xet) or CHUA_CO_TT, "luc": chu_luc(v.luc_xet, v.ngay),
			"diem": _so(v.diem_qly, None, (0, 10)), "xet": v.xet or ""}  # ô diem_qly là chữ trên doctype thật
	x.update({"ten_ca": v.ten_ca or "", "ly_do": v.ly_do or "", "xet": v.xet or "", "diem_qly": v.diem_qly, "nhan_xet": v.nhan_xet or "",
		"luc_xong": (x.get("xong") or {}).get("luc", ""), "tep": 1 if v.tep else 0, "thanh_vien": thanh_vien,
		"giao": giao, "cham": cham, "ql": 1 if ql else 0,
		"cham_duoc": 1 if ql and t["k"] in ("xong", "xong_muon") and (not cua_minh or cc.la_ke_toan_gd()) else 0,
		"xet_duoc": 1 if ql and v.trang_thai == KHONG and (not cua_minh or cc.la_ke_toan_gd()) else 0,
		"diem_chon": [{"d": d, "t": tt} for d, tt in DIEM_CHAM], "diem_tu": {"xong": DIEM_DUNG_HAN, "xong_muon": DIEM_MUON}.get(t["k"]),
		"vi_pham": t["vi_pham"], "tien": t["tien"], "cau_hinh": v.ten_cau_hinh or ""})
	if v.cau_hinh == MA_HE_THONG and v.trang_thai != XONG:
		from vagabond import viec_he_thong
		x["con_sot"] = viec_he_thong.ten_sot(v.ma_viec, viec_he_thong.doc_ma(v.gia_tri))
	return x


@frappe.whitelist()
def xem_tep(ma=None):
	"""Ảnh hoặc video bằng chứng: người trong nhóm của việc, quản lý trong phạm vi."""
	v = frappe.db.get_value(DT, ma, F_VIEC, as_dict=True)
	if not v or not v.tep:
		frappe.throw("Việc này không có ảnh hay video.")
	hs = _hs()
	if not (_la_viec_cua_toi(v, hs) or (_cc().la_quan_ly() and _loc_pham_vi([v], _cc().quan_ly_cua()))):
		frappe.throw("Bạn không xem được tệp này.", frappe.PermissionError)
	f = frappe.get_doc("File", {"file_url": v.tep})
	import base64
	loai = "video/mp4" if str(v.tep).endswith(".mp4") else ("video/webm" if str(v.tep).endswith(".webm") else "image/jpeg")
	return {"loai": loai, "tep": "data:%s;base64,%s" % (loai, base64.b64encode(f.get_content()).decode())}


@frappe.whitelist(methods=["POST"])
def cham_diem(ma=None, diem=None, nhan_xet=None, xet=None):
	"""Quản lý chấm lại điểm việc đã xong (10, 8, 5, 0) hoặc xét lý do Không làm được. Không tự chấm
	việc của chính mình (trừ Kế toán, giám đốc). Khoá dòng, đọc lại SAU khoá."""
	cc = _cc()
	pv = _pham_vi()
	k = _khoa(ma)
	try:
		v = frappe._dict(_doc_khoa(ma))
		if not _loc_pham_vi([v], pv):
			frappe.throw("Việc ngoài phạm vi của bạn.", frappe.PermissionError)
		hs = cc.toi()
		if hs and v.nv_xong and hs.nhan_vien == v.nv_xong and not cc.la_ke_toan_gd():
			frappe.throw("Không tự chấm việc của chính mình.", frappe.PermissionError)
		bg = cc._bay_gio()
		gt = {"nguoi_cham": frappe.session.user, "luc_xet": bg, "nhan_xet": _chu(nhan_xet, 200)}
		if xet is not None and xet != "":
			if v.trang_thai != KHONG:
				frappe.throw("Chỉ xét lý do của việc Không làm được.")
			if xet not in (CHAP_NHAN, KHONG_CHAP_NHAN):
				frappe.throw("Chọn Chấp nhận hoặc Không chấp nhận.")
			gt.update({"xet": xet, "nguoi_xet": frappe.session.user})
		else:
			if v.trang_thai not in (XONG, XONG_MUON):
				frappe.throw("Chỉ chấm điểm việc đã xong.")
			try:
				d = int(diem)
			except (TypeError, ValueError):
				d = -1
			if d not in [x for x, _t in DIEM_CHAM]:
				frappe.throw("Chọn điểm 10, 8, 5 hoặc 0.")
			gt["diem_qly"] = d
		doc = frappe.get_doc(DT, v.name)
		doc.update(gt)
		doc.ban_luu = int(doc.ban_luu or 0) + 1
		doc.flags.vgb_cv = True
		doc.save(ignore_permissions=True)
		return chi_tiet(v.name)
	finally:
		_mo(k)


def lam_diem_thang(thang, bo_phan=None, pv=None, chi_lich=None, bay_gio=None):
	cc = _cc()
	bg = _luc(bay_gio) or cc._bay_gio()
	tu, den = tom_tat_thang(thang)
	if not tu:
		frappe.throw("Tháng không đúng.")
	pv = pv or (True, set(), set())
	loc = {"ngay": ["between", [tu, den]]}
	if chi_lich is not None:
		loc["lich_ca"] = ["in", list(chi_lich) or [""]]
	ds = _loc_pham_vi(frappe.get_all(DT, filters=loc, fields=F_VIEC, limit_page_length=0), pv, chi_lich)
	tv, trong = _thanh_vien(ds, chi_lich, pv)
	cv = cai_dat()
	tong = diem_thang(ds, tv, bg, cv["cai_dat"]["muc_dat"], trong)
	nv = frappe.get_all("Employee", filters={"name": ["in", list(tong) or [""]]}, fields=["name", "employee_name", "department"],
		limit_page_length=0)
	from vagabond.onboard import _ten_bp
	nguoi = []
	for e in nv:
		if not khop_loc(bo_phan, e.department):
			continue
		x = tong[e.name]
		nguoi.append({"nhan_vien": e.name, "ho_ten": e.employee_name, "bo_phan": e.department or "", "ten_bo_phan": _ten_bp(e.department),
			"so": x["so"], "tb": x["tb"], "vi_pham": x["vi_pham"], "tien": x["tien"], "muon_khong": x["muon_khong"], "dat": x["dat"]})
	nguoi.sort(key=lambda x: (-(x["tb"] if x["tb"] is not None else 99), x["ho_ten"]))
	return {"thang": thang, "muc_dat": cv["cai_dat"]["muc_dat"], "nguoi": nguoi}


@frappe.whitelist()
def diem_hoan_thanh(thang=None, bo_phan=None, ket_qua=None):
	cc = _cc()
	pv = _pham_vi()
	hn = cc._hom_nay()
	thang = thang if re.match(r"^\d{4}-\d{2}$", str(thang or "")) else str(hn)[:7]
	kq = lam_diem_thang(thang, None, pv)
	# Chip Bộ phận lấy từ mọi người trong phạm vi (trước khi lọc), để chọn một bộ phận rồi vẫn đổi được.
	ds_bp = sorted({(x["bo_phan"], x["ten_bo_phan"]) for x in kq["nguoi"] if x["bo_phan"]}, key=lambda x: x[1])
	if bo_phan:
		kq["nguoi"] = [x for x in kq["nguoi"] if khop_loc(bo_phan, x["bo_phan"])]
	dem = {"": len(kq["nguoi"]), "duoi": len([x for x in kq["nguoi"] if not x["dat"]]), "dat": len([x for x in kq["nguoi"] if x["dat"]])}
	if ket_qua == "duoi":
		kq["nguoi"] = [x for x in kq["nguoi"] if not x["dat"]]
	elif ket_qua == "dat":
		kq["nguoi"] = [x for x in kq["nguoi"] if x["dat"]]
	thang_ds = []
	d = hn.replace(day=1)
	for _i in range(3):
		thang_ds.append({"k": str(d)[:7], "t": "Tháng %d" % d.month})
		d = (d - datetime.timedelta(days=1)).replace(day=1)
	kq.update({"dem": dem, "ds_bo_phan": [{"ma": a, "ten": b} for a, b in ds_bp], "ds_thang": thang_ds})
	return kq


@frappe.whitelist()
def xuat_diem(thang=None, bo_phan=None):
	cc = _cc()
	pv = _pham_vi()
	thang = thang if re.match(r"^\d{4}-\d{2}$", str(thang or "")) else str(cc._hom_nay())[:7]
	kq = lam_diem_thang(thang, bo_phan, pv)
	dong = [["Nhân viên", "Bộ phận", "Số việc tính điểm", "Điểm trung bình (thang 10)", "Số lần muộn, không xong",
		"Số vi phạm", "Tiền vi phạm (trừ vào thưởng, KPI)", "Kết quả"]]
	for x in kq["nguoi"]:
		dong.append([x["ho_ten"], x["ten_bo_phan"], x["so"], x["tb"] if x["tb"] is not None else "", x["muon_khong"], x["vi_pham"], x["tien"],
			"Đạt" if x["dat"] else "Dưới mức %s" % kq["muc_dat"]])
	dong.append([])
	dong.append(["Mức yêu cầu %s điểm. Vi phạm dùng để trừ vào thưởng hoặc KPI, không trừ lương." % kq["muc_dat"]])
	from frappe.utils.xlsxutils import make_xlsx
	import base64
	x = make_xlsx(dong, "Diem viec %s" % thang)
	return {"ten": "diem-hoan-thanh-viec-%s.xlsx" % thang, "tep": base64.b64encode(x.getvalue()).decode()}


@frappe.whitelist(methods=["POST"])
def dua_vao_danh_gia(thang=None, bo_phan=None):
	"""Báo nhóm Nhân sự những người dưới mức điểm tháng để xem xét theo quy định công ty. Một tháng,
	một danh sách người báo một lần (khoá tin)."""
	cc = _cc()
	pv = _pham_vi()
	thang = thang if re.match(r"^\d{4}-\d{2}$", str(thang or "")) else str(cc._hom_nay())[:7]
	kq = lam_diem_thang(thang, bo_phan, pv)
	duoi = [x for x in kq["nguoi"] if not x["dat"]]
	if not duoi:
		frappe.throw("Không có ai dưới mức trong tháng này.")
	from vagabond import kenh_zalo
	from vagabond.bao_cham_cong import chuong_theo_nguoi
	from frappe.utils import get_url

	def dong(ds):
		return ["%s (%s): %s điểm, %d việc, %d lần muộn hoặc không xong" % (x["ho_ten"], x["ten_bo_phan"], x["tb"], x["so"], x["muon_khong"]) for x in ds]
	khoa = "viec-danh-gia:%s:%s" % (thang, hashlib.sha1(",".join(sorted(x["nhan_vien"] for x in duoi)).encode()).hexdigest()[:12])
	ten = kenh_zalo.bao_hoac_ghi_loi("viec", "tuyen_dung", "Điểm hoàn thành việc dưới mức %s, tháng %s" % (kq["muc_dat"], thang[5:] + "/" + thang[:4]),
		dong(duoi), link=get_url("/bep/diem-viec"), khoa=khoa, ma_tin="ns_viec_danh_gia",
		chuong_rieng=lambda: chuong_theo_nguoi(cc._cd(), duoi, None, lambda rs: {"dong": dong(rs)}))
	return {"so": len(duoi), "da_gui": 1 if ten else 0}


# ---------- cấu hình

def _kiem_sua():
	if not _cc().la_cai_dat_ns():
		frappe.throw("Cài đặt công việc chỉ mở cho Kế toán, giám đốc và người có vai Cài đặt nhân sự.", frappe.PermissionError)


@frappe.whitelist()
def cai_dat_xem():
	"""Cài đặt công việc: công tắc chung, các cấu hình, mẫu, cùng danh mục để chọn bằng ô có tìm."""
	_kiem_sua()
	cc = _cc()
	cd = cc._cd()
	from vagabond import viec_he_thong
	from vagabond.moi_nhan_vien import CHUC_VU
	from vagabond.onboard import _ten_bp
	nv = frappe.get_all("Employee", filters={"status": "Active"}, fields=["name", "employee_name", "department"], order_by="employee_name asc",
		limit_page_length=0)
	return {"cv": cai_dat(), "ban": _ban(),
		"chon": {"ca": [{"ma": c["ma"], "ten": c["ten"], "phu": "%s - %s" % (c.get("vao") or "", c.get("ra") or "")} for c in cd["ca"] if c.get("hoat_dong", 1)],
			"diem": [{"ma": d["ma"], "ten": d["ten"]} for d in cd["diem"] if d.get("hoat_dong")],
			"bo_phan": [{"ma": b, "ten": _ten_bp(b)} for b in frappe.get_all("Department", filters={"disabled": 0, "is_group": 0}, pluck="name",
				order_by="name asc", limit_page_length=0)],
			"chuc_vu": [{"ma": k, "ten": t} for k, t in CHUC_VU],
			"nhan_vien": [{"ma": e.name, "ten": e.employee_name, "phu": _ten_bp(e.department) if e.department else ""} for e in nv]},
		"doi_tuong": [{"k": k, "t": t} for k, t in DOI_TUONG], "lap": [{"k": k, "t": t} for k, t in LAP], "hom_nay": str(cc._hom_nay()),
		"viec_ht": viec_he_thong.danh_muc()}


@frappe.whitelist(methods=["POST"])
def cai_dat_luu(du_lieu=None, ban=None):
	_kiem_sua()
	if isinstance(du_lieu, str):
		du_lieu = json.loads(du_lieu or "{}")
	if not frappe.db.sql("select get_lock('vgb_cai_dat_cong_viec', 10)")[0][0]:
		frappe.throw("Đang có người lưu cài đặt công việc. Đợi vài giây rồi bấm lại.")
	try:
		if ban is not None and str(ban) != "" and int(ban) != _ban():
			frappe.throw("Cài đặt công việc vừa được người khác lưu. Mở lại màn rồi sửa tiếp.")
		cu = _tho()
		cc = _cc()
		loi, moi = kiem_khoi(du_lieu or {}, cu, _danh_muc(), str(cc._hom_nay()), str(cc._bay_gio())[:19])
		if loi:
			frappe.throw(loi)
		frappe.db.set_single_value(cc.DT_CD, {"cong_viec": json.dumps(moi, ensure_ascii=False), "ban_cong_viec": _ban() + 1})
		thoi = _thoi_giao(viec_bi_bo(lay_cai_dat(cu), lay_cai_dat(moi)))
		x = cai_dat_xem()
		x["thoi_giao"] = thoi
		return x
	finally:
		frappe.db.sql("select release_lock('vgb_cai_dat_cong_viec')")


def _thoi_giao(cap, chi_ma=None):
	"""Cấu hình bị xoá, tắt, hay việc bị bỏ: việc Chưa làm từ hôm nay của các cặp đó thôi giao (xoá
	dòng, khoá từng dòng và đọc lại trạng thái SAU khoá). Việc đã đánh dấu giữ nguyên làm lịch sử."""
	if not cap:
		return 0
	hn = _cc()._hom_nay()
	n = 0
	for q_ma in sorted({q for q, _v in cap}):
		v_ma = [v for q, v in cap if q == q_ma]
		loc = {"cau_hinh": q_ma, "ma_viec": ["in", v_ma], "ngay": [">=", hn], "trang_thai": CHUA}
		if chi_ma is not None:
			loc["name"] = ["in", list(chi_ma) or [""]]
		for ma in frappe.get_all(DT, filters=loc, pluck="name", limit_page_length=0):
			r = frappe.db.sql("select trang_thai from `tab%s` where name=%%s for update" % DT, (ma,))
			if r and r[0][0] == CHUA:
				frappe.delete_doc(DT, ma, ignore_permissions=True, force=True)
				n += 1
	return n


# ---------- việc nền

def dung_hang_ngay(chi_ma=None, bay_gio=None):
	"""03:40 mỗi ngày: dựng việc cho dòng lịch hôm qua và hôm nay (người không mở app vẫn có việc
	Quá hạn để tính điểm). chi_ma: ca bench truyền đúng các dòng lịch của ca."""
	cc = _cc()
	bg = _luc(bay_gio) or cc._bay_gio()
	hn = bg.date()
	dong = cc.dong_lich({"ngay": ["between", [hn - datetime.timedelta(days=1), hn]], "trang_thai": cc.DA_GUI}, chi_ma)
	return dam_bao(dong)


def xoa_video_cu(chi_ma=None, bay_gio=None):
	"""Hằng ngày: xoá video bằng chứng quá số ngày giữ (mặc định 30). Ảnh giữ theo hạn ảnh chấm công."""
	cc = _cc()
	bg = _luc(bay_gio) or cc._bay_gio()
	cv = cai_dat()
	moc = bg - datetime.timedelta(days=int(cv["cai_dat"]["giu_video_ngay"]))
	moc_anh = bg - datetime.timedelta(days=int(cc._cd()["giu_anh_thang"]) * 30)
	da = []
	for loai, m in (("video", moc), ("anh", moc_anh)):
		loc = {"loai_tep": loai, "tep": ["is", "set"], "luc_xong": ["<", m]}
		if chi_ma is not None:
			loc["name"] = ["in", list(chi_ma) or [""]]
		for r in frappe.get_all(DT, filters=loc, fields=["name"], limit_page_length=500):
			try:
				for f in frappe.get_all("File", filters={"attached_to_doctype": DT, "attached_to_name": r.name}, pluck="name"):
					frappe.delete_doc("File", f, ignore_permissions=True, force=True)
				frappe.db.set_value(DT, r.name, {"tep": None, "loai_tep": None}, update_modified=False)
				da.append(r.name)
			except Exception:
				frappe.log_error(frappe.get_traceback(), "cong_viec: xoa tep %s" % r.name)
	return da


def can_nhac(v, bay_gio):
	"""THUẦN: việc này tới lúc nhắc trước hạn chưa (chưa làm, chưa nhắc, trong khoảng nhắc)."""
	if (v.get("trang_thai") or CHUA) != CHUA or v.get("nhac") or not v.get("nhac_phut"):
		return False
	han = _luc(v.get("han_den"))
	bay_gio = _luc(bay_gio)
	return bool(han and han - datetime.timedelta(minutes=int(v["nhac_phut"])) <= bay_gio < han)


def cau_nhac(ds, bay_gio):
	"""THUẦN (v802): (câu việc, chữ trước đường dẫn, chữ hạn) cho tin Việc cần làm của một nhóm việc
	cùng điểm, ca, hạn. ds: [{ten_viec, ho_ten, cach, han_den}], ho_ten là người phải làm theo lịch hiện
	tại (rỗng với việc chung). Hạn là hạn của việc giao, nên luôn có căn cứ."""
	from vagabond import nhac_viec

	ds = list(ds or [])
	han = min((_luc(v.get("han_den")) for v in ds if _luc(v.get("han_den"))), default=None)
	if len(ds) == 1:
		v = ds[0]
		if v.get("cach") == "chung" or not v.get("ho_ten"):
			cau = "một người trong ca làm xong việc %s và bấm Đã xong trên app" % v.get("ten_viec")
		else:
			cau = "%s làm xong việc %s và bấm Đã xong trên app" % (v.get("ho_ten"), v.get("ten_viec"))
		mo = "Mở việc để đánh dấu"
	else:
		ten = [("%s (%s)" % (v.get("ten_viec"), v.get("ho_ten"))) if v.get("ho_ten") and v.get("cach") != "chung"
			else v.get("ten_viec") for v in ds]
		cau = "làm xong %d việc của ca và bấm Đã xong trên app: %s" % (len(ds), nhac_viec.ke_ten(ten, 6))
		mo = "Mở danh sách việc để đánh dấu"
	return cau[:1].upper() + cau[1:], mo, nhac_viec.chu_han(han, _luc(bay_gio))


def _ten_diem(diem):
	try:
		return {d["ma"]: d["ten"] for d in _cc()._cd()["diem"]}.get(diem or "", diem or "")
	except Exception:
		return diem or ""


def _soan_nhac(ds, bg):
	"""Tin Việc cần làm cho một lô việc (cùng điểm, ca, hạn): (nội dung, đường dẫn)."""
	from vagabond import nhac_viec
	v0 = ds[0]
	noi = ", ".join(x for x in (_ten_diem(v0.get("diem")), v0.get("ten_ca") or "") if x)
	cau, mo, han_chu = cau_nhac(ds, bg)
	link = nhac_viec.link("cv", [v.get("name") for v in ds])
	ten_dau = len(ds) == 1 and v0.get("cach") != "chung" and bool(v0.get("ho_ten"))
	return nhac_viec.soan(noi, cau, mo, link, han_chu, giu_hoa=ten_dau), link


def _nguoi_hien_tai(ds):
	"""Người phải làm từng việc theo lịch hiện tại (Codex #690: ca huỷ, nghỉ đã duyệt thì không ai;
	Làm thay, Đổi ca thì người mới). Trả {tên việc: "Họ tên, Họ tên"}; việc không còn ai thì vắng."""
	tv, _trong_nv = _thanh_vien(ds)
	moi = sorted({n for v in ds for n in tv.get(v.name) or []})
	ten_nv = {e.name: e.employee_name for e in frappe.get_all("Employee", filters={"name": ["in", moi or [""]]},
		fields=["name", "employee_name"], limit_page_length=0)}
	return {v.name: ", ".join(ten_nv.get(n, n) for n in tv[v.name]) for v in ds if tv.get(v.name)}


def nhac_truoc_han(chi_ma=None, bay_gio=None):
	"""5 phút một lần: việc sắp tới hạn mà chưa làm thì nhắc qua Zalo, mỗi việc một lần.
	Đánh dấu trên dòng việc SAU khi khoá dòng; tin không vào sổ (có nhóm nhận) thì gỡ dấu.

	v802 (anh Việt 13/12/2026): tin theo mẫu Việc cần làm (ở đâu, trước mấy giờ, ai làm việc gì),
	đường dẫn mở đúng tập việc đã nhắc trên màn Việc được nhắc (không còn về màn Chấm công chung).
	Một tin tối đa 8 việc (ô nguon 140 ký tự). Trước khi gửi (kể cả sau giờ im, gửi lại sau lỗi) máy
	đọc lại và soạn lại chỉ với việc còn Chưa làm, đúng người hiện tại (soan_lai_nhac)."""
	from vagabond import nhac_viec
	cc = _cc()
	bg = _luc(bay_gio) or cc._bay_gio()
	loc = {"trang_thai": CHUA, "nhac": 0, "nhac_phut": [">", 0], "han_den": ["between", [bg, bg + datetime.timedelta(minutes=31)]]}
	if chi_ma is not None:
		loc["name"] = ["in", list(chi_ma) or [""]]
	nhom = {}
	ung = [v for v in frappe.get_all(DT, filters=loc, fields=F_VIEC, limit_page_length=500) if can_nhac(v, bg)]
	ai = _nguoi_hien_tai(ung)
	for v in ung:
		if not ai.get(v.name):
			continue
		v["ho_ten"] = ai[v.name] if v.cach != "chung" else ""
		r = frappe.db.sql("select trang_thai, nhac from `tab%s` where name=%%s for update" % DT, (v.name,))
		if not r or r[0][0] != CHUA or r[0][1]:
			continue
		frappe.db.sql("update `tab%s` set nhac=1 where name=%%s" % DT, (v.name,))
		nhom.setdefault((v.diem or "", v.ten_ca or "", str(v.han_den)[:16]), []).append(v)
	if not nhom:
		return {"nhac": 0}
	from vagabond import kenh_zalo
	from vagabond.bao_cham_cong import chuong_theo_nguoi
	tv = _thanh_vien(ung)[0]

	def soan_rieng(rs):
		nd, lk = _soan_nhac(rs, bg)
		return {"noi_dung": nd, "link": lk}
	n = 0
	for (diem, ten_ca, han), tat_ca in sorted(nhom.items()):
		for ds in nhac_viec.chia_lo(sorted(tat_ca, key=lambda x: x.name)):
			noi_dung, link = _soan_nhac(ds, bg)
			ma = [v.name for v in ds]
			ten = kenh_zalo.bao_hoac_ghi_loi("viec", "tuyen_dung", "Việc sắp tới hạn %s, %s" % (han[11:16], ten_ca), [],
				link=link, khoa=nhac_viec.khoa("cv", "truoc_han", ma, han), ma_tin="ns_viec_nhac", kiem="viec_chua_xong",
				nguon=nhac_viec.ghep_nguon(ma), noi_dung=noi_dung,
				chuong_rieng=lambda ds=ds: chuong_theo_nguoi(cc._cd(), ds, soan_rieng, soan_rieng, lambda v: tv.get(v.name) or []))
			if not ten and kenh_zalo.co_nhom_nhan("viec", "tuyen_dung", "ns_viec_nhac"):
				for v in ds:
					frappe.db.sql("update `tab%s` set nhac=0 where name=%%s" % DT, (v.name,))
				continue
			n += len(ds)
	return {"nhac": n}


def _con_mo(nguon, bg):
	ma = [x for x in str(nguon or "").split(",") if x]
	if not ma:
		return []
	return frappe.get_all(DT, filters={"name": ["in", ma], "trang_thai": CHUA, "han_den": [">", bg]}, fields=F_VIEC,
		order_by="name asc", limit_page_length=0)


def soan_lai_nhac(nguon):
	"""Cho kênh Zalo (SOAN_LAI "viec_chua_xong"), ngay trước khi gửi: soạn lại tin chỉ với việc còn
	Chưa làm, chưa quá hạn và còn người phải làm theo lịch hiện tại. Không còn việc nào: None (tin
	đã bị bỏ ở bước kiểm lại)."""
	bg = _cc()._bay_gio()
	ds = _con_phai_nhac(nguon, bg)
	if not ds:
		return None
	return _soan_nhac(ds, bg)[0]


def _con_phai_nhac(nguon, bg):
	"""MỘT nguồn cho kiểm lại (con_viec_chua_xong) và soạn lại (soan_lai_nhac), Codex #755: việc còn
	Chưa làm, chưa quá hạn VÀ còn người phải làm theo lịch hiện tại (ca huỷ, nghỉ duyệt thì bỏ)."""
	ds = _con_mo(nguon, bg)
	ai = _nguoi_hien_tai(ds) if ds else {}
	ds = [v for v in ds if ai.get(v.name)]
	for v in ds:
		v["ho_ten"] = ai[v.name] if v.cach != "chung" else ""
	return ds


def ca_dang_lam(ngay, han_den, bay_gio):
	"""THUẦN (v802, Codex #755): việc thuộc ca đang thao tác trên màn Chấm công: ca hôm nay, hoặc ca
	qua đêm bắt đầu hôm qua mà hạn việc rơi vào hôm nay (việc mang ngày bắt đầu ca)."""
	bg = _luc(bay_gio)
	if not bg or not ngay:
		return False
	d = _ngay(ngay)
	if str(d) == str(bg.date()):
		return True
	han = _luc(han_den)
	return str(d) == str(bg.date() - datetime.timedelta(days=1)) and bool(han) and han.date() == bg.date()


def tap_nhac(ma, bay_gio=None):
	"""Màn Việc được nhắc, loại cv: việc trong tập mà người đang mở được xem, trạng thái hiện tại.
	Được xem: đang là người phải làm theo lịch hiện tại, là người đã bấm Đã xong/Không làm được, hoặc
	là quản lý có việc trong phạm vi (cùng luật màn Công việc). Mở link chỉ để đọc."""
	cc = _cc()
	bg = _luc(bay_gio) or cc._bay_gio()
	ds = frappe.get_all(DT, filters={"name": ["in", list(ma) or [""]]}, fields=F_VIEC, limit_page_length=0)
	hs = _hs()
	nv = hs.nhan_vien if hs else None
	trong_pv = set()
	if ds and cc.la_quan_ly():
		trong_pv = {v.name for v in _loc_pham_vi(ds, cc.quan_ly_cua())}
	tv, _trong_nv = _thanh_vien(ds)
	ten_diem = {}
	try:
		ten_diem = {d["ma"]: d["ten"] for d in cc._cd()["diem"]}
	except Exception:
		pass
	ra = []
	for v in sorted(ds, key=lambda x: (str(x.han_den or ""), x.name)):
		cua_toi = bool(nv and nv in (tv.get(v.name) or []))
		minh_lam = bool(nv and v.nv_xong == nv)
		if not (cua_toi or minh_lam or v.name in trong_pv):
			continue
		x = _cho_man_ql(v, bg, tv)
		if cua_toi and v.trang_thai == CHUA and ca_dang_lam(v.ngay, v.han_den, bg):
			mo = "cham_cong"
		elif v.name in trong_pv:
			mo = "cv_ct"
		else:
			mo = ""
		ra.append({"ma": v.name, "ten": v.ten_viec, "phu": "%s · %s · Hạn %s" % (x["ai"] or (v.ten_ca or "Ca"), v.ten_ca or "Ca", x["han"])
			if v.cach != "chung" else "%s · Hạn %s" % (x["ai"], x["han"]),
			"nhom": ten_diem.get(v.diem or "", v.diem or ""), "k": x["k"], "chu": x["chu"], "mau": x["mau"], "mo": mo,
			"ngay": str(v.ngay), "ly_do": v.ly_do or "", "nguoi_xong": v.ho_ten_xong or ""})
	return {"dong": ra, "an": len(ma) - len(ra), "mo_rong": {"khoa": "NSCV" if trong_pv else "NSCC",
		"chu": "Mọi việc hôm nay" if trong_pv else "Chấm công của tôi"}}


def con_viec_chua_xong(nguon):
	"""Cho kênh Zalo (DIEU_KIEN "viec_chua_xong"): tin nhắc còn việc nào chưa làm, chưa quá hạn và còn
	người phải làm theo lịch hiện tại không (v802, Codex #755: ca huỷ hết người trước giờ gửi thì bỏ tin)."""
	return bool(_con_phai_nhac(nguon, _cc()._bay_gio()))
