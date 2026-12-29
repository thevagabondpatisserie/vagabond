# -*- coding: utf-8 -*-
"""So may in va kho giay tung loai phieu (anh Viet 12/08/2026).

Hai viec khac nhau nam chung mot man, vi ca hai deu tra loi cau "phieu nay
in o dau, ra to to bao nhieu":

  1. SO THIET BI. Ba may in iPOS dang o 9 Tran Cao Van, moi may mot so
     seri. Khai o day de con biet may nao hong thi goi bao hanh cai nao,
     va mo chi nhanh moi thi them may chu khong phai lat so tay giay.

  2. KHO GIAY THEO LOAI PHIEU. Truoc day bon loai phieu deu go cung kho
     trong ma nguon: hoa don 80mm, phieu lam mon 80mm, tem 40x30mm, phieu
     chot ca 80mm. Doi mot may in khac kho la phai sua ma roi deploy.

MOT DIEU PHAI NOI THANG, khong duoc de man hinh hua hao:

  App in bang hop thoai in cua trinh duyet. Trinh duyet KHONG cho phep ma
  nguon chi dinh may in nao - do la rao can bao mat cua trinh duyet, khong
  phai thieu sot cua minh. Nghia la cai "may nay in hoa don" o day la ban
  ghi de nguoi doc biet, con muon phieu chay dung may thi phai dat may in
  mac dinh tren tung may tinh o quay, hoac dung trinh dieu khien in cua
  iPOS. Kho giay thi app dung THAT.
"""

import json
import re

import frappe
from frappe.utils import cint

from vagabond.lib import cfg, cfg_o

TRUONG = "vgb_may_in"

# Can tem: dich ngang, dich doc, va kho tem tu dat.
#
# Vi sao phai co, thay vi sua cho dung mot lan roi thoi (De 19/08/2026:
# *"kho tem in ra dang bi lech"*). Kho giay khai trong ma nguon la
# 40 x 30mm va dung dung, nhung giua CSS va giay that con hai lop nua:
# trinh duyet tu them le, va driver may in tu co gian cho vua. Hai lop do
# khac nhau tren tung may, tung ban Chrome, tung lan doi giay.
#
# Doan tu xa roi sua cung so trong ma nguon la mot vong lap khong loi ra:
# sua, deploy, in thu, van lech, sua tiep. Nen thay vi doan, cho chinh
# bang hai o so tren man Cai dat va mot nut in thu co vien bao quanh -
# nhin la biet lech bao nhieu mi li, chinh mot lan dung mai, doi may in
# khac cung khong phai sua ma nguon.
TRUONG_CAN = "vgb_can_tem"
CAN_MAC_DINH = {"ngang": 0.0, "doc": 0.0, "rong": 0.0, "cao": 0.0, "xoay": 0}

from vagabond.vai_cua_hang import VAI_QLCH

QUYEN_SUA = {"System Manager", "Accounts Manager", "Sales Manager", VAI_QLCH}

# Bon loai phieu app dang in. Them loai moi thi them mot dong o day, man
# Cai dat tu co them mot dong de chon kho.
VAI_TRO = [
	{"k": "hoa_don", "ten": "Hoá đơn cho khách", "mo": "Phiếu tính tiền đưa khách, in ở quầy thu ngân.", "ic": "🧾"},
	{"k": "phieu_mon", "ten": "Phiếu làm món", "mo": "Phiếu món nước cho quầy pha chế.", "ic": "🥤"},
	{"k": "tem", "ten": "Tem dán ly và dán bánh", "mo": "Tem nhỏ dán lên ly mang đi và hộp bánh.", "ic": "🏷"},
	{"k": "chot_ca", "ten": "Phiếu chốt ca", "mo": "Phiếu tổng kết cuối ca của thu ngân.", "ic": "📄"},
]

# Kho giay. "rong" la be ngang phan than in duoc, tru le hai bien - so nay
# di thang vao CSS ben app nen doi o day la doi ca ban in.
KHO_GIAY = [
	{"k": "80mm", "ten": "Giấy cuộn 80mm", "css": "80mm auto", "rong": 72, "cuon": 1},
	{"k": "58mm", "ten": "Giấy cuộn 58mm", "css": "58mm auto", "rong": 50, "cuon": 1},
	{"k": "tem_40x30", "ten": "Tem 40 x 30mm", "css": "40mm 30mm", "rong": 40, "cao": 30, "cuon": 0},
	{"k": "tem_50x30", "ten": "Tem 50 x 30mm", "css": "50mm 30mm", "rong": 50, "cao": 30, "cuon": 0},
	{"k": "tem_35x22", "ten": "Tem 35 x 22mm", "css": "35mm 22mm", "rong": 35, "cao": 22, "cuon": 0},
	# Máy Brother cuộn 62mm, máy tự cắt mỗi tem 45mm (cùng khổ tem HACCP, tem_lenh.CSS). Bếp chuyển
	# máy này xuống Sales 27/12/2026. "can_rieng": số căn tem chung đo cho tem 40x30 không áp vào đây.
	{"k": "tem_62x45", "ten": "Tem cuộn 62mm, cắt 45mm", "css": "62mm 45mm", "rong": 62, "cao": 45, "cuon": 0, "can_rieng": 1},
]

KHO_MAC_DINH = {"hoa_don": "80mm", "phieu_mon": "80mm", "tem": "tem_40x30", "chot_ca": "80mm"}

# Ba may in iPOS dang chay o 9 Tran Cao Van, thong so anh Viet gui
# 12/08/2026. Vua la gia tri khoi tao, vua la luoi do khi cau hinh tren
# Settings trong hoac hong dinh dang.
MAC_DINH = [
	{
		"ma": "MI1",
		"ten": "Máy in hoá đơn quầy",
		"hang": "iPOS.VN",
		"model": "iTP86",
		"loai": "Thermal Receipt Printer",
		"so_seri": "3.01.05.0094624112700613",
		"giao_tiep": "Serial, USB, Ethernet",
		"nguon_dien": "24V 2.5A",
		"xuat_xu": "Trung Quốc",
		"diem": "TCV",
		"vai_tro": ["hoa_don", "chot_ca"],
		"kho": "80mm",
		"ghi_chu": "",
		"qz": "",
		"bat": 1,
	},
	{
		"ma": "MI2",
		"ten": "Máy in tem",
		"hang": "iPOS.VN",
		"model": "ITP3300",
		"loai": "Thermal Barcode Printer",
		"so_seri": "2023040041",
		"giao_tiep": "USB, RS232, Ethernet",
		"nguon_dien": "24V 2.5A",
		"xuat_xu": "Trung Quốc",
		"diem": "TCV",
		"vai_tro": ["tem"],
		"kho": "tem_40x30",
		"ghi_chu": "Khổ giấy nhận được 20 đến 82mm. Tốc độ 125 đến 150mm/s. Lệnh EPSON ESC/POS. Sản xuất 2023.",
		"qz": "",
		"bat": 1,
	},
	{
		"ma": "MI3",
		"ten": "Máy in phiếu quầy bar",
		"hang": "iPOS.VN",
		"model": "iTP80",
		"loai": "Thermal Receipt Printer",
		"so_seri": "ITP8003242209",
		"giao_tiep": "USB, Serial, Ethernet",
		"nguon_dien": "24V 2.5A",
		"xuat_xu": "Trung Quốc",
		"diem": "TCV",
		"vai_tro": ["phieu_mon"],
		"kho": "80mm",
		"ghi_chu": "Khổ giấy 80mm. Tốc độ tối đa 230mm/s.",
		"qz": "",
		"bat": 1,
	},
]

MAU_MA = re.compile(r"^[A-Z0-9_]{2,10}$")


def _kho_hop_le(k):
	return k if any(x["k"] == k for x in KHO_GIAY) else ""


def _chuan(d, i=0):
	ma = str((d or {}).get("ma") or "").strip().upper()
	vt = (d or {}).get("vai_tro")
	if isinstance(vt, str):
		vt = [x.strip() for x in vt.replace(",", "\n").splitlines() if x.strip()]
	hop = {x["k"] for x in VAI_TRO}
	vt = [x for x in (vt or []) if x in hop]
	return {
		"ma": ma or ("MI%d" % (i + 1)),
		"ten": str((d or {}).get("ten") or "").strip() or "Máy in %d" % (i + 1),
		"hang": str((d or {}).get("hang") or "").strip(),
		"model": str((d or {}).get("model") or "").strip(),
		"loai": str((d or {}).get("loai") or "").strip(),
		"so_seri": str((d or {}).get("so_seri") or "").strip(),
		"giao_tiep": str((d or {}).get("giao_tiep") or "").strip(),
		"nguon_dien": str((d or {}).get("nguon_dien") or "").strip(),
		"xuat_xu": str((d or {}).get("xuat_xu") or "").strip(),
		"diem": str((d or {}).get("diem") or "").strip().upper(),
		"vai_tro": vt,
		"kho": _kho_hop_le(str((d or {}).get("kho") or "").strip()) or "80mm",
		"ghi_chu": str((d or {}).get("ghi_chu") or "").strip(),
		# Manh ten may in tren may tinh o quay. Doc phan "VI SAO LA MANH TEN"
		# trong tuyen_qz. Rong khi chua ai gan.
		"qz": str((d or {}).get("qz") or "").strip(),
		"bat": 1 if cint((d or {}).get("bat") if (d or {}).get("bat") is not None else 1) else 0,
	}


def ds(chi_bat=False, ghi_loi=True):
	"""Toan bo may in da khai."""
	try:
		tho = json.loads((cfg_o(TRUONG) or "").strip() or "[]")
	except Exception:
		if ghi_loi:
			frappe.log_error(frappe.get_traceback(), "may_in: cau hinh hong dinh dang")
		tho = []
	if not isinstance(tho, list) or not tho:
		tho = MAC_DINH
	ra = [_chuan(d, i) for i, d in enumerate(tho)]
	return [d for d in ra if d["bat"]] if chi_bat else ra


def can_tem():
	"""Thong so can tem dang dung. Hong dinh dang thi ve mac dinh."""
	try:
		tho = json.loads((cfg_o(TRUONG_CAN) or "").strip() or "{}")
	except Exception:
		tho = {}
	if not isinstance(tho, dict):
		tho = {}
	ra = dict(CAN_MAC_DINH)
	for k in ("ngang", "doc", "rong", "cao"):
		try:
			ra[k] = float(tho.get(k) or 0)
		except Exception:
			ra[k] = 0.0
	ra["xoay"] = 90 if int(tho.get("xoay") or 0) == 90 else 0
	return ra


@frappe.whitelist()
def luu_can_tem(ngang=0, doc=0, rong=0, cao=0, xoay=0):
	"""Luu thong so can tem tu man Cai dat."""
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	if not QUYEN_SUA & set(frappe.get_roles()):
		frappe.throw("Chỉ quản lý hoặc kế toán mới chỉnh được căn tem.")

	def _so(v, ten, nho_nhat, lon_nhat):
		try:
			x = float(v or 0)
		except Exception:
			frappe.throw("Ô %s phải là một con số, tính bằng mi li mét." % ten)
		if x < nho_nhat or x > lon_nhat:
			frappe.throw(
				"Ô %s đang là %g, ngoài khoảng cho phép %g đến %g mm. Lệch quá "
				"khoảng này thì không phải căn nữa mà là sai khổ giấy."
				% (ten, x, nho_nhat, lon_nhat)
			)
		return x

	moi = {
		"ngang": _so(ngang, "dịch ngang", -15, 15),
		"doc": _so(doc, "dịch dọc", -15, 15),
		"rong": _so(rong, "chiều rộng tem", 0, 120),
		"cao": _so(cao, "chiều cao tem", 0, 120),
		"xoay": 90 if int(xoay or 0) == 90 else 0,
	}
	frappe.db.set_single_value(
		"Vagabond Settings", TRUONG_CAN, json.dumps(moi, ensure_ascii=False)
	)
	frappe.db.commit()
	frappe.clear_document_cache("Vagabond Settings", "Vagabond Settings")
	_ghi_vet("Chỉnh căn tem: %s" % json.dumps(moi, ensure_ascii=False))
	return _doc_danh_sach()


def kho_theo_vai_tro(diem=""):
	"""Bang tra loai phieu -> kho giay, gui cho app cung cau hinh ban hang.

	May nao dang bat va nhan loai phieu do thi lay kho cua may do.

	LOC THEO DIEM BAN (them 24/08/2026). Truoc day ham nay khong nhan tham so
	nao ca: no lay may DAU TIEN trong ca danh sach, bat ke may do dung o
	diem nao. Chu thich cu bao chua sinh chuyen vi "hai chi nhanh moi noi mot
	may, kho giay giong nhau" - dung cho toi ngay hai diem dung hai kho tem
	khac nhau, luc do mot diem se in tem theo kho cua diem kia ma khong ai
	hieu vi sao.

	May chua gan diem van nhan moi diem, giong `tuyen_qz`: do la may cu chua
	kip khai, khong phai may cua diem khac.

	Trong mot diem ma van co nhieu may cung nhan mot loai thi lay may dau
	tien - do that su la hai may giong nhau dung canh nhau.
	"""
	diem = str(diem or "").strip().upper()
	bang = {}
	for m in ds(chi_bat=True):
		if diem and m.get("diem") and m["diem"] != diem:
			continue
		for v in m["vai_tro"]:
			if v not in bang:
				bang[v] = m["kho"]
	ra = {}
	for v in VAI_TRO:
		k = bang.get(v["k"]) or KHO_MAC_DINH.get(v["k"]) or "80mm"
		kho = [x for x in KHO_GIAY if x["k"] == k]
		ra[v["k"]] = dict(kho[0]) if kho else dict(KHO_GIAY[0])
	# Thong so can tem di kem luon kho tem, de ban in ben app chi phai doc
	# MOT cho. Kho tu dat khac 0 thi de len kho chon san.
	t = ra.get("tem") or {}
	c = dict(CAN_MAC_DINH) if t.get("can_rieng") else can_tem()
	if c["rong"] > 0:
		t["rong"] = c["rong"]
	if c["cao"] > 0:
		t["cao"] = c["cao"]
	t["css"] = "%gmm %gmm" % (t.get("rong") or 40, t.get("cao") or 30)
	t["ngang"], t["doc"], t["xoay"] = c["ngang"], c["doc"], c["xoay"]
	ra["tem"] = t
	return ra


def tuyen_qz(diem=""):
	"""Loai phieu -> danh sach manh ten may in tren may tinh, theo diem ban.

	VI SAO LA MANH TEN CHU KHONG PHAI TEN DAY DU
	--------------------------------------------
	Ten may in tren Windows doi theo cong USB va theo tung may: cung mot cai
	may tem, quay nay ghi "Xprinter XP-350B", quay kia ghi
	"XP-350B (Copy 1)". Luu ten day du thi doi cong USB mot cai la mat duong
	in. Manh "XP-350" thi nam nguyen trong ca hai.

	VI SAO TRA VE DANH SACH CHU KHONG PHAI MOT CHUOI
	-----------------------------------------------
	Mot loai phieu co the co nhieu may nhan, va hai diem ban co hai doi may
	khac hang nhau. Tra ve danh sach thi ben app do lan luot, thay cai nao
	truoc dung cai do; het danh sach ma khong thay thi roi ve hop thoai
	trinh duyet chu KHONG in bua vao may dau tien - in tem ra may hoa don la
	hong ca cuon giay.

	`diem` rong nghia la khong loc theo diem: dung cho may nao chua gan diem,
	va cho luc anh Viet ngoi nha xem cau hinh.
	"""
	diem = str(diem or "").strip().upper()
	ra = {v["k"]: [] for v in VAI_TRO}
	for m in ds(chi_bat=True):
		manh = (m.get("qz") or "").strip()
		if not manh:
			continue
		if diem and m.get("diem") and m["diem"] != diem:
			continue
		for v in m["vai_tro"]:
			if v in ra and manh not in ra[v]:
				ra[v].append(manh)
	return ra


def _tron(may):
	"""Tron danh sach vua gui len VOI ban dang co, khop theo ma may.

	Vi sao khong de nguyen ca mang gui len
	--------------------------------------
	Man hinh gui len TOAN BO danh sach, va truoc day may chu ghi de thang.
	Hai nguoi cung mo man Cai dat, moi nguoi sua mot may khac nhau roi bam
	Luu: nguoi bam sau xoa sach viec cua nguoi bam truoc, khong bao gi ca.
	Cung mot kieu hong da lam mat code giua cac phien lam viec.

	Nay khop theo `ma`: may nao co trong ban gui len thi lay ban moi, may nao
	KHONG co thi giu nguyen ban dang co. Xoa mot may that su thi phai bam nut
	Bo tren man sua, va nut do gui len danh sach co dat co `xoa`.

	Thu tu lay theo ban gui len, roi noi them nhung may cu con lai o cuoi.
	"""
	cu = {m["ma"]: m for m in ds()}
	ra, da = [], set()
	for i, d in enumerate(may or []):
		m = _chuan(d, i)
		if cint((d or {}).get("xoa")):
			da.add(m["ma"])
			continue
		ra.append(m)
		da.add(m["ma"])
	for ma, m in cu.items():
		if ma not in da:
			ra.append(m)
	return ra


def _kiem(ra):
	"""Chan cac cau hinh se in ra giay sai kho, TRUOC khi luu."""
	ma_da_co = {}
	for d in ra:
		if not MAU_MA.match(d["ma"]):
			frappe.throw(
				"Mã máy in %s không hợp lệ. Chỉ dùng chữ in hoa không dấu, số "
				"và gạch dưới, từ 2 đến 10 ký tự." % d["ma"]
			)
		if d["ma"] in ma_da_co:
			frappe.throw("Mã máy in %s bị trùng." % d["ma"])
		ma_da_co[d["ma"]] = 1
		if d["bat"] and not d["vai_tro"]:
			frappe.throw(
				"Máy in %s đang bật mà chưa chọn in loại phiếu nào. Chọn ít "
				"nhất một loại, hoặc tắt máy đó đi." % d["ten"]
			)
		# Tem in tren giay cuon 80mm thi ra mot to dai loong toong, con phieu
		# in tren tem 40x30 thi cut mat noi dung. Chan o day cho nguoi khai
		# thay ngay chu khong de den luc dung may in that moi biet.
		la_tem = "tem" in d["vai_tro"]
		kho = [x for x in KHO_GIAY if x["k"] == d["kho"]]
		cuon = cint(kho[0].get("cuon")) if kho else 1
		if la_tem and cuon:
			frappe.throw(
				"Máy in %s nhận in tem mà đang để khổ giấy cuộn. Chọn một khổ "
				"tem cho máy đó." % d["ten"]
			)
		if not la_tem and d["vai_tro"] and not cuon:
			frappe.throw(
				"Máy in %s in phiếu mà đang để khổ tem. Phiếu in trên tem sẽ "
				"cụt mất nội dung." % d["ten"]
			)
	# Moi loai phieu phai co it nhat mot may nhan in, khong thi den luc can
	# in khong ai biet phieu do di dau.
	nhan = set()
	for d in ra:
		if d["bat"]:
			nhan |= set(d["vai_tro"])
	thieu = [v["ten"] for v in VAI_TRO if v["k"] not in nhan]
	if thieu:
		frappe.msgprint(
			"Chưa có máy in nào nhận: %s. Các phiếu này vẫn in được ra khổ mặc "
			"định, nhưng nên khai cho đủ." % ", ".join(thieu),
			indicator="orange",
		)


# ------------------------------------------------------------------ man app


@frappe.whitelist()
def danh_sach():
	"""Cửa đọc CDMI; quyền thao tác và các lối dùng chung giữ vai cũ."""
	from vagabond.quyen_vao import kiem_doc_o, dang_ap
	from vagabond.ban_hang import _kiem_quyen
	ma_o = 'CDMI'
	kiem_doc_o(ma_o, lambda: _kiem_quyen())
	from vagabond.ban_hang import QUYEN_BAN_HANG
	if dang_ap(ma_o) and not bool(QUYEN_BAN_HANG & set(frappe.get_roles())):
		return {"chi_doc": 1, "dong": [{"ten": r["ten"], "phu": next((k["ten"] for k in KHO_GIAY if k["k"] == r["kho"]), "Chưa khai khổ giấy"),
		    "tt": "Đang bật" if r.get("bat") else "Đang tắt"} for r in ds(ghi_loi=False)],
		    "an": "địa chỉ máy, số sê-ri và cấu hình kết nối. Chỉ người có quyền bán hàng xem được."}
	return _doc_danh_sach()


def _doc_danh_sach():
	from vagabond import diem_ban
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	return {
		"may": ds(),
		"vai_tro": VAI_TRO,
		"kho_giay": KHO_GIAY,
		"can_tem": can_tem(),
		"diem": [{"ma": d["ma"], "ten": d["ten_ngan"] or d["ten"]} for d in diem_ban.ds()],
		"sua_duoc": 1 if QUYEN_SUA & set(frappe.get_roles()) else 0,
	}


@frappe.whitelist()
def luu(may=None):
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	if not QUYEN_SUA & set(frappe.get_roles()):
		frappe.throw("Chỉ quản lý hoặc kế toán mới sửa được danh sách máy in.")
	if isinstance(may, str):
		may = frappe.parse_json(may or "[]")
	ra = _tron(may)
	_kiem(ra)
	frappe.db.set_single_value(
		"Vagabond Settings", TRUONG, json.dumps(ra, ensure_ascii=False, indent=1)
	)
	frappe.db.commit()
	_ghi_vet(
		"Sửa danh sách máy in: %s"
		% ", ".join("%s %s%s" % (d["ma"], d["model"] or d["ten"], "" if d["bat"] else " (tắt)") for d in ra)
	)
	return _doc_danh_sach()


def _ghi_vet(viec):
	try:
		frappe.get_doc(
			{
				"doctype": "Comment",
				"comment_type": "Info",
				"reference_doctype": "Vagabond Settings",
				"reference_name": "Vagabond Settings",
				"content": "%s - %s" % (viec, frappe.session.user),
			}
		).insert(ignore_permissions=True)
	except Exception:
		pass
