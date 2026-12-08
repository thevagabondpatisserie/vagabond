# -*- coding: utf-8 -*-
"""v748: tin Zalo OA không vào Chat tư vấn khách (anh Việt 08/12/2026).

Anh nhắn "Hi em" vào OA lúc 19:49, Zalo báo đã nhận nhưng hệ thống không có tin. Nút
Test của Zalo Developers báo "Không thể kết nối với webhook": điểm nhận trả 401 vì chữ
ký không khớp. Zalo ký bằng App ID của ứng dụng giữ Webhook (ghi trong thân tin), còn
điểm nhận chỉ dùng ô Zalo App ID ở Cài đặt, có thể là ứng dụng gửi ZNS khác.

Chốt bằng hàm THẬT:
  1. chữ ký theo App ID trong tin được nhận, kể cả khi ô Cài đặt là app khác;
     khoá sai vẫn từ chối dù App ID nào;
  2. điểm nhận ghi lần gần nhất Zalo gửi về (khớp hay bị từ chối, lý do), không ghi
     khoá hay chữ ký; bị từ chối thì Error Log, cùng lý do trong 10 phút chỉ một dòng;
  3. mục Kết nối kênh hiện dòng đó (chạy thật htkKetNoiHtml).
"""

import hashlib
import json
import os
import subprocess
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import hop_thu_khach, zalo_oa  # noqa: E402

KHOA = "khoa-oa-gia"


def _ky(app, than, ts, khoa):
	return "mac=" + hashlib.sha256((app + than + ts + khoa).encode("utf-8")).hexdigest()


class D(dict):
	__getattr__ = dict.get


@ca("v748 chữ ký Zalo: App ID trong tin khác ô Cài đặt vẫn khớp; khoá sai, thân bị sửa, thiếu chữ ký vẫn từ chối; lý do từ chối đúng")
def _ky_app_id():
	than = '{"app_id":"app-oa","event_name":"user_send_text","timestamp":"17"}'
	ky = _ky("app-oa", than, "17", KHOA)
	dung("ô Cài đặt là app ZNS khác: vẫn khớp theo App ID trong tin", zalo_oa.chu_ky_khop("app-oa", "app-zns", than, "17", KHOA, ky))
	dung("ô Cài đặt đúng app, tin không ghi app_id: vẫn khớp", zalo_oa.chu_ky_khop("", "app-oa", than, "17", KHOA, ky))
	dung("khoá sai: từ chối", not zalo_oa.chu_ky_khop("app-oa", "app-zns", than, "17", "khoa-khac", ky))
	dung("thân bị sửa: từ chối", not zalo_oa.chu_ky_khop("app-oa", "app-zns", than.replace("17", "18"), "17", KHOA, ky))
	dung("giả App ID trong tin mà không có khoá: từ chối", not zalo_oa.chu_ky_khop("app-gia", "app-oa", than, "17", KHOA, _ky("app-gia", than, "17", "doan")))
	dung("thiếu chữ ký: từ chối", not zalo_oa.chu_ky_khop("app-oa", "app-oa", than, "17", KHOA, ""))
	la("thứ tự thử, bỏ trùng và rỗng", zalo_oa.ds_app_kiem(" app-oa ", "app-oa"), ["app-oa"])
	la("lý do", (zalo_oa.ly_do_ky(False, ky), zalo_oa.ly_do_ky(True, ""), zalo_oa.ly_do_ky(True, ky)), ("chua_khoa", "thieu_ky", "khoa_sai"))
	dung("mỗi lý do có câu tiếng Việt", all(zalo_oa.LY_DO_KY.get(x) for x in ("chua_khoa", "thieu_ky", "khoa_sai")))
	tr = {"dung": 0, "ly_do": "khoa_sai", "luc_s": 1000}
	la("ghi Error Log: lần đầu, đổi lý do, sau khi đã khớp, quá 10 phút; không ghi lặp trong 10 phút",
		(zalo_oa.can_ghi_loi(None, "khoa_sai", 1000), zalo_oa.can_ghi_loi(tr, "thieu_ky", 1001),
			zalo_oa.can_ghi_loi(dict(tr, dung=1), "khoa_sai", 1001), zalo_oa.can_ghi_loi(tr, "khoa_sai", 1600),
			zalo_oa.can_ghi_loi(tr, "khoa_sai", 1599)),
		(True, True, True, True, False))


@ca("v748 cách ký Zalo: thử thân gốc, thân viết gọn (giữ dấu hay \\u), HMAC, mốc trong thân hay ở đầu thư; báo đúng tên cách khớp; khoá sai thì không cách nào khớp")
def _cach_ky():
	import hmac as hm

	than = '{"app_id": "app-oa", "event_name": "user_send_text", "timestamp": "17", "message": {"text": "Chào bánh"}}'
	gon = json.dumps(json.loads(than), separators=(",", ":"), ensure_ascii=False)
	gon_a = json.dumps(json.loads(than), separators=(",", ":"))
	h = lambda x: "mac=" + hashlib.sha256(x.encode("utf-8")).hexdigest()
	ca_ = {
		"goc": h("app-oa" + than + "17" + KHOA),
		"gon": h("app-oa" + gon + "17" + KHOA),
		"gon_a": h("app-oa" + gon_a + "17" + KHOA),
		"hmac": hm.new(KHOA.encode("utf-8"), ("app-oa" + than + "17").encode("utf-8"), hashlib.sha256).hexdigest(),
	}
	la("mỗi cách ra đúng tên", {k: zalo_oa.cach_ky("app-oa", "", than, ("17",), KHOA, v) for k, v in ca_.items()},
		{k: k for k in ca_})
	la("khoá sai: không cách nào khớp", [zalo_oa.cach_ky("app-oa", "", than, ("17",), "khoa-khac", v) for v in ca_.values()], [""] * 4)
	ky_dau = h("app-oa" + than + "99" + KHOA)
	la("mốc ở đầu thư khác mốc trong thân: thử cả hai", (zalo_oa.cach_ky("app-oa", "", than, ("17", "99"), KHOA, ky_dau),
		zalo_oa.cach_ky("app-oa", "", than, ("17",), KHOA, ky_dau)), ("goc", ""))
	la("thân không phải JSON: vẫn thử cách gốc, không lỗi", zalo_oa.cach_ky("a", "", "x", ("1",), KHOA, h("ax1" + KHOA)), "goc")


def _goi(than, ky, khoa, bo_nho, nhat_ky, xl, moc=""):
	fr = zalo_oa.frappe
	fr.local.response = {}
	r = types.SimpleNamespace(get_value=lambda k: bo_nho.get(k), set_value=lambda k, v, expires_in_sec=None: bo_nho.__setitem__(k, v))
	req = types.SimpleNamespace(get_data=lambda as_text=False: than)
	with um.patch.object(fr, "request", req, create=True), \
			um.patch.object(fr, "get_request_header", lambda k: {"X-ZEvent-Signature": ky, "X-ZEvent-Timestamp": moc}.get(k, ""), create=True), \
			um.patch.object(fr, "cache", lambda: r), \
			um.patch.object(fr, "log_error", lambda title=None, message=None, **k: nhat_ky.append((title, message)), create=True), \
			um.patch.object(zalo_oa, "_cfg", lambda: D(zalo_app_id="app-zns")), \
			um.patch("vagabond.lib.key", lambda c, f: khoa if f == "zalo_oa_khoa_webhook" else ""), \
			um.patch.object(zalo_oa, "xu_ly_su_kien", lambda g: xl.append(g) or ""), \
			um.patch.object(hop_thu_khach, "nhan_zalo", lambda g: 1), \
			um.patch.object(fr.db, "commit", lambda: None):
		kq = zalo_oa.nhan_su_kien()
		dk = zalo_oa.dau_ky()
	return kq, fr.local.response.get("http_status_code"), dk


@ca("v748 điểm nhận Zalo: tin ký bằng app giữ Webhook (khác ô Cài đặt) được nhận và ghi Nhận được; khoá sai thì 401, ghi Bị từ chối kèm lý do, một dòng Error Log trong 10 phút, không lộ khoá")
def _diem_nhan():
	than = '{"app_id":"app-oa","event_name":"user_send_text","timestamp":"17","sender":{"id":"U1"},"message":{"msg_id":"m1","text":"Hi em"}}'
	bo, nk, xl = {}, [], []
	kq, ma, dk = _goi(than, _ky("app-oa", than, "17", KHOA), KHOA, bo, nk, xl)
	la("ký bằng app giữ Webhook: nhận, chuyển sang Chat tư vấn khách", (kq, ma, len(xl)), ({"ok": 1, "loai": "tin_nhan"}, None, 1))
	la("dấu: Nhận được", (dk["dung"], dk["su_kien"], dk["ly_do"], bool(dk["luc"])), (1, "user_send_text", "", True))
	xl.clear()
	kq, ma, dk = _goi(than, _ky("app-oa", than, "17", "khoa-zalo-that-khac"), KHOA, bo, nk, xl)
	la("khoá sai: 401, không xử lý", (kq, ma, xl), ({"ok": 0}, 401, []))
	la("dấu: Bị từ chối, lý do khoá sai", (dk["dung"], dk["ly_do"], dk["chu"] == zalo_oa.LY_DO_KY["khoa_sai"]), (0, "khoa_sai", True))
	la("một dòng Error Log, nói App ID trong tin và có khớp ô Cài đặt không", (len(nk), "app-oa" in nk[0][1], "khớp App ID trong tin: không" in nk[0][1]), (1, True, True))
	_goi(than, _ky("app-oa", than, "17", "khoa-zalo-that-khac"), KHOA, bo, nk, xl)
	la("Zalo bắn lại trong 10 phút: không thêm dòng Error Log", len(nk), 1)
	lo = json.dumps(bo, ensure_ascii=False) + json.dumps(nk, ensure_ascii=False)
	dung("bộ nhớ đệm và Error Log không có khoá, không có chữ ký", KHOA not in lo and "mac=" not in lo)
	xl.clear()
	kq, ma, dk = _goi(than, _ky("app-oa", than, "99", KHOA), KHOA, {}, [], xl, moc="99")
	la("mốc ở đầu thư X-ZEvent-Timestamp: nhận, ghi cách ký", (kq, len(xl), dk["chi_tiet"].get("cach"), dk["chi_tiet"].get("moc_dau_thu")),
		({"ok": 1, "loai": "tin_nhan"}, 1, "goc", 1))
	kq, ma, dk = _goi(than, "", "", {}, [], xl)
	la("chưa khai khoá: 200 như v739, dấu ghi lý do chưa khai khoá", (kq, ma, dk["ly_do"]), ({"ok": 0}, 200, "chua_khoa"))


@ca("v748 mục Kết nối kênh: dòng Tin Zalo gửi về hiện Chưa có tin, Nhận được hay Bị từ chối kèm câu lý do, cho cả người chỉ xem (chạy thật htkKetNoiHtml)")
def _man():
	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "zalo_ky_748.js")
	r = subprocess.run(["node", tep], capture_output=True, timeout=60)
	la("node chạy được", (r.returncode, r.stderr.decode("utf-8")[:300]), (0, ""))
	k = json.loads(r.stdout.decode("utf-8") or "{}")
	la("ba trạng thái", k, {"chua_co": True, "nhan": True, "tu_choi": {"dong": True, "ly_do": True}, "khong_chu": True})


@ca("v748 _ket_noi trả dấu Zalo cho màn, không trả khoá")
def _ket_noi():
	z = {"dung": 0, "ly_do": "khoa_sai", "chu": "x", "luc": "2026-12-08 19:49:05", "su_kien": "user_send_text"}
	with um.patch.object(zalo_oa, "dau_ky", lambda: z), \
			um.patch.object(hop_thu_khach, "_co", lambda v: True), \
			um.patch.object(hop_thu_khach, "_khoa_cd", lambda c, o: KHOA), \
			um.patch("vagabond.lib.cfg", lambda: D()):
		kn = hop_thu_khach._ket_noi(D(bat=1))
	la("có dấu Zalo", kn.get("zalo_ky"), z)
	dung("không lộ khoá", KHOA not in json.dumps(kn, ensure_ascii=False))
