from django.urls import path
from . import views

urlpatterns = [
    path('', views.overview, name='overview'),
    path('pelanggan/', views.pelanggan_list, name='pelanggan'),
    path('tagihan/', views.tagihan_list, name='tagihan'),
    path('keuangan/', views.keuangan, name='keuangan'),
    path('jaringan/', views.jaringan, name='jaringan'),
    path('tiket/', views.tiket_list, name='tiket'),
    path('layanan/', views.layanan, name='layanan'),
    path('layanan/toggle/<int:pk>/', views.toggle_layanan, name='toggle_layanan'),
    path('tambah/', views.tambah_data, name='tambah_data'),
    path('tambah/pelanggan/', views.pelanggan_create, name='pelanggan_create'),
    path('tambah/transaksi/', views.transaksi_create, name='transaksi_create'),
    path('tambah/tiket/', views.tiket_create, name='tiket_create'),
]
