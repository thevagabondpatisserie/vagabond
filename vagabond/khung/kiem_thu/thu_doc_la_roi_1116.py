# -*- coding: utf-8 -*-
"""v1116 (Sales xin, anh Việt chọn 27/12/2026 "Đọc xong là rời danh sách"): mở đọc là khách rời Chưa trả lời, khách nhắn
tiếp thì hiện lại, nút Đánh dấu chưa đọc đưa trở lại, và Đã đọc, chưa trả lời giữ những khách đã đọc để không sót.
Dữ liệu trong ca là dữ liệu giả."""
import inspect
import json
import os
import sqlite3
import subprocess

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()
from vagabond import chuong_chat, hop_thu_khach, khach_cho  # noqa: E402
from vagabond import hop_thu_thuan as t  # noqa: E402

DAY = os.path.dirname(os.path.abspath(__file__))
NAY, SAU, TRUOC = "2026-12-27 21:00:00", "2026-12-28 09:00:00", "2026-12-27 09:00:00"
# name, cho_tra_loi, so_chua_doc, hua_nhan_lai, giai_doan, han_nhan
KHACH = [
	("moi", 1, 2, 0, "Mới hỏi", SAU), ("doc", 1, 0, 0, "Mới hỏi", SAU), ("doc_null", 1, None, 0, "Tư vấn", SAU),
	("hua_doc", 1, 0, 1, "Tư vấn", SAU), ("hua_moi", 1, 1, 1, "Tư vấn", SAU), ("tt_doc", 1, 0, 0, "Thanh toán", SAU),
	("xong", 0, 0, 0, "Tư vấn", SAU), ("xong_so_cu", 0, 3, 0, "Tư vấn", SAU), ("het", 1, 1, 0, "Tư vấn", TRUOC),
]


def _loc(tt):
	db = sqlite3.connect(":memory:")
	db.execute("create table h (name text, cho_tra_loi int, so_chua_doc int, hua_nhan_lai int, giai_doan text, han_nhan text, luu_tru int, kenh text, chu_rieng text)")
	db.executemany("insert into h values (?,?,?,?,?,?,0,'facebook',null)", KHACH)
	w, p = t.dk_loc(tt, "", 0, "", "", NAY)
	return sorted(r[0] for r in db.execute("select h.name from h where " + w.replace("%s", "?"), p))


@ca("v1116 Chưa trả lời chỉ còn khách có tin chưa ai đọc; đã đọc sang Đã đọc, chưa trả lời; không khách nào rơi khỏi cả hai")
def _hai_nhom():
	la("Chưa trả lời", _loc(t.TT_CHUA_TRA_LOI), ["hua_moi", "moi"])
	la("Đã đọc, chưa trả lời", _loc(t.TT_DA_DOC), ["doc", "doc_null", "tt_doc"])
	cho = {k[0] for k in KHACH if k[1] and k[5] == SAU}
	la("khách chờ còn giờ nhắn: đủ ở ba nhóm", cho - set(_loc(t.TT_CHUA_TRA_LOI)) - set(_loc(t.TT_DA_DOC)) - set(_loc(t.TT_HUA)), set())


@ca("v1116 nhãn trên dòng khớp bộ lọc: lọc nào ra khách nào thì dòng ghi đúng trạng thái đó")
def _nhan():
	theo = {}
	for ten, cho, so, hua, gd, han in KHACH:
		tt = t.trang_thai_dong({"cho_tra_loi": cho, "so_chua_doc": so, "hua_nhan_lai": hua, "giai_doan": gd, "han_nhan": 200 if han == SAU else 50}, 100)
		theo.setdefault(tt, []).append(ten)
	for tt in (t.TT_CHUA_TRA_LOI, t.TT_DA_DOC):
		la(tt, sorted(theo[tt]), _loc(tt))
	la("hứa nhắn lại đã đọc", theo[t.TT_HUA], ["hua_doc"])
	la("chữ trên dòng", t.TT_DONG[t.TT_DA_DOC], ("Đã đọc", "va"))


@ca("v1116 số trang chủ, chuông Chat khách, nút Khách chờ tiếp theo và Cần làm hôm nay dùng chung một điều kiện, không chỗ nào tự tính")
def _mot_nguon():
	for ten, ham in (("chuông", chuong_chat._cho_tu), ("Cần làm hôm nay", hop_thu_khach.giai_doan)):
		dung(ten, "DK_CHUA_DOC" in inspect.getsource(ham))
	for ten, ham in (("trang chủ", hop_thu_khach.dem), ("khách chờ", khach_cho._loc)):
		dung(ten, "TT_CHUA_TRA_LOI" in inspect.getsource(ham))
	goc = os.path.join(DAY, "..", "..")
	tu_tinh = [f for f in sorted(os.listdir(goc)) if f.endswith(".py") and f != "hop_thu_thuan.py"
		and "h.cho_tra_loi = 1" in open(os.path.join(goc, f), encoding="utf-8").read()]
	la("tệp tự viết điều kiện chờ trả lời", tu_tinh, [])


@ca("v1116 màn chạy thật trong node: Sales mở là đọc, máy tự mở và tự tải lại thì không, chạm vào khung mới đọc; Đánh dấu chưa đọc khép khung chat")
def _man():
	r = subprocess.run(["node", os.path.join(DAY, "hanh_vi", "doc_la_roi_1116.js")], capture_output=True, text=True, timeout=60)
	kq = json.loads(r.stdout or "{}")
	la("không lỗi", (kq.get("loi"), r.stderr[-300:], r.returncode), (None, "", 0))
	la("Sales bấm mở", kq["mo"], [1])
	la("nhịp tự tải lại", kq["nhip"], [0])
	la("khách nhắn, không ai chạm: chỉ hỏi, không đọc", kq["de_yen"], [0, 0])
	la("chạm vào khung: đọc đúng một lần, danh sách cập nhật", kq["cham"], {"xem": [1], "danh_sach": 1})
	la("đã đọc rồi thì chạm tiếp không gọi thêm", kq["cham_nua"], [])
	la("máy tính tự mở khách đầu: chưa đọc", kq["tu_mo"], {"xem": [0], "ht": "A"})
	la("Sales bấm khách khác: đọc", kq["bam"], {"xem": [1], "ht": "B"})
	la("dòng đầu của Việc khác", kq["menu"], "Đánh dấu chưa đọc")
	la("đánh dấu: gọi đúng khách, khép khung, không mở lại khách nào", kq["danh_dau"], {"goi": [{"ht": "B"}], "mo": 0, "khep": True, "danh_sach": 1})
	la("khép rồi thì chạm vào khung không đọc", kq["cham_khep"], [])
	la("điện thoại: đánh dấu xong lùi về danh sách", kq["lui"], 1)
	la("chữ đậm: chỉ khách chưa đọc", kq["dam"], [True, False])
