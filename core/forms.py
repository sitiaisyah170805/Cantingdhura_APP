import re

from django import forms

from .models import Pesanan


class PesananForm(forms.ModelForm):
    class Meta:
        model = Pesanan
        fields = (
            'nama_pemesan',
            'nomor_whatsapp',
            'alamat',
            'jumlah',
            'catatan',
            'deskripsi_custom',
        )
        labels = {
            'nama_pemesan': 'Nama',
            'nomor_whatsapp': 'Nomor WhatsApp',
            'alamat': 'Alamat',
            'jumlah': 'Jumlah',
            'catatan': 'Catatan',
            'deskripsi_custom': 'Deskripsi motif yang diinginkan',
        }
        error_messages = {
            'nama_pemesan': {'required': 'Nama wajib diisi.'},
            'nomor_whatsapp': {'required': 'Nomor WhatsApp wajib diisi.'},
            'alamat': {'required': 'Alamat wajib diisi.'},
            'jumlah': {
                'required': 'Jumlah wajib diisi.',
                'min_value': 'Jumlah minimal 1.',
            },
        }
        widgets = {
            'nama_pemesan': forms.TextInput(attrs={'autocomplete': 'name'}),
            'nomor_whatsapp': forms.TelInput(attrs={'inputmode': 'numeric', 'autocomplete': 'tel'}),
            'alamat': forms.Textarea(attrs={'rows': 3, 'autocomplete': 'street-address'}),
            'jumlah': forms.NumberInput(attrs={'min': 1, 'value': 1}),
            'catatan': forms.Textarea(attrs={'rows': 3}),
            'deskripsi_custom': forms.Textarea(attrs={
                'rows': 4,
                'placeholder': 'Motif, ukuran, atau jenis kain yang diinginkan',
            }),
        }

    def __init__(self, *args, produk, jenis, **kwargs):
        super().__init__(*args, **kwargs)
        self.produk = produk
        self.jenis_pesanan = jenis
        if jenis != 'custom':
            self.fields.pop('deskripsi_custom')

    def clean_nomor_whatsapp(self):
        nomor = self.cleaned_data['nomor_whatsapp'].strip()
        if not re.fullmatch(r'[0-9]{9,15}', nomor):
            raise forms.ValidationError(
                'Nomor WhatsApp harus berupa 9 sampai 15 digit angka.'
            )
        return nomor

    def save(self, commit=True):
        pesanan = super().save(commit=False)
        pesanan.produk = self.produk
        pesanan.jenis = self.jenis_pesanan
        if commit:
            pesanan.save()
        return pesanan
