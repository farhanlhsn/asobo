"""Asobō — aplikasi web Flask untuk rekomendasi board game pengunjung kafe.

Jalankan: python -m flask --app app run
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, Optional, Tuple
from urllib.parse import urlencode

from flask import Flask, abort, render_template, request

import knowledge as K
from catalog import DataMissingError, load_catalog
from koleksi import BAWAAN, Koleksi, load_koleksi
from recommender import (
    Needs,
    alternatives,
    angka,
    available_critiques,
    empty_cause,
    explain,
    recommend,
    relax,
)

DATA_DIR = Path(__file__).resolve().parent / "data"
SEARCH_KEYS = ("pemain", "usia", "menit", "cara", "suasana", "dipakai")
NAMA_FIELD = {"pemain": "Jumlah pemain", "usia": "Usia pemain termuda", "menit": "Waktu tersedia"}
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September",
         "Oktober", "November", "Desember"]


def _resolve_koleksi(koleksi, catalog) -> Optional[Koleksi]:
    if koleksi is BAWAAN:
        return load_koleksi(BAWAAN, catalog) if Path(BAWAAN).exists() else None
    if koleksi is None or isinstance(koleksi, Koleksi):
        return koleksi
    return load_koleksi(koleksi, catalog)


def _export_date(source: Optional[str]) -> Optional[str]:
    m = re.search(r"(\d{4})-(\d{2})-(\d{2})", source or "")
    if not m:
        return None
    y, mo, d = (int(x) for x in m.groups())
    return f"{d} {BULAN[mo - 1]} {y}"


def parse_search(args, pool_ids) -> Tuple[bool, Optional[Needs], Dict[str, str], Dict[str, str]]:
    """Kembalikan (dikirim, needs, galat per isian, nilai yang diketik)."""
    submitted = any(k in args for k in SEARCH_KEYS)
    values = {k: args.get(k, "") for k in SEARCH_KEYS}
    if not submitted:
        return False, None, {}, values
    errors: Dict[str, str] = {}
    nums: Dict[str, int] = {}
    for key, (lo, hi) in K.RENTANG.items():
        raw = values[key].strip()
        nama = NAMA_FIELD[key]
        if raw == "":
            errors[key] = f"{nama} wajib diisi."
        elif not raw.isdigit():
            errors[key] = f"{nama} harus berupa angka bulat antara {lo} dan {hi}."
        elif not lo <= int(raw) <= hi:
            errors[key] = f"{nama} harus antara {lo} dan {hi}."
        else:
            nums[key] = int(raw)
    cara = values["cara"] or "bebas"
    suasana = values["suasana"] or "bebas"
    values["cara"], values["suasana"] = cara, suasana
    if cara not in K.CARA:
        errors["cara"] = "Pilihan cara bermain tidak dikenal."
    if suasana not in K.SUASANA:
        errors["suasana"] = "Pilihan suasana tidak dikenal."
    dipakai: Tuple[int, ...] = ()
    raw = values["dipakai"].strip()
    if raw:
        parts = [p.strip() for p in raw.split(",") if p.strip()]
        if not all(p.isdigit() for p in parts):
            errors["dipakai"] = "Daftar permainan yang sedang dipakai tidak valid."
        elif len(parts) > K.MAKS_DIPAKAI:
            errors["dipakai"] = f"Paling banyak {K.MAKS_DIPAKAI} permainan bisa ditandai sedang dipakai."
        else:
            seen = []
            for p in parts:
                i = int(p)
                if i in pool_ids and i not in seen:
                    seen.append(i)
            dipakai = tuple(seen)
    if errors:
        return True, None, errors, values
    return True, Needs(nums["pemain"], nums["usia"], nums["menit"], cara, suasana, dipakai), {}, values


def query(needs: Needs, **changes) -> str:
    n = needs.with_(**changes) if changes else needs
    params = {"pemain": n.pemain, "usia": n.usia, "menit": n.menit, "cara": n.cara, "suasana": n.suasana}
    if n.dipakai:
        params["dipakai"] = ",".join(str(i) for i in n.dipakai)
    return urlencode(params)


def with_used(needs: Needs, gid: int) -> str:
    return query(needs, dipakai=needs.dipakai + (gid,))


def without_used(needs: Needs, gid: int) -> str:
    return query(needs, dipakai=tuple(i for i in needs.dipakai if i != gid))


def summary(needs: Needs) -> str:
    return " · ".join([
        f"{needs.pemain} pemain",
        f"usia termuda {needs.usia} tahun",
        f"{needs.menit} menit",
        K.CARA[needs.cara],
        f"suasana {K.SUASANA[needs.suasana]['label']}",
    ])


def pilihan() -> Dict[str, list]:
    """Opsi radio (kunci, label, keterangan) untuk formulir, diturunkan dari basis pengetahuan."""
    bonus = angka(K.BONUS_KOOPERATIF, 1)
    cara_hint = {"lebih": f"Game kooperatif naik peringkat (+{bonus})", "wajib": "Hanya game kooperatif"}
    return {
        "cara": [(k, label, cara_hint.get(k)) for k, label in K.CARA.items()],
        "suasana": [(k, spec["label"], f"Kategori {' atau '.join(sorted(spec['kategori']))}" if spec["kategori"] else None)
                    for k, spec in K.SUASANA.items()],
    }


def create_app(catalog=None, koleksi=BAWAAN, data_dir=DATA_DIR) -> Flask:
    app = Flask(__name__)
    app.jinja_env.filters["angka"] = angka
    app.jinja_env.globals.update(K=K, query=query, with_used=with_used, without_used=without_used,
                                 summary=summary, pilihan=pilihan())

    missing_message = None
    if catalog is None:
        try:
            catalog = load_catalog(data_dir)
        except DataMissingError as e:
            missing_message = str(e)
            catalog = {}
    kol = None if missing_message else _resolve_koleksi(koleksi, catalog)
    pool = [catalog[i] for i in sorted(kol.ids)] if kol else list(catalog.values())
    pool_ids = frozenset(g.id for g in pool)
    scope = "koleksi kafe" if kol else "katalog"
    about = {
        "koleksi": kol,
        "export_date": _export_date(kol.source) if kol else None,
        "scope": scope,
    }

    def render(template, status=200, **ctx):
        return render_template(template, about=about, scope=scope, **ctx), status

    if missing_message:
        @app.route("/", defaults={"path": ""})
        @app.route("/<path:path>")
        def data_missing(path):
            return render("missing.html", 503, message=missing_message)
        return app

    @app.route("/")
    def index():
        submitted, needs, errors, values = parse_search(request.args, pool_ids)
        if not submitted:
            return render("index.html", values=values, errors={}, needs=None)
        if errors:
            return render("index.html", 400, values=values, errors=errors, needs=None)
        result = recommend(pool, needs)
        suggestions, cause = [], None
        if not result.matches:
            suggestions = relax(pool, needs)
            cause = empty_cause(result, suggestions, needs, scope)
        used_titles = [(i, catalog[i].title) for i in needs.dipakai]
        return render("index.html", values=values, errors={}, needs=needs, result=result,
                      cards=result.matches[:K.JUMLAH_KARTU], suggestions=suggestions, cause=cause,
                      used_titles=used_titles, shelf=kol.shelf if kol else {})

    @app.route("/game/<int:gid>")
    def detail(gid):
        game = catalog.get(gid)
        if game is None:
            abort(404)
        submitted, needs, errors, _ = parse_search(request.args, pool_ids)
        if errors:
            needs = None
        ctx = {"game": game, "needs": needs, "in_scope": gid in pool_ids,
               "shelf": kol.shelf.get(gid) if kol else None}
        if needs:
            kritik = request.args.get("kritik")
            kritik = kritik if kritik in K.KRITIK else None
            ctx.update(
                explanation=explain(pool, game, needs, scope, in_scope=gid in pool_ids),
                alts=alternatives(pool, game, needs),
                critiques=available_critiques(pool, game, needs),
                kritik=kritik,
                critique_results=alternatives(pool, game, needs, kritik=kritik) if kritik else [],
            )
        return render("detail.html", **ctx)

    @app.route("/judul")
    def title_search():
        q = request.args.get("q", "").strip()
        submitted, needs, errors, _ = parse_search(request.args, pool_ids)
        if errors:
            needs = None
        hits, message = [], None
        if len(q) < 2:
            message = "Ketik minimal 2 huruf dari judul permainan."
        else:
            key = q.casefold()
            hits = sorted((g for g in pool if key in g.title.casefold()),
                          key=lambda g: (-(g.bayes or 0.0), g.title, g.id))[:10]
            if not hits:
                message = f"Tidak ada judul yang memuat '{q}' di {scope}."
        return render("judul.html", q=q, hits=hits, message=message, needs=needs)

    @app.route("/tentang")
    def about_page():
        return render("tentang.html")

    @app.errorhandler(404)
    def not_found(e):
        return render("404.html", 404)

    return app


if __name__ == "__main__":
    create_app().run(debug=True)
