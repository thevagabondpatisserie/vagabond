"""Điền nhanh phiếu điều chuyển (anh Việt chọn 16/12/2026, hướng B và C).

Bài toán
--------
Số đo trên site 16/11 tới 16/12/2026: 252 phiếu điều chuyển, 1.578 dòng gõ tay.

- Bếp chuyển bánh ra ba cửa hàng 106 phiếu, 709 dòng. 79% dòng đó cửa hàng
  đã xin sẵn qua Phiếu yêu cầu sản xuất (255 phiếu trong tháng), vậy mà chỉ
  10 trên 252 phiếu chuyển nối với một phiếu yêu cầu: bếp tìm và gõ lại.
- Kho tổng 307 chuyển sang bếp, Lab, Online 96 phiếu, 776 dòng; phần lớn là
  món lặp lại (bếp Pastry 219 trên 339 dòng là món chuyển 4 lần trở lên).

Hai cách điền, cùng nằm trên màn Lập phiếu điều chuyển:

B  "Điền theo yêu cầu của cửa hàng": gom mọi Phiếu yêu cầu sản xuất đã gửi
   của kho nhận, hạn hôm nay và (hoặc) ngày mai, phần CHƯA giao, cộng theo
   món. Số điền sẵn là số nhỏ hơn giữa phần còn xin và tồn kho xuất; món kho
   xuất không còn tồn thì không điền (thường là món của bếp khác). Lúc ghi sổ
   mỗi dòng nối đúng dòng của phiếu yêu cầu (material_request_item), nên lần
   sau phần đã giao tự trừ ra và cửa hàng thấy phiếu nào đã giao.
C  "Món hay chuyển": các món đã chuyển ít nhất hai lần giữa đúng cặp kho này
   trong 30 ngày, số để 0 kèm tồn. Món để 0 tự bỏ khi ghi sổ.

D  "Món máy tính cho bếp" (anh Việt 29/12/2026: "đưa sẵn món máy tính vào ngay
   màn Kho đang lập phiếu, Kho chỉ sửa số rồi bấm"): lượt 00:15 đã gửi phiếu
   xin món bếp thiếu cho kế hoạch, nhưng ba ngày đầu Kho không mở phiếu nào mà
   tự lập phiếu chuyển. Nay chọn xong hai kho là món nằm sẵn trong giỏ. Ghi sổ
   thì máy tự nối vào phiếu đó (phieu_xin.dong_de_noi), không cần chọn phiếu.

Phần đã giao của phiếu yêu cầu sản xuất KHÔNG đọc từ ordered_qty: ERPNext
tính ô đó cho phiếu sản xuất theo Work Order, không theo phiếu chuyển. Nguồn
đúng là tổng transfer_qty của Stock Entry Detail đã ghi sổ nối dòng phiếu,
giống nút "Giao hàng sang ..." trên màn phiếu yêu cầu (03-kho-chung-tu.js).

Phép THUẦN ở trên, phần chạm hệ ở dưới. Ca kiểm khung:
thu_chuyen_nhanh_838.py; ca bench: kiem_that/thu_chuyen_nhanh_838.py.
"""

import json
from datetime import date, timedelta

import frappe
from frappe.utils import flt, getdate, nowdate

EPS = 0.0005

# Bao nhiêu ngày nhìn lại để tìm món hay chuyển, và tối đa bao nhiêu món.
SO_NGAY_HAY_CHUYEN = 30
TOI_THIEU_LAN = 2
TOI_DA_MON = 40

NGAY_CHON = ("hom_nay", "mai", "ca_hai")


# ------------------------------------------------------------ thuần


def chon_ngay(hom_nay, chon):
	"""THUẦN: danh sách ngày cần hàng theo chip đang chọn.

	hom_nay: date hoặc chuỗi yyyy-mm-dd. chon: hom_nay | mai | ca_hai (khác thì
	coi như ca_hai, để chip lạ không làm rỗng danh sách)."""
	d = hom_nay if isinstance(hom_nay, date) else date.fromisoformat(str(hom_nay)[:10])
	mai = d + timedelta(days=1)
	if chon == "hom_nay":
		return [d.isoformat()]
	if chon == "mai":
		return [mai.isoformat()]
	return [d.isoformat(), mai.isoformat()]


def con_cua_dong(dong_yc, da_giao):
	"""THUẦN: dòng phiếu yêu cầu còn chờ giao, theo đúng thứ tự vào.

	dong_yc: [{ten (tên dòng), phieu, ma, sl (đơn vị kho)}];
	da_giao: {ten dòng: số đã giao}. Trả [{ten, phieu, ma, con}] bỏ dòng hết."""
	ra = []
	for x in dong_yc or []:
		con = flt(x.get("sl")) - flt((da_giao or {}).get(x.get("ten")))
		if con > EPS:
			ra.append({"ten": x.get("ten"), "phieu": x.get("phieu"), "ma": x.get("ma"), "con": con})
	return ra


def gom_theo_mon(con, ton):
	"""THUẦN: cộng phần còn xin theo món, điền số theo tồn kho xuất.

	con: kết quả con_cua_dong. ton: {ma: tồn kho xuất}. Trả (dong, bo):
	dong = [{ma, xin, ton, sl, phieu: [..]}] theo thứ tự món xuất hiện, sl là
	số nhỏ hơn giữa xin và tồn; bo = [ma] món kho xuất không còn tồn."""
	thu_tu, gom = [], {}
	for x in con or []:
		ma = x["ma"]
		if ma not in gom:
			gom[ma] = {"ma": ma, "xin": 0.0, "phieu": []}
			thu_tu.append(ma)
		gom[ma]["xin"] += flt(x["con"])
		if x.get("phieu") and x["phieu"] not in gom[ma]["phieu"]:
			gom[ma]["phieu"].append(x["phieu"])
	dong, bo = [], []
	for ma in thu_tu:
		g = gom[ma]
		t = flt((ton or {}).get(ma))
		if t <= EPS:
			bo.append(ma)
			continue
		g["xin"] = round(g["xin"], 3)
		g["ton"] = t
		g["sl"] = round(min(g["xin"], t), 3)
		dong.append(g)
	return dong, bo


def mon_hay_chuyen_tu(dong, toi_thieu=TOI_THIEU_LAN, toi_da=TOI_DA_MON):
	"""THUẦN: [{ma, phieu}] các dòng đã chuyển -> [(ma, số phiếu)] món lặp lại.

	Đếm số PHIẾU khác nhau có món (một phiếu hai dòng cùng món tính một lần),
	giữ món từ toi_thieu lần, xếp nhiều lần trước, cùng số lần thì theo mã."""
	dem = {}
	for d in dong or []:
		ma, ph = d.get("ma"), d.get("phieu")
		if not ma or not ph:
			continue
		dem.setdefault(ma, set()).add(ph)
	ra = [(ma, len(ps)) for ma, ps in dem.items() if len(ps) >= toi_thieu]
	ra.sort(key=lambda x: (-x[1], x[0]))
	return ra[:toi_da] if toi_da else ra


def doc_ds_phieu(v):
	"""THUẦN: tham số danh sách phiếu từ app (JSON, chuỗi phẩy hoặc list) -> list sạch, không trùng."""
	if v is None or v == "":
		return []
	if isinstance(v, str):
		s = v.strip()
		if s.startswith("["):
			v = json.loads(s)
		else:
			v = s.split(",")
	ra = []
	for x in v or []:
		x = str(x or "").strip()
		if x and x not in ra:
			ra.append(x)
	return ra


# ------------------------------------------------------------ chạm hệ


def _quyen():
	from vagabond import xuat_kho
	xuat_kho._duoc_xuat()


def _ton(kho, ds_ma):
	ma = sorted({m for m in ds_ma or [] if m})
	if not kho or not ma:
		return {}
	return {b.item_code: flt(b.actual_qty) for b in frappe.get_all(
		"Bin", filters={"warehouse": kho, "item_code": ["in", ma]},
		fields=["item_code", "actual_qty"], limit_page_length=0)}


def _mon(ds_ma):
	ma = sorted({m for m in ds_ma or [] if m})
	if not ma:
		return {}
	return {r.name: r for r in frappe.get_all(
		"Item", filters={"name": ["in", ma]},
		fields=["name", "item_name", "stock_uom", "image"], limit_page_length=0)}


def _phieu_yc_cua_kho(kho_nhan, ngay):
	"""Phiếu yêu cầu sản xuất đã gửi của kho nhận, hạn trong các ngày chọn."""
	return frappe.get_all(
		"Material Request",
		filters={
			"material_request_type": "Manufacture",
			"docstatus": 1,
			"status": ["not in", ["Stopped", "Cancelled"]],
			"set_warehouse": kho_nhan,
			"schedule_date": ["in", ngay],
		},
		fields=["name", "schedule_date"],
		order_by="schedule_date asc, name asc",
		limit_page_length=0,
	)


def _da_giao(ten_dong, khoa=False):
	"""{tên dòng phiếu yêu cầu: tổng đã giao (đơn vị kho)} từ phiếu chuyển đã ghi sổ.

	khoa=True (đường ghi sổ, gọi SAU khi đã khoá dòng phiếu yêu cầu): đọc bằng
	phép đọc có khoá để thấy cả phần người khác vừa giao và đã ghi sổ trong lúc
	mình chờ khoá. Phép SELECT thường dưới REPEATABLE READ chỉ thấy ảnh chụp mở
	từ lần đọc đầu của giao dịch (Codex #840, sổ mẫu lỗi loại 1)."""
	if not ten_dong:
		return {}
	# Bên nhận khai thiếu và phiếu trả phần thiếu đã ghi sổ thì phần đó chưa giao: lấy số nhận
	# đã khai trên đúng dòng (nhan_dieu_chuyen.phan_vao_dong), không lấy số giao.
	rows = frappe.db.sql(
		"""select d.material_request_item as ten, sum(case when exists (select 1 from `tabStock Entry` t
				where t.vgb_tra_thieu_cua = d.parent and t.docstatus = 1)
			then least(d.transfer_qty, ifnull(d.vgb_sl_nhan, d.qty) * ifnull(nullif(d.conversion_factor, 0), 1))
			else d.transfer_qty end) as sl
		from `tabStock Entry Detail` d
		where d.material_request_item in %(ds)s and d.docstatus = 1
		group by d.material_request_item""" + (" lock in share mode" if khoa else ""),
		{"ds": tuple(ten_dong)}, as_dict=True)
	return {r.ten: flt(r.sl) for r in rows}


def dong_con_yeu_cau_ch(ds_phieu, kho_nhan, khoa=False):
	"""Dòng còn chờ giao của các phiếu yêu cầu sản xuất, chỉ dòng về đúng kho nhận.

	khoa=True (lúc ghi sổ): khoá dòng phiếu yêu cầu TRƯỚC rồi mới cộng phần đã
	giao, để hai người giao cùng lúc không cùng nối vào một phần còn chờ (sổ
	mẫu lỗi loại 1). Phiếu không còn hợp lệ (huỷ, dừng, khác loại, khác kho
	nhận) thì báo rõ để bỏ chọn, không lặng lẽ bỏ qua."""
	ds_phieu = doc_ds_phieu(ds_phieu)
	if not ds_phieu:
		return []
	if khoa:
		# Đường ghi sổ: khoá ĐỘC QUYỀN đầu phiếu ngay từ lần đọc đầu (for update)
		# để hai lượt giao cùng phiếu xếp hàng tuần tự, thấy phiếu vừa bị huỷ,
		# dừng hay đổi kho nhận. Khoá chia sẻ ở đây rồi for update ở câu dưới (JOIN
		# lại đầu phiếu) thì hai lượt cùng giữ khoá chia sẻ sẽ deadlock (Codex #840).
		dau = {r.name: r for r in frappe.db.sql(
			"""select name, docstatus, material_request_type, status, set_warehouse, schedule_date
			from `tabMaterial Request` where name in %(ds)s order by name for update""",
			{"ds": tuple(ds_phieu)}, as_dict=True)}
	else:
		dau = {r.name: r for r in frappe.get_all(
			"Material Request", filters={"name": ["in", ds_phieu]},
			fields=["name", "docstatus", "material_request_type", "status", "set_warehouse", "schedule_date"],
			limit_page_length=0)}
	hong = [p for p in ds_phieu if p not in dau or dau[p].docstatus != 1
		or dau[p].material_request_type != "Manufacture" or dau[p].status in ("Stopped", "Cancelled")
		or dau[p].set_warehouse != kho_nhan]
	if hong:
		frappe.throw("Phiếu yêu cầu %s không còn chờ giao cho kho nhận này. Bấm Điền theo yêu cầu của cửa hàng lần nữa để lấy số mới." % ", ".join(hong))
	rows = frappe.db.sql(
		"""select d.name as ten, d.parent as phieu, d.item_code as ma, d.stock_qty as sl
		from `tabMaterial Request Item` d join `tabMaterial Request` m on m.name = d.parent
		where d.parent in %(ds)s and d.warehouse = %(kho)s
		order by m.schedule_date, m.name, d.idx""" + (" for update" if khoa else ""),
		{"ds": tuple(ds_phieu), "kho": kho_nhan}, as_dict=True)
	return con_cua_dong(rows, _da_giao([r.ten for r in rows], khoa=khoa))


@frappe.whitelist()
def goi_y(kho_xuat=None, kho_nhan=None):
	"""Đếm nhanh để màn biết hiện nút nào: số phiếu yêu cầu của cửa hàng hôm
	nay, ngày mai và số món hay chuyển giữa hai kho."""
	_quyen()
	if not kho_xuat or not kho_nhan or kho_xuat == kho_nhan:
		return {"yc_hom_nay": 0, "yc_mai": 0, "hay_chuyen": 0}
	hn, mai = chon_ngay(getdate(nowdate()), "ca_hai")
	yc = _phieu_yc_cua_kho(kho_nhan, [hn, mai])
	return {
		"yc_hom_nay": len([x for x in yc if str(x.schedule_date) == hn]),
		"yc_mai": len([x for x in yc if str(x.schedule_date) == mai]),
		"hay_chuyen": len(_hay_chuyen(kho_xuat, kho_nhan)),
	}


@frappe.whitelist()
def dien_yeu_cau(kho_xuat=None, kho_nhan=None, ngay="ca_hai"):
	"""Hướng B: dòng điền sẵn theo phiếu yêu cầu sản xuất của kho nhận."""
	_quyen()
	if not kho_xuat or not kho_nhan:
		frappe.throw("Chọn kho xuất và kho nhận trước đã.")
	ds_ngay = chon_ngay(getdate(nowdate()), ngay if ngay in NGAY_CHON else "ca_hai")
	phieu = [x.name for x in _phieu_yc_cua_kho(kho_nhan, ds_ngay)]
	con = dong_con_yeu_cau_ch(phieu, kho_nhan) if phieu else []
	ton = _ton(kho_xuat, [x["ma"] for x in con])
	dong, bo = gom_theo_mon(con, ton)
	mon = _mon([x["ma"] for x in con])
	for d in dong:
		m = mon.get(d["ma"]) or {}
		d["ten"] = m.get("item_name") or d["ma"]
		d["dvt"] = m.get("stock_uom") or ""
		d["anh"] = m.get("image") or ""
	phieu_con = sorted({x["phieu"] for x in con})
	return {
		"phieu": phieu_con,
		"dong": dong,
		"bo": [{"ma": ma, "ten": (mon.get(ma) or {}).get("item_name") or ma} for ma in bo],
		"ngay": ds_ngay,
	}


@frappe.whitelist()
def mon_may_tinh(kho_xuat=None, kho_nhan=None):
	"""Hướng D: món máy tính bếp còn thiếu, đang chờ kho này giao. Chỉ đọc.

	Trả {"dong": [món kho xuất còn hàng, kèm số điền sẵn], "het": [tên món kho xuất đã hết]}."""
	_quyen()
	if not kho_xuat or not kho_nhan or kho_xuat == kho_nhan:
		return {"dong": [], "het": []}
	from vagabond import phieu_xin, xuat_kho

	# Cùng khoảng ngày máy tự nối lúc ghi sổ: món điền sẵn thì chắc chắn nối được vào phiếu.
	con = [d for d in phieu_xin.dong_con(kho_xuat=kho_xuat, kho_nhan=kho_nhan,
		tu_ngay=str(getdate(nowdate()) - timedelta(days=phieu_xin.NGAY_TU_NOI))) if d["may"]]
	soan = xuat_kho.dong_soan(con, kho_xuat, may=1) if con else []
	mon = _mon([d["ma"] for d in soan])
	for d in soan:
		d["anh"] = (mon.get(d["ma"]) or {}).get("image") or ""
		d["ten"] = d["ten"] or d["ma"]
	return {"dong": [d for d in soan if flt(d["ton"]) > EPS], "het": [d["ten"] for d in soan if flt(d["ton"]) <= EPS]}


def _hay_chuyen(kho_xuat, kho_nhan):
	tu = str(getdate(nowdate()) - timedelta(days=SO_NGAY_HAY_CHUYEN))
	rows = frappe.db.sql(
		"""select d.item_code as ma, d.parent as phieu
		from `tabStock Entry Detail` d join `tabStock Entry` s on s.name = d.parent
		where s.docstatus = 1 and s.purpose = 'Material Transfer'
		and d.s_warehouse = %(xuat)s and d.t_warehouse = %(nhan)s and s.posting_date >= %(tu)s""",
		{"xuat": kho_xuat, "nhan": kho_nhan, "tu": tu}, as_dict=True)
	return mon_hay_chuyen_tu(rows)


@frappe.whitelist()
def dien_hay_chuyen(kho_xuat=None, kho_nhan=None):
	"""Hướng C: món hay chuyển giữa đúng cặp kho, số 0 kèm tồn kho xuất."""
	_quyen()
	if not kho_xuat or not kho_nhan:
		frappe.throw("Chọn kho xuất và kho nhận trước đã.")
	ds = _hay_chuyen(kho_xuat, kho_nhan)
	ma = [x[0] for x in ds]
	ton, mon = _ton(kho_xuat, ma), _mon(ma)
	return {"dong": [{
		"ma": m, "ten": (mon.get(m) or {}).get("item_name") or m, "dvt": (mon.get(m) or {}).get("stock_uom") or "",
		"anh": (mon.get(m) or {}).get("image") or "", "ton": flt(ton.get(m)), "sl": 0, "lan": lan,
	} for m, lan in ds]}
