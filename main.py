# -*- coding: utf-8 -*-
import sqlite3
from datetime import datetime
from pathlib import Path

from kivy.app import App
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.spinner import Spinner
from kivy.uix.scrollview import ScrollView
from kivy.utils import get_color_from_hex

BG = get_color_from_hex("#F3F6FB")
NAVY = get_color_from_hex("#102A43")
BLUE = get_color_from_hex("#1769AA")
LIGHT_BLUE = get_color_from_hex("#E5F1FB")
GREEN = get_color_from_hex("#16845B")
RED = get_color_from_hex("#C0392B")
WHITE = get_color_from_hex("#FFFFFF")
MUTED = get_color_from_hex("#627D98")

def money(value):
    return ("R$ {:,.2f}".format(value)).replace(",", "X").replace(".", ",").replace("X", ".")

class FinanceiroIA(App):
    def build(self):
        self.title = "FINANCEIRO IA"
        self.db_path = Path(self.user_data_dir) / "financeiro_ia.db"
        self.init_db()

        self.root_box = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(10))
        self.root_box.bind(size=self._update_bg)
        with self.root_box.canvas.before:
            from kivy.graphics import Color, Rectangle
            self.bg_color = Color(*BG)
            self.bg_rect = Rectangle(pos=self.root_box.pos, size=self.root_box.size)
        self._update_bg()

        header = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(66), spacing=dp(2))
        header.add_widget(Label(text="[b]FINANCEIRO IA[/b]", markup=True, color=NAVY,
                                font_size="23sp", halign="left", valign="middle"))
        header.add_widget(Label(text="Seu dinheiro sob controle.", color=MUTED,
                                font_size="13sp", halign="left"))
        self.root_box.add_widget(header)

        self.balance_card = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(4),
                                      size_hint_y=None, height=dp(112))
        with self.balance_card.canvas.before:
            from kivy.graphics import Color, RoundedRectangle
            Color(*NAVY)
            self.card_bg = RoundedRectangle(pos=self.balance_card.pos,
                                            size=self.balance_card.size, radius=[dp(14)])
        self.balance_card.bind(pos=self._update_card, size=self._update_card)
        self.balance_card.add_widget(Label(text="SALDO ATUAL", color=LIGHT_BLUE, font_size="12sp"))
        self.balance_label = Label(text="R$ 0,00", color=WHITE, font_size="29sp", bold=True)
        self.balance_card.add_widget(self.balance_label)
        self.root_box.add_widget(self.balance_card)

        totals = GridLayout(cols=2, spacing=dp(8), size_hint_y=None, height=dp(76))
        self.in_label = Label(text="Entradas\nR$ 0,00", color=GREEN, font_size="15sp", bold=True)
        self.out_label = Label(text="Despesas\nR$ 0,00", color=RED, font_size="15sp", bold=True)
        totals.add_widget(self.in_label)
        totals.add_widget(self.out_label)
        self.root_box.add_widget(totals)

        form_title = Label(text="[b]Registrar movimentação[/b]", markup=True, color=NAVY,
                           size_hint_y=None, height=dp(28), halign="left")
        self.root_box.add_widget(form_title)

        self.kind = Spinner(text="Despesa", values=("Despesa", "Entrada"),
                             size_hint_y=None, height=dp(46), background_color=LIGHT_BLUE,
                             color=NAVY)
        self.amount = TextInput(hint_text="Valor (ex.: 35,90)", multiline=False,
                                input_filter="float", size_hint_y=None, height=dp(46),
                                background_color=WHITE, foreground_color=NAVY,
                                hint_text_color=MUTED)
        self.category = Spinner(text="Alimentação",
                                 values=("Alimentação", "Moradia", "Transporte", "Saúde",
                                         "Lazer", "Compras", "Contas", "Salário", "Serviços", "Outros"),
                                 size_hint_y=None, height=dp(46), background_color=WHITE,
                                 color=NAVY)
        self.note = TextInput(hint_text="Descrição (opcional)", multiline=False,
                              size_hint_y=None, height=dp(46), background_color=WHITE,
                              foreground_color=NAVY, hint_text_color=MUTED)
        for widget in (self.kind, self.amount, self.category, self.note):
            self.root_box.add_widget(widget)

        save_btn = Button(text="SALVAR MOVIMENTAÇÃO", size_hint_y=None, height=dp(48),
                          background_normal="", background_color=BLUE, color=WHITE,
                          bold=True)
        save_btn.bind(on_release=self.save_entry)
        self.root_box.add_widget(save_btn)

        list_head = BoxLayout(size_hint_y=None, height=dp(32))
        list_head.add_widget(Label(text="[b]Últimos lançamentos[/b]", markup=True,
                                   color=NAVY, halign="left"))
        refresh = Button(text="Atualizar", size_hint_x=None, width=dp(92),
                         background_normal="", background_color=LIGHT_BLUE, color=NAVY)
        refresh.bind(on_release=lambda *_: self.refresh())
        list_head.add_widget(refresh)
        self.root_box.add_widget(list_head)

        scroll = ScrollView()
        self.entries = GridLayout(cols=1, spacing=dp(5), size_hint_y=None)
        self.entries.bind(minimum_height=self.entries.setter("height"))
        scroll.add_widget(self.entries)
        self.root_box.add_widget(scroll)

        self.status = Label(text="Seus dados ficam salvos neste aparelho.", color=MUTED,
                            font_size="11sp", size_hint_y=None, height=dp(22))
        self.root_box.add_widget(self.status)
        self.refresh()
        return self.root_box

    def _update_bg(self, *_):
        if hasattr(self, "bg_rect"):
            self.bg_rect.pos = self.root_box.pos
            self.bg_rect.size = self.root_box.size

    def _update_card(self, *_):
        if hasattr(self, "card_bg"):
            self.card_bg.pos = self.balance_card.pos
            self.card_bg.size = self.balance_card.size

    def init_db(self):
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.db_path) as con:
            con.execute("""CREATE TABLE IF NOT EXISTS movements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                kind TEXT NOT NULL, amount REAL NOT NULL,
                category TEXT NOT NULL, note TEXT,
                created_at TEXT NOT NULL)""")

    def save_entry(self, *_):
        raw = self.amount.text.strip().replace(",", ".")
        try:
            value = float(raw)
            if value <= 0:
                raise ValueError()
        except ValueError:
            self.status.text = "Digite um valor maior que zero."
            return
        with sqlite3.connect(self.db_path) as con:
            con.execute("INSERT INTO movements(kind, amount, category, note, created_at) VALUES(?,?,?,?,?)",
                        (self.kind.text, value, self.category.text, self.note.text.strip(),
                         datetime.now().isoformat(timespec="minutes")))
        self.amount.text = ""
        self.note.text = ""
        self.status.text = "Movimentação salva com sucesso."
        self.refresh()

    def refresh(self):
        with sqlite3.connect(self.db_path) as con:
            rows = con.execute("SELECT kind, amount, category, note, created_at FROM movements ORDER BY id DESC LIMIT 30").fetchall()
            totals = con.execute("""SELECT
                COALESCE(SUM(CASE WHEN kind='Entrada' THEN amount ELSE 0 END),0),
                COALESCE(SUM(CASE WHEN kind='Despesa' THEN amount ELSE 0 END)
            ) FROM movements""").fetchone()
        income, expense = totals
        self.balance_label.text = money(income - expense)
        self.in_label.text = "Entradas\n" + money(income)
        self.out_label.text = "Despesas\n" + money(expense)
        self.entries.clear_widgets()
        if not rows:
            self.entries.add_widget(Label(text="Nenhum lançamento ainda. Registre sua primeira entrada ou despesa.",
                                          color=MUTED, size_hint_y=None, height=dp(48)))
        for kind, amount, category, note, created in rows:
            color = GREEN if kind == "Entrada" else RED
            title = f"{kind} • {category} — {money(amount)}"
            detail = f"{created[0:10]}  {note or ''}"
            item = BoxLayout(orientation="vertical", padding=(dp(8), dp(5)),
                             size_hint_y=None, height=dp(58))
            item.add_widget(Label(text=title, color=color, bold=True, font_size="13sp",
                                  halign="left", valign="middle"))
            item.add_widget(Label(text=detail, color=MUTED, font_size="11sp",
                                  halign="left", valign="middle"))
            self.entries.add_widget(item)

if __name__ == "__main__":
    FinanceiroIA().run()
