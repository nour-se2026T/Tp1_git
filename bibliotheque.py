# pull request.py
import tkinter as tk 
import ttk, messagebox
import pyodbc
from datetime import date


SERVER = r"DESKTOP-A2MAV9P\SQLEXPRESS"
DATABASE = "BibliothequeDB"


def connexion():
    try:
        drivers = pyodbc.drivers()
        driver = next(
            (d for d in [
                "ODBC Driver 18 for SQL Server",
                "ODBC Driver 17 for SQL Server"
            ] if d in drivers),
            None
        )

        if driver is None:
            raise Exception("ODBC Driver 17 ou 18 introuvable.")

        conn = pyodbc.connect(
            f"DRIVER={{{driver}}};"
            f"SERVER={SERVER};"
            f"DATABASE={DATABASE};"
            "Trusted_Connection=yes;"
            "TrustServerCertificate=yes;"
        )
        return conn

    except Exception as e:
        messagebox.showerror("Erreur de connexion", str(e))
        return None


root = tk.Tk()
root.title("Gestion de Bibliotheque")
root.geometry("1020x640")
root.minsize(850, 550)
root.configure(bg="aliceblue")

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Treeview",
    background="white",
    foreground="darkslategray",
    rowheight=26,
    fieldbackground="white",
    font=("Arial", 10)
)

style.configure(
    "Treeview.Heading",
    background="steelblue",
    foreground="white",
    font=("Arial", 10, "bold")
)

style.configure(
    "TNotebook.Tab",
    font=("Arial", 10, "bold"),
    padding=[12, 8]
)

header = tk.Frame(root, bg="midnightblue", height=80)
header.pack(fill="x")

tk.Label(
    header,
    text="GESTION DE BIBLIOTHEQUE",
    font=("Arial", 20, "bold"),
    fg="white",
    bg="midnightblue"
).pack(pady=(10, 2))

tk.Label(
    header,
    text="Application de gestion des adherents, livres et emprunts",
    font=("Arial", 10),
    fg="lightblue",
    bg="midnightblue"
).pack()

notebook = ttk.Notebook(root)
notebook.pack(fill="both", expand=True, padx=12, pady=10)

tab_adh = tk.Frame(notebook, bg="aliceblue")
tab_livre = tk.Frame(notebook, bg="aliceblue")
tab_emp = tk.Frame(notebook, bg="aliceblue")
tab_stats = tk.Frame(notebook, bg="aliceblue")

notebook.add(tab_adh, text="Adherents")
notebook.add(tab_livre, text="Livres")
notebook.add(tab_emp, text="Emprunts")
notebook.add(tab_stats, text="Statistiques")


def executer_requete(sql, params=()):
    conn = connexion()
    if conn is None:
        return False

    try:
        cursor = conn.cursor()
        cursor.execute(sql, params)
        conn.commit()  #ythabat les modificatios
        return True

    except Exception as e:
        conn.rollback()
        messagebox.showerror("Erreur SQL", str(e))
        return False

    finally:
        conn.close()


def charger_donnees(sql, tree):
    for item in tree.get_children():
        tree.delete(item)

    conn = connexion()
    if conn is None:
        return

    try:
        cursor = conn.cursor()
        cursor.execute(sql)

        for row in cursor.fetchall():
            valeurs = ["" if val is None else val for val in row]
            tree.insert("", "end", values=tuple(valeurs))

    except Exception as e:
        messagebox.showerror("Erreur", str(e))

    finally:
        conn.close()


def creer_table(parent, colonnes, hauteur=9):
    frame = tk.Frame(parent, bg="white")
    frame.pack(fill="both", expand=True, padx=12, pady=6)

    tree = ttk.Treeview(
        frame,
        columns=colonnes,
        show="headings",
        height=hauteur
    )

    for col in colonnes:
        tree.heading(col, text=col)
        tree.column(col, width=140, anchor="center")

    scroll = ttk.Scrollbar(
        frame,
        orient="vertical",
        command=tree.yview
    )

    tree.configure(yscrollcommand=scroll.set)
    tree.pack(side="left", fill="both", expand=True)
    scroll.pack(side="right", fill="y")

    return tree


def titre_section(parent, texte):
    tk.Label(
        parent,
        text=texte,
        font=("Arial", 15, "bold"),
        bg="aliceblue",
        fg="midnightblue"
    ).pack(pady=6)
def creer_bouton(parent, texte, couleur, commande):
    return tk.Button(
        parent,
        text=texte,
        bg=couleur,
        fg="white",
        font=("Arial", 10, "bold"),
        width=15,
        pady=5,
        cursor="hand2",
        command=commande
    )


titre_section(tab_adh, "GESTION DES ADHERENTS")

form_adh = tk.Frame(tab_adh, bg="white", padx=12, pady=10)
form_adh.pack(fill="x", padx=12)

entries_adh = {}

champs_adh = [
    ("ID Adherent", "id"),
    ("Nom", "nom"),
    ("Prenom", "prenom"),
    ("Ville", "ville")
]

for i, (label, key) in enumerate(champs_adh):
    tk.Label(
        form_adh,
        text=label,
        bg="white",
        font=("Arial", 10, "bold")
    ).grid(row=0, column=i, padx=8, pady=3)

    entry = tk.Entry(form_adh, font=("Arial", 10), width=18)
    entry.grid(row=1, column=i, padx=8, pady=3)
    entries_adh[key] = entry


def charger_adherents():
    charger_donnees(
        "SELECT id_adh, nom, prenom, ville FROM ADHERENT ORDER BY id_adh",
        tree_adh
    )


def ajouter_adherent():
    try:
        id_adh = int(entries_adh["id"].get())
        nom = entries_adh["nom"].get().strip()
        prenom = entries_adh["prenom"].get().strip()
        ville = entries_adh["ville"].get().strip()

        if not nom or not prenom:
            messagebox.showwarning("Attention", "Nom et prenom obligatoires")
            return

        ok = executer_requete(
            """
            INSERT INTO ADHERENT
            (id_adh, nom, prenom, ville)
            VALUES (?, ?, ?, ?)
            """,
            (id_adh, nom, prenom, ville)
        )

        if ok:
            messagebox.showinfo("Succes", "Adherent ajoute avec succes")
            charger_adherents()
            afficher_statistique()

    except ValueError:
        messagebox.showwarning("Erreur", "ID invalide")


def supprimer_adherent():
    selection = tree_adh.selection()

    if not selection:
        messagebox.showwarning("Attention", "Selectionnez un adherent")
        return

    id_adh = int(tree_adh.item(selection[0])["values"][0])

    if messagebox.askyesno("Confirmation", "Supprimer cet adherent ?"):
        if executer_requete(
            "DELETE FROM ADHERENT WHERE id_adh = ?",
            (id_adh,)
        ):
            charger_adherents()
            afficher_statistique()


btn_adh = tk.Frame(tab_adh, bg="aliceblue")
btn_adh.pack(pady=6)

creer_bouton(btn_adh, "Ajouter", "seagreen", ajouter_adherent).pack(side="left", padx=5)
creer_bouton(btn_adh, "Supprimer", "firebrick", supprimer_adherent).pack(side="left", padx=5)

tree_adh = creer_table(
    tab_adh,
    ("ID", "Nom", "Prenom", "Ville"),
    hauteur=9
)


titre_section(tab_livre, "GESTION DES LIVRES")

form_livre = tk.Frame(tab_livre, bg="white", padx=12, pady=10)
form_livre.pack(fill="x", padx=12)

entries_livre = {}

champs_livre = [
    ("ID Livre", "id"),
    ("Titre", "titre"),
    ("Categorie", "categorie"),
    ("Annee", "annee")
]

for i, (label, key) in enumerate(champs_livre):
    tk.Label(
        form_livre,
        text=label,
        bg="white",
        font=("Arial", 10, "bold")
    ).grid(row=0, column=i, padx=8, pady=3)

    entry = tk.Entry(form_livre, font=("Arial", 10), width=18)
    entry.grid(row=1, column=i, padx=8, pady=3)
    entries_livre[key] = entry


def charger_livres():
    charger_donnees(
        "SELECT id_livre, titre, categorie, annee FROM LIVRE ORDER BY id_livre",
        tree_livre
    )


def ajouter_livre():
    try:
        id_livre = int(entries_livre["id"].get())
        titre = entries_livre["titre"].get().strip()
        categorie = entries_livre["categorie"].get().strip()
        annee_text = entries_livre["annee"].get().strip()

        if not titre or not categorie:
            messagebox.showwarning("Attention", "Titre et categorie obligatoires")
            return    
        annee = int(annee_text) if annee_text else None
        ok = executer_requete(
            """
            INSERT INTO LIVRE
            (id_livre, titre, categorie, annee)
            VALUES (?, ?, ?, ?)
            """,
            (id_livre, titre, categorie, annee)
        )

        if ok:
            messagebox.showinfo("Succes", "Livre ajoute avec succes")
            charger_livres()
            afficher_statistique()

    except ValueError:
        messagebox.showwarning("Erreur", "Verifiez ID et annee")


def supprimer_livre():
    selection = tree_livre.selection()

    if not selection:
        messagebox.showwarning("Attention", "Selectionnez un livre")
        return

    id_livre = int(tree_livre.item(selection[0])["values"][0])

    if messagebox.askyesno("Confirmation", "Supprimer ce livre ?"):
        if executer_requete(
            "DELETE FROM LIVRE WHERE id_livre = ?",
            (id_livre,)
        ):
            charger_livres()
            afficher_statistique()


btn_livre = tk.Frame(tab_livre, bg="aliceblue")
btn_livre.pack(pady=6)

creer_bouton(btn_livre, "Ajouter", "seagreen", ajouter_livre).pack(side="left", padx=5)
creer_bouton(btn_livre, "Supprimer", "firebrick", supprimer_livre).pack(side="left", padx=5)

tree_livre = creer_table(
    tab_livre,
    ("ID", "Titre", "Categorie", "Annee"),
    hauteur=9
)


titre_section(tab_emp, "GESTION DES EMPRUNTS")

form_emp = tk.Frame(tab_emp, bg="white", padx=12, pady=10)
form_emp.pack(fill="x", padx=12)

tk.Label(form_emp, text="ID Adherent", bg="white", font=("Arial", 10, "bold")).grid(row=0, column=0, padx=8)
entry_id_adh = tk.Entry(form_emp, width=18, font=("Arial", 10))
entry_id_adh.grid(row=1, column=0, padx=8)

tk.Label(form_emp, text="ID Livre", bg="white", font=("Arial", 10, "bold")).grid(row=0, column=1, padx=8)
entry_id_livre = tk.Entry(form_emp, width=18, font=("Arial", 10))
entry_id_livre.grid(row=1, column=1, padx=8)

tk.Label(form_emp, text="Date Emprunt (AAAA-MM-JJ)", bg="white", font=("Arial", 10, "bold")).grid(row=0, column=2, padx=8)
entry_date = tk.Entry(form_emp, width=20, font=("Arial", 10))
entry_date.grid(row=1, column=2, padx=8)
entry_date.insert(0, date.today().isoformat())


def actualiser_emp():
    charger_donnees(
        """
        SELECT id_adh, id_livre, date_emprunt, date_retour
        FROM EMPRUNT
        ORDER BY date_emprunt DESC
        """,
        tree_emp
    )


def ajouter_emprunt():
    try:
        id_adh = int(entry_id_adh.get())
        id_livre = int(entry_id_livre.get())
        date_emp = date.fromisoformat(entry_date.get().strip())

        conn = connexion()
        if conn is None:
            return

        try:
            cursor = conn.cursor()
            cursor.execute(
                "EXEC sp_inserer_emprunt ?, ?, ?",
                (id_adh, id_livre, date_emp)
            )
            conn.commit()

            messagebox.showinfo("Succes", "Emprunt enregistre avec succes")
            actualiser_emp()
            afficher_statistique()

        except Exception as e:
            conn.rollback()
            messagebox.showerror("Erreur d'emprunt", str(e))

        finally:
            conn.close()

    except ValueError:
        messagebox.showwarning(
            "Erreur",
            "Verifiez les identifiants et la date AAAA-MM-JJ"
        )


def retourner_livre():
    selection = tree_emp.selection()

    if not selection:
        messagebox.showwarning("Attention", "Selectionnez un emprunt")
        return

    valeurs = tree_emp.item(selection[0])["values"]

    id_adh = int(valeurs[0])
    id_livre = int(valeurs[1])
    date_emp = date.fromisoformat(str(valeurs[2])[:10])
    date_retour = str(valeurs[3]).strip() if len(valeurs) > 3 and valeurs[3] is not None else ""

    if date_retour not in ("", "None", "null", "NULL"):
        messagebox.showinfo("Information", "Ce livre est deja retourne")
        return
    if messagebox.askyesno("Confirmation", "Confirmer le retour du livre ?"):
        ok = executer_requete(
            """
            UPDATE EMPRUNT
            SET date_retour = ?
            WHERE id_adh = ?
            AND id_livre = ?
            AND date_emprunt = ?
            AND date_retour IS NULL
            """,
            (date.today(), id_adh, id_livre, date_emp)
        )

        if ok:
            messagebox.showinfo("Succes", "Livre retourne avec succes")
            actualiser_emp()
            afficher_statistique()


def afficher_emprunts_cours():
    charger_donnees(
        """
        SELECT id_adh, id_livre, date_emprunt, date_retour
        FROM EMPRUNT
        WHERE date_retour IS NULL
        ORDER BY date_emprunt DESC
        """,
        tree_emp
    )


btn_emp = tk.Frame(tab_emp, bg="aliceblue")
btn_emp.pack(pady=6)

creer_bouton(btn_emp, "Nouvel emprunt", "seagreen", ajouter_emprunt).pack(side="left", padx=4)
creer_bouton(btn_emp, "Actualiser", "steelblue", actualiser_emp).pack(side="left", padx=4)
creer_bouton(btn_emp, "Retourner le livre", "darkorange", retourner_livre).pack(side="left", padx=4)
creer_bouton(btn_emp, "Emprunts en cours", "slateblue", afficher_emprunts_cours).pack(side="left", padx=4)

tree_emp = creer_table(
    tab_emp,
    ("ID Adherent", "ID Livre", "Date Emprunt", "Date Retour"),
    hauteur=9
)


titre_section(tab_stats, "STATISTIQUES DE LA BIBLIOTHEQUE")

stats_frame = tk.Frame(tab_stats, bg="aliceblue")
stats_frame.pack(fill="x", padx=15, pady=15)


def afficher_statistique():
    conn = connexion()
    if conn is None:
        return

    try:
        cursor = conn.cursor()

        cursor.execute("SELECT COUNT(*) FROM ADHERENT")
        nb_adh = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM LIVRE")
        nb_livre = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(*) FROM EMPRUNT WHERE date_retour IS NULL"
        )
        nb_encours = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM EMPRUNT")
        nb_total = cursor.fetchone()[0]

        valeurs = [
            ("Nombre d'adherents", nb_adh),
            ("Nombre de livres", nb_livre),
            ("Emprunts en cours", nb_encours),
            ("Total des emprunts", nb_total)
        ]

        for widget in stats_frame.winfo_children():
            widget.destroy()

        for i, (titre, nombre) in enumerate(valeurs):
            card = tk.Frame(
                stats_frame,
                bg="steelblue",
                padx=18,
                pady=18
            )

            card.grid(row=0, column=i, padx=8, pady=10, sticky="nsew")

            tk.Label(
                card,
                text=titre,
                font=("Arial", 10, "bold"),
                bg="steelblue",
                fg="white"
            ).pack()

            tk.Label(
                card,
                text=str(nombre),
                font=("Arial", 24, "bold"),
                bg="steelblue",
                fg="gold"
            ).pack(pady=8)

    except Exception as e:
        messagebox.showerror("Erreur", str(e))

    finally:
        conn.close()


tk.Button(
    tab_stats,
    text="Afficher les statistiques",
    bg="seagreen",
    fg="white",
    font=("Arial", 11, "bold"),
    padx=20,
    pady=8,
    command=afficher_statistique
).pack(pady=10)


charger_adherents()
charger_livres()
actualiser_emp()
afficher_statistique()

root.mainloop()