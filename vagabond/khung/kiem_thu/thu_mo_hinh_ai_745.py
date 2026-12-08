# -*- coding: utf-8 -*-
"""v745: tên mô hình AI gom một nguồn, tên đã ngừng tự đổi sang bản thay thế.

08/12/2026 màn Hồ sơ ứng viên báo "Không có mô hình tên claude-sonnet-4-5":
Anthropic ngừng Claude Sonnet 4.5 từ 30/11/2026. Tên đó là mặc định trong
tro_ly.py nên trợ lý, đọc hồ sơ tuyển dụng, AI soạn chữ bài đăng và trợ lý soạn
câu trả lời khách cùng hỏng. Đời mô hình mới còn trả 400 nếu gửi temperature
khác mặc định, nên đổi tên thôi chưa đủ.

Các ca dưới nạp THẬT tro_ly.py và tuyen_dung_ai.py với requests giả, rồi gọi
đúng hàm gọi mô hình, đọc thân yêu cầu đã gửi đi.
"""

import importlib.util
import json
import os
import re
import sys
import types

from vagabond import mo_hinh_ai
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_tro_ly import GOI
from vagabond.khung.kiem_thu.thu_tro_ly_cho_556 import _nap as _nap_tro_ly

CU = "claude-sonnet-4-5"


class _R:
	status_code = 200

	def __init__(self, goi):
		self._goi = goi

	def json(self):
		return self._goi


def _bat(goi):
	"""requests.post giả: ghi lại thân yêu cầu, trả câu trả lời cho trước."""
	da = {}

	def post(*a, **k):
		da["than"] = json.loads(k.get("data") or "{}")
		return _R(goi)
	return da, post


TRA_LOI = {"content": [{"type": "thinking", "thinking": ""}, {"type": "text", "text": "Câu trả lời"}],
	"stop_reason": "end_turn"}


@ca("v745: mô hình mặc định không nằm trong danh sách đã ngừng")
def _mac_dinh_con_song():
	la("mặc định là Sonnet 5.5", mo_hinh_ai.MO_HINH_MAC_DINH, "claude-sonnet-5-5")
	dung("mặc định không bị ngừng", mo_hinh_ai.MO_HINH_MAC_DINH not in mo_hinh_ai.DA_NGUNG)
	dung("mọi bản thay thế đều còn phục vụ", all(v not in mo_hinh_ai.DA_NGUNG for v in mo_hinh_ai.DA_NGUNG.values()))
	for trong in (None, "", "   "):
		la("ô trống %r dùng mặc định" % (trong,), mo_hinh_ai.chon_mo_hinh(trong), mo_hinh_ai.MO_HINH_MAC_DINH)


@ca("v745: ô Mô hình điền tên đã ngừng thì tự đổi sang bản thay thế, tên khác giữ nguyên")
def _ten_ngung_tu_doi():
	la("Sonnet 4.5", mo_hinh_ai.chon_mo_hinh(CU), "claude-sonnet-5-5")
	la("Sonnet 4.5 có ngày", mo_hinh_ai.chon_mo_hinh(" claude-sonnet-4-5-20250929 "), "claude-sonnet-5-5")
	la("Opus 4.1", mo_hinh_ai.chon_mo_hinh("claude-opus-4-1"), "claude-opus-5-5")
	la("Haiku 3", mo_hinh_ai.chon_mo_hinh("claude-3-haiku-20240307"), "claude-haiku-5-5")
	la("tên còn phục vụ giữ nguyên", mo_hinh_ai.chon_mo_hinh("claude-opus-5-5"), "claude-opus-5-5")
	la("tên lạ giữ nguyên để báo lỗi đúng tên", mo_hinh_ai.chon_mo_hinh("mo-hinh-gia"), "mo-hinh-gia")


@ca("v745: đời mới không gửi temperature, có mức suy nghĩ và chừa chỗ cho suy nghĩ")
def _than_doi_moi():
	for m in ("claude-sonnet-5-5", "claude-opus-5-5", "claude-haiku-5-5", "claude-opus-4-8"):
		t = mo_hinh_ai.than_yeu_cau(m, "luật", "hỏi", 900, 0)
		dung("%s: không có temperature" % m, "temperature" not in t)
		la("%s: mức suy nghĩ thấp" % m, (t.get("output_config") or {}).get("effort"), "low")
		dung("%s: max_tokens chừa chỗ suy nghĩ" % m, t["max_tokens"] > 900)
		la("%s: đúng tên mô hình" % m, t["model"], m)


@ca("v745: đời cũ còn phục vụ giữ temperature, không gửi effort")
def _than_doi_cu():
	for m in ("claude-haiku-4-5", "claude-haiku-4-5-20251001", "claude-sonnet-4-6"):
		t = mo_hinh_ai.than_yeu_cau(m, "luật", "hỏi", 900, 0)
		la("%s: giữ temperature 0" % m, t.get("temperature"), 0)
		dung("%s: không gửi effort" % m, "output_config" not in t)
		la("%s: max_tokens nguyên" % m, t["max_tokens"], 900)


@ca("v745: đọc câu trả lời bỏ khối suy nghĩ, chỉ ghép khối chữ")
def _doc_chu():
	la("bỏ khối suy nghĩ", mo_hinh_ai.doc_chu(TRA_LOI), "Câu trả lời")
	la("câu trả lời rỗng", mo_hinh_ai.doc_chu({}), "")
	la("None", mo_hinh_ai.doc_chu(None), "")


@ca("v745: trợ lý hướng dẫn gọi đúng mô hình mới khi ô Mô hình trống hoặc còn tên cũ")
def _tro_ly_that():
	for o in ("", CU):
		da, post = _bat(TRA_LOI)
		m, _ = _nap_tro_ly(post)
		tra_loi, mh = m._goi_mo_hinh({"tro_ly_mo_hinh": o}, "Quy trình hoàn tiền?", "tư liệu", None)
		la("ô %r: tên gửi đi" % o, da["than"].get("model"), "claude-sonnet-5-5")
		la("ô %r: tên ghi nhật ký" % o, mh, "claude-sonnet-5-5")
		dung("ô %r: không gửi temperature" % o, "temperature" not in da["than"])
		la("ô %r: câu trả lời đi qua" % o, tra_loi, "Câu trả lời")


def _nap_tuyen_dung(post):
	rq = types.ModuleType("requests")
	rq.post = post
	cu = sys.modules.get("requests")
	sys.modules["requests"] = rq
	try:
		sp = importlib.util.spec_from_file_location("tuyen_dung_ai_thu_745", os.path.join(GOI, "tuyen_dung_ai.py"))
		m = importlib.util.module_from_spec(sp)
		sp.loader.exec_module(m)
	finally:
		if cu is None:
			sys.modules.pop("requests", None)
		else:
			sys.modules["requests"] = cu
	return m


@ca("v745: đọc hồ sơ tuyển dụng gửi thân yêu cầu đời mới, đọc được câu trả lời có khối suy nghĩ")
def _tuyen_dung_that():
	da, post = _bat(TRA_LOI)
	m = _nap_tuyen_dung(post)
	khoi = {"type": "document", "source": {"type": "base64", "media_type": "application/pdf", "data": "JVBERi0="}}
	ra = m._goi("khoa-gia", mo_hinh_ai.chon_mo_hinh(CU), "hệ", "hỏi", khoi)
	la("tên gửi đi", da["than"].get("model"), "claude-sonnet-5-5")
	dung("không gửi temperature", "temperature" not in da["than"])
	la("khối CV đứng trước câu hỏi", da["than"]["messages"][0]["content"][0]["type"], "document")
	la("đọc được chữ", ra, "Câu trả lời")


@ca("v745: không còn chỗ gọi Anthropic nào tự đặt tên mô hình hay temperature ngoài mo_hinh_ai.py")
def _mot_nguon():
	ten = re.compile(r"[\"']claude-(sonnet|opus|haiku|fable|mythos|3)[-\w]*[\"']")
	nhiet = re.compile(r"[\"']temperature[\"']")
	tu_doc = re.compile(r"\bor\s+[\w.]*MO_HINH_MAC_DINH")
	sai = []
	for goc, _thu, tep in os.walk(GOI):
		if os.sep + "khung" in goc or os.sep + "public" in goc or "node_modules" in goc:
			continue
		for t in tep:
			if not t.endswith(".py") or t == "mo_hinh_ai.py":
				continue
			p = os.path.join(goc, t)
			with open(p, encoding="utf-8") as f:
				noi = f.read()
			# Chỉ tệp gọi Anthropic hoặc đọc ô Mô hình; dịch Gemini (dich.py) có
			# temperature riêng của Google, không thuộc nguồn này.
			if "anthropic" not in noi and "tro_ly_mo_hinh" not in noi:
				continue
			for i, dong in enumerate(noi.splitlines(), 1):
				if ten.search(dong) or nhiet.search(dong) or tu_doc.search(dong):
					sai.append("%s:%d" % (os.path.relpath(p, GOI), i))
	la("chỗ tự đặt", sai, [])
