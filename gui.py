"""GUI dio aplikacije za upravljanje oglasima nekretnina."""

from __future__ import annotations

import traceback
import tkinter.messagebox as messagebox

import customtkinter as ctk

from data_manager import (
    add_ad,
    delete_ad_by_id,
    ensure_csv_exists,
    filter_ads,
    get_next_ad_id,
    load_all_ads,
    sort_ads,
    update_ad_by_id,
)
from utils import AD_TYPE_OPTIONS, PROPERTY_TYPE_OPTIONS, normalize_text
MONTENEGRO_CITIES = [
    "Podgorica",
    "Cetinje",
    "Nikšić",
    "Danilovgrad",
    "Tuzi",
    "Zeta",
    "Bar",
    "Budva",
    "Herceg Novi",
    "Kotor",
    "Tivat",
    "Ulcinj",
    "Andrijevica",
    "Berane",
    "Bijelo Polje",
    "Gusinje",
    "Kolašin",
    "Mojkovac",
    "Petnjica",
    "Plav",
    "Pljevlja",
    "Plužine",
    "Rožaje",
    "Šavnik",
    "Žabljak",
]
ALL_TYPES_OPTION = "Svi tipovi oglasa"
ALL_CITIES_OPTION = "Svi gradovi"
NO_SORT_OPTION = "Bez sortiranja"
SORT_OPTIONS = [
    NO_SORT_OPTION,
    "Cijena rastuće",
    "Cijena opadajuće",
    "Kvadratura rastuće",
    "Kvadratura opadajuće",
]


class RealEstateApp(ctk.CTk):
    """Glavna CustomTkinter aplikacija."""

    def __init__(self) -> None:
        super().__init__()
        self.selected_ad_id: str | None = None
        self.form_message_var = ctk.StringVar(value="Unesite podatke za novi oglas.")
        self.form_message_color = "gray70"
        self.list_status_var = ctk.StringVar(value="Priprema podataka...")
        self.filter_type_var = ctk.StringVar(value=ALL_TYPES_OPTION)
        self.filter_city_var = ctk.StringVar(value=ALL_CITIES_OPTION)
        self.sort_var = ctk.StringVar(value=NO_SORT_OPTION)

        self.tip_oglasa_var = ctk.StringVar(value=AD_TYPE_OPTIONS[0])
        self.tip_nekretnine_var = ctk.StringVar(value=PROPERTY_TYPE_OPTIONS[0])
        self.grad_var = ctk.StringVar(value=MONTENEGRO_CITIES[0])
        self.kvadratura_var = ctk.StringVar()
        self.cijena_var = ctk.StringVar()
        self.kontakt_var = ctk.StringVar()

        self.form_inputs: dict[str, ctk.CTkBaseClass] = {}
        self.form_ad_type_menu: ctk.CTkOptionMenu | None = None
        self.form_property_type_menu: ctk.CTkOptionMenu | None = None
        self.form_city_menu: ctk.CTkOptionMenu | None = None
        self.filter_type_menu: ctk.CTkOptionMenu | None = None
        self.filter_city_menu: ctk.CTkOptionMenu | None = None
        self.sort_menu: ctk.CTkOptionMenu | None = None
        self.scrollable_frame: ctk.CTkScrollableFrame | None = None
        self.form_message_label: ctk.CTkLabel | None = None
        self.save_button: ctk.CTkButton | None = None
        self.add_button: ctk.CTkButton | None = None

        self.configure_window()
        self.create_layout()
        self.load_initial_data()

    def configure_window(self) -> None:
        """Podešava osnovne karakteristike prozora."""
        self.title("Nekretnine Crna Gora")
        self.geometry("1180x720")
        self.minsize(980, 620)

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)

    def report_callback_exception(self, exc_type, exc_value, exc_traceback) -> None:
        """Prikazuje jasnu poruku umjesto sirovog Tkinter traceback-a."""
        traceback.print_exception(exc_type, exc_value, exc_traceback)
        messagebox.showerror(
            "Greška u aplikaciji",
            f"Došlo je do neočekivane greške:\n\n{exc_value}",
            parent=self,
        )

    def create_layout(self) -> None:
        """Kreira glavni raspored aplikacije."""
        self.create_title_section()
        self.create_form_panel()
        self.create_right_panel()

    def create_title_section(self) -> None:
        """Kreira naslovni red."""
        title_frame = ctk.CTkFrame(self, corner_radius=12)
        title_frame.grid(row=0, column=0, columnspan=2, padx=16, pady=(16, 10), sticky="ew")
        title_frame.grid_columnconfigure(0, weight=1)

        title_label = ctk.CTkLabel(
            title_frame,
            text="Nekretnine Crna Gora",
            font=ctk.CTkFont(size=28, weight="bold"),
        )
        title_label.grid(row=0, column=0, padx=20, pady=16, sticky="w")

    def create_form_panel(self) -> None:
        """Kreira lijevi panel sa formom."""
        form_frame = ctk.CTkFrame(self, corner_radius=12)
        form_frame.grid(row=1, column=0, padx=(16, 10), pady=(0, 16), sticky="nsew")
        form_frame.grid_rowconfigure(10, weight=1)
        form_frame.grid_columnconfigure(0, weight=1)
        form_frame.grid_columnconfigure(1, weight=1)

        title_label = ctk.CTkLabel(
            form_frame,
            text="Unos i izmjena oglasa",
            font=ctk.CTkFont(size=20, weight="bold"),
        )
        title_label.grid(row=0, column=0, columnspan=2, padx=18, pady=(18, 14), sticky="w")

        self.create_form_field(form_frame, 1, "Tip oglasa", "tip_oglasa", widget_type="option")
        self.create_form_field(form_frame, 2, "Tip nekretnine", "tip_nekretnine", widget_type="option")
        self.create_form_field(form_frame, 3, "Grad", "grad", widget_type="option")
        self.create_form_field(form_frame, 4, "Kvadratura", "kvadratura")
        self.create_form_field(form_frame, 5, "Cijena", "cijena")
        self.create_form_field(form_frame, 6, "Kontakt vlasnika", "kontakt_vlasnika")

        self.form_message_label = ctk.CTkLabel(
            form_frame,
            textvariable=self.form_message_var,
            justify="left",
            wraplength=280,
            text_color=self.form_message_color,
        )
        self.form_message_label.grid(row=7, column=0, columnspan=2, padx=18, pady=(8, 12), sticky="ew")

        self.add_button = ctk.CTkButton(form_frame, text="Dodaj", command=self.handle_add_ad)
        self.add_button.grid(row=8, column=0, columnspan=2, padx=18, pady=(0, 8), sticky="ew")

        self.save_button = ctk.CTkButton(
            form_frame,
            text="Sačuvaj izmjene",
            command=self.handle_save_changes,
            state="disabled",
        )
        self.save_button.grid(row=9, column=0, columnspan=2, padx=18, pady=(0, 8), sticky="ew")

        clear_button = ctk.CTkButton(
            form_frame,
            text="Očisti formu",
            fg_color="gray35",
            hover_color="gray25",
            command=self.clear_form,
        )
        clear_button.grid(row=10, column=0, columnspan=2, padx=18, pady=(0, 18), sticky="ew")

    def create_form_field(
        self,
        parent: ctk.CTkFrame,
        row: int,
        label_text: str,
        field_name: str,
        widget_type: str = "entry",
    ) -> None:
        """Kreira jedno polje forme."""
        label = ctk.CTkLabel(parent, text=label_text)
        label.grid(row=row, column=0, padx=(18, 10), pady=8, sticky="w")

        if widget_type == "option" and field_name == "tip_oglasa":
            widget = ctk.CTkOptionMenu(parent, variable=self.tip_oglasa_var, values=AD_TYPE_OPTIONS)
            self.form_ad_type_menu = widget
        elif widget_type == "option" and field_name == "tip_nekretnine":
            widget = ctk.CTkOptionMenu(parent, variable=self.tip_nekretnine_var, values=PROPERTY_TYPE_OPTIONS)
            self.form_property_type_menu = widget
        elif widget_type == "option" and field_name == "grad":
            widget = ctk.CTkOptionMenu(parent, variable=self.grad_var, values=MONTENEGRO_CITIES)
            self.form_city_menu = widget
        else:
            variable_map = {
                "grad": self.grad_var,
                "kvadratura": self.kvadratura_var,
                "cijena": self.cijena_var,
                "kontakt_vlasnika": self.kontakt_var,
            }
            widget = ctk.CTkEntry(parent, textvariable=variable_map[field_name])

        widget.grid(row=row, column=1, padx=(0, 18), pady=8, sticky="ew")
        self.form_inputs[field_name] = widget

    def create_right_panel(self) -> None:
        """Kreira desni dio sa filterima i listom oglasa."""
        right_frame = ctk.CTkFrame(self, corner_radius=12)
        right_frame.grid(row=1, column=1, padx=(10, 16), pady=(0, 16), sticky="nsew")
        right_frame.grid_rowconfigure(1, weight=1)
        right_frame.grid_columnconfigure(0, weight=1)

        self.create_filter_panel(right_frame)
        self.create_list_panel(right_frame)

    def create_filter_panel(self, parent: ctk.CTkFrame) -> None:
        """Kreira red sa filterima."""
        filter_frame = ctk.CTkFrame(parent, corner_radius=10)
        filter_frame.grid(row=0, column=0, padx=16, pady=(16, 10), sticky="ew")
        for column in range(8):
            filter_frame.grid_columnconfigure(column, weight=1 if column in (1, 3, 5) else 0)

        type_label = ctk.CTkLabel(filter_frame, text="Tip oglasa")
        type_label.grid(row=0, column=0, padx=(18, 10), pady=(16, 12), sticky="w")

        self.filter_type_menu = ctk.CTkOptionMenu(
            filter_frame,
            variable=self.filter_type_var,
            values=[ALL_TYPES_OPTION],
            width=160,
        )
        self.filter_type_menu.grid(row=0, column=1, padx=(0, 20), pady=(16, 12), sticky="w")

        city_label = ctk.CTkLabel(filter_frame, text="Grad")
        city_label.grid(row=0, column=2, padx=(0, 10), pady=(16, 12), sticky="w")

        self.filter_city_menu = ctk.CTkOptionMenu(
            filter_frame,
            variable=self.filter_city_var,
            values=[ALL_CITIES_OPTION],
            width=160,
        )
        self.filter_city_menu.grid(row=0, column=3, padx=(0, 20), pady=(16, 12), sticky="w")

        sort_label = ctk.CTkLabel(filter_frame, text="Sortiraj po")
        sort_label.grid(row=0, column=4, padx=(0, 10), pady=(16, 12), sticky="w")

        self.sort_menu = ctk.CTkOptionMenu(
            filter_frame,
            variable=self.sort_var,
            values=SORT_OPTIONS,
            command=self.handle_sort_change,
            width=180,
        )
        self.sort_menu.grid(row=0, column=5, padx=(0, 22), pady=(16, 12), sticky="w")

        apply_button = ctk.CTkButton(
            filter_frame,
            text="Primijeni filter",
            command=self.apply_filters,
            width=150,
        )
        apply_button.grid(row=0, column=6, padx=(0, 10), pady=(16, 12), sticky="w")

        reset_button = ctk.CTkButton(
            filter_frame,
            text="Reset filtera",
            fg_color="gray35",
            hover_color="gray25",
            command=self.reset_filters,
            width=150,
        )
        reset_button.grid(row=0, column=7, padx=(0, 18), pady=(16, 12), sticky="w")

        status_label = ctk.CTkLabel(filter_frame, textvariable=self.list_status_var)
        status_label.grid(row=1, column=0, columnspan=8, padx=18, pady=(2, 14), sticky="w")

    def create_list_panel(self, parent: ctk.CTkFrame) -> None:
        """Kreira scrollable listu oglasa."""
        self.scrollable_frame = ctk.CTkScrollableFrame(parent, corner_radius=10)
        self.scrollable_frame.grid(row=1, column=0, padx=16, pady=(0, 16), sticky="nsew")
        self.scrollable_frame.grid_columnconfigure(0, weight=1)

    def load_initial_data(self) -> None:
        """Priprema CSV i početni prikaz oglasa."""
        try:
            ensure_csv_exists()
            self.refresh_filter_options()
            self.refresh_list()
        except ValueError as error:
            self.render_ads([], filters_active=False)
            self.list_status_var.set("Greška u učitavanju podataka")
            self.set_form_message(str(error), is_error=True)

    def collect_form_data(self, ad_id: str) -> dict[str, str]:
        """Sakuplja podatke iz forme."""
        return {
            "id": ad_id,
            "tip_oglasa": self.tip_oglasa_var.get(),
            "tip_nekretnine": self.tip_nekretnine_var.get(),
            "grad": self.grad_var.get(),
            "kvadratura": self.kvadratura_var.get(),
            "cijena": self.cijena_var.get(),
            "kontakt_vlasnika": self.kontakt_var.get(),
        }

    def handle_add_ad(self) -> None:
        """Dodaje novi oglas."""
        if self.selected_ad_id is not None:
            self.set_form_message(
                "Trenutno mijenjate postojeći oglas. Sačuvajte izmjene ili očistite formu prije dodavanja novog.",
                is_error=True,
            )
            return

        try:
            new_id = get_next_ad_id()
        except ValueError as error:
            self.set_form_message(str(error), is_error=True)
            return

        ad_data = self.collect_form_data(new_id)

        success, message = self.run_data_action(add_ad, ad_data)
        if success:
            self.clear_form()
            self.set_form_message(message, is_error=False)
            self.refresh_after_data_change()
        elif message:
            self.set_form_message(message, is_error=True)

    def handle_save_changes(self) -> None:
        """Čuva izmjene za selektovani oglas."""
        if not self.selected_ad_id:
            self.set_form_message("Prvo odaberite oglas za izmjenu.", is_error=True)
            return

        updated_data = self.collect_form_data(self.selected_ad_id)
        success, message = self.run_data_action(update_ad_by_id, self.selected_ad_id, updated_data)

        if success:
            self.clear_form()
            self.set_form_message(message, is_error=False)
            self.refresh_after_data_change()
        elif message:
            self.set_form_message(message, is_error=True)

    def handle_delete_ad(self, ad_id: str) -> None:
        """Briše oglas nakon potvrde."""
        should_delete = messagebox.askyesno(
            "Potvrda brisanja",
            "Da li ste sigurni da želite da obrišete izabrani oglas?",
            parent=self,
        )
        if not should_delete:
            return

        success, message = self.run_data_action(delete_ad_by_id, ad_id)
        if success:
            if self.selected_ad_id == ad_id:
                self.clear_form()
            self.set_form_message(message, is_error=False)
            self.refresh_after_data_change()
        elif message:
            self.set_form_message(message, is_error=True)

    def populate_form_for_edit(self, ad_data: dict[str, str]) -> None:
        """Popunjava formu podacima iz izabranog oglasa."""
        self.selected_ad_id = ad_data["id"]
        self.tip_oglasa_var.set(ad_data["tip_oglasa"])
        self.tip_nekretnine_var.set(ad_data["tip_nekretnine"])
        self.grad_var.set(ad_data["grad"])
        self.kvadratura_var.set(ad_data["kvadratura"])
        self.cijena_var.set(ad_data["cijena"])
        self.kontakt_var.set(ad_data["kontakt_vlasnika"])

        if self.save_button is not None:
            self.save_button.configure(state="normal")
        if self.add_button is not None:
            self.add_button.configure(state="disabled")

        self.set_form_message(
            f"Izmjena oglasa ID {self.selected_ad_id}. Nakon unosa kliknite 'Sačuvaj izmjene'.",
            is_error=False,
        )

    def clear_form_fields_only(self) -> None:
        """Čisti vrijednosti forme bez promjene statusa izmjene."""
        self.tip_oglasa_var.set(AD_TYPE_OPTIONS[0])
        self.tip_nekretnine_var.set(PROPERTY_TYPE_OPTIONS[0])
        self.grad_var.set(MONTENEGRO_CITIES[0])
        self.kvadratura_var.set("")
        self.cijena_var.set("")
        self.kontakt_var.set("")

    def clear_form(self) -> None:
        """Čisti formu i izlazi iz režima izmjene."""
        self.selected_ad_id = None
        self.clear_form_fields_only()

        if self.save_button is not None:
            self.save_button.configure(state="disabled")
        if self.add_button is not None:
            self.add_button.configure(state="normal")

        self.set_form_message("Unesite podatke za novi oglas.", is_error=False)

    def set_form_message(self, message: str, is_error: bool) -> None:
        """Prikazuje poruku u lijevom panelu."""
        self.form_message_var.set(message)
        self.form_message_color = "#d9534f" if is_error else "#7ddc84"
        if self.form_message_label is not None:
            self.form_message_label.configure(text_color=self.form_message_color)

    def refresh_after_data_change(self) -> None:
        """Osvježava filtere i listu nakon promjene podataka."""
        try:
            self.refresh_filter_options()
            self.refresh_list()
        except ValueError as error:
            self.render_ads([], filters_active=False)
            self.list_status_var.set("Greška u učitavanju podataka")
            self.set_form_message(str(error), is_error=True)

    def refresh_filter_options(self) -> None:
        """Ažurira dostupne opcije filtera na osnovu podataka."""
        ads = load_all_ads()
        available_types = sorted({ad["tip_oglasa"] for ad in ads if normalize_text(ad["tip_oglasa"])})
        available_cities = sorted({ad["grad"] for ad in ads if normalize_text(ad["grad"])})

        type_values = [ALL_TYPES_OPTION] + sorted(set(AD_TYPE_OPTIONS + available_types))
        city_values = [ALL_CITIES_OPTION] + sorted(set(MONTENEGRO_CITIES + available_cities))
        form_ad_type_values = sorted(set(AD_TYPE_OPTIONS + available_types))
        form_property_type_values = PROPERTY_TYPE_OPTIONS

        previous_type = self.filter_type_var.get()
        previous_city = self.filter_city_var.get()
        previous_form_ad_type = self.tip_oglasa_var.get()
        previous_form_property_type = self.tip_nekretnine_var.get()

        if self.filter_type_menu is not None:
            self.filter_type_menu.configure(values=type_values)
        if self.filter_city_menu is not None:
            self.filter_city_menu.configure(values=city_values)
        if self.form_ad_type_menu is not None:
            self.form_ad_type_menu.configure(values=form_ad_type_values)
        if self.form_property_type_menu is not None:
            self.form_property_type_menu.configure(values=form_property_type_values)

        self.filter_type_var.set(previous_type if previous_type in type_values else ALL_TYPES_OPTION)
        self.filter_city_var.set(previous_city if previous_city in city_values else ALL_CITIES_OPTION)
        self.tip_oglasa_var.set(
            previous_form_ad_type if previous_form_ad_type in form_ad_type_values else form_ad_type_values[0]
        )
        self.tip_nekretnine_var.set(
            previous_form_property_type
            if previous_form_property_type in form_property_type_values
            else form_property_type_values[0]
        )

    def apply_filters(self) -> None:
        """Primjenjuje aktivne filtere i osvježava prikaz."""
        try:
            city, ad_type = self.get_active_filters()
            filtered_ads = filter_ads(city=city, ad_type=ad_type)
            sorted_ads = sort_ads(filtered_ads, self.get_selected_sort_option())
            self.render_ads(sorted_ads, filters_active=bool(city or ad_type))
        except ValueError as error:
            self.render_ads([], filters_active=False)
            self.list_status_var.set("Greška u učitavanju podataka")
            self.set_form_message(str(error), is_error=True)

    def handle_sort_change(self, _selected_option: str) -> None:
        """Osvježava prikaz nakon promjene sortiranja."""
        self.refresh_list()

    def reset_filters(self) -> None:
        """Resetuje filtere na početne vrijednosti."""
        self.filter_type_var.set(ALL_TYPES_OPTION)
        self.filter_city_var.set(ALL_CITIES_OPTION)
        self.refresh_list()

    def refresh_list(self) -> None:
        """Osvježava listu oglasa uz trenutno aktivne filtere."""
        self.apply_filters()

    def get_active_filters(self) -> tuple[str, str]:
        """Vraća trenutno aktivne filtere u formatu za data sloj."""
        selected_type = self.filter_type_var.get()
        selected_city = self.filter_city_var.get()

        ad_type = "" if selected_type == ALL_TYPES_OPTION else selected_type
        city = "" if selected_city == ALL_CITIES_OPTION else selected_city
        return city, ad_type

    def get_selected_sort_option(self) -> str:
        """Vraća izabranu opciju sortiranja u formatu za data sloj."""
        selected_sort = self.sort_var.get()
        if selected_sort == NO_SORT_OPTION:
            return ""
        return selected_sort

    def run_data_action(self, action, *args) -> tuple[bool, str]:
        """Pokreće data operaciju i pretvara greške u poruke za GUI."""
        try:
            return action(*args)
        except ValueError as error:
            return False, str(error)

    def render_ads(self, ads: list[dict[str, str]], filters_active: bool = False) -> None:
        """Renderuje listu oglasa unutar scrollable frame-a."""
        if self.scrollable_frame is None:
            return

        for child in self.scrollable_frame.winfo_children():
            child.destroy()

        self.scrollable_frame.grid_columnconfigure(0, weight=1)

        if not ads:
            empty_message = "Nema oglasa za prikaz."
            if filters_active:
                empty_message = "Nema oglasa koji odgovaraju izabranim filterima."

            empty_label = ctk.CTkLabel(
                self.scrollable_frame,
                text=empty_message,
                font=ctk.CTkFont(size=16),
            )
            empty_label.grid(row=0, column=0, padx=16, pady=24, sticky="n")
            self.list_status_var.set("Prikazano 0 oglasa")
            return

        for index, ad in enumerate(ads):
            self.create_ad_card(index, ad)

        self.list_status_var.set(f"Prikazano {len(ads)} oglasa")

    def create_ad_card(self, row: int, ad_data: dict[str, str]) -> None:
        """Kreira jednu karticu oglasa."""
        if self.scrollable_frame is None:
            return

        card_frame = ctk.CTkFrame(self.scrollable_frame, corner_radius=10)
        card_frame.grid(row=row, column=0, padx=8, pady=8, sticky="ew")
        card_frame.grid_columnconfigure(0, weight=1)
        card_frame.grid_columnconfigure(1, weight=0)

        title_text = (
            f"ID {ad_data['id']} | {ad_data['tip_oglasa']} | "
            f"{ad_data['tip_nekretnine']} | {ad_data['grad']}"
        )
        title_label = ctk.CTkLabel(
            card_frame,
            text=title_text,
            font=ctk.CTkFont(size=16, weight="bold"),
        )
        title_label.grid(row=0, column=0, padx=14, pady=(12, 6), sticky="w")

        details_text = (
            f"Kvadratura: {ad_data['kvadratura']} m²\n"
            f"Cijena: {ad_data['cijena']} EUR\n"
            f"Kontakt: {ad_data['kontakt_vlasnika']}"
        )
        details_label = ctk.CTkLabel(card_frame, text=details_text, justify="left")
        details_label.grid(row=1, column=0, padx=14, pady=(0, 12), sticky="w")

        actions_frame = ctk.CTkFrame(card_frame, fg_color="transparent")
        actions_frame.grid(row=0, column=1, rowspan=2, padx=14, pady=12, sticky="ns")
        actions_frame.grid_columnconfigure(0, weight=1)

        details_button = ctk.CTkButton(
            actions_frame,
            text="Detalji",
            width=120,
            command=lambda current_ad=ad_data: self.show_details_window(current_ad),
        )
        details_button.grid(row=0, column=0, pady=(0, 8), sticky="ew")

        edit_button = ctk.CTkButton(
            actions_frame,
            text="Izmijeni",
            width=120,
            fg_color="#1f6aa5",
            hover_color="#174d76",
            command=lambda current_ad=ad_data: self.populate_form_for_edit(current_ad),
        )
        edit_button.grid(row=1, column=0, pady=(0, 8), sticky="ew")

        delete_button = ctk.CTkButton(
            actions_frame,
            text="Obriši",
            width=120,
            fg_color="#b33a3a",
            hover_color="#8f2a2a",
            command=lambda current_id=ad_data["id"]: self.handle_delete_ad(current_id),
        )
        delete_button.grid(row=2, column=0, sticky="ew")

    def show_details_window(self, ad_data: dict[str, str]) -> None:
        """Otvara Toplevel prozor sa detaljima oglasa."""
        details_window = ctk.CTkToplevel(self)
        details_window.title(f"Detalji oglasa ID {ad_data['id']}")
        details_window.geometry("420x320")
        details_window.resizable(False, False)
        details_window.grid_columnconfigure(0, weight=1)

        container = ctk.CTkFrame(details_window, corner_radius=12)
        container.grid(row=0, column=0, padx=16, pady=16, sticky="nsew")
        container.grid_columnconfigure(0, weight=1)

        title_label = ctk.CTkLabel(
            container,
            text="Detalji nekretnine",
            font=ctk.CTkFont(size=20, weight="bold"),
        )
        title_label.grid(row=0, column=0, padx=18, pady=(18, 14), sticky="w")

        details = [
            f"ID: {ad_data['id']}",
            f"Tip oglasa: {ad_data['tip_oglasa']}",
            f"Tip nekretnine: {ad_data['tip_nekretnine']}",
            f"Grad: {ad_data['grad']}",
            f"Kvadratura: {ad_data['kvadratura']} m²",
            f"Cijena: {ad_data['cijena']} EUR",
            f"Kontakt vlasnika: {ad_data['kontakt_vlasnika']}",
        ]

        for index, detail in enumerate(details, start=1):
            label = ctk.CTkLabel(container, text=detail, anchor="w")
            label.grid(row=index, column=0, padx=18, pady=6, sticky="ew")

        close_button = ctk.CTkButton(container, text="Zatvori", command=details_window.destroy)
        close_button.grid(row=len(details) + 1, column=0, padx=18, pady=(18, 18), sticky="ew")

        details_window.grab_set()


def create_app() -> RealEstateApp:
    """Kreira instancu aplikacije za pokretanje iz main modula."""
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    return RealEstateApp()
