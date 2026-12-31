# -*- coding: utf-8 -*-
"""Máy soạn sẵn mã hàng cho dòng báo giá chưa có mã (anh Việt chọn 31/12/2026).

Trước đây báo giá có món chưa có mã thì Thu mua phải thoát ra, tự tạo mã rồi quay lại chọn. Nay
hệ thống soạn sẵn tên đúng quy tắc của loại mã (quy_tac_ma, QT-37), hãng và model về đúng ô riêng,
bày luôn mã gần giống; Thu mua bấm đồng ý thì mã mới được mở qua danh_muc.mo_ma, một nguồn với mọi
đường cấp mã khác. Không bấm thì không có mã nào sinh ra.

Chỉ soạn cho bảy loại hàng ngoài nguyên liệu. Nguyên liệu có tên và luật riêng, để người tạo.
Từ 30 triệu một cái là tài sản cố định: nguyên giá và khấu hao do Kế toán khai, máy không mở mã.

Phần THUẦN đứng trước vạch, phần chạm hệ đứng sau.
"""

import json
import re

from vagabond import quy_tac_ma as qt

NHOM = {qt.THIET_BI: "Công cụ Dụng cụ", qt.NOI_THAT: "Công cụ Dụng cụ", qt.KHUON: "Công cụ Dụng cụ",
	qt.DUNG_CU: "Công cụ Dụng cụ", qt.TIEU_HAO: "Vật tư tiêu hao", qt.BAO_BI: "Bao bì", qt.VAN_PHONG: "Văn phòng phẩm"}
# Chữ AI trả về cho ô "loai" của từng dòng báo giá.
LOAI_AI = {"thiet_bi": qt.THIET_BI, "noi_that": qt.NOI_THAT, "khuon_khay": qt.KHUON, "dung_cu": qt.DUNG_CU,
	"tieu_hao": qt.TIEU_HAO, "bao_bi": qt.BAO_BI, "van_phong": qt.VAN_PHONG}
KHONG_SOAN = ("nguyen_lieu", "khac")
TAI_SAN_TU = 30000000
DAI_TEN, DAI_QC, DAI_HANG = 100, 140, 60
# Ba lý do còn lại của ma_trung (công thức, dị ứng, bảo quản) chỉ dành cho đồ ăn.
LY_DO = "Loại hàng khác hẳn"


def _gon(s, dai=140):
	return " ".join(str(s or "").split())[:dai].strip()


def _bo_chu(ten, chu):
	"""THUẦN: bỏ một cụm chữ nguyên từ khỏi tên, không phân biệt hoa thường."""
	return re.sub(r"(?<!\w)%s(?!\w)" % re.escape(chu), " ", ten, flags=re.IGNORECASE) if chu else ten


def lam_sach_ten(ten, hang="", model="", ds_hang=()):
	"""THUẦN: tên trên báo giá thành tên mã. Bỏ hãng, model, cách đóng gói, phần sau dấu phẩy."""
	t = _gon(re.sub(r"\([^)]*\)|[\[\]\"“”]", " ", str(ten or "").replace("×", "x")), 200)
	for h in qt.tach_hang(hang) + [model]:
		t = _bo_chu(t, _gon(h))
	for _lan in range(6):
		cu = t
		t = _bo_chu(t, qt._hang_trong(t, ds_hang))
		t = _bo_chu(t, qt._ky_hieu(t))
		if t == cu:
			break
	# "hộp 100 cái" bỏ cả chữ hộp đứng trước.
	t = re.sub(r"(?:(?<!\w)%s\s+)?(?:%s)" % (qt._KIEN, qt._RE_DONG_GOI.pattern), " ", t, flags=re.IGNORECASE)
	t = re.sub(r"\b(?:hãng|hiệu|thương hiệu|model|mã)\b\s*:?\s*(?=$|[,;\-])", " ", _gon(t, 200), flags=re.IGNORECASE)
	t = next((d for d in qt._RE_PHAY.split(t) if d.strip(" -./:;")), "")
	t = re.sub(r"(?<=\d)(kg|g|lít|l|ml|cm|mm)(?!\w)", r" \1", t)  # 30kg và 30 kg là một
	t = _gon(re.sub(r"\s-\s(?=\s*(?:-|$))", " ", t), 200).strip(" -./:;")
	return _gon(t[:1].upper() + t[1:], DAI_TEN)


def la_tai_san(loai, gia):
	"""THUẦN: một nguồn cho ngưỡng tài sản cố định, tính theo đơn giá đang có trên dòng."""
	return int(loai in (qt.THIET_BI, qt.NOI_THAT) and float(gia or 0) >= TAI_SAN_TU)


def soan(d, ds_hang=()):
	"""THUẦN: bản nháp mã cho một dòng báo giá, None khi không thuộc bảy loại hoặc chưa đủ chắc.

	d: {viet, goi, hang, model, quy_cach, loai, dvt_viet, gia}. goi là tên gọi chung AI chép ra từ
	dòng đó; thiếu thì tự lọc từ chữ trên báo giá. Loại AI trả chỉ là gợi ý: chữ đầu của tên thắng."""
	if d.get("loai") in KHONG_SOAN:
		return None
	hang, model = _gon(d.get("hang"), DAI_HANG), _gon(d.get("model"), 60)
	ten = lam_sach_ten(d.get("goi"), hang, model, ds_hang)
	if len(ten) < 3:
		ten = lam_sach_ten(d.get("viet"), hang, model, ds_hang)
	loai = qt.loai_theo_chu(ten) or LOAI_AI.get(d.get("loai")) or ""
	if len(ten) < 3 or not loai:
		return None
	hang = hang or qt._hang_trong(d.get("viet"), ds_hang)
	model = model or qt._ky_hieu(d.get("viet"))
	nhom, them = NHOM[loai], _gon(d.get("quy_cach"))
	quy_cach = _gon(", ".join(x for x in (model, "" if model and model.lower() == them.lower() else them) if x), DAI_QC)
	return {"ten": ten, "nhom": nhom, "loai": loai, "quy_cach": quy_cach, "thuong_hieu": hang, "dvt": _gon(d.get("dvt_viet"), 20),
		"loi": " ".join(qt.loi_ten(nhom, ten, list(ds_hang) + qt.tach_hang(hang))),
		"tai_san_tu": TAI_SAN_TU if la_tai_san(loai, TAI_SAN_TU) else 0}


def chon_dvt(viet, co):
	"""THUẦN: đơn vị trên báo giá theo danh mục đơn vị, không khớp thì Cái."""
	from vagabond.bao_gia_mua import khop_dvt

	return khop_dvt(viet, co, "Cái")[0]


# --------------------------------------------------------------- phần chạm Frappe

import frappe  # noqa: E402

from vagabond import in_tang, ma_trung  # noqa: E402


def la_thiet_bi(ma):
	"""{mã: True} cho các mã thuộc loại Thiết bị, máy móc."""
	ma = [m for m in set(ma or ()) if m]
	return {i.name: True for i in (frappe.get_all("Item", filters={"name": ["in", ma]}, fields=["name", "item_name", "item_group"],
		limit_page_length=0) if ma else []) if qt.loai(i.item_group, i.item_name) == qt.THIET_BI}


def gan(mon, dong):
	"""Gắn bản nháp mã vào từng dòng chưa có mã của bản soạn đơn mua. Chỉ đọc, không tạo gì.

	mon, dong: hai danh sách cùng thứ tự (bao_gia_mua.soan). Mã đang dùng trùng tên hoặc cùng loại
	đứng đầu phần "Có phải là", vì dùng lại mã cũ luôn hơn mở mã mới."""
	tb = la_thiet_bi([m.get("ma") for m in mon])
	for m, d in zip(mon, dong):
		m["bh"], m["tb"] = d.get("bh") or None, int(bool(tb.get(m.get("ma"))))
	thieu = [(m, d) for m, d in zip(mon, dong) if not m.get("ma")]
	if not thieu:
		return mon
	hang = qt.ds_hang()
	ds = [dict(r) for r in frappe.db.sql(
		"select name as ma, item_name as ten, item_group as nhom from `tabItem` where disabled = 0", as_dict=True) if r["ma"] != in_tang.MA]
	dvt = frappe.get_all("UOM", filters={"enabled": 1}, pluck="name", limit_page_length=0)
	for m, d in thieu:
		s = soan(d, hang)
		if not s:
			continue
		kq = ma_trung.xet(s["ten"], ds, True, s["nhom"])
		them = [{"ma": x["ma"], "ten": x["ten"]} for x in (kq["trung"] + kq["gan"])[:3]]
		m["chon"] = them + [c for c in m.get("chon") or [] if c["ma"] not in {x["ma"] for x in them}]
		m["tb"] = int(s["loai"] == qt.THIET_BI)
		if kq["trung"]:
			continue  # đúng tên này đã có mã: chỉ việc chọn
		m["soan"] = dict(s, dvt=chon_dvt(s["dvt"], dvt), can_ly_do=int(bool(kq["gan"])), ly_do_ds=[list(x) for x in ma_trung.LY_DO if x[0] == LY_DO] if kq["gan"] else [])
	return mon


@frappe.whitelist(methods=["POST"])
def tao(du_lieu, dvt_viet="", gia=None):
	"""Thu mua đồng ý bản nháp: mở mã rồi trả luôn đơn vị cho dòng đơn mua. Bấm hai lần ra một mã."""
	from vagabond import bao_gia_mua, danh_muc

	bao_gia_mua._quyen("mở mã từ báo giá")
	if not danh_muc._duoc_tao():
		frappe.throw("Chỉ kế toán, thu mua hoặc giám đốc mới mở được mã hàng mới.")
	try:
		d = json.loads(du_lieu) if isinstance(du_lieu, str) else du_lieu
	except ValueError:
		d = None
	if not isinstance(d, dict) or d.get("nhom") not in NHOM.values():
		frappe.throw("Bản soạn mã bị hỏng. Đọc lại báo giá rồi thử lại.")
	ten = _gon(d.get("ten"), DAI_TEN)
	if la_tai_san(qt.loai_theo_chu(ten) or d.get("loai"), bao_gia_mua.so_vn(gia)):
		frappe.throw("Món từ 30 triệu là tài sản cố định. Nhờ Kế toán mở mã.")
	co = ma_trung.tim(ten, d["nhom"])["trung"]
	if co:
		return dict(bao_gia_mua.mon_da_chon(co[0]["ma"], dvt_viet), da_co=1)
	r = danh_muc.mo_ma(nhom=d["nhom"], loai="nvl", ten=ten, quy_cach=_gon(d.get("quy_cach"), DAI_QC),
		thuong_hieu=_gon(d.get("thuong_hieu"), DAI_HANG), dvt=_gon(d.get("dvt"), 40), ly_do=d.get("ly_do"))
	return dict(bao_gia_mua.mon_da_chon(r["ma"], dvt_viet), da_co=0)
