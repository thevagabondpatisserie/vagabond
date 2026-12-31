# -*- coding: utf-8 -*-
"""v657: số bản app đang có trên máy chủ, để máy đang mở app biết mà tải lại.

Vì sao có tệp này (Dễ báo 14/11/2026, ảnh phiếu tạm tính HDB-26-11-02668 in
13:11): mã QR chuyển khoản in ra chỉ còn một góc, đúng lỗi v655 đã sửa và đã
deploy lúc 01:43 cùng ngày. Dựng lại đúng phiếu đó bằng mã trước v655 thì ra
y hệt ảnh; bằng mã hiện tại thì ra đủ ô. Máy quầy để trang app mở từ hôm
trước nên vẫn chạy bản cũ: app nạp mã một lần lúc mở trang và không có cách
nào biết máy chủ đã có bản mới. Mọi bản sửa đều không tới quầy cho tới khi ai
đó tự tải lại trang.

Trang app hỏi số bản ở đây vài phút một lần (73-ban-moi.js). Số đọc thẳng từ
tệp nguồn của app đang cài trên máy chủ, cùng cách đọc với chốt chặn hạ số
APPVER (trang.so_appver), nên không có chỗ thứ hai phải nhớ tăng số.
"""

import datetime
import os
import re

import frappe

# Tệp nguồn mang dòng `var APPVER = '...'` của app /bep.
TEP_APPVER = os.path.join(os.path.dirname(os.path.abspath(__file__)),
	"public", "js", "bep", "12-van-don.js")

_DEM = {"luc": None, "so": -1}


def doc_so(duong=TEP_APPVER):
	"""Số APPVER trong tệp nguồn, -1 khi không đọc được. Nhớ theo giờ sửa tệp."""
	from vagabond.trang import so_appver
	try:
		luc = os.path.getmtime(duong)
	except OSError:
		return -1
	if _DEM["luc"] != (duong, luc):
		with open(duong, encoding="utf-8") as f:
			_DEM["so"] = so_appver(f.read())
		_DEM["luc"] = (duong, luc)
	return _DEM["so"]


@frappe.whitelist()
def hien_tai():
	"""Số bản app trên máy chủ. Chỉ người đã đăng nhập gọi được."""
	return {"appver": doc_so()}


# ------------------------------------------------------------------ v854
# Bản tin "Có gì mới" ngay trong app (anh Việt 16/12/2026, phương án A): bong
# bóng ở nút tải lại cho mọi nhân viên, có tính năng mới và việc cần làm của
# từng bộ phận. Nguồn DUY NHẤT là mục `## vNNN` trong so_tay/_phien-ban.md,
# tệp đã bắt buộc mỗi bản (ca thu_so_tay_phien_ban_645). Tệp đi cùng mã nên
# deploy xong là app đọc được ngay; tin Zalo, Telegram phát hành lấy cùng các
# dòng "Mới:" (cong_cu/tin_phat_hanh.py). Cú pháp thêm, ngoài dòng "- <mục>":
#   Mới: <một câu> [| <tên mục sổ tay>]
#   Việc <nhóm>: <một câu> | <tên mục sổ tay>
# với <nhóm> là một trong NHOM. Bản cũ chưa có dòng "Mới:" thì lấy tên các
# mục sổ tay của bản làm "Có gì mới".

TEP_SO_DOI = os.path.join(os.path.dirname(os.path.abspath(__file__)), "so_tay", "_phien-ban.md")

NHOM = ("Sales / Quầy", "Bếp / Kho", "Kế toán / Thu mua", "Marketing")
# Bộ phận trên tài khoản (Department, bỏ đuôi " - TV") -> nhóm nhận việc.
# Giám đốc, Quản lý cửa hàng và bộ phận chưa ghi thì thấy việc của mọi nhóm.
NHOM_BO_PHAN = {
	"Pha chế": "Sales / Quầy", "Thu ngân": "Sales / Quầy", "Phục vụ": "Sales / Quầy", "Sales": "Sales / Quầy",
	"Bếp Pastry": "Bếp / Kho", "Bếp Baker": "Bếp / Kho", "Bếp Lab": "Bếp / Kho", "Sonneto Lab": "Bếp / Kho",
	"Kho": "Bếp / Kho", "Kế toán": "Kế toán / Thu mua", "Thu mua": "Kế toán / Thu mua", "Marketing": "Marketing",
}
MOI_TOI_DA = 5
VIEC_TOI_DA = 3
DAI_TOI_DA = 180
KHONG_DOI = "Không đổi thao tác:"
TRAN_KHOANG = 40

_DEM_TIN = {"luc": None, "ban": {}}


def _cat(chuoi):
	"""'câu | mục' -> (câu, mục hoặc ''). THUẦN."""
	if "|" in chuoi:
		a, b = chuoi.rsplit("|", 1)
		return a.strip(), b.strip()
	return chuoi.strip(), ""


def doc_ban_tin(chuoi):
	"""THUẦN: nội dung _phien-ban.md -> {số: {muc, moi, viec, ngam}}.

	muc: tên mục sổ tay của bản (dòng "- "); moi: [{chu, muc}] từ dòng "Mới:";
	viec: {nhóm: [{chu, muc}]} từ dòng "Việc <nhóm>:"; ngam: bản sửa ngầm."""
	ra, cur = {}, None
	for dong in (chuoi or "").split("\n"):
		d = dong.strip()
		m = re.match(r"^## v(\d+)$", d)
		if m:
			cur = ra.setdefault(int(m.group(1)), {"muc": [], "moi": [], "viec": {}, "ngam": False})
			continue
		if cur is None or not d:
			continue
		if d.startswith("## "):
			cur = None
			continue
		if d.startswith("- "):
			x = d[2:].strip()
			if x.startswith(KHONG_DOI):
				cur["ngam"] = True
			elif x:
				cur["muc"].append(x)
			continue
		if d.startswith("Mới:"):
			chu, muc = _cat(d[4:])
			if chu:
				cur["moi"].append({"chu": chu, "muc": muc})
			continue
		m = re.match(r"^Việc (.+?):\s*(.*)$", d)
		if m and m.group(1).strip() in NHOM:
			chu, muc = _cat(m.group(2))
			if chu:
				cur["viec"].setdefault(m.group(1).strip(), []).append({"chu": chu, "muc": muc})
	return ra


def loi_ban_tin(b):
	"""THUẦN: lỗi trình bày của một bản (để ca kiểm chặn bản mới viết dài)."""
	loi = []
	if len(b["moi"]) > MOI_TOI_DA:
		loi.append("quá %d dòng Mới" % MOI_TOI_DA)
	for x in b["moi"]:
		if len(x["chu"]) > DAI_TOI_DA:
			loi.append("dòng Mới dài quá %d ký tự: %s" % (DAI_TOI_DA, x["chu"][:40]))
	for nhom, ds in b["viec"].items():
		if len(ds) > VIEC_TOI_DA:
			loi.append("%s quá %d việc" % (nhom, VIEC_TOI_DA))
		for x in ds:
			if len(x["chu"]) > DAI_TOI_DA:
				loi.append("việc dài quá %d ký tự: %s" % (DAI_TOI_DA, x["chu"][:40]))
			if not x["muc"]:
				loi.append("việc thiếu tên mục sổ tay sau dấu |: %s" % x["chu"][:40])
	return loi


def nhom_cua(bo_phan):
	"""THUẦN: bộ phận trên tài khoản -> nhóm nhận việc, '' khi thấy mọi nhóm."""
	t = (bo_phan or "").strip()
	if t.endswith(" - TV"):
		t = t[:-5].strip()
	return NHOM_BO_PHAN.get(t, "")


def mot_ban(so, b):
	"""THUẦN: một bản để trả cho app. Chưa có dòng Mới thì lấy tên mục sổ tay."""
	moi = list(b["moi"]) or [{"chu": m, "muc": m} for m in b["muc"]]
	return {"so": so, "moi": moi, "viec": {n: list(b["viec"].get(n) or []) for n in NHOM}, "ngam": b["ngam"] and not moi}


def gop_khoang(ban, tu, den):
	"""THUẦN: các bản tu < số <= den, mới nhất trước (đợt deploy gộp nhiều bản)."""
	tu, den = int(tu), int(den)
	tu = max(tu, den - TRAN_KHOANG)
	return [mot_ban(s, ban[s]) for s in sorted(ban, reverse=True) if tu < s <= den]


def doc_tat_ca(duong=None):
	duong = duong or TEP_SO_DOI
	try:
		luc = os.path.getmtime(duong)
	except OSError:
		return {}
	if _DEM_TIN["luc"] != (duong, luc):
		with open(duong, encoding="utf-8") as f:
			_DEM_TIN["ban"] = doc_ban_tin(f.read())
		_DEM_TIN["luc"] = (duong, luc)
	return _DEM_TIN["ban"]


def _so_nguyen(x, mac_dinh):
	try:
		return int(x)
	except (TypeError, ValueError):
		return mac_dinh


def ngay_len(ds_patch):
	"""THUẦN: [(patch, creation)] của Patch Log -> {số: 'YYYY-MM-DD HH:MM'}.
	Dòng dong_bo_cau_truc #vNNN chạy đúng lúc bản đó lên site (mục D3)."""
	ra = {}
	for patch, luc in ds_patch or []:
		m = re.search(r"dong_bo_cau_truc #v(\d+)\s*$", patch or "")
		if m and luc:
			so = int(m.group(1))
			t = str(luc)[:16]
			if so not in ra or t < ra[so]:
				ra[so] = t
	return ra


def _ngay_len():
	"""Giờ lên site của từng bản, đọc Patch Log (chỉ đọc, bỏ qua quyền vì
	nhân viên không có quyền xem Patch Log)."""
	try:
		ds = frappe.get_all("Patch Log", filters={"patch": ["like", "vagabond.patches.dong_bo_cau_truc #v%"]},
			fields=["patch", "creation"], limit_page_length=0)
	except Exception:
		return {}
	return ngay_len([(d.get("patch"), d.get("creation")) for d in ds])


def _gan_ngay(ds):
	ngay = _ngay_len()
	for b in ds:
		b["ngay"] = ngay.get(b["so"], "")
	return ds


DOT_PHUT = 90


def _phut(t):
	m = re.match(r"(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2})", t or "")
	if not m:
		return None
	y, mo, d, h, mi = (int(x) for x in m.groups())
	return ((datetime.date(y, mo, d) - datetime.date(2000, 1, 1)).days * 24 + h) * 60 + mi


def tu_cua_dot(ngay, den):
	"""THUẦN: số bản đứng ngay trước đợt deploy chứa bản den.

	Một đợt gộp (16/12: v859 tới v874) chạy mọi dòng dong_bo_cau_truc trong
	cùng một lượt cập nhật, nên giờ lên của các bản trong đợt sát nhau. Máy
	chưa đọc bản nào (lần đầu có bảng Bản mới) thì xem cả đợt, không chỉ bản
	cuối: bản cuối của đợt hay là bản sửa ngầm, đọc riêng nó thì rỗng và cả
	đợt bị tính đã đọc (17/12: không thấy bong bóng sau deploy v874).
	Không biết giờ lên của den thì chỉ lấy bản den."""
	den = int(den)
	goc = _phut((ngay or {}).get(den))
	if goc is None:
		return den - 1
	dot = [s for s, t in ngay.items() if s <= den and _phut(t) is not None and abs(goc - _phut(t)) <= DOT_PHUT]
	return min(dot) - 1


@frappe.whitelist()
def ban_tin(tu=None, den=None, bo_phan=None, dot=None):
	"""Có gì mới và việc từng nhóm của các bản tu < số <= den (mặc định: bản
	đang cài). bo_phan: bộ phận trên tài khoản người xem, để app mở sẵn việc
	của nhóm mình. dot=1 và không có tu: lấy cả đợt deploy chứa bản den
	(tu_cua_dot). Chỉ đọc tệp trong app và Patch Log."""
	den_so = _so_nguyen(den, None)
	if den_so is None:
		den_so = doc_so()
	tu_so = _so_nguyen(tu, None)
	if tu_so is None:
		tu_so = tu_cua_dot(_ngay_len(), den_so) if _so_nguyen(dot, 0) else den_so - 1
	return {"den": den_so, "nhom": nhom_cua(bo_phan), "cac_nhom": list(NHOM),
		"ban": _gan_ngay(gop_khoang(doc_tat_ca(), tu_so, den_so))}


@frappe.whitelist()
def cac_ban(n=20, bo_phan=None, duoi=None):
	"""Màn Các bản đã lên: n bản mới nhất tới bản đang cài, bỏ bản sửa ngầm.
	duoi: chỉ lấy bản nhỏ hơn số này (mục Các bản trước trong bảng Bản mới).
	Khoảng tính từ mốc duoi, không từ bản đang cài, để máy đọc lần cuối từ
	lâu vẫn thấy bản trước đợt đang xem (Codex #841)."""
	n = min(max(_so_nguyen(n, 20), 1), TRAN_KHOANG)
	den = doc_so()
	d = _so_nguyen(duoi, None)
	if d is not None:
		den = min(den, d - 1)
	ds = [b for b in gop_khoang(doc_tat_ca(), -1, den) if b["moi"] or any(b["viec"].values())][:n]
	return {"den": den, "nhom": nhom_cua(bo_phan), "cac_nhom": list(NHOM), "ban": _gan_ngay(ds)}
