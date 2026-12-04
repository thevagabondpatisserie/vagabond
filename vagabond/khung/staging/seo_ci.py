"""v716: chuẩn bị site preview của CI cho bộ tự kiểm SEO và IndexNow. Chỉ chạy trên bench CI
dùng một lần. Đặt khoá IndexNow giả, bật IndexNow, rồi gửi thử toàn bộ sơ đồ trang: site thử
KHÔNG gửi ra ngoài, chỉ in log "chạy thử" kèm danh sách URL sẽ gửi (lưu thành bằng chứng)."""
import os
from pathlib import Path

KHOA_THU = "khoa-thu-ci-0123456789abcdef"


def chay():
    import frappe
    from vagabond import indexnow
    from vagabond.khung.staging.van_don_ci import khoa

    khoa()
    frappe.set_user('Administrator')
    dich = Path(os.environ['VGB_ARTIFACTS'])
    if indexnow.la_site_that():
        raise RuntimeError('Site CI bị coi là site thật, IndexNow sẽ gửi ra ngoài.')
    frappe.db.set_single_value('Vagabond Settings', 'indexnow_khoa', KHOA_THU)
    frappe.db.set_single_value('Vagabond Settings', 'indexnow_bat', 1)
    # Preview phát trang khách như site thật: trang đặt bánh bản mới, in sẵn nội dung và tên miền chính đều bật
    # (site .localhost vẫn không bao giờ là site thật, xem indexnow.la_site_that).
    for o in ('web_ban_vue', 'web_in_san', 'web_ten_mien_chinh'):
        if frappe.get_meta('Vagabond Settings').has_field(o):
            frappe.db.set_single_value('Vagabond Settings', o, 1)
    frappe.db.commit()
    frappe.clear_cache(doctype='Vagabond Settings')
    # Xếp hàng như khi Marketing đổi Mùa vụ, ưu đãi, vị trí tuyển, rồi chạy đúng nhịp nền 10 phút.
    so = indexnow.bao_doi('mua') + indexnow.bao_doi('uu_dai') + indexnow.bao_doi('tuyen_dung') + indexnow.xep_hang(['/app/vagabond-settings', '/login', '/bep'])
    kq1 = indexnow.gui_hang_cho() or {}
    kq2 = indexnow.gui(indexnow.duong_so_do())
    frappe.db.commit()
    dong = ['IndexNow trên site preview (bench CI), khoá thử ' + KHOA_THU,
        'Đã xếp hàng %d đường (kể cả 3 đường nội bộ cố ý đưa vào để chứng minh bị loại).' % so,
        'Nhịp nền 10 phút: %s URL, kết quả: %s' % (kq1.get('so'), kq1.get('ket_qua')), *['  ' + u for u in kq1.get('urls') or []],
        'Nút Gửi toàn bộ sitemap: %s URL, kết quả: %s' % (kq2.get('so'), kq2.get('ket_qua')), *['  ' + u for u in kq2.get('urls') or []],
        'Dòng Lần gửi gần nhất ở Cài đặt: ' + str(frappe.db.get_single_value('Vagabond Settings', 'indexnow_lan_gui'))]
    (dich / 'indexnow-chay-thu.log').write_text('\n'.join(dong) + '\n')
    (dich / 'indexnow-khoa.txt').write_text(KHOA_THU)
    print('\n'.join(dong))
    if kq1.get('that') or kq2.get('that'):
        raise RuntimeError('Site thử đã gửi thật lên IndexNow.')
    if any(x in u for u in (kq1.get('urls') or []) + (kq2.get('urls') or []) for x in ('/app', '/login', '/bep')):
        raise RuntimeError('URL nội bộ lọt vào danh sách gửi.')
    if not kq2.get('urls'):
        raise RuntimeError('Sơ đồ trang rỗng, không có gì để gửi thử.')


if __name__ == '__main__':
    import frappe
    frappe.init(site='bench-ci.localhost', sites_path=str(Path.cwd()))
    frappe.connect()
    try:
        chay()
    finally:
        frappe.destroy()
