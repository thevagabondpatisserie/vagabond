"""v917 Vagabond Atelier App AI tự do (#825 đợt 2): ca TÍCH HỢP trên ERPNext thật.

Dữ liệu GIẢ của ca: mặt hàng thử, nhà cung cấp thử, ba tài khoản thử (hai Thu mua cùng bộ phận
giả, một Kho). Cài đặt Atelier là bản RIÊNG (singles_rieng). Lời gọi AI là hàm giả truyền vào
chay_nen (goi_ai), không gọi mạng; xếp việc nền bị chặn bằng patch. Lịch chỉ quét app của ca
(ds_app, luật #592). Mọi thứ lùi về điểm lưu của nen.py.

Chứng minh theo hướng anh Việt duyệt 19/12/2026 (docs/atelier/de-xuat-app-ai-tu-do.md):
  - câu tự do không đòi mặt hàng, lưu App AI, Desk ghi tay bị chặn;
  - lượt web chỉ có lời dặn và công cụ tìm, lượt nội bộ không có công cụ tìm, công cụ đọc theo
    quyền NGƯỜI CHẠY; link kết quả chỉ từ trang công cụ tìm trả về;
  - tiền giữ trước mỗi lần gọi dưới khoá tháng, trần app và trần tiệm, quyết toán bằng usage,
    thiếu usage thì giữ nguyên khoản đã giữ;
  - chia sẻ chỉ chia sẻ cách làm: đồng nghiệp chạy bằng quyền mình, kết quả chỉ người chạy xem;
  - lịch: mỗi kỳ một lần, chạy bằng quyền chủ app; app thật giữ nguyên.
"""
import json
from unittest import mock

import frappe

from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that.nen import ca, dung, la
from vagabond.khung.kiem_that.thu_atelier_889 import _La, _bao_gia, _loi, _mon, _ncc, _nguoi


def _tra_loi(chu, tim=0, khoi=None, dung_lai="end_turn", usage=True):
	j = {"content": (khoi or []) + [{"type": "text", "text": chu}], "stop_reason": dung_lai}
	if usage:
		j["usage"] = {"input_tokens": 1000, "output_tokens": 500, "server_tool_use": {"web_search_requests": tim}}
	return j


class _AiGia(object):
	"""AI giả: lượt có công cụ tìm web trả ghi chép (một link thật của lượt tìm, một link bịa);
	lượt nội bộ gọi công cụ một lần rồi trả kết quả có cả link đúng lẫn link bịa."""

	def __init__(self, h, usage=True):
		self.h, self.usage, self.than = h, usage, []

	def __call__(self, than):
		self.than.append(json.loads(json.dumps(than, default=str)))
		cc = [t.get("name") or t.get("type") for t in than.get("tools") or []]
		if "web_search" in cc:
			khoi = [{"type": "web_search_tool_result", "tool_use_id": "s1", "content": [{"type": "web_search_result", "url": "https://mua-%s.example.vn/dau" % self.h}]}]
			return _tra_loi(json.dumps({"ghi_chep": [{"chu": "Dâu tây giả chính vụ tháng 12", "nguon": "https://mua-%s.example.vn/dau" % self.h},
				{"chu": "Bịa", "nguon": "https://bia.example.vn/"}]}), tim=2, khoi=khoi, usage=self.usage), than["model"]
		tin = than["messages"]
		if len(tin) == 1 and "doc_ncc" in cc:
			return {"content": [{"type": "tool_use", "id": "t1", "name": "doc_ncc", "input": {"tim": "kiểm 917"}},
				{"type": "tool_use", "id": "t2", "name": "doc_bao_gia", "input": {"ma": "X"}}], "stop_reason": "tool_use",
				"usage": {"input_tokens": 800, "output_tokens": 100}}, than["model"]
		return _tra_loi(json.dumps({"tom_tat": "Có nguồn dâu tây giả", "muc": [{"tieu_de": "Nguồn", "dong": [
			{"ten": "Dâu giả", "nguon": "https://mua-%s.example.vn/dau" % self.h}, {"ten": "Bịa", "nguon": "https://bia.example.vn/"}]}],
			"viec_de_xuat": ["Xin báo giá"]}), usage=self.usage), than["model"]


def _xep_gia(xep):
	return mock.patch.object(frappe, "enqueue", lambda *a, **k: xep.append(k))


def _chung():
	"""Patch chung của ca: không cần khoá AI thật, mô hình cố định, và THÁNG RIÊNG của ca (luật cách ly
	khoá tháng bằng hậu tố riêng): dòng khoá tháng và tiền đã dùng chỉ là của ca, không chạm tháng thật."""
	from vagabond import atelier_ai as aa
	duoi = "-k917" + frappe.generate_hash(length=6)
	thang_cu = aa.ai.thang_cua
	return [mock.patch.object(aa, "_can_khoa_ai", lambda: None), mock.patch.object(aa, "_mo_hinh", lambda: "claude-sonnet-5-5"),
		mock.patch.object(aa.ai, "thang_cua", lambda luc: thang_cu(luc) + duoi)]


@ca("v917 bench: câu tự do thành App AI không đòi mặt hàng; chạy hai lượt tách web và nội bộ, công cụ theo quyền người chạy, link chỉ từ trang đã tìm, tiền giữ rồi quyết toán")
def _luong():
	from vagabond import atelier as at
	from vagabond import atelier_ai as aa

	that_app, that_lan = frappe.db.count(at.DT_APP), frappe.db.count(aa.DT_LAN)
	h = frappe.generate_hash(length=6)
	_mon(h)
	ncc = _ncc("917" + h)
	frappe.db.set_value("Supplier", ncc, "supplier_name", "Nhà cung cấp kiểm 917 " + h)
	tm = _nguoi("kiem-917-tm@example.invalid", ["Purchase User"])
	kho = _nguoi("kiem-917-kho@example.invalid", ["Stock User"])
	xep = []
	p = _chung()
	with _La(tm), p[0], p[1], p[2], _xep_gia(xep):
		r = at.xem_truoc(cau="Tìm trên internet nguồn trái cây tươi theo mùa giả %s" % h)
		la("câu tự do: chuyển App AI, không hỏi mặt hàng", list(r), ["app_ai"])
		x = aa.xem_truoc(cau=r["app_ai"]["cau"])
		la("cấu hình đề xuất bật tìm web, không lỗi", (x["hoi_lai"], "web" in x["cau_hinh"]["cong_cu"]), ([], True))
		ch = dict(x["cau_hinh"], cong_cu=["ncc", "bao_gia", "web"])
		m = aa.luu(cau_hinh=frappe.as_json(ch), cau_goc=r["app_ai"]["cau"])
		app = m["name"]
		la("lưu App AI: loại, lịch bấm nút, không có giờ chạy kế", (frappe.db.get_value(at.DT_APP, app, "loai"), m["chay_tiep"]), ("app_ai", ""))
		dung("app so giá cũ không sửa được App AI", isinstance(_loi(at.luu, cau_hinh=frappe.as_json(ch), name=app), frappe.ValidationError))
		c1 = aa.chay(app)
		c2 = aa.chay(app)
		la("bấm Chạy ngay hai lần: một lần chạy, một việc nền", (c2["lan"], c2["da_co"], len(xep), xep[0]["lan"]), (c1["lan"], True, 1, c1["lan"]))
	gia = _AiGia(h)
	with p[0], p[1], p[2]:
		la("việc nền chạy xong", aa.chay_nen(c1["lan"], goi_ai=gia), "xong")
	web = [t for t in gia.than if any(c.get("name") == "web_search" for c in t.get("tools") or [])]
	noi = [t for t in gia.than if t not in web]
	la("lượt web: một lần, chỉ công cụ tìm, câu chỉ có lời dặn", (len(web), [c["name"] for c in web[0]["tools"]],
		web[0]["messages"][0]["content"].startswith("Lời dặn của nhân viên:")), (1, ["web_search"], True))
	dung("lượt web không có số hay tên nhà cung cấp của tiệm", "kiểm 917" not in json.dumps(web, ensure_ascii=False))
	la("lượt nội bộ: hai lần, không công cụ tìm web", (len(noi), sorted({c.get("name") for t in noi for c in t.get("tools") or []})),
		(2, ["doc_bao_gia", "doc_ncc"]))
	tra = noi[1]["messages"][-1]["content"]
	la("công cụ đọc bằng quyền người chạy: thấy nhà cung cấp của ca; mã mặt hàng sai thì báo", ("Nhà cung cấp kiểm 917 " + h in tra[0]["content"],
		"Không có mặt hàng" in tra[1]["content"]), (True, True))
	dung("ghi chép web chỉ còn link đã tìm", "bia.example.vn" not in json.dumps(noi[0]["messages"]))
	with _La(tm):
		m = aa.mo_app(app)
	kq = m["moi"]["ket_qua"]
	la("kết quả: link đúng giữ, link bịa bỏ", [d["nguon"] for d in kq["muc"][0]["dong"]], ["https://mua-%s.example.vn/dau" % h, ""])
	lan = frappe.get_doc(aa.DT_LAN, c1["lan"])
	la("quyết toán theo usage, khoản giữ trả về", (lan.trang_thai, lan.giu, lan.giu_tt, lan.tien_that > 0, lan.da_xem), ("Xong", 0, "", True, 1))
	with _La(kho):
		dung("Kho không cùng bộ phận, app chưa chia sẻ: không mở được", isinstance(_loi(aa.mo_app, app), frappe.PermissionError))
		dung("Kho không đọc lần chạy của người khác", isinstance(_loi(aa.lan_chay, c1["lan"]), frappe.PermissionError))
		try:
			thay = frappe.get_list(aa.DT_LAN, filters={"name": c1["lan"]}, pluck="name")
		except frappe.PermissionError:
			frappe.clear_messages()
			thay = []
		la("Kho không thấy lần chạy qua Desk", thay, [])
	loi = _loi(frappe.get_doc({"doctype": aa.DT_LAN, "app": app, "nguoi": kho, "thang": "2026-12"}).insert, ignore_permissions=True)
	dung("Desk ghi tay lần chạy bị chặn", isinstance(loi, frappe.ValidationError))
	la("app thật, lần chạy thật giữ nguyên", (frappe.db.count(at.DT_APP, {"name": ["!=", app]}), frappe.db.count(aa.DT_LAN, {"app": ["!=", app]})),
		(that_app, that_lan))


@ca("v917 bench: trần tiền app và tiệm chặn TRƯỚC lần gọi, khoản đã gửi không tự hoàn, thiếu usage thì giữ nguyên khoản đã giữ; tắt app thì việc nền dừng")
def _tien():
	from vagabond import atelier as at
	from vagabond import atelier_ai as aa
	from vagabond import atelier_ai_thuan as ai

	from frappe.utils import now_datetime

	h = frappe.generate_hash(length=6)
	thang_that = ai.thang_cua(now_datetime())
	goc_that = (frappe.db.exists(aa.DT_THANG, thang_that), frappe.db.count(aa.DT_LAN, {"thang": thang_that}))
	tm = _nguoi("kiem-917-tm@example.invalid", ["Purchase User"])
	xep = []
	p = _chung()
	ch = {"ten": "App tiền %s" % h, "loi_dan": "Đọc danh mục nhà cung cấp", "cong_cu": ["ncc"], "lich": "tay"}
	with _La(tm), p[0], p[1], p[2], _xep_gia(xep):
		app = aa.luu(cau_hinh=frappe.as_json(ch))["name"]
		l1 = aa.chay(app)["lan"]
	gia = _AiGia(h, usage=False)
	with p[0], p[1], p[2]:
		la("không usage vẫn xong", aa.chay_nen(l1, goi_ai=gia), "xong")
	lan = frappe.get_doc(aa.DT_LAN, l1)
	from vagabond import chi_phi_ai_thuan as cp
	mot = ai.vnd(ai.usd_toi_da(cp.gia_cua("claude-sonnet-5-5"), ai.so_byte(gia.than[0]), gia.than[0]["max_tokens"], 0))
	dung("thiếu usage: tiền thật bằng khoản đã giữ (không tính 0)", lan.tien_that >= mot > 0)
	thang = lan.thang
	da = aa._da_dung(thang, app=app)
	frappe.db.set_single_value(at.DT_CD, "tran_app_ai", int(da) + 1)
	with _La(tm), p[0], p[1], p[2], _xep_gia(xep):
		l2 = aa.chay(app)["lan"]
	n_goi = len(gia.than)
	dung("lần đầu có gọi AI thật (bước công cụ rồi trả lời)", n_goi >= 2)
	with p[0], p[1], p[2]:
		la("trần app không đủ cho lần gọi: dừng trước khi gọi", (aa.chay_nen(l2, goi_ai=gia), len(gia.than)), ("dung", n_goi))
	r2 = frappe.get_doc(aa.DT_LAN, l2)
	la("lần chạy tạm dừng có câu báo trần app, không giữ tiền", (r2.trang_thai, "App này" in r2.loi, r2.giu), ("Tạm dừng", True, 0))
	frappe.db.set_single_value(at.DT_CD, "tran_app_ai", None)
	frappe.db.set_single_value(at.DT_CD, "tran_tiem_ai", 0)
	with _La(tm), p[0], p[1], p[2], _xep_gia(xep):
		l3 = aa.chay(app)["lan"]
	with p[0], p[1], p[2]:
		aa.chay_nen(l3, goi_ai=gia)
	la("trần tiệm 0 (người chọn) chặn hẳn, không bị coi là ô trống", "Cả tiệm" in (frappe.db.get_value(aa.DT_LAN, l3, "loi") or ""), True)
	frappe.db.set_single_value(at.DT_CD, "tran_tiem_ai", None)
	# Khoản đã gửi (gọi mạng rồi mất kết quả) không tự hoàn; khoản chưa gửi của lượt chết thì hết hạn sau 10 phút.
	frappe.db.set_value(aa.DT_LAN, l3, {"giu": 1234, "giu_tt": ai.GIU_DA, "giu_luc": "2000-01-01 00:00:00"}, update_modified=False)
	la("khoản đã gửi cũ vẫn tính", aa._da_dung(thang, app=app) - da, 1234.0)
	frappe.db.set_value(aa.DT_LAN, l3, {"giu_tt": ai.GIU_CHUA}, update_modified=False)
	la("khoản chưa gửi quá hạn không tính", aa._da_dung(thang, app=app), da)

	def gia_loi(than):
		raise RuntimeError("Mạng giả đứt")

	with _La(tm), p[0], p[1], p[2], _xep_gia(xep):
		l4 = aa.chay(app)["lan"]
	with p[0], p[1], p[2]:
		la("gọi mạng lỗi: lần chạy Lỗi", aa.chay_nen(l4, goi_ai=gia_loi), "loi")
	r4 = frappe.get_doc(aa.DT_LAN, l4)
	la("đã gửi rồi lỗi: khoản giữ vẫn đứng, đánh dấu đã gửi", (r4.trang_thai, r4.giu > 0, r4.giu_tt), ("Lỗi", True, ai.GIU_DA))
	with _La(tm), p[0], p[1], p[2], _xep_gia(xep):
		l5 = aa.chay(app)["lan"]
		at.tat(app)
	with p[0], p[1], p[2]:
		la("tắt app sau khi xếp: việc nền dừng, không gọi AI", (aa.chay_nen(l5, goi_ai=gia), len(gia.than)), ("dung", n_goi))
	dung("ca dùng tháng riêng", lan.thang != thang_that and lan.thang.startswith(thang_that))
	la("tháng thật: dòng khoá và lần chạy giữ nguyên", (frappe.db.exists(aa.DT_THANG, thang_that),
		frappe.db.count(aa.DT_LAN, {"thang": thang_that})), goc_that)


@ca("v917 bench: công cụ báo giá chỉ đưa báo giá người chạy được xem; trần ngày chặn tại máy chủ thì trả khoản giữ; mở app thì hết nhãn Có kết quả mới dù có nhiều lần chưa xem")
def _quyen_hoan_xem():
	from vagabond import atelier as at
	from vagabond import atelier_ai as aa
	from vagabond import mo_hinh_ai

	h = frappe.generate_hash(length=6)
	ma = _mon("917" + h)
	a, b = _ncc("917a" + h), _ncc("917b" + h)
	_bao_gia(a, ma, 200000)
	_bao_gia(b, ma, 180000)
	tm = _nguoi("kiem-917-tm3@example.invalid", ["Purchase User"])
	up = frappe.get_doc({"doctype": "User Permission", "user": tm, "allow": "Supplier", "for_value": a, "apply_to_all_doctypes": 1})
	up.insert(ignore_permissions=True)
	nen._DA_TAO.append(("User Permission", up.name))
	ch = {"cong_cu": ["bao_gia"]}
	with _La(tm):
		v = aa._chay_cong_cu("doc_bao_gia", {"ma": ma}, ch, tm)
	ten_a, ten_b = (frappe.db.get_value("Supplier", x, "supplier_name") for x in (a, b))
	la("báo giá: chỉ nhà cung cấp người chạy được xem", sorted(d["ten_ncc"] for d in v["dong"]), [ten_a])
	dung("báo giá ngoài phạm vi không lọt vào kết quả công cụ", ten_b not in json.dumps(v, ensure_ascii=False))

	tm1 = _nguoi("kiem-917-tm@example.invalid", ["Purchase User"])
	xep = []
	p = _chung()
	app_ch = {"ten": "App hoàn %s" % h, "loi_dan": "Đọc nhà cung cấp", "cong_cu": ["ncc"], "lich": "tay"}
	with _La(tm1), p[0], p[1], p[2], _xep_gia(xep):
		app = aa.luu(cau_hinh=frappe.as_json(app_ch))["name"]
		l1 = aa.chay(app)["lan"]
	vuot = mo_hinh_ai.TraLoiVuotTran("Hôm nay đã chạm trần chi AI giả.")
	with p[0], p[1], p[2], mock.patch.object(mo_hinh_ai, "goi", lambda *x, **k: (vuot, "claude-sonnet-5-5")), \
			mock.patch("vagabond.lib.key", lambda doc, f: "khoa-gia-917"):
		la("trần ngày chặn tại máy chủ: lần chạy tạm dừng", aa.chay_nen(l1), "dung")
	r1 = frappe.get_doc(aa.DT_LAN, l1)
	la("chưa gửi đi: khoản giữ trả lại, không tính tiền", (r1.trang_thai, r1.giu, r1.giu_tt, float(r1.tien_that or 0)), ("Tạm dừng", 0, "", 0.0))
	la("tháng của app không bị tính tiền", aa._da_dung(r1.thang, app=app), 0)
	gia = _AiGia(h)
	lan = []
	for _i in range(2):
		with _La(tm1), p[0], p[1], p[2], _xep_gia(xep):
			lan.append(aa.chay(app)["lan"])
		with p[0], p[1], p[2]:
			la("chạy xong", aa.chay_nen(lan[-1], goi_ai=gia), "xong")
	la("hai lần xong chưa xem: có nhãn", at._app_ai_co_ket_qua_moi(tm1, [app]), {app})
	# Hàng đợi chậm 30 phút: lần chạy chưa được máy nhận không bị coi là chết (Codex #881 vòng 2).
	with _La(tm1), p[0], p[1], p[2], _xep_gia(xep):
		l4 = aa.chay(app)["lan"]
	frappe.db.set_value(aa.DT_LAN, l4, "bat_dau", frappe.utils.add_to_date(frappe.utils.now_datetime(), minutes=-30), update_modified=False)
	with _La(tm1):
		la("chờ hàng đợi 30 phút: vẫn Đang chạy", aa.lan_chay(l4)["trang_thai"], "Đang chạy")
	with p[0], p[1], p[2]:
		la("máy nhận muộn vẫn chạy xong", aa.chay_nen(l4, goi_ai=gia), "xong")
		la("việc nền thứ hai cùng lần chạy: bỏ qua", aa.chay_nen(l4, goi_ai=gia), "bo-qua")
	dung("có giờ máy nhận", bool(frappe.db.get_value(aa.DT_LAN, l4, "chay_luc")))
	lan.append(l4)
	with _La(tm1), p[0], p[1], p[2]:
		aa.mo_app(app)
	la("mở app: mọi lần đã xem, hết nhãn", ([frappe.db.get_value(aa.DT_LAN, x, "da_xem") for x in lan], at._app_ai_co_ket_qua_moi(tm1, [app])),
		([1, 1, 1], set()))


@ca("v917 bench: chia sẻ chỉ chia sẻ cách làm (đồng nghiệp chạy bằng quyền mình, kết quả chỉ người chạy xem); lịch mỗi kỳ một lần bằng quyền chủ app")
def _chia_se_lich():
	from datetime import datetime

	from vagabond import atelier as at
	from vagabond import atelier_ai as aa

	h = frappe.generate_hash(length=6)
	tm1 = _nguoi("kiem-917-tm@example.invalid", ["Purchase User"])
	tm2 = _nguoi("kiem-917-tm2@example.invalid", ["Purchase User"])
	bp = {tm1: "BP kiểm 917", tm2: "BP kiểm 917"}
	xep = []
	p = _chung()
	ch = {"ten": "App chia sẻ %s" % h, "loi_dan": "Đọc nhà cung cấp mới", "cong_cu": ["ncc"], "lich": "sang"}
	with mock.patch.object(at, "bo_phan_cua", lambda n: bp.get(n, "")), p[0], p[1], p[2]:
		with _La(tm1), _xep_gia(xep):
			app = aa.luu(cau_hinh=frappe.as_json(ch))["name"]
			dung("lịch mỗi sáng có giờ chạy kế", bool(frappe.db.get_value(at.DT_APP, app, "chay_tiep")))
			at.chia_se(app, 1)
		with _La(tm2), _xep_gia(xep):
			m = aa.mo_app(app)
			la("đồng nghiệp mở: không phải chủ, chưa có lần chạy của mình, không thấy giờ chạy kế", (m["cua_toi"], m["moi"], m["chay_tiep"]), (False, None, ""))
			dung("đồng nghiệp không sửa được", isinstance(_loi(aa.luu, cau_hinh=frappe.as_json(ch), name=app), frappe.PermissionError))
			l2 = aa.chay(app)["lan"]
		la("lần chạy của đồng nghiệp đứng tên đồng nghiệp", frappe.db.get_value(aa.DT_LAN, l2, "nguoi"), tm2)
		gia = _AiGia(h)
		la("đồng nghiệp chạy xong", aa.chay_nen(l2, goi_ai=gia), "xong")
		with _La(tm1):
			la("chủ app không thấy kết quả của đồng nghiệp", aa.mo_app(app)["moi"], None)
			dung("chủ app không đọc lần chạy của đồng nghiệp", isinstance(_loi(aa.lan_chay, l2), frappe.PermissionError))
		with _La(tm2):
			la("đồng nghiệp thấy kết quả của mình", aa.mo_app(app)["moi"]["name"], l2)
		frappe.db.set_value(at.DT_APP, app, "chay_tiep", "2026-12-19 07:00:00", update_modified=False)
		bg = datetime(2026, 12, 19, 7, 47)
		with _xep_gia(xep):
			la("lịch tới hạn: xếp một lần", aa.chay_lich(ds_app=[app], bay_gio=bg), 1)
			frappe.db.set_value(at.DT_APP, app, "chay_tiep", "2026-12-19 07:00:00", update_modified=False)
			la("quét lại cùng kỳ: không xếp thêm", aa.chay_lich(ds_app=[app], bay_gio=bg), 0)
			la("ds_app rỗng: không quét app thật", aa.chay_lich(ds_app=[], bay_gio=bg), 0)
		lich = frappe.get_all(aa.DT_LAN, filters={"app": app, "theo_lich": 1}, fields=["name", "nguoi", "khoa"])
		la("lần chạy theo lịch đứng tên chủ app, khoá kỳ ngày", [(r.nguoi, r.khoa) for r in lich], [(tm1, app + ":2026-12-19")])
		la("giờ chạy kế dời sang sáng mai", str(frappe.db.get_value(at.DT_APP, app, "chay_tiep")), "2026-12-20 07:00:00")
		bp[tm2] = "BP khác"
		with _La(tm2), _xep_gia(xep):
			dung("đổi bộ phận: không chạy được nữa", isinstance(_loi(aa.chay, app), frappe.PermissionError))


nen.cai_dat_rieng_cho_tep(__name__, "Vagabond Atelier Cai Dat")
