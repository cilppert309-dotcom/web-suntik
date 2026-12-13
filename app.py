from flask import Flask, render_template, request, send_from_directory, redirect
import os, time, json
app = Flask(__name__)
os.makedirs("uploads", exist_ok=True)
FILE_ORDER = "orders.json"
LAYANAN = {
    "Followers Saluran WA - 50 = 1K": 1000,
    "Followers Saluran WA - 100 = 2K": 2000,
    "Followers Saluran WA - 200 = 4K": 4000,
    "Followers Saluran WA - 500 = 10K": 10000,
    "Followers Saluran WA - 1000 = 15K": 15000,
    "Followers Saluran Telegram - 50 = 1K": 1000,
    "Followers Saluran Telegram - 100 = 2K": 2000,
    "Followers Saluran Telegram - 200 = 4K": 4000,
    "Followers Saluran Telegram - 500 = 10K": 10000,
    "Followers Saluran Telegram - 1000 = 15K": 15000,
    "Followers IG - 50 = 2,5K": 2500,
    "Followers IG - 100 = 5K": 5000,
    "Followers IG - 200 = 10K": 10000,
    "Followers IG - 500 = 20K": 20000,
    "Followers IG - 1000 = 40K": 40000,
    "Like IG - 100 = 2K": 2000,
    "Like IG - 200 = 4K": 4000,
    "Like IG - 300 = 6K": 6000,
    "Like IG - 500 = 10K": 10000,
    "Like IG - 1000 = 25K": 25000,
    "Views IG - 100 = 1K": 1000,
    "Views IG - 200 = 2K": 2000,
    "Views IG - 300 = 3K": 3000,
    "Views IG - 500 = 5K": 5000,
    "Views IG - 1000 = 10K": 10000,
    "Followers TikTok - 50 = 2K": 2000,
    "Followers TikTok - 100 = 4K": 4000,
    "Followers TikTok - 200 = 8K": 8000,
    "Followers TikTok - 500 = 20K": 20000,
    "Followers TikTok - 1000 = 40K": 40000,
    "Like TikTok - 100 = 2K": 2000,
    "Like TikTok - 200 = 6K": 6000,
    "Like TikTok - 300 = 9K": 9000,
    "Like TikTok - 500 = 15K": 15000,
    "Like TikTok - 1000 = 25K": 25000,
    "Views TikTok - 100 = 1K": 1000,
    "Views TikTok - 200 = 2K": 2000,
    "Views TikTok - 300 = 3K": 3000,
    "Views TikTok - 500 = 5K": 5000,
    "Views TikTok - 1000 = 10K": 10000,
}
def load_orders():
    if not os.path.exists(FILE_ORDER):
        return []
    try:
        with open(FILE_ORDER, "r") as f:
            return json.load(f)
    except:
        return []
def save_orders(orders):
    with open(FILE_ORDER, "w") as f:
        json.dump(orders, f)
orders = load_orders()
BASE = "<body style='font-family:sans-serif;background:#f0f0f5;padding:20px'><div style='background:white;padding:20px;border-radius:12px;max-width:700px;margin:auto'><a href='/'>Kembali ke Panel</a><br><br>"
@app.route("/", methods=["GET","POST"])
def index():
    global orders
    orders = load_orders()
    if request.method == "POST":
        layanan = request.form["layanan"]; link = request.form["link"]; total = LAYANAN[layanan]
        oid = len(orders)
        orders.append({"id": oid, "layanan": layanan, "link": link, "total": total, "bukti": None, "status": "Menunggu Bukti"})
        save_orders(orders)
        return BASE + f"<h2>Pesanan Diterima!</h2><p>{layanan}</p><p>{link}</p><h3>Total Bayar: Rp {total}</h3><div style='background:#fff3cd;padding:12px;border-radius:10px'><b>⚠️ Pastikan Channel / Grup / Akun kamu sudah PUBLIK</b>, jangan Private. Jika Private, pesanan gagal.</div><p>Silahkan Bayar - Scan QRIS di bawah:</p><img src='/static/qris.jpg' style='width:100%;border-radius:10px'><p>Setelah bayar sesuai nominal, Upload Bukti Pembayaran:</p><form action='/upload/{oid}' method='POST' enctype='multipart/form-data'><input type='file' name='bukti' required><br><br><button style='background:#6a0dad;color:white;padding:12px;width:100%;border:none;border-radius:10px'>KIRIM BUKTI</button></form><br><a href='/cek/{oid}'>Cek Status</a></div></body>"
    return render_template("index.html", layanan=LAYANAN)
@app.route("/riwayat")
def riwayat():
    orders = load_orders()
    h = BASE + "<h2>Riwayat Pesanan</h2>"
    for o in orders:
        h += f"<hr><p><b>#{o['id']} {o['layanan']}</b><br>{o['link']} | Rp {o['total']} | <b>{o['status']}</b> | <a href='/cek/{o['id']}'>Cek</a></p>"
    return h + "</div></body>" if orders else h + "<p>Belum ada pesanan.</p></div></body>"
@app.route("/layanan")
def layanan():
    h = BASE + "<h2>Daftar Layanan</h2>"
    for k,v in LAYANAN.items():
        h += f"<p>{k} - Rp {v}</p>"
    return h + "</div></body>"
@app.route("/upload/<int:oid>", methods=["POST"])
def upload(oid):
    orders = load_orders()
    f = request.files["bukti"]; nama = f"{int(time.time())}_{f.filename}"; f.save(os.path.join("uploads", nama))
    orders[oid]["bukti"] = nama; orders[oid]["status"] = "Menunggu Verifikasi"
    save_orders(orders)
    return BASE + f"<h2>Terimakasih!</h2><p>Mohon tunggu, pesanan sedang di cek admin.</p><p>Admin akan mengecek bukti & nominal pembayaran kamu.</p><a href='/cek/{oid}'>Cek Status Pesanan</a></div></body>"
@app.route("/cek/<int:oid>")
def cek(oid):
    orders = load_orders()
    o = orders[oid]
    if o["status"] == "Sukses":
        pesan = "<h2 style='color:green'>Orderan Sukses!</h2><p>Terimakasih sudah order di ZIX STORE.</p><p>Pesanan kamu sudah selesai, jangan lupa order lagi ya.</p>"
    elif o["status"] == "Diproses":
        pesan = "<h2 style='color:green'>Orderan Sedang Diproses</h2><p>Terimakasih sudah order di ZIX STORE.</p><p>Pesanan kamu sedang kami proses, mohon ditunggu ya.</p>"
    elif o["status"] == "Ditolak":
        pesan = "<h2 style='color:red'>Maaf, Pembayaran Ditolak</h2><p>Maaf, pembayaran kamu ditolak karena nominal tidak sesuai dengan total orderan atau bukti tidak valid / tidak terbaca.</p><p>Silahkan cek lagi nominal & bukti transfer kamu, lalu order ulang atau hubungi admin untuk bantuan.</p>"
    elif o["status"] == "Menunggu Verifikasi":
        pesan = "<h2>Mohon Tunggu</h2><p>Pesanan sedang di cek admin. Mohon tunggu sebentar, admin akan segera verifikasi bukti pembayaran kamu.</p>"
    elif o["status"] == "Menunggu Bukti":
        pesan = "<h2>Menunggu Bukti</h2><p>Silahkan bayar sesuai nominal lalu upload bukti pembayaran kamu.</p>"
    else:
        pesan = f"<h2>Status: {o['status']}</h2>"
    return BASE + f"<h3>{o['layanan']}</h3><p>{o['link']} - Rp {o['total']}</p>{pesan}<br><a href='/riwayat'>Lihat Riwayat</a></div></body>"
@app.route("/admin")
def admin():
    orders = load_orders()
    h = BASE + "<h2>Admin - Order Masuk</h2>"
    for o in orders:
        bukti = f"<br><a href='/uploads/{o['bukti']}' target='_blank'>LIHAT BUKTI</a><br><img src='/uploads/{o['bukti']}' width='250'>" if o['bukti'] else "<br><i>Belum upload</i>"
        if o['status'] == "Diproses":
            tombol = f"<br><br><a href='/selesai/{o['id']}' style='background:blue;color:white;padding:10px;text-decoration:none;border-radius:8px'>SELESAI / SUKSES</a>"
        elif o['status'] == "Menunggu Verifikasi":
            tombol = f"<br><br><a href='/terima/{o['id']}' style='background:green;color:white;padding:10px;text-decoration:none;border-radius:8px'>TERIMA</a> <a href='/tolak/{o['id']}' style='background:red;color:white;padding:10px;text-decoration:none;border-radius:8px'>TOLAK</a>"
        else:
            tombol = ""
        h += f"<hr><p><b>#{o['id']} {o['layanan']}</b> | {o['link']} | Rp {o['total']} | <b>{o['status']}</b> {bukti} {tombol}</p>"
    return h + "</div></body>"
@app.route("/terima/<int:oid>")
def terima(oid):
    orders = load_orders(); orders[oid]["status"] = "Diproses"; save_orders(orders); return redirect("/admin")
@app.route("/tolak/<int:oid>")
def tolak(oid):
    orders = load_orders(); orders[oid]["status"] = "Ditolak"; save_orders(orders); return redirect("/admin")
@app.route("/selesai/<int:oid>")
def selesai(oid):
    orders = load_orders(); orders[oid]["status"] = "Sukses"; save_orders(orders); return redirect("/admin")
@app.route("/uploads/<nama>")
def lihat(nama): return send_from_directory("uploads", nama)
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
