"""
Aplicação CRUD — modelo do Projeto 0.

Tema padrão: lista de itens (título + descrição). A equipe adapta o tema
(equipamentos, estoque, reservas...) trocando os nomes de campos em db.py e
nos templates, mantendo as quatro operações de CRUD e o /healthz.
"""

import logging

from flask import Flask, abort, jsonify, redirect, render_template, request, url_for

import db

app = Flask(__name__)
app.logger.setLevel(logging.INFO)

STATUS = ["disponível", "emprestado", "manutenção"]


def ler_formulario():
    nome = request.form.get("nome", "").strip()
    categoria = request.form.get("categoria", "").strip()
    status = request.form.get("status", "disponível")
    if not nome:
        abort(400, "O nome é obrigatório.")
    if status not in STATUS:
        abort(400, "Status inválido.")
    return nome, categoria, status


@app.before_request
def preparar_banco():
    # O health check testa o banco por conta própria e não pode falhar aqui.
    if request.path != "/healthz":
        db.ensure_schema()


@app.route("/")
def index():
    return render_template("index.html", itens=db.listar(), status=STATUS)


@app.route("/itens", methods=["POST"])
def criar():
    db.criar(*ler_formulario())
    return redirect(url_for("index"))


@app.route("/itens/<int:item_id>/editar")
def editar(item_id):
    item = db.buscar(item_id)
    if item is None:
        abort(404)
    return render_template("editar.html", item=item, status=STATUS)


@app.route("/itens/<int:item_id>", methods=["POST"])
def atualizar(item_id):
    if not db.atualizar(item_id, *ler_formulario()):
        abort(404)
    return redirect(url_for("index"))


@app.route("/itens/<int:item_id>/excluir", methods=["POST"])
def excluir(item_id):
    if not db.excluir(item_id):
        abort(404)
    return redirect(url_for("index"))


@app.route("/api/itens")
def api_itens():
    return jsonify(
        [
            {
                "id": i["id"],
                "nome": i["nome"],
                "categoria": i["categoria"],
                "status": i["status"],
                "criado_em": i["criado_em"].isoformat(),
            }
            for i in db.listar()
        ]
    )


@app.route("/healthz")
def healthz():
    """200 com o banco ativo, 503 sem conexão. Usado pelo pipeline e pelo Render."""
    try:
        db.ping()
        return jsonify({"status": "ok"}), 200
    except Exception as exc:  # noqa: BLE001
        app.logger.warning("Health check falhou: %s", exc)
        return jsonify({"status": "erro", "detalhe": "banco indisponível"}), 503


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
