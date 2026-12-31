# -*- coding: utf-8 -*-
"""v1318: hướng dẫn máy ba phần (Cách dùng, Vệ sinh, Quy trình), người nhận đọc trước khi bấm Nhận tài sản.

Phần THUẦN của huong_dan_may và màn thật trong app_bep.js với máy chủ giả. Dữ liệu giả.
"""
import json
import os
import subprocess

from vagabond.khung.kiem_thu.nen import ca, dung, la, gia_lap

gia_lap()

from vagabond import huong_dan_may as hd  # noqa: E402

O = os.path.dirname(os.path.abspath(__file__))
CAN = {"hang": "VIBRA", "model": "ALC-30", "ten_may": "Cân đếm giả"}


def _theo(ds):
	return {x["k"]: x for x in ds}


@ca("v1318 hướng dẫn: đúng model thì có bài soạn sẵn ba phần, model khác chỉ còn bước vệ sinh theo loại")
def _bai():
	r = hd.huong_dan(CAN, ("Lau.",))
	la("ba phần đúng thứ tự", [x["ten"] for x in r], ["Cách dùng", "Vệ sinh", "Quy trình"])
	dung("đủ phím lấy mẫu, trừ bì, về 0", all(p in " ".join(r[0]["buoc"]) for p in ("SMPL", "TARE", "ZERO")))
	la("tên máy ghi đủ cũng nhận ra", len(hd.huong_dan({"ten_may": "Cân đếm Vibra ALC 30 kg"})), 3)
	la("hãng khác", hd.huong_dan({"hang": "HÃNG GIẢ", "model": "ALC-30"}, ("Lau.",)), [{"k": "ve_sinh", "ten": "Vệ sinh", "buoc": ["Lau."], "rieng": 0}])
	la("không có gì thì rỗng", hd.huong_dan({}), [])


@ca("v1318 hướng dẫn: Kho sửa phần nào thắng phần đó; xoá trắng hoặc giống bài soạn sẵn thì về bài soạn sẵn; phần không gửi giữ nguyên")
def _sua():
	r = _theo(hd.huong_dan(dict(CAN, hd_ve_sinh=" Lau khô \n\n  Che bụi ")))
	la("phần đã sửa", (r["ve_sinh"]["buoc"], r["ve_sinh"]["rieng"], r["dung"]["rieng"]), (["Lau khô", "Che bụi"], 1, 0))
	mau = "\n".join(_theo(hd.huong_dan(CAN))["dung"]["buoc"])
	la("lưu", hd.chuan_sua({"dung": mau, "ve_sinh": "  \n", "quy_trinh": "A\nB"}, dict(CAN, hd_dung="cũ")), {"hd_dung": "", "hd_ve_sinh": "", "hd_quy_trinh": "A\nB"})
	la("không gửi thì không đụng", hd.chuan_sua({"dung": None}, CAN), {})
	la("trần số bước, số chữ", (len(hd.tach_buoc("x\n" * 40)), len(hd.tach_buoc("y" * 999)[0])), (hd.TOI_DA_BUOC, hd.TOI_DA_CHU))


@ca("v1318 màn: Nhận tài sản có ba bước, đổi phần hướng dẫn không mất dấu tích; máy không có hướng dẫn thì như cũ; Kho sửa hướng dẫn gửi đủ ba phần")
def _man():
	r = subprocess.run(["node", os.path.join(O, "hanh_vi", "tai_san_889.js"), "huong_dan"], capture_output=True, text=True, timeout=120)
	dung("node chạy được: " + (r.stderr or "")[-300:], r.returncode == 0)
	k = json.loads(r.stdout).get("huong_dan") or {}
	la("ba bước", k.get("buoc"), ["Bước 1 · Kiểm đủ món", "Bước 2 · Đọc hướng dẫn máy", "Bước 3 · Cam kết khi nhận"])
	la("mở phần đầu, chữ được thoát", k.get("dau"), [True, False, True])
	la("bấm Vệ sinh sau khi tích", k.get("doi"), [False, True, 1])
	la("ô tích nêu đã đọc hướng dẫn", k.get("tich"), True)
	la("không có hướng dẫn", k.get("khong"), [["Bước 1 · Kiểm đủ món", "Bước 2 · Cam kết khi nhận"], False])
	la("chi tiết máy", k.get("may"), [True, True, True, False])
	la("gửi lưu", k.get("gui"), {"name": "TB-00004", "dl": {"dung": "Bước A", "ve_sinh": "Bước mới", "quy_trinh": ""}})
	la("nháp khôi phục", k.get("nhap"), True)
