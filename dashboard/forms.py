from django import forms
from .models import Pelanggan, Transaksi, TiketGangguan


class PelangganForm(forms.ModelForm):
    """Form untuk menambah/mengedit pelanggan."""

    class Meta:
        model = Pelanggan
        fields = [
            'nama', 'nomor_hp', 'alamat', 'paket',
            'tanggal_pasang', 'layanan_tambahan',
            'status_tagihan', 'catatan'
        ]
        widgets = {
            'nama': forms.TextInput(attrs={
                'placeholder': 'cth. Sri Bunga',
                'class': 'form-input'
            }),
            'nomor_hp': forms.TextInput(attrs={
                'placeholder': '08xx-xxxx-xxxx',
                'class': 'form-input'
            }),
            'alamat': forms.TextInput(attrs={
                'placeholder': 'cth. Blok C No.12, RW.04',
                'class': 'form-input'
            }),
            'paket': forms.Select(attrs={'class': 'form-input'}),
            'tanggal_pasang': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-input'
            }),
            'layanan_tambahan': forms.Select(attrs={'class': 'form-input'}),
            'status_tagihan': forms.Select(attrs={'class': 'form-input'}),
            'catatan': forms.Textarea(attrs={
                'placeholder': 'Kondisi lokasi, jarak tiang terdekat, dll.',
                'class': 'form-input',
                'rows': 3,
            }),
        }


class TransaksiForm(forms.ModelForm):
    """Form untuk mencatat transaksi keuangan."""

    class Meta:
        model = Transaksi
        fields = ['jenis', 'tanggal', 'nominal', 'kategori', 'metode', 'keterangan']
        widgets = {
            'jenis': forms.HiddenInput(),
            'tanggal': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-input'
            }),
            'nominal': forms.NumberInput(attrs={
                'placeholder': 'cth. 150000',
                'class': 'form-input'
            }),
            'kategori': forms.Select(attrs={'class': 'form-input'}),
            'metode': forms.Select(attrs={'class': 'form-input'}),
            'keterangan': forms.TextInput(attrs={
                'placeholder': 'cth. Pembayaran internet — Sri Bunga',
                'class': 'form-input'
            }),
        }


class TiketForm(forms.ModelForm):
    """Form untuk membuat tiket gangguan."""

    class Meta:
        model = TiketGangguan
        fields = ['pelanggan', 'prioritas', 'masalah', 'ditugaskan_ke', 'estimasi_selesai']
        widgets = {
            'pelanggan': forms.Select(attrs={'class': 'form-input'}),
            'prioritas': forms.Select(attrs={'class': 'form-input'}),
            'masalah': forms.Textarea(attrs={
                'placeholder': 'cth. Koneksi putus-putus sejak pagi',
                'class': 'form-input',
                'rows': 3,
            }),
            'ditugaskan_ke': forms.Select(
                choices=[('Teknisi Budi', 'Teknisi Budi'), ('Admin', 'Admin')],
                attrs={'class': 'form-input'}
            ),
            'estimasi_selesai': forms.DateInput(attrs={
                'type': 'date',
                'class': 'form-input'
            }),
        }
