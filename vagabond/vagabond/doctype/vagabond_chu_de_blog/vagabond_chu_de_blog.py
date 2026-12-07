"""v728: một chủ đề của Blog. Soạn ở Biên tập web, thẻ Blog (vagabond/blog.py)."""
from frappe.model.document import Document


class VagabondChuDeBlog(Document):
	def on_update(self):
		from vagabond import blog

		blog.khi_doi(self)

	def on_trash(self):
		from vagabond import blog

		blog.khi_doi(self)
