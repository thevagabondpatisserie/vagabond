/* Service Worker cua app Vagabond.

   VI SAO TEP NAY NAM O vagabond/www/ CHU KHONG PHAI vagabond/public/
   -------------------------------------------------------------------
   Pham vi cua mot Service Worker bi gioi han boi CHINH duong dan cua no.
   De o /assets/vagabond/sw.js thi no chi dieu khien duoc /assets/vagabond/...,
   tuc la khong dieu khien duoc /bep - dung cai trang minh can.

   Frappe phuc vu thu muc www/ ngay tai goc site, nen tep nay ra
   https://<site>/sw.js va co pham vi toan bo site. Day la cach duy nhat lam
   duoc ma van giu ma nguon trong git (khong dung Client Script tren co so
   du lieu, xem quy tac cua du an).

   TEP NAY CO Y KHONG LAM BO NHO DEM
   ---------------------------------
   Chi lam mot viec: nhan thong bao day. Bo nho dem ngoai tuyen cho mot app
   ke toan la con dao hai luoi - nhan vien mo app ra thay so lieu cu ma
   tuong la so moi thi nguy hon han viec khong mo duoc app.
*/

self.addEventListener('install', function (e) {
  /* Nhan quyen dieu khien ngay, khong doi tab cu dong het. */
  self.skipWaiting();
});

self.addEventListener('activate', function (e) {
  e.waitUntil(self.clients.claim());
});

self.addEventListener('push', function (e) {
  var d = {};
  try { d = e.data ? e.data.json() : {}; } catch (err) { d = { than: e.data ? e.data.text() : '' }; }
  var tieu = d.tieu_de || 'Vagabond';
  var tuy = {
    body: d.than || '',
    icon: '/assets/vagabond/pwa/icon-192.png',
    badge: '/assets/vagabond/pwa/icon-192.png',
    /* Rung dien thoai nhu anh Viet yeu cau. */
    vibrate: [200, 100, 200],
    tag: d.tag || 'vagabond',
    renotify: true,
    data: { url: d.duong_dan || '/bep' }
  };
  /* Nút trên thông báo: Android hiện, iPhone bỏ qua. */
  if (d.nut && d.nut.length) tuy.actions = d.nut;
  e.waitUntil(self.registration.showNotification(tieu, tuy).then(soGoc));
});

/* Số ở góc biểu tượng app lúc app đang đóng. Máy không có lệnh này (Android) thì không hỏi máy chủ.
   Lấy số lớn hơn giữa số của chuông và số thông báo chưa mở: có tin đẩy không nằm trong chuông. Không
   hỏi được máy chủ (mất mạng, hết phiên) thì dùng số thông báo. Hỏng gì cũng không ảnh hưởng thông báo. */
function soGoc() {
  if (!self.navigator || !self.navigator.setAppBadge) return;
  var hoi = fetch('/api/method/vagabond.chuong.dem', { credentials: 'same-origin', headers: { Accept: 'application/json' } })
    .then(function (r) { return r.ok ? r.json() : null; })
    .then(function (j) { return Number(j && j.message && j.message.tong) || 0; })
    .catch(function () { return 0; });
  var hetGio = new Promise(function (xong) { setTimeout(function () { xong(0); }, 8000); });
  return Promise.all([Promise.race([hoi, hetGio]), self.registration.getNotifications()]).then(function (k) {
    return self.navigator.setAppBadge(Math.max(k[0], k[1].length, 1));
  }).catch(function () { });
}

/* Từ khi mỗi màn có địa chỉ riêng, tab của app thường đứng ở /cham-cong, /hoa-don chứ không ở /bep. Cả tên miền app. là của
   app; tên miền khác thì chỉ nhận /bep. Mấy trang riêng dưới đây không nằm trong app nên không nghe lời nhắn. */
function laApp(url) {
  var x = new URL(url);
  if (/^\/(kiem-banh|btp|kho-moi|kho-v2|in-tem|cuon-ma|app|desk|login)(\/|$)/.test(x.pathname)) return false;
  return x.hostname.indexOf('app.') === 0 || x.pathname.indexOf('/bep') === 0;
}

self.addEventListener('notificationclick', function (e) {
  e.notification.close();
  if (e.action === 'thoi') return;
  var u = (e.notification.data && e.notification.data.url) || '/bep';
  e.waitUntil(
    self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(function (ds) {
      /* Da mo app roi thi dua tab do len, khong mo them tab thu hai. */
      for (var i = 0; i < ds.length; i++) {
        if (!laApp(ds[i].url) || !('focus' in ds[i])) continue;
        /* v1057: đưa app lên rồi báo app tự mở đúng màn. Không nạp lại trang: đang soạn dở thì mất. */
        ds[i].postMessage({ vgb_mo: u });
        return ds[i].focus();
      }
      if (self.clients.openWindow) return self.clients.openWindow(u);
    })
  );
});
