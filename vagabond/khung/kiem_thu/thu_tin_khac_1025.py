# -*- coding: utf-8 -*-
"""v1025 (anh Việt 24/12/2026): Chat tư vấn khách.

- Tin tiệm gửi từ Pancake (thẻ chuyển khoản, liên kết, trả lời story Instagram) hiện "[Tin khác]":
  Pancake trả đính kèm loại "link" (có tên) và "instagram_story_reply" (story_link.url).
- Dòng danh sách tin Ra hiện "Bạn: Bạn: ...": máy chủ đã ghi sẵn "Bạn: ", màn thêm lần hai.
- Bật công tắc Trả lời Instagram rồi bấm Lưu cài đặt thì công tắc không được lưu: nay Lưu cài đặt
  lưu luôn mục Kết nối kênh (ca ở thu_hop_thu_729, kịch bản hop_thu_ket_noi_743.js).
Dữ liệu trong ca là dữ liệu giả.
"""

import json
import os
import subprocess

from vagabond.khung.kiem_thu.nen import ca, gia_lap, la

gia_lap()

from vagabond import hop_thu_thuan as t  # noqa: E402
from vagabond import pancake_tin_thuan as P  # noqa: E402

TRANG = "igo_17800000000000001"
KHACH = "7000000000001025"


def _m(ma, chu="", tu=KHACH, **k):
	return dict({"id": ma, "type": "INBOX", "original_message": chu, "message": chu, "from": {"id": tu},
		"inserted_at": "2026-12-24T05:58:00"}, **k)


@ca("v1025 đính kèm Pancake: liên kết có tên, trả lời story, nhắc trong story ra chữ đọc được kèm đường dẫn; loại lạ vẫn là [Tin khác]")
def _dinh_kem():
	la("liên kết có tên", P.dinh_kem({"type": "link", "name": " 1.000 ₫  đã được chuyển xong ", "url": "https://anh.vi-du/ck.png"}),
		("Khác", "[Liên kết] 1.000 ₫ đã được chuyển xong", "https://anh.vi-du/ck.png"))
	la("liên kết không tên", P.dinh_kem({"type": "link", "url": "https://vi-du.test"}), ("Khác", "[Liên kết]", "https://vi-du.test"))
	la("share có title", P.dinh_kem({"type": "share", "title": "Bài viết"})[1], "[Liên kết] Bài viết")
	la("trả lời story", P.dinh_kem({"type": "instagram_story_reply", "story_link": {"url": "https://anh.vi-du/s.mp4", "media_type": "video"}}),
		("Khác", "[Trả lời tin story]", "https://anh.vi-du/s.mp4"))
	la("nhắc trong story", P.dinh_kem({"type": "story_mention", "url": "https://anh.vi-du/m.jpg"}),
		("Khác", "[Nhắc tiệm trong tin story]", "https://anh.vi-du/m.jpg"))
	la("ảnh giữ như cũ", P.dinh_kem({"type": "photo", "url": "https://anh.vi-du/1.jpg"}), ("Ảnh", "[Ảnh]", "https://anh.vi-du/1.jpg"))
	la("video TikTok giữ như cũ", P.dinh_kem({"type": "embed_ttm_video", "video_data": {"url": "https://v.vi-du/1"}}),
		("Tệp", "[Tệp đính kèm]", "https://v.vi-du/1"))
	la("loại lạ", P.dinh_kem({"type": "la_hoac"}), ("Khác", "[Tin khác]", ""))
	la("tên dài cắt 300", len(P.dinh_kem({"type": "link", "name": "a" * 500})[1]), len("[Liên kết] ") + 300)


@ca("v1025 đọc tin Pancake: tiệm trả lời story không chữ thành tin Ra [Trả lời tin story] có đường dẫn; có chữ thì chỉ giữ chữ")
def _doc():
	ds = [
		_m("m1", "", tu=TRANG, attachments=[{"type": "instagram_story_reply", "story_link": {"url": "https://anh.vi-du/s.mp4"}}]),
		_m("m2", "xem story nè", attachments=[{"type": "instagram_story_reply", "story_link": {"url": "https://anh.vi-du/s2.mp4"}}]),
		_m("m3", "", tu=TRANG, attachments=[{"type": "link", "name": "1.000 ₫ đã được chuyển xong", "url": "https://anh.vi-du/ck.png"}]),
	]
	ra = P.doc_tin("instagram", TRANG, {"id": "c1", "from": {"id": KHACH, "name": "Khách Giả"}}, ds, 0)
	la("tin ghi", [(x["ma_tin"], x["chieu"], x["loai"], x["noi_dung"], x["tep"]) for x in ra], [
		("m1", "Ra", "Khác", "[Trả lời tin story]", "https://anh.vi-du/s.mp4"),
		("m2", "Vào", "Chữ", "xem story nè", ""),
		("m3", "Ra", "Khác", "[Liên kết] 1.000 ₫ đã được chuyển xong", "https://anh.vi-du/ck.png")])
	la("xem trước danh sách", t.xem_truoc("Ra", ra[0]["noi_dung"], "Khác"), "Bạn: [Trả lời tin story]")


@ca("v1025 màn Chat tư vấn khách (chạy thật 97-hop-thu.js): dòng tin Ra không lặp 'Bạn: Bạn:'; tin liên kết, story có nút Mở, đường dẫn lạ không mở")
def _man():
	tep = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "hop_thu_dong_1025.js")
	r = subprocess.run(["node", tep], capture_output=True, timeout=60)
	la("node chạy được", r.returncode, 0)
	k = json.loads(r.stdout.decode("utf-8") or "{}")
	la("kết quả", k, {"ra_co_san": "Bạn: Dạ em chào", "ra_chua_co": "Bạn: Dạ em chào", "vao": "Bạn: là ai",
		"story_mo": True, "lien_ket_la_khong_mo": True, "so_nut_mo": 1})
