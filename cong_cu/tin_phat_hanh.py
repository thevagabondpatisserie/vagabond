# -*- coding: utf-8 -*-
"""In tin phát hành từ MỘT nguồn: mục `## vNNN` của vagabond/so_tay/_phien-ban.md.

Anh Việt 16/12/2026: bảng Bản mới trong app, tin Zalo, Telegram PHÁT HÀNH và
tin "Việc cần làm cho các bộ phận" phải cùng một nội dung, không viết lại hai
lần. App đọc thẳng mục đó (vagabond.phien_ban_app.ban_tin); công cụ này in
cho người soạn bàn giao [ĐÃ DEPLOY]:

    python3 cong_cu/tin_phat_hanh.py v854            một bản
    python3 cong_cu/tin_phat_hanh.py v838 v854       cả đợt gộp (v838 tới v854)

In ra: mảng `features` cho khối telegram-release (tối đa 5 dòng, các dòng Mới
của bản mới nhất trước) và tin việc theo bộ phận để dán Zalo.
"""

import importlib
import json
import os
import sys
import types

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, GOC)
if "frappe" not in sys.modules:
	try:
		importlib.import_module("frappe")
	except ImportError:
		gia = types.ModuleType("frappe")
		gia.whitelist = lambda *a, **k: (lambda f: f)
		sys.modules["frappe"] = gia

p = importlib.import_module("vagabond.phien_ban_app")


def _so(x):
	return int(str(x).lstrip("vV"))


def soan(tu, den, chuoi=None):
	"""THUẦN với chuỗi cho sẵn: (features, tin_viec) cho các bản tu..den (gồm cả hai)."""
	ban = p.doc_ban_tin(chuoi) if chuoi is not None else p.doc_tat_ca()
	ds = p.gop_khoang(ban, tu - 1, den)
	features = [x["chu"] for b in ds for x in b["moi"]][:p.MOI_TOI_DA]
	dong = ["Việc cần làm cho các bộ phận, bản v%d" % den if tu == den else
		"Việc cần làm cho các bộ phận, bản v%d tới v%d" % (tu, den)]
	for n in p.NHOM:
		viec = [x for b in reversed(ds) for x in b["viec"][n]]
		dong.append("")
		dong.append("[%s]" % n)
		if not viec:
			dong.append("- Không có việc.")
		for x in viec:
			dong.append("- %s (Sổ tay: %s)" % (x["chu"], x["muc"]) if x["muc"] else "- " + x["chu"])
	return features, "\n".join(dong)


def main(argv):
	if not argv:
		print(__doc__)
		return 2
	tu = _so(argv[0])
	den = _so(argv[1]) if len(argv) > 1 else tu
	f, t = soan(tu, den)
	print("features cho telegram-release:")
	print(json.dumps(f, ensure_ascii=False))
	print()
	print(t)
	return 0


if __name__ == "__main__":
	sys.exit(main(sys.argv[1:]))
