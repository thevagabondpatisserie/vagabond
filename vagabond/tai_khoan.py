# -*- coding: utf-8 -*-
"""Tai khoan nhan chuyen khoan, khai theo NGUON DON (anh Viet 12/08/2026).

Truoc day so tai khoan nhan tien nam cung trong ma nguon (ban_hang.QR_QUAY):
mot tai khoan ao MBBank duy nhat cho ca ba diem ban va moi nguon don. Ke
toan nhin sao ke ngan hang thi moi giao dich deu do ve mot cho, muon biet
tien nay cua quay nao thi phai doc noi dung chuyen khoan.

Anh Viet dang xin MB Bank cap them nhieu tai khoan ao. Moi nguon don mot
tai khoan rieng thi sao ke tu no da tach san, khong con phu thuoc vao viec
thu ngan co go dung noi dung hay khong.

Hai lop cung chay:

  1. Noi dung chuyen khoan mang ma diem ban (posNoiDungCk ben app).
  2. Tai khoan ao rieng theo nguon - man nay.

Nguon nao chua khai tai khoan rieng thi roi ve TAI KHOAN MAC DINH, tuc
dung y nguyen cai dang chay. Deploy khong lam doi hanh vi cua he thong.
"""

import json

import frappe
from frappe.utils import cint

from vagabond import tk_rieng
from vagabond.lib import cfg_o

TRUONG = "vgb_tai_khoan_nhan"

# O CHUA CAU HINH NAY PHAI DUOC DUNG BANG MA NGUON.
#
# Anh Viet 03/09/2026, kem anh chuyen khoan thu cho Tran Cao Van van ra tai
# khoan chung: *"no van khong ra tai khoan cua chi nhanh nay"*.
#
# Nguyen nhan: tu 12/08/2026 toi nay ma nguon van ghi va doc o `vgb_tai_khoan_nhan`
# tren Vagabond Settings, ma o do CHUA BAO GIO TON TAI - khong co trong
# vagabond_settings.json, cung khong co ban ghi truong tu them nao tren site.
# Phep ghi van chay tron tru vi no ghi thang xuong bang Singles, khong soi
# danh sach truong; con phep doc thi di qua danh sach truong nen luon tra ve
# rong. Ket qua: khai xong bam luu thay bao thanh cong, quay lai thay trong,
# va moi diem ban roi ve tai khoan mac dinh trong im lang. Dung hai lan:
# 16/08 va 01/09.
#
# Tu nay o chua duoc khai o day, after_migrate dung lai sau moi lan deploy.
# Ca kiem `thu_o_cai_dat.py` chan moi o Cai dat moi ma quen dung.
TRUONG_MOI = {
	"Vagabond Settings": [
		{
			"fieldname": TRUONG,
			"label": "Tài khoản nhận chuyển khoản",
			# v568: nằm trong mục Xem dữ liệu gốc (thu gọn) ở tab Dữ liệu app tự ghi.
			"insert_after": "sec_du_lieu_goc",
			"fieldtype": "Long Text",
			"read_only": 1,
			"description": (
				"Máy tự ghi khi sửa ở màn Cài đặt của app. Đừng gõ tay vào đây: "
				"gõ sai một dấu là mọi màn tính tiền ngừng sinh được mã QR."
			),
		},
	],
}

# Muc dich dac biet, khong phai nguon don. Khai chung mot bang cho gon,
# nhung tach ra day de man Cai dat hien thanh mot khoi rieng va de cho
# nao goi cung biet ma ma tra.
#
# Phieu doi no la cho tien khach si THUC SU chay ve: don ghi Cong no thi
# luc ban khach chua tra dong nao nen khong co ma QR nao ca, tien chi ve
# khi minh gom hoa don thanh phieu de nghi thanh toan roi gui ho.
CN_PHIEU_NO = "@phieu_cong_no"

# Tien to khoa cho tai khoan khai theo DIEM BAN: "@diem:TCV".
#
# Tu 12/08/2026 hai quay dung chung nguon "Tại chỗ" va "Mang về" (anh Viet:
# ban chat la mot, da quan ly tu buoc diem ban roi), nen khoa theo ten nguon
# khong con tach duoc dong tien cua Tran Cao Van voi Nha Van Hoa Thanh Nien.
# Khoa theo diem ban thi tach duoc, va dung y anh Viet muon: moi diem mot
# tai khoan ao, sao ke tu no da chia san.
#
# Thu tu tra: tai khoan cua NGUON truoc (vi du "Khách sỉ" co tai khoan rieng
# du don do thuoc diem nao), roi den tai khoan cua DIEM, cuoi cung la mac
# dinh. Nguon cu the bao gio cung cu the hon diem.
CN_DIEM = "@diem:"
MUC_DICH = [
	{
		"k": CN_PHIEU_NO,
		"ten": "Phiếu đòi nợ khách sỉ",
		"mo": "Mã QR trên phiếu đề nghị thanh toán công nợ gửi cho khách sỉ.",
		"ic": "📒",
	},
]

QUYEN_SUA = {"System Manager", "Accounts Manager", "Sales Manager"}

# Tai khoan dang chay tu truoc: tai khoan ao MBBank ma Fabi dung (chup man
# hinh cau hinh Fabi 08/08). Vua la gia tri khoi tao, vua la luoi do khi
# cau hinh tren Settings trong hoac hong dinh dang.
MAC_DINH = {
	"bank": "MB",
	"stk": "VQRQ00033k5p6",
	"ten": "PATISSERIE VAGABOND COMPANY LIMITED",
}

# Ngan hang thanh vien Napas co the sinh VietQR. Ma "bank" gui cho
# img.vietqr.io la ma BIN 6 so - dung BIN chu khong dung ten viet tat, vi
# ten viet tat co ngan hang doi (VietinBank tung la ICB roi CTG), con BIN
# la so co quan quan ly cap, khong doi.
NGAN_HANG = [
	{"bin": "970422", "ten": "MB Bank", "ma": "MB"},
	{"bin": "970436", "ten": "Vietcombank", "ma": "VCB"},
	{"bin": "970415", "ten": "VietinBank", "ma": "ICB"},
	{"bin": "970418", "ten": "BIDV", "ma": "BIDV"},
	{"bin": "970405", "ten": "Agribank", "ma": "VBA"},
	{"bin": "970407", "ten": "Techcombank", "ma": "TCB"},
	{"bin": "970416", "ten": "ACB", "ma": "ACB"},
	{"bin": "970432", "ten": "VPBank", "ma": "VPB"},
	{"bin": "970423", "ten": "TPBank", "ma": "TPB"},
	{"bin": "970403", "ten": "Sacombank", "ma": "STB"},
	{"bin": "970437", "ten": "HDBank", "ma": "HDB"},
	{"bin": "970443", "ten": "SHB", "ma": "SHB"},
	{"bin": "970431", "ten": "Eximbank", "ma": "EIB"},
	{"bin": "970441", "ten": "VIB", "ma": "VIB"},
	{"bin": "970448", "ten": "OCB", "ma": "OCB"},
	{"bin": "970426", "ten": "MSB", "ma": "MSB"},
	{"bin": "970429", "ten": "SCB", "ma": "SCB"},
	{"bin": "970454", "ten": "VietCapital Bank", "ma": "VCCB"},
	{"bin": "970400", "ten": "SaigonBank", "ma": "SGICB"},
	{"bin": "970406", "ten": "DongA Bank", "ma": "DOB"},
	{"bin": "970409", "ten": "BacA Bank", "ma": "BAB"},
	{"bin": "970412", "ten": "PVcomBank", "ma": "PVCB"},
	{"bin": "970414", "ten": "Oceanbank", "ma": "OCEANBANK"},
	{"bin": "970419", "ten": "NCB", "ma": "NCB"},
	{"bin": "970424", "ten": "Shinhan Bank", "ma": "SHBVN"},
	{"bin": "970425", "ten": "ABBANK", "ma": "ABB"},
	{"bin": "970427", "ten": "VietABank", "ma": "VAB"},
	{"bin": "970428", "ten": "NamA Bank", "ma": "NAB"},
	{"bin": "970430", "ten": "PGBank", "ma": "PGB"},
	{"bin": "970433", "ten": "VietBank", "ma": "VIETBANK"},
	{"bin": "970438", "ten": "BaoViet Bank", "ma": "BVB"},
	{"bin": "970440", "ten": "SeABank", "ma": "SEAB"},
	{"bin": "970446", "ten": "Co-opBank", "ma": "COOPBANK"},
	{"bin": "970449", "ten": "LPBank", "ma": "LPB"},
	{"bin": "970452", "ten": "KienLongBank", "ma": "KLB"},
	{"bin": "970458", "ten": "United Overseas Bank", "ma": "UOB"},
	{"bin": "970442", "ten": "Hong Leong Bank", "ma": "HLBVN"},
	{"bin": "970457", "ten": "Woori Bank", "ma": "WVN"},
	{"bin": "546034", "ten": "CAKE by VPBank", "ma": "CAKE"},
	{"bin": "546035", "ten": "Ubank by VPBank", "ma": "UBANK"},
	{"bin": "963388", "ten": "Timo by BVBank", "ma": "TIMO"},
	{"bin": "971011", "ten": "Viettel Money", "ma": "VIETTELMONEY"},
	{"bin": "971005", "ten": "VNPT Money", "ma": "VNPTMONEY"},
]


# Codex #435 vòng 6: cặp "Mã BIN" và "Tên ngân hàng hiện cho khách" trên trang Cài
# đặt phải đi cùng nhau. Ngân hàng ngoài danh sách trên (danh mục Napas 581 dòng
# KHÔNG có BIN) vẫn khai được, nhưng phải đủ cả hai ô và BIN đúng 6 chữ số, để mã
# QR không lỗi và khách không thấy tên lệch với tài khoản thật. THUẦN.
def kiem_cap_ngan_hang(bin_, ten):
	"""Trả câu báo lỗi, hoặc None khi hợp lệ. BIN trống là dùng mặc định MB."""
	bin_ = str(bin_ or "").strip()
	ten = str(ten or "").strip()
	if not bin_:
		# Codex #435 vòng 7: chỉ có tên mà không BIN thì thanh_toan.py lấy BIN mặc
		# định MB nhưng hiện tên ngân hàng khác, khách thấy tên lệch với QR.
		return "Có Tên ngân hàng thì phải có Mã BIN (để trống cả hai là dùng MB mặc định)." if ten else None
	if not (len(bin_) == 6 and bin_.isdigit()):
		return "Mã BIN ngân hàng phải đúng 6 chữ số."
	if not ten:
		return "Có Mã BIN thì phải có Tên ngân hàng hiện cho khách."
	return None


# Mã đầu tên trong danh mục ngân hàng chung khác mã bảng NGAN_HANG ở trên.
# Đối chiếu từng dòng với du_lieu/napas.json (tên pháp lý) trước khi ghi vào.
MA_DANH_MUC = {
	"VIETINBANK": "ICB",
	"ABBANK": "ABB",
	"NAMABANK": "NAB",
	"CO-OPBANK": "COOPBANK",
	"WOORI": "WVN",
	"HLB": "HLBVN",
	"SGB": "SGICB",
	"NASB": "BAB",
	"CAKEVPB": "CAKE",
	"UBANKVPB": "UBANK",
	"VIETTELM": "VIETTELMONEY",
	"VNPTM": "VNPTMONEY",
}


def bin_cho(ma):
	"""Một bảng ngân hàng duy nhất; mã lạ không mặc định sang MB."""
	ma = str(ma or "").strip()
	if len(ma) == 6 and ma.isascii() and ma.isdigit():
		return ma
	for nh in NGAN_HANG:
		if ma.upper() == nh["ma"].upper():
			return nh["bin"]
	return ""


def ma_theo_ten_ngan_hang(ten):
	"""Mã viết tắt (SHBVN, MB...) từ tên ngân hàng trên Bank Account ("Shinhan
	Bank", "MB Bank"). Nhận cả khi người khai gõ đúng mã. Rỗng khi không có
	trong bảng: không đoán ngân hàng cho mã QR. THUẦN."""
	t = str(ten or "").strip().lower()
	if not t:
		return ""
	for nh in NGAN_HANG:
		if t in (nh["ten"].lower(), nh["ma"].lower(), nh["bin"]):
			return nh["ma"]
	# Codex PR #597 vòng 3: Bank Account trỏ tới tên trong danh mục ngân hàng
	# chung (du_lieu/napas.json), dạng "<MÃ> - <tên pháp lý>", ví dụ "SHBVN -
	# Ngân hàng TNHH MTV Shinhan Việt Nam". Lấy mã đầu tên, đổi qua bí danh khi
	# danh mục dùng mã khác bảng QR. Mã lạ thì rỗng, không đoán.
	if " - " in t:
		dau = t.split(" - ", 1)[0].strip().upper()
		dau = MA_DANH_MUC.get(dau, dau)
		for nh in NGAN_HANG:
			if dau == nh["ma"].upper():
				return nh["ma"]
	return ""


def _ten_ngan_hang(ma):
	m = str(ma or "").strip()
	for nh in NGAN_HANG:
		if m in (nh["bin"], nh["ma"]):
			return nh["ten"]
	return m


def _chuan_tk(d):
	"""Mot tai khoan bat ky ve dung khuon."""
	return {
		"bank": str((d or {}).get("bank") or "").strip(),
		"stk": str((d or {}).get("stk") or "").strip(),
		"ten": str((d or {}).get("ten") or "").strip(),
	}


def _du(tk):
	"""Tai khoan co du de sinh QR khong."""
	return bool(tk.get("bank") and tk.get("stk"))


def _doc_o():
	"""Chuoi cau hinh tho, doc THANG tu bang Singles.

	Khong doc qua `cfg()`: duong do di qua danh sach truong cua doctype, nen
	o nao chua kip dung lai sau mot lan deploy la doc ra rong ma khong ai
	hay - dung cai da lam mat cau hinh tai khoan hai lan. Doc thang thi cau
	hinh cu con nam duoi bang Singles van tro lai duoc.
	"""
	return cfg_o(TRUONG)


def cai(ghi_loi=True):
	"""Toan bo cau hinh: tai khoan mac dinh va cac tai khoan theo nguon."""
	try:
		tho = json.loads((_doc_o() or "").strip() or "{}")
	except Exception:
		if ghi_loi:
			frappe.log_error(frappe.get_traceback(), "tai_khoan: cau hinh hong dinh dang")
		tho = {}
	if not isinstance(tho, dict):
		tho = {}
	md = _chuan_tk(tho.get("mac_dinh") or {})
	if not _du(md):
		md = dict(MAC_DINH)
	ra = []
	da_co = {}
	for d in tho.get("theo_nguon") or []:
		n = str((d or {}).get("nguon") or "").strip()
		if not n or n in da_co:
			continue
		tk = _chuan_tk(d)
		tk["nguon"] = n
		tk["dung"] = 1 if cint(d.get("dung") if d.get("dung") is not None else 1) else 0
		da_co[n] = 1
		ra.append(tk)
	return {"mac_dinh": md, "theo_nguon": ra, "rieng_don": tk_rieng.tach(tho.get("rieng_don"))[0]}


def tk_cho(nguon=None, diem=None):
	"""Tai khoan nhan tien cua mot nguon don tai mot diem ban.

	Nguon chua khai rieng, khai thieu so tai khoan, hoac dang tat thi thu
	tiep tai khoan cua diem ban, roi moi roi ve tai khoan mac dinh - khong
	bao gio tra ve tai khoan rong, vi tra rong la man tinh tien khong sinh
	duoc QR ma thu ngan khong hieu vi sao.
	"""
	c = cai()
	n = str(nguon or "").strip()
	d = str(diem or "").strip().upper()
	rieng = {t["nguon"]: t for t in c["theo_nguon"] if t["dung"] and _du(t)}
	for khoa in ([n] if n else []) + ([CN_DIEM + d] if d else []):
		tk = rieng.get(khoa)
		if tk:
			return {
				"bank": tk["bank"],
				"bin": bin_cho(tk["bank"]),
				"stk": tk["stk"],
				"ten": tk["ten"] or c["mac_dinh"]["ten"],
				"nguon": n or khoa,
				"diem": d,
				"rieng": 1,
			}
	md = dict(c["mac_dinh"])
	md["bin"] = bin_cho(md.get("bank"))
	md["nguon"] = n
	md["diem"] = d
	md["rieng"] = 0
	return md


def tk_phieu_no():
	"""Tai khoan nhan tien cua phieu de nghi thanh toan cong no."""
	return tk_cho(CN_PHIEU_NO)


def bang_theo_nguon(nguon=None):
	"""Bang tra tai khoan, gui cho app mot lan cung cau hinh.

	Hai kieu khoa nam chung mot bang:
	  "<nguồn>"             - tra khi app khong biet minh dang o diem nao
	  "<MÃ ĐIỂM>|<nguồn>"   - tra khi app biet, vi du man tinh tien quay
	App tra khoa co diem truoc. Co hai khoa la vi mot nguon dung chung cho
	nhieu diem thi cung mot ten nguon lai ra hai tai khoan khac nhau.
	"""
	from vagabond import diem_ban

	if nguon is None:
		from vagabond.ban_hang import _nguon_don

		nguon = _nguon_don()
	ra = {}
	for n in nguon:
		ten = n["v"]
		ra[ten] = tk_cho(ten)
		for ma in (n.get("diem_ds") or ([n["diem"]] if n.get("diem") else [])):
			ra["%s|%s" % (ma, ten)] = tk_cho(ten, ma)
	# Diem chua co nguon nao khai o day van phai tra duoc tai khoan, de man
	# nao chi biet minh o quay nao (chua chon nguon) van sinh duoc QR.
	for d in diem_ban.ds():
		ra["%s|" % d["ma"]] = tk_cho("", d["ma"])
	return ra


# ------------------------------------------------------------------ man app


@frappe.whitelist()
def danh_sach():
	from vagabond.ban_hang import _kiem_quyen, _nguon_don

	from vagabond import diem_ban

	_kiem_quyen()
	c = cai()
	da_co = {t["nguon"]: 1 for t in c["theo_nguon"]}
	nguon = []
	for m in MUC_DICH:
		nguon.append({
			"v": m["k"], "lg": "", "ic": m.get("ic") or "🏦",
			"nhan": m["ten"], "mo": m.get("mo") or "",
			"da_khai": da_co.get(m["k"], 0),
		})
	# Diem ban len truoc nguon don: day moi la cach anh Viet chia dong tien
	# (moi diem mot tai khoan ao MB), con tai khoan theo nguon chi de xu ly
	# vai truong hop le nhu khach si.
	# v689: khai được tài khoản cho cả điểm đang tắt, trước khi mở bán lại.
	for d in diem_ban.ds():
		k = CN_DIEM + d["ma"]
		nguon.append({
			"v": k, "lg": "", "ic": "🏪",
			"nhan": "Điểm bán: " + d["ten"],
			"mo": "Áp cho mọi nguồn đơn của điểm này, trừ nguồn đã khai riêng.",
			"da_khai": da_co.get(k, 0),
		})
	for n in _nguon_don():
		ds_diem = n.get("diem_ds") or []
		nguon.append({
			"v": n["v"], "lg": n.get("lg") or "", "ic": n.get("ic") or "",
			"nhan": n["v"],
			"mo": (
				"Dùng chung cho %s - khai ở đây là cả hai điểm về một tài khoản."
				% ", ".join(ds_diem)
			) if len(ds_diem) > 1 else "",
			"da_khai": da_co.get(n["v"], 0),
		})
	# CANH BAO DIEM CHUA KHAI TAI KHOAN RIENG.
	#
	# Anh Viet 01/09/2026: *"truoc do anh da cai roi nhung sao gio vao phan
	# cai dat thay bien mat"*. Dung vay: `theo_nguon` rong tron, ca ba diem
	# ban do chung vao mot tai khoan ao, nen sao ke ngan hang khong con tach
	# duoc tien cua Tran Cao Van voi tien cua Nha Van Hoa Thanh Nien.
	#
	# Cai hong that su la no bien mat MA KHONG AI HAY. Nen tu nay man Cai dat
	# noi thang ra diem nao dang thieu, ngay tren dau man.
	thieu_diem = [
		{"ma": d["ma"], "ten": d["ten"]}
		for d in diem_ban.ds(chi_bat=True)
		if not da_co.get(CN_DIEM + d["ma"])
	]
	return {
		"mac_dinh": c["mac_dinh"],
		"theo_nguon": c["theo_nguon"],
		"rieng_don": c["rieng_don"],
		"thieu_diem": thieu_diem,
		"nguon": nguon,
		"muc_dich": MUC_DICH,
		"ngan_hang": NGAN_HANG,
		"sua_duoc": 1 if QUYEN_SUA & set(frappe.get_roles()) else 0,
	}


def _kiem(md, ds):
	if not _du(md):
		frappe.throw(
			"Tài khoản mặc định phải có cả ngân hàng và số tài khoản. Bỏ trống "
			"là mọi màn tính tiền ngừng sinh mã QR chuyển khoản."
		)
	if not md["ten"]:
		frappe.throw(
			"Tài khoản mặc định phải ghi tên chủ tài khoản. Khách quét mã mà "
			"không thấy tên người nhận thì không ai dám chuyển."
		)
	hop_le = {nh["bin"] for nh in NGAN_HANG} | {nh["ma"] for nh in NGAN_HANG}
	da_co = {}
	for tk in ds:
		n = tk["nguon"]
		if n in da_co:
			frappe.throw("Nguồn \"%s\" bị khai hai lần." % n)
		da_co[n] = 1
		if tk["bank"] and tk["bank"] not in hop_le:
			frappe.throw(
				"Ngân hàng của nguồn \"%s\" không nằm trong danh sách Napas. "
				"Chọn lại trong danh sách thay vì gõ tay." % n
			)
		# Khai nua voi con te hon khong khai: man Cai dat nhin nhu da tach
		# tai khoan cho nguon do, ma tien thuc te van do ve tai khoan chung.
		if tk["dung"] and not _du(tk):
			frappe.throw(
				"Nguồn \"%s\" đang bật mà chưa điền đủ ngân hàng và số tài "
				"khoản. Điền nốt, hoặc tắt dòng đó đi để nguồn này dùng tài "
				"khoản mặc định." % n
			)
	if md["bank"] and md["bank"] not in hop_le:
		frappe.throw("Ngân hàng của tài khoản mặc định không nằm trong danh sách Napas.")


def _kiem_rieng(chu, md, ds):
	"""Dãy số riêng cho từng đơn: đúng dạng số tài khoản ảo MB, không trùng số đang dùng cho điểm bán hay mặc định."""
	dung_dang, sai = tk_rieng.tach(chu)
	if sai:
		frappe.throw("Số tài khoản riêng cho từng đơn chưa đúng: %s. Chép nguyên cột Số VA bên SePay, số nào cũng bắt đầu bằng VQR." % ", ".join(sai[:5]))
	trung = sorted({md["stk"].upper()} & set(dung_dang) | {t["stk"].upper() for t in ds} & set(dung_dang))
	if trung:
		frappe.throw("Số %s đang dùng cho điểm bán hoặc tài khoản mặc định, không cấp riêng cho đơn được." % ", ".join(trung))
	return dung_dang


def _kiem_da_cap(md, ds, cu):
	"""Số từng cấp riêng thì không làm tài khoản chung hay điểm bán, kể cả khi vừa bỏ khỏi dãy: tiền vào số đó luôn được
	dò cho đơn cũ trước. cu: dãy đang khai trước lần lưu này, tính luôn vì đơn có thể vừa được cấp số trong lúc lưu."""
	tung = set(cu) | set(tk_rieng.so_da_cap())
	trung = sorted({t["stk"].upper() for t in [md, *ds] if t["stk"]} & tung)
	if trung:
		frappe.throw("Số %s thuộc dãy số riêng của từng đơn, không dùng làm tài khoản mặc định hoặc tài khoản điểm bán được. "
			"Chọn số khác. Số chưa cấp cho đơn nào thì bỏ khỏi dãy, bấm lưu, rồi mới chọn." % ", ".join(trung))


@frappe.whitelist()
def luu(mac_dinh=None, theo_nguon=None, rieng_don=None):
	"""rieng_don: dãy số tài khoản ảo cấp riêng cho từng đơn (v1145). Không gửi thì giữ dãy đang có."""
	from vagabond.ban_hang import _kiem_quyen

	_kiem_quyen()
	if not QUYEN_SUA & set(frappe.get_roles()):
		frappe.throw("Chỉ quản lý hoặc kế toán mới sửa được tài khoản nhận tiền.")
	if isinstance(mac_dinh, str):
		mac_dinh = frappe.parse_json(mac_dinh or "{}")
	if isinstance(theo_nguon, str):
		theo_nguon = frappe.parse_json(theo_nguon or "[]")
	md = _chuan_tk(mac_dinh or {})
	ds = []
	for d in theo_nguon or []:
		n = str((d or {}).get("nguon") or "").strip()
		if not n:
			continue
		tk = _chuan_tk(d)
		tk["nguon"] = n
		tk["dung"] = 1 if cint(d.get("dung") if d.get("dung") is not None else 1) else 0
		ds.append(tk)
	_kiem(md, ds)
	# Dãy được giữ lại cũng phải kiểm: màn cũ không gửi dãy nhưng vẫn đổi được tài khoản chung hay tài khoản điểm bán.
	cu = cai()["rieng_don"]
	rieng = _kiem_rieng(cu if rieng_don is None else rieng_don, md, ds)
	_kiem_da_cap(md, ds, cu)
	chuoi = json.dumps({"mac_dinh": md, "theo_nguon": ds, "rieng_don": rieng}, ensure_ascii=False, indent=1)
	frappe.db.set_single_value("Vagabond Settings", TRUONG, chuoi)
	frappe.db.commit()
	# GHI XONG PHAI DOC LAI.
	#
	# Cai da lam mat cau hinh hai lan khong phai la phep ghi hong, ma la phep
	# ghi thanh cong vao mot o khong ai doc duoc. Man Cai dat bao "da luu",
	# nguoi dung yen tam di ve, va tien van chay ve tai khoan chung. Nen tu
	# nay luu xong doc lai ngay: khong khop thi keu len tai cho.
	if (_doc_o() or "").strip() != chuoi.strip():
		frappe.throw(
			"Máy ghi xong nhưng đọc lại không thấy, nghĩa là ô chứa cấu hình "
			"tài khoản chưa được dựng trên hệ thống này. Đừng dùng tiếp màn "
			"này cho tới khi báo kỹ thuật, vì mọi điểm bán vẫn đang nhận tiền "
			"về tài khoản mặc định."
		)
	_ghi_vet(
		"Sửa tài khoản nhận chuyển khoản: mặc định %s %s%s"
		% (
			_ten_ngan_hang(md["bank"]),
			md["stk"],
			"".join(
				"; %s %s %s%s" % (t["nguon"], _ten_ngan_hang(t["bank"]), t["stk"], "" if t["dung"] else " (tắt)")
				for t in ds
			),
		)
		+ "; %d số riêng cho từng đơn" % len(rieng)
	)
	return danh_sach()


def _ghi_vet(viec):
	"""Doi tai khoan nhan tien la doi noi tien chay vao. Phai co dau vet."""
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


@frappe.whitelist()
def danh_sach_cdtk():
	"""Cửa đọc CDTK; quyền thao tác và các lối dùng chung giữ vai cũ."""
	from vagabond.quyen_vao import kiem_doc_o, dang_ap
	from vagabond.ban_hang import _kiem_quyen
	ma_o = 'CDTK'
	kiem_doc_o(ma_o, lambda: _kiem_quyen())
	from vagabond.ban_hang import QUYEN_BAN_HANG
	if dang_ap(ma_o) and not bool(QUYEN_BAN_HANG & set(frappe.get_roles())):
		c = cai(ghi_loi=False)
		return {"chi_doc": 1, "dong": [{"ten": "Tài khoản mặc định", "phu": "Số tài khoản: đang ẩn", "tt": "Đã khai"}]
		    + [{"ten": "Tài khoản theo nguồn", "phu": "Số tài khoản: đang ẩn", "tt": "Đang dùng" if r.get("dung") else "Ngừng dùng"}
		       for r in c["theo_nguon"]],
		    "an": "số tài khoản, chủ tài khoản và cấu hình nhận tiền. Chỉ người có quyền bán hàng xem được."}
	return danh_sach()
