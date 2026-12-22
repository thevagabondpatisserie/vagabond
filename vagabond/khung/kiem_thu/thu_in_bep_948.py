# -*- coding: utf-8 -*-
"""v948 Bill bếp (anh Việt 22/12/2026): Yêu cầu sản xuất tự in ra máy in bill ở bếp.

Ca kiểm phép THUẦN (chọn bếp, soạn bill, lệnh máy in), chương trình in chạy THẬT với máy in giả và
máy chủ giả qua mạng nội bộ, và màn Bill bếp chạy trong node. Tên, mã dưới đây là GIẢ.
"""

import base64
import contextlib
import http.server
import importlib.util
import json
import os
import socket
import subprocess
import tempfile
import threading
import unittest.mock
import urllib.parse

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()

from vagabond import in_bep  # noqa: E402
from vagabond import in_bep_thuan as t  # noqa: E402

GOC = os.path.dirname(os.path.abspath(__file__))
KHO = os.path.join(GOC, "..", "..", "..")
P, B, L = t.CAC_BEP


@ca("v948 chọn bếp in: đúng bếp của phiếu, Cả hai bếp in ở Pastry và Baker, chưa rõ bếp in ở mọi máy đang bật")
def _bep():
	la("bếp mình", t.bep_nhan(P, [P, B]), [P])
	la("bếp chưa bật máy", t.bep_nhan(B, [P]), [])
	la("cả hai, không sang Lab", t.bep_nhan("Cả hai bếp", [P, B, L]), [P, B])
	la("cả hai mà mới bật một", t.bep_nhan("Cả hai bếp", [P]), [P])
	la("chưa rõ", t.bep_nhan(None, [B, P]), [P, B])
	la("không máy nào", t.bep_nhan("", []), [])


def _chu(khoi):
	return [" ".join(str(x) for x in k[1:] if isinstance(x, str)) for k in khoi]


@ca("v948 nội dung bill: GẤP theo ngày lúc in, HUỶ, in lại, đủ 25 món, ghi chú và giờ lấy")
def _bill():
	d = {"ten": "MAT-MR-GIA-1", "bep_nhan": P, "can": "2026-12-23", "kho": "Cửa hàng Thử", "nguoi": "Sales, Người Thử"}
	mon = [{"ten": "Bánh Thử %d, size 16cm" % i, "sl": i, "dvt": "Món"} for i in range(1, 26)]
	k = t.soan_bill(d, mon, "2026-12-22", P)
	dung("còn một ngày thì không GẤP", not any(x[0] == "dai" for x in k))
	la("in đủ 25 món", len([x for x in k if x[0] == "mon"]), 25)
	dung("có dòng đếm để đối chiếu", "Đủ 25 dòng món" in _chu(k))
	dung("có mã phiếu", "MAT-MR-GIA-1" in _chu(k))
	la("gửi hôm qua, sang ngày cần mới in thì GẤP", t.soan_bill(d, mon, "2026-12-23", P)[0], ("dai", "GẤP"))
	la("trễ ngày cũng GẤP", t.soan_bill(d, mon, "2026-12-24", P)[0], ("dai", "GẤP"))
	h = t.soan_bill(d, mon, "2026-12-23", P, t.HUY)
	la("huỷ không thành GẤP", h[0], ("dai", "HUỶ"))
	dung("huỷ có lời dặn", "BỎ PHIẾU NÀY, KHÔNG LÀM" in _chu(h))
	dung("huỷ thì gạch món, không có ô tích", all(x[5] and not x[4] for x in h if x[0] == "mon"))
	dung("in lại ghi rõ", "IN LẠI LẦN 2" in _chu(t.soan_bill(d, mon, "2026-12-22", P, lan=2)))
	dung("nghi trùng ghi rõ", any("IN LẠI, xem đã có" in x for x in _chu(t.soan_bill(d, mon, "2026-12-22", P, nghi_trung=True))))
	dung("chung hai bếp ghi rõ", "PHIẾU CHUNG CẢ HAI BẾP" in _chu(t.soan_bill(dict(d, bep_nhan="Cả hai bếp"), mon, "2026-12-22", P)))
	dung("chưa rõ bếp ghi rõ", any("CHƯA RÕ BẾP" in x for x in _chu(t.soan_bill(dict(d, bep_nhan=""), mon, "2026-12-22", P))))
	m = [x for x in t.soan_bill(d, [{"ten": "Bánh Thử, size 16cm", "sl": 0.5, "dvt": "Khay", "gio": "9:30:00", "ghi_chu": "ít đường"}],
		"2026-12-22", P, ghi_chu=["giao sớm", " "]) if x[0] in ("mon", "dam")]
	la("ghi chú phiếu", m[0], ("dam", "Ghi chú: giao sớm"))
	la("món", m[1], ("mon", "0,5", "Bánh Thử", ["size 16cm", "Đơn vị: Khay", "Lấy lúc 09:30", "Ghi chú: ít đường"], True, False))
	la("0 giờ là giờ thật", t.gio("0:00:00"), "00:00")
	la("không ghi giờ", (t.gio(None), t.gio("")), ("", ""))
	la("ghi chú dòng", t.ghi_chu_dong("<div>Bánh Thử - ít đường</div>", "Bánh Thử"), "ít đường")
	la("mô tả thường không phải ghi chú", t.ghi_chu_dong("Bánh Thử thơm bơ", "Bánh Thử"), "")


@ca("v948 lệnh máy in: chia mảnh đủ điểm ảnh, cắt giấy, tiếng kêu; ngắt dòng không mất chữ")
def _lenh():
	byte, cao = t.RONG // 8, 500
	diem = bytes(i % 251 for i in range(byte * cao))
	x = t.lenh_in(diem, t.RONG, cao, 5)
	dung("mở đầu", x.startswith(b"\x1b@\x1dv0\x00"))
	i, gop = 2, b""
	while x[i:i + 4] == b"\x1dv0\x00":
		h = x[i + 6] + 256 * x[i + 7]
		dung("mảnh vừa bộ nhớ", 0 < h <= t.GIAN_TOI_DA and x[i + 4] + 256 * x[i + 5] == byte)
		gop += x[i + 8:i + 8 + byte * h]
		i += 8 + byte * h
	la("ghép mảnh lại đủ ảnh", gop, diem)
	la("đuôi: đẩy giấy, cắt, kêu 5", x[i:], b"\n\n\n\n\x1dVB\x00\x1bB\x05\x03")
	dung("tắt kêu", t.lenh_in(diem, t.RONG, cao, 0).endswith(b"\x1dVB\x00"))
	dong = t.ngat_dong("Bánh sinh nhật rấtdàikhôngcókhoảngtrắng cho bé", 10, len)
	dung("không dòng nào tràn", all(len(d) <= 10 for d in dong))
	la("không mất chữ", "".join(dong).replace(" ", ""), "Bánhsinhnhậtrấtdàikhôngcókhoảngtrắngchobé")


@ca("v948 địa chỉ máy in chỉ nhận mạng nội bộ; tình trạng chương trình in; tin bill kẹt")
def _khac():
	la("nội bộ", [t.ip_noi_bo(x) for x in ("192.168.1.50", "10.0.0.9", "172.20.1.1")], [True] * 3)
	la("ngoài và sai", [t.ip_noi_bo(x) for x in ("8.8.8.8", "172.32.0.1", "192.168.1.300", "abc", "", None, "127.0.0.1")], [False] * 7)
	la("chưa thấy, đang chạy, mất", [t.tinh_trang_hop(x)[0] for x in (None, 0, 90, 91)], ["do", "xanh", "xanh", "do"])
	ds = [{"phieu": "GIA-%d" % i, "loi": "Máy in hết giấy" if i == 3 else "", "creation": "2026-12-22 09:15:00"} for i in range(7)]
	x = in_bep.soan_tin_ket(ds)
	la("tin kẹt", x[:3], ["7 bill chờ từ 09:15", "Lý do: Máy in hết giấy", "Phiếu: GIA-0, GIA-1, GIA-2, GIA-3, GIA-4 và 2 phiếu nữa"])
	dung("không rõ lý do thì chỉ xem máy tính", "máy tính của Sales" in in_bep.soan_tin_ket(ds[:1])[1])


# ------------------------------------------------------------- chương trình in, chạy thật qua mạng nội bộ


def _nap_tram(thu_muc):
	spec = importlib.util.spec_from_file_location("in_bep_tram_thu", os.path.join(KHO, "cong_cu", "in_bep", "in_bep_tram.py"))
	m = importlib.util.module_from_spec(spec)
	spec.loader.exec_module(m)
	m.THU_MUC = thu_muc
	m.ghi = lambda cau: None
	return m


class MayInGia:
	"""Máy in giả nghe TCP: trả lời DLE EOT theo `tinh_trang`, trả lời GS r nếu `xac_nhan`."""

	def __init__(self, tinh_trang=0x12, xac_nhan=True, ngat_giua=False):
		self.tinh_trang, self.xac_nhan, self.ngat_giua, self.bill = tinh_trang, xac_nhan, ngat_giua, []
		self.s = socket.socket()
		self.s.bind(("127.0.0.1", 0))
		self.s.listen(5)
		self.cong = self.s.getsockname()[1]
		threading.Thread(target=self.chay, daemon=True).start()

	def chay(self):
		while True:
			try:
				c, _ = self.s.accept()
			except OSError:
				return
			with c:
				du = b""
				while True:
					try:
						x = c.recv(65536)
					except OSError:
						break
					if not x:
						break
					du += x
					if du == b"\x10\x04\x02":
						du = b""
						if self.tinh_trang is not None:
							c.sendall(bytes([self.tinh_trang]))
					elif du and self.ngat_giua:
						break
					elif du.endswith(b"\x1dr\x01"):
						self.bill.append(du[:-3])
						du = b""
						if self.xac_nhan:
							c.sendall(b"\x00")


@contextlib.contextmanager
def _may_chu(viec):
	"""Máy chủ giả: lay trả `viec` rồi hết, bao ghi vào danh sách; hong là số lần bao trả 502."""
	kq = {"bao": [], "hong": 0, "khoa": []}

	class X(http.server.BaseHTTPRequestHandler):
		def do_POST(self):
			than = dict(urllib.parse.parse_qsl(self.rfile.read(int(self.headers["Content-Length"] or 0)).decode()))
			kq["khoa"].append(self.headers.get("X-Vagabond-Khoa"))
			ma, ra = 200, {}
			if self.headers.get("X-Vagabond-Khoa") != "khoa-thu":
				ma = 401
			elif self.path.endswith(".lay"):
				ra = {"nhip": 8, "viec": viec.pop(0) if viec else []}
			elif kq["hong"]:
				kq["hong"] -= 1
				ma = 502
			else:
				ds = json.loads(than["ket_qua"])
				kq["bao"].append(ds)
				ra = {"da_nhan": [d["id"] for d in ds]}
			b = json.dumps({"message": ra}).encode()
			self.send_response(ma)
			self.send_header("Content-Length", str(len(b)))
			self.end_headers()
			self.wfile.write(b)

		def log_message(self, *a):
			pass

	s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), X)
	threading.Thread(target=s.serve_forever, daemon=True).start()
	try:
		yield "http://127.0.0.1:%d" % s.server_port, kq
	finally:
		s.shutdown()
		s.server_close()


def _viec(ma, may, giao="g1"):
	return {"id": ma, "giao": giao, "bep": P, "ip": "127.0.0.1", "cong": may.cong, "lenh": base64.b64encode(b"BILL-" + ma.encode()).decode()}


@ca("v948 chương trình in: in xong mới báo; mất mạng lúc báo thì báo lại, bill giao lại lần hai KHÔNG in hai tờ kể cả khi vừa khởi động lại")
def _tram():
	with tempfile.TemporaryDirectory() as d:
		m = _nap_tram(d)
		may = MayInGia()
		with _may_chu([[_viec("a", may), _viec("b", may)], [_viec("a", may, "g2")]]) as (goc, kq):
			kq["hong"] = 1
			tr = m.Tram("khoa-thu", goc)
			try:
				tr.mot_luot()
				dung("báo hỏng phải ném lỗi để vòng ngoài thử lại", False)
			except m.urllib.error.HTTPError:
				pass
			la("đã in hai tờ", may.bill, [b"BILL-a", b"BILL-b"])
			tr2 = m.Tram("khoa-thu", goc)  # máy tính vừa khởi động lại, quên kết quả còn nợ
			tr2.mot_luot()
			la("giao lại không in thêm", len(may.bill), 2)
			la("báo đã in theo lượt giao mới", kq["bao"], [[{"id": "a", "giao": "g2", "ok": 1}]])
			tr.mot_luot()
			la("bản cũ báo nốt phần nợ", sorted(x["id"] for x in kq["bao"][1]), ["a", "b"])


@ca("v948 chương trình in: hết giấy, mở nắp, máy tắt thì KHÔNG gửi lệnh in; rớt giữa chừng thì báo không rõ; máy không biết xác nhận vẫn tính là in")
def _tram_loi():
	with tempfile.TemporaryDirectory() as d:
		m = _nap_tram(d)

		def loi(may, cho=1):
			try:
				m.in_ra("127.0.0.1", may.cong, b"BILL", cho)
				return None
			except m.LoiIn as e:
				return str(e), e.khong_ro

		for tt, cau in ((0x32, "Máy in hết giấy"), (0x16, "Máy in đang mở nắp")):
			may = MayInGia(tt)
			la(cau, loi(may), (cau, False))
			la("không gửi bill", may.bill, [])
		with socket.socket() as trong:
			trong.bind(("127.0.0.1", 0))  # giữ cổng mà không nghe: nối vào bị từ chối như máy in đã tắt
			tat = type("Tat", (), {"cong": trong.getsockname()[1]})
			dung("máy tắt", "Không nối được máy in" in (loi(tat) or ("",))[0])
		la("rớt giữa chừng là không rõ", (loi(MayInGia(ngat_giua=True)) or (0, 0))[1], True)
		im_lang = MayInGia(xac_nhan=False)
		la("máy không có lệnh xác nhận", (loi(im_lang), im_lang.bill), (None, [b"BILL"]))


@ca("v948 chương trình in: khoá sai dừng hỏi; tệp tự chạy đúng đường dẫn có khoảng trắng; khoá chỉ người dùng máy đọc được")
def _tram_cai():
	with tempfile.TemporaryDirectory() as d:
		m = _nap_tram(d)
		with _may_chu([]) as (goc, kq):
			try:
				m.Tram("sai", goc).mot_luot()
				dung("khoá sai phải báo", False)
			except m.KhoaSai:
				pass
		la("Windows", m.noi_dung_tu_chay("win32", "C:\\Py thon\\pythonw.exe", "C:\\Users\\May Thu\\a.py"),
			'CreateObject("WScript.Shell").Run """C:\\Py thon\\pythonw.exe"" ""C:\\Users\\May Thu\\a.py""", 0, False\r\n')
		import plistlib

		p = plistlib.loads(m.noi_dung_tu_chay("darwin", "/usr/bin/python3", "/Users/a & b/x.py").encode())
		la("Mac", (p["ProgramArguments"], p["KeepAlive"]), (["/usr/bin/python3", "/Users/a & b/x.py"], True))
		m.luu_json("cai_dat.json", {"khoa": "x"})
		with _may_chu([]) as (goc, kq):
			tr, nghi = m.Tram("khoa-thu", goc), []
			tr.do_nen = lambda: None

			def cai_lai(giay):
				nghi.append(giay)
				m.luu_json("cai_dat.json", {"khoa": "moi"})
				os.utime(m.tep("cai_dat.json"), ns=(1, 1))

			with unittest.mock.patch.object(m.time, "sleep", cai_lai):
				tr.chay_mai()
			la("cài lại thì bản cũ tự dừng sau một lượt", nghi, [8])
		if os.name != "nt":
			la("quyền tệp khoá", os.stat(m.tep("cai_dat.json")).st_mode & 0o77, 0)


# ------------------------------------------------------------- màn và nối dây


@ca("v948 màn Bill bếp chạy thật trong node")
def _man():
	r = subprocess.run(["node", os.path.join(GOC, "hanh_vi", "bill_bep_948.js")], capture_output=True, text=True, timeout=120)
	la("bill_bep_948.js chạy xanh", (r.returncode, (r.stderr or "")[-600:]), (0, ""))


@ca("v948 nối dây: hook gửi và huỷ phiếu, lịch báo kẹt, ô trên phân hệ Sản xuất; mã khoá không trả ra màn")
def _noi():
	from vagabond import hooks
	from vagabond.duong_app import MAN

	mr = hooks.doc_events["Material Request"]
	dung("gửi phiếu", "vagabond.in_bep.khi_gui" in mr["on_submit"] and "vagabond.tin_kho.khi_co_yeu_cau_sx" in mr["on_submit"])
	dung("huỷ phiếu", "vagabond.in_bep.khi_huy" in mr["on_cancel"])
	dung("báo kẹt mỗi 5 phút", "vagabond.in_bep.kiem_ket" in hooks.scheduler_events["cron"]["*/5 * * * *"])
	dung("màn", ("BILLBEP", "Bill bếp", None) in MAN)
	with open(os.path.join(GOC, "..", "..", "vagabond", "doctype", "vagabond_cai_dat_in_bep", "vagabond_cai_dat_in_bep.json"), encoding="utf-8") as f:
		la("Desk không hiện khoá băm", [x.get("hidden") for x in json.load(f)["fields"] if x["fieldname"] == "khoa_bam"], [1])
