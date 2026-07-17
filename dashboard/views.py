from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.db.models import Sum, Q, Count
from django.utils import timezone
from datetime import datetime, timedelta

from .models import (
    Pelanggan, Tagihan, Transaksi,
    NetworkNode, TiketGangguan, LayananTambahan
)
from .forms import PelangganForm, TransaksiForm, TiketForm


def landing(request):
    """Landing page publik RTWNet."""
    return render(request, 'landing.html')


@login_required
def overview(request):
    """Dashboard ringkasan utama."""
    # Statistik umum
    total_pelanggan = Pelanggan.objects.count()
    pelanggan_online = Pelanggan.objects.filter(status_koneksi='online').count()

    # Pendapatan bulan ini
    now = timezone.now()
    pemasukan_bulan = Transaksi.objects.filter(
        jenis='masuk',
        tanggal__year=now.year,
        tanggal__month=now.month
    ).aggregate(total=Sum('nominal'))['total'] or 0

    # Tagihan belum lunas
    tagihan_belum_lunas = Tagihan.objects.exclude(status='lunas').count()

    # Uptime - dari node
    total_nodes = NetworkNode.objects.count()
    nodes_online = NetworkNode.objects.filter(status='on').count()
    uptime = round((nodes_online / total_nodes * 100), 1) if total_nodes > 0 else 0

    # Pendapatan 6 bulan terakhir untuk chart
    pendapatan_bulanan = []
    bulan_labels = []
    for i in range(5, -1, -1):
        d = now - timedelta(days=30 * i)
        total = Transaksi.objects.filter(
            jenis='masuk',
            tanggal__year=d.year,
            tanggal__month=d.month
        ).aggregate(total=Sum('nominal'))['total'] or 0
        pendapatan_bulanan.append(total)
        bulan_labels.append(d.strftime('%b'))

    # Normalisasi untuk chart (persentase)
    max_pendapatan = max(pendapatan_bulanan) if pendapatan_bulanan and max(pendapatan_bulanan) > 0 else 1
    chart_data = [
        {'bulan': bulan_labels[i], 'persen': round(pendapatan_bulanan[i] / max_pendapatan * 100)}
        for i in range(len(bulan_labels))
    ]

    # Tiket gangguan terbaru
    tiket_terbaru = TiketGangguan.objects.select_related('pelanggan')[:4]
    tiket_aktif = TiketGangguan.objects.exclude(status='selesai').count()

    context = {
        'active_nav': 'overview',
        'total_pelanggan': total_pelanggan,
        'pelanggan_online': pelanggan_online,
        'pemasukan_bulan': pemasukan_bulan,
        'tagihan_belum_lunas': tagihan_belum_lunas,
        'uptime': uptime,
        'chart_data': chart_data,
        'tiket_terbaru': tiket_terbaru,
        'tiket_aktif': tiket_aktif,
        'now': now,
    }
    return render(request, 'dashboard/overview.html', context)


@login_required
def pelanggan_list(request):
    """Daftar semua pelanggan."""
    search = request.GET.get('q', '')
    pelanggan = Pelanggan.objects.all()

    if search:
        pelanggan = pelanggan.filter(
            Q(nama__icontains=search) | Q(alamat__icontains=search)
        )

    total = Pelanggan.objects.count()
    online = Pelanggan.objects.filter(status_koneksi='online').count()

    context = {
        'active_nav': 'pelanggan',
        'pelanggan_list': pelanggan,
        'total': total,
        'online': online,
        'search': search,
    }
    return render(request, 'dashboard/pelanggan.html', context)


@login_required
def tagihan_list(request):
    """Daftar tagihan bulan ini."""
    tagihan = Tagihan.objects.select_related('pelanggan').all()
    now = timezone.now()

    total_tertagih = tagihan.aggregate(total=Sum('nominal'))['total'] or 0
    sudah_bayar = tagihan.filter(status='lunas').aggregate(total=Sum('nominal'))['total'] or 0
    belum_bayar = total_tertagih - sudah_bayar
    lunas_count = tagihan.filter(status='lunas').count()
    belum_lunas_count = tagihan.exclude(status='lunas').count()
    jatuh_tempo_hari_ini = tagihan.filter(
        jatuh_tempo=now.date()
    ).exclude(status='lunas').count()

    context = {
        'active_nav': 'tagihan',
        'tagihan_list': tagihan,
        'total_tertagih': total_tertagih,
        'sudah_bayar': sudah_bayar,
        'belum_bayar': belum_bayar,
        'lunas_count': lunas_count,
        'belum_lunas_count': belum_lunas_count,
        'jatuh_tempo_hari_ini': jatuh_tempo_hari_ini,
        'now': now,
    }
    return render(request, 'dashboard/tagihan.html', context)


@login_required
def keuangan(request):
    """Laporan keuangan."""
    now = timezone.now()

    # Total bulan ini
    transaksi_bulan = Transaksi.objects.filter(
        tanggal__year=now.year,
        tanggal__month=now.month
    )
    pemasukan = transaksi_bulan.filter(jenis='masuk').aggregate(total=Sum('nominal'))['total'] or 0
    pengeluaran = transaksi_bulan.filter(jenis='keluar').aggregate(total=Sum('nominal'))['total'] or 0
    laba = pemasukan - pengeluaran
    margin = round((laba / pemasukan * 100)) if pemasukan > 0 else 0

    # Kas tersedia (total pemasukan - total pengeluaran)
    total_masuk = Transaksi.objects.filter(jenis='masuk').aggregate(total=Sum('nominal'))['total'] or 0
    total_keluar = Transaksi.objects.filter(jenis='keluar').aggregate(total=Sum('nominal'))['total'] or 0
    kas = total_masuk - total_keluar

    # Pemasukan per layanan
    layanan_data = transaksi_bulan.filter(jenis='masuk').values('kategori').annotate(
        total=Sum('nominal')
    ).order_by('-total')

    max_layanan = layanan_data[0]['total'] if layanan_data else 1
    chart_layanan = [
        {
            'kategori': item['kategori'].capitalize(),
            'total': item['total'],
            'persen': round(item['total'] / max_layanan * 100),
        }
        for item in layanan_data
    ]

    # Riwayat transaksi terbaru
    transaksi_terbaru = Transaksi.objects.all()[:20]

    context = {
        'active_nav': 'keuangan',
        'pemasukan': pemasukan,
        'pengeluaran': pengeluaran,
        'laba': laba,
        'margin': margin,
        'kas': kas,
        'chart_layanan': chart_layanan,
        'transaksi_terbaru': transaksi_terbaru,
        'now': now,
    }
    return render(request, 'dashboard/keuangan.html', context)


@login_required
def jaringan(request):
    """Status jaringan / node."""
    nodes = NetworkNode.objects.all()
    total_nodes = nodes.count()
    nodes_online = nodes.filter(status='on').count()
    nodes_offline = total_nodes - nodes_online
    uptime = round((nodes_online / total_nodes * 100), 1) if total_nodes > 0 else 0

    # Bandwidth terpakai (sum klien * estimasi)
    total_klien = nodes.aggregate(total=Sum('jumlah_klien'))['total'] or 0

    context = {
        'active_nav': 'jaringan',
        'nodes': nodes,
        'total_nodes': total_nodes,
        'nodes_online': nodes_online,
        'nodes_offline': nodes_offline,
        'uptime': uptime,
        'total_klien': total_klien,
    }
    return render(request, 'dashboard/jaringan.html', context)


@login_required
def tiket_list(request):
    """Daftar tiket gangguan."""
    tiket = TiketGangguan.objects.select_related('pelanggan').all()
    tiket_aktif = tiket.exclude(status='selesai').count()
    belum_ditangani = tiket.filter(status='belum').count()

    context = {
        'active_nav': 'tiket',
        'tiket_list': tiket,
        'tiket_aktif': tiket_aktif,
        'belum_ditangani': belum_ditangani,
    }
    return render(request, 'dashboard/tiket.html', context)


@login_required
def layanan(request):
    """Layanan tambahan - toggle aktif/nonaktif."""
    layanan_list = LayananTambahan.objects.all()

    context = {
        'active_nav': 'layanan',
        'layanan_list': layanan_list,
    }
    return render(request, 'dashboard/layanan.html', context)


@login_required
def toggle_layanan(request, pk):
    """Toggle layanan tambahan on/off via AJAX."""
    if request.method == 'POST':
        try:
            svc = LayananTambahan.objects.get(pk=pk)
            svc.aktif = not svc.aktif
            svc.save()
            return JsonResponse({'status': 'ok', 'aktif': svc.aktif})
        except LayananTambahan.DoesNotExist:
            return JsonResponse({'status': 'error'}, status=404)
    return JsonResponse({'status': 'error'}, status=405)


@login_required
def tambah_data(request):
    """Halaman form tambah data (pelanggan/transaksi/tiket)."""
    pelanggan_form = PelangganForm()
    transaksi_form = TransaksiForm()
    tiket_form = TiketForm()

    context = {
        'active_nav': 'form',
        'pelanggan_form': pelanggan_form,
        'transaksi_form': transaksi_form,
        'tiket_form': tiket_form,
    }
    return render(request, 'dashboard/tambah_data.html', context)


@login_required
def pelanggan_create(request):
    """Simpan pelanggan baru."""
    if request.method == 'POST':
        form = PelangganForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('pelanggan')
    return redirect('tambah_data')


@login_required
def transaksi_create(request):
    """Simpan transaksi baru."""
    if request.method == 'POST':
        form = TransaksiForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('keuangan')
    return redirect('tambah_data')


@login_required
def tiket_create(request):
    """Simpan tiket gangguan baru."""
    if request.method == 'POST':
        form = TiketForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('tiket')
    return redirect('tambah_data')
