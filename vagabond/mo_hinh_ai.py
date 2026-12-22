# -*- coding: utf-8 -*-
"""MỘT nguồn cho tên mô hình AI và thân yêu cầu gửi Anthropic (v745).

08/12/2026 màn Hồ sơ ứng viên báo "Không có mô hình tên claude-sonnet-4-5".
Anthropic ngừng phục vụ Claude Sonnet 4.5 từ 30/11/2026: gọi tên đó trả 404.
Tên cũ nằm ở mặc định trong tro_ly.py, nên mọi chỗ gọi AI (trợ lý hướng dẫn,
đọc hồ sơ tuyển dụng, AI soạn chữ bài đăng, trợ lý soạn câu trả lời khách)
cùng hỏng một lúc khi ô Mô hình trong Cài đặt để trống.

Bản này gom về một chỗ:
- MO_HINH_MAC_DINH: mô hình dùng khi ô Mô hình để trống.
- chon_mo_hinh(): đọc ô Mô hình; tên đã bị ngừng thì tự đổi sang bản thay thế,
  để người điền tay tên cũ không làm hỏng AI lần nữa.
- than_yeu_cau(): dựng thân yêu cầu đúng theo đời mô hình. Đời mới (Sonnet 5.5,
  Opus 5.5, Haiku 5.5...) từ chối temperature khác mặc định (lỗi 400) và có suy
  nghĩ trước khi trả lời, suy nghĩ tính vào max_tokens.
- doc_chu(): ghép các khối chữ của câu trả lời, bỏ khối suy nghĩ.

Mọi hàm ở đây THUẦN, không chạm Frappe, để ca kiểm chạy được trên CI.
"""

import queue
import re
import threading

MO_HINH_MAC_DINH = "claude-sonnet-5-5"
# Mô hình rẻ nhất đọc được ảnh: một nguồn cho mọi việc đọc ảnh (đọc sổ công thức v880, đọc tem máy
# v889). Đổi mô hình rẻ thì đổi ở đây.
MO_HINH_DOC_ANH = "claude-haiku-5-5"

# Tên đã bị Anthropic ngừng phục vụ (gọi trả 404) và bản thay thế cùng hạng.
DA_NGUNG = {
	"claude-sonnet-4-5": "claude-sonnet-5-5",
	"claude-sonnet-4-5-20250929": "claude-sonnet-5-5",
	"claude-sonnet-4-0": "claude-sonnet-5-5",
	"claude-sonnet-4-20250514": "claude-sonnet-5-5",
	"claude-opus-4-0": "claude-opus-5-5",
	"claude-opus-4-20250514": "claude-opus-5-5",
	"claude-opus-4-1": "claude-opus-5-5",
	"claude-opus-4-1-20250805": "claude-opus-5-5",
	"claude-3-7-sonnet-latest": "claude-sonnet-5-5",
	"claude-3-7-sonnet-20250219": "claude-sonnet-5-5",
	"claude-3-5-sonnet-latest": "claude-sonnet-5-5",
	"claude-3-5-sonnet-20241022": "claude-sonnet-5-5",
	"claude-3-5-sonnet-20240620": "claude-sonnet-5-5",
	"claude-3-5-haiku-latest": "claude-haiku-5-5",
	"claude-3-5-haiku-20241022": "claude-haiku-5-5",
	"claude-3-haiku-20240307": "claude-haiku-5-5",
	"claude-3-opus-latest": "claude-opus-5-5",
	"claude-3-opus-20240229": "claude-opus-5-5",
}

# Đời cũ còn được phục vụ: nhận temperature, KHÔNG nhận output_config.effort
# (Haiku 4.5) hoặc nhận nhưng không bắt buộc. Tên không khớp mẫu này coi là đời
# mới: bỏ temperature, đặt effort thấp, chừa chỗ cho suy nghĩ.
_DOI_CU = re.compile(r"^claude-(haiku-4-5|sonnet-4-6|opus-4-[56])(\b|-)")

# Mức suy nghĩ: trả lời theo tư liệu, đọc hồ sơ, soạn chữ đều là việc ngắn.
MUC_SUY_NGHI = "low"
MUC_HOP_LE = ("low", "medium", "high")
# Chỗ chừa thêm cho suy nghĩ (tính vào max_tokens dù không trả chữ về).
CHO_SUY_NGHI = 4000


def chon_mo_hinh(gia_tri):
	"""THUẦN: tên mô hình sẽ gọi từ ô Mô hình trong Cài đặt.

	Để trống thì dùng mặc định. Tên đã bị ngừng thì đổi sang bản thay thế."""
	m = str(gia_tri or "").strip()
	if not m:
		return MO_HINH_MAC_DINH
	return DA_NGUNG.get(m.lower(), m)


def doi_moi(mo_hinh):
	"""THUẦN: True nếu mô hình thuộc đời mới (không nhận temperature tuỳ chỉnh)."""
	return not _DOI_CU.match(str(mo_hinh or "").strip().lower())


# ==================== v874: cache lời gọi AI (anh Việt 16/12/2026) ====================
#
# 16/12/2026 chi AI 11,3 USD một ngày, ~13 nghìn token vào mỗi lượt, không lượt nào đọc cache.
# Phần lớn mỗi lượt là phần KHÔNG đổi giữa các lượt: luật, sổ tay trả lời khách, danh sách món.
# Anthropic cho đánh dấu "cache_control" để lượt sau đọc lại phần đầu giống hệt với giá thấp
# (Sonnet 5.5: 0,05 lần giá vào). Phần đầu phải GIỐNG TỪNG BYTE: giờ phút, hội thoại phải nằm SAU
# điểm đánh dấu. TTL 1 giờ: khách nhắn rải rác, khoảng cách hai lượt cùng phần đầu hay quá 5 phút.
CACHE_TTL = "1h"


def khoi_cache(chu, ttl=CACHE_TTL):
	"""THUẦN: một khối chữ có đánh dấu cache (phần đầu không đổi giữa các lượt)."""
	return {"type": "text", "text": chu, "cache_control": {"type": "ephemeral", "ttl": ttl}}


class HaiPhan(tuple):
	"""Lời người hỏi tách hai phần: (phần không đổi giữa các lượt, phần đổi theo lượt).
	Là tuple nên chỗ cần chuỗi gọi chuoi() để ghép lại đúng thứ tự."""

	def __new__(cls, on_dinh, thay_doi):
		return tuple.__new__(cls, (on_dinh or "", thay_doi or ""))

	def chuoi(self):
		return self[0] + self[1]


def chuoi_nguoi(noi_dung):
	"""THUẦN: lời người hỏi dạng chuỗi (đường không dùng cache, ví dụ Meta Model API)."""
	return noi_dung.chuoi() if isinstance(noi_dung, HaiPhan) else noi_dung


def noi_dung_cache(noi_dung):
	"""THUẦN: HaiPhan thành hai khối, khối đầu có đánh dấu cache. Phần đầu rỗng thì gửi chuỗi
	như cũ. Kiểu khác (chuỗi, danh sách khối ảnh/PDF) giữ nguyên."""
	if not isinstance(noi_dung, HaiPhan):
		return noi_dung
	if not noi_dung[0]:
		return noi_dung[1]
	khoi = [khoi_cache(noi_dung[0])]
	if noi_dung[1]:
		khoi.append({"type": "text", "text": noi_dung[1]})
	return khoi


def than_yeu_cau(mo_hinh, he_thong, noi_dung, dai, nhiet_do=None, muc=None, cache=False):
	"""THUẦN: thân yêu cầu POST /v1/messages.

	noi_dung: chuỗi hoặc danh sách khối (ảnh, PDF, chữ) của lượt người hỏi.
	dai: số token tối đa cho phần chữ trả về.
	nhiet_do: chỉ gửi cho đời cũ; đời mới trả 400 nếu gửi giá trị khác mặc định.
	muc: mức suy nghĩ cho đời mới (low, medium, high); None là MUC_SUY_NGHI. v774: viết
	bài đăng dùng medium, các việc khác giữ low.
	cache: v874, đánh dấu cache câu dặn hệ thống (luật) và phần đầu HaiPhan. Chỉ bật cho việc gọi
	lặp lại nhiều lần một ngày (trả lời khách, Gợi ý, Điền đơn); việc gọi lẻ (hồ sơ, bài đăng)
	để tắt vì ghi cache 1 giờ tốn gấp đôi giá vào mà không có lượt sau đọc lại."""
	if cache:
		he = [khoi_cache(he_thong)] if he_thong else he_thong
		nd = noi_dung_cache(noi_dung)
	else:
		he, nd = he_thong, chuoi_nguoi(noi_dung)
	than = {
		"model": mo_hinh,
		"max_tokens": int(dai),
		"system": he,
		"messages": [{"role": "user", "content": nd}],
	}
	if doi_moi(mo_hinh):
		than["max_tokens"] = int(dai) + CHO_SUY_NGHI
		than["output_config"] = {"effort": muc if muc in MUC_HOP_LE else MUC_SUY_NGHI}
	elif nhiet_do is not None:
		than["temperature"] = nhiet_do
	return than


def doc_chu(goi):
	"""THUẦN: ghép các khối chữ của câu trả lời; bỏ khối suy nghĩ và khối khác."""
	return "\n".join(x.get("text") or "" for x in ((goi or {}).get("content") or [])
		if isinstance(x, dict) and x.get("type") == "text")


# ==================== v746: ô chọn mô hình, tự thay khi bị ngừng ====================
#
# Anh Việt 08/12/2026: "Lỡ sonnet 5.5 cũng bị khai tử thì sao? Em làm ô trong
# cài đặt để anh chọn mô hình được không?". Hai việc:
# - Màn Cài đặt trợ lý chọn mô hình từ danh sách Anthropic trả về (GET
#   /v1/models), không gõ tay. Danh sách đó chỉ có mô hình còn phục vụ.
# - Mô hình đang dùng bị ngừng (404 not_found_error): hệ thống tự gọi lại MỘT
#   lần bằng bản mới nhất cùng dòng, ghi Error Log và để cảnh báo trên màn
#   Cài đặt, AI không bị tắt.

API_DS = "https://api.anthropic.com/v1/models"
# Đọc đủ danh sách (Codex loại 2: không chỉ trang đầu). Mỗi trang 100.
TRANG = 100
TRAN_TRANG = 10
KHOA_CANH_BAO = "vgb_mo_hinh_tu_thay"
GIU_CANH_BAO = 30 * 86400

_DONG = re.compile(r"^claude-(?:\d+-\d+-|\d+-)?(opus|sonnet|haiku|fable|mythos)\b")
MO_TA_DONG = {
	"sonnet": "Cân bằng giữa chất lượng và chi phí.",
	"opus": "Hiểu sâu, viết kỹ hơn. Chậm hơn và đắt hơn Sonnet.",
	"haiku": "Nhanh và rẻ nhất. Hợp câu trả lời ngắn, dễ sai ở việc khó.",
	"fable": "Mạnh nhất, đắt nhất. Chỉ dùng khi bộ phận kỹ thuật dặn.",
	"mythos": "Chỉ dành cho tổ chức được Anthropic xác minh.",
}
THU_TU_DONG = {"sonnet": 0, "opus": 1, "haiku": 2, "fable": 3, "mythos": 4}


def dong_cua(mo_hinh):
	"""THUẦN: dòng mô hình (sonnet, opus, haiku, fable, mythos) hoặc ""."""
	m = _DONG.match(str(mo_hinh or "").strip().lower())
	return m.group(1) if m else ""


def ten_hien(mo_hinh):
	"""THUẦN: tên đọc được, ví dụ claude-sonnet-5-5 thành Claude Sonnet 5.5."""
	m = str(mo_hinh or "").strip()
	k = re.match(r"^claude-(opus|sonnet|haiku|fable|mythos)-(\d+)(?:-(\d{1,2}))?(?:-\d{8})?$", m.lower())
	if not k:
		return m
	return "Claude %s %s%s" % (k.group(1).capitalize(), k.group(2), ("." + k.group(3)) if k.group(3) else "")


def loc_danh_sach(cac_trang):
	"""THUẦN: gộp các trang /v1/models thành danh sách cho ô chọn.

	Bỏ mô hình không thuộc Claude, mô hình trong DA_NGUNG, mô hình trùng id.
	Xếp theo dòng (Sonnet, Opus, Haiku...) rồi mới nhất trước."""
	ra, da = [], set()
	for trang in cac_trang or []:
		for x in ((trang or {}).get("data") or []):
			i = str((x or {}).get("id") or "").strip()
			d = dong_cua(i)
			if not i or not d or i in da or i.lower() in DA_NGUNG:
				continue
			da.add(i)
			ra.append({"id": i, "ten": str(x.get("display_name") or "").strip() or ten_hien(i),
				"mo_ta": MO_TA_DONG.get(d, ""), "dong": d, "tao": str(x.get("created_at") or ""),
				"mac_dinh": 1 if i == MO_HINH_MAC_DINH else 0})
	ra.sort(key=lambda r: r["tao"], reverse=True)
	ra.sort(key=lambda r: THU_TU_DONG.get(r["dong"], 9))
	return ra


def ban_thay_the(mo_hinh, danh_sach):
	"""THUẦN: mô hình thay cho một tên bị ngừng hoặc không có.

	Ưu tiên: bảng DA_NGUNG, rồi bản mới nhất CÙNG DÒNG còn trong danh sách,
	rồi mặc định nếu còn trong danh sách, rồi bản Sonnet mới nhất. Danh sách
	rỗng (không đọc được) thì trả mặc định; khi đó lần gọi lại có thể vẫn hỏng
	và người gọi nhận lỗi gốc."""
	cu = str(mo_hinh or "").strip().lower()
	co = [r for r in (danh_sach or []) if r.get("id") and r["id"].lower() != cu]
	ids = [r["id"] for r in co]
	if cu in DA_NGUNG and (not ids or DA_NGUNG[cu] in ids):
		return DA_NGUNG[cu]
	d = dong_cua(cu)
	cung = sorted([r for r in co if r.get("dong") == d], key=lambda r: r.get("tao") or "", reverse=True)
	if d and cung:
		return cung[0]["id"]
	if not ids:
		return MO_HINH_MAC_DINH
	if MO_HINH_MAC_DINH in ids:
		return MO_HINH_MAC_DINH
	son = sorted([r for r in co if r.get("dong") == "sonnet"], key=lambda r: r.get("tao") or "", reverse=True)
	return (son or co)[0]["id"]


def khong_co_mo_hinh(ma, than):
	"""THUẦN: lỗi trả về có phải "không có mô hình này" (bị ngừng, gõ sai) không."""
	try:
		ma = int(ma)
	except Exception:
		ma = 0
	loi = (than or {}).get("error") if isinstance(than, dict) else None
	kieu = (loi or {}).get("type") if isinstance(loi, dict) else ""
	chu = str((loi or {}).get("message") or "").lower() if isinstance(loi, dict) else str(than or "").lower()
	return ma == 404 and (kieu == "not_found_error" or "model" in chu) and "model" in chu


def lay_danh_sach(rq, khoa, cho=15):
	"""Đọc mọi trang /v1/models. Trả (danh sách đã lọc, câu lỗi hoặc "")."""
	cac_trang, sau = [], None
	for _ in range(TRAN_TRANG):
		tham = {"limit": TRANG}
		if sau:
			tham["after_id"] = sau
		r = rq.get(API_DS, params=tham, headers={"x-api-key": khoa, "anthropic-version": "2023-06-01"}, timeout=cho)
		if r.status_code >= 400:
			try:
				than = r.json()
			except Exception:
				than = (r.text or "")[:500]
			from vagabond import tro_ly_loi
			return loc_danh_sach(cac_trang), tro_ly_loi.loi_mo_hinh(r.status_code, than)
		j = r.json() or {}
		cac_trang.append(j)
		if not j.get("has_more") or not j.get("last_id"):
			break
		sau = j.get("last_id")
	return loc_danh_sach(cac_trang), ""


class TraLoiVuotTran(object):
	"""v822: câu trả lời giả khi trần chi AI mỗi ngày đã chạm. Mã 429 để mọi người gọi đi đúng
	đường lỗi sẵn có (r.status_code >= 400); tro_ly_loi đọc kiểu vuot_tran_ngay ra câu báo."""

	status_code = 429
	vuot_tran = True

	def __init__(self, cau):
		self.text = cau
		self._than = {"type": "error", "error": {"type": KIEU_VUOT_TRAN, "message": cau}}

	def json(self):
		return self._than


KIEU_VUOT_TRAN = "vuot_tran_ngay"

# v872 (16/12/2026): tài khoản Anthropic hết số dư thì mọi lần gọi đều trả 400 "credit balance
# is too low". Trước bản này, Gợi ý cho Sales (mỗi phút) và trợ lý soạn câu (mỗi tin khách) vẫn
# gọi đều đặn, mỗi lần một dòng Error Log: 169 dòng ValueError chiều 16/12. Bây giờ lần đầu thấy
# hết số dư thì nghỉ gọi NGHI_HET_SO_DU giây (nạp xong tự chạy lại ở lượt sau), và chỉ ghi MỘT
# dòng Error Log trong BAO_LAI_HET_SO_DU giây.
KIEU_HET_SO_DU = "het_so_du"
KHOA_HET_SO_DU = "vgb_ai_het_so_du"
KHOA_DA_BAO_HET_SO_DU = "vgb_ai_het_so_du_da_bao"
NGHI_HET_SO_DU = 15 * 60
BAO_LAI_HET_SO_DU = 6 * 3600
TIEU_DE_HET_SO_DU = "mo_hinh_ai: het so du Anthropic"
CAU_NGAN_HET_SO_DU = "Tài khoản AI của tiệm hết số dư, quản trị nạp thêm; trong lúc chờ Sales trả lời tay."


class TraLoiTamDung(object):
	"""v872: câu trả lời giả khi máy đang nghỉ gọi vì hết số dư. Mã 400 để mọi người gọi đi đúng
	đường lỗi sẵn có; tro_ly_loi đọc kiểu het_so_du ra câu nạp tiền."""

	status_code = 400
	tam_dung = True

	def __init__(self):
		from vagabond import tro_ly_loi

		self._than = {"type": "error", "error": {"type": KIEU_HET_SO_DU, "message": CAU_NGAN_HET_SO_DU}}
		self.text = tro_ly_loi.loi_mo_hinh(400, self._than)

	def json(self):
		return self._than


def _doc_than(r):
	try:
		return r.json()
	except Exception:
		return getattr(r, "text", "")


def _dang_het_so_du():
	try:
		import frappe
		return bool(frappe.cache().get_value(KHOA_HET_SO_DU))
	except Exception:
		return False


def _ghi_het_so_du():
	"""Bật cờ nghỉ gọi và ghi MỘT dòng Error Log cho cả đợt hết số dư. Hỏng thì bỏ qua."""
	try:
		import frappe
		ca = frappe.cache()
		ca.set_value(KHOA_HET_SO_DU, 1, expires_in_sec=NGHI_HET_SO_DU)
		if ca.get_value(KHOA_DA_BAO_HET_SO_DU):
			return
		ca.set_value(KHOA_DA_BAO_HET_SO_DU, 1, expires_in_sec=BAO_LAI_HET_SO_DU)
		# v904: cờ trong cache không đủ (site 18/12: 141 dòng/24 giờ), nên giãn thêm theo chính
		# bảng Error Log: đã có dòng cùng tiêu đề trong BAO_LAI_HET_SO_DU giây thì thôi ghi.
		from vagabond import loi_gian

		loi_gian.ghi(TIEU_DE_HET_SO_DU, "Tài khoản Anthropic hết số dư (API trả 'credit balance is too low'). Máy nghỉ gọi AI %d phút "
			"mỗi lần rồi tự thử lại; nạp thêm ở console.anthropic.com, mục Billing. Dòng này ghi tối đa "
			"một lần mỗi %d giờ." % (NGHI_HET_SO_DU // 60, BAO_LAI_HET_SO_DU // 3600), gio=BAO_LAI_HET_SO_DU // 3600, fr=frappe)
	except Exception:
		pass


def _kiem_tran(viec):
	try:
		from vagabond import chi_phi_ai
		return chi_phi_ai.kiem_tran(viec)
	except Exception:
		return ""


def _ghi_chi_phi(viec, mo_hinh, r):
	try:
		usage = (r.json() or {}).get("usage")
	except Exception:
		return
	try:
		from vagabond import chi_phi_ai
		chi_phi_ai.ghi(viec, mo_hinh, usage)
	except Exception:
		pass


class CoHan:
	"""requests có HẠN TỔNG: mọi lời gọi qua nó, kể cả đọc danh sách mô hình và gọi lại khi đổi mô hình
	trong goi(), chỉ được chờ phần thời gian còn lại tới het_luc. Hết giờ thì ném rq.Timeout như một
	lần chờ quá lâu bình thường, không đưa timeout âm cho requests (Codex #952).

	timeout của requests tính cho TỪNG lời gọi, nên một lượt goi() đổi mô hình có thể chờ gấp mấy lần. Trong
	một lời gọi nó cũng chỉ tính từng quãng chờ dữ liệu: phản hồi về nhỏ giọt thì không bao giờ hết giờ
	(Codex #950). Nên lời gọi chạy ở luồng phụ, luồng chính chỉ chờ tới hạn, bao cả lúc kết nối, nhận đầu
	và nhận thân. Luồng phụ chỉ gọi mạng, không chạm Frappe; quá hạn thì bỏ kết quả của nó."""

	def __init__(self, rq, het_luc, dong_ho):
		self._rq, self._het_luc, self._dong_ho = rq, het_luc, dong_ho

	def _goi(self, ham, *a, **k):
		con = self._het_luc - self._dong_ho()
		if con < 1:
			raise self._rq.Timeout("het han tong")
		k["timeout"] = min(k.get("timeout") or con, con)
		hop = queue.Queue(1)

		def chay():
			try:
				hop.put((ham(*a, **k), None))
			except BaseException as e:
				hop.put((None, e))

		threading.Thread(target=chay, daemon=True).start()
		try:
			r, loi = hop.get(timeout=con)
		except queue.Empty:
			raise self._rq.Timeout("het han tong") from None
		if loi is not None:
			raise loi
		return r

	def get(self, *a, **k):
		return self._goi(self._rq.get, *a, **k)

	def post(self, *a, **k):
		return self._goi(self._rq.post, *a, **k)


def goi(rq, khoa, mo_hinh, dung_than, cho, api="https://api.anthropic.com/v1/messages", viec="khac"):
	"""Gọi /v1/messages. Mô hình không có (bị ngừng) thì tự gọi lại MỘT lần bằng
	bản thay thế, ghi cảnh báo. Trả (phản hồi, tên mô hình thật đã dùng).

	dung_than(ten_mo_hinh) dựng thân yêu cầu cho đúng tên đó (đời mới, đời cũ
	khác nhau). Lỗi mạng để người gọi tự bắt như trước.

	v822: viec là mã việc trong chi_phi_ai_thuan.TEN_VIEC. Trước khi gọi hỏi trần chi mỗi ngày
	(chạm trần thì trả TraLoiVuotTran, không gọi mạng); gọi xong thì ghi chi phí lần gọi đó."""
	cau = _kiem_tran(viec)
	if cau:
		return TraLoiVuotTran(cau), mo_hinh
	# v872: đang nghỉ vì hết số dư thì không gọi mạng.
	if _dang_het_so_du():
		return TraLoiTamDung(), mo_hinh
	r, mo_hinh = _goi_that(rq, khoa, mo_hinh, dung_than, cho, api)
	if getattr(r, "status_code", 500) < 400:
		_ghi_chi_phi(viec, mo_hinh, r)
		return r, mo_hinh
	from vagabond import tro_ly_loi

	if tro_ly_loi.la_het_so_du(_doc_than(r)):
		_ghi_het_so_du()
		return TraLoiTamDung(), mo_hinh
	return r, mo_hinh


def _goi_that(rq, khoa, mo_hinh, dung_than, cho, api):
	tieu_de = {"x-api-key": khoa, "anthropic-version": "2023-06-01", "content-type": "application/json"}
	# Đã biết tên này bị ngừng (cảnh báo còn hạn): gọi thẳng bản thay thế, khỏi
	# mất một lượt 404 ở mọi câu hỏi cho tới khi người quản lý chọn lại.
	da_thay = doc_canh_bao()
	if da_thay and da_thay.get("cu") == mo_hinh and da_thay.get("moi"):
		mo_hinh = da_thay["moi"]
	r = rq.post(api, headers=tieu_de, data=_json(dung_than(mo_hinh)), timeout=cho)
	if r.status_code != 404:
		return r, mo_hinh
	try:
		than = r.json()
	except Exception:
		than = r.text
	if not khong_co_mo_hinh(r.status_code, than):
		return r, mo_hinh
	try:
		ds, _loi = lay_danh_sach(rq, khoa)
	except Exception:
		ds = []
	moi = ban_thay_the(mo_hinh, ds)
	r2 = rq.post(api, headers=tieu_de, data=_json(dung_than(moi)), timeout=cho)
	if r2.status_code < 400:
		_ghi_canh_bao(mo_hinh, moi)
		return r2, moi
	return r, mo_hinh


def _json(v):
	import json
	return json.dumps(v)


def _ghi_canh_bao(cu, moi):
	"""Ghi Error Log và cảnh báo cho màn Cài đặt trợ lý. Hỏng thì bỏ qua."""
	try:
		import frappe
		frappe.cache().set_value(KHOA_CANH_BAO, {"cu": cu, "moi": moi}, expires_in_sec=GIU_CANH_BAO)
		frappe.log_error(title="mo_hinh_ai: tu doi mo hinh", message="Mô hình %s không còn, hệ thống tự dùng %s." % (cu, moi))
	except Exception:
		pass


def doc_canh_bao():
	try:
		import frappe
		v = frappe.cache().get_value(KHOA_CANH_BAO)
		return v if isinstance(v, dict) and v.get("cu") else None
	except Exception:
		return None


def xoa_canh_bao():
	try:
		import frappe
		frappe.cache().delete_value(KHOA_CANH_BAO)
	except Exception:
		pass


# ---------------------------------------------------------------- v811 Meta Model API (Muse)
# Anh Việt 14/12/2026 đồng ý thêm Muse Ember để SO trên bộ đề Trợ lý trả lời khách (#774 mục 7.3).
# Meta Model API nhận đúng kiểu Anthropic Messages ở https://api.meta.ai (tài liệu dev.meta.ai,
# đọc 14/12/2026). Chỉ bộ đề gọi đường này; câu gửi khách vẫn dùng ô Mô hình chung.
API_META = "https://api.meta.ai/v1/messages"
MO_HINH_META = ("muse-ember-1.1", "muse-ember-1.0")


def la_meta(mo_hinh):
	"""THUẦN: tên mô hình của Meta Model API (muse-...)."""
	return str(mo_hinh or "").strip().lower().startswith("muse-")


def tieu_de_meta(khoa):
	"""THUẦN: tiêu đề yêu cầu tới Meta Model API (khoá kiểu Bearer và x-api-key)."""
	return {"Authorization": "Bearer " + khoa, "x-api-key": khoa, "anthropic-version": "2023-06-01",
		"content-type": "application/json"}


def than_meta(mo_hinh, he_thong, noi_dung, dai):
	"""THUẦN: thân yêu cầu kiểu Messages cho Meta: không temperature, không output_config."""
	return {"model": str(mo_hinh).strip(), "max_tokens": int(dai), "system": he_thong,
		"messages": [{"role": "user", "content": noi_dung}]}
