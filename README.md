# sync-omniroute-to-opencode

Sinkronkan daftar model dari [OmniRoute](https://github.com/danielmiessler/OmniRoute) ke konfigurasi [opencode](https://opencode.ai) secara otomatis.

Tidak perlu lagi menyalin-tempel ID model satu per satu. Jalankan satu skrip, dan `opencode.json` langsung berisi semua model yang tersedia di OmniRoute.

## Fitur

- Mengambil daftar model langsung dari endpoint `/v1/models` OmniRoute.
- Menulis hasilnya ke `~/.config/opencode/opencode.json` tanpa menimpa provider lain.
- Hanya memperbarui blok `provider.omniroute.models` — konfigurasi lain tetap utuh.
- Tanpa dependensi tambahan, hanya pakai pustaka standar Python.

## Prasyarat

- Python 3.7+
- OmniRoute berjalan di `http://localhost:20128`
- opencode sudah terpasang dan memiliki file `~/.config/opencode/opencode.json`

## Instalasi

```bash
git clone https://github.com/machfudin/sync-omniroute-to-opencode.git
cd sync-omniroute-to-opencode
```

## Penggunaan

```bash
python sync_omniroute.py
```

Output yang diharapkan:

```
[+] Menghubungi OmniRoute di http://localhost:20128/v1/models...
[✔] Berhasil! Total 42 model OmniRoute tersinkronisasi ke:
    /home/user/.config/opencode/opencode.json
```

## Konfigurasi

Ubah variabel di bagian atas `sync_omniroute.py` jika setup Anda berbeda:

| Variabel          | Default                                      | Keterangan                          |
| ----------------- | -------------------------------------------- | ----------------------------------- |
| `PORT`            | `20128`                                      | Port tempat OmniRoute berjalan      |
| `OMNIROUTE_URL`   | `http://localhost:{PORT}`                     | URL dasar OmniRoute                 |
| `CONFIG_PATH`     | `~/.config/opencode/opencode.json`           | Lokasi file konfigurasi opencode    |

## Cara Kerja

1. Skrip memanggil `GET /v1/models` pada OmniRoute.
2. Setiap model diubah menjadi entri `{"name": "<id>"}` di bawah `provider.omniroute.models`.
3. File `opencode.json` yang ada dibaca, bagian `omniroute` diperbarui, lalu disimpan kembali.

## Lisensi

MIT
