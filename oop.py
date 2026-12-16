import tkinter as tk
from datetime import datetime


# ==========================================
# 1. BIZNES MANTIQ (OOP VA INKAPSULYATSIYA)
# ==========================================
class BankHisobi:
    def __init__(self, mijoz_ismi: str, karta_raqami: str, pin: str, balans: float = 0.0, tarix=None):
        self.mijoz_ismi = mijoz_ismi
        self.karta_raqami = karta_raqami
        # Inkapsulyatsiya: tashqaridan to'g'ridan-to'g'ri o'zgartirib bo'lmaydigan atributlar
        self.__pin = pin
        self.__balans = float(balans)
        self.__tarix = tarix if tarix is not None else []

    @property
    def balans(self) -> float:
        return self.__balans

    @property
    def tarix(self) -> list:
        return list(self.__tarix)

    def pin_tekshir(self, kiritilgan_pin: str) -> bool:
        return self.__pin == kiritilgan_pin

    def _tarixga_qosh(self, turi: str, summa: float):
        vaqt = datetime.now().strftime("%d.%m.%Y %H:%M")
        self.__tarix.insert(0, {"vaqt": vaqt, "turi": turi, "summa": summa})
        self.__tarix = self.__tarix[:12]

    def pul_qoyish(self, summa: float) -> str:
        if summa <= 0:
            raise ValueError("Summa 0 dan katta bo'lishi kerak!")
        self.__balans += summa
        self._tarixga_qosh("Kirim", summa)
        return f"+{summa:,.0f} so'm hisobga qo'shildi"

    def pul_yechish(self, summa: float) -> str:
        if summa <= 0:
            raise ValueError("Summa 0 dan katta bo'lishi kerak!")
        if summa > self.__balans:
            raise ValueError("Hisobda mablag' yetarli emas!")
        self.__balans -= summa
        self._tarixga_qosh("Chiqim", summa)
        return f"-{summa:,.0f} so'm hisobdan yechildi"

    def faylga_saqlash(self, fayl_nomi: str = "mijoz.txt"):
        with open(fayl_nomi, "w", encoding="utf-8") as fayl:
            fayl.write(f"{self.mijoz_ismi}|{self.karta_raqami}|{self.__pin}|{self.__balans}\n")
            for yozuv in self.__tarix:
                fayl.write(f"{yozuv['vaqt']};{yozuv['turi']};{yozuv['summa']}\n")

    @staticmethod
    def pin_togrimi(pin: str) -> bool:
        return len(pin) == 4 and pin.isdigit()

    @classmethod
    def fayldan_yuklash(cls, fayl_nomi: str = "mijoz.txt"):
        try:
            with open(fayl_nomi, "r", encoding="utf-8") as fayl:
                qatorlar = [q.strip() for q in fayl.readlines() if q.strip()]
                ism, karta, pin, balans = qatorlar[0].split("|")
                tarix = []
                for qator in qatorlar[1:]:
                    vaqt, turi, summa = qator.split(";")
                    tarix.append({"vaqt": vaqt, "turi": turi, "summa": float(summa)})
                return cls(ism, karta, pin, float(balans), tarix)
        except (FileNotFoundError, ValueError, IndexError):
            boshlangich_tarix = [
                {"vaqt": datetime.now().strftime("%d.%m.%Y %H:%M"), "turi": "Kirim", "summa": 500000.0}
            ]
            yangi_mijoz = cls("Ali Valiyev", "8600 4912 3456 7890", "1234", 500000.0, boshlangich_tarix)
            yangi_mijoz.faylga_saqlash(fayl_nomi)
            return yangi_mijoz

    # Maxsus metod (__str__) - elektron chek ko'rinishida matn qaytaradi
    def __str__(self) -> str:
        vaqt = datetime.now().strftime("%d.%m.%Y  %H:%M:%S")
        return (
            f"================================\n"
            f"      AL-XORAZMIY BANK ATM      \n"
            f"================================\n"
            f"Sana:    {vaqt}\n"
            f"Mijoz:   {self.mijoz_ismi}\n"
            f"Karta:   {self.karta_raqami}\n"
            f"Holat:   MUVAFFAQIYATLI\n"
            f"--------------------------------\n"
            f"BALANS:  {self.__balans:,.0f} UZS\n"
            f"================================"
        )


# ==========================================
# 2. GRAFIK INTERFEYS (MODERN DARK UI)
# ==========================================
class BankomatApp(tk.Tk):
    BG_ASOSIY = "#0B1120"
    BG_PANEL = "#131C31"
    BG_INPUT = "#1E293B"
    CHEGARA = "#2A3954"
    MATN_OQ = "#F8FAFC"
    MATN_KULRANG = "#94A3B8"
    YASHIL = "#10B981"
    YASHIL_HOVER = "#059669"
    QIZIL = "#F43F5E"
    QIZIL_HOVER = "#E11D48"
    KOK = "#3B82F6"
    KOK_HOVER = "#2563EB"
    BINAFSHA = "#6366F1"
    BINAFSHA_HOVER = "#4F46E5"

    def __init__(self):
        super().__init__()
        self.title("Al-Xorazmiy Bank • ATM")
        self.configure(bg=self.BG_ASOSIY)
        self.resizable(False, False)
        self.oynani_markazlash(420, 640)

        self.hisob = BankHisobi.fayldan_yuklash()

        self.login_frame = tk.Frame(self, bg=self.BG_ASOSIY, padx=28, pady=24)
        self.asosiy_frame = tk.Frame(self, bg=self.BG_ASOSIY, padx=24, pady=18)

        self.login_oynasini_yaratish()
        self.asosiy_oynani_yaratish()

        self.login_frame.pack(fill="both", expand=True)

    def oynani_markazlash(self, eni: int, boyi: int):
        ekran_eni = self.winfo_screenwidth()
        ekran_boyi = self.winfo_screenheight()
        x = (ekran_eni - eni) // 2
        y = (ekran_boyi - boyi) // 2
        self.geometry(f"{eni}x{boyi}+{x}+{y}")

    def tugma_yarat(self, parent, text, bg, hover_bg, command, **kwargs) -> tk.Button:
        tugma = tk.Button(
            parent,
            text=text,
            bg=bg,
            fg=self.MATN_OQ,
            activebackground=hover_bg,
            activeforeground=self.MATN_OQ,
            relief="flat",
            bd=0,
            cursor="hand2",
            command=command,
            **kwargs
        )
        tugma.bind("<Enter>", lambda e: tugma.config(bg=hover_bg))
        tugma.bind("<Leave>", lambda e: tugma.config(bg=bg))
        return tugma

    # ------------------------------------------
    # 1-SAHIFA: PIN-KOD BILAN KIRISH
    # ------------------------------------------
    def login_oynasini_yaratish(self):
        # Bank logotipi (Canvas)
        logo_canvas = tk.Canvas(
            self.login_frame, width=64, height=64,
            bg=self.BG_ASOSIY, highlightthickness=0
        )
        logo_canvas.pack(pady=(6, 8))
        logo_canvas.create_oval(4, 4, 60, 60, fill="#064E3B", outline=self.YASHIL, width=2)
        logo_canvas.create_text(32, 32, text="AX", font=("Segoe UI", 18, "bold"), fill=self.YASHIL)

        tk.Label(
            self.login_frame,
            text="AL-XORAZMIY BANK",
            font=("Segoe UI", 17, "bold"),
            bg=self.BG_ASOSIY,
            fg=self.MATN_OQ
        ).pack()

        tk.Label(
            self.login_frame,
            text="Terminalga kirish • Sinov PIN: 1234",
            font=("Segoe UI", 9),
            bg=self.BG_ASOSIY,
            fg=self.MATN_KULRANG
        ).pack(pady=(2, 18))

        self.pin_entry = tk.Entry(
            self.login_frame,
            font=("Consolas", 22, "bold"),
            show="●",
            justify="center",
            bg=self.BG_INPUT,
            fg=self.YASHIL,
            insertbackground=self.MATN_OQ,
            relief="flat",
            highlightthickness=2,
            highlightbackground=self.CHEGARA,
            highlightcolor=self.YASHIL,
            width=10
        )
        self.pin_entry.pack(ipady=8)
        self.pin_entry.focus_set()
        self.pin_entry.bind("<Return>", lambda e: self.tizimga_kirish())

        self.login_xato_label = tk.Label(
            self.login_frame,
            text="",
            font=("Segoe UI", 9, "bold"),
            bg=self.BG_ASOSIY,
            fg=self.QIZIL
        )
        self.login_xato_label.pack(pady=(8, 8))

        # Sensorli Numpad klaviatura
        numpad_frame = tk.Frame(self.login_frame, bg=self.BG_ASOSIY)
        numpad_frame.pack(pady=4)

        tugmalar = [
            ("1", 0, 0), ("2", 0, 1), ("3", 0, 2),
            ("4", 1, 0), ("5", 1, 1), ("6", 1, 2),
            ("7", 2, 0), ("8", 2, 1), ("9", 2, 2),
            ("C", 3, 0), ("0", 3, 1), ("<", 3, 2),
        ]

        for belgi, qator, ustun in tugmalar:
            if belgi == "C":
                amal = lambda: self.pin_entry.delete(0, tk.END)
                rang = "#334155"
            elif belgi == "<":
                amal = lambda: self.pin_entry.delete(max(0, len(self.pin_entry.get()) - 1), tk.END)
                rang = "#334155"
            else:
                amal = lambda b=belgi: self.pin_ga_yozish(b)
                rang = self.BG_PANEL

            btn = self.tugma_yarat(
                numpad_frame,
                text=belgi,
                bg=rang,
                hover_bg="#475569",
                command=amal,
                font=("Segoe UI", 14, "bold"),
                width=6,
                height=2
            )
            btn.grid(row=qator, column=ustun, padx=5, pady=5)

        self.tugma_yarat(
            self.login_frame,
            text="TIZIMGA KIRISH",
            bg=self.YASHIL,
            hover_bg=self.YASHIL_HOVER,
            command=self.tizimga_kirish,
            font=("Segoe UI", 11, "bold"),
            width=26,
            height=2
        ).pack(pady=(18, 0))

    def pin_ga_yozish(self, raqam: str):
        if len(self.pin_entry.get()) < 4:
            self.pin_entry.insert(tk.END, raqam)

    def tizimga_kirish(self):
        pin = self.pin_entry.get().strip()
        if not BankHisobi.pin_togrimi(pin):
            self.login_xato_label.config(text="PIN-kod 4 ta raqamdan iborat bo'lishi kerak!")
            return

        if self.hisob.pin_tekshir(pin):
            self.login_xato_label.config(text="")
            self.pin_entry.delete(0, tk.END)
            self.login_frame.pack_forget()
            self.asosiy_frame.pack(fill="both", expand=True)
            self.summa_entry.focus_set()
        else:
            self.login_xato_label.config(text="Noto'g'ri PIN-kod kiritildi!")
            self.pin_entry.delete(0, tk.END)

    # ------------------------------------------
    # 2-SAHIFA: ASOSIY BANKOMAT BOSHQARUVI
    # ------------------------------------------
    def asosiy_oynani_yaratish(self):
        # Yuqori panel
        top_bar = tk.Frame(self.asosiy_frame, bg=self.BG_ASOSIY)
        top_bar.pack(fill="x", pady=(0, 12))

        tk.Label(
            top_bar,
            text=f"Xush kelibsiz, {self.hisob.mijoz_ismi.split()[0]}",
            font=("Segoe UI", 13, "bold"),
            bg=self.BG_ASOSIY,
            fg=self.MATN_OQ
        ).pack(side="left")

        self.tugma_yarat(
            top_bar,
            text="Chiqish",
            bg=self.BG_INPUT,
            hover_bg=self.QIZIL,
            command=self.tizimdan_chiqish,
            font=("Segoe UI", 9, "bold"),
            padx=12,
            pady=5
        ).pack(side="right")

        # VIRTUAL PLASTIK KARTA (CANVAS)
        self.karta_canvas = tk.Canvas(
            self.asosiy_frame,
            width=372,
            height=175,
            bg="#064E3B",
            highlightthickness=1,
            highlightbackground=self.YASHIL
        )
        self.karta_canvas.pack(pady=(0, 16))
        self.kartani_chizish()

        # Summa kiritish qismi
        tk.Label(
            self.asosiy_frame,
            text="Amal summasini kiriting (UZS):",
            font=("Segoe UI", 10),
            bg=self.BG_ASOSIY,
            fg=self.MATN_KULRANG
        ).pack(anchor="w", pady=(0, 6))

        self.summa_entry = tk.Entry(
            self.asosiy_frame,
            font=("Consolas", 17, "bold"),
            justify="center",
            bg=self.BG_INPUT,
            fg=self.MATN_OQ,
            insertbackground=self.MATN_OQ,
            relief="flat",
            highlightthickness=2,
            highlightbackground=self.CHEGARA,
            highlightcolor=self.KOK
        )
        self.summa_entry.pack(fill="x", ipady=8)

        # Tezkor summa tugmalari
        tezkor_frame = tk.Frame(self.asosiy_frame, bg=self.BG_ASOSIY)
        tezkor_frame.pack(fill="x", pady=10)

        tezkor_tugmalar = [
            ("+50 000", 50000),
            ("+100 000", 100000),
            ("+200 000", 200000),
            ("Tozalash", 0),
        ]

        for idx, (matn, qiymat) in enumerate(tezkor_tugmalar):
            tezkor_frame.columnconfigure(idx, weight=1)
            btn = self.tugma_yarat(
                tezkor_frame,
                text=matn,
                bg=self.BG_PANEL,
                hover_bg="#334155",
                command=lambda q=qiymat: self.tezkor_summa(q),
                font=("Segoe UI", 9, "bold"),
                pady=6
            )
            btn.grid(row=0, column=idx, sticky="ew", padx=3)

        # Asosiy amallar (2x2 grid)
        amallar_frame = tk.Frame(self.asosiy_frame, bg=self.BG_ASOSIY)
        amallar_frame.pack(fill="x", pady=(6, 12))
        amallar_frame.columnconfigure(0, weight=1)
        amallar_frame.columnconfigure(1, weight=1)

        self.tugma_yarat(
            amallar_frame,
            text="+ Hisobni to'ldirish",
            bg=self.YASHIL,
            hover_bg=self.YASHIL_HOVER,
            command=lambda: self.amal_bajar("qoyish"),
            font=("Segoe UI", 10, "bold"),
            pady=12
        ).grid(row=0, column=0, sticky="ew", padx=(0, 5), pady=(0, 8))

        self.tugma_yarat(
            amallar_frame,
            text="- Pul yechish",
            bg=self.QIZIL,
            hover_bg=self.QIZIL_HOVER,
            command=lambda: self.amal_bajar("yechish"),
            font=("Segoe UI", 10, "bold"),
            pady=12
        ).grid(row=0, column=1, sticky="ew", padx=(5, 0), pady=(0, 8))

        self.tugma_yarat(
            amallar_frame,
            text="Elektron chek",
            bg=self.KOK,
            hover_bg=self.KOK_HOVER,
            command=lambda: self.amal_bajar("chek"),
            font=("Segoe UI", 10, "bold"),
            pady=10
        ).grid(row=1, column=0, sticky="ew", padx=(0, 5))

        self.tugma_yarat(
            amallar_frame,
            text="Operatsiyalar tarixi",
            bg=self.BINAFSHA,
            hover_bg=self.BINAFSHA_HOVER,
            command=self.tarix_oynasini_ochish,
            font=("Segoe UI", 10, "bold"),
            pady=10
        ).grid(row=1, column=1, sticky="ew", padx=(5, 0))

        # Status xabarlar paneli
        self.holat_label = tk.Label(
            self.asosiy_frame,
            text="Amalni tanlang",
            font=("Segoe UI", 9, "bold"),
            bg=self.BG_PANEL,
            fg=self.MATN_KULRANG,
            pady=10
        )
        self.holat_label.pack(fill="x", pady=(4, 0))

    def kartani_chizish(self):
        c = self.karta_canvas
        # Dekorativ doiralar (orqa fon bezagi)
        c.create_oval(230, -40, 410, 140, fill="#047857", outline="")
        c.create_oval(270, 50, 430, 210, fill="#059669", outline="")

        # Bank nomi va karta turi
        c.create_text(20, 24, text="AL-XORAZMIY BANK", anchor="w", font=("Segoe UI", 10, "bold"), fill="#A7F3D0")
        c.create_rectangle(295, 13, 354, 35, fill="#022C22", outline="#34D399")
        c.create_text(324, 24, text="UZCARD", font=("Segoe UI", 8, "bold"), fill="#F8FAFC")

        # Oltin EMV chip
        c.create_rectangle(20, 48, 56, 74, fill="#FBBF24", outline="#F59E0B", width=1)
        c.create_line(32, 48, 32, 74, fill="#B45309")
        c.create_line(44, 48, 44, 74, fill="#B45309")
        c.create_line(20, 61, 56, 61, fill="#B45309")

        # Balans matni
        c.create_text(72, 52, text="Joriy balans", anchor="w", font=("Segoe UI", 8), fill="#D1FAE5")
        self.balans_text_id = c.create_text(
            72, 72,
            text=f"{self.hisob.balans:,.0f} UZS",
            anchor="w",
            font=("Segoe UI", 16, "bold"),
            fill="#FFFFFF"
        )

        # Karta raqami va egasi
        c.create_text(
            20, 118,
            text=self.hisob.karta_raqami,
            anchor="w",
            font=("Consolas", 13, "bold"),
            fill="#ECFDF5"
        )
        c.create_text(
            20, 148,
            text=self.hisob.mijoz_ismi.upper(),
            anchor="w",
            font=("Segoe UI", 9, "bold"),
            fill="#A7F3D0"
        )
        c.create_text(352, 148, text="09/29", anchor="e", font=("Consolas", 9, "bold"), fill="#A7F3D0")

    def balansni_yangila(self):
        self.karta_canvas.itemconfig(self.balans_text_id, text=f"{self.hisob.balans:,.0f} UZS")

    def tezkor_summa(self, qiymat: int):
        if qiymat == 0:
            self.summa_entry.delete(0, tk.END)
            return
        try:
            joriy = float(self.summa_entry.get() or 0)
        except ValueError:
            joriy = 0
        self.summa_entry.delete(0, tk.END)
        self.summa_entry.insert(0, f"{joriy + qiymat:.0f}")

    def holat_xabari(self, matn: str, xato: bool = False):
        rang = self.QIZIL if xato else self.YASHIL
        self.holat_label.config(text=matn, fg=rang)

    def amal_bajar(self, amal_turi: str):
        try:
            match amal_turi:
                case "qoyish":
                    summa = float(self.summa_entry.get())
                    xabar = self.hisob.pul_qoyish(summa)
                    self.hisob.faylga_saqlash()
                    self.balansni_yangila()
                    self.holat_xabari(xabar)
                    self.summa_entry.delete(0, tk.END)

                case "yechish":
                    summa = float(self.summa_entry.get())
                    xabar = self.hisob.pul_yechish(summa)
                    self.hisob.faylga_saqlash()
                    self.balansni_yangila()
                    self.holat_xabari(xabar)
                    self.summa_entry.delete(0, tk.END)

                case "chek":
                    self.chek_oynasini_ochish()

        except ValueError as xato:
            self.holat_xabari(f"Xatolik: {xato}", xato=True)

    # ------------------------------------------
    # QO'SHIMCHA OYNALAR (CHEK VA TARIX)
    # ------------------------------------------
    def chek_oynasini_ochish(self):
        oyna = tk.Toplevel(self)
        oyna.title("Elektron Chek")
        oyna.configure(bg=self.BG_ASOSIY)
        oyna.resizable(False, False)
        oyna.geometry("340x330")
        oyna.transient(self)
        oyna.grab_set()

        qogoz = tk.Frame(oyna, bg="#F8FAFC", padx=16, pady=16)
        qogoz.pack(padx=18, pady=(18, 12), fill="both", expand=True)

        tk.Label(
            qogoz,
            text=str(self.hisob),
            font=("Consolas", 9, "bold"),
            bg="#F8FAFC",
            fg="#0F172A",
            justify="left"
        ).pack()

        self.tugma_yarat(
            oyna,
            text="Yopish",
            bg=self.KOK,
            hover_bg=self.KOK_HOVER,
            command=oyna.destroy,
            font=("Segoe UI", 10, "bold"),
            width=16,
            pady=6
        ).pack(pady=(0, 14))

    def tarix_oynasini_ochish(self):
        oyna = tk.Toplevel(self)
        oyna.title("Operatsiyalar tarixi")
        oyna.configure(bg=self.BG_ASOSIY)
        oyna.resizable(False, False)
        oyna.geometry("380x420")
        oyna.transient(self)
        oyna.grab_set()

        tk.Label(
            oyna,
            text="OXIRGI OPERATSIYALAR",
            font=("Segoe UI", 12, "bold"),
            bg=self.BG_ASOSIY,
            fg=self.MATN_OQ
        ).pack(pady=(16, 10))

        royxat_frame = tk.Frame(oyna, bg=self.BG_ASOSIY, padx=18)
        royxat_frame.pack(fill="both", expand=True)

        yozuvlar = self.hisob.tarix
        if not yozuvlar:
            tk.Label(
                royxat_frame,
                text="Hozircha operatsiyalar yo'q",
                font=("Segoe UI", 10),
                bg=self.BG_ASOSIY,
                fg=self.MATN_KULRANG
            ).pack(pady=40)
        else:
            for item in yozuvlar[:7]:
                qator = tk.Frame(royxat_frame, bg=self.BG_PANEL, padx=12, pady=8)
                qator.pack(fill="x", pady=4)

                kirimmi = item["turi"] == "Kirim"
                belgi = "+" if kirimmi else "-"
                rang = self.YASHIL if kirimmi else self.QIZIL

                tk.Label(
                    qator,
                    text=f"{item['turi']}  •  {item['vaqt']}",
                    font=("Segoe UI", 9),
                    bg=self.BG_PANEL,
                    fg=self.MATN_KULRANG
                ).pack(side="left")

                tk.Label(
                    qator,
                    text=f"{belgi}{item['summa']:,.0f} UZS",
                    font=("Segoe UI", 9, "bold"),
                    bg=self.BG_PANEL,
                    fg=rang
                ).pack(side="right")

        self.tugma_yarat(
            oyna,
            text="Yopish",
            bg=self.BINAFSHA,
            hover_bg=self.BINAFSHA_HOVER,
            command=oyna.destroy,
            font=("Segoe UI", 10, "bold"),
            width=16,
            pady=6
        ).pack(pady=14)

    def tizimdan_chiqish(self):
        self.summa_entry.delete(0, tk.END)
        self.holat_label.config(text="Amalni tanlang", fg=self.MATN_KULRANG)
        self.asosiy_frame.pack_forget()
        self.login_frame.pack(fill="both", expand=True)
        self.pin_entry.focus_set()


if __name__ == "__main__":
    ilova = BankomatApp()
    ilova.mainloop()