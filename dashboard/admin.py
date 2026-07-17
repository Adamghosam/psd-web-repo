from django.contrib import admin
from .models import (
    Pelanggan, Tagihan, Transaksi,
    NetworkNode, TiketGangguan, LayananTambahan
)


@admin.register(Pelanggan)
class PelangganAdmin(admin.ModelAdmin):
    list_display = ['nama', 'alamat', 'paket', 'status_koneksi', 'status_tagihan', 'tanggal_pasang']
    list_filter = ['paket', 'status_koneksi', 'status_tagihan']
    search_fields = ['nama', 'alamat', 'nomor_hp']


@admin.register(Tagihan)
class TagihanAdmin(admin.ModelAdmin):
    list_display = ['pelanggan', 'bulan', 'nominal', 'status', 'jatuh_tempo']
    list_filter = ['status', 'bulan']
    search_fields = ['pelanggan__nama']


@admin.register(Transaksi)
class TransaksiAdmin(admin.ModelAdmin):
    list_display = ['tanggal', 'keterangan', 'kategori', 'jenis', 'nominal']
    list_filter = ['jenis', 'kategori', 'metode']
    search_fields = ['keterangan']


@admin.register(NetworkNode)
class NetworkNodeAdmin(admin.ModelAdmin):
    list_display = ['nama', 'deskripsi', 'status', 'jumlah_klien', 'latensi']
    list_filter = ['status']


@admin.register(TiketGangguan)
class TiketGangguanAdmin(admin.ModelAdmin):
    list_display = ['pelanggan', 'masalah', 'prioritas', 'status', 'ditugaskan_ke']
    list_filter = ['prioritas', 'status']
    search_fields = ['pelanggan__nama', 'masalah']


@admin.register(LayananTambahan)
class LayananTambahanAdmin(admin.ModelAdmin):
    list_display = ['nama', 'deskripsi', 'aktif']
    list_filter = ['aktif']
