/* Không giữ token trong localStorage; API chỉ đọc hồ sơ qua cookie HttpOnly.
   v621 (anh Việt 30/10/2026): trang thành viên mới theo bản phác đã duyệt
   (ảnh đại diện, số điểm lớn, thẻ hạng, tiến độ lên hạng, ví quà, mã thành
   viên, hồ sơ) và luồng quà chào mừng tại quầy (?qua=<quầy>): số có Zalo, mã
   Zalo, hồ sơ ngắn, mã quà cho thu ngân. ?bang=<quầy> là bảng in để ở quầy. */
(async function () {
  'use strict';
  if (window.vgbChuSanSang) await window.vgbChuSanSang;
  const tim = id => document.getElementById(id);
  const C = (k, md, thay) => chuWeb(k, md, thay);
  /* Ảnh trang trí Marketing thay ở trình biên tập (thẻ Trang và chữ, nhóm Ảnh trên trang). Cùng luật với anhWeb của trang đặt bánh. */
  const anhO = (k, md) => { const v = C(k, ''); return /^\/files\/[A-Za-z0-9][A-Za-z0-9._-]{0,150}\.(?:png|jpe?g|webp)$/.test(v) ? v : md; };
  const thamSo = (function () {
    try { return new URLSearchParams((typeof location !== 'undefined' && location.search) || ''); }
    catch (e) { return { get: () => '' }; }
  })();
  const maQuay = ten => String(thamSo.get(ten) || '').replace(/[^A-Za-z0-9_-]/g, '').slice(0, 20).toUpperCase();
  const quayQua = maQuay('qua'), quayBang = maQuay('bang');
  /* v1117 (anh Việt 27/12/2026): khách bấm Đăng nhập trên link đơn hàng (/don-hang/<mã>) để dùng điểm. Mã xác thực gửi về
     số đặt bánh máy chủ đọc từ đơn, trang chỉ thấy ba số cuối; xong thì quay về đúng đơn. */
  const maDon = String(thamSo.get('don') || '').replace(/[^A-Za-z0-9-]/g, '').slice(0, 64);
  let soDon = '';
  /* v1218 Le Petit Cadeau: mã QR trên bill, trang đơn mở /thanh-vien?mo-qua=<mã>. Đăng nhập xong quà tự vào Ví. */
  const maQua = String(thamSo.get('mo-qua') || '').replace(/[^A-Za-z0-9_-]/g, '').slice(0, 64);
  /* v821 (anh Việt chọn A 15/12/2026): khách vào từ lời mời Club (#ho-so) thì
     đăng nhập xong mở thẳng tab Hồ sơ, câu mời trên trang đăng nhập nói việc thêm ngày sinh. */
  const tuLoiMoi = (function () { try { return typeof location !== 'undefined' && String(location.hash || '') === '#ho-so'; } catch (e) { return false; } })();
  /* Cờ dùng chung với trang Đặt bánh (noi-dung.js HO_SO_DU): hồ sơ đã đủ mục nhận quà thì ẩn lời mời Club. */
  function ghiCoHoSo(du) { try { if (window.localStorage) { if (du) window.localStorage.setItem('vgb_ho_so_du', '1'); else window.localStorage.removeItem('vgb_ho_so_du'); } } catch (e) { /* trình duyệt chặn bộ nhớ */ } }
  let soDaGui = '', duLieu = null, sanSang = null;
  const lyDo = {get chua_mo(){return chuWeb("thanh_vien_7df724744", "Chúng tôi đang hoàn thiện đăng nhập thành viên. Nhắn Zalo cho chúng tôi để tra điểm.");},get so_dien_thoai_khong_dung(){return chuWeb("thanh_vien_09fcbe5fb", "Kiểm tra lại số điện thoại.");},get gui_qua_nhieu(){return chuWeb("thanh_vien_c3f74f579", "Đã gửi nhiều mã. Chờ 30 phút rồi thử lại.");},get khong_gui_duoc(){return chuWeb("tv767_tv_khong_gui", "Chưa gửi được mã. Chờ một chút hoặc gọi cho chúng tôi.");},get ma_het_han(){return chuWeb("thanh_vien_27c413c51", "Mã đã hết hạn. Gửi mã mới để tiếp tục.");},get ma_khong_dung(){return chuWeb("tv767_tv_sai_ma", "Mã chưa đúng. Kiểm tra tin nhắn vừa nhận.");},get sai_qua_nhieu(){return chuWeb("thanh_vien_aa07e7c30", "Đã nhập sai quá nhiều lần. Gửi mã mới để tiếp tục.");},get can_doi_chieu(){return chuWeb("thanh_vien_dd4609ef6", "Hồ sơ cần được chúng tôi đối chiếu. Nhắn Zalo cho chúng tôi để được hỗ trợ.");},
    get ngay_nhac_khong_dung(){return C('tv1225_ly_ngay', 'Quý khách vui lòng chọn đúng ngày và tháng.');},
    get ngay_nhac_du(){return C('tv1225_ly_du', 'Đã đủ 20 ngày nhắc. Quý khách vui lòng bỏ bớt một ngày trước khi thêm.');},
    get chua_dang_nhap(){return C('tv6_ly_chua_dn', 'Phiên đăng nhập đã hết. Nhập lại số điện thoại để tiếp tục.');},
    get thieu_ten(){return C('tv6_ly_thieu_ten', 'Quý khách điền tên để chúng tôi gọi đúng.');},
    get ten_khong_dung(){return C('tv6_ly_ten', 'Tên chưa đúng, quý khách kiểm tra lại.');},
    get ngay_sinh_thieu(){return C('tv6_ly_ngay_thieu', 'Chọn đủ ngày và tháng sinh.');},
    get ngay_sinh_khong_dung(){return C('tv6_ly_ngay', 'Ngày sinh chưa đúng, quý khách kiểm tra lại.');},
    get email_khong_dung(){return C('tv6_ly_email', 'Email chưa đúng, quý khách kiểm tra lại hoặc để trống.');},
    get anh_khong_dung(){return C('tv6_ly_anh', 'Chưa đọc được ảnh này, quý khách chọn ảnh khác.');},
    get anh_qua_lon(){return C('tv6_ly_anh_lon', 'Ảnh quá lớn, quý khách chọn ảnh khác.');},
    get qua_chua_mo(){return C('tv6_ly_qua_mo', 'Chương trình quà chào mừng đang tạm dừng. Quý khách vẫn tích điểm như thường.');},
    get nhan_vien(){return C('tv6_ly_nhan_vien', 'Số của nhân viên Vagabond không nhận quà chào mừng.');},
    get khach_si(){return C('tv1287_ly_khach_si', 'Quý khách đang hưởng giá sỉ riêng nên chương trình quà thành viên không áp dụng.');},
    get khach_cu(){return C('tv659_ly_khach_cu', 'Quà chào mừng dành cho thành viên mới đăng ký. Quý khách đã là thành viên: hoàn thiện hồ sơ để nhận quà sinh nhật.');},
    get ho_so_thieu(){return C('tv6_ly_ho_so', 'Quý khách điền đủ tên, ngày sinh và đồng ý nhận tin Zalo để nhận quà.');},
    get qua_khong_thay(){return C('tv1218_qua_khong_thay', 'Không tìm thấy phần quà này. Quý khách vui lòng quét lại mã trên hoá đơn.');},
    get qua_doi_mon(){return C('tv1224_doi_mon', 'Món quà vừa được thay đổi. Quý khách vui lòng đóng hộp và chọn lại.');},
    get qua_mon_het(){return C('tv1224_vua_het', 'Món quà này vừa hết. Quý khách vui lòng chọn món khác.');},
    get qua_het_han(){return C('tv1218_qua_het_han', 'Phần quà này đã hết hạn.');},
    get qua_thu_hoi(){return C('tv1218_qua_thu_hoi', 'Đơn hàng kèm phần quà này đã huỷ nên quà không còn hiệu lực.');},
    get qua_nguoi_khac(){return C('tv1218_qua_nguoi_khac', 'Phần quà này đã có người nhận.');},
    get qua_nhan_vien(){return C('tv1218_qua_nhan_vien', 'Số điện thoại của nhân viên The Vagabond không nhận quà này.');},
    get qua_het_luot(){return C('tv1218_qua_het_luot', 'Quý khách đã nhận đủ số quà của chương trình này.');},
    get qua_da_dung(){return C('tv1218_qua_da_dung', 'Phần quà này đã được dùng.');},
    get can_doi_chieu(){return C('tv1218_doi_chieu', 'Số điện thoại này đang nằm ở nhiều hồ sơ. The Vagabond cần kiểm tra lại trước khi trao quà.');},
    get khong_tao_duoc(){return C('tv6_ly_tao', 'Chưa tạo được hồ sơ. Nhắn Zalo cho chúng tôi để được hỗ trợ.');}};
  function bao(s,loi){const o=tim('trang-thai');o.textContent=s;o.classList.toggle('loi',!!loi);if(loi&&o.scrollIntoView)o.scrollIntoView({block:'center',behavior:'smooth'});}
  async function api(ham,noiDung){const c={credentials:'same-origin',cache:'no-store'};if(noiDung){c.method='POST';c.headers={'Content-Type':'application/json','X-Frappe-CSRF-Token':document.querySelector('meta[name=csrf-token]').content};c.body=JSON.stringify(noiDung);}const r=await fetch('/api/method/vagabond.'+(ham.indexOf('.')>0?'':maDon&&(ham==='gui_ma'||ham==='xac_thuc')?'diem_don.':'thanh_vien.')+ham,c);const d=await r.json();if(!r.ok||!d.message)throw new Error((chuWeb("thanh_vien_dd35ada44", "Chưa kết nối được. Thử lại sau ít phút.")));return d.message;}
  function tao(the,chu,lop){const e=document.createElement(the);e.textContent=chu==null?'':chu;if(lop)e.className=lop;return e;}
  function an(el, co) { if (!el) return; if (co) el.setAttribute('hidden', ''); else el.removeAttribute('hidden'); }
  const so = v => Number(v || 0).toLocaleString('vi-VN');
  /* Chữ quà cỡ lớn: "Giảm 20.000đ" hiện thành "20.000đ" (nhãn nhỏ đã nói là quà). */
  const soQua = t => String(t || '').replace(/^Giảm\s+/i, '');
  const MAN = ['dang-nhap', 'qua-ho-so', 'qua-ma', 'ho-so', 'bang-quay'];
  /* v647 (anh Việt chọn mẫu A 10/11/2026): ba màn của luồng quà quét QR dùng
     nền sáng; trang thành viên vẫn giữ nền đen như cũ. */
  const MAN_SANG = ['dang-nhap', 'qua-ho-so', 'qua-ma'];
  function hien(id) {
    MAN.forEach(m => an(tim(m), m !== id));
    const b = document.body;
    if (b && b.classList) b.classList.toggle('tv-sang', !!quayQua && MAN_SANG.includes(id));
  }
  /* Số đã xác minh hiện che giữa: 0909 *** 412. */
  const cheSo = v => { const s = String(v || '').replace(/\D/g, ''); return s.length >= 7 ? s.slice(0, 4) + ' *** ' + s.slice(-3) : s; };

  /* Hình bánh có sẵn làm ảnh đại diện: ảnh của web, cắt đúng chỗ, đen trắng. */
  const ANH_MAU = {
    'croissant': ['/assets/vagabond/web_order/anh-bia.jpg', '20% 30%'],
    'entremet': ['/assets/vagabond/web_order/tay-lam-banh-minh-hoa.jpg', '76% 72%'],
    'lop-banh': ['/assets/vagabond/web_order/anh-bia.jpg', '55% 62%'],
    'quay': ['/assets/vagabond/images/quay-sales.jpg', '50% 45%'],
  };
  const SO_THICH = [['croissant', C('tv6_st_croissant', 'Croissant và bánh mì')], ['entremet', C('tv6_st_entremet', 'Entremet')],
    ['banh_kem', C('tv6_st_banh_kem', 'Bánh kem sinh nhật')], ['tart', C('tv6_st_tart', 'Tart')], ['do_uong', C('tv6_st_do_uong', 'Đồ uống')]];
  function veAnh(el, d) {
    if (!el) return;
    const anh = String((d && d.anh) || '');
    const mau = ANH_MAU[(d && d.ho_so && d.ho_so.anh_mau) || ''] || ANH_MAU.croissant;
    el.classList.toggle('xam', !/^data:image\/jpeg;base64,[A-Za-z0-9+/=]+$/.test(anh));
    if (/^data:image\/jpeg;base64,[A-Za-z0-9+/=]+$/.test(anh)) { el.style.backgroundImage = 'url("' + anh + '")'; el.style.backgroundPosition = 'center'; }
    else { el.style.backgroundImage = 'url("' + mau[0] + '")'; el.style.backgroundPosition = mau[1]; }
  }

  /* ---------- mã QR (thư viện trong repo, không CDN) ---------- */
  function veQr(el, noiDung) {
    if (!el) return;
    el.replaceChildren();
    try {
      if (typeof qrcode !== 'function') return;
      const q = qrcode(0, 'M'); q.addData(String(noiDung), 'Byte'); q.make();
      const img = tao('img', ''); img.alt = noiDung; img.src = q.createDataURL(6, 2); el.append(img);
    } catch (e) { /* không vẽ được QR thì vẫn còn mã chữ bên dưới */ }
  }

  /* ---------- đăng nhập ---------- */
  function moDangNhap() {
    hien('dang-nhap');
    an(tim('mo-dau-tv'), !!quayQua); an(tim('mo-dau-qua'), !quayQua);
    an(tim('xac-thuc'), true); an(tim('gui-ma'), false); an(tim('nut-dang-ky'), !!quayQua);
    if (sanSang) veAnhClub(sanSang.anh_club);
    theLeDangNhap();
  }

  /* ---------- đơn bánh (giữ nguyên cách vẽ #245/#300) ---------- */
  function veMotDon(g, o) {
    const dong=tao('article','');dong.className='don';
    if(o.khoa)dong.setAttribute('data-don',o.khoa);
    const dau=tao('div','');dau.className='hang-ngang';
    const ngay=/^(\d{4})-(\d{2})-(\d{2})$/.exec(o.ngay_dat||'');
    /* v731: đơn mua tại cửa hàng không có số đơn online, ghi rõ là mua tại cửa hàng. */
    const ten=o.kenh==='tiem'||!o.ma_don?C('tv731_tai_tiem','Mua tại cửa hàng'):(chuWeb("thanh_vien_0df913f30", "Đơn") + " ")+o.ma_don;
    dau.append(tao('h3',ten+(ngay?' · '+ngay[3]+'/'+ngay[2]+'/'+ngay[1]:'')));
    const nhan=tao('span',o.trang_thai||(chuWeb("thanh_vien_c5be72c3f", "Chúng tôi đang cập nhật trạng thái")));
    nhan.className='trang-thai-don '+(['xanh','vang','xam'].includes(o.mau_trang_thai)?o.mau_trang_thai:'xam');
    dau.append(nhan);dong.append(dau);
    const tong=tao('p',Number(o.tong||0).toLocaleString('vi-VN')+' đ');tong.className='tong';dong.append(tong);
    (o.mon||[]).forEach(m=>{
      const mon=tao('div','');mon.className='mon-don';
      const khung=tao('div','🍰');khung.className='ph';
      if(/^(\/files\/|\/assets\/|https:\/\/)/.test(m.hinh||'')){
        const anh=tao('img','');anh.alt=m.ten||(chuWeb("thanh_vien_d592564f9", "Ảnh món"));anh.loading='lazy';anh.src=m.hinh;
        anh.onerror=()=>khung.replaceChildren(tao('span','🍰'));khung.replaceChildren();khung.append(anh);
      }
      const ten=tao('div','');ten.append(tao('h4',m.ten||m.ma||(chuWeb("thanh_vien_50b133f3b", "Món bánh"))),tao('p',(chuWeb("thanh_vien_0433ae990", "Số lượng:") + " ")+m.sl));ten.children[0].className='c-name';
      mon.append(khung,ten);dong.append(mon);
    });
    /* v731: món mua tại cửa hàng phần lớn không đặt được trên web, nên đơn tại cửa hàng không có nút Mua lại. */
    if(o.kenh!=='tiem'&&(o.mon||[]).some(m=>m.ma)){const nut=tao('button',C('tv7_mua_lai','Mua lại'));nut.type='button';nut.className='nut-vien cyan mua-lai';nut.onclick=()=>muaLai(o);dong.append(nut);}
    g.append(dong);
  }
  /* v731: lịch sử lấy từ hoá đơn của khách, mỗi lần 20 đơn. Nút Xem thêm lấy tiếp đơn cũ hơn;
     máy chủ báo còn hay hết (don_con_nua), trang không tự đoán. */
  function veNutXemThem(g, d) {
    const cu=tim('don-xem-them');if(cu)cu.remove();
    if(!d.don_con_nua)return;
    const nut=tao('button',C('tv731_xem_them','Xem thêm đơn cũ hơn'));nut.type='button';nut.id='don-xem-them';nut.className='nut-vien don-xem-them';
    nut.onclick=async()=>{
      nut.disabled=true;nut.textContent=C('tv731_dang_tai','Đang tải...');
      try{
        const r=await api('don_them',{bat_dau:d.don_da_doc||0});
        /* Codex #673: máy chủ đọc lỗi trang kế (ok 1 kèm don_loi) không phải là hết đơn: giữ nút để bấm lại. */
        if(!r.ok||r.don_loi)throw new Error('');
        const co=new Set((d.don||[]).map(o=>o.khoa).filter(Boolean));
        const moi=(r.don||[]).filter(o=>!o.khoa||!co.has(o.khoa));
        d.don=(d.don||[]).concat(moi);d.don_da_doc=(d.don_da_doc||0)+(r.don||[]).length;d.don_con_nua=r.don_con_nua;
        nut.remove();moi.forEach(o=>veMotDon(g,o));veNutXemThem(g,d);
      }catch(e){nut.disabled=false;nut.textContent=C('tv731_xem_them','Xem thêm đơn cũ hơn');bao(C('tv731_them_loi','Chưa tải được đơn cũ hơn. Quý khách thử lại.'),true);}
    };
    g.append(nut);
  }
  function veDon(d) {
    const g=tim('don');g.replaceChildren();
    if(d.don_chua_mo){g.append(tao('p',(chuWeb("thanh_vien_ed802e9dd", "Lịch sử đơn hàng chưa khả dụng. Liên hệ chúng tôi nếu quý khách cần tra cứu."))));}
    else if(d.don_loi){g.append(tao('p',(chuWeb("thanh_vien_9337f4dde", "Chưa tải được lịch sử đơn. Quý khách thử lại sau"))));const nut=tao('button',(chuWeb("thanh_vien_e353f2f3d", "Thử lại")));nut.type='button';nut.onclick=()=>hoSo().catch(()=>bao((chuWeb("thanh_vien_9337f4dde", "Chưa tải được lịch sử đơn. Quý khách thử lại sau")),true));g.append(nut);}
    else if(!d.don.length)g.append(tao('p',C('tv731_don_rong','Chưa có đơn nào để hiển thị.')));
    /* Số hoá đơn đã đọc ở trang đầu: máy chủ đọc 20 hoá đơn mỗi trang, đơn vừa đặt chưa có hoá đơn không tính. */
    if(d.don_da_doc==null)d.don_da_doc=d.don_con_nua?20:0;
    d.don.forEach(o=>veMotDon(g,o));
    veNutXemThem(g,d);
  }

  /* ---------- ví quà ---------- */
  const NHAN_VC = { dung_duoc: ['tv6_vc_dung', 'Dùng được', 'xanh'], da_dung: ['tv6_vc_da_dung', 'Đã dùng', 'xam'],
    het_han: ['tv6_vc_het', 'Hết hạn', 'xam'], da_huy: ['tv6_vc_huy', 'Đã huỷ', 'xam'] };
  function veVi(d) {
    const g = tim('vi'); g.replaceChildren();
    veHoChieu(d.ho_chieu, tim('ho-chieu'));
    const ds = d.vi || [];
    if (!ds.length) g.append(tao('p', C('tv6_vi_rong', 'Chưa có voucher nào. Quà sinh nhật và ưu đãi sẽ nằm ở đây.'), 'phu nho'));
    ds.forEach(v => {
      const n = NHAN_VC[v.trang_thai] || NHAN_VC.dung_duoc;
      const ve = tao('article', '', 've' + (v.trang_thai === 'dung_duoc' ? '' : ' mo'));
      ve.setAttribute('data-vc', v.ma);
      const giay = tao('div', '', 've-giay'), phai = tao('div', '', 've-than'), dau = tao('div', '', 've-dau2'), cuong = tao('div', '', 've-cuong');
      const chuCuong = tao('div'); chuCuong.append(tao('b', C('tv1223_ve', 'Voucher')), tao('small', C('tv1223_ve_club', 'The Vagabond Club')));
      cuong.setAttribute('aria-hidden', 'true'); cuong.append(chuCuong); dau.append(tenVe(v));
      phai.append(dau);
      if (!(v.mon && v.mon.length)) phai.append(tao('p', v.uu_dai || '', 've-mon'));
      phai.append(tao('p', v.trang_thai === 'da_dung' && v.ngay_dung ? C('tv6_vc_dung_ngay', 'Đã dùng ngày {ngay}', { ngay: v.ngay_dung })
        : [v.dieu_kien, v.han && C('tv6_vc_han', 'Hạn {han}', { han: v.han })].filter(Boolean).join(' · '), 've-dk'));
      const chan = tao('div', '', 've-chan'); chan.append(tao('code', v.ma), tao('span', C(n[0], n[1]), 'chip-tt ' + n[2]));
      phai.append(chan);
      const lop = tao('div', '', 've-lop'); giay.append(phai, cuong); lop.append(giay); ve.append(lop);
      if (v.mon && v.mon.length) veQuaMon(v, ve, dau, phai);
      g.append(ve);
    });
  }
  /* v1219 Le Passeport Vagabond: chuyến du hành (anh Việt 30/12/2026). Cứ mỗi số tiền là tới một hành tinh, đủ hành tinh thì quà tự vào Ví
     rồi đi chuyến mới. Số do máy chủ đếm từ hoá đơn. Nằm ở Trang chính, tách hẳn vé quà ở Ví quà. */
  /* Bản đồ quỹ đạo cho số điểm dừng bất kỳ, THUẦN: các cung quanh ngôi sao đích, đi hết cung ngoài thì vòng vào cung trong.
     Trả { rong, cao, sao, co (cỡ hành tinh), cung: [[rx, ry]], o: [[x, y]], doan(k): đường bay qua k điểm đầu }. */
  function hinhQuyDao(n) {
    const RONG = 360, CAO = 448, SX = 284, SY = 346, k = n <= 4 ? 1 : n <= 11 ? 2 : n <= 20 ? 3 : 4, buoc = k > 1 ? Math.min(92, 150 / (k - 1)) : 0;
    const cung = [], dai = [], G0 = Math.PI * 1.02, G1 = Math.PI * 1.5;
    for (let i = 0; i < k; i++) {
      const rx = (k === 1 ? 205 : 246) - buoc * i, ry = (k === 1 ? 250 : 300) - buoc * i * 1.1, d = [0];
      for (let t = 1; t <= 90; t++) { const a = G0 + (G1 - G0) * (t - 1) / 90, b = G0 + (G1 - G0) * t / 90; d.push(d[t - 1] + Math.hypot(rx * (Math.cos(b) - Math.cos(a)), ry * (Math.sin(b) - Math.sin(a)))); }
      cung.push([rx, ry]); dai.push(d);
    }
    /* Chia điểm dừng theo độ dài từng cung để khoảng cách gần đều nhau. */
    const tong = dai.reduce((a, d) => a + d[90], 0); let da = 0, luy = 0;
    const o = [], diem = [], chia = dai.map((d, i) => { luy += d[90]; const c = i === k - 1 ? n - da : Math.round(n * luy / tong) - da; da += c; return c; });
    const co = Math.max(34, Math.min(62, Math.min(...chia.map((c, i) => dai[i][90] / Math.max(1, c - 1))) - 8, k > 1 ? buoc - 6 : 62));
    const tai = (i, g) => [SX + cung[i][0] * Math.cos(g), SY + cung[i][1] * Math.sin(g)];
    chia.forEach((c, i) => {
      const xuoi = i % 2 === 0;
      for (let t = 0; t <= 90; t++) diem.push(tai(i, G0 + (G1 - G0) * (xuoi ? t : 90 - t) / 90));
      const dau = diem.length - 91;
      for (let m = 0; m < c; m++) {
        const xa = dai[i][90] * (c === 1 ? .5 : m / (c - 1)); let t = 0; while (t < 90 && (xuoi ? dai[i][t] : dai[i][90] - dai[i][90 - t]) < xa - .01) t++;
        o.push(diem[dau + t].concat(dau + t));
      }
      if (i < k - 1) {
        const a = diem[diem.length - 1], b = tai(i + 1, xuoi ? G1 : G0), r = Math.hypot(a[0] - b[0], a[1] - b[1]) / 2, mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2;
        for (let t = 1; t < 16; t++) { const g = Math.PI * t / 16; diem.push(xuoi ? [mx + r * .8 * Math.sin(g), my - r * Math.cos(g)] : [mx - r * Math.cos(g), my + r * .8 * Math.sin(g)]); }
      }
    });
    diem.push([SX, SY]);
    const ve = (a, b) => 'M' + diem.slice(a, b).map(d => d[0].toFixed(1) + ' ' + d[1].toFixed(1)).join('L');
    return { rong: RONG, cao: CAO, sao: [SX, SY], co, cung, o: o.map(d => d.slice(0, 2)), doan: c => c ? ve(0, o[c - 1][2] + 1) : '', con: c => ve(c ? o[c - 1][2] : 0) };
  }
  /* v1407 (anh Việt chọn 02/01/2027): bill quầy vừa thu tiền thì hành tinh hiện ngay, mờ, ghi Chờ. Chọn quà vẫn theo hành tinh đã xác nhận. */
  const choGhi = d => Math.max(0, Math.min(d.can - d.co, Number(d.cho_ghi) || 0));
  const ANH_HC = '/assets/vagabond/web_order/ho-chieu/';
  function veDuong(d) {
    const H = hinhQuyDao(d.can), ban = tao('div', '', 'hc-ban' + (H.co < 46 ? ' day' : '')), ve = tao('div', '', 'hc-ve'), ds = tao('ol', '', 'hc-o'), het = d.het && d.co < d.can, toi = d.co + choGhi(d);
    const dat = (e, x, y) => { e.style.left = (x / H.rong * 100).toFixed(2) + '%'; e.style.top = (y / H.cao * 100).toFixed(2) + '%'; return e; };
    const vong = (rx, ry, mo) => '<ellipse cx="' + H.sao[0] + '" cy="' + H.sao[1] + '" rx="' + rx + '" ry="' + ry + '" opacity="' + mo + '"/>';
    ve.setAttribute('aria-hidden', 'true');
    ban.style.backgroundImage = 'url("' + anhO('anh_hc_troi', ANH_HC + 'troi.webp?v=1224') + '")';
    let quy = ''; for (let r = 62; r < 500; r += 46) if (!H.cung.some(c => Math.abs(c[0] - r) < 20)) quy += vong(r, 300 - 1.1 * (246 - r), .22);
    ve.innerHTML = '<svg viewBox="0 0 ' + H.rong + ' ' + H.cao + '" fill="none"><g stroke="#F7F2CE" stroke-width="1">' + quy + H.cung.map(c => vong(c[0], c[1], .5)).join('') + '</g>'
      + '<path d="' + H.con(d.co) + '" stroke="#F7F2CE" stroke-width="2" stroke-dasharray="1 7" stroke-linecap="round"/>' + (d.co ? '<path d="' + H.doan(d.co) + '" stroke="#EE6A2B" stroke-width="3.5" stroke-linecap="round"/>' : '') + '</svg>';
    for (let i = 0; i < d.can; i++) {
      const co = i < toi, cho = co && i >= d.co, li = dat(tao('li', '', cho ? 'cho' : co ? 'co' : i === toi && !het ? 'ke' : ''), H.o[i][0], H.o[i][1]);
      li.style.width = (H.co / H.rong * 100).toFixed(2) + '%';
      if (co) {
        const a = tao('img'); a.src = anhO('anh_hc_hanh_tinh_' + i % 10, ANH_HC + 'hanh-tinh-' + i % 10 + '.webp?v=1224'); a.alt = ''; a.width = a.height = 176;
        li.append(a, cho ? tao('span', C('tv1407_cho', 'Chờ'), 'hc-cho') : tao('time', String(d.ngay[i] || '').slice(0, 5)));
      } else li.append(tao('span', String(i + 1), 'hc-trong'));
      ds.append(li);
    }
    const dich = dat(tao('button', '', 'hc-dich'), H.sao[0], H.sao[1]);
    dich.type = 'button'; dich.setAttribute('aria-haspopup', 'dialog'); dich.setAttribute('aria-label', C('tv1224_xem_qua', 'Xem quà của hộ chiếu'));
    dich.onclick = () => moQuaHc(d);
    dich.style.backgroundImage = 'url("' + anhO('anh_hc_sao', ANH_HC + 'sao.webp?v=1224') + '")';
    dich.append(tao('b', d.tu_chon && d.vong && !d.het ? C('tv1224_nut_chon', 'Chọn quà') : C('tv1219_qua', 'Xem quà')));
    ban.append(ve, ds, dich);
    return ban;
  }
  /* Hộp quà của ngôi sao đích (anh Việt yêu cầu 30/12/2026): bấm mới thấy ảnh món. Chương trình có từ hai món thì khách chọn một; chưa đủ hành tinh thì chỉ xem. */
  function moQuaHc(d) {
    const mon = d.mon || [], chon = !!(d.tu_chon && d.vong && !d.het), con = d.can - d.co - choGhi(d), hop = tao('dialog', '', 'tv hc-hop'), nut = tao('button', C('tv1224_nhan', 'Nhận quà'), 'hc-nhan'), loi = tao('p', '', 'hc-loi');
    const tieu = tao('h3', chon ? C('tv1224_chon', 'Chọn 1 món quà') : C('tv1224_qua_cua', 'Quà của hộ chiếu')), dong = tao('button', '', 'hc-dong');
    /* Mọi món nằm gọn trong khung, cột bằng nhau, ảnh trên tên dưới như thẻ bánh ở trang đặt (anh Việt 30/12/2026). */
    const ds = tao('div', '', 'hc-mon'), cot = mon.length === 4 ? 2 : Math.min(3, mon.length || 1), nutMon = [];
    let ma = '';
    const bo = () => { if (hop.close && hop.open) hop.close(); hop.remove(); };
    tieu.id = 'hc-hop-ten'; hop.setAttribute('aria-labelledby', tieu.id); loi.setAttribute('role', 'alert');
    dong.type = nut.type = 'button'; dong.onclick = bo; dong.setAttribute('aria-label', C('tv1224_dong', 'Đóng'));
    dong.innerHTML = '<svg class="dau-x" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 5l14 14M19 5L5 19"/></svg>';
    hop.addEventListener('close', () => hop.remove());
    hop.addEventListener('click', e => { if (e.target === hop) bo(); });
    ds.style.gridTemplateColumns = 'repeat(' + cot + ',minmax(0,1fr))'; if (cot === 1) ds.className += ' mot';
    mon.forEach(m => {
      const o = tao(chon ? 'button' : 'div', '', 'hc-m' + (m.het ? ' het' : '')), khung = tao('span', '', 'hc-ph'), chu = tao('span', '', 'hc-ten');
      if (/^\/(files|assets)\//.test(m.anh || '')) { const a = tao('img'); a.src = m.anh; a.alt = ''; khung.append(a); } else khung.append(tao('i'));
      chu.append(tao('strong', (m.sl > 1 ? so(m.sl) + '\u00a0' : '') + m.ten));
      if (m.het) chu.append(tao('small', C('tv1224_mon_het', 'Tạm hết')));
      o.append(khung, chu); ds.append(o);
      if (!chon) return;
      o.type = 'button'; o.disabled = !!m.het; o.setAttribute('aria-pressed', 'false'); nutMon.push(o);
      o.onclick = () => { ma = m.ma; nut.disabled = false; loi.textContent = ''; nutMon.forEach(b => b.setAttribute('aria-pressed', b === o ? 'true' : 'false')); };
    });
    hop.append(dong, tieu, tao('p', d.het ? C('tv1224_het', 'Chương trình đã phát hết quà. Trân trọng cảm ơn Quý khách.') : chon ? C('tv1224_moi_chon', 'Món quà Quý khách chọn sẽ vào Ví quà và không đổi lại được.')
      : con <= 0 ? (choGhi(d) ? C('tv1407_du_cho', 'Quý khách đã đủ {can} hành tinh. Quà sẽ mở khi các hành tinh được xác nhận.', { can: d.can }) : '') : d.tu_chon ? C('tv1224_xem', 'Còn {con} hành tinh nữa, Quý khách được chọn 1 trong {so} món quà.', { con, so: mon.length }) : C('tv1224_xem_mot', 'Còn {con} hành tinh nữa, món quà này sẽ vào Ví của Quý khách.', { con }), 'hc-hc'), ds, loi);
    if (chon) {
      nut.disabled = true;
      nut.onclick = async () => {
        nut.disabled = true; loi.textContent = '';
        try {
          const r = await api('ho_chieu.chon_qua', { ct: d.ct, mon: ma, vong: d.vong });
          if (!r.ok) throw new Error(lyDo[r.ly_do] || C('tv1224_loi_chon', 'Chưa nhận được quà. Quý khách vui lòng thử lại.'));
          bo();
          const m = await api('toi'); if (m.ok) veHoSo(m);
          moTab('vi'); bao(C('tv1224_da_nhan', 'Quà {qua} đã vào Ví của Quý khách.', { qua: r.qua }));
        } catch (e) { nut.disabled = false; loi.textContent = e.message; }
      };
      hop.append(nut);
    }
    document.body.append(hop);
    if (hop.showModal) hop.showModal(); else hop.setAttribute('open', '');
  }
  function veHoChieu(h, o) {
    if (!o) return;
    o.replaceChildren(); an(o, !h);
    if (!h) return;
    const s1 = tao('section', '', 'hc'); s1.setAttribute('data-ho-chieu', '');
    h.duong.forEach((d, i) => {
      const qua = String(d.qua || '').replace(/(^|, )(\d+) /g, '$1$2\u00a0');
      const dau = tao('div', '', 'hc-dau'), chu = tao('div', '', 'hc-chu'), khoi = tao('div', '', 'hc-khoi');
      if (!i) { const hinh = tao('img', '', 'hc-bia'); hinh.src = anhO('anh_hc_bia', ANH_HC + 'bia.webp?v=1224'); hinh.alt = 'Le Passeport Vagabond'; hinh.width = 720; hinh.height = 1000; dau.append(hinh); }
      const cho = choGhi(d), con = d.can - d.co - cho;
      chu.append(tao('p', C('tv1219_ten', 'Hộ chiếu bánh'), 'nhan'), tao('p', C('tv1224_so_dau', '{co}/{can} hành tinh', { co: d.co + cho, can: d.can }), 'hc-so'),
        tao('p', con <= 0 ? (cho ? C('tv1407_du_cho', 'Quý khách đã đủ {can} hành tinh. Quà sẽ mở khi các hành tinh được xác nhận.', { can: d.can }) : d.het ? C('tv1224_het', 'Chương trình đã phát hết quà. Trân trọng cảm ơn Quý khách.') : d.tu_chon ? C('tv1224_du_chon', 'Quý khách đã đủ {can} hành tinh và được chọn 1 trong {so} món quà.', { can: d.can, so: (d.mon || []).length }) : C('tv1219_du', 'Quý khách đã đủ {can} hành tinh. Quà {qua} đang được chuyển vào Ví.', { can: d.can, qua }))
          : d.het ? C('tv1224_het', 'Chương trình đã phát hết quà. Trân trọng cảm ơn Quý khách.') : d.tu_chon ? C('tv1224_con_chon', 'Còn {con} hành tinh nữa để chọn 1 trong {so} món quà.', { con, so: (d.mon || []).length }) : C('tv1219_con', 'Còn {con} hành tinh nữa để nhận {qua}.', { con, qua })));
      if (cho) chu.append(tao('p', C('tv1407_dang_cho', '{so} hành tinh đang chờ xác nhận, thường xong trong ngày.', { so: cho }), 'hc-doi'));
      if (d.da_doi) chu.append(tao('p', C('tv1224_da_doi', 'Đã nhận {so} phần quà', { so: so(d.da_doi) }), 'hc-doi'));
      if (d.tu_chon && d.vong && !d.het) { const b = tao('button', C('tv1224_nut_chon', 'Chọn quà'), 'nut-vien cyan'); b.type = 'button'; b.onclick = () => moQuaHc(d); chu.append(b); }
      dau.append(chu);
      khoi.append(dau, veDuong(d), tao('p', C('tv1219_ghi', 'Một hành tinh tương đương {tien}đ giá trị hoá đơn, không gồm phí giao, cộng dồn qua các hoá đơn mang số điện thoại của Quý khách. Đủ {can} hành tinh, Quý khách nhận quà và bắt đầu chuyến mới.', { tien: so(d.moi_dau), can: d.can }), 'hc-luat'));
      s1.append(khoi);
    });
    o.append(s1);
  }
  /* Tên chương trình là cụm chữ đã vẽ; trình đọc màn hình đọc đúng tên. Chương trình khác thì ghi tên như thường. */
  const TEN_VE = { cadeau: 'Le Petit Cadeau', passeport: 'Le Passeport Vagabond' };
  function cumTen(k) { const e = tao('span', '', 'ten-ct ' + k); e.setAttribute('role', 'img'); e.setAttribute('aria-label', TEN_VE[k]); return e; }
  function tenVe(v) {
    const h = tao('h3', TEN_VE[v.hieu] ? '' : v.ten || '', 've-ten');
    if (TEN_VE[v.hieu]) h.append(cumTen(v.hieu));
    return h;
  }
  /* Quà là món: ảnh món, và nút để hệ thống tự đưa món vào đơn kế tiếp. Thu ngân không gõ mã. */
  function veQuaMon(v, ve, dau, phai) {
    const m = v.mon[0];
    if (/^\/(files|assets)\//.test(m.anh || '')) { const a = tao('img', '', 've-anh'); a.src = m.anh; a.alt = m.ten; dau.append(a); }
    phai.insertBefore(tao('p', v.mon.map(x => so(x.sl) + ' ' + x.ten).join(', '), 've-mon'), phai.children[1] || null);
    if (v.trang_thai !== 'dung_duoc') return;
    const o = tao('div', '', 've-dung');
    if (v.chon) {
      o.append(tao('p', C('tv1218_da_chon', 'Đã chọn. Trong 24 giờ tới, món quà tự có trong đơn đặt trên web hoặc hoá đơn tại cửa hàng của Quý khách.'), 'phu nho'));
      const di = tao('a', C('tv1218_dat_banh', 'Đặt bánh'), 'nut-vien cyan'); di.href = '/'; o.append(di);
    }
    const b = tao('button', v.chon ? C('tv1218_de_sau', 'Để dùng sau') : C('tv1218_dung', 'Dùng cho đơn kế tiếp'), 'nut-vien' + (v.chon ? '' : ' cyan'));
    b.type = 'button'; b.setAttribute('data-chon', v.ma);
    b.onclick = async () => {
      b.disabled = true;
      try {
        const r = await api('qua_qr.chon', { ma: v.ma, bat: v.chon ? 0 : 1 });
        if (!r.ok) throw new Error(lyDo[r.ly_do] || C('tv1218_loi_chon', 'Chưa chọn được phần quà. Quý khách vui lòng thử lại.'));
        const d = await api('toi'); if (d.ok) { duLieu = d; veVi(d); }
        bao('');
      } catch (e) { b.disabled = false; bao(e.message, true); }
    };
    o.append(b); ve.append(o);
  }

  /* ---------- The Vagabond Club (v658, anh Việt chốt thiết kế 14/11/2026) ----------
     Bốn khối dựng từ số máy chủ gửi (the_le), trang không tự đặt số:
       J1c hành trình hạng (lõi góc trên trái, hạng cao gần lõi), khung chi
       tiêu 12 tháng; T1 thẻ hạng vuốt ngang (kèm AMBASSADOR do Vagabond mời);
       U3 dòng thời gian hạn điểm theo từng lần tích.
     Luật ngắt dòng: mỗi cụm (số kèm đơn vị, tên hạng, "tại đây") bọc trong
     span.cum (white-space: nowrap), chỗ ngắt đặt chủ động. */
  const pt = v => (Math.round((Number(v) || 0) * 10) / 10).toLocaleString('vi-VN') + '%';
  const dong = v => so(v) + 'đ';
  /* Ghép câu có chỗ trống {k}: chữ thường để nguyên, giá trị bọc cụm không ngắt. */
  function ghepCum(el, mau, thay) {
    el.replaceChildren();
    String(mau).split(/(\{[a-z_]+\})/).forEach(m => {
      const k = /^\{([a-z_]+)\}$/.exec(m);
      if (k) { if (thay[k[1]] != null && thay[k[1]] !== '') el.append(tao('span', String(thay[k[1]]), 'cum')); }
      else if (m) el.append(chuTho(m));
    });
    return el;
  }
  const chuTho = t => (document.createTextNode ? document.createTextNode(t) : tao('span', t));
  const chip = (chu, lop) => tao('span', chu, 'cl-chip' + (lop ? ' ' + lop : ''));
  const hoaTiet = lop => { const i = tao('i', '', 'cl-mo ' + lop); i.setAttribute('aria-hidden', 'true'); return i; };
  function quaSn(tl, ten) {
    const q = tl && tl.qua_sn;
    return q && (q.hang || []).indexOf(String(ten || '').trim().toUpperCase()) >= 0 ? q : null;
  }
  /* MỘT nguồn cho lời hứa quà sinh nhật (Codex #567): ghi chú thể lệ và thẻ Hoàn thiện hồ sơ
     của khách cũ cùng đọc. Chỉ nói "bánh" khi chương trình tặng trọn một bánh trong nhóm món
     (có nhom); ưu đãi khác nói đúng tên chương trình. Lịch gửi và hạn mã theo máy chủ:
     Ví quà theo tháng thì nhận trong tháng; còn lại gửi trước N ngày hoặc đúng ngày.
     Trả các cụm [khoá chữ, mặc định, giá trị thay]. */
  function cumQuaSn(q) {
    const ra = [];
    if (q.nhom) {
      ra.push(['tv658_qsn_2', '1 bánh nhóm {nhom},', { nhom: q.nhom }]);
      if (Number(q.toi_da) > 0) ra.push(['tv658_qsn_3', 'tối đa {tien},', { tien: dong(q.toi_da) }]);
    } else ra.push(['tv659_qsn_ten', '{ten},', { ten: q.ten || C('tv659_uu_dai_sn', 'ưu đãi sinh nhật') }]);
    if (q.lich === 'thang') {
      ra.push(['tv658_qsn_thang', 'nhận mã trong tháng sinh nhật,', {}], ['tv658_qsn_thang_han', 'dùng tới hết tháng.', {}]);
    } else {
      const truoc = Number(q.truoc) || 0;
      ra.push(truoc > 0 ? ['tv658_qsn_gui', 'mã gửi qua Zalo {ngay} trước sinh nhật,', { ngay: truoc + ' ' + C('tv658_ngay', 'ngày') }]
        : ['tv658_qsn_gui_dung', 'mã gửi qua Zalo đúng ngày sinh nhật,', {}]);
      ra.push(['tv658_qsn_han', 'dùng trong {ngay}.', { ngay: (Number(q.han) || 1) + ' ' + C('tv658_ngay', 'ngày') }]);
    }
    return ra;
  }

  /* v1220 Birthday Concierge, trợ lý riêng nhắc tiệc (anh Việt 30/12/2026): các ngày đang nhắc, thêm ngày, mọi ngày khách từng đặt bánh
     trong lịch sử mua, rồi gợi ý bánh cho dịp gần nhất. Khách đã đặt thì chỉ báo đã nhận đơn. */
  let snVe = null, snChon = { nguoi: 0, ngan_sach: 0 }; /* lần vẽ gần nhất và lựa chọn khách vừa bấm, không chờ máy chủ trả về */
  let snMoForm = false, snHet = false; /* đang mở ô thêm ngày; đang xem hết lịch sử */
  const SN_DAU = 5;
  function dongNgay(x, chinh, phu, nut) {
    const li = tao('li', '', 'sn-dong'), chu = tao('div', '', 'sn-dong-chu');
    chu.append(tao('b', chinh)); if (phu) chu.append(tao('span', phu));
    li.append(tao('time', x.ngay_hien, 'sn-ngay'), chu); if (nut) li.append(nut);
    return li;
  }
  function nutNgay(chuNut, thuoc, viec, ten) {
    const b = tao('button', chuNut, 'nut-vien sn-nut'); b.type = 'button'; b.setAttribute(thuoc, ''); if (ten) b.setAttribute('aria-label', ten);
    b.onclick = () => doiNgay(b, viec[0], viec[1]);
    return b;
  }
  async function doiNgay(nut, viec, a) {
    nut.disabled = true; const luot = ++luotSn;
    try {
      const r = await api(viec, a);
      if (!r.ok) throw new Error(lyDo[r.ly_do] || C('tv1225_loi', 'Chưa lưu được ngày này. Quý khách vui lòng thử lại.'));
      if (viec === 'them_ngay_nhac') snMoForm = false;
      if (luot === luotSn) veSinhNhat(r.sinh_nhat);
      bao('');
    } catch (e) { nut.disabled = false; bao(e.message, true); }
  }
  function formNgay() {
    const f = tao('form', '', 'sn-form'), chon = (id, nhan, tu, den) => {
      const l = tao('label'), o = tao('select'); o.id = id; l.append(tao('span', nhan, 'nhan'));
      const dau = tao('option', nhan); dau.value = ''; o.append(dau);
      for (let k = tu; k <= den; k++) { const c = tao('option', String(k)); c.value = String(k); o.append(c); }
      l.append(o); return [l, o];
    };
    const ten = oNhap(C('tv1225_ten_dip', 'Tên dịp, ví dụ: Sinh nhật mẹ'), 'sn-ten', '', 'text', { maxlength: 40 }), oTen = ten.children[1];
    const [lNgay, ngay] = chon('sn-ngay', C('tv1225_ngay', 'Ngày'), 1, 31), [lThang, thang] = chon('sn-thang', C('tv1225_thang', 'Tháng'), 1, 12);
    const luu = tao('button', C('tv1225_luu', 'Lưu ngày này'), 'nut-vien cyan'); luu.type = 'submit';
    const hang = tao('div', '', 'sn-hai'); hang.append(lNgay, lThang); f.append(ten, hang, luu);
    f.onsubmit = e => {
      e.preventDefault();
      if (!ngay.value || !thang.value) { bao(lyDo.ngay_nhac_khong_dung, true); return; }
      doiNgay(luu, 'them_ngay_nhac', { ngay: ngay.value, thang: thang.value, ten: oTen.value });
    };
    return f;
  }
  const conNgay = n => n > 0 ? C('tv1225_con', 'còn {con} ngày', { con: so(n) }) : C('tv1225_hom_nay', 'hôm nay');
  function veCacNgay(s, g) {
    if (s.nhac.length) {
      const ds = tao('ul', '', 'sn-ds-ngay'); ds.setAttribute('data-dang-nhac', '');
      s.nhac.forEach(x => ds.append(dongNgay(x, x.ma ? x.ten : C('tv1225_sn', 'Sinh nhật Quý khách'), conNgay(x.con),
        x.ma ? nutNgay(C('tv1225_bo', 'Bỏ'), 'data-bo-ngay', ['bo_ngay_nhac', { ma: x.ma }], C('tv1225_bo_ngay', 'Bỏ nhắc {ten} {ngay}', { ten: x.ten, ngay: x.ngay_hien })) : null)));
      g.append(ds);
    } else g.append(tao('p', C('tv1225_rong', 'Chưa có ngày nào. Quý khách thêm sinh nhật người thân, ngày kỷ niệm để được nhắc trước mỗi năm.'), 'phu'));
    if (s.them_duoc) {
      const f = formNgay(), them = tao('button', C('tv1225_them', 'Thêm ngày để nhắc'), 'nut-vien cyan sn-them'); them.type = 'button'; them.setAttribute('data-them-ngay', '');
      an(f, !snMoForm); an(them, snMoForm);
      them.onclick = () => { snMoForm = true; an(f, false); an(them, true); };
      g.append(them, f);
    }
    g.append(tao('p', s.kenh === 'zalo' ? C('tv1225_kenh_zalo', 'The Vagabond nhắc Quý khách qua Zalo trước mỗi dịp.')
      : s.kenh === 'can_dong_y' ? C('tv1225_kenh_dong_y', 'Để được nhắc qua Zalo, Quý khách bật nhận tin Zalo trong mục Hồ sơ.')
        : C('tv1225_kenh_trang', 'Lời nhắc và gợi ý bánh hiện tại trang này trước mỗi dịp 30 ngày.'), 'phu nho'));
    if (!s.da_mua.length) return;
    const ls = tao('ul', '', 'sn-ds-ngay'); ls.setAttribute('data-da-mua', '');
    s.da_mua.slice(0, snHet ? undefined : SN_DAU).forEach(x => ls.append(dongNgay(x, x.banh, x.nam.join(', '),
      x.dang_nhac ? tao('span', C('tv1225_dang', 'Đang nhắc'), 'chip-tt xanh')
        : s.them_duoc ? nutNgay(C('tv1225_nhac', 'Nhắc'), 'data-nhac-ngay', ['them_ngay_nhac', { ngay: x.ngay, thang: x.thang, ten: '' }], C('tv1225_nhac_ngay', 'Nhắc ngày {ngay}', { ngay: x.ngay_hien })) : null)));
    g.append(tao('h3', C('tv1225_da_mua', 'Những ngày Quý khách đã đặt bánh'), 'sn-tieu'), ls);
    if (!snHet && s.da_mua.length > SN_DAU) {
      const b = tao('button', C('tv1225_xem_het', 'Xem tất cả {so} ngày', { so: s.da_mua.length }), 'nut-vien sn-them'); b.type = 'button'; b.setAttribute('data-xem-het', '');
      b.onclick = () => { snHet = true; veSinhNhat(snVe); }; g.append(b);
    }
  }
  function veSinhNhat(s) {
    const g = tim('sinh-nhat'); if (!g) return;
    snVe = s; snChon = { nguoi: Number((s || {}).nguoi) || 0, ngan_sach: Number((s || {}).ngan_sach) || 0 };
    an(g, !s); g.replaceChildren(); if (!s) return;
    /* Banner Birthday Concierge: cụm chữ, dịp gần nhất còn bao nhiêu ngày, bellboy ôm hộp bánh. */
    const bia = tao('div', '', 'sn-bia'), ten = tao('span', '', 'ten-ct concierge'), hinhBia = tao('img'), ngay = String(s.ngay || '').slice(0, 5);
    ten.setAttribute('role', 'img'); ten.setAttribute('aria-label', 'Birthday Concierge');
    hinhBia.src = anhO('anh_tv_bellboy', '/assets/vagabond/web_order/hoa-tiet/bellboy.webp?v=1225'); hinhBia.alt = ''; hinhBia.width = 1000; hinhBia.height = 720;
    g.append(bia); bia.append(ten, tao('p', !s.nhac.length ? C('tv1225_moi', 'Quý khách thêm ngày, The Vagabond nhớ giúp')
      : s.con ? (s.ten ? C('tv1225_con_dip', 'Còn {con} ngày tới {ten} {ngay}', { con: s.con, ten: s.ten, ngay }) : C('tv1220_con', 'Còn {con} ngày tới sinh nhật {ngay}', { con: s.con, ngay }))
        : s.ten ? C('tv1225_nay_dip', 'Hôm nay là {ten}', { ten: s.ten }) : C('tv1220_nay', 'Chúc mừng sinh nhật Quý khách')), hinhBia);
    g.append(tao('h2', C('tv1220_ten', 'Trợ lý riêng nhắc tiệc cho bạn')));
    veCacNgay(s, g);
    if (!s.gan) return;
    if (s.da_dat) {
      g.append(tao('h3', C('tv1220_da_dat', 'The Vagabond đã nhận đơn bánh cho dịp này'), 'sn-tieu'), tao('p', C('tv1220_da_dat_chu', 'Quý khách sẽ không nhận thêm lời nhắc cho dịp này.'), 'phu nho'));
      return;
    }
    g.append(tao('h3', C('tv1225_goi_y', 'Gợi ý bánh cho ngày {ngay}', { ngay }), 'sn-tieu'));
    const nhom = (khoa, nhan, ds) => {
      const o = tao('div', '', 'chips');
      ds.forEach(([v, chu]) => {
        const b = tao('button', chu); b.type = 'button'; b.setAttribute('data-sn-' + khoa, v); b.setAttribute('aria-pressed', snChon[khoa === 'nguoi' ? 'nguoi' : 'ngan_sach'] === v ? 'true' : 'false');
        b.onclick = () => {
          snChon[khoa === 'nguoi' ? 'nguoi' : 'ngan_sach'] = v;
          [...o.children].forEach(x => x.setAttribute('aria-pressed', x === b ? 'true' : 'false'));
          chonSinhNhat(snChon.nguoi, snChon.ngan_sach);
        };
        o.append(b);
      });
      g.append(tao('p', nhan, 'nhan'), o);
    };
    nhom('nguoi', C('tv1220_nguoi', 'Số người'), [[0, C('tv1220_tat_ca', 'Tất cả')]].concat([4, 8, 12, 20].map(n => [n, C('tv1220_toi', 'Tới {n} người', { n: n })])));
    nhom('tien', C('tv1220_tien', 'Ngân sách'), [[0, C('tv1220_moi_gia', 'Mọi mức giá')]].concat([700000, 1000000, 1500000].map(n => [n, C('tv1220_duoi', 'Tới {tien}', { tien: dong(n) })])));
    if (!s.banh.length) {
      g.append(tao('p', C('tv1220_het', 'Chưa có bánh phù hợp còn nhận được cho dịp này. Quý khách vui lòng chọn số người hoặc ngân sách khác.'), 'phu'));
      return;
    }
    g.append(tao('p', C('tv1220_nhan', 'Các bánh còn nhận đặt, nhận ngày {ngay}.', { ngay: s.nhan }), 'phu nho'));
    const ds = tao('div', '', 'sn-ds');
    s.banh.forEach(b => {
      const a = tao('a', '', 'sn-banh'); a.href = b.link;
      const hinh = tao('span', '', 'sn-hinh');
      if (/^(https:\/\/|\/(files|assets)\/)/.test(b.anh || '')) { const i = tao('img'); i.src = b.anh; i.alt = ''; i.loading = 'lazy'; hinh.append(i); }
      const chu = tao('span', '', 'sn-chu');
      chu.append(tao('b', b.ten), tao('small', [b.cm ? b.cm + ' cm' : '', b.nguoi ? C('tv1220_phan', '{a} tới {b} người', { a: b.nguoi[0], b: b.nguoi[1] }) : ''].filter(Boolean).join(' · ')), tao('span', dong(b.gia), 'sn-gia'));
      a.append(hinh, chu, tao('span', C('tv1220_dat', 'Đặt bánh'), 'sn-dat')); ds.append(a);
    });
    g.append(ds);
  }
  let luotSn = 0;
  async function chonSinhNhat(nguoi, tien) {
    const luot = ++luotSn;
    try {
      const r = await api('goi_y_sinh_nhat', { nguoi: nguoi, ngan_sach: tien });
      if (luot !== luotSn) return; /* khách đã bấm lựa chọn khác, bỏ câu trả lời cũ */
      if (!r.ok) throw new Error(lyDo[r.ly_do] || C('tv1220_loi', 'Chưa tải được gợi ý bánh. Quý khách vui lòng thử lại sau.'));
      veSinhNhat(r.sinh_nhat);
    } catch (e) { if (luot === luotSn) { veSinhNhat(snVe); bao(e.message, true); } }
  }

  /* J1c: lõi ở góc, mỗi hạng theo chi tiêu một cung, hạng cao gần lõi nhất. */
  function veHanhTrinh(tl, hang, td) {
    const k = tim('hanh-trinh'), ve = tim('ht-ve');
    const ds = ((tl && tl.hang) || []).slice();
    an(k, !ds.length);
    if (!ds.length) return;
    ve.replaceChildren();
    const cao = ds.slice().reverse();
    const tenHien = (hang && hang.ten_hang) || '';
    const viTri = cao.findIndex(h => h.ten_hang === tenHien);
    /* Hạng do Vagabond mời (AMBASSADOR) không nằm trên vòng chi tiêu nào: không vẽ hành trình. */
    if (tenHien && viTri < 0) { an(k, true); return; }
    const loi = tao('span', '', 'ht-loi'); loi.append(tao('span', C('tv658_loi', 'LÕI'), 'ht-loi-chu'));
    ve.append(loi);
    let day = 0;
    cao.forEach((h, i) => {
      const r = 150 + 110 * i, goc = (35 + 13.5 * i) * Math.PI / 180;
      const x = Math.round(r * Math.cos(goc)), y = Math.round(r * Math.sin(goc));
      const loai = i === viTri ? 'la' : (viTri >= 0 && i < viTri ? 'tren' : 'duoi');
      const cung = tao('div', '', 'ht-cung ' + loai); cung.style.width = cung.style.height = (2 * r) + 'px';
      const ht = tao('span', '', 'ht-ht ' + loai); ht.style.left = x + 'px'; ht.style.top = y + 'px';
      const nhan = tao('div', '', 'ht-ten-khoi ' + loai); nhan.style.left = (x + (loai === 'la' ? 30 : 22)) + 'px'; nhan.style.top = (y - 22) + 'px';
      nhan.append(tao('span', h.ten_hang || '', 'ht-ten'));
      const moc = Number(h.chi_tieu_tu) || 0;
      /* Dấu chấm giữa là dấu ngăn của thiết kế, không nằm trong chữ biên tập được. */
      const dk = tao('span', '', 'ht-dk');
      dk.append(ghepCum(tao('span', ''), C('tv658_ht_tu', 'từ {tien}'),
        { tien: moc > 0 ? (moc % 1000000 === 0 ? so(moc / 1000000) + ' ' + C('tv658_trieu', 'triệu') : dong(moc)) : '0đ' }), chuTho(' · '),
        ghepCum(tao('span', ''), C('tv658_tich_pt', 'tích {pt}'), { pt: pt(h.tich_diem) }));
      nhan.append(dk);
      if (loai === 'la') nhan.append(chip(C('tv658_ban_o_day', 'Đang ở hạng này'), 'trang'));
      ve.append(cung, ht, nhan);
      day = Math.max(day, y + 70);
    });
    ve.style.height = Math.max(300, day) + 'px';
    ve.setAttribute('aria-label', C('tv658_ht_aria', 'Hành trình hạng: {ds}.', { ds: cao.map(h => h.ten_hang).join(', ') })
      + (viTri >= 0 ? ' ' + C('tv658_ht_aria_la', 'Quý khách đang ở hạng {hang}.', { hang: tenHien }) : ''));
    /* Khung chi tiêu 12 tháng (J1b): chỉ cho hạng xét theo chi tiêu. */
    const khung = tim('ht-chi');
    an(khung, !(viTri >= 0 && td));
    if (!(viTri >= 0 && td)) return;
    const tiep = td.hang_tiep ? ds.find(h => h.ten_hang === td.hang_tiep) : null;
    const den = Number(td.da_mua || 0) + Number(td.con_thieu || 0);
    ghepCum(tim('ht-tieu'), C('tv658_chi_12', 'Chi tiêu {thang}'), { thang: (td.so_thang || 12) + ' ' + C('tv7_thang', 'tháng') });
    const s = tim('ht-so'); s.replaceChildren(tao('span', dong(td.da_mua)));
    if (td.hang_tiep) s.append(tao('span', ' / ' + dong(den), 'mo'));
    tim('ht-thanh').style.width = (td.hang_tiep ? Math.round(Math.max(0, Math.min(1, Number(td.ty_le) || 0)) * 100) : 100) + '%';
    const c = tim('ht-chips'); c.replaceChildren();
    if (td.hang_tiep) {
      c.append(chip(C('tv658_con', 'Còn {tien}', { tien: dong(td.con_thieu) }), 'vien'));
      c.append(chip(C('tv658_vao_vong', 'Vào vòng {hang}', { hang: td.hang_tiep }) + (tiep ? ' · ' + C('tv658_tich_pt', 'tích {pt}', { pt: pt(tiep.tich_diem) }) : ''), 'trang'));
    } else c.append(chip(C('tv658_cao_nhat', 'Đã ở vòng cao nhất'), 'trang'));
  }

  /* T1: mỗi hạng một thẻ, vuốt ngang. Hạng của khách nền xanh, hạng kế tiếp
     viền gạch xanh kèm số còn thiếu, hạng mời nền kem. */
  function veT1(goc, tl, hang, td) {
    if (!goc) return;
    goc.replaceChildren();
    const ds = ((tl && tl.hang) || []).concat((tl && tl.hang_moi) || []);
    an(goc, !ds.length);
    if (!ds.length) return;
    goc.append(tao('p', C('tv658_hang_ql', 'HẠNG VÀ QUYỀN LỢI'), 'cl-nhan'), tao('p', C('tv658_vuot', 'Vuốt ngang để xem từng hạng.'), 'cl-tieu'));
    const day = tao('div', '', 't1-day');
    const tenHien = (hang && hang.ten_hang) || '', tenTiep = (td && td.hang_tiep) || '';
    let dang = 0;
    ds.forEach((h, i) => {
      const la = !!tenHien && h.ten_hang === tenHien, tiep = !la && !!tenTiep && h.ten_hang === tenTiep;
      if (la) dang = i;
      const the = tao('article', '', 't1-the' + (la ? ' la' : '') + (tiep ? ' tiep' : '') + (h.moi ? ' moi-hang' : ''));
      if (!h.moi) the.append(hoaTiet('cl-mo14b'));
      the.append(tao('h3', h.ten_hang || '', 't1-ten'));
      const moc = Number(h.chi_tieu_tu) || 0;
      the.append(ghepCum(tao('p', '', 't1-dk'), h.moi ? C('tv658_do_moi', 'Do Vagabond mời')
        : moc > 0 ? C('tv658_chi_tu', 'Chi từ {tien} trong {thang}') : C('tv658_tu_dau', 'Từ đơn đầu tiên'),
        { tien: moc % 1000000 === 0 ? so(moc / 1000000) + ' ' + C('tv658_trieu', 'triệu') : dong(moc), thang: (h.so_thang_xet || 12) + ' ' + C('tv7_thang', 'tháng') }));
      if (la) the.append(chip(C('tv658_hang_cua_ban', 'Hạng hiện tại'), 'den'));
      else if (tiep && Number(td.con_thieu) > 0) the.append(chip(C('tv658_con', 'Còn {tien}', { tien: dong(td.con_thieu) }), 'vien'));
      const tich = Number(h.tich_diem) || 0, giam = Number(h.giam_gia) || 0;
      const lon = tao('p', '', 't1-so');
      /* Chữ đơn vị là một cụm: không vừa thì xuống dòng nguyên cụm, không tách "mỗi hoá / đơn". */
      if (tich > 0) { lon.append(tao('span', pt(tich), 'cum'), chuTho(' ')); lon.append(tao('small', C('tv658_tich_diem', 'tích điểm'), 'cum')); }
      else if (giam > 0) { lon.append(tao('span', '-' + pt(giam), 'cum'), chuTho(' ')); lon.append(tao('small', C('tv658_moi_hd', 'mỗi hoá đơn'), 'cum')); }
      the.append(lon);
      const chips = tao('div', '', 'cl-chips');
      const q = quaSn(tl, h.ten_hang);
      if (q) chips.append(chip(C('tv658_qua_sn', 'Quà sinh nhật')));
      if (tich > 0 && giam > 0) chips.append(chip(C('tv658_giam_moi', 'Giảm {pt} mỗi hoá đơn', { pt: pt(giam) })));
      (h.dac_quyen || []).filter(t => !(q && t === q.ten)).forEach(t => chips.append(chip(t)));
      if (tich > 0) chips.append(chip(C('tv658_1_diem', '1 điểm = 1đ')));
      if (chips.children.length) the.append(chips);
      day.append(the);
    });
    goc.append(day);
    const cham = tao('div', '', 't1-cham'); cham.setAttribute('aria-hidden', 'true');
    ds.forEach((h, i) => cham.append(tao('span', '', i === dang ? 'on' : '')));
    goc.append(cham);
    day.onscroll = () => {
      const the = day.querySelector('.t1-the');
      const rong = the && the.offsetWidth ? the.offsetWidth + 12 : 262;
      const i = Math.max(0, Math.min(ds.length - 1, Math.round((day.scrollLeft || 0) / rong)));
      Array.prototype.forEach.call(cham.children, (c, j) => { c.className = j === i ? 'on' : ''; });
    };
    /* Cuộn tới đúng vị trí thật của thẻ khách (thẻ rộng theo màn), không đoán bề rộng. */
    const theLa = day.children[dang];
    /* Đích phải trùng đúng một điểm bám của dải (thẻ thường bám mép trái, thẻ cuối bám mép phải),
       nếu lệch thì trình duyệt tự bám lại về thẻ khác khi trang cuộn (khách AMBASSADOR thấy thẻ VOYAGER). */
    if (dang > 0 && theLa && day.scrollTo) {
      const trai = (theLa.offsetLeft || 0) - 20;
      const dich = dang === ds.length - 1 ? trai + 20 + (theLa.offsetWidth || 0) - ((day.clientWidth || 0) - 20) : trai;
      try { day.scrollTo({ left: Math.max(0, dich) }); } catch (e) { /* trình duyệt cũ: để nguyên */ }
    }
    const q = tl.qua_sn;
    if (q && q.nhom) {
      const g = tao('p', '', 't1-ghi');
      g.append(tao('span', C('tv658_qsn_1', 'Quà sinh nhật:'), 'cum'));
      /* Lịch gửi và hạn mã đọc từ kịch bản Zalo Sinh nhật (máy chủ), không cứng trong trang;
         Ví quà theo tháng sinh nhật thì không ghi số ngày (Codex #566 vòng 2). Xem cumQuaSn. */
      cumQuaSn(q).forEach(([k, md, thay]) => g.append(chuTho(' '), ghepCum(tao('span', '', 'cum'), C(k, md), thay)));
      goc.append(g);
    }
  }

  /* U3: mỗi lần tích có hạn riêng; lần sắp hết hạn nhất đứng đầu, tô sáng. */
  function veU3(goc, tl, diem, coPhien) {
    if (!goc) return;
    goc.replaceChildren();
    an(goc, !tl);
    if (!tl) return;
    const lu = tl.luat || {};
    goc.append(hoaTiet('cl-mo16'));
    goc.append(tao('p', C('tv658_dung_the_nao', 'DÙNG ĐIỂM THẾ NÀO'), 'cl-nhan'));
    const tieu = tao('p', '', 'cl-tieu');
    if (Number(lu.han_thang) > 0) {
      tieu.append(tao('span', C('tv658_han_1', 'Mỗi lần tích có hạn'), 'cum'), tao('br', ''),
        ghepCum(tao('span', '', 'cum'), C('tv658_han_2', '{han} riêng.'), { han: lu.han_thang + ' ' + C('tv7_thang', 'tháng') }));
    } else tieu.append(tao('span', C('tv7_han_khac', 'Hạn dùng điểm theo thông báo của cửa hàng.')));
    goc.append(tieu);
    const chips = tao('div', '', 'cl-chips');
    chips.append(chip(C('tv658_1_diem', '1 điểm = 1đ'), 'trang'));
    goc.append(chips);
    /* Câu chuẩn anh Việt chốt: "Áp dụng thanh toán tối đa 50% giá trị đơn hàng". */
    goc.append(ghepCum(tao('p', '', 'u3-tran'), C('tv658_tran', 'Áp dụng thanh toán {tran} {gia_tri}'),
      { tran: C('tv658_toi_da', 'tối đa {pt}', { pt: pt(lu.tran_pt || 50) }), gia_tri: C('tv658_gia_tri', 'giá trị đơn hàng') }));
    (lu.nhan_diem || []).forEach(t => goc.append(tao('p', t, 'u3-nhan')));
    const lt = coPhien ? tl.lan_tich : null;
    if (lt && (lt.ds || []).length) {
      const dong3 = tao('div', '', 'u3-dong');
      const sh = tl.sap_het;
      lt.ds.forEach((x, i) => {
        const moc = tao('div', '', 'u3-moc' + (i === 0 ? ' gan' : ''));
        moc.append(tao('span', '', 'u3-cham'));
        const the = tao('div', '', 'u3-the');
        const trai = tao('div', '');
        trai.append(ghepCum(tao('p', '', 'u3-han'), C('tv658_het_han', 'Hết hạn {ngay}'), { ngay: x.ngay_het }),
          ghepCum(tao('p', '', 'u3-diem'), C('tv658_n_diem', '{diem} điểm'), { diem: so(x.diem) }));
        the.append(trai);
        if (i === 0 && sh && sh.ngay === x.ngay_het && Number(sh.diem) > 0) the.append(chip(C('tv658_dung_som', 'Dùng sớm'), 'xanh'));
        else the.append(ghepCum(tao('span', '', 'u3-tich'), C('tv658_tich_ngay', 'Tích {ngay}'), { ngay: x.ngay_tich }));
        moc.append(the); dong3.append(moc);
      });
      if (lt.khac && Number(lt.khac.so) > 0) {
        const moc = tao('div', '', 'u3-moc khac'); moc.append(tao('span', '', 'u3-cham'));
        const the = tao('div', '', 'u3-the');
        the.append(tao('p', C('tv658_lan_khac', 'Các lần tích khác'), 'u3-khac'), ghepCum(tao('span', '', 'u3-so'), C('tv658_n_diem', '{diem} điểm'), { diem: so(lt.khac.diem) }));
        moc.append(the); dong3.append(moc);
      }
      goc.append(dong3);
    }
    if (coPhien) {
      const tong = tao('div', '', 'u3-tong');
      tong.append(tao('span', C('tv658_tong_co', 'Tổng đang có')), ghepCum(tao('b', ''), C('tv658_n_diem', '{diem} điểm'), { diem: so(diem) }));
      goc.append(tong);
    }
    const ghi = tao('p', '', 'u3-ghi');
    if (Number(lu.han_thang) > 0) ghi.append(ghepCum(tao('span', '', 'cum'), C('tv658_nhac', 'Zalo nhắc trước {ngay}.'), { ngay: (lu.nhac_ngay || 30) + ' ' + C('tv7_ngay', 'ngày') }), chuTho(' '));
    ghi.append(tao('span', C('tv658_hoan', 'Đơn bị huỷ thì điểm tự hoàn.'), 'cum'));
    goc.append(ghi);
  }

  /* Khách chưa đăng nhập cũng xem được hạng và luật điểm (anh Việt 12/11/2026). Lỗi thì ẩn khối. */
  let daNapTheLeDn = false;
  async function theLeDangNhap() {
    if (daNapTheLeDn) return;
    daNapTheLeDn = true;
    try {
      const r = await api('the_le'); const tl = r && r.the_le;
      const ds = (tl && tl.hang) || [];
      an(tim('the-le-dn'), !ds.length);
      veT1(tim('t1-dn'), tl, null, null); veU3(tim('u3-dn'), tl, 0, false);
      const cao = Math.max(0, ...ds.map(h => Number(h.tich_diem) || 0));
      an(tim('cl-tich'), !(cao > 0));
      if (cao > 0) tim('cl-tich-so').textContent = pt(cao);
    } catch (e) { daNapTheLeDn = false; an(tim('the-le-dn'), true); }
  }
  /* Ảnh trang đăng nhập: Marketing tải ở trình biên tập (Banner, chỗ Trang thành viên). Chưa có thì nền trơn. */
  function veAnhClub(ds) {
    [tim('cl-anh-1'), tim('cl-anh-2')].forEach((o, i) => {
      const b = (ds || [])[i] || null;
      const url = b ? String((i === 0 && b.anh_dt) || b.anh || '') : '';
      if (!o) return;
      if (/^(\/files\/|\/assets\/|https:\/\/)[^"'()\s\\]+$/.test(url)) {
        o.style.backgroundImage = 'url("' + url + '")'; o.classList.add('co-anh');
        o.setAttribute('role', 'img'); o.setAttribute('aria-label', (b && (b.mo_ta_anh || b.tieu_de)) || C('tv658_anh_khach', 'Khách của Vagabond'));
      } else { o.style.backgroundImage = ''; o.classList.remove('co-anh'); o.removeAttribute('role'); o.removeAttribute('aria-label'); }
    });
  }

  /* Mua lại (v652): đưa món của đơn cũ vào giỏ trang Chọn bánh (cùng kho phiên
     'vgb-gio-v1' trang /banh đọc lại). Giá, cỡ lấy lại từ danh mục đang bán; món
     đã ngừng bán thì trang Chọn bánh tự bỏ. */
  function muaLai(o) {
    const them = {};
    /* v731: dòng "Chọn bánh màu ..." của đơn cũ không phải món khách tự thêm vào giỏ. Máy chủ
       đánh dấu sẵn (m.mau = [tên màu, cỡ]); trang gom tên màu theo cỡ bánh, gửi kèm dòng bánh
       để trang Chọn bánh chọn lại đúng màu cho từng chiếc. */
    const mauCo = {};
    (o.mon || []).forEach(m => { const id = String(m.ma || '').trim(); const sl = parseInt(m.sl, 10);
      if (Array.isArray(m.mau)) { const co = String(m.mau[1] || ''); for (let i = 0; i < Math.min(99, sl || 0); i++) (mauCo[co] = mauCo[co] || []).push(String(m.mau[0] || '')); return; }
      if (id && sl > 0) them[id] = Math.min(99, (them[id] || 0) + sl); });
    const coMau = Object.keys(mauCo).length > 0;
    const ds = Object.keys(them);
    if (!ds.length) { bao(C('tv7_mua_lai_rong', 'Đơn này không còn món để mua lại.'), true); return; }
    try {
      const kho = window.sessionStorage;
      let d = null;
      try { d = JSON.parse(kho.getItem('vgb-gio-v1') || 'null'); } catch (e) { d = null; }
      if (!d || !Array.isArray(d.gio)) d = { gio: [] };
      ds.forEach(id => {
        const cu = d.gio.find(x => x && x.id === id && x.cm !== 0);
        if (cu) {
          const truoc = parseInt(cu.qty, 10) || 0;
          cu.qty = Math.min(99, truoc + them[id]);
          /* Codex #673: bánh đã có sẵn trong giỏ thì màu của đơn mua lại nối SAU các chiếc đang có.
             Ô đầu để trống cho chiếc cũ giữ nguyên màu; tên màu mới theo cỡ đứng sau. */
          if (coMau) {
            const cuCo = cu.mau_co && typeof cu.mau_co === 'object' ? cu.mau_co : {};
            const cuTen = Array.isArray(cu.mau_ten) ? cu.mau_ten : [];
            const moi = {};
            Object.keys(Object.assign({}, cuCo, mauCo)).forEach(co => {
              const dau = (Array.isArray(cuCo[co]) ? cuCo[co] : cuTen).slice(0, truoc);
              while (dau.length < truoc) dau.push('');
              moi[co] = dau.concat(mauCo[co] || []).slice(0, 99);
            });
            cu.mau_co = moi;
          }
        }
        else d.gio.push(Object.assign({ id, qty: them[id], cm: 1, nguon: 'order' }, coMau ? { mau_co: mauCo } : {}));
      });
      d.luc = Date.now();
      kho.setItem('vgb-gio-v1', JSON.stringify(d));
    } catch (e) { bao(C('tv7_mua_lai_loi', 'Trình duyệt đang chặn lưu giỏ. Quý khách chọn bánh lại ở trang Chọn bánh.'), true); return; }
    location.href = '/';
  }

  /* ---------- trang chính ---------- */
  function veChinh(d) {
    const hs = d.ho_so || {}, hang = d.hang || null;
    tim('vach-trai').textContent = C('tv6_thanh_vien', 'Thành viên');
    tim('vach-phai').textContent = d.ma_tv ? C('tv6_ma_so', 'Mã {ma}', { ma: d.ma_tv }) : '';
    veAnh(tim('av-chinh'), d); veAnh(tim('av-ho-so'), d);
    tim('hang-chip').textContent = (hang && hang.ten_hang) || C('tv6_hang_mac', 'Thành viên');
    tim('ten').textContent = hs.ten || d.ten || (chuWeb("thanh_vien_041a78ae1", "Chào quý khách"));
    tim('tu-nam').textContent = d.tu_thang || d.tu_nam ? C('tv658_tu', 'Thành viên từ {thang}', { thang: d.tu_thang || d.tu_nam }) : '';
    tim('hang').textContent = (hang && hang.ten_hang) || (chuWeb("thanh_vien_b44660fa4", "Thành viên Vagabond"));
    const tl = d.the_le || null, lu = (tl && tl.luat) || {}, td = d.tien_do || null;
    veHanhTrinh(tl, hang, td);
    /* Khối điểm: hạng không dùng điểm (AMBASSADOR, FAMILY, OWNER) thì ẩn cả khối,
       ưu đãi giảm thẳng đã nằm trên thẻ hạng (anh Việt 14/11: khối "0 điểm" vô nghĩa). */
    const dungDuoc = d.diem_dung_duoc !== 0;
    an(tim('khoi-diem'), !dungDuoc);
    tim('diem').textContent = so(d.diem);
    const dc = tim('diem-chu');
    if (dungDuoc) {
      dc.replaceChildren(ghepCum(tao('span', '', 'dong'), C('tv658_tuong_duong', 'Tương đương {tien}.'), { tien: dong(d.diem) }));
      dc.append(ghepCum(tao('span', '', 'dong'), C('tv658_tran', 'Áp dụng thanh toán {tran} {gia_tri}'),
        { tran: C('tv658_toi_da', 'tối đa {pt}', { pt: pt(lu.tran_pt || 50) }), gia_tri: C('tv658_gia_tri', 'giá trị đơn hàng') + '.' }));
    } else dc.textContent = C('tv658_khong_dung', 'Hạng của quý khách được giảm thẳng trên mỗi hoá đơn, không dùng điểm.');
    an(tim('nut-dung-diem'), !dungDuoc);
    const sh = tl && tl.sap_het;
    an(tim('diem-het'), !(dungDuoc && sh && Number(sh.diem) > 0));
    if (sh && Number(sh.diem) > 0) ghepCum(tim('diem-het'), C('tv658_sap_het', '{diem} hết hạn ngày {ngay}. Dùng trước để không mất.', { diem: '{diem}', ngay: '{ngay}' }), { diem: so(sh.diem) + ' ' + C('tv658_diem', 'điểm'), ngay: sh.ngay || '' });
    luotSn++; veSinhNhat(d.sinh_nhat);
    veT1(tim('the-le'), tl, hang, td);
    veU3(tim('dung-diem'), dungDuoc ? tl : null, d.diem, true);
    const muc = d.muc || { du: 0, tong: 5, thieu_qua: [] };
    if (d.muc) ghiCoHoSo(!(d.muc.thieu_qua || []).length);
    /* Anh Việt 14/11/2026: ô Voucher hiện "00" trông như lỗi chữ. Số đếm ghi đúng số, không đệm số 0. */
    /* v731: số đơn là tổng máy chủ đếm, không phải số dòng đang hiện (lịch sử chia trang). */
    tim('so-don').textContent = String(d.so_don != null ? d.so_don : (d.don || []).length);
    tim('so-vc').textContent = String((d.vi || []).filter(v => v.trang_thai === 'dung_duoc').length);
    tim('so-hs').textContent = muc.du + '/' + muc.tong;
    const q = d.qua || {};
    /* Quà chưa nhận thì luôn còn đường nhận: hồ sơ thiếu thì mời cập nhật,
       hồ sơ đã đủ thì nút Nhận voucher (Codex PR #517 vòng 10). */
    const conThieu = (muc.thieu_qua || []).length > 0;
    /* Anh Việt 12/11 và 14/11/2026: quà chào mừng (20.000đ) CHỈ cho khách mới
       đăng ký. Khách cũ thiếu hồ sơ thì thẻ mời nhận QUÀ SINH NHẬT (theo hạng,
       đọc từ the_le.qua_sn); hồ sơ đã đủ thì ẩn thẻ. */
    const khachCu = !q.da_nhan && Number(q.khach_moi) === 0;
    const qsn = khachCu ? quaSn(d.the_le, (d.hang || {}).ten_hang) : null;
    const moi = khachCu ? !!(d.co_ho_so !== false && conThieu) : !!(d.co_ho_so !== false && q.mo && !q.da_nhan);
    an(tim('moi-ho-so'), !moi);
    if (moi && khachCu) {
      tim('moi-gia').textContent = qsn ? C('tv659_moi_gia_sn', 'Quà sinh nhật') : '';
      tim('moi-dem').textContent = C('tv6_ho_so_dem', 'Hồ sơ {du}/{tong}', { du: muc.du, tong: muc.tong });
      /* Lời hứa lấy đúng từ chương trình sinh nhật (cumQuaSn), không tự viết riêng (Codex #567). */
      tim('moi-chu').textContent = qsn
        ? [C('tv659_moi_chu_sn', 'Thêm ngày sinh và đồng ý nhận tin Zalo để nhận quà sinh nhật:')]
          .concat(cumQuaSn(qsn).map(([k, md, thay]) => C(k, md, thay))).join(' ')
        : C('tv659_moi_chu_chuc', 'Thêm ngày sinh và đồng ý nhận tin Zalo để chúng tôi chúc mừng sinh nhật quý khách.');
      an(tim('moi-ho-so').querySelector('[data-di]'), false);
      an(tim('nut-moi-nhan'), true);
    } else if (moi) {
      tim('moi-gia').textContent = soQua(q.uu_dai);
      tim('moi-dem').textContent = C('tv6_ho_so_dem', 'Hồ sơ {du}/{tong}', { du: muc.du, tong: muc.tong });
      tim('moi-chu').textContent = conThieu
        ? C('tv6_moi_chu', 'Thêm ngày sinh và đồng ý nhận tin Zalo để nhận ngay voucher {uu_dai}.', { uu_dai: q.uu_dai || '' })
        : C('tv6_moi_du', 'Hồ sơ đã đủ. Bấm nhận voucher {uu_dai}, dùng ngay hoặc trong {so_ngay} ngày.', { uu_dai: q.uu_dai || '', so_ngay: q.so_ngay || 7 });
      an(tim('moi-ho-so').querySelector('[data-di]'), !conThieu);
      an(tim('nut-moi-nhan'), conThieu);
    }
    tim('diem-vi').textContent = so(d.diem);
    tim('the-tv-hang').textContent = tim('hang-chip').textContent;
    /* Ảnh thẻ quản lý chọn ở Cài đặt hạng thành viên được dùng trước, rồi tới mẫu The Vagabond đã thiết kế, rồi tới thẻ chữ. */
    const maHang = String((hang && hang.ten_hang) || '').trim().toLowerCase(), hinhThe = tim('the-tv-hinh');
    const anhHang = /^\/files\//.test((hang && hang.anh) || '') ? hang.anh : HANG_CO_THE.indexOf(maHang) >= 0 ? '/assets/vagabond/web_order/the-hang/' + maHang + '.webp?v=1223' : '', coThe = !!anhHang;
    if (coThe) { hinhThe.src = anhHang; hinhThe.alt = C('tv1223_the_hang', 'Thẻ thành viên {hang}', { hang: hang.ten_hang }); }
    else hinhThe.removeAttribute('src');
    an(hinhThe, !coThe); tim('the-tv').classList.toggle('co-hinh', coThe);
    tim('the-tv-ma').textContent = d.ma_tv || '';
    tim('the-tv-ten').textContent = [hs.ten || d.ten || '', d.sdt ? String(d.sdt).slice(0, 4) + ' *** ' + String(d.sdt).slice(-3) : ''].filter(Boolean).join(' · ');
    if (d.ma_tv) veQr(tim('qr-tv'), d.ma_tv);
  }

  const HANG_CO_THE = ['explorer', 'voyager', 'vagabonder', 'ambassador', 'family'];

  /* ---------- biểu mẫu hồ sơ (dùng cho cả tab Hồ sơ và bước quà) ---------- */
  function oNhap(nhan, id, gt, kieu, them) {
    const l = tao('label', ''); l.append(tao('span', nhan, 'nhan'));
    const o = tao('input', ''); o.id = id; o.type = kieu || 'text'; o.value = gt == null ? '' : String(gt);
    Object.keys(them || {}).forEach(k => o.setAttribute(k, them[k]));
    l.append(o); return l;
  }
  function chon(id, nhan, tu, den, gt) {
    const s = tao('select', ''); s.id = id; s.setAttribute('aria-label', nhan);
    const dau = tao('option', nhan); dau.value = ''; s.append(dau);
    for (let i = tu; i <= den; i++) { const o = tao('option', String(i)); o.value = String(i); if (String(gt) === String(i)) o.selected = true; s.append(o); }
    s.value = gt ? String(gt) : '';
    return s;
  }
  function veForm(f, d, cheDo) {
    const hs = (d && d.ho_so) || {}, sn = hs.sinh_nhat || {};
    f.replaceChildren();
    /* Mẫu A: bước hồ sơ của luồng quà nói rõ số nào đã xác minh, kèm Đổi số
       (anh Việt 10/11/2026 tưởng trang không hỏi số vì máy đã đăng nhập sẵn). */
    if (cheDo === 'qua' && d && d.sdt) {
      const x = tao('div', '', 'xm-so'); x.id = 'xm-so';
      x.append(tao('span', C('tv7_da_xac_minh', '{sdt} đã xác minh', { sdt: cheSo(d.sdt) })));
      const doi = tao('button', C('tv7_doi_so', 'Đổi số'), 'doi-so'); doi.type = 'button'; doi.id = 'nut-doi-so'; doi.onclick = doiSo;
      x.append(doi); f.append(x);
    }
    f.append(oNhap(cheDo === 'qua' ? C('tv6_o_ten_goi', 'Tên gọi') : C('tv6_o_ho_ten', 'Họ và tên'), 'o-ten', hs.ten || '', 'text', { maxlength: '60', autocomplete: 'name' }));
    if (cheDo !== 'qua' && d && d.sdt) {
      const l = tao('div', '', 'o-khoa'); l.append(tao('span', C('tv6_o_sdt', 'Số điện thoại'), 'nhan'));
      const v = tao('div', '', 'gia-tri'); v.append(tao('span', d.sdt), tao('span', C('tv6_da_xac_minh', 'Đã xác minh qua Zalo'), 'xm'));
      l.append(v); f.append(l);
    }
    const ns = tao('div', '', 'o-ngay');
    ns.append(tao('span', cheDo === 'qua' ? C('tv7_sinh_nhat', 'Sinh nhật (để gửi quà đúng ngày)') : C('tv6_o_ngay_sinh', 'Ngày sinh'), 'nhan'));
    const hang3 = tao('div', '', 'ba-o');
    const oNam = tao('input', ''); oNam.id = 'o-nam'; oNam.type = 'text'; oNam.setAttribute('inputmode', 'numeric'); oNam.setAttribute('maxlength', '4');
    oNam.setAttribute('placeholder', C('tv6_nam', 'Năm')); oNam.setAttribute('aria-label', C('tv6_nam', 'Năm')); oNam.value = sn.nam ? String(sn.nam) : '';
    hang3.append(chon('o-ngay', C('tv6_ngay', 'Ngày'), 1, 31, sn.ngay), chon('o-thang', C('tv6_thang', 'Tháng'), 1, 12, sn.thang), oNam);
    ns.append(hang3);
    if (cheDo === 'qua' && !oNam.value) {
      /* Mẫu A: năm sinh không bắt buộc nên giấu sau một dòng bấm mở. */
      an(oNam, true); hang3.classList.add('hai-o');
      const them = tao('button', C('tv7_them_nam', '+ Thêm năm sinh (không bắt buộc)'), 'them-nam'); them.type = 'button'; them.id = 'nut-them-nam';
      them.onclick = () => { an(oNam, false); hang3.classList.remove('hai-o'); an(them, true); if (oNam.focus) oNam.focus(); };
      ns.append(them);
    } else ns.append(tao('small', C('tv6_ngay_sinh_mo_ta', 'Để gửi quà sinh nhật đúng tháng. Năm sinh không bắt buộc.'), 'phu nho'));
    f.append(ns);
    if (cheDo !== 'qua') f.append(oNhap(C('tv6_o_email', 'Email (không bắt buộc)'), 'o-email', hs.email || '', 'email', { autocomplete: 'email' }));
    const st = tao('div', '', 'o-st'); st.append(tao('span', C('tv6_o_so_thich', 'Quý khách hay chọn (không bắt buộc)'), 'nhan'));
    const chips = tao('div', '', 'chips');
    SO_THICH.forEach(([ma, ten]) => {
      const b = tao('button', ten); b.type = 'button'; b.setAttribute('data-st', ma);
      b.setAttribute('aria-pressed', (hs.so_thich || []).includes(ma) ? 'true' : 'false');
      b.onclick = () => b.setAttribute('aria-pressed', b.getAttribute('aria-pressed') === 'true' ? 'false' : 'true');
      chips.append(b);
    });
    st.append(chips); f.append(st);
    const dy = tao('label', '', 'dong-y' + (cheDo === 'qua' ? '' : ' cong-tac'));
    const ck = tao('input', ''); ck.type = 'checkbox'; ck.id = 'o-dong-y'; ck.checked = !!hs.dong_y_zalo;
    const chu = tao('span', ''); chu.append(tao('b', C('tv6_dy_tieu_de', 'Đồng ý nhận tin từ Vagabond qua Zalo')),
      tao('small', C('tv6_dy_mo_ta', 'Quà sinh nhật, voucher, báo đơn bánh. Tắt lúc nào cũng được trong trang thành viên.')));
    dy.append(ck, chu); f.append(dy);
    if (cheDo !== 'qua') { /* v1220: khách chọn nơi nhận nhắc sinh nhật hoặc ngừng nhắc */
      const o = tao('div', '', 'o-st'), ds = tao('div', '', 'chips');
      o.append(tao('span', C('tv1220_kenh', 'Nhắc sinh nhật'), 'nhan'));
      [['Zalo', C('tv1220_k_zalo', 'Qua Zalo')], ['Trang thành viên', C('tv1220_k_trang', 'Chỉ trên trang này')], ['Không nhắc', C('tv1220_k_tat', 'Không nhắc')]].forEach(([v, ten]) => {
        const b = tao('button', ten); b.type = 'button'; b.setAttribute('data-kenh-nhac', v); b.setAttribute('aria-pressed', (hs.kenh_nhac || 'Zalo') === v ? 'true' : 'false');
        b.onclick = () => ds.querySelectorAll('[data-kenh-nhac]').forEach(x => x.setAttribute('aria-pressed', x === b ? 'true' : 'false'));
        ds.append(b);
      });
      o.append(ds, tao('small', C('tv1220_k_ghi', 'Nhắc qua Zalo cần bật ô đồng ý nhận tin ở trên. Lời nhắc tự dừng khi Quý khách đã đặt bánh.'), 'phu nho'));
      f.append(o);
    }
    const nut = tao('button', cheDo === 'qua' ? C('tv6_nhan_qua_nut', 'Nhận quà {uu_dai}', { uu_dai: soQua(d && d.qua && d.qua.uu_dai) }) : C('tv6_luu_ho_so', 'Lưu hồ sơ'), 'chinh rong');
    nut.id = cheDo === 'qua' ? 'nut-nhan-qua' : 'nut-luu-hs'; f.append(nut);
  }
  function docForm(f) {
    const gt = id => { const o = f.querySelector('#' + id); return o ? String(o.value || '').trim() : ''; };
    const ck = f.querySelector('#o-dong-y');
    const kn = Array.prototype.filter.call(f.querySelectorAll('[data-kenh-nhac]'), b => b.getAttribute('aria-pressed') === 'true')[0];
    return { kenh_nhac: kn ? kn.getAttribute('data-kenh-nhac') : undefined, ten: gt('o-ten'), ngay: gt('o-ngay'), thang: gt('o-thang'), nam: gt('o-nam'), email: gt('o-email'),
      so_thich: Array.prototype.filter.call(f.querySelectorAll('[data-st]'), b => b.getAttribute('aria-pressed') === 'true').map(b => b.getAttribute('data-st')),
      dong_y_zalo: !!(ck && ck.checked) };
  }

  /* ---------- hồ sơ thành viên ---------- */
  function moTab(ten) {
    ['chinh', 'vi', 'don', 'ho-so'].forEach(t => an(tim('tab-' + t), t !== ten));
    document.querySelectorAll('[data-tab]').forEach(b => b.setAttribute('aria-pressed', b.getAttribute('data-tab') === ten ? 'true' : 'false'));
    if (typeof window.scrollTo === 'function') window.scrollTo(0, 0);
  }
  function veHoSo(d) {
    duLieu = d; hien('ho-so');
    veChinh(d); veVi(d); veDon(d);
    veForm(tim('form-ho-so'), d, 'ho-so');
    const am = tim('anh-mau'); am.replaceChildren();
    Object.keys(ANH_MAU).forEach(k => {
      const b = tao('button', ''); b.type = 'button'; b.setAttribute('data-anh-mau', k);
      b.setAttribute('aria-label', C('tv6_chon_hinh', 'Chọn hình bánh này'));
      b.style.backgroundImage = 'url("' + ANH_MAU[k][0] + '")'; b.style.backgroundPosition = ANH_MAU[k][1];
      b.setAttribute('aria-pressed', ((d.ho_so || {}).anh_mau === k && !d.anh) ? 'true' : 'false');
      b.onclick = () => luuHoSo({ anh_mau: k });
      am.append(b);
    });
    bao(d.co_ho_so ? '' : (chuWeb("thanh_vien_389b3feae", "Số điện thoại đã xác thực; chưa có hồ sơ thành viên tại cửa hàng.")));
  }
  /* v623: voucher dành cho thành viên cài trong phiếu Chương trình khuyến mãi
     (bật Phát vào Ví quà). Hồ sơ báo còn chương trình khách đủ điều kiện mà
     chưa nhận (vi_cho) thì xin cấp luôn, khách không phải bấm; máy chủ tự
     kiểm đối tượng, dịp phát và một kỳ một mã. Trả câu báo, rỗng khi không
     có mã mới. Lỗi mạng không chặn trang hồ sơ. */
  let viBao = '';
  async function capVi(d) {
    if (!d || !(Number(d.vi_cho) > 0 || (d.ho_chieu && d.ho_chieu.cho))) return '';
    try {
      const r = await api('cap_vi_tv', {});
      const n = ((r && r.ok && r.moi) || []).length;
      return n ? C('tv6_vi_moi', 'Quý khách vừa nhận {so} quà mới trong Ví quà, đưa mã cho thu ngân khi thanh toán.', { so: n }) : '';
    } catch (e) { return ''; }
  }
  /* Nhận quà của mã QR vừa quét. Máy chủ trả lại đúng quà cũ khi quét lại nên gọi mấy lần cũng một phần quà. */
  let loiQua = '', daHoiQua = false;
  async function moQua() {
    loiQua = '';
    if (daHoiQua) return '';
    const r = await api('qua_qr.nhan', { ma: maQua });
    daHoiQua = r.ly_do !== 'chua_dang_nhap';
    if (!r.ok) { loiQua = lyDo[r.ly_do] || C('tv1218_loi_nhan', 'Chưa nhận được quà. Quý khách vui lòng tải lại trang.'); return ''; }
    if (r.trang_thai === 'da_dung') { loiQua = lyDo.qua_da_dung; return ''; }
    if (r.trang_thai === 'het_han') { loiQua = lyDo.qua_het_han; return ''; }
    return r.cu ? C('tv1218_qua_cu', 'Quà {qua} đã nằm trong Ví của Quý khách, dùng đến hết {han}.', { qua: r.qua || '', han: r.han || '' })
      : C('tv1218_qua_moi', 'Quý khách đã nhận quà {qua}, dùng đến hết {han}.', { qua: r.qua || '', han: r.han || '' });
  }
  /* Trước khi đăng nhập: khách thấy ngay quà là gì, còn hạn tới bao giờ. */
  async function gioiThieuQua() {
    const r = await api('qua_qr.xem?ma=' + encodeURIComponent(maQua));
    if (!r.ok) { bao(lyDo[r.ly_do] || lyDo.qua_khong_thay, true); return; }
    const cau = document.querySelector('.cl-cau');
    if (cau) cau.textContent = r.da_nhan ? C('tv1218_moi_da_nhan', 'Quà {qua} đã được nhận. Đăng nhập đúng số điện thoại đã nhận để xem lại trong Ví.', { qua: r.qua || '' })
      : C('tv1218_moi_mo', 'Quà của Quý khách: {qua}. Đăng nhập bằng số điện thoại để nhận, đến hết {han}.', { qua: r.qua || '', han: r.han || '' });
  }
  async function hoSo() {
    let d = await api('toi');
    if (!d.ok) { moDangNhap(); if (d.ly_do !== 'chua_dang_nhap') bao(lyDo[d.ly_do] || (chuWeb("thanh_vien_a6daf06ad", "Không đọc được hồ sơ.")), true); return false; }
    if (quayQua) return buocQua(d);
    const cauQua = maQua ? await moQua() : '';
    viBao = [cauQua, await capVi(d)].filter(Boolean).join(' ');
    if (viBao) d = await api('toi');
    veHoSo(d);
    if (viBao) { moTab('vi'); bao(viBao); }
    else if (loiQua) { moTab('vi'); bao(loiQua, true); }
    else if (tuLoiMoi && ((d.muc || {}).thieu_qua || []).length) moTab('ho-so');
    return true;
  }
  async function luuHoSo(them) {
    const f = tim('form-ho-so');
    const dat = Object.assign(docForm(f), them || {});
    const nut = tim('nut-luu-hs'); if (nut) nut.disabled = true;
    try {
      const r = await api('luu_ho_so', { dat: dat });
      if (!r.ok) throw new Error(lyDo[r.ly_do] || C('tv6_luu_loi', 'Chưa lưu được hồ sơ. Thử lại sau.'));
      const qua = await quaSauHoSo();
      await hoSo(); moTab((qua || viBao) ? 'vi' : 'ho-so'); bao(qua || viBao || C('tv6_da_luu', 'Đã lưu hồ sơ.'));
    } catch (e) { bao(e.message, true); } finally { if (nut) nut.disabled = false; }
  }
  /* Khung mời hứa "khai đủ là nhận ngay voucher": lưu xong mà hồ sơ đủ, quà
     đang mở và chưa nhận thì nhận luôn (không gắn quầy). Máy chủ vẫn tự kiểm
     đủ điều kiện, một số một lần. Trả câu báo, rỗng khi không cấp mã mới. */
  async function quaSauHoSo() {
    const d = await api('toi');
    const q = (d && d.qua) || {};
    if (!d || !d.ok || !q.mo || q.da_nhan || Number(q.khach_moi) === 0 || ((d.muc || {}).thieu_qua || []).length) return '';
    return nhanQuaWeb(true);
  }
  async function nhanQuaWeb(imLang) {
    const r = await api('nhan_qua', { quay: '' });
    if (!r.ok) { if (imLang) return ''; throw new Error(lyDo[r.ly_do] || C('tv6_qua_loi', 'Chưa nhận được quà. Quý khách nhờ thu ngân hỗ trợ.')); }
    return C('tv6_qua_web', 'Đã nhận voucher {uu_dai}. Mã nằm trong Ví quà, dùng ngay hoặc đến hết {han}.', { uu_dai: r.uu_dai || '', han: r.han || '' });
  }

  /* Ảnh đại diện: thu về 512 px vuông JPEG ngay trên máy khách, không gửi ảnh gốc. */
  async function thuNhoAnh(tep) {
    const bm = await createImageBitmap(tep);
    const c = document.createElement('canvas'); c.width = 512; c.height = 512;
    const canh = Math.min(bm.width, bm.height);
    c.getContext('2d').drawImage(bm, (bm.width - canh) / 2, (bm.height - canh) / 2, canh, canh, 0, 0, 512, 512);
    return c.toDataURL('image/jpeg', 0.85);
  }

  /* ---------- quà chào mừng tại quầy ---------- */
  function veMaQua(r, d) {
    hien('qua-ma');
    const ten = ((d && d.ho_so && d.ho_so.ten) || (d && d.ten) || '');
    tim('qua-chao').textContent = ten ? C('tv6_chao', 'chào mừng {ten}', { ten: ten }) : '';
    tim('qua-uu-dai').textContent = r.uu_dai ? '-' + soQua(r.uu_dai) : '';
    tim('qua-ma-chu').textContent = r.ma || '';
    tim('qua-han').textContent = r.han ? C('tv6_dung_den', 'Dùng ngay hôm nay hoặc đến hết {han}', { han: r.han }) : '';
    tim('qua-ghi').textContent = r.trang_thai === 'da_dung' ? C('tv6_qua_da_dung', 'Mã quà chào mừng của số này đã dùng. Mỗi số nhận một lần.')
      : r.trang_thai === 'het_han' ? C('tv6_qua_het', 'Mã quà chào mừng của số này đã hết hạn. Mỗi số nhận một lần.')
      : r.cu ? C('tv6_qua_cu', 'Số này đã nhận quà chào mừng trước đó, đây là mã của quý khách.')
      : C('tv6_qua_luu', 'Mã đã lưu vào Ví quà trong trang thành viên.');
    an(tim('qua-ma-chu'), r.trang_thai === 'da_dung' || r.trang_thai === 'het_han' || r.trang_thai === 'da_huy');
    bao('');
  }
  async function layQua(d) {
    const r = await api('nhan_qua', { quay: quayQua });
    if (!r.ok) {
      if (r.ly_do === 'ho_so_thieu') { moFormQua(d); bao(lyDo.ho_so_thieu, true); return false; }
      throw new Error(lyDo[r.ly_do] || C('tv6_qua_loi', 'Chưa nhận được quà. Quý khách nhờ thu ngân hỗ trợ.'));
    }
    veMaQua(r, d); return true;
  }
  function moFormQua(d) { hien('qua-ho-so'); veForm(tim('form-qua'), d, 'qua'); }
  /* Đổi số: thoát phiên đang có rồi về bước nhập số, không mất quầy (?qua=). */
  async function doiSo() {
    const nut = tim('nut-doi-so'); if (nut) nut.disabled = true;
    try { await api('thoat', {}); } catch (e) { /* phiên hỏng thì vẫn cho nhập số mới */ }
    duLieu = null; soDaGui = ''; tim('sdt').value = ''; tim('ma').value = '';
    const b2 = tim('buoc-2'); if (b2) b2.className = '';
    moDangNhap(); bao(C('tv767_qua_bat_dau', 'Nhập số điện thoại để nhận quà.'));
  }
  async function buocQua(d) {
    duLieu = d;
    const q = d.qua || {};
    if (!q.mo && !q.da_nhan) { veHoSo(d); bao(lyDo.qua_chua_mo, true); return true; }
    if (!q.da_nhan && Number(q.khach_moi) === 0) { veHoSo(d); bao(lyDo.khach_cu); return true; }
    if (!q.da_nhan && ((d.muc || {}).thieu_qua || []).length) { moFormQua(d); bao(''); return true; }
    try { await layQua(d); } catch (e) { veHoSo(d); bao(e.message, true); }
    return true;
  }

  /* ---------- bảng để quầy ---------- */
  function veBang(ss) {
    hien('bang-quay');
    document.body.classList.toggle('in-bang', true);
    tim('bq-gia').textContent = soQua(ss && ss.qua && ss.qua.uu_dai);
    const goc = (typeof location !== 'undefined' && location.origin) || '';
    veQr(tim('qr-bang'), goc + '/thanh-vien?qua=' + quayBang);
    bao('');
  }

  /* ---------- nối sự kiện ---------- */
  /* v767 (anh Việt 09/12/2026): hai nút cạnh nhau, khách chọn nhận mã qua Zalo
     hay WhatsApp; máy gửi đúng kênh đã chọn, không tự rơi sang kênh kia. */
  const nutMa=()=>[tim('nut-gui'),tim('nut-gui-wa')].filter(Boolean);
  /* v767: kênh của nút theo id (nút Zalo là nút gửi mặc định khi không rõ). */
  const kenhNut=n=>(n&&n.id==='nut-gui-wa')?'whatsapp':'zalo';
  const loiKenh=k=>k==="whatsapp"?chuWeb("tv767_loi_wa","Chưa gửi được mã qua WhatsApp. Kiểm tra số có dùng WhatsApp, hoặc bấm Nhận mã qua Zalo."):chuWeb("tv767_loi_zalo","Chưa gửi được mã qua Zalo. Bấm Nhận mã qua WhatsApp để nhận bằng cách khác.");
  tim('gui-ma').onsubmit=async e=>{e.preventDefault();const kenh=e.submitter?((e.submitter.dataset&&e.submitter.dataset.kenh)==="whatsapp"?"whatsapp":"zalo"):kenhNut(nutMa().find(n=>n.type!=='button'));nutMa().forEach(n=>n.disabled=true);try{const so=tim('sdt').value;const d=await api('gui_ma',maDon?{m:maDon,kenh}:{sdt:so,kenh});if(!d.ok)throw new Error((d.ly_do==="khong_gui_duoc"||(d.ly_do==="chua_mo"&&d.kenh))?loiKenh(d.kenh||kenh):(lyDo[d.ly_do]||(chuWeb("thanh_vien_f23771e85", "Chưa gửi được mã. Thử lại sau."))));soDaGui=so;an(tim('xac-thuc'),false);an(tim('buoc-2'),false);if(tim('buoc-2'))tim('buoc-2').className='on';tim('ma').focus();bao(d.kenh==="whatsapp"?C("tv653_da_gui_wa","Mã đã gửi qua WhatsApp tới số {so}. Mã có hiệu lực 5 phút.",{so:d.so||soDon}):(chuWeb("thanh_vien_593248be0", "Đã gửi mã qua Zalo. Mã có hiệu lực 5 phút.")));}catch(e){bao(e.message,true);}finally{nutMa().forEach(n=>n.disabled=false);}};
  tim('xac-thuc').onsubmit=async e=>{e.preventDefault();tim('nut-xac-thuc').disabled=true;try{const d=await api('xac_thuc',maDon?{m:maDon,ma:tim('ma').value}:{sdt:soDaGui,ma:tim('ma').value});if(!d.ok)throw new Error(lyDo[d.ly_do]||(chuWeb("thanh_vien_b345af644", "Không xác thực được. Gửi mã mới.")));tim('ma').value='';if(maDon)return veLinkDon();await hoSo();}catch(e){bao(e.message,true);}finally{tim('nut-xac-thuc').disabled=false;}};
  /* Đủ 6 số là tự gửi, không phải bấm nút. */
  tim('ma').oninput = () => { const o = tim('ma'); o.value = String(o.value || '').replace(/\D/g, '').slice(0, 6); if (o.value.length === 6 && !tim('nut-xac-thuc').disabled) tim('xac-thuc').onsubmit({ preventDefault() {} }); };
  tim('form-qua').onsubmit = async e => {
    e.preventDefault();
    const dat = docForm(tim('form-qua'));
    if (!dat.ten) return bao(lyDo.thieu_ten, true);
    if (!dat.ngay || !dat.thang) return bao(lyDo.ngay_sinh_thieu, true);
    if (!dat.dong_y_zalo) return bao(C('tv6_can_dong_y', 'Quà dành cho thành viên nhận tin Zalo. Quý khách tích ô đồng ý để nhận quà.'), true);
    const nut = tim('nut-nhan-qua'); if (nut) nut.disabled = true;
    try {
      const r = await api('luu_ho_so', { dat: dat });
      if (!r.ok) throw new Error(lyDo[r.ly_do] || C('tv6_luu_loi', 'Chưa lưu được hồ sơ. Thử lại sau.'));
      await layQua(Object.assign({}, duLieu || {}, { ho_so: { ten: dat.ten } }));
    } catch (e2) { bao(e2.message, true); } finally { if (nut) nut.disabled = false; }
  };
  tim('form-ho-so').onsubmit = e => { e.preventDefault(); luuHoSo(); };
  tim('nut-moi-nhan').onclick = async () => {
    const nut = tim('nut-moi-nhan'); nut.disabled = true;
    try { const cau = await nhanQuaWeb(false); await hoSo(); moTab('vi'); bao(cau); }
    catch (e) { bao(e.message, true); } finally { nut.disabled = false; }
  };
  tim('chon-anh').onchange = async () => {
    const tep = tim('chon-anh').files && tim('chon-anh').files[0];
    if (!tep) return;
    bao(C('tv6_dang_tai_anh', 'Đang tải ảnh...'));
    try {
      const du = await thuNhoAnh(tep);
      const r = await api('doi_anh', { du_lieu: du });
      if (!r.ok) throw new Error(lyDo[r.ly_do] || lyDo.anh_khong_dung);
      await hoSo(); moTab('ho-so'); bao(C('tv6_da_doi_anh', 'Đã đổi ảnh đại diện.'));
    } catch (e) { bao(e.message || lyDo.anh_khong_dung, true); }
  };
  document.querySelectorAll('[data-tab]').forEach(b => { b.onclick = () => moTab(b.getAttribute('data-tab')); });
  document.querySelectorAll('[data-di]').forEach(b => { b.onclick = () => moTab(b.getAttribute('data-di')); });
  /* Đăng ký và đăng nhập là một đường: số chưa có hồ sơ thì xác minh xong hệ thống mở hồ sơ mới. */
  tim('nut-dang-ky').onclick = () => { const o = tim('sdt'); if (o && o.focus) o.focus(); bao(C('tv658_dk_bao', 'Nhập số điện thoại để đăng ký. Mã xác minh gửi qua Zalo.')); };
  tim('nut-ve-trang').onclick = () => { if (typeof location !== 'undefined' && location.assign) location.assign('/thanh-vien'); };
  tim('nut-in').onclick = () => { if (typeof window.print === 'function') window.print(); };
  tim('thoat').onclick=async()=>{tim('thoat').disabled=true;try{await api('thoat',{});moDangNhap();tim('don').replaceChildren();tim('diem').textContent='';tim('ten').textContent='';duLieu=null;bao((chuWeb("thanh_vien_e2bfc6a0f", "Đã đăng xuất.")));}catch(e){bao(e.message,true);}finally{tim('thoat').disabled=false;}};

  /* ---------- vào từ link đơn hàng ---------- */
  function veLinkDon() { location.assign('/don-hang/' + encodeURIComponent(maDon)); }
  /* Đơn không còn chờ đăng nhập (đã đăng nhập đúng số, đã trả, hết hạn) thì trả khách về đơn. */
  async function moTuDon() {
    const r = await fetch('/api/method/vagabond.thanh_toan.xem?m=' + encodeURIComponent(maDon), { credentials: 'same-origin', cache: 'no-store' });
    const d = (await r.json()).message || {}, x = d.diem || {};
    if (x.tt !== 'can_xac_thuc') { veLinkDon(); return; }
    moDangNhap();
    soDon = '*** *** ' + x.duoi;
    const o = tim('sdt'); o.value = soDon; o.readOnly = true;
    an(tim('nut-dang-ky'), true);
    const cau = document.querySelector('.cl-cau');
    if (cau) cau.textContent = C('tv1117_cau_don', 'Đăng nhập bằng số điện thoại đặt bánh để dùng điểm cho đơn {don}.', { don: d.ma_don || '' });
    bao('');
  }

  /* ---------- bắt đầu ---------- */
  try {
    sanSang = await api('san_sang');
    if (quayBang) { veBang(sanSang); return; }
    if (sanSang.qua && sanSang.qua.uu_dai) tim('qua-gia').textContent = soQua(sanSang.qua.uu_dai);
    if (maDon) await moTuDon();
    if (maDon ? soDon : !await hoSo()) {
      /* v767: kênh nào chưa mở thì ẩn nút kênh đó và đổi thành nút thường, để
         Enter trong ô số gửi qua kênh còn mở (Codex #703). Máy cũ chưa trả
         kenh_ma thì giữ cả hai. */
      const mo = sanSang.kenh_ma || {};
      nutMa().forEach(n => { if (mo[kenhNut(n)] === 0) { an(n, true); n.type = 'button'; } });
      if (!sanSang.otp) { nutMa().forEach(n => n.disabled = true); bao(lyDo.chua_mo); }
      /* v658: trang đăng nhập Club đã có câu mời riêng (khối CLUB), dòng trạng thái để trống tới khi có việc cần báo. */
      else if (!maDon) bao(quayQua ? C('tv767_qua_bat_dau', 'Nhập số điện thoại để nhận quà.') : '');
      if (maQua && !quayQua) await gioiThieuQua();
      else if (tuLoiMoi && !quayQua) {
        const cau = document.querySelector('.cl-cau');
        if (cau) cau.textContent = C('tv821_cau_moi', 'Đăng nhập để thêm ngày sinh và nhận quà sinh nhật theo hạng thành viên.');
      }
    }
  } catch (e) { bao(e.message, true); moDangNhap(); }
})();
