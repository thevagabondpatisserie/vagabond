# -*- coding: utf-8 -*-
import frappe
from frappe.model.document import Document


class VagabondKPIPhieu(Document):
	"""Phiếu KPI và hoa hồng một người một kỳ.

	Mọi luật nghiệp vụ nằm ở `vagabond/kpi.py`, không nằm ở đây. Doctype này
	cố ý mỏng: viết luật ở hai nơi là mở đường cho hai bộ luật lệch nhau, mà
	một trong hai sẽ sai vào một ngày không ai để ý.
	"""

	def validate(self):
		from vagabond import kpi

		if self.flags.vgb_kpi_buoc:
			return
		chan = kpi.ly_do_chan_sua(None if self.is_new() else self.get_doc_before_save(), self)
		if chan:
			frappe.throw(chan, frappe.PermissionError)
