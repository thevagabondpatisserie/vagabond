# -*- coding: utf-8 -*-
"""Phép THUẦN cho cửa đọc site của GitHub Actions (giam_sat_may.py).

Vì sao có tệp này (anh Việt 16/12/2026)
---------------------------------------
Phiên Claude chạy trên đám mây không mở được site (proxy chặn), nên trước đây
mọi việc đọc Error Log, Patch Log sau deploy đều cần trình duyệt trên máy anh.
GitHub Actions thì gọi được site. Một tài khoản riêng chỉ có vai
"VGB - Giám sát máy" gọi hàm `vagabond.giam_sat_may.bao_cao`, hàm trả về bản tóm
tắt ĐÃ LÀM SẠCH, rồi workflow in ra log job.

Repo để công khai nên log job ai cũng đọc được. Vì vậy hàm KHÔNG BAO GIỜ trả
nội dung thô của lỗi: chỉ trả
  - tên nhóm lỗi lấy từ phần đầu tiêu đề, chỉ khi phần đó trông như tên mã
    (chữ không dấu, số, dấu chấm, gạch dưới, gạch ngang), còn lại về "khac";
  - tên lớp lỗi Python (ValidationError, KeyError...), KHÔNG kèm câu lỗi;
  - chỗ trong mã của app (vagabond/x.py:123 ham), không kèm giá trị biến;
  - tên doctype liên quan, KHÔNG kèm tên bản ghi;
  - số lần, giờ đầu, giờ cuối.
Tên bản vá và tên tác vụ nền là tên mã nên giữ nguyên, vẫn đi qua bộ lọc.
"""

import datetime as dt
import re

# Mặc định đọc 24 giờ, tối đa 7 ngày một lần gọi (đọc rộng hơn thì chia lượt).
GIO_MAC_DINH = 24
NGAY_TOI_DA = 7
# Trần số dòng đọc mỗi bảng. Chạm trần thì báo "bi_cat" để người đọc biết
# đang thiếu, không im lặng (sổ mẫu lỗi loại 2).
TRAN_DONG = 2000
TRAN_NHOM = 60
TRAN_BAN_VA = 200

_MA = re.compile(r"^[A-Za-z_][A-Za-z0-9_.\-]{0,79}$")
_LOP_LOI = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*\.)*([A-Za-z_][A-Za-z0-9_]*)$")
_KHUNG = re.compile(r'File "([^"]+)", line (\d+), in ([A-Za-z_<>][A-Za-z0-9_<>]*)')
_DOCTYPE = re.compile(r"^[A-Za-z][A-Za-z0-9 _\-]{0,79}$")
# Chuỗi số dài (điện thoại, tài khoản, mã giao dịch) và thư điện tử: lưới cuối.
_SO_DAI = re.compile(r"\d{5,}")
_THU = re.compile(r"[^\s@]+@[^\s@]+")


def lam_sach(chu):
	"""Lưới cuối cho MỌI chuỗi trả ra: che số dài, che thư, cắt 80 ký tự. THUẦN."""
	s = str(chu if chu is not None else "")
	s = _THU.sub("[thu]", s)
	s = _SO_DAI.sub("[so]", s)
	return s[:80]


def nhom_tu_tieu_de(tieu_de):
	"""Tên nhóm lỗi từ tiêu đề Error Log. THUẦN.

	Chỉ lấy phần trước dấu ":" đầu tiên, và chỉ khi phần đó trông như tên mã.
	Tiêu đề có chữ người (tên khách, câu tiếng Việt) thì về "khac".
	"""
	s = str(tieu_de or "").strip()
	if not s:
		return "khac"
	dau = s.split(":", 1)[0].strip()
	if not _MA.match(dau):
		return "khac"
	if _SO_DAI.search(dau):
		return "khac"
	return dau


def lop_loi(vet):
	"""Tên lớp lỗi ở dòng cuối của traceback, KHÔNG kèm câu lỗi. THUẦN."""
	dong = [d.strip() for d in str(vet or "").splitlines() if d.strip()]
	for d in reversed(dong):
		dau = d.split(":", 1)[0].strip()
		m = _LOP_LOI.match(dau)
		if m and (m.group(2).endswith(("Error", "Exception", "Warning", "Exit", "Interrupt", "Timeout"))
				or m.group(2) in ("DoesNotExistError", "StopIteration")):
			return m.group(2)
	return "khong_ro"


def cho_trong_app(vet, app="vagabond"):
	"""Khung cuối cùng của traceback nằm trong mã của app. THUẦN.

	Trả "vagabond/x.py:12 ham" hoặc "" khi lỗi không đi qua mã của app.
	Chỉ giữ đường dẫn sau thư mục apps/<app>/ (không lộ đường dẫn máy chủ).
	"""
	cuoi = ""
	# v872: frappe.get_traceback() bỏ đường dẫn bench ở đầu, nên Error Log thật ghi
	# "apps/vagabond/vagabond/x.py" (không có "/" đứng trước). Bản v836 chỉ khớp "/apps/vagabond/"
	# nên mọi nhóm lỗi trên site đều có "cho" rỗng (lượt đọc 16/12 không chỉ ra được tệp nào lỗi).
	moc = re.compile(r"(?:^|/)apps/%s/" % re.escape(app))
	for duong, dong, ham in _KHUNG.findall(str(vet or "")):
		m = moc.search(duong)
		if not m:
			continue
		sau = duong[m.end():]
		if not re.match(r"^[A-Za-z0-9_./\-]+$", sau):
			continue
		cuoi = "%s:%s %s" % (sau, dong, ham)
	return cuoi


def doctype_an_toan(ten):
	s = str(ten or "").strip()
	return s if s and _DOCTYPE.match(s) else ""


def doc_moc(tu_luc, bay_gio):
	"""Đổi chuỗi mốc giờ (giờ site, 'YYYY-MM-DD HH:MM') thành datetime. THUẦN.

	Rỗng thì lùi GIO_MAC_DINH giờ. Sai dạng thì ném ValueError có câu dễ hiểu.
	Mốc xa hơn NGAY_TOI_DA ngày bị kéo về NGAY_TOI_DA ngày, mốc tương lai bị từ chối.
	Trả (moc, bi_keo).
	"""
	s = str(tu_luc or "").strip()
	if not s:
		return bay_gio - dt.timedelta(hours=GIO_MAC_DINH), False
	moc = None
	for dang in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M", "%Y-%m-%d"):
		try:
			moc = dt.datetime.strptime(s, dang)
			break
		except ValueError:
			continue
	if moc is None:
		raise ValueError("Mốc giờ phải dạng YYYY-MM-DD HH:MM (giờ Việt Nam).")
	if moc > bay_gio:
		raise ValueError("Mốc giờ nằm sau giờ hiện tại của site.")
	san = bay_gio - dt.timedelta(days=NGAY_TOI_DA)
	if moc < san:
		return san, True
	return moc, False


def _gio(x):
	if isinstance(x, dt.datetime):
		return x.strftime("%Y-%m-%d %H:%M:%S")
	return lam_sach(x)[:19]


def gom_loi(ds):
	"""Gom các dòng Error Log thành nhóm đã làm sạch. THUẦN.

	ds: danh sách dict có method (tiêu đề), error (traceback), reference_doctype,
	creation. Trả ĐỦ các nhóm, sắp nhiều lần trước; cắt bằng cat_bot để còn đếm số bị bỏ.
	"""
	nhom = {}
	for d in ds or []:
		vet = d.get("error") or ""
		khoa = (
			nhom_tu_tieu_de(d.get("method")),
			lop_loi(vet),
			cho_trong_app(vet),
			doctype_an_toan(d.get("reference_doctype")),
		)
		g = nhom.get(khoa)
		luc = d.get("creation")
		if g is None:
			g = nhom[khoa] = {"so_lan": 0, "dau": luc, "cuoi": luc}
		g["so_lan"] += 1
		if luc is not None and (g["dau"] is None or luc < g["dau"]):
			g["dau"] = luc
		if luc is not None and (g["cuoi"] is None or luc > g["cuoi"]):
			g["cuoi"] = luc
	kq = []
	for (ten, lop, cho, doctype), g in nhom.items():
		kq.append({
			"nhom": lam_sach(ten),
			"lop_loi": lam_sach(lop),
			"cho": lam_sach(cho),
			"doctype": lam_sach(doctype),
			"so_lan": g["so_lan"],
			"dau": _gio(g["dau"]),
			"cuoi": _gio(g["cuoi"]),
		})
	kq.sort(key=lambda x: (-x["so_lan"], x["nhom"], x["lop_loi"], x["cho"]))
	return kq


def cat_bot(ds, tran, giu_cuoi=False):
	"""Cắt danh sách đã gom về tối đa `tran` mục. THUẦN.

	Trả (phần giữ, số mục bị bỏ). Codex #805: cắt sau bước gom cũng phải báo,
	không chỉ trần đọc cơ sở dữ liệu (sổ mẫu lỗi loại 2).
	"""
	ds = list(ds or [])
	bo = max(0, len(ds) - tran)
	if not bo:
		return ds, 0
	return (ds[-tran:] if giu_cuoi else ds[:tran]), bo


def ds_ban_va(ds):
	"""Patch Log đã làm sạch: tên bản vá, giờ, có bị bỏ qua không. THUẦN."""
	kq = []
	for d in ds or []:
		ten = str(d.get("patch") or "").strip()
		kq.append({
			"ban_va": lam_sach(ten) if _MA.match(ten.split(" ", 1)[0] or "x") else "khac",
			"luc": _gio(d.get("creation")),
			"bo_qua": 1 if d.get("skipped") else 0,
		})
	kq.sort(key=lambda x: x["luc"])
	return kq


def gom_tac_vu_hong(ds):
	"""Scheduled Job Log trạng thái Failed, gom theo tên tác vụ. THUẦN."""
	nhom = {}
	for d in ds or []:
		ten = str(d.get("scheduled_job_type") or "").strip()
		ten = ten if _MA.match(ten) else "khac"
		g = nhom.setdefault(ten, {"so_lan": 0, "cuoi": None})
		g["so_lan"] += 1
		luc = d.get("creation")
		if luc is not None and (g["cuoi"] is None or luc > g["cuoi"]):
			g["cuoi"] = luc
	kq = [{"tac_vu": lam_sach(k), "so_lan": v["so_lan"], "cuoi": _gio(v["cuoi"])} for k, v in nhom.items()]
	kq.sort(key=lambda x: (-x["so_lan"], x["tac_vu"]))
	return kq
