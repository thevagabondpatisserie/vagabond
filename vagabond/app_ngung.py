"""v1349: app ngưng đúng giờ vào ca thì người đang chờ bấm không bị tính đi muộn (anh Việt chọn 01/01/2027).

Sáng 31/12/2026 máy chủ ngưng vài phút quanh 05:00, ca 05:00 chỉ bấm được khi app chạy lại nên thành đi muộn. Máy chủ
tự biết mình ngưng từ lúc nào tới lúc nào, nên không phải tin giờ trên điện thoại và không ai phải sửa tay.

Cách biết: mỗi lượt gọi web chạm một tệp nhịp (nhiều nhất một lần mỗi NHIP_GIAY cho một tiến trình; máy giám sát của
Frappe Cloud gọi đều nên ban đêm vẫn có nhịp). Lượt gọi đầu tiên sau một khoảng trống dài ghi lại khoảng đó. Cập nhật
phiên bản cũng là app ngưng: lúc bảo trì Frappe từ chối lượt gọi trước khi tới hook này. Giữ trong tệp của site, không
dùng Redis (mất khi máy khởi động lại), không ghi cơ sở dữ liệu ở mọi lượt gọi.
"""
import datetime
import fcntl
import json
import os
import time

NHIP_GIAY = 20            # một tiến trình chạm tệp nhịp thưa nhất bấy nhiêu giây
NGUONG_GIAY = 180         # im lâu từ bấy nhiêu thì là app ngưng
BU_PHUT = 10              # bấm trong bấy nhiêu phút sau khi app chạy lại thì được tính đúng giờ vào ca
GIU = 50                  # số lần ngưng giữ lại
TEP_NHIP, TEP_KHOA, TEP_SO = "nhip", "khoa", "ngung.json"

_lan_cuoi = {}            # thư mục: giây máy (monotonic) lần chạm gần nhất của tiến trình này


def them_lan(ds, tu, den):
	"""THUẦN: thêm một lần ngưng. Máy chập chờn (chạy lại chưa tới NGUONG_GIAY đã ngưng tiếp) thì tính là một lần."""
	ds = list(ds or [])
	if ds and (tu - ds[-1][1]).total_seconds() < NGUONG_GIAY:
		ds[-1] = (min(ds[-1][0], tu), max(ds[-1][1], den))
	else:
		ds.append((tu, den))
	return ds[-GIU:]


def lan_duoc_bu(ds, bat_dau, luc_bam):
	"""THUẦN: lần app ngưng làm người này không bấm kịp giờ vào ca, None là không có. Ca phải bắt đầu đúng lúc app
	ngưng, và lượt bấm nằm trong BU_PHUT phút sau khi app chạy lại. Tới trễ hơn nữa thì vẫn là đi muộn như thường."""
	if not bat_dau or not luc_bam or luc_bam <= bat_dau:
		return None
	for tu, den in reversed(ds or []):
		if tu <= bat_dau <= den <= luc_bam <= den + datetime.timedelta(minutes=BU_PHUT):
			return tu, den
	return None


def khoang(lan):
	"""THUẦN: "App ngưng 04:58 tới 05:04"."""
	return "App ngưng %s tới %s" % (str(lan[0])[11:16], str(lan[1])[11:16])


def doc(thu_muc):
	"""Các lần ngưng đã ghi, cũ trước. Chưa có hay hỏng thì là rỗng."""
	try:
		with open(os.path.join(thu_muc, TEP_SO), encoding="utf-8") as f:
			return [tuple(datetime.datetime.fromisoformat(x) for x in lan) for lan in json.load(f)]
	except (OSError, ValueError, TypeError):
		return []


def _ghi(thu_muc, ds):
	dich = os.path.join(thu_muc, TEP_SO)
	with open(dich + ".tam", "w", encoding="utf-8") as f:
		json.dump([[str(tu), str(den)] for tu, den in ds], f)
	os.replace(dich + ".tam", dich)


def _im_lau(nhip):
	"""Giây từ nhịp cuối của mọi tiến trình. None là chưa có nhịp nào."""
	try:
		return time.time() - os.stat(nhip).st_mtime
	except FileNotFoundError:
		return None


def _khoa(f):
	"""Giữ khoá tệp, chờ tối đa khoảng 1 giây: không để một tiến trình treo kéo cả app đứng theo."""
	for _ in range(20):
		try:
			fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
			return True
		except BlockingIOError:
			time.sleep(0.05)
	return False


def dap(thu_muc, bay_gio):
	"""Một nhịp sống. bay_gio: hàm trả giờ của tiệm. Trả lần ngưng vừa ghi, None là không có gì mới."""
	os.makedirs(thu_muc, exist_ok=True)
	nhip = os.path.join(thu_muc, TEP_NHIP)
	im = _im_lau(nhip)
	if im is not None and im < NGUONG_GIAY:
		os.utime(nhip)
		return None
	with open(os.path.join(thu_muc, TEP_KHOA), "a") as f:
		if not _khoa(f):
			return None
		# Nhiều lượt gọi cùng tới lúc app vừa chạy lại: đọc lại SAU khoá, chỉ lượt đầu ghi.
		im = _im_lau(nhip)
		lan = None
		try:
			if im is not None and im >= NGUONG_GIAY:
				den = bay_gio().replace(microsecond=0)
				lan = ((den - datetime.timedelta(seconds=im)).replace(microsecond=0), den)
				_ghi(thu_muc, them_lan(doc(thu_muc), *lan))
		finally:
			# Ghi sổ TRƯỚC, chạm nhịp SAU: ai thấy nhịp mới thì cũng đọc được lần ngưng vừa rồi.
			with open(nhip, "a"):
				os.utime(nhip)
		return lan


def _thu_muc():
	import frappe

	return os.path.abspath(frappe.get_site_path("private", "vgb_app_ngung"))


def truoc_request():
	"""Hook before_request, chạy ở MỌI lượt gọi: xét rẻ trước, hỏng thì bỏ qua, không bao giờ làm hỏng lượt gọi."""
	try:
		thu_muc = _thu_muc()
		nay = time.monotonic()
		if nay - _lan_cuoi.get(thu_muc, -NHIP_GIAY) < NHIP_GIAY:
			return
		_lan_cuoi[thu_muc] = nay
		import frappe
		from frappe.utils import now_datetime

		lan = dap(thu_muc, now_datetime)
		if lan:
			# Để kỹ thuật tra lại sau này; ghi qua hàng đợi nên không chạm giao dịch của lượt gọi.
			frappe.log_error(title="App ngưng", message="%s: %s tới %s" % ((khoang(lan),) + lan), defer_insert=True)
	except Exception:
		return


def bu_gio_vao(bat_dau, luc_bam):
	"""Lần ngưng cho phép tính đúng giờ vào ca, None là không bù. Lỗi đọc thì không bù, lượt chấm vẫn ghi."""
	try:
		return lan_duoc_bu(doc(_thu_muc()), bat_dau, luc_bam)
	except Exception:
		return None
