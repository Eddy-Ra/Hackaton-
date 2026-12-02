def courbe_taux(agregats, chemin):
    largeur = 860
    hauteur = 500
    marge_gauche = 70
    marge_droite = 30
    marge_haut = 40
    marge_bas = 70
    x_min, x_max = 0.0, 2.0
    y_min, y_max = 0.0, 1.0

    def px(t):
        return marge_gauche + (t - x_min) / (x_max - x_min) * (largeur - marge_gauche - marge_droite)

    def py(v):
        return hauteur - marge_bas - (v - y_min) / (y_max - y_min) * (hauteur - marge_haut - marge_bas)

    temperatures = sorted(t for t in agregats if isinstance(t, float))
    points = [(px(t), py(agregats[t])) for t in temperatures]
    polyline = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)

    def chemin_lisse(coordonnees):
        if len(coordonnees) < 2:
            return ""
        if len(coordonnees) == 2:
            x1, y1 = coordonnees[0]
            x2, y2 = coordonnees[1]
            return f"M {x1:.01f},{y1:.01f} L {x2:.01f},{y2:.01f}"

        chemin = f"M {coordonnees[0][0]:.01f},{coordonnees[0][1]:.01f}"
        for i in range(len(coordonnees) - 1):
            p0 = coordonnees[i - 1] if i > 0 else coordonnees[i]
            p1 = coordonnees[i]
            p2 = coordonnees[i + 1]
            p3 = coordonnees[i + 2] if i + 2 < len(coordonnees) else p2

            c1x = p1[0] + (p2[0] - p0[0]) / 6
            c1y = p1[1] + (p2[1] - p0[1]) / 6
            c2x = p2[0] - (p3[0] - p1[0]) / 6
            c2y = p2[1] - (p3[1] - p1[1]) / 6
            chemin += (
                f" C {c1x:.01f},{c1y:.01f}"
                f" {c2x:.01f},{c2y:.01f}"
                f" {p2[0]:.01f},{p2[1]:.01f}"
            )
        return chemin

    courbe_lisse = chemin_lisse(points)
    uniforme = agregats["uniforme"]
    elements = [
        '<?xml version="1.0" encoding="utf-8"?>',
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largeur}" height="{hauteur}" viewBox="0 0 {largeur} {hauteur}">',
        '<rect width="100%" height="100%" fill="white"/>',
        f'<text x="{largeur / 2:.1f}" y="24" text-anchor="middle" font-family="sans-serif" font-size="16" font-weight="bold">Taux de succès selon la température — compromis_10</text>',
    ]

    for k in range(11):
        v = k / 10
        y = py(v)
        elements.append(
            f'<line x1="{marge_gauche}" y1="{y:.1f}" x2="{largeur - marge_droite}" y2="{y:.1f}" stroke="#e8f4ec" stroke-width="1"/>'
        )
        elements.append(
            f'<text x="{marge_gauche - 10}" y="{y + 4:.1f}" text-anchor="end" font-family="sans-serif" font-size="11" fill="#5b6b62">{v:.1f}</text>'
        )

    for t in [0.0, 0.5, 1.0, 1.5, 2.0]:
        x = px(t)
        elements.append(
            f'<line x1="{x:.1f}" y1="{marge_haut}" x2="{x:.1f}" y2="{hauteur - marge_bas}" stroke="#f7faf8" stroke-width="1"/>'
        )
        elements.append(
            f'<text x="{x:.1f}" y="{hauteur - marge_bas + 20}" text-anchor="middle" font-family="sans-serif" font-size="11" fill="#5b6b62">{t:g}</text>'
        )

    y_uniforme = py(uniforme)
    elements.append(
        f'<line x1="{marge_gauche}" y1="{y_uniforme:.1f}" x2="{largeur - marge_droite}" y2="{y_uniforme:.1f}" stroke="#b45309" stroke-width="2" stroke-dasharray="6 4"/>'
    )
    elements.append(
        f'<text x="{largeur - marge_droite - 5}" y="{y_uniforme - 7:.1f}" text-anchor="end" font-family="sans-serif" font-size="11" fill="#b45309">uniforme = {uniforme:.1%}</text>'
    )

    if points:
        elements.append(
            f'<path d="{courbe_lisse}" fill="none" stroke="#048801" stroke-width="3" '
            'stroke-linecap="round" stroke-linejoin="round"/>'
        )
    for t, (x, y) in zip(temperatures, points):
        elements.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#1a6b3c"/>')
        elements.append(
            f'<text x="{x:.1f}" y="{y - 11:.1f}" text-anchor="middle" font-family="sans-serif" font-size="11" fill="#1f2a24">{agregats[t]:.1%}</text>'
        )

    if 0.0 in agregats:
        x0, y0 = px(0.0), py(agregats[0.0])
        elements.append(f'<rect x="{x0 - 5:.1f}" y="{y0 - 5:.1f}" width="10" height="10" fill="#1a6b3c"/>')
        elements.append(
            f'<text x="{x0 + 10:.1f}" y="{y0 - 9:.1f}" font-family="sans-serif" font-size="11" fill="#1f2a24">glouton T=0 : {agregats[0.0]:.1%}</text>'
        )

    elements.append(
        f'<line x1="{marge_gauche}" y1="{marge_haut}" x2="{marge_gauche}" y2="{hauteur - marge_bas}" stroke="#1f2a24" stroke-width="1.5"/>'
    )
    elements.append(
        f'<line x1="{marge_gauche}" y1="{hauteur - marge_bas}" x2="{largeur - marge_droite}" y2="{hauteur - marge_bas}" stroke="#1f2a24" stroke-width="1.5"/>'
    )
    elements.append(
        f'<text x="{marge_gauche}" y="{hauteur - marge_bas + 48}" font-family="sans-serif" font-size="12" fill="#1f2a24">Température T</text>'
    )
    elements.append(
        f'<text x="18" y="{marge_haut + 8}" font-family="sans-serif" font-size="12" fill="#1f2a24">Taux</text>'
    )
    elements.append("</svg>")

    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_text("\n".join(elements) + "\n", encoding="utf-8")
    return chemin
