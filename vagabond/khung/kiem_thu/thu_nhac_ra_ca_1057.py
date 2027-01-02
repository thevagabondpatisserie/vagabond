"""Ca kiểm v1057: nhắc Ra ca riêng trên điện thoại từng người, hỏi "Về bây giờ hay còn làm tiếp" từ lúc hết ca.

Phần thuần ở đây; app và service worker chạy thật trong hanh_vi/nhac_ra_ca_1057.js; ghi dấu, nhóm Zalo và mã ca trên ERPNext
thật ở kiem_that/thu_nhac_ra_ca_1057.py. Dữ liệu giả."""

import json
import subprocess
from pathlib import Path

from vagabond import cham_cong as cc
from vagabond import cham_hoi as ch
from vagabond import thong_bao as tb
from vagabond.khung.kiem_thu.nen import ca, la
from vagabond.khung.kiem_thu.thu_cham_hoi_1022 import _cd, _r, _t

GOC = Path(__file__).resolve().parents[3]


def _lan(ds, x, nghi=None, **k):
	r, lan = cc.lan_nhac_rieng(ds, _cd(**dict({"nhac_quen_cham": 1}, **k)), _t(x), nghi)
	return (r["name"], lan) if r else None


@ca("v1057 nhắc đúng lúc hết ca, còn chưa Ra ca thì mỗi giờ một lần, nhiều nhất 3 lần; lượt đã nhắc không nhắc lại, lỡ quá 30 phút thì bỏ")
def _ba_lan():
	r = _r("07:58")
	la("16:59 chưa, 17:00 nhắc, 17:29 còn, 17:30 bỏ", [_lan([r], x) for x in ("16:59", "17:00", "17:29", "17:30")], [None, ("L1", 1), ("L1", 1), None])
	la("giờ sau, giờ sau nữa, rồi thôi", [_lan([r], x) for x in ("18:00", "19:05", "20:00", "21:00")], [("L1", 2), ("L1", 3), None, None])
	la("đã nhắc lần 1", [_lan([_r("07:58", nhac_rieng=1)], x) for x in ("17:05", "18:00")], [None, ("L1", 2)])
	dem = _r("17:58", gio_vao="18:00", gio_ra="02:00")
	la("ca qua nửa đêm", [_lan([dem], x) for x in ("23:59", "16 02:00", "16 03:00")], [None, ("L1", 1), ("L1", 2)])


@ca("v1057 ai không được nhắc: công tắc tắt, chưa Vào ca, đã Ra ca, quản lý đã sửa giờ ra, Ca phát sinh, ca chưa gửi, ca không cần ra, đã duyệt nghỉ, đang chờ duyệt giờ về")
def _khong_nhac():
	la("tắt công tắc", _lan([_r("07:58")], "17:00", nhac_quen_cham=0), None)
	for ten, r in (("chưa vào", _r()), ("đã ra", _r("07:58", "17:00")), ("sửa giờ ra", _r("07:58", sua_ra=_t("17:00"))), ("phát sinh", _r("07:58", phat_sinh=1)),
			("chưa gửi", _r("07:58", trang_thai="Nháp")), ("không cần ra", _r("07:58", can_ra=0)), ("chờ duyệt giờ về", _r("07:58", cho_bu=1))):
		la(ten, _lan([r], "17:05"), None)
	la("đã duyệt nghỉ", _lan([_r("07:58")], "17:05", nghi={"L1": "Phép năm"}), None)
	la("tắt Tăng ca thì quá 60 phút nút không còn là Ra ca: không nhắc lần 2", [_lan([_r("07:58")], x, tang_ca=0) for x in ("17:05", "18:05")], [("L1", 1), None])


@ca("v1057 hai ca nối tiếp: hết ca đầu không nhắc, hết ca sau mới nhắc, đúng mã ca sau")
def _noi_tiep():
	ds = [_r("07:58"), _r(name="L2", gio_vao="17:00", gio_ra="21:00")]
	la("hết ca đầu, hết ca sau", [_lan(ds, x) for x in ("17:05", "21:02")], [None, ("L2", 1)])
	bg = _t("21:02")
	h = ch.cau_hoi(cc.nut_cham(ds, bg, _cd()), ds, bg, _cd())
	la("màn hỏi đúng ca mà thông báo nhắc (Codex #1034)", (h["ma"], h["het"], h["con"], h["noi"]), ("L2", "21:00", -2, 1))


@ca("v1057 lượt bấm mang mã ca: chỉ ghi Ra ca của đúng ca đó; ca đã đóng, thành Vào lại, Vào ca, Ca phát sinh hay ca khác thì báo và không ghi; không có mã ca thì như cũ")
def _dung_ca():
	def sai(ca, viec, r, r2=None):
		try:
			cc.kiem_dung_ca(ca, viec, r, r2)
		except cc.frappe.ValidationError as e:
			return "không ghi gì" in str(e)
		return False
	a, b = {"name": "L1"}, {"name": "L2"}
	la("đúng ca, ca nối tiếp, không mã", [sai("L1", "ra", a), sai("L2", "ra", a, b), sai("L1", "ra", a, b), sai(None, "phat_sinh", None), sai("", "vao", a)], [False] * 5)
	la("ca khác, vào lại, vào ca, phát sinh", [sai("L3", "ra", a, b), sai("L1", "vao_lai", a), sai("L1", "vao", a), sai("L1", "phat_sinh", None)], [True] * 4)


@ca("v1057 câu thông báo và gói gửi: có tên ca, giờ hết ca; lần cuối không hứa nhắc nữa; tin thường không có nút")
def _goi():
	td, than = cc.soan_nhac_rieng(_r(), 1, _cd())
	la("lần 1", (td, than), ("Hết ca rồi, bạn về chưa?", "Ca Sáng hết lúc 17:00. Về thì bấm Ra ca. Còn làm thì cứ làm tiếp, 1 giờ nữa nhắc lại."))
	la("lần 3, tắt Tăng ca: không hứa nhắc lại", ["nhắc lại" in cc.soan_nhac_rieng(_r(), n, _cd(tang_ca=t))[1] for n, t in ((3, 1), (1, 0))], [False, False])
	la("nút", json.loads(tb.goi_tin(td, than, "/cham-cong?ca=L1", "raca:L1", [("mo", "Ra ca")]))["nut"], [{"action": "mo", "title": "Ra ca"}])
	la("không nút", json.loads(tb.goi_tin("a", "b", "/bep")), {"tieu_de": "a", "than": "b", "duong_dan": "/bep", "tag": "vagabond"})


@ca("v1057 app và service worker chạy thật: bấm thông báo thì mở đúng câu hỏi, bấm Còn làm tiếp thì chỉ đóng, thông báo cũ không ghi gì (hanh_vi/nhac_ra_ca_1057.js)")
def _app():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/nhac_ra_ca_1057.js"], cwd=GOC, capture_output=True, text=True, timeout=180)
	la("node xanh", (r.returncode, r.stderr[-600:], r.stdout[-1500:] if r.returncode else ""), (0, "", ""))
