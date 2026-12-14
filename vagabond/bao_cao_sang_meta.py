# -*- coding: utf-8 -*-
"""v808 (#760, mở ở v805): bản tin sáng 08:00 qua Telegram cho anh Việt, chạy trên máy chủ ERP.

Vì sao có tệp này
--------------------------------------------------------------------
Báo cáo Meta buổi sáng trước đây chạy ở máy Mac (Claude Desktop, tệp cục bộ):
máy tắt hay phiên ngắt là mất báo cáo. Anh Việt 14/12/2026 giao chuyển hẳn về
máy chủ ERP:
  - Mỗi ngày 08:00 giờ Việt Nam một bản tin Telegram riêng cho anh, KỂ CẢ khi
    không có gì thay đổi.
  - Số Meta lấy từ lượt đọc chỉ đọc 07:13 có sẵn (quang_cao_meta.py, bảng
    Vagabond Chi Phi Quang Cao Ngay): múi giờ tài khoản, đủ trang, đọc lại ngày
    Meta còn điều chỉnh. Tệp này KHÔNG gọi Meta lần thứ hai.
  - Tiến độ #760 đọc từ GitHub công khai (issue, PR, rà, gộp, lên site).
  - Nguồn nào thiếu thì ghi rõ thiếu, không thay bằng 0; nguồn khác vẫn chạy.
  - Chống trùng khi chạy lại; mất kết nối, mã hết hạn, lỗi gửi đều ghi trạng
    thái, và điểm nhịp `nhip` cho máy giám sát bên ngoài (GitHub Actions) biết
    máy chủ có chạy không.

Không làm
--------------------------------------------------------------------
- Không gửi gì khi công tắc tắt (mặc định tắt). Không đổi ngân sách, không ghi sổ.
- Không lấy bí mật từ GitHub Actions: mã bot Telegram, mã GitHub (nếu có) do
  giám đốc tự dán vào Cài đặt.
- Không đưa số liệu nội bộ ra GitHub: điểm nhịp chỉ trả ngày và trạng thái.

Phần THUẦN ở trên, phần chạm Frappe ở dưới dòng `import frappe`.
"""

import csv
import hashlib
import io
import json
import re
from datetime import date, datetime, timedelta, timezone

try:  # CI không có requests: nạp mềm, phần thuần vẫn chạy.
	import requests
except Exception:  # pragma: no cover
	requests = None

REPO = "thevagabondpatisserie/vagabond"
ISSUE = 760
GH_API = "https://api.github.com"
GH_WEB = "https://github.com/" + REPO
TG_HOST = "api.telegram.org"
MUI_GIO_VN = timezone(timedelta(hours=7))
GIO_GUI = 8
TOI_DA_KY_TU = 3900
HAN_GIO = 20
HAN_DANG_GUI_PHUT = 10
SO_LAN_LOI_TOI_DA = 3
GIU_NGAY = 10
TOI_DA_PR = 40

# Trạng thái một ngày của bản tin.
TT_DANG_GUI = "dang_gui"
TT_DA_GUI = "da_gui"
TT_CHUA_RO = "chua_ro"
TT_LOI = "loi"
TT_TAT = "tat"
TT_CAU_HINH = "thieu_cau_hinh"
TT_SAI_DICH = "sai_dich"

# Trạng thái từng phần việc #760, theo thứ tự tiến lên.
B_CHUA = "Chưa nhận"
B_NHAN = "Đã nhận"
B_PR = "Có PR, chờ rà"
B_GOP_Y = "Codex có góp ý"
B_RA = "Đã rà đạt"
B_GOP = "Đã gộp, chưa xác nhận phát hành"
B_SITE = "Đã lên site (có biên nhận)"
B_DONG = "PR đóng không gộp"
B_HOAN = "Đã gộp rồi hoàn tác"
# Hoàn tác đứng trên Đã nhận để phần đã claim vẫn hiện hoàn tác; PR làm lại sau
# đó (có PR, rà, gộp) thắng, còn dấu hoàn tác vẫn ở mục Việc kẹt (Codex #764).
THU_TU = (B_CHUA, B_DONG, B_NHAN, B_HOAN, B_PR, B_GOP_Y, B_RA, B_GOP, B_SITE)

# Biên nhận phát hành: comment [ĐÃ DEPLOY] của CHỦ repo, có khối telegram-release
# ghi live_verified true và SHA main đã lên site (docs/mau-tin-phat-hanh.md).
CHU_REPO = "thevagabondpatisserie"
SITE_CO, SITE_HOAN = "co", "hoan_tac"


# ------------------------------------------------------------- phần thuần


def ngay_bao(bay_gio):
	"""Ngày số liệu của bản tin: hôm qua theo giờ Việt Nam. THUẦN."""
	if bay_gio.tzinfo is None:
		raise ValueError("Giờ hệ thống thiếu múi giờ.")
	return bay_gio.astimezone(MUI_GIO_VN).date() - timedelta(days=1)


def dau_thang(d):
	"""Lũy kế tính từ ngày 1 của THÁNG CHỨA ngày số liệu. Ngày 1 thì ngày số liệu
	là ngày cuối tháng trước, nên tự lấy tháng trước. THUẦN."""
	return d.replace(day=1)


def toi_gio_gui(bay_gio):
	"""Chưa tới 08:00 giờ Việt Nam thì không gửi (lịch máy chủ lệch múi giờ). THUẦN."""
	return bay_gio.astimezone(MUI_GIO_VN).hour >= GIO_GUI


def tien(x, tt="VND"):
	"""1234567 -> '1.234.567đ'. THUẦN."""
	n = int(round(float(x or 0)))
	s = "{:,}".format(abs(n)).replace(",", ".")
	duoi = "đ" if (tt or "VND") == "VND" else " " + tt
	return ("-" if n < 0 else "") + s + duoi


def phan_tram(a, b):
	"""a/b dạng '24,7%'. Mẫu 0 hoặc thiếu thì None: chưa tính được, không ghi 0%. THUẦN."""
	if a is None or b is None or float(b) <= 0:
		return None
	return ("%.1f%%" % (100.0 * float(a) / float(b))).replace(".", ",")


def tong_hop_meta(dong, trang_thai, tai_khoan, d, loi_cau_hinh=None, tu_ngay=None):
	"""Số Meta của bản tin cho ngày d và lũy kế tháng. THUẦN.

	dong: các dòng bảng chi phí từ ngày 1 tháng tới d (ngay, tai_khoan, so_tien,
	tien_te, hoi_thoai, luot_mua, doanh_thu_meta, co_ket_qua).
	trang_thai: {tk: {moc, loi, ten}} của lượt đọc 07:13. tai_khoan: các tài khoản
	đang khai ở Cài đặt.

	Tài khoản chưa đọc xong ngày d hay đang lỗi: KHÔNG cộng phần nào của nó, ghi
	vào thiếu. Ngày có dòng chưa có số kết quả: tiền vẫn cộng, số kết quả của kỳ đó
	ghi thiếu (None), không thành 0. Không cộng hai tiền tệ."""
	thieu = list(loi_cau_hinh or [])
	dau = dau_thang(d)
	# Ngày bắt đầu đọc trong Cài đặt nằm giữa tháng thì trước mốc đó không có số:
	# lũy kế ghi đúng khoảng thực có và báo chưa đủ tháng (Codex #764).
	tu_thuc = max(dau, tu_ngay) if tu_ngay else dau
	if tu_ngay and tu_ngay > d:
		thieu.append("Meta: ngày bắt đầu đọc trong Cài đặt (%s) sau ngày số liệu, chưa có số." % tu_ngay.strftime("%d/%m/%Y"))
		tai_khoan = []
	elif tu_thuc > dau:
		thieu.append("Meta: lũy kế tháng chỉ có từ %s (ngày bắt đầu đọc trong Cài đặt), thiếu %s-%s." % (
			tu_thuc.strftime("%d/%m"), dau.strftime("%d/%m"), (tu_thuc - timedelta(days=1)).strftime("%d/%m")))
	du = []
	for tk in tai_khoan:
		t = trang_thai.get(tk) or {}
		ten = t.get("ten") or tk
		if t.get("loi"):
			thieu.append("%s: %s Số của tài khoản này không tính vào bản tin." % (ten, t["loi"]))
		elif not t.get("moc") or t["moc"] < d.isoformat():
			thieu.append("%s: chưa đọc xong số ngày %s (đọc tới %s). Số của tài khoản này không tính vào bản tin."
				% (ten, d.strftime("%d/%m"), t.get("moc") or "chưa đọc lần nào"))
		else:
			du.append(tk)
	tt = {}
	for r in dong:
		if r.get("tai_khoan") not in du:
			continue
		ng = str(r.get("ngay"))[:10]
		# Cộng đúng khoảng của nhãn: dòng lưu trước ngày bắt đầu hiện hành không
		# tính (Codex #764 vòng 2).
		if ng < tu_thuc.isoformat() or ng > d.isoformat():
			continue
		cur = (r.get("tien_te") or "VND").upper()
		b = tt.setdefault(cur, {"chi_ngay": 0.0, "chi_thang": 0.0, "dt_ngay": 0.0, "dt_thang": 0.0,
			"tin_ngay": 0, "tin_thang": 0, "mua_ngay": 0, "mua_thang": 0, "thieu_kq_ngay": False, "thieu_kq_thang": False})
		so = float(r.get("so_tien") or 0)
		co = int(r.get("co_ket_qua") or 0)
		b["chi_thang"] += so
		if ng == d.isoformat():
			b["chi_ngay"] += so
		if not co:
			b["thieu_kq_thang"] = True
			if ng == d.isoformat():
				b["thieu_kq_ngay"] = True
			continue
		b["dt_thang"] += float(r.get("doanh_thu_meta") or 0)
		b["tin_thang"] += int(r.get("hoi_thoai") or 0)
		b["mua_thang"] += int(r.get("luot_mua") or 0)
		if ng == d.isoformat():
			b["dt_ngay"] += float(r.get("doanh_thu_meta") or 0)
			b["tin_ngay"] += int(r.get("hoi_thoai") or 0)
			b["mua_ngay"] += int(r.get("luot_mua") or 0)
	if du and not tt:
		tt["VND"] = {"chi_ngay": 0.0, "chi_thang": 0.0, "dt_ngay": 0.0, "dt_thang": 0.0, "tin_ngay": 0, "tin_thang": 0,
			"mua_ngay": 0, "mua_thang": 0, "thieu_kq_ngay": False, "thieu_kq_thang": False}
	for b in tt.values():
		for ky in ("ngay", "thang"):
			if b["thieu_kq_" + ky]:
				b["dt_" + ky] = b["tin_" + ky] = b["mua_" + ky] = None
	return {"ngay": d.isoformat(), "tu": tu_thuc.isoformat(), "thang_du": tu_thuc == dau, "tai_khoan_du": du,
		"tien_te": tt, "thieu": thieu, "co_so": bool(du)}


MA_PHAN = r"M(?:0[1-9]|10)"


def phan_cua_pr(tieu_de, than=""):
	"""Phần việc #760 của một PR. THUẦN.

	Chỉ tin chỗ KHAI BÁO, không quét chữ tự do: một mã nhắc trong câu tham chiếu
	("ưu tiên trước M01") không đổi phần của PR (anh Việt chặn #764).
	1. Mã M01..M10 ở tiêu đề.
	2. Tiêu đề phần 0: "phần 0", "bản tin sáng", "báo cáo (Meta) (buổi) sáng".
	3. Dòng khai báo riêng trong thân: "Phần: M02", "Phần việc #760: M02", "Phần: 0".
	Không có thì "Khác"."""
	td = str(tieu_de or "")
	m = re.search(r"\b(%s)\b" % MA_PHAN, td)
	if m:
		return m.group(1)
	if re.search(r"\bphần\s*0\b|bản tin sáng|báo cáo (meta )?(buổi )?sáng", td, re.I):
		return "M00"
	m = re.search(r"^[\s>*_-]*Phần(?: việc)?(?:\s*#\d+)?\s*\**\s*[:：]\s*\**\s*(%s|0)\b" % MA_PHAN,
		str(than or ""), re.M | re.I)
	if m:
		return "M00" if m.group(1) == "0" else m.group(1).upper()
	return "Khác"


def doc_phan_issue(than):
	"""Danh sách 10 phần trong thân issue: [(mã, tên ngắn, đã tích)]. THUẦN."""
	ra = []
	for m in re.finditer(r"^\s*-\s*\[( |x|X)\]\s*\*\*(M(?:0[1-9]|10))\s*[·:.-]\s*([^*]+)\*\*", str(than or ""), re.M):
		ra.append((m.group(2), m.group(3).strip().rstrip("."), m.group(1).lower() == "x"))
	return ra


def phan_da_nhan(comments):
	"""Phần đã có người nhận. THUẦN. Trả {mã: người nhận}.

	Chỉ tính comment MỞ ĐẦU bằng "[Claim M01]" (có thể nhiều mã); "[Claim]" không
	mã là phần 0. Bảng trạng thái hay câu nhắc "[Claim M02]" ở giữa comment không
	tính. Người nhận lấy từ "Người viết: X" / "Người viết | X", rồi tới chữ ngay sau
	ngoặc claim, cuối cùng là tài khoản đăng; không đoán từ chữ bất kỳ trong thân."""
	ra = {}
	for c in comments or []:
		body = str((c or {}).get("body") or "")
		m = re.match(r"\s*[*_]*\[Claim([^\]]*)\][*_\s]*([^\s*_(,.]*)", body)
		if not m:
			continue
		ma = [x.upper() for x in re.findall(r"\b%s\b" % MA_PHAN, m.group(1), re.I)]
		v = re.search(r"Người viết\s*[:|]\s*([^\s|,.;]+)", body)
		ai = (v.group(1) if v else m.group(2)) or ((c.get("user") or {}).get("login") or "")
		for x in (ma or ["M00"]):
			ra.setdefault(x, ai)
	return ra


def ai_lam(pr):
	"""Ai viết PR: theo tiền tố nhánh, không đoán từ tên tài khoản. THUẦN."""
	nhanh = str(((pr.get("head") or {}).get("ref")) or pr.get("nhanh") or "")
	if nhanh.startswith("claude/"):
		return "Claude"
	if nhanh.startswith("codex/"):
		return "Codex"
	return str((pr.get("user") or {}).get("login") or "chưa rõ")


CODEX = "chatgpt-codex-connector[bot]"
CAU_DAT = "Didn't find any major issues"


def ket_luan_codex(reviews, head_sha, comments=None):
	"""Codex đã rà bản MỚI NHẤT chưa và kết luận. THUẦN. Trả B_RA, B_GOP_Y hay None.

	Codex báo rà đạt bằng issue comment có câu "Didn't find any major issues" kèm
	SHA đã rà (cùng cách .github/telegram/thong_bao.py::xet_san_sang_merge đọc),
	và báo góp ý bằng bài rà (review) trên commit_id. Chỉ tính tài khoản Codex và
	đúng SHA đầu PR: kết luận của bản cũ không tính (Codex #764)."""
	if not head_sha:
		return None
	for c in comments or []:
		body = str((c or {}).get("body") or "")
		if ((c or {}).get("user") or {}).get("login") == CODEX and head_sha[:10] in body and CAU_DAT in body:
			return B_RA
	moi = [r for r in reviews or [] if ((r or {}).get("user") or {}).get("login") == CODEX
		and (r or {}).get("commit_id") == head_sha]
	if not moi:
		return None
	r = moi[-1]
	if r.get("state") == "APPROVED" or CAU_DAT in str(r.get("body") or ""):
		return B_RA
	return B_GOP_Y


def bien_nhan_phat_hanh(comments):
	"""Biên nhận phát hành mới nhất đủ điều kiện. THUẦN. Trả dict hoặc None.

	Chỉ nhận comment: tài khoản chủ repo, author_association OWNER, dòng đầu
	"[ĐÃ DEPLOY]", có khối telegram-release đọc được với live_verified true, sha 40
	ký tự hex và version vNNN. Số ở tiêu đề PR hay chữ tự do không phải bằng chứng."""
	tot = None
	for c in comments or []:
		c = c or {}
		if ((c.get("user") or {}).get("login") != CHU_REPO or c.get("author_association") != "OWNER"):
			continue
		body = str(c.get("body") or "")
		if not body.strip().startswith("[ĐÃ DEPLOY]"):
			continue
		m = re.search(r"<!--\s*telegram-release\s*(\{.*?\})\s*-->", body, re.S)
		if not m:
			continue
		try:
			k = json.loads(m.group(1))
		except ValueError:
			continue
		sha = str(k.get("sha") or "").lower()
		ver = re.fullmatch(r"v(\d{3,4})", str(k.get("version") or ""))
		if k.get("live_verified") is not True or not re.fullmatch(r"[0-9a-f]{40}", sha) or not ver:
			continue
		hoan = []
		for x in k.get("hoan_tac") or []:
			try:
				hoan.append(int(str(x).lstrip("#")))
			except ValueError:
				pass
		bn = {"sha": sha, "ver": int(ver.group(1)), "link": c.get("html_url") or "", "luc": str(c.get("created_at") or ""),
			"hoan_tac": hoan}
		if tot is None or bn["luc"] > tot["luc"]:
			tot = bn
	return tot


def xet_ban_dang_chay(bn, appver_site):
	"""Biên nhận có đúng là bản đang chạy trên site không. THUẦN. Trả (được, lý do).
	Đối chiếu số phiên bản của biên nhận với APPVER đọc từ mã đang chạy: lệch thì
	đã có lần lên site sau biên nhận (hay biên nhận cũ), không xác nhận gì."""
	if not bn:
		return False, "chưa thấy biên nhận phát hành [ĐÃ DEPLOY] của chủ repo đã kiểm site"
	if not appver_site:
		return False, "không đọc được phiên bản đang chạy trên site để đối chiếu biên nhận v%d" % bn["ver"]
	if int(appver_site) != bn["ver"]:
		return False, "site đang chạy v%s, biên nhận mới nhất là v%d" % (appver_site, bn["ver"])
	return True, "theo biên nhận v%d (%s)" % (bn["ver"], bn["link"] or bn["sha"][:10])


def so_bi_hoan_tac(than):
	"""Các số PR mà một PR hoàn tác nhắc tới ("Reverts chủ/repo#N"). THUẦN."""
	return [int(x) for x in re.findall(r"^\s*Reverts\s+%s#(\d+)\b" % re.escape(REPO), str(than or ""), re.M)]


def trong_ban(trang_thai_so_sanh):
	"""Kết quả GitHub compare {commit gộp}...{SHA biên nhận}: commit gộp nằm trong
	bản phát hành khi SHA biên nhận đứng trước hoặc trùng. THUẦN."""
	return trang_thai_so_sanh in ("ahead", "identical")


def trang_thai_pr(pr, site=None, reviews=None, comments=None, bay_gio=None):
	"""Trạng thái một PR #760, tách: có PR, đã rà, đã gộp, đã lên site. THUẦN.

	site: SITE_CO chỉ khi đã có bằng chứng (biên nhận phát hành đúng bản đang
	chạy VÀ commit gộp của PR nằm trong bản đó); SITE_HOAN khi PR hoàn tác đã nằm
	trong bản; None khi chưa có bằng chứng thì giữ "Đã gộp, chưa xác nhận phát hành".
	Kẹt khi comment có nhãn mới nhất là [BỊ CHẶN], hay PR mở đứng yên quá 2 ngày."""
	gop = bool(pr.get("merged_at") or ((pr.get("pull_request") or {}).get("merged_at")))
	ket = ""
	if gop:
		b = {SITE_CO: B_SITE, SITE_HOAN: B_HOAN}.get(site, B_GOP)
		if b == B_HOAN:
			ket = "đã gộp rồi bị hoàn tác trong bản đang chạy"
	elif pr.get("state") == "closed":
		b = B_DONG
	else:
		b = ket_luan_codex(reviews, ((pr.get("head") or {}).get("sha")), comments) or B_PR
		nhan = None
		for c in comments or []:
			dong1 = (str((c or {}).get("body") or "").strip().splitlines() or [""])[0].strip()
			m = re.match(r"^\[(CẦN DUYỆT|BỊ CHẶN|ĐÃ ĐẨY - CHỜ KIỂM|SẴN SÀNG DEPLOY|ĐÃ DEPLOY)\]", dong1)
			if m:
				nhan = (m.group(1), c.get("html_url") or "")
		if nhan and nhan[0] == "BỊ CHẶN":
			ket = "bị chặn: " + nhan[1]
		elif bay_gio is not None and pr.get("updated_at"):
			try:
				cap = datetime.fromisoformat(str(pr["updated_at"]).replace("Z", "+00:00"))
				if bay_gio - cap > timedelta(days=2):
					ket = "đứng yên từ %s" % cap.astimezone(MUI_GIO_VN).strftime("%d/%m")
			except ValueError:
				pass
	return {"so": pr.get("number"), "tieu_de": str(pr.get("title") or "")[:90], "trang_thai": b, "ai": ai_lam(pr),
		"ket": ket, "link": pr.get("html_url") or "%s/pull/%s" % (GH_WEB, pr.get("number")),
		"phan": phan_cua_pr(pr.get("title"), pr.get("body"))}


def tien_do(issue, comments, prs):
	"""Tiến độ #760 theo từng phần. prs: các kết quả trang_thai_pr. THUẦN."""
	phan = [("M00", "Bản tin sáng chạy trên máy chủ ERP", False)] + doc_phan_issue((issue or {}).get("body"))
	nhan = phan_da_nhan(comments)
	ra = []
	for ma, ten, tich in phan:
		cua = [p for p in prs if p["phan"] == ma]
		b = B_NHAN if ma in nhan else B_CHUA
		for p in cua:
			if THU_TU.index(p["trang_thai"]) > THU_TU.index(b):
				b = p["trang_thai"]
		ai = sorted({p["ai"] for p in cua if p["trang_thai"] != B_DONG}) or ([nhan[ma]] if ma in nhan else [])
		ra.append({"ma": ma, "ten": ten[:48], "trang_thai": b, "da_tich": tich, "ai": ai,
			"pr": [p for p in cua if p["trang_thai"] != B_DONG], "ket": [p for p in cua if p["ket"]]})
	khac = [p for p in prs if p["phan"] not in {x[0] for x in phan}]
	dem = {}
	for x in ra:
		dem[x["trang_thai"]] = dem.get(x["trang_thai"], 0) + 1
	return {"phan": ra, "khac": khac, "dem": dem,
		"issue_mo": (issue or {}).get("state") != "closed"}


def bam_tien_do(td):
	"""Dấu của tiến độ để biết hôm nay có gì đổi so với hôm trước. THUẦN."""
	if not td:
		return ""
	g = [(x["ma"], x["trang_thai"], [p["so"] for p in x["pr"]], [p["ket"] for p in x["ket"]]) for x in td["phan"]]
	return hashlib.sha256(json.dumps(g, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


def soan_tin(d, meta, td, loi_gh, bay_gio, bam_cu=None, gui_lai=False, gui_muon=False):
	"""Chữ bản tin Telegram, chữ thường không định dạng. THUẦN.

	meta: kết quả tong_hop_meta hoặc None khi cả nguồn Meta không đọc được.
	td: kết quả tien_do hoặc None; loi_gh: câu lỗi GitHub."""
	vn = bay_gio.astimezone(MUI_GIO_VN)
	l = []
	dau = "Bản tin sáng %s - Quảng cáo Meta và việc #%d" % (vn.strftime("%d/%m"), ISSUE)
	if gui_lai:
		dau = "[Gửi lại, có thể trùng] " + dau
	l.append(dau)
	if gui_muon:
		l.append("Gửi muộn lúc %s." % vn.strftime("%H:%M"))
	l.append("")
	l.append("QUẢNG CÁO META ngày %s (giờ tài khoản quảng cáo)" % d.strftime("%d/%m/%Y"))
	if meta is None or not meta.get("co_so"):
		l.append("- Chưa có số Meta cho bản tin này. Xem mục Thiếu nguồn.")
	else:
		tu = date.fromisoformat(meta["tu"])
		for cur, b in sorted(meta["tien_te"].items()):
			def kq(v, dv=""):
				return "thiếu số" if v is None else ("{:,}".format(int(v)).replace(",", ".") + dv)

			def dt(v):
				return "thiếu số" if v is None else tien(v, cur)
			l.append("- Chi tiêu hôm qua: %s" % tien(b["chi_ngay"], cur))
			l.append("- Lũy kế %s-%s%s: %s" % (tu.strftime("%d/%m"), d.strftime("%d/%m"),
				"" if meta.get("thang_du", True) else " (CHƯA ĐỦ THÁNG)", tien(b["chi_thang"], cur)))
			l.append("- Doanh thu theo Meta (ƯỚC TÍNH, Meta tự gán, không phải sổ sách): hôm qua %s, tháng %s"
				% (dt(b["dt_ngay"]), dt(b["dt_thang"])))
			l.append("- Tỷ lệ chi phí / doanh thu Meta: hôm qua %s, tháng %s" % (
				phan_tram(b["chi_ngay"], b["dt_ngay"]) or "chưa tính được",
				phan_tram(b["chi_thang"], b["dt_thang"]) or "chưa tính được"))
			l.append("- Hội thoại mới: hôm qua %s, tháng %s" % (kq(b["tin_ngay"]), kq(b["tin_thang"])))
			l.append("- Lượt mua Meta ghi nhận: hôm qua %s, tháng %s" % (kq(b["mua_ngay"]), kq(b["mua_thang"])))
	l.append("")
	l.append("TIẾN ĐỘ #%d (GitHub lúc %s)" % (ISSUE, vn.strftime("%H:%M")))
	if td is None:
		l.append("- Chưa đọc được GitHub: %s" % (loi_gh or "không rõ lý do"))
	else:
		bam = bam_tien_do(td)
		if bam_cu and bam == bam_cu:
			l.append("- Không có thay đổi so với bản tin trước.")
		dem = td["dem"]
		l.append("- Đã nhận %d/%d phần. Có PR %d, đã rà đạt %d, đã gộp %d, đã lên site %d." % (
			len(td["phan"]) - dem.get(B_CHUA, 0), len(td["phan"]),
			sum(dem.get(x, 0) for x in (B_PR, B_GOP_Y, B_RA, B_GOP, B_SITE)), dem.get(B_RA, 0),
			dem.get(B_GOP, 0) + dem.get(B_SITE, 0), dem.get(B_SITE, 0)))
		for x in td["phan"]:
			if x["trang_thai"] == B_CHUA:
				continue
			pr = ", ".join("#%s" % p["so"] for p in x["pr"])
			l.append("- %s %s: %s%s%s" % (x["ma"].replace("M00", "Phần 0"), x["ten"], x["trang_thai"],
				(" (" + ", ".join(x["ai"]) + ")") if x["ai"] else "", (", PR " + pr) if pr else ""))
		if td.get("site"):
			l.append("- Lên site: %s." % td["site"])
		chua = [x["ma"] for x in td["phan"] if x["trang_thai"] == B_CHUA]
		if chua:
			l.append("- Chưa ai nhận: %s" % ", ".join(chua))
		ket = [p for x in td["phan"] for p in x["ket"]] + [p for p in td["khac"] if p["ket"]]
		if ket:
			l.append("Việc kẹt:")
			for p in ket:
				l.append("- #%s %s: %s" % (p["so"], p["ai"], p["ket"]))
		l.append("Link: %s/issues/%d" % (GH_WEB, ISSUE))
	thieu = list((meta or {}).get("thieu") or [])
	if td is None and loi_gh:
		thieu.append("GitHub: " + loi_gh)
	if thieu:
		l.append("")
		l.append("THIẾU NGUỒN (không thay bằng 0)")
		for x in thieu:
			l.append("- " + x)
	chu = "\n".join(l)
	if len(chu) > TOI_DA_KY_TU:
		chu = chu[:TOI_DA_KY_TU - 40].rsplit("\n", 1)[0] + "\n... (bản tin dài, xem tiếp trên GitHub)"
	return chu


def quyet_dinh(ban_ghi, bay_gio):
	"""Lượt này gửi gì cho ngày đang xét. THUẦN. Trả (việc, nhãn gửi lại).

	- chưa có: gửi.
	- đã gửi: bỏ qua (chạy lại không gửi trùng).
	- đang gửi dưới 10 phút: lượt khác đang gửi, bỏ qua.
	- đang gửi quá 10 phút hoặc chưa rõ (hết giờ chờ sau khi Telegram có thể đã
	  nhận): gửi lại ĐÚNG MỘT lần có nhãn "Gửi lại, có thể trùng" (cùng cách thông
	  báo GitHub đang dùng, duyệt #287).
	- lỗi chắc chắn chưa tới: thử lại tới 3 lượt."""
	if not ban_ghi:
		return "gui", False
	tt = ban_ghi.get("tt")
	if tt == TT_DA_GUI:
		return "bo_qua", False
	lan = int(ban_ghi.get("lan") or 0)
	if tt == TT_DANG_GUI:
		try:
			luc = datetime.fromisoformat(ban_ghi.get("luc"))
		except (TypeError, ValueError):
			luc = None
		if luc is not None and bay_gio - luc < timedelta(minutes=HAN_DANG_GUI_PHUT):
			return "bo_qua", False
		tt = TT_CHUA_RO
	if tt == TT_CHUA_RO:
		return ("gui", True) if not ban_ghi.get("da_gui_lai") else ("bo_qua", False)
	if tt in (TT_LOI, TT_CAU_HINH, TT_SAI_DICH):
		return ("gui", False) if lan < SO_LAN_LOI_TOI_DA else ("bo_qua", False)
	return "gui", False


def phan_loai_gui(loai_loi=None, http=None, j=None, chat=None):
	"""Kết quả một lần gọi sendMessage. THUẦN. Trả (trạng thái, câu lỗi, message_id).

	loai_loi: 'ket_noi' (chưa tới Telegram, chắc chắn chưa gửi) hay 'het_gio'
	(có thể Telegram đã nhận). Không ghi nguyên phản hồi để khỏi lộ mã."""
	if loai_loi == "ket_noi":
		return TT_LOI, "Không kết nối được tới Telegram.", None
	if loai_loi:
		return TT_CHUA_RO, "Hết giờ chờ Telegram trả lời; có thể đã gửi.", None
	if http == 200 and isinstance(j, dict) and j.get("ok"):
		r = j.get("result") or {}
		c = r.get("chat") or {}
		if r.get("message_id") and str(c.get("id")) == str(chat) and c.get("type") == KIEU_RIENG:
			return TT_DA_GUI, "", r.get("message_id")
		return TT_CHUA_RO, "Telegram trả lời không khớp chat đã cài.", None
	if http in (401, 404):
		return TT_LOI, "Mã bot Telegram sai hoặc đã bị thu hồi. Giám đốc dán lại mã ở Cài đặt.", None
	if http in (400, 403):
		return TT_LOI, "Telegram không gửi được tới chat đã cài (sai mã chat hoặc người nhận đã chặn bot).", None
	if http == 429:
		return TT_LOI, "Telegram đang giới hạn số lần gửi; lượt sau thử lại.", None
	if http is not None and int(http) >= 500:
		return TT_CHUA_RO, "Máy chủ Telegram lỗi %s; có thể đã gửi." % http, None
	return TT_LOI, "Telegram từ chối (HTTP %s)." % http, None


def kiem_cau_hinh(bat, co_token, token_dung_dang, chat):
	"""Câu thiếu cấu hình của bản tin. THUẦN."""
	if not bat:
		return []
	loi = []
	if not co_token:
		loi.append("Chưa dán mã bot Telegram.")
	elif not token_dung_dang:
		loi.append("Mã bot Telegram không đúng dạng số:chuỗi.")
	chat = str(chat or "").strip()
	if chat.startswith("-") or chat.startswith("@"):
		loi.append("Bản tin chỉ gửi chat riêng của giám đốc; mã nhóm, kênh không dùng được.")
	elif not re.fullmatch(r"[1-9]\d{4,19}", chat):
		loi.append("Chưa điền hoặc sai mã chat Telegram nhận bản tin.")
	return loi


# ------------------------------------------- ghép chat riêng (anh Việt chặn #764)
# Bản tin có số nội bộ nên chỉ được tới chat 1:1 của đúng người đã ghép. Ghép ở
# Cài đặt: lưu mã bot và mã chat, máy đọc getChat (không gửi gì) và hiện tên chat
# tìm thấy; giám đốc đọc thấy đúng mình thì tích xác nhận và Lưu. Trước MỖI lần
# gửi đọc lại getChat và đối chiếu với bản ghép; sai thì chặn trước lời gọi gửi.

KIEU_RIENG = "private"


def ma_bot(token):
	"""Số định danh bot là phần trước dấu hai chấm của mã bot. THUẦN."""
	m = re.match(r"\s*(\d+):", str(token or ""))
	return m.group(1) if m else ""


def mo_ta_chat(info, loi):
	"""Câu hiện ở ô Chat Telegram tìm thấy, để giám đốc xác nhận. THUẦN."""
	if loi:
		return "Chưa kiểm được: " + loi
	info = info or {}
	if info.get("type") != KIEU_RIENG:
		return "Không dùng được: đây là %s, bản tin chỉ gửi chat riêng." % {
			"group": "nhóm", "supergroup": "nhóm", "channel": "kênh"}.get(info.get("type"), "chat không rõ loại")
	ten = " ".join(x for x in (info.get("first_name"), info.get("last_name")) if x) or "(không tên)"
	return "Chat riêng với %s%s. Đúng là mình thì tích ô xác nhận rồi Lưu." % (
		ten, (" (@%s)" % info["username"]) if info.get("username") else "")


def ban_ghi_ghep(token, info, nguoi, luc):
	"""Bản ghép lưu ở Cài đặt (không chứa mã bot). THUẦN."""
	return {"bot": ma_bot(token), "chat": str((info or {}).get("id") or ""), "kieu": (info or {}).get("type"),
		"ten": " ".join(x for x in ((info or {}).get("first_name"), (info or {}).get("last_name")) if x),
		"username": (info or {}).get("username") or "", "nguoi": nguoi, "luc": luc}


def kiem_dich(token, chat, ghep, info, loi_doc):
	"""Trước MỖI lần gửi: None khi được gửi, ngược lại câu chặn. THUẦN.
	Đối chiếu định danh (số bot, số chat, loại chat), không theo tên hiển thị."""
	ghep = ghep or {}
	if not ghep.get("chat") or not ghep.get("bot"):
		return "Chưa ghép chat riêng: giám đốc lưu mã bot, mã chat, đọc tên chat tìm thấy rồi tích xác nhận."
	if ghep["bot"] != ma_bot(token):
		return "Mã bot đã đổi sau khi ghép; cần ghép lại."
	if ghep["chat"] != str(chat or "").strip():
		return "Mã chat đã đổi sau khi ghép; cần ghép lại."
	if ghep.get("kieu") != KIEU_RIENG:
		return "Bản ghép không phải chat riêng; cần ghép lại."
	if loi_doc or not info:
		return "Không kiểm được chat nhận với Telegram (%s); chưa gửi." % (loi_doc or "không có trả lời")
	if info.get("type") != KIEU_RIENG:
		return "Chat nhận không còn là chat riêng; chưa gửi."
	if str(info.get("id")) != ghep["chat"]:
		return "Telegram trả về chat khác chat đã ghép; chưa gửi."
	return None


def che(chu, bi_mat=()):
	"""Che mã bot, mã GitHub trong chuỗi lỗi. THUẦN."""
	s = str(chu or "")
	for b in bi_mat:
		if b:
			s = s.replace(str(b), "***")
	s = re.sub(r"bot\d+:[A-Za-z0-9_-]+", "bot***", s)
	s = re.sub(r"\b(ghp|github_pat)_[A-Za-z0-9_]+", "***", s)
	return s


def nhip_ra_ngoai(tt_lich, bay_gio, bat):
	"""Điểm nhịp công khai cho máy giám sát: chỉ ngày, trạng thái, giờ. THUẦN.

	bat: công tắc HIỆN HÀNH trong Cài đặt, không lấy từ lần chạy cuối: bật mà lịch
	chưa từng chạy thì máy giám sát vẫn phải thấy bật (Codex #764).
	Không có số tiền, không mã, không lỗi chi tiết."""
	ngay = tt_lich.get("ngay") or {}
	moi = max(ngay) if ngay else ""
	return {"bat": 1 if bat else 0, "ngay_bao": moi, "tt": (ngay.get(moi) or {}).get("tt") or "",
		"luc_chay": str(tt_lich.get("luc_chay") or "")[:16], "can_co": (ngay_bao(bay_gio)).isoformat()}


COT_XUAT = ("Ngày", "Tài khoản", "Tên tài khoản", "Mã chiến dịch", "Chiến dịch", "Chi tiêu", "Tiền tệ",
	"Hội thoại mới", "Lượt mua Meta", "Doanh thu theo Meta (ước tính)", "Đủ số kết quả")


def bang_xuat(dong):
	"""Bảng xuất Excel, CSV: một dòng một chiến dịch một ngày. Dòng chưa có số kết
	quả để ô trống, không ghi 0. THUẦN."""
	ra = [list(COT_XUAT)]
	for r in sorted(dong, key=lambda x: (str(x.get("ngay")), str(x.get("tai_khoan")), str(x.get("chien_dich")))):
		co = int(r.get("co_ket_qua") or 0)
		ra.append([str(r.get("ngay"))[:10], r.get("tai_khoan") or "", r.get("ten_tai_khoan") or "", r.get("chien_dich") or "",
			r.get("ten_chien_dich") or "", float(r.get("so_tien") or 0), r.get("tien_te") or "",
			int(r.get("hoi_thoai") or 0) if co else "", int(r.get("luot_mua") or 0) if co else "",
			float(r.get("doanh_thu_meta") or 0) if co else "", "Có" if co else "Chưa"])
	return ra


def csv_tu_bang(bang):
	"""CSV UTF-8 có BOM để Excel mở đúng dấu tiếng Việt. THUẦN."""
	f = io.StringIO()
	w = csv.writer(f)
	for r in bang:
		w.writerow(r)
	return "﻿" + f.getvalue()


# ------------------------------------------------ phần chạm Frappe

import frappe  # noqa: E402
from frappe.utils import getdate  # noqa: E402

CAI_DAT = "Vagabond Settings"
DT = "Vagabond Chi Phi Quang Cao Ngay"
KHOA = "vgb_bao_cao_sang"
QUYEN_XEM = {"System Manager", "Giám đốc", "AP Giám đốc"}
# Chỉ giám đốc xác nhận chat nhận bản tin; quản trị hệ thống sửa được Cài đặt nhưng
# không tự ghép chat của mình để nhận số nội bộ (Codex #764 P1).
QUYEN_XAC_NHAN = {"Giám đốc", "AP Giám đốc"}


def _bay_gio():
	return datetime.now(timezone.utc)


def _o(ten):
	"""Đọc thẳng tabSingles, không qua bộ đệm: trạng thái phải đọc SAU khoá."""
	r = frappe.db.sql("select value from `tabSingles` where doctype=%s and field=%s", (CAI_DAT, ten))
	return r[0][0] if r else None


def _mat(ten):
	from frappe.utils.password import get_decrypted_password

	try:
		return get_decrypted_password(CAI_DAT, CAI_DAT, ten, raise_exception=False) or ""
	except Exception:
		return ""


def _tt_lich():
	try:
		return json.loads(_o("bao_cao_sang_trang_thai") or "{}") or {}
	except Exception:
		return {}


def _luu_tt(tt):
	ngay = tt.get("ngay") or {}
	for k in sorted(ngay)[:-GIU_NGAY]:
		ngay.pop(k, None)
	frappe.db.set_single_value(CAI_DAT, "bao_cao_sang_trang_thai", json.dumps(tt, ensure_ascii=False, default=str))


def _bat():
	"""Công tắc hiện hành, một nguồn cho chay, nhip, xem_truoc."""
	return 1 if str(_o("bao_cao_sang_bat") or "0") in ("1", "True", "true") else 0


def _ghep():
	try:
		return json.loads(_o("bao_cao_sang_ghep") or "{}") or {}
	except Exception:
		return {}


def doc_chat(token, chat):
	"""getChat: chỉ đọc thông tin chat, không gửi nội dung. Trả (info, câu lỗi)."""
	if requests is None:
		return None, "máy chủ thiếu thư viện requests"
	try:
		r = requests.post("https://%s/bot%s/getChat" % (TG_HOST, token), json={"chat_id": str(chat)},
			timeout=(5, HAN_GIO), allow_redirects=False)
		j = r.json()
	except Exception as e:
		return None, "không kết nối được Telegram (%s)" % type(e).__name__
	if r.status_code == 200 and isinstance(j, dict) and j.get("ok") and isinstance(j.get("result"), dict):
		return j["result"], ""
	if r.status_code in (401, 404):
		return None, "mã bot sai hoặc đã bị thu hồi"
	return None, "Telegram không thấy chat này (giám đốc cần nhắn bot trước)"


def kiem_luu_cai_dat(doc):
	"""Gọi từ Vagabond Settings.validate. Đổi mã bot hay mã chat thì bỏ ghép và bỏ
	tích xác nhận; còn chưa ghép thì đọc getChat để hiện tên chat; tích xác nhận
	chỉ nhận khi lần lưu trước đã hiện đúng chat riêng đó và người lưu là giám đốc."""
	chat = str(doc.get("bao_cao_sang_tg_chat") or "").strip()
	if not chat:
		# Chưa điền mã chat: không có gì để ghép, không đọc mã bot, không gọi Telegram.
		if doc.get("bao_cao_sang_ghep") or doc.get("bao_cao_sang_xac_nhan") or doc.get("bao_cao_sang_chat_thay"):
			doc.bao_cao_sang_ghep, doc.bao_cao_sang_xac_nhan, doc.bao_cao_sang_chat_thay = "", 0, ""
		return
	truoc = getattr(doc, "get_doc_before_save", lambda: None)()
	moi = str(doc.get("bao_cao_sang_tg_token") or "")
	cu = _mat("bao_cao_sang_tg_token")
	doi_token = bool(moi) and set(moi) != {"*"} and moi != cu
	token = moi if doi_token else cu
	doi_chat = str((truoc.get("bao_cao_sang_tg_chat") if truoc else "") or "").strip() != chat
	try:
		ghep = json.loads(doc.get("bao_cao_sang_ghep") or "{}") or {}
	except Exception:
		ghep = {}
	if doi_token or doi_chat or (ghep and (ghep.get("bot") != ma_bot(token) or ghep.get("chat") != chat)):
		ghep = {}
		if doi_token or doi_chat:
			doc.bao_cao_sang_xac_nhan = 0
	if not token or not chat:
		ghep, doc.bao_cao_sang_xac_nhan, doc.bao_cao_sang_chat_thay = {}, 0, ""
	elif not doc.get("bao_cao_sang_xac_nhan"):
		ghep = {}
		info, loi = doc_chat(token, chat)
		doc.bao_cao_sang_chat_thay = mo_ta_chat(info, loi)
	elif not ghep:
		info, loi = doc_chat(token, chat)
		thay = mo_ta_chat(info, loi)
		if thay != str((truoc.get("bao_cao_sang_chat_thay") if truoc else "") or "") or not thay.startswith("Chat riêng"):
			doc.bao_cao_sang_xac_nhan = 0
			doc.bao_cao_sang_chat_thay = thay
			frappe.msgprint("Chưa ghép chat bản tin sáng: đọc lại ô Chat Telegram tìm thấy, đúng chat riêng của mình thì tích xác nhận và Lưu.")
		elif not (set(frappe.get_roles()) & QUYEN_XAC_NHAN):
			frappe.throw("Chỉ giám đốc xác nhận chat nhận bản tin sáng.", frappe.PermissionError)
		else:
			ghep = ban_ghi_ghep(token, info, frappe.session.user, _bay_gio().isoformat())
	doc.bao_cao_sang_ghep = json.dumps(ghep, ensure_ascii=False) if ghep else ""


def _cau_hinh():
	bat = _bat()
	token = _mat("bao_cao_sang_tg_token")
	chat = str(_o("bao_cao_sang_tg_chat") or "").strip()
	return {"bat": bat, "token": token, "chat": chat,
		"loi": kiem_cau_hinh(bat, bool(token), bool(re.fullmatch(r"\d+:[A-Za-z0-9_-]{20,}", token)), chat)}


def _gh_get(duong, ma_gh, params=None):
	"""GET GitHub công khai. Mã GitHub (tuỳ chọn, chỉ đọc) giúp khỏi bị giới hạn
	lượt trên máy chủ dùng chung địa chỉ. Lỗi ném ValueError đã che mã."""
	if requests is None:
		raise ValueError("Máy chủ thiếu thư viện requests.")
	h = {"Accept": "application/vnd.github+json", "User-Agent": "vagabond-erp-ban-tin"}
	if ma_gh:
		h["Authorization"] = "Bearer " + ma_gh
	try:
		r = requests.get(GH_API + duong, params=params, headers=h, timeout=HAN_GIO, allow_redirects=False)
	except Exception as e:
		raise ValueError("Không kết nối được GitHub (%s)." % type(e).__name__) from None
	if r.status_code == 403 and r.headers.get("x-ratelimit-remaining") == "0":
		raise ValueError("GitHub đang giới hạn lượt đọc; giám đốc có thể dán mã GitHub chỉ đọc ở Cài đặt.")
	if r.status_code == 401:
		raise ValueError("Mã GitHub trong Cài đặt sai hoặc hết hạn.")
	if r.status_code != 200:
		raise ValueError("GitHub trả lỗi HTTP %s." % r.status_code)
	return r.json()


TOI_DA_TRANG_GH = 5


def _gh_het_trang(duong, ma_gh, params=None):
	"""Đọc đủ mọi trang (100 mỗi trang) tới trần 5 trang; quá trần thì ném, không
	trả danh sách thiếu mà tưởng là đủ (H8 loại 2)."""
	ra = []
	for trang in range(1, TOI_DA_TRANG_GH + 1):
		x = _gh_get(duong, ma_gh, dict(params or {}, per_page=100, page=trang))
		nhom = x.get("items") if isinstance(x, dict) else x
		ra.extend(nhom or [])
		if len(nhom or []) < 100:
			return ra
	raise ValueError("GitHub có quá %d bản ghi ở %s; cần thu hẹp cách đọc." % (100 * TOI_DA_TRANG_GH, duong))


TRANG_BIEN_NHAN = 3


def _doc_bien_nhan(ma_gh):
	"""Biên nhận phát hành mới nhất trong 300 comment gần nhất của cả repo."""
	ds = []
	for trang in range(1, TRANG_BIEN_NHAN + 1):
		x = _gh_get("/repos/%s/issues/comments" % REPO, ma_gh,
			{"sort": "created", "direction": "desc", "per_page": 100, "page": trang}) or []
		ds.extend(x)
		bn = bien_nhan_phat_hanh(ds)
		if bn or len(x) < 100:
			return bn
	return None


def _xet_site(ma_gh, appver_site, so_gop):
	"""Với các PR đã gộp: {số: SITE_CO | SITE_HOAN} cho PR có bằng chứng, và câu
	giải thích. Lỗi đọc GitHub ở bước này không làm hỏng cả tiến độ: mọi PR giữ
	"chưa xác nhận phát hành" và câu lỗi được ghi ra."""
	if not so_gop:
		return {}, ""
	try:
		bn = _doc_bien_nhan(ma_gh)
		duoc, ly_do = xet_ban_dang_chay(bn, appver_site)
		if not duoc:
			return {}, "chưa xác nhận PR nào, " + ly_do
		bo_nho = {}

		def trong(so):
			if so not in bo_nho:
				sha = (_gh_get("/repos/%s/pulls/%s" % (REPO, so), ma_gh) or {}).get("merge_commit_sha")
				ss = _gh_get("/repos/%s/compare/%s...%s" % (REPO, sha, bn["sha"]), ma_gh, {"per_page": 1}) if sha else {}
				bo_nho[so] = trong_ban((ss or {}).get("status"))
			return bo_nho[so]

		hoan = set(bn["hoan_tac"])
		for r in _gh_het_trang("/search/issues", ma_gh, {"q": "repo:%s is:pr is:merged Reverts in:body" % REPO}):
			nhac = [x for x in so_bi_hoan_tac(r.get("body")) if x in so_gop]
			if nhac and trong(r.get("number")):
				hoan.update(nhac)
		ra = {}
		for so in so_gop:
			if so in hoan:
				ra[so] = SITE_HOAN
			elif trong(so):
				ra[so] = SITE_CO
		return ra, ly_do
	except ValueError as e:
		return {}, "chưa xác nhận PR nào, không kiểm được biên nhận phát hành: %s" % e


def doc_github(bay_gio, appver_site):
	"""Đọc #760, PR nhắc #760, bài rà và comment của PR mở, biên nhận phát hành
	cho PR đã gộp. Đủ mọi trang tới trần."""
	ma_gh = _mat("bao_cao_sang_gh_token")
	issue = _gh_get("/repos/%s/issues/%d" % (REPO, ISSUE), ma_gh)
	comments = _gh_het_trang("/repos/%s/issues/%d/comments" % (REPO, ISSUE), ma_gh)
	items = _gh_het_trang("/search/issues", ma_gh, {"q": "repo:%s is:pr %d" % (REPO, ISSUE)})
	nhac = re.compile(r"#%d\b|issues/%d\b" % (ISSUE, ISSUE))
	items = [p for p in items if nhac.search(str(p.get("body") or "")) or nhac.search(str(p.get("title") or ""))]
	doc = items[:TOI_DA_PR]
	so_gop = [p.get("number") for p in doc if (p.get("pull_request") or {}).get("merged_at")]
	site, ly_do = _xet_site(ma_gh, appver_site, so_gop)
	prs = []
	for p in doc:
		if p.get("state") == "open":
			chi_tiet = _gh_get("/repos/%s/pulls/%s" % (REPO, p["number"]), ma_gh)
			reviews = _gh_het_trang("/repos/%s/pulls/%s/reviews" % (REPO, p["number"]), ma_gh)
			cmt = _gh_het_trang("/repos/%s/issues/%s/comments" % (REPO, p["number"]), ma_gh)
			prs.append(trang_thai_pr(dict(p, head=chi_tiet.get("head"), merged_at=chi_tiet.get("merged_at")),
				site.get(p["number"]), reviews, cmt, bay_gio))
		else:
			prs.append(trang_thai_pr(p, site.get(p.get("number")), bay_gio=bay_gio))
	td = tien_do(issue, comments, prs)
	td["site"] = ly_do
	if len(items) > TOI_DA_PR:
		td["khac"].append({"so": "", "ai": "", "ket": "còn %d PR chưa đọc (quá trần %d)" % (len(items) - TOI_DA_PR, TOI_DA_PR)})
	return td


def doc_meta(d):
	"""Số Meta cho bản tin, từ bảng của lượt đọc 07:13. Không gọi Meta."""
	from vagabond import quang_cao_meta as Q

	cfg, loi = Q._cau_hinh()
	if not cfg["bat"]:
		return {"ngay": d.isoformat(), "tu": dau_thang(d).isoformat(), "tai_khoan_du": [], "tien_te": {}, "co_so": False,
			"thieu": ["Meta: đọc chi phí quảng cáo đang tắt ở Cài đặt, mục Chi phí quảng cáo Meta."]}
	tt = Q._trang_thai()
	tk = cfg["tai_khoan"]
	loi_ch = (["Meta: " + x for x in loi] + ([("Meta: " + tt["_cau_hinh"]["loi"])] if (tt.get("_cau_hinh") or {}).get("loi") else []))
	dong = frappe.get_all(DT, filters={"ngay": ["between", [dau_thang(d), d]], "tai_khoan": ["in", tk or [""]]},
		fields=["ngay", "tai_khoan", "so_tien", "tien_te", "hoi_thoai", "luot_mua", "doanh_thu_meta", "co_ket_qua"],
		limit_page_length=0)
	return tong_hop_meta(dong, tt, tk, d, loi_ch, cfg.get("tu_ngay"))


def _appver():
	try:
		from vagabond import phien_ban_app

		return int(phien_ban_app.doc_so() or 0) or None
	except Exception:
		return None


def soan(bay_gio=None, bam_cu=None, gui_lai=False, gui_muon=False):
	"""Soạn bản tin. Mỗi nguồn lỗi riêng, không làm hỏng nguồn kia."""
	bay_gio = bay_gio or _bay_gio()
	d = ngay_bao(bay_gio)
	try:
		meta = doc_meta(d)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "Bản tin sáng: đọc số Meta lỗi")
		meta = {"co_so": False, "tien_te": {}, "thieu": ["Meta: đọc bảng chi phí lỗi, xem Error Log."]}
	td, loi_gh = None, ""
	try:
		td = doc_github(bay_gio, _appver())
	except ValueError as e:
		loi_gh = str(e)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "Bản tin sáng: đọc GitHub lỗi")
		loi_gh = "đọc lỗi, xem Error Log."
	return soan_tin(d, meta, td, loi_gh, bay_gio, bam_cu, gui_lai, gui_muon), bam_tien_do(td), d


def gui_telegram(token, chat, chu):
	"""Gửi một tin. Trả (trạng thái, câu lỗi, message_id). Không thử lại trong hàm:
	thử lại do lượt lịch sau quyết định theo trạng thái đã lưu."""
	if requests is None:
		return TT_LOI, "Máy chủ thiếu thư viện requests.", None
	url = "https://%s/bot%s/sendMessage" % (TG_HOST, token)
	try:
		r = requests.post(url, json={"chat_id": str(chat), "text": chu, "link_preview_options": {"is_disabled": True}},
			timeout=(5, HAN_GIO), allow_redirects=False)
	except Exception as e:
		ten = type(e).__name__
		ket_noi = ten in ("ConnectTimeout", "NewConnectionError", "NameResolutionError", "ProxyError", "SSLError")
		return phan_loai_gui("ket_noi" if ket_noi else "het_gio")
	try:
		j = r.json()
	except Exception:
		j = None
	return phan_loai_gui(None, r.status_code, j, chat)


def chay(bay_gio=None, gui=None, doc_chat_tg=None):
	"""Nhịp lịch 08:00, 08:20, 08:40 giờ Việt Nam. Công tắc tắt thì chỉ ghi nhịp.

	gui, doc_chat_tg: hàm gửi và hàm getChat thay thế (ca kiểm truyền bản giả)."""
	bay_gio = bay_gio or _bay_gio()
	gui = gui or gui_telegram
	doc_chat_tg = doc_chat_tg or doc_chat
	if not frappe.db.sql("select get_lock(%s, 0)", (KHOA,))[0][0]:
		return {"bo_qua": "Đang có lượt khác."}
	try:
		cfg = _cau_hinh()
		tt = _tt_lich()  # đọc SAU khoá
		tt["bat"] = cfg["bat"]
		tt["luc_chay"] = bay_gio.astimezone(MUI_GIO_VN).isoformat()
		if not cfg["bat"]:
			_luu_tt(tt)
			frappe.db.commit()
			return {"tt": TT_TAT}
		if not toi_gio_gui(bay_gio):
			_luu_tt(tt)
			frappe.db.commit()
			return {"bo_qua": "Chưa tới 08:00 giờ Việt Nam."}
		d = ngay_bao(bay_gio)
		ngay = tt.setdefault("ngay", {})
		bg = ngay.get(d.isoformat())
		viec, gui_lai = quyet_dinh(bg, bay_gio)
		if viec != "gui":
			_luu_tt(tt)
			frappe.db.commit()
			return {"bo_qua": (bg or {}).get("tt")}
		bg = dict(bg or {})
		bg["lan"] = int(bg.get("lan") or 0) + 1
		if cfg["loi"]:
			bg.update(tt=TT_CAU_HINH, loi=" ".join(cfg["loi"]), luc=bay_gio.isoformat())
			ngay[d.isoformat()] = bg
			_luu_tt(tt)
			frappe.db.commit()
			return {"tt": TT_CAU_HINH, "loi": cfg["loi"]}
		# Chặn TRƯỚC lời gọi gửi: đúng chat riêng đã ghép, đúng bot (anh Việt chặn #764).
		loi_dich = kiem_dich(cfg["token"], cfg["chat"], _ghep(), *doc_chat_tg(cfg["token"], cfg["chat"]))
		if loi_dich:
			loi_dich = che(loi_dich, (cfg["token"],))
			bg.update(tt=TT_SAI_DICH, loi=loi_dich, luc=bay_gio.isoformat())
			ngay[d.isoformat()] = bg
			_luu_tt(tt)
			frappe.db.commit()
			frappe.log_error(loi_dich, "Bản tin sáng: chặn gửi vì chat nhận chưa đúng %s" % d)
			return {"tt": TT_SAI_DICH, "loi": loi_dich}
		# Đọc số TRƯỚC khi đánh dấu đang gửi: đọc lâu không giữ dấu quá hạn.
		cu = [ngay[k].get("bam") for k in sorted(ngay) if k < d.isoformat() and ngay[k].get("tt") == TT_DA_GUI]
		chu, bam, _d = soan(bay_gio, cu[-1] if cu else None, gui_lai,
			gui_muon=bay_gio.astimezone(MUI_GIO_VN).hour >= GIO_GUI + 1)
		# Dấu đang gửi lưu và commit TRƯỚC lời gọi Telegram.
		bg.update(tt=TT_DANG_GUI, luc=bay_gio.isoformat(), loi="")
		if gui_lai:
			bg["da_gui_lai"] = 1
		ngay[d.isoformat()] = bg
		_luu_tt(tt)
		frappe.db.commit()
		kq, loi, mid = gui(cfg["token"], cfg["chat"], chu)
		tt = _tt_lich()
		ngay = tt.setdefault("ngay", {})
		bg = dict(ngay.get(d.isoformat()) or bg)
		bg.update(tt=kq, loi=che(loi, (cfg["token"],)), luc=_bay_gio().isoformat(), bam=bam)
		if mid:
			bg["mid"] = mid
		ngay[d.isoformat()] = bg
		_luu_tt(tt)
		frappe.db.commit()
		if kq != TT_DA_GUI:
			frappe.log_error(che(loi, (cfg["token"],)), "Bản tin sáng Telegram chưa gửi được %s" % d)
		return {"tt": kq, "loi": loi}
	finally:
		frappe.db.sql("select release_lock(%s)", (KHOA,))


def _kiem_xem():
	if not (set(frappe.get_roles()) & QUYEN_XEM):
		frappe.throw("Bạn chưa có quyền xem bản tin sáng.", frappe.PermissionError)


@frappe.whitelist(allow_guest=True, methods=["GET"])
def nhip():
	"""Điểm nhịp công khai cho máy giám sát ngoài: chỉ ngày và trạng thái."""
	return nhip_ra_ngoai(_tt_lich(), _bay_gio(), _bat())


@frappe.whitelist()
def xem_truoc():
	"""Xem chữ bản tin hôm nay mà KHÔNG gửi, không ghi trạng thái."""
	_kiem_xem()
	chu, _bam, d = soan()
	tt = _tt_lich()
	return {"chu": chu, "ngay": str(d), "trang_thai": (tt.get("ngay") or {}).get(str(d)) or {}, "bat": _bat()}


@frappe.whitelist()
def tai_bang(tu=None, den=None, dinh_dang="csv"):
	"""Tải số Meta theo ngày, chiến dịch dạng CSV hoặc Excel (giữ luồng xuất tệp cũ)."""
	from vagabond import quang_cao_meta as Q

	Q._kiem_xem()
	den = getdate(den) if den else ngay_bao(_bay_gio())
	tu = getdate(tu) if tu else dau_thang(den)
	if tu > den:
		tu, den = den, tu
	if (den - tu).days > 366:
		frappe.throw("Chỉ tải tối đa một năm mỗi lần.")
	dong = frappe.get_all(DT, filters={"ngay": ["between", [tu, den]]}, fields=["ngay", "tai_khoan", "ten_tai_khoan",
		"chien_dich", "ten_chien_dich", "so_tien", "tien_te", "hoi_thoai", "luot_mua", "doanh_thu_meta", "co_ket_qua"],
		limit_page_length=0)
	bang = bang_xuat(dong)
	ten = "chi-phi-meta-%s-%s" % (tu, den)
	if dinh_dang == "xlsx":
		from frappe.utils.xlsxutils import make_xlsx

		frappe.response["filename"] = ten + ".xlsx"
		frappe.response["filecontent"] = make_xlsx(bang, "Chi phi Meta").getvalue()
	else:
		frappe.response["filename"] = ten + ".csv"
		frappe.response["filecontent"] = csv_tu_bang(bang).encode("utf-8")
	frappe.response["type"] = "download"


TRUONG_MOI = {
	"Vagabond Settings": [
		{"fieldname": "sec_bao_cao_sang", "fieldtype": "Section Break", "insert_after": "meta_ads_ma_sua",
			"label": "Bản tin sáng Telegram cho giám đốc (Meta và tiến độ việc Marketing)"},
		{"fieldname": "bao_cao_sang_bat", "fieldtype": "Check", "insert_after": "sec_bao_cao_sang",
			"label": "Bật bản tin sáng 08:00",
			"description": "Mỗi ngày 08:00 gửi một bản tin Telegram: chi tiêu Meta hôm qua, lũy kế tháng, doanh thu theo Meta "
				"(ước tính), hội thoại, lượt mua và tiến độ việc Marketing trên GitHub. Gửi cả khi không có gì thay đổi."},
		{"fieldname": "bao_cao_sang_tg_token", "fieldtype": "Password", "insert_after": "bao_cao_sang_bat",
			"label": "Mã bot Telegram",
			"description": "Giám đốc tự tạo bot ở BotFather (hoặc dùng bot đang có) rồi tự dán vào đây. Hệ thống chỉ dùng ở máy chủ."},
		{"fieldname": "bao_cao_sang_tg_chat", "fieldtype": "Data", "insert_after": "bao_cao_sang_tg_token",
			"label": "Mã chat Telegram nhận bản tin",
			"description": "Dãy số chat riêng 1:1 của giám đốc với bot (nhắn bot một câu trước). Không nhận nhóm, kênh."},
		{"fieldname": "bao_cao_sang_chat_thay", "fieldtype": "Small Text", "insert_after": "bao_cao_sang_tg_chat",
			"label": "Chat Telegram tìm thấy", "read_only": 1,
			"description": "Máy đọc ở Telegram sau khi Lưu, không gửi tin. Đổi mã bot hay mã chat thì phải xác nhận lại."},
		{"fieldname": "bao_cao_sang_xac_nhan", "fieldtype": "Check", "insert_after": "bao_cao_sang_chat_thay",
			"label": "Tôi xác nhận đây là chat riêng của tôi",
			"description": "Chỉ giám đốc tích, sau khi đã thấy đúng tên mình ở ô trên. Chưa xác nhận thì bản tin không gửi."},
		{"fieldname": "bao_cao_sang_ghep", "fieldtype": "Long Text", "insert_after": "bao_cao_sang_xac_nhan",
			"label": "Chat đã ghép (hệ thống ghi)", "read_only": 1, "hidden": 1},
		{"fieldname": "col_bao_cao_sang", "fieldtype": "Column Break", "insert_after": "bao_cao_sang_ghep"},
		{"fieldname": "bao_cao_sang_gh_token", "fieldtype": "Password", "insert_after": "col_bao_cao_sang",
			"label": "Mã GitHub chỉ đọc (không bắt buộc)",
			"description": "Để trống vẫn đọc được tiến độ vì repo công khai. Chỉ dán khi bản tin báo GitHub giới hạn lượt. "
				"Tạo mã mới chỉ đọc, không dùng lại mã của GitHub Actions."},
		{"fieldname": "bao_cao_sang_trang_thai", "fieldtype": "Long Text", "insert_after": "bao_cao_sang_gh_token",
			"label": "Trạng thái bản tin sáng (hệ thống ghi)", "read_only": 1, "hidden": 1},
	],
}
