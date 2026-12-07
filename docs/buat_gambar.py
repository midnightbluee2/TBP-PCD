"""Buat gambar untuk laporan (docs/figures/) langsung dari kode test-full.ipynb.

Jalankan dari root repo:
    python docs/buat_gambar.py

Skrip ini mengeksekusi semua sel kode notebook (hasilnya deterministik, sama seperti
"Run All"), lalu membuat gambar berukuran kolom IEEE dari variabel hasil notebook.
"""
import contextlib
import io
import json
import os
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
FIG = ROOT / "docs" / "figures"
FIG.mkdir(parents=True, exist_ok=True)
os.chdir(ROOT)

# ---------- jalankan notebook ----------
nb = json.load(open(ROOT / "test-full.ipynb", encoding="utf-8"))
g = {"__name__": "__main__"}
for i, c in enumerate(nb["cells"]):
    if c["cell_type"] != "code":
        continue
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile("".join(c["source"]), f"<sel {i}>", "exec"), g)
    plt.close("all")
print("Notebook selesai dieksekusi.")

np, cv2, pd = g["np"], g["cv2"], g["pd"]
data = g["data"]

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"],
    "font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8, "legend.fontsize": 7,
    "xtick.labelsize": 7, "ytick.labelsize": 7, "savefig.dpi": 300, "savefig.bbox": "tight",
})
WARNA = {"LSB": "#1f77b4", "LSB-CA": "#ff7f0e", "DCT": "#2ca02c"}
KOLOM = 3.5   # lebar satu kolom IEEE (inci)

# ---------- 1. contoh dataset ----------
contoh = {}
for d in data:
    jenis = d["nama"].split("-")[0]
    contoh.setdefault(jenis, d)
fig, ax = plt.subplots(1, 3, figsize=(KOLOM, 1.35))
for a, jenis in zip(ax, ["NORMAL", "BACTERIA", "VIRUS"]):
    a.imshow(contoh[jenis]["img"], cmap="gray", vmin=0, vmax=255)
    a.set_title(jenis, fontsize=7)
    a.axis("off")
fig.savefig(FIG / "fig_dataset.png")
plt.close(fig)

# ---------- 2. blok DCT: urutan zigzag & posisi penyisipan ----------
zz = g["urutan_zigzag"]()
Q = g["tabel_kuantisasi"](g["QF_DCT"])
pos = set(zz[i] for i in g["POSISI_ZIGZAG"])
fig, a = plt.subplots(figsize=(KOLOM * 0.62, KOLOM * 0.62))
for k, (r, c) in enumerate(zz):
    warna = "#2ca02c" if (r, c) in pos else ("#dddddd" if k == 0 else "white")
    a.add_patch(plt.Rectangle((c, r), 1, 1, facecolor=warna, edgecolor="black", lw=0.5))
    a.text(c + 0.5, r + 0.38, str(k), ha="center", va="center", fontsize=6.5, weight="bold")
    a.text(c + 0.5, r + 0.72, f"Q={int(Q[r, c])}", ha="center", va="center", fontsize=4.5, color="#444444")
a.plot([zz[k][1] + 0.5 for k in range(10)], [zz[k][0] + 0.5 for k in range(10)], color="#d62728", lw=0.5, alpha=0.35, zorder=3)
a.set_xlim(0, 8); a.set_ylim(8, 0); a.set_aspect("equal"); a.axis("off")
fig.savefig(FIG / "fig_dct_blok.png")
plt.close(fig)

# ---------- 3. cover dan peta selisih ----------
idx = 0
cover = data[idx]["img"]
sumber = [("LSB", g["hasil_lsb"]), ("LSB-CA", g["hasil_lsb_ca"]), ("DCT", g["hasil_dct"])]
fig = plt.figure(figsize=(2 * KOLOM, 2.1))
gs = fig.add_gridspec(3, 2, width_ratios=[1, 2.6], wspace=0.12, hspace=0.75)
a0 = fig.add_subplot(gs[:, 0])
a0.imshow(cover, cmap="gray", vmin=0, vmax=255)
a0.add_patch(plt.Rectangle((0, 0), 511, 16, fill=False, ec="red", lw=0.8))
a0.set_title("(a) Cover")
a0.axis("off")
for r, (m, hasil) in enumerate(sumber):
    selisih = np.abs(cover.astype(np.int16) - hasil[idx]["stego"].astype(np.int16))
    a = fig.add_subplot(gs[r, 1])
    # skala per metode (hitam = 0, putih = selisih maksimum metode tsb.) agar selisih kecil tetap terlihat
    a.imshow(selisih[:16], cmap="gray", vmin=0, vmax=max(1, selisih.max()), aspect="auto", interpolation="nearest")
    a.set_title(f"({'bcd'[r]}) |cover $-$ stego| {m}, baris 0$-$15 (skala 0$-${selisih.max()}): "
                f"{np.count_nonzero(selisih)} piksel berubah", loc="left")
    a.set_yticks([0, 8, 15]); a.tick_params(length=2)
    if r < 2:
        a.set_xticklabels([])
    else:
        a.set_xlabel("Kolom piksel")
fig.savefig(FIG / "fig_selisih.png")
plt.close(fig)

# ---------- 4. BER vs QF, dengan baseline ----------
df_rata, df_base = g["df_rata"], g["df_baseline"]
x_lbl = ["Tanpa\nJPEG", "QF 90", "QF 75", "QF 50"]
x = np.arange(4)
fig, a = plt.subplots(figsize=(KOLOM, 2.2))
for m in ["LSB", "LSB-CA", "DCT"]:
    y = [0.0] + list(df_rata[f"BER {m} (%)"])
    a.plot(x, y, marker="o", ms=3.5, lw=1.2, color=WARNA[m], label=m)
    a.plot(x, df_base[f"Baseline BER {m} (%)"].values, ls="--", lw=0.8, color=WARNA[m],
           label=f"Baseline {m}")
a.set_xticks(x, x_lbl)
a.set_ylabel("BER (%)")
a.set_ylim(-3, 60)
a.grid(alpha=0.3)
a.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.2), frameon=False)
fig.savefig(FIG / "fig_ber_qf.png")
plt.close(fig)

# ---------- 5. trade-off QF_DCT ----------
s = g["df_sens"]
s = s[s["Parameter"].str.startswith("QF_DCT")].copy()
s["qe"] = s["Nilai"].str.extract(r"(\d+)").astype(int)
fig, a = plt.subplots(figsize=(KOLOM, 2.2))
lebar = 0.25
for k, qf in enumerate([90, 75, 50]):
    xs = np.arange(len(s)) + (k - 1) * lebar
    a.bar(xs, s[f"BER QF{qf} (%)"], lebar, label=f"JPEG QF {qf}", color=["#4c72b0", "#dd8452", "#c44e52"][k])
    for xi, v in zip(xs, s[f"BER QF{qf} (%)"]):
        if v < 5:
            a.text(xi, v + 0.8, f"{v:.2f}", ha="center", va="bottom", fontsize=5, rotation=90)
a.set_xticks(np.arange(len(s)), [rf"QF$_\mathrm{{DCT}}$ = {q}" for q in s["qe"]])
a.set_ylabel("BER (%)")
a.set_ylim(0, 55)
a2 = a.twinx()
a2.plot(np.arange(len(s)), s["PSNR (dB)"], "k-o", ms=3.5, lw=1, label="PSNR stego")
for xi, v in zip(np.arange(len(s)), s["PSNR (dB)"]):
    a2.annotate(f"{v:.2f} dB", (xi, v), textcoords="offset points", xytext=(0, -12), ha="center", fontsize=6.5,
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))
a2.set_ylabel("PSNR (dB)")
a2.set_ylim(40, 70)
h1, l1 = a.get_legend_handles_labels(); h2, l2 = a2.get_legend_handles_labels()
a.legend(h1 + h2, l1 + l2, loc="lower center", bbox_to_anchor=(0.5, 1.01), ncol=4, frameon=False, columnspacing=0.8)
a.grid(axis="y", alpha=0.3)
fig.savefig(FIG / "fig_qfdct.png")
plt.close(fig)

# ---------- 6. PSNR vs payload ----------
p = g["df_payload"]
fig, a = plt.subplots(figsize=(KOLOM, 2.0))
for nama, m in [("LSB Standar", "LSB"), ("LSB-CA", "LSB-CA"), ("DCT Basis-3", "DCT")]:
    q = p[p["Metode"] == nama].sort_values("Payload (bit)")
    a.plot(q["Payload (bit)"], q["PSNR (dB)"], marker="o", ms=3.5, color=WARNA[m], label=m)
a.set_xscale("log")
a.set_xticks([153, 1024, 8192], ["153\n(nama file)", "1024\n(128 byte)", "8192\n(1024 byte)"])
a.minorticks_off()
a.set_xlabel("Payload (bit, skala log)")
a.set_ylabel("PSNR (dB)")
a.grid(alpha=0.3, which="both")
a.legend()
fig.savefig(FIG / "fig_payload.png")
plt.close(fig)

# ---------- ringkasan angka untuk dicek terhadap laporan ----------
with pd.option_context("display.width", 200, "display.max_columns", 30):
    print(g["df_sebelum"].mean(numeric_only=True).round(4))
    print(df_rata)
    print(df_base.round(2))
    print(g["df_utuh"])
    print(g["df_sens"].round(4))
    print(g["df_payload"].round(4))
print("Gambar tersimpan di", FIG)
