"""v728: một bài Blog của web khách. Soạn ở Biên tập web, thẻ Blog (vagabond/blog.py)."""
from frappe.model.document import Document


class VagabondBaiBlog(Document):
	def on_update(self):
		from vagabond import blog

		blog.khi_doi(self)

	def on_trash(self):
		from vagabond import blog

		blog.khi_doi(self)
