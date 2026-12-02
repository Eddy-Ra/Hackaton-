import re
from pathlib import Path


LARGEUR = 595.28
HAUTEUR = 841.89
MARGE = 50
HAUT = HAUTEUR - MARGE

STYLES = {
    "titre": ("F2", 18, 25, 0),
    "h1": ("F2", 13, 18, 12),
    "h2": ("F2", 11, 15, 8),
    "texte": ("F1", 10.5, 14, 0),
    "puce": ("F1", 10.5, 14, 0),
    "code": ("F3", 8.5, 12, 0),
    "petit": ("F1", 9, 12, 0),
}

CORRECTIONS = {
    "aleatoire": "aléatoire",
    "defendre": "défendre",
    "idee": "idée",
    "facons": "façons",
    "reglage": "réglage",
    "reglages": "réglages",
    "temperature": "température",
    "reproductibilite": "reproductibilité",
    "capacite": "capacité",
    "densite": "densité",
    "densites": "densités",
    "verifier": "vérifier",
    "definition": "définition",
    "etape": "étape",
    "etapes": "étapes",
    "eleve": "élevé",
    "methode": "méthode",
    "s'arrete": "s'arrête",
    "arrete": "arrête",
    "repondons": "répondons",
    "repond": "répond",
    "repete": "répète",
    "ecrit": "écrit",
    "experience": "expérience",
    "donnees": "données",
    "donnes": "donnés",
    "regles": "règles",
    "controles": "contrôles",
    "ramene": "ramène",
    "echelle": "échelle",
    "piege": "piège",
    "deuxieme": "deuxième",
    "explore": "exploré",
    "decisions": "décisions",
    "modeles": "modèles",
    "mecanismes": "mécanismes",
    "reconnaitre": "reconnaître",
    "avancee": "avancée",
    "probleme": "problème",
    "necessaire": "nécessaire",
    "difference": "différence",
    "revision": "révision",
    "temoins": "témoins",
    "temoin": "témoin",
    "controle": "contrôle",
    "degre": "degré",
    "superieur": "supérieur",
    "ete": "été",
    "rencontre": "rencontré",
    "trouve": "trouvé",
    "depasse": "dépasse",
    "depasser": "dépasser",
    "echec": "échec",
    "succes": "succès",
    "reussit": "réussit",
    "echoue": "échoue",
    "apres": "après",
    "tres": "très",
    "different": "différent",
    "est tire": "est tiré",
    "objet tire": "objet tiré",
    "uniformement": "uniformément",
}

REMPLACEMENTS = {
    "≤": "<=",
    "≥": ">=",
    "Σ": "somme",
    "≈": "~",
    "→": "->",
    "–": "-",
    "—": "-",
    "‘": "'",
    "’": "'",
    "“": '"',
    "”": '"',
    "…": "...",
    "×": "x",
    "∈": "dans",
    "ᵢ": "i",
    "ⱼ": "j",
    "₀": "0",
    "₁": "1",
    "₂": "2",
    "ⁿ": "n",
    "°": "deg",
}


def propre(texte):
    texte = texte.replace("A l'oral", "À l'oral").replace("a l'oral", "à l'oral")
    for ancien, nouveau in CORRECTIONS.items():
        texte = re.sub(r"\b" + re.escape(ancien) + r"\b", nouveau, texte)
    for ancien, nouveau in REMPLACEMENTS.items():
        texte = texte.replace(ancien, nouveau)
    return texte


def echapper(texte):
    return texte.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def capacite_lignes(style, taille):
    largeur = LARGEUR - 2 * MARGE - (12 if style == "puce" else 0)
    rapport = 0.60 if style == "code" else 0.52
    return max(12, int(largeur / (taille * rapport)))


def couper(texte, style, taille):
    if not texte:
        return [""]
    limite = capacite_lignes(style, taille)
    resultat = []
    courante = ""
    for mot in texte.split(" "):
        while len(mot) > limite:
            if courante:
                resultat.append(courante)
                courante = ""
            resultat.append(mot[:limite])
            mot = mot[limite:]
        proposition = mot if not courante else courante + " " + mot
        if len(proposition) <= limite:
            courante = proposition
        else:
            resultat.append(courante)
            courante = mot
    if courante:
        resultat.append(courante)
    return resultat


def construire_pages(entrees):
    pages = [[]]
    y = HAUT
    for style, texte in entrees:
        if style == "page":
            pages.append([])
            y = HAUT
            continue
        police, taille, interligne, avant = STYLES[style]
        if avant:
            y -= avant
        morceaux = couper(propre(texte), style, taille)
        if style in ("h1", "h2") and y - interligne * (len(morceaux) + 1) < MARGE:
            pages.append([])
            y = HAUT
        for morceau in morceaux:
            if y < MARGE + interligne:
                pages.append([])
                y = HAUT
            affichage = "- " + morceau if style == "puce" else morceau
            x = MARGE + (12 if style == "puce" else 0)
            pages[-1].append((x, y, police, taille, affichage))
            y -= interligne
    return pages


def flux_page(lignes):
    commandes = []
    for x, y, police, taille, texte in lignes:
        contenu = echapper(texte)
        commandes.append(f"BT /{police} {taille:.2f} Tf {x:.2f} {y:.2f} Td ({contenu}) Tj ET")
    return "\n".join(commandes).encode("cp1252")


def contenu():
    return [
        ("titre", "Guide oral - Sac a dos 0/1, recherche aleatoire et softmax"),
        ("petit", "ISPM Algorithmique avancee - hackathon - support personnel de revision"),
        ("texte", "Ce document ne remplace pas le code : il explique comment le lire et comment le defendre a l'oral."),
        ("h1", "1. L'idee en une phrase"),
        ("texte", "On remplit un sac avec des objets. Chaque objet a un poids et une valeur. Le sac ne doit pas depasser la capacite K, et la valeur doit atteindre au moins le seuil V."),
        ("puce", "Un objet est choisi une fois : x_i = 1 si on le prend, x_i = 0 sinon."),
        ("puce", "Un temoin, ou certificat, est la liste des indices des objets pris."),
        ("puce", "Le validateur dit si le temoin est valide : poids <= K et valeur >= V."),
        ("puce", "Un solveur produit des candidats ; le validateur les juge. C'est exactement l'architecture du cours."),
        ("h1", "2. Pourquoi on ne cherche pas l'optimum directement"),
        ("texte", "Avec n objets, il existe 2^n sous-ensembles. Pour n = 30, cela fait environ un milliard de combinaisons."),
        ("texte", "Verifier une combinaison coute seulement O(n) : on additionne les poids et les valeurs. C'est la definition de NP : trouver est dur, verifier est facile."),
        ("texte", "Le cours utilise donc un seuil Vmin au lieu de demander la meilleure valeur absolue."),
        ("h1", "3. Les fichiers et leur role"),
        ("puce", "src/sac_a_dos.py : les regles du jeu. C'est le fichier principal a comprendre."),
        ("puce", "src/verifications.py : les calculs a la main et les garde-fous (Q1, Q5, controles)."),
        ("puce", "src/experiences.py : le protocole de mesure. Il repete les tentatives et ecrit les CSV."),
        ("puce", "src/graphiques.py : dessine la courbe du taux de succes selon T."),
        ("puce", "src/rendu.py : fabrique le README a partir des CSV."),
        ("puce", "instances/ : les 10 fichiers JSON donnes par le sujet."),
        ("puce", "resultats/ : les donnees brutes. figures/ : la courbe. README.md : le compte rendu."),
        ("page", ""),
        ("h1", "4. Les cinq fonctions a expliquer"),
        ("h2", "4.1 valider - src/sac_a_dos.py, ligne 44"),
        ("texte", "C'est l'arbitre. Il recoit une instance et une liste d'indices. Il verifie, dans cet ordre : les indices existent, il n'y a pas de doublon, le poids total est <= K, la valeur totale est >= V."),
        ("texte", "A l'oral : 'Le validateur est unique, polynomial en O(n), et il ne change jamais, quelle que soit la strategie utilisee.'"),
        ("h2", "4.2 choisir - src/sac_a_dos.py, ligne 85"),
        ("texte", "Il choisit un objet parmi ceux qui tiennent encore. Il a trois modes."),
        ("puce", "uniforme : rng.choice(indices), toutes les chances sont egales."),
        ("puce", "T = 0 : on tire parmi les objets au score maximal. C'est le glouton."),
        ("puce", "T > 0 : on applique la softmax. Un score eleve donne plus de chances, mais pas la certitude."),
        ("texte", "A l'oral : 'La temperature controle le degre de hasard : T petit est glouton, T grand est uniforme, entre les deux on obtient un compromis.'"),
        ("h2", "4.3 tentative - src/sac_a_dos.py, ligne 102"),
        ("texte", "On part d'un sac vide. Tant que la valeur est inferieure a V, on liste les objets non pris dont le poids tient encore, on en tire un, on l'ajoute. On s'arrete quand V est atteint ou quand plus rien ne tient."),
        ("texte", "Une nouvelle tentative repart toujours du sac vide."),
        ("h2", "4.4 solveur_budget - src/sac_a_dos.py, ligne 125"),
        ("texte", "Il enchaine les tentatives jusqu'a un budget fixe, ici 100. Il renvoie OUI au premier temoin, sinon INCONNU."),
        ("texte", "Attention : il ne renvoie jamais NON. INCONNU signifie seulement qu'aucun temoin n'a ete trouve dans le budget."),
        ("h2", "4.5 mesurer - src/sac_a_dos.py, ligne 147"),
        ("texte", "Il cree random.Random(graine), fait 300 tentatives et compte les succes. La meme graine redonne toujours les memes resultats : c'est la reproductibilite."),
        ("page", ""),
        ("h1", "5. La softmax, etape par etape"),
        ("texte", "Pour les objets encore admissibles, on part d'un score q_i. Ici on utilise la densite valeur/poids, puis on la normalise entre 0 et 1 sauf pour la question 5 ou l'on garde les densites brutes."),
        ("puce", "m = le plus grand score parmi les candidats."),
        ("puce", "a_i = exp((q_i - m) / T)."),
        ("puce", "P_i = a_i divise par la somme des a_j."),
        ("puce", "On tire u uniformement dans [0, 1[ et on prend le premier objet dont le cumul depasse strictement u."),
        ("puce", "Si les arrondis empechent tout depassement, on prend le dernier candidat."),
        ("h2", "Exemple de la question 5 : cours_3, densites brutes, T = 0,10"),
        ("puce", "A : q = 1,7500, P = 0,5350, cumul = 0,5350."),
        ("puce", "B : q = 1,6667, P = 0,2325, cumul = 0,7675."),
        ("puce", "C : q = 1,6667, P = 0,2325, cumul = 1,0000."),
        ("texte", "Pour u = 0,60, le premier cumul strictement superieur est 0,7675 : l'objet tire est B."),
        ("texte", "A l'oral : 'On ne choisit pas toujours le meilleur ; on lui donne seulement une plus grande probabilite.'"),
        ("h1", "6. Les chiffres a connaitre"),
        ("h2", "Partie 1 - cours_3 et impossible_3"),
        ("puce", "Prediction theorique : 2/3. Si A est tire en premier, il reste 2 kg et on echoue. Si B ou C est tire, l'autre tient et on obtient 10."),
        ("puce", "Mesure : 595 succes sur 900 tentatives, soit 66,1 %."),
        ("puce", "impossible_3 : 0 succes sur 900 ; l'optimum vaut 10 alors que la cible vaut 11."),
        ("puce", "Solveur a budget : OUI sur cours_3, INCONNU sur impossible_3."),
        ("h2", "Partie 2 - qualite_6"),
        ("puce", "Glouton par valeur : il prend (9, 19), il reste 1 kg, il echoue : 0/900."),
        ("puce", "Glouton par densite : il prend les cinq objets (2, 5), soit 10 kg et 25 : 900/900."),
        ("puce", "Uniforme : 751/900, soit 83,4 %."),
        ("h2", "Partie 3 - compromis_10"),
        ("puce", "Uniforme : 13/900 = 1,4 %."),
        ("puce", "Glouton par densite : 0/900 = 0 %, car il choisit A et bloque le sac."),
        ("puce", "T = 0,05 : 37,9 %. T = 0,15 : 55,8 %. T = 0,30 : 42,1 %."),
        ("puce", "T = 0,70 : 12,0 %. T = 2 : 4,1 %."),
        ("texte", "Meilleur reglage : T = 0,15. Il evite le piege de A, tout en favorisant B/C face aux sept objets de valeur 1."),
        ("page", ""),
        ("h1", "7. Le script oral de 60 secondes"),
        ("texte", "'Notre architecture suit le cours : un validateur unique en O(n), et plusieurs facons de produire des candidats. Sur cours_3, la prediction est 2/3 et la mesure donne 66,1 %. Sur compromis_10, le glouton par densite choisit A, il ne reste que 2 kg et le taux est nul. Le softmax a T = 0,15 obtient 55,8 % contre 1,4 % pour le tirage uniforme : il suffisamment favorise B et C au premier choix, puis l'autre objet de valeur 5 au deuxieme choix. Quand aucune tentative ne reussit, nous repondons INCONNU, jamais NON, car nous n'avons pas explore toutes les decisions.'"),
        ("h1", "8. Questions probables et reponses courtes"),
        ("h2", "Que fait le validateur ?"),
        ("texte", "Il verifie les indices, l'absence de doublon, le poids et le seuil de valeur. Il est polynomial et il ne change jamais."),
        ("h2", "Quelle est la difference entre OUI, NON et INCONNU ?"),
        ("texte", "OUI : un temoin a ete trouve. INCONNU : aucun temoin dans le budget. NON : jamais produit par notre solveur, car il faudrait prouver qu'aucune solution n'existe."),
        ("h2", "Pourquoi normaliser les scores ?"),
        ("texte", "La valeur est en Ar et la densite en Ar/kg. La normalisation min-max les ramene tous dans [0, 1] pour les comparer sur la meme echelle."),
        ("h2", "Pourquoi u = 0,60 donne B ?"),
        ("texte", "Parce que le cumul de A vaut 0,5350 et celui de B vaut 0,7675 : 0,60 est depasse pour la premiere fois sur B."),
        ("h2", "Pourquoi le glouton echoue sur compromis_10 ?"),
        ("texte", "A a la meilleure densite normalisee. Le glouton le prend, occupe 4 kg, et aucun objet de 3 kg ne tient dans les 2 kg restants."),
        ("h2", "Un taux de 0 % prouve-t-il qu'il n'y a pas de solution ?"),
        ("texte", "Non. Cela signifie seulement qu'aucun temoin n'a ete rencontre dans les 300 tentatives. Notre solveur ne prouve jamais l'absence de solution."),
        ("h2", "Quel est le lien avec les modeles de langage ?"),
        ("texte", "Le softmax sur les candidats et le tirage par cumul sont les memes mecanismes que pour choisir le prochain token. Les scores viendraient des logits du modele au lieu des densites."),
        ("page", ""),
        ("h1", "9. Method pour comprendre en 20 minutes"),
        ("puce", "Minutes 1 a 5 : lire seulement sac_a_dos.py, lignes 38 a 125, sans regarder le reste."),
        ("puce", "Minutes 6 a 10 : expliquer a voix haute les cinq fonctions, une phrase chacune."),
        ("puce", "Minutes 11 a 15 : lancer python -m src.verifications et reconnaitre les chiffres qui s'affichent."),
        ("puce", "Minutes 16 a 20 : lire le script oral de la section 7 trois fois, puis le dire sans regarder."),
        ("texte", "Il n'est pas necessaire de savoir ecrire le code par coeur. Il faut savoir dire ce que chaque fonction fait, dans quel ordre, et pourquoi."),
        ("h1", "10. Mini-dico"),
        ("puce", "Certificat ou temoin : la liste des objets choisis."),
        ("puce", "Validateur : la fonction qui verifie un certificat."),
        ("puce", "Seuil : la valeur minimale V a atteindre."),
        ("puce", "Capacite : le poids maximal K du sac."),
        ("puce", "Graine : nombre qui initialise le generateur aleatoire pour rendre l'experience reproductible."),
        ("puce", "Budget : nombre maximal de tentatives autorisees."),
        ("puce", "Temperature : parametre qui regle le hasard dans la softmax."),
        ("puce", "Normalisation : operation qui ramene les scores entre 0 et 1."),
        ("h1", "11. Checklist avant l'oral"),
        ("puce", "Je sais expliquer le role du validateur et pourquoi il ne change pas."),
        ("puce", "Je sais expliquer les trois modes de choisir : uniforme, glouton, softmax."),
        ("puce", "Je sais decrire une tentative et la difference OUI / INCONNU."),
        ("puce", "Je sais calculer les cumuls de la question 5 et dire pourquoi B est tire."),
        ("puce", "Je sais citer les trois chiffres importants : 66,1 %, 55,8 %, 1,4 %."),
        ("puce", "Je sais dire pourquoi un taux de 0 % n'est pas une preuve de NON."),
        ("texte", "Si tu coches toutes les cases, tu peux expliquer tout le code rendu a l'oral."),
    ]


def ecrire_pdf(chemin):
    pages = construire_pages(contenu())
    n_pages = len(pages)
    kids = " ".join(f"{6 + 2 * i} 0 R" for i in range(n_pages))
    objets = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        f"<< /Type /Pages /Kids [{kids}] /Count {n_pages} >>".encode("ascii"),
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Courier /Encoding /WinAnsiEncoding >>",
    ]
    for i, lignes in enumerate(pages):
        flux = flux_page(lignes)
        objet_page = (
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {LARGEUR:.2f} {HAUTEUR:.2f}] "
            f"/Resources << /Font << /F1 3 0 R /F2 4 0 R /F3 5 0 R >> >> "
            f"/Contents {7 + 2 * i} 0 R >>"
        ).encode("ascii")
        objet_flux = f"<< /Length {len(flux)} >>\nstream\n".encode("ascii") + flux + b"\nendstream"
        objets.append(objet_page)
        objets.append(objet_flux)

    sortie = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for numero, objet in enumerate(objets, 1):
        offsets.append(len(sortie))
        sortie.extend(f"{numero} 0 obj\n".encode("ascii"))
        sortie.extend(objet)
        sortie.extend(b"\nendobj\n")

    position_xref = len(sortie)
    sortie.extend(f"xref\n0 {len(objets) + 1}\n".encode("ascii"))
    sortie.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        sortie.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    sortie.extend(
        f"trailer\n<< /Size {len(objets) + 1} /Root 1 0 R >>\nstartxref\n{position_xref}\n%%EOF\n".encode("ascii")
    )

    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_bytes(sortie)
    return chemin, n_pages


def main():
    chemin, pages = ecrire_pdf(Path(__file__).resolve().parent.parent / "GUIDE_ORAL.pdf")
    print(f"Guide oral généré : {chemin} ({pages} pages)")


if __name__ == "__main__":
    main()
