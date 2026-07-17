from django.db import models
from django.contrib.auth.models import User


class Pelanggan(models.Model):
    """Model untuk data pelanggan internet RTWNet."""

    PAKET_CHOICES = [
        ('rumahan_10', 'Rumahan — 10 Mbps'),
        ('warung_25', 'Warung & UMKM — 25 Mbps'),
        ('koskosan_40', 'Kos-kosan — 40 Mbps'),
    ]

    STATUS_KONEKSI_CHOICES = [
        ('online', 'Online'),
        ('offline', 'Offline'),
    ]

    STATUS_TAGIHAN_CHOICES = [
        ('lunas', 'Lunas'),
        ('menunggu', 'Menunggu'),
        ('jatuh_tempo', 'Jatuh Tempo'),
    ]

    LAYANAN_TAMBAHAN_CHOICES = [
        ('tidak_ada', 'Tidak ada'),
        ('cctv', 'CCTV Online'),
        ('iptv', 'IPTV'),
        ('cctv_iptv', 'CCTV + IPTV'),
    ]

    nama = models.CharField(max_length=200, verbose_name='Nama pelanggan')
    nomor_hp = models.CharField(max_length=20, verbose_name='Nomor HP / WhatsApp')
    alamat = models.CharField(max_length=300, verbose_name='Alamat pemasangan')
    paket = models.CharField(max_length=20, choices=PAKET_CHOICES, default='rumahan_10', verbose_name='Paket internet')
    status_koneksi = models.CharField(max_length=10, choices=STATUS_KONEKSI_CHOICES, default='online', verbose_name='Status koneksi')
    status_tagihan = models.CharField(max_length=20, choices=STATUS_TAGIHAN_CHOICES, default='lunas', verbose_name='Status tagihan')
    layanan_tambahan = models.CharField(max_length=20, choices=LAYANAN_TAMBAHAN_CHOICES, default='tidak_ada', verbose_name='Layanan tambahan')
    catatan = models.TextField(blank=True, verbose_name='Catatan teknisi')
    tanggal_pasang = models.DateField(verbose_name='Tanggal pemasangan')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Pelanggan'
        verbose_name_plural = 'Pelanggan'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.nama} — {self.alamat}"

    @property
    def inisial(self):
        """Menghasilkan inisial dari nama (2 huruf)."""
        parts = self.nama.split()
        if len(parts) >= 2:
            return (parts[0][0] + parts[1][0]).upper()
        return self.nama[:2].upper()

    @property
    def paket_display_short(self):
        """Paket pendek untuk tabel."""
        mapping = {
            'rumahan_10': 'Rumahan 10Mbps',
            'warung_25': 'Warung 25Mbps',
            'koskosan_40': 'Kos-kosan 40Mbps',
        }
        return mapping.get(self.paket, self.paket)

    @property
    def nominal_tagihan(self):
        """Nominal tagihan bulanan berdasarkan paket."""
        mapping = {
            'rumahan_10': 75000,
            'warung_25': 150000,
            'koskosan_40': 250000,
        }
        return mapping.get(self.paket, 0)


class Tagihan(models.Model):
    """Model untuk tagihan bulanan pelanggan."""

    STATUS_CHOICES = [
        ('lunas', 'Lunas'),
        ('menunggu', 'Menunggu'),
        ('terlambat', 'Terlambat'),
    ]

    pelanggan = models.ForeignKey(Pelanggan, on_delete=models.CASCADE, related_name='tagihan_set_rel')
    bulan = models.CharField(max_length=20, verbose_name='Periode bulan')
    nominal = models.IntegerField(verbose_name='Nominal tagihan')
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='menunggu')
    jatuh_tempo = models.DateField(verbose_name='Tanggal jatuh tempo')
    tanggal_bayar = models.DateField(null=True, blank=True, verbose_name='Tanggal pembayaran')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Tagihan'
        verbose_name_plural = 'Tagihan'
        ordering = ['-jatuh_tempo']

    def __str__(self):
        return f"Tagihan {self.pelanggan.nama} — {self.bulan} — {self.get_status_display()}"


class Transaksi(models.Model):
    """Model untuk transaksi keuangan (pemasukan & pengeluaran)."""

    JENIS_CHOICES = [
        ('masuk', 'Pemasukan'),
        ('keluar', 'Pengeluaran'),
    ]

    KATEGORI_CHOICES = [
        ('internet', 'Internet'),
        ('ppob', 'PPOB'),
        ('cctv', 'CCTV'),
        ('iptv', 'IPTV'),
        ('voucher', 'Voucher'),
        ('servis', 'Servis'),
        ('operasional', 'Operasional'),
        ('gaji', 'Gaji'),
    ]

    METODE_CHOICES = [
        ('tunai', 'Tunai'),
        ('transfer', 'Transfer Bank'),
        ('qris', 'QRIS'),
    ]

    tanggal = models.DateField(verbose_name='Tanggal transaksi')
    keterangan = models.CharField(max_length=300, verbose_name='Keterangan')
    kategori = models.CharField(max_length=20, choices=KATEGORI_CHOICES, verbose_name='Kategori')
    jenis = models.CharField(max_length=10, choices=JENIS_CHOICES, verbose_name='Jenis transaksi')
    nominal = models.IntegerField(verbose_name='Nominal (Rp)')
    metode = models.CharField(max_length=15, choices=METODE_CHOICES, default='tunai', verbose_name='Metode pembayaran')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Transaksi'
        verbose_name_plural = 'Transaksi'
        ordering = ['-tanggal', '-created_at']

    def __str__(self):
        prefix = '+' if self.jenis == 'masuk' else '-'
        return f"{prefix} Rp{self.nominal:,} — {self.keterangan}"


class NetworkNode(models.Model):
    """Model untuk node jaringan (router, access point, server)."""

    STATUS_CHOICES = [
        ('on', 'Online'),
        ('off', 'Offline'),
    ]

    nama = models.CharField(max_length=200, verbose_name='Nama node')
    deskripsi = models.CharField(max_length=300, verbose_name='Deskripsi / Lokasi')
    status = models.CharField(max_length=5, choices=STATUS_CHOICES, default='on')
    jumlah_klien = models.IntegerField(default=0, verbose_name='Jumlah klien')
    latensi = models.CharField(max_length=50, default='0ms', verbose_name='Latensi')
    info_tambahan = models.CharField(max_length=200, blank=True, verbose_name='Info tambahan')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Network Node'
        verbose_name_plural = 'Network Nodes'
        ordering = ['id']

    def __str__(self):
        return f"{self.nama} — {self.get_status_display()}"


class TiketGangguan(models.Model):
    """Model untuk tiket gangguan pelanggan."""

    PRIORITAS_CHOICES = [
        ('rendah', 'Rendah'),
        ('sedang', 'Sedang'),
        ('tinggi', 'Tinggi'),
    ]

    STATUS_CHOICES = [
        ('belum', 'Belum ditangani'),
        ('diproses', 'Diproses'),
        ('selesai', 'Selesai'),
    ]

    pelanggan = models.ForeignKey(Pelanggan, on_delete=models.CASCADE, related_name='tiket_set_rel')
    masalah = models.TextField(verbose_name='Deskripsi masalah')
    prioritas = models.CharField(max_length=10, choices=PRIORITAS_CHOICES, default='sedang')
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='belum')
    ditugaskan_ke = models.CharField(max_length=100, default='Teknisi Budi', verbose_name='Ditugaskan ke')
    estimasi_selesai = models.DateField(null=True, blank=True, verbose_name='Estimasi selesai')
    waktu_lapor = models.DateTimeField(auto_now_add=True, verbose_name='Waktu dilaporkan')

    class Meta:
        verbose_name = 'Tiket Gangguan'
        verbose_name_plural = 'Tiket Gangguan'
        ordering = ['-waktu_lapor']

    def __str__(self):
        return f"Tiket: {self.pelanggan.nama} — {self.masalah[:50]}"


class LayananTambahan(models.Model):
    """Model untuk layanan tambahan (PPOB, CCTV, IPTV, dll)."""

    nama = models.CharField(max_length=100, verbose_name='Nama layanan')
    deskripsi = models.CharField(max_length=200, verbose_name='Deskripsi singkat')
    aktif = models.BooleanField(default=True, verbose_name='Status aktif')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Layanan Tambahan'
        verbose_name_plural = 'Layanan Tambahan'

    def __str__(self):
        status = 'Aktif' if self.aktif else 'Nonaktif'
        return f"{self.nama} — {status}"
