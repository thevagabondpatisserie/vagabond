"""v1250 Tuần này nên đăng gì: hệ thống tự đề xuất vào sáng thứ Hai (anh Việt 30/12/2026).

Chọn tối đa ba bánh mùa còn bán mà lâu chưa có bài, xếp vào giờ vàng còn trống trong tuần, kèm lý do bằng
số thật (còn bao nhiêu, nhận đặt tới ngày nào, bài trước ra mấy đơn). Số của các kênh chưa đủ thì nói thẳng
là chưa đủ để kết luận, không đoán. Marketing bấm Viết bài thì ra bài nháp có sẵn ý chính và giờ hẹn; không
tự đăng gì. Hiện ở đầu mục Ý tưởng của Kế hoạch marketing, không thêm màn.
"""

import hashlib
import json
import re
from datetime import datetime, timedelta

import frappe

from vagabond import so_bai_dang as SO

CAI_DAT = "Vagabond Settings"
O_TUAN = "mkt_de_xuat_tuan"
SO_Y = 3
NGAY_NGHI_MON = 10  # món vừa có bài trong chừng này ngày thì nhường món khác
THU_DANG = (1, 3, 5)  # thứ Ba, thứ Năm, thứ Bảy: rải đều, chừa thứ Hai để soạn và duyệt
KENH = ("fb", "ig", "th")

TRUONG_MOI = {
	"Vagabond Settings": [
		{"fieldname": O_TUAN, "fieldtype": "Long Text", "insert_after": "danh_gia_google_tu_gui", "read_only": 1, "hidden": 1,
			"label": "Đề xuất bài đăng của tuần (hệ thống ghi)"},
	],
}


def thu_hai(ngay):
	"""THUẦN: thứ Hai của tuần chứa ngày này, YYYY-MM-DD."""
	d = datetime.strptime(str(ngay)[:10], "%Y-%m-%d")
	return str(d - timedelta(days=d.weekday()))[:10]


def khoa(tuan, ma):
	"""THUẦN: khoá một đề xuất, vừa ô Ý tưởng của bài đăng (y_tuong)."""
	return "t" + hashlib.sha1(("%s|%s" % (tuan, ma)).encode("utf-8")).hexdigest()[:15]


def _chu(s):
	from vagabond.goi_y_bai import chuan_chu

	return chuan_chu(s)


def ten_ngan(ten):
	"""THUẦN: tên món để dò trong bài: bỏ phần trong ngoặc và phần sau gạch ngang."""
	return " ".join(str(ten or "").split("(")[0].split(" - ")[0].split())


def bai_cua_mon(ten, bai):
	"""THUẦN: bài gần nhất có nhắc món này. bai: [{chu, luc, don}] mới trước. Món có tên riêng trong ngoặc kép
	(Hộp ... "Tên riêng") thì bài chỉ cần nhắc tên riêng: người viết ít khi chép đủ tên món."""
	tim = [_chu(x) for x in [ten_ngan(ten)] + re.findall(r'["“]([^"“”]{4,})["”]', str(ten or "")) if x.strip()]
	return next((b for b in bai or [] if any(t in _chu(b.get("chu")) for t in tim)), None)


def vua_co_bai(y, bai, bay_gio):
	"""THUẦN: món của đề xuất này vừa có bài khác, không tính bài viết ra từ chính đề xuất."""
	moc = str(bay_gio - timedelta(days=NGAY_NGHI_MON - 1))[:10]
	return bool(bai_cua_mon(y.get("ten"), [b for b in bai or [] if b.get("y") != y.get("k") and str(b["luc"])[:10] >= moc]))


def chon_mon(mon, bai, bay_gio, den_ngay="", so=SO_Y):
	"""THUẦN: món nên đăng tuần này, tốt nhất trước. mon: [{ma, ten, con, gia, mo_ta}]. Bỏ món hết hàng, món
	vừa có bài; món chưa từng có bài đứng trước, rồi tới món còn nhiều. Mùa đã hết hạn nhận đặt thì trống."""
	nay = str(bay_gio)[:10]
	if den_ngay and str(den_ngay)[:10] <= nay:
		return []
	ra = []
	for m in mon or []:
		if int(m.get("con") or 0) <= 0 or not ten_ngan(m.get("ten")):
			continue
		b = bai_cua_mon(m["ten"], bai)
		cach = (datetime.strptime(nay, "%Y-%m-%d") - datetime.strptime(str(b["luc"])[:10], "%Y-%m-%d")).days if b else None
		if cach is not None and cach < NGAY_NGHI_MON:
			continue
		ra.append(dict(m, cach=cach, don=int((b or {}).get("don") or 0)))
	ra.sort(key=lambda m: (m["cach"] is not None, -(m["cach"] or 0), -int(m["con"]), m["ten"]))
	return ra[:so]


def vi_sao(m, den_ngay=""):
	"""THUẦN: lý do bằng số thật của một đề xuất."""
	ra = ["Còn %s phần" % "{:,}".format(int(m["con"])).replace(",", ".")]
	if den_ngay:
		ra.append("nhận đặt tới %s/%s" % (str(den_ngay)[8:10], str(den_ngay)[5:7]))
	ra.append("30 ngày qua chưa có bài nào" if m.get("cach") is None else "bài gần nhất cách đây %s ngày" % m["cach"] + (", ra %s đơn web" % m["don"] if m.get("don") else ""))
	return ", ".join(ra) + "."


def ket_luan(dong):
	"""THUẦN: câu về kênh, từ số các bài đã đăng."""
	from vagabond.kenh_meta import TEN

	k = SO.kenh_manh([d for d in dong or [] if d.get("k") in KENH])
	if not k:
		return "Chưa đủ số để kết luận kênh nào hiệu quả hơn: cần ít nhất %s bài có số ở mỗi kênh trong 30 ngày." % SO.DU_BAI
	return "%s đang có nhiều lượt xem nhất: thường được khoảng %s lượt một bài, tính trên %s bài trong 30 ngày." % (
		TEN[k[0]], "{:,}".format(k[2]).replace(",", "."), k[1])


def y_chinh(m, den_ngay=""):
	"""THUẦN: ý chính điền sẵn cho bài nháp, chỉ gồm dữ kiện đang có trên web."""
	ra = [m["ten"]]
	if m.get("mo_ta"):
		ra.append(" ".join(str(m["mo_ta"]).split())[:600])
	if m.get("gia"):
		ra.append("Giá: %s đ" % "{:,}".format(int(m["gia"])).replace(",", "."))
	if den_ngay:
		ra.append("Nhận đặt tới hết %s/%s" % (str(den_ngay)[8:10], str(den_ngay)[5:7]))
	return "\n".join(ra)


def lap(tuan, mon, bai, vang, bai_khac, dong_so, bay_gio, den_ngay=""):
	"""THUẦN: cả đề xuất của tuần. Giờ đăng không trùng bài đã lên lịch và không trùng nhau."""
	from vagabond.bai_dang import gio_de_xuat

	goc, da, ra = datetime.strptime(tuan, "%Y-%m-%d"), list(bai_khac or []), []
	for i, m in enumerate(chon_mon(mon, bai, bay_gio, den_ngay)):
		hen = gio_de_xuat(vang, list(KENH), da, max(bay_gio, goc + timedelta(days=THU_DANG[i % len(THU_DANG)])))
		if den_ngay and hen[:10] >= str(den_ngay)[:10]:
			hen = ""  # đăng đúng ngày hết hạn đặt thì khách không kịp, để người soạn tự chọn giờ
		if hen:
			da.append({"name": m["ma"], "tieu_de": m["ten"], "luc": datetime.strptime(hen, "%Y-%m-%d %H:%M"), "kenh": list(KENH)})
		ra.append({"k": khoa(tuan, m["ma"]), "ten": m["ten"], "anh": m.get("anh") or "", "mo": vi_sao(m, den_ngay), "hen": hen, "kenh": list(KENH), "y_chinh": y_chinh(m, den_ngay)})
	return {"tuan": tuan, "ket_luan": ket_luan(dong_so), "y": ra}


# ------------------------------------------------------------ chạm hệ


def doc():
	"""Đề xuất đang lưu, trống khi chưa có. Đọc thẳng bảng, không qua bộ nhớ đệm."""
	r = frappe.db.sql("select value from `tabSingles` where doctype=%s and field=%s", (CAI_DAT, O_TUAN))
	try:
		d = json.loads((r and r[0][0]) or "{}")
	except ValueError:
		d = {}
	return d if isinstance(d, dict) else {}


def _mon_mua():
	"""(món, ngày cuối nhận đặt) của mùa đang bán trên web."""
	from vagabond import in_san_web, mua_vu

	d = mua_vu.hang_theo_mua() or {}
	ra = []
	for g in in_san_web.nhom_mua(d) if d.get("co") else []:
		sizes = g.get("sizes") or []
		gia = [s["gia"] for s in sizes if s.get("gia")]
		if sizes:
			ra.append({"ma": str(g.get("khoa") or sizes[0]["ma"]), "ten": g.get("ten") or "", "anh": g.get("anh") or "", "mo_ta": g.get("mo_ta") or "",
				"con": sum(int(s.get("con") or 0) for s in sizes), "gia": min(gia) if gia else 0})
	return ra, d.get("den_ngay") or ""


def _bai_gan(bay_gio, chi=None):
	"""Bài 30 ngày qua và bài đang chờ, đã hẹn của The Vagabond, mới trước, kèm số đơn web của bài. chi: chỉ những bài này (ca bench)."""
	from vagabond import bai_dang as bd

	ds = frappe.db.sql("""select b.name, b.tieu_de, b.y_chinh, b.chu_de, b.y_tuong, coalesce(b.hen_luc, b.duyet_luc, b.creation) luc,
			(select sum(k.so_don) from `tab%s` k where k.parent = b.name) don
		from `tab%s` b where b.trang_thai != %%s and coalesce(b.hen_luc, b.duyet_luc, b.creation) >= %%s%s order by luc desc""" % (bd.DT_KENH, bd.DT, "" if chi is None else " and b.name in %s"),
		(bd.TT_HUY, bay_gio - timedelta(days=SO.SO_NGAY)) + (() if chi is None else (tuple(chi) or ("",),)), as_dict=True)
	return [{"chu": "%s\n%s" % (d.tieu_de or "", d.y_chinh or ""), "luc": min(str(d.luc), str(bay_gio)), "don": d.don or 0, "y": d.y_tuong or ""} for d in ds if bd.hieu_chu_de(d.chu_de) == bd.HIEU_VGB]


def _khach_hoi(tuan, bay_gio, bai, da_y, vang, bai_khac):
	"""v1367: ý từ câu khách hỏi trong chat. Hỏng thì None: đề xuất bánh mùa vẫn ra, phần này sáng hôm sau tính lại."""
	from vagabond import khach_hoi

	try:
		return khach_hoi.tinh(tuan, bay_gio, bai, da_y, vang, bai_khac)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "de_xuat_tuan: câu khách hỏi")
		return None


def _da_hen(ds):
	"""THUẦN: đề xuất đã có giờ, cùng khuôn với bài đã lên lịch, để lượt xếp sau tránh ra."""
	return [{"name": y["k"], "tieu_de": y["ten"], "luc": datetime.strptime(y["hen"], "%Y-%m-%d %H:%M"), "kenh": y["kenh"]} for y in ds or [] if y.get("hen")]


def chay():
	"""Lịch mỗi sáng: tuần này chưa có đề xuất thì lập (sáng thứ Hai, hay hôm sau nếu thứ Hai lỡ), rồi báo một chuông."""
	from vagabond import bai_dang as bd, thong_bao

	bay_gio = frappe.utils.now_datetime()
	tuan, cu = thu_hai(bay_gio), doc()
	moi = cu.get("tuan") != tuan
	if not moi and cu.get("hoi") is not None:
		return {"bo": 1}
	bai, vang, khac = _bai_gan(bay_gio), bd.gio_vang(), bd._bai_khac("", bay_gio, bay_gio + timedelta(days=21))
	if moi:
		mon, den = _mon_mua()
		d = lap(tuan, mon, bai, vang, khac, SO.dong_da_do(), bay_gio, den)
	else:
		d = cu  # tuần này đã lập trước khi có phần khách hỏi, hoặc phần đó lần trước hỏng: chỉ tính thêm phần đó
	d["hoi"] = _khach_hoi(tuan, bay_gio, bai, d["y"], vang, khac + _da_hen(d["y"]))
	frappe.db.set_single_value(CAI_DAT, O_TUAN, json.dumps(d, ensure_ascii=False), update_modified=False)
	frappe.db.commit()
	hoi = d["hoi"] or []
	ten = ([ten_ngan(y["ten"]) for y in d["y"]] if moi else []) + [y["mon"] or y["ten"] for y in hoi]
	if ten:
		thong_bao.bao_cho_vai(("Marketing",), "Tuần này nên đăng", "%s bài: %s" % (len(ten), ", ".join(ten)),
			"/bep/ke-hoach-marketing", "mkt-tuan-" + tuan + ("" if moi else "-hoi"))
	return {"y": len(d["y"]), "hoi": len(hoi)}


def cho_man():
	"""Phần đầu mục Ý tưởng. Đề xuất tuần cũ thì không hiện, món đã có người viết bài trong tuần thì rút xuống."""
	d, bay_gio = doc(), frappe.utils.now_datetime()
	if d.get("tuan") != thu_hai(bay_gio):
		return {"ket_luan": "", "y": [], "hoi": []}
	from vagabond import khach_hoi

	bai = _bai_gan(bay_gio) if d.get("y") or d.get("hoi") else []
	hoi = khach_hoi.con_ban(d.get("hoi") or [])
	return {"ket_luan": d.get("ket_luan") or "", "y": [{o: y.get(o) for o in ("k", "ten", "anh", "mo", "hen", "kenh")} for y in d.get("y") or [] if not vua_co_bai(y, bai, bay_gio)],
		"hoi": [{o: y.get(o) for o in ("k", "loai", "ten", "anh", "mo", "cach", "hen")} for y in hoi if khach_hoi.con_hien(y, bai, bay_gio)]}


def viet(k):
	"""Bài nháp của một đề xuất: cả phòng Marketing chung một bài, bấm lại thì mở đúng bài đó. None: không phải đề xuất tuần."""
	from vagabond import bai_dang as bd

	d = doc()
	y = next((x for x in (d.get("y") or []) + (d.get("hoi") or []) if x.get("k") == k), None)
	if not y:
		return None
	if not frappe.db.sql("select get_lock(%s, 10)", "vgb_" + k)[0][0]:
		frappe.throw("Có người đang mở đề xuất này. Thử lại sau vài giây.")
	try:
		co = frappe.db.sql("select name from `tab%s` where y_tuong=%%s and trang_thai != %%s order by creation limit 1 for update" % bd.DT, (k, bd.TT_HUY))
		if co:
			return {"bai": co[0][0], "da_co": 1}
		hen = y.get("hen") or ""
		if hen and hen <= str(frappe.utils.now_datetime())[:16]:
			hen = ""
		bai = bd.tao(hen_luc=hen or None)["bai"]
		bai = bd.luu(bai["name"], bai["ban_luu"], {"y_chinh": y["y_chinh"], "tieu_de": y["ten"], "kenh_chon": y["kenh"]})["bai"]
		frappe.db.set_value(bd.DT, bai["name"], "y_tuong", k, update_modified=False)
		frappe.db.commit()  # nhả khoá sau khi đã chốt, người bấm sau thấy đúng bài này
		return {"bai": bai["name"], "da_co": 0}
	finally:
		frappe.db.sql("select release_lock(%s)", "vgb_" + k)
