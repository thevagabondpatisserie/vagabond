# -*- coding: utf-8 -*-
"""v657: trang app biết máy chủ đã có bản mới và tải lại.

Dễ báo 14/11/2026: phiếu tạm tính HDB-26-11-02668 in 13:11 có mã QR chỉ còn
một góc. Dựng lại đúng phiếu bằng mã trước v655 (ảnh SVG co giãn, html2canvas
phóng to rồi cắt) ra y hệt ảnh; bằng mã hiện tại (ảnh điểm inQrAnh) ra đủ ô.
Máy quầy chạy bản cũ vì trang mở từ hôm trước, app không biết có bản mới.

Ca kiểm chạy THẬT tệp 73-ban-moi.js trong node với trang giả, không dò chuỗi.

v854 (anh Việt 16/12/2026, phương án A): dải cam thay bằng nút tải lại tròn
trên đầu trang, bong bóng và bảng Bản mới. Ca chạy trên DOM giả dom_gia.js
(hanh_vi/ban_moi_847.js) để bấm thật các nút.
"""

import io
import json
import os
import re
import subprocess

from vagabond import hddt_bu
from vagabond.khung.kiem_thu.nen import ca, dung, la


def _goc():
	return os.path.dirname(os.path.dirname(os.path.abspath(hddt_bu.__file__)))


def _doc(rel):
	return io.open(os.path.join(_goc(), rel), encoding="utf-8").read()


def _appver():
	return int(re.search(r"var APPVER = '(\d+)'", _doc("vagabond/public/js/bep/12-van-don.js")).group(1))


@ca("v657 bản mới: máy chủ đọc đúng số APPVER của tệp nguồn đang cài")
def _may_chu():
	from vagabond import phien_ban_app as p
	dung("tệp nguồn có thật", os.path.exists(p.TEP_APPVER))
	la("số bản máy chủ trả về", p.doc_so(), _appver())
	la("cửa hien_tai trả đúng số", p.hien_tai(), {"appver": _appver()})
	la("tệp không có thì -1, không lỗi", p.doc_so("/khong/co/tep.js"), -1)


_KQ = {}


def _chay():
	"""Chạy node một lần cho cả bộ ca, nhớ kết quả."""
	if "k" in _KQ:
		return _KQ["k"]
	goc = os.path.join(_goc(), "vagabond")
	tep = os.path.join(goc, "public", "js", "bep", "73-ban-moi.js")
	js = os.path.join(goc, "khung", "kiem_thu", "hanh_vi", "ban_moi_847.js")
	r = subprocess.run(["node", js, tep], capture_output=True, text=True, timeout=60)
	dung("node chạy được: " + r.stderr[-400:], r.returncode == 0)
	_KQ["k"] = json.loads(r.stdout) if r.returncode == 0 else None
	return _KQ["k"]


@ca("v657 bản mới: trang chủ thì tự tải lại một lần, đang làm thì chỉ báo")
def _trang():
	k = _chay()
	if not k:
		return
	la("so số bản", k["can"], [True, False, False, False, True])
	la("trang chủ, máy chủ mới hơn: tự tải lại, không gắn nút", k["trangChu"], ["tai", 1, False])
	la("tải rồi mà vẫn cũ: không tải lặp, hiện nút tròn", k["lan2"], ["bao", 1, True])
	la("màn mở chồng lên trang chủ: không tự tải", k["trenTrangChu"], ["bao", 0])
	la("phiếu soạn dở ở trang chủ: không tự tải", k["phieuDo"], ["bao", 0])
	la("cùng số bản: không làm gì", k["bangNhau"], ["giu", 0, False])
	la("máy chủ không trả số: không làm gì", k["mayChuLoi"], "giu")


@ca("v854 bản mới: nút tròn chen vào đầu trang trước nút Trang chủ, bong bóng nói điều mới và việc của bộ phận mình")
def _nut_bong_bong():
	k = _chay()
	if not k:
		return
	la("đang làm dở: báo, không tải", k["dangLam"], ["bao", 0])
	la("nút tròn đứng sau Quay lại, trước Trang chủ", k["thuTuNut"], ["vgbBack", "vgbBanMoiNut", "vgbHome", "vgbAcc"])
	la("không còn dải cam, khung app không bị đẩy xuống", [k["khongDaiCu"], k["khungTop"]], [True, ""])
	dung("trước khi có bản tin, bong bóng vẫn báo và có nút Tải lại ngay",
		"Có bản mới v848" in k["bbTruocTin"] and "Tải lại ngay" in k["bbTruocTin"])
	la("hỏi bản tin một lần, gửi bộ phận của tài khoản", [k["goiTin"], "tu=847&den=848&bo_phan=B%E1%BA%BFp%20Baker%20-%20TV" in k["thamSo"]], [1, True])
	dung("bong bóng: số điều mới và số việc của Bếp / Kho: " + k["bb"],
		"2 điều mới" in k["bb"] and "1 việc cho Bếp / Kho" in k["bb"])
	la("vẽ lại đầu trang không gắn trùng nút", k["motNut"], 1)


@ca("v854 bảng Bản mới: việc của mình mở sẵn, bộ phận khác gọn một dòng, Để sau, Tải lại ngay, Xem hướng dẫn")
def _bang():
	k = _chay()
	if not k:
		return
	la("bấm Xem: bong bóng gọn lại cho số bản này", [k["bbSauXem"], k["bbGhiDong"]], [False, "848"])
	dung("bảng có Có gì mới và Việc của bạn · Bếp / Kho: " + k["bangChu"][:200],
		k["coBang"] and "Có gì mới" in k["bangChu"] and "Việc của bạn · Bếp / Kho" in k["bangChu"]
		and "Việc bếp một." in k["bangChu"] and "Việc quầy một." not in k["bangChu"])
	la("bộ phận khác gọn lại, nhóm không có việc không bấm được", k["nhomKhac"],
		[["Sales / Quầy", "false", False], ["Kế toán / Thu mua", "false", True], ["Marketing", "false", True]])
	la("bấm Sales / Quầy thì mở ra thấy việc", k["moQuay"], ["true", True])
	la("Xem hướng dẫn: mở đúng mục sổ tay, đóng bảng, tính đã đọc", k["moMuc"], ["muc:Mục B", False, "848"])
	la("Tải lại ngay: tải một lần, ghi đã thử số này", k["taiLai"], [1, "848"])
	la("Để sau: đóng bảng, chưa tính đã đọc, bong bóng không hiện lại, nút tròn còn", k["deSau"], [False, "", False, True])
	la("mất mạng: bảng báo bằng chữ, vẫn có Tải lại ngay", k["loi"], [True, True])
	la("Codex #817: Tải lại ngay trên bong bóng không tính đã đọc", k["bbTai"], [1, ""])
	la("Codex #817: bảng chưa hiện nội dung thì Tải lại ngay không tính đã đọc", k["bangTaiChuaVe"], [1, ""])
	la("Codex #817: Sổ tay có lối vào thường trực Các bản đã lên", k["soTay"],
		[True, "Các bản đã lên Có gì mới và việc của từng bộ phận ở mỗi bản"])
	dung("khi đang tìm trong Sổ tay thì không chen ô này", not k["soTayKhiTim"])


@ca("v903 sau khi tải: hỏi cả đợt deploy, nút và bong bóng nhấp nháy tới khi mở, bảng có Các bản trước")
def _sau_tai():
	k = _chay()
	if not k:
		return
	la("máy chưa đọc bản nào: báo bằng nút và bong bóng", k["sauTai1"], "bao")
	dung("máy chưa đọc bản nào: hỏi cả đợt deploy (dot=1, không tu): " + k["sauTaiHoi"],
		"ban_tin?tu=&den=848" in k["sauTaiHoi"] and "dot=1" in k["sauTaiHoi"])
	la("không tự mở bảng, nút và bong bóng nhấp nháy", k["sauTaiBao"][:3], [False, "ic bmNut bmNhay", "bmNhay"])
	dung("bong bóng nói bản đã lên và có nút Xem: " + k["sauTaiBao"][3],
		"Bản mới v848 đã lên" in k["sauTaiBao"][3] and "Xem bản mới và các bản trước" in k["sauTaiBao"][3])
	dung("bảng ghi ngày giờ lên app và nút Đã đọc: " + k["sauTaiChu"][:120],
		"Đã lên app 19/11 lúc 22:10" in k["sauTaiChu"] and "Đã đọc" in k["sauTaiChu"])
	la("mở bảng: thôi nhấp nháy", k["thoiNhay"], ["ic bmNut", "848"])
	la("bảng có Các bản trước, chỉ bản cũ hơn", k["cacBanTruoc"], ["846", "845"])
	dung("Codex #841: hỏi máy chủ các bản dưới mốc của đợt đang xem: " + k["hoiCacBan"],
		"cac_ban?n=8&duoi=848&" in k["hoiCacBan"])
	la("Đã đọc ghi số bản", k["sauTaiDoc"], "848")
	la("đọc xong: bỏ nút và bong bóng", k["sauDocNut"], [False, False])
	la("lần sau không báo lại", k["sauTai2"], "da_doc")
	dung("đã đọc tới 846: hỏi từ 846, không hỏi cả đợt: " + k["hoiTuDaDoc"],
		"ban_tin?tu=846&den=848" in k["hoiTuDaDoc"] and "dot=" not in k["hoiTuDaDoc"])
	la("gọn bong bóng: nút tròn vẫn nhấp nháy", k["gonBb"], [False, "ic bmNut bmNhay"])
	la("bấm bản trước trong bảng: mở đúng bản đó, đã xem bản mới", k["moBanCu"], [True, True, "848"])
	la("bản sửa ngầm: không báo, vẫn ghi đã đọc", k["ngam"], ["rong", False, "848"])
	la("đang làm dở: chỉ báo, không mở bảng đè", k["cho"], ["bao", False, True])
	la("Codex #817: mất mạng thì nhịp sau thử lại và báo", k["thuLaiSauLoi"], [0, False, 1, True])


@ca("v854 màn Các bản đã lên: lọc trạng thái, bộ phận, khoảng ngày, ô tìm; gộp nhiều bản")
def _cac_ban():
	k = _chay()
	if not k:
		return
	la("lọc", k["loc"], {"tatCa": [848, 846, 840], "coViec": [848, 840], "coViecBep": [848],
		"bayNgay": [848], "baMuoi": [848, 846], "tim": [846], "timSo": [840]})
	la("ngày ngắn", k["ngay"], ["16/12 22:35", "", ""])
	la("gộp hai bản: đủ điều mới, đủ việc, thêm nhóm lạ, câu bong bóng khi thấy mọi nhóm", k["gop"],
		[2, 2, ["Bếp / Kho", "Marketing"], [848, 847], ["2 điều mới, gồm M1", "Có việc cho 2 bộ phận"]])


@ca("v854 bản mới: chữ và nút theo luật giao diện")
def _chu():
	js = _doc("vagabond/public/js/bep/73-ban-moi.js")
	dung("nút cao 44 điểm", js.count("min-height:44px") >= 2 and "width:44px;height:44px" in js)
	dung("gọi phần mềm là hệ thống hoặc app, không gọi tên người", "anh Việt" not in js.split("*/", 1)[1])
	dung("hỏi thẳng máy chủ, không qua api() để không bật màn đăng nhập",
		"fetch('/api/method/vagabond.phien_ban_app.hien_tai" in js and "fetch('/api/method/vagabond.phien_ban_app.' + ham" in js)
	dung("không còn dải cam cũ", "vgbBanMoi'" not in js and "🔄 Tải lại</button>" not in js)
	dung("nhấp nháy có chừa máy đặt giảm chuyển động", "@media (prefers-reduced-motion:reduce)" in js and "animation:none" in js)
