document.querySelectorAll('form[action="/lunasi"]').forEach(f => {
  f.addEventListener('submit', e => {
    if (!confirm('Tandai transaksi ini sudah LUNAS?')) e.preventDefault();
  });
});

const filter = document.getElementById('filter-game');
if (filter) {
  filter.addEventListener('change', () => {
    location.href = '/akun?game=' + encodeURIComponent(filter.value);
  });
}

const pilih = document.getElementById('pilih');
const uangEl = document.getElementById('uang');
const totalEl = document.getElementById('total');

function hitungTotal() {
  const teks = pilih.options[pilih.selectedIndex].text;
  const harga = Number((teks.match(/Rp(\d+)/) || [0, 0])[1]);
  const total = harga + 1000; 
  const bayar = Number(uangEl.value) || 0;
  totalEl.textContent = 'Rp' + total + (bayar >= total ? ' (lunas)' : ' (belum lunas)');
}

if (pilih && uangEl && totalEl) {
  pilih.addEventListener('change', hitungTotal);
  uangEl.addEventListener('input', hitungTotal);
  hitungTotal();
}