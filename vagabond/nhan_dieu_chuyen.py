"""Xac nhan nhan hang dieu chuyen - anh Viet chot phuong an A ngay 02/09/2026.

Bai toan
--------
Phieu dieu chuyen noi bo ghi so MOT BUOC ben kho xuat: Kien bam chuyen la
hang vao kho bep ngay lap tuc trong so. Bep khong co cho nao de noi "em chi
nhan duoc 8 tren 10". Khi kiem ke ra thieu thi Kho va Bep cai nhau, va
khong ben nao co bang chung.

Ba phuong an da trinh anh Viet ngay 18/08, anh chon A:

  A  Xac nhan CO GHI VET, chua dung but toan. Bep bam Da nhan du hoac Nhan
     thieu kem so thuc nhan va ly do. So kho khong doi. Phan thieu treo
     thanh viec can lam cho thu kho doi chieu.
  B  Hai buoc qua kho Hang dang di duong. Dung chuan ke toan kho nhat,
     nhung bep phai cho co nguoi xac nhan moi co nguyen lieu de dung.
  C  Giu mot buoc, nhan thieu thi lap phieu xuat huy cho phan thieu. Don
     gian nhung do oan cho bep: phan hao hut van dung ten bep chu khong
     phai ten khau van chuyen.

VI SAO A KHONG DUNG TOI SO KHO
------------------------------
Day la cho de hieu nham nhat cua man nay, nen viet ro mot lan.

Bam "Nhan thieu 8 tren 10" KHONG lam ton kho bep giam di 2. So kho van ghi
day du 10 nhu phieu dieu chuyen da ghi. Cai man nay ghi lai la MOT LOI KHAI:
nguoi nhan noi rang ho chi thay 8.

Co y nhu vay. Lech giua so giao va so nhan co the do ba nguyen nhan hoan
toan khac nhau: kho xuat soan thieu, mat tren duong di, hoac nguoi nhan dem
sot. Ba nguyen nhan do ghi vao ba cho khac nhau trong so ke toan. May khong
biet la cai nao, va doan bua thi ghi sai so. Nen may chi ghi lai loi khai
roi treo thanh viec cho thu kho doi chieu; nguoi doi chieu xong moi biet
phai lap phieu gi.

Chay mot thang la co so that de biet chuyen nhan thieu co that khong va
thuong xuyen toi dau, roi moi quyet co len phuong an B hay khong.

v639 (anh Viet chon 05/11/2026): TU TRA PHAN THIEU
---------------------------------------------------
Chay A mot thang thay dung loi: CH khai thieu 1 Shiopan roi tuong xong,
nhung so kho CH van du 10, chi sinh mot viec treo cho thu kho ma khong ai
di doi chieu. Anh Viet chon cach 1 trong hai cach de xuat (phien
cse_01PKkwNnN8CmWPvQw5Y3yCRa): CH van bam nhu cu; khai THIEU thi may tu lap
mot phieu dieu chuyen TRA phan thieu tu kho CH ve lai kho bep (phieu moi,
ghi so ngay, khong sua phieu goc), ghi lien ket hai chieu va bao nhom Zalo
bep. Bep kiem lai: con banh thi so da dung, hong hay mat thi bep lap phieu
huy nhu cach van lam. Nhan THUA van chi ghi loi khai nhu A. Lap phieu tra
hong (vi du CH da ban mat phan do) thi giu nguyen cach A: ghi loi khai, treo
viec cho thu kho, va noi ro trong ket qua.
"""

import json

import frappe
from frappe.utils import cint, flt, now_datetime

from vagabond import xuat_kho

# Sai so cho phep khi so sanh so luong. Gram va ml deu co phan le nen so
# sanh bang dau bang tran la sai.
EPS = 0.0001

# Anh Việt chốt 27/12/2026 (v1102): chỉ hai cửa hàng này phải bấm Đã nhận và được nhắc. Kho khác
# hàng vào sổ là xong, muốn khai lệch vẫn khai được. Tên kho đã bỏ đuôi công ty.
KHO_PHAI_NHAN = ("Kho D1", "Kho NVHTN")

DU = "Đã nhận đủ"
THIEU = "Nhận thiếu"
# v1385 (anh Việt chọn 02/01/2027): quá 48 giờ không ai báo thiếu thì máy đóng việc. KHÔNG phải lời khai đã nhận đủ:
# không ghi số thực nhận, không đụng sổ kho, và kho nhận vẫn khai lệch được sau đó.
TU_DONG = "Máy tự đóng"
GIO_TU_DONG = 48
NGAY_TU_DONG = 60

TRUONG_MOI = {
	"Stock Entry": [
		{
			"fieldname": "vgb_nhan_tt",
			"label": "Người nhận xác nhận",
			"fieldtype": "Select",
			"options": "\n%s\n%s\n%s" % (DU, THIEU, TU_DONG),
			"read_only": 1,
			"insert_after": "to_warehouse",
			"description": (
				"Kho nhận đã bấm xác nhận chưa. Ô này KHÔNG đụng tới sổ kho, "
				"nó chỉ ghi lại lời khai của người nhận."
			),
		},
		{
			"fieldname": "vgb_nhan_boi",
			"label": "Người xác nhận",
			"fieldtype": "Data",
			"read_only": 1,
			"insert_after": "vgb_nhan_tt",
		},
		{
			"fieldname": "vgb_nhan_luc",
			"label": "Xác nhận lúc",
			"fieldtype": "Datetime",
			"read_only": 1,
			"insert_after": "vgb_nhan_boi",
		},
		{
			"fieldname": "vgb_nhan_ghi_chu",
			"label": "Ghi chú của người nhận",
			"fieldtype": "Small Text",
			"insert_after": "vgb_nhan_luc",
		},
		{
			"fieldname": "vgb_nhan_da_xu_ly",
			"label": "Thủ kho đã đối chiếu phần thiếu",
			"fieldtype": "Check",
			"default": "0",
			"insert_after": "vgb_nhan_ghi_chu",
			"description": (
				"Bật lên khi thủ kho đã tìm ra phần thiếu đi đâu. Phiếu nào "
				"chưa bật thì còn treo trong màn Việc cần làm."
			),
		},
		# v639: phần thiếu tự trả về kho đi bằng một phiếu mới, nối hai chiều.
		{
			"fieldname": "vgb_phieu_tra_thieu",
			"label": "Phiếu trả phần nhận thiếu",
			"fieldtype": "Link",
			"options": "Stock Entry",
			"read_only": 1,
			"insert_after": "vgb_nhan_da_xu_ly",
			"description": "Máy tự lập khi kho nhận khai thiếu: chuyển phần thiếu từ kho nhận về lại kho đi.",
		},
		{
			"fieldname": "vgb_tra_thieu_cua",
			"label": "Trả phần thiếu của phiếu",
			"fieldtype": "Link",
			"options": "Stock Entry",
			"read_only": 1,
			"insert_after": "vgb_phieu_tra_thieu",
			"description": "Phiếu này do máy lập để trả phần kho nhận khai thiếu của phiếu điều chuyển ghi ở đây.",
		},
	],
	"Stock Entry Detail": [
		{
			"fieldname": "vgb_sl_nhan",
			"label": "SL người nhận đếm được",
			"fieldtype": "Float",
			"read_only": 1,
			"insert_after": "qty",
			"precision": "3",
			"description": (
				"Số người nhận đếm được thật. Để trống là chưa xác nhận. Ô này "
				"KHÔNG thay số lượng đã ghi sổ."
			),
		}
	],
}


# ------------------------------------------------------------- phần thuần


def lech_mot_dong(sl_giao, sl_nhan):
	"""Lech cua mot dong: giao tru nhan. Ham THUAN.

	So DUONG la nhan thieu, so AM la nhan thua. Nhan thua nghe la doi nhung
	co that: kho xuat soan du mot goi ma khong sua phieu.
	"""
	return flt(sl_giao) - flt(sl_nhan)


def co_lech(sl_giao, sl_nhan):
	"""Hai so nay co khac nhau khong. Ham THUAN.

	So bang EPS chu khong bang dau bang tran: 1.9999999 va 2.0 la cung mot
	so trong doi that, nhung dau bang noi la khac.
	"""
	return abs(lech_mot_dong(sl_giao, sl_nhan)) > EPS


def phai_bam_nhan(kho):
	"""THUẦN: kho nhận này có phải bấm Đã nhận không (KHO_PHAI_NHAN)."""
	from vagabond.tin_kho import ten_kho

	return ten_kho(kho) in KHO_PHAI_NHAN


def trang_thai_tu_cac_dong(cac_dong):
	"""Xac nhan nay la Da nhan du hay Nhan thieu. Ham THUAN.

	Vao: danh sach {"giao": ..., "nhan": ...}. Chi can MOT dong lech la ca
	phieu mang nhan Nhan thieu - phieu dung mot phan van la phieu phai doi
	chieu.
	"""
	for d in cac_dong or []:
		if co_lech(d.get("giao"), d.get("nhan")):
			return THIEU
	return DU


def gom_theo_ma(cac_dong):
	"""Gộp các dòng phiếu thành MỖI MÓN MỘT DÒNG để đếm. Hàm THUẦN (v1171).

	Kho giao dư số xin thì xuat_kho.chia_theo_yeu_cau tách một món thành hai dòng
	(phần nối phiếu xin và phần dư). Người nhận đếm theo món, nên màn, số khai và
	phiếu trả đều phải tính trên tổng của món, không trên từng dòng.

	Vào: [{dong, ma, ten, qty, uom, sl_kho, dvt_kho, noi, nhan}], sl_kho là số theo
	đơn vị kho. Ra: [{ma, ten, dvt, he_so, dvt_kho, giao, giao_kho, dong}]; giao theo
	đơn vị hiện trên màn: đơn vị của phiếu khi mọi dòng cùng đơn vị, không thì đơn vị kho."""
	nhom = {}
	for d in cac_dong or []:
		nhom.setdefault(d.get("ma"), []).append(dict(d, he_so=(flt(d.get("sl_kho")) / flt(d.get("qty"))) if flt(d.get("qty")) else 1.0))
	ra = []
	for ma, ds in nhom.items():
		kho = sum(flt(d.get("sl_kho")) for d in ds)
		dvt_kho = ds[0].get("dvt_kho") or ds[0].get("uom") or ""
		mot = all(d.get("uom") == ds[0].get("uom") and abs(d["he_so"] - ds[0]["he_so"]) <= EPS for d in ds)
		ra.append({
			"ma": ma, "ten": ds[0].get("ten") or "", "dvt_kho": dvt_kho, "giao_kho": kho,
			"dvt": (ds[0].get("uom") or "") if mot else dvt_kho, "he_so": ds[0]["he_so"] if mot else 1.0,
			"giao": sum(flt(d.get("qty")) for d in ds) if mot else kho, "dong": ds,
		})
	return ra


def quy_ve_kho(dong, nhom):
	"""Số người nhận gõ, đổi về đơn vị kho. Hàm THUẦN (v1171).

	Màn mới gửi mỗi món một số theo đơn vị của món. Tab mở từ trước bản này gửi mỗi
	DÒNG phiếu một số theo đơn vị của dòng: món có bao nhiêu dòng thì đủ bấy nhiêu số,
	theo đúng thứ tự dòng. Trả danh sách cùng dạng, doc_so_nhan cộng lại theo mã."""
	if isinstance(dong, str):
		dong = json.loads(dong or "[]")
	theo = {n["ma"]: n for n in nhom or []}
	dem = {}
	for d in dong or []:
		ma = (d.get("ma") or d.get("item_code") or "").strip()
		dem[ma] = dem.get(ma, 0) + 1
	thu_tu, ra = {}, []
	for d in dong or []:
		ma = (d.get("ma") or d.get("item_code") or "").strip()
		n = theo.get(ma)
		if not n:
			continue
		i = thu_tu.get(ma, 0)
		thu_tu[ma] = i + 1
		he_so = n["dong"][i]["he_so"] if dem[ma] > 1 and dem[ma] == len(n["dong"]) else n["he_so"]
		ra.append({"ma": ma, "nhan": flt(d.get("nhan") if d.get("nhan") is not None else d.get("sl")) * he_so})
	return ra


def phan_vao_dong(nhom, nhan_kho):
	"""Rải số nhận của một món vào các dòng phiếu: {dòng: số theo đơn vị của dòng}. Hàm THUẦN (v1171).

	Dòng nối phiếu xin được lấp trước, phần giao dư chịu thiếu trước. Nhận thừa thì phần
	thừa nằm ở dòng cuối, để tổng các dòng luôn bằng số người nhận khai."""
	ds = sorted(nhom["dong"], key=lambda d: 0 if d.get("noi") else 1)
	con, ra = flt(nhan_kho), {}
	for i, d in enumerate(ds):
		lay = con if i == len(ds) - 1 else min(con, flt(d.get("sl_kho")))
		con -= lay
		ra[d.get("dong")] = lay / (d["he_so"] or 1.0)
	return ra


def _them_dvt(ra, d):
	"""Chỉ mang đơn vị khi số đang nói KHÁC đơn vị ghi trên phiếu, để câu báo không mập mờ."""
	if d.get("dvt"):
		ra["dvt"] = d["dvt"]
	return ra


def _so_dvt(v, d):
	return _so(v) + ((" " + d["dvt"]) if d.get("dvt") else "")


def cac_dong_lech(cac_dong):
	"""Chi nhung dong co lech, kem so lech. Ham THUAN.

	Dung de viet cau bao cho thu kho: "thieu 2 NVLT00231, thua 1 BPKG00007"
	doc nhanh hon la ca bang.
	"""
	ra = []
	for d in cac_dong or []:
		l = lech_mot_dong(d.get("giao"), d.get("nhan"))
		if abs(l) > EPS:
			ra.append(_them_dvt(
				{
					"ma": d.get("ma") or "",
					"ten": d.get("ten") or "",
					"giao": flt(d.get("giao")),
					"nhan": flt(d.get("nhan")),
					"lech": l,
				}, d)
			)
	return ra


def doc_so_nhan(dong, giao_theo_ma):
	"""Doc va kiem so nguoi nhan go. Ham THUAN.

	Tra ve (dict {ma: so nhan}, danh sach cau loi).

	Hai luat:
	- So nhan khong duoc AM. Go so am la go nham dau, khong phai y dinh.
	- Ma khong co trong phieu thi BO QUA, khong nem loi: may khach cu cach
	  mot ban co the gui len ma da bi go khoi phieu.

	Nhan NHIEU hon so giao thi cho qua, co y. Nhan thua la chuyen co that
	khi kho xuat soan du ma khong sua phieu, va chan lai chi khien nguoi ta
	go bua mot con so cho qua man.
	"""
	if isinstance(dong, str):
		dong = json.loads(dong or "[]")
	ra = {}
	loi = []
	for d in dong or []:
		ma = (d.get("ma") or d.get("item_code") or "").strip()
		if not ma or ma not in giao_theo_ma:
			continue
		sl = flt(d.get("nhan") if d.get("nhan") is not None else d.get("sl"))
		if sl < -EPS:
			loi.append("%s nhận %s, số nhận không được âm" % (ma, sl))
			continue
		# Cộng, không ghi đè: một món có thể nằm trên hai dòng phiếu (v1171).
		ra[ma] = ra.get(ma, 0.0) + sl
	return ra, loi


def cau_bao_lech(cac_lech):
	"""Cau mot dong mo ta phan lech, de treo len viec can lam. Ham THUAN."""
	if not cac_lech:
		return ""
	phan = []
	for d in cac_lech[:4]:
		l = flt(d.get("lech"))
		phan.append(
			"%s %s %s"
			% ("thiếu" if l > 0 else "thừa", _so_dvt(abs(l), d), d.get("ma") or "")
		)
	cau = ", ".join(phan)
	if len(cac_lech) > 4:
		cau += " và %d dòng nữa" % (len(cac_lech) - 4)
	return cau


def dong_tra_thieu(cac_lech):
	"""Cac dong THIEU (lech duong) de lap phieu tra ve kho di: [{ma, ten, sl}].
	Nhan thua khong tra gi. Ham THUAN (v639)."""
	ra = []
	for d in cac_lech or []:
		l = flt(d.get("lech"))
		if l > EPS:
			ra.append(_them_dvt({"ma": d.get("ma") or "", "ten": d.get("ten") or "", "sl": l}, d))
	return ra


def dong_con_thua(cac_lech):
	"""Cac dong THUA (lech am) - phan ma phieu tra khong giai quyet duoc, thu kho
	van phai doi chieu. Ham THUAN (Codex PR #542 vong 2)."""
	return [d for d in cac_lech or [] if flt(d.get("lech")) < -EPS]


def cau_tra_thieu(phieu_tra, dong):
	"""Cau bao cho nguoi bam: "Đã lập phiếu X trả 1 Shiopan về kho bếp". Ham THUAN."""
	if not phieu_tra or not dong:
		return ""
	phan = ["%s %s" % (_so_dvt(d["sl"], d), d.get("ten") or d.get("ma")) for d in dong[:3]]
	if len(dong) > 3:
		phan.append("%d món nữa" % (len(dong) - 3))
	return "Đã lập phiếu %s trả %s về kho đi" % (phieu_tra, ", ".join(phan))


def _so(v):
	"""So luong in ra cho nguoi doc: bo duoi .0 thua. Ham THUAN."""
	v = flt(v)
	return str(int(v)) if abs(v - int(v)) < EPS else ("%.3f" % v).rstrip("0").rstrip(".")


# ------------------------------------------------ phần chạm Frappe


def _dong_phieu(d):
	"""Một dòng Stock Entry Detail cho các phép đếm theo món. transfer_qty là số đã vào sổ kho."""
	sl = flt(d.qty)
	return {
		"dong": d.name, "ma": d.item_code, "ten": d.item_name, "qty": sl, "uom": d.uom,
		"sl_kho": flt(d.get("transfer_qty")) or sl * (flt(d.get("conversion_factor")) or 1.0),
		"dvt_kho": d.get("stock_uom") or d.uom, "noi": bool(d.get("material_request_item")),
		"nhan": d.get("vgb_sl_nhan"),
	}


def _so_dem(n, nhan_kho):
	"""Dòng so giao với nhận của một món, theo đơn vị kho."""
	return _them_dvt({"ma": n["ma"], "ten": n["ten"], "giao": n["giao_kho"], "nhan": nhan_kho},
		{"dvt": n["dvt_kho"] if any(d.get("uom") != n["dvt_kho"] for d in n["dong"]) else ""})


def _nhan_da_khai(n):
	"""Tổng số đã khai của một món theo đơn vị kho. Ô lưu ba số lẻ nên chênh dưới nửa phần nghìn là bằng nhau."""
	tong = 0.0
	for d in n["dong"]:
		sl = d.get("nhan")
		tong += flt(d.get("sl_kho")) if sl is None or abs(flt(sl) - flt(d.get("qty"))) <= 0.0005 else flt(sl) * d["he_so"]
	return tong


def kho_cua_phieu(doc):
	"""(kho đi, kho nhận) của phiếu điều chuyển.

	Phiếu lập trên Desk có thể chỉ ghi kho ở dòng, bỏ trống đầu phiếu. Mọi dòng cùng một
	kho thì đó là kho của phiếu; nhiều kho thì trả rỗng, không chọn thay."""
	def mot(dau, o):
		if dau:
			return dau
		ds = {d.get(o) for d in doc.get("items") or [] if d.get(o)}
		return ds.pop() if len(ds) == 1 else ""
	return mot(doc.get("from_warehouse"), "s_warehouse"), mot(doc.get("to_warehouse"), "t_warehouse")


def dien_kho_dau_phieu(doc, method=None):
	"""Hook before_validate Stock Entry: phiếu điều chuyển trống kho đầu phiếu thì lấy kho chung
	của các dòng, để bên nhận thấy phiếu và bấm nhận được."""
	if doc.get("purpose") != "Material Transfer" or (doc.get("from_warehouse") and doc.get("to_warehouse")):
		return
	di, nhan = kho_cua_phieu(doc)
	if di and not doc.get("from_warehouse"):
		doc.from_warehouse = di
	if nhan and not doc.get("to_warehouse"):
		doc.to_warehouse = nhan


def _kho_cua_toi():
	return xuat_kho._kho_phu_trach()


@frappe.whitelist()
def dong_de_nhan(phieu=None):
	"""Cac dong cua mot phieu dieu chuyen, kem so da xac nhan neu co.

	Chi mo cho nguoi phu trach KHO NHAN cua phieu do. Ai cung xac nhan ho
	duoc thi chu ky khong con nghia gi.
	"""
	xuat_kho._duoc_xuat()
	if not phieu or not frappe.db.exists("Stock Entry", phieu):
		frappe.throw("Không tìm thấy phiếu %s." % (phieu or "(trống)"))
	doc = frappe.get_doc("Stock Entry", phieu)
	_chan_khong_phai_kho_nhan(doc)
	return {
		"phieu": doc.name,
		"ngay": str(doc.posting_date),
		"kho_xuat": kho_cua_phieu(doc)[0],
		"kho_nhan": kho_cua_phieu(doc)[1],
		"da_xac_nhan": "" if doc.get("vgb_nhan_tt") == TU_DONG else doc.get("vgb_nhan_tt") or "",
		"nhan_boi": doc.get("vgb_nhan_boi") or "",
		"nhan_luc": str(doc.get("vgb_nhan_luc") or ""),
		"nhan_ghi_chu": doc.get("vgb_nhan_ghi_chu") or "",
		"dong": [
			# v1171: mỗi món một dòng, dù phiếu tách món đó thành nhiều dòng. Chưa xác
			# nhận thì số nhận điền sẵn bằng số giao, người nhận chỉ sửa món thực sự lệch.
			{
				"ma": n["ma"],
				"ten": n["ten"],
				"dvt": n["dvt"],
				"giao": n["giao"],
				"nhan": _nhan_da_khai(n) / (n["he_so"] or 1.0),
			}
			for n in gom_theo_ma([_dong_phieu(d) for d in doc.items])
		],
	}


def _chan_khong_phai_kho_nhan(doc):
	if doc.purpose != xuat_kho.LOAI["chuyen"]:
		frappe.throw("Phiếu %s không phải phiếu điều chuyển nội bộ." % doc.name)
	if cint(doc.docstatus) != 1:
		frappe.throw("Phiếu %s chưa ghi sổ nên chưa có hàng để nhận." % doc.name)
	cua_toi = _kho_cua_toi()
	if not cua_toi:
		frappe.throw(
			"Tài khoản của bạn chưa khai Kho phụ trách nên máy chưa biết bạn "
			"nhận hàng về kho nào. " + xuat_kho.CHI_DUONG_KHO
		)
	kho_nhan = kho_cua_phieu(doc)[1]
	if not kho_nhan:
		frappe.throw("Phiếu %s chuyển về nhiều kho nên không xác nhận chung một lần được. Báo quản lý kho đối chiếu từng dòng."
			% doc.name)
	if kho_nhan not in cua_toi:
		frappe.throw(
			"Phiếu này chuyển về kho %s, không phải kho bạn phụ trách. Chỉ người "
			"nhận hàng mới xác nhận được." % kho_nhan
		)


TEN_KHOA_NHAN = "vgb_nhan_dc:%s"


@frappe.whitelist()
def xac_nhan(phieu=None, dong=None, ghi_chu=None):
	"""Nguoi nhan khai so thuc nhan.

	KHONG dung toi so kho phieu goc. Xem doan dai o dau tep de biet vi sao.

	Codex PR #542 vong 2: hai nguoi cung bam xac nhan mot phieu truoc khi luot
	dau commit thi ca hai cung doc vgb_nhan_tt trong, cung qua va cung lap phieu
	tra. Ca luot (kiem, ghi loi khai, commit, lap phieu tra) chay tuan tu theo
	phieu bang khoa ten MariaDB; trong khoa doc lai trang thai bang locking read
	(for_update) de khong doc anh chup cu cua giao dich.
	"""
	xuat_kho._duoc_xuat()
	if not phieu or not frappe.db.exists("Stock Entry", phieu):
		frappe.throw("Không tìm thấy phiếu %s." % (phieu or "(trống)"))
	khoa = TEN_KHOA_NHAN % phieu
	if not _lay_khoa(khoa, 10):
		frappe.throw(
			"Phiếu %s đang được người khác xác nhận. Đợi vài giây rồi mở lại phiếu." % phieu
		)
	try:
		return _xac_nhan_trong_khoa(phieu, dong, ghi_chu)
	finally:
		_nha_khoa(khoa)


def _lay_khoa(ten, giay=10):
	"""Khoá tên của MariaDB (theo kết nối, giữ qua commit), chờ tối đa `giay` giây."""
	r = frappe.db.sql("select get_lock(%s, %s)", (ten, giay))
	return bool(r and r[0] and cint(r[0][0]) == 1)


def _nha_khoa(ten):
	try:
		frappe.db.sql("select release_lock(%s)", (ten,))
	except Exception:
		frappe.log_error(frappe.get_traceback(), "nhan_dieu_chuyen: nhả khoá %s" % ten)


def _trang_thai_hien_hanh(phieu):
	"""Doc MOI NHAT tu co so du lieu (locking read), khong qua cache va khong qua
	anh chup cua giao dich: (vgb_nhan_tt, vgb_nhan_boi, vgb_phieu_tra_thieu)."""
	r = frappe.db.get_value(
		"Stock Entry", phieu, ["vgb_nhan_tt", "vgb_nhan_boi", "vgb_phieu_tra_thieu"],
		as_dict=True, for_update=True,
	) or {}
	return (
		(r.get("vgb_nhan_tt") or "").strip(),
		r.get("vgb_nhan_boi") or "",
		(r.get("vgb_phieu_tra_thieu") or "").strip(),
	)


def tu_dong(chi_ma=None, bay_gio=None):
	"""Lịch mỗi giờ: phiếu chuyển tới kho phải bấm nhận, ghi sổ quá GIO_TU_DONG giờ mà không ai khai thì máy đóng việc.

	Cùng khoá tên với xac_nhan và đọc lại trạng thái trong khoá: người đang khai thiếu thì máy nhường. Trả số phiếu đã đóng."""
	from frappe.utils import add_days, add_to_date

	from vagabond.tin_kho import MOC_GHI_SO

	bg = bay_gio or now_datetime()
	loc = {"docstatus": 1, "purpose": xuat_kho.LOAI["chuyen"], "vgb_huy": ["!=", 1], "vgb_nhan_tt": ["is", "not set"],
		MOC_GHI_SO: ["<=", add_to_date(bg, hours=-GIO_TU_DONG)], "posting_date": [">=", add_days(bg, -NGAY_TU_DONG)]}
	if chi_ma is not None:
		loc["name"] = ["in", list(chi_ma) or [""]]
	n = 0
	for ten in frappe.get_all("Stock Entry", filters=loc, pluck="name", order_by="name asc", limit_page_length=0):
		khoa = TEN_KHOA_NHAN % ten
		if not phai_bam_nhan(kho_cua_phieu(frappe.get_doc("Stock Entry", ten))[1]) or not _lay_khoa(khoa, 0):
			continue
		try:
			if _trang_thai_hien_hanh(ten)[0]:
				continue
			frappe.db.set_value("Stock Entry", ten, {"vgb_nhan_tt": TU_DONG, "vgb_nhan_luc": bg}, update_modified=False)
			_ghi_vet(ten, TU_DONG, [], "Quá %d giờ không ai báo thiếu" % GIO_TU_DONG)
			frappe.db.commit()
			n += 1
		finally:
			_nha_khoa(khoa)
	return n


def _xac_nhan_trong_khoa(phieu, dong, ghi_chu):
	doc = frappe.get_doc("Stock Entry", phieu)
	_chan_khong_phai_kho_nhan(doc)
	tt_cu, boi_cu, _ = _trang_thai_hien_hanh(phieu)
	if tt_cu and tt_cu != TU_DONG:
		frappe.throw(
			"Phiếu %s đã được %s xác nhận rồi. Khai sai thì báo thủ kho, đừng "
			"xác nhận đè lên." % (doc.name, boi_cu or "người khác")
		)

	nhom = gom_theo_ma([_dong_phieu(d) for d in doc.items])
	so_nhan, loi = doc_so_nhan(quy_ve_kho(dong, nhom), {n["ma"]: n["giao_kho"] for n in nhom})
	if loi:
		frappe.throw("Số nhận không hợp lệ: %s." % "; ".join(loi))

	cac_dong, sl_dong = [], {}
	for n in nhom:
		nhan = so_nhan.get(n["ma"], n["giao_kho"])
		cac_dong.append(_so_dem(n, nhan))
		sl_dong.update(phan_vao_dong(n, nhan))
	tt = trang_thai_tu_cac_dong(cac_dong)
	lech = cac_dong_lech(cac_dong)

	# Ghi bang db.set_value chu KHONG mo doc.save(): phieu da ghi so, goi
	# save() tren mot chung tu docstatus 1 la Frappe nem loi hoac de ra mot
	# ban sua doi khong ai muon. Cac o nay deu la o ghi vet, khong phai o
	# nghiep vu, nen ghi thang la dung.
	for d in doc.items:
		frappe.db.set_value(
			"Stock Entry Detail",
			d.name,
			"vgb_sl_nhan",
			sl_dong[d.name],
			update_modified=False,
		)
	frappe.db.set_value(
		"Stock Entry",
		doc.name,
		{
			"vgb_nhan_tt": tt,
			"vgb_nhan_boi": frappe.session.user,
			"vgb_nhan_luc": now_datetime(),
			"vgb_nhan_ghi_chu": (ghi_chu or "").strip(),
		},
		update_modified=False,
	)
	_ghi_vet(doc.name, tt, lech, ghi_chu)
	# v609: báo kho đi và quản lý; nhận thiếu là Cảnh báo (qua cả giờ im).
	from vagabond import tin_kho
	tin_kho.bao_da_nhan_chuyen(doc, tt, cac_dong)
	frappe.db.commit()
	# v639: phần thiếu tự trả về kho đi bằng một phiếu MỚI, sau khi lời khai đã
	# commit, để phiếu trả hỏng không kéo mất lời khai.
	phieu_tra, loi_tra = "", ""
	thieu = dong_tra_thieu(lech)
	thua = dong_con_thua(lech)
	if thieu:
		phieu_tra, loi_tra = _tra_phan_thieu(doc, thieu, thua)
	return {
		"ok": 1,
		"name": doc.name,
		"trang_thai": tt,
		"lech": lech,
		"cau_lech": cau_bao_lech(lech),
		"phieu_tra": phieu_tra,
		"cau_tra": cau_tra_thieu(phieu_tra, thieu),
		"loi_tra": loi_tra,
		"con_thua": cau_bao_lech(thua) if (phieu_tra and thua) else "",
	}


def _tra_phan_thieu(doc, thieu, thua=None):
	"""Lap va ghi so phieu tra phan thieu tu kho nhan ve kho di; noi hai chieu, bao
	bep. Chi danh dau da xu ly khi phieu KHONG con dong thua: phan thua phieu tra
	khong giai quyet duoc, thu kho van phai doi chieu (Codex PR #542 vong 2). Hong
	thi rollback phieu tra, giu cach cu (treo viec cho thu kho) va tra cau loi.
	Tra (ten phieu tra, cau loi)."""
	from vagabond import tin_kho

	try:
		_, _, da_tra = _trang_thai_hien_hanh(doc.name)
		if da_tra:
			# Da co phieu tra (luot truoc lap xong): khong lap phieu thu hai.
			return da_tra, ""
		ten = _lap_phieu_tra_thieu(doc, thieu)
		ghi = {"vgb_phieu_tra_thieu": ten}
		if not thua:
			ghi["vgb_nhan_da_xu_ly"] = 1
		frappe.db.set_value("Stock Entry", doc.name, ghi, update_modified=False)
		vet = "Máy đã lập phiếu %s trả phần thiếu về %s" % (ten, doc.from_warehouse)
		if thua:
			vet += ". Phần thừa (%s) vẫn chờ thủ kho đối chiếu" % cau_bao_lech(thua)
		_ghi_vet(doc.name, vet, [], None)
		tin_kho.bao_bep_tra_thieu(doc, ten, thieu)
		frappe.db.commit()
		return ten, ""
	except Exception as e:
		frappe.db.rollback()
		frappe.log_error(frappe.get_traceback(), "nhan_dieu_chuyen: trả phần thiếu %s" % doc.name)
		cau = str(e).strip() or "lỗi không rõ"
		_ghi_vet(doc.name, "Chưa lập được phiếu trả phần thiếu (%s), treo việc cho thủ kho" % cau[:200], [], None)
		frappe.db.commit()
		return "", cau


def _lap_phieu_tra_thieu(doc, thieu):
	"""Phieu dieu chuyen noi bo: tu kho NHAN (doc.to_warehouse) ve kho DI
	(doc.from_warehouse) dung so thieu tung dong; cung khuon xuat_kho.luu_dieu_chuyen
	(tai khoan chi phi, chan qua ton). So thieu la DON VI KHO (_so_dem), va dong
	khong ghi uom thi ERPNext lay don vi kho. Tra ten phieu da ghi so."""
	kho_di, kho_nhan = kho_cua_phieu(doc)
	if not kho_nhan or not kho_di or kho_nhan == kho_di:
		raise ValueError("phiếu gốc thiếu kho đi hoặc kho nhận")
	sach = [{"ma": d["ma"], "sl": flt(d["sl"]), "ghi_chu": ""} for d in thieu if flt(d.get("sl")) > EPS]
	if not sach:
		raise ValueError("không có dòng thiếu")
	xuat_kho._chan_qua_ton(kho_nhan, sach)
	ct = _cong_ty_cua(doc)
	moi = xuat_kho._phieu_moi("chuyen", ct)
	moi.from_warehouse = kho_nhan
	moi.to_warehouse = kho_di
	moi.remarks = "Trả phần nhận thiếu của phiếu %s (máy lập khi kho nhận xác nhận)" % doc.name
	moi.vgb_tra_thieu_cua = doc.name
	tk = xuat_kho._tk_chi_phi(ct)
	for d in sach:
		moi.append("items", {"item_code": d["ma"], "qty": d["sl"], "s_warehouse": kho_nhan,
			"t_warehouse": kho_di, "expense_account": tk})
	moi.flags.ignore_permissions = True
	moi.insert(ignore_permissions=True)
	moi.submit()
	return moi.name


def _cong_ty_cua(doc):
	return doc.get("company") or xuat_kho._cong_ty()


def _ghi_vet(name, tt, lech, ghi_chu):
	"""Ai khai gi luc nao. Hong ghi vet khong duoc chan viec xac nhan."""
	try:
		noi = "Máy tự đóng việc nhận hàng" if tt == TU_DONG else "Người nhận xác nhận: %s" % tt
		cau = cau_bao_lech(lech)
		if cau:
			noi += " (%s)" % cau
		if (ghi_chu or "").strip():
			noi += ". Ghi chú: %s" % ghi_chu.strip()
		frappe.get_doc(
			{
				"doctype": "Comment",
				"comment_type": "Info",
				"reference_doctype": "Stock Entry",
				"reference_name": name,
				"content": "%s - %s" % (noi, frappe.session.user),
			}
		).insert(ignore_permissions=True)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "nhan_dieu_chuyen: ghi vet %s" % name)


@frappe.whitelist()
def da_doi_chieu(phieu=None, ghi_chu=None):
	"""Thu kho danh dau da tim ra phan thieu di dau - go phieu khoi viec cho."""
	if not xuat_kho.duoc_duyet():
		frappe.throw("Chỉ quản lý kho mới đánh dấu đã đối chiếu được.")
	if not phieu or not frappe.db.exists("Stock Entry", phieu):
		frappe.throw("Không tìm thấy phiếu %s." % (phieu or "(trống)"))
	frappe.db.set_value(
		"Stock Entry", phieu, "vgb_nhan_da_xu_ly", 1, update_modified=False
	)
	_ghi_vet(phieu, "Thủ kho đã đối chiếu phần thiếu", [], ghi_chu)
	frappe.db.commit()
	return {"ok": 1, "name": phieu}


@frappe.whitelist()
def phieu_lech_cho_xu_ly(gioi_han=40):
	"""Cac phieu nhan thieu ma thu kho chua doi chieu xong.

	Man Viec can lam doc cua nay. Tach ra thanh mot cua rieng chu khong nhet
	vao `viec_can_lam` de sau nay bao cao hao hut van chuyen dung lai duoc.
	"""
	xuat_kho._duoc_xuat()
	ds = frappe.get_all(
		"Stock Entry",
		filters={
			"purpose": xuat_kho.LOAI["chuyen"],
			"docstatus": 1,
			"vgb_nhan_tt": THIEU,
			"vgb_nhan_da_xu_ly": 0,
		},
		fields=[
			"name",
			"posting_date",
			"from_warehouse",
			"to_warehouse",
			"vgb_nhan_boi",
			"vgb_nhan_luc",
			"vgb_nhan_ghi_chu",
		],
		order_by="vgb_nhan_luc desc",
		limit_page_length=int(gioi_han or 40),
	)
	for d in ds:
		dong = frappe.get_all(
			"Stock Entry Detail",
			filters={"parent": d.name, "parenttype": "Stock Entry"},
			fields=["name", "item_code", "item_name", "qty", "uom", "stock_uom", "transfer_qty", "conversion_factor",
				"material_request_item", "vgb_sl_nhan"],
			order_by="idx asc",
			limit_page_length=0,
		)
		lech = cac_dong_lech([_so_dem(n, _nhan_da_khai(n)) for n in gom_theo_ma([_dong_phieu(x) for x in dong])])
		d["lech"] = lech
		d["cau_lech"] = cau_bao_lech(lech)
	return ds
