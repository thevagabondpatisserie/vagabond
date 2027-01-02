"""v1092 (anh Việt 27/12/2026): Hannari sai ảnh trong app dù web đã sửa ba lần.

Web đọc thẻ Bánh, app đọc hồ sơ món (Item.image), hai nơi không nối nhau. Các ca
chạy hàm THẬT banh_web.luu, them_anh, bu_anh_mon với tầng Frappe giả.
"""
import json
import sys
import types
from unittest.mock import patch

from vagabond import banh_web as bw
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_banh_web_644 import _Doc

DUNG, SAI, NGOAI = "/files/web-dung.jpg", "/files/sp-bawc00098565623.jpg", "https://anh.vi-du/bia.webp"


def _chay(viec, anh, mon, tai=b""):
	"""Chạy `viec(bw)` trên một thẻ Hannari giả. Trả (kết quả, {mã: ảnh}, nhật ký lỗi)."""
	mon, loi = dict(mon), []
	bg = _Doc({"khoa": "hannari", "ten": "Hannari", "trang_thai": bw.DANG_HIEN, "ma_hang": "\n".join(mon),
		"anh": json.dumps([{"url": u, "bam": ""} for u in anh])}, name="BW-1")

	def get_all(dt, **k):
		return [{"name": m, "image": a} for m, a in mon.items()] if dt == "Item" else ["BW-1"]

	def set_value(dt, ten, o, gt):
		la("chỉ ghi ô ảnh của hồ sơ món", (dt, o), ("Item", "image"))
		mon[ten] = gt
	f = types.SimpleNamespace(get_all=get_all, get_doc=lambda *a: bg, db=types.SimpleNamespace(set_value=set_value),
		utils=types.SimpleNamespace(cint=lambda x: int(x or 0)), generate_hash=lambda length=12: "a" * length,
		log_error=lambda **k: loi.append(k["title"]), get_traceback=lambda: "",
		throw=lambda m, *a, **k: (_ for _ in ()).throw(Exception(m)))
	luu_tep = types.SimpleNamespace(save_file=lambda ten, *a, **k: types.SimpleNamespace(file_url="/files/" + ten))
	from vagabond import anh_web
	with patch.object(bw, "frappe", f), patch.object(bw, "_kiem_marketing", lambda: None), \
			patch.object(bw, "_doc_khoa", lambda k: bg), patch.object(bw, "ds_bien_tap", lambda: {"banh": [], "dem": {}}), \
			patch.object(bw, "bam_url", lambda u: ""), patch.object(bw, "_byte_anh", lambda u: tai), \
			patch.object(anh_web, "thu_nho_anh", lambda b: (b, "jpg")), \
			patch.dict(sys.modules, {"frappe.utils.file_manager": luu_tep,
				"vagabond.indexnow": types.SimpleNamespace(bao_doi=lambda *a: None)}):
		return viec(), mon, loi


def _luu(*u):
	return lambda: bw.luu("hannari", [{"url": x} for x in u], "", "", bw.DANG_HIEN)


MON = {"BAWC00023": DUNG, "BAWC00024": SAI, "BAWC00098": SAI}


@ca("v1092 Hannari: đổi ảnh bìa ở thẻ Bánh thì ảnh món của MỌI size trong app đổi theo")
def _():
	r, mon, loi = _chay(_luu(DUNG, SAI), [SAI, DUNG], MON)
	la("mọi size mang ảnh bìa mới", mon, dict.fromkeys(MON, DUNG))
	la("báo số món đã đổi, không lỗi", (r["anh_app"], loi), (2, []))


@ca("v1092 lưu thẻ Bánh mà không đổi ảnh bìa thì không đụng ảnh món")
def _():
	r, mon, _l = _chay(_luu(DUNG), [DUNG, SAI], MON)
	la("giữ nguyên", (r["anh_app"], mon), (0, MON))


@ca("v1092 ảnh đầu tiên tải lên là ảnh bìa: món nhận ngay; ảnh thứ hai thì không")
def _():
	_r, mon, _l = _chay(lambda: bw.them_anh("hannari", DUNG), [], MON)
	la("ảnh đầu", mon, dict.fromkeys(MON, DUNG))
	_r, mon, _l = _chay(lambda: bw.them_anh("hannari", "/files/web-hai.jpg"), [DUNG], MON)
	la("ảnh hai", mon, MON)


@ca("v1092 ảnh bìa nằm ngoài: tải về máy chủ mình, tên tệp không bị nhận là bản chép sp-; tải hỏng thì vẫn lưu thẻ và báo")
def _():
	from vagabond.anh_web import la_anh_pancake_da_chep
	r, mon, _l = _chay(_luu(NGOAI, DUNG), [DUNG, NGOAI], MON, tai=b"anh")
	dung("ảnh nằm trên máy chủ mình", all(a.startswith("/files/web-") for a in mon.values()))
	dung("là ảnh người chọn", not la_anh_pancake_da_chep(mon["BAWC00024"]))
	la("đủ ba size", r["anh_app"], 3)
	r, mon, loi = _chay(_luu(NGOAI, DUNG), [DUNG, NGOAI], MON)
	la("hỏng: món giữ ảnh cũ, có báo", (r["anh_app"], mon, len(loi)), (-1, MON, 1))


@ca("v1092 đưa ảnh vào app bị lỗi: lần Lưu bánh sau tự thử lại, bánh vẫn hiện, xong thì thôi")
def _():
	def viec():
		ra, tai = [], {"b": b""}
		with patch.object(bw, "_byte_anh", lambda u: tai["b"]):
			ra.append(_luu(NGOAI, DUNG)()["anh_app"])
			ra.append(_luu(NGOAI, DUNG)()["anh_app"])
			tai["b"] = b"anh"
			ra.append(_luu(NGOAI, DUNG)()["anh_app"])
			tai["b"] = b""
			ra.append(_luu(NGOAI, DUNG)()["anh_app"])
		return ra, bw._doc_khoa("hannari")
	(ra, bg), mon, _l = _chay(viec, [DUNG, NGOAI], MON)
	la("lỗi, vẫn lỗi, thử lại được, rồi không đụng nữa", ra, [-1, -1, 3, 0])
	dung("mọi size nhận ảnh", all(a.startswith("/files/web-") for a in mon.values()))
	la("bánh vẫn hiện, không còn dấu", (bg.trang_thai, [x.get(bw.CHO_APP) for x in bw.doc_anh(bg.anh)]), (bw.DANG_HIEN, [None, None]))


@ca("v1092 ảnh đầu tiên tải lên mà app lỗi: Lưu bánh thử lại; đổi bìa khác thì dấu cũ mất")
def _():
	def viec():
		loi = bw.them_anh("hannari", NGOAI)["anh_app"]
		with patch.object(bw, "_byte_anh", lambda u: b"anh"):
			return loi, _luu(NGOAI)()["anh_app"]
	r, _m, _l = _chay(viec, [], MON)
	la("lỗi rồi được", r, (-1, 3))

	def doi():
		_luu(NGOAI, DUNG)()
		_luu(DUNG, NGOAI)()
		return bw.doc_anh(bw._doc_khoa("hannari").anh)
	r, mon, _l = _chay(doi, [DUNG, NGOAI], MON)
	la("bìa mới vào app, không ảnh nào còn dấu", (mon, [x.get(bw.CHO_APP) for x in r]), (dict.fromkeys(MON, DUNG), [None, None]))


@ca("v1092 bù ảnh: chỉ món đang trống, không đổi món đã có ảnh")
def _():
	r, mon, _l = _chay(lambda: bw.bu_anh_mon(["BW-1"]), [DUNG], {"A": "", "B": None, "C": SAI})
	la("bù hai món", (r, mon), (2, {"A": DUNG, "B": DUNG, "C": SAI}))
