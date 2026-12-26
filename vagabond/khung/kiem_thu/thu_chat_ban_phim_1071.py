"""v1071 (anh Việt 26/12/2026): gõ trả lời khách trên iPhone thì đầu màn chat đứng yên, không trôi khỏi mép trên.
Phép thử dựng bàn phím bằng visualViewport giả; iPhone thật phải thử tay."""

import json
import os
import subprocess

from vagabond.khung.kiem_thu.nen import ca, la

HET = ["", "", "", False]


@ca("v1071 bàn phím mở: khung chat thu vừa phần nhìn thấy và đi theo khi trang bị đẩy; đóng, phóng to, ô khác thì trả khung như cũ")
def _phim():
	r = subprocess.run(["node", os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "chat_ban_phim_1071.js")], capture_output=True, text=True, timeout=60)
	kq = json.loads(r.stdout or "{}")
	la("không lỗi", r.returncode, 0)
	la("mở lại màn không gắn thêm lần nghe", kq["nghe"], 3)
	la("bàn phím mở", kq["mo"], ["300px", "508px", "auto", True])
	la("đang ở cuối thì vẫn ở cuối", kq["day"], 2000)
	la("trang trôi thì khung đi theo", kq["keo"], ["120px", "508px", "auto", True])
	la("đang đọc tin cũ thì không bị kéo xuống", kq["docCu"], 200)
	la("đóng bàn phím, còn hụt 24 điểm", kq["dong"], HET)
	la("phóng to bằng hai ngón", kq["phong"], HET)
	la("sang ô của hộp khác", (kq["oKhac"], kq["oKhacMo"]), (HET, HET))
	la("không ô nào đang gõ", kq["khongO"], HET)
