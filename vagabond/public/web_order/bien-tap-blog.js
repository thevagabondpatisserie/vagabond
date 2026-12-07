/* v728 (anh Việt 07/12/2026): thẻ Blog của Biên tập web. Marketing tự viết, xem thử và đăng bài.

   Ba màn trong thẻ:
   - Danh sách bài: chip trạng thái có đếm (Nháp, Đã đăng, Hẹn giờ), ô tìm, ảnh đại diện từng dòng.
   - Soạn bài: tiêu đề, sapo, chủ đề (ô chọn có tìm), ảnh đại diện kèm alt và chú thích, thân bài theo
     khối (đoạn, H2, H3, ảnh có alt và chú thích, danh sách, trích dẫn, Ý chính), bánh gắn vào bài (ô chọn
     có tìm, chỉ bánh đang có trang /mon), Hỏi đáp, #tag, tiêu đề và mô tả trên Google có đếm ký tự,
     đường link, ngày đăng hoặc hẹn giờ; nút Lưu nháp, Xem thử, Đăng.
   - Chủ đề: tên, đường link, mô tả.

   Thân bài gửi lên dạng KHỐI (JSON), máy chủ kiểm và dựng HTML (blog.chuan_khoi); tệp này không bao
   giờ dựng HTML từ chữ người soạn: mọi chữ đi qua textContent hoặc value. Phép thuần (đếm, lọc, chuẩn
   khối mới, slug) ở đầu tệp; ca node hanh_vi/blog_bt_728.mjs chạy thẳng chúng.
   Khung (api, ô nhập, hộp hỏi, tải ảnh) mượn của bien-tap-moi.js qua tham số ctx. */
(function (toanCuc) {
  'use strict';
  const TT = {nhap: 'Nháp', da_dang: 'Đã đăng', hen_gio: 'Hẹn giờ'};
  const KHOI = [
    {loai: 'doan', ten: 'Đoạn văn'}, {loai: 'h2', ten: 'Tiêu đề mục (H2)'}, {loai: 'h3', ten: 'Tiêu đề nhỏ (H3)'},
    {loai: 'anh', ten: 'Ảnh'}, {loai: 'ds', ten: 'Danh sách'}, {loai: 'trich', ten: 'Trích dẫn'}, {loai: 'y_chinh', ten: 'Ý chính'},
  ];
  const GOI_Y_TD = 60, GOI_Y_MT = 155;

  /* ------------------------------------------------------------ phép thuần */
  function boDau(s) { return String(s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/đ/g, 'd'); }
  /* Cùng luật blog.slug_tu: không dấu, gạch nối, cắt ở ranh giới từ cho vừa 80 ký tự. */
  function slugTu(s) {
    let v = boDau(s).replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
    if (v.length > 80) { const c = v.slice(0, 80); v = c.includes('-') ? c.slice(0, c.lastIndexOf('-')) : c; }
    return v.replace(/^-+|-+$/g, '');
  }
  function demTT(ds) {
    const d = {tat_ca: ds.length, nhap: 0, da_dang: 0, hen_gio: 0};
    ds.forEach(b => { d[b.tt] = (d[b.tt] || 0) + 1; });
    return d;
  }
  function locBai(ds, tt, tim, chuDe) {
    const q = boDau(tim).trim();
    const ten = c => (chuDe.find(x => x.name === c) || {}).ten || '';
    return ds.filter(b => (!tt || b.tt === tt) && (!q || boDau([b.tieu_de, b.slug, ten(b.chu_de), (b.tag || []).map(x => '#' + x).join(' ')].join(' ')).includes(q)));
  }
  function khoiMoi(loai) {
    if (loai === 'anh') return {loai, url: '', alt: '', chu_thich: ''};
    if (loai === 'ds') return {loai, kieu: 'cham', dong: ['']};
    if (loai === 'y_chinh') return {loai, dong: ['']};
    if (loai === 'trich') return {loai, chu: '', nguon: ''};
    return {loai, chu: ''};
  }
  /* "2026-12-07 09:30:00" <-> ô datetime-local "2026-12-07T09:30". */
  const choO = v => String(v || '').replace(' ', 'T').slice(0, 16);
  const tuO = v => (v ? String(v).replace('T', ' ') + (String(v).length === 16 ? ':00' : '') : '');
  function bayVN() {
    const p = new Intl.DateTimeFormat('en-CA', {timeZone: 'Asia/Ho_Chi_Minh', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hourCycle: 'h23'}).formatToParts(new Date());
    const g = k => (p.find(x => x.type === k) || {}).value;
    return g('year') + '-' + g('month') + '-' + g('day') + 'T' + g('hour') + ':' + g('minute');
  }
  function baiMoi() {
    return {name: '', tieu_de: '', slug: '', sapo: '', chu_de: '', anh: '', anh_alt: '', anh_chu_thich: '', tac_gia: '', noi_bat: 0,
      khoi: [khoiMoi('doan')], mon: [], hoi_dap: [], tag: [], seo_tieu_de: '', seo_mo_ta: '', trang_thai: 'Nháp', ngay_dang: '', slug_cu: []};
  }
  const ngayNgan = v => { const s = String(v || ''); return s ? s.slice(8, 10) + '/' + s.slice(5, 7) + '/' + s.slice(0, 4) + (s.length > 11 ? ' ' + s.slice(11, 16) : '') : ''; };

  /* ------------------------------------------------------------ trạng thái thẻ */
  let D = null;           // ds_bien_tap: {bai, chu_de, mon, bay, tran}
  let man = 'ds';         // ds | sua | chu_de
  let ttLoc = '', tim = '';
  let bai = null, goc = '', dau = '', slugTay = false;
  let cdSua = null;
  let cdGoc = '';         // Codex #668 P2 vòng 6: bản gốc của chủ đề đang sửa, để biết có thay đổi chưa lưu.
  function moCd(x) { cdSua = x; cdGoc = x ? JSON.stringify(x) : ''; }
  let dangTai = null;
  let khoaLuu = false;    // Codex #668 P2: đang chờ máy chủ lưu bài thì khoá cả biểu mẫu.

  /* Codex #668 P2 vòng 2: mọi lần gọi máy chủ của thẻ Blog đi qua đây. Ảnh còn đang tải lên (chốt chung
     của trình biên tập) thì chưa gửi: gửi lúc đó là lưu bài thiếu ảnh, rồi kết quả tải ảnh ghi vào bản
     cũ đã bị thay. Trong lúc chờ máy chủ thì bật chốt chung, không đổi thẻ, không tải ảnh khác. */
  async function quaChot(ctx, lam) {
    if (khoaLuu) return false;
    if (ctx.dangBan && ctx.dangBan()) { ctx.bao('Ảnh đang tải lên. Chờ tải xong rồi bấm lại.', true); return false; }
    khoaLuu = true;
    if (ctx.khoa) ctx.khoa(true);
    /* Codex #668 P2 vòng 7: khoá mọi ô, mọi nút của thẻ Blog tới lúc máy chủ trả lời (gõ thêm lúc chờ
       thì chữ đó mất khi màn dựng lại từ bản máy chủ). Xong thì ctx.ve() dựng lại, các ô mở lại. */
    const vung = typeof document === 'object' && document.querySelector('.bt-blog');
    if (vung) vung.querySelectorAll('input,textarea,select,button').forEach(x => { x.disabled = true; });
    try { await lam(); } finally { khoaLuu = false; if (ctx.khoa) ctx.khoa(false); }
    return true;
  }

  function dangDoi() {
    if (man === 'sua' && bai) return JSON.stringify(bai) !== goc;
    return man === 'chu_de' && !!cdSua && JSON.stringify(cdSua) !== cdGoc;
  }
  function datLai() { man = 'ds'; bai = null; goc = ''; moCd(null); khoaLuu = false; }

  function ve(ctx) {
    const {tao} = ctx;
    const g = tao('section', 'bt-blog'); g.setAttribute('aria-label', 'Blog');
    if (!D) {
      g.append(tao('p', 'bt-rong', 'Đang tải danh sách bài...'));
      if (!dangTai) dangTai = ctx.api('ds_bien_tap', null, 'blog').then(d => { D = d; }).catch(e => { ctx.bao(e.message, true); D = {bai: [], chu_de: [], mon: [], tran: {}}; }).then(() => { dangTai = null; ctx.ve(); });
      return g;
    }
    if (man === 'sua' && bai) g.append(manSua(ctx));
    else if (man === 'chu_de') g.append(manChuDe(ctx));
    else g.append(manDs(ctx));
    return g;
  }

  /* ------------------------------------------------------------ danh sách bài */
  function manDs(ctx) {
    const {tao} = ctx;
    const g = tao('div', 'bt-blog-ds');
    g.append(tao('p', 'bt-chu-phu', 'Bài Đã đăng hiện ở thevagabondpatisserie.com/blog và lên Google. Bài Nháp chỉ mình bạn xem thử được. Bài Hẹn giờ tự hiện khi tới giờ.'));
    const dauDs = tao('div', 'bt-dau-ds');
    const viet = tao('button', 'bt-nut chinh', '+ Viết bài mới'); viet.type = 'button'; viet.dataset.blogMoi = '1';
    viet.onclick = () => { moBai(null); ctx.ve(); };
    const cd = tao('button', 'bt-nut vien', 'Chủ đề (' + D.chu_de.length + ')'); cd.type = 'button'; cd.dataset.blogChuDe = '1';
    cd.onclick = () => { man = 'chu_de'; moCd(null); ctx.ve(); };
    const o = tao('input', 'bt-tim'); o.type = 'search'; o.placeholder = 'Tìm tên bài, đường link, chủ đề, #tag'; o.value = tim;
    o.setAttribute('aria-label', 'Tìm bài'); o.setAttribute('name', 'tim_bai');
    dauDs.append(viet, cd, o);
    const dem = demTT(D.bai);
    const chips = tao('div', 'bt-chips'); chips.setAttribute('role', 'group'); chips.setAttribute('aria-label', 'Lọc theo trạng thái');
    [['', 'Tất cả', dem.tat_ca], ['nhap', 'Nháp', dem.nhap], ['da_dang', 'Đã đăng', dem.da_dang], ['hen_gio', 'Hẹn giờ', dem.hen_gio]].forEach(([k, ten, so]) => {
      const b = tao('button', 'bt-chip' + (k === ttLoc ? ' dang' : ''), ten + ' · ' + so); b.type = 'button';
      b.dataset.locBlog = k || 'tat_ca'; b.setAttribute('aria-pressed', String(k === ttLoc));
      b.onclick = () => { ttLoc = k; ctx.ve(); };
      chips.append(b);
    });
    const hang = tao('div', 'bt-hang');
    function veHang() {
      hang.replaceChildren();
      const loc = locBai(D.bai, ttLoc, tim, D.chu_de);
      if (!D.bai.length) { hang.append(tao('p', 'bt-rong', 'Chưa có bài nào. Bấm "Viết bài mới" để viết bài đầu tiên.')); return; }
      if (!loc.length) { hang.append(tao('p', 'bt-rong', 'Không thấy bài nào khớp.')); return; }
      loc.forEach(b => hang.append(dongBai(ctx, b)));
    }
    o.oninput = () => { tim = o.value; veHang(); };
    veHang();
    g.append(dauDs, chips, hang);
    return g;
  }
  function dongBai(ctx, b) {
    const {tao} = ctx;
    const d = tao('article', 'bt-dong bt-blog-dong'); d.dataset.bai = b.name;
    if (b.anh) { const i = tao('img', 'bt-blog-anh'); i.src = b.anh; i.alt = ''; i.width = 72; i.height = 72; i.loading = 'lazy'; d.append(i); }
    else d.append(tao('span', 'bt-blog-anh bt-banh-trong', '+'));
    const trai = tao('div', 'bt-dong-trai');
    const nhan = tao('div', 'bt-nhan-hang'); nhan.append(tao('span', 'bt-tt ' + (b.tt === 'da_dang' ? 'dang' : b.tt === 'hen_gio' ? 'sap' : 'an'), TT[b.tt] || b.tt));
    if (b.noi_bat) nhan.append(tao('span', 'bt-tt sap', 'Nổi bật'));
    const cd = (D.chu_de.find(x => x.name === b.chu_de) || {}).ten;
    trai.append(nhan, tao('h3', 'bt-ten', b.tieu_de || '(chưa đặt tên)'),
      tao('p', 'bt-meta', ['/blog/' + b.slug, cd, b.tt === 'nhap' ? '' : (b.tt === 'hen_gio' ? 'Hẹn ' : 'Đăng ') + ngayNgan(b.ngay_dang)].filter(Boolean).join(' · ')));
    const phai = tao('div', 'bt-dong-phai');
    const nut = tao('div', 'bt-hang-nut');
    const s = tao('button', 'bt-nut vien', 'Sửa'); s.type = 'button'; s.dataset.suaBai = b.name;
    s.onclick = async () => { if (!await ctx.roiDi()) return; moBai(b); ctx.ve(); };
    nut.append(s);
    if (b.tt === 'da_dang') {
      const x = tao('a', 'bt-nut vien', 'Mở trang ↗'); x.href = '/blog/' + encodeURIComponent(b.slug); x.target = '_blank'; x.rel = 'noopener';
      nut.append(x);
    }
    phai.append(nut);
    d.append(trai, phai);
    return d;
  }
  function moBai(b) {
    bai = b ? JSON.parse(JSON.stringify({name: b.name, tieu_de: b.tieu_de, slug: b.slug, sapo: b.sapo, chu_de: b.chu_de, anh: b.anh, anh_alt: b.anh_alt,
      anh_chu_thich: b.anh_chu_thich, tac_gia: b.tac_gia, noi_bat: b.noi_bat, khoi: b.khoi, mon: b.mon, hoi_dap: b.hoi_dap, tag: b.tag,
      seo_tieu_de: b.seo_tieu_de, seo_mo_ta: b.seo_mo_ta, trang_thai: b.trang_thai, ngay_dang: b.ngay_dang, slug_cu: b.slug_cu})) : baiMoi();
    if (!bai.khoi.length) bai.khoi.push(khoiMoi('doan'));
    goc = JSON.stringify(bai); dau = b ? b.dau : ''; slugTay = !!b; man = 'sua';
  }

  /* ------------------------------------------------------------ soạn bài */
  function oDem(ctx, nhan, ten, goiY, nhieu) {
    const {tao} = ctx;
    const l = ctx.o(nhan, bai[ten], v => { bai[ten] = v; dem.textContent = dc(); dem.className = 'bt-dem-chu' + (v.length > goiY ? ' vuot' : ''); }, {nhieuDong: nhieu, ten: 'blog_' + ten});
    const dc = () => String(bai[ten] || '').length + ' / ' + goiY + ' ký tự gợi ý';
    const dem = tao('span', 'bt-dem-chu' + (String(bai[ten] || '').length > goiY ? ' vuot' : ''), dc()); dem.setAttribute('aria-live', 'polite');
    l.append(dem);
    return l;
  }
  /* Ô chọn có tìm: ô gõ với danh sách gợi ý của trình duyệt (datalist). Gõ khớp đúng tên mới nhận. */
  function oChonTim(ctx, nhan, ds, giaTri, doi, ten, goiY) {
    const {tao} = ctx;
    const l = tao('label', 'bt-o'); l.append(tao('span', 'bt-nhan', nhan));
    const id = 'bt-ds-' + ten;
    const i = tao('input'); i.type = 'search'; i.setAttribute('list', id); i.setAttribute('name', ten); i.autocomplete = 'off';
    i.placeholder = goiY || 'Gõ để tìm';
    const dl = tao('datalist'); dl.id = id;
    ds.forEach(x => { const op = tao('option'); op.value = x.ten; dl.append(op); });
    const hien = ds.find(x => x.khoa === giaTri); i.value = hien ? hien.ten : '';
    i.onchange = () => { const x = ds.find(y => y.ten === i.value); doi(x ? x.khoa : '', i); };
    l.append(i, dl);
    return l;
  }
  function manSua(ctx) {
    const {tao} = ctx;
    const g = tao('form', 'bt-form bt-blog-form'); g.noValidate = true; g.onsubmit = e => e.preventDefault();
    const lui = tao('button', 'bt-nut vien nho', '← Danh sách bài'); lui.type = 'button'; lui.dataset.blogLui = '1';
    /* Codex #668 P2 vòng 5: ảnh còn đang tải lên thì chưa rời màn soạn (rời lúc đó thì ảnh tải xong ghi
       vào bản đã bỏ, mở lại bài không có ảnh mà không báo). Cùng chốt chung với đổi thẻ (choXong). */
    lui.onclick = async () => { if (ctx.choXong && ctx.choXong()) return; if (!await ctx.roiDi()) return; datLai(); ctx.ve(); };
    g.append(lui, tao('h2', 'bt-tieu-de-form', bai.name ? 'Sửa bài' : 'Viết bài mới'));

    g.append(ctx.muc(1, 'Bài viết'));
    g.append(ctx.o('Tiêu đề', bai.tieu_de, v => { bai.tieu_de = v; if (!slugTay) { bai.slug = slugTu(v); const s = g.querySelector('[name=blog_slug]'); if (s) s.value = bai.slug; } }, {ten: 'blog_tieu_de', rong: true}));
    g.append(ctx.o('Sapo (đoạn mở đầu in đậm dưới tiêu đề)', bai.sapo, v => { bai.sapo = v; }, {nhieuDong: true, dong: 3, ten: 'blog_sapo', rong: true}));
    g.append(oChonTim(ctx, 'Chủ đề', D.chu_de.map(c => ({khoa: c.name, ten: c.ten})), bai.chu_de, v => { bai.chu_de = v; }, 'blog_chu_de', 'Gõ để tìm chủ đề'));
    g.append(ctx.o('Tác giả (để trống là Bếp The Vagabond)', bai.tac_gia, v => { bai.tac_gia = v; }, {ten: 'blog_tac_gia'}));
    g.append(ctx.congTac('Bài nổi bật', bai.noi_bat, v => { bai.noi_bat = v ? 1 : 0; }, on => (on ? 'Đứng đầu trang Blog, ảnh lớn.' : 'Bài mới nhất đứng đầu trang Blog.')));

    g.append(ctx.muc(2, 'Ảnh đại diện'));
    g.append(ctx.oAnh(bai, () => {}, 'anh', 'Ảnh đại diện', 'Ảnh ngang, tỉ lệ 16:10, cạnh dài từ 1600 px. Ảnh hiện đầu bài và trên thẻ bài ở trang Blog.'));
    g.append(ctx.o('Mô tả ảnh (alt), bắt buộc khi có ảnh', bai.anh_alt, v => { bai.anh_alt = v; }, {ten: 'blog_anh_alt', chu: 'Nói ảnh có gì, ví dụ "Bánh Bûche de Noël cắt lát trên đĩa sứ trắng".'}));
    g.append(ctx.o('Chú thích dưới ảnh', bai.anh_chu_thich, v => { bai.anh_chu_thich = v; }, {ten: 'blog_anh_chu_thich'}));

    g.append(ctx.muc(3, 'Thân bài'));
    g.append(tao('p', 'bt-goi-y', 'Viết **chữ** để in đậm, [chữ](/mon/classic-panettone) để gắn link. Mục lục "Trong bài này" tự dựng từ các Tiêu đề mục (H2).'));
    const khung = tao('div', 'bt-blog-khoi-ds');
    const veKhoi = () => { khung.replaceChildren(); bai.khoi.forEach((k, i) => khung.append(oKhoi(ctx, k, i, veKhoi))); };
    veKhoi();
    const them = tao('div', 'bt-hang-nut bt-blog-them');
    KHOI.forEach(x => { const b = tao('button', 'bt-nut nho', '+ ' + x.ten); b.type = 'button'; b.dataset.themKhoi = x.loai; b.onclick = () => { bai.khoi.push(khoiMoi(x.loai)); veKhoi(); }; them.append(b); });
    g.append(khung, them);

    g.append(ctx.muc(4, 'Bánh nhắc trong bài'));
    const dsMon = tao('div', 'bt-blog-mon');
    const veMon = () => {
      dsMon.replaceChildren();
      bai.mon.forEach((k, i) => {
        const m = D.mon.find(x => x.khoa === k) || {ten: k + ' (không còn trang bánh)', gia: '', anh: ''};
        const d = tao('div', 'bt-blog-mon-the'); d.dataset.mon = k;
        if (m.anh) { const a = tao('img'); a.src = m.anh; a.alt = ''; a.width = 48; a.height = 48; d.append(a); }
        d.append(tao('span', '', m.ten + (m.gia ? ' · ' + m.gia : '')));
        const x = tao('button', 'bt-nut chu-do nho', 'Bỏ'); x.type = 'button'; x.onclick = () => { bai.mon.splice(i, 1); veMon(); };
        d.append(x); dsMon.append(d);
      });
    };
    veMon();
    g.append(dsMon, oChonTim(ctx, 'Thêm bánh', D.mon, '', (k, o) => {
      if (k && !bai.mon.includes(k)) { bai.mon.push(k); veMon(); }
      o.value = '';
    }, 'blog_them_mon', 'Gõ tên bánh, chỉ bánh đang có trang trên web'));

    g.append(ctx.muc(5, 'Câu hỏi thường gặp'));
    const dsHd = tao('div', 'bt-blog-hd');
    const veHd = () => {
      dsHd.replaceChildren();
      bai.hoi_dap.forEach((x, i) => {
        const d = tao('div', 'bt-blog-cap'); d.dataset.hoiDap = String(i);
        d.append(ctx.o('Câu hỏi ' + (i + 1), x.hoi, v => { x.hoi = v; }, {ten: 'blog_hoi_' + i, rong: true}),
          ctx.o('Trả lời', x.dap, v => { x.dap = v; }, {nhieuDong: true, dong: 3, ten: 'blog_dap_' + i, rong: true}));
        const b = tao('button', 'bt-nut chu-do nho', 'Bỏ câu hỏi'); b.type = 'button'; b.onclick = () => { bai.hoi_dap.splice(i, 1); veHd(); };
        d.append(b); dsHd.append(d);
      });
    };
    veHd();
    const themHd = tao('button', 'bt-nut nho', '+ Thêm câu hỏi'); themHd.type = 'button'; themHd.dataset.themHoiDap = '1';
    themHd.onclick = () => { bai.hoi_dap.push({hoi: '', dap: ''}); veHd(); };
    g.append(dsHd, themHd);

    g.append(ctx.muc(6, 'Thẻ # và trên Google'));
    g.append(ctx.o('Thẻ # (cách nhau bằng dấu phẩy)', (bai.tag || []).join(', '), v => { bai.tag = v.split(',').map(x => x.trim().replace(/^#/, '')).filter(Boolean); }, {ten: 'blog_tag', goi: 'banh-giang-sinh, panettone'}));
    g.append(oDem(ctx, 'Tiêu đề trên Google (để trống là tiêu đề bài)', 'seo_tieu_de', GOI_Y_TD));
    g.append(oDem(ctx, 'Mô tả trên Google (để trống là sapo)', 'seo_mo_ta', GOI_Y_MT, true));
    g.append(ctx.o('Đường link: thevagabondpatisserie.com/blog/...', bai.slug, v => { bai.slug = v.trim().toLowerCase(); slugTay = true; },
      {ten: 'blog_slug', chu: 'Tự sinh từ tiêu đề, sửa được. Đổi đường link của bài đã đăng thì link cũ tự chuyển sang link mới.'}));

    g.append(ctx.muc(7, 'Đăng bài'));
    g.append(ctx.o('Ngày giờ đăng (giờ Việt Nam). Chọn giờ sau bây giờ là hẹn giờ.', choO(bai.ngay_dang), v => { bai.ngay_dang = tuO(v); }, {kieu: 'datetime-local', ten: 'blog_ngay_dang'}));
    const nut = tao('div', 'bt-hang-nut bt-blog-nut');
    /* Codex #668 P2: lưu xong máy dựng lại biểu mẫu từ bản máy chủ trả về. Gõ thêm trong lúc chờ mạng thì
       chữ đó mất mà không báo, nên khoá mọi ô, mọi nút của biểu mẫu từ lúc gửi tới lúc có trả lời; lỗi
       thì mở lại, bản đang soạn còn nguyên. */
    const luu = (trangThai, xong, moXem) => async () => {
      const gui = await quaChot(ctx, async () => {
        g.setAttribute('aria-busy', 'true');
        g.querySelectorAll('input,textarea,select,button').forEach(x => { x.disabled = true; });
        const ban = JSON.parse(JSON.stringify(bai));
        ban.trang_thai = trangThai;
        if (trangThai === 'Đăng' && !ban.ngay_dang) ban.ngay_dang = tuO(bayVN());
        const cua = moXem ? window.open('', '_blank') : null;
        try {
          const kq = await ctx.api('luu_bai', {bai: ban, dau: dau}, 'blog');
          D = kq.bang;
          const moi = D.bai.find(x => x.name === kq.name);
          moBai(moi);
          ctx.bao(xong(moi));
          if (cua) cua.location = '/blog/' + encodeURIComponent(moi.slug) + (moi.tt === 'da_dang' ? '' : '?xem_thu=1');
        } catch (e) { if (cua) cua.close(); ctx.bao(e.message, true); }
      });
      if (gui) ctx.ve();
    };
    const dangCo = bai.trang_thai === 'Đăng';
    const bNhap = tao('button', 'bt-nut vien', dangCo ? 'Chuyển về nháp' : 'Lưu nháp'); bNhap.type = 'button'; bNhap.dataset.blogNhap = '1';
    bNhap.onclick = luu('Nháp', () => (dangCo ? 'Đã chuyển về nháp. Khách và Google không thấy bài nữa.' : 'Đã lưu nháp.'));
    const bXem = tao('button', 'bt-nut vien', 'Xem thử ↗'); bXem.type = 'button'; bXem.dataset.blogXem = '1';
    bXem.onclick = luu(bai.trang_thai, () => 'Đã lưu và mở bản xem thử ở thẻ mới.', true);
    const bDang = tao('button', 'bt-nut chinh', dangCo ? 'Lưu bài đã đăng' : 'Đăng'); bDang.type = 'button'; bDang.dataset.blogDang = '1';
    bDang.onclick = luu('Đăng', m => (m.tt === 'hen_gio' ? 'Đã hẹn giờ đăng lúc ' + ngayNgan(m.ngay_dang) + '.' : 'Đã đăng. Khách thấy bài ở /blog/' + m.slug + '.'));
    nut.append(bNhap, bXem, bDang);
    if (bai.name && !dangCo) {
      const x = tao('button', 'bt-nut chu-do', 'Xoá bài nháp'); x.type = 'button'; x.dataset.blogXoa = '1';
      x.onclick = async () => {
        if (!await ctx.hoi('Xoá bài "' + (bai.tieu_de || '') + '"?', 'Bài nháp sẽ mất hẳn, không khôi phục được.', 'Xoá', true)) return;
        if (await quaChot(ctx, async () => {
          try { D = await ctx.api('xoa_bai', {name: bai.name}, 'blog'); datLai(); ctx.bao('Đã xoá bài nháp.'); } catch (e) { ctx.bao(e.message, true); }
        })) ctx.ve();
      };
      nut.append(x);
    }
    g.append(nut);
    return g;
  }
  function oKhoi(ctx, k, i, veLai) {
    const {tao} = ctx;
    const d = tao('div', 'bt-blog-khoi'); d.dataset.khoi = k.loai;
    const dau = tao('div', 'bt-blog-khoi-dau');
    dau.append(tao('b', '', (KHOI.find(x => x.loai === k.loai) || {}).ten || k.loai));
    const nut = tao('div', 'bt-hang-nut');
    const di = (b, j) => { const x = bai.khoi.splice(i, 1)[0]; bai.khoi.splice(j, 0, x); veLai(); };
    [['↑', 'Đưa khối lên', i > 0, () => di(null, i - 1)], ['↓', 'Đưa khối xuống', i < bai.khoi.length - 1, () => di(null, i + 1)],
      ['Bỏ', 'Bỏ khối', true, () => { bai.khoi.splice(i, 1); veLai(); }]].forEach(([chu, nhan, bat, lam]) => {
      const b = tao('button', 'bt-nut nho' + (chu === 'Bỏ' ? ' chu-do' : ''), chu); b.type = 'button'; b.setAttribute('aria-label', nhan + ' ' + (i + 1)); b.disabled = !bat; b.onclick = lam;
      nut.append(b);
    });
    dau.append(nut); d.append(dau);
    const ten = 'blog_khoi_' + i;
    if (k.loai === 'doan') d.append(ctx.o('Đoạn văn', k.chu, v => { k.chu = v; }, {nhieuDong: true, dong: 5, ten, rong: true}));
    else if (k.loai === 'h2' || k.loai === 'h3') d.append(ctx.o(k.loai === 'h2' ? 'Tiêu đề mục' : 'Tiêu đề nhỏ', k.chu, v => { k.chu = v; }, {ten, rong: true}));
    else if (k.loai === 'anh') {
      d.append(ctx.oAnh(k, () => {}, 'url', 'Ảnh', 'Ảnh PNG, JPG hoặc WebP. Máy tự thu nhỏ ảnh lớn.'));
      d.append(ctx.o('Mô tả ảnh (alt), bắt buộc', k.alt, v => { k.alt = v; }, {ten: ten + '_alt'}), ctx.o('Chú thích dưới ảnh', k.chu_thich, v => { k.chu_thich = v; }, {ten: ten + '_ct'}));
    } else if (k.loai === 'ds' || k.loai === 'y_chinh') {
      if (k.loai === 'ds') d.append(ctx.chip('Kiểu', ['Chấm đầu dòng', 'Số thứ tự'], () => (k.kieu === 'so' ? 'Số thứ tự' : 'Chấm đầu dòng'), v => { k.kieu = v === 'Số thứ tự' ? 'so' : 'cham'; }));
      d.append(ctx.o(k.loai === 'y_chinh' ? 'Các ý chính, mỗi ý một dòng' : 'Mỗi dòng một mục', (k.dong || []).join('\n'), v => { k.dong = v.split('\n'); }, {nhieuDong: true, dong: 4, ten, rong: true}));
    } else if (k.loai === 'trich') {
      d.append(ctx.o('Câu trích', k.chu, v => { k.chu = v; }, {nhieuDong: true, dong: 3, ten, rong: true}), ctx.o('Nguồn (người nói, sách)', k.nguon, v => { k.nguon = v; }, {ten: ten + '_nguon'}));
    }
    return d;
  }

  /* ------------------------------------------------------------ chủ đề */
  function manChuDe(ctx) {
    const {tao} = ctx;
    const g = tao('div', 'bt-blog-cd');
    const lui = tao('button', 'bt-nut vien nho', '← Danh sách bài'); lui.type = 'button'; lui.dataset.cdLui = '1';
    /* Rời màn chủ đề, mở chủ đề khác hay thêm chủ đề mới khi đang sửa dở: hỏi trước như màn soạn bài. */
    lui.onclick = async () => { if (ctx.choXong && ctx.choXong()) return; if (!await ctx.roiDi()) return; man = 'ds'; moCd(null); ctx.ve(); };
    g.append(lui, tao('h2', 'bt-tieu-de-form', 'Chủ đề'), tao('p', 'bt-chu-phu', 'Chủ đề thành chip lọc ở trang Blog và có trang riêng /blog/chu-de/<đường link>. Chủ đề chưa có bài đã đăng thì chưa hiện với khách.'));
    const them = tao('button', 'bt-nut chinh', '+ Thêm chủ đề'); them.type = 'button'; them.dataset.themChuDe = '1';
    them.onclick = async () => { if (!await ctx.roiDi()) return; moCd({name: '', ten: '', slug: '', mo_ta: '', thu_tu: D.chu_de.length}); ctx.ve(); };
    g.append(them);
    const dem = {}; D.bai.forEach(b => { dem[b.chu_de] = (dem[b.chu_de] || 0) + 1; });
    D.chu_de.forEach(c => {
      if (cdSua && cdSua.name === c.name) { g.append(formChuDe(ctx)); return; }
      const d = tao('article', 'bt-dong'); d.dataset.chuDe = c.name;
      const trai = tao('div', 'bt-dong-trai'); trai.append(tao('h3', 'bt-ten', c.ten), tao('p', 'bt-meta', '/blog/chu-de/' + c.slug + ' · ' + (dem[c.name] || 0) + ' bài'));
      const s = tao('button', 'bt-nut vien', 'Sửa'); s.type = 'button'; s.dataset.suaChuDe = c.name; s.onclick = async () => { if (!await ctx.roiDi()) return; moCd(Object.assign({}, c)); ctx.ve(); };
      const x = tao('button', 'bt-nut chu-do', 'Xoá'); x.type = 'button';
      x.onclick = async () => {
        if (!await ctx.hoi('Xoá chủ đề "' + c.ten + '"?', 'Chỉ xoá được chủ đề chưa có bài nào.', 'Xoá', true)) return;
        if (await quaChot(ctx, async () => {
          try { D = await ctx.api('xoa_chu_de', {name: c.name}, 'blog'); ctx.bao('Đã xoá chủ đề.'); } catch (e) { ctx.bao(e.message, true); }
        })) ctx.ve();
      };
      const phai = tao('div', 'bt-hang-nut'); phai.append(s, x);
      d.append(trai, phai); g.append(d);
    });
    if (cdSua && !cdSua.name) g.append(formChuDe(ctx));
    return g;
  }
  function formChuDe(ctx) {
    const {tao} = ctx;
    const f = tao('div', 'bt-form bt-blog-cd-form');
    let tay = !!cdSua.name;
    f.append(ctx.o('Tên chủ đề', cdSua.ten, v => { cdSua.ten = v; if (!tay) { cdSua.slug = slugTu(v); const s = f.querySelector('[name=cd_slug]'); if (s) s.value = cdSua.slug; } }, {ten: 'cd_ten'}),
      ctx.o('Đường link', cdSua.slug, v => { cdSua.slug = v.trim().toLowerCase(); tay = true; }, {ten: 'cd_slug'}),
      ctx.o('Mô tả (hiện dưới tên chủ đề, dùng làm mô tả trên Google)', cdSua.mo_ta, v => { cdSua.mo_ta = v; }, {nhieuDong: true, dong: 2, ten: 'cd_mo_ta'}));
    const nut = tao('div', 'bt-hang-nut');
    const luu = tao('button', 'bt-nut chinh', 'Lưu chủ đề'); luu.type = 'button'; luu.dataset.luuChuDe = '1';
    luu.onclick = async () => {
      if (await quaChot(ctx, async () => {
        try { D = await ctx.api('luu_chu_de', {chu_de: cdSua}, 'blog'); moCd(null); ctx.bao('Đã lưu chủ đề.'); } catch (e) { ctx.bao(e.message, true); }
      })) ctx.ve();
    };
    const thoi = tao('button', 'bt-nut vien', 'Thôi'); thoi.type = 'button'; thoi.onclick = () => { moCd(null); ctx.ve(); };
    nut.append(luu, thoi); f.append(nut);
    return f;
  }

  toanCuc.VgbBlogBT = {ve, dangDoi, datLai, slugTu, demTT, locBai, khoiMoi, choO, tuO, baiMoi};
}(typeof window === 'object' ? window : globalThis));
