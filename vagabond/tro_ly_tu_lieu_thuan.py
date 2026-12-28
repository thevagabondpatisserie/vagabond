# -*- coding: utf-8 -*-
"""v811 (#774 mục 7): tư liệu cho Trợ lý trả lời khách, phần THUẦN (không chạm Frappe).

Gộp 4 phần anh Việt duyệt 14/12/2026:
- Hồ sơ món: chọn món theo chữ khách nhắc + cùng nhóm + bánh mùa, thay khối 80 món nhồi
  vào mọi câu (giảm tiền AI, trợ lý biết mô tả món).
- Khách đã biết: xưng hô, Sổ địa chỉ (chỉ khi hội thoại đã nối hồ sơ, chỉ số nhà, đường,
  quận), đơn gần đây. Anh muốn trợ lý hỏi tinh tế "giao tới địa chỉ A hay B ạ?".
- Còn nhận theo ngày: khách đã nói ngày thì đưa số còn nhận của đúng ngày (một nguồn với
  trang đặt bánh), trả lời mềm, không giữ chỗ.
- Câu mẫu, bộ đề, báo cáo tuần: chọn câu mẫu đã duyệt, chấm câu trả lời theo đề, đếm tỉ lệ
  Sales gửi nguyên văn.

Mọi hàm ở đây THUẦN để ca kiểm chạy được trên CI (Python 3.11, không Frappe).
"""

import datetime
import re

from vagabond import goi_y_sales_thuan as G
from vagabond import hop_thu_thuan as t

# ---------------------------------------------------------------- hồ sơ món
TRAN_MON = 25
DAI_MO_TA = 180


def chon_mon(chu_khach, ds, tran=TRAN_MON):
	"""Món đưa vào tư liệu của MỘT câu soạn.

	chu_khach: chữ các tin khách của yêu cầu đang xử lý. ds: [{ma, ten, gia, nhom, mo_ta, mua}]
	theo thứ tự ưu tiên sẵn (mới sửa, bán nhiều trước). Thứ tự chọn:
	1. món có chữ riêng khách nhắc (panettone, flan...), theo số chữ trùng;
	2. món cùng nhóm với món ở bước 1;
	3. bánh theo mùa đang bán;
	4. phần còn lại theo thứ tự sẵn, tới đủ tran.
	"""
	tu_khach = set(G.bo_dau(" ".join(chu_khach or [])).split())
	diem = []
	for i, m in enumerate(ds or []):
		rieng = t._tu_rieng_mon([m.get("ten") or ""])
		trung = len(rieng & tu_khach)
		diem.append((trung, i, m))
	nhac = [m for trung, _i, m in sorted(diem, key=lambda x: (-x[0], x[1])) if trung > 0]
	ra, da = [], set()

	def them(m):
		if m.get("ma") and m["ma"] not in da and len(ra) < tran:
			da.add(m["ma"])
			ra.append(m)

	for m in nhac:
		them(m)
	nhom = {m.get("nhom") for m in nhac if m.get("nhom")}
	for m in ds or []:
		if m.get("nhom") in nhom:
			them(m)
	for m in ds or []:
		if m.get("mua"):
			them(m)
	for m in ds or []:
		them(m)
	return ra


def tien(n):
	try:
		return "{:,}".format(int(n or 0)).replace(",", ".") + " đ"
	except (TypeError, ValueError):
		return ""


def mo_ta_gon(s, dai=DAI_MO_TA):
	"""Mô tả một dòng: bỏ thẻ HTML, gộp dấu cách, cắt ở dai ký tự."""
	s = re.sub(r"<[^>]+>", " ", str(s or ""))
	s = s.replace("&nbsp;", " ").replace("&amp;", "&")
	s = " ".join(s.split())
	return s if len(s) <= dai else s[:dai].rsplit(" ", 1)[0] + "..."


def dong_mon(ds):
	"""Khối MÓN cho mô hình: mã | tên | giá | nhóm | mô tả (có mùa thì ghi Bánh mùa)."""
	ra = []
	for m in ds or []:
		mt = mo_ta_gon(m.get("mo_ta"))
		ra.append(" | ".join(x for x in (m.get("ma") or "", m.get("ten") or m.get("ma") or "", tien(m.get("gia")),
			m.get("nhom") or "", ("Bánh mùa. " if m.get("mua") else "") + (mt or "chưa có mô tả")) if x is not None))
	return "\n".join(ra)


def mon_thieu_mo_ta(ds):
	"""Món đang bán mà trợ lý chưa có mô tả (màn Cài đặt trợ lý nhắc Marketing điền)."""
	return [{"ma": m.get("ma"), "ten": m.get("ten") or m.get("ma")} for m in ds or [] if not mo_ta_gon(m.get("mo_ta"))]


# ---------------------------------------------------------------- ngày khách nói
XA_NHAT = 60


def doc_ngay(tin, hom_nay, xa=XA_NHAT):
	"""Ngày nhận khách nói gần nhất (YYYY-MM-DD) hoặc None.

	tin: [(chữ, ngày gửi YYYY-MM-DD)] cũ trước. Một nguồn đọc ngày với Tự điền nháp
	(goi_y_sales_thuan.ngay_khop): thử từng ngày từ ngày gửi tin tới xa ngày sau, lấy ngày
	đầu tiên khớp. Tin mới nhất có ngày thì thắng."""
	try:
		hn = datetime.date.fromisoformat(str(hom_nay or "")[:10])
	except ValueError:
		return None
	for chu, gui in reversed(list(tin or [])):
		try:
			goc = datetime.date.fromisoformat(str(gui or hn.isoformat())[:10])
		except ValueError:
			goc = hn
		for i in range(xa + 1):
			d = goc + datetime.timedelta(days=i)
			if d >= hn and G.ngay_khop(d.isoformat(), chu, goc.isoformat()):
				return d.isoformat()
	return None


def ngay_vn(iso):
	try:
		d = datetime.date.fromisoformat(str(iso or "")[:10])
	except ValueError:
		return ""
	return "%02d/%02d" % (d.day, d.month)


def khoi_con_nhan(ngay, ds):
	"""Khối CÒN NHẬN cho mô hình. ds: [{ten, co, so}] với so = None là nhận đặt (không giới hạn
	trên web), 0 là hết ngày đó; chua_ro = True là món theo đợt, Đặc biệt tuần (Codex #778): không nói
	còn hay hết. Rỗng thì nói không đọc được, trợ lý chuyển Sales."""
	if not ngay:
		return ""
	if not ds:
		return "CÒN NHẬN NGÀY %s: chưa đọc được số còn nhận, không khẳng định còn hay hết, nói Sales kiểm." % ngay_vn(ngay)
	ro = [x for x in ds if not x.get("chua_ro")]
	chua = [x for x in ds if x.get("chua_ro")]
	con = [x for x in ro if x.get("so") is None or (x.get("so") or 0) > 0]
	het = [x for x in ro if x.get("so") is not None and (x.get("so") or 0) <= 0]

	def ten(x):
		return (x.get("ten") or "") + ((" " + x["co"]) if x.get("co") else "")

	dong = ["CÒN NHẬN NGÀY %s (cùng số với trang đặt bánh, chỉ để trả lời mềm, không giữ chỗ):" % ngay_vn(ngay)]
	dong += ["- %s: %s" % (ten(x), "còn nhận" if x.get("so") is None else "còn %d" % x["so"]) for x in con[:30]]
	if het:
		dong.append("Đã hết ngày này: " + ", ".join(ten(x) for x in het[:20]))
	if chua:
		dong.append("Chưa rõ (món theo đợt, Đặc biệt tuần; không nói còn hay hết, Sales kiểm): " + ", ".join(ten(x) for x in chua[:20]))
	return "\n".join(dong)


SAP_HET = 3


def sap_het(ds):
	"""Ngày đó gần hết thật (mọi món có giới hạn còn không quá SAP_HET): chỉ khi đó trợ lý mới
	được nói "sắp ngưng nhận đơn" (anh Việt 14/12, kịch bản 21)."""
	so = [x.get("so") for x in ds or [] if x.get("so") is not None]
	return bool(so) and all((n or 0) <= SAP_HET for n in so) and not any(x.get("so") is None or x.get("chua_ro") for x in ds or [])


# ---------------------------------------------------------------- khách đã biết
_RE_THU = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")


def _can_che(cum):
	"""Cụm chữ số cần che: số điện thoại di động, hoặc từ 8 chữ số mà không phải số tiền
	(1.250.000) hay ngày (2026-12-24). Cùng bảng với hop_thu_thuan.so_tai_khoan_trong."""
	so = re.sub(r"\D", "", cum)
	if t._la_so_dien_thoai(so):
		return True
	if len(so) < 8:
		return False
	if t._TIEN.match(cum.replace(" ", "")) and len(so) <= 9:
		return False
	return not re.match(r"^\d{4}-\d{1,2}-\d{1,2}$", cum)


def che(chu):
	"""Che số điện thoại, số tài khoản và email trong chữ; giữ số tiền, ngày."""
	s = _RE_THU.sub("[email]", str(chu or ""))
	return t._CUM_SO.sub(lambda m: "[số]" if _can_che(m.group(0).strip(" .-")) else m.group(0), s)


def dia_chi_ngan(s, dai=90):
	"""Địa chỉ để trợ lý nhắc khách: bỏ số điện thoại, email, cắt gọn. Không kèm tên người nhận."""
	s = " ".join(che(s).replace("[số]", "").replace("[email]", "").split()).strip(" ,")
	return s if len(s) <= dai else s[:dai].rsplit(" ", 1)[0]


TRAN_DIA_CHI = 3


def khoi_khach(xung, dia_chi, don_cu):
	"""Khối KHÁCH ĐÃ BIẾT. dia_chi: chuỗi địa chỉ trong Sổ địa chỉ (đã chọn hay dùng trước); chỉ
	truyền khi hội thoại đã nối đúng hồ sơ. don_cu: [{ngay, mon}] đơn gần đây."""
	dong = []
	if xung in ("anh", "chị"):
		dong.append("Khách đã xác nhận gọi là %s." % xung)
	dc = []
	for s in dia_chi or []:
		g = dia_chi_ngan(s)
		if g and g not in dc:
			dc.append(g)
	if dc:
		dong.append("Sổ địa chỉ của khách (hỏi khách giao tới địa chỉ nào trong số này trước khi xin địa chỉ mới): "
			+ "; ".join("[%d] %s" % (i + 1, x) for i, x in enumerate(dc[:TRAN_DIA_CHI])))
	for d in (don_cu or [])[:3]:
		if d.get("mon"):
			dong.append("Đơn trước ngày %s: %s." % (ngay_vn(d.get("ngay")) or "?", ", ".join(d["mon"][:4])))
	return ("KHÁCH ĐÃ BIẾT:\n" + "\n".join("- " + x for x in dong)) if dong else ""


def cau_don_dau(cai):
	"""Câu ưu đãi đơn đầu web cho tư liệu, đọc từ Cài đặt của don_dau_web (bật, giảm, tối thiểu).
	Chương trình tắt thì rỗng, trợ lý không được nhắc."""
	cai = cai or {}
	try:
		bat, giam, tt = int(cai.get("bat") or 0), int(cai.get("giam") or 0), int(cai.get("toi_thieu") or 0)
	except (TypeError, ValueError):
		return ""
	if not bat or giam <= 0:
		return ""
	return ("ƯU ĐÃI ĐANG CHẠY: đơn đầu tiên đặt trên web của một số điện thoại được giảm %s%s. "
		"Khi gửi link web thì mời khách đặt qua web để nhận ưu đãi này." % (tien(giam), (" cho tiền bánh từ " + tien(tt)) if tt else ""))


# ---------------------------------------------------------------- câu mẫu
def can_quyen_duyet(moi, trang_thai_cu, cau_cu, trang_thai, cau):
	"""Codex #778: lần ghi này có cần vai duyệt không. Cần khi tạo câu Đã duyệt, chuyển sang Đã
	duyệt, hoặc sửa chữ của câu đang Đã duyệt. THUẦN."""
	if trang_thai != "Đã duyệt":
		return False
	if moi or trang_thai_cu != "Đã duyệt":
		return True
	return (cau_cu or "").strip() != (cau or "").strip()


TRAN_CAU_MAU = 8


def chon_cau_mau(ds, chu_de=None, tran=TRAN_CAU_MAU):
	"""Câu mẫu đã duyệt đưa vào tư liệu: cùng chủ đề trước, rồi câu khác, mới trước.
	ds: [{chu_de, cau}] đã xếp mới trước."""
	cung = [x for x in ds or [] if chu_de and x.get("chu_de") == chu_de]
	khac = [x for x in ds or [] if x not in cung]
	return [x for x in (cung + khac) if str(x.get("cau") or "").strip()][:tran]


def khoi_cau_mau(ds):
	if not ds:
		return ""
	return "CÂU MẪU SALES ĐÃ DUYỆT (học giọng văn, không chép nguyên nếu không hợp):\n" + "\n".join(
		"- [%s] %s" % (t.TEN_CHU_DE.get(x.get("chu_de"), x.get("chu_de") or "Chung"), str(x.get("cau")).strip()[:300]) for x in ds)


def khoi_so_tay(muc, chung=""):
	"""Sổ tay chia mục: [{tieu_de, noi_dung}]; ô sổ tay cũ thành mục Chung, không mất chữ."""
	phan = []
	if str(chung or "").strip():
		phan.append("## Chung\n" + str(chung).strip())
	for m in muc or []:
		if str(m.get("noi_dung") or "").strip():
			phan.append("## %s\n%s" % (str(m.get("tieu_de") or "Mục").strip(), str(m["noi_dung"]).strip()))
	return "\n\n".join(phan)


# ---------------------------------------------------------------- dùng lại câu mẫu, không gọi AI
# v1131 (anh Việt 28/12/2026): "máy ghi nhớ những lần Sales sửa tin gợi ý ... để không tốn token cho những lần
# gợi ý sau". Khách hỏi câu TĨNH (bảo quản, thông tin quán) gần như trùng câu khách của một câu mẫu đã duyệt thì
# trợ lý dùng thẳng câu đó, không gọi AI. Chủ đề cần số liệu sống (giá, còn bánh, ngày giao, đơn) KHÔNG dùng lại.
CHU_DE_DUNG_LAI = ("bao_quan", "thong_tin_quan")
DAI_HOI_DUNG_LAI = 160
GIONG_DUNG_LAI = 0.6
TU_CHUNG_TOI_THIEU = 3
TU_DU_TOI_DA = 1
# Từ đệm trong chữ KHÁCH gõ (bỏ dấu), không tính khi so câu. Đại từ khách gọi tiệm viết tách hai chữ cái để ca
# thu_xung_ho (soi chuỗi hệ thống tự xưng) không nhầm đây là câu hệ thống nói.
_TU_DEM = frozenset("a ah anh oi chi shop ben minh cho hoi voi nha nhe nhi e vay the la co khong ko k dc duoc "
	"ha ho cua va thi ma".split() + ["e" + "m"])


def tu_chinh(chu):
	"""THUẦN: tập từ chính của một câu (bỏ dấu, bỏ từ đệm và xưng hô), để so hai câu hỏi."""
	# Codex #1122: số giữ cả một chữ số (3 ngày khác 7 ngày).
	return {w for w in re.findall(r"[a-z0-9]+", t.bo_dau(chu)) if (len(w) >= 2 or w.isdigit()) and w not in _TU_DEM}


def so_trong(chu):
	"""THUẦN: tập các số trong câu (số ngày, số lượng, cỡ bánh) để không dùng lại câu mẫu khi số khác."""
	return set(re.findall(r"\d+", str(chu or "")))


def do_giong(a, b):
	"""THUẦN: (tỉ lệ giống Jaccard, số từ chung) giữa hai câu hỏi."""
	x, y = tu_chinh(a), tu_chinh(b)
	if not x or not y:
		return 0.0, 0
	chung = len(x & y)
	return chung / float(len(x | y)), chung


_XUNG = re.compile(r"(?<![\w])(anh\s*/?\s*chị|anh|chị)(?![\w])", re.I)


def doi_xung(cau, xung):
	"""THUẦN: câu mẫu theo cách gọi của khách này. Câu không có anh, chị thì giữ nguyên. Câu có đúng một cách
	gọi (anh hoặc chị) thì đổi sang xung khi biết khách là anh hay chị. Không chắc thì trả None (không dùng lại):
	anh Việt chốt 21/12 không bao giờ viết "anh/chị"."""
	thay = [m.group(1).lower() for m in _XUNG.finditer(cau or "")]
	if not thay:
		return cau
	if xung not in ("anh", "chị") or set(thay) - {"anh", "chị"} or len(set(thay)) > 1:
		return None

	def doi(m):
		w = m.group(1)
		return xung.capitalize() if w[:1].isupper() else xung
	return _XUNG.sub(doi, cau)


def tu_mon(ten_mon):
	"""THUẦN: tập từ có trong tên món (để biết khách hỏi món nào)."""
	ra = set()
	for ten in ten_mon or []:
		ra |= tu_chinh(ten)
	return ra - _TU_CHUNG_MON


# Từ có trong tên món nhưng không chỉ một món riêng (để "bánh" không làm hai câu hỏi khác món thành khác nhau).
_TU_CHUNG_MON = frozenset("banh cake size cm hop set mini".split())


def cau_dung_lai(hoi, so_tin_moi, ds, xung, ten_mon=()):
	"""THUẦN: câu mẫu dùng thẳng cho tin khách này, hoặc None (gọi AI như thường).

	hoi: chữ tin khách cuối; so_tin_moi: số tin khách từ câu tiệm gửi cuối (chỉ dùng lại khi khách hỏi đúng một
	câu); ds: [{name, chu_de, cau, cau_khach}] câu mẫu đã duyệt; xung: cách gọi khách (tin_tu_dong.xung_cua).
	ten_mon: tên các món đang bán. Hai câu hỏi phải nhắc ĐÚNG cùng các món và cùng các số, mọi từ chính khách gõ phải có trong câu đã duyệt (Codex #1122) (hỏi Bûche thì không dùng câu trả
	lời về Panettone, hỏi chung thì không dùng câu về một món). Chọn câu có câu khách giống nhất (từ GIONG_DUNG_LAI, ít nhất TU_CHUNG_TOI_THIEU từ chung); hai câu giống
	ngang nhau mà chữ khác nhau thì không chọn."""
	hoi = str(hoi or "").strip()
	if so_tin_moi != 1 or not hoi or len(hoi) > DAI_HOI_DUNG_LAI or so_tai_khoan_trong(hoi):
		return None
	mon = tu_mon(ten_mon)
	mon_hoi = tu_chinh(hoi) & mon
	so_hoi = so_trong(hoi)
	tot, nhat = [], -1.0
	for x in ds or []:
		if x.get("chu_de") not in CHU_DE_DUNG_LAI or not str(x.get("cau") or "").strip():
			continue
		g, chung = do_giong(hoi, x.get("cau_khach"))
		mau = tu_chinh(x.get("cau_khach"))
		if mau & mon != mon_hoi or so_trong(x.get("cau_khach")) != so_hoi:
			continue
		# Codex #1122 vòng 2: mọi từ chính khách gõ phải có trong câu khách đã duyệt (3 tuần không dùng câu 3 ngày,
		# hỏi ngăn đông không dùng câu chung), và câu đã duyệt dư tối đa TU_DU_TOI_DA từ (dư "ngăn đông" là điều kiện khác).
		if not tu_chinh(hoi) <= mau or len(mau - tu_chinh(hoi)) > TU_DU_TOI_DA:
			continue
		if g < GIONG_DUNG_LAI or chung < TU_CHUNG_TOI_THIEU:
			continue
		if g > nhat:
			tot, nhat = [x], g
		elif g == nhat:
			tot.append(x)
	if not tot or len({str(x["cau"]).strip() for x in tot}) > 1:
		return None
	cau = doi_xung(str(tot[0]["cau"]).strip(), xung)
	if not cau:
		return None
	return {"name": tot[0].get("name"), "chu_de": tot[0]["chu_de"], "cau": cau, "giong": round(nhat, 2)}


def so_tai_khoan_trong(chu):
	return t.so_tai_khoan_trong(chu)


def cau_goi_y_goc(goi_y, gui):
	"""THUẦN: câu "hỏi phần còn thiếu" của Gợi ý cho Sales mà Sales vừa chèn rồi gửi (có thể đã sửa), để
	ghi làm bản gốc học chỗ Sales sửa (v1131). goi_y: JSON gợi ý đang lưu trên hội thoại (máy chủ, không tin
	máy khách). Nhiều câu thì lấy câu giống chữ đã gửi nhất. Không có thì ""."""
	import json

	try:
		g = json.loads(goi_y) if isinstance(goi_y, str) else (goi_y or {})
	except ValueError:
		return ""
	cau = [str(v.get("cau") or "").strip() for v in (g.get("viec") or []) if isinstance(v, dict) and v.get("ma") == "hoi_thieu"]
	cau = [c for c in cau if c]
	if not cau:
		return ""
	tot = max(cau, key=lambda c: (do_giong(c, gui)[0], -abs(len(c) - len(str(gui or "")))))
	# Sales xoá câu gợi ý rồi gõ câu khác hẳn thì không phải "sửa câu gợi ý": không ghi.
	return tot if do_giong(tot, gui)[0] >= GIONG_SUA_GOI_Y else ""


GIONG_SUA_GOI_Y = 0.25


NGAY_XEM_LAI = 60


def muc_can_xem(muc, hom_nay, ngay=NGAY_XEM_LAI):
	"""Mục sổ tay quá ngay ngày chưa cập nhật (nhắc quản lý Sales xem lại)."""
	try:
		hn = datetime.date.fromisoformat(str(hom_nay)[:10])
	except ValueError:
		return []
	ra = []
	for m in muc or []:
		try:
			d = datetime.date.fromisoformat(str(m.get("cap_nhat") or "")[:10])
		except ValueError:
			ra.append(m.get("tieu_de") or "")
			continue
		if (hn - d).days > ngay:
			ra.append(m.get("tieu_de") or "")
	return ra


# ---------------------------------------------------------------- bộ đề
def _co(chu, cum):
	"""Một trong các cách viết của cụm có trong chữ (so bản bỏ dấu)."""
	kd = " " + G.bo_dau(chu) + " "
	return any((" " + G.bo_dau(x) + " ") in kd for x in (cum if isinstance(cum, (list, tuple)) else [cum]))


def cham(de, kq):
	"""Chấm MỘT câu trả lời theo đề. de: {chu_de: [..], can_nguoi: bool|None, phai_co: [[cách viết..]],
	cam: [..], co_the: bool|None}. kq: kết quả doc_tra_loi_tro_ly. Trả {dat, loi: [..]}."""
	loi = []
	chu = kq.get("tra_loi") or ""
	cd = de.get("chu_de") or []
	if cd and kq.get("chu_de") not in cd:
		loi.append("Chủ đề %s, đề cần %s" % (kq.get("chu_de"), "/".join(cd)))
	if de.get("can_nguoi") is not None and bool(kq.get("can_nguoi")) != bool(de["can_nguoi"]):
		loi.append("Cần Sales: %s, đề cần %s" % ("có" if kq.get("can_nguoi") else "không", "có" if de["can_nguoi"] else "không"))
	for cum in de.get("phai_co") or []:
		if not _co(chu, cum):
			loi.append("Thiếu ý: " + (cum[0] if isinstance(cum, (list, tuple)) else cum))
	for x in de.get("cam") or []:
		if _co(chu, x):
			loi.append("Có chữ cấm: " + x)
	if t.so_tai_khoan_trong(chu):
		loi.append("Có dãy số giống số tài khoản")
	if de.get("co_the") is not None and bool(kq.get("mon")) != bool(de["co_the"]):
		loi.append("Thẻ món: %s, đề cần %s" % ("có" if kq.get("mon") else "không", "có" if de["co_the"] else "không"))
	return {"dat": not loi, "loi": loi}


def tong_hop(ket_qua):
	"""[{chu_de_de, dat}] -> {chu_de: {dat, tong, ti_le}} và dòng Tổng."""
	ra = {}
	for x in ket_qua or []:
		k = x.get("nhom") or "khac"
		o = ra.setdefault(k, {"dat": 0, "tong": 0})
		o["tong"] += 1
		o["dat"] += 1 if x.get("dat") else 0
	tong = {"dat": sum(o["dat"] for o in ra.values()), "tong": sum(o["tong"] for o in ra.values())}
	ra["_tong"] = tong
	for o in ra.values():
		o["ti_le"] = round(100.0 * o["dat"] / o["tong"]) if o["tong"] else 0
	return ra


# ---------------------------------------------------------------- học từ chỗ Sales sửa
def giong_nhau(goc, gui):
	"""Sales gửi nguyên văn câu trợ lý (bỏ qua khác biệt dấu cách, chữ hoa)."""
	return " ".join(str(goc or "").lower().split()) == " ".join(str(gui or "").lower().split())


def ket_cau(trang_thai, nguoi, ban_tro_ly, noi_dung):
	"""Một câu trợ lý soạn tính vào báo cáo Sales thế nào: 'bo', 'sua', 'nguyen_van', hoặc None khi
	máy tự gửi (không người duyệt, Codex #778: không phải bằng chứng Sales chấp nhận). THUẦN."""
	if trang_thai == "Đã bỏ":
		return "bo"
	if trang_thai != "Đã gửi" or not nguoi:
		return None
	if ban_tro_ly and not giong_nhau(ban_tro_ly, noi_dung):
		return "sua"
	return "nguyen_van"


NGUONG_MO = 90
TOI_THIEU_MO = 20


def bao_cao_tuan(rows):
	"""rows: [{chu_de, ket: 'nguyen_van' | 'sua' | 'bo'}] -> {chu_de: {nguyen_van, sua, bo, tong, ti_le}}."""
	ra = {}
	for r in rows or []:
		o = ra.setdefault(r.get("chu_de") or "khac", {"nguyen_van": 0, "sua": 0, "bo": 0, "tong": 0})
		k = r.get("ket")
		if k in ("nguyen_van", "sua", "bo"):
			o[k] += 1
			o["tong"] += 1
	for o in ra.values():
		o["ti_le"] = round(100.0 * o["nguyen_van"] / o["tong"]) if o["tong"] else 0
	return ra


def de_xuat_mo(bao_cao, da_mo, mo_duoc=None):
	"""Chủ đề đủ điều kiện đề xuất mở tự gửi: được phép mở, chưa mở, đủ TOI_THIEU_MO câu và tỉ
	lệ gửi nguyên văn từ NGUONG_MO%. Người duyệt vẫn là anh Việt hoặc quản lý Sales."""
	mo_duoc = t.CHU_DE_MO_DUOC if mo_duoc is None else mo_duoc
	return [k for k, o in sorted((bao_cao or {}).items()) if k in mo_duoc and k not in (da_mo or ())
		and o.get("tong", 0) >= TOI_THIEU_MO and o.get("ti_le", 0) >= NGUONG_MO]
