import json

from django.test import TestCase

from .models import Prato


class ApiPratosTest(TestCase):
    def setUp(self):
        self.prato = Prato.objects.create(
            nome="Feijoada da Fiel",
            descricao="Feijoada completa",
            categoria="Prato principal",
            preco="64.90",
        )

    def enviar(self, metodo, url, dados):
        return self.client.generic(
            metodo, url, json.dumps(dados), content_type="application/json"
        )

    def test_listar(self):
        resposta = self.client.get("/api/pratos/")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(len(resposta.json()["pratos"]), 1)

    def test_buscar(self):
        resposta = self.client.get(f"/api/pratos/{self.prato.id}/")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.json()["preco"], 64.9)

    def test_buscar_inexistente(self):
        resposta = self.client.get("/api/pratos/999/")
        self.assertEqual(resposta.status_code, 404)
        self.assertIn("erro", resposta.json())

    def test_cadastrar(self):
        resposta = self.enviar("POST", "/api/pratos/", {
            "nome": "Pastel", "categoria": "Entrada", "preco": 20,
        })
        self.assertEqual(resposta.status_code, 201)
        self.assertTrue(resposta.json()["disponivel"])

    def test_cadastrar_sem_campo(self):
        resposta = self.enviar("POST", "/api/pratos/", {"nome": "Pastel", "preco": 20})
        self.assertEqual(resposta.status_code, 400)
        self.assertEqual(resposta.json()["erro"], "O campo categoria é obrigatório.")

    def test_cadastrar_preco_invalido(self):
        resposta = self.enviar("POST", "/api/pratos/", {
            "nome": "Pastel", "categoria": "Entrada", "preco": "abc",
        })
        self.assertEqual(resposta.status_code, 400)

    def test_precos_fora_do_limite(self):
        for preco in ["NaN", "Infinity", -1, 100000, 99999999]:
            with self.subTest(preco=preco):
                resposta = self.enviar("POST", "/api/pratos/", {
                    "nome": "Pastel", "categoria": "Entrada", "preco": preco,
                })
                self.assertEqual(resposta.status_code, 400)
                resposta = self.enviar(
                    "PUT", f"/api/pratos/{self.prato.id}/", {"preco": preco}
                )
                self.assertEqual(resposta.status_code, 400)
        self.assertEqual(self.client.get("/api/pratos/").status_code, 200)

    def test_preco_maximo(self):
        resposta = self.enviar("POST", "/api/pratos/", {
            "nome": "Pastel", "categoria": "Entrada", "preco": "99999.99",
        })
        self.assertEqual(resposta.status_code, 201)
        self.assertEqual(self.client.get("/api/pratos/").status_code, 200)

    def test_textos_invalidos(self):
        for dados in [{"descricao": None}, {"nome": 123}, {"nome": "   "}, {"nome": "a" * 101}]:
            with self.subTest(dados=dados):
                novo = {"nome": "Pastel", "categoria": "Entrada", "preco": 20, **dados}
                resposta = self.enviar("POST", "/api/pratos/", novo)
                self.assertEqual(resposta.status_code, 400)
                resposta = self.enviar("PUT", f"/api/pratos/{self.prato.id}/", dados)
                self.assertEqual(resposta.status_code, 400)

    def test_cadastrar_json_invalido(self):
        resposta = self.client.post("/api/pratos/", "{", content_type="application/json")
        self.assertEqual(resposta.status_code, 400)

    def test_alterar(self):
        resposta = self.enviar("PUT", f"/api/pratos/{self.prato.id}/", {"disponivel": False})
        self.assertEqual(resposta.status_code, 200)
        self.assertFalse(resposta.json()["disponivel"])

    def test_alterar_invalido(self):
        resposta = self.enviar("PUT", f"/api/pratos/{self.prato.id}/", {"preco": -5})
        self.assertEqual(resposta.status_code, 400)

    def test_alterar_inexistente(self):
        resposta = self.enviar("PUT", "/api/pratos/999/", {"disponivel": False})
        self.assertEqual(resposta.status_code, 404)

    def test_excluir(self):
        resposta = self.client.delete(f"/api/pratos/{self.prato.id}/")
        self.assertEqual(resposta.status_code, 204)
        self.assertEqual(resposta.content, b"")
        resposta = self.client.delete(f"/api/pratos/{self.prato.id}/")
        self.assertEqual(resposta.status_code, 404)

    def test_metodo_nao_permitido(self):
        resposta = self.client.delete("/api/pratos/")
        self.assertEqual(resposta.status_code, 405)

    def test_pagina(self):
        resposta = self.client.get("/")
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "Cardápio do Coringão")
