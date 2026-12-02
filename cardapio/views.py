import json
from decimal import Decimal, InvalidOperation

from django.http import HttpResponse, JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt

from .models import Prato

CATEGORIAS_VALIDAS = [valor for valor, _ in Prato.CATEGORIAS]
PRECO_MAXIMO = Decimal("99999.99")  # limite do campo preco no model
ERRO_PRECO = "O campo preco deve ser um número entre 0 e 99999.99."


def prato_para_dict(prato):
    return {
        "id": prato.id,
        "nome": prato.nome,
        "descricao": prato.descricao,
        "categoria": prato.categoria,
        "preco": float(prato.preco),
        "disponivel": prato.disponivel,
    }


def validar_preco(valor):
    """Converte o preço para Decimal. Devolve None se for inválido."""
    try:
        preco = Decimal(str(valor))
    except (InvalidOperation, ValueError):
        return None
    # is_finite() recusa valores especiais como NaN e Infinity
    if not preco.is_finite() or preco < 0 or preco > PRECO_MAXIMO:
        return None
    return preco.quantize(Decimal("0.01"))


def erro_nos_textos(dados):
    """Confere nome e descricao, se enviados. Devolve a mensagem de erro ou None."""
    for campo, tamanho in [("nome", 100), ("descricao", 255)]:
        if campo not in dados:
            continue
        if not isinstance(dados[campo], str):
            return f"O campo {campo} deve ser um texto."
        if len(dados[campo]) > tamanho:
            return f"O campo {campo} deve ter no máximo {tamanho} caracteres."
    if "nome" in dados and not dados["nome"].strip():
        return "O campo nome não pode ficar vazio."
    return None


@csrf_exempt
def pratos(request):
    if request.method == "GET":
        lista = []
        for prato in Prato.objects.all().order_by("categoria", "nome"):
            lista.append(prato_para_dict(prato))
        return JsonResponse({"pratos": lista})

    if request.method == "POST":
        try:
            dados = json.loads(request.body)
        except ValueError:
            return JsonResponse({"erro": "JSON inválido."}, status=400)
        if not isinstance(dados, dict):
            return JsonResponse({"erro": "Envie um objeto JSON."}, status=400)
        if "disponivel" in dados and not isinstance(dados["disponivel"], bool):
            return JsonResponse(
                {"erro": "O campo disponivel deve ser true ou false."}, status=400
            )

        for campo in ["nome", "categoria", "preco"]:
            if dados.get(campo) in (None, ""):
                return JsonResponse(
                    {"erro": f"O campo {campo} é obrigatório."}, status=400
                )

        erro = erro_nos_textos(dados)
        if erro:
            return JsonResponse({"erro": erro}, status=400)

        if dados["categoria"] not in CATEGORIAS_VALIDAS:
            return JsonResponse(
                {"erro": "Categoria inválida. Use: " + ", ".join(CATEGORIAS_VALIDAS) + "."},
                status=400,
            )

        preco = validar_preco(dados["preco"])
        if preco is None:
            return JsonResponse(
                {"erro": ERRO_PRECO},
                status=400,
            )

        prato = Prato.objects.create(
            nome=dados["nome"],
            descricao=dados.get("descricao", ""),
            categoria=dados["categoria"],
            preco=preco,
            disponivel=dados.get("disponivel", True),
        )
        return JsonResponse(prato_para_dict(prato), status=201)

    return JsonResponse({"erro": "Método não permitido."}, status=405)


@csrf_exempt
def prato_detalhe(request, id):
    try:
        prato = Prato.objects.get(id=id)
    except Prato.DoesNotExist:
        return JsonResponse({"erro": "Prato não encontrado no cardápio do Coringão."}, status=404)

    if request.method == "GET":
        return JsonResponse(prato_para_dict(prato))

    if request.method == "PUT":
        try:
            dados = json.loads(request.body)
        except ValueError:
            return JsonResponse({"erro": "JSON inválido."}, status=400)
        if not isinstance(dados, dict):
            return JsonResponse({"erro": "Envie um objeto JSON."}, status=400)
        if "disponivel" in dados and not isinstance(dados["disponivel"], bool):
            return JsonResponse(
                {"erro": "O campo disponivel deve ser true ou false."}, status=400
            )

        erro = erro_nos_textos(dados)
        if erro:
            return JsonResponse({"erro": erro}, status=400)

        if "categoria" in dados and dados["categoria"] not in CATEGORIAS_VALIDAS:
            return JsonResponse(
                {"erro": "Categoria inválida. Use: " + ", ".join(CATEGORIAS_VALIDAS) + "."},
                status=400,
            )

        if "preco" in dados:
            preco = validar_preco(dados["preco"])
            if preco is None:
                return JsonResponse(
                    {"erro": ERRO_PRECO},
                    status=400,
                )
            prato.preco = preco

        prato.nome = dados.get("nome", prato.nome)
        prato.descricao = dados.get("descricao", prato.descricao)
        prato.categoria = dados.get("categoria", prato.categoria)
        prato.disponivel = dados.get("disponivel", prato.disponivel)
        prato.save()
        return JsonResponse(prato_para_dict(prato))

    if request.method == "DELETE":
        prato.delete()
        return HttpResponse(status=204)

    return JsonResponse({"erro": "Método não permitido."}, status=405)


def pagina(request):
    return render(request, "cardapio/index.html")
