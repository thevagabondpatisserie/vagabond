#!/usr/bin/env python3
"""Chương trình in bill bếp, chạy ngầm trên máy tính của Sales (Windows hoặc Mac).

Cứ vài giây hỏi hệ thống Vagabond có bill nào chờ in không, có thì gửi sang máy in Xprinter trong
cùng mạng wifi rồi báo kết quả. Chỉ dùng thư viện có sẵn của Python 3.8 trở lên.

  python in_bep_tram.py cai-dat    hỏi khoá, chạy thử, tự chạy mỗi khi mở máy
  python in_bep_tram.py            chạy
  python in_bep_tram.py go         gỡ khỏi danh sách tự chạy

Khoá lấy ở màn Bill bếp, Cài đặt máy in, nút Tạo khoá cho chương trình in. Khoá nằm trong thư mục
người dùng của máy này, không gửi đi đâu ngoài máy chủ Vagabond.
"""

import base64
import json
import os
import shutil
import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

MAY_CHU = "https://app.thevagabondpatisserie.com"
THU_MUC = os.path.join(os.path.expanduser("~"), ".vagabond_in_bep")
CONG_IN = 9100
CONG_KHOA = 47910      # giữ một cổng nội bộ để không chạy hai bản trên cùng máy
CHO_XAC_NHAN = 20      # giây chờ máy in báo đã in hết
DO_LAI = 600           # giây giữa hai lần dò máy in trong mạng
NHO_BILL = 7 * 86400   # nhớ mã bill đã in bao lâu


def tep(ten):
	return os.path.join(THU_MUC, ten)


def ghi(cau):
	dong = time.strftime("%d/%m %H:%M:%S ") + cau
	try:
		print(dong, flush=True)
	except Exception:
		pass  # pythonw không có màn hình
	try:
		if os.path.exists(tep("nhat_ky.txt")) and os.path.getsize(tep("nhat_ky.txt")) > 1000000:
			os.replace(tep("nhat_ky.txt"), tep("nhat_ky_cu.txt"))
		with open(tep("nhat_ky.txt"), "a", encoding="utf-8") as f:
			f.write(dong + "\n")
	except OSError:
		pass


def doc_json(ten, mac_dinh):
	try:
		with open(tep(ten), encoding="utf-8") as f:
			return json.load(f)
	except (OSError, ValueError):
		return mac_dinh


def luu_json(ten, gia_tri):
	tam = tep(ten + ".tam")
	with open(tam, "w", encoding="utf-8") as f:
		json.dump(gia_tri, f)
		f.flush()
		os.fsync(f.fileno())
	os.chmod(tam, 0o600)
	os.replace(tam, tep(ten))


def moc_cai_dat():
	try:
		return os.stat(tep("cai_dat.json")).st_mtime_ns
	except OSError:
		return 0


# ------------------------------------------------------------- máy in


class LoiIn(Exception):
	"""khong_ro: lệnh có thể đã tới máy in, giấy có thể đã ra."""

	def __init__(self, cau, khong_ro=False):
		super().__init__(cau)
		self.khong_ro = khong_ro


def _doc_byte(s, giay, dung):
	"""Đọc tới khi gặp byte thoả `dung`; hết giờ thì None. Byte lạ thì bỏ qua."""
	het = time.time() + giay
	while time.time() < het:
		s.settimeout(max(0.05, het - time.time()))
		try:
			b = s.recv(1)
		except socket.timeout:
			return None
		if not b:
			raise ConnectionError("máy in ngắt kết nối")
		if dung(b[0]):
			return b[0]
	return None


def _tinh_trang(s):
	"""Câu lỗi nếu máy in đang không in được, "" nếu bình thường, None nếu máy in không trả lời."""
	s.sendall(b"\x10\x04\x02")
	b = _doc_byte(s, 2, lambda x: x & 0x93 == 0x12)
	if b is None:
		return None
	if b & 0x04:
		return "Máy in đang mở nắp"
	if b & 0x20:
		return "Máy in hết giấy"
	if b & 0x40:
		return "Máy in báo lỗi, tắt mở lại máy in"
	return ""


def in_ra(ip, cong, lenh, cho=CHO_XAC_NHAN):
	"""In một bill. Xong thì trả về, không xong thì ném LoiIn."""
	try:
		s = socket.create_connection((ip, cong), timeout=5)
	except OSError:
		raise LoiIn("Không nối được máy in, xem máy in có bật và cắm mạng không")
	da_gui = False
	try:
		loi = _tinh_trang(s)
		if loi:
			raise LoiIn(loi)
		s.settimeout(30)
		da_gui = True
		s.sendall(lenh + b"\x1dr\x01")
		# GS r trả lời SAU KHI in hết phần trước nó. Bit 4 luôn 0, khác với trả lời của DLE EOT.
		if _doc_byte(s, cho, lambda x: x & 0x90 == 0) is None:
			# Đời máy không có GS r thì im lặng: hỏi thẳng tình trạng, máy không báo lỗi là đã in.
			loi = _tinh_trang(s)
			if loi:
				raise LoiIn(loi, True)
	except OSError as e:
		raise LoiIn("Mất kết nối với máy in giữa chừng (%s)" % type(e).__name__, da_gui)
	finally:
		s.close()


def do_may_in():
	"""Địa chỉ đang mở cổng máy in trong cùng mạng, để màn Cài đặt cho chọn thay vì gõ."""
	try:
		u = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
		u.connect(("10.255.255.255", 1))  # UDP, không gửi gì, chỉ để biết địa chỉ của máy này
		minh = u.getsockname()[0]
		u.close()
	except OSError:
		return []
	dau, thay = minh.rsplit(".", 1)[0], []

	def thu(i):
		try:
			socket.create_connection(("%s.%d" % (dau, i), CONG_IN), timeout=1).close()
			thay.append(i)
		except OSError:
			pass

	for a in range(1, 255, 64):
		ds = [threading.Thread(target=thu, args=(i,), daemon=True) for i in range(a, min(a + 64, 255))]
		[x.start() for x in ds]
		[x.join(3) for x in ds]
	return ["%s.%d" % (dau, i) for i in sorted(thay)]


# ------------------------------------------------------------- máy chủ


class KhoaSai(Exception):
	pass


class Tram:
	def __init__(self, khoa, may_chu=MAY_CHU):
		self.khoa, self.may_chu = khoa, may_chu
		self.cho_bao = []      # kết quả chưa báo được vì mất mạng
		self.da_in = doc_json("da_in.json", {})
		self.may_thay = None
		self.lan_do = 0

	def goi(self, ham, **du_lieu):
		r = urllib.request.Request("%s/api/method/vagabond.in_bep.%s" % (self.may_chu, ham),
			data=urllib.parse.urlencode(du_lieu).encode(), headers={"X-Vagabond-Khoa": self.khoa, "Accept": "application/json",
				"User-Agent": "in-bep-tram/1"})
		try:
			with urllib.request.urlopen(r, timeout=25) as f:
				return json.loads(f.read().decode("utf-8")).get("message") or {}
		except urllib.error.HTTPError as e:
			if e.code in (401, 403):
				raise KhoaSai()
			raise

	def _nho(self, ma):
		moc = time.time()
		self.da_in = {k: v for k, v in self.da_in.items() if moc - v < NHO_BILL}
		self.da_in[ma] = moc
		luu_json("da_in.json", self.da_in)

	def _bao(self):
		if self.cho_bao:
			nhan = set(self.goi("bao", ket_qua=json.dumps(self.cho_bao[:50])).get("da_nhan") or [])
			self.cho_bao = [k for k in self.cho_bao if k["id"] not in nhan]

	def _in(self, v):
		kq = {"id": v["id"], "giao": v["giao"], "ok": 1}
		if v["id"] in self.da_in:
			return kq  # đã ra giấy, lần trước chưa báo được
		try:
			in_ra(v["ip"], int(v["cong"]), base64.b64decode(v["lenh"]))
			self._nho(v["id"])
			ghi("Đã in bill cho %s" % v["bep"])
		except LoiIn as e:
			kq.update(ok=0, loi=str(e), khong_ro=1 if e.khong_ro else 0)
			ghi("%s: %s" % (v["bep"], e))
		return kq

	def mot_luot(self):
		"""Báo kết quả còn nợ, hỏi việc mới, in, báo lại. Trả số giây nên nghỉ."""
		self._bao()
		k = self.goi("lay", **({"tim_thay": json.dumps(self.may_thay)} if self.may_thay is not None else {}))
		for v in k.get("viec") or []:
			self.cho_bao.append(self._in(v))
		self._bao()
		return max(3, min(60, int(k.get("nhip") or 8)))

	def do_nen(self):
		if time.time() - self.lan_do < DO_LAI:
			return
		self.lan_do = time.time()

		def chay():
			self.may_thay = do_may_in()

		threading.Thread(target=chay, daemon=True).start()

	def chay_mai(self):
		"""Chạy tới khi người dùng cài lại (tệp cài đặt đổi): nhường chỗ cho bản mới với khoá mới."""
		hong, moc = 0, moc_cai_dat()
		while moc_cai_dat() == moc:
			try:
				self.do_nen()
				nghi = self.mot_luot()
				if hong:
					ghi("Đã nối lại hệ thống")
				hong = 0
			except KhoaSai:
				if hong != -1:
					ghi("Khoá không đúng hoặc đã tạo khoá mới. Chạy lại: in_bep_tram.py cai-dat")
				hong, nghi = -1, 60
			except Exception as e:
				if hong <= 0:
					ghi("Chưa nối được hệ thống (%s), tự thử lại" % type(e).__name__)
				hong = max(hong, 0) + 1
				nghi = min(60, 5 * hong)
			time.sleep(nghi)


# ------------------------------------------------------------- cài đặt trên máy


def _noi_tu_chay():
	if sys.platform == "win32":
		return os.path.join(os.environ["APPDATA"], "Microsoft", "Windows", "Start Menu", "Programs", "Startup", "VagabondInBep.vbs")
	if sys.platform == "darwin":
		return os.path.expanduser("~/Library/LaunchAgents/com.vagabond.inbep.plist")
	return os.path.expanduser("~/.config/systemd/user/vagabond-in-bep.service")


def noi_dung_tu_chay(he, python, tep_chay):
	if he == "win32":
		# Trong chuỗi VBScript, hai dấu nháy kép liền nhau là một dấu nháy.
		return 'CreateObject("WScript.Shell").Run """%s"" ""%s""", 0, False\r\n' % (python, tep_chay)
	if he == "darwin":
		from xml.sax.saxutils import escape

		return ('<?xml version="1.0" encoding="UTF-8"?>\n<plist version="1.0"><dict><key>Label</key><string>com.vagabond.inbep</string>'
			'<key>ProgramArguments</key><array><string>%s</string><string>%s</string></array>'
			'<key>RunAtLoad</key><true/><key>KeepAlive</key><true/></dict></plist>\n' % (escape(python), escape(tep_chay)))
	return '[Unit]\nDescription=Vagabond in bep\n[Service]\nExecStart="%s" "%s"\nRestart=always\n[Install]\nWantedBy=default.target\n' % (python, tep_chay)


def _bat_tu_chay():
	noi, chay, python = _noi_tu_chay(), tep("in_bep_tram.py"), sys.executable
	if sys.platform == "win32":
		w = os.path.join(os.path.dirname(python), "pythonw.exe")
		python = w if os.path.exists(w) else python
	os.makedirs(os.path.dirname(noi), exist_ok=True)
	# VBScript chỉ đọc đúng tên thư mục có dấu tiếng Việt khi tệp là UTF-16.
	with open(noi, "w", encoding="utf-16" if sys.platform == "win32" else "utf-8", newline="") as f:
		f.write(noi_dung_tu_chay(sys.platform, python, chay))
	if sys.platform == "win32":
		subprocess.Popen(["wscript.exe", noi])
	elif sys.platform == "darwin":
		subprocess.call(["launchctl", "unload", noi], stderr=subprocess.DEVNULL)
		subprocess.check_call(["launchctl", "load", "-w", noi])
	else:
		subprocess.call(["systemctl", "--user", "daemon-reload"])
		subprocess.check_call(["systemctl", "--user", "enable", "--now", "vagabond-in-bep"])


def cai_dat():
	os.makedirs(THU_MUC, exist_ok=True)
	print("Cài chương trình in bill bếp Vagabond.")
	khoa = input("Dán khoá lấy ở màn Bill bếp rồi bấm Enter: ").strip()
	may = Tram(khoa)
	try:
		print("Đang dò máy in trong mạng, chờ khoảng 10 giây...")
		may.may_thay = do_may_in()
		may.mot_luot()
	except KhoaSai:
		sys.exit("Khoá không đúng. Vào màn Bill bếp, Cài đặt máy in, tạo khoá mới rồi chạy lại.")
	except (OSError, ValueError) as e:
		sys.exit("Chưa nối được hệ thống (%s). Kiểm tra mạng của máy này rồi chạy lại." % e)
	luu_json("cai_dat.json", {"khoa": khoa})
	if os.path.abspath(__file__) != os.path.abspath(tep("in_bep_tram.py")):
		shutil.copyfile(os.path.abspath(__file__), tep("in_bep_tram.py"))
	_bat_tu_chay()
	print("Máy in tìm thấy: %s" % (", ".join(may.may_thay) or "chưa thấy, bật máy in và cắm dây mạng vào cùng mạng với máy này"))
	print("Xong. Chương trình chạy ngầm và tự chạy mỗi khi mở máy. Về màn Bill bếp để chọn máy in và bấm In thử.")


def go():
	noi = _noi_tu_chay()
	if sys.platform == "darwin":
		subprocess.call(["launchctl", "unload", "-w", noi])
	elif sys.platform != "win32":
		subprocess.call(["systemctl", "--user", "disable", "--now", "vagabond-in-bep"])
	if os.path.exists(noi):
		os.remove(noi)
	print("Đã gỡ khỏi danh sách tự chạy. Khởi động lại máy là chương trình dừng hẳn.")


def _giu_may_thuc():
	"""Không cho máy tự ngủ khi chương trình đang chạy; màn hình vẫn tắt bình thường."""
	try:
		if sys.platform == "win32":
			import ctypes

			ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
		elif sys.platform == "darwin":
			subprocess.Popen(["caffeinate", "-i", "-w", str(os.getpid())])
	except Exception as e:
		ghi("Chưa giữ được máy khỏi ngủ (%s)" % type(e).__name__)


def chay():
	khoa = doc_json("cai_dat.json", {}).get("khoa")
	if not khoa:
		sys.exit("Chưa cài. Chạy: in_bep_tram.py cai-dat")
	giu = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
	for lan in range(100):
		try:
			giu.bind(("127.0.0.1", CONG_KHOA))
			break
		except OSError:
			time.sleep(1)  # bản cũ thấy cài lại thì tự dừng trong khoảng một phút
	else:
		return  # đã có một bản đang chạy
	_giu_may_thuc()
	ghi("Bắt đầu chạy")
	Tram(khoa).chay_mai()


if __name__ == "__main__":
	{"cai-dat": cai_dat, "go": go}.get(sys.argv[1] if len(sys.argv) > 1 else "", chay)()
