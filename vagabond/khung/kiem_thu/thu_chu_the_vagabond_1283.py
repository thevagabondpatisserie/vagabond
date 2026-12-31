"""v1283 Khách không còn đọc chữ "tiệm" (anh Việt 27/12, nhắc lại 31/12/2026: "tất cả không dùng chữ tiệm mà dùng The Vagabond").

Quét CẢ tệp mỗi lần chạy, không chỉ dòng mới. Tên loại hình "tiệm bánh ..." được giữ (khách tìm trên Google bằng cụm này).
Mô đun lẫn chữ nội bộ thì chỉ xét câu viết cho khách: có "Quý khách" hoặc mở đầu bằng "Dạ".
"""
import json
import os
import re
import sys

from vagabond.khung.kiem_thu.nen import ca, la

GOC = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, os.path.join(GOC, "cong_cu"))
import chot_chan as CC  # noqa: E402

MAU = re.compile(r"(?i)(?<!\w)tiệm(?!\w)(?!\s+bánh)")
CHO_KHACH = re.compile(r"(?i)quý khách|(?<!\w)dạ(?!\w)")
# Mọi chữ trong các chỗ này là chữ khách (hoặc nhà cung cấp, ứng viên) đọc.
THU_MUC = ("vagabond/templates", "vagabond/trang", "vagabond/www", "vagabond/public/web_vue")
TEP = ("vagabond/theo_doi_giao_thuan.py", "vagabond/don_web.py", "vagabond/dat_ban.py", "vagabond/dat_ban_thu.py",
	"vagabond/tuyen_dung_form.py", "vagabond/trang_don_thuan.py", "vagabond/tin_tu_dong_thuan.py",
	"vagabond/hoi_truoc_giao_thuan.py", "vagabond/llms_web.py", "vagabond/mua_vu_web.py", "vagabond/web_vue.py",
	"vagabond/in_san_web.py", "vagabond/blog.py", "vagabond/public/web_order/chu.js")
# Tệp lẫn chữ cho nhân viên và câu dặn máy: chỉ xét câu viết cho khách.
TEP_LAN = ("vagabond/ban_hang.py", "vagabond/hop_thu_thuan.py", "vagabond/onepay_dat.py", "vagabond/thu_khung.py",
	"vagabond/tang_qua.py", "vagabond/crm.py", "vagabond/public/js/bep/97-hop-thu.js", "vagabond/public/js/bep/57-dat-ban.js")
# Trang và câu nội bộ nằm lẫn trong thư mục trang khách.
BO = ("vagabond/www/bien-tap-web.html",)


def _gop_cau(tep, chu, hien):
	"""Câu viết nối nhiều dòng thì xét cả câu: {dòng: cả câu chứa dòng đó}. JS nối bằng dấu + cuối dòng, Python nối
	bằng chuỗi đứng liền dòng sau (Codex #1335: "Dạ" ở dòng trên, "tiệm" ở dòng dưới)."""
	dong, ra, nhom = chu.split("\n"), {}, []
	for i, d in enumerate(dong, 1):
		nhom.append(i)
		sau = dong[i].strip() if i < len(dong) else ""
		if d.rstrip().endswith("+") or (tep.endswith(".py") and re.match(r"[+%(\s]*[\"']", sau) and re.search(r"[\"'(+]$", d.rstrip())):
			continue
		cau = " ".join(hien.get(k, "") for k in nhom)
		ra.update({k: cau for k in nhom})
		nhom = []
	return ra


def cho_con(tep, chu, lan=False):
	"""[(dòng, chữ)] còn chữ tiệm mà khách đọc. THUẦN."""
	hien = CC.chu_hien(tep, chu)[0]
	cau = _gop_cau(tep, chu, hien) if lan else {}
	return [(d, x.strip()[:80]) for d, x in sorted(hien.items()) if MAU.search(x) and (not lan or CHO_KHACH.search(cau.get(d, x)))]


def _doc(tep):
	with open(os.path.join(GOC, tep), encoding="utf-8") as f:
		return f.read()


def _tep_khach():
	ra = list(TEP)
	for g in THU_MUC:
		for goc, _d, ten in os.walk(os.path.join(GOC, g)):
			ra += [os.path.relpath(os.path.join(goc, t), GOC) for t in ten if t.endswith((".html", ".js", ".py")) and not t.endswith(".min.js")]
	return sorted(set(ra) - set(BO))


@ca("v1283 phép kiểm bắt đúng: chữ tiệm trên trang, trong tin khách; bỏ qua chú thích, tên loại hình tiệm bánh, câu dặn máy")
def _bat():
	la("trang", [d for d, _ in cho_con("vagabond/templates/x.html", "<p>Nhắn tiệm qua Zalo</p>\n<!-- của tiệm -->\n<p>The Vagabond</p>")], [1])
	la("mã js", [d for d, _ in cho_con("vagabond/trang/x.js", "var a = 'Tiệm đã nhận';\n/* tiệm */\nvar b = 'tiệm bánh ngọt Pháp';")], [1])
	la("tin khách", [d for d, _ in cho_con("vagabond/x.py", 'A = "Dạ tiệm gửi ạ"\nB = "Bấm vào mở web của tiệm"\n# tiệm', lan=True)], [1])
	la("câu nối dòng js", [d for d, _ in cho_con("vagabond/x.js", "return 'Dạ The Vagabond gửi ' + x +\n  '\" để tiệm lên đơn giúp ' + x;", lan=True)], [2])
	la("câu nối dòng py", [d for d, _ in cho_con("vagabond/x.py", 'A = ("Quý khách báo lại để "\n\t"tiệm kịp sửa.")', lan=True)], [2])


@ca("v1283 mọi trang, thư, tin gửi khách ghi The Vagabond, không còn chữ tiệm đứng một mình")
def _het():
	tep = _tep_khach()
	la("còn quét đủ trang", [t for t in ("vagabond/templates/theo_doi_giao.html", "vagabond/trang/xhd.js", "vagabond/public/web_vue/banh/app.js") if t not in tep], [])
	con = [(t,) + x for t in tep for x in cho_con(t, _doc(t))]
	con += [(t,) + x for t in TEP_LAN for x in cho_con(t, _doc(t), lan=True)]
	so = json.loads(_doc("vagabond/public/web_order/chu-mac-dinh.json"))
	from vagabond import noi_dung_web
	con += [("nhãn " + k, v["mac_dinh"][:80]) for k, v in dict(noi_dung_web.NHAN, **so).items() if MAU.search(str(v.get("mac_dinh") or ""))]
	la("chỗ còn chữ tiệm", con, [])
