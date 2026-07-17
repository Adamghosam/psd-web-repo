from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import date, timedelta

from dashboard.models import (
    Pelanggan, Tagihan, Transaksi,
    NetworkNode, TiketGangguan, LayananTambahan
)


class Command(BaseCommand):
    help = 'Mengisi data sample awal RTWNet untuk keperluan demonstrasi'

    def handle(self, *args, **options):
        self.stdout.write('Memulai pembersihan & pengisian data awal...')

        # Create superuser if not exists
        if not User.objects.filter(username='admin').exists():
            user = User.objects.create_superuser('admin', 'admin@rtwnet.local', 'admin123')
            user.first_name = 'Admin'
            user.last_name = 'RTWNet'
            user.save()
            self.stdout.write(self.style.SUCCESS('Superuser dibuat: username=admin, password=admin123'))

        # Bersihkan data lama
        Pelanggan.objects.all().delete()
        Tagihan.objects.all().delete()
        Transaksi.objects.all().delete()
        NetworkNode.objects.all().delete()
        TiketGangguan.objects.all().delete()
        LayananTambahan.objects.all().delete()

        today = timezone.now().date()

        # 1. Pelanggan
        p1 = Pelanggan.objects.create(
            nama='Sri Bunga', nomor_hp='0812-3456-7801', alamat='Blok C No.12',
            paket='rumahan_10', status_koneksi='online', status_tagihan='lunas',
            layanan_tambahan='cctv', tanggal_pasang=today - timedelta(days=120)
        )
        p2 = Pelanggan.objects.create(
            nama='Rahmat H.', nomor_hp='0812-3456-7802', alamat='Blok A No.4',
            paket='warung_25', status_koneksi='online', status_tagihan='lunas',
            layanan_tambahan='cctv_iptv', tanggal_pasang=today - timedelta(days=90)
        )
        p3 = Pelanggan.objects.create(
            nama='Warkop Kito', nomor_hp='0812-3456-7803', alamat='Jl. Melati No.2',
            paket='warung_25', status_koneksi='offline', status_tagihan='jatuh_tempo',
            layanan_tambahan='cctv', tanggal_pasang=today - timedelta(days=150)
        )
        p4 = Pelanggan.objects.create(
            nama='Andi N.', nomor_hp='0812-3456-7804', alamat='Blok B No.9',
            paket='rumahan_10', status_koneksi='online', status_tagihan='lunas',
            layanan_tambahan='tidak_ada', tanggal_pasang=today - timedelta(days=60)
        )
        p5 = Pelanggan.objects.create(
            nama='Kos Sejahtera', nomor_hp='0812-3456-7805', alamat='Gg. Anggrek No.7',
            paket='koskosan_40', status_koneksi='online', status_tagihan='menunggu',
            layanan_tambahan='iptv', tanggal_pasang=today - timedelta(days=200)
        )
        p6 = Pelanggan.objects.create(
            nama='Dewi P.', nomor_hp='0812-3456-7806', alamat='Blok C No.3',
            paket='rumahan_10', status_koneksi='online', status_tagihan='lunas',
            layanan_tambahan='tidak_ada', tanggal_pasang=today - timedelta(days=45)
        )
        self.stdout.write('Pelanggan berhasil diisi.')

        # 2. Tagihan
        bulan_ini = today.strftime('%B %Y')
        Tagihan.objects.create(pelanggan=p3, bulan=bulan_ini, nominal=150000, status='terlambat', jatuh_tempo=today - timedelta(days=6))
        Tagihan.objects.create(pelanggan=p5, bulan=bulan_ini, nominal=250000, status='menunggu', jatuh_tempo=today + timedelta(days=2))
        Tagihan.objects.create(pelanggan=p1, bulan=bulan_ini, nominal=75000, status='lunas', jatuh_tempo=today - timedelta(days=11), tanggal_bayar=today - timedelta(days=12))
        Tagihan.objects.create(pelanggan=p4, bulan=bulan_ini, nominal=75000, status='lunas', jatuh_tempo=today - timedelta(days=11), tanggal_bayar=today - timedelta(days=11))
        Tagihan.objects.create(pelanggan=p2, bulan=bulan_ini, nominal=150000, status='lunas', jatuh_tempo=today - timedelta(days=10), tanggal_bayar=today - timedelta(days=10))
        Tagihan.objects.create(pelanggan=p6, bulan=bulan_ini, nominal=75000, status='lunas', jatuh_tempo=today - timedelta(days=5), tanggal_bayar=today - timedelta(days=6))
        self.stdout.write('Tagihan berhasil diisi.')

        # 3. Transaksi
        Transaksi.objects.create(tanggal=today - timedelta(days=1), keterangan='Pembayaran internet — Sri Bunga', kategori='internet', jenis='masuk', nominal=75000, metode='transfer')
        Transaksi.objects.create(tanggal=today - timedelta(days=1), keterangan='Komisi PPOB harian', kategori='ppob', jenis='masuk', nominal=210000, metode='transfer')
        Transaksi.objects.create(tanggal=today - timedelta(days=2), keterangan='Pembelian kabel UTP & konektor', kategori='operasional', jenis='keluar', nominal=640000, metode='tunai')
        Transaksi.objects.create(tanggal=today - timedelta(days=2), keterangan='Gaji teknisi — Budi', kategori='gaji', jenis='keluar', nominal=1500000, metode='transfer')
        Transaksi.objects.create(tanggal=today - timedelta(days=3), keterangan='Langganan bandwidth upstream', kategori='operasional', jenis='keluar', nominal=3200000, metode='transfer')
        Transaksi.objects.create(tanggal=today - timedelta(days=3), keterangan='Pembayaran internet — Kos Sejahtera', kategori='internet', jenis='masuk', nominal=250000, metode='transfer')
        Transaksi.objects.create(tanggal=today - timedelta(days=4), keterangan='Pemasangan titik CCTV baru', kategori='cctv', jenis='masuk', nominal=450000, metode='transfer')
        Transaksi.objects.create(tanggal=today - timedelta(days=5), keterangan='Penjualan voucher WiFi harian', kategori='voucher', jenis='masuk', nominal=185000, metode='tunai')
        self.stdout.write('Transaksi berhasil diisi.')

        # 4. Network Nodes
        NetworkNode.objects.create(nama='Hub Utama — RW.04', deskripsi='MikroTik CCR · Blok C', status='on', jumlah_klien=42, latensi='18ms')
        NetworkNode.objects.create(nama='Node Blok A', deskripsi='Access Point · Jl. Melati', status='on', jumlah_klien=58, latensi='21ms')
        NetworkNode.objects.create(nama='Node Blok B', deskripsi='Access Point · Gg. Anggrek', status='on', jumlah_klien=51, latensi='19ms')
        NetworkNode.objects.create(nama='Node Blok C — Ujung', deskripsi='Access Point · Blok C No.20', status='off', jumlah_klien=0, latensi='-', info_tambahan='Terputus 42 menit')
        NetworkNode.objects.create(nama='Node Kos Sejahtera', deskripsi='Access Point · Gg. Anggrek No.7', status='on', jumlah_klien=14, latensi='15ms')
        NetworkNode.objects.create(nama='Node Warung', deskripsi='Access Point · Jl. Melati No.2', status='on', jumlah_klien=9, latensi='22ms')
        NetworkNode.objects.create(nama='Backhaul Server PPOB/CCTV', deskripsi='VPS Lokal', status='on', jumlah_klien=0, latensi='12ms')
        self.stdout.write('Network Nodes berhasil diisi.')

        # 5. Tiket Gangguan
        TiketGangguan.objects.create(pelanggan=p3, masalah='Router mati total', prioritas='tinggi', status='belum', ditugaskan_ke='Teknisi Budi')
        TiketGangguan.objects.create(pelanggan=p1, masalah='Koneksi putus-putus', prioritas='sedang', status='diproses', ditugaskan_ke='Teknisi Budi')
        TiketGangguan.objects.create(pelanggan=p2, masalah='Tidak bisa login CCTV', prioritas='sedang', status='diproses', ditugaskan_ke='Admin')
        TiketGangguan.objects.create(pelanggan=p4, masalah='Kecepatan lambat', prioritas='rendah', status='selesai', ditugaskan_ke='Teknisi Budi')
        self.stdout.write('Tiket Gangguan berhasil diisi.')

        # 6. Layanan Tambahan
        LayananTambahan.objects.create(nama='PPOB', deskripsi='184 pelanggan aktif memakai', aktif=True)
        LayananTambahan.objects.create(nama='CCTV Online', deskripsi='36 titik terpasang', aktif=True)
        LayananTambahan.objects.create(nama='IPTV', deskripsi='52 pelanggan berlangganan', aktif=True)
        LayananTambahan.objects.create(nama='Voucher & Top-up', deskripsi='Rp2,1jt transaksi bulan ini', aktif=True)
        LayananTambahan.objects.create(nama='Servis & Instalasi', deskripsi='7 permintaan menunggu', aktif=True)
        LayananTambahan.objects.create(nama='Iklan Captive Portal', deskripsi='Belum diaktifkan', aktif=False)
        self.stdout.write('Layanan Tambahan berhasil diisi.')

        self.stdout.write(self.style.SUCCESS('Seeding data awal selesai!'))
